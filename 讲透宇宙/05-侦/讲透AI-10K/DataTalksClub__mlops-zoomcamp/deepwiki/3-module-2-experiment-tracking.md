<!-- source: DeepWiki mcp.deepwiki.com · repo DataTalksClub/mlops-zoomcamp · page 3 Module 2: Experiment Tracking · fetched 2026-11-19 -->

# Module 2: Experiment Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-experiment-tracking/duration-prediction.ipynb](02-experiment-tracking/duration-prediction.ipynb)
- [02-experiment-tracking/images/thumbnail-2-06.jpg](02-experiment-tracking/images/thumbnail-2-06.jpg)
- [02-experiment-tracking/images/thumbnail-2-07.jpg](02-experiment-tracking/images/thumbnail-2-07.jpg)
- [02-experiment-tracking/meta.json](02-experiment-tracking/meta.json)
- [02-experiment-tracking/mlflow_on_aws.md](02-experiment-tracking/mlflow_on_aws.md)
- [02-experiment-tracking/model-registry.ipynb](02-experiment-tracking/model-registry.ipynb)
- [02-experiment-tracking/requirements.txt](02-experiment-tracking/requirements.txt)
- [02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb](02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb)
- [02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb](02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb)
- [02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb](02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb)

</details>



This module covers experiment tracking in machine learning workflows, focusing on MLflow as the primary tool. Experiment tracking is crucial for maintaining organized records of ML experiments, allowing for reproducibility, collaboration, and model management.

## What is Experiment Tracking?

Experiment tracking is the process of recording all relevant information from machine learning experiments, including:

- Parameters used for training
- Metrics measuring model performance
- Model artifacts (the trained models)
- Dataset versions
- Code versions or environment details

In ML development, we typically experiment with different features, algorithms, and hyperparameters. Without proper tracking, it becomes nearly impossible to reproduce results or compare experiments effectively.

```mermaid
flowchart TD
    A["ML Experiment"] --> B["Parameters"]
    A --> C["Metrics"]
    A --> D["Model Artifacts"]
    A --> E["Dataset Versions"]
    A --> F["Code/Environment"]
    
    B --> G["Experiment Tracking System"]
    C --> G
    D --> G
    E --> G
    F --> G
    
    G --> H["Reproducibility"]
    G --> I["Collaboration"]
    G --> J["Model Comparison"]
    G --> K["Model Management"]
```

Sources: [02-experiment-tracking/meta.json](), [02-experiment-tracking/duration-prediction.ipynb]()

## MLflow Overview

MLflow is an open-source platform for managing the machine learning lifecycle, including experimentation, reproducibility, deployment, and a central model registry. In this module, we focus primarily on MLflow's tracking and model registry components.

### Key Components of MLflow

MLflow consists of four primary components:

1. **MLflow Tracking**: Records and queries experiments (parameters, metrics, artifacts, etc.)
2. **MLflow Projects**: Packages ML code in a reproducible format
3. **MLflow Models**: Manages and deploys models from various ML libraries
4. **MLflow Model Registry**: Centralized model store, manages model lifecycle stages

```mermaid
flowchart LR
    A["ML Code"] --> B["MLflow Tracking"]
    B --> C["Backend Store\n(SQLite/PostgreSQL)"]
    B --> D["Artifact Store\n(Local/S3)"]
    B --> E["MLflow UI"]
    
    F["Model Development"] --> B
    B --> G["Model Registry"]
    G --> H["Model Staging"]
    G --> I["Model Production"]
    G --> J["Model Archive"]
    
    classDef focus stroke-width:3px
    class B,G focus
```

Sources: [02-experiment-tracking/duration-prediction.ipynb](), [02-experiment-tracking/model-registry.ipynb]()

## MLflow Implementation

To use MLflow for experiment tracking, you need to set up the tracking URI, create or set experiments, and use a context manager to log parameters, metrics, and artifacts.

### Basic Setup

```python
import mlflow

# Set the tracking URI (could be local file/database or remote server)
mlflow.set_tracking_uri("sqlite:///mlflow.db")

# Create or set an experiment
mlflow.set_experiment("nyc-taxi-experiment")

# Start a run and log information
with mlflow.start_run():
    # Log parameters
    mlflow.log_param("alpha", 0.1)
    
    # Train model
    model = Model(alpha=0.1)
    model.fit(X_train, y_train)
    
    # Log metrics
    mlflow.log_metric("rmse", calculate_rmse(model, X_val, y_val))
    
    # Log artifacts
    mlflow.log_artifact("models/model.bin", artifact_path="models_pickle")
```

