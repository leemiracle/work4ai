<!-- source: DeepWiki mcp.deepwiki.com · repo GokuMohandas/Made-With-ML · page 5 Architecture and Design · fetched 2026-11-19 -->

# Architecture and Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [madewithml/config.py](madewithml/config.py)

</details>



This document provides a comprehensive overview of the Made With ML system architecture and design. It explains the high-level system components, their interactions, and how they support the complete machine learning lifecycle from development to production. For specific details about installation and setup, see [Installation and Setup](#1.1), and for the project structure, see [Project Structure](#1.2).

## System Architecture Overview

The Made With ML system follows a modular architecture designed to support the complete machine learning lifecycle. The system is built with scalability, reproducibility, and production-readiness in mind.

### High-Level System Components

```mermaid
graph TD
    subgraph "Development Environment"
        A["Jupyter Notebooks"] --> D["Experimentation"]
        B["CLI Commands"] --> E["Training Pipeline"]
        B --> F["Evaluation Pipeline"]
        B --> G["Prediction Pipeline"]
        B --> H["Model Serving"]
    end
    
    subgraph "MLOps Infrastructure"
        I["MLflow Tracking"] --> K["Model Registry"]
        J["Ray Distributed Computing"]
        L["S3 Storage"]
        M["Anyscale Deployment"]
    end
    
    D --> I
    E --> I
    E --> J
    F --> I
    G --> I
    H --> M
    
    I --> L
    J --> L
    M --> L
    
    subgraph "Production"
        N["Model API Service"]
        O["CI/CD - GitHub Actions"]
    end
    
    H --> N
    O --> E
    O --> F
    O --> N
```

This diagram illustrates the major components of the Made With ML system and their interactions. Users interact with the system through Jupyter notebooks for experimentation or CLI commands for various ML tasks. The components interface with MLOps infrastructure for experiment tracking, distributed computing, storage, and deployment.

Sources: [README.md:31-54]()

## Component Architecture

The Made With ML system is structured in layers, each with specific responsibilities and components.

### Layered Architecture

```mermaid
graph TD
    subgraph "Data Layer"
        A1["Dataset CSV Files"]
        A2["data.py - Data Processing"]
    end
    
    subgraph "Model Layer"
        B1["models.py - FinetunedLLM"]
        B2["train.py - Training Loop"]
        B3["tune.py - Hyperparameter Tuning"]
        B4["evaluate.py - Metrics"]
    end
    
    subgraph "Infrastructure Layer"
        C1["Ray Cluster"]
        C2["MLflow Registry"]
        C3["MODEL_REGISTRY (config.py)"]
        C4["AWS S3 / EFS Storage"]
    end
    
    subgraph "API Layer"
        D1["serve.py - FastAPI Service"]
        D2["predict.py - Predictions"]
        D3["CLI Interface"]
    end
    
    subgraph "CI/CD Layer"
        E1["GitHub Actions"]
        E2["workloads.yaml Pipeline"]
        E3["serve_model.yaml Pipeline"]
    end
    
    A1 --> A2
    A2 --> B2
    
    B2 --> B1
    B3 --> B2
    B1 --> B4
    B1 --> D2
    
    B2 --> C2
    B4 --> C2
    C2 --- C3
    
    C2 --> D2
    D2 --> D1
    D2 --> D3
    
    C1 --> B2
    C1 --> B3
    
    E1 --> E2
    E1 --> E3
    E2 --> B2
    E2 --> B4
    E3 --> D1
    
    C2 --> C4
    E2 --> C4
```

This diagram shows the layered architecture with dependencies between components. The data flows from the Data Layer through the Model Layer to the API Layer. The Infrastructure Layer provides foundational services, while the CI/CD Layer automates workflows.

Sources: [README.md:184-214](), [madewithml/config.py:10-24]()

## ML Workflow Pipeline

### Core ML Pipeline

```mermaid
flowchart LR
    subgraph "Core ML Pipeline"
        A["data.py"] --> B["train.py"]
        B --> C["evaluate.py"]
        C --> D["Model Registry"]
        D --> E["predict.py"]
        D --> F["serve.py"]
    end
    
    subgraph "Supporting Components"
        G["tune.py"] --> B
        H["models.py"] --> B
        H --> E
        I["config.py"] --> A
        I --> B
        I --> C
        I --> E
        I --> F
    end
    
    subgraph "Infrastructure"
        J["Ray"] --> B
        J --> G
        K["MLflow"] --> D
    end
```

This diagram illustrates the core ML workflow pipeline from data processing to model serving. The pipeline is supported by configuration (config.py), model definitions (models.py), and hyperparameter tuning (tune.py). Ray enables distributed computing for training and tuning, while MLflow handles experiment tracking and model registry functions.

Sources: [README.md:185-199]()

## Development to Production Workflow

The Made With ML system supports a seamless transition from development to production through an automated workflow.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant NB as "Jupyter Notebook"
    participant CLI as "CLI Commands"
    participant TR as "train.py"
    participant ML as "MLflow"
    participant GH as "GitHub Actions"
    participant AS as "Anyscale Service"
    participant API as "API Endpoint (serve.py)"
    
    Dev->>NB: Experiment with models
    NB->>Dev: Refine approach
    
    Dev->>CLI: Run training pipeline
    CLI->>TR: Execute distributed training
    TR->>ML: Log metrics & artifacts
    ML-->>Dev: Review experiment results
    
    Dev->>GH: Push code changes
    GH->>TR: Trigger workloads.yaml
    TR->>ML: Log production metrics
    GH-->>Dev: Results as PR comment
    
    Dev->>GH: Merge PR to main
    GH->>AS: Deploy with serve_model.yaml
    AS->>API: Expose prediction endpoint
```

This sequence diagram shows the workflow from development to production. Developers start with experimentation in notebooks, then use CLI commands for training. Code changes trigger GitHub Actions workflows that run automated training and post results. When merged to main, the model is deployed as a service.

Sources: [README.md:482-527]()

## Core Components and Their Relationships

The Made With ML system consists of several Python modules, each with specific responsibilities.

### Core Python Modules

| Module | Purpose | Key Functions/Classes |
|--------|---------|------------------------|
| config.py | Central configuration | MODEL_REGISTRY, logging configuration |
| data.py | Data loading and processing | Data preprocessing functions |
| models.py | Model definition | FinetunedLLM model |
| train.py | Model training | Training loop implementation |
| tune.py | Hyperparameter optimization | Tuning functionality |
| evaluate.py | Model evaluation | Metrics calculation |
| predict.py | Making predictions | Prediction functionality |
| serve.py | Model serving | FastAPI service |

Sources: [README.md:187-199](), [madewithml/config.py:10-24]()

### Module Dependencies

```mermaid
graph TD
    A["config.py"] --> B["data.py"]
    A --> C["train.py"]
    A --> D["tune.py"]
    A --> E["evaluate.py"]
    A --> F["predict.py"]
    A --> G["serve.py"]
    
    B --> C
    B --> D
    B --> E
    B --> F
    
    H["models.py"] --> C
    H --> F
    H --> G
    
    C --> D
    C --> E
    F --> G
    F --> E
```

This diagram shows the dependencies between the core Python modules. Config.py serves as a central configuration hub that all other modules depend on. Data.py provides data processing capabilities used by multiple modules, while models.py defines the model architecture used in training, prediction, and serving.

Sources: [README.md:187-199]()

## MLOps Infrastructure

The Made With ML system leverages several infrastructure components to enable scalable and reproducible machine learning.

### MLflow Integration

MLflow is used for experiment tracking and model registry. The system configures MLflow to store artifacts and metadata in a specific location:

```python
# From config.py
MODEL_REGISTRY = Path(f"{EFS_DIR}/mlflow")
Path(MODEL_REGISTRY).mkdir(parents=True, exist_ok=True)
MLFLOW_TRACKING_URI = "file://" + str(MODEL_REGISTRY.absolute())
mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
```

This allows for tracking of hyperparameters, metrics, and artifacts across experiments, which is crucial for reproducibility and model comparisons.

Sources: [madewithml/config.py:20-24]()

### Ray for Distributed Computing

Ray is used for distributed computing, enabling efficient execution of training and tuning workloads across multiple workers. Ray is configured through command-line arguments:

```bash
python madewithml/train.py \
    --experiment-name "$EXPERIMENT_NAME" \
    --dataset-loc "$DATASET_LOC" \
    --train-loop-config "$TRAIN_LOOP_CONFIG" \
    --num-workers 1 \
    --cpu-per-worker 3 \
    --gpu-per-worker 1 \
    --num-epochs 10 \
    --batch-size 256
```

The `--num-workers`, `--cpu-per-worker`, and `--gpu-per-worker` arguments specify the distributed computing resources to be used.

Sources: [README.md:203-218]()

### Storage

The system supports both local file storage and cloud storage (S3). Configuration in config.py determines where artifacts are stored:

```python
# From config.py
EFS_DIR = Path(f"/efs/shared_storage/madewithml/{os.environ.get('GITHUB_USERNAME', '')}")
try:
    Path(EFS_DIR).mkdir(parents=True, exist_ok=True)
except OSError:
    EFS_DIR = Path(ROOT_DIR, "efs")
    Path(EFS_DIR).mkdir(parents=True, exist_ok=True)
```

For production deployments, S3 is used as specified in the deployment configurations:

```yaml
# From deploy/jobs/workloads.yaml
runtime_env:
  working_dir: .
  upload_path: s3://madewithml/$GITHUB_USERNAME/jobs
```

Sources: [madewithml/config.py:13-18](), [README.md:434-437]()

## Deployment Architecture

The deployment architecture enables seamless transition from development to production.

### Cluster Environment and Compute Configuration

The system uses configuration files to define the environment and compute resources:

- `cluster_env.yaml`: Defines the OS, dependencies, and runtime environment
- `cluster_compute.yaml`: Specifies the compute resources (CPU, GPU, memory)

These configurations are used by Anyscale to provision the appropriate resources for ML workloads.

Sources: [README.md:413-428]()

### Model Serving

Models are served as REST APIs using FastAPI and Ray Serve:

```mermaid
graph TD
    A["serve.py"] --> B["Ray Serve"]
    B --> C["FastAPI Application"]
    D["Client Requests"] --> C
    E["MLflow Model Registry"] --> A
    F["predict.py"] --> A
```

The serve.py module loads the model from the MLflow registry and exposes it through a FastAPI application running on Ray Serve.

Sources: [README.md:313-370]()

### CI/CD Pipeline

The CI/CD pipeline automates the training, evaluation, and deployment process:

```mermaid
graph TD
    subgraph "GitHub Repository"
        A["Developer Code Change"]
        B["Pull Request"]
        C["Main Branch"]
    end
    
    subgraph "GitHub Actions"
        D["workloads.yaml Workflow"]
        E["serve_model.yaml Workflow"]
    end
    
    subgraph "Anyscale"
        F["Training Job"]
        G["Evaluation Job"]
        H["Model Service"]
    end
    
    A --> B
    B --> D
    D --> F
    D --> G
    F --> B
    G --> B
    
    B --> C
    C --> E
    E --> H
```

This diagram shows how code changes flow through the CI/CD pipeline. Pull requests trigger the workloads workflow, which runs training and evaluation jobs. When merged to main, the serve workflow deploys the model as a service.

Sources: [README.md:482-527]()

## Conclusion

The Made With ML architecture demonstrates a comprehensive approach to MLOps, combining best practices in software engineering with machine learning workflows. The modular design, clear separation of concerns, and automated pipelines enable efficient development, deployment, and iteration of machine learning models.

Key architectural features include:

1. Modular component design with clear responsibilities
2. Layered architecture separating data, model, infrastructure, API, and CI/CD concerns
3. Infrastructure integration with MLflow, Ray, and cloud storage
4. Automated workflow from development to production
5. Scalable distributed computing capabilities

This architecture serves as a foundation for building reliable, scalable, and maintainable machine learning systems.

---

