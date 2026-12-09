<!-- source: DeepWiki mcp.deepwiki.com · repo kubeflow/katib · page 4 Python SDK · fetched 2026-11-28 -->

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

