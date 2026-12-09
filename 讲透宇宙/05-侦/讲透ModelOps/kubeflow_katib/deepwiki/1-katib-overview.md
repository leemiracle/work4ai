<!-- source: DeepWiki mcp.deepwiki.com · repo kubeflow/katib · page 1 Katib Overview · fetched 2026-11-28 -->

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

