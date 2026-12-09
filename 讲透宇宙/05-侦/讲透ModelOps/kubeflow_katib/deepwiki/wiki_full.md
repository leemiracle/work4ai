# Page: Katib Overview

# Katib Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [cmd/metricscollector/v1beta1/file-metricscollector/main.go](cmd/metricscollector/v1beta1/file-metricscollector/main.go)
- [docs/presentations.md](docs/presentations.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [hack/verify-golangci-lint.sh](hack/verify-golangci-lint.sh)
- [pkg/apis/config/v1beta1/zz_generated.deepcopy.go](pkg/apis/config/v1beta1/zz_generated.deepcopy.go)
- [pkg/metricscollector/v1beta1/common/pns.go](pkg/metricscollector/v1beta1/common/pns.go)
- [pkg/metricscollector/v1beta1/file-metricscollector/file-metricscollector.go](pkg/metricscollector/v1beta1/file-metricscollector/file-metricscollector.go)
- [pkg/metricscollector/v1beta1/file-metricscollector/file-metricscollector_test.go](pkg/metricscollector/v1beta1/file-metricscollector/file-metricscollector_test.go)
- [test/e2e/v1beta1/hack/aws/run-e2e-experiment.go](test/e2e/v1beta1/hack/aws/run-e2e-experiment.go)

</details>



Katib is a Kubernetes-native project for automated machine learning (AutoML). It provides a scalable and cloud-native system for hyperparameter tuning, early stopping, and neural architecture search. As a core component of the Kubeflow ecosystem, Katib enables data scientists and ML engineers to automate the optimization of machine learning models without manual configuration.

## Purpose and Features

Katib is designed to be:

- **Framework-agnostic**: Works with TensorFlow, PyTorch, XGBoost, and other ML frameworks
- **Kubernetes-native**: Leverages Kubernetes for resource management and scaling
- **Extensible**: Supports multiple optimization algorithms through a pluggable architecture

Key features include:

- Hyperparameter optimization with multiple algorithms
- Neural architecture search capabilities
- Early stopping to terminate underperforming trials
- Integration with various training frameworks via Kubernetes custom resources
- Web UI and Python SDK for creating and monitoring experiments

Sources: [README.md:12-29]()

## System Architecture

Katib follows a controller-based architecture that leverages Kubernetes custom resources to define and manage AutoML experiments:

```mermaid
graph TD
    subgraph "User Interfaces"
        User([User]) --> |Uses| SDK["Python SDK"]
        User --> |Uses| UI["Katib UI"]
        User --> |Creates| K8sAPI["Kubernetes API"]
    end
    
    subgraph "Control Plane"
        ExperimentController["Experiment Controller"]
        TrialController["Trial Controller"] 
        SuggestionController["Suggestion Controller"]
        DBManager["DB Manager"]
        Webhook["Validation Webhook"]
    end
    
    K8sAPI --> |Creates| Experiment["Experiment CR"]
    K8sAPI --> |Validates| Webhook
    
    Experiment --> |Managed by| ExperimentController
    ExperimentController --> |Creates| Suggestion["Suggestion CR"]
    ExperimentController --> |Creates| Trial["Trial CR"]
    
    Suggestion --> |Managed by| SuggestionController
    SuggestionController --> |Deploys| SuggestionService["Suggestion Service"]
    
    Trial --> |Managed by| TrialController
    TrialController --> |Creates| TrainingJob["Training Job"]
    TrainingJob --> |Monitored by| MetricsCollector["Metrics Collector"]
    
    MetricsCollector --> |Reports Metrics| DBManager
    SuggestionService --> |Reads/Writes Data| DBManager
    
    UI --> |Queries| DBManager
    SDK --> |Manages| K8sAPI
```

The architecture consists of several key components:

1. **Custom Resources**: Experiment, Trial, and Suggestion define the AutoML workflow
2. **Controllers**: Watch for changes to custom resources and reconcile the system state
3. **Suggestion Services**: Generate parameter configurations based on various algorithms
4. **Metrics Collectors**: Extract performance metrics from training jobs
5. **DB Manager**: Stores experiment data, metrics, and trial results

Sources: [go.mod:1-40](), [README.md:12-27](), [Makefile:95-105]()

## Core Components

### Experiment Controller

The Experiment Controller is the central component that:
- Manages the lifecycle of Experiment custom resources
- Creates and manages Suggestion and Trial resources
- Tracks the overall progress of experiments
- Updates the experiment status with current results

### Suggestion Controller & Service

The Suggestion system is responsible for generating hyperparameter configurations:

```mermaid
graph LR
    subgraph "Suggestion System"
        SuggestionController["Suggestion Controller"] --> |Deploys| SuggestionService["Suggestion Service Pod"]
        SuggestionService --> |Implements| gRPC["gRPC API"]
    end
    
    subgraph "Algorithms"
        gRPC --> Random["Random Search"]
        gRPC --> Grid["Grid Search"]
        gRPC --> Bayesian["Bayesian Optimization"]
        gRPC --> TPE["Tree of Parzen Estimators"]
        gRPC --> MTPE["Multivariate TPE"]
        gRPC --> CMAES["CMA-ES"]
        gRPC --> Sobol["Sobol Sequence"]
        gRPC --> Hyperband["HyperBand"]
        gRPC --> PBT["Population Based Training"]
        gRPC --> NAS["Neural Architecture Search"]
    end
    
    subgraph "Frameworks"
        Algorithms --> |Implemented by| Goptuna["Goptuna"]
        Algorithms --> |Implemented by| Hyperopt["Hyperopt"]
        Algorithms --> |Implemented by| Optuna["Optuna"]
        Algorithms --> |Implemented by| SkOpt["Scikit Optimize"]
    end
```

The Suggestion Controller:
- Deploys suggestion services based on the algorithm specified in the experiment
- Manages the lifecycle of suggestion deployments
- Handles suggestion service health and scaling

Sources: [README.md:31-145](), [ROADMAP.md:5-17]()

### Trial Controller

The Trial Controller:
- Manages the lifecycle of Trial custom resources
- Creates actual training jobs based on the trial template
- Monitors job status and updates trial status accordingly
- Works with various job types (TFJob, PyTorchJob, etc.)

### Metrics Collection

Metrics Collectors extract performance data from training jobs:

```mermaid
graph TD
    subgraph "Metrics Collection System"
        MetricsCollector["Metrics Collector"] --> FileCollector["File Metrics Collector"]
        MetricsCollector --> TFEventCollector["TensorFlow Event Collector"]
        MetricsCollector --> CustomCollector["Custom Collectors"]
    end
    
    FileCollector --> |Parses| TextLogs["Text Logs"]
    FileCollector --> |Parses| JSONLogs["JSON Logs"]
    TFEventCollector --> |Reads| TFEvents["TensorFlow Event Files"]
    
    subgraph "Process Management"
        ProcMonitor["Process Monitor"] --> |Watches| MainProc["Main Process"]
        MainProc --> |Creates| ChildProc["Child Processes"]
    end
    
    FileCollector --> |Uses| ProcMonitor
    FileCollector --> |Reports to| DBManager["DB Manager"]
```

The File Metrics Collector:
- Parses metrics from text or JSON logs
- Monitors training processes to determine when collection is complete
- Supports various metrics formats and filters
- Can implement early stopping by terminating trials based on metrics

Sources: [cmd/metricscollector/v1beta1/file-metricscollector/main.go:17-36](), [pkg/metricscollector/v1beta1/file-metricscollector/file-metricscollector.go:1-252](), [pkg/metricscollector/v1beta1/common/pns.go:1-181]()

## Workflow

The following sequence diagram illustrates how Katib executes an experiment:

```mermaid
sequenceDiagram
    participant User
    participant K8s as Kubernetes API
    participant ExCtrl as Experiment Controller
    participant SugCtrl as Suggestion Controller
    participant TrialCtrl as Trial Controller
    participant SugSvc as Suggestion Service
    participant MC as Metrics Collector
    participant DB as DB Manager
    
    User->>K8s: Create Experiment CR
    K8s->>ExCtrl: Experiment Created Event
    ExCtrl->>K8s: Create Suggestion CR
    K8s->>SugCtrl: Suggestion Created Event
    SugCtrl->>K8s: Deploy Suggestion Service
    
    ExCtrl->>SugSvc: GetSuggestions() Request
    SugSvc->>ExCtrl: Parameter Sets
    
    loop For each parameter set
        ExCtrl->>K8s: Create Trial CR with Parameters
        K8s->>TrialCtrl: Trial Created Event
        TrialCtrl->>K8s: Create Training Job
        K8s->>MC: Training Job Started
        MC->>DB: ReportMetrics()
    end
    
    DB->>SugSvc: Provide Trial Results
    
    loop Until max trials or objective met
        ExCtrl->>SugSvc: GetSuggestions() Request
        SugSvc->>ExCtrl: New Parameter Sets
        ExCtrl->>K8s: Create New Trial CRs
    end
    
    ExCtrl->>K8s: Update Experiment Status (Completed)
```

This workflow shows:
1. User creates an Experiment custom resource
2. Experiment Controller creates a Suggestion
3. Suggestion Controller deploys a Suggestion Service
4. Experiment Controller requests parameter sets
5. For each parameter set, a Trial is created
6. Trial Controller creates training jobs
7. Metrics Collector extracts and reports metrics
8. Process repeats until stopping criteria are met

Sources: [README.md:183-186](), [test/e2e/v1beta1/hack/aws/run-e2e-experiment.go:97-107]()

## Supported Algorithms

Katib provides a rich set of optimization algorithms:

| Category | Algorithms |
|----------|------------|
| **Hyperparameter Tuning** | Random Search, Grid Search, Bayesian Optimization, TPE, Multivariate TPE, CMA-ES, Sobol's Quasirandom Sequence, HyperBand, Population Based Training |
| **Neural Architecture Search** | ENAS (Efficient Neural Architecture Search), DARTS (Differentiable Architecture Search) |
| **Early Stopping** | Median Stopping Rule |

The algorithms are implemented using various backend frameworks like Goptuna, Hyperopt, Optuna, and Scikit-Optimize.

Sources: [README.md:31-145](), [ROADMAP.md:5-17]()

## Custom Resources

Katib defines and operates on several custom resources:

1. **Experiment**: The main resource defining the AutoML experiment, including:
   - Objective (metric to optimize and goal)
   - Parameter space (parameters and their ranges)
   - Algorithm (suggestion algorithm to use)
   - Trial template (how to create training jobs)
   - Maximum number of trials and parallel trials

2. **Trial**: Represents a single training run with specific parameter values, tracking:
   - Parameter assignments
   - Status (pending, running, succeeded, failed)
   - Metrics reported
   - Associated training job

3. **Suggestion**: Manages the suggestion service that generates parameter values, with:
   - Algorithm specification
   - Deployment information
   - Request counts and status

Sources: [pkg/apis/config/v1beta1/zz_generated.deepcopy.go:102-211](), [test/e2e/v1beta1/hack/aws/run-e2e-experiment.go:64-93]()

## Roadmap and Future Development

According to the project roadmap, future development includes:

- Advanced hyperparameter tuning algorithms (PBT, ASHA)
- Multi-objective optimization
- Support for various hyperparameter distributions
- Auto model compression and feature engineering
- Improved neural architecture search design
- Backend and API enhancements for scalability

Sources: [ROADMAP.md:1-40](), [docs/presentations.md:1-26]()

---

# Page: Release History and Roadmap

# Release History and Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/release/changelog.py](docs/release/changelog.py)

</details>



## Purpose

This document provides a comprehensive overview of Kubeflow Katib's release history, versioning policy, and future development roadmap. It tracks all major and minor releases, breaking changes, new features, and bug fixes to help users understand the evolution of Katib and plan their upgrades accordingly. For information on Katib's overall architecture and components, see [Katib Overview](#1) and [System Architecture](#2).

## Versioning Policy

Katib follows semantic versioning (SemVer) with the format `vX.Y.Z`:

- **X**: Major version with breaking changes and significant new features
- **Y**: Minor version with backward-compatible functionality additions
- **Z**: Patch version with backward-compatible bug fixes

For each minor release, Katib typically provides:
- Release candidates (RC) for testing before a stable release
- Changelog documentation of all included changes
- Documentation updates reflecting new features

```mermaid
flowchart TD
    subgraph "Katib Release Process"
        A["Code Development"] --> B["Release Candidate Creation"]
        B --> C["Testing & Validation"]
        C --> D["Stable Release"]
        D --> E["Documentation Updates"]
        E --> F["Version Update in SDK"]
    end
```

Sources: [docs/release/changelog.py:1-72]()

## Release Cadence

Katib follows a time-based release cadence coordinated with the broader Kubeflow ecosystem, with approximately 3-4 minor releases per year.

```mermaid
gantt
    title Katib Release Timeline
    dateFormat  YYYY-MM-DD
    
    section Major Releases
    v0.15.0           :done, v15, 2023-03-22, 1d
    v0.16.0           :done, v16, 2023-10-31, 1d
    v0.17.0           :done, v17, 2024-07-12, 1d
    v0.18.0           :active, v18, 2025-03-25, 1d

    section Kubernetes Support
    v1.23 - v1.25     :k123, 2022-11-01, 2023-03-22
    v1.24 - v1.26     :k124, 2023-03-22, 2023-10-31
    v1.25 - v1.28     :k125, 2023-10-31, 2024-07-12
    v1.26 - v1.29     :k126, 2024-01-01, 2024-07-12
    v1.28 - v1.31     :k128, 2024-07-12, 2025-03-25
```

Sources: [CHANGELOG.md:220-229](), [CHANGELOG.md:308-315](), [CHANGELOG.md:367-371]()

## Kubernetes Compatibility Matrix

Each Katib release is tested and supported with specific Kubernetes versions. As new Kubernetes versions are released, Katib updates its compatibility matrix.

| Katib Version | Supported Kubernetes Versions |
|---------------|-------------------------------|
| v0.15.0       | v1.23, v1.24, v1.25          |
| v0.16.0       | v1.24, v1.25, v1.26, v1.27   |
| v0.17.0       | v1.25, v1.26, v1.27, v1.28, v1.29 |
| v0.18.0       | v1.28, v1.29, v1.30, v1.31   |

Sources: [CHANGELOG.md:117-119](), [CHANGELOG.md:226-228](), [CHANGELOG.md:314-315](), [CHANGELOG.md:367-371]()

## Major Release History

### v0.18.0 (March 2025)

The latest major release introduced significant enhancements for hyperparameter optimization, particularly for Large Language Models (LLMs), along with improved parameter distribution capabilities and the new push-based metrics collection system.

**Breaking Changes:**
- Migration of Docker images to GitHub Container Registry (GHCR)
- Upgrade to Kubernetes v1.31.3
- Dropped Python 3.7 support and added Python 3.11 support in SDK

**Key Features:**
- Hyperparameter optimization for LLMs
- Support for advanced distributions in HPO
- Push-based metrics collection
- SDK enhancements for PyTorch integration

Sources: [CHANGELOG.md:3-65]()

### v0.17.0 (July 2024)

This release focused on improving compatibility with newer Kubernetes versions, SDK enhancements, and ARM64 architecture support.

**Breaking Changes:**
- Dropped support for Kubernetes v1.26, added support for v1.29
- Upgraded protobuf version to >=4.21.12,<5
- Dropped Python 3.7 support in the SDK

**Key Features:**
- Support for ARM64 architecture in release images
- SDK improvements including generate-name functionality
- Upgraded TensorFlow to v2.16.1 and PyTorch to v2.2.1
- Environment variable options for database configuration

Sources: [CHANGELOG.md:220-278]()

### v0.16.0 (October 2023)

This release introduced the KatibConfig API and consolidated the certificate generator into the controller, along with significant UI improvements.

**Breaking Changes:**
- Implementation of KatibConfig API
- Dropped support for Kubernetes v1.24, added support for v1.27
- Changed failurePolicy to Fail for Katib Webhooks

**Key Features:**
- Consolidated Katib Cert Generator into the Katib Controller
- UI improvements including default resume policy and trial log display
- SDK enhancements for resource specification and namespace parameters

Sources: [CHANGELOG.md:364-427]()

### v0.15.0 (March 2023)

This release featured major UI improvements, PostgreSQL database support, and significant SDK refactoring.

**Breaking Changes:**
- Changed default Resume Policy to "Never"
- Removed Chocolate Suggestion Service
- Removed request_number from gRPC APIs
- Added authorization in Katib UI
- Introduced non-backward compatible SDK refactoring

**Key Features:**
- PostgreSQL support as a Katib database
- Extensive UI improvements including trial logs and pagination
- New "Tune" API in the SDK
- Support for grid search algorithm in Optuna

Sources: [CHANGELOG.md:504-623]()

```mermaid
timeline
    title Key Feature Introductions
    
    section AutoML Features
      2023 : Population Based Training
           : Grid Search in Optuna
      2024 : Advanced Parameter Distributions
           : LLM Hyperparameter Optimization
    
    section Infrastructure
      2023 : PostgreSQL Support
           : KatibConfig API
      2024 : ARM64 Architecture Support
           : Push-based Metrics Collection
           : Migration to GHCR
    
    section User Experience
      2023 : New Katib UI
           : "Tune" API in SDK
      2024 : Trial Logs in UI
           : PyTorchJob Support in SDK
```

Sources: [CHANGELOG.md:3-623]()

## Current Roadmap (2022-2025)

Katib's development roadmap focuses on enhancing AutoML capabilities, improving the backend infrastructure, and creating a better user experience. The following sections outline the key development priorities.

### AutoML Features

```mermaid
graph TD
    subgraph "AutoML Enhancements"
        A1["Advanced HP Algorithms"] --> B1["Multi-objective Optimization"]
        A1 --> B2["Various Parameter Distributions"]
        A2["Neural Architecture Search"] --> B3["Improve NAS Design"]
        A3["AutoML Techniques"] --> B4["Auto Model Compression"]
        A3 --> B5["Auto Feature Engineering"]
    end

    B1 --> C1["Support for Pareto Front Optimization"]
    B2 --> C2["Log-uniform, Normal Distributions"]
    B3 --> C3["Enhanced DARTS and ENAS Support"]
    B4 --> C4["Quantization and Pruning"]
    B5 --> C5["Feature Selection & Extraction"]
```

Key AutoML development priorities:
- Support for advanced hyperparameter tuning algorithms including:
  - Population Based Training (completed)
  - Tree of Parzen Estimators (TPE)
  - Multivariate TPE
  - Sobol's Quasirandom Sequence
  - Asynchronous Successive Halving Algorithm (ASHA)
- Multi-objective optimization support
- Various hyperparameter distributions (log-uniform, uniform, normal)
- Auto model compression
- Auto feature engineering
- Improved neural architecture search design

Sources: [ROADMAP.md:1-18]()

### Backend and API Enhancements

```mermaid
graph LR
    subgraph "Backend Infrastructure"
        A1["API Improvements"] --> B1["Promote APIs to v1"]
        A1 --> B2["Multiple CRD Versions Support"]
        A2["Infrastructure"] --> B3["PostgreSQL Support"]
        A2 --> B4["Push-based Metrics Collection"]
        A2 --> B5["Improved Scalability"]
        A3["Quality"] --> B6["Conformance Tests"]
    end
```

Backend development priorities:
- Conformance tests for Katib (completed)
- Push-based metrics collection (completed in v0.18.0)
- PostgreSQL support (completed in v0.15.0)
- Improved scalability
- Promotion of Katib APIs to v1 version
- Support for multiple CRD versions with conversion webhook

Sources: [ROADMAP.md:19-27]()

### User Experience Improvements

The roadmap includes several initiatives to improve Katib's usability:
- Simplification of experiment creation with Katib SDK (completed with "Tune" API)
- Full migration to the new Katib UI (completed)
- Exposure of trial logs in UI (completed)
- Enhanced visualization for AutoML experiments
- Improved Katib configuration UX

Sources: [ROADMAP.md:28-35]()

### Kubeflow Integration

```mermaid
graph TD
    subgraph "Kubeflow Integration"
        A["Kubeflow Pipeline Integration"] --> B1["KFP as Katib Trial Target"]
        A --> B2["Improved Data Passing"]
        B1 --> C1["Run Complete KFP Pipeline as Trial"]
        B2 --> C2["Seamless Parameter/Result Transfer"]
    end
```

Integration priorities:
- Kubeflow Pipeline as a Katib Trial target
- Improved data passing between Katib Experiments and Kubeflow Pipelines

Sources: [ROADMAP.md:36-40]()

## Historical Roadmaps

### 2021 Roadmap Achievements

Key focus areas from the 2021 roadmap that have been achieved:
- Support for Population Based Training
- Migration to new Katib UI
- Support for various parameter distributions
- Enhanced validation for algorithms

Sources: [ROADMAP.md:42-68]()

### 2020 Roadmap Achievements

Key achievements from the 2020 roadmap:
- Early stopping support
- Deletion of suggestion deployments after experiment completion
- State saving for suggestions after deployment deletion
- Enhanced NAS algorithms support

Sources: [ROADMAP.md:69-104]()

## Release Management Tooling

Katib uses automated tooling to manage releases, including script-based changelog generation that pulls information directly from GitHub PRs and commits. This ensures consistent documentation of changes across releases.

```mermaid
graph TD
    subgraph "Release Process Tools"
        A["changelog.py Script"] --> B["GitHub API"]
        B --> C["Extract PRs Between Tags"]
        C --> D["Generate Changelog Entry"]
        D --> E["Group Changes by Category"]
        E --> F["Update CHANGELOG.md"]
    end
```

Sources: [docs/release/changelog.py:1-72]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [cmd/metricscollector/v1beta1/file-metricscollector/main.go](cmd/metricscollector/v1beta1/file-metricscollector/main.go)
- [docs/presentations.md](docs/presentations.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [hack/verify-golangci-lint.sh](hack/verify-golangci-lint.sh)
- [pkg/apis/config/v1beta1/zz_generated.deepcopy.go](pkg/apis/config/v1beta1/zz_generated.deepcopy.go)
- [pkg/apis/controller/suggestions/v1beta1/util.go](pkg/apis/controller/suggestions/v1beta1/util.go)
- [pkg/common/v1beta1/katib_manager_util.go](pkg/common/v1beta1/katib_manager_util.go)
- [pkg/controller.v1beta1/experiment/experiment_controller.go](pkg/controller.v1beta1/experiment/experiment_controller.go)
- [pkg/controller.v1beta1/experiment/experiment_controller_test.go](pkg/controller.v1beta1/experiment/experiment_controller_test.go)
- [pkg/controller.v1beta1/experiment/experiment_controller_util.go](pkg/controller.v1beta1/experiment/experiment_controller_util.go)
- [pkg/controller.v1beta1/experiment/suggestion/suggestion.go](pkg/controller.v1beta1/experiment/suggestion/suggestion.go)
- [pkg/controller.v1beta1/experiment/util/status_util.go](pkg/controller.v1beta1/experiment/util/status_util.go)
- [pkg/controller.v1beta1/suggestion/suggestion_controller.go](pkg/controller.v1beta1/suggestion/suggestion_controller.go)
- [pkg/controller.v1beta1/suggestion/suggestion_controller_test.go](pkg/controller.v1beta1/suggestion/suggestion_controller_test.go)
- [pkg/controller.v1beta1/suggestion/suggestion_controller_util.go](pkg/controller.v1beta1/suggestion/suggestion_controller_util.go)
- [pkg/controller.v1beta1/trial/managerclient/managerclient.go](pkg/controller.v1beta1/trial/managerclient/managerclient.go)
- [pkg/controller.v1beta1/trial/trial_controller.go](pkg/controller.v1beta1/trial/trial_controller.go)
- [pkg/controller.v1beta1/trial/trial_controller_test.go](pkg/controller.v1beta1/trial/trial_controller_test.go)
- [pkg/controller.v1beta1/trial/trial_controller_util.go](pkg/controller.v1beta1/trial/trial_controller_util.go)
- [pkg/metricscollector/v1beta1/common/pns.go](pkg/metricscollector/v1beta1/common/pns.go)
- [pkg/metricscollector/v1beta1/file-metricscollector/file-metricscollector.go](pkg/metricscollector/v1beta1/file-metricscollector/file-metricscollector.go)
- [pkg/metricscollector/v1beta1/file-metricscollector/file-metricscollector_test.go](pkg/metricscollector/v1beta1/file-metricscollector/file-metricscollector_test.go)
- [test/e2e/v1beta1/hack/aws/run-e2e-experiment.go](test/e2e/v1beta1/hack/aws/run-e2e-experiment.go)

</details>



This document provides a comprehensive overview of Katib's system architecture, explaining the core components, their interactions, and the main workflows. Katib is a Kubernetes-native system for automated machine learning (AutoML) that supports hyperparameter tuning, neural architecture search, and early stopping.

For detailed API references, see [API Reference](#3); for user interface information, see [User Interface](#5); and for information about specific suggestion algorithms, see [Suggestion Algorithms](#6).

## High-Level Architecture Overview

Katib follows the Kubernetes operator pattern, using custom resource definitions (CRDs) and controllers to manage the AutoML workflow. The system consists of several controllers and services that work together to perform hyperparameter optimization.

```mermaid
graph TD
    User([User]) --> |"Interacts with"| UI["Katib UI"]
    User --> |"Uses"| SDK["Python SDK"]
    User --> |"Creates"| K8sAPI["Kubernetes API"]
    
    subgraph "Katib Control Plane"
        ExperimentController["Experiment Controller"]
        TrialController["Trial Controller"]
        SuggestionController["Suggestion Controller"]
        DBManager["DB Manager"]
        Webhook["Validation/Mutation Webhooks"]
    end
    
    K8sAPI --> |"Creates"| Experiment["Experiment CR"]
    K8sAPI --> |"Validates"| Webhook
    Webhook --> |"Validates/Mutates"| Experiment
    
    Experiment --> |"Managed by"| ExperimentController
    ExperimentController --> |"Creates"| Suggestion["Suggestion CR"]
    ExperimentController --> |"Creates"| Trial["Trial CR"]
    
    Suggestion --> |"Managed by"| SuggestionController
    SuggestionController --> |"Deploys"| SuggestionService["Suggestion Service"]
    
    Trial --> |"Managed by"| TrialController
    TrialController --> |"Creates"| TrainingJob["Training Job"]
    TrainingJob --> |"Collects Metrics"| MetricsCollector["Metrics Collector"]
    
    MetricsCollector --> |"Reports Metrics"| DBManager
    SuggestionService --> |"Gets/Reports Data"| DBManager
    
    UI --> |"Queries"| DBManager
    SDK --> |"Manages"| K8sAPI
```

*High-Level Architecture Diagram*

Sources:
- [README.md:12-29]()
- [pkg/controller.v1beta1/experiment/experiment_controller.go:52-146]()
- [pkg/controller.v1beta1/trial/trial_controller.go:52-137]()
- [pkg/controller.v1beta1/suggestion/suggestion_controller.go:47-56]()

## Control Plane Architecture

The control plane is responsible for managing the lifecycle of experiments, trials, and suggestions. It consists of three main controllers that watch for changes to their respective custom resources and reconcile them to maintain the desired state.

```mermaid
graph TD
    subgraph "Controllers"
        ExperimentReconciler["ReconcileExperiment"]
        TrialReconciler["ReconcileTrial"]
        SuggestionReconciler["ReconcileSuggestion"]
    end
    
    subgraph "Custom Resources"
        Experiment["Experiment CR"]
        Trial["Trial CR"]
        Suggestion["Suggestion CR"]
    end
    
    ExperimentReconciler --> |"Reconciles"| Experiment
    ExperimentReconciler --> |"Creates"| Trial
    ExperimentReconciler --> |"Creates"| Suggestion
    
    TrialReconciler --> |"Reconciles"| Trial
    TrialReconciler --> |"Creates"| TrainingJob["Training Job"]
    TrialReconciler --> |"Queries"| ManagerClient["ManagerClient"]
    
    SuggestionReconciler --> |"Reconciles"| Suggestion
    SuggestionReconciler --> |"Deploys"| SuggestionDeployment["Suggestion Deployment"]
    SuggestionReconciler --> |"Creates"| SuggestionService["Suggestion Service"]
    
    ManagerClient --> |"Communicates with"| DBManager["DB Manager"]
```

*Control Plane Components Diagram*

Sources:
- [pkg/controller.v1beta1/experiment/experiment_controller.go:150-162]()
- [pkg/controller.v1beta1/trial/trial_controller.go:142-152]()
- [pkg/controller.v1beta1/suggestion/suggestion_controller.go:97-119]()
- [pkg/controller.v1beta1/trial/managerclient/managerclient.go:25-35]()

### Experiment Controller

The Experiment Controller is responsible for managing the lifecycle of Experiment resources. When an Experiment is created, the controller:

1. Creates a Suggestion resource for the experiment
2. Creates Trial resources based on suggestions
3. Monitors the status of trials and updates the experiment status
4. Manages reconciliation between the desired and current state

```go
type ReconcileExperiment struct {
    client.Client
    scheme   *runtime.Scheme
    recorder record.EventRecorder
    suggestion.Suggestion
    manifest.Generator
    updateStatusHandler updateStatusFunc
    collector *util.ExperimentsCollector
}
```

Sources:
- [pkg/controller.v1beta1/experiment/experiment_controller.go:150-162]()
- [pkg/controller.v1beta1/experiment/experiment_controller.go:164-259]()
- [pkg/controller.v1beta1/experiment/experiment_controller.go:261-342]()

### Trial Controller

The Trial Controller manages the lifecycle of Trial resources. Its responsibilities include:

1. Creating training jobs based on trial specifications
2. Monitoring the status of training jobs
3. Collecting metrics from training jobs
4. Updating trial status based on training job status and collected metrics

```go
type ReconcileTrial struct {
    client.Client
    scheme   *runtime.Scheme
    recorder record.EventRecorder
    managerclient.ManagerClient
    updateStatusHandler updateStatusFunc
    collector *trialutil.TrialsCollector
}
```

Sources:
- [pkg/controller.v1beta1/trial/trial_controller.go:142-152]()
- [pkg/controller.v1beta1/trial/trial_controller.go:154-218]()
- [pkg/controller.v1beta1/trial/trial_controller_test.go:51-93]()

### Suggestion Controller

The Suggestion Controller manages Suggestion resources. It:

1. Deploys suggestion services based on the algorithm specified in the suggestion resource
2. Manages communication between the experiment controller and suggestion services
3. Updates suggestion status based on the suggestion service status

```go
type ReconcileSuggestion struct {
    client.Client
    scheme   *runtime.Scheme
    recorder record.EventRecorder
    suggestionclient.SuggestionClient
    composer.Composer
}
```

Sources:
- [pkg/controller.v1beta1/suggestion/suggestion_controller.go:120-132]()
- [pkg/controller.v1beta1/suggestion/suggestion_controller.go:134-176]()
- [pkg/controller.v1beta1/suggestion/suggestion_controller_test.go:81-104]()

## Core Workflows

Katib implements several key workflows to enable automated machine learning experiments.

### Experiment-Trial-Suggestion Workflow

The main workflow in Katib involves the interaction between Experiments, Trials, and Suggestions:

```mermaid
sequenceDiagram
    participant User
    participant K8s as "Kubernetes API"
    participant ExCtrl as "Experiment Controller"
    participant SugCtrl as "Suggestion Controller"
    participant TrialCtrl as "Trial Controller"
    participant SugSvc as "Suggestion Service"
    participant MC as "Metrics Collector"
    participant DBMS as "DB Manager"
    
    User->>K8s: Create Experiment
    K8s->>ExCtrl: Experiment Created
    ExCtrl->>K8s: Create Suggestion
    K8s->>SugCtrl: Suggestion Created
    SugCtrl->>K8s: Deploy Suggestion Service
    ExCtrl->>SugSvc: Request Trial Parameters
    SugSvc->>ExCtrl: Return Trial Parameters
    ExCtrl->>K8s: Create Trial with Parameters
    K8s->>TrialCtrl: Trial Created
    TrialCtrl->>K8s: Create Training Job
    K8s->>MC: Training Job Started
    MC->>DBMS: Report Metrics
    DBMS->>SugSvc: Provide Metrics
    
    loop Until max trials or objective met
        SugSvc->>ExCtrl: Generate New Parameters
        ExCtrl->>K8s: Create New Trial
    end
    
    ExCtrl->>K8s: Update Experiment Status
```

*Experiment-Trial-Suggestion Workflow Diagram*

Sources:
- [pkg/controller.v1beta1/experiment/experiment_controller.go:261-342]()
- [pkg/controller.v1beta1/experiment/experiment_controller.go:344-372]()
- [pkg/controller.v1beta1/experiment/experiment_controller_test.go:104-161]()
- [pkg/controller.v1beta1/trial/trial_controller.go:220-289]()

### Trial Creation and Execution

When a Trial is created, the following workflow occurs:

1. The Experiment Controller creates a Trial with specific parameter assignments
2. The Trial Controller creates a training job (e.g., Kubernetes Job, TFJob, PyTorchJob)
3. The training job runs the model training with the assigned parameters
4. The Metrics Collector collects metrics from the training job
5. The Trial Controller updates the Trial status based on job status and metrics

Sources:
- [pkg/controller.v1beta1/experiment/experiment_controller.go:344-372]()
- [pkg/controller.v1beta1/trial/trial_controller.go:220-289]()
- [pkg/controller.v1beta1/trial/trial_controller_test.go:127-365]()

### Metrics Collection

Metrics collection is a critical part of the hyperparameter tuning process. Katib supports several methods for collecting metrics:

```mermaid
graph TD
    subgraph "Metrics Collection Methods"
        StdOut["StdOut Collector"]
        File["File Collector"]
        TFEvent["TFEvent Collector"]
        CustomMetrics["Custom Metrics Collector"]
        Push["Push Collector"]
    end
    
    subgraph "Training Job"
        Job["Job Pod"]
        LogOutput["Log Output"]
        MetricsFile["Metrics File"]
        TFEventFile["TensorFlow Event File"]
    end
    
    Job --> LogOutput
    Job --> MetricsFile
    Job --> TFEventFile
    
    LogOutput --> StdOut
    MetricsFile --> File
    TFEventFile --> TFEvent
    Job --> Push
    Job --> CustomMetrics
    
    StdOut --> DBManager["DB Manager"]
    File --> DBManager
    TFEvent --> DBManager
    CustomMetrics --> DBManager
    Push --> DBManager
```

*Metrics Collection Diagram*

Sources:
- [cmd/metricscollector/v1beta1/file-metricscollector/main.go:37-146]()
- [pkg/metricscollector/v1beta1/file-metricscollector/file-metricscollector.go:44-70]()
- [pkg/metricscollector/v1beta1/common/pns.go:32-97]()
- [pkg/controller.v1beta1/trial/trial_controller_util.go:41-121]()

#### File Metrics Collector

The File Metrics Collector reads metrics from files produced by the training job. It supports both text and JSON formats:

```go
func CollectObservationLog(fileName string, metrics []string, filters []string, fileFormat commonv1beta1.FileFormat) (*v1beta1.ObservationLog, error) {
    // Read file and extract metrics
}
```

Sources:
- [cmd/metricscollector/v1beta1/file-metricscollector/main.go:147-334]()
- [pkg/metricscollector/v1beta1/file-metricscollector/file-metricscollector.go:44-70]()
- [pkg/metricscollector/v1beta1/file-metricscollector/file-metricscollector_test.go:32-242]()

## Suggestion System

The suggestion system is responsible for generating hyperparameter configurations for trials. It supports various algorithms for different optimization strategies.

```mermaid
graph TD
    subgraph "Suggestion Controller"
        SuggestionReconciler["ReconcileSuggestion"]
        SuggestionClient["SuggestionClient"]
    end
    
    SuggestionReconciler --> |"Uses"| SuggestionClient
    SuggestionReconciler --> |"Deploys"| SuggestionDeployment["Suggestion Deployment"]
    SuggestionDeployment --> |"Runs"| SuggestionService["Suggestion Service"]
    
    subgraph "Algorithm Implementations"
        Random["Random Search"]
        Grid["Grid Search"]
        Bayesian["Bayesian Optimization"]
        TPE["Tree of Parzen Estimators"]
        HyperBand["HyperBand"]
        PBT["Population Based Training"]
        ENAS["Efficient Neural Architecture Search"]
        DARTS["Differentiable Architecture Search"]
    end
    
    SuggestionService --> |"Can be"| Random
    SuggestionService --> |"Can be"| Grid
    SuggestionService --> |"Can be"| Bayesian
    SuggestionService --> |"Can be"| TPE
    SuggestionService --> |"Can be"| HyperBand
    SuggestionService --> |"Can be"| PBT
    SuggestionService --> |"Can be"| ENAS
    SuggestionService --> |"Can be"| DARTS
    
    SuggestionService --> |"Communicates with"| GRPC["gRPC Interface"]
    GRPC --> |"Connects to"| DBManager["DB Manager"]
```

*Suggestion System Diagram*

Sources:
- [pkg/controller.v1beta1/suggestion/suggestion_controller.go:120-132]()
- [pkg/controller.v1beta1/suggestion/suggestion_controller_test.go:81-104]()
- [README.md:31-137]() 

### Algorithm Support

Katib supports a wide range of optimization algorithms for different use cases:

| Category | Algorithms |
|----------|------------|
| **Hyperparameter Tuning** | Random Search, Grid Search, Bayesian Optimization, TPE, Multivariate TPE, CMA-ES, Sobol's Quasirandom Sequence, HyperBand, Population Based Training |
| **Neural Architecture Search** | ENAS, DARTS |
| **Early Stopping** | Median Stop |

Sources:
- [README.md:31-137]()
- [docs/presentations.md:1-26]()

## Database Management

Katib uses a database to store experiment results, metrics, and suggestion data. The DB Manager provides a gRPC interface for other components to interact with the database.

```mermaid
graph TD
    subgraph "Katib Components"
        MetricsCollector["Metrics Collector"]
        SuggestionService["Suggestion Service"]
        ExperimentController["Experiment Controller"]
    end
    
    subgraph "DB Manager"
        DBManagerService["DB Manager Service"]
        Database[("Database")]
    end
    
    MetricsCollector --> |"Reports Metrics"| DBManagerService
    SuggestionService --> |"Gets/Reports Data"| DBManagerService
    ExperimentController --> |"Queries Status"| DBManagerService
    
    DBManagerService --> |"Stores/Retrieves"| Database
```

*Database Management Diagram*

Sources:
- [pkg/common/v1beta1/katib_manager_util.go:29-40]()
- [pkg/controller.v1beta1/trial/managerclient/managerclient.go:25-35]()

## Integration with Kubernetes

Katib is designed as a Kubernetes-native application, integrating deeply with the Kubernetes ecosystem:

```mermaid
graph TD
    subgraph "Kubernetes Resources"
        CRDs["Custom Resource Definitions"]
        RBAC["RBAC Resources"]
        Pods["Pods"]
        Services["Services"]
        PVCs["Persistent Volume Claims"]
    end
    
    subgraph "Katib Controllers"
        ExperimentController["Experiment Controller"]
        TrialController["Trial Controller"] 
        SuggestionController["Suggestion Controller"]
    end
    
    CRDs --> |"Watched by"| ExperimentController
    CRDs --> |"Watched by"| TrialController
    CRDs --> |"Watched by"| SuggestionController
    
    ExperimentController --> |"Creates"| CRDs
    TrialController --> |"Creates"| Pods
    SuggestionController --> |"Creates"| Services
    SuggestionController --> |"Creates"| Pods
    SuggestionController --> |"Creates"| PVCs
    SuggestionController --> |"Creates"| RBAC
```

*Kubernetes Integration Diagram*

Sources:
- [pkg/controller.v1beta1/suggestion/suggestion_controller_test.go:169-246]()
- [Makefile:61-67]()

### Custom Resources

Katib defines several custom resources:

1. **Experiment**: Defines the hyperparameter tuning job
2. **Trial**: Represents a single training run with specific hyperparameters
3. **Suggestion**: Manages the suggestion service and algorithm

These resources are managed through standard Kubernetes APIs and controllers.

Sources:
- [pkg/controller.v1beta1/experiment/experiment_controller.go:42-45]()
- [pkg/controller.v1beta1/trial/trial_controller.go:41-47]()
- [pkg/controller.v1beta1/suggestion/suggestion_controller.go:38-44]()

## Summary

Katib's architecture follows a modular, Kubernetes-native design that allows for flexible and scalable automated machine learning. The system consists of a control plane with multiple controllers, a suggestion system with various algorithms, and a metrics collection system that can integrate with different training frameworks.

The key workflows involve:
1. Creating and managing experiments
2. Generating hyperparameter configurations through the suggestion system
3. Running trials with specific configurations
4. Collecting metrics from trials
5. Using metrics to inform new parameter configurations

This architecture enables Katib to support a wide range of automated machine learning tasks across different frameworks and environments.

Sources:
- [README.md:12-29]()
- [README.md:198-220]()

---

# Page: Control Plane

# Control Plane

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hack/violation_exception_v1beta1.list](hack/violation_exception_v1beta1.list)
- [pkg/apis/controller/common/v1beta1/common_types.go](pkg/apis/controller/common/v1beta1/common_types.go)
- [pkg/apis/controller/experiments/v1beta1/experiment_types.go](pkg/apis/controller/experiments/v1beta1/experiment_types.go)
- [pkg/apis/controller/suggestions/v1beta1/suggestion_types.go](pkg/apis/controller/suggestions/v1beta1/suggestion_types.go)
- [pkg/apis/controller/suggestions/v1beta1/util.go](pkg/apis/controller/suggestions/v1beta1/util.go)
- [pkg/apis/controller/trials/v1beta1/trial_types.go](pkg/apis/controller/trials/v1beta1/trial_types.go)
- [pkg/apis/v1beta1/swagger.json](pkg/apis/v1beta1/swagger.json)
- [pkg/common/v1beta1/katib_manager_util.go](pkg/common/v1beta1/katib_manager_util.go)
- [pkg/controller.v1beta1/experiment/experiment_controller.go](pkg/controller.v1beta1/experiment/experiment_controller.go)
- [pkg/controller.v1beta1/experiment/experiment_controller_test.go](pkg/controller.v1beta1/experiment/experiment_controller_test.go)
- [pkg/controller.v1beta1/experiment/experiment_controller_util.go](pkg/controller.v1beta1/experiment/experiment_controller_util.go)
- [pkg/controller.v1beta1/experiment/suggestion/suggestion.go](pkg/controller.v1beta1/experiment/suggestion/suggestion.go)
- [pkg/controller.v1beta1/experiment/util/status_util.go](pkg/controller.v1beta1/experiment/util/status_util.go)
- [pkg/controller.v1beta1/suggestion/suggestion_controller.go](pkg/controller.v1beta1/suggestion/suggestion_controller.go)
- [pkg/controller.v1beta1/suggestion/suggestion_controller_test.go](pkg/controller.v1beta1/suggestion/suggestion_controller_test.go)
- [pkg/controller.v1beta1/suggestion/suggestion_controller_util.go](pkg/controller.v1beta1/suggestion/suggestion_controller_util.go)
- [pkg/controller.v1beta1/trial/managerclient/managerclient.go](pkg/controller.v1beta1/trial/managerclient/managerclient.go)
- [pkg/controller.v1beta1/trial/trial_controller.go](pkg/controller.v1beta1/trial/trial_controller.go)
- [pkg/controller.v1beta1/trial/trial_controller_test.go](pkg/controller.v1beta1/trial/trial_controller_test.go)
- [pkg/controller.v1beta1/trial/trial_controller_util.go](pkg/controller.v1beta1/trial/trial_controller_util.go)
- [sdk/python/v1beta1/docs/V1beta1ExperimentSpec.md](sdk/python/v1beta1/docs/V1beta1ExperimentSpec.md)
- [sdk/python/v1beta1/docs/V1beta1SuggestionSpec.md](sdk/python/v1beta1/docs/V1beta1SuggestionSpec.md)
- [sdk/python/v1beta1/docs/V1beta1TrialSpec.md](sdk/python/v1beta1/docs/V1beta1TrialSpec.md)
- [sdk/python/v1beta1/docs/V1beta1TrialTemplate.md](sdk/python/v1beta1/docs/V1beta1TrialTemplate.md)
- [sdk/python/v1beta1/kubeflow/katib/models/v1beta1_experiment_spec.py](sdk/python/v1beta1/kubeflow/katib/models/v1beta1_experiment_spec.py)
- [sdk/python/v1beta1/kubeflow/katib/models/v1beta1_suggestion_spec.py](sdk/python/v1beta1/kubeflow/katib/models/v1beta1_suggestion_spec.py)
- [sdk/python/v1beta1/kubeflow/katib/models/v1beta1_trial_spec.py](sdk/python/v1beta1/kubeflow/katib/models/v1beta1_trial_spec.py)
- [sdk/python/v1beta1/kubeflow/katib/models/v1beta1_trial_template.py](sdk/python/v1beta1/kubeflow/katib/models/v1beta1_trial_template.py)

</details>



This document describes the architecture and components of the Katib Control Plane, which is responsible for orchestrating hyperparameter tuning and neural architecture search experiments. The control plane consists of various controllers that manage the lifecycle of Katib custom resources and coordinate their interactions.

For information about the Suggestion System specifically, see [Suggestion System](#2.2).

## Overview

The Katib Control Plane implements the Kubernetes operator pattern, using custom controllers to manage custom resources for Experiments, Trials, and Suggestions. These controllers work together to create and manage machine learning experiments, from parameter generation to training job execution and results collection.

```mermaid
graph TD
    subgraph "Katib Control Plane"
        ExperimentController["Experiment Controller"] 
        TrialController["Trial Controller"]
        SuggestionController["Suggestion Controller"]
    end
    
    User([User]) -->|Creates| ExperimentCR["Experiment CR"]
    ExperimentCR -->|Watched by| ExperimentController
    
    ExperimentController -->|Creates| SuggestionCR["Suggestion CR"]
    ExperimentController -->|Creates| TrialCR["Trial CR"]
    
    SuggestionCR -->|Watched by| SuggestionController
    TrialCR -->|Watched by| TrialController
    
    SuggestionController -->|Deploys| SuggestionService["Suggestion Service"]
    SuggestionService -->|Generates parameters| ExperimentController
    
    TrialController -->|Creates| TrainingJob["Training Job"]
    TrainingJob -->|Reports metrics| TrialController
    
    TrialController -->|Updates status| TrialCR
    TrialCR -->|Status used by| ExperimentController
```

Sources:
- [pkg/controller.v1beta1/experiment/experiment_controller.go:43-53](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/experiment/experiment_controller.go)
- [pkg/controller.v1beta1/trial/trial_controller.go:54-59](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/trial/trial_controller.go)
- [pkg/controller.v1beta1/suggestion/suggestion_controller.go:47-51](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/suggestion/suggestion_controller.go)

## Controllers Architecture

The Katib Control Plane consists of three main controllers:

1. **Experiment Controller** - Manages Experiment custom resources and orchestrates the overall experiment lifecycle
2. **Trial Controller** - Manages Trial custom resources and the corresponding training jobs
3. **Suggestion Controller** - Manages Suggestion custom resources and their suggestion services

Each controller follows the Kubernetes reconciliation pattern, continuously watching for changes to its respective resources and reconciling the desired state with the actual state.

```mermaid
sequenceDiagram
    participant User
    participant K8sAPI as "Kubernetes API"
    participant ExpCtrl as "Experiment Controller"
    participant SugCtrl as "Suggestion Controller"
    participant TrialCtrl as "Trial Controller"
    participant SugSvc as "Suggestion Service"
    
    User->>K8sAPI: Create Experiment CR
    K8sAPI->>ExpCtrl: Experiment Created Event
    ExpCtrl->>K8sAPI: Create Suggestion CR
    K8sAPI->>SugCtrl: Suggestion Created Event
    SugCtrl->>K8sAPI: Deploy Suggestion Service
    
    ExpCtrl->>SugSvc: Request Trial Parameters
    SugSvc-->>ExpCtrl: Return Parameters
    
    ExpCtrl->>K8sAPI: Create Trial CR
    K8sAPI->>TrialCtrl: Trial Created Event
    TrialCtrl->>K8sAPI: Create Training Job
    
    Note over TrialCtrl,K8sAPI: Wait for Job completion
    
    K8sAPI->>TrialCtrl: Job Status Updated
    TrialCtrl->>K8sAPI: Update Trial Status
    K8sAPI->>ExpCtrl: Trial Status Updated
    
    loop Until Max Trials Reached or Objective Met
        ExpCtrl->>SugSvc: Request New Parameters
        SugSvc-->>ExpCtrl: Return New Parameters
        ExpCtrl->>K8sAPI: Create New Trial CR
        K8sAPI->>TrialCtrl: Trial Created Event
    end
    
    ExpCtrl->>K8sAPI: Update Experiment Status to Completed
```

Sources:
- [pkg/controller.v1beta1/experiment/experiment_controller.go:148-259](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/experiment/experiment_controller.go)
- [pkg/controller.v1beta1/trial/trial_controller.go:154-218](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/trial/trial_controller.go)
- [pkg/controller.v1beta1/suggestion/suggestion_controller.go:126-190](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/suggestion/suggestion_controller.go)

## Controller Implementation Details

### Experiment Controller

The Experiment Controller is the primary controller in the Katib Control Plane. It manages the lifecycle of Experiment custom resources and orchestrates the creation of Suggestion and Trial resources.

#### Key Responsibilities:

1. Create and manage Suggestion resources for an Experiment
2. Create and manage Trial resources based on Suggestion results
3. Track Experiment progress and update its status
4. Implement experiment completion logic (max trials, objective goal)

#### Reconciliation Flow:

```mermaid
flowchart TD
    A["Reconcile Request"] --> B["Get Experiment"]
    B --> C{"Is Experiment\nCompleted?"}
    
    C -->|"Yes"| D{"Is Resume\nPolicy?"}
    D -->|"FromVolume/LongRunning"| E["Retain Suggestion"]
    D -->|"Never"| F["Cleanup Suggestion"]
    
    C -->|"No"| G["Reconcile Experiment"]
    G --> H["Update Experiment Status"]
    H --> I["Reconcile Trials"]
    I --> J{"Need more\nTrials?"}
    J -->|"Yes"| K["Reconcile Suggestions"]
    K --> L["Create Trials with\nSuggested Parameters"]
    
    J -->|"No"| M["Check for\nCompletion"]
    M --> N{"Experiment\nCompleted?"}
    N -->|"Yes"| O["Mark Experiment\nSucceeded/Failed"]
    N -->|"No"| P["Continue Reconciling"]
```

Sources:
- [pkg/controller.v1beta1/experiment/experiment_controller.go:164-259](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/experiment/experiment_controller.go)
- [pkg/controller.v1beta1/experiment/experiment_controller.go:285-342](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/experiment/experiment_controller.go)
- [pkg/controller.v1beta1/experiment/experiment_controller.go:457-505](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/experiment/experiment_controller.go)

### Trial Controller

The Trial Controller manages Trial custom resources and the corresponding training jobs. It creates the actual training jobs (e.g., Kubernetes Job, TFJob, PyTorchJob) based on the Trial specification and collects metrics from these jobs.

#### Key Responsibilities:

1. Create and manage training jobs for Trials
2. Monitor job status and update Trial status accordingly
3. Collect metrics from completed jobs
4. Clean up resources when Trials are completed or deleted

#### Reconciliation Flow:

```mermaid
flowchart TD
    A["Reconcile Request"] --> B["Get Trial"]
    B --> C{"Is Trial\nCreated?"}
    
    C -->|"No"| D["Mark Trial Created"]
    
    C -->|"Yes"| E["Reconcile Trial"]
    E --> F["Get Desired Job Spec"]
    F --> G["Reconcile Job"]
    G --> H{"Job Already\nExists?"}
    
    H -->|"No"| I["Create Job"]
    
    H -->|"Yes"| J{"Trial\nCompleted?"}
    J -->|"Yes"| K["Delete Job\nIf RetainRun=false"]
    
    J -->|"No"| L["Get Job Status"]
    L --> M["Update Trial\nObservation"]
    M --> N["Update Trial\nStatus Condition"]
```

Sources:
- [pkg/controller.v1beta1/trial/trial_controller.go:154-218](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/trial/trial_controller.go)
- [pkg/controller.v1beta1/trial/trial_controller.go:220-275](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/trial/trial_controller.go)
- [pkg/controller.v1beta1/trial/trial_controller.go:277-338](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/trial/trial_controller.go)

### Suggestion Controller

The Suggestion Controller manages Suggestion custom resources and their corresponding suggestion services. It deploys and manages the suggestion service that implements the specific algorithm for generating parameter suggestions.

#### Key Responsibilities:

1. Deploy suggestion service for a Suggestion resource
2. Set up necessary resources (Service, Deployment, PVC, RBAC) for suggestion service
3. Monitor suggestion service status
4. Clean up resources when Suggestions are completed or deleted

#### Reconciliation Flow:

```mermaid
flowchart TD
    A["Reconcile Request"] --> B["Get Suggestion"]
    B --> C{"Is Suggestion\nSucceeded?"}
    
    C -->|"Yes"| D["Delete Deployment\nand Service"]
    
    C -->|"No"| E{"Is Suggestion\nCreated?"}
    E -->|"No"| F["Mark Suggestion Created"]
    
    E -->|"Yes"| G["Reconcile Suggestion"]
    G --> H["Create Volume\nIf ResumePolicy=FromVolume"]
    H --> I["Create Service"]
    I --> J["Create RBAC\nIf EarlyStopping Enabled"]
    J --> K["Create Deployment"]
    K --> L["Check Deployment\nReady Status"]
    L --> M{"Deployment\nReady?"}
    
    M -->|"No"| N["Mark Deployment\nNot Ready"]
    
    M -->|"Yes"| O["Mark Deployment Ready"]
    O --> P["Validate Settings"]
    P --> Q["Sync Assignments"]
    Q --> R["Mark Suggestion Running"]
```

Sources:
- [pkg/controller.v1beta1/suggestion/suggestion_controller.go:136-190](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/suggestion/suggestion_controller.go)
- [pkg/controller.v1beta1/suggestion/suggestion_controller.go:193-337](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/suggestion/suggestion_controller.go)
- [pkg/controller.v1beta1/suggestion/suggestion_controller_util.go:31-57](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/suggestion/suggestion_controller_util.go)

## Custom Resource Management

The controllers manage the lifecycle of their respective custom resources. Each resource has a status field that reflects its current state through conditions.

### Experiment Resource Status Management

```
Experiment
├── Status
│   ├── Conditions (Created, Running, Succeeded, Failed)
│   ├── Trials (Total, Running, Succeeded, Failed)
│   ├── CurrentOptimalTrial
│   └── StartTime/CompletionTime
```

The Experiment Controller updates the Experiment status with trial statistics, current optimal trial, and experiment conditions based on trial results and experiment progress.

### Trial Resource Status Management

```
Trial
├── Status
│   ├── Conditions (Created, Running, Succeeded, Failed, MetricsUnavailable)
│   ├── Observation (Metrics)
│   └── StartTime/CompletionTime
```

The Trial Controller updates the Trial status based on the training job status and collected metrics. It sets appropriate conditions and populates the Observation field with metrics from the training job.

### Suggestion Resource Status Management

```
Suggestion
├── Status
│   ├── Conditions (Created, DeploymentReady, Running, Succeeded, Failed)
│   ├── Suggestions (generated parameter assignments)
│   └── StartTime/CompletionTime
```

The Suggestion Controller updates the Suggestion status based on the suggestion service deployment status and operation results. It maintains a list of generated suggestions in the status.

Sources:
- [pkg/apis/controller/experiments/v1beta1/experiment_types.go:65-141](https://github.com/kubeflow/katib/blob/master/pkg/apis/controller/experiments/v1beta1/experiment_types.go)
- [pkg/apis/controller/trials/v1beta1/trial_types.go:73-97](https://github.com/kubeflow/katib/blob/master/pkg/apis/controller/trials/v1beta1/trial_types.go)
- [pkg/apis/controller/suggestions/v1beta1/suggestion_types.go:44-80](https://github.com/kubeflow/katib/blob/master/pkg/apis/controller/suggestions/v1beta1/suggestion_types.go)

## Controller Interaction

The controllers in the Control Plane interact through Kubernetes events and resource updates. Here's a table summarizing the key interactions:

| Controller | Watches | Creates/Updates | Purpose |
|------------|---------|-----------------|---------|
| Experiment Controller | Experiment CR<br>Trial CR<br>Suggestion CR | Suggestion CR<br>Trial CR | Orchestrates experiment lifecycle<br>Creates trials based on suggestions |
| Trial Controller | Trial CR<br>Training Job | Training Job<br>Trial Status | Creates and monitors training jobs<br>Updates trial status with metrics |
| Suggestion Controller | Suggestion CR<br>Deployment<br>Service | Deployment<br>Service<br>PVC<br>RBAC<br>Suggestion Status | Deploys suggestion service<br>Updates suggestion status with results |

The controllers follow the Kubernetes owner reference pattern to establish relationships between resources, enabling cascading deletion and event propagation.

Sources:
- [pkg/controller.v1beta1/experiment/experiment_controller.go:105-146](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/experiment/experiment_controller.go)
- [pkg/controller.v1beta1/trial/trial_controller.go:84-137](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/trial/trial_controller.go)
- [pkg/controller.v1beta1/suggestion/suggestion_controller.go:83-112](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/suggestion/suggestion_controller.go)

## Resume Policies

Katib's Control Plane supports different resume policies for experiments, which determine how experiments can be resumed after completion or termination:

1. **NeverResume** - Suggestion service is deleted after experiment completion and cannot be resumed
2. **LongRunning** - Suggestion service remains running and can be resumed at any time
3. **FromVolume** - Suggestion data is persisted to a volume, service is deleted, but can be recreated with saved state

```mermaid
graph TD
    E["Experiment\nCompleted"] --> RP{"Resume\nPolicy?"}
    
    RP -->|"NeverResume"| NR["Delete Suggestion\nResources"]
    RP -->|"LongRunning"| LR["Keep Suggestion\nRunning"]
    RP -->|"FromVolume"| FV["Delete Suggestion\nDeployment but\nKeep Volume"]
    
    LR --> Restart["Can Restart\nImmediately"]
    FV --> Recreate["Can Recreate\nSuggestion From\nSaved State"]
    NR --> NoRestart["Cannot\nRestart"]
```

Sources:
- [pkg/apis/controller/experiments/v1beta1/experiment_types.go:190-203](https://github.com/kubeflow/katib/blob/master/pkg/apis/controller/experiments/v1beta1/experiment_types.go)
- [pkg/controller.v1beta1/experiment/experiment_controller.go:191-224](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/experiment/experiment_controller.go)

## Metrics Collection

The Trial Controller is responsible for collecting metrics from training jobs through various collectors:

1. **StdOut Collector** - Collects metrics from standard output of training jobs
2. **File Collector** - Collects metrics from files written by training jobs
3. **TFEvent Collector** - Collects metrics from TensorFlow event files
4. **Prometheus Collector** - Collects metrics from Prometheus endpoints
5. **Custom Collector** - Uses custom container for metrics collection
6. **Push Collector** - Receives metrics directly pushed from training jobs

The collected metrics are stored in the Trial status and used by the Experiment Controller to update experiment progress and determine optimal trials.

Sources:
- [pkg/apis/controller/common/v1beta1/common_types.go:215-237](https://github.com/kubeflow/katib/blob/master/pkg/apis/controller/common/v1beta1/common_types.go)
- [pkg/controller.v1beta1/trial/trial_controller_util.go:134-150](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/trial/trial_controller_util.go)

## Error Handling and Resilience

The Control Plane incorporates error handling and resilience mechanisms:

1. **Reconciliation Retries** - Failed reconciliations are requeued for retry
2. **Resource Not Found Handling** - Controllers handle resource deletion gracefully
3. **Status Condition Updates** - Error conditions are reflected in resource status
4. **Event Recording** - Error events are recorded for troubleshooting
5. **Metrics Unavailable Handling** - Trials can be marked as metrics unavailable if collection fails

These mechanisms ensure that the Control Plane can recover from transient errors and provide meaningful information about persistent issues.

Sources:
- [pkg/controller.v1beta1/experiment/experiment_controller.go:238-258](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/experiment/experiment_controller.go)
- [pkg/controller.v1beta1/trial/trial_controller.go:193-217](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/trial/trial_controller.go)
- [pkg/controller.v1beta1/suggestion/suggestion_controller.go:176-188](https://github.com/kubeflow/katib/blob/master/pkg/controller.v1beta1/suggestion/suggestion_controller.go)

---

# Page: Suggestion System

# Suggestion System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/earlystopping/medianstop/v1beta1/requirements.txt](cmd/earlystopping/medianstop/v1beta1/requirements.txt)
- [cmd/metricscollector/v1beta1/tfevent-metricscollector/requirements.txt](cmd/metricscollector/v1beta1/tfevent-metricscollector/requirements.txt)
- [cmd/suggestion/hyperband/v1beta1/requirements.txt](cmd/suggestion/hyperband/v1beta1/requirements.txt)
- [cmd/suggestion/hyperopt/v1beta1/requirements.txt](cmd/suggestion/hyperopt/v1beta1/requirements.txt)
- [cmd/suggestion/nas/darts/v1beta1/requirements.txt](cmd/suggestion/nas/darts/v1beta1/requirements.txt)
- [cmd/suggestion/nas/enas/v1beta1/requirements.txt](cmd/suggestion/nas/enas/v1beta1/requirements.txt)
- [cmd/suggestion/optuna/v1beta1/requirements.txt](cmd/suggestion/optuna/v1beta1/requirements.txt)
- [cmd/suggestion/pbt/v1beta1/requirements.txt](cmd/suggestion/pbt/v1beta1/requirements.txt)
- [cmd/suggestion/skopt/v1beta1/requirements.txt](cmd/suggestion/skopt/v1beta1/requirements.txt)
- [pkg/apis/manager/v1beta1/api.pb.go](pkg/apis/manager/v1beta1/api.pb.go)
- [pkg/apis/manager/v1beta1/api.proto](pkg/apis/manager/v1beta1/api.proto)
- [pkg/apis/manager/v1beta1/gen-doc/Dockerfile](pkg/apis/manager/v1beta1/gen-doc/Dockerfile)
- [pkg/apis/manager/v1beta1/gen-doc/api.md](pkg/apis/manager/v1beta1/gen-doc/api.md)
- [pkg/apis/manager/v1beta1/gen-doc/index.html](pkg/apis/manager/v1beta1/gen-doc/index.html)
- [pkg/apis/manager/v1beta1/python/api_pb2.py](pkg/apis/manager/v1beta1/python/api_pb2.py)
- [pkg/apis/manager/v1beta1/python/api_pb2.pyi](pkg/apis/manager/v1beta1/python/api_pb2.pyi)
- [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go](pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go)
- [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient_test.go](pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient_test.go)

</details>



The Suggestion System is a core component of Katib responsible for generating hyperparameter configurations or neural network architectures for trials during optimization experiments. It interfaces with various optimization algorithms to efficiently search the parameter space and recommends promising configurations based on previous trial results.

## Overview

The Suggestion System communicates between the Katib control plane and algorithm implementations through a gRPC-based architecture. It handles requests for new parameter assignments, validates algorithm settings, and integrates with early stopping mechanisms to terminate unpromising trials.

```mermaid
graph TD
    subgraph "Katib Control Plane"
        ExperimentController["Experiment Controller"]
        SuggestionController["Suggestion Controller"]
    end

    subgraph "Suggestion System"
        SuggestionCR["Suggestion CR"]
        SuggestionClient["Suggestion Client"]
        SuggestionService["Suggestion Service Pod"]
        AlgorithmImpl["Algorithm Implementation"]
    end

    subgraph "Trial System"
        Trials["Trials"]
        TrialMetrics["Trial Metrics"]
    end

    ExperimentController -->|"Creates"| SuggestionCR
    SuggestionController -->|"Reconciles"| SuggestionCR
    SuggestionController -->|"Deploys"| SuggestionService
    ExperimentController -->|"Requests<br>suggestions via"| SuggestionClient
    SuggestionClient -->|"gRPC calls"| SuggestionService
    SuggestionService -->|"Contains"| AlgorithmImpl
    ExperimentController -->|"Creates based<br>on suggestions"| Trials
    Trials -->|"Produce"| TrialMetrics
    TrialMetrics -->|"Inform next"| SuggestionService
```

Sources: 
- [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:63-70]()
- [pkg/apis/manager/v1beta1/api.proto:36-39]()

## Suggestion System Architecture

The Suggestion System consists of three main components:

1. **Suggestion Client**: Acts as an intermediary between the Katib controllers and the Suggestion Service, handling gRPC communication
2. **Suggestion Controller**: Manages the lifecycle of Suggestion custom resources and deploys the corresponding Suggestion Service
3. **Suggestion Service**: Implements the optimization algorithms and generates parameter assignments

```mermaid
classDiagram
    class SuggestionClient {
        +SyncAssignments(suggestion, experiment, trials)
        +ValidateAlgorithmSettings(suggestion, experiment)
        +ValidateEarlyStoppingSettings(suggestion, experiment)
    }
    
    class SuggestionService {
        +GetSuggestions(request) GetSuggestionsReply
        +ValidateAlgorithmSettings(request) Reply
    }
    
    class EarlyStoppingService {
        +GetEarlyStoppingRules(request) Reply
        +ValidateEarlyStoppingSettings(request) Reply
    }
    
    class Suggestion {
        +ObjectMeta metadata
        +SuggestionSpec spec
        +SuggestionStatus status
    }
    
    class SuggestionSpec {
        +Algorithm algorithm
        +EarlyStopping earlyStopping
        +Requests int
    }
    
    class AlgorithmSpec {
        +AlgorithmName string
        +AlgorithmSettings[] settings
    }
    
    SuggestionClient --> SuggestionService: gRPC calls
    SuggestionClient --> EarlyStoppingService: gRPC calls
    Suggestion -- SuggestionSpec: contains
    SuggestionSpec -- AlgorithmSpec: contains
```

Sources:
- [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:63-70]()
- [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:72-79]()
- [pkg/apis/manager/v1beta1/api.proto:36-39]()
- [pkg/apis/manager/v1beta1/api.proto:44-48]()

## Workflow

The suggestion workflow involves several steps, from creating an experiment to generating and evaluating trials:

```mermaid
sequenceDiagram
    participant User
    participant ExCtrl as Experiment Controller
    participant SugCtrl as Suggestion Controller
    participant SugClient as Suggestion Client
    participant SugSvc as Suggestion Service
    participant Trials as Trials

    User->>ExCtrl: Create Experiment
    ExCtrl->>SugCtrl: Create Suggestion CR
    SugCtrl->>SugSvc: Deploy Suggestion Service
    
    loop Until max trials or objective met
        ExCtrl->>SugClient: Call SyncAssignments
        SugClient->>SugSvc: GetSuggestions request
        SugSvc->>SugClient: Return parameter assignments
        SugClient->>ExCtrl: Return trial assignments
        ExCtrl->>Trials: Create Trials with assignments
        Trials-->>ExCtrl: Report metrics
        
        alt If Early Stopping configured
            SugClient->>SugSvc: GetEarlyStoppingRules request
            SugSvc->>SugClient: Return early stopping rules
        end
    end
```

Sources:
- [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:83-198]()

## Suggestion Client

The Suggestion Client is the interface that the Experiment Controller uses to communicate with the Suggestion Service. It has three main responsibilities:

1. Synchronizing parameter assignments from the Suggestion Service to the Suggestion custom resource
2. Validating algorithm settings
3. Validating early stopping settings

```mermaid
graph LR
    subgraph "SuggestionClient Interface"
        SyncAssignments["SyncAssignments()"]
        ValidateAlgorithm["ValidateAlgorithmSettings()"]
        ValidateEarlyStopping["ValidateEarlyStoppingSettings()"]
    end
    
    subgraph "Implementation: General"
        SyncImpl["SyncAssignments Implementation"]
        ValidateAlgoImpl["ValidateAlgorithmSettings Implementation"]
        ValidateESImpl["ValidateEarlyStoppingSettings Implementation"]
        Conversion["Data Conversion Functions"]
    end
    
    SyncAssignments --> SyncImpl
    ValidateAlgorithm --> ValidateAlgoImpl
    ValidateEarlyStopping --> ValidateESImpl
    
    SyncImpl --> Conversion
    ValidateAlgoImpl --> Conversion
    ValidateESImpl --> Conversion
```

The SuggestionClient's most important method is `SyncAssignments`, which:

1. Establishes a gRPC connection to the Suggestion Service
2. Converts the Experiment and Trial objects to the API format
3. Calls the `GetSuggestions` method on the Suggestion Service
4. Updates the Suggestion status with the returned parameter assignments
5. Optionally calls the Early Stopping service to get early stopping rules

Sources:
- [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:63-70]()
- [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:83-198]()

## gRPC API

The Suggestion System uses gRPC for communication between the Suggestion Client and the Suggestion Service. The main API methods are:

| Service | Method | Description |
|---------|--------|-------------|
| Suggestion | GetSuggestions | Gets parameter assignments for new trials |
| Suggestion | ValidateAlgorithmSettings | Validates algorithm-specific settings |
| EarlyStopping | GetEarlyStoppingRules | Gets rules for early stopping trials |
| EarlyStopping | ValidateEarlyStoppingSettings | Validates early stopping settings |

The API is defined in Protocol Buffers and generated into Go and Python code:

```mermaid
graph TD
    ApiProto["api.proto"]
    GoCode["api.pb.go"]
    PyCode["api_pb2.py"]
    
    ApiProto -->|"generates"| GoCode
    ApiProto -->|"generates"| PyCode
    
    subgraph "Go Implementation"
        SuggestionClient["SuggestionClient"]
        GoCode -->|"imported by"| SuggestionClient
    end
    
    subgraph "Python Implementation"
        AlgorithmService["Algorithm Service"]
        PyCode -->|"imported by"| AlgorithmService
    end
```

Sources:
- [pkg/apis/manager/v1beta1/api.proto:36-39]()
- [pkg/apis/manager/v1beta1/api.proto:44-48]()
- [pkg/apis/manager/v1beta1/api.pb.go]()
- [pkg/apis/manager/v1beta1/python/api_pb2.py]()

## Suggestion Request and Response

The core data structures for suggestion requests and responses are:

```mermaid
classDiagram
    class GetSuggestionsRequest {
        +Experiment experiment
        +Trial[] trials
        +int currentRequestNumber
        +int totalRequestNumber
    }
    
    class GetSuggestionsReply {
        +ParameterAssignments[] parameterAssignments
        +AlgorithmSpec algorithm
        +EarlyStoppingRule[] earlyStoppingRules
    }
    
    class ParameterAssignments {
        +ParameterAssignment[] assignments
        +string trialName
        +Map~string,string~ labels
    }
    
    class ParameterAssignment {
        +string name
        +string value
    }
    
    GetSuggestionsRequest --> "1" Experiment: contains
    GetSuggestionsRequest --> "*" Trial: contains
    GetSuggestionsReply --> "*" ParameterAssignments: contains
    ParameterAssignments --> "*" ParameterAssignment: contains
```

When the Suggestion Client calls `SyncAssignments`, it:

1. Creates a `GetSuggestionsRequest` with the experiment details and completed trials
2. Sends this request to the Suggestion Service
3. Receives a `GetSuggestionsReply` with parameter assignments for new trials
4. Updates the Suggestion custom resource's status with these assignments

Sources:
- [pkg/apis/manager/v1beta1/api.proto:307-314]()
- [pkg/apis/manager/v1beta1/api.proto:316-328]()
- [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:111-126]()

## Data Conversion

The Suggestion Client includes numerous conversion functions to transform between Kubernetes custom resources and gRPC API objects:

| Conversion Function | Purpose |
|---------------------|---------|
| ConvertExperiment | Converts Experiment CR to API Experiment |
| ConvertTrials | Converts Trial CRs to API Trials |
| convertTrialParameterAssignments | Converts Trial parameter assignments |
| convertTrialObservation | Converts Trial metrics |
| convertObjectiveType | Converts optimization direction (min/max) |
| convertAlgorithmSettings | Converts algorithm configurations |
| convertParameters | Converts parameter definitions |
| convertParameterType | Converts parameter types (int, double, etc.) |
| convertFeasibleSpace | Converts parameter search space definitions |

Sources:
- [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:297-336]()
- [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:339-381]()
- [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:474-557]()

## Algorithm Integration

Katib supports multiple suggestion algorithms, each implemented as a separate service with its specific requirements:

| Algorithm | Type | Purpose |
|-----------|------|---------|
| Random | HPO | Basic random search |
| Grid | HPO | Grid search over parameter space |
| Bayesian Optimization | HPO | Model-based optimization |
| Hyperband | HPO | Multi-fidelity optimization |
| TPE (Hyperopt) | HPO | Tree-structured Parzen Estimator |
| DARTS | NAS | Differentiable Architecture Search |
| ENAS | NAS | Efficient Neural Architecture Search |
| PBT | HPO | Population Based Training |
| SKOPT | HPO | Scikit-Optimize based methods |
| Optuna | HPO | Optuna framework algorithms |

Each algorithm service is deployed as a separate pod with its own requirements and dependencies:

```mermaid
graph TD
    SuggestionController["Suggestion Controller"]
    
    subgraph "Deployed Services"
        RandomService["Random Service"]
        BayesianService["Bayesian Service"]
        HyperbandService["Hyperband Service"]
        ENASService["ENAS Service"]
        OptunaService["Optuna Service"]
    end
    
    SuggestionController -->|"Deploys based on<br>algorithm.algorithmName"| RandomService
    SuggestionController -->|"Deploys based on<br>algorithm.algorithmName"| BayesianService
    SuggestionController -->|"Deploys based on<br>algorithm.algorithmName"| HyperbandService
    SuggestionController -->|"Deploys based on<br>algorithm.algorithmName"| ENASService
    SuggestionController -->|"Deploys based on<br>algorithm.algorithmName"| OptunaService
```

Sources:
- [cmd/suggestion/hyperband/v1beta1/requirements.txt]()
- [cmd/suggestion/hyperopt/v1beta1/requirements.txt]()
- [cmd/suggestion/optuna/v1beta1/requirements.txt]()
- [cmd/suggestion/skopt/v1beta1/requirements.txt]()
- [cmd/suggestion/pbt/v1beta1/requirements.txt]()
- [cmd/suggestion/nas/darts/v1beta1/requirements.txt]()
- [cmd/suggestion/nas/enas/v1beta1/requirements.txt]()

## Error Handling

The Suggestion Client implements robust error handling for various scenarios:

1. **Connection Errors**: When the Suggestion Service is unavailable, the client returns an error that can be retried later.
2. **Validation Errors**: Algorithm-specific validation errors are surfaced to the user.
3. **Inconsistent Responses**: If the number of parameter assignments doesn't match the request, an error is returned.
4. **Unimplemented Methods**: The client gracefully handles cases where optional validation methods aren't implemented.

The client includes special handling for gRPC status codes to distinguish between:

- Validation errors (INVALID_ARGUMENT)
- Connection issues (UNAVAILABLE)
- Unimplemented methods (UNIMPLEMENTED)

Sources:
- [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:120-127]()
- [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:226-246]()
- [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:276-294]()

## Early Stopping Integration

The Suggestion System integrates with Early Stopping mechanisms to terminate underperforming trials:

```mermaid
graph LR
    subgraph "Suggestion Client"
        SyncAssignments["SyncAssignments()"]
    end
    
    subgraph "Early Stopping Integration"
        CheckEarlyStopping["Check if early stopping is configured"]
        GetEarlyStoppingRules["Call GetEarlyStoppingRules()"]
        AppendRules["Append rules to trial assignments"]
    end
    
    SyncAssignments --> CheckEarlyStopping
    CheckEarlyStopping -->|"if configured"| GetEarlyStoppingRules
    GetEarlyStoppingRules --> AppendRules
```

When early stopping is configured in an experiment, the Suggestion Client:

1. First gets parameter assignments from the Suggestion Service
2. Then calls the Early Stopping Service to get early stopping rules
3. Attaches these rules to the trial assignments
4. Returns the combined information to the Experiment Controller

Early stopping rules specify conditions (e.g., "accuracy < 0.7") that trigger trial termination.

Sources:
- [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:130-169]()
- [pkg/apis/manager/v1beta1/api.proto:350-360]()

## Conclusion

The Suggestion System is a critical component of Katib that enables flexible integration of various optimization algorithms. Its gRPC-based architecture allows for:

1. Language-agnostic algorithm implementation (Python, Go, etc.)
2. Clear separation of concerns between the control plane and algorithm logic
3. Extensibility to support new algorithms
4. Integration with early stopping for efficient resource usage

For information about specific suggestion algorithms, see [Suggestion Algorithms](#6). For details on the metrics collection system that feeds results back to the suggestion system, see [Metrics Collection](#2.3).

---

# Page: Metrics Collection

# Metrics Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [cmd/metricscollector/v1beta1/file-metricscollector/main.go](cmd/metricscollector/v1beta1/file-metricscollector/main.go)
- [docs/presentations.md](docs/presentations.md)
- [examples/v1beta1/hp-tuning/hyperopt-distribution.yaml](examples/v1beta1/hp-tuning/hyperopt-distribution.yaml)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [hack/verify-golangci-lint.sh](hack/verify-golangci-lint.sh)
- [pkg/apis/config/v1beta1/zz_generated.deepcopy.go](pkg/apis/config/v1beta1/zz_generated.deepcopy.go)
- [pkg/apis/controller/experiments/v1beta1/experiment_defaults.go](pkg/apis/controller/experiments/v1beta1/experiment_defaults.go)
- [pkg/controller.v1beta1/consts/const.go](pkg/controller.v1beta1/consts/const.go)
- [pkg/controller.v1beta1/experiment/manifest/generator.go](pkg/controller.v1beta1/experiment/manifest/generator.go)
- [pkg/controller.v1beta1/experiment/manifest/generator_test.go](pkg/controller.v1beta1/experiment/manifest/generator_test.go)
- [pkg/controller.v1beta1/suggestion/composer/composer.go](pkg/controller.v1beta1/suggestion/composer/composer.go)
- [pkg/controller.v1beta1/suggestion/composer/composer_test.go](pkg/controller.v1beta1/suggestion/composer/composer_test.go)
- [pkg/controller.v1beta1/trial/util/job_util.go](pkg/controller.v1beta1/trial/util/job_util.go)
- [pkg/controller.v1beta1/trial/util/job_util_test.go](pkg/controller.v1beta1/trial/util/job_util_test.go)
- [pkg/metricscollector/v1beta1/common/pns.go](pkg/metricscollector/v1beta1/common/pns.go)
- [pkg/metricscollector/v1beta1/file-metricscollector/file-metricscollector.go](pkg/metricscollector/v1beta1/file-metricscollector/file-metricscollector.go)
- [pkg/metricscollector/v1beta1/file-metricscollector/file-metricscollector_test.go](pkg/metricscollector/v1beta1/file-metricscollector/file-metricscollector_test.go)
- [pkg/suggestion/v1beta1/goptuna/converter_test.go](pkg/suggestion/v1beta1/goptuna/converter_test.go)
- [pkg/suggestion/v1beta1/internal/constant.py](pkg/suggestion/v1beta1/internal/constant.py)
- [pkg/util/v1beta1/katibconfig/config.go](pkg/util/v1beta1/katibconfig/config.go)
- [pkg/webhook/v1beta1/experiment/validation_webhook.go](pkg/webhook/v1beta1/experiment/validation_webhook.go)
- [pkg/webhook/v1beta1/experiment/validator/validator.go](pkg/webhook/v1beta1/experiment/validator/validator.go)
- [pkg/webhook/v1beta1/experiment/validator/validator_test.go](pkg/webhook/v1beta1/experiment/validator/validator_test.go)
- [pkg/webhook/v1beta1/pod/inject_webhook.go](pkg/webhook/v1beta1/pod/inject_webhook.go)
- [pkg/webhook/v1beta1/pod/inject_webhook_test.go](pkg/webhook/v1beta1/pod/inject_webhook_test.go)
- [pkg/webhook/v1beta1/pod/utils.go](pkg/webhook/v1beta1/pod/utils.go)
- [test/e2e/v1beta1/hack/aws/run-e2e-experiment.go](test/e2e/v1beta1/hack/aws/run-e2e-experiment.go)

</details>



## Purpose and Scope

This document explains how Katib collects metrics from training jobs (trials) running in Kubernetes. Metrics collection is a critical component of Katib's hyperparameter tuning and neural architecture search functionality, as these metrics are used to evaluate trial performance and guide the optimization process. This document covers the metrics collection architecture, supported collector types, configuration options, and the sidecar injection mechanism that enables metrics to be collected without modifying the training code.

For information about how collected metrics are used to guide hyperparameter optimization, see [Suggestion System](#2.2).

## Architecture Overview

Katib's metrics collection system uses a sidecar container approach where a metrics collector container is injected into trial pods to collect and report metrics without requiring modifications to the training code.

```mermaid
flowchart TD
    subgraph "Trial Pod"
        Training["Training Container"]
        MC["Metrics Collector Sidecar"]
        Training -- "Generates metrics\n(logs, files, etc.)" --> MC
        MC -- "Monitors and collects" --> MetricsPath["Metrics Source\n(stdout, file, TF event)"]
        Training -- "Writes to" --> MetricsPath
    end
    
    MC -- "Reports metrics" --> DBManager["Katib DB Manager"]
    DBManager -- "Stores metrics" --> Database[(Metrics Database)]
    
    subgraph "Katib Control Plane"
        ExperimentController["Experiment Controller"]
        TrialController["Trial Controller"]
        SuggestionController["Suggestion Controller"]
    end
    
    Database -- "Provides metrics" --> SuggestionController
    TrialController -- "Creates" --> Trial["Trial CR"]
    Trial -- "Specifies" --> MCSpec["MetricsCollectorSpec"]
    MCSpec -- "Configures" --> MC
```

Sources: [pkg/webhook/v1beta1/pod/inject_webhook.go](), [pkg/metricscollector/v1beta1/common/pns.go](), [pkg/controller.v1beta1/consts/const.go]()

## Metrics Collector Types

Katib supports several types of metrics collectors to accommodate different ways that training jobs might expose metrics.

| Collector Type | Description | Use Case |
|----------------|-------------|----------|
| `StdOut` | Collects metrics from standard output of the training container | When metrics are printed to stdout |
| `File` | Collects metrics from files generated by training jobs | When metrics are written to log files |
| `TfEvent` | Collects metrics from TensorFlow event files | For TensorFlow workloads using TensorBoard |
| `Custom` | Users can define custom collection logic | For specialized metrics collection needs |
| `Push` | Metrics are pushed directly using the Katib SDK | When training code can directly report metrics |

### Collector Specification

Each collector type requires specific configuration in the `MetricsCollectorSpec` of the Trial:

```yaml
metricsCollectorSpec:
  collector:
    kind: File  # StdOut, File, TfEvent, Custom, or Push
  source:
    fileSystemPath:
      path: "/logs/metrics.log"
      format: "text"  # or "json"
    filter:
      metricsFormat:
        - "{metricName: ([\\w-]+), metricValue: (\\d+\\.\\d+)}"
```

Sources: [pkg/controller.v1beta1/consts/const.go](), [pkg/webhook/v1beta1/pod/utils.go](), [cmd/metricscollector/v1beta1/file-metricscollector/main.go]()

## Sidecar Injection Mechanism

Katib uses a Kubernetes mutating webhook to automatically inject a metrics collector sidecar container into pods belonging to Katib trials.

```mermaid
sequenceDiagram
    participant K8s as Kubernetes API
    participant Webhook as Metrics Collector Webhook
    participant Pod as Trial Pod
    participant DBMgr as Katib DB Manager
    
    Note over K8s,Webhook: Pod Creation Phase
    K8s->>Webhook: Admission Request
    Webhook->>Webhook: Check if pod belongs to Katib Trial
    Webhook->>Webhook: Get MetricsCollectorSpec from Trial
    Webhook->>Webhook: Generate sidecar container spec
    Webhook->>K8s: Admission Response with patched pod
    K8s->>Pod: Create pod with metrics collector sidecar
    
    Note over Pod,DBMgr: Metrics Collection Phase
    Pod->>Pod: Training container runs
    Pod->>Pod: Metrics collector monitors metrics source
    Pod->>Pod: Parse metrics according to configuration
    Pod->>DBMgr: Report metrics
    
    Note over Pod,K8s: Completion Phase
    Pod->>K8s: Training completes
    K8s->>Pod: Terminate pod
```

Sources: [pkg/webhook/v1beta1/pod/inject_webhook.go](), [pkg/webhook/v1beta1/pod/utils.go]()

### How Sidecar Injection Works

1. When a pod is created, the Kubernetes API server sends an admission request to the Katib webhook
2. The webhook checks if the pod belongs to a Katib trial by examining owner references
3. If it's a Katib trial pod, the webhook retrieves the Trial resource to get metrics collector configuration
4. Based on the configuration, the webhook adds a metrics collector container and necessary volumes
5. For some collector types, the webhook also modifies the primary container to redirect output
6. The patched pod specification is returned to the Kubernetes API server, which creates the pod with the sidecar

Sources: [pkg/webhook/v1beta1/pod/inject_webhook.go:77-108](), [pkg/webhook/v1beta1/pod/inject_webhook.go:131-204]()

## Metrics Collection Process

The metrics collector sidecar operates as follows:

1. The sidecar container starts alongside the training container
2. Based on the collector type, it monitors the appropriate metrics source (stdout, file, etc.)
3. When metrics are detected, they are parsed according to the defined format or regex pattern
4. Parsed metrics are validated and sent to the Katib DB Manager
5. The metrics are stored in the database for use by the suggestion algorithm

For file-based collectors, the metrics collector continuously monitors the specified file path and processes new metrics as they are written.

### Process Monitoring and Completion Detection

The metrics collector also monitors the training process to detect when it completes or fails:

```mermaid
flowchart TD
    Start["Metrics Collector Start"] --> Monitor["Monitor Training Process"]
    Monitor --> MetricsWatch["Watch for Metrics"]
    MetricsWatch --> Parse["Parse Metrics"]
    Parse --> Report["Report to DB Manager"]
    
    Monitor --> CheckProcess["Check Training Process"]
    CheckProcess -- "Process Running" --> Monitor
    CheckProcess -- "Process Completed" --> Complete["Mark Collection Complete"]
    CheckProcess -- "Process Failed" --> Failed["Mark Collection Failed"]
    
    subgraph "Early Stopping Logic"
        Report --> CheckRules["Check Early Stopping Rules"]
        CheckRules -- "Rules Triggered" --> EarlyStop["Signal Early Stopping"]
        EarlyStop --> Complete
    end
```

Sources: [cmd/metricscollector/v1beta1/file-metricscollector/main.go:146-201](), [pkg/metricscollector/v1beta1/common/pns.go]()

## Metrics File Formats and Parsing

Katib supports multiple formats for metrics collection:

### Text Format with Regex

For text-based logs, regex patterns are used to extract metrics. Example pattern:

```
{metricName: ([\\w-]+), metricValue: (\\d+\\.\\d+)}
```

This pattern extracts pairs of metric name and value from log lines that match the format.

### JSON Format

For JSON-formatted logs, the metrics collector can directly parse JSON objects containing metrics.

Example JSON format:
```json
{
  "accuracy": 0.85,
  "loss": 0.32
}
```

### File Paths and Mounting

The metrics collector needs access to the metrics files generated by the training container. This is achieved through volume mounting:

```mermaid
flowchart TD
    subgraph "Trial Pod"
        subgraph "Training Container"
            TrainingProcess["Training Process"]
            TrainingProcess --> WriteMetrics["Write Metrics"]
            WriteMetrics --> MetricsPath["Metrics File\n/logs/metrics.log"]
        end
        
        subgraph "Metrics Collector Container"
            MCProcess["Metrics Collector Process"]
            MCProcess --> ReadMetrics["Read Metrics"]
            ReadMetrics --> MetricsPath
        end
    end
    
    subgraph "Volume Mount"
        VolumeMount["Shared Volume Mount\n/logs"]
        MetricsPath --- VolumeMount
    end
```

Sources: [pkg/webhook/v1beta1/pod/utils.go:271-302](), [pkg/metricscollector/v1beta1/file-metricscollector/file-metricscollector.go]()

## Integration with Early Stopping

Metrics collectors also work with Katib's early stopping mechanism:

1. The metrics collector can be configured with early stopping rules
2. As metrics are collected, they are checked against the rules
3. If a rule is triggered (e.g., loss doesn't improve for N iterations), the collector signals for early stopping
4. This allows poorly performing trials to be terminated early, saving resources

Sources: [cmd/metricscollector/v1beta1/file-metricscollector/main.go:172-220](), [pkg/webhook/v1beta1/pod/inject_webhook.go:471-489]()

## Configuration Options

Metrics collector configuration is specified in the `MetricsCollectorSpec` section of a Trial's specification:

```yaml
metricsCollectorSpec:
  collector:
    kind: StdOut  # Collector type
  source:  # Optional source configuration
    fileSystemPath:  # For File and TfEvent collectors
      path: "/logs"
      kind: "Directory"  # or "File"
      format: "text"  # or "json" 
    filter:  # For regex-based parsing
      metricsFormat:
        - "{loss: ([0-9\\.]+)}"
        - "{accuracy: ([0-9\\.]+)}"
  # Early stopping rules
  earlyStoppingRules:
    - name: "loss"
      value: "0.5"
      comparison: "less"
      startStep: 5
```

The configuration is retrieved from a ConfigMap called `katib-config` in the Katib namespace.

Sources: [pkg/util/v1beta1/katibconfig/config.go](), [pkg/webhook/v1beta1/experiment/validator/validator.go:446-453]()

## Metrics Collection in the Trial Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Creating
    Creating --> Running: Pod created
    Running --> Running: Collecting metrics
    Running --> Succeeded: Training completes successfully
    Running --> Failed: Training fails
    Running --> EarlyStopped: Early stopping triggered
    Succeeded --> [*]
    Failed --> [*]
    EarlyStopped --> [*]
    
    state Collecting {
        [*] --> Monitoring
        Monitoring --> Monitoring: Watching metrics source
        Monitoring --> Parsing: New metrics found
        Parsing --> Reporting: Send to DB Manager
        Reporting --> Monitoring
        Monitoring --> [*]: Training completed
    }
    
    Running: Trial Running
    Running: state Collecting
```

Sources: [pkg/webhook/v1beta1/pod/inject_webhook.go](), [cmd/metricscollector/v1beta1/file-metricscollector/main.go]()

## Common Issues and Troubleshooting

### Primary Container Not Found

If the metrics collector cannot identify the primary container in the pod, it will fail to collect metrics. Ensure that the `primaryContainerName` in the Trial specification matches a container in the pod.

### Metrics Format Mismatch

If the specified regex pattern or format doesn't match the actual metrics format, the collector will not be able to parse metrics. Test your regex patterns against sample logs to ensure they correctly extract metrics.

### File Path Issues

For file-based collectors, ensure that the file path exists and is accessible to the metrics collector container. Check permissions and container mounts.

### Process Namespace Sharing

Metrics collection requires process namespace sharing to be enabled in the pod. This is automatically configured by the webhook but may be incompatible with some security policies.

Sources: [pkg/webhook/v1beta1/pod/utils.go:56-64](), [cmd/metricscollector/v1beta1/file-metricscollector/main.go:131-145]()

## Best Practices

1. **Simple Metrics Format**: Use clear and consistent formats for metrics in your training code
2. **Output Validation**: Verify that your training job outputs metrics in the expected format
3. **Resource Allocation**: Ensure the metrics collector container has sufficient resources
4. **Early Stopping**: Configure early stopping rules to save resources on poorly performing trials
5. **Monitoring**: Monitor the metrics collector logs for any parsing or collection issues

## Conclusion

Katib's metrics collection system is a flexible and powerful component that enables automated hyperparameter tuning and neural architecture search. By supporting various collector types and metrics formats, it can integrate with virtually any training framework without requiring code modifications. The sidecar injection approach maintains separation of concerns while ensuring reliable metrics collection for optimization algorithms.

---

# Page: Webhooks and Validation

# Webhooks and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/v1beta1/hp-tuning/hyperopt-distribution.yaml](examples/v1beta1/hp-tuning/hyperopt-distribution.yaml)
- [pkg/apis/controller/experiments/v1beta1/experiment_defaults.go](pkg/apis/controller/experiments/v1beta1/experiment_defaults.go)
- [pkg/controller.v1beta1/consts/const.go](pkg/controller.v1beta1/consts/const.go)
- [pkg/controller.v1beta1/experiment/manifest/generator.go](pkg/controller.v1beta1/experiment/manifest/generator.go)
- [pkg/controller.v1beta1/experiment/manifest/generator_test.go](pkg/controller.v1beta1/experiment/manifest/generator_test.go)
- [pkg/controller.v1beta1/suggestion/composer/composer.go](pkg/controller.v1beta1/suggestion/composer/composer.go)
- [pkg/controller.v1beta1/suggestion/composer/composer_test.go](pkg/controller.v1beta1/suggestion/composer/composer_test.go)
- [pkg/controller.v1beta1/trial/util/job_util.go](pkg/controller.v1beta1/trial/util/job_util.go)
- [pkg/controller.v1beta1/trial/util/job_util_test.go](pkg/controller.v1beta1/trial/util/job_util_test.go)
- [pkg/suggestion/v1beta1/goptuna/converter_test.go](pkg/suggestion/v1beta1/goptuna/converter_test.go)
- [pkg/suggestion/v1beta1/internal/constant.py](pkg/suggestion/v1beta1/internal/constant.py)
- [pkg/util/v1beta1/katibconfig/config.go](pkg/util/v1beta1/katibconfig/config.go)
- [pkg/webhook/v1beta1/experiment/validation_webhook.go](pkg/webhook/v1beta1/experiment/validation_webhook.go)
- [pkg/webhook/v1beta1/experiment/validator/validator.go](pkg/webhook/v1beta1/experiment/validator/validator.go)
- [pkg/webhook/v1beta1/experiment/validator/validator_test.go](pkg/webhook/v1beta1/experiment/validator/validator_test.go)
- [pkg/webhook/v1beta1/pod/inject_webhook.go](pkg/webhook/v1beta1/pod/inject_webhook.go)
- [pkg/webhook/v1beta1/pod/inject_webhook_test.go](pkg/webhook/v1beta1/pod/inject_webhook_test.go)
- [pkg/webhook/v1beta1/pod/utils.go](pkg/webhook/v1beta1/pod/utils.go)

</details>



Katib employs Kubernetes webhooks to ensure the validity of resources and automatically inject necessary components. This document details the webhook mechanisms used for validating experiments and mutating pods within the Katib ecosystem. These webhooks are critical for maintaining system integrity and automating infrastructure setup.

## Overview

Kubernetes webhooks are HTTP callbacks that intercept and potentially modify API requests before they're persisted to etcd. Katib implements two types of webhooks:

1. **Validating Webhooks**: These prevent invalid configurations from entering the system by validating experiment specifications.
2. **Mutating Webhooks**: These automatically modify resources, such as injecting metrics collector sidecars into trial pods.

## Webhook Architecture

The following diagram illustrates how webhooks fit into Katib's architecture:

```mermaid
flowchart TD
    subgraph "Kubernetes API Server"
        API["API Request"]
        API --> AdmissionController["Admission Controller"]
        AdmissionController --> MutateWebhook["Mutating Webhook"]
        MutatingWebhook --> ValidateWebhook["Validating Webhook"]
        ValidateWebhook --> Persist["Persist to etcd"]
    end
    
    subgraph "Katib Webhook Server"
        WebhookServer["Webhook Server"]
        WebhookServer --> ExpValidator["ExperimentValidator"]
        WebhookServer --> SidecarInjector["SidecarInjector"]
        
        ExpValidator --> |"Uses"| DefaultValidator["DefaultValidator"]
        DefaultValidator --> |"Uses"| ManifestGenerator["Manifest Generator"]
    end
    
    MutateWebhook -.-> |"HTTP Call"| SidecarInjector
    ValidateWebhook -.-> |"HTTP Call"| ExpValidator
```

Sources: [pkg/webhook/v1beta1/experiment/validation_webhook.go:39-130](). [pkg/webhook/v1beta1/pod/inject_webhook.go:57-108]()

## Experiment Validation Webhook

The Experiment Validation Webhook intercepts and validates Experiment resources before they're saved to the Kubernetes API server. 

### Workflow

```mermaid
sequenceDiagram
    participant K8s as Kubernetes API Server
    participant WebhookSvr as Katib Webhook Server
    participant ExpValidator as ExperimentValidator
    participant DefaultValidator as DefaultValidator
    participant Client as Client

    K8s->>WebhookSvr: Admission Request
    WebhookSvr->>ExpValidator: Handle(req)
    ExpValidator->>ExpValidator: Decode experiment
    ExpValidator->>ExpValidator: Check namespace labels
    ExpValidator->>DefaultValidator: ValidateExperiment(inst, oldInst)
    DefaultValidator->>DefaultValidator: validateObjective()
    DefaultValidator->>DefaultValidator: validateAlgorithm()
    DefaultValidator->>DefaultValidator: validateParameters()
    DefaultValidator->>DefaultValidator: validateTrialTemplate()
    DefaultValidator->>DefaultValidator: validateMetricsCollector()
    DefaultValidator->>DefaultValidator: validateResumePolicy()
    DefaultValidator->>ExpValidator: Return validation errors
    
    alt if ResumePolicy = FromVolume
        ExpValidator->>Client: Check if PV exists
        Client->>ExpValidator: PV status
    end
    
    ExpValidator->>WebhookSvr: Admission Response
    WebhookSvr->>K8s: Allow/Deny with errors
```

Sources: [pkg/webhook/v1beta1/experiment/validation_webhook.go:59-130](). [pkg/webhook/v1beta1/experiment/validator/validator.go:79-181]()

### Validation Logic

The `DefaultValidator` performs comprehensive validation checks on Experiment resources:

1. **Metadata Validation**: Ensures experiment names follow Kubernetes naming conventions
2. **Numeric Fields Validation**: Validates that:
   - `maxFailedTrialCount` is non-negative
   - `maxTrialCount` is positive
   - `parallelTrialCount` is positive
   - `maxFailedTrialCount` ≤ `maxTrialCount`
   - `parallelTrialCount` ≤ `maxTrialCount`

3. **Objective Validation**: Ensures objective type is valid and metric names are properly configured

4. **Algorithm Validation**: Verifies the specified algorithm exists in the configuration

5. **Parameters Validation**: Validates parameter specifications including:
   - Parameter types (INT, DOUBLE, CATEGORICAL, DISCRETE)
   - Feasible space definitions
   - Distribution types (UNIFORM, LOG_UNIFORM, NORMAL, LOG_NORMAL)

6. **Trial Template Validation**: Validates that:
   - Primary container name is specified
   - Success and failure conditions are defined
   - Trial parameters exist and reference valid experiment parameters
   - Job template can be parsed correctly

7. **Metrics Collector Validation**: Verifies metrics collector configuration based on collector kind

Sources: [pkg/webhook/v1beta1/experiment/validator/validator.go:183-574](). [pkg/controller.v1beta1/consts/const.go:133-138]()

## Pod Mutation Webhook

The Pod Mutation Webhook automatically injects metrics collector sidecars into trial pods. This eliminates the need for users to manually configure metrics collection.

### Workflow

```mermaid
sequenceDiagram
    participant K8s as Kubernetes API Server
    participant WebhookSvr as Katib Webhook Server
    participant SidecarInjector as SidecarInjector
    participant Client as Client

    K8s->>WebhookSvr: Admission Request
    WebhookSvr->>SidecarInjector: Handle(req)
    SidecarInjector->>SidecarInjector: Decode pod
    
    SidecarInjector->>SidecarInjector: MutationRequired(pod)
    SidecarInjector->>Client: getKatibJob(pod)
    Client->>SidecarInjector: Trial information
    
    alt if mutation required
        SidecarInjector->>SidecarInjector: Mutate(pod)
        SidecarInjector->>SidecarInjector: mutatePodMetadata()
        SidecarInjector->>SidecarInjector: mutatePodEnv()
        
        alt if not PushCollector
            SidecarInjector->>SidecarInjector: getMetricsCollectorContainer()
            SidecarInjector->>SidecarInjector: mutateSuggestionVolume()
            SidecarInjector->>SidecarInjector: mutateMetricsCollectorVolume()
            
            alt if needWrapWorkerContainer
                SidecarInjector->>SidecarInjector: wrapWorkerContainer()
            end
        end
    end
    
    SidecarInjector->>WebhookSvr: Patched Pod
    WebhookSvr->>K8s: Admission Response with patch
```

Sources: [pkg/webhook/v1beta1/pod/inject_webhook.go:77-204](). [pkg/webhook/v1beta1/pod/utils.go:155-197]()

### Sidecar Injection Logic

The `SidecarInjector` determines if a pod needs mutation by checking if it belongs to a Katib trial:

1. **Job Ownership Verification**: Traces the pod's owner references to find if it belongs to a Katib trial
2. **Metadata Mutation**: Adds Katib trial labels to the pod
3. **Container Environment Variables**: Injects necessary environment variables like `KATIB_TRIAL_NAME`
4. **Primary Pod Selection**: Only mutates the primary pod based on labels (if configured)
5. **Metrics Collector Container**: Adds a metrics collector sidecar with appropriate arguments
6. **Volume Mounting**: Sets up shared volumes between containers for metrics collection
7. **Command Wrapping**: Modifies the primary container's command to redirect output for metrics collection

The sidecar container's configuration is determined based on the metrics collector kind specified in the trial:

| Collector Kind | Sidecar Container Name | Wraps Worker | Description |
|----------------|------------------------|--------------|-------------|
| StdOutCollector | metrics-logger-and-collector | Yes | Collects metrics from stdout/stderr |
| FileCollector | metrics-collector | Yes | Collects metrics from a file |
| TfEventCollector | metrics-collector | No | Collects metrics from TensorFlow event files |
| PrometheusMetricCollector | metrics-collector | No | Scrapes metrics from a Prometheus endpoint |
| CustomCollector | metrics-collector | No | Uses custom metrics collection logic |
| PushCollector | None | No | Metrics are pushed directly to DB |

Sources: [pkg/webhook/v1beta1/pod/utils.go:144-153](). [pkg/webhook/v1beta1/pod/inject_webhook.go:206-233]()

## Distribution-based Hyperparameter Optimization Support

Katib's validation webhooks also support advanced hyperparameter distributions through parameter distribution validation:

```mermaid
flowchart TD
    subgraph "Parameter Distribution Types"
        UNIFORM["UNIFORM Distribution"]
        LOG_UNIFORM["LOG_UNIFORM Distribution"]
        NORMAL["NORMAL Distribution"]
        LOG_NORMAL["LOG_NORMAL Distribution"]
    end
    
    subgraph "Validation Process"
        Validator["Validator"]
        Validator --> |"Validates"| DistributionCheck["Distribution Check"]
        DistributionCheck --> ValidDistribution{Is valid distribution?}
        ValidDistribution -->|Yes| SetDefaults["Set default if empty"]
        ValidDistribution -->|No| RejectExperiment["Reject Experiment"]
    end
    
    UNIFORM --- ValidDistribution
    LOG_UNIFORM --- ValidDistribution
    NORMAL --- ValidDistribution
    LOG_NORMAL --- ValidDistribution
```

Sources: [pkg/webhook/v1beta1/experiment/validator/validator.go:254-303](). [pkg/apis/controller/experiments/v1beta1/experiment_defaults.go:181-187](), [examples/v1beta1/hp-tuning/hyperopt-distribution.yaml:18-42]()

## HTTPS Webhook Registration 

For Kubernetes to call these webhooks securely, they must be registered with proper TLS certificates. Katib webhooks use certificates stored at the path defined by `CertDir` constant (default: `/tmp/cert`).

The webhook server handles both the experiment validation webhook and the pod mutation webhook, routing requests to the appropriate handler based on the webhook path.

Sources: [pkg/controller.v1beta1/consts/const.go:50-50]()

## Relationship to Other Katib Components

The validation and mutation webhooks interact closely with other Katib components:

```mermaid
flowchart TD
    subgraph "Experiment Controller"
        ExpController["Experiment Controller"]
        ExpController --> |"Creates"| Trials["Trials"]
    end
    
    subgraph "Webhooks"
        ExpValidator["Experiment Validator"]
        PodInjector["Pod Sidecar Injector"]
    end
    
    subgraph "Trial Controller"
        TrialController["Trial Controller"]
        TrialController --> |"Creates"| Jobs["Training Jobs"]
    end
    
    User --> |"Creates"| Experiment["Experiment"]
    Experiment --> ExpValidator
    ExpValidator --> |"Validates"| Experiment
    
    Jobs --> |"Create"| Pods["Training Pods"]
    Pods --> PodInjector
    PodInjector --> |"Injects metrics collector"| Pods
    
    ExpValidator --> |"Uses"| ManifestGenerator["Manifest Generator"]
    ManifestGenerator --> |"Fetches"| ConfigMap["Katib ConfigMap"]
```

Sources: [pkg/webhook/v1beta1/experiment/validation_webhook.go:39-58](). [pkg/webhook/v1beta1/pod/inject_webhook.go:57-75](), [pkg/controller.v1beta1/experiment/manifest/generator.go:46-54]()

## Conclusion

Webhooks are a critical part of Katib's architecture, providing validation and automatic resource modification capabilities. The experiment validation webhook ensures that only valid experiments are persisted, while the pod mutation webhook automates the setup of metrics collection infrastructure.

These webhooks help maintain system integrity and simplify the user experience by enforcing validation rules and automating infrastructure setup, allowing users to focus on defining their hyperparameter tuning experiments rather than worrying about the underlying infrastructure.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hack/violation_exception_v1beta1.list](hack/violation_exception_v1beta1.list)
- [pkg/apis/controller/common/v1beta1/common_types.go](pkg/apis/controller/common/v1beta1/common_types.go)
- [pkg/apis/controller/experiments/v1beta1/experiment_types.go](pkg/apis/controller/experiments/v1beta1/experiment_types.go)
- [pkg/apis/controller/suggestions/v1beta1/suggestion_types.go](pkg/apis/controller/suggestions/v1beta1/suggestion_types.go)
- [pkg/apis/controller/trials/v1beta1/trial_types.go](pkg/apis/controller/trials/v1beta1/trial_types.go)
- [pkg/apis/v1beta1/swagger.json](pkg/apis/v1beta1/swagger.json)
- [sdk/python/v1beta1/docs/V1beta1ExperimentSpec.md](sdk/python/v1beta1/docs/V1beta1ExperimentSpec.md)
- [sdk/python/v1beta1/docs/V1beta1SuggestionSpec.md](sdk/python/v1beta1/docs/V1beta1SuggestionSpec.md)
- [sdk/python/v1beta1/docs/V1beta1TrialSpec.md](sdk/python/v1beta1/docs/V1beta1TrialSpec.md)
- [sdk/python/v1beta1/docs/V1beta1TrialTemplate.md](sdk/python/v1beta1/docs/V1beta1TrialTemplate.md)
- [sdk/python/v1beta1/kubeflow/katib/models/v1beta1_experiment_spec.py](sdk/python/v1beta1/kubeflow/katib/models/v1beta1_experiment_spec.py)
- [sdk/python/v1beta1/kubeflow/katib/models/v1beta1_suggestion_spec.py](sdk/python/v1beta1/kubeflow/katib/models/v1beta1_suggestion_spec.py)
- [sdk/python/v1beta1/kubeflow/katib/models/v1beta1_trial_spec.py](sdk/python/v1beta1/kubeflow/katib/models/v1beta1_trial_spec.py)
- [sdk/python/v1beta1/kubeflow/katib/models/v1beta1_trial_template.py](sdk/python/v1beta1/kubeflow/katib/models/v1beta1_trial_template.py)

</details>



This page provides a comprehensive reference for Katib's API, which is implemented using Kubernetes Custom Resources (CRs). The Katib API enables users to define and manage hyperparameter tuning and neural architecture search experiments through Kubernetes native interfaces. For information on how to use the Python SDK to interact with these APIs, see [Python SDK](#4).

## API Overview

Katib's API consists of three primary custom resources:

1. **Experiment** - Defines a hyperparameter tuning or neural architecture search experiment
2. **Trial** - Represents a single training run with specific hyperparameter values
3. **Suggestion** - Manages parameter suggestions for trials

All Katib resources follow standard Kubernetes patterns with:
- Metadata (name, namespace, labels, annotations)
- Spec (desired state) and Status (current state)
- Condition-based status reporting

### API Versioning

The current stable API version is `v1beta1`, under the API group `kubeflow.org`.

## API Resource Relationship

The following diagram illustrates how the primary Katib API resources relate to each other:

```mermaid
graph TD
    User["User"] -->|creates| Experiment["Experiment CR"]
    Experiment -->|creates| Suggestion["Suggestion CR"]
    Experiment -->|creates based on suggestions| Trial["Trial CR"]
    Suggestion -->|provides parameters for| Trial
    Trial -->|reports metrics to| Experiment
    Metrics["Metrics Collection"] -->|influences| Suggestion
    Trial -->|creates| Job["Training Job"]
    Job -->|produces| Metrics
```

Sources: [pkg/apis/controller/experiments/v1beta1/experiment_types.go:27-363]()), [pkg/apis/controller/trials/v1beta1/trial_types.go:26-159](), [pkg/apis/controller/suggestions/v1beta1/suggestion_types.go:28-160]()

## Experiment API

The Experiment resource is the primary entry point for Katib. It defines the hyperparameter tuning or neural architecture search task, including parameter search space, objective metrics, and algorithm configurations.

### Experiment Structure

```mermaid
classDiagram
    class Experiment {
        +metadata: ObjectMeta
        +spec: ExperimentSpec
        +status: ExperimentStatus
    }
    
    class ExperimentSpec {
        +parameters: ParameterSpec[]
        +objective: ObjectiveSpec
        +algorithm: AlgorithmSpec
        +earlyStopping: EarlyStoppingSpec
        +trialTemplate: TrialTemplate
        +parallelTrialCount: int
        +maxTrialCount: int
        +maxFailedTrialCount: int
        +metricsCollectorSpec: MetricsCollectorSpec
        +nasConfig: NasConfig
        +resumePolicy: ResumePolicyType
    }
    
    class ExperimentStatus {
        +startTime: Time
        +completionTime: Time
        +lastReconcileTime: Time
        +conditions: ExperimentCondition[]
        +currentOptimalTrial: OptimalTrial
        +trials: int
        +trialsRunning: int
        +trialsPending: int
        +trialsSucceeded: int
        +trialsFailed: int
    }
    
    Experiment "1" *-- "1" ExperimentSpec
    Experiment "1" *-- "1" ExperimentStatus
```

Sources: [pkg/apis/controller/experiments/v1beta1/experiment_types.go:27-63](), [pkg/apis/controller/experiments/v1beta1/experiment_types.go:65-141](), [pkg/apis/controller/experiments/v1beta1/experiment_types.go:311-320]()

### ExperimentSpec Fields

| Field | Type | Description |
|-------|------|-------------|
| parameters | ParameterSpec[] | List of hyperparameter configurations to tune |
| objective | ObjectiveSpec | Defines the optimization objective (metric to optimize) |
| algorithm | AlgorithmSpec | Specifies the suggestion algorithm to use |
| earlyStopping | EarlyStoppingSpec | Defines the early stopping algorithm |
| trialTemplate | TrialTemplate | Template for creating trial jobs |
| parallelTrialCount | int | How many trials can run in parallel (default: 3) |
| maxTrialCount | int | Max completed trials before experiment succeeds |
| maxFailedTrialCount | int | Max failed trials before experiment fails |
| metricsCollectorSpec | MetricsCollectorSpec | Specifies how metrics are collected |
| nasConfig | NasConfig | Configuration for neural architecture search |
| resumePolicy | ResumePolicyType | Policy for resuming experiments |

Sources: [pkg/apis/controller/experiments/v1beta1/experiment_types.go:27-63]()

### ExperimentStatus Fields

| Field | Type | Description |
|-------|------|-------------|
| startTime | Time | When the experiment was started |
| completionTime | Time | When the experiment was completed |
| conditions | ExperimentCondition[] | Current state conditions |
| currentOptimalTrial | OptimalTrial | Best trial found so far |
| trials | int | Total number of trials |
| trialsRunning | int | Number of running trials |
| trialsPending | int | Number of pending trials |
| trialsSucceeded | int | Number of succeeded trials |
| trialsFailed | int | Number of failed trials |
| trialsKilled | int | Number of killed trials |
| trialsEarlyStopped | int | Number of early stopped trials |

Sources: [pkg/apis/controller/experiments/v1beta1/experiment_types.go:65-141]()

### Experiment Conditions

| Condition Type | Description |
|----------------|-------------|
| Created | Experiment has been created |
| Running | Experiment is running |
| Restarting | Experiment is restarting |
| Succeeded | Experiment has succeeded |
| Failed | Experiment has failed |

Sources: [pkg/apis/controller/experiments/v1beta1/experiment_types.go:181-187]()

### Resume Policies

| Policy | Description |
|--------|-------------|
| Never | Experiment can't be resumed |
| LongRunning | Suggestion resources are always running |
| FromVolume | Suggestion data is retained in a volume |

Sources: [pkg/apis/controller/experiments/v1beta1/experiment_types.go:194-204]()

## Trial API

The Trial resource represents a single training run within an experiment, with specific hyperparameter assignments.

### Trial Structure

```mermaid
classDiagram
    class Trial {
        +metadata: ObjectMeta
        +spec: TrialSpec
        +status: TrialStatus
    }
    
    class TrialSpec {
        +objective: ObjectiveSpec
        +parameterAssignments: ParameterAssignment[]
        +earlyStoppingRules: EarlyStoppingRule[]
        +runSpec: Unstructured
        +retainRun: bool
        +metricsCollector: MetricsCollectorSpec
        +primaryPodLabels: Map~string,string~
        +primaryContainerName: string
        +successCondition: string
        +failureCondition: string
        +labels: Map~string,string~
    }
    
    class TrialStatus {
        +startTime: Time
        +completionTime: Time
        +lastReconcileTime: Time
        +conditions: TrialCondition[]
        +observation: Observation
    }
    
    Trial "1" *-- "1" TrialSpec
    Trial "1" *-- "1" TrialStatus
```

Sources: [pkg/apis/controller/trials/v1beta1/trial_types.go:26-72](), [pkg/apis/controller/trials/v1beta1/trial_types.go:73-97](), [pkg/apis/controller/trials/v1beta1/trial_types.go:140-146]()

### TrialSpec Fields

| Field | Type | Description |
|-------|------|-------------|
| objective | ObjectiveSpec | Describes the objective of the experiment |
| parameterAssignments | ParameterAssignment[] | Hyperparameter assignments for this trial |
| earlyStoppingRules | EarlyStoppingRule[] | Rules for early stopping this trial |
| runSpec | Unstructured | The actual training job specification |
| retainRun | bool | Whether to retain the job after completion |
| metricsCollector | MetricsCollectorSpec | How metrics will be collected |
| primaryPodLabels | Map<string,string> | Labels for pods to be monitored |
| primaryContainerName | string | Main container where training happens |
| successCondition | string | GJSON condition for determining success |
| failureCondition | string | GJSON condition for determining failure |
| labels | Map<string,string> | Additional metadata labels |

Sources: [pkg/apis/controller/trials/v1beta1/trial_types.go:26-72]()

### TrialStatus Fields

| Field | Type | Description |
|-------|------|-------------|
| startTime | Time | When the trial was started |
| completionTime | Time | When the trial was completed |
| lastReconcileTime | Time | Last time the trial was reconciled |
| conditions | TrialCondition[] | Current state conditions |
| observation | Observation | Results and metrics from the trial |

Sources: [pkg/apis/controller/trials/v1beta1/trial_types.go:73-97]()

### Trial Conditions

| Condition Type | Description |
|----------------|-------------|
| Created | Trial has been created |
| Running | Trial is running |
| Succeeded | Trial has succeeded |
| Killed | Trial was killed |
| Failed | Trial has failed |
| MetricsUnavailable | Trial metrics are unavailable |
| EarlyStopped | Trial was early stopped |

Sources: [pkg/apis/controller/trials/v1beta1/trial_types.go:125-132]()

## Suggestion API

The Suggestion resource is responsible for generating hyperparameter configurations for trials.

### Suggestion Structure

```mermaid
classDiagram
    class Suggestion {
        +metadata: ObjectMeta
        +spec: SuggestionSpec
        +status: SuggestionStatus
    }
    
    class SuggestionSpec {
        +algorithm: AlgorithmSpec
        +earlyStopping: EarlyStoppingSpec
        +requests: int
        +resumePolicy: ResumePolicyType
    }
    
    class SuggestionStatus {
        +algorithmSettings: AlgorithmSetting[]
        +suggestionCount: int
        +suggestions: TrialAssignment[]
        +startTime: Time
        +completionTime: Time
        +lastReconcileTime: Time
        +conditions: SuggestionCondition[]
    }
    
    Suggestion "1" *-- "1" SuggestionSpec
    Suggestion "1" *-- "1" SuggestionStatus
```

Sources: [pkg/apis/controller/suggestions/v1beta1/suggestion_types.go:28-42](), [pkg/apis/controller/suggestions/v1beta1/suggestion_types.go:44-79](), [pkg/apis/controller/suggestions/v1beta1/suggestion_types.go:141-147]()

### SuggestionSpec Fields

| Field | Type | Description |
|-------|------|-------------|
| algorithm | AlgorithmSpec | Algorithm used to generate suggestions |
| earlyStopping | EarlyStoppingSpec | Early stopping algorithm configuration |
| requests | int | Number of suggestions to generate |
| resumePolicy | ResumePolicyType | Policy for resuming suggestions |

Sources: [pkg/apis/controller/suggestions/v1beta1/suggestion_types.go:28-42]()

### SuggestionStatus Fields

| Field | Type | Description |
|-------|------|-------------|
| algorithmSettings | AlgorithmSetting[] | Updated algorithm settings |
| suggestionCount | int | Number of suggestion results |
| suggestions | TrialAssignment[] | Generated trial assignments |
| startTime | Time | When the suggestion was started |
| completionTime | Time | When the suggestion was completed |
| lastReconcileTime | Time | Last time the suggestion was reconciled |
| conditions | SuggestionCondition[] | Current state conditions |

Sources: [pkg/apis/controller/suggestions/v1beta1/suggestion_types.go:44-79]()

### Suggestion Conditions

| Condition Type | Description |
|----------------|-------------|
| Created | Suggestion has been created |
| DeploymentReady | Suggestion deployment is ready |
| Running | Suggestion is running |
| Succeeded | Suggestion has succeeded |
| Failed | Suggestion has failed |

Sources: [pkg/apis/controller/suggestions/v1beta1/suggestion_types.go:128-133]()

## Common API Components

Several API components are used across multiple resources.

### ObjectiveSpec

Defines the goal of the optimization process.

```mermaid
classDiagram
    class ObjectiveSpec {
        +type: ObjectiveType
        +goal: float
        +objectiveMetricName: string
        +additionalMetricNames: string[]
        +metricStrategies: MetricStrategy[]
    }
```

| Field | Type | Description |
|-------|------|-------------|
| type | ObjectiveType | minimize or maximize |
| goal | float | Target value to reach (optional) |
| objectiveMetricName | string | Primary metric to optimize |
| additionalMetricNames | string[] | Other metrics to collect |
| metricStrategies | MetricStrategy[] | How to extract metric values |

Sources: [pkg/apis/controller/common/v1beta1/common_types.go:97-120]()

### AlgorithmSpec

Defines the algorithm configuration for hyperparameter tuning or neural architecture search.

```mermaid
classDiagram
    class AlgorithmSpec {
        +algorithmName: string
        +algorithmSettings: AlgorithmSetting[]
    }
```

| Field | Type | Description |
|-------|------|-------------|
| algorithmName | string | Name of the algorithm |
| algorithmSettings | AlgorithmSetting[] | Key-value configuration pairs |

Sources: [pkg/apis/controller/common/v1beta1/common_types.go:23-33]()

### ParameterSpec

Defines a hyperparameter to be tuned.

```mermaid
classDiagram
    class ParameterSpec {
        +name: string
        +parameterType: ParameterType
        +feasibleSpace: FeasibleSpace
    }
    
    class FeasibleSpace {
        +max: string
        +min: string
        +list: string[]
        +step: string
        +distribution: Distribution
    }
```

| Field | Type | Description |
|-------|------|-------------|
| name | string | Parameter name |
| parameterType | ParameterType | int, double, categorical, discrete |
| feasibleSpace | FeasibleSpace | Range of possible values |

Sources: [pkg/apis/controller/experiments/v1beta1/experiment_types.go:206-210](), [pkg/apis/controller/experiments/v1beta1/experiment_types.go:222-230]()

### MetricsCollectorSpec

Defines how metrics are collected from training jobs.

```mermaid
classDiagram
    class MetricsCollectorSpec {
        +source: SourceSpec
        +collector: CollectorSpec
    }
    
    class SourceSpec {
        +httpGet: HTTPGetAction
        +fileSystemPath: FileSystemPath
        +filter: FilterSpec
    }
    
    class CollectorSpec {
        +kind: CollectorKind
        +customCollector: Container
    }
```

| Field | Type | Description |
|-------|------|-------------|
| source | SourceSpec | Where to get metrics from |
| collector | CollectorSpec | How to collect the metrics |

Sources: [pkg/apis/controller/common/v1beta1/common_types.go:165-169](), [pkg/apis/controller/common/v1beta1/common_types.go:172-183](), [pkg/apis/controller/common/v1beta1/common_types.go:239-244]()

### TrialTemplate

Defines the template for creating trial jobs.

```mermaid
classDiagram
    class TrialTemplate {
        +retain: bool
        +trialParameters: TrialParameterSpec[]
        +primaryPodLabels: Map~string,string~
        +primaryContainerName: string
        +successCondition: string
        +failureCondition: string
        +trialSpec: Unstructured
        +configMap: ConfigMapSource
    }
```

| Field | Type | Description |
|-------|------|-------------|
| retain | bool | Whether to retain trial resources |
| trialParameters | TrialParameterSpec[] | Parameters used in template |
| primaryPodLabels | Map<string,string> | Labels for pods to monitor |
| primaryContainerName | string | Main training container name |
| successCondition | string | GJSON condition for success |
| failureCondition | string | GJSON condition for failure |
| trialSpec | Unstructured | Job specification template |
| configMap | ConfigMapSource | ConfigMap with the template |

Sources: [pkg/apis/controller/experiments/v1beta1/experiment_types.go:242-271]()

## API Relationships and Workflow

### Typical Katib Workflow

The following sequence diagram illustrates the typical workflow when using Katib's API:

```mermaid
sequenceDiagram
    participant User
    participant ExperimentCR as Experiment CR
    participant SuggestionCR as Suggestion CR
    participant TrialCR as Trial CR
    participant TrainingJob as Training Job
    
    User->>ExperimentCR: Create Experiment
    ExperimentCR->>SuggestionCR: Create Suggestion
    SuggestionCR-->>ExperimentCR: Generate parameter assignments
    ExperimentCR->>TrialCR: Create Trial with parameters
    TrialCR->>TrainingJob: Create training job
    TrainingJob-->>TrialCR: Report metrics
    TrialCR-->>ExperimentCR: Update metrics
    ExperimentCR-->>SuggestionCR: Request more parameters
    
    loop Until max trials or goal met
        SuggestionCR-->>ExperimentCR: Generate more parameters
        ExperimentCR->>TrialCR: Create another Trial
        TrialCR->>TrainingJob: Create training job
        TrainingJob-->>TrialCR: Report metrics
        TrialCR-->>ExperimentCR: Update metrics
    end
    
    ExperimentCR-->>User: Update Experiment status
```

Sources: [pkg/apis/controller/experiments/v1beta1/experiment_types.go:311-320](), [pkg/apis/controller/trials/v1beta1/trial_types.go:140-146](), [pkg/apis/controller/suggestions/v1beta1/suggestion_types.go:141-147]()

### Condition Transitions

Each resource (Experiment, Trial, Suggestion) transitions through different conditions during its lifecycle:

1. **Experiment Conditions**:
   - Created → Running → Succeeded/Failed
   - May enter Restarting state if needed

2. **Trial Conditions**:
   - Created → Running → Succeeded/Failed/Killed/EarlyStopped/MetricsUnavailable

3. **Suggestion Conditions**:
   - Created → DeploymentReady → Running → Succeeded/Failed

The status conditions are the primary way to determine the current state of a resource.

Sources: [pkg/apis/controller/experiments/v1beta1/experiment_types.go:157-176](), [pkg/apis/controller/trials/v1beta1/trial_types.go:100-119](), [pkg/apis/controller/suggestions/v1beta1/suggestion_types.go:103-122]()

## Advanced API Features

### Neural Architecture Search

Katib supports Neural Architecture Search (NAS) through the `nasConfig` field in ExperimentSpec:

```mermaid
classDiagram
    class NasConfig {
        +graphConfig: GraphConfig
        +operations: Operation[]
    }
    
    class GraphConfig {
        +numLayers: int
        +inputSizes: int[]
        +outputSizes: int[]
    }
    
    class Operation {
        +operationType: string
        +parameters: ParameterSpec[]
    }
```

Sources: [pkg/apis/controller/experiments/v1beta1/experiment_types.go:332-358]()

### Early Stopping

Katib provides early stopping functionality to terminate unpromising trials:

```mermaid
classDiagram
    class EarlyStoppingSpec {
        +algorithmName: string
        +algorithmSettings: EarlyStoppingSetting[]
    }
    
    class EarlyStoppingRule {
        +name: string
        +value: string
        +comparison: ComparisonType
        +startStep: int
    }
```

Sources: [pkg/apis/controller/common/v1beta1/common_types.go:44-54](), [pkg/apis/controller/common/v1beta1/common_types.go:65-80]()

## API Field Types Reference

### ParameterTypes

The following parameter types are supported for hyperparameter tuning:

| Type | Description |
|------|-------------|
| int | Integer values |
| double | Floating point values |
| categorical | Values from a discrete set |
| discrete | Discrete numerical values |

Sources: [pkg/apis/controller/experiments/v1beta1/experiment_types.go:215-220]()

### ObjectiveTypes

The following objective types determine whether to minimize or maximize metrics:

| Type | Description |
|------|-------------|
| minimize | Lower values are better |
| maximize | Higher values are better |

Sources: [pkg/apis/controller/common/v1beta1/common_types.go:126-129]()

### MetricStrategies

Metrics can be extracted using the following strategies:

| Strategy | Description |
|----------|-------------|
| min | Use minimum value |
| max | Use maximum value |
| latest | Use most recent value |

Sources: [pkg/apis/controller/common/v1beta1/common_types.go:140-143]()

---

# Page: Experiment API

# Experiment API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images-location.md](docs/images-location.md)
- [examples/v1beta1/kubeflow-pipelines/early-stopping.ipynb](examples/v1beta1/kubeflow-pipelines/early-stopping.ipynb)
- [examples/v1beta1/resume-experiment/long-running-resume.yaml](examples/v1beta1/resume-experiment/long-running-resume.yaml)
- [examples/v1beta1/sdk/cmaes-and-resume-policies.ipynb](examples/v1beta1/sdk/cmaes-and-resume-policies.ipynb)
- [examples/v1beta1/sdk/nas-with-darts.ipynb](examples/v1beta1/sdk/nas-with-darts.ipynb)
- [hack/violation_exception_v1beta1.list](hack/violation_exception_v1beta1.list)
- [manifests/v1beta1/installs/katib-cert-manager/katib-config.yaml](manifests/v1beta1/installs/katib-cert-manager/katib-config.yaml)
- [manifests/v1beta1/installs/katib-external-db/katib-config.yaml](manifests/v1beta1/installs/katib-external-db/katib-config.yaml)
- [manifests/v1beta1/installs/katib-leader-election/katib-config.yaml](manifests/v1beta1/installs/katib-leader-election/katib-config.yaml)
- [manifests/v1beta1/installs/katib-openshift/katib-config.yaml](manifests/v1beta1/installs/katib-openshift/katib-config.yaml)
- [manifests/v1beta1/installs/katib-standalone-postgres/katib-config.yaml](manifests/v1beta1/installs/katib-standalone-postgres/katib-config.yaml)
- [manifests/v1beta1/installs/katib-standalone/katib-config.yaml](manifests/v1beta1/installs/katib-standalone/katib-config.yaml)
- [pkg/apis/controller/common/v1beta1/common_types.go](pkg/apis/controller/common/v1beta1/common_types.go)
- [pkg/apis/controller/experiments/v1beta1/experiment_types.go](pkg/apis/controller/experiments/v1beta1/experiment_types.go)
- [pkg/apis/controller/suggestions/v1beta1/suggestion_types.go](pkg/apis/controller/suggestions/v1beta1/suggestion_types.go)
- [pkg/apis/controller/trials/v1beta1/trial_types.go](pkg/apis/controller/trials/v1beta1/trial_types.go)
- [pkg/apis/v1beta1/swagger.json](pkg/apis/v1beta1/swagger.json)
- [pkg/util/v1beta1/katibconfig/config_test.go](pkg/util/v1beta1/katibconfig/config_test.go)
- [sdk/python/v1beta1/docs/V1beta1ExperimentSpec.md](sdk/python/v1beta1/docs/V1beta1ExperimentSpec.md)
- [sdk/python/v1beta1/docs/V1beta1SuggestionSpec.md](sdk/python/v1beta1/docs/V1beta1SuggestionSpec.md)
- [sdk/python/v1beta1/docs/V1beta1TrialSpec.md](sdk/python/v1beta1/docs/V1beta1TrialSpec.md)
- [sdk/python/v1beta1/docs/V1beta1TrialTemplate.md](sdk/python/v1beta1/docs/V1beta1TrialTemplate.md)
- [sdk/python/v1beta1/kubeflow/katib/models/v1beta1_experiment_spec.py](sdk/python/v1beta1/kubeflow/katib/models/v1beta1_experiment_spec.py)
- [sdk/python/v1beta1/kubeflow/katib/models/v1beta1_suggestion_spec.py](sdk/python/v1beta1/kubeflow/katib/models/v1beta1_suggestion_spec.py)
- [sdk/python/v1beta1/kubeflow/katib/models/v1beta1_trial_spec.py](sdk/python/v1beta1/kubeflow/katib/models/v1beta1_trial_spec.py)
- [sdk/python/v1beta1/kubeflow/katib/models/v1beta1_trial_template.py](sdk/python/v1beta1/kubeflow/katib/models/v1beta1_trial_template.py)

</details>



The Experiment API represents the core resource specification for hyperparameter tuning and neural architecture search in Kubeflow Katib. This document provides a comprehensive reference for the Experiment custom resource definition, its components, and how it interacts with other resources within the Katib system.

For information on Trial and Suggestion APIs, refer to [Trial API](#3.2) and [Suggestion API](#3.3) respectively.

## Experiment Resource Structure

The Experiment API follows the standard Kubernetes custom resource pattern with the following structure:

```mermaid
classDiagram
    class Experiment {
        +ObjectMeta metadata
        +ExperimentSpec spec
        +ExperimentStatus status
    }
    
    class ExperimentSpec {
        +ParameterSpec[] parameters
        +ObjectiveSpec objective
        +AlgorithmSpec algorithm
        +EarlyStoppingSpec earlyStopping
        +TrialTemplate trialTemplate
        +int32 parallelTrialCount
        +int32 maxTrialCount
        +int32 maxFailedTrialCount
        +MetricsCollectorSpec metricsCollectorSpec
        +NasConfig nasConfig
        +ResumePolicyType resumePolicy
    }
    
    class ExperimentStatus {
        +Time startTime
        +Time completionTime
        +Time lastReconcileTime
        +ExperimentCondition[] conditions
        +OptimalTrial currentOptimalTrial
        +string[] runningTrialList
        +string[] pendingTrialList
        +string[] failedTrialList
        +string[] succeededTrialList
        +string[] killedTrialList
        +string[] earlyStoppedTrialList
        +int32 trials
        +int32 trialsSucceeded
        +int32 trialsFailed
        +int32 trialsRunning
    }
    
    Experiment *-- ExperimentSpec : contains
    Experiment *-- ExperimentStatus : contains
```

Sources: [pkg/apis/controller/experiments/v1beta1/experiment_types.go:26-63](), [pkg/apis/controller/experiments/v1beta1/experiment_types.go:65-141](), [pkg/apis/controller/experiments/v1beta1/experiment_types.go:311-320]()

## Experiment CRD Specification

The Experiment custom resource is defined as follows:

```mermaid
flowchart TD
    subgraph "Experiment Resource"
        ExperimentCR["Experiment"]
        ExperimentSpec["ExperimentSpec"]
        ExperimentStatus["ExperimentStatus"]
        
        ExperimentCR --> ExperimentSpec
        ExperimentCR --> ExperimentStatus
        
        subgraph "Spec Components"
            Parameters["Parameters"]
            Objective["Objective"]
            Algorithm["Algorithm"]
            TrialTemplate["TrialTemplate"]
            EarlyStopping["EarlyStopping"]
            MetricsCollector["MetricsCollectorSpec"]
            NasConfig["NasConfig"]
            
            ExperimentSpec --> Parameters
            ExperimentSpec --> Objective
            ExperimentSpec --> Algorithm
            ExperimentSpec --> TrialTemplate
            ExperimentSpec --> EarlyStopping
            ExperimentSpec --> MetricsCollector
            ExperimentSpec --> NasConfig
        end
        
        subgraph "Status Components"
            Conditions["Conditions"]
            OptimalTrial["OptimalTrial"]
            TrialLists["Trial Lists"]
            Metrics["Metrics"]
            
            ExperimentStatus --> Conditions
            ExperimentStatus --> OptimalTrial
            ExperimentStatus --> TrialLists
            ExperimentStatus --> Metrics
        end
    end
```

Sources: [pkg/apis/controller/experiments/v1beta1/experiment_types.go:26-63](), [pkg/apis/controller/experiments/v1beta1/experiment_types.go:65-141]()

### ExperimentSpec

The `ExperimentSpec` defines the desired state of an Experiment, including hyperparameter search space, objective metrics, algorithm configuration, and trial template.

#### Parameters

Parameters define the hyperparameter search space for the experiment. Each parameter has a name, type, and feasible space.

```
ParameterSpec
├── name: string
├── parameterType: ParameterType (double/int/discrete/categorical)
└── feasibleSpace: FeasibleSpace
    ├── max: string
    ├── min: string
    ├── list: string[]
    ├── step: string
    └── distribution: Distribution
```

Parameter types include:
- `double`: Floating-point values
- `int`: Integer values 
- `discrete`: Values from a list of numbers
- `categorical`: Values from a list of string categories

Sources: [pkg/apis/controller/experiments/v1beta1/experiment_types.go:206-230]()

#### Objective

The objective defines what metric to optimize and whether to maximize or minimize it.

```
ObjectiveSpec
├── type: ObjectiveType (maximize/minimize)
├── goal: float64
├── objectiveMetricName: string
├── additionalMetricNames: string[]
└── metricStrategies: MetricStrategy[]
```

Sources: [pkg/apis/controller/common/v1beta1/common_types.go:96-120]()

#### Algorithm

The algorithm specification defines which hyperparameter tuning or neural architecture search algorithm to use.

```
AlgorithmSpec
├── algorithmName: string
└── algorithmSettings: AlgorithmSetting[]
    ├── name: string
    └── value: string
```

Common algorithms include random search, Bayesian optimization, hyperband, and more, as shown in the katib-config files.

Sources: [pkg/apis/controller/common/v1beta1/common_types.go:23-42](), [manifests/v1beta1/installs/katib-standalone/katib-config.yaml:26-51]()

#### Trial Template

The trial template defines how to run a single trial, including the Kubernetes resource to create and how to parameterize it with hyperparameters.

```
TrialTemplate
├── retain: bool
├── primaryContainerName: string
├── primaryPodLabels: map[string]string
├── successCondition: string
├── failureCondition: string
├── trialParameters: TrialParameterSpec[]
│   ├── name: string
│   ├── description: string
│   └── reference: string
└── trialSpec: unstructured.Unstructured
```

Sources: [pkg/apis/controller/experiments/v1beta1/experiment_types.go:242-271](), [pkg/apis/controller/experiments/v1beta1/experiment_types.go:296-306]()

#### Early Stopping

Early stopping configuration allows terminating trials early if they're unlikely to produce good results.

```
EarlyStoppingSpec
├── algorithmName: string
└── algorithmSettings: EarlyStoppingSetting[]
    ├── name: string
    └── value: string
```

Sources: [pkg/apis/controller/common/v1beta1/common_types.go:44-63]()

#### Metrics Collector

Metrics collector specification defines how to collect metrics from trials.

```
MetricsCollectorSpec
├── source: SourceSpec
│   ├── httpGet: HTTPGetAction
│   ├── fileSystemPath: FileSystemPath
│   └── filter: FilterSpec
└── collector: CollectorSpec
    ├── kind: CollectorKind
    └── customCollector: Container
```

Sources: [pkg/apis/controller/common/v1beta1/common_types.go:165-244]()

### ExperimentStatus

The `ExperimentStatus` reflects the current state of the Experiment and includes:

1. Timing information (start, completion, last reconcile)
2. Conditions representing the state of the experiment
3. The current optimal trial information
4. Lists of trials in different states (running, pending, succeeded, failed, etc.)
5. Counts of trials in different states

```
ExperimentStatus
├── startTime: metav1.Time
├── completionTime: metav1.Time
├── lastReconcileTime: metav1.Time
├── conditions: ExperimentCondition[]
│   ├── type: ExperimentConditionType
│   ├── status: ConditionStatus
│   ├── reason: string
│   ├── message: string
│   ├── lastUpdateTime: metav1.Time
│   └── lastTransitionTime: metav1.Time
├── currentOptimalTrial: OptimalTrial
│   ├── bestTrialName: string
│   ├── parameterAssignments: ParameterAssignment[]
│   └── observation: Observation
├── runningTrialList: string[]
├── pendingTrialList: string[]
├── failedTrialList: string[]
├── succeededTrialList: string[]
├── killedTrialList: string[]
├── earlyStoppedTrialList: string[]
├── trials: int32
├── trialsSucceeded: int32
├── trialsFailed: int32
└── trialsRunning: int32
```

The possible experiment conditions are:
- `Created`: Experiment is created
- `Running`: Experiment is running trials
- `Restarting`: Experiment is restarting
- `Succeeded`: Experiment has completed successfully
- `Failed`: Experiment has failed

Sources: [pkg/apis/controller/experiments/v1beta1/experiment_types.go:65-141](), [pkg/apis/controller/experiments/v1beta1/experiment_types.go:156-176](), [pkg/apis/controller/experiments/v1beta1/experiment_types.go:182-187]()

## Relationship with Trial and Suggestion

The Experiment API interacts with the Trial and Suggestion resources as part of the hyperparameter tuning workflow:

```mermaid
flowchart TD
    subgraph "Katib Resources"
        ExperimentCR["Experiment CR"]
        SuggestionCR["Suggestion CR"]
        TrialCR["Trial CR"]
        
        ExperimentCR -->|creates| SuggestionCR
        ExperimentCR -->|creates| TrialCR
        SuggestionCR -->|provides parameter assignments for| TrialCR
    end
    
    subgraph "Runtime Components"
        ExperimentController["Experiment Controller"]
        SuggestionController["Suggestion Controller"]
        TrialController["Trial Controller"]
        SuggestionService["Suggestion Service"]
        
        ExperimentController -->|reconciles| ExperimentCR
        SuggestionController -->|reconciles| SuggestionCR
        TrialController -->|reconciles| TrialCR
        
        SuggestionController -->|deploys| SuggestionService
        SuggestionService -->|generates parameters| SuggestionController
    end
    
    ExperimentController -->|creates| SuggestionCR
    ExperimentController -->|creates| TrialCR
```

Sources: [examples/v1beta1/kubeflow-pipelines/early-stopping.ipynb:158-168](), [examples/v1beta1/sdk/cmaes-and-resume-policies.ipynb:91-94](), [examples/v1beta1/sdk/nas-with-darts.ipynb:113-135]()

### Experiment-Trial-Suggestion Workflow

The following sequence diagram illustrates how the Experiment, Trial, and Suggestion resources interact during a hyperparameter tuning experiment:

```mermaid
sequenceDiagram
    participant User
    participant EC as "Experiment Controller"
    participant SC as "Suggestion Controller"
    participant SS as "Suggestion Service"
    participant TC as "Trial Controller"
    participant KC as "Kubernetes API"
    
    User->>KC: Create Experiment CR
    KC->>EC: Experiment created event
    
    EC->>KC: Create Suggestion CR
    KC->>SC: Suggestion created event
    SC->>KC: Deploy Suggestion Service
    
    EC->>SS: Request parameter assignments
    SS->>EC: Return parameter assignments
    
    EC->>KC: Create Trial CR with parameters
    KC->>TC: Trial created event
    
    TC->>KC: Create training job
    
    loop Until maxTrialCount or goal reached
        TC->>EC: Report Trial results
        EC->>SS: Request new parameters
        SS->>EC: Return new parameters
        EC->>KC: Create new Trial CR
    end
    
    EC->>KC: Update Experiment status
```

Sources: [pkg/apis/controller/experiments/v1beta1/experiment_types.go:26-63](), [pkg/apis/controller/suggestions/v1beta1/suggestion_types.go:28-42](), [pkg/apis/controller/trials/v1beta1/trial_types.go:26-71]()

## Resume Policies

Experiment API supports different resume policies that control how an experiment can be resumed after termination:

- `Never`: The experiment cannot be resumed. Suggestion resources are deleted when experiment completes.
- `LongRunning`: Suggestion resources (deployment and service) are kept running, allowing the experiment to be resumed.
- `FromVolume`: A volume is attached to the suggestion service to retain data, allowing the experiment to be resumed even if the suggestion pod is deleted.

```mermaid
flowchart TD
    subgraph "Resume Policies"
        direction LR
        NeverResume["Never"]
        LongRunning["LongRunning"]
        FromVolume["FromVolume"]
    end
    
    subgraph "Effects on Resources"
        SuggestionResources["Suggestion Resources"]
        SuggestionData["Suggestion Data"]
    end
    
    NeverResume -->|"Deletes"| SuggestionResources
    NeverResume -->|"Loses"| SuggestionData
    
    LongRunning -->|"Preserves"| SuggestionResources
    LongRunning -->|"Preserves in memory"| SuggestionData
    
    FromVolume -->|"Can delete"| SuggestionResources
    FromVolume -->|"Preserves on PVC"| SuggestionData
```

Sources: [pkg/apis/controller/experiments/v1beta1/experiment_types.go:189-204](), [examples/v1beta1/resume-experiment/long-running-resume.yaml:1-54](), [examples/v1beta1/sdk/cmaes-and-resume-policies.ipynb:193-222]()

## Example Experiment Specification

Here's a simplified structure of an Experiment CR:

```yaml
apiVersion: kubeflow.org/v1beta1
kind: Experiment
metadata:
  name: example-experiment
  namespace: kubeflow
spec:
  objective:
    type: minimize
    goal: 0.001
    objectiveMetricName: loss
  algorithm:
    algorithmName: random
  parameters:
    - name: lr
      parameterType: double
      feasibleSpace:
        min: "0.01"
        max: "0.05"
    - name: momentum
      parameterType: double
      feasibleSpace:
        min: "0.5"
        max: "0.9"
  trialTemplate:
    primaryContainerName: training-container
    trialParameters:
      - name: learningRate
        description: Learning rate
        reference: lr
      - name: momentum
        description: Momentum
        reference: momentum
    trialSpec:
      apiVersion: batch/v1
      kind: Job
      spec:
        template:
          spec:
            containers:
              - name: training-container
                image: pytorch-mnist-container
                command:
                  - python
                  - train.py
                  - --lr=${trialParameters.learningRate}
                  - --momentum=${trialParameters.momentum}
            restartPolicy: Never
  maxTrialCount: 12
  parallelTrialCount: 3
```

Sources: [examples/v1beta1/resume-experiment/long-running-resume.yaml:1-54](), [examples/v1beta1/sdk/cmaes-and-resume-policies.ipynb:79-186]()

## Integration with Controllers

The Experiment API is managed by the Experiment Controller, which creates and manages Trial and Suggestion resources based on the Experiment specification. The following diagram shows how the controllers interact:

```mermaid
flowchart TD
    subgraph "Katib Control Plane"
        ExperimentCRD["Experiment CRD"]
        TrialCRD["Trial CRD"]
        SuggestionCRD["Suggestion CRD"]
        
        ExperimentController["Experiment Controller"]
        TrialController["Trial Controller"]
        SuggestionController["Suggestion Controller"]
        
        ExperimentController -->|watches| ExperimentCRD
        TrialController -->|watches| TrialCRD
        SuggestionController -->|watches| SuggestionCRD
        
        ExperimentController -->|creates| TrialCRD
        ExperimentController -->|creates| SuggestionCRD
    end
    
    subgraph "Worker Plane"
        TrainingJobs["Training Jobs"]
        SuggestionServices["Suggestion Services"]
        
        TrialController -->|creates| TrainingJobs
        SuggestionController -->|deploys| SuggestionServices
    end
    
    subgraph "External Tools"
        SDK["Python SDK"]
        KubeflowPipelines["Kubeflow Pipelines"]
        
        SDK -->|creates| ExperimentCRD
        KubeflowPipelines -->|creates| ExperimentCRD
    end
```

Sources: [examples/v1beta1/kubeflow-pipelines/early-stopping.ipynb:302-342](), [examples/v1beta1/sdk/nas-with-darts.ipynb:283-297]()

## Supported Trial Resources

The Experiment can create various types of Trial resources, which are configured in the Katib config map:

- `Job.v1.batch`: Standard Kubernetes Job
- `TFJob.v1.kubeflow.org`: TensorFlow training job
- `PyTorchJob.v1.kubeflow.org`: PyTorch training job
- `MPIJob.v1.kubeflow.org`: MPI-based distributed training job
- `XGBoostJob.v1.kubeflow.org`: XGBoost training job

Sources: [manifests/v1beta1/installs/katib-standalone/katib-config.yaml:8-13](), [pkg/util/v1beta1/katibconfig/config_test.go:42-80]()

## Using the Experiment API

The Experiment API can be used in several ways:

1. Through Kubernetes YAML (applied with kubectl)
2. Using the Katib Python SDK
3. As part of Kubeflow Pipelines

### Python SDK Example

```python
from kubeflow.katib import KatibClient
from kubernetes.client import V1ObjectMeta
from kubeflow.katib import V1beta1Experiment
from kubeflow.katib import V1beta1AlgorithmSpec
from kubeflow.katib import V1beta1ObjectiveSpec
from kubeflow.katib import V1beta1ExperimentSpec
from kubeflow.katib import V1beta1ParameterSpec
from kubeflow.katib import V1beta1FeasibleSpace
from kubeflow.katib import V1beta1TrialTemplate
from kubeflow.katib import V1beta1TrialParameterSpec

# Define experiment
experiment = V1beta1Experiment(
    api_version="kubeflow.org/v1beta1",
    kind="Experiment",
    metadata=V1ObjectMeta(
        name="example-experiment",
        namespace="kubeflow"
    ),
    spec=V1beta1ExperimentSpec(
        max_trial_count=12,
        parallel_trial_count=3,
        algorithm=V1beta1AlgorithmSpec(
            algorithm_name="random"
        ),
        objective=V1beta1ObjectiveSpec(
            type="minimize",
            goal=0.001,
            objective_metric_name="loss"
        ),
        parameters=[
            V1beta1ParameterSpec(
                name="lr",
                parameter_type="double",
                feasible_space=V1beta1FeasibleSpace(
                    min="0.01",
                    max="0.05"
                )
            )
        ],
        trial_template=trial_template
    )
)

# Create experiment
katib_client = KatibClient()
katib_client.create_experiment(experiment, namespace="kubeflow")
```

Sources: [examples/v1beta1/sdk/cmaes-and-resume-policies.ipynb:79-186](), [examples/v1beta1/sdk/nas-with-darts.ipynb:283-297]()

## Conclusion

The Experiment API is the primary interface for defining hyperparameter tuning and neural architecture search experiments in Kubeflow Katib. It coordinates the creation of Trial and Suggestion resources to find optimal hyperparameters for machine learning models.

---

# Page: Trial API

# Trial API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images-location.md](docs/images-location.md)
- [examples/v1beta1/kubeflow-pipelines/early-stopping.ipynb](examples/v1beta1/kubeflow-pipelines/early-stopping.ipynb)
- [examples/v1beta1/resume-experiment/long-running-resume.yaml](examples/v1beta1/resume-experiment/long-running-resume.yaml)
- [examples/v1beta1/sdk/cmaes-and-resume-policies.ipynb](examples/v1beta1/sdk/cmaes-and-resume-policies.ipynb)
- [examples/v1beta1/sdk/nas-with-darts.ipynb](examples/v1beta1/sdk/nas-with-darts.ipynb)
- [hack/violation_exception_v1beta1.list](hack/violation_exception_v1beta1.list)
- [manifests/v1beta1/installs/katib-cert-manager/katib-config.yaml](manifests/v1beta1/installs/katib-cert-manager/katib-config.yaml)
- [manifests/v1beta1/installs/katib-external-db/katib-config.yaml](manifests/v1beta1/installs/katib-external-db/katib-config.yaml)
- [manifests/v1beta1/installs/katib-leader-election/katib-config.yaml](manifests/v1beta1/installs/katib-leader-election/katib-config.yaml)
- [manifests/v1beta1/installs/katib-openshift/katib-config.yaml](manifests/v1beta1/installs/katib-openshift/katib-config.yaml)
- [manifests/v1beta1/installs/katib-standalone-postgres/katib-config.yaml](manifests/v1beta1/installs/katib-standalone-postgres/katib-config.yaml)
- [manifests/v1beta1/installs/katib-standalone/katib-config.yaml](manifests/v1beta1/installs/katib-standalone/katib-config.yaml)
- [pkg/apis/controller/common/v1beta1/common_types.go](pkg/apis/controller/common/v1beta1/common_types.go)
- [pkg/apis/controller/experiments/v1beta1/experiment_types.go](pkg/apis/controller/experiments/v1beta1/experiment_types.go)
- [pkg/apis/controller/suggestions/v1beta1/suggestion_types.go](pkg/apis/controller/suggestions/v1beta1/suggestion_types.go)
- [pkg/apis/controller/trials/v1beta1/trial_types.go](pkg/apis/controller/trials/v1beta1/trial_types.go)
- [pkg/apis/v1beta1/swagger.json](pkg/apis/v1beta1/swagger.json)
- [pkg/util/v1beta1/katibconfig/config_test.go](pkg/util/v1beta1/katibconfig/config_test.go)
- [sdk/python/v1beta1/docs/V1beta1ExperimentSpec.md](sdk/python/v1beta1/docs/V1beta1ExperimentSpec.md)
- [sdk/python/v1beta1/docs/V1beta1SuggestionSpec.md](sdk/python/v1beta1/docs/V1beta1SuggestionSpec.md)
- [sdk/python/v1beta1/docs/V1beta1TrialSpec.md](sdk/python/v1beta1/docs/V1beta1TrialSpec.md)
- [sdk/python/v1beta1/docs/V1beta1TrialTemplate.md](sdk/python/v1beta1/docs/V1beta1TrialTemplate.md)
- [sdk/python/v1beta1/kubeflow/katib/models/v1beta1_experiment_spec.py](sdk/python/v1beta1/kubeflow/katib/models/v1beta1_experiment_spec.py)
- [sdk/python/v1beta1/kubeflow/katib/models/v1beta1_suggestion_spec.py](sdk/python/v1beta1/kubeflow/katib/models/v1beta1_suggestion_spec.py)
- [sdk/python/v1beta1/kubeflow/katib/models/v1beta1_trial_spec.py](sdk/python/v1beta1/kubeflow/katib/models/v1beta1_trial_spec.py)
- [sdk/python/v1beta1/kubeflow/katib/models/v1beta1_trial_template.py](sdk/python/v1beta1/kubeflow/katib/models/v1beta1_trial_template.py)

</details>



## Purpose and Scope

The Trial API in Katib represents individual training runs with specific hyperparameter configurations. Each Trial creates and manages a Kubernetes job (such as a batch Job, TFJob, PyTorchJob, etc.) and collects metrics from it. This document provides a comprehensive technical reference for the Trial API structure, lifecycle, and integration with other Katib components.

For information about how Experiments manage Trials, see [Experiment API](#3.1). For information about how Suggestions provide parameters to Trials, see [Suggestion API](#3.3).

## Trial Resource Structure

The Trial Custom Resource Definition (CRD) is defined in [`pkg/apis/controller/trials/v1beta1/trial_types.go`](). The following diagram illustrates the structure of the Trial resource:

```mermaid
classDiagram
    class Trial {
        +TypeMeta typeMeta
        +ObjectMeta metadata
        +TrialSpec spec
        +TrialStatus status
    }
    
    class TrialSpec {
        +ObjectiveSpec objective
        +ParameterAssignment[] parameterAssignments
        +EarlyStoppingRule[] earlyStoppingRules
        +Unstructured runSpec
        +bool retainRun
        +MetricsCollectorSpec metricsCollector
        +map[string]string primaryPodLabels
        +string primaryContainerName
        +string successCondition
        +string failureCondition
        +map[string]string labels
    }
    
    class TrialStatus {
        +Time startTime
        +Time completionTime
        +Time lastReconcileTime
        +TrialCondition[] conditions
        +Observation observation
    }
    
    class ParameterAssignment {
        +string name
        +string value
    }
    
    class Observation {
        +Metric[] metrics
    }
    
    class Metric {
        +string name
        +string min
        +string max
        +string latest
    }
    
    class TrialCondition {
        +TrialConditionType type
        +ConditionStatus status
        +string reason
        +string message
        +Time lastUpdateTime
        +Time lastTransitionTime
    }
    
    Trial "1" *-- "1" TrialSpec
    Trial "1" *-- "1" TrialStatus
    TrialSpec "1" *-- "many" ParameterAssignment
    TrialStatus "1" *-- "1" Observation
    Observation "1" *-- "many" Metric
    TrialStatus "1" *-- "many" TrialCondition
```

Sources: 
- [`pkg/apis/controller/trials/v1beta1/trial_types.go:27-71`]()
- [`pkg/apis/controller/trials/v1beta1/trial_types.go:73-97`]()
- [`pkg/apis/controller/trials/v1beta1/trial_types.go:137-146`]()
- [`pkg/apis/v1beta1/swagger.json:182-206`]()

### TrialSpec Fields

The TrialSpec defines the desired state of a Trial:

| Field | Type | Description |
|-------|------|-------------|
| `objective` | ObjectiveSpec | Defines the metrics to optimize |
| `parameterAssignments` | []ParameterAssignment | Hyperparameter values for this trial |
| `earlyStoppingRules` | []EarlyStoppingRule | Rules for early stopping this trial |
| `runSpec` | Unstructured | Template for the training job |
| `retainRun` | bool | Whether to retain the job after completion |
| `metricsCollector` | MetricsCollectorSpec | Configuration for metrics collection |
| `primaryPodLabels` | map[string]string | Labels for pods that will be monitored |
| `primaryContainerName` | string | Name of the main training container |
| `successCondition` | string | GJSON format condition for success |
| `failureCondition` | string | GJSON format condition for failure |
| `labels` | map[string]string | Additional metadata labels |

Sources:
- [`pkg/apis/controller/trials/v1beta1/trial_types.go:27-71`]()
- [`pkg/apis/v1beta1/swagger.json:314-387`]()

### TrialStatus Fields

The TrialStatus represents the current state of a Trial:

| Field | Type | Description |
|-------|------|-------------|
| `startTime` | Time | When the Trial was acknowledged by the controller |
| `completionTime` | Time | When the Trial completed (succeeded or failed) |
| `lastReconcileTime` | Time | When the Trial was last reconciled |
| `conditions` | []TrialCondition | Current state conditions |
| `observation` | Observation | Metrics collected from the training job |

Sources:
- [`pkg/apis/controller/trials/v1beta1/trial_types.go:73-97`]()
- [`pkg/apis/v1beta1/swagger.json:389-421`]()

### Trial Conditions

A Trial can have the following condition types:

| Condition Type | Description |
|----------------|-------------|
| `Created` | Trial has been created |
| `Running` | Trial job is currently running |
| `Succeeded` | Trial has successfully completed |
| `Failed` | Trial has failed |
| `Killed` | Trial was manually terminated |
| `MetricsUnavailable` | Metrics could not be collected |
| `EarlyStopped` | Trial was stopped by early stopping rules |

Sources:
- [`pkg/apis/controller/trials/v1beta1/trial_types.go:100-132`]()
- [`pkg/apis/v1beta1/swagger.json:250-284`]()

## Trial Lifecycle

The following state diagram shows the possible states of a Trial:

```mermaid
stateDiagram-v2
    [*] --> "Created": Trial resource created
    "Created" --> "Running": Job creation successful
    "Running" --> "Succeeded": Success condition met
    "Running" --> "Failed": Failure condition met
    "Running" --> "Killed": Manually terminated
    "Running" --> "EarlyStopped": Early stopping triggered
    "Running" --> "MetricsUnavailable": Metrics collection failed
    "Succeeded" --> [*]
    "Failed" --> [*]
    "Killed" --> [*]
    "EarlyStopped" --> [*]
    "MetricsUnavailable" --> [*]
```

Sources:
- [`pkg/apis/controller/trials/v1beta1/trial_types.go:125-132`]()

## Trial Workflow in Katib

The following sequence diagram shows how a Trial is created and managed within Katib:

```mermaid
sequenceDiagram
    participant "ExperimentController" as EC
    participant "SuggestionService" as SS
    participant "TrialController" as TC
    participant "Trial" as TR
    participant "TrainingJob" as TJ
    participant "MetricsCollector" as MC
    
    EC->>SS: GetSuggestions()
    SS-->>EC: ParameterAssignments
    EC->>TR: Create Trial CR
    TR-->>TC: Watch event
    TC->>TJ: Create Job
    TJ-->>MC: Emit metrics
    MC->>TR: Update observation
    TJ-->>TC: Job status changes
    TC->>TR: Update conditions
    TR-->>EC: Status reported
```

Sources:
- The high-level system architecture diagram provided

## Integration with Other Katib Components

The following diagram shows how the Trial API integrates with other Katib components:

```mermaid
graph TD
    EC["ExperimentController"] -->|"creates"| TR["Trial"]
    SS["SuggestionService"] -->|"provides parameters for"| TR
    TR -->|"watched by"| TC["TrialController"]
    TC -->|"creates"| TJ["TrainingJob"]
    TJ -->|"monitored by"| MC["MetricsCollector"]
    MC -->|"updates"| TR
    ES["EarlyStoppingService"] -->|"may terminate"| TR
    TR -->|"status reported to"| EC
```

Sources:
- The high-level system architecture diagram provided
- [`examples/v1beta1/kubeflow-pipelines/early-stopping.ipynb:219-265`]()

## Key Components for Trial Management

### Trial Controller

The Trial Controller watches Trial resources and:
1. Creates the training job specified in the `runSpec`
2. Injects a metrics collector if configured
3. Monitors the training job status
4. Updates the Trial status based on job conditions
5. Handles cleanup of resources when the Trial completes

### Metrics Collector

The Metrics Collector is responsible for gathering metrics from the training job. Katib supports several collector types:

| Collector Type | Description | Image |
|----------------|-------------|-------|
| `StdOut` | Parses metrics from standard output | `ghcr.io/kubeflow/katib/file-metrics-collector` |
| `File` | Reads metrics from log files | `ghcr.io/kubeflow/katib/file-metrics-collector` |
| `TensorFlowEvent` | Reads TensorFlow event files | `ghcr.io/kubeflow/katib/tfevent-metrics-collector` |
| `Custom` | User-provided collector container | User-specified |

Sources:
- [`docs/images-location.md:75-111`]()
- [`manifests/v1beta1/installs/katib-standalone/katib-config.yaml:15-25`]()
- [`pkg/apis/controller/common/v1beta1/common_types.go:215-237`]()

### Early Stopping

Early stopping allows Trials to be terminated early if they are unlikely to produce good results. The Trial API includes support for early stopping rules:

```yaml
earlyStoppingRules:
  - name: accuracy
    value: "0.5"
    comparison: less
    startStep: 10
```

This rule would stop the Trial if the accuracy metric falls below 0.5 after step 10.

Sources:
- [`pkg/apis/controller/common/v1beta1/common_types.go:65-80`]()
- [`examples/v1beta1/kubeflow-pipelines/early-stopping.ipynb:148-177`]()

## Example Usage

Here's an example of how a Trial is typically created as part of an Experiment:

1. The Experiment defines the hyperparameter search space
2. The Suggestion algorithm recommends parameter values
3. The Experiment controller creates a Trial with these values
4. The Trial controller creates the training job
5. Metrics are collected and reported back
6. The process repeats until the Experiment's criteria are met

Below is a sample Trial resource:

```yaml
apiVersion: kubeflow.org/v1beta1
kind: Trial
metadata:
  name: example-trial
  namespace: kubeflow
spec:
  objective:
    type: minimize
    objectiveMetricName: loss
  parameterAssignments:
    - name: learning_rate
      value: "0.01"
    - name: batch_size
      value: "32"
  runSpec:
    apiVersion: batch/v1
    kind: Job
    spec:
      template:
        spec:
          containers:
            - name: training-container
              image: ghcr.io/kubeflow/katib/pytorch-mnist-cpu:latest
              command:
                - python3
                - train.py
                - --lr=0.01
                - --batch-size=32
          restartPolicy: Never
  metricsCollector:
    collector:
      kind: StdOut
  primaryContainerName: training-container
  successCondition: status.conditions.#(type=="Complete")#|#(status=="True")#
  failureCondition: status.conditions.#(type=="Failed")#|#(status=="True")#
```

Sources:
- [`examples/v1beta1/resume-experiment/long-running-resume.yaml:1-54`]()
- [`examples/v1beta1/kubeflow-pipelines/early-stopping.ipynb:219-248`]()

## Trial Template vs. Trial Resource

It's important to distinguish between the Trial Template in an Experiment and an actual Trial resource:

1. **Trial Template**: Defined in the Experiment spec, serves as a blueprint for creating Trial resources
   - Contains placeholders for hyperparameters (e.g., `${trialParameters.learningRate}`)
   - May include retain options, success/failure conditions, etc.

2. **Trial Resource**: Actual Trial instance created by the Experiment controller
   - Contains specific parameter values assigned by the suggestion algorithm
   - Has a status that tracks the progress and results of the training

Sources:
- [`pkg/apis/controller/experiments/v1beta1/experiment_types.go:242-271`]()
- [`sdk/python/v1beta1/kubeflow/katib/models/v1beta1_trial_template.py:21-88`]()

## Working with Trials

While Trials are typically created and managed by the Experiment controller, you can interact with them directly:

```bash
# List all trials
kubectl get trials -n kubeflow

# Get details of a specific trial
kubectl get trial example-trial -n kubeflow -o yaml

# Check trial status
kubectl get trial example-trial -n kubeflow -o jsonpath='{.status.conditions[-1]}'

# View collected metrics
kubectl get trial example-trial -n kubeflow -o jsonpath='{.status.observation}'
```

To view logs from a Trial's training job:

```bash
# Find the pod name
kubectl get pods -n kubeflow -l experiment=example,trial=example-trial

# View logs
kubectl logs -n kubeflow [pod-name] -c training-container
```

Note that in many cases, you'll interact with Trials through the Katib UI or Python SDK rather than directly with kubectl.

---

# Page: Suggestion API

# Suggestion API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hack/violation_exception_v1beta1.list](hack/violation_exception_v1beta1.list)
- [pkg/apis/controller/common/v1beta1/common_types.go](pkg/apis/controller/common/v1beta1/common_types.go)
- [pkg/apis/controller/experiments/v1beta1/experiment_types.go](pkg/apis/controller/experiments/v1beta1/experiment_types.go)
- [pkg/apis/controller/suggestions/v1beta1/suggestion_types.go](pkg/apis/controller/suggestions/v1beta1/suggestion_types.go)
- [pkg/apis/controller/trials/v1beta1/trial_types.go](pkg/apis/controller/trials/v1beta1/trial_types.go)
- [pkg/apis/manager/v1beta1/api.pb.go](pkg/apis/manager/v1beta1/api.pb.go)
- [pkg/apis/manager/v1beta1/api.proto](pkg/apis/manager/v1beta1/api.proto)
- [pkg/apis/manager/v1beta1/gen-doc/Dockerfile](pkg/apis/manager/v1beta1/gen-doc/Dockerfile)
- [pkg/apis/manager/v1beta1/gen-doc/api.md](pkg/apis/manager/v1beta1/gen-doc/api.md)
- [pkg/apis/manager/v1beta1/gen-doc/index.html](pkg/apis/manager/v1beta1/gen-doc/index.html)
- [pkg/apis/manager/v1beta1/python/api_pb2.py](pkg/apis/manager/v1beta1/python/api_pb2.py)
- [pkg/apis/manager/v1beta1/python/api_pb2.pyi](pkg/apis/manager/v1beta1/python/api_pb2.pyi)
- [pkg/apis/v1beta1/swagger.json](pkg/apis/v1beta1/swagger.json)
- [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go](pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go)
- [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient_test.go](pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient_test.go)
- [sdk/python/v1beta1/docs/V1beta1ExperimentSpec.md](sdk/python/v1beta1/docs/V1beta1ExperimentSpec.md)
- [sdk/python/v1beta1/docs/V1beta1SuggestionSpec.md](sdk/python/v1beta1/docs/V1beta1SuggestionSpec.md)
- [sdk/python/v1beta1/docs/V1beta1TrialSpec.md](sdk/python/v1beta1/docs/V1beta1TrialSpec.md)
- [sdk/python/v1beta1/docs/V1beta1TrialTemplate.md](sdk/python/v1beta1/docs/V1beta1TrialTemplate.md)
- [sdk/python/v1beta1/kubeflow/katib/models/v1beta1_experiment_spec.py](sdk/python/v1beta1/kubeflow/katib/models/v1beta1_experiment_spec.py)
- [sdk/python/v1beta1/kubeflow/katib/models/v1beta1_suggestion_spec.py](sdk/python/v1beta1/kubeflow/katib/models/v1beta1_suggestion_spec.py)
- [sdk/python/v1beta1/kubeflow/katib/models/v1beta1_trial_spec.py](sdk/python/v1beta1/kubeflow/katib/models/v1beta1_trial_spec.py)
- [sdk/python/v1beta1/kubeflow/katib/models/v1beta1_trial_template.py](sdk/python/v1beta1/kubeflow/katib/models/v1beta1_trial_template.py)

</details>



The Suggestion API is a core component of Katib that provides parameter suggestions for hyperparameter tuning and neural architecture search experiments. This page documents the Suggestion API's architecture, interfaces, and workflows for developers working with or extending Katib.

For information about specific suggestion algorithms, see [Suggestion Algorithms](#6.1).

## Overview

The Suggestion API provides an interface for generating trial parameter assignments during hyperparameter optimization. It consists of a gRPC service definition and client implementation that bridges between Kubernetes custom resources and the algorithm implementations.

```mermaid
flowchart TD
    subgraph "Katib Control Plane"
        EC["Experiment Controller"]
        SC["Suggestion Controller"]
        TC["Trial Controller"]
    end
    
    subgraph "Suggestion System"
        SA["Suggestion API"]
        SS["Suggestion Service"]
        SC -->|"Creates/Manages"| SD["Suggestion Deployment"]
        SD -->|"Runs"| SS
        SS -->|"Implements"| SA
    end
    
    subgraph "Custom Resources"
        ECR["Experiment CR"]
        SCR["Suggestion CR"]
        TCR["Trial CR"]
    end
    
    User -->|"Creates"| ECR
    
    ECR -->|"Watched by"| EC
    EC -->|"Creates"| SCR
    SCR -->|"Watched by"| SC
    EC -->|"Creates"| TCR
    TCR -->|"Watched by"| TC
    
    SC -->|"GetSuggestions"| SS
    SS -->|"Returns Parameter Assignments"| SC
    SC -->|"Updates status"| SCR
    EC -->|"Reads assignments from"| SCR
    EC -->|"Applies assignments to"| TCR
```

Sources: [pkg/apis/manager/v1beta1/api.proto:32-48](), [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:63-70]()

## Suggestion Service Interface

The Suggestion API is exposed as a gRPC service with the following methods:

```mermaid
classDiagram
    class Suggestion {
      +GetSuggestions(GetSuggestionsRequest) GetSuggestionsReply
      +ValidateAlgorithmSettings(ValidateAlgorithmSettingsRequest) ValidateAlgorithmSettingsReply
    }
    
    class EarlyStopping {
      +GetEarlyStoppingRules(GetEarlyStoppingRulesRequest) GetEarlyStoppingRulesReply
      +SetTrialStatus(SetTrialStatusRequest) SetTrialStatusReply
      +ValidateEarlyStoppingSettings(ValidateEarlyStoppingSettingsRequest) ValidateEarlyStoppingSettingsReply
    }
    
    class GetSuggestionsRequest {
      +Experiment experiment
      +Trial[] trials
      +int32 current_request_number
      +int32 total_request_number
    }
    
    class GetSuggestionsReply {
      +ParameterAssignments[] parameter_assignments
      +AlgorithmSpec algorithm
      +EarlyStoppingRule[] early_stopping_rules
    }
```

Sources: [pkg/apis/manager/v1beta1/api.proto:32-48](), [pkg/apis/manager/v1beta1/api.proto:307-328]()

### Key Data Types

The Suggestion API uses several key data types for communication:

| Type | Description | Key Fields |
|------|-------------|------------|
| `GetSuggestionsRequest` | Request for new parameter suggestions | `experiment`, `trials`, `current_request_number` |
| `GetSuggestionsReply` | Response with parameter assignments | `parameter_assignments`, `algorithm`, `early_stopping_rules` |
| `ParameterAssignment` | Single parameter assignment | `name`, `value` |
| `Experiment` | Experiment configuration | `name`, `spec` |
| `Trial` | Trial information | `name`, `spec`, `status` |

Sources: [pkg/apis/manager/v1beta1/api.proto:53-56](), [pkg/apis/manager/v1beta1/api.proto:214-218](), [pkg/apis/manager/v1beta1/api.proto:236-239]()

## Suggestion Client

The Suggestion client (`SuggestionClient` interface) provides a high-level interface for Katib controllers to interact with the Suggestion service. It abstracts the gRPC communication and handles type conversions between Kubernetes CRs and gRPC messages.

### Interface Definition

```mermaid
classDiagram
    class SuggestionClient {
        <<interface>>
        +SyncAssignments(suggestion *Suggestion, experiment *Experiment, trials []Trial) error
        +ValidateAlgorithmSettings(suggestion *Suggestion, experiment *Experiment) error
        +ValidateEarlyStoppingSettings(suggestion *Suggestion, experiment *Experiment) error
    }
    
    class General {
        +SyncAssignments(suggestion *Suggestion, experiment *Experiment, trials []Trial) error
        +ValidateAlgorithmSettings(suggestion *Suggestion, experiment *Experiment) error
        +ValidateEarlyStoppingSettings(suggestion *Suggestion, experiment *Experiment) error
        -ConvertExperiment(e *Experiment) *suggestionapi.Experiment
        -ConvertTrials(ts []Trial) []*suggestionapi.Trial
    }
    
    SuggestionClient <|.. General
```

Sources: [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:63-70](), [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:72-78]()

### Key Methods

#### SyncAssignments

The `SyncAssignments` method is used to generate new trial parameter assignments by calling the `GetSuggestions` gRPC method. It handles:

1. Establishing gRPC connection with the Suggestion service
2. Converting Kubernetes objects to gRPC messages
3. Making the gRPC call
4. Processing the response and updating the Suggestion status

```mermaid
sequenceDiagram
    participant Ctrl as SuggestionController
    participant Client as SuggestionClient
    participant gRPC as Suggestion gRPC Service
    participant DB as DB Manager
    
    Ctrl->>Client: SyncAssignments(suggestion, experiment, trials)
    Client->>Client: Convert experiment & trials to gRPC format
    Client->>gRPC: GetSuggestions(request)
    gRPC->>DB: Optional DB queries
    gRPC-->>Client: ParameterAssignments
    
    alt Early Stopping Enabled
        Client->>gRPC: GetEarlyStoppingRules(request)
        gRPC-->>Client: EarlyStoppingRules
    end
    
    Client->>Client: Process assignments and rules
    Client-->>Ctrl: Updated suggestion status
```

Sources: [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:83-198]()

#### ValidateAlgorithmSettings

This method validates that the algorithm settings in an Experiment are valid for the specified algorithm:

1. Connects to the Suggestion service
2. Converts the Experiment to gRPC format
3. Calls the `ValidateAlgorithmSettings` gRPC method
4. Handles various response codes (invalid arguments, unavailable, unimplemented)

Sources: [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:200-246]()

### Type Conversions

The Suggestion client includes several conversion functions to transform Kubernetes custom resources into gRPC messages and vice versa:

- `ConvertExperiment`: Converts Experiment CR to gRPC Experiment
- `ConvertTrials`: Converts Trial CRs to gRPC Trials
- `convertTrialConditionType`: Maps Trial condition types
- `convertObjectiveType`: Maps objective types
- `convertParameterType`: Maps parameter types
- `convertFeasibleSpace`: Converts parameter space definitions
- `convertDistribution`: Maps distribution types

Sources: [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:296-336](), [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:474-502](), [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:399-416]()

## Suggestion Custom Resource

The Suggestion custom resource (CR) stores the configuration and state of a suggestion request.

### Structure

```mermaid
classDiagram
    class Suggestion {
        +ObjectMeta metadata
        +SuggestionSpec spec
        +SuggestionStatus status
    }
    
    class SuggestionSpec {
        +AlgorithmSpec algorithm
        +EarlyStoppingSpec earlyStopping
        +int32 requests
        +ResumePolicyType resumePolicy
    }
    
    class SuggestionStatus {
        +AlgorithmSetting[] algorithmSettings
        +int32 suggestionCount
        +TrialAssignment[] suggestions
        +Time startTime
        +Time completionTime
        +SuggestionCondition[] conditions
    }
    
    class TrialAssignment {
        +ParameterAssignment[] parameterAssignments
        +string name
        +EarlyStoppingRule[] earlyStoppingRules
        +map<string, string> labels
    }
    
    Suggestion "1" *-- "1" SuggestionSpec
    Suggestion "1" *-- "1" SuggestionStatus
    SuggestionStatus "1" *-- "*" TrialAssignment
```

Sources: [pkg/apis/controller/suggestions/v1beta1/suggestion_types.go:28-161]()

### SuggestionSpec

The `SuggestionSpec` defines the configuration for the suggestion request:

- `algorithm`: Configuration for the hyperparameter or NAS algorithm
- `earlyStopping`: Configuration for early stopping (optional)
- `requests`: Number of parameter assignments to generate
- `resumePolicy`: Controls how the suggestion service is resumed (Never, LongRunning, FromVolume)

Sources: [pkg/apis/controller/suggestions/v1beta1/suggestion_types.go:28-42]()

### SuggestionStatus

The `SuggestionStatus` tracks the state of the suggestion request:

- `algorithmSettings`: Algorithm settings that may have been modified by the suggestion service
- `suggestionCount`: Number of parameter assignments generated so far
- `suggestions`: Array of parameter assignments for trials
- `conditions`: Current state of the suggestion (Created, DeploymentReady, Running, Succeeded, Failed)

Sources: [pkg/apis/controller/suggestions/v1beta1/suggestion_types.go:44-80]()

## Workflow

### Parameter Generation Workflow

```mermaid
flowchart TB
    subgraph "Experiment Control Flow"
        E["Experiment"]
        EC["Experiment Controller"]
        SC["Suggestion Controller"] 
        S["Suggestion CR"]
        SS["Suggestion Service"]
        T["Trial CR"]
        
        E -->|"Creates"| EC
        EC -->|"1. Creates"| S
        S -->|"2. Monitored by"| SC
        SC -->|"3. Deploys"| SS
        SC -->|"4. Calls GetSuggestions"| SS
        SS -->|"5. Returns assignments"| SC
        SC -->|"6. Updates status"| S
        EC -->|"7. Reads assignments"| S
        EC -->|"8. Creates"| T
    end
```

Sources: [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:83-198]()

The workflow for generating trial parameter assignments is:

1. The Experiment Controller creates a Suggestion CR based on the Experiment configuration
2. The Suggestion Controller monitors the Suggestion CR
3. The Suggestion Controller deploys the appropriate Suggestion Service based on the algorithm
4. When new assignments are needed, the Suggestion Client calls the `GetSuggestions` method
5. The Suggestion Service generates parameter assignments based on the algorithm
6. The Suggestion Controller updates the Suggestion CR status with the new assignments
7. The Experiment Controller reads the assignments from the Suggestion CR
8. The Experiment Controller creates Trial CRs with the assigned parameters

## Error Handling and Validation

The Suggestion API includes validation for both algorithm settings and early stopping settings. These validations ensure that:

1. The specified algorithm exists and is properly configured
2. The parameter space is valid for the algorithm
3. Early stopping rules are properly configured

The validation flow uses gRPC status codes to communicate different error conditions:

- `codes.InvalidArgument`: Configuration is invalid
- `codes.Unavailable`: Service is not available
- `codes.Unimplemented`: Method is not implemented by the service

Sources: [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:200-246](), [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:248-294]()

## Integration with Early Stopping

The Suggestion API also integrates with Katib's early stopping functionality:

1. When early stopping is enabled, the SuggestionClient calls the `GetEarlyStoppingRules` method
2. The early stopping service generates rules based on current trials
3. The rules are attached to new trial assignments
4. The rules are evaluated during trial execution to determine if a trial should be stopped early

Sources: [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:130-169](), [pkg/apis/controller/suggestions/v1beta1/suggestion_types.go:92-97]()

## Summary

The Suggestion API is a critical component of Katib that:

1. Provides an abstraction for hyperparameter and NAS algorithms
2. Manages the generation of trial parameter assignments
3. Integrates with early stopping for efficient trial execution
4. Converts between Kubernetes custom resources and gRPC messages

Developers can extend Katib by implementing new suggestion algorithms that conform to the Suggestion API interface.

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e-test-tune-api.yaml](.github/workflows/e2e-test-tune-api.yaml)
- [.gitignore](.gitignore)
- [hack/gen-python-sdk/post_gen.py](hack/gen-python-sdk/post_gen.py)
- [pkg/apis/v1beta1/zz_generated.openapi.go](pkg/apis/v1beta1/zz_generated.openapi.go)
- [sdk/python/v1beta1/.gitignore](sdk/python/v1beta1/.gitignore)
- [sdk/python/v1beta1/kubeflow/katib/__init__.py](sdk/python/v1beta1/kubeflow/katib/__init__.py)
- [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py](sdk/python/v1beta1/kubeflow/katib/api/katib_client.py)
- [sdk/python/v1beta1/kubeflow/katib/api/katib_client_test.py](sdk/python/v1beta1/kubeflow/katib/api/katib_client_test.py)
- [sdk/python/v1beta1/kubeflow/katib/api/report_metrics.py](sdk/python/v1beta1/kubeflow/katib/api/report_metrics.py)
- [sdk/python/v1beta1/kubeflow/katib/api/report_metrics_test.py](sdk/python/v1beta1/kubeflow/katib/api/report_metrics_test.py)
- [sdk/python/v1beta1/kubeflow/katib/constants/constants.py](sdk/python/v1beta1/kubeflow/katib/constants/constants.py)
- [sdk/python/v1beta1/kubeflow/katib/types/types.py](sdk/python/v1beta1/kubeflow/katib/types/types.py)
- [sdk/python/v1beta1/kubeflow/katib/utils/utils.py](sdk/python/v1beta1/kubeflow/katib/utils/utils.py)
- [sdk/python/v1beta1/setup.py](sdk/python/v1beta1/setup.py)
- [test/e2e/v1beta1/scripts/gh-actions/run-e2e-tune-api.py](test/e2e/v1beta1/scripts/gh-actions/run-e2e-tune-api.py)
- [test/e2e/v1beta1/scripts/gh-actions/setup-katib.sh](test/e2e/v1beta1/scripts/gh-actions/setup-katib.sh)
- [test/unit/v1beta1/requirements.txt](test/unit/v1beta1/requirements.txt)

</details>



The Katib Python SDK provides a programmatic interface for creating, managing, and monitoring hyperparameter tuning and neural architecture search experiments in Kubernetes. This document explains how to use the SDK to interact with Katib services, define experiment parameters, and analyze results.

For information about the Katib system architecture, see [System Architecture](#2).

## Installation

The Katib Python SDK can be installed using pip:

```bash
pip install kubeflow-katib
```

For additional features such as HuggingFace integration:

```bash
pip install 'kubeflow-katib[huggingface]'
```

The SDK requires Python 3.8 or later and has the following dependencies:

- kubernetes>=27.2.0
- grpcio>=1.64.1
- protobuf>=4.21.12,<5
- kubeflow-training==1.9.0

Sources: [sdk/python/v1beta1/setup.py:20-29](), [test/unit/v1beta1/requirements.txt:1-4]()

## SDK Architecture

The Katib Python SDK acts as a client-side interface to the Katib system running in a Kubernetes cluster. It translates Python method calls into operations on Kubernetes custom resources.

```mermaid
graph TD
    User["User Code"] --> |"Uses"| SDK["Katib Python SDK"]
    
    subgraph "SDK Components"
        Client["KatibClient"]
        Models["Resource Models"]
        SearchSpace["Search Space Utilities"]
        Metrics["Metrics Reporting"]
    end
    
    SDK --> Client
    SDK --> Models
    SDK --> SearchSpace
    SDK --> Metrics
    
    Client --> |"Creates/Gets/Lists"| K8sAPI["Kubernetes API"]
    Client --> |"Reports metrics via gRPC"| DBManager["DB Manager Service"]
    
    K8sAPI --> |"Creates"| Experiment["Experiment CR"]
    K8sAPI --> |"Creates"| Trial["Trial CR"]
    K8sAPI --> |"Creates"| Suggestion["Suggestion CR"]
    
    classDef component fill:#f9f,stroke:#333,stroke-width:2px;
    class Client,Models,SearchSpace,Metrics component;
```

Sources: [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:46-89](), [sdk/python/v1beta1/kubeflow/katib/__init__.py:1-84]()

## Main Components

### KatibClient

The core class of the SDK is `KatibClient`, which manages communication with Katib components in Kubernetes:

```mermaid
classDiagram
    class KatibClient {
        +in_cluster: bool
        +namespace: str
        +custom_api: CustomObjectsApi
        +core_api: CoreV1Api
        +api_client: ApiClient
        +create_experiment(experiment, namespace)
        +tune(name, objective, parameters, ...)
        +get_experiment(name, namespace, timeout)
        +list_experiments(namespace, timeout)
        +get_experiment_conditions(name, namespace, ...)
        +delete_experiment(name, namespace, timeout)
        +get_trial(name, namespace, timeout)
        +list_trials(experiment_name, namespace, timeout)
        +get_trial_metrics(name, namespace, timeout)
        +wait_for_experiment_condition(name, namespace, ...)
    }
```

The `KatibClient` initializes with local kube-config settings or in-cluster configuration, allowing it to work in both development environments and when running inside a Kubernetes pod.

Sources: [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:46-89]()

### Resource Models

The SDK provides model classes that represent Katib resources:

- `V1beta1Experiment` - Represents a hyperparameter tuning or neural architecture search experiment
- `V1beta1Trial` - Represents a single training run with specific parameter values
- `V1beta1Suggestion` - Represents parameters suggested by optimization algorithms
- `V1beta1ParameterSpec` - Defines a parameter to be tuned and its search space
- And many more related types

Sources: [sdk/python/v1beta1/kubeflow/katib/__init__.py:30-70]()

### Search Space Definition

The SDK provides utilities for defining hyperparameter search spaces:

```python
import kubeflow.katib as katib

# Define hyperparameter search spaces
parameters = {
    "learning_rate": katib.search.double(min=0.01, max=0.05),
    "batch_size": katib.search.int(min=32, max=128),
    "optimizer": katib.search.categorical(["sgd", "adam", "ftrl"])
}
```

Sources: [sdk/python/v1beta1/kubeflow/katib/__init__.py:79]()

### Metrics Reporting

The SDK provides a function for reporting metrics from trials:

```python
from kubeflow.katib import report_metrics

# Report metrics to Katib DB
report_metrics({"accuracy": 0.95, "loss": 0.1})
```

Sources: [sdk/python/v1beta1/kubeflow/katib/api/report_metrics.py:26-82]()

## Basic Usage

### Creating an Experiment

There are two main approaches to creating experiments with the SDK:

1. Using the `create_experiment()` method with a fully defined experiment specification:

```python
from kubeflow.katib import KatibClient
from kubeflow.katib import V1beta1Experiment, V1beta1ExperimentSpec, V1beta1AlgorithmSpec, 
                           V1beta1ObjectiveSpec, V1beta1ParameterSpec, V1beta1FeasibleSpace

# Initialize the client
katib_client = KatibClient()

# Create experiment specification
experiment = V1beta1Experiment(
    api_version="kubeflow.org/v1beta1",
    kind="Experiment",
    metadata={"name": "my-experiment", "namespace": "my-namespace"},
    spec=V1beta1ExperimentSpec(
        max_trial_count=12,
        parallel_trial_count=3,
        algorithm=V1beta1AlgorithmSpec(algorithm_name="random"),
        objective=V1beta1ObjectiveSpec(
            type="maximize",
            objective_metric_name="accuracy",
            goal=0.99
        ),
        parameters=[
            V1beta1ParameterSpec(
                name="learning_rate",
                parameter_type="double",
                feasible_space=V1beta1FeasibleSpace(min="0.01", max="0.05")
            ),
            V1beta1ParameterSpec(
                name="batch_size",
                parameter_type="int",
                feasible_space=V1beta1FeasibleSpace(min="32", max="128")
            )
        ],
        # Trial template would be defined here
    )
)

# Create the experiment
katib_client.create_experiment(experiment, namespace="my-namespace")
```

2. Using the simplified `tune()` method:

```python
from kubeflow.katib import KatibClient, search

# Initialize the client
katib_client = KatibClient()

# Define an objective function
def objective(parameters):
    learning_rate = float(parameters["learning_rate"])
    batch_size = int(parameters["batch_size"])
    
    # Your training code here
    accuracy = train_model(learning_rate, batch_size)
    
    # Report the result
    print(f"accuracy={accuracy}")

# Create an experiment using the tune API
katib_client.tune(
    name="my-experiment",
    objective=objective,
    parameters={
        "learning_rate": search.double(min=0.01, max=0.05),
        "batch_size": search.int(min=32, max=128)
    },
    objective_metric_name="accuracy",
    objective_type="maximize",
    max_trial_count=12,
    parallel_trial_count=3
)
```

Sources: [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:103-169](), [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:178-706]()

### Advanced Usage: Distributed Training with PyTorchJob

The SDK supports distributed training with PyTorchJob:

```python
from kubeflow.katib import KatibClient, search
from kubeflow.katib.types.types import TrainerResources

# Initialize the client
katib_client = KatibClient()

# Create a distributed training experiment
katib_client.tune(
    name="distributed-training",
    objective=objective_function,
    parameters=parameters,
    objective_metric_name="accuracy",
    resources_per_trial=TrainerResources(
        num_workers=4,              # Number of worker nodes
        num_procs_per_worker=2,     # Processes per worker
        resources_per_worker={      # Resources for each worker
            "cpu": "2",
            "memory": "4Gi",
            "gpu": "1"
        }
    )
)
```

Sources: [sdk/python/v1beta1/kubeflow/katib/types/types.py:1-11](), [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:452-458]()

### Advanced Usage: LLM Fine-tuning with HuggingFace

The SDK provides integration with HuggingFace for LLM fine-tuning:

```python
from kubeflow.katib import KatibClient, search
from kubeflow.katib.types.types import TrainerResources
from kubeflow.storage_initializer.hugging_face import (
    HuggingFaceModelParams,
    HuggingFaceDatasetParams,
    HuggingFaceTrainerParams
)
import transformers

# Initialize the client
katib_client = KatibClient()

# Create an LLM fine-tuning experiment
katib_client.tune(
    name="llm-tuning",
    model_provider_parameters=HuggingFaceModelParams(
        model_uri="hf://google-bert/bert-base-cased",
        transformer_type=transformers.AutoModelForSequenceClassification,
        num_labels=5
    ),
    dataset_provider_parameters=HuggingFaceDatasetParams(
        repo_id="yelp_review_full",
        split="train[:3000]"
    ),
    trainer_parameters=HuggingFaceTrainerParams(
        training_parameters=transformers.TrainingArguments(
            output_dir="output",
            learning_rate=search.double(min=1e-05, max=5e-05),
            per_device_train_batch_size=search.int(min=16, max=64)
        )
    ),
    resources_per_trial=TrainerResources(
        num_workers=2,
        num_procs_per_worker=1,
        resources_per_worker={"gpu": "1"}
    )
)
```

Sources: [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:521-698]()

## Monitoring Experiments

### Getting Experiment Status

```python
# Get experiment details
experiment = katib_client.get_experiment("my-experiment", namespace="my-namespace")

# Check experiment status
print(f"Status: {experiment.status.conditions}")
print(f"Trials: {experiment.status.trials} total, {experiment.status.trials_succeeded} succeeded")

# Get optimal trial
if experiment.status.current_optimal_trial:
    print(f"Best parameters: {experiment.status.current_optimal_trial.parameter_assignments}")
    print(f"Best metrics: {experiment.status.current_optimal_trial.observation.metrics}")
```

Sources: [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:708-748](), [sdk/python/v1beta1/kubeflow/katib/utils/utils.py:69-86]()

### Waiting for Experiment Completion

```python
# Wait for experiment to finish
experiment = katib_client.wait_for_experiment_condition(
    name="my-experiment",
    namespace="my-namespace",
    timeout=3600,  # Timeout in seconds
)
```

Sources: [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:825-890]()

### Listing Trials and Getting Metrics

```python
# List all trials for an experiment
trials = katib_client.list_trials("my-experiment", namespace="my-namespace")

# Get metrics for a specific trial
metrics = katib_client.get_trial_metrics("my-trial", namespace="my-namespace")
```

Sources: [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:891-1025]()

## Workflow

The following sequence diagram illustrates the typical workflow when using the Katib Python SDK:

```mermaid
sequenceDiagram
    participant U as "User Code"
    participant SDK as "Katib SDK"
    participant K8S as "Kubernetes API"
    participant CTRL as "Katib Controllers"
    participant DBMGR as "DB Manager"
    
    U->>SDK: Create KatibClient
    U->>SDK: Define search space
    U->>SDK: Define objective function
    U->>SDK: Call tune()
    SDK->>K8S: Create Experiment CR
    K8S->>CTRL: Experiment created event
    CTRL->>K8S: Create Suggestion CR
    CTRL->>K8S: Create Trial CRs
    CTRL->>K8S: Create Training Jobs
    
    loop For each Trial
        K8S-->>SDK: Training Job executes objective function
        SDK->>DBMGR: Report metrics
        DBMGR-->>CTRL: Metrics available
    end
    
    U->>SDK: wait_for_experiment_condition()
    SDK->>K8S: Poll Experiment status
    K8S-->>SDK: Return Experiment status
    SDK-->>U: Return when condition met
    
    U->>SDK: get_experiment()
    SDK->>K8S: Get Experiment CR
    K8S-->>SDK: Return Experiment
    SDK-->>U: Return Experiment object
```

Sources: [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:178-706](), [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:825-890]()

## API Reference

### KatibClient Methods

| Method | Description |
|--------|-------------|
| `__init__(config_file=None, context=None, client_configuration=None, namespace=None)` | Initialize the client with Kubernetes configuration |
| `create_experiment(experiment, namespace=None)` | Create a new Katib Experiment |
| `tune(name, ...)` | High-level API to create hyperparameter tuning experiments |
| `get_experiment(name, namespace=None, timeout=120)` | Get an existing Experiment |
| `list_experiments(namespace=None, timeout=120)` | List all Experiments in a namespace |
| `delete_experiment(name, namespace=None, timeout=120)` | Delete an Experiment |
| `get_suggestion(name, namespace=None, timeout=120)` | Get a Suggestion |
| `get_trial(name, namespace=None, timeout=120)` | Get a Trial |
| `list_trials(experiment_name, namespace=None, timeout=120)` | List all Trials for an Experiment |
| `get_trial_metrics(name, namespace=None, timeout=120)` | Get metrics for a Trial |
| `wait_for_experiment_condition(name, namespace=None, condition=None, timeout=600)` | Wait for an Experiment to reach a condition |

Sources: [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:46-1025]()

### Search Space Functions

| Function | Description |
|----------|-------------|
| `search.int(min, max, step=None)` | Define an integer parameter search space |
| `search.double(min, max, step=None)` | Define a floating-point parameter search space |
| `search.categorical(values)` | Define a categorical parameter search space |
| `search.discrete(values)` | Define a discrete parameter search space |

Sources: [sdk/python/v1beta1/kubeflow/katib/__init__.py:79]()

## Integration with Training Operators

The Katib SDK integrates with various Kubernetes training operators, such as PyTorchJob for distributed training:

```mermaid
graph TD
    SDK["Katib SDK"] --> |"Creates"| EXP["Experiment CR"]
    EXP --> |"Managed by"| CTRL["Experiment Controller"]
    CTRL --> |"Creates"| TRIAL["Trial CR"]
    TRIAL --> |"Managed by"| TCTRL["Trial Controller"]
    
    subgraph "Training Backends"
        TCTRL --> |"Creates"| JOB["Kubernetes Job"]
        TCTRL --> |"Creates"| PTJOB["PyTorchJob"]
        TCTRL --> |"Can create"| OTHERJOBS["Other Job Types"]
    end
    
    JOB --> |"Runs"| CONTAINER["Container with Objective Function"]
    PTJOB --> |"Runs"| DISTRIBUTED["Distributed Training"]
    
    CONTAINER --> |"Reports via"| METRICS["Metrics Collector"]
    DISTRIBUTED --> |"Reports via"| METRICS
    
    METRICS --> |"Stores in"| DB["Katib DB"]
```

Sources: [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:452-518](), [sdk/python/v1beta1/kubeflow/katib/utils/utils.py:311-353]()

## Conclusion

The Katib Python SDK provides a powerful interface for running hyperparameter tuning and neural architecture search experiments on Kubernetes. It offers both low-level APIs for fine-grained control and high-level utilities like `tune()` for simplicity. The SDK supports various training backends, custom objective functions, and integrations with frameworks like HuggingFace for LLM fine-tuning.

For more information about specific Katib components, refer to [System Architecture](#2) and [Suggestion Algorithms](#6).

---

# Page: SDK Installation and Setup

# SDK Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e-test-tune-api.yaml](.github/workflows/e2e-test-tune-api.yaml)
- [.gitignore](.gitignore)
- [hack/gen-python-sdk/post_gen.py](hack/gen-python-sdk/post_gen.py)
- [pkg/apis/v1beta1/zz_generated.openapi.go](pkg/apis/v1beta1/zz_generated.openapi.go)
- [sdk/python/v1beta1/.gitignore](sdk/python/v1beta1/.gitignore)
- [sdk/python/v1beta1/kubeflow/katib/__init__.py](sdk/python/v1beta1/kubeflow/katib/__init__.py)
- [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py](sdk/python/v1beta1/kubeflow/katib/api/katib_client.py)
- [sdk/python/v1beta1/kubeflow/katib/api/katib_client_test.py](sdk/python/v1beta1/kubeflow/katib/api/katib_client_test.py)
- [sdk/python/v1beta1/kubeflow/katib/api/report_metrics.py](sdk/python/v1beta1/kubeflow/katib/api/report_metrics.py)
- [sdk/python/v1beta1/kubeflow/katib/api/report_metrics_test.py](sdk/python/v1beta1/kubeflow/katib/api/report_metrics_test.py)
- [sdk/python/v1beta1/kubeflow/katib/constants/constants.py](sdk/python/v1beta1/kubeflow/katib/constants/constants.py)
- [sdk/python/v1beta1/kubeflow/katib/types/types.py](sdk/python/v1beta1/kubeflow/katib/types/types.py)
- [sdk/python/v1beta1/kubeflow/katib/utils/utils.py](sdk/python/v1beta1/kubeflow/katib/utils/utils.py)
- [sdk/python/v1beta1/setup.py](sdk/python/v1beta1/setup.py)
- [test/e2e/v1beta1/scripts/gh-actions/run-e2e-tune-api.py](test/e2e/v1beta1/scripts/gh-actions/run-e2e-tune-api.py)
- [test/e2e/v1beta1/scripts/gh-actions/setup-katib.sh](test/e2e/v1beta1/scripts/gh-actions/setup-katib.sh)
- [test/unit/v1beta1/requirements.txt](test/unit/v1beta1/requirements.txt)

</details>



This page provides instructions for installing and configuring the Katib Python SDK, which allows you to programmatically interact with the Kubeflow Katib hyperparameter tuning system. The SDK enables users to create and manage experiments, retrieve results, and integrate Katib into Python applications and notebooks.

For information about how to use the SDK to create and manage experiments, see [Creating and Managing Experiments](#4.2).

## Installation Options

The Katib SDK is packaged as `kubeflow-katib` and can be installed using pip. There are two installation options:

### Basic Installation

For standard use cases, you can install the Katib SDK with:

```bash
pip install kubeflow-katib
```

This installs the core SDK with all required dependencies.

### Installation with HuggingFace Integration

For users who want to leverage Katib's integration with HuggingFace transformers for LLM optimization, install with the huggingface extra:

```bash
pip install "kubeflow-katib[huggingface]"
```

This installs additional dependencies required for working with HuggingFace models and datasets.

Sources: [sdk/python/v1beta1/setup.py:57-92](), [test/unit/v1beta1/requirements.txt:1-4]()

## SDK Dependencies

The Katib SDK requires the following primary dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| kubernetes | >=27.2.0 | Kubernetes API client |
| grpcio | >=1.64.1 | gRPC for API communication |
| protobuf | >=4.21.12,<5 | Protocol buffers for serialization |
| kubeflow-training | ==1.9.0 | Training operator integration |

Additional dependencies are installed automatically when you install the SDK.

Sources: [sdk/python/v1beta1/setup.py:20-29]()

## SDK Architecture and Components

### SDK Component Diagram

```mermaid
graph TD
    User(["User Code"]) --> |"Uses"| KatibClient["KatibClient"]
    
    subgraph "Katib SDK Modules"
        KatibClient --> |"Uses"| K8sClient["Kubernetes Client"]
        KatibClient --> |"Uses"| DbClient["DB Manager Client (gRPC)"]
        KatibClient --> |"Uses"| Models["Katib Models"]
        KatibClient --> |"Uses"| Utils["Utility Functions"]
        KatibClient --> |"Uses"| Constants["Constants"]
        Utils --> |"Uses"| Constants
    end
    
    K8sClient --> |"Creates/Manages"| K8sAPI["Kubernetes API"]
    DbClient --> |"Queries"| DbManager["Katib DB Manager"]
    
    subgraph "Katib Control Plane"
        K8sAPI --> |"Watched by"| Controllers["Katib Controllers"]
        Controllers --> |"Access"| DbManager
    end
    
    classDef module fill:#f9f,stroke:#333,stroke-width:1px;
    class KatibClient,K8sClient,DbClient,Models,Utils,Constants module;
```

Sources: [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:46-89](), [sdk/python/v1beta1/kubeflow/katib/__init__.py:1-84]()

### Key Components

The SDK consists of several components:

1. **KatibClient** - Main interface for interacting with Katib
2. **Models** - Python classes representing Katib resources
3. **Utility Functions** - Helper functions
4. **Constants** - Configuration constants
5. **Types** - Custom type definitions
6. **Search Functions** - Functions for defining hyperparameter search spaces

Sources: [sdk/python/v1beta1/kubeflow/katib/__init__.py:72-83]()

## Client Configuration

### Initializing KatibClient

The `KatibClient` class provides the main interface to interact with Katib. Here are the available configuration options when initializing the client:

```mermaid
classDiagram
    class KatibClient {
        +__init__(config_file, context, client_configuration, namespace)
        +create_experiment(experiment, namespace)
        +tune(name, objective, parameters, ...)
        +get_experiment(name, namespace, timeout)
        +list_experiments(namespace, timeout)
        +get_experiment_conditions(name, namespace, experiment, timeout)
    }
```

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `config_file` | Path to the kube-config file | `~/.kube/config` |
| `context` | Active Kubernetes context | Current context from kube-config |
| `client_configuration` | Client configuration for Kubernetes authentication | `None` |
| `namespace` | Target Kubernetes namespace | Determined automatically* |

*If running inside a Kubernetes pod, the namespace is detected from the service account, otherwise it defaults to `"default"`.

Sources: [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:46-89](), [sdk/python/v1beta1/kubeflow/katib/utils/utils.py:36-56]()

### Authentication Flow

```mermaid
flowchart TD
    Start["KatibClient Initialization"] --> InK8s{"Running in\nKubernetes?"}
    
    InK8s -->|"Yes"| LoadInCluster["Load in-cluster\nconfiguration"]
    InK8s -->|"No"| ConfigFile{"Config file\nprovided?"}
    
    ConfigFile -->|"Yes"| LoadKubeConfig["Load kube-config\nwith file path"]
    ConfigFile -->|"No"| LoadDefaultKubeConfig["Load default\nkube-config"]
    
    LoadInCluster --> CreateClient["Create Kubernetes\nAPI client"]
    LoadKubeConfig --> CreateClient
    LoadDefaultKubeConfig --> CreateClient
    
    CreateClient --> InitCustomAPI["Initialize\nCustomObjectsApi"]
    CreateClient --> InitCoreAPI["Initialize\nCoreV1Api"]
    
    InitCustomAPI --> Ready["Client Ready"]
    InitCoreAPI --> Ready
```

Sources: [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:74-86]()

## Basic Usage

After installing and configuring the SDK, you can use it to interact with Katib. Here's a basic example of creating a client:

```python
from kubeflow.katib import KatibClient

# Create client with default configuration
client = KatibClient()

# Or specify configuration parameters
client = KatibClient(
    config_file="/path/to/kubeconfig",
    namespace="my-namespace"
)
```

The client can then be used to create and manage experiments, as described in the [Creating and Managing Experiments](#4.2) page.

## Importing Key Components

The SDK provides convenient imports through its top-level module:

```python
# Main client
from kubeflow.katib import KatibClient

# For distributed training
from kubeflow.katib import TrainerResources

# For defining hyperparameter search spaces
import kubeflow.katib.api.search as search

# For reporting metrics directly
from kubeflow.katib import report_metrics

# Predefined base images
from kubeflow.katib.constants.constants import BASE_IMAGE_PYTORCH
from kubeflow.katib.constants.constants import BASE_IMAGE_TENSORFLOW
from kubeflow.katib.constants.constants import BASE_IMAGE_TENSORFLOW_GPU
```

Sources: [sdk/python/v1beta1/kubeflow/katib/__init__.py:72-83](), [hack/gen-python-sdk/post_gen.py:40-59]()

## Reporting Metrics

The SDK provides a function to directly report metrics from your training code to Katib:

```python
from kubeflow.katib import report_metrics

# Report metrics
report_metrics(
    metrics={"loss": 0.05, "accuracy": 0.95},
    db_manager_address="katib-db-manager.kubeflow:6789"  # Optional
)
```

This is useful when you want to implement custom metric collection logic in your training code.

Sources: [sdk/python/v1beta1/kubeflow/katib/api/report_metrics.py:26-82]()

## Integration with Kubeflow Training Operator

The Katib SDK integrates with the Kubeflow Training Operator through the `TrainerResources` class, which allows you to configure distributed training for your hyperparameter tuning experiments:

```python
from kubeflow.katib import TrainerResources

# Configure distributed training resources
resources = TrainerResources(
    num_workers=4,                      # Number of worker pods
    num_procs_per_worker=2,             # Number of processes per worker
    resources_per_worker={              # Resources per worker pod
        "cpu": "2",
        "memory": "4Gi",
        "gpu": "1"
    }
)
```

This configuration can be used with the `tune()` method to create experiments that run distributed training jobs.

Sources: [sdk/python/v1beta1/kubeflow/katib/types/types.py:1-11](), [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:308-358]()

## Verification

To verify that the SDK is correctly installed and configured:

```python
from kubeflow.katib import KatibClient
import logging

# Enable verbose logging
logging.basicConfig()
log = logging.getLogger("kubeflow.katib.api.katib_client")
log.setLevel(logging.DEBUG)

# Create client
client = KatibClient()

# List experiments in the default namespace
experiments = client.list_experiments()
print(f"Found {len(experiments)} experiments")
```

If the client can successfully connect and retrieve data, your SDK installation and configuration are working properly.

---

# Page: Creating and Managing Experiments

# Creating and Managing Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e-test-tune-api.yaml](.github/workflows/e2e-test-tune-api.yaml)
- [.gitignore](.gitignore)
- [docs/images-location.md](docs/images-location.md)
- [examples/v1beta1/kubeflow-pipelines/early-stopping.ipynb](examples/v1beta1/kubeflow-pipelines/early-stopping.ipynb)
- [examples/v1beta1/resume-experiment/long-running-resume.yaml](examples/v1beta1/resume-experiment/long-running-resume.yaml)
- [examples/v1beta1/sdk/cmaes-and-resume-policies.ipynb](examples/v1beta1/sdk/cmaes-and-resume-policies.ipynb)
- [examples/v1beta1/sdk/nas-with-darts.ipynb](examples/v1beta1/sdk/nas-with-darts.ipynb)
- [hack/gen-python-sdk/post_gen.py](hack/gen-python-sdk/post_gen.py)
- [manifests/v1beta1/installs/katib-cert-manager/katib-config.yaml](manifests/v1beta1/installs/katib-cert-manager/katib-config.yaml)
- [manifests/v1beta1/installs/katib-external-db/katib-config.yaml](manifests/v1beta1/installs/katib-external-db/katib-config.yaml)
- [manifests/v1beta1/installs/katib-leader-election/katib-config.yaml](manifests/v1beta1/installs/katib-leader-election/katib-config.yaml)
- [manifests/v1beta1/installs/katib-openshift/katib-config.yaml](manifests/v1beta1/installs/katib-openshift/katib-config.yaml)
- [manifests/v1beta1/installs/katib-standalone-postgres/katib-config.yaml](manifests/v1beta1/installs/katib-standalone-postgres/katib-config.yaml)
- [manifests/v1beta1/installs/katib-standalone/katib-config.yaml](manifests/v1beta1/installs/katib-standalone/katib-config.yaml)
- [pkg/apis/v1beta1/zz_generated.openapi.go](pkg/apis/v1beta1/zz_generated.openapi.go)
- [pkg/util/v1beta1/katibconfig/config_test.go](pkg/util/v1beta1/katibconfig/config_test.go)
- [sdk/python/v1beta1/.gitignore](sdk/python/v1beta1/.gitignore)
- [sdk/python/v1beta1/kubeflow/katib/__init__.py](sdk/python/v1beta1/kubeflow/katib/__init__.py)
- [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py](sdk/python/v1beta1/kubeflow/katib/api/katib_client.py)
- [sdk/python/v1beta1/kubeflow/katib/api/katib_client_test.py](sdk/python/v1beta1/kubeflow/katib/api/katib_client_test.py)
- [sdk/python/v1beta1/kubeflow/katib/api/report_metrics.py](sdk/python/v1beta1/kubeflow/katib/api/report_metrics.py)
- [sdk/python/v1beta1/kubeflow/katib/api/report_metrics_test.py](sdk/python/v1beta1/kubeflow/katib/api/report_metrics_test.py)
- [sdk/python/v1beta1/kubeflow/katib/constants/constants.py](sdk/python/v1beta1/kubeflow/katib/constants/constants.py)
- [sdk/python/v1beta1/kubeflow/katib/types/types.py](sdk/python/v1beta1/kubeflow/katib/types/types.py)
- [sdk/python/v1beta1/kubeflow/katib/utils/utils.py](sdk/python/v1beta1/kubeflow/katib/utils/utils.py)
- [sdk/python/v1beta1/setup.py](sdk/python/v1beta1/setup.py)
- [test/e2e/v1beta1/scripts/gh-actions/run-e2e-tune-api.py](test/e2e/v1beta1/scripts/gh-actions/run-e2e-tune-api.py)
- [test/e2e/v1beta1/scripts/gh-actions/setup-katib.sh](test/e2e/v1beta1/scripts/gh-actions/setup-katib.sh)
- [test/unit/v1beta1/requirements.txt](test/unit/v1beta1/requirements.txt)

</details>



This page explains how to programmatically create and manage Katib experiments using the Python SDK. It covers the installation and setup of the SDK, creating different types of experiments, monitoring their status, and retrieving results. For information about the Experiment API itself, see [Experiment API](#3.1).

## Installation and Setup

Before creating Katib experiments, you need to install the Katib Python SDK package. The SDK comes with all the necessary dependencies to interact with Katib.

```bash
pip install kubeflow-katib
```

For advanced use cases with external models and datasets (like HuggingFace integration), install additional dependencies:

```bash
pip install "kubeflow-katib[huggingface]"
```

Sources:
- [sdk/python/v1beta1/setup.py:20-28]()
- [sdk/python/v1beta1/setup.py:89-91]()
- [test/unit/v1beta1/requirements.txt:1-4]()

## Key Components for Experiment Management

The Katib Python SDK provides a client interface to interact with the Katib system. The primary class for creating and managing experiments is `KatibClient`.

```mermaid
graph TD
    User["User Code"] -->|"Creates"| KC["KatibClient"]
    KC -->|"create_experiment()"| E["Experiment"]
    KC -->|"get_experiment()"| E
    KC -->|"wait_for_experiment_condition()"| E
    KC -->|"list_experiments()"| EL["Experiment List"]
    KC -->|"tune()"| E
    KC -->|"get_experiment_conditions()"| EC["Experiment Conditions"]
    KC -->|"get_optimal_hyperparameters()"| OH["Optimal Hyperparameters"]
    KC -->|"get_trial_metrics()"| M["Trial Metrics"]

    subgraph "Experiment Management"
        E
        EL
        EC
        OH
        M
    end
```

Sources:
- [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:46-49]()
- [sdk/python/v1beta1/kubeflow/katib/__init__.py:72-73]()

## Creating Experiments

There are two main ways to create experiments with the Katib SDK:

1. Using the `create_experiment()` method with an `Experiment` object
2. Using the higher-level `tune()` method for hyperparameter optimization

### Basic Experiment Creation

To create an experiment, you first instantiate a `KatibClient` and then use the `create_experiment()` method:

```python
from kubeflow.katib import KatibClient
from kubeflow.katib import V1beta1Experiment

# Create a Katib client
katib_client = KatibClient()

# Create an Experiment object
experiment = V1beta1Experiment(...)

# Create the experiment
katib_client.create_experiment(experiment, namespace="kubeflow")
```

The `V1beta1Experiment` object requires detailed configuration including algorithm settings, metrics collectors, parameters, and trial templates. For a complete example, see the documentation in [Experiment API](#3.1).

Sources:
- [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:103-161]()
- [examples/v1beta1/sdk/nas-with-darts.ipynb:283-297]()

### Using the Tune API

The `tune()` method provides a simpler interface for hyperparameter optimization:

```mermaid
flowchart TD
    User["User Code"] -->|"Calls tune()"| KatibClient
    
    subgraph "tune() Method"
        KatibClient -->|"Validates Input"| CheckInputs["Validate Input"]
        CheckInputs -->|"If custom objective"| ObjectiveFunc["Process Objective Function"]
        CheckInputs -->|"If external models"| ExternalModel["Configure External Models"]
        ObjectiveFunc -->|"Creates"| ExperimentObj["Experiment Object"]
        ExternalModel -->|"Creates"| ExperimentObj
        ExperimentObj -->|"Passed to"| CreateExp["create_experiment()"]
    end
    
    CreateExp -->|"Creates"| K8s["Kubernetes Resources"]
    K8s -->|"RunsTrials"| Results["Experiment Results"]
```

The `tune()` method supports two different usage patterns:

1. **Custom objective function**: You provide a custom objective function and a parameter search space.
2. **External models and datasets**: You provide model provider parameters, dataset provider parameters, and trainer parameters (currently supporting HuggingFace).

#### Example with Custom Objective Function:

```python
from kubeflow.katib import KatibClient, search

def objective(parameters):
    """Simple objective function that calculates a result to optimize."""
    result = 4 * parameters["a"] - parameters["b"]**2
    print(f"result={result}")

# Define hyperparameter search space
parameters = {
    "a": search.int(min=10, max=20),
    "b": search.double(min=0.1, max=0.2)
}

# Create client and run tuning
katib_client = KatibClient()
katib_client.tune(
    name="my-experiment",
    objective=objective,
    parameters=parameters,
    objective_metric_name="result",
    algorithm_name="random"
)
```

#### Example with External Models and Datasets:

```python
from kubeflow.katib import KatibClient, search, TrainerResources
from kubeflow.storage_initializer.hugging_face import (
    HuggingFaceDatasetParams,
    HuggingFaceModelParams,
    HuggingFaceTrainerParams
)
import transformers

katib_client = KatibClient()
katib_client.tune(
    name="hf-tuning",
    model_provider_parameters=HuggingFaceModelParams(
        model_uri="hf://bert-base-uncased",
        transformer_type=transformers.AutoModelForSequenceClassification,
        num_labels=5
    ),
    dataset_provider_parameters=HuggingFaceDatasetParams(
        repo_id="glue",
        split="train[:1000]"
    ),
    trainer_parameters=HuggingFaceTrainerParams(
        training_parameters=transformers.TrainingArguments(
            learning_rate=search.double(min=1e-5, max=5e-5),
            num_train_epochs=search.int(min=1, max=3)
        )
    ),
    resources_per_trial=TrainerResources(
        num_workers=2,
        num_procs_per_worker=1,
        resources_per_worker={"gpu": "1"}
    )
)
```

Sources:
- [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:178-706]()
- [test/unit/v1beta1/kubeflow/katib/api/katib_client_test.py:304-543]()
- [test/e2e/v1beta1/scripts/gh-actions/run-e2e-tune-api.py:16-117]()

## Monitoring and Managing Experiments

### Getting Experiment Status

To get the current status of an experiment:

```python
experiment = katib_client.get_experiment("experiment-name", "namespace")
```

You can also get the experiment's conditions:

```python
conditions = katib_client.get_experiment_conditions("experiment-name", "namespace")
```

To check if an experiment is complete:

```python
is_succeeded = katib_client.is_experiment_succeeded("experiment-name", "namespace")
is_failed = katib_client.is_experiment_failed("experiment-name", "namespace")
```

Sources:
- [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:708-748]()
- [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:799-883]()

### Waiting for Experiment Completion

Wait for an experiment to reach a specific condition:

```python
experiment = katib_client.wait_for_experiment_condition(
    name="experiment-name",
    namespace="namespace",
    condition_type="Succeeded",  # Or "Failed", "Created", etc.
    timeout=1800
)
```

Sources:
- [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:906-1029]()

### Listing Experiments

To get a list of all experiments in a namespace:

```python
experiments = katib_client.list_experiments(namespace="namespace")
```

Sources:
- [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:750-797]()

## Working with Experiment Results

### Getting Optimal Hyperparameters

When an experiment completes successfully, you can retrieve the optimal hyperparameters:

```python
optimal_hp = katib_client.get_optimal_hyperparameters("experiment-name", "namespace")
```

The result contains the optimal parameter assignments and their corresponding metrics.

Sources:
- [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:1267-1308]()

### Getting Trial Metrics

You can retrieve the metrics for a specific trial:

```python
metrics = katib_client.get_trial_metrics("trial-name", "namespace")
```

Sources:
- [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:1031-1078]()

### Reporting Metrics from Trial Containers

If you're building a custom training container, you can report metrics directly to Katib using:

```python
from kubeflow.katib import report_metrics

# Report metrics to Katib
report_metrics({"accuracy": 0.95, "loss": 0.05})
```

This function automatically detects the trial name from environment variables set by Katib.

Sources:
- [sdk/python/v1beta1/kubeflow/katib/api/report_metrics.py:26-82]()
- [sdk/python/v1beta1/kubeflow/katib/api/report_metrics_test.py:17-54]()

## Experiment Configuration Details

### Experiment Parameters and Structure

An experiment consists of these key components:

```mermaid
classDiagram
    class Experiment {
        +metadata: V1ObjectMeta
        +spec: ExperimentSpec
        +status: ExperimentStatus
    }
    
    class ExperimentSpec {
        +objective: ObjectiveSpec
        +algorithm: AlgorithmSpec
        +parameters: List[ParameterSpec]
        +trialTemplate: TrialTemplate
        +metricsCollectorSpec: MetricsCollectorSpec
        +parallelTrialCount: int
        +maxTrialCount: int
        +resumePolicy: String
        +earlyStoppingSpec: EarlyStoppingSpec
    }
    
    class ParameterSpec {
        +name: String
        +parameterType: String
        +feasibleSpace: FeasibleSpace
    }
    
    class TrialTemplate {
        +primaryContainerName: String
        +trialParameters: List[TrialParameterSpec]
        +trialSpec: Object
        +retain: Boolean
    }
    
    Experiment *-- ExperimentSpec
    ExperimentSpec *-- "1" ObjectiveSpec
    ExperimentSpec *-- "1" AlgorithmSpec
    ExperimentSpec *-- "many" ParameterSpec
    ExperimentSpec *-- "1" TrialTemplate
    ExperimentSpec *-- "1" MetricsCollectorSpec
    ExperimentSpec *-- "0..1" EarlyStoppingSpec
```

Sources:
- [test/unit/v1beta1/kubeflow/katib/api/katib_client_test.py:183-201]()
- [examples/v1beta1/kubeflow-pipelines/early-stopping.ipynb:157-202]()
- [examples/v1beta1/sdk/nas-with-darts.ipynb:283-297]()
- [examples/v1beta1/sdk/cmaes-and-resume-policies.ipynb:83-186]()

### Hyperparameter Search Space Configuration

Katib supports defining hyperparameter search spaces using the `search` module:

```python
from kubeflow.katib import search

# Define different hyperparameter types
parameters = {
    "learning_rate": search.double(min=0.01, max=0.05),
    "batch_size": search.int(min=32, max=128),
    "optimizer": search.categorical(["sgd", "adam", "rmsprop"]),
    "layers": search.discrete([1, 2, 4, 8]),
}
```

Sources:
- [sdk/python/v1beta1/kubeflow/katib/__init__.py:78-79]()
- [test/e2e/v1beta1/scripts/gh-actions/run-e2e-tune-api.py:26-65]()

### Trial Resources Configuration

For distributed training, you can use the `TrainerResources` class to specify resources:

```python
from kubeflow.katib.types.types import TrainerResources

resources = TrainerResources(
    num_workers=4,              # Number of workers for distributed training
    num_procs_per_worker=2,     # Processes per worker (for multi-GPU)
    resources_per_worker={      # Kubernetes resources per worker
        "cpu": "2",
        "memory": "4Gi",
        "nvidia.com/gpu": "1"
    }
)
```

Sources:
- [sdk/python/v1beta1/kubeflow/katib/types/types.py:1-11]()
- [sdk/python/v1beta1/kubeflow/katib/api/katib_client.py:322-349]()

## Examples

### Basic Example with Custom Objective Function

```python
from kubeflow.katib import KatibClient, search

# Define objective function
def objective(parameters):
    x = parameters["x"]
    y = parameters["y"]
    result = x**2 + y**2
    print(f"loss={result}")
    return result

# Create client
katib_client = KatibClient()

# Run hyperparameter tuning
katib_client.tune(
    name="quadratic-example",
    objective=objective,
    parameters={
        "x": search.double(min=-10, max=10),
        "y": search.double(min=-10, max=10)
    },
    objective_metric_name="loss",
    objective_type="minimize",
    algorithm_name="bayesianoptimization",
    max_trial_count=12,
    parallel_trial_count=3
)

# Wait for experiment to complete
experiment = katib_client.wait_for_experiment_condition(
    name="quadratic-example",
    condition_type="Succeeded"
)

# Get optimal parameters
optimal_params = katib_client.get_optimal_hyperparameters(
    name="quadratic-example"
)
print(f"Optimal value: {optimal_params.optimal_trial.observation.metrics[0].value}")
print(f"Optimal parameters: {optimal_params.optimal_trial.parameter_assignments}")
```

### Example with Resume Policy

```python
from kubeflow.katib import KatibClient, V1beta1Experiment

# Create client
katib_client = KatibClient()

# Create experiment with resume policy
experiment = V1beta1Experiment(
    metadata=...,
    spec=V1beta1ExperimentSpec(
        # ... other configuration
        resume_policy="LongRunning",  # Can be "Never", "LongRunning", or "FromVolume"
        # ... other configuration
    )
)

katib_client.create_experiment(experiment)
```

Sources:
- [examples/v1beta1/resume-experiment/long-running-resume.yaml:1-55]()
- [examples/v1beta1/sdk/cmaes-and-resume-policies.ipynb:193-222]()

## Integration with Kubeflow Pipelines

Katib can be used as a component in Kubeflow Pipelines:

```python
import kfp
from kfp import dsl
from kubeflow.katib import V1beta1ExperimentSpec, V1beta1AlgorithmSpec, V1beta1ObjectiveSpec

# Define experiment spec
experiment_spec = V1beta1ExperimentSpec(
    # ... configuration
)

# Use experiment in a pipeline
@dsl.pipeline(name="Katib Pipeline")
def katib_pipeline():
    katib_op = kfp.components.load_component_from_url(
        "https://raw.githubusercontent.com/kubeflow/pipelines/master/components/kubeflow/katib-launcher/component.yaml"
    )
    
    katib_task = katib_op(
        experiment_name="pipeline-experiment",
        experiment_namespace="kubeflow",
        experiment_spec=experiment_spec
    )
```

Sources:
- [examples/v1beta1/kubeflow-pipelines/early-stopping.ipynb:111-150]()
- [examples/v1beta1/kubeflow-pipelines/early-stopping.ipynb:298-348]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ui/v1beta1/Dockerfile](cmd/ui/v1beta1/Dockerfile)
- [pkg/ui/v1beta1/README.md](pkg/ui/v1beta1/README.md)
- [pkg/ui/v1beta1/frontend/COMMIT](pkg/ui/v1beta1/frontend/COMMIT)
- [pkg/ui/v1beta1/frontend/README.md](pkg/ui/v1beta1/frontend/README.md)
- [pkg/ui/v1beta1/frontend/angular.json](pkg/ui/v1beta1/frontend/angular.json)
- [pkg/ui/v1beta1/frontend/cypress/e2e/index-page.cy.ts](pkg/ui/v1beta1/frontend/cypress/e2e/index-page.cy.ts)
- [pkg/ui/v1beta1/frontend/package-lock.json](pkg/ui/v1beta1/frontend/package-lock.json)
- [pkg/ui/v1beta1/frontend/package.json](pkg/ui/v1beta1/frontend/package.json)
- [pkg/ui/v1beta1/frontend/src/app/pages/experiments/config.ts](pkg/ui/v1beta1/frontend/src/app/pages/experiments/config.ts)
- [pkg/ui/v1beta1/frontend/src/styles.scss](pkg/ui/v1beta1/frontend/src/styles.scss)

</details>



This document describes the web-based user interface (UI) for Katib, which allows users to create, monitor, and manage hyperparameter tuning and neural architecture search experiments visually. The Katib UI provides a convenient alternative to command-line and programmatic interfaces for interacting with the Katib system.

## Overview

The Katib UI is a web application built with Angular framework on the frontend and Go on the backend. It is designed to provide a graphical interface for managing Katib experiments, visualizing trial results, and analyzing the optimization process of hyperparameter tuning.

```mermaid
graph TD
    User["User Browser"] --> |"HTTP/HTTPS"| KatibUI["Katib UI Service"]
    KatibUI --> |"gRPC"| DBManager["DB Manager"]
    DBManager --> |"SQL"| MySQL["MySQL Database"]
    
    subgraph "Katib UI"
        Frontend["Angular Frontend"]
        Backend["Go Backend"]
    end
    
    KatibUI --> Frontend
    KatibUI --> Backend
    Backend --> |"API Requests"| DBManager
```

Sources:
- [cmd/ui/v1beta1/Dockerfile]()
- [pkg/ui/v1beta1/README.md]()

## Architecture

The Katib UI follows a typical web application architecture with a clear separation between frontend and backend components:

```mermaid
graph TD
    subgraph "UI Container"
        subgraph "Frontend"
            AngularApp["Angular Application"] --> Components["UI Components"]
            AngularApp --> Services["UI Services"]
            Components --> ExperimentsList["Experiments List"]
            Components --> ExperimentDetails["Experiment Details"]
            Components --> TrialDetails["Trial Details"]
            Components --> MetricsVisualization["Metrics Visualization"]
        end
        
        subgraph "Backend"
            GoServer["Go HTTP Server"] --> APIHandlers["API Handlers"]
            APIHandlers --> DBManagerClient["DB Manager Client"]
        end
        
        AngularApp --> |"HTTP API Calls"| GoServer
    end
    
    GoServer --> |"gRPC"| ExternalDBManager["External DB Manager"]
```

Sources:
- [cmd/ui/v1beta1/Dockerfile]()
- [pkg/ui/v1beta1/README.md]()
- [pkg/ui/v1beta1/frontend/package.json]()

### Frontend

The frontend is built with Angular 14 and uses Angular Material for UI components. It's structured as a single-page application with different views for experiments and trials.

Key technologies used in the frontend:
- Angular framework (v14.3.0)
- Angular Material design components
- ECharts for visualization and graphs
- Monaco Editor for YAML/JSON editing
- RxJS for reactive programming

Sources:
- [pkg/ui/v1beta1/frontend/package.json]()
- [pkg/ui/v1beta1/frontend/package-lock.json:10-52]()

### Backend

The backend is written in Go and serves two main purposes:
1. Serving the compiled Angular frontend assets
2. Providing an API bridge between the frontend and the Katib DB Manager

The backend is responsible for:
- HTTP request handling
- Communication with Katib DB Manager via gRPC
- Authentication and authorization (when enabled)

Sources:
- [cmd/ui/v1beta1/Dockerfile:49-66]()
- [pkg/ui/v1beta1/README.md:85-99]()

## UI Features and Components

The Katib UI provides various features to help users manage and analyze their experiments:

### 1. Experiments List View

The main view displays a table of all experiments with key information:

| Column | Description |
|--------|-------------|
| Status | Current status of the experiment (e.g., running, completed, failed) |
| Name | Name of the experiment (clickable to view details) |
| Created at | When the experiment was created |
| Successful trials | Number of successful trials |
| Running trials | Number of currently running trials |
| Failed trials | Number of failed trials |
| Optimal trial | Best performing trial based on the objective metrics |
| Actions | Delete button for removing experiments |

Sources:
- [pkg/ui/v1beta1/frontend/src/app/pages/experiments/config.ts:20-100]()
- [pkg/ui/v1beta1/frontend/cypress/e2e/index-page.cy.ts:4-86]()

### 2. Experiment Detail View

This view shows detailed information about a specific experiment, including:
- Experiment configuration
- Parameters and their ranges
- Objective metrics
- List of trials with their status and results
- Visualization of trial results

### 3. Trial Detail View

When a specific trial is selected, this view shows:
- Parameter values used in the trial
- Resulting metric values
- Logs and status information
- Visualization of metrics over time

### 4. Visualization Tools

The UI includes various visualization tools to help understand experiment results:
- Line charts for metric progression
- Parallel coordinates plots for parameter correlation
- Bar charts for comparing trial performance
- Scatter plots for parameter space exploration

## Data Flow and Communication

```mermaid
sequenceDiagram
    participant User as "User"
    participant UI as "Katib UI"
    participant Backend as "UI Backend"
    participant DBMgr as "DB Manager"
    participant DB as "MySQL Database"
    
    User->>UI: Access UI in browser
    UI->>Backend: Request experiments list
    Backend->>DBMgr: GetExperimentList()
    DBMgr->>DB: SQL Query
    DB->>DBMgr: Return experiments data
    DBMgr->>Backend: Return experiments
    Backend->>UI: Return JSON data
    UI->>User: Display experiments table
    
    User->>UI: Click experiment name
    UI->>Backend: Get experiment details
    Backend->>DBMgr: GetExperiment()
    DBMgr->>DB: SQL Query for exp & trials
    DB->>DBMgr: Return experiment data
    DBMgr->>Backend: Return experiment details
    Backend->>UI: Return JSON data
    UI->>User: Display experiment details page
```

Sources:
- [pkg/ui/v1beta1/README.md]()
- [pkg/ui/v1beta1/frontend/cypress/e2e/index-page.cy.ts]()

## UI Implementation Details

### Angular Components Structure

The UI is organized into Angular components that correspond to different views and functionalities:

```mermaid
graph TD
    AppModule["AppModule"] --> AppRoutingModule["AppRoutingModule"]
    AppModule --> AppComponent["AppComponent"]
    
    AppRoutingModule --> ExperimentsModule["ExperimentsModule"]
    ExperimentsModule --> ExperimentsListComponent["ExperimentsListComponent"]
    ExperimentsModule --> ExperimentDetailsComponent["ExperimentDetailsComponent"]
    
    ExperimentsListComponent --> TableComponent["TableComponent"]
    ExperimentDetailsComponent --> TrialsListComponent["TrialsListComponent"]
    ExperimentDetailsComponent --> MetricsComponent["MetricsComponent"]
    
    TrialsListComponent --> TrialDetailsComponent["TrialDetailsComponent"]
    MetricsComponent --> ChartsComponent["ChartsComponent"]
```

Sources:
- [pkg/ui/v1beta1/frontend/src/app/pages/experiments/config.ts]()
- [pkg/ui/v1beta1/frontend/angular.json]()

### Backend API Endpoints

The backend provides several API endpoints to serve the UI needs:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/katib/api/v1beta1/experiments` | GET | List all experiments |
| `/katib/api/v1beta1/experiments/{name}` | GET | Get specific experiment details |
| `/katib/api/v1beta1/experiments/{name}` | DELETE | Delete an experiment |
| `/katib/api/v1beta1/experiments/{name}/trials` | GET | Get trials for an experiment |
| `/katib/api/v1beta1/experiments/{name}/suggestions` | GET | Get suggestions for an experiment |
| `/katib/api/v1beta1/experiments` | POST | Create a new experiment |

## Building and Deployment

The Katib UI is built using a multi-stage Docker build process:

1. Clone the Kubeflow common library from a specific commit
2. Build the Kubeflow common library
3. Build the Katib UI frontend using the common library
4. Build the Go backend
5. Combine frontend and backend into a single container

```mermaid
flowchart TD
    A["1. Clone kubeflow/kubeflow repo"] --> B["2. Build common library"]
    B --> C["3. Build Katib UI frontend"]
    D["4. Build Go backend"] --> E["5. Combine frontend/backend into container"]
    C --> E
```

Sources:
- [cmd/ui/v1beta1/Dockerfile:1-73]()
- [pkg/ui/v1beta1/README.md:101-107]()

## Development Environment

For local development, there are two main approaches:

1. **Frontend-only development**: 
   - Build and serve only the Angular frontend
   - Use a proxy to redirect API calls to a real backend

2. **Full-stack development**:
   - Build the frontend
   - Run the Go backend locally
   - Connect to a Katib DB Manager instance (via port-forwarding)

Required tools for development:
- Node.js v16.20.2
- npm v8.19.4
- Go
- Docker (for building container images)

Sources:
- [pkg/ui/v1beta1/README.md:21-99]()
- [pkg/ui/v1beta1/frontend/README.md:1-40]()

## Testing

The UI includes both unit tests and end-to-end tests:

1. **Unit Tests**: Angular components and services are tested using Jasmine and Karma

2. **UI Tests**: End-to-end tests using Cypress to test the UI functionality in a browser

Sources:
- [pkg/ui/v1beta1/frontend/README.md:17-37]()
- [pkg/ui/v1beta1/frontend/cypress/e2e/index-page.cy.ts]()

## Code Style and Conventions

The UI codebase follows specific code style conventions enforced by:

1. **Prettier**: For code formatting
2. **ESLint**: For code quality and style rules

Developers should run `npm run format:check` and `npm run lint-check` before submitting code changes.

Sources:
- [pkg/ui/v1beta1/README.md:109-134]()
- [pkg/ui/v1beta1/frontend/package.json:12-15]()

## Integration with Kubeflow

The Katib UI integrates with the broader Kubeflow ecosystem by using the Kubeflow frontend common library, which provides:

- Consistent styling and UI components
- Common functionality for Kubernetes resource management
- Shared authentication and authorization mechanisms

When deployed as part of Kubeflow, the Katib UI is available at the path `/katib/`.

Sources:
- [cmd/ui/v1beta1/Dockerfile:1-28]()
- [pkg/ui/v1beta1/frontend/package.json:9]()

---

# Page: UI Features and Navigation

# UI Features and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ui/v1beta1/Dockerfile](cmd/ui/v1beta1/Dockerfile)
- [pkg/ui/v1beta1/README.md](pkg/ui/v1beta1/README.md)
- [pkg/ui/v1beta1/frontend/COMMIT](pkg/ui/v1beta1/frontend/COMMIT)
- [pkg/ui/v1beta1/frontend/README.md](pkg/ui/v1beta1/frontend/README.md)
- [pkg/ui/v1beta1/frontend/angular.json](pkg/ui/v1beta1/frontend/angular.json)
- [pkg/ui/v1beta1/frontend/cypress/e2e/index-page.cy.ts](pkg/ui/v1beta1/frontend/cypress/e2e/index-page.cy.ts)
- [pkg/ui/v1beta1/frontend/package-lock.json](pkg/ui/v1beta1/frontend/package-lock.json)
- [pkg/ui/v1beta1/frontend/package.json](pkg/ui/v1beta1/frontend/package.json)
- [pkg/ui/v1beta1/frontend/src/app/pages/experiments/config.ts](pkg/ui/v1beta1/frontend/src/app/pages/experiments/config.ts)
- [pkg/ui/v1beta1/frontend/src/styles.scss](pkg/ui/v1beta1/frontend/src/styles.scss)

</details>



This document provides a comprehensive overview of the Katib User Interface, its features, and navigation patterns. It focuses on the technical aspects of the UI built with Angular and how different components interact to provide hyperparameter tuning visualization and experiment management.

## UI Architecture Overview

The Katib UI consists of a frontend built with Angular 14 and a backend written in Go. The UI provides visualization and management capabilities for experiments, trials, and hyperparameter optimization results.

```mermaid
graph TD
    User(["User"]) -->|"Accesses"| UI["Katib UI"]
    
    subgraph "Frontend"
        UI -->|"Uses"| AngularComponents["Angular Components"]
        AngularComponents -->|"Includes"| ExperimentsTable["ExperimentsTable"]
        AngularComponents -->|"Includes"| TrialsView["TrialsView"]
        AngularComponents -->|"Includes"| OptimalTrial["ExperimentOptimalTrialComponent"]
        AngularComponents -->|"Includes"| FormComponents["Form Components"]
        AngularComponents -->|"Uses"| Visualizations["ECharts Visualizations"]
    end
    
    subgraph "Backend"
        GoBackend["Go Backend Server"] -->|"Queries"| DBManager["DB Manager"]
        DBManager -->|"Retrieves"| ExperimentData["Experiment/Trial Data"]
    end
    
    UI -->|"API Requests"| GoBackend
```

Sources:
- [pkg/ui/v1beta1/README.md]()
- [cmd/ui/v1beta1/Dockerfile]()
- [pkg/ui/v1beta1/frontend/package.json]()

## Technology Stack

The Katib UI leverages several key technologies:

| Component | Technology | Purpose |
|-----------|------------|---------|
| Frontend Framework | Angular 14 | Core UI framework |
| UI Components | Angular Material | Material design components |
| Visualization | ECharts & ngx-charts | Data visualization |
| Code Editor | Monaco Editor | YAML editing |
| CSS Styling | SCSS | Custom styling |
| Backend | Go | API handling and communication with DB Manager |

Sources:
- [pkg/ui/v1beta1/frontend/package.json:22-52]()
- [pkg/ui/v1beta1/frontend/angular.json]()

## Main Interface Structure

The Katib UI is organized into several main sections that provide different views into hyperparameter tuning experiments.

```mermaid
graph TD
    Root["Root URL (/katib/)"] -->|"Default View"| ExperimentsList["Experiments List View"]
    ExperimentsList -->|"Click Experiment Name"| ExperimentDetail["Experiment Detail View"]
    ExperimentDetail -->|"Select Trial"| TrialDetail["Trial Detail View"]
    ExperimentsList -->|"Create New"| ExperimentCreate["Create Experiment Form"]
    
    subgraph "Experiments List Components"
        ExperimentsList --> ExperimentsTable["Experiments Table"]
        ExperimentsTable --> StatusColumn["Status Column"]
        ExperimentsTable --> NameColumn["Name Column"]
        ExperimentsTable --> CreatedColumn["Created at Column"]
        ExperimentsTable --> TrialsColumns["Trials Columns"]
        ExperimentsTable --> OptimalColumn["Optimal Trial Column"]
        ExperimentsTable --> ActionsColumn["Actions Column"]
    end
    
    subgraph "Experiment Detail Components"
        ExperimentDetail --> InfoTab["Info Tab"]
        ExperimentDetail --> TrialsTab["Trials Tab"]
        ExperimentDetail --> ParamsTab["Parameters Tab"]
        ExperimentDetail --> MetricsTab["Metrics Tab"]
        ExperimentDetail --> YAMLTab["YAML Definition Tab"]
    end
```

Sources:
- [pkg/ui/v1beta1/frontend/src/app/pages/experiments/config.ts]()
- [pkg/ui/v1beta1/frontend/cypress/e2e/index-page.cy.ts]()

## Experiments List View

The main landing page of the Katib UI displays a table of all experiments in the selected namespace. This table is configured with multiple columns showing experiment metadata and status.

### Experiments Table Configuration

The experiments table includes the following columns, defined in the `experimentsTableConfig` object:

| Column | Description | Implementation |
|--------|-------------|----------------|
| Status | Visual indicator of experiment status | `StatusValue` with `parseStatus` function |
| Name | Experiment name (clickable link) | `LinkValue` with internal routing |
| Created at | Timestamp of creation | `DateTimeValue` using the `startTime` field |
| Successful trials | Count of successful trials | `PropertyValue` with `parseSucceededTrials` function |
| Running trials | Count of currently running trials | `PropertyValue` with `parseRunningTrials` function |
| Failed trials | Count of failed trials | `PropertyValue` with `parseFailedTrials` function |
| Optimal trial | Best performing trial | Custom `ExperimentOptimalTrialComponent` |
| Actions | Delete button | `ActionListValue` with delete icon |

The table is sorted by creation time (newest first) by default and provides column sorting functionality.

Sources:
- [pkg/ui/v1beta1/frontend/src/app/pages/experiments/config.ts:20-100]()
- [pkg/ui/v1beta1/frontend/cypress/e2e/index-page.cy.ts:30-50]()

## Status Visualization

Experiment and trial status is represented visually using different icons:

- Completed/Ready: Checkmark icon (`check_circle`)
- Stopped: Custom stopped resource icon
- Running/Unavailable: Clock icon (`timelapse`)
- Warning: Warning icon (`warning`)
- Waiting/Terminating: Spinner animation

This provides immediate visual feedback on the state of each experiment.

Sources:
- [pkg/ui/v1beta1/frontend/cypress/e2e/index-page.cy.ts:52-85]()

## Experiment Detail View

Clicking on an experiment name navigates to a detailed view with multiple tabs:

### Information Tab
Displays general information about the experiment, including:
- Name and namespace
- Creation time
- Objective and algorithm
- Status and conditions

### Trials Tab
Lists all trials associated with the experiment, showing:
- Trial name and status
- Parameter assignments
- Metric values
- Start and completion times

### Parameters Tab
Visualizes the parameter space exploration:
- Parameter distribution charts
- Correlation between parameters and metrics
- Parameter importance analysis

### Metrics Tab
Shows metric progression across trials:
- Line charts for metric values over time
- Comparison charts between trials
- Best value indicators

### YAML Tab
Displays the raw YAML definition of the experiment for advanced users.

Sources:
- [pkg/ui/v1beta1/frontend/package.json:30-48]() (visualization libraries)
- [pkg/ui/v1beta1/README.md:1-15]()

## Creating Experiments

The UI provides a form-based interface for creating new experiments:

1. Click the "New Experiment" button from the experiments list view
2. Fill in basic experiment information (name, namespace)
3. Define objective and metrics
4. Configure the parameter space
5. Set the trial template
6. Submit the form to create the experiment

The form includes validation to ensure the experiment configuration is valid before submission.

Sources:
- [pkg/ui/v1beta1/README.md:15-25]()

## Visualization Features

The Katib UI leverages ECharts and ngx-charts for data visualization, offering:

- Line charts for metric progression
- Scatter plots for parameter correlation
- Parallel coordinates for multi-dimensional parameter spaces
- Heatmaps for parameter importance
- Bar charts for trial comparison

These visualizations make it easier to understand experimental results and identify optimal parameters.

Sources:
- [pkg/ui/v1beta1/frontend/package.json:41-42]() (ECharts)
- [pkg/ui/v1beta1/frontend/package.json:38]() (ngx-charts)

## Responsive Design

The UI is built with responsive design principles and adapts to different screen sizes:

- Desktop: Full feature set with multi-column layouts
- Tablet: Condensed views with prioritized information
- Mobile: Essential information with simplified navigation

This is implemented using Angular Material's responsive grid system and media queries.

Sources:
- [pkg/ui/v1beta1/frontend/src/styles.scss]()
- [pkg/ui/v1beta1/frontend/package.json:30]() (Angular Material)

## Technical Implementation Details

### Component Structure

The UI follows Angular's component-based architecture:

```mermaid
graph TD
    AppModule["AppModule"] --> RouterModule["RouterModule"]
    AppModule --> MaterialModule["MaterialModule"]
    AppModule --> PagesModule["PagesModule"]
    
    PagesModule --> ExperimentsModule["ExperimentsModule"]
    ExperimentsModule --> ExperimentsListComponent["ExperimentsListComponent"]
    ExperimentsModule --> ExperimentDetailsComponent["ExperimentDetailsComponent"]
    ExperimentsModule --> ExperimentOptimalTrialComponent["ExperimentOptimalTrialComponent"]
    
    ExperimentsListComponent -->|"Uses"| ExperimentsTableConfig["experimentsTableConfig"]
    ExperimentsListComponent -->|"Calls"| ExperimentsService["ExperimentsService"]
    
    ExperimentsService -->|"HTTP Requests"| Backend["Backend API"]
```

Sources:
- [pkg/ui/v1beta1/frontend/src/app/pages/experiments/config.ts]()
- [pkg/ui/v1beta1/frontend/package.json:22-33]() (Angular packages)

### Data Flow

The UI follows a unidirectional data flow pattern:

1. Components request data from services
2. Services make HTTP requests to the backend API
3. The backend queries the DB Manager for experiment data
4. Results are passed back to the services
5. Services transform the data as needed
6. Components render the data using Angular templates

This architecture ensures clean separation of concerns and maintainable code.

Sources:
- [pkg/ui/v1beta1/README.md:8-14]()

## Development and Testing

The Katib UI includes a comprehensive testing framework:

- Unit tests using Jasmine and Karma
- End-to-end tests using Cypress
- Integration tests for API interactions

These tests verify UI functionality such as experiment listing, status display, and navigation between views.

Sources:
- [pkg/ui/v1beta1/frontend/package.json:72-74]() (Cypress)
- [pkg/ui/v1beta1/frontend/cypress/e2e/index-page.cy.ts]()
- [pkg/ui/v1beta1/frontend/README.md:21-37]() (Testing instructions)

## Conclusion

The Katib UI provides a comprehensive and user-friendly interface for managing hyperparameter tuning experiments. Its Angular-based architecture, combined with powerful visualization capabilities, makes it easy to create, monitor, and analyze experiments without requiring command-line expertise.

For details on how to develop and extend the UI, see the [Developer Guide](#8).

---

# Page: Suggestion Algorithms

# Suggestion Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/earlystopping/medianstop/v1beta1/requirements.txt](cmd/earlystopping/medianstop/v1beta1/requirements.txt)
- [cmd/metricscollector/v1beta1/tfevent-metricscollector/requirements.txt](cmd/metricscollector/v1beta1/tfevent-metricscollector/requirements.txt)
- [cmd/suggestion/hyperband/v1beta1/requirements.txt](cmd/suggestion/hyperband/v1beta1/requirements.txt)
- [cmd/suggestion/hyperopt/v1beta1/requirements.txt](cmd/suggestion/hyperopt/v1beta1/requirements.txt)
- [cmd/suggestion/nas/darts/v1beta1/requirements.txt](cmd/suggestion/nas/darts/v1beta1/requirements.txt)
- [cmd/suggestion/nas/enas/v1beta1/requirements.txt](cmd/suggestion/nas/enas/v1beta1/requirements.txt)
- [cmd/suggestion/optuna/v1beta1/requirements.txt](cmd/suggestion/optuna/v1beta1/requirements.txt)
- [cmd/suggestion/pbt/v1beta1/requirements.txt](cmd/suggestion/pbt/v1beta1/requirements.txt)
- [cmd/suggestion/skopt/v1beta1/requirements.txt](cmd/suggestion/skopt/v1beta1/requirements.txt)
- [pkg/apis/manager/v1beta1/api.pb.go](pkg/apis/manager/v1beta1/api.pb.go)
- [pkg/apis/manager/v1beta1/api.proto](pkg/apis/manager/v1beta1/api.proto)
- [pkg/apis/manager/v1beta1/gen-doc/Dockerfile](pkg/apis/manager/v1beta1/gen-doc/Dockerfile)
- [pkg/apis/manager/v1beta1/gen-doc/api.md](pkg/apis/manager/v1beta1/gen-doc/api.md)
- [pkg/apis/manager/v1beta1/gen-doc/index.html](pkg/apis/manager/v1beta1/gen-doc/index.html)
- [pkg/apis/manager/v1beta1/python/api_pb2.py](pkg/apis/manager/v1beta1/python/api_pb2.py)
- [pkg/apis/manager/v1beta1/python/api_pb2.pyi](pkg/apis/manager/v1beta1/python/api_pb2.pyi)
- [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go](pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go)
- [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient_test.go](pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient_test.go)

</details>



Suggestion Algorithms are a core component of Katib responsible for generating parameter configurations for hyperparameter tuning and neural architecture search (NAS) experiments. These algorithms analyze the performance of previously evaluated trials and suggest promising new configurations to explore, driving the optimization process.

For information about the Suggestion System architecture, see [Control Plane](#2.1). For information about metrics collection, see [Metrics Collection](#2.3).

## Architecture Overview

Katib implements a modular architecture that separates the suggestion algorithm implementations from the core control plane components. This design allows for easy extension with new algorithms while maintaining a consistent interface.

```mermaid
graph TD
    ExperimentController["Experiment Controller"]
    SuggestionController["Suggestion Controller"]
    SuggestionClient["Suggestion Client"]
    SuggestionService["Suggestion Service"]
    
    ExperimentController -->|"Creates"| SuggestionCR[("Suggestion CR")]
    SuggestionCR -->|"Managed by"| SuggestionController
    SuggestionController -->|"Deploys"| SuggestionService
    ExperimentController -->|"Uses"| SuggestionClient
    SuggestionClient -->|"gRPC"| SuggestionService
    
    subgraph "Algorithm Implementations"
        RandomSearch["Random"]
        GridSearch["Grid"]
        Bayesian["Bayesian (skopt)"]
        Hyperband["Hyperband"]
        Hyperopt["Hyperopt"]
        Optuna["Optuna"]
        PBT["PBT"]
        ENAS["ENAS (NAS)"]
        DARTS["DARTS (NAS)"]
    end
    
    SuggestionService -->|"Implements one of"| AlgorithmImplementations["Algorithm Implementations"]
    AlgorithmImplementations --- RandomSearch
    AlgorithmImplementations --- GridSearch
    AlgorithmImplementations --- Bayesian
    AlgorithmImplementations --- Hyperband
    AlgorithmImplementations --- Hyperopt
    AlgorithmImplementations --- Optuna
    AlgorithmImplementations --- PBT
    AlgorithmImplementations --- ENAS
    AlgorithmImplementations --- DARTS
```

Sources: [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go]()

## Suggestion Workflow

The suggestion process follows a well-defined workflow:

```mermaid
sequenceDiagram
    participant User
    participant ExperimentCR as "Experiment CR"
    participant ExperimentController as "Experiment Controller"
    participant SuggestionCR as "Suggestion CR"
    participant SuggestionController as "Suggestion Controller"
    participant SuggestionClient as "Suggestion Client"
    participant SuggestionService as "Suggestion Service"
    participant TrialCR as "Trial CR"
    
    User->>ExperimentCR: Create with algorithm spec
    ExperimentController->>SuggestionCR: Create for algorithm
    SuggestionController->>SuggestionService: Deploy service for algorithm
    
    loop Until max trials or objective met
        ExperimentController->>SuggestionClient: SyncAssignments(suggestion, experiment, trials)
        SuggestionClient->>SuggestionService: GetSuggestions(request)
        SuggestionService-->>SuggestionClient: Return parameter assignments
        SuggestionClient-->>SuggestionCR: Update status with assignments
        ExperimentController->>TrialCR: Create trials with assignments
        TrialCR-->>ExperimentController: Report metrics
    end
```

Sources: [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:83-198]()

## Suggestion Client

The Suggestion Client provides an interface between the Experiment Controller and the suggestion services. It's responsible for:

1. Converting between Kubernetes resources (Experiment, Trial) and gRPC structures
2. Managing gRPC connections to suggestion services
3. Validating algorithm settings
4. Syncing parameter assignments from suggestion services to Suggestion resources

The main methods of the SuggestionClient interface are:

```go
// SuggestionClient is the interface to communicate with algorithm services.
type SuggestionClient interface {
    // SyncAssignments syncs assignments from Suggestion service
    SyncAssignments(instance *suggestionsv1beta1.Suggestion, e *experimentsv1beta1.Experiment,
        ts []trialsv1beta1.Trial) error

    // ValidateAlgorithmSettings validates algorithm settings
    ValidateAlgorithmSettings(instance *suggestionsv1beta1.Suggestion, e *experimentsv1beta1.Experiment) error
    
    // ValidateEarlyStoppingSettings validates early stopping settings
    ValidateEarlyStoppingSettings(instance *suggestionsv1beta1.Suggestion, e *experimentsv1beta1.Experiment) error
}
```

Sources: [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:64-70]()

## gRPC API

The suggestion services implement a gRPC API defined in the Katib API schema. This API provides a standardized interface for all suggestion algorithms.

### Key Methods

1. **GetSuggestions**: Generates new parameter configurations based on the experiment definition and previous trials
2. **ValidateAlgorithmSettings**: Validates the algorithm-specific settings provided in the experiment

```protobuf
// Suggestion service defines APIs to manage Katib Suggestion from HP or NAS algorithms
service Suggestion {
    rpc GetSuggestions(GetSuggestionsRequest) returns (GetSuggestionsReply);
    rpc ValidateAlgorithmSettings(ValidateAlgorithmSettingsRequest) returns (ValidateAlgorithmSettingsReply);
}
```

Sources: [pkg/apis/manager/v1beta1/api.proto:36-39]()

## Supported Algorithms

Katib supports various suggestion algorithms for both hyperparameter optimization and neural architecture search.

### Hyperparameter Optimization Algorithms

| Algorithm | Description | Key Features |
|-----------|-------------|--------------|
| **Random** | Random sampling from parameter space | Simple, good for exploration, baseline algorithm |
| **Grid** | Systematic search through parameter space | Exhaustive search, suitable for small search spaces |
| **Bayesian (skopt)** | Uses Gaussian Process regression | Efficient for expensive objective functions |
| **Hyperband** | Multi-armed bandit strategy | Dynamic resource allocation, early stopping |
| **Hyperopt** | Tree-structured Parzen Estimator (TPE) | Effective for large, conditional parameter spaces |
| **Optuna** | Framework with various samplers | Efficient pruning, visualization capabilities |
| **PBT** | Population Based Training | Combines evolutionary search with training |

Sources: [cmd/suggestion/hyperopt/v1beta1/requirements.txt](), [cmd/suggestion/optuna/v1beta1/requirements.txt](), [cmd/suggestion/skopt/v1beta1/requirements.txt](), [cmd/suggestion/hyperband/v1beta1/requirements.txt](), [cmd/suggestion/pbt/v1beta1/requirements.txt]()

### Neural Architecture Search Algorithms

| Algorithm | Description | Key Features |
|-----------|-------------|--------------|
| **ENAS** | Efficient Neural Architecture Search | Uses controller RNN trained with reinforcement learning |
| **DARTS** | Differentiable Architecture Search | Gradient-based optimization of relaxed search space |

Sources: [cmd/suggestion/nas/enas/v1beta1/requirements.txt](), [cmd/suggestion/nas/darts/v1beta1/requirements.txt]()

## Parameter Types and Spaces

Katib supports several parameter types, each with its own feasible space definition:

```mermaid
graph TD
    ParameterSpec["ParameterSpec"] -->|"has type"| ParameterType["ParameterType"]
    ParameterSpec -->|"has"| FeasibleSpace["FeasibleSpace"]
    
    ParameterType -->|"can be"| INT["INT"]
    ParameterType -->|"can be"| DOUBLE["DOUBLE"]
    ParameterType -->|"can be"| CATEGORICAL["CATEGORICAL"]
    ParameterType -->|"can be"| DISCRETE["DISCRETE"]
    
    FeasibleSpace -->|"for INT/DOUBLE"| MinMax["Min/Max/Step"]
    FeasibleSpace -->|"for CATEGORICAL/DISCRETE"| List["List of values"]
    FeasibleSpace -->|"optional"| Distribution["Distribution"]
    
    Distribution -->|"types"| DistTypes["UNIFORM, LOG_UNIFORM, NORMAL, LOG_NORMAL"]
```

Sources: [pkg/apis/manager/v1beta1/api.proto:92-98](), [pkg/apis/manager/v1beta1/api.proto:103-109](), [pkg/apis/manager/v1beta1/api.proto:116-122]()

## Algorithm Configuration

Algorithms are configured through the `algorithm` field in the Experiment custom resource:

```yaml
algorithm:
  algorithmName: "random"
  algorithmSettings:
    - name: "random_state"
      value: "10"
```

### Common Algorithm Settings

Different algorithms support different settings. Here are examples for some of the supported algorithms:

#### Random Search
- `random_state`: Random seed for reproducibility

#### Bayesian Optimization (skopt)
- `random_state`: Random seed
- `acq_func`: Acquisition function (e.g., "EI", "LCB")
- `base_estimator`: Regression model (e.g., "GP", "RF")

#### Hyperband
- `eta`: Proportion of configurations to discard
- `r_limit`: Maximum resource allocated to each configuration

#### Hyperopt
- `random_state`: Random seed
- `algorithm`: Optimization algorithm (e.g., "tpe", "random")
- `n_startup_jobs`: Number of random samples before optimization

Sources: [pkg/apis/manager/v1beta1/api.proto:148-159]()

## Using Suggestion Algorithms

To use a suggestion algorithm in Katib, you need to specify it in your Experiment custom resource:

```yaml
apiVersion: kubeflow.org/v1beta1
kind: Experiment
metadata:
  name: example-experiment
spec:
  objective:
    type: maximize
    goal: 0.99
    objectiveMetricName: accuracy
  algorithm:
    algorithmName: "bayesianoptimization"
    algorithmSettings:
      - name: "random_state"
        value: "10"
  parameters:
    - name: "learning_rate"
      parameterType: double
      feasibleSpace:
        min: "0.01"
        max: "0.2"
    - name: "batch_size"
      parameterType: int
      feasibleSpace:
        min: "32"
        max: "128"
  maxTrialCount: 12
  parallelTrialCount: 3
```

## Implementing Custom Algorithms

You can extend Katib with custom suggestion algorithms by implementing the gRPC interface and packaging your implementation as a container.

### Implementation Requirements

Your algorithm implementation must:

1. Implement the `GetSuggestions` and `ValidateAlgorithmSettings` methods of the Suggestion service
2. Handle conversion between gRPC data structures and your algorithm's internal representations
3. Maintain necessary state between suggestion requests

### Container Requirements

Your container should:

1. Listen for gRPC requests on the configured port
2. Handle multiple concurrent connections
3. Be stateless or persist state outside the container for reliability

Once implemented, register your algorithm with Katib by updating the Katib configuration to include your algorithm's name and container image.

Sources: [pkg/apis/manager/v1beta1/api.proto:307-314]()

## Early Stopping Integration

The suggestion system also supports early stopping, which can terminate trials that are unlikely to produce good results. Early stopping is configured separately but works in conjunction with the suggestion algorithms.

```mermaid
graph TD
    SuggestionClient["Suggestion Client"] -->|"ValidateEarlyStoppingSettings"| EarlyStopping["Early Stopping Service"]
    SuggestionClient -->|"GetEarlyStoppingRules"| EarlyStopping
    EarlyStopping -->|"Returns"| StoppingRules["Early Stopping Rules"]
    StoppingRules -->|"Applied to"| Trials["Trials"]
    
    subgraph "Early Stopping Rules"
        Rule1["Rule (metric, value, comparison)"]
        Rule2["Rule (metric, value, comparison)"]
    end
    
    StoppingRules --> Rule1
    StoppingRules --> Rule2
```

Sources: [pkg/controller.v1beta1/suggestion/suggestionclient/suggestionclient.go:249-294]()

## Conclusion

Katib's suggestion algorithms provide a powerful and extensible framework for hyperparameter optimization and neural architecture search. The modular design separates the algorithm implementations from the control plane, allowing for easy extension with new algorithms while maintaining a consistent interface. By understanding how these algorithms work and how to configure them, you can effectively optimize your machine learning models with Katib.

---

# Page: Hyperparameter Optimization Algorithms

# Hyperparameter Optimization Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/earlystopping/medianstop/v1beta1/requirements.txt](cmd/earlystopping/medianstop/v1beta1/requirements.txt)
- [cmd/metricscollector/v1beta1/tfevent-metricscollector/requirements.txt](cmd/metricscollector/v1beta1/tfevent-metricscollector/requirements.txt)
- [cmd/suggestion/hyperband/v1beta1/requirements.txt](cmd/suggestion/hyperband/v1beta1/requirements.txt)
- [cmd/suggestion/hyperopt/v1beta1/requirements.txt](cmd/suggestion/hyperopt/v1beta1/requirements.txt)
- [cmd/suggestion/nas/darts/v1beta1/requirements.txt](cmd/suggestion/nas/darts/v1beta1/requirements.txt)
- [cmd/suggestion/nas/enas/v1beta1/requirements.txt](cmd/suggestion/nas/enas/v1beta1/requirements.txt)
- [cmd/suggestion/optuna/v1beta1/requirements.txt](cmd/suggestion/optuna/v1beta1/requirements.txt)
- [cmd/suggestion/pbt/v1beta1/requirements.txt](cmd/suggestion/pbt/v1beta1/requirements.txt)
- [cmd/suggestion/skopt/v1beta1/requirements.txt](cmd/suggestion/skopt/v1beta1/requirements.txt)
- [docs/images-location.md](docs/images-location.md)
- [examples/v1beta1/kubeflow-pipelines/early-stopping.ipynb](examples/v1beta1/kubeflow-pipelines/early-stopping.ipynb)
- [examples/v1beta1/resume-experiment/long-running-resume.yaml](examples/v1beta1/resume-experiment/long-running-resume.yaml)
- [examples/v1beta1/sdk/cmaes-and-resume-policies.ipynb](examples/v1beta1/sdk/cmaes-and-resume-policies.ipynb)
- [examples/v1beta1/sdk/nas-with-darts.ipynb](examples/v1beta1/sdk/nas-with-darts.ipynb)
- [manifests/v1beta1/installs/katib-cert-manager/katib-config.yaml](manifests/v1beta1/installs/katib-cert-manager/katib-config.yaml)
- [manifests/v1beta1/installs/katib-external-db/katib-config.yaml](manifests/v1beta1/installs/katib-external-db/katib-config.yaml)
- [manifests/v1beta1/installs/katib-leader-election/katib-config.yaml](manifests/v1beta1/installs/katib-leader-election/katib-config.yaml)
- [manifests/v1beta1/installs/katib-openshift/katib-config.yaml](manifests/v1beta1/installs/katib-openshift/katib-config.yaml)
- [manifests/v1beta1/installs/katib-standalone-postgres/katib-config.yaml](manifests/v1beta1/installs/katib-standalone-postgres/katib-config.yaml)
- [manifests/v1beta1/installs/katib-standalone/katib-config.yaml](manifests/v1beta1/installs/katib-standalone/katib-config.yaml)
- [pkg/util/v1beta1/katibconfig/config_test.go](pkg/util/v1beta1/katibconfig/config_test.go)

</details>



This document provides a detailed overview of the hyperparameter optimization (HPO) algorithms available in Kubeflow Katib. These algorithms are responsible for efficiently searching the hyperparameter space to find optimal configurations for machine learning models. For information about Neural Architecture Search (NAS) algorithms, please see [Neural Architecture Search Algorithms](#6.2).

## Overview of Hyperparameter Optimization in Katib

Hyperparameter optimization is a critical process in machine learning that involves finding the best set of hyperparameters for a given model to maximize its performance. Katib supports various algorithms, each with its own strengths and suitable application scenarios.

```mermaid
graph TD
    subgraph "Hyperparameter Optimization Process"
        User(["User"]) -->|"Creates with algorithm spec"| Experiment["Experiment CR"]
        Experiment -->|"Managed by"| EC["Experiment Controller"]
        EC -->|"Creates"| Suggestion["Suggestion CR"]
        Suggestion -->|"Managed by"| SC["Suggestion Controller"]
        SC -->|"Deploys"| SS["Suggestion Service"]
        SS -->|"Generates parameters"| Trials["Trials"]
        Trials -->|"Run with parameters"| TrainingJobs["Training Jobs"]
        TrainingJobs -->|"Report metrics"| MC["Metrics Collector"]
        MC -->|"Store metrics"| DB["DB Manager"]
        DB -->|"Provide feedback"| SS
        SS -->|"Suggest new parameters"| Trials
    end

    classDef primary fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class Experiment,Suggestion,Trials,SS primary;
```

Sources:
- [cmd/suggestion/hyperopt/v1beta1/requirements.txt]()
- [cmd/suggestion/skopt/v1beta1/requirements.txt]()
- [manifests/v1beta1/installs/katib-standalone/katib-config.yaml]()

## Supported Algorithms

Katib provides a diverse set of hyperparameter optimization algorithms to meet different requirements:

```mermaid
graph TD
    HPO["Hyperparameter Optimization Algorithms"]

    HPO -->|"Non-adaptive"| NA["Non-adaptive Methods"]
    HPO -->|"Adaptive"| AD["Adaptive Methods"]
    
    NA --> RS["Random Search"]
    NA --> GS["Grid Search"]
    NA --> SS["Sobol Sequence"]
    
    AD --> BO["Bayesian Optimization"]
    AD --> TPE["Tree-structured Parzen Estimator"]
    AD --> MTPE["Multivariate TPE"]
    AD --> HB["Hyperband"]
    AD --> CMAES["CMA-ES"]
    AD --> PBT["Population Based Training"]

    RS -->|"Implementation"| HO["HyperOpt"]
    TPE -->|"Implementation"| HO
    GS -->|"Implementation"| OP["Optuna"]
    MTPE -->|"Implementation"| OP
    BO -->|"Implementation"| SO["Scikit-Optimize"]
    CMAES -->|"Implementation"| GO["Goptuna"]
    SS -->|"Implementation"| GO
    HB -->|"Implementation"| HBI["Custom Hyperband"]
    PBT -->|"Implementation"| PBTI["Custom PBT"]
```

Sources:
- [manifests/v1beta1/installs/katib-standalone/katib-config.yaml]()
- [cmd/suggestion/hyperopt/v1beta1/requirements.txt]()
- [cmd/suggestion/skopt/v1beta1/requirements.txt]()
- [cmd/suggestion/optuna/v1beta1/requirements.txt]()
- [cmd/suggestion/hyperband/v1beta1/requirements.txt]()
- [cmd/suggestion/pbt/v1beta1/requirements.txt]()

## Algorithm Specifications and Implementations

### Non-adaptive Methods

#### Random Search

Random search randomly samples parameter values from the defined search space, making it a simple but effective baseline approach.

**Implementation**: HyperOpt library

**Configuration example**:
```yaml
algorithm:
  algorithmName: random
```

**Advantages**:
- Simple to implement and understand
- Provides a good baseline for comparison
- Parallelizes well without additional overhead
- Can outperform grid search on high-dimensional spaces

**Disadvantages**:
- Does not use information from previous trials to guide the search
- May require more trials to find optimal parameters

Sources:
- [manifests/v1beta1/installs/katib-standalone/katib-config.yaml:26-27]()
- [examples/v1beta1/kubeflow-pipelines/early-stopping.ipynb:165-166]()
- [examples/v1beta1/resume-experiment/long-running-resume.yaml:13]()

#### Grid Search

Grid search exhaustively evaluates all combinations of hyperparameters in a discretized parameter space.

**Implementation**: Optuna library

**Configuration example**:
```yaml
algorithm:
  algorithmName: grid
```

**Advantages**:
- Guarantees finding the optimal configuration within the discretized space
- Simple to understand and implement
- Deterministic results

**Disadvantages**:
- Exponential growth in search space with added dimensions (curse of dimensionality)
- Inefficient for high-dimensional spaces

Sources:
- [manifests/v1beta1/installs/katib-standalone/katib-config.yaml:30-31]()
- [cmd/suggestion/optuna/v1beta1/requirements.txt]()

#### Sobol Sequence

Sobol sequence is a quasi-random low-discrepancy sequence that provides better coverage of the search space than purely random search.

**Implementation**: Goptuna library

**Configuration example**:
```yaml
algorithm:
  algorithmName: sobol
```

**Advantages**:
- Better coverage of the search space than random search
- Maintains good properties in higher dimensions
- No tuning required

**Disadvantages**:
- Not adaptive to prior observations

Sources:
- [manifests/v1beta1/installs/katib-standalone/katib-config.yaml:38-39]()

### Adaptive Methods

#### Bayesian Optimization

Bayesian optimization builds a probabilistic model of the objective function (surrogate model) and uses it to guide the search process.

**Implementation**: Scikit-Optimize (skopt) library

**Configuration example**:
```yaml
algorithm:
  algorithmName: bayesianoptimization
```

**Advantages**:
- Sample-efficient for expensive objective functions
- Works well for smooth objectives with moderate dimensionality
- Balances exploration and exploitation

**Disadvantages**:
- Computationally expensive for large numbers of trials
- Struggles with high-dimensional spaces

Sources:
- [manifests/v1beta1/installs/katib-standalone/katib-config.yaml:34-35]()
- [cmd/suggestion/skopt/v1beta1/requirements.txt]()

#### Tree-structured Parzen Estimator (TPE)

TPE is a form of Bayesian optimization that models the probability of good versus bad outcomes to guide hyperparameter selection.

**Implementation**: HyperOpt library

**Configuration example**:
```yaml
algorithm:
  algorithmName: tpe
```

**Advantages**:
- Works well for conditional spaces
- More scalable than standard Bayesian optimization
- Handles mixed continuous and discrete spaces well

**Disadvantages**:
- May get stuck in local optima

Sources:
- [manifests/v1beta1/installs/katib-standalone/katib-config.yaml:28-29]()
- [cmd/suggestion/hyperopt/v1beta1/requirements.txt]()

#### Multivariate TPE

Multivariate TPE is an enhanced version of TPE that models joint distributions of parameters.

**Implementation**: Optuna library

**Configuration example**:
```yaml
algorithm:
  algorithmName: multivariate-tpe
```

**Advantages**:
- Better captures correlations between hyperparameters
- Generally outperforms standard TPE
- Works well for higher-dimensional spaces

**Disadvantages**:
- More computationally expensive than standard TPE

Sources:
- [manifests/v1beta1/installs/katib-standalone/katib-config.yaml:40-41]()
- [cmd/suggestion/optuna/v1beta1/requirements.txt]()

#### Hyperband

Hyperband uses early-stopping strategies to allocate resources dynamically, allowing it to evaluate more configurations efficiently.

**Implementation**: Custom implementation

**Configuration example**:
```yaml
algorithm:
  algorithmName: hyperband
  algorithmSettings:
    - name: "resource_name"
      value: "num_epochs"
    - name: "eta"
      value: "3"
    - name: "r_l"
      value: "81"
```

**Advantages**:
- Efficient for training deep learning models
- Dynamically allocates resources to promising configurations
- Good for large search spaces

**Disadvantages**:
- Requires a performance metric that is available during training
- Needs configuration of resource parameters

Sources:
- [manifests/v1beta1/installs/katib-standalone/katib-config.yaml:32-33]()
- [cmd/suggestion/hyperband/v1beta1/requirements.txt]()

#### Covariance Matrix Adaptation Evolution Strategy (CMA-ES)

CMA-ES is an evolutionary algorithm for difficult non-linear, non-convex optimization problems.

**Implementation**: Goptuna library

**Configuration example**:
```yaml
algorithm:
  algorithmName: cmaes
```

**Example from an SDK notebook**:
```python
# Algorithm specification
algorithm_spec=V1beta1AlgorithmSpec(
    algorithm_name="cmaes"
)
```

**Advantages**:
- Robust for non-convex optimization problems
- Works well with noisy objective functions
- No gradient information required

**Disadvantages**:
- May require more function evaluations than other methods
- Performance decreases with higher dimensions

Sources:
- [manifests/v1beta1/installs/katib-standalone/katib-config.yaml:36-37]()
- [examples/v1beta1/sdk/cmaes-and-resume-policies.ipynb:90-92]()

#### Population Based Training (PBT)

PBT combines parallel search with model evolution by replacing poor-performing models with offspring of better performers.

**Implementation**: Custom implementation

**Configuration example**:
```yaml
algorithm:
  algorithmName: pbt
  algorithmSettings:
    - name: "population_size"
      value: "10"
    - name: "perturbation_factor"
      value: "0.2"
```

**Advantages**:
- Jointly optimizes hyperparameters and weights
- Adapts hyperparameters during training
- Avoids manual re-training

**Disadvantages**:
- Requires significant computational resources
- More complex to implement and understand

Sources:
- [manifests/v1beta1/installs/katib-standalone/katib-config.yaml:49-51]()
- [cmd/suggestion/pbt/v1beta1/requirements.txt]()

## Algorithm Selection Guide

The following table provides guidance on which algorithm to choose based on your specific requirements:

| Scenario | Recommended Algorithm | Reasoning |
|----------|----------------------|-----------|
| Quick baseline evaluation | Random Search | Simple, parallelizable, good baseline |
| Small discrete search space | Grid Search | Exhaustive evaluation is feasible |
| Expensive evaluation (e.g., large datasets) | Bayesian Optimization or TPE | Sample-efficient, guided search |
| Deep learning model tuning | Hyperband | Efficiently allocates resources with early stopping |
| Non-convex optimization | CMA-ES | Robust for complex optimization landscapes |
| High-dimensional spaces | Sobol or Multivariate TPE | Better space coverage and correlation modeling |
| Joint hyperparameter and weight optimization | PBT | Adapts parameters during training |

## Configuring Algorithms in Katib

Algorithms in Katib are configured through the `algorithmName` and optional `algorithmSettings` fields in the Experiment specification.

```yaml
algorithm:
  algorithmName: "<algorithm_name>"
  algorithmSettings:
    - name: "<setting_name>"
      value: "<setting_value>"
```

Each algorithm may have specific settings that can be tuned to affect its behavior.

## Implementation Details

Katib implements hyperparameter optimization algorithms through Suggestion Services. When a user creates an Experiment with a specific algorithm:

1. The Experiment Controller creates a Suggestion custom resource
2. The Suggestion Controller deploys a Suggestion Service specific to the requested algorithm
3. The Suggestion Service uses the appropriate library implementation to generate parameter suggestions
4. Trial results are used to inform subsequent parameter suggestions

```mermaid
sequenceDiagram
    participant User
    participant EC as "Experiment Controller"
    participant SC as "Suggestion Controller"
    participant SS as "Suggestion Service"
    participant TC as "Trial Controller"
    participant DB as "DB Manager"
    
    User->>EC: Create Experiment with algorithm
    EC->>SC: Create Suggestion
    SC->>SS: Deploy algorithm-specific Suggestion Service
    
    loop Until max trials or goal met
        EC->>SS: Request parameters
        SS->>EC: Return parameters
        EC->>TC: Create Trial with parameters
        TC->>DB: Store Trial results
        SS->>DB: Query results
    end
```

Sources:
- [pkg/util/v1beta1/katibconfig/config_test.go:82-180]()

## Dependencies and Libraries

The following table shows the underlying libraries used by each algorithm implementation:

| Algorithm | Primary Library | Key Dependencies |
|-----------|----------------|------------------|
| Random Search | HyperOpt | numpy, cloudpickle |
| TPE | HyperOpt | numpy, cloudpickle |
| Grid Search | Optuna | optuna |
| Multivariate TPE | Optuna | optuna |
| Bayesian Optimization | Scikit-Optimize | scikit-learn, scipy, numpy |
| CMA-ES | Goptuna | goptuna |
| Sobol | Goptuna | goptuna |
| Hyperband | Custom | numpy, scikit-learn, scipy |
| PBT | Custom | numpy |

Sources:
- [cmd/suggestion/hyperopt/v1beta1/requirements.txt]()
- [cmd/suggestion/skopt/v1beta1/requirements.txt]()
- [cmd/suggestion/optuna/v1beta1/requirements.txt]()
- [cmd/suggestion/hyperband/v1beta1/requirements.txt]()
- [cmd/suggestion/pbt/v1beta1/requirements.txt]()

## Example Usage

Here's an example of using the random search algorithm in an experiment configuration:

```yaml
apiVersion: kubeflow.org/v1beta1
kind: Experiment
metadata:
  name: random-example
spec:
  objective:
    type: minimize
    goal: 0.001
    objectiveMetricName: loss
  algorithm:
    algorithmName: random
  parallelTrialCount: 3
  maxTrialCount: 12
  maxFailedTrialCount: 3
  parameters:
    - name: lr
      parameterType: double
      feasibleSpace:
        min: "0.01"
        max: "0.05"
    - name: momentum
      parameterType: double
      feasibleSpace:
        min: "0.5"
        max: "0.9"
  trialTemplate:
    primaryContainerName: training-container
    trialParameters:
      - name: learningRate
        description: Learning rate for the training model
        reference: lr
      - name: momentum
        description: Momentum for the training model
        reference: momentum
    trialSpec:
      apiVersion: batch/v1
      kind: Job
      spec:
        template:
          spec:
            containers:
              - name: training-container
                image: ghcr.io/kubeflow/katib/pytorch-mnist-cpu:latest
                command:
                  - "python3"
                  - "/opt/pytorch-mnist/mnist.py"
                  - "--epochs=1"
                  - "--batch-size=16"
                  - "--lr=${trialParameters.learningRate}"
                  - "--momentum=${trialParameters.momentum}"
            restartPolicy: Never
```

Sources:
- [examples/v1beta1/resume-experiment/long-running-resume.yaml]()

## Combined Usage with Early Stopping

Hyperparameter optimization algorithms can be combined with early stopping algorithms to further improve search efficiency. Katib supports the Median Stopping Rule algorithm for early stopping:

```yaml
earlyStoppingSpec:
  algorithmName: medianstop
  algorithmSettings:
    - name: min_trials_required
      value: "3"
```

This stops trials that perform worse than the median of all completed trials, helping to focus computational resources on more promising configurations.

Sources:
- [examples/v1beta1/kubeflow-pipelines/early-stopping.ipynb:169-177]()
- [cmd/earlystopping/medianstop/v1beta1/requirements.txt]()
- [manifests/v1beta1/installs/katib-standalone/katib-config.yaml:58-59]()

## Best Practices

To get the most out of the hyperparameter optimization algorithms in Katib:

1. **Start simple**: Begin with random search to establish a baseline
2. **Choose appropriate algorithms**:
   - For expensive evaluations, use Bayesian Optimization or TPE
   - For deep learning models, consider Hyperband
   - For high-dimensional spaces, try Multivariate TPE or Sobol
3. **Define meaningful search spaces**:
   - Use log scales for parameters with wide ranges (e.g., learning rate)
   - Limit search spaces to reasonable values
4. **Consider using early stopping** to improve search efficiency
5. **Leverage parallel trials** to speed up the search process
6. **Monitor the optimization process** through Katib UI or metrics
7. **Analyze results beyond the best performance** to understand parameter importance

By following these practices and selecting the appropriate algorithm for your specific needs, you can efficiently optimize the hyperparameters of your machine learning models using Katib.

---

# Page: Neural Architecture Search Algorithms

# Neural Architecture Search Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/earlystopping/medianstop/v1beta1/requirements.txt](cmd/earlystopping/medianstop/v1beta1/requirements.txt)
- [cmd/metricscollector/v1beta1/tfevent-metricscollector/requirements.txt](cmd/metricscollector/v1beta1/tfevent-metricscollector/requirements.txt)
- [cmd/suggestion/hyperband/v1beta1/requirements.txt](cmd/suggestion/hyperband/v1beta1/requirements.txt)
- [cmd/suggestion/hyperopt/v1beta1/requirements.txt](cmd/suggestion/hyperopt/v1beta1/requirements.txt)
- [cmd/suggestion/nas/darts/v1beta1/requirements.txt](cmd/suggestion/nas/darts/v1beta1/requirements.txt)
- [cmd/suggestion/nas/enas/v1beta1/requirements.txt](cmd/suggestion/nas/enas/v1beta1/requirements.txt)
- [cmd/suggestion/optuna/v1beta1/requirements.txt](cmd/suggestion/optuna/v1beta1/requirements.txt)
- [cmd/suggestion/pbt/v1beta1/requirements.txt](cmd/suggestion/pbt/v1beta1/requirements.txt)
- [cmd/suggestion/skopt/v1beta1/requirements.txt](cmd/suggestion/skopt/v1beta1/requirements.txt)
- [docs/images-location.md](docs/images-location.md)
- [examples/v1beta1/kubeflow-pipelines/early-stopping.ipynb](examples/v1beta1/kubeflow-pipelines/early-stopping.ipynb)
- [examples/v1beta1/resume-experiment/long-running-resume.yaml](examples/v1beta1/resume-experiment/long-running-resume.yaml)
- [examples/v1beta1/sdk/cmaes-and-resume-policies.ipynb](examples/v1beta1/sdk/cmaes-and-resume-policies.ipynb)
- [examples/v1beta1/sdk/nas-with-darts.ipynb](examples/v1beta1/sdk/nas-with-darts.ipynb)
- [manifests/v1beta1/installs/katib-cert-manager/katib-config.yaml](manifests/v1beta1/installs/katib-cert-manager/katib-config.yaml)
- [manifests/v1beta1/installs/katib-external-db/katib-config.yaml](manifests/v1beta1/installs/katib-external-db/katib-config.yaml)
- [manifests/v1beta1/installs/katib-leader-election/katib-config.yaml](manifests/v1beta1/installs/katib-leader-election/katib-config.yaml)
- [manifests/v1beta1/installs/katib-openshift/katib-config.yaml](manifests/v1beta1/installs/katib-openshift/katib-config.yaml)
- [manifests/v1beta1/installs/katib-standalone-postgres/katib-config.yaml](manifests/v1beta1/installs/katib-standalone-postgres/katib-config.yaml)
- [manifests/v1beta1/installs/katib-standalone/katib-config.yaml](manifests/v1beta1/installs/katib-standalone/katib-config.yaml)
- [pkg/util/v1beta1/katibconfig/config_test.go](pkg/util/v1beta1/katibconfig/config_test.go)

</details>



This document provides a comprehensive overview of Neural Architecture Search (NAS) algorithms supported by Katib. It explains how NAS differs from traditional hyperparameter optimization, details the specific NAS algorithms available in Katib, and demonstrates how to configure and execute NAS experiments. For information about hyperparameter optimization algorithms, see [Hyperparameter Optimization Algorithms](#6.1).

## What is Neural Architecture Search?

Neural Architecture Search (NAS) is an automated process for designing optimal neural network architectures for specific tasks. While hyperparameter optimization tunes pre-defined model parameters, NAS focuses on discovering the optimal structure of the neural network itself - determining the best combinations of layers, connections, and operations.

In Katib, NAS is implemented as a specialized type of experiment that explores a defined architecture search space and evaluates candidate architectures through trials.

### Key Components of NAS in Katib

```mermaid
graph TD
    A["Experiment Controller"] -->|"Creates"| B["NAS Experiment"]
    B -->|"Defines"| C["Architecture Search Space"]
    B -->|"Uses"| D["NAS Algorithm"]
    D -->|"Generates"| E["Candidate Architecture"]
    E -->|"Evaluated in"| F["Trial"]
    F -->|"Reports"| G["Performance Metrics"]
    G -->|"Feeds back to"| D
    
    subgraph "Search Space Components"
        C --> H["Operations"]
        C --> I["Layers"]
        C --> J["Connections"]
    end
    
    D -->|"Returns"| K["Best Architecture"]
```

Sources:
- examples/v1beta1/sdk/nas-with-darts.ipynb
- manifests/v1beta1/installs/katib-standalone/katib-config.yaml

## Supported NAS Algorithms

Katib currently supports two NAS algorithms:

### 1. ENAS (Efficient Neural Architecture Search)

ENAS uses a controller RNN to sample architectures from the search space. The controller is trained with reinforcement learning to maximize the expected validation accuracy of sampled architectures.

**Key features:**
- Uses a parameter-sharing approach where child models share weights
- Reduces computational cost compared to traditional NAS methods
- Implemented as a suggestion service in Katib

**Docker image:** `ghcr.io/kubeflow/katib/suggestion-enas:latest`

Sources:
- cmd/suggestion/nas/enas/v1beta1/requirements.txt
- manifests/v1beta1/installs/katib-standalone/katib-config.yaml
- docs/images-location.md

### 2. DARTS (Differentiable Architecture Search)

DARTS treats architecture search as a bilevel optimization problem by using a continuous relaxation of the architecture representation, making it possible to search using gradient descent.

**Key features:**
- Uses a differentiable approximation of the architecture search space
- Enables efficient search using gradient-based optimization
- Produces a cell-based neural network architecture

**Docker image:** `ghcr.io/kubeflow/katib/suggestion-darts:latest`

Sources:
- cmd/suggestion/nas/darts/v1beta1/requirements.txt
- manifests/v1beta1/installs/katib-standalone/katib-config.yaml
- docs/images-location.md
- examples/v1beta1/sdk/nas-with-darts.ipynb

## NAS System Architecture in Katib

```mermaid
graph TD
    subgraph "Katib Control Plane"
        ExperimentController["Experiment Controller"] 
        SuggestionController["Suggestion Controller"]
        TrialController["Trial Controller"]
    end
    
    ExperimentController -->|"Creates"| SuggestionCR["Suggestion CR"]
    ExperimentController -->|"Creates"| TrialCR["Trial CR"]
    
    SuggestionCR -->|"Processed by"| SuggestionController
    TrialCR -->|"Processed by"| TrialController
    
    SuggestionController -->|"Deploys"| NasSuggestion["NAS Suggestion Service"]
    NasSuggestion -->|"Generates"| Architecture["Neural Network Architecture"]
    
    subgraph "NAS Algorithms"
        NasSuggestion -->|"ENAS"| EnasService["ENAS Algorithm Implementation"]
        NasSuggestion -->|"DARTS"| DartsService["DARTS Algorithm Implementation"]
    end
    
    Architecture -->|"Passed to"| TrialCR
    TrialController -->|"Creates"| TrainingJob["Training Job"]
    TrainingJob -->|"Evaluates"| Architecture
    TrainingJob -->|"Reports"| Metrics["Performance Metrics"]
    
    Metrics -->|"Collected by"| MetricsCollector["Metrics Collector"]
    MetricsCollector -->|"Stored in"| DBManager["DB Manager"]
    DBManager -->|"Queried by"| NasSuggestion
```

Sources:
- examples/v1beta1/sdk/nas-with-darts.ipynb
- manifests/v1beta1/installs/katib-standalone/katib-config.yaml

## Configuring a NAS Experiment

### NAS Configuration Components

To configure a NAS experiment in Katib, you need to define:

1. **NAS algorithm** - Choose between ENAS and DARTS
2. **Algorithm settings** - Algorithm-specific parameters
3. **NAS configuration** - Define the search space
4. **Objective** - What metric to optimize
5. **Trial template** - How to train and evaluate architectures

### Setting Up the Search Space

The search space in a NAS experiment is defined by:

1. **Graph configuration** - Defines the structure of the neural network
2. **Operations** - Available operations for the search algorithm to choose from
3. **Parameters** - Configuration settings for each operation

```mermaid
graph TD
    A["NAS Configuration"] -->|"Contains"| B["Graph Configuration"]
    A -->|"Contains"| C["Available Operations"]
    
    B -->|"Specifies"| D["Number of Layers"]
    
    C -->|"Examples"| E["Convolution"]
    C -->|"Examples"| F["Pooling"]
    C -->|"Examples"| G["Skip Connection"]
    
    E -->|"Has Parameters"| H["Filter Size"]
    F -->|"Has Parameters"| I["Kernel Size"]
    
    H -->|"Has Values"| J["3x3, 5x5, etc."]
```

Sources:
- examples/v1beta1/sdk/nas-with-darts.ipynb

## Example: DARTS Experiment Configuration

Below is a breakdown of a DARTS experiment configuration:

### Algorithm Settings

```python
algorithm_spec = V1beta1AlgorithmSpec(
    algorithm_name="darts",
    algorithm_settings=[
        V1beta1AlgorithmSetting(name="num_epochs", value="2"),
        V1beta1AlgorithmSetting(name="stem_multiplier", value="1"),
        V1beta1AlgorithmSetting(name="init_channels", value="4"),
        V1beta1AlgorithmSetting(name="num_nodes", value="3"),
    ]
)
```

### NAS Configuration

```python
nas_config = V1beta1NasConfig(
    graph_config=V1beta1GraphConfig(num_layers=2),
    operations=[
        V1beta1Operation(
            operation_type="separable_convolution",
            parameters=[
                V1beta1ParameterSpec(
                    name="filter_size",
                    parameter_type="categorical",
                    feasible_space=V1beta1FeasibleSpace(list=["3"]),
                )
            ]
        ),
        V1beta1Operation(
            operation_type="dilated_convolution",
            parameters=[
                V1beta1ParameterSpec(
                    name="filter_size",
                    parameter_type="categorical",
                    feasible_space=V1beta1FeasibleSpace(list=["3", "5"]),
                )
            ]
        ),
        # Additional operations...
    ]
)
```

Sources:
- examples/v1beta1/sdk/nas-with-darts.ipynb

### Objective Specification

For NAS experiments, the objective is typically a metric representing model performance:

```python
objective_spec = V1beta1ObjectiveSpec(
    type="maximize",
    objective_metric_name="Best-Genotype",
)
```

### Trial Template

The trial template defines how each architecture candidate is evaluated:

```python
trial_template = V1beta1TrialTemplate(
    primary_container_name="training-container",
    trial_parameters=[
        V1beta1TrialParameterSpec(
            name="algorithmSettings",
            description="Algorithm settings of DARTS Experiment",
            reference="algorithm-settings"
        ),
        V1beta1TrialParameterSpec(
            name="searchSpace",
            description="Search Space of DARTS Experiment",
            reference="search-space"
        ),
        V1beta1TrialParameterSpec(
            name="numberLayers",
            description="Number of Neural Network layers",
            reference="num-layers"
        ),
    ],
    trial_spec=trial_spec
)
```

Sources:
- examples/v1beta1/sdk/nas-with-darts.ipynb

## Metrics Collection for NAS

NAS experiments in Katib require special metrics collection to capture the architecture information. For DARTS, a custom metrics format pattern is used:

```python
metrics_collector_spec = V1beta1MetricsCollectorSpec(
    collector=V1beta1CollectorSpec(kind="StdOut"),
    source=V1beta1SourceSpec(
        filter=V1beta1FilterSpec(
            metrics_format=["([\\w-]+)=(Genotype.*)"]
        )
    )
)
```

This captures the Genotype strings from standard output, which represent the discovered neural network architectures.

Sources:
- examples/v1beta1/sdk/nas-with-darts.ipynb

## Understanding NAS Results

A successful NAS experiment will output a genotype representing the best neural network architecture found. For DARTS, this looks like:

```
Genotype(
    normal=[
        [('separable_convolution_3x3',0),('dilated_convolution_3x3',1)],
        [('dilated_convolution_3x3',2),('dilated_convolution_5x5',1)],
        [('dilated_convolution_5x5',2),('separable_convolution_3x3',3)]
    ],
    normal_concat=range(2,5),
    reduce=[
        [('separable_convolution_3x3',1),('separable_convolution_3x3',0)],
        [('max_pooling_3x3',2),('max_pooling_3x3',1)],
        [('max_pooling_3x3',2),('max_pooling_3x3',3)]
    ],
    reduce_concat=range(2,5)
)
```

This genotype describes:
1. The operations in each cell (normal and reduction cells)
2. The connections between operations
3. How outputs are concatenated

This can be translated into a concrete neural network architecture for deployment.

Sources:
- examples/v1beta1/sdk/nas-with-darts.ipynb

## Resource Requirements

NAS algorithms generally require more computational resources than standard hyperparameter optimization:

| Algorithm | Memory Requirements | GPU Requirements |
|-----------|---------------------|------------------|
| ENAS      | 400Mi (minimum)     | Recommended      |
| DARTS     | Varies with config  | Required         |

For DARTS, a GPU is typically required for the training container that evaluates each architecture:

```yaml
resources:
  limits:
    nvidia.com/gpu: 1
```

Sources:
- examples/v1beta1/sdk/nas-with-darts.ipynb
- manifests/v1beta1/installs/katib-standalone/katib-config.yaml

## NAS vs. Hyperparameter Optimization

The following table summarizes the key differences between NAS and Hyperparameter Optimization in Katib:

| Aspect                  | Neural Architecture Search         | Hyperparameter Optimization          |
|-------------------------|------------------------------------|--------------------------------------|
| **What is optimized**   | Network structure and connections  | Model hyperparameters                |
| **Search space**        | Operations, connections, patterns  | Numerical and categorical parameters |
| **Configuration**       | Requires nasConfig                 | Requires parameters                  |
| **Available algorithms**| ENAS, DARTS                        | Random, Bayesian, TPE, etc.         |
| **Resource intensive**  | Generally higher                   | Generally lower                      |
| **Result format**       | Genotype (architecture description)| Parameter assignments                |

Sources:
- examples/v1beta1/sdk/nas-with-darts.ipynb
- manifests/v1beta1/installs/katib-standalone/katib-config.yaml

## Example End-to-End Workflow

1. Define experiment with NAS configuration
2. Create the experiment in Katib
3. Katib controller creates suggestion and trials
4. Suggestion service generates candidate architectures
5. Each architecture is evaluated in a trial
6. Metrics are collected and fed back to the suggestion service
7. Process continues until max trials or stopping criteria are reached
8. Best architecture (genotype) is reported

```mermaid
sequenceDiagram
    participant User
    participant KatibCtrl as "Katib Controller"
    participant SuggestionSvc as "NAS Suggestion Service"
    participant Trial as "Trial"
    participant Metrics as "Metrics Collector"
    
    User->>KatibCtrl: Create NAS Experiment
    KatibCtrl->>SuggestionSvc: Create Suggestion
    
    loop Until max trials reached
        KatibCtrl->>SuggestionSvc: Request architecture
        SuggestionSvc->>KatibCtrl: Return candidate architecture
        KatibCtrl->>Trial: Create Trial with architecture
        Trial->>Metrics: Report performance metrics
        Metrics->>SuggestionSvc: Feed metrics back
    end
    
    KatibCtrl->>User: Return best architecture
```

Sources:
- examples/v1beta1/sdk/nas-with-darts.ipynb

## Conclusion

Neural Architecture Search in Katib offers automation for one of the most challenging aspects of deep learning - designing optimal neural network architectures. By leveraging algorithms like ENAS and DARTS, Katib provides a Kubernetes-native solution for architecture search that integrates with the broader machine learning workflow.

Sources:
- examples/v1beta1/sdk/nas-with-darts.ipynb
- manifests/v1beta1/installs/katib-standalone/katib-config.yaml
- docs/images-location.md

---

# Page: Integration Guides

# Integration Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/v1beta1/argo/README.md](examples/v1beta1/argo/README.md)
- [examples/v1beta1/argo/argo-workflow.yaml](examples/v1beta1/argo/argo-workflow.yaml)
- [examples/v1beta1/tekton/README.md](examples/v1beta1/tekton/README.md)
- [examples/v1beta1/tekton/pipeline-run.yaml](examples/v1beta1/tekton/pipeline-run.yaml)
- [manifests/v1beta1/components/namespace/namespace.yaml](manifests/v1beta1/components/namespace/namespace.yaml)
- [manifests/v1beta1/components/webhook/webhooks.yaml](manifests/v1beta1/components/webhook/webhooks.yaml)
- [pkg/metricscollector/v1beta1/common/const.go](pkg/metricscollector/v1beta1/common/const.go)
- [pkg/webhook/v1beta1/common/const.go](pkg/webhook/v1beta1/common/const.go)
- [pkg/webhook/v1beta1/pod/const.go](pkg/webhook/v1beta1/pod/const.go)

</details>



This document provides comprehensive guidance on integrating Katib with other Kubernetes-native systems. Katib's flexible architecture allows it to work with various workflow engines and execution frameworks to run hyperparameter tuning and neural architecture search experiments.

## Overview of Katib Integrations

Katib can be integrated with various workflow engines and execution frameworks to enhance its capabilities and fit into existing ML workflows. The primary integrations covered in this guide include:

1. **Tekton Pipelines** - For running Katib trials as part of CI/CD pipelines
2. **Argo Workflows** - For complex ML workflow orchestration with Katib experiments

```mermaid
graph TD
    subgraph "Katib System"
        KatibController["Katib Controller"]
        TrialController["Trial Controller"]
        MetricsCollector["Metrics Collector"]
    end
    
    subgraph "Integration Systems"
        TektonPipelines["Tekton Pipelines"]
        ArgoWorkflows["Argo Workflows"]
        KubernetesJobs["Kubernetes Jobs"]
        OtherCRDs["Other Custom Resources"]
    end
    
    KatibController --> TrialController
    TrialController --> TektonPipelines
    TrialController --> ArgoWorkflows
    TrialController --> KubernetesJobs
    TrialController --> OtherCRDs
    
    MetricsCollector -.- TektonPipelines
    MetricsCollector -.- ArgoWorkflows
    MetricsCollector -.- KubernetesJobs
    MetricsCollector -.- OtherCRDs
```

Sources: [examples/v1beta1/tekton/README.md](), [examples/v1beta1/argo/README.md]()

## Metrics Collector Sidecar Injection

A key component for all Katib integrations is the Metrics Collector, which enables metrics gathering from trial workloads. Katib uses a sidecar injection mechanism to automatically add metrics collectors to trial pods.

### How Sidecar Injection Works

```mermaid
sequenceDiagram
    participant User
    participant K8sAPI as "Kubernetes API"
    participant MutatingWebhook as "Katib Pod Mutating Webhook"
    participant WorkflowSystem as "Workflow System (Tekton/Argo)"
    participant Pod as "Trial Pod"
    
    User->>K8sAPI: Create Experiment with TrialTemplate
    K8sAPI->>WorkflowSystem: Create Workflow
    WorkflowSystem->>K8sAPI: Create Pod
    K8sAPI->>MutatingWebhook: Intercept Pod creation
    Note over MutatingWebhook: Check namespace label
    Note over MutatingWebhook: Check pod annotations
    MutatingWebhook->>K8sAPI: Add metrics collector sidecar
    K8sAPI->>Pod: Create Pod with sidecar
    Pod->>Pod: Run workload & collect metrics
```

To enable metrics collector sidecar injection, apply the `katib.kubeflow.org/metrics-collector-injection: enabled` label to the namespace where trial pods will run:

```yaml
kubectl label namespace <your-namespace> katib.kubeflow.org/metrics-collector-injection=enabled
```

The Katib Pod Mutating Webhook will automatically inject the appropriate metrics collector sidecar into pods created in labeled namespaces.

Sources: [manifests/v1beta1/components/webhook/webhooks.yaml:51-74](), [pkg/webhook/v1beta1/common/const.go](), [manifests/v1beta1/components/namespace/namespace.yaml]()

## Tekton Pipelines Integration

Tekton Pipelines is a Kubernetes-native CI/CD system that can be integrated with Katib to run hyperparameter tuning as part of ML pipelines.

### Setup and Configuration

1. **Install Tekton Pipelines**:
   ```bash
   kubectl apply -f https://storage.googleapis.com/tekton-releases/pipeline/previous/v0.26.0/release.yaml
   ```

2. **Modify Tekton's `nop` image**:
   Tekton uses a `nop` image to stop sidecar containers after the main container completes. For Katib integration, this image must be changed to the metrics collector image to prevent the metrics collector from being killed prematurely.

   ```bash
   kubectl patch deploy tekton-pipelines-controller -n tekton-pipelines --type='json' \
     -p='[{"op": "replace", "path": "/spec/template/spec/containers/0/args/9", "value": "ghcr.io/kubeflow/katib/file-metrics-collector"}]'
   ```

3. **Update Katib ClusterRole**:
   Add permissions for Katib to create and manage Tekton resources:

   ```bash
   kubectl patch ClusterRole katib-controller -n kubeflow --type=json \
     -p='[{"op": "add", "path": "/rules/-", "value": {"apiGroups":["tekton.dev"],"resources":["pipelineruns", "taskruns"],"verbs":["get", "list", "watch", "create", "delete"]}}]'
   ```

4. **Update Katib Configuration**:
   Add Tekton's `PipelineRun` resource to Katib's list of supported trial resources:

   ```yaml
   trialResources:
     - PipelineRun.v1beta1.tekton.dev
   ```

Sources: [examples/v1beta1/tekton/README.md:8-109]()

### Integration Architecture

```mermaid
graph TD
    subgraph "Katib System"
        KatibController["Katib Controller"]
        TrialController["Trial Controller"]
    end
    
    subgraph "Tekton System"
        TektonController["Tekton Controller"]
        PipelineRun["PipelineRun"]
        TaskRun1["TaskRun 1 (Data Preprocessing)"]
        TaskRun2["TaskRun 2 (Model Training)"]
        Pod["Training Pod"]
        MetricsCollector["Metrics Collector Sidecar"]
    end
    
    KatibController -->|"Creates"| PipelineRun
    TrialController -->|"Monitors"| PipelineRun
    
    PipelineRun -->|"Creates"| TaskRun1
    TaskRun1 -->|"Output used as input"| TaskRun2
    TaskRun2 -->|"Creates"| Pod
    Pod -->|"Contains"| MetricsCollector
    
    MetricsCollector -->|"Reports metrics to"| KatibController
```

### Example Trial Template for Tekton PipelineRun

The following trial template structure shows how to configure Katib to use Tekton PipelineRun as a trial:

```yaml
trialTemplate:
  retain: true
  primaryPodLabels:
    tekton.dev/pipelineTask: model-training
  primaryContainerName: step-model-training
  successCondition: status.conditions.#(type=="Succeeded")#|#(status=="True")#
  failureCondition: status.conditions.#(type=="Succeeded")#|#(status=="False")#
  trialParameters:
    - name: learningRate
      description: Learning rate for the training model
      reference: lr
  trialSpec:
    apiVersion: tekton.dev/v1beta1
    kind: PipelineRun
    spec:
      # PipelineRun specification
```

Key components to configure:
1. `primaryPodLabels` - Identifies which pod contains the training container
2. `primaryContainerName` - Specifies the container from which to collect metrics
3. `successCondition` and `failureCondition` - JSONPath expressions to determine trial status
4. `trialParameters` - Maps Katib parameters to PipelineRun parameters

Sources: [examples/v1beta1/tekton/pipeline-run.yaml]()

## Argo Workflows Integration

Argo Workflows is a workflow engine for orchestrating parallel jobs on Kubernetes, which can be integrated with Katib for complex ML experiments.

### Setup and Configuration

1. **Install Argo Workflows**:
   ```bash
   kubectl create namespace argo
   kubectl apply -n argo -f https://github.com/argoproj/argo-workflows/releases/download/v3.1.3/install.yaml
   ```

2. **Enable metrics collector sidecar injection**:
   ```bash
   kubectl patch namespace argo -p '{"metadata":{"labels":{"katib.kubeflow.org/metrics-collector-injection":"enabled"}}}'
   ```

3. **Change Argo container runtime executor**:
   Argo Workflows needs to use the `emissary` executor to prevent it from killing the metrics collector sidecar:
   
   ```bash
   kubectl patch ConfigMap -n argo workflow-controller-configmap --type='merge' -p='{"data":{"containerRuntimeExecutor":"emissary"}}'
   ```

4. **Update Katib ClusterRole**:
   Add permissions for Katib to create and manage Argo resources:

   ```bash
   kubectl patch ClusterRole katib-controller -n kubeflow --type=json \
     -p='[{"op": "add", "path": "/rules/-", "value": {"apiGroups":["argoproj.io"],"resources":["workflows"],"verbs":["get", "list", "watch", "create", "delete"]}}]'
   ```

5. **Update Katib Configuration**:
   Add Argo's `Workflow` resource to Katib's list of supported trial resources:

   ```yaml
   trialResources:
     - Workflow.v1alpha1.argoproj.io
   ```

Sources: [examples/v1beta1/argo/README.md:9-124]()

### Integration Architecture

```mermaid
graph TD
    subgraph "Katib System"
        KatibController["Katib Controller"]
        TrialController["Trial Controller"]
    end
    
    subgraph "Argo System"
        ArgoController["Argo Workflow Controller"]
        Workflow["Workflow"]
        Step1["Step 1 (Data Preprocessing)"]
        Step2["Step 2 (Model Training)"]
        Pod["Training Pod"]
        MetricsCollector["Metrics Collector Sidecar"]
    end
    
    KatibController -->|"Creates"| Workflow
    TrialController -->|"Monitors"| Workflow
    
    Workflow -->|"Contains"| Step1
    Workflow -->|"Contains"| Step2
    Step1 -->|"Output used as input"| Step2
    Step2 -->|"Creates"| Pod
    Pod -->|"Contains"| MetricsCollector
    
    MetricsCollector -->|"Reports metrics to"| KatibController
```

### Example Trial Template for Argo Workflow

The following trial template structure shows how to configure Katib to use Argo Workflow as a trial:

```yaml
trialTemplate:
  retain: true
  primaryPodLabels:
    katib.kubeflow.org/model-training: "true"
  primaryContainerName: main
  successCondition: status.[@this].#(phase=="Succeeded")#
  failureCondition: status.[@this].#(phase=="Failed")#
  trialParameters:
    - name: learningRate
      description: Learning rate for the training model
      reference: lr
  trialSpec:
    apiVersion: argoproj.io/v1alpha1
    kind: Workflow
    spec:
      # Workflow specification
```

Key components to configure:
1. `primaryPodLabels` - Identifies which pod contains the training container
2. `primaryContainerName` - Specifies the container from which to collect metrics
3. `successCondition` and `failureCondition` - JSONPath expressions to determine workflow status
4. `trialParameters` - Maps Katib parameters to Workflow parameters

Sources: [examples/v1beta1/argo/argo-workflow.yaml]()

## Common Integration Patterns

When integrating Katib with external workflow systems, several patterns emerge:

### 1. Parameter Passing

Both Tekton and Argo examples show how parameters can be passed through the workflow:

```mermaid
graph LR
    subgraph "Parameter Flow"
        KatibExperiment["Experiment CRD"] -->|"trialParameters"| TrialTemplate
        TrialTemplate -->|"maps to"| WorkflowParams["Workflow Parameters"]
        WorkflowParams -->|"passed to"| Step1["Preprocessing Step"]
        Step1 -->|"results"| Step2["Training Step"]
        Step2 -->|"uses parameter"| TrainingCode["Training Code"]
    end
```

### 2. Metrics Collection Architecture

The metrics collection process works similarly across integrations:

```mermaid
graph TD
    subgraph "Metrics Collection Architecture"
        Training["Training Container"] -->|"writes metrics"| LogsOrFiles["Logs or Files"]
        MetricsCollector["Metrics Collector Sidecar"] -->|"reads"| LogsOrFiles
        MetricsCollector -->|"parses metrics"| DbManager["Katib DB Manager"]
        DbManager -->|"stores metrics"| KatibDB["Katib DB"]
        KatibController["Katib Controller"] -->|"retrieves metrics"| DbManager
        SuggestionService["Suggestion Service"] -->|"uses metrics"| KatibController
    end
```

Sources: [pkg/metricscollector/v1beta1/common/const.go](), [pkg/webhook/v1beta1/pod/const.go]()

### 3. Trial Status Monitoring

Katib monitors the status of trials by checking the conditions specified in the trial template:

```mermaid
sequenceDiagram
    participant EC as "Experiment Controller"
    participant TC as "Trial Controller"
    participant WF as "Workflow System"
    participant DB as "Katib DB"
    
    EC->>TC: Create Trial
    TC->>WF: Create Workflow
    loop Status Monitoring
        TC->>WF: Check status using successCondition/failureCondition
        WF->>TC: Return current status
    end
    TC->>DB: Report Trial status
    DB->>EC: Trial status updated
```

## Best Practices for Integration

1. **Label Namespaces Correctly**: Ensure that namespaces where trials run have the `katib.kubeflow.org/metrics-collector-injection: enabled` label.

2. **Configure Container Runtime Executors**: For workflow engines that manage containers (like Argo), ensure they don't terminate the metrics collector sidecars.

3. **Define Precise Success/Failure Conditions**: Use specific JSONPath expressions in `successCondition` and `failureCondition` to accurately determine trial status.

4. **Properly Structure Multi-Step Workflows**: When using preprocessing steps, ensure outputs are properly passed to training steps.

5. **Add Required RBAC Permissions**: Update Katib ClusterRole to have permissions for the CRDs it needs to create and manage.

6. **Register Trial Resources**: Add the CRD to Katib's `trialResources` configuration to enable proper handling.

Sources: [examples/v1beta1/tekton/README.md](), [examples/v1beta1/argo/README.md]()

## Troubleshooting Integration Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Metrics not collected | Metrics collector sidecar not injected | Check namespace labels and pod annotations |
| Workflow doesn't start | Missing RBAC permissions | Update Katib ClusterRole with appropriate permissions |
| Sidecar terminated too early | Incorrect container runtime executor | Configure workflow engine to preserve sidecars |
| Parameters not passed to training | Incorrect trialParameters configuration | Check parameter references and mappings |
| Trial stuck in running state | Incorrect success/failure conditions | Update JSONPath expressions in trial template |

For more information on Katib's webhooks and validation system, see [Webhooks and Validation](#2.4).

---

# Page: Pipeline Integrations (Tekton & Argo)

# Pipeline Integrations (Tekton & Argo)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/v1beta1/argo/README.md](examples/v1beta1/argo/README.md)
- [examples/v1beta1/argo/argo-workflow.yaml](examples/v1beta1/argo/argo-workflow.yaml)
- [examples/v1beta1/tekton/README.md](examples/v1beta1/tekton/README.md)
- [examples/v1beta1/tekton/pipeline-run.yaml](examples/v1beta1/tekton/pipeline-run.yaml)
- [manifests/v1beta1/components/namespace/namespace.yaml](manifests/v1beta1/components/namespace/namespace.yaml)
- [manifests/v1beta1/components/webhook/webhooks.yaml](manifests/v1beta1/components/webhook/webhooks.yaml)
- [pkg/metricscollector/v1beta1/common/const.go](pkg/metricscollector/v1beta1/common/const.go)
- [pkg/webhook/v1beta1/common/const.go](pkg/webhook/v1beta1/common/const.go)
- [pkg/webhook/v1beta1/pod/const.go](pkg/webhook/v1beta1/pod/const.go)

</details>



This document explains how to integrate Katib with Tekton Pipelines and Argo Workflows to create advanced hyperparameter tuning workflows. Katib can leverage these pipeline systems to create more complex ML workflows with multiple steps while maintaining its hyperparameter tuning capabilities.

## Integration Overview

Katib supports using custom Kubernetes resources as trial templates, allowing integration with pipeline orchestration tools. This integration enables:

- Multi-step ML workflows with preprocessing, training, and evaluation
- Parameter passing between pipeline steps
- Automated metrics collection from pipeline steps
- Hyperparameter tuning across pipeline runs

```mermaid
graph TD
    subgraph "Katib System"
        ExperimentController["Experiment Controller"]
        TrialController["Trial Controller"]
        MetricsCollector["Metrics Collector"]
    end
    
    subgraph "Pipeline Integration"
        PipelineResource["Pipeline Resource (Tekton/Argo)"]
        Step1["Preprocessing Step"]
        Step2["Training Step (with HP tuning)"]
    end
    
    User(["User"]) -->|"Creates"| Experiment["Experiment CR"]
    Experiment -->|"Processed by"| ExperimentController
    ExperimentController -->|"Creates"| Trial["Trial CR"]
    Trial -->|"Processed by"| TrialController
    TrialController -->|"Creates"| PipelineResource
    PipelineResource -->|"Runs"| Step1
    Step1 -->|"Passes data to"| Step2
    Step2 -->|"Runs with"| MetricsCollector
    MetricsCollector -->|"Reports metrics to"| ExperimentController
```

Sources: [examples/v1beta1/tekton/README.md](), [examples/v1beta1/argo/README.md]()

## Common Requirements for Pipeline Integration

Both Tekton and Argo integrations require similar configuration changes to Katib:

1. **Update Katib ClusterRole** to allow management of pipeline resources
2. **Modify Katib controller configuration** to recognize pipeline resources
3. **Configure metrics collection** in pipeline environments

### Metrics Collection Configuration

Katib injects a metrics collector sidecar into pods based on:
- Namespace labeled with `katib.kubeflow.org/metrics-collector-injection: enabled`
- Pod being part of a Katib trial with matching labels

```mermaid
sequenceDiagram
    participant User
    participant KatibCtrl as "Katib Controller"
    participant PipelineCtrl as "Pipeline Controller"
    participant Pod as "Trial Pod"
    participant MC as "Metrics Collector"
    
    User->>KatibCtrl: Create Experiment
    KatibCtrl->>KatibCtrl: Create Trial
    KatibCtrl->>PipelineCtrl: Create Pipeline Resource
    PipelineCtrl->>Pod: Create Pod with training task
    KatibCtrl->>Pod: Inject Metrics Collector Sidecar
    Pod->>Pod: Run training
    Pod->>MC: Output metrics
    MC->>KatibCtrl: Collect & report metrics
    KatibCtrl->>KatibCtrl: Suggest new hyperparameters
    KatibCtrl->>PipelineCtrl: Create new Pipeline Resource
```

Sources: [pkg/webhook/v1beta1/common/const.go](), [pkg/metricscollector/v1beta1/common/const.go]()

## Tekton Pipelines Integration

### Prerequisites

- Kubernetes cluster with Katib installed
- Tekton Pipelines v0.26.0 or later

### Setup Steps

1. **Install Tekton Pipelines**:
   ```bash
   kubectl apply -f https://storage.googleapis.com/tekton-releases/pipeline/previous/v0.26.0/release.yaml
   ```

2. **Modify Tekton's `nop` image**:
   Tekton uses a `nop` image to stop sidecar containers after the main container completes. Since Katib needs its metrics collector sidecar to continue running, you must set this image to match your metrics collector:
   
   ```bash
   kubectl patch deploy tekton-pipelines-controller -n tekton-pipelines --type='json' \
     -p='[{"op": "replace", "path": "/spec/template/spec/containers/0/args/9", "value": "ghcr.io/kubeflow/katib/file-metrics-collector"}]'
   ```

3. **Update Katib's ClusterRole**:
   ```bash
   kubectl patch ClusterRole katib-controller -n kubeflow --type=json \
     -p='[{"op": "add", "path": "/rules/-", "value": {"apiGroups":["tekton.dev"],"resources":["pipelineruns", "taskruns"],"verbs":["get", "list", "watch", "create", "delete"]}}]'
   ```

4. **Update Katib's configuration**:
   Add `PipelineRun.v1beta1.tekton.dev` to the `trialResources` in the Katib config.

Sources: [examples/v1beta1/tekton/README.md:8-108]()

### Example: Tekton Pipeline Trial Template

```yaml
trialTemplate:
  primaryPodLabels:
    tekton.dev/pipelineTask: model-training
  primaryContainerName: step-model-training
  successCondition: status.conditions.#(type=="Succeeded")#|#(status=="True")#
  failureCondition: status.conditions.#(type=="Succeeded")#|#(status=="False")#
  trialParameters:
    - name: learningRate
      reference: lr
  trialSpec:
    apiVersion: tekton.dev/v1beta1
    kind: PipelineRun
    spec:
      pipelineSpec:
        tasks:
          - name: data-preprocessing
            # Data preprocessing task
          - name: model-training
            # Training task with hyperparameter tuning
```

Sources: [examples/v1beta1/tekton/pipeline-run.yaml:30-97]()

## Argo Workflows Integration

### Prerequisites

- Kubernetes cluster with Katib installed
- Argo Workflows v3.1.3 or later

### Setup Steps

1. **Install Argo Workflows**:
   ```bash
   kubectl create namespace argo
   kubectl apply -n argo -f https://github.com/argoproj/argo-workflows/releases/download/v3.1.3/install.yaml
   ```

2. **Enable Metrics Collector injection**:
   ```bash
   kubectl patch namespace argo -p '{"metadata":{"labels":{"katib.kubeflow.org/metrics-collector-injection":"enabled"}}}'
   ```

3. **Change Argo's Container Runtime Executor to `emissary`**:
   Argo's default container runtime executor will kill sidecar containers, which prevents Katib's metrics collector from working:
   
   ```bash
   kubectl patch ConfigMap -n argo workflow-controller-configmap --type='merge' -p='{"data":{"containerRuntimeExecutor":"emissary"}}'
   ```

4. **Update Katib's ClusterRole**:
   ```bash
   kubectl patch ClusterRole katib-controller -n kubeflow --type=json \
     -p='[{"op": "add", "path": "/rules/-", "value": {"apiGroups":["argoproj.io"],"resources":["workflows"],"verbs":["get", "list", "watch", "create", "delete"]}}]'
   ```

5. **Update Katib's configuration**:
   Add `Workflow.v1alpha1.argoproj.io` to the `trialResources` in the Katib config.

Sources: [examples/v1beta1/argo/README.md:9-121]()

### Example: Argo Workflow Trial Template

```yaml
trialTemplate:
  primaryPodLabels:
    katib.kubeflow.org/model-training: "true"
  primaryContainerName: main
  successCondition: status.[@this].#(phase=="Succeeded")#
  failureCondition: status.[@this].#(phase=="Failed")#
  trialParameters:
    - name: learningRate
      reference: lr
  trialSpec:
    apiVersion: argoproj.io/v1alpha1
    kind: Workflow
    spec:
      entrypoint: hp-workflow
      templates:
        - name: hp-workflow
          steps:
            - - name: data-preprocessing
                # Data preprocessing step
            - - name: model-training
                # Training step with hyperparameter tuning
```

Sources: [examples/v1beta1/argo/argo-workflow.yaml:30-83]()

## Trial Template Configuration for Pipelines

When using pipelines with Katib, several trial template fields require special attention:

| Field | Description | Example (Tekton) | Example (Argo) |
|-------|-------------|------------------|----------------|
| `primaryPodLabels` | Labels to identify the pod containing the main training container | `tekton.dev/pipelineTask: model-training` | `katib.kubeflow.org/model-training: "true"` |
| `primaryContainerName` | Name of the container that runs the training code | `step-model-training` | `main` |
| `successCondition` | JSONPath condition indicating successful completion | `status.conditions.#(type=="Succeeded")#\|#(status=="True")#` | `status.[@this].#(phase=="Succeeded")#` |
| `failureCondition` | JSONPath condition indicating failure | `status.conditions.#(type=="Succeeded")#\|#(status=="False")#` | `status.[@this].#(phase=="Failed")#` |

Sources: [examples/v1beta1/tekton/pipeline-run.yaml:31-35](), [examples/v1beta1/argo/argo-workflow.yaml:31-36]()

## Parameter Passing in Pipelines

Both Tekton and Argo support parameter passing between pipeline steps, which is useful for data preprocessing before model training.

### Tekton Parameter Passing

```mermaid
graph LR
    Step1["Data Preprocessing Task"] -->|"results.epochs-post"| Step2["Model Training Task"]
    Step2 -->|"Uses parameter"| Training["Training with Hyperparameters"]
```

```yaml
# From data-preprocessing task
results:
  - name: epochs-post
    description: "Number of training examples after optimization"

# To model-training task
params:
  - name: epochs
    value: $(tasks.data-preprocessing.results.epochs-post)
```

Sources: [examples/v1beta1/tekton/pipeline-run.yaml:67-82]()

### Argo Parameter Passing

```mermaid
graph LR
    Step1["Data Preprocessing Step"] -->|"outputs.result"| Step2["Model Training Step"]
    Step2 -->|"Uses parameter"| Training["Training with Hyperparameters"]
```

```yaml
# From data-preprocessing step to model-training step
arguments:
  parameters:
    - name: epochs
      value: "{{steps.data-preprocessing.outputs.result}}"
```

Sources: [examples/v1beta1/argo/argo-workflow.yaml:54-57]()

## Common Issues and Troubleshooting

### Metrics Collection Issues

- Ensure namespace is labeled with `katib.kubeflow.org/metrics-collector-injection: enabled`
- For Tekton: Verify Tekton `nop` image is set to a Katib metrics collector image
- For Argo: Confirm container runtime executor is set to `emissary`
- Check primary pod labels and container name match what's in your trial template

### Permission Issues

- Verify Katib ClusterRole has permissions for pipeline resources
- Check that Katib controller has been restarted after configuration changes

Sources: [examples/v1beta1/tekton/README.md:25-58](), [examples/v1beta1/argo/README.md:35-54]()

## Reference Implementation

For complete examples of pipeline integrations, see:
- Tekton example: [examples/v1beta1/tekton/pipeline-run.yaml]()
- Argo example: [examples/v1beta1/argo/argo-workflow.yaml]()

These examples demonstrate how to create multi-step workflows with data preprocessing and model training steps, while allowing Katib to tune hyperparameters and collect metrics.

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-publish-images.yaml](.github/workflows/build-and-publish-images.yaml)
- [.github/workflows/e2e-test-darts-cifar10.yaml](.github/workflows/e2e-test-darts-cifar10.yaml)
- [.github/workflows/e2e-test-enas-cifar10.yaml](.github/workflows/e2e-test-enas-cifar10.yaml)
- [.github/workflows/e2e-test-pytorch-mnist.yaml](.github/workflows/e2e-test-pytorch-mnist.yaml)
- [.github/workflows/e2e-test-simple-pbt.yaml](.github/workflows/e2e-test-simple-pbt.yaml)
- [.github/workflows/e2e-test-tf-mnist-with-summaries.yaml](.github/workflows/e2e-test-tf-mnist-with-summaries.yaml)
- [.github/workflows/e2e-test-ui-random-search-postgres.yaml](.github/workflows/e2e-test-ui-random-search-postgres.yaml)
- [.github/workflows/template-publish-image/action.yaml](.github/workflows/template-publish-image/action.yaml)
- [.github/workflows/template-setup-e2e-test/action.yaml](.github/workflows/template-setup-e2e-test/action.yaml)
- [.github/workflows/test-go.yaml](.github/workflows/test-go.yaml)
- [.github/workflows/test-lint.yaml](.github/workflows/test-lint.yaml)
- [.github/workflows/test-node.yaml](.github/workflows/test-node.yaml)
- [.github/workflows/test-python.yaml](.github/workflows/test-python.yaml)
- [cmd/metricscollector/v1beta1/tfevent-metricscollector/Dockerfile](cmd/metricscollector/v1beta1/tfevent-metricscollector/Dockerfile)
- [docs/release/README.md](docs/release/README.md)
- [examples/v1beta1/trial-images/enas-cnn-cifar10/Dockerfile.cpu](examples/v1beta1/trial-images/enas-cnn-cifar10/Dockerfile.cpu)
- [examples/v1beta1/trial-images/enas-cnn-cifar10/Dockerfile.gpu](examples/v1beta1/trial-images/enas-cnn-cifar10/Dockerfile.gpu)
- [examples/v1beta1/trial-images/tf-mnist-with-summaries/Dockerfile](examples/v1beta1/trial-images/tf-mnist-with-summaries/Dockerfile)
- [scripts/v1beta1/build.sh](scripts/v1beta1/build.sh)
- [scripts/v1beta1/push.sh](scripts/v1beta1/push.sh)
- [test/e2e/v1beta1/hack/aws/argo_workflow.py](test/e2e/v1beta1/hack/aws/argo_workflow.py)

</details>



This guide is intended for developers who want to contribute to the Katib project. It covers development environment setup, codebase structure, building and testing Katib components, and the release process. For an overview of Katib and its architecture, see [Katib Overview](#1) and [System Architecture](#2).

## Development Environment Setup

To contribute to Katib, you'll need the following tools and dependencies:

- **Go**: Katib is primarily written in Go
- **Docker**: Docker Desktop should have containerd image store enabled to build multi-arch images
- **Kubernetes cluster**: For local testing (Minikube, Kind, etc.)
- **Python**: Various versions are needed for different components
- **Node.js**: Version 16+ for UI frontend development
- **Make**: For automation of build and test processes

## Codebase Structure

```mermaid
graph TD
    subgraph "Katib Repository"
        cmd["cmd/ - Main component entrypoints"]
        pkg["pkg/ - Core libraries and implementation"]
        examples["examples/ - Sample configurations"]
        test["test/ - Test suites"]
        scripts["scripts/ - Build and release utilities"]
        sdk["sdk/ - Python SDK"]
    end
    
    subgraph "Main Components"
        controller["katib-controller - Main controller"]
        db["db-manager - Database operations"]
        ui["ui - Web interface"]
        metrics["metricscollector - Metrics collection"]
        suggestion["suggestion - Parameter generation algorithms"]
        earlyStop["earlystopping - Trial termination algorithms"]
    end
    
    cmd --> controller
    cmd --> db
    cmd --> ui
    cmd --> metrics
    cmd --> suggestion
    cmd --> earlyStop
```

Sources: `.github/workflows/build-and-publish-images.yaml`, `test/e2e/v1beta1/hack/aws/argo_workflow.py`

## Development Workflow

The development process for Katib follows standard open source workflow:

```mermaid
graph LR
    fork["Fork Repository"] --> clone["Clone Locally"]
    clone --> setup["Setup Environment"]
    setup --> branch["Create Branch"]
    branch --> code["Make Changes"]
    code --> test["Run Tests"]
    test --> pr["Submit Pull Request"]
    pr --> review["Code Review"]
    review --> merge["Merge"]
```

Sources: `.github/workflows/test-go.yaml`, `.github/workflows/test-lint.yaml`

## Building Katib

Katib consists of multiple container images. You can build all images with:

```bash
make build REGISTRY=<registry> TAG=<tag> ARCH=<architecture>
```

Where:
- `<registry>` is your container registry
- `<tag>` is the image tag
- `<architecture>` is the CPU architecture (e.g., linux/amd64,linux/arm64)

You can also use the underlying script directly:

```bash
./scripts/v1beta1/build.sh <registry> <tag> <architecture>
```

The build process creates the following image categories:

```mermaid
graph TD
    subgraph "Katib Images"
        core["Core Images"]
        suggestion["Suggestion Images"]
        earlyStop["Early Stopping Images"]
        examples["Example Training Images"]
    end
    
    core --> controller["katib-controller"]
    core --> dbManager["katib-db-manager"]
    core --> ui["katib-ui"]
    core --> fileMetrics["file-metrics-collector"]
    core --> tfMetrics["tfevent-metrics-collector"]
    
    suggestion --> hyperopt["suggestion-hyperopt"]
    suggestion --> hyperband["suggestion-hyperband"]
    suggestion --> skopt["suggestion-skopt"]
    suggestion --> goptuna["suggestion-goptuna"]
    suggestion --> optuna["suggestion-optuna"]
    suggestion --> enas["suggestion-enas"]
    suggestion --> darts["suggestion-darts"]
    suggestion --> pbt["suggestion-pbt"]
    
    earlyStop --> median["earlystopping-medianstop"]
    
    examples --> pytorch["pytorch-mnist"]
    examples --> tf["tf-mnist-with-summaries"]
    examples --> enasCifar["enas-cnn-cifar10"]
    examples --> dartsCifar["darts-cnn-cifar10"]
    examples --> simplePbt["simple-pbt"]
```

Sources: `scripts/v1beta1/build.sh:19-142`, `scripts/v1beta1/push.sh:20-113`

## Testing Katib

### Unit Tests

Unit tests verify functionality of individual components:

```bash
# Run all Go unit tests
make test

# Run Python tests
make pytest

# Run skopt tests with Python 3.9
make pytest-skopt

# Format check
make check

# Frontend checks (only for UI changes)
make prettier-check
make lint-check
```

Unit tests are automatically run on pull requests with GitHub Actions against multiple Kubernetes versions.

Sources: `.github/workflows/test-go.yaml:12-80`, `.github/workflows/test-python.yaml:12-47`, `.github/workflows/test-node.yaml:12-102`

### End-to-End Tests

E2E tests deploy Katib components to a Kubernetes cluster and run actual experiments to verify integration:

```mermaid
graph TD
    subgraph "E2E Test Framework"
        setup["Setup Test Environment"]
        buildImages["Build Test Images"]
        deploy["Deploy Katib Components"]
        run["Run Test Experiments"]
        validate["Validate Results"]
        cleanup["Cleanup"]
    end
    
    setup --> buildImages
    buildImages --> deploy
    deploy --> run
    run --> validate
    validate --> cleanup
```

The CI system runs multiple E2E test workflows with different configurations:

| Test Configuration | Description |
|-------------------|-------------|
| pytorch-mnist | Tests with PyTorch MNIST examples |
| tf-mnist-with-summaries | Tests with TensorFlow MNIST examples |
| enas-cifar10 | Tests with ENAS CNN CIFAR10 examples |
| darts-cifar10 | Tests with DARTS CNN CIFAR10 examples |
| simple-pbt | Tests with Population Based Training |
| ui-random-search-postgres | Tests UI with Postgres database |

Each test runs against multiple Kubernetes versions to ensure compatibility.

Sources: `.github/workflows/e2e-test-pytorch-mnist.yaml`, `.github/workflows/e2e-test-tf-mnist-with-summaries.yaml`, `.github/workflows/e2e-test-enas-cifar10.yaml`, `.github/workflows/e2e-test-darts-cifar10.yaml`, `.github/workflows/e2e-test-simple-pbt.yaml`, `.github/workflows/e2e-test-ui-random-search-postgres.yaml`

## Release Process

Katib follows [Semantic Versioning](https://semver.org/) with format `vX.Y.Z`, where:
- `X` is the major version
- `Y` is the minor version
- `Z` is the patch version

### Release Workflow

```mermaid
graph TD
    setup["Setup Requirements"] --> prepare["Verify Build"]
    prepare --> release["Create Release"]
    release --> publish["Publish Images & SDK"]
    publish --> update["Update Documentation"]
    update --> changelog["Generate Changelog"]
    changelog --> github["Create GitHub Release"]
    
    subgraph "Release Command"
        makeRelease["make release BRANCH=release-X.Y TAG=vX.Y.Z"]
    end
    
    release --> makeRelease
```

Sources: `docs/release/README.md:32-128`

### Prerequisites for Release

- Tools defined in the Contributing Guide
- Write permission for the Katib repository
- Maintainer access to the Katib SDK
- Owner access to the Katib Dockerhub
- GitHub Token for generating changelog
- PyPI Token for publishing SDK

### Versioning Policy

- Release branches are named `release-X.Y` (e.g., `release-0.11`)
- Release tags are named `vX.Y.Z` (e.g., `v0.11.1`)
- Pre-releases are named `vX.Y.Z-rc.N` where N is the release candidate number

Sources: `docs/release/README.md:34-56`

### Release Commands

```bash
# Clone repository
git clone git@github.com:kubeflow/katib.git $GOPATH/src/github.com/kubeflow/katib

# Verify you can build images
make build REGISTRY=private-registry TAG=latest

# Create release
make release BRANCH=release-X.Y TAG=vX.Y.Z

# Update changelog
python docs/release/changelog.py --token=<github-token> --range=<previous-release>..<current-release>
```

The release process will:
1. Create the release branch if it doesn't exist
2. Create a tag from the release branch
3. Build and publish Katib images with the specified tag
4. Publish the Python SDK
5. Push changes to the upstream branch

Sources: `docs/release/README.md:73-105`

## Developing Katib Trial Images

Katib trial images contain the training code that will be executed during hyperparameter tuning. Example trial images are provided in the repository for reference:

| Trial Image | Purpose |
|-------------|---------|
| pytorch-mnist | PyTorch MNIST example (CPU & GPU) |
| tf-mnist-with-summaries | TensorFlow MNIST with metrics outputs |
| enas-cnn-cifar10 | ENAS CNN for CIFAR-10 (CPU & GPU) |
| darts-cnn-cifar10 | DARTS CNN for CIFAR-10 (CPU & GPU) |
| simple-pbt | Simple example for Population Based Training |

When developing new trial images, follow these examples for proper metrics collection and integration with Katib.

Sources: `examples/v1beta1/trial-images/enas-cnn-cifar10/Dockerfile.cpu`, `examples/v1beta1/trial-images/enas-cnn-cifar10/Dockerfile.gpu`, `examples/v1beta1/trial-images/tf-mnist-with-summaries/Dockerfile`

## Contributing Guidelines

1. Fork and clone the repository
2. Set up your development environment
3. Make your changes in a new branch
4. Run tests to verify your changes
5. Submit a pull request
6. Address review comments

All pull requests go through automated checks:
- Code formatting and linting
- Unit tests with multiple Kubernetes versions
- End-to-end tests for affected components

Code quality is maintained through:
- Shell script checks (`make shellcheck`)
- Pre-commit hooks (`pre-commit run --all-files`)
- Go tests (`make test`)
- Python tests (`make pytest`)
- Frontend tests for UI changes

Sources: `.github/workflows/test-lint.yaml`, `.github/workflows/test-go.yaml`, `.github/workflows/test-python.yaml`, `.github/workflows/test-node.yaml`

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-publish-images.yaml](.github/workflows/build-and-publish-images.yaml)
- [.github/workflows/e2e-test-darts-cifar10.yaml](.github/workflows/e2e-test-darts-cifar10.yaml)
- [.github/workflows/e2e-test-enas-cifar10.yaml](.github/workflows/e2e-test-enas-cifar10.yaml)
- [.github/workflows/e2e-test-pytorch-mnist.yaml](.github/workflows/e2e-test-pytorch-mnist.yaml)
- [.github/workflows/e2e-test-simple-pbt.yaml](.github/workflows/e2e-test-simple-pbt.yaml)
- [.github/workflows/e2e-test-tf-mnist-with-summaries.yaml](.github/workflows/e2e-test-tf-mnist-with-summaries.yaml)
- [.github/workflows/e2e-test-ui-random-search-postgres.yaml](.github/workflows/e2e-test-ui-random-search-postgres.yaml)
- [.github/workflows/template-publish-image/action.yaml](.github/workflows/template-publish-image/action.yaml)
- [.github/workflows/template-setup-e2e-test/action.yaml](.github/workflows/template-setup-e2e-test/action.yaml)
- [.github/workflows/test-go.yaml](.github/workflows/test-go.yaml)
- [.github/workflows/test-lint.yaml](.github/workflows/test-lint.yaml)
- [.github/workflows/test-node.yaml](.github/workflows/test-node.yaml)
- [.github/workflows/test-python.yaml](.github/workflows/test-python.yaml)
- [cmd/metricscollector/v1beta1/tfevent-metricscollector/Dockerfile](cmd/metricscollector/v1beta1/tfevent-metricscollector/Dockerfile)
- [docs/release/README.md](docs/release/README.md)
- [examples/v1beta1/trial-images/enas-cnn-cifar10/Dockerfile.cpu](examples/v1beta1/trial-images/enas-cnn-cifar10/Dockerfile.cpu)
- [examples/v1beta1/trial-images/enas-cnn-cifar10/Dockerfile.gpu](examples/v1beta1/trial-images/enas-cnn-cifar10/Dockerfile.gpu)
- [examples/v1beta1/trial-images/tf-mnist-with-summaries/Dockerfile](examples/v1beta1/trial-images/tf-mnist-with-summaries/Dockerfile)
- [scripts/v1beta1/build.sh](scripts/v1beta1/build.sh)
- [scripts/v1beta1/push.sh](scripts/v1beta1/push.sh)
- [test/e2e/v1beta1/hack/aws/argo_workflow.py](test/e2e/v1beta1/hack/aws/argo_workflow.py)

</details>



This document provides detailed instructions for building and testing Kubeflow Katib. It covers the development environment setup, building component images, running various types of tests, and understanding the Continuous Integration (CI) workflows used in the project.

For information about the release process, see [Release Process](#8.2).

## Development Environment Prerequisites

Before you begin building and testing Katib, ensure you have the following tools and dependencies installed:

- Go (compatible with version in [go.mod]())
- Docker with buildx support
- Python 3.8+ (for SDK and Python components)
- Node.js 16.20.2+ (for UI components)
- kubectl
- Kubernetes cluster (for E2E testing)

Sources: [.github/workflows/test-go.yaml](), [.github/workflows/test-node.yaml](), [.github/workflows/test-python.yaml]()

## Building Katib Components

### Build Process Overview

The diagram below illustrates the overall build process for Katib components:

```mermaid
flowchart TD
    subgraph "Build Process"
        Build["build.sh Script"] -->|"Executes"| DockerBuildx["Docker Buildx"]
        DockerBuildx -->|"Creates"| Images["Component Images"]
        Images -->|"Optional: push.sh"| Registry["Container Registry"]
    end
    
    subgraph "Component Categories"
        Images --> CoreComponents["Core Components"]
        Images --> MetricsCollectors["Metrics Collectors"]
        Images --> SuggestionServices["Suggestion Services"]
        Images --> EarlyStopping["Early Stopping"]
        Images --> Examples["Example Training Images"]
    end
    
    CoreComponents --> Controller["katib-controller"]
    CoreComponents --> DBManager["katib-db-manager"]
    CoreComponents --> UI["katib-ui"]
    
    MetricsCollectors --> FileMC["file-metrics-collector"]
    MetricsCollectors --> TFEventMC["tfevent-metrics-collector"]
    
    SuggestionServices --> Hyperopt["suggestion-hyperopt"]
    SuggestionServices --> Hyperband["suggestion-hyperband"]
    SuggestionServices --> Skopt["suggestion-skopt"]
    SuggestionServices --> Goptuna["suggestion-goptuna"]
    SuggestionServices --> Optuna["suggestion-optuna"]
    SuggestionServices --> ENAS["suggestion-enas"]
    SuggestionServices --> DARTS["suggestion-darts"]
    SuggestionServices --> PBT["suggestion-pbt"]
    
    EarlyStopping --> MedianStop["earlystopping-medianstop"]
    
    Examples --> PyTorchMNIST["pytorch-mnist-cpu/gpu"]
    Examples --> TFMNIST["tf-mnist-with-summaries"]
    Examples --> ENASCIFAR["enas-cnn-cifar10-cpu/gpu"]
    Examples --> DARTSCIFAR["darts-cnn-cifar10-cpu/gpu"]
    Examples --> SimplePBT["simple-pbt"]
```

Sources: [scripts/v1beta1/build.sh]()

### Building All Components

To build all Katib component images, use the main build script:

```bash
./scripts/v1beta1/build.sh <IMAGE_REGISTRY> <TAG> <ARCHITECTURE>
```

For example:
```bash
./scripts/v1beta1/build.sh kubeflowkatib latest linux/amd64
```

The build script supports multiple CPU architectures:
- `linux/amd64`
- `linux/arm64` 
- `linux/ppc64le`

You can build for multiple architectures by comma-separating them:
```bash
./scripts/v1beta1/build.sh kubeflowkatib latest linux/amd64,linux/arm64
```

Sources: [scripts/v1beta1/build.sh:17-49]()

### Pushing Images to a Registry

After building images, you can push them to a container registry using:

```bash
./scripts/v1beta1/push.sh <IMAGE_REGISTRY> <TAG>
```

For example:
```bash
./scripts/v1beta1/push.sh kubeflowkatib latest
```

This will push all Katib component images with the specified tag to the given registry.

Sources: [scripts/v1beta1/push.sh]()

## Testing Katib

Katib uses multiple test methods to ensure code quality and functionality:

```mermaid
flowchart TD
    subgraph "Katib Testing Framework"
        UnitTests["Unit Tests"] --> GoTests["Go Tests"]
        UnitTests --> PythonTests["Python Tests"]
        UnitTests --> FrontendTests["Frontend Tests"]
        
        E2ETests["End-to-End Tests"] --> ComponentTests["Component Integration Tests"]
        E2ETests --> AlgorithmTests["Algorithm Tests"]
        E2ETests --> UITests["UI Integration Tests"]
        
        CodeQuality["Code Quality"] --> Linting["Linting"]
        CodeQuality --> CodeFormatting["Code Formatting"]
    end
    
    GoTests -->|"make test"| TestResults["Test Results"]
    PythonTests -->|"make pytest"| TestResults
    FrontendTests -->|"npm run test:prod"| TestResults
    ComponentTests -->|"E2E Workflows"| E2EResults["E2E Test Results"]
    AlgorithmTests -->|"E2E Workflows"| E2EResults
    UITests -->|"Cypress Tests"| UITestResults["UI Test Results"]
    Linting -->|"make shellcheck & pre-commit"| QualityResults["Quality Check Results"]
    CodeFormatting -->|"make check & prettier-check"| QualityResults
```

Sources: [.github/workflows/test-go.yaml](), [.github/workflows/test-python.yaml](), [.github/workflows/test-node.yaml](), [.github/workflows/test-lint.yaml]()

### Unit Testing

#### Go Tests

Run Go unit tests with:

```bash
make test
```

You can specify a Kubernetes version for the environment tests:

```bash
make test ENVTEST_K8S_VERSION=1.29.3
```

This executes tests and generates code coverage reports.

Sources: [.github/workflows/test-go.yaml:56-57]()

#### Python Tests

Run Python unit tests with:

```bash
make pytest
```

For testing the skopt suggestion service (which requires Python 3.9):

```bash
make pytest-skopt
```

Sources: [.github/workflows/test-python.yaml:26-47]()

#### Frontend Tests

For UI component tests:

```bash
# Format check
make prettier-check

# Lint check
cd pkg/ui/v1beta1/frontend && npm run lint-check

# Unit tests
cd pkg/ui/v1beta1/frontend && npm run test:prod
```

Sources: [.github/workflows/test-node.yaml:26-69]()

### Code Quality Checks

#### Code Formatting and Generation

```bash
# Verify generated code and formatting
make check
```

This checks Go modules, generated Go/Python code, and formatting.

#### Shell Script Checking

```bash
make shellcheck
```

Sources: [.github/workflows/test-lint.yaml:26-30]()

### End-to-End (E2E) Testing

E2E tests verify that all Katib components work together correctly in a Kubernetes environment.

#### Setting Up E2E Test Environment

```bash
# Basic setup with minikube
minikube start --driver=docker

# For CI environment (GitHub Actions workflow)
./.github/workflows/template-setup-e2e-test kubernetes-version=v1.29.2 python-version=3.10
```

Sources: [.github/workflows/template-setup-e2e-test/action.yaml]()

#### Running E2E Tests

Katib E2E tests are organized by component and algorithm. The following table shows the main test configurations:

| Test Configuration | Description | Command |
|-------------------|-------------|---------|
| PyTorch MNIST | Tests hyperparameter optimization algorithms with PyTorch MNIST example | Use experiments: random, grid, bayesian-optimization, etc. |
| TF MNIST with Summaries | Tests TensorFlow Job integration with TF Event metrics collector | Use experiments: tfjob-mnist-with-summaries |
| ENAS CNN CIFAR10 | Tests Neural Architecture Search with ENAS algorithm | Use experiments: enas-cpu |
| DARTS CNN CIFAR10 | Tests Neural Architecture Search with DARTS algorithm | Use experiments: darts-cpu |
| Simple PBT | Tests Population Based Training algorithm | Use experiments: simple-pbt |
| UI with PostgreSQL | Tests Katib UI with PostgreSQL database | Use database-type: postgres |

Example command for running E2E tests:
```bash
./.github/workflows/template-e2e-test experiments=random,grid,hyperband trial-images=pytorch-mnist-cpu
```

Sources: [.github/workflows/e2e-test-pytorch-mnist.yaml](), [.github/workflows/e2e-test-darts-cifar10.yaml](), [.github/workflows/e2e-test-enas-cifar10.yaml](), [.github/workflows/e2e-test-simple-pbt.yaml](), [.github/workflows/e2e-test-tf-mnist-with-summaries.yaml](), [.github/workflows/e2e-test-ui-random-search-postgres.yaml]()

#### UI E2E Tests with Cypress

Katib UI uses Cypress for browser testing:

```bash
cd pkg/ui/v1beta1/frontend
npm run start & npx wait-on http://localhost:4200
npm run ui-test-ci-all
```

This runs tests in both Chrome and Firefox browsers.

Sources: [.github/workflows/test-node.yaml:72-102]()

## Continuous Integration

Katib uses GitHub Actions for CI/CD. Below is a diagram of the CI workflow:

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflows"
        PR["Pull Request"] -->|"Triggers"| Checks["CI Checks"]
        Checks --> GoTest["Go Tests\n(test-go.yaml)"]
        Checks --> PythonTest["Python Tests\n(test-python.yaml)"]
        Checks --> NodeTest["Frontend Tests\n(test-node.yaml)"]
        Checks --> Lint["Linting\n(test-lint.yaml)"]
        Checks --> E2ETests["E2E Tests"]
        
        E2ETests --> PytorchE2E["PyTorch MNIST E2E\n(e2e-test-pytorch-mnist.yaml)"]
        E2ETests --> DartsE2E["DARTS CIFAR10 E2E\n(e2e-test-darts-cifar10.yaml)"]
        E2ETests --> EnasE2E["ENAS CIFAR10 E2E\n(e2e-test-enas-cifar10.yaml)"]
        E2ETests --> PBTE2E["Simple PBT E2E\n(e2e-test-simple-pbt.yaml)"]
        E2ETests --> TFE2E["TF MNIST E2E\n(e2e-test-tf-mnist-with-summaries.yaml)"]
        E2ETests --> UIE2E["UI with PostgreSQL E2E\n(e2e-test-ui-random-search-postgres.yaml)"]
        
        Merge["Merge to Master/Release Branch"] -->|"Triggers"| Publish["Build and Publish Images\n(build-and-publish-images.yaml)"]
        Publish -->|"Push to"| DockerHub["Docker Hub\n(kubeflowkatib/*)"]
        Publish -->|"Push to"| GHCR["GitHub Container Registry\n(ghcr.io/kubeflow/katib/*)"]
    end
```

Sources: [.github/workflows/build-and-publish-images.yaml](), [.github/workflows/template-publish-image/action.yaml]()

### CI Workflow Details

1. **Pull Request Validation**:
   - Each PR triggers multiple CI checks
   - Tests are run on Ubuntu 22.04
   - Tests include different K8s versions: 1.29.x, 1.30.x, 1.31.x

2. **E2E Test Environment**:
   - E2E tests use Minikube clusters
   - Tests run with different Python versions depending on component requirements
   - Trial images are built as part of the test

3. **Image Publishing**:
   - Images are automatically published when changes are merged to:
     - `master` branch
     - `release-*` branches
     - Tag with pattern `v*`
   - Images are pushed to both Docker Hub and GitHub Container Registry

Sources: [.github/workflows/build-and-publish-images.yaml:34-42]()

## Release Process Building and Testing

The release process involves building and testing steps specific to creating a new Katib release:

1. **Prerequisites**:
   - Ensure Docker Desktop has containerd image store enabled for multi-arch images
   - Access to the [Katib DockerHub](https://hub.docker.com/u/kubeflowkatib) repository

2. **Building for Release**:
   ```bash
   make build REGISTRY=private-registry TAG=latest
   ```

3. **Creating a Release**:
   ```bash
   make release BRANCH=release-X.Y TAG=vX.Y.Z
   ```

   This command:
   - Creates a release branch if it doesn't exist
   - Creates a tag from the release branch
   - Publishes Katib images with the specified tag
   - Updates manifests and the Python SDK version
   - Commits changes with a release message

Sources: [docs/release/README.md:70-104]()

## AWS E2E Testing (Advanced)

For large-scale E2E testing, Katib uses Argo Workflows to orchestrate tests in AWS environments:

```mermaid
flowchart TD
    subgraph "AWS E2E Testing"
        Argo["Argo Workflow"] -->|"Initial step"| Checkout["Checkout Repos"]
        Checkout -->|"Build images"| BuildAll["Build All Images"]
        Checkout -->|"Create cluster"| CreateCluster["Create EKS Cluster"]
        
        BuildAll -->|"Wait for completion"| SetupKatib["Setup Katib"]
        CreateCluster -->|"Wait for completion"| SetupKatib
        
        SetupKatib -->|"Run in parallel"| RunExperiments["Run Katib Experiments"]
        RunExperiments -->|"Test results"| TestResults["Test Results"]
        
        subgraph "Exit Handler"
            DeleteCluster["Delete EKS Cluster"]
        end
    end
```

This testing framework:
- Dynamically creates EKS clusters
- Builds and pushes all Katib images to an ECR registry
- Runs multiple Katib experiments in parallel
- Cleans up resources afterward

Sources: [test/e2e/v1beta1/hack/aws/argo_workflow.py]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/release/changelog.py](docs/release/changelog.py)
- [manifests/v1beta1/installs/katib-openshift/kustomization.yaml](manifests/v1beta1/installs/katib-openshift/kustomization.yaml)
- [scripts/v1beta1/release.sh](scripts/v1beta1/release.sh)

</details>



This document details the standard process for creating and publishing new releases of Kubeflow Katib. It covers the versioning scheme, release preparation, execution of the release script, changelog generation, and post-release activities.

## Versioning Scheme

Katib follows the [Semantic Versioning](https://semver.org/) scheme with the format `vX.Y.Z`:

- **X**: Major version (breaking changes)
- **Y**: Minor version (new features, non-breaking)
- **Z**: Patch version (bug fixes)

Pre-releases use the format `vX.Y.Z-rc.N` where `N` is the release candidate number.

## Release Workflow

The Katib release process encompasses several critical steps from branch preparation to final publication.

```mermaid
flowchart TD
    Start["Start Release Process"] --> CheckBranch["Check/Create Release Branch"]
    CheckBranch --> UpdateImages["Update Image Tags"]
    UpdateImages --> UpdateSDK["Update SDK Version"]
    UpdateSDK --> GenerateChangelog["Generate Changelog"]
    GenerateChangelog --> CommitAndTag["Commit Changes and Create Tag"]
    CommitAndTag --> PublishImages["Publish Container Images"]
    PublishImages --> PublishSDK["Publish Python SDK"]
    PublishSDK --> PushRelease["Push Branch and Tag to GitHub"]
    PushRelease --> CreateRelease["Create GitHub Release"]
    CreateRelease --> End["Release Complete"]
```

Sources: [scripts/v1beta1/release.sh:1-119](), [CHANGELOG.md:1-13]()

## Branch and Tag Structure

Katib organizes its releases using a specific branch and tag structure.

```mermaid
graph TD
    subgraph "Branch Structure"
        Master["master branch"] --> ReleaseBranch1["release-0.16"]
        Master --> ReleaseBranch2["release-0.17"]
        Master --> ReleaseBranch3["release-0.18"]
    end
    
    subgraph "Tags on Release Branches"
        ReleaseBranch1 --- Tag1["v0.16.0"]
        ReleaseBranch1 --- Tag2["v0.16.0-rc.0"]
        ReleaseBranch1 --- Tag3["v0.16.0-rc.1"]
        
        ReleaseBranch2 --- Tag4["v0.17.0"]
        ReleaseBranch2 --- Tag5["v0.17.0-rc.0"]
        ReleaseBranch2 --- Tag6["v0.17.0-rc.1"]
        
        ReleaseBranch3 --- Tag7["v0.18.0-rc.0"]
    end
```

Sources: [scripts/v1beta1/release.sh:35-40](), [CHANGELOG.md:3-5]()

## Detailed Release Process

### 1. Prepare for Release

Before starting the release process:

1. Determine the version to be released based on changes since the last release
2. Ensure all necessary PRs have been merged to the master branch
3. Cherry-pick commits to the release branch if creating a patch release
4. Make sure you have access to:
   - GitHub repository with push permissions
   - Container registry (ghcr.io) with push permissions
   - PyPI account with permissions to publish the Katib SDK package

### 2. Execute the Release Script

The main release process is automated through the release script:

```bash
./scripts/v1beta1/release.sh <BRANCH> <TAG>
```

Where:
- `<BRANCH>` is the release branch (format: `release-X.Y`)
- `<TAG>` is the release tag (format: `vX.Y.Z` or `vX.Y.Z-rc.N`)

Example:
```bash
./scripts/v1beta1/release.sh release-0.18 v0.18.0-rc.1
```

The script performs the following operations:

1. Clones the repository to a temporary directory
2. Checks if the tag already exists (prevents accidental reruns)
3. Creates or checks out the specified branch
4. Updates image tags in manifests to match the release tag
5. Updates the Python SDK version and publishes it to PyPI
6. Commits changes and creates a git tag
7. Builds and pushes container images with the release tag
8. Pushes the branch and tag to the GitHub repository

Sources: [scripts/v1beta1/release.sh:17-118]()

### 3. Generate and Update the Changelog

After executing the release script, update the CHANGELOG.md file using the changelog generator script:

```bash
python docs/release/changelog.py --token <GITHUB_TOKEN> --range <PREVIOUS_TAG>..<CURRENT_TAG>
```

Example:
```bash
python docs/release/changelog.py --token abcdef123456 --range v0.17.0..v0.18.0-rc.0
```

After running this script:
1. Edit the generated changelog to categorize PRs into logical sections:
   - Breaking Changes
   - New Features
   - Bug Fixes
   - Documentation
   - Misc
2. Create a PR with the updated changelog
3. Merge the PR to the release branch

Sources: [docs/release/changelog.py:1-72](), [CHANGELOG.md:3-111]()

### 4. Create a GitHub Release

Once the release script has been executed and the changelog has been updated:

1. Go to the [Katib GitHub Releases page](https://github.com/kubeflow/katib/releases)
2. Click "Draft a new release"
3. Select the tag that was created
4. Title the release with the version number
5. Copy the relevant section from CHANGELOG.md into the description
6. If this is a pre-release (RC), mark it as such
7. Publish the release

## Post-Release Activities

After completing the release:

1. Update Kubeflow manifests to use the new Katib version
2. Update documentation to reflect new features or changes
3. Announce the release in the Kubeflow Slack channels
4. Plan the next release cycle

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Tag already exists | Check if you've already run the release process or choose a different version |
| SDK publish fails | Ensure you have PyPI credentials and the version doesn't already exist |
| Image push fails | Verify you have push access to the container registry |
| Cherry-picking fails | Resolve conflicts manually and continue the process |

## Reference

For more information on related topics, see:

- [Building and Testing](#8.1) for details on the development process
- [System Architecture](#2) for understanding the components being released

Sources: [scripts/v1beta1/release.sh:117-118]()