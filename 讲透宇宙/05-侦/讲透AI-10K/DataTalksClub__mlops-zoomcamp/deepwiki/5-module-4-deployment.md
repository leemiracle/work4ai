<!-- source: DeepWiki mcp.deepwiki.com · repo DataTalksClub/mlops-zoomcamp · page 5 Module 4: Deployment · fetched 2026-11-19 -->

# Module 4: Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [04-deployment/README.md](04-deployment/README.md)
- [04-deployment/batch/score_deploy.py](04-deployment/batch/score_deploy.py)
- [04-deployment/images/thumbnail-4-06.jpg](04-deployment/images/thumbnail-4-06.jpg)
- [04-deployment/load_model.ipynb](04-deployment/load_model.ipynb)
- [04-deployment/meta.json](04-deployment/meta.json)

</details>



This module covers the implementation of machine learning model deployment - the process of making trained models available for use in production environments. We explore three distinct deployment patterns: web services, streaming, and batch prediction. This module builds on the experiment tracking concepts from [Module 2: Experiment Tracking](#3) and workflow orchestration from [Module 3: Orchestration](#4).

Sources: [04-deployment/README.md:1-6]()

## Overview of Deployment Approaches

In MLOps, model deployment refers to the process of integrating a trained machine learning model into a production environment where it can generate predictions on new data. The choice of deployment approach depends on the specific requirements of your application, including latency requirements, throughput needs, and system architecture.

### Three Deployment Patterns

```mermaid
flowchart LR
    subgraph "Model Deployment Patterns"
        direction TB
        A["Trained Model"] --> B["Web Service"]
        A --> C["Streaming"]
        A --> D["Batch"]
        
        B --> B1["REST API (Flask)"]
        B --> B2["Container (Docker)"]
        B --> B3["Model Registry (MLflow)"]
        
        C --> C1["Event Stream (Kinesis)"]
        C --> C2["Serverless (Lambda)"]
        
        D --> D1["Scheduled Jobs"]
        D --> D2["Scoring Script"]
        D --> D3["Orchestration (Mage)"]
    end
```

1. **Web Service**: Real-time, on-demand predictions via API endpoints
2. **Streaming**: Continuous processing of data streams and generating predictions
3. **Batch**: Scheduled, bulk processing of data for predictions

Sources: [04-deployment/README.md:3-7]()

## Web Service Deployment

Web service deployment involves exposing your model through an API endpoint, allowing clients to request predictions in real-time. This approach is suitable for applications requiring immediate responses, such as user-facing applications or interactive dashboards.

### Flask and Docker Implementation

```mermaid
flowchart TD
    A["Client"] -->|"HTTP Request"| B["Flask Web Service"]
    B -->|"Prediction Request"| C["ML Model"]
    C -->|"Prediction"| B
    B -->|"HTTP Response"| A
    
    subgraph "Docker Container"
        B
        C
        D["Preprocessing Logic"]
        E["Model Loading"]
    end
    
    D <--> B
    E --> C
```

The web service implementation uses:

1. **Flask**: A lightweight web framework for Python that handles HTTP requests
2. **Docker**: Containerization to package the model and dependencies for consistent deployment

The Flask application provides endpoints for receiving prediction requests, preprocessing the input data, passing it to the model, and returning the predictions.

Sources: [04-deployment/README.md:11-18]()

### Integration with Model Registry (MLflow)

```mermaid
flowchart LR
    A["MLflow Model Registry"] -->|"load_model()"| B["Web Service"]
    B -->|"API Request"| C["Client Application"]
    C -->|"Response"| B
    
    subgraph "Model Loading Process"
        D["Set Tracking URI"] -->|"mlflow.set_tracking_uri()"| E["Get Run ID"]
        E -->|"runs:/run_id/model"| F["Load Model"]
        F -->|"mlflow.pyfunc.load_model()"| G["Loaded Model"]
    end
    
    A --- D
    G --- B
```

The web service can retrieve models directly from the MLflow model registry:

1. Set the MLflow tracking URI
2. Specify the run ID for the desired model version
3. Load the model using `mlflow.pyfunc.load_model()`
4. Use the loaded model for predictions

Key code patterns for loading models from MLflow:

```python
# Set tracking URI and load model from MLflow
import mlflow

# Connect to MLflow server
TRACKING_URL = "http://127.0.0.1:5000"
mlflow.set_tracking_uri(TRACKING_URL)

# Load model by run ID
run_id = 'some_run_id'
logged_model = f'runs:/{run_id}/model'
loaded_model = mlflow.pyfunc.load_model(logged_model)

# Alternative: load from S3
loaded_model = mlflow.pyfunc.load_model('s3://mlflow-models-alexey/1/run_id/artifacts/model/')
```

Sources: [04-deployment/README.md:21-28](), [04-deployment/load_model.ipynb:9-26](), [04-deployment/load_model.ipynb:45-46]()

## Streaming Deployment

Streaming deployment is used when you need to process and generate predictions on continuous data streams. This approach is suitable for applications requiring near real-time processing of high-volume data, such as IoT sensor data or clickstream analysis.

### AWS Kinesis and Lambda Implementation

```mermaid
flowchart LR
    A["Data Source"] -->|"Events"| B["AWS Kinesis"]
    B -->|"Triggers"| C["AWS Lambda"]
    C -->|"Processed Events"| D["Prediction Storage"]
    
    subgraph "Lambda Function"
        E["Model Loading"] --> F["Preprocessing"]
        F --> G["Prediction"]
    end
    
    B -.-> E
    G -.-> D
```

The streaming deployment implementation uses:

1. **AWS Kinesis**: A platform for streaming data processing
2. **AWS Lambda**: Serverless compute service for event-driven processing

This approach allows for real-time processing of data streams without managing server infrastructure. The Lambda function loads the model, preprocesses the incoming data, makes predictions, and stores the results.

Sources: [04-deployment/README.md:31-39]()

## Batch Deployment

Batch deployment involves processing large volumes of data at scheduled intervals rather than in real-time. This approach is suitable for applications where predictions do not need to be generated immediately, such as daily reports or weekly analytics.

### Scoring Script Implementation

```mermaid
flowchart TD
    A["Input Data"] --> B["Scoring Script"]
    B --> C["Processed Data"]
    C --> D["Model"]
    D --> E["Predictions"]
    E --> F["Output Storage"]
    
    subgraph "Orchestration"
        G["Prefect/Mage Workflow"] -->|"Schedules"| H["ride_duration_prediction Flow"]
        H -->|"Executes"| B
    end
```

The batch deployment implementation involves:

1. Creating a scoring script that loads data, preprocesses it, and generates predictions
2. Scheduling the script to run at specified intervals using orchestration tools like Prefect or Mage

Key components of a batch scoring deployment:

```python
# Prefect deployment configuration example
from prefect.deployments import Deployment
from prefect.orion.schemas.schedules import CronSchedule
from score import ride_duration_prediction

deployment = Deployment.build_from_flow(
    flow=ride_duration_prediction,
    name="ride_duration_prediction",
    parameters={
        "taxi_type": "green",
        "run_id": "e1efc53e9bd149078b0c12aeaa6365df",
    },
    schedule=CronSchedule(cron="0 3 2 * *"),  # Runs at 3:00 AM on the 2nd day of each month
    work_queue_name="ml",
)

deployment.apply()
```

For batch scoring with Mage, the process involves:
1. Connecting to MLflow
2. Creating a transformation block
3. Getting the model from the registry and applying it to the data

Sources: [04-deployment/README.md:42-59](), [04-deployment/batch/score_deploy.py:1-16]()

## End-to-End Deployment Workflow

The following diagram illustrates the complete model deployment workflow, showing how the different deployment approaches fit into the overall MLOps lifecycle:

```mermaid
flowchart TD
    A["ML Experiment"] -->|"Register"| B["Model Registry"]
    B -->|"Load Model"| C["Deployment"]
    
    subgraph "Deployment Options"
        C --> D["Web Service"]
        C --> E["Streaming"]
        C --> F["Batch"]
    end
    
    D -->|"Flask + Docker"| G["Real-time API"]
    E -->|"Kinesis + Lambda"| H["Event Processing"]
    F -->|"Scoring Script + Scheduler"| I["Scheduled Jobs"]
    
    G --> J["Monitoring"]
    H --> J
    I --> J
    
    J -->|"Feedback"| A
```

This workflow demonstrates:

1. Models are trained and tracked in experiments
2. Successful models are registered in the model registry
3. Models are deployed using one of the three deployment patterns
4. All deployed models are monitored for performance
5. Monitoring feedback is used to improve future models

Sources: [04-deployment/README.md:1-59]()

## Model Prediction Flow

The following diagram illustrates the flow of data from input to prediction across all deployment patterns:

```mermaid
sequenceDiagram
    participant Client
    participant Preprocessing
    participant ModelLoader
    participant Model
    participant Response
    
    Client->>Preprocessing: Input Data (e.g., taxi ride features)
    Note over Preprocessing: Transform raw data to features
    Preprocessing->>ModelLoader: Prepared Features
    Note over ModelLoader: Load model from MLflow
    ModelLoader->>Model: Features (e.g., PU_DO, trip_distance)
    Model->>Response: Prediction (e.g., trip duration)
    Response->>Client: Formatted Response
```

Across all deployment patterns, the prediction process follows a similar flow:

1. **Input Data**: Raw data is received (e.g., taxi ride details)
2. **Preprocessing**: Data is transformed into features expected by the model
3. **Model Loading**: The appropriate model is loaded from the registry
4. **Prediction**: The model generates a prediction based on the input features
5. **Response**: The prediction is formatted and returned to the client

Example of processing a prediction request:

```python
# Process input data
request = {
    'lpep_pickup_datetime': '2021-01-01 00:15:56',
    'PULocationID': 43,
    'DOLocationID': 151,
    'passenger_count': 1.0,
    'trip_distance': 1.01
}

# Extract features
features = {}
features['PU_DO'] = '%s_%s' % (request['PULocationID'], request['DOLocationID'])
features['trip_distance'] = request['trip_distance']

# Make prediction
prediction = loaded_model.predict(features)  # Result: array([14.8285286])
```

Sources: [04-deployment/load_model.ipynb:64-104]()

## Summary

This module covers three key approaches to model deployment:

| Deployment Pattern | Use Case | Technologies | Advantages | Considerations |
|-------------------|----------|--------------|------------|----------------|
| Web Service | Real-time, on-demand predictions | Flask, Docker, MLflow | Low latency, simple integration with applications | Requires infrastructure for scaling and availability |
| Streaming | Continuous processing of data streams | AWS Kinesis, Lambda | Near real-time processing of high-volume data | More complex setup, AWS costs |
| Batch | Scheduled, bulk processing | Python scripts, Prefect/Mage | Efficient processing of large datasets | Not suitable for real-time requirements |

Each deployment pattern has its own strengths and is suitable for different use cases. The choice of deployment approach should be guided by your specific requirements, including latency needs, data volume, and available infrastructure.

Sources: [04-deployment/README.md:1-59]()

---

