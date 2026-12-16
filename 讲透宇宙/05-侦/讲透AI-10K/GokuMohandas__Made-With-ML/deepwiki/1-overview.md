<!-- source: DeepWiki mcp.deepwiki.com · repo GokuMohandas/Made-With-ML · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive introduction to the Made With ML repository, which demonstrates how to combine machine learning with software engineering best practices to design, develop, deploy, and iterate on production-grade ML applications. It covers the repository's purpose, key features, and overall architecture, serving as an entry point to understand the complete ML lifecycle implementation.

For specific installation instructions, see [Installation and Setup](#1.1). For details on the repository structure, see [Project Structure](#1.2).

## Purpose and Scope

Made With ML is designed to teach practitioners how to build reliable, production-ready machine learning systems. The repository implements a complete machine learning workflow from experimentation to production, covering:

- Data processing and model development
- Training, hyperparameter tuning, and evaluation pipelines
- Production-ready model serving with APIs
- MLOps infrastructure with experiment tracking
- CI/CD automation for ML workflows

The primary application is a text classification system that categorizes content into topics such as "natural-language-processing", "computer-vision", "mlops", and "other".

Sources: [README.md:11-54]()

## System Architecture Overview

The Made With ML system follows a modular architecture that separates concerns while maintaining a smooth flow from development to production.

```mermaid
graph TD
    subgraph "User Interface"
        UI_NB["Jupyter Notebooks"]
        UI_CLI["CLI Commands"]
    end
    
    subgraph "Core ML Components"
        ML_DATA["data.py"]
        ML_MODELS["models.py"]
        ML_TRAIN["train.py"]
        ML_TUNE["tune.py"]
        ML_EVAL["evaluate.py"]
        ML_PRED["predict.py"]
        ML_SERVE["serve.py"]
        ML_CONFIG["config.py"]
    end
    
    subgraph "MLOps Infrastructure"
        MLOPS_MLFLOW["MLflow Tracking"]
        MLOPS_RAY["Ray Distributed Computing"]
        MLOPS_S3["S3 Storage"]
        MLOPS_ANYSCALE["Anyscale Deployment"]
    end
    
    subgraph "CI/CD Pipeline"
        CICD_GH["GitHub Actions"]
        CICD_WORKFLOWS["Automated Workloads"]
        CICD_DEPLOY["Model Deployment"]
    end
    
    UI_NB --> ML_DATA
    UI_NB --> ML_MODELS
    UI_CLI --> ML_TRAIN
    UI_CLI --> ML_TUNE
    UI_CLI --> ML_EVAL
    UI_CLI --> ML_PRED
    UI_CLI --> ML_SERVE
    
    ML_CONFIG --> ML_DATA
    ML_CONFIG --> ML_TRAIN
    ML_CONFIG --> ML_TUNE
    ML_CONFIG --> ML_EVAL
    ML_CONFIG --> ML_PRED
    ML_CONFIG --> ML_SERVE
    
    ML_DATA --> ML_TRAIN
    ML_MODELS --> ML_TRAIN
    ML_TRAIN --> ML_TUNE
    ML_TRAIN --> ML_EVAL
    ML_TRAIN --> MLOPS_MLFLOW
    
    ML_EVAL --> MLOPS_MLFLOW
    ML_PRED --> MLOPS_MLFLOW
    
    MLOPS_MLFLOW --> ML_PRED
    MLOPS_MLFLOW --> ML_SERVE
    
    MLOPS_RAY --> ML_TRAIN
    MLOPS_RAY --> ML_TUNE
    MLOPS_RAY --> ML_SERVE
    
    CICD_GH --> CICD_WORKFLOWS
    CICD_WORKFLOWS --> ML_TRAIN
    CICD_WORKFLOWS --> ML_EVAL
    CICD_GH --> CICD_DEPLOY
    CICD_DEPLOY --> ML_SERVE
    
    MLOPS_MLFLOW --> MLOPS_S3
    MLOPS_ANYSCALE --> ML_SERVE
```

Sources: [README.md:188-199](), [README.md:23-29]()

## Key Features and Principles

Made With ML implements several key principles that enable production-quality machine learning:

1. **First Principles Understanding**: Building ML systems from fundamental concepts
2. **Software Engineering Best Practices**: Code organization, testing, documentation, versioning
3. **Scalable Infrastructure**: Using Ray for distributed computing to handle large-scale workloads
4. **End-to-End MLOps**: Tracking, testing, serving, and orchestration components
5. **Development to Production Pipeline**: Streamlined process for moving models to production
6. **CI/CD Integration**: Automated workflows for model training, evaluation, and deployment

Sources: [README.md:48-53]()

## ML Workflow Pipeline

The core ML workflow implemented in the repository follows this progression:

```mermaid
flowchart LR
    subgraph "Data Processing"
        RAW_DATA["Dataset CSV"] --> DATA_PROC["data.py:preprocess()"]
    end
    
    subgraph "Model Development"
        DATA_PROC --> MODEL_TRAIN["train.py:train()"]
        MODEL_TRAIN --> MODEL_TUNE["tune.py:tune()"]
        MODEL_TUNE --> MODEL_EVAL["evaluate.py:evaluate()"]
    end
    
    subgraph "Model Registry"
        MODEL_EVAL --> MLFLOW["MLflow Registry"]
    end
    
    subgraph "Production"
        MLFLOW --> PRED["predict.py:predict()"]
        MLFLOW --> SERVE["serve.py:ModelPredictor"]
        SERVE --> API["FastAPI Endpoint"]
    end
```

At each stage, the workflow leverages dedicated Python modules:

| Stage | Module | Key Functions | Purpose |
|-------|--------|--------------|---------|
| Data Processing | `data.py` | `preprocess()` | Loads and prepares data for training |
| Training | `train.py` | `train()` | Trains the model with specified parameters |
| Tuning | `tune.py` | `tune()` | Optimizes hyperparameters for best performance |
| Evaluation | `evaluate.py` | `evaluate()` | Measures model performance on holdout data |
| Prediction | `predict.py` | `predict()` | Uses trained model for inference |
| Serving | `serve.py` | `ModelPredictor` | Deploys model as an API endpoint |

Sources: [README.md:188-199](), [README.md:202-237](), [README.md:267-288](), [README.md:290-312](), [README.md:314-370]()

## Core Components

The repository follows a clean, modular architecture with the following core components:

### Configuration Management

The `config.py` module serves as the central configuration hub, defining parameters, paths, and settings used throughout the application:

- Model parameters and configurations
- Data paths and preprocessing settings
- Environment variables and system configurations

### Data Processing

The `data.py` module handles dataset loading, preprocessing, and preparation:

- Loading CSV datasets (training and holdout)
- Text preprocessing and feature extraction
- Data splitting and preparation for training

### Model Implementation

The `models.py` module defines the model architecture:

- Implementation of the fine-tuned language model (FinetunedLLM)
- Custom training and inference logic
- Model utility functions

### Training Pipeline

The `train.py` module orchestrates the model training process:

- Configures training parameters
- Implements the training loop
- Tracks experiments with MLflow
- Leverages Ray for distributed training

### Hyperparameter Tuning

The `tune.py` module optimizes model performance:

- Implements hyperparameter search strategies
- Evaluates model configurations
- Selects optimal hyperparameters

### Evaluation System

The `evaluate.py` module assesses model performance:

- Calculates evaluation metrics (precision, recall, F1)
- Generates performance reports
- Logs results to MLflow

### Prediction Interface

The `predict.py` module provides inference capabilities:

- Loads trained models from MLflow
- Preprocesses input data
- Generates predictions with probabilities

### Serving Framework

The `serve.py` module deploys models as APIs:

- Implements FastAPI endpoint
- Uses Ray Serve for scalable model serving
- Handles request/response formatting

Sources: [README.md:188-199]()

## Development to Production Workflow

The repository demonstrates a complete workflow from development to production:

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant NB as "Jupyter Notebook"
    participant CLI as "CLI Commands"
    participant TRAIN as "train.py"
    participant MLFLOW as "MLflow Registry"
    participant GH as "GitHub Actions"
    participant SERVE as "serve.py"
    participant API as "Production API"
    participant USER as "End User"
    
    DEV->>NB: Experiment with models
    NB->>DEV: Analyze results
    
    DEV->>CLI: Execute training pipeline
    CLI->>TRAIN: Run distributed training
    TRAIN->>MLFLOW: Log metrics & artifacts
    MLFLOW-->>DEV: Review experiments
    
    DEV->>GH: Push code changes
    GH->>TRAIN: Trigger automated workloads
    TRAIN->>MLFLOW: Log production metrics
    GH-->>DEV: Report results as PR comment
    
    DEV->>GH: Merge PR to main
    GH->>SERVE: Deploy model service
    SERVE->>API: Expose prediction endpoint
    
    USER->>API: Request prediction
    API->>MLFLOW: Load model from registry
    API-->>USER: Return prediction
```

This workflow enables:
1. Interactive experimentation
2. Systematic training and evaluation
3. Automated CI/CD pipelines
4. Production model serving
5. Continuous improvement

Sources: [README.md:482-486](), [README.md:488-529]()

## MLOps Infrastructure

The repository integrates several MLOps components to enable scalable, production-ready ML:

### Experiment Tracking (MLflow)

MLflow records experimental data, making models reproducible and trackable:
- Training metrics and parameters
- Model artifacts and versions
- Experiment comparison and visualization

### Distributed Computing (Ray)

Ray enables efficient parallel execution of ML workloads:
- Distributed training across multiple workers
- Parallel hyperparameter tuning
- Scalable model serving

### Deployment Infrastructure (Anyscale)

Anyscale provides production deployment capabilities:
- Cluster environments and compute configurations
- Scalable model serving
- Deployment automation

### CI/CD Integration (GitHub Actions)

GitHub Actions automate the ML workflow:
- Triggered by code changes
- Automatic training and evaluation
- Deployment upon successful PR merges
- Results reporting on PRs

Sources: [README.md:239-265](), [README.md:394-480](), [README.md:482-529]()

## Conclusion

Made With ML demonstrates a complete, production-ready ML system that follows best practices in both machine learning and software engineering. By combining modular design, distributed computing, experiment tracking, and CI/CD automation, it provides a comprehensive template for developing real-world ML applications that can reliably go from experimentation to production.

The repository is designed to be educational, showing how various components can work together in a cohesive system while maintaining clean separation of concerns and following software engineering principles.

Sources: [README.md:34-54](), [README.md:55-62]()

---

