<!-- source: DeepWiki mcp.deepwiki.com · repo kubeflow/katib · page 3 API Reference · fetched 2026-11-28 -->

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

