<!-- source: DeepWiki mcp.deepwiki.com · repo DataTalksClub/mlops-zoomcamp · page 4 Module 3: Orchestration · fetched 2026-11-19 -->

# Module 3: Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-experiment-tracking/images/thumbnail-2-06.jpg](02-experiment-tracking/images/thumbnail-2-06.jpg)
- [02-experiment-tracking/images/thumbnail-2-07.jpg](02-experiment-tracking/images/thumbnail-2-07.jpg)
- [02-experiment-tracking/meta.json](02-experiment-tracking/meta.json)
- [cohorts/2022/03-orchestration/README.md](cohorts/2022/03-orchestration/README.md)
- [cohorts/2022/03-orchestration/images/thumbnail-3-01.jpg](cohorts/2022/03-orchestration/images/thumbnail-3-01.jpg)
- [cohorts/2022/03-orchestration/images/thumbnail-3-02.jpg](cohorts/2022/03-orchestration/images/thumbnail-3-02.jpg)

</details>



This module covers workflow orchestration in MLOps using Prefect 2.0, teaching you how to build robust, reproducible ML pipelines. It builds on experiment tracking concepts from [Module 2: Experiment Tracking](#3) and prepares you for model deployment scenarios covered in [Module 4: Deployment](#5).

## Negative Engineering and Workflow Orchestration

Workflow orchestration addresses "negative engineering" - the code written to handle failures, retries, and edge cases rather than the core ML logic itself.

Diagram: Negative Engineering in ML Workflows

```mermaid
graph TD
    A["ML Pipeline"] --> B["Data Processing"]
    A --> C["Feature Engineering"] 
    A --> D["Model Training"]
    A --> E["Model Evaluation"]
    
    F["Error Handling"] -.-> A
    G["Dependency Management"] -.-> A
    H["Resource Allocation"] -.-> A
    I["Scheduling"] -.-> A
    J["Retries"] -.-> A
    K["Observability"] -.-> A
```

Sources: cohorts/2022/03-orchestration/README.md

Workflow orchestration tools like Prefect provide built-in solutions for these challenges, allowing data scientists to focus on ML logic instead of infrastructure and error handling.

## Prefect 2.0 Overview

Prefect 2.0 is an open-source workflow orchestration tool designed specifically for data and ML workflows.

Diagram: Prefect 2.0 Architecture

```mermaid
graph TD
    A["Prefect Client"] --> B["Prefect Orion API"]
    C["Prefect Agent"] --> B
    
    D["Flow Definition"] --> A
    
    B --> E["Flow Runs"]
    B --> F["Task Runs"]
    
    G["Deployment"] --> B
    H["Work Queue"] --> C
    
    I["Prefect UI"] --> B
    J["CLI"] --> B
    
    K["Storage"] --> C
    L["Infrastructure"] --> C
```

Sources: cohorts/2022/03-orchestration/README.md

Key components:
1. **Flow**: A container for the workflow definition
2. **Task**: A function representing a unit of work
3. **Orion**: The backend orchestration engine
4. **Agent**: A process that executes flows
5. **Work Queue**: A queue of flow runs waiting for execution
6. **Deployment**: A server-side flow configuration

## Building ML Pipelines with Prefect

### First Prefect Flow

A Prefect flow consists of tasks (units of work) and a flow (the workflow container). Here's a basic example using the NYC Taxi dataset:

```python
from prefect import flow, task
import pandas as pd

@task
def read_data(filename):
    df = pd.read_parquet(filename)
    return df

@task
def prepare_features(df, categorical, train=True):
    # Feature preparation logic
    return X, y

@task
def train_model(X, y):
    # Model training logic
    return model

@flow
def main_flow(train_path):
    # Read data
    df = read_data(train_path)
    
    # Prepare features
    X_train, y_train = prepare_features(df)
    
    # Train the model
    model = train_model(X_train, y_train)
    
    return model
```

Sources: cohorts/2022/03-orchestration/README.md

### Prefect Features for ML Workflows

Prefect provides several built-in features particularly useful for ML workflows:

1. **Task Retries**: Automatically retry failed tasks

```python
@task(retries=3, retry_delay_seconds=60)
def unreliable_data_source():
    # This task will be retried up to 3 times if it fails
    pass
```

2. **Caching**: Avoid redundant computation

```python
@task(cache_key_fn=lambda context, df: f"prepare-{df.shape}")
def prepare_features(df):
    # Results will be cached based on the dataframe shape
    pass
```

3. **Task Dependencies**: Define explicit dependencies between tasks

```python
@flow
def ml_pipeline():
    data = load_data()
    features = prepare_features(data, wait_for=[data])
    model = train_model(features, wait_for=[features])
    return model
```

Diagram: NYC Taxi ML Pipeline with Prefect

```mermaid
graph TD
    A["@flow: main_flow"] --> B["@task: read_data"]
    A --> C["@task: prepare_features"]
    A --> D["@task: train_model"]
    A --> E["@task: evaluate_model"]
    
    B --> C
    C --> D
    D --> E
    
    F["NYC Taxi Data"] --> B
    D --> G["Trained Model"]
    E --> H["Evaluation Metrics"]
    
    I["Retries"] -.-> B
    J["Caching"] -.-> C
    K["Parameter Validation"] -.-> D
```

Sources: cohorts/2022/03-orchestration/README.md

## Remote Prefect Orion Deployment

To deploy workflows to a remote Prefect Orion server:

1. Host a Prefect Orion instance
2. Configure the local environment to connect to it
3. Create a deployment
4. Start an agent to execute flows

```bash
# Start Orion server
prefect orion start

# In another terminal, create a work queue
prefect work-queue create "ml-taxi-queue"

# Start an agent
prefect agent start "ml-taxi-queue"
```

Sources: cohorts/2022/03-orchestration/README.md

## Creating a Deployment

Deployments allow you to register flows with the Orion API for scheduled or triggered execution:

```python
from prefect.deployments import Deployment
from prefect.orion.schemas.schedules import IntervalSchedule
from datetime import timedelta
from flows.ml_pipeline import main_flow

deployment = Deployment.build_from_flow(
    flow=main_flow,
    name="nyc-taxi-training",
    schedule=IntervalSchedule(interval=timedelta(hours=24)),
    work_queue_name="ml-taxi-queue"
)

deployment.apply()
```

**Note:** There are changes from Prefect 2.0b8 (used in some examples) to Prefect 2.3.1:
- `DeploymentSpec` in 2.0b8 is now just `Deployment`
- `work_queue_name` is used instead of `tags`
- Work queues are created automatically if they don't exist

Sources: cohorts/2022/03-orchestration/README.md

Diagram: Prefect Deployment Process for NYC Taxi Model

```mermaid
graph TD
    A["Flow Definition: main_flow"] --> B["Create Deployment: nyc-taxi-training"]
    B --> C["Apply to Orion API"]
    C --> D["Create Work Queue: ml-taxi-queue"]
    D --> E["Start Agent"]
    E --> F["Execute Flow Runs"]
    
    G["Daily Schedule"] --> C
    H["S3/Local Storage"] --> B
    I["Compute Resources"] --> E
    
    J["NYC Taxi Training Data"] --> F
    F --> K["Trained Model"]
```

## Work Queues and Agents

Work queues and agents handle the execution of flows:

- **Work Queue**: A named queue that holds flow runs waiting for execution
- **Agent**: A process that polls a work queue and executes flows

```bash
# View work queues
prefect work-queue ls

# Start an agent for a specific work queue
prefect agent start "ml-taxi-queue"
```

Sources: cohorts/2022/03-orchestration/README.md

## Integration with MLflow

Prefect can be integrated with MLflow (from [Module 2](#3)) to combine workflow orchestration with experiment tracking.

Diagram: Prefect and MLflow Integration for NYC Taxi

```mermaid
graph TD
    A["Prefect Flow: main_flow"] --> B["MLflow Tracking"]
    
    C["@task: read_data"] --> A
    D["@task: prepare_features"] --> A
    E["@task: train_model"] --> A
    F["@task: evaluate_model"] --> A
    
    E --> B
    F --> B
    
    B --> G["Experiment Tracking"]
    B --> H["Parameter Logging"]
    B --> I["Metric Logging: RMSE, R²"]
    B --> J["Artifact Storage: Model Files"]
    
    K["MLflow Registry"] --> L["NYC Taxi Model Versioning"]
    B --> K
```

Example integration of MLflow with a Prefect flow for the NYC Taxi dataset:

```python
import mlflow
from prefect import flow, task
import pandas as pd

@task
def read_data(filename):
    df = pd.read_parquet(filename)
    return df

@task
def prepare_features(df, categorical, train=True):
    # Feature preparation logic
    return X, y

@task
def train_model(X, y, params):
    with mlflow.start_run():
        mlflow.log_params(params)
        
        # Train the model
        model = train_your_model(X, y, params)
        
        # Log metrics
        mlflow.log_metrics({
            "rmse": rmse,
            "r2": r2,
            "mae": mae
        })
        
        # Log model
        mlflow.sklearn.log_model(model, "model")
        
    return model

@flow
def main_flow(train_path, params):
    # Read data
    df = read_data(train_path)
    
    # Prepare features
    X_train, y_train = prepare_features(df)
    
    # Train the model
    model = train_model(X_train, y_train, params)
    
    return model
```

Sources: cohorts/2022/03-orchestration/README.md, 02-experiment-tracking/meta.json

## Conclusion

Workflow orchestration with Prefect provides a robust solution for managing ML pipelines, allowing data scientists to focus on ML logic rather than infrastructure and error handling. Combined with MLflow for experiment tracking, you now have a solid foundation for building production-ready ML systems.

Next, in [Module 4: Deployment](#5), you'll learn how to deploy these models in different serving environments.

**Note:** The file `orchestration.py` in the repository contains the complete reference implementation of the concepts covered in this module.

Sources: cohorts/2022/03-orchestration/README.md

---