Sources: [02-experiment-tracking/duration-prediction.ipynb:84-259]()

### Tracking Components

MLflow's tracking functionality uses:

1. **Backend Store**: Database for storing parameters, metrics, tags, and artifacts metadata
2. **Artifact Store**: Storage location for artifacts (models, plots, etc.)
3. **Tracking Server**: Optional server for remote access to tracking data

Sources: [02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb](), [02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb](), [02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb]()

## NYC Taxi Duration Prediction Example

The main example in this module uses the NYC Green Taxi dataset to predict trip duration. The workflow demonstrates experiment tracking with MLflow.

```mermaid
flowchart TD
    A["Load NYC Taxi Data"] --> B["Preprocess Data\n(Handle dates, filter durations)"]
    B --> C["Feature Engineering\n(PU_DO categorical feature)"]
    C --> D["Train Models\n(Linear, Lasso, Ridge, XGBoost)"]
    D --> E["Hyperparameter Optimization\n(hyperopt)"]
    D & E --> F["Log with MLflow\n(parameters, metrics, models)"]
    F --> G["Compare Models"]
    G --> H["Register Best Model"]
    
    subgraph "MLflow Tracking"
    F
    G
    H
    end
```

The example implements these steps:

1. **Data Loading**: Load green taxi trip data (January for training, February for validation)
2. **Preprocessing**: Convert datetimes, calculate duration, filter trips between 1-60 minutes
3. **Feature Engineering**: Create categorical features from pickup/dropoff locations
4. **Model Training**: Train multiple models (Linear Regression, Lasso, Ridge, XGBoost)
5. **Experiment Tracking**: Log all experiments with MLflow
6. **Hyperparameter Optimization**: Use hyperopt to find optimal parameters for XGBoost
7. **Model Comparison**: Compare models based on RMSE

Sources: [02-experiment-tracking/duration-prediction.ipynb:99-324]()

## MLflow Deployment Scenarios

The module covers three different MLflow deployment scenarios, each suited for different team configurations.

### Scenario Comparison

| Scenario | Description | Tracking Server | Backend Store | Artifact Store | Use Case |
|----------|-------------|----------------|--------------|---------------|----------|
| 1 | Single Data Scientist | No | Local Filesystem | Local Filesystem | ML Competitions, Individual Projects |
| 2 | Cross-functional Team | Yes, Local | SQLite Database | Local Filesystem | Small Teams, Internal Projects |
| 3 | Multiple Data Scientists | Yes, Remote (EC2) | PostgreSQL | S3 Bucket | Larger Teams, Collaborative Projects |

Sources: [02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb](), [02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb](), [02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb]()

### Scenario 1: Single Data Scientist

In this simplest setup, a data scientist works locally without a tracking server:

- Tracking URI: Default local directory (`./mlruns`)
- Backend store: Local filesystem
- Artifact store: Local filesystem
- Access to experiments: Through local `mlflow ui` command

Key code example:
```python
# No explicit set_tracking_uri call needed
mlflow.set_experiment("my-experiment-1")

with mlflow.start_run():
    # Log parameters, metrics, and model
```

Sources: [02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb:22-75]()

### Scenario 2: Cross-functional Team

In this setup, a team uses a local tracking server with a SQLite database:

- Tracking URI: Local server (`http://127.0.0.1:5000`)
- Backend store: SQLite database
- Artifact store: Local filesystem
- Access to experiments: Through local tracking server URL

Launch tracking server:
```bash
mlflow server --backend-store-uri sqlite:///backend.db
```

Client code:
```python
mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("my-experiment-1")
```

Sources: [02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb:30-77]()

### Scenario 3: Multiple Data Scientists

This setup uses remote infrastructure for team collaboration:

- Tracking URI: Remote server on EC2 (`http://<EC2_PUBLIC_DNS>:5000`)
- Backend store: PostgreSQL database
- Artifact store: S3 bucket
- Access to experiments: Through remote tracking server URL

Launch the remote tracking server:
```bash
mlflow server -h 0.0.0.0 -p 5000 --backend-store-uri postgresql://DB_USER:DB_PASSWORD@DB_ENDPOINT:5432/DB_NAME --default-artifact-root s3://S3_BUCKET_NAME
```

