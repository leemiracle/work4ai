<!-- source: DeepWiki mcp.deepwiki.com · repo kubeflow/katib · page 2 System Architecture · fetched 2026-11-28 -->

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

