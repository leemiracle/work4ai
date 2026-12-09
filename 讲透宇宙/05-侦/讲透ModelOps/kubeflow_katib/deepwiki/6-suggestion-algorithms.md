<!-- source: DeepWiki mcp.deepwiki.com · repo kubeflow/katib · page 6 Suggestion Algorithms · fetched 2026-11-28 -->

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

