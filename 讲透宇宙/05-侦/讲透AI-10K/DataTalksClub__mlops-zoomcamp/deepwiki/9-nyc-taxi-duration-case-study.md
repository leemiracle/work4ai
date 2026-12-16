<!-- source: DeepWiki mcp.deepwiki.com · repo DataTalksClub/mlops-zoomcamp · page 9 NYC Taxi Duration Case Study · fetched 2026-11-19 -->

# NYC Taxi Duration Case Study

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-intro/README.md](01-intro/README.md)
- [01-intro/images/thumbnail-1-02-1.jpeg](01-intro/images/thumbnail-1-02-1.jpeg)
- [01-intro/images/thumbnail-1-02.jpg](01-intro/images/thumbnail-1-02.jpg)
- [01-intro/meta.json](01-intro/meta.json)
- [02-experiment-tracking/duration-prediction.ipynb](02-experiment-tracking/duration-prediction.ipynb)
- [02-experiment-tracking/mlflow_on_aws.md](02-experiment-tracking/mlflow_on_aws.md)
- [02-experiment-tracking/model-registry.ipynb](02-experiment-tracking/model-registry.ipynb)
- [02-experiment-tracking/requirements.txt](02-experiment-tracking/requirements.txt)
- [02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb](02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb)
- [02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb](02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb)
- [02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb](02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb)
- [cohorts/2023/01-intro/homework.md](cohorts/2023/01-intro/homework.md)
- [generate/generate_pages.ipynb](generate/generate_pages.ipynb)

</details>



This document provides a comprehensive overview of the NYC Taxi Duration prediction case study, which serves as the primary reference implementation throughout the MLOps Zoomcamp course. The case study demonstrates the complete machine learning lifecycle from data preparation to model monitoring, using a real-world dataset to predict taxi trip durations in New York City.

## Purpose and Scope

The NYC Taxi Duration case study illustrates how to apply MLOps principles and tools to a regression problem where we predict the duration of taxi trips in minutes. This example is used consistently across all modules of the course to demonstrate various MLOps concepts including:

- Data preparation and feature engineering
- Experiment tracking
- Model training and evaluation
- Model registration and versioning
- Model deployment (batch, online, streaming)
- Model monitoring and maintenance