Client code:
```python
os.environ["AWS_PROFILE"] = "" # AWS profile
TRACKING_SERVER_HOST = "" # EC2 public DNS
mlflow.set_tracking_uri(f"http://{TRACKING_SERVER_HOST}:5000")
```

Sources: [02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb:24-31](), [02-experiment-tracking/mlflow_on_aws.md:72-76]()

## AWS Setup for MLflow

For the third scenario, MLflow can be set up on AWS with these components:

1. **EC2 Instance**: Hosts the MLflow tracking server
2. **S3 Bucket**: Stores the artifacts (models, plots)
3. **PostgreSQL Database**: Serves as the backend store for experiments

```mermaid
flowchart TD
    A["Client ML Code"] --> B["MLflow Tracking\nServer on EC2"]
    B --> C["PostgreSQL RDS\n(Backend Store)"]
    B --> D["S3 Bucket\n(Artifact Store)"]
    B --> E["MLflow UI\nAccessed via HTTP"]
    
    F["Setup Steps"] --> G["1. Create EC2 Instance"]
    F --> H["2. Create S3 Bucket"]
    F --> I["3. Create PostgreSQL DB"]
    F --> J["4. Configure Security"]
    F --> K["5. Launch Server"]
```

The setup process involves:

1. Creating an AWS account
2. Launching an EC2 instance (e.g., t2.micro with Amazon Linux)
3. Setting up security groups for SSH (port 22) and HTTP (port 5000)
4. Creating an S3 bucket for artifacts
5. Setting up a PostgreSQL database in RDS
6. Configuring the database security group to allow connections from EC2
7. Connecting to EC2 and installing dependencies
8. Launching the MLflow server

Sources: [02-experiment-tracking/mlflow_on_aws.md:1-83]()

## Model Registry

The MLflow Model Registry provides a centralized repository for managing the full lifecycle of MLflow models.

```mermaid
flowchart TD
    A["Experiment Tracking"] --> B["Model Registry"]
    
    B --> C["None Stage\n(Initial Registration)"]
    C --> D["Staging Stage\n(Testing/Validation)"]
    D --> E["Production Stage\n(Deployment Ready)"]
    D & E --> F["Archived Stage\n(No Longer Active)"]
    
    G["Model Workflows"] --> H["Register Model\n(from experiment run)"]
    G --> I["Transition Stages"]
    G --> J["Add Descriptions/Tags"]
    G --> K["Compare Versions"]
    G --> L["Load Model for Inference"]
```

### Working with the Model Registry

1. **Register a model** from an experiment run:
```python
run_id = "b8904012c84343b5bf8ee72aa8f0f402"
model_uri = f"runs:/{run_id}/model"
mlflow.register_model(model_uri=model_uri, name="nyc-taxi-regressor")
```

2. **Transition model stages**:
```python
client = MlflowClient(tracking_uri=MLFLOW_TRACKING_URI)
client.transition_model_version_stage(
    name="nyc-taxi-regressor",
    version=4,
    stage="Staging",
    archive_existing_versions=False
)
```

3. **Compare model versions** on test data:
```python
def test_model(name, stage, X_test, y_test):
    model = mlflow.pyfunc.load_model(f"models:/{name}/{stage}")
    y_pred = model.predict(X_test)
    return {"rmse": mean_squared_error(y_test, y_pred, squared=False)}

# Compare Staging vs Production
test_model(name=model_name, stage="Production", X_test=X_test, y_test=y_test)
test_model(name=model_name, stage="Staging", X_test=X_test, y_test=y_test)
```

Sources: [02-experiment-tracking/model-registry.ipynb:181-223](), [02-experiment-tracking/model-registry.ipynb:232-242](), [02-experiment-tracking/model-registry.ipynb:332-336]()

## Module Requirements

The Python packages required for this module include:

- mlflow
- jupyter
- scikit-learn
- pandas
- seaborn
- hyperopt
- xgboost
- fastparquet
- boto3 (for AWS integration)

Sources: [02-experiment-tracking/requirements.txt:1-9]()

## Summary

In this module, you learned how to:

1. Set up MLflow for experiment tracking in different scenarios
2. Log parameters, metrics, and artifacts with MLflow
3. Implement a complete workflow for the NYC taxi duration prediction problem
4. Use hyperparameter optimization with MLflow
5. Work with the MLflow Model Registry to manage model lifecycle
6. Configure MLflow on AWS for team collaboration

The next module ([Module 3: Orchestration](#4)) will build on these concepts by showing how to orchestrate ML workflows using tools like Prefect or Mage.

---

