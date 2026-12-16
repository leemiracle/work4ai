<!-- source: DeepWiki mcp.deepwiki.com · repo GokuMohandas/Made-With-ML · page 2 Machine Learning Workflow · fetched 2026-11-19 -->

# Machine Learning Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/madewithml.ipynb](notebooks/madewithml.ipynb)

</details>



This document provides an overview of the complete machine learning workflow implemented in the Made With ML repository, from data processing to model deployment. It outlines the key stages, components, and how they interact to form a comprehensive ML pipeline. For detailed information about individual stages, see the specific sub-pages for [Data Processing](#2.1), [Training](#2.2), [Tuning](#2.3), [Evaluation](#2.4), and [Prediction](#2.5).

## Workflow Overview

The Machine Learning workflow in Made With ML follows a structured approach that enables reproducible, testable, and deployable machine learning solutions. The workflow consists of several connected stages that transform raw data into a deployed model.

### ML Workflow Stages

```mermaid
flowchart LR
    A["Data Processing\n(data.py)"] --> B["Model Training\n(train.py)"]
    B --> C["Hyperparameter Tuning\n(tune.py)"]
    C --> D["Model Evaluation\n(evaluate.py)"]
    D --> E["Model Prediction\n(predict.py)"]
    E --> F["Model Serving\n(serve.py)"]
    
    G["Configuration\n(config.py)"] --> A
    G --> B
    G --> C
    G --> D
    G --> E
    G --> F
    
    H["Models\n(models.py)"] --> B
    H --> E
    H --> F
    
    I["MLflow Tracking"] --- B
    I --- C
    I --- D
    I --- E
```

Sources: [README.md:186-199]()

## Core Components

The ML workflow is implemented through several Python modules, each responsible for a specific stage in the pipeline:

| Module | Purpose | Related CLI Commands |
|--------|---------|----------------------|
| `data.py` | Data loading, preprocessing, and dataset preparation | N/A (used by other modules) |
| `train.py` | Model training with configurable parameters | `python madewithml/train.py` |
| `tune.py` | Hyperparameter tuning to optimize model performance | `python madewithml/tune.py` |
| `evaluate.py` | Model evaluation on holdout data | `python madewithml/evaluate.py` |
| `predict.py` | Making predictions with trained models | `python madewithml/predict.py predict` |
| `serve.py` | Deploying models as REST APIs | `python madewithml/serve.py` |
| `models.py` | Model architecture definitions | N/A (used by other modules) |
| `config.py` | Configuration settings for the entire workflow | N/A (imported by other modules) |

Sources: [README.md:186-199](), [README.md:203-370]()

## Workflow Execution Process

The ML workflow in Made With ML can be executed through Jupyter notebooks for experimentation or via command-line scripts for production use. Below is a diagram showing how the workflow executes from beginning to end:

```mermaid
sequenceDiagram
    participant User
    participant DataProc as "Data Processing (data.py)"
    participant Training as "Training (train.py)"
    participant Tuning as "Tuning (tune.py)"
    participant Eval as "Evaluation (evaluate.py)"
    participant Predict as "Prediction (predict.py)"
    participant Serving as "Serving (serve.py)"
    participant MLflow as "MLflow Tracking"
    
    User->>DataProc: Load and preprocess data
    DataProc-->>User: Processed datasets
    
    User->>Training: Configure and start training
    Training->>MLflow: Log metrics and artifacts
    Training-->>User: Trained model and results
    
    User->>Tuning: Configure hyperparameter tuning
    Tuning->>Training: Run multiple training jobs
    Tuning->>MLflow: Log all runs
    Tuning-->>User: Best hyperparameters
    
    User->>Eval: Evaluate model on holdout data
    Eval->>MLflow: Log evaluation metrics
    Eval-->>User: Evaluation results
    
    User->>Predict: Request prediction
    Predict->>MLflow: Load model from registry
    Predict-->>User: Model predictions
    
    User->>Serving: Deploy model as API
    Serving->>MLflow: Load model from registry
    Serving-->>User: Running API endpoint
```

Sources: [README.md:185-370]()

## Components and Implementation Details

### Configuration Management

The workflow is highly configurable through a central configuration module (`config.py`). This enables easy parameterization and reproducibility across different environments.

Key configuration parameters include:
- Dataset location and format
- Model hyperparameters
- Training settings (batch size, epochs, etc.)
- Ray distribution parameters (workers, CPUs, GPUs)
- MLflow tracking settings

Sources: [README.md:205-207]()

### Data Processing

The data processing stage (`data.py`) is responsible for:
- Loading data from CSV files or URLs
- Text preprocessing for NLP tasks
- Dataset splitting (train/validation/test)
- Creating PyTorch DataLoaders

This component ensures that data is consistently processed across all workflow stages.

Sources: [README.md:206]()

### Model Architecture

The model architecture is defined in `models.py` and is used by the training, prediction, and serving components. The system uses a fine-tuned language model approach for text classification tasks.

Sources: [README.md:198](), [README.md:294-310]()

### Training Pipeline

The training pipeline (`train.py`) handles:
- Loading and processing data
- Initializing the model
- Configuring training parameters
- Executing the training loop
- Logging metrics and artifacts to MLflow

The training can be distributed across multiple workers using Ray for parallel computing.

Sources: [README.md:203-218]()

### Hyperparameter Tuning

The tuning component (`tune.py`) automates the search for optimal hyperparameters by:
- Running multiple training jobs with different parameters
- Tracking performance metrics for each configuration
- Identifying the best-performing parameter set

This process leverages Ray's distributed computing capabilities to run multiple experiments in parallel.

Sources: [README.md:220-237]()

### Model Evaluation

The evaluation component (`evaluate.py`) assesses model performance on holdout data:
- Loading a trained model from MLflow
- Running inference on the holdout dataset
- Computing evaluation metrics (precision, recall, F1)
- Logging results to MLflow and saving to a JSON file

Sources: [README.md:267-288]()

### Prediction Interface

The prediction component (`predict.py`) provides an interface for:
- Loading models from the MLflow registry
- Making predictions on new data
- Retrieving the best model run based on specified metrics
- Handling prediction formatting and response

Sources: [README.md:290-311]()

### Model Serving

The serving component (`serve.py`) enables deployment of models as REST APIs:
- Loads a trained model from MLflow
- Creates a FastAPI-based service
- Handles request/response formatting
- Can be deployed locally or scaled using Ray Serve

Sources: [README.md:313-372]()

## Experiment Tracking and Model Registry

A key component in the ML workflow is experiment tracking using MLflow:

```mermaid
graph TD
    subgraph "Experiment Tracking Flow"
        A["Training Run"] --> B["MLflow Tracking\n(metrics, parameters, artifacts)"]
        C["Tuning Run"] --> B
        D["Evaluation Run"] --> B
        B --> E["Model Registry"]
        E --> F["Model Versioning"]
        E --> G["Model Serving"]
        E --> H["Model Evaluation"]
    end
    
    subgraph "MLflow Components"
        I["Tracking Server"]
        J["Artifact Storage"]
        K["Model Registry API"]
    end
    
    B --- I
    B --- J
    E --- K
    
    L["get-best-run-id\n(predict.py)"] --> E
```

Sources: [README.md:239-265]()

MLflow is used to:
1. Track experiments with metrics, parameters, and artifacts
2. Register models for versioning and deployment
3. Compare different runs and hyperparameter configurations
4. Serve as a central model repository for prediction and serving

The workflow uses the MLflow API to:
- Log training metrics and parameters
- Save model artifacts
- Retrieve models by run ID
- Find the best model based on specific metrics

## Integration with CI/CD and Production

The ML workflow integrates with a CI/CD pipeline for automated testing, training, and deployment:

```mermaid
graph TD
    subgraph "Development"
        A["Jupyter Notebook\n(Experimentation)"]
        B["Python Scripts\n(ML Workflow)"]
    end
    
    subgraph "CI/CD Pipeline"
        C["GitHub Actions"]
        D["Automated Training"]
        E["Automated Evaluation"]
        F["Automated Deployment"]
    end
    
    subgraph "Production"
        G["Model API Service\n(Ray Serve)"]
        H["S3 Storage\n(Artifacts)"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    D --> H
    E --> H
    F --> G
    G --> H
```

Sources: [README.md:479-527]()

The workflow supports continuous integration and deployment through:
1. Automated training and evaluation triggered by code changes
2. Performance comparison with baseline models
3. Automated deployment of improved models
4. Version control of models and configurations

## Scalability and Distribution

The ML workflow is designed to scale using Ray for distributed computing:

- Training can be distributed across multiple workers
- Hyperparameter tuning can run multiple experiments in parallel
- Model serving can scale to handle varying loads

Configuration parameters allow adjusting the level of parallelism based on available resources:
- `--num-workers`: Number of worker processes
- `--cpu-per-worker`: CPU cores allocated per worker
- `--gpu-per-worker`: GPUs allocated per worker

Sources: [README.md:202](), [README.md:213-215]()

## Summary

The Machine Learning workflow in Made With ML provides a comprehensive, modular approach to developing and deploying ML models. By separating concerns into distinct components and providing clear interfaces between them, the workflow enables:

1. Reproducible experiments
2. Scalable training and inference
3. Systematic hyperparameter tuning
4. Robust model evaluation
5. Production-ready model serving
6. Integration with MLOps infrastructure

This architecture follows modern MLOps best practices, creating a system that is both powerful for data scientists during development and robust for production deployment.

Sources: [README.md:34-53]()

---