For information about specific MLOps components like experiment tracking or model deployment, see the respective module documentation ([Module 2: Experiment Tracking](#3), [Module 4: Deployment](#5)).

## Dataset Overview

The case study uses the NYC Green Taxi Trip Records dataset, which is publicly available from the NYC Taxi & Limousine Commission (TLC). Each record represents a taxi trip and contains information such as:

- Pickup and dropoff timestamps
- Pickup and dropoff locations (as location IDs)
- Trip distance
- Fare information
- Passenger count
- Payment type

The data is typically downloaded and processed by month (e.g., January 2021 for training, February 2021 for validation).

Sources:
- [01-intro/README.md:94-98]()
- [01-intro/duration-prediction.ipynb:99-114]()

## Problem Formulation

The problem is formulated as a supervised regression task:

- **Target variable**: Trip duration in minutes
- **Features**: Primarily pickup location, dropoff location, and trip distance
- **Evaluation metric**: Root Mean Squared Error (RMSE)

```mermaid
graph LR
    A["NYC Taxi Dataset"] --> B["Feature Engineering"]
    B --> C["Model Training"]
    C --> D["Evaluation (RMSE)"]
    D --> E["Model Registration"]
    E --> F["Deployment"]
    
    subgraph "Data Processing"
        A
        B
    end
    
    subgraph "ML Development"
        C
        D
    end
    
    subgraph "MLOps"
        E
        F
    end
```

Sources:
- [01-intro/duration-prediction.ipynb:99-114]()
- [02-experiment-tracking/duration-prediction.ipynb:11-24]()

## Data Preparation and Feature Engineering Workflow

The data preparation process for the NYC Taxi dataset involves several steps:

1. **Loading the data**: Reading the CSV files for training and validation months
2. **Timestamp conversion**: Converting string timestamps to datetime objects
3. **Duration calculation**: Computing trip duration as the difference between dropoff and pickup times
4. **Filtering outliers**: Keeping only trips between 1 and 60 minutes
5. **Feature engineering**: Creating a combined feature from pickup and dropoff location IDs
6. **Feature transformation**: Using DictVectorizer to transform categorical features

```mermaid
flowchart TD
    A["Load Raw Taxi Data (.csv)"] --> B["Convert Timestamps"]
    B --> C["Calculate Duration<br>dropoff_time - pickup_time"]
    C --> D["Filter Outliers<br>1 ≤ duration ≤ 60 min"]
    D --> E["Create Combined Features<br>PU_DO = PULocationID + '_' + DOLocationID"]
    E --> F["Transform Features<br>Using DictVectorizer"]
    F --> G["Prepared Feature Matrix<br>X_train/X_val"]
    
    H["Define Target<br>y_train/y_val = duration"] --> I["Ready for Model Training"]
    G --> I
```

### Key Code Components for Data Preparation

The data preparation process is implemented primarily through a `read_dataframe` function:

```python
def read_dataframe(filename):
    df = pd.read_csv(filename)
    
    df.lpep_dropoff_datetime = pd.to_datetime(df.lpep_dropoff_datetime)
    df.lpep_pickup_datetime = pd.to_datetime(df.lpep_pickup_datetime)
    
    df['duration'] = df.lpep_dropoff_datetime - df.lpep_pickup_datetime
    df.duration = df.duration.apply(lambda td: td.total_seconds() / 60)
    
    df = df[(df.duration >= 1) & (df.duration <= 60)]
    
    categorical = ['PULocationID', 'DOLocationID']
    df[categorical] = df[categorical].astype(str)
    
    return df
```

Feature engineering is then applied to the loaded data:

```python
df_train['PU_DO'] = df_train['PULocationID'] + '_' + df_train['DOLocationID']
df_val['PU_DO'] = df_val['PULocationID'] + '_' + df_val['DOLocationID']

categorical = ['PU_DO']
numerical = ['trip_distance']

dv = DictVectorizer()

train_dicts = df_train[categorical + numerical].to_dict(orient='records')
X_train = dv.fit_transform(train_dicts)

val_dicts = df_val[categorical + numerical].to_dict(orient='records')
X_val = dv.transform(val_dicts)
```

Sources:
- [01-intro/duration-prediction.ipynb:99-114]()
- [01-intro/duration-prediction.ipynb:164-185]()
- [02-experiment-tracking/duration-prediction.ipynb:99-114]()

## Model Development and Training

Multiple regression models are explored in the case study:

1. **Linear Regression**: A simple baseline model
2. **Regularized linear models**: Lasso and Ridge regression for improved generalization
3. **XGBoost**: A gradient boosting model for higher predictive performance

Hyperparameter optimization is performed using Hyperopt, particularly for the XGBoost model.

### Model Training Process

```mermaid
graph TD
    A["Prepared Data<br>(X_train, y_train, X_val, y_val)"] --> B["Train Linear Regression Model"]
    A --> C["Train Lasso/Ridge Models<br>with alpha parameter"]
    A --> D["Train XGBoost Model"]
    
    C --> E["Log Model and Metrics to MLflow"]
    B --> E
    
    D --> F["Hyperparameter Tuning<br>with Hyperopt"]
    F --> G["Find Best Parameters"]
    G --> H["Train Final XGBoost Model"]
    H --> E
    
    E --> I["Select Best Model<br>Based on RMSE"]
    I --> J["Register Model in MLflow Registry"]
```

### XGBoost Hyperparameter Optimization

The case study demonstrates hyperparameter tuning using Hyperopt with an objective function integrated with MLflow tracking:

```python
def objective(params):
    with mlflow.start_run():
        mlflow.set_tag("model", "xgboost")
        mlflow.log_params(params)
        booster = xgb.train(
            params=params,
            dtrain=train,
            num_boost_round=1000,
            evals=[(valid, 'validation')],
            early_stopping_rounds=50
        )
        y_pred = booster.predict(valid)
        rmse = mean_squared_error(y_val, y_pred, squared=False)
        mlflow.log_metric("rmse", rmse)

    return {'loss': rmse, 'status': STATUS_OK}
```

The search space for the hyperparameters includes:

```python
search_space = {
    'max_depth': scope.int(hp.quniform('max_depth', 4, 100, 1)),
    'learning_rate': hp.loguniform('learning_rate', -3, 0),
    'reg_alpha': hp.loguniform('reg_alpha', -5, -1),
    'reg_lambda': hp.loguniform('reg_lambda', -6, -1),
    'min_child_weight': hp.loguniform('min_child_weight', -1, 3),
    'objective': 'reg:linear',
    'seed': 42
}
```

Sources:
- [02-experiment-tracking/duration-prediction.ipynb:217-224]()
- [02-experiment-tracking/duration-prediction.ipynb:309-324]()

## Experiment Tracking with MLflow

The case study extensively uses MLflow for experiment tracking. This helps in organizing, comparing, and reproducing experiments.

### MLflow Integration

```mermaid
flowchart LR
    A["Model Training Code"] --> B["MLflow Client<br>set_tracking_uri()"]
    
    B --> C["MLflow Backend Store<br>sqlite:///mlflow.db"]
    B --> D["MLflow Artifact Store<br>./mlruns/"]
    
    E["Training Run<br>with mlflow.start_run()"] --> F["Log Parameters<br>mlflow.log_params()"]
    E --> G["Log Metrics<br>mlflow.log_metric()"]
    E --> H["Log Models<br>mlflow.sklearn.log_model()"]
    E --> I["Log Artifacts<br>mlflow.log_artifact()"]
    
    J["MLflow UI<br>mlflow ui"] --> C
    J --> D
    
    K["Model Registry<br>client.register_model()"] --> C
```

### MLflow Tracking Scenarios

The case study demonstrates three MLflow tracking scenarios:

1. **Local tracking**: Simple local development with file system storage
2. **Local server**: Team-based development with a local tracking server
3. **Remote server**: Production-grade setup with a remote tracking server, database backend, and cloud storage for artifacts

These scenarios are illustrated in the MLOps Zoomcamp course materials through implementations with different configurations.

Sources:
- [02-experiment-tracking/duration-prediction.ipynb:85-89]()
- [02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb:16-76]()
- [02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb:28-76]()
- [02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb:25-76]()

## Model Registry and Versioning

The model registry component of MLflow is used to manage the lifecycle of models from development to production.

### Model Registry Workflow

```mermaid
flowchart TD
    A["Train Model"] --> B["Log Model to MLflow"]
    B --> C["Register Model<br>mlflow.register_model()"]
    
    C --> D["Model in Registry<br>Stage: None"]
    D --> E["Transition to Staging<br>client.transition_model_version_stage()"]
    E --> F["Test Performance<br>on Test Dataset"]
    
    F --> G{"Performance Better<br>than Production?"}
    G -- Yes --> H["Transition to Production<br>archive_existing_versions=True"]
    G -- No --> I["Keep in Staging<br>for Further Improvements"]
    
    H --> J["Production Model Version<br>Available for Deployment"]
```

### Model Registry Code

The case study shows how to:

1. Register a model in the registry:
```python
run_id = "b8904012c84343b5bf8ee72aa8f0f402"
model_uri = f"runs:/{run_id}/model"
mlflow.register_model(model_uri=model_uri, name="nyc-taxi-regressor")
```

2. Transition model versions between stages:
```python
client.transition_model_version_stage(
    name=model_name,
    version=model_version,
    stage="Staging",
    archive_existing_versions=False
)
```

3. Use registered models for prediction:
```python
def test_model(name, stage, X_test, y_test):
    model = mlflow.pyfunc.load_model(f"models:/{name}/{stage}")
    y_pred = model.predict(X_test)
    return {"rmse": mean_squared_error(y_test, y_pred, squared=False)}
```

Sources:
- [02-experiment-tracking/model-registry.ipynb:180-184]()
- [02-experiment-tracking/model-registry.ipynb:233-240]()
- [02-experiment-tracking/model-registry.ipynb:332-336]()

## End-to-End MLOps Pipeline

The complete MLOps pipeline for the NYC Taxi Duration Case Study integrates all the components discussed above.

```mermaid
flowchart TB
    A["NYC Taxi Data"] --> B["Data Preparation<br>read_dataframe()"]
    B --> C["Feature Engineering<br>DictVectorizer"]
    C --> D["Split Data<br>Train/Validation/Test"]
    
    D --> E["Model Training<br>LinearRegression, Lasso, XGBoost"]
    E --> F["Hyperparameter Tuning<br>Hyperopt"]
    F --> G["Experiment Tracking<br>MLflow"]
    
    G --> H["Model Registry<br>Versioning and Staging"]
    H --> I["Model Selection<br>Based on Performance"]
    
    I --> J["Deployment Options"]
    J --> K["Web Service<br>Flask API"]
    J --> L["Batch Prediction<br>Scheduled Jobs"]
    J --> M["Streaming<br>Real-time Inference"]
    
    K --> N["Model Monitoring"]
    L --> N
    M --> N
    
    N --> O["Data Drift Detection<br>with Evidently"]
    N --> P["Model Performance<br>Metrics Calculation"]
    O --> Q["Monitoring Dashboard<br>Grafana"]
    P --> Q
    
    Q --> R["Continuous Improvement<br>Retrain Models"]
    R --> A
    
    subgraph "Data Processing"
        A
        B
        C
        D
    end
    
    subgraph "Model Development"
        E
        F
        G
    end
    
    subgraph "Model Operations"
        H
        I
        J
        K
        L
        M
    end
    
    subgraph "Monitoring & Maintenance"
        N
        O
        P
        Q
        R
    end
```

This diagram illustrates the complete lifecycle of the NYC Taxi Duration prediction model from data preparation to monitoring and continuous improvement.

Sources:
- [01-intro/duration-prediction.ipynb]()
- [02-experiment-tracking/duration-prediction.ipynb]()
- [02-experiment-tracking/model-registry.ipynb]()

## Conclusion

The NYC Taxi Duration Case Study serves as a comprehensive example of applying MLOps practices to a real-world machine learning problem. By following this case study, you'll learn how to:

1. Prepare and engineer features from raw taxi trip data
2. Train and evaluate regression models
3. Track experiments and compare model performance
4. Register and version models through their lifecycle
5. Deploy models in various production settings
6. Monitor model performance and data drift
7. Create an end-to-end MLOps pipeline for continuous model improvement

This reference implementation is used consistently throughout the MLOps Zoomcamp course to demonstrate the practical application of MLOps tools and practices.

Sources:
- [01-intro/README.md:94-106]()
- [01-intro/duration-prediction.ipynb]()
- [02-experiment-tracking/duration-prediction.ipynb]()
- [02-experiment-tracking/model-registry.ipynb]()

---

