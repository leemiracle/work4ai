# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [madewithml/config.py](madewithml/config.py)
- [requirements.txt](requirements.txt)

</details>



This document provides step-by-step instructions for setting up the Made With ML project environment and installing all necessary dependencies. This guide covers both local development and Anyscale deployment scenarios. For information on the project structure and components, see [Project Structure](#1.2).

## System Architecture Overview

The following diagram shows the high-level components involved in the installation and setup process:

```mermaid
flowchart TD
    A["Installation Process"] --> B["Local Development"]
    A --> C["Anyscale Development"]

    B --> D["Virtual Environment"]
    D --> E["Python Dependencies"]
    E --> F["MLflow Configuration"]
    
    C --> G["Anyscale Workspace"]
    G --> H["Cluster Environment"]
    G --> I["Compute Configuration"]
    
    subgraph "Core Infrastructure Components"
        F["MLflow Tracking"]
        J["Ray Distributed Computing"]
        K["Git Repository"]
        L["Environment Variables"]
    end
    
    B --> J
    C --> J
    B --> K
    C --> K
    B --> L
    C --> L
```

Sources: [README.md:62-182]()

## Prerequisites

Before starting the installation process, ensure you have the following prerequisites:

| Requirement | Local Development | Anyscale Development |
|-------------|-------------------|----------------------|
| Python      | 3.10 (recommended)| Provided by environment |
| Git         | Required          | Required             |
| GitHub account | Required       | Required             |
| Anyscale account | Not required | Required             |

Sources: [README.md:142-142](), [README.md:75-90]()

## Git Repository Setup

The first step is to set up the Git repository:

1. Create a new GitHub repository named `Made-With-ML`
2. Ensure you toggle "Add a README file" when creating the repository (this creates a `main` branch)
3. Clone the Made With ML repository:

```bash
git clone https://github.com/GokuMohandas/Made-With-ML.git .
```

Sources: [README.md:104-112]()

## Environment Configuration

### Credentials Setup

Create an environment file to store credentials:

```bash
touch .env
```

Add your GitHub username to the `.env` file:

```bash
# Inside .env
GITHUB_USERNAME="CHANGE_THIS_TO_YOUR_USERNAME"  # ← CHANGE THIS
```

Load the environment variables:

```bash
source .env
```

Sources: [README.md:116-125]()

### Directory Structure and Configuration

The project uses the following directory structure, which is automatically created during setup:

```mermaid
graph TD
    A["Repository Root"] --> B["madewithml/"]
    A --> C["notebooks/"]
    A --> D["tests/"]
    A --> E["deploy/"]
    A --> F["logs/"]
    A --> G["efs/"]
    
    B --> B1["config.py"]
    B --> B2["data.py"]
    B --> B3["train.py"]
    B --> B4["evaluate.py"]
    B --> B5["models.py"]
    B --> B6["predict.py"]
    B --> B7["serve.py"]
    
    C --> C1["madewithml.ipynb"]
    
    D --> D1["code/"]
    D --> D2["data/"]
    D --> D3["model/"]
    
    E --> E1["cluster_env.yaml"]
    E --> E2["cluster_compute.yaml"]
    E --> E3["jobs/"]
    E --> E4["services/"]
```

Key directories configured during setup include:

- `ROOT_DIR`: Base project directory
- `LOGS_DIR`: Directory for log files
- `EFS_DIR`: Storage directory (uses shared storage on Anyscale or local directory)
- `MODEL_REGISTRY`: Directory for MLflow model registry

Sources: [madewithml/config.py:9-24]()

## Installation Process

The installation process differs slightly between local development and Anyscale:

### Local Development Setup

1. Set Python path:
   ```bash
   export PYTHONPATH=$PYTHONPATH:$PWD
   ```

2. Create a virtual environment:
   ```bash
   python3 -m venv venv  # recommend using Python 3.10
   source venv/bin/activate  # on Windows: venv\Scripts\activate
   ```

3. Upgrade pip and install dependencies:
   ```bash
   python3 -m pip install --upgrade pip setuptools wheel
   python3 -m pip install -r requirements.txt
   ```

4. Install pre-commit hooks:
   ```bash
   pre-commit install
   pre-commit autoupdate
   ```

Sources: [README.md:129-143]()

### Anyscale Development Setup

1. Set Python path:
   ```bash
   export PYTHONPATH=$PYTHONPATH:$PWD
   ```

2. Install pre-commit hooks:
   ```bash
   pre-commit install
   pre-commit autoupdate
   ```

The environment with appropriate Python version and libraries is already configured through the cluster environment used when setting up the Anyscale Workspace.

Sources: [README.md:146-154]()

## Dependencies Overview

The project uses a variety of Python packages, defined in `requirements.txt`:

```mermaid
graph TD
    A["Python Dependencies"] --> B["Default Dependencies"]
    A --> C["Notebook Dependencies"]
    A --> D["Documentation Tools"]
    A --> E["Code Styling Tools"]
    A --> F["Testing Tools"]
    A --> G["Development Tools"]
    A --> H["Deployment Tools"]
    
    B --> B1["MLflow (2.3.1)"]
    B --> B2["Ray[air] (2.7.0)"]
    B --> B3["PyTorch (2.0.0)"]
    B --> B4["Transformers (4.28.1)"]
    B --> B5["Scikit-learn (1.2.2)"]
    
    C --> C1["JupyterLab (3.6.3)"]
    C --> C2["Seaborn (0.12.2)"]
    
    E --> E1["Black (23.3.0)"]
    E --> E2["Flake8 (6.0.0)"]
    
    F --> F1["Pytest (7.3.1)"]
    F --> F2["Great Expectations (0.16.5)"]
    
    G --> G1["FastAPI (0.95.2)"]
    G --> G2["Typer (0.9.0)"]
    
    H --> H1["Anyscale (0.5.131)"]
```

Sources: [requirements.txt:1-48]()

## MLflow Configuration

MLflow is configured to store tracking information and model artifacts in a local or networked directory:

1. The tracking URI is set to a file-based URI in the designated model registry directory
2. For Anyscale, this uses shared storage; for local development, it uses a local directory

Key configuration settings:

```python
MODEL_REGISTRY = Path(f"{EFS_DIR}/mlflow")
Path(MODEL_REGISTRY).mkdir(parents=True, exist_ok=True)
MLFLOW_TRACKING_URI = "file://" + str(MODEL_REGISTRY.absolute())
mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
```

Sources: [madewithml/config.py:20-24]()

## Verification

To verify your installation, you can:

1. Start the Jupyter notebook:
   ```bash
   jupyter lab notebooks/madewithml.ipynb
   ```

2. Run the basic tests:
   ```bash
   python3 -m pytest tests/code --verbose --disable-warnings
   ```

3. Start MLflow server (to view experiments):
   ```bash
   export MODEL_REGISTRY=$(python -c "from madewithml import config; print(config.MODEL_REGISTRY)")
   mlflow server -h 0.0.0.0 -p 8080 --backend-store-uri $MODEL_REGISTRY
   ```

Sources: [README.md:158-182](), [README.md:374-390]()

## Common Issues and Troubleshooting

### Jupyter Notebook Kernel Issues

If you encounter issues with configuring Jupyter notebooks:

1. Manually add your virtual environment as a kernel:
   ```bash
   python3 -m ipykernel install --user --name=venv
   ```

2. Select this kernel in Jupyter:
   - Open notebook → Kernel (top menu) → Change Kernel → `venv`

3. To remove the kernel:
   ```bash
   jupyter kernelspec list
   jupyter kernelspec uninstall venv
   ```

Sources: [README.md:531-541]()

### Directory Creation Errors

If you encounter errors creating directories in the `EFS_DIR` path, the code will automatically fall back to creating a local `efs` directory in the project root.

Sources: [madewithml/config.py:13-18]()

## Next Steps

After completing the installation and setup, you can proceed to explore the project structure or begin using the various ML workflow components:

1. Explore the Jupyter notebook to understand the ML workflow
2. Review the project structure to familiarize yourself with the codebase
3. Try running basic ML workloads (training, evaluation, prediction)

For more information on the project structure and components, see [Project Structure](#1.2).

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)

</details>



This document provides a technical overview of the Made-With-ML repository structure, explaining the organization of files, directories, and how different components interact. It focuses on the layout of the codebase and its main components rather than implementation details. For information about the machine learning workflow, see [Machine Learning Workflow](#2), and for deployment specifics, see [Deployment](#3).

## Repository Layout

The repository follows a modular organization pattern that separates core ML functionality, experimentation, testing, and deployment configurations:

```mermaid
graph TD
    Root["Repository Root"]
    CoreML["madewithml/"]
    Notebooks["notebooks/"]
    Tests["tests/"]
    Deploy["deploy/"]
    Github[".github/"]
    DocsSrc["docs source files"]
    
    Root --> CoreML
    Root --> Notebooks
    Root --> Tests
    Root --> Deploy
    Root --> Github
    Root --> DocsSrc
    
    CoreML --> CoreMLFiles["ML Components\n(data.py, train.py, etc.)"]
    Notebooks --> NotebookFiles["Jupyter Notebooks\n(madewithml.ipynb)"]
    Tests --> TestDirs["Test Directories\n(code/, data/, model/)"]
    Deploy --> DeployFiles["Deployment Configs\n(cluster_env.yaml, etc.)"]
    Deploy --> DeployDirs["jobs/, services/"]
    Github --> GithubWorkflows["Workflows\n(workloads.yaml, serve.yaml)"]
```

Sources: [README.md:188-199](), [.gitignore:1-112]()

## Core ML Components

The main functionality is implemented in the `madewithml/` directory through several Python modules that work together to create a complete ML pipeline:

```mermaid
graph LR
    Config["config.py\n(Configuration)"]
    Data["data.py\n(Data Processing)"]
    Models["models.py\n(Model Definition)"]
    Train["train.py\n(Training Logic)"]
    Tune["tune.py\n(Hyperparameter Tuning)"]
    Evaluate["evaluate.py\n(Evaluation)"]
    Predict["predict.py\n(Prediction)"]
    Serve["serve.py\n(Model Serving)"]
    Utils["utils.py\n(Utilities)"]
    
    Config --> Data
    Config --> Train
    Config --> Tune
    Config --> Evaluate
    Config --> Predict
    Config --> Serve
    
    Data --> Train
    Data --> Tune
    Data --> Evaluate
    Data --> Predict
    
    Models --> Train
    Models --> Predict
    Models --> Serve
    
    Train --> Tune
    Train --> Evaluate
    
    Predict --> Serve
```

Sources: [README.md:188-199]()

### Component Descriptions

| Component | Description | Primary Responsibility |
|-----------|-------------|------------------------|
| `config.py` | Central configuration store | Defines paths, parameters, and environment settings |
| `data.py` | Data processing utilities | Handles data loading, preprocessing, and dataset creation |
| `models.py` | Model architecture | Defines the model structure and components |
| `train.py` | Training implementation | Implements training loop and optimization |
| `tune.py` | Hyperparameter optimization | Provides functionality for finding optimal model parameters |
| `evaluate.py` | Evaluation logic | Implements metrics calculation and performance evaluation |
| `predict.py` | Inference functionality | Handles model loading and prediction generation |
| `serve.py` | API service | Sets up the model deployment service |
| `utils.py` | Utility functions | Provides common functions used across components |

Sources: [README.md:188-199]()

## ML Workflow Implementation

The repository implements an end-to-end ML workflow through the interconnected components. This diagram shows how data flows through the system from raw data to deployment:

```mermaid
flowchart LR
    subgraph "Data Pipeline"
        Dataset[(Dataset)] --> DataProcessing["data.py\nPreprocessing"]
    end
    
    subgraph "Model Development"
        DataProcessing --> Training["train.py\nTraining"]
        Training --> Tuning["tune.py\nHyperparameter Tuning"]
        Tuning --> Evaluation["evaluate.py\nEvaluation"]
        
        ModelDef["models.py\nModel Definition"] --> Training
        ModelDef --> Inference
    end
    
    subgraph "Deployment"
        Evaluation --> Inference["predict.py\nInference"]
        Inference --> Serving["serve.py\nAPI Service"]
    end
    
    subgraph "Infrastructure"
        MLflow["MLflow\nExperiment Tracking"]
        Ray["Ray\nDistributed Computing"]
        
        Training --> MLflow
        Tuning --> MLflow
        Evaluation --> MLflow
        
        Training --> Ray
        Tuning --> Ray
        Evaluation --> Ray
        Serving --> Ray
    end
```

Sources: [README.md:184-186](), [README.md:203-313]()

## Testing Structure

The testing directory is organized by test category, ensuring comprehensive coverage of code, data, and model functionality:

```mermaid
graph TD
    Tests["tests/"]
    CodeTests["code/\n(Unit Tests)"]
    DataTests["data/\n(Data Validation)"]
    ModelTests["model/\n(Model Validation)"]
    
    Tests --> CodeTests
    Tests --> DataTests
    Tests --> ModelTests
    
    CodeTests --> TestFiles["test_*.py\n(Unit Tests for Each Module)"]
    DataTests --> DataValidation["test_data_quality.py"]
    ModelTests --> ModelValidation["test_model_performance.py"]
```

Sources: [README.md:374-391]()

## Deployment Configuration

The deployment configuration files in the `deploy/` directory are organized to support different aspects of the deployment process:

```mermaid
graph TD
    Deploy["deploy/"]
    ClusterEnv["cluster_env.yaml\n(Environment Definition)"]
    ClusterCompute["cluster_compute.yaml\n(Compute Resources)"]
    Jobs["jobs/"]
    Services["services/"]
    
    Deploy --> ClusterEnv
    Deploy --> ClusterCompute
    Deploy --> Jobs
    Deploy --> Services
    
    Jobs --> Workloads["workloads.yaml\n(ML Pipeline Jobs)"]
    Services --> ServeModel["serve_model.yaml\n(Model Serving Config)"]
```

Sources: [README.md:414-460]()

## CI/CD Workflow

The repository includes CI/CD configurations that automate the ML lifecycle using GitHub Actions:

```mermaid
graph TD
    Workflows[".github/workflows/"]
    WorkloadsYAML["workloads.yaml"]
    ServeYAML["serve.yaml"]
    
    Workflows --> WorkloadsYAML
    Workflows --> ServeYAML
    
    WorkloadsYAML --> PR["Pull Request Trigger"]
    ServeYAML --> Merge["Merge to Main Trigger"]
    
    PR --> TrainJob["Training Job"]
    PR --> EvaluateJob["Evaluation Job"]
    PR --> ResultsComment["Results as PR Comment"]
    
    Merge --> DeployJob["Model Deployment"]
    DeployJob --> ServiceEndpoint["API Service Endpoint"]
```

Sources: [README.md:482-520]()

## Development Environment

The repository contains several files at the root level that support the development environment setup:

| File | Purpose |
|------|---------|
| `requirements.txt` | Lists all Python dependencies |
| `.env` | Stores environment variables (not committed to Git) |
| `.gitignore` | Specifies files to be ignored by Git |
| `Makefile` | Provides shortcuts for common development tasks |
| `README.md` | Contains project documentation and setup instructions |

Sources: [README.md:64-143](), [Makefile:1-21](), [.gitignore:1-112]()

## Root Directory Structure

The complete directory structure at the repository root level includes:

```
Made-With-ML/
├── .github/            # GitHub Actions workflows
├── deploy/             # Deployment configurations
│   ├── jobs/           # Job definitions
│   └── services/       # Service definitions
├── madewithml/         # Core ML components
├── notebooks/          # Jupyter notebooks
├── tests/              # Test files
│   ├── code/           # Code unit tests
│   ├── data/           # Data validation tests
│   └── model/          # Model validation tests
├── .env                # Environment variables (not in Git)
├── .gitignore          # Git ignore rules
├── Makefile            # Development commands
├── README.md           # Documentation
└── requirements.txt    # Dependencies
```

Sources: [README.md:188-199](), [.gitignore:1-112]()

This structure organizes the codebase into logical components that map to stages in the ML workflow, making it easy to navigate and understand the different aspects of the project.

---

# Page: Machine Learning Workflow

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

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/dataset.csv](datasets/dataset.csv)
- [datasets/holdout.csv](datasets/holdout.csv)
- [madewithml/data.py](madewithml/data.py)

</details>



This document details the data processing components in the Made With ML codebase. It covers the essential steps for loading, splitting, cleaning, and preparing text data for machine learning models. These processes transform raw text data into a format suitable for training classification models.

For information about the subsequent training process, see [Training](#2.2).

## Overview

The data processing pipeline transforms raw textual data into tokenized, structured inputs ready for model training. This involves multiple steps handled by dedicated functions in the codebase.

```mermaid
flowchart LR
    A["Raw Data (CSV)"] --> B["load_data()"]
    B --> C["stratify_split()"]
    C --> D1["Train Dataset"]
    C --> D2["Test Dataset"]
    D1 --> E["CustomPreprocessor"]
    D2 --> E
    E --> F1["clean_text()"]
    E --> F2["tokenize()"]
    F1 --> G["Preprocessed Data"]
    F2 --> G
    G --> H["Model Training"]
```

Sources: [madewithml/data.py:14-27](), [madewithml/data.py:77-101](), [madewithml/data.py:104-115](), [madewithml/data.py:118-134](), [madewithml/data.py:137-151]()

## Data Loading

Data is loaded using Ray, a distributed computing framework that enables efficient data processing at scale. The `load_data` function reads CSV data into a Ray Dataset, which provides parallel processing capabilities.

```mermaid
flowchart LR
    A["dataset_loc"] --> B["ray.data.read_csv()"]
    B --> C["random_shuffle()"]
    C --> D["Optional Sampling"]
    D --> E["Ray Dataset"]
```

Key features of the data loading process:
- Uses Ray's distributed data processing capabilities
- Performs random shuffling for better training
- Optional sampling for development or testing scenarios

Sources: [madewithml/data.py:14-27]()

## Dataset Splitting

The `stratify_split` function ensures balanced class distribution in train and test sets by stratifying on a specified column. This is crucial for maintaining similar class distributions in both splits.

```mermaid
flowchart TD
    A["Input Dataset"] --> B["Group by stratify column"]
    B --> C["Apply train_test_split to each group"]
    C --> D["Combine train splits"]
    C --> E["Combine test splits"]
    D --> F["Shuffle train data"]
    E --> G["Shuffle test data"]
    F --> H["Train Dataset"]
    G --> I["Test Dataset"]
```

The splitting process:
1. Groups data by the stratification column (typically the target classes)
2. Applies `train_test_split` to each group separately
3. Combines the splits and shuffles them

Sources: [madewithml/data.py:30-74]()

## Text Cleaning

Text cleaning transforms raw text input into a standardized format by removing noise and irrelevant information. The `clean_text` function applies several transformations to the text:

| Transformation | Description | Implementation |
|----------------|-------------|----------------|
| Lowercasing | Converts all text to lowercase | `text.lower()` |
| Stopword Removal | Removes common words that add little meaning | Pattern-based replacement |
| Spacing | Adds spacing around punctuation | Regular expressions |
| Non-alphanumeric Removal | Removes special characters | Regular expressions |
| Space Normalization | Reduces multiple spaces to single space | Regular expressions |
| URL Removal | Removes web links | Regular expressions |

```mermaid
flowchart LR
    A["Raw Text"] --> B["Convert to lowercase"]
    B --> C["Remove stopwords"]
    C --> D["Add spacing around punctuation"]
    D --> E["Remove non-alphanumeric chars"]
    E --> F["Normalize spacing"]
    F --> G["Remove URLs"]
    G --> H["Clean Text"]
```

Sources: [madewithml/data.py:77-101]()

## Tokenization

Tokenization converts text into numerical representations that models can process. The `tokenize` function uses the BERT tokenizer from the Hugging Face transformers library, specifically the SciBERT variant.

```mermaid
flowchart LR
    A["Text Input"] --> B["BertTokenizer"]
    B --> C["Encode text to tokens"]
    C --> D1["input_ids"]
    C --> D2["attention_mask"]
    D1 --> E["Return Dictionary"]
    D2 --> E
```

The tokenization process:
1. Initializes the SciBERT tokenizer (`allenai/scibert_scivocab_uncased`)
2. Encodes the text into token IDs
3. Creates attention masks to distinguish real tokens from padding
4. Returns a dictionary with token IDs, attention masks, and targets

Sources: [madewithml/data.py:104-115]()

## Preprocessing Pipeline

The `preprocess` function combines multiple preprocessing steps into a single pipeline. This function:

```mermaid
flowchart TD
    A["DataFrame"] --> B["Feature Engineering\n(combine title & description)"]
    B --> C["Text Cleaning"]
    C --> D["Drop Unnecessary Columns"]
    D --> E["Arrange Columns"]
    E --> F["Label Encoding"]
    F --> G["Tokenization"]
    G --> H["Preprocessed Output Dictionary"]
```

The complete preprocessing workflow:
1. Feature engineering: combines title and description fields
2. Text cleaning: applies the `clean_text` function
3. Dataframe cleaning: removes unnecessary columns
4. Column arrangement: standardizes column order
5. Label encoding: maps class labels to numerical indices
6. Tokenization: converts text to token IDs and attention masks

Sources: [madewithml/data.py:118-134]()

## Custom Preprocessor

The `CustomPreprocessor` class provides an object-oriented interface for preprocessing that follows a scikit-learn-like API with `fit` and `transform` methods.

```mermaid
classDiagram
    class CustomPreprocessor {
        +dict class_to_index
        +dict index_to_class
        +__init__(class_to_index={})
        +fit(ds): CustomPreprocessor
        +transform(ds): Dataset
    }
```

Key functionality:
- `fit`: Creates a mapping between class names and indices from the dataset
- `transform`: Applies the preprocessing pipeline to the dataset
- Maintains class mappings for encoding and decoding predictions

Sources: [madewithml/data.py:137-151]()

## Data Flow Architecture

The following diagram illustrates how data flows through the entire processing pipeline, from raw input to model-ready format:

```mermaid
flowchart TD
    A1["datasets/dataset.csv"] --> B["load_data()"]
    A2["datasets/holdout.csv"] --> B
    
    subgraph "Data Loading"
        B --> C["Ray Dataset"]
    end
    
    subgraph "Data Splitting"
        C --> D["stratify_split()"]
        D --> E1["Train Dataset"]
        D --> E2["Test Dataset"]
    end
    
    subgraph "Preprocessing"
        E1 --> F["CustomPreprocessor.fit()\nLearn class mappings"]
        F --> G1["CustomPreprocessor.transform()\nApply preprocessing"]
        E2 --> G2["CustomPreprocessor.transform()\nApply preprocessing"]
        
        G1 --> H1["Feature Engineering"]
        G2 --> H2["Feature Engineering"]
        
        H1 --> I1["clean_text()"]
        H2 --> I2["clean_text()"]
        
        I1 --> J1["Label Encoding"]
        I2 --> J2["Label Encoding"]
        
        J1 --> K1["tokenize()\nBERT Tokenizer"]
        J2 --> K2["tokenize()\nBERT Tokenizer"]
    end
    
    K1 --> L1["Processed Train Data\n(ids, masks, targets)"]
    K2 --> L2["Processed Test Data\n(ids, masks, targets)"]
    
    L1 --> M["Model Training"]
    L2 --> N["Model Evaluation"]
```

Sources: [madewithml/data.py:14-151](), [datasets/dataset.csv](), [datasets/holdout.csv]()

## From Text to Tokens: The Transformation Process

This diagram illustrates how a raw text sample is transformed through the processing pipeline into numerical tokens that can be fed into a model:

```mermaid
flowchart LR
    A["Raw Text Sample\n'Comparison between YOLO and RCNN on real world videos'"] --> B["Text Cleaning"]
    B --> C["'comparison yolo rcnn real world videos'"]
    
    C --> D["Tokenization"]
    D --> E["Token IDs\n[101, 7099, 2090, 19204, ...]\n\nAttention Mask\n[1, 1, 1, 1, ...]"]
    
    E --> F["Model Input"]
```

Sources: [madewithml/data.py:77-101](), [madewithml/data.py:104-115](), [datasets/dataset.csv:2]()

## Data Processing Integration

The following diagram shows how the data processing components integrate with the broader ML system:

```mermaid
flowchart TD
    subgraph "Data Sources"
        A1["datasets/dataset.csv"]
        A2["datasets/holdout.csv"]
    end
    
    subgraph "Data Processing Components"
        B["load_data()"]
        C["stratify_split()"]
        D["CustomPreprocessor"]
        E["clean_text()"]
        F["tokenize()"]
    end
    
    subgraph "Training System"
        G["train.py"]
    end
    
    subgraph "Evaluation System"
        H["evaluate.py"]
    end
    
    subgraph "Prediction System"
        I["predict.py"]
    end
    
    A1 --> B
    A2 --> B
    B --> C
    C --> D
    D --> E
    D --> F
    
    D --> G
    D --> H
    D --> I
```

Sources: [madewithml/data.py:14-151]()

## Sample Data Structure

The system processes text data with the following structure:

| Field | Description | Example |
|-------|-------------|---------|
| id | Unique identifier | 6 |
| created_on | Timestamp | 2020-02-20 06:43:18 |
| title | Article title | "Comparison between YOLO and RCNN on real world videos" |
| description | Article description | "Bringing theory to experiment is cool. We can easily train models in colab and find the results in minutes." |
| tag | Category label | "computer-vision" |

During preprocessing, the title and description are combined to form the text input, and the tag is converted to a numerical index using the class mapping.

Sources: [datasets/dataset.csv:2-3]()

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [madewithml/models.py](madewithml/models.py)
- [madewithml/train.py](madewithml/train.py)

</details>



## Purpose and Scope

This document explains the model training process within the Made With ML workflow. The training system is responsible for efficiently training machine learning models, specifically the `FinetunedLLM` model, in a distributed manner using Ray. This page covers the training architecture, workflow, and configuration options.

For information about hyperparameter tuning, see [Tuning](#2.3). For data preprocessing before training, see [Data Processing](#2.1).

## Training Architecture

The training system implements a distributed training architecture using Ray, which enables efficient scaling across multiple workers. The architecture includes components for training loop execution, checkpoint management, and experiment tracking.

```mermaid
flowchart TD
    subgraph "Training System Components"
        A["train_model()"] --> B["TorchTrainer"]
        B --> C["train_loop_per_worker()"]
        C --> D["train_step()"]
        C --> E["eval_step()"]
        
        F["ScalingConfig"] --> B
        G["CheckpointConfig"] --> B
        H["MLflowLoggerCallback"] --> B
        I["RunConfig"] --> B
        J["DataConfig"] --> B
    end
    
    subgraph "External Components"
        K["MLflow Tracking"]
        L["Ray Distributed Computing"]
        M["Data Preprocessing"]
    end
    
    A --> M
    B --> L
    H --> K
```

Sources: [madewithml/train.py:151-254](), [madewithml/train.py:101-149]()

## Model Architecture

The training system uses the `FinetunedLLM` model, which is a custom neural network that fine-tunes a pre-trained language model (BERT) for classification tasks.

```mermaid
flowchart LR
    A["Input Text"] --> B["Tokenization"]
    B --> C["BERT Model"]
    C --> D["Pooled Output"]
    D --> E["Dropout Layer"]
    E --> F["Linear Layer"]
    F --> G["Output Logits"]
    
    subgraph "FinetunedLLM"
        C
        D
        E
        F
    end
```

The `FinetunedLLM` class takes a pre-trained language model, adds dropout regularization, and a final classification layer to output predictions for the specified number of classes.

Sources: [madewithml/models.py:11-59]()

## Training Workflow

The training process follows a well-defined workflow that handles distributed training, evaluation, and checkpoint management.

```mermaid
sequenceDiagram
    participant CLI as CLI Interface
    participant Trainer as TorchTrainer
    participant Worker as Worker Process
    participant Model as FinetunedLLM
    participant MLflow as MLflow Tracking
    
    CLI->>Trainer: Call train_model()
    Trainer->>Trainer: Configure scaling, checkpoints, dataset
    Trainer->>Worker: Distribute train_loop_per_worker to workers
    
    loop For each epoch
        Worker->>Model: Execute train_step()
        Model-->>Worker: Return training loss
        Worker->>Model: Execute eval_step()
        Model-->>Worker: Return validation loss
        Worker->>Worker: Update learning rate with scheduler
        Worker->>MLflow: Log metrics
        Worker->>Trainer: Save checkpoint
    end
    
    Trainer->>CLI: Return results
```

### Training Step

The `train_step` function performs the following operations:
1. Sets the model to training mode
2. Processes batches of data
3. Executes forward and backward passes
4. Updates model weights with the optimizer
5. Calculates and returns the cumulative loss

### Evaluation Step

The `eval_step` function:
1. Sets the model to evaluation mode
2. Processes batches of data in inference mode (no gradient calculation)
3. Calculates loss and predictions
4. Returns loss and prediction metrics

Sources: [madewithml/train.py:36-98]()

## Distributed Training

The training system leverages Ray for distributed computing, allowing the workload to be split across multiple workers.

```mermaid
flowchart TD
    A["train_model()"] --> B["Ray Cluster"]
    
    subgraph "Ray Cluster"
        B --> C["Worker 1"]
        B --> D["Worker 2"]
        B --> E["Worker N"]
        
        C --> F["Data Shard 1"]
        D --> G["Data Shard 2"]
        E --> H["Data Shard N"]
    end
    
    subgraph "Each Worker Process"
        I["train_loop_per_worker()"]
        J["Model Instance"]
        K["Optimizer"]
        L["Scheduler"]
        
        I --> J
        I --> K
        I --> L
    end
```

Key aspects of the distributed setup:
- Dataset is automatically sharded across workers
- Each worker runs `train_loop_per_worker` with its own model instance
- Batch size is scaled according to the number of workers
- Metrics and checkpoints are consolidated by the trainer

Sources: [madewithml/train.py:101-149](), [madewithml/train.py:191-195]()

## Configuration Options

The training system offers various configuration options to customize the training process. These are passed to the `train_model` function or specified in the `train_loop_config`.

| Parameter | Description | Default |
|-----------|-------------|---------|
| experiment_name | Name of the experiment for MLflow tracking | None |
| dataset_loc | Location of the dataset | None |
| num_workers | Number of workers for distributed training | 1 |
| cpu_per_worker | Number of CPUs per worker | 1 |
| gpu_per_worker | Number of GPUs per worker | 0 |
| num_samples | Number of samples to use from dataset | None |
| num_epochs | Number of epochs to train for | 1 |
| batch_size | Number of samples per batch | 256 |
| dropout_p | Dropout probability | Specified in config |
| lr | Learning rate | Specified in config |
| lr_factor | Factor for learning rate reduction | Specified in config |
| lr_patience | Patience for learning rate scheduler | Specified in config |

Sources: [madewithml/train.py:152-180](), [madewithml/train.py:101-115]()

## Checkpoint Management

The training system implements checkpoint management to save and track model states throughout training:

1. Checkpoints are created at the end of each epoch
2. The best-performing model (based on validation loss) is retained
3. Checkpoints include model weights and training metrics
4. The `CheckpointConfig` controls how many checkpoints to keep and which metric to use for selection

```mermaid
flowchart LR
    A["Training Loop"] --> B["Create Checkpoint"]
    B --> C["Save Model Weights"]
    B --> D["Record Metrics"]
    B --> E["Report to Trainer"]
    E --> F["Checkpoint Storage"]
    F --> G["MLflow Artifacts"]
```

Sources: [madewithml/train.py:197-202](), [madewithml/train.py:140-148]()

## MLflow Integration

Training results are tracked in MLflow, providing experiment tracking and model registry capabilities:

1. Each training run is logged as an experiment in MLflow
2. Metrics (loss, learning rate) are logged per epoch
3. Model artifacts are saved for the best checkpoints
4. Run metadata includes hyperparameters and configuration

Sources: [madewithml/train.py:205-209](), [madewithml/train.py:245-253]()

## CLI Interface

The training system can be invoked via command line using Typer:

```
python -m madewithml.train train-model \
    --experiment-name "my_experiment" \
    --dataset-loc "data/dataset.csv" \
    --train-loop-config '{"dropout_p": 0.5, "lr": 1e-4, "lr_factor": 0.8, "lr_patience": 3}' \
    --num-workers 2 \
    --gpu-per-worker 1 \
    --num-epochs 10 \
    --batch-size 64
```

Sources: [madewithml/train.py:151-254](), [madewithml/train.py:32-33]()

## Implementation Details

### Model Initialization

The `FinetunedLLM` model is initialized with a pre-trained BERT model from the Hugging Face Transformers library. Specifically, it uses the "allenai/scibert_scivocab_uncased" model, which is specialized for scientific text.

```mermaid
flowchart TD
    A["Initialization"] --> B["Load Pre-trained BERT"]
    B --> C["Create FinetunedLLM"]
    C --> D["Configure Dropout"]
    C --> E["Add Classification Layer"]
    C --> F["Prepare for Distributed Training"]
```

Sources: [madewithml/train.py:122-124](), [madewithml/models.py:11-26]()

### Optimizer and Scheduler

The training system uses the Adam optimizer and ReduceLROnPlateau scheduler:

1. **Adam Optimizer**: Adapts learning rates based on parameter-specific magnitudes
2. **ReduceLROnPlateau**: Reduces learning rate when validation loss plateaus

This combination allows for efficient optimization while avoiding overfitting by reducing the learning rate when progress stalls.

Sources: [madewithml/train.py:127-129]()

---

# Page: Tuning

# Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [madewithml/tune.py](madewithml/tune.py)

</details>



## Purpose and Scope

This document covers the hyperparameter optimization system in the Made With ML codebase. The tuning system enables systematic exploration of hyperparameter combinations to find optimal model configurations that maximize performance metrics. For information about the basic model training process, see [Training](#2.2), and for evaluation of tuned models, see [Evaluation](#2.4).

## Hyperparameter Tuning Architecture

The tuning system is built on Ray Tune, a distributed hyperparameter optimization framework. It coordinates multiple training runs with different configurations while efficiently allocating compute resources and tracking results.

```mermaid
flowchart TD
    A["tune_models Function"] --> B["Data Preparation"]
    A --> C["TorchTrainer Setup"]
    A --> D["Tune Configuration"]
    
    B --> C
    
    D --> E["Parameter Space"]
    D --> F["Search Algorithm"]
    D --> G["Scheduler"]
    
    E --> H["Tuner"]
    F --> H
    G --> H
    C --> H
    
    H --> I["Distributed Trials"]
    I --> J["MLflow Logging"]
    I --> K["Best Result Selection"]
    
    subgraph "Code Components"
        A["tune_models"]
        C["TorchTrainer with train_loop_per_worker"]
        E["param_space with dropout_p, lr, etc."]
        F["HyperOptSearch + ConcurrencyLimiter"]
        G["AsyncHyperBandScheduler"]
        H["Ray Tuner"]
        J["MLflowLoggerCallback"]
    end
```

Sources: [madewithml/tune.py:29-173]()

## Key Components

### Command Line Interface

The tuning system is exposed through a Typer CLI command that accepts various parameters to configure the tuning process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `experiment_name` | Name of the experiment for tracking | None |
| `dataset_loc` | Location of the dataset | None |
| `initial_params` | Initial configuration for the tuning process | None |
| `num_workers` | Number of workers for distributed training | 1 |
| `cpu_per_worker` | Number of CPUs per worker | 1 |
| `gpu_per_worker` | Number of GPUs per worker | 0 |
| `num_runs` | Number of hyperparameter configurations to try | 1 |
| `num_samples` | Optional limit on dataset size | None |
| `num_epochs` | Number of epochs per trial | 1 |
| `batch_size` | Batch size for training | 256 |
| `results_fp` | Filepath to save results | None |

Sources: [madewithml/tune.py:29-42]()

### Hyperparameter Search Space

The system defines a search space over key hyperparameters that affect model performance:

```mermaid
graph TD
    A["Hyperparameter Search Space"] --> B["dropout_p: uniform(0.3, 0.9)"]
    A --> C["lr: loguniform(1e-5, 5e-4)"]
    A --> D["lr_factor: uniform(0.1, 0.9)"]
    A --> E["lr_patience: uniform(1, 10)"]
    
    subgraph "Optimization Parameters"
        B["Dropout probability"]
        C["Learning rate"]
        D["LR scheduler reduction factor"]
        E["LR scheduler patience"]
    end
```

Sources: [madewithml/tune.py:129-136]()

### Search Algorithm and Scheduling

The tuning system uses HyperOptSearch with a concurrency limiter for the search algorithm, combined with AsyncHyperBandScheduler for efficient trial management:

1. **HyperOptSearch**: Bayesian optimization algorithm that efficiently navigates the hyperparameter space
2. **ConcurrencyLimiter**: Restricts the number of concurrent trials (max_concurrent=2) to balance exploration and exploitation
3. **AsyncHyperBandScheduler**: Terminates poorly-performing trials early to save compute resources

Sources: [madewithml/tune.py:123-142]()

## Tuning Workflow

The complete tuning workflow involves multiple stages from data preparation to final selection of the best hyperparameters:

```mermaid
sequenceDiagram
    participant CLI as tune_models CLI
    participant Data as Data Preparation
    participant Trainer as TorchTrainer
    participant Tuner as Ray Tuner
    participant MLflow as MLflow Tracking
    
    CLI->>Data: Load and preprocess dataset
    Data->>Trainer: Configure with preprocessed data
    CLI->>Tuner: Initialize with param_space
    
    loop For each trial configuration
        Tuner->>Trainer: Set hyperparameters
        Trainer->>Trainer: Train model for num_epochs
        Trainer->>MLflow: Log metrics per epoch
        Trainer->>Tuner: Report validation loss
        Tuner->>Tuner: Update search strategy
    end
    
    Tuner->>CLI: Return best trial results
    CLI->>MLflow: Log best configuration
```

Sources: [madewithml/tune.py:64-173]()

## Integration with MLOps Infrastructure

### Ray Distributed Computing

The tuning system leverages Ray's distributed computing framework:

- Initializes Ray runtime environment at startup
- Uses Ray's scaling configuration to allocate compute resources
- Distributes model training across workers
- Manages resource allocation for concurrent trials

Sources: [madewithml/tune.py:72-76](), [madewithml/tune.py:176-179]()

### MLflow Tracking

All tuning experiments are tracked in MLflow for reproducibility and comparison:

- Each trial is logged as a separate MLflow run under the experiment
- Performance metrics (train_loss, val_loss) are tracked across epochs
- The best model checkpoints are saved as artifacts
- Final results are summarized and logged

```mermaid
graph TD
    A["tune_models"] --> B["MLflowLoggerCallback"]
    B --> C["Tracking URI"]
    B --> D["Experiment Name"]
    B --> E["Save Artifacts"]
    
    F["Trial Execution"] --> G["Log Metrics"]
    F --> H["Save Checkpoints"]
    
    I["Best Trial"] --> J["Log Parameters"]
    I --> K["Log Final Metrics"]
    
    subgraph "MLflow Integration Code Entities"
        B["MLflowLoggerCallback"]
        C["MLFLOW_TRACKING_URI"]
        G["metrics_dataframe tracking"]
        J["best_trial.config parameters"]
    end
```

Sources: [madewithml/tune.py:115-121](), [madewithml/tune.py:163-172]()

## Implementation Details

### Data Processing

For tuning experiments, the data pipeline follows these steps:

1. Load the dataset from the specified location, optionally limiting to `num_samples`
2. Split into training and validation sets using stratified sampling based on the "tag" column
3. Fit a `CustomPreprocessor` on the training set
4. Transform both training and validation sets with the preprocessor
5. Materialize the datasets for efficient access during tuning

Sources: [madewithml/tune.py:78-96]()

### Checkpoint Management

The system maintains checkpoints of model states during tuning:

- Configures checkpointing to retain only the best model state based on validation loss
- Saves checkpoints to the location specified by EFS_DIR environment variable
- Automatically selects the best checkpoint for the final result

Sources: [madewithml/tune.py:108-113](), [madewithml/tune.py:121]()

### Result Processing

After tuning completes, the system:

1. Retrieves the best trial based on validation loss
2. Extracts the trial's hyperparameters and metrics
3. Formats the results into a dictionary with timestamp, run_id, parameters, and metrics
4. Logs the results and optionally saves them to a JSON file

Sources: [madewithml/tune.py:163-172]()

## Usage Example

To run a hyperparameter tuning experiment from the command line:

```bash
python -m madewithml.tune tune_models \
  --experiment_name "text_classification_tuning" \
  --dataset_loc "./data/dataset.csv" \
  --initial_params '[{"lr": 1e-4, "dropout_p": 0.5, "lr_factor": 0.5, "lr_patience": 3}]' \
  --num_workers 2 \
  --gpu_per_worker 1 \
  --num_runs 10 \
  --num_epochs 5 \
  --batch_size 128 \
  --results_fp "./results/tuning_results.json"
```

This command initiates a tuning experiment with 10 different hyperparameter configurations, trains each for 5 epochs, and logs the results to MLflow with experiment name "text_classification_tuning".

Sources: [madewithml/tune.py:29-42]()

## Best Practices

1. **Initial Parameter Selection**: Provide thoughtful starting points to guide the search process efficiently
2. **Resource Allocation**: Balance the number of workers and resources per worker based on available hardware
3. **Number of Trials**: Choose a number of trials that adequately explores the space without excessive compute cost
4. **Search Space Design**: Define reasonable bounds for each hyperparameter to focus exploration on promising regions
5. **Integration with Tracking**: Always specify a meaningful experiment name to organize results in MLflow

Sources: [madewithml/tune.py:123-151]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [madewithml/evaluate.py](madewithml/evaluate.py)

</details>



## Purpose and Scope

This document provides a detailed explanation of the evaluation system in the Made With ML codebase. It covers how trained models are evaluated, what metrics are calculated, and how performance is analyzed across different data slices. The evaluation system is a critical component that measures model performance to inform model selection and identify areas for improvement.

For information about the training process, see [Training](#2.2). For details on hyperparameter tuning, see [Tuning](#2.3).

## Evaluation System Overview

The evaluation system assesses model performance using a holdout dataset with ground truth labels. It generates comprehensive metrics that help determine a model's effectiveness and identify potential issues with specific data subsets.

```mermaid
flowchart LR
    A["Trained Model"] --> B["evaluate.py"]
    C["Holdout Dataset"] --> B
    B --> D["Overall Metrics"]
    B --> E["Per-Class Metrics"]
    B --> F["Slice Metrics"]
    D --> G["Model Performance Report"]
    E --> G
    F --> G
    G --> H["Model Registry"]
```

**Diagram: Evaluation System in ML Workflow**

Sources: [madewithml/evaluate.py:108-150]()

## Metrics Implementation

The evaluation system calculates three categories of metrics to provide a comprehensive assessment of model performance.

### Overall Metrics

Overall metrics provide a high-level view of model performance across all classes:

| Metric | Description |
|--------|-------------|
| Precision | Ratio of true positive predictions to all positive predictions (weighted average) |
| Recall | Ratio of true positive predictions to all actual positives (weighted average) |
| F1 | Harmonic mean of precision and recall (weighted average) |
| Number of samples | Total number of samples in the evaluation dataset |

Sources: [madewithml/evaluate.py:23-40]()

### Per-Class Metrics

Per-class metrics break down performance for each class to identify which classes the model handles well or poorly:

| Metric | Description |
|--------|-------------|
| Precision | Ratio of true positive predictions to all positive predictions for a specific class |
| Recall | Ratio of true positive predictions to all actual positives for a specific class |
| F1 | Harmonic mean of precision and recall for a specific class |
| Number of samples | Number of samples in the evaluation dataset for a specific class |

The per-class metrics are sorted by F1 score in descending order to highlight the best and worst performing classes.

Sources: [madewithml/evaluate.py:43-64]()

### Slice Metrics

Slice metrics evaluate performance on specific subsets of data defined by slicing functions:

```mermaid
flowchart TD
    A["Evaluation Dataset"] --> B["PandasSFApplier"]
    B --> C["Apply Slicing Functions"]
    C --> D["nlp_llm Slice"]
    C --> E["short_text Slice"]
    D --> F["Calculate Metrics for Each Slice"]
    E --> F
    F --> G["Slice Metrics Report"]
```

**Diagram: Data Slicing for Evaluation**

Sources: [madewithml/evaluate.py:67-105]()

## Slicing Functions

The evaluation system uses slicing functions to identify specific subsets of data that may require special attention:

1. **NLP + LLM Projects** (`nlp_llm`): 
   - Identifies natural language processing projects that use large language models
   - Detects when a project is tagged with "natural-language-processing" and contains terms like "transformer", "llm", or "bert"

2. **Short Text Projects** (`short_text`):
   - Identifies projects with short titles and descriptions
   - Defined as texts with fewer than 8 words

The slicing mechanism, powered by the Snorkel library, enables targeted evaluation of model performance on specific data subsets that might be particularly challenging or important.

Sources: [madewithml/evaluate.py:67-79]()

## Evaluation Workflow

The evaluation process follows a systematic workflow to generate comprehensive performance metrics:

```mermaid
sequenceDiagram
    participant CLI as "CLI Command"
    participant Evaluator as "evaluate.py"
    participant Ray as "Ray Data"
    participant Predictor as "TorchPredictor"
    participant Metrics as "Metrics Calculator"
    
    CLI->>Evaluator: Call evaluate() with run_id and dataset_loc
    Evaluator->>Ray: Load dataset (ray.data.read_csv)
    Evaluator->>Predictor: Load best checkpoint (get_best_checkpoint)
    Evaluator->>Predictor: Get preprocessor
    Evaluator->>Ray: Transform dataset with preprocessor
    Ray->>Evaluator: Return preprocessed dataset
    Evaluator->>Evaluator: Extract ground truth labels (y_true)
    Evaluator->>Predictor: Generate predictions on preprocessed dataset
    Predictor->>Evaluator: Return predictions (y_pred)
    Evaluator->>Metrics: Calculate overall metrics
    Evaluator->>Metrics: Calculate per-class metrics
    Evaluator->>Metrics: Calculate slice metrics
    Metrics->>Evaluator: Return metrics
    Evaluator->>CLI: Return evaluation results
```

**Diagram: Evaluation Process Flow**

Sources: [madewithml/evaluate.py:108-150]()

### Key Steps in the Evaluation Process:

1. **Load Dataset and Model**:
   - Load the holdout dataset specified by `dataset_loc`
   - Retrieve the best checkpoint for the model specified by `run_id`
   - Create a TorchPredictor from the checkpoint

2. **Prepare Ground Truth and Predictions**:
   - Get the preprocessor from the predictor
   - Transform the dataset using the preprocessor
   - Extract ground truth labels (`y_true`) from the preprocessed dataset
   - Generate predictions (`y_pred`) by applying the model to the preprocessed data

3. **Calculate Metrics**:
   - Overall metrics: precision, recall, F1, and sample count across all classes
   - Per-class metrics: precision, recall, F1, and sample count for each class
   - Slice metrics: performance on specific data slices (NLP+LLM projects, short text)

4. **Return and Save Results**:
   - Log the metrics
   - Optionally save the results to a specified file path
   - Return the metrics as a dictionary

Sources: [madewithml/evaluate.py:108-150]()

## CLI Usage

The evaluation system is accessible through a command-line interface built with Typer. This allows for easy integration into workflows and automation pipelines.

### Example Command:

```bash
python -m madewithml.evaluate \
    --run-id=<RUN_ID> \
    --dataset-loc=<DATASET_LOCATION> \
    --results-fp=<RESULTS_FILE_PATH>
```

### Command Parameters:

| Parameter | Description | Required |
|-----------|-------------|----------|
| `run_id` | ID of the specific run to load the model from | Yes |
| `dataset_loc` | Location of the dataset (with labels) to evaluate on | Yes |
| `results_fp` | Location to save evaluation results to | No |

Sources: [madewithml/evaluate.py:108-150]()

## Integration with MLOps Infrastructure

The evaluation system integrates with the broader MLOps infrastructure:

```mermaid
flowchart LR
    A["CI/CD Pipeline"] --> B["evaluate.py CLI"]
    B --> C["TorchPredictor"]
    C --> D["Model Checkpoint"]
    B --> E["Ray Dataset"]
    E --> F["Evaluation Metrics"]
    F --> G["MLflow Tracking"]
    G --> H["Model Registry"]
    H --> I["Model Serving Decision"]
```

**Diagram: Evaluation in MLOps Workflow**

Sources: [madewithml/evaluate.py:108-150]()

The evaluation results can be tracked in MLflow and used to make decisions about which models to deploy to production. The system is designed to work with Ray for distributed computing, enabling efficient evaluation of models on large datasets.

## Conclusion

The evaluation system provides a comprehensive assessment of model performance through multiple metrics and data slicing. It integrates seamlessly with the rest of the ML workflow, enabling informed decisions about model quality and areas for improvement. By analyzing performance across different data subsets, it helps identify potential issues that might not be apparent from aggregate metrics alone.

Sources: [madewithml/evaluate.py]()

---

# Page: Prediction

# Prediction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [madewithml/predict.py](madewithml/predict.py)

</details>



## Purpose

This document describes the prediction subsystem in the Made With ML codebase, which is responsible for using trained models to make predictions on new data. The prediction functionality allows users to load a trained model from a checkpoint and use it to classify text inputs into predefined categories. For information about model training, see [Training](#2.2), and for model evaluation, see [Evaluation](#2.4).

Sources: [madewithml/predict.py:1-165]()

## Overview

The prediction subsystem enables users to leverage trained models to make predictions on new, unseen data. It provides both a programmatic API and a command-line interface for making predictions. The system handles loading the best model checkpoint from MLflow, preprocessing input data, making predictions, and formatting results in a user-friendly manner.

```mermaid
flowchart LR
    A["Input Data"] --> B["TorchPredictor"]
    C["MLflow Registry"] --> |"Load Checkpoint"| B
    B --> |"Preprocess Data"| D["Preprocessed Data"]
    D --> |"Model Inference"| E["Raw Predictions"]
    E --> |"Format Results"| F["Prediction Results"]
    
    subgraph "Prediction System"
        B
        D
        E
    end
```

Sources: [madewithml/predict.py:52-74](), [madewithml/predict.py:77-98](), [madewithml/predict.py:137-160]()

## Prediction Architecture

The prediction system is built around the `TorchPredictor` class, which encapsulates the model and preprocessor needed for making predictions. It interacts with MLflow to retrieve trained model checkpoints and uses Ray for data processing.

```mermaid
classDiagram
    class TorchPredictor {
        +preprocessor
        +model
        +__call__(batch)
        +predict_proba(batch)
        +get_preprocessor()
        +from_checkpoint(checkpoint)
    }
    
    class "predict_proba()" {
        +ds: ray.data.dataset.Dataset
        +predictor: TorchPredictor
        +return: List
    }
    
    class "predict()" {
        +run_id: str
        +title: str
        +description: str
        +return: Dict
    }
    
    class "get_best_checkpoint()" {
        +run_id: str
        +return: TorchCheckpoint
    }
    
    TorchPredictor ..> "from_checkpoint" : Creates instance
    "predict()" ..> "get_best_checkpoint" : Gets model checkpoint
    "predict()" ..> TorchPredictor : Creates predictor
    "predict()" ..> "predict_proba" : Makes predictions
    "predict_proba()" ..> TorchPredictor : Uses predictor
```

Sources: [madewithml/predict.py:52-74](), [madewithml/predict.py:77-98](), [madewithml/predict.py:122-133](), [madewithml/predict.py:137-160]()

## Core Components

### TorchPredictor Class

The `TorchPredictor` class is the central component of the prediction system. It wraps a model and preprocessor together to provide a unified interface for making predictions.

Key methods:

| Method | Purpose |
|--------|---------|
| `__init__(preprocessor, model)` | Initializes the predictor with a preprocessor and model |
| `__call__(batch)` | Makes predictions on a batch of data |
| `predict_proba(batch)` | Returns prediction probabilities for a batch of data |
| `get_preprocessor()` | Returns the preprocessor |
| `from_checkpoint(checkpoint)` | Class method to create a predictor from a checkpoint |

The class handles both single predictions via `__call__` and probability predictions via `predict_proba`. When initialized, it sets the model to evaluation mode with `model.eval()`.

Sources: [madewithml/predict.py:52-74]()

### Prediction Functions

The prediction system includes several utility functions to facilitate the prediction process:

1. `decode(indices, index_to_class)`: Converts numerical indices to class labels
2. `format_prob(prob, index_to_class)`: Formats probabilities into a dictionary mapping class labels to probabilities
3. `predict_proba(ds, predictor)`: Predicts tags with probabilities for input data
4. `get_best_run_id(experiment_name, metric, mode)`: Gets the best run ID from an MLflow experiment
5. `get_best_checkpoint(run_id)`: Retrieves the best checkpoint from a specific run

Sources: [madewithml/predict.py:23-33](), [madewithml/predict.py:36-49](), [madewithml/predict.py:77-98](), [madewithml/predict.py:101-133]()

## Prediction Workflow

The prediction workflow involves several steps, from loading a model to returning formatted prediction results.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Command"
    participant Predict as "predict()"
    participant Checkpoint as "get_best_checkpoint()"
    participant MLflow
    participant Predictor as "TorchPredictor"
    participant PredictProba as "predict_proba()"
    
    User->>CLI: Run prediction command
    CLI->>Predict: Call predict with run_id and text
    Predict->>Checkpoint: Get best checkpoint for run_id
    Checkpoint->>MLflow: Request artifacts for run
    MLflow-->>Checkpoint: Return checkpoint path
    Checkpoint-->>Predict: Return TorchCheckpoint
    Predict->>Predictor: Create from_checkpoint
    Predictor->>Predictor: Load model and preprocessor
    Predictor-->>Predict: Return initialized predictor
    Predict->>PredictProba: Call with data and predictor
    PredictProba->>Predictor: Get preprocessor
    PredictProba->>Predictor: Preprocess and predict
    Predictor-->>PredictProba: Return raw predictions
    PredictProba->>PredictProba: Format results
    PredictProba-->>Predict: Return formatted predictions
    Predict-->>CLI: Return prediction results
    CLI-->>User: Display predictions
```

Sources: [madewithml/predict.py:137-160](), [madewithml/predict.py:77-98](), [madewithml/predict.py:122-133]()

## Using the Prediction System

### Command-Line Interface

The prediction system provides a CLI command for making predictions, powered by Typer:

```
python -m madewithml.predict predict --run-id=<RUN_ID> --title="<PROJECT_TITLE>" --description="<PROJECT_DESCRIPTION>"
```

Required arguments:
- `run-id`: ID of the specific MLflow run to load the model from
- `title`: The title of the project to classify
- `description`: The description of the project to classify

The command returns a JSON object with the prediction and associated probabilities for each class.

Sources: [madewithml/predict.py:19-20](), [madewithml/predict.py:137-160]()

### Programmatic Usage

The prediction system can also be used programmatically:

```python
# Load components
best_checkpoint = get_best_checkpoint(run_id=run_id)
predictor = TorchPredictor.from_checkpoint(best_checkpoint)

# Create dataset with input
sample_ds = ray.data.from_items([{"title": title, "description": description, "tag": "other"}])

# Make prediction
results = predict_proba(ds=sample_ds, predictor=predictor)
```

Sources: [madewithml/predict.py:137-160]()

## From Model to Prediction: Data Flow

```mermaid
flowchart TD
    A["Input: title, description"] --> B["ray.data.from_items()"]
    B --> C["Sample Dataset"]
    
    D["run_id"] --> E["get_best_checkpoint()"]
    E --> F["MLflow Registry"]
    F --> G["TorchCheckpoint"]
    
    G --> H["TorchPredictor.from_checkpoint()"]
    H --> I["TorchPredictor Instance"]
    
    C --> J["predict_proba()"]
    I --> J
    
    J --> K["preprocessor.transform()"]
    K --> L["Preprocessed Dataset"]
    
    L --> M["map_batches(predictor.predict_proba)"]
    M --> N["Raw Predictions"]
    
    N --> O["Format Predictions"]
    O --> P["Final Results JSON"]
    
    subgraph "Model Loading"
        D
        E
        F
        G
        H
        I
    end
    
    subgraph "Data Preparation"
        A
        B
        C
    end
    
    subgraph "Prediction Process"
        J
        K
        L
        M
        N
        O
        P
    end
```

Sources: [madewithml/predict.py:137-160](), [madewithml/predict.py:77-98](), [madewithml/predict.py:122-133]()

## Prediction Results Format

The prediction system returns results in a standardized JSON format:

```json
[
  {
    "prediction": "predicted_tag",
    "probabilities": {
      "tag1": 0.1,
      "tag2": 0.2,
      "tag3": 0.7,
      ...
    }
  }
]
```

For each input, the system provides:
- The predicted tag (class with highest probability)
- A dictionary mapping each possible tag to its associated probability

Sources: [madewithml/predict.py:94-97](), [madewithml/predict.py:36-49]()

## Integration with MLflow

The prediction system integrates with MLflow to retrieve model checkpoints. It uses two key functions:

1. `get_best_run_id(experiment_name, metric, mode)`: Retrieves the best run ID from an MLflow experiment based on a specific metric and sorting mode (ascending or descending).

2. `get_best_checkpoint(run_id)`: Gets the best checkpoint from a specific run by accessing the artifacts stored in MLflow.

The system uses the URL parsing functionality to extract the path from the MLflow artifact URI and then loads the checkpoint using Ray's `Result.from_path()` method.

Sources: [madewithml/predict.py:101-133]()

## Summary

The prediction system provides a robust and flexible way to use trained models for making predictions on new data. It integrates with MLflow for model management and uses Ray for efficient data processing. The system offers both a CLI interface and programmatic API, making it accessible for various use cases.

The core `TorchPredictor` class encapsulates the model and preprocessor, providing a unified interface for predictions. The system handles the entire prediction workflow, from loading models to formatting results, making it easy for users to leverage trained models without dealing with the underlying complexity.

Sources: [madewithml/predict.py:1-165]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deploy/cluster_compute.yaml](deploy/cluster_compute.yaml)
- [deploy/cluster_env.yaml](deploy/cluster_env.yaml)
- [deploy/jobs/workloads.sh](deploy/jobs/workloads.sh)

</details>



This page provides a comprehensive overview of the deployment infrastructure and processes used in the Made With ML project. It covers how trained machine learning models are moved from development to production, where they can serve predictions to end users.

For information about the training process itself, see [Training](#2.2). For information about model evaluation before deployment, see [Evaluation](#2.4).

## Deployment Architecture

The deployment architecture is based on Anyscale, which provides the infrastructure for both running ML workloads and serving models in production.

```mermaid
graph TD
    A["Trained Model<br>(MLflow Registry)"] --> B["Anyscale Service<br>(Ray Serve)"]
    B --> C["API Endpoint<br>(/predict)"]
    C --> D["End User"]
    
    E["GitHub Repository"] --> F["GitHub Actions<br>(CI/CD)"]
    F --> G["Anyscale Jobs<br>(workloads.sh)"]
    G --> A
    F --> B
    
    H["Cluster Environment<br>(cluster_env.yaml)"] --> B
    I["Compute Configuration<br>(cluster_compute.yaml)"] --> B
    H --> G
    I --> G
    
    J["S3 Storage"] --- A
    G --> J
    B --> J
```

This diagram shows the end-to-end deployment process:
1. Code changes in the GitHub repository trigger GitHub Actions workflows
2. The workflows run Anyscale Jobs for training and evaluation using the `workloads.sh` script
3. The trained model is stored in the MLflow Registry
4. The model is deployed as an Anyscale Service using Ray Serve
5. The service exposes an API endpoint for end users to make predictions

Sources: [README.md:391-401](), [README.md:412-428](), [README.md:482-519]()

## Environment Configuration

The deployment environment is configured using two key files: `cluster_env.yaml` for the software environment and `cluster_compute.yaml` for the hardware resources.

### Cluster Environment

The cluster environment defines the base image, dependencies, and configuration for the deployment environment. It's specified in `cluster_env.yaml`:

```mermaid
graph TD
    A["Base Image<br>anyscale/ray:2.7.0optimized-py310-cu118"] --> B["Cluster Environment"]
    C["Debian Packages<br>(curl)"] --> B
    D["Post-Build Commands<br>(pip install requirements)"] --> B
    B --> E["Anyscale Jobs"]
    B --> F["Anyscale Services"]
```

The cluster environment configuration includes:

| Component | Value |
|-----------|-------|
| Base image | `anyscale/ray:2.7.0optimized-py310-cu118` (Ray with Python 3.10 and CUDA 11.8) |
| Debian packages | `curl` |
| Post-build commands | Install Python dependencies from the project's requirements.txt file |

This environment is created using the `anyscale cluster-env build` command:

```bash
export CLUSTER_ENV_NAME="madewithml-cluster-env"
anyscale cluster-env build deploy/cluster_env.yaml --name $CLUSTER_ENV_NAME
```

Sources: [deploy/cluster_env.yaml:1-13](), [README.md:412-419]()

### Compute Configuration

The compute configuration defines the resources available for deployment, specified in `cluster_compute.yaml`:

```mermaid
graph TD
    A["Compute Configuration"] --> B["Head Node<br>g5.4xlarge"]
    A --> C["Worker Nodes<br>g5.4xlarge"]
    B --> D["Anyscale Jobs/Services"]
    C --> D
    E["Storage<br>500GB EBS"] --> B
    E --> C
```

The compute configuration includes:

| Component | Value |
|-----------|-------|
| Cloud provider | `education-us-west-2` (AWS region) |
| Head node | `g5.4xlarge` instance type |
| Worker nodes | `g5.4xlarge` instance type, 1 minimum and 1 maximum |
| Storage | 500GB EBS volume |

This configuration is created using the `anyscale cluster-compute create` command:

```bash
export CLUSTER_COMPUTE_NAME="madewithml-cluster-compute-g5.4xlarge"
anyscale cluster-compute create deploy/cluster_compute.yaml --name $CLUSTER_COMPUTE_NAME
```

Sources: [deploy/cluster_compute.yaml:1-23](), [README.md:421-428]()

## Model Serving

Models are served using Ray Serve, which provides a scalable model serving framework. The process involves deploying a trained model as an Anyscale Service, which exposes an API endpoint for making predictions.

```mermaid
sequenceDiagram
    participant User
    participant Service as "Anyscale Service"
    participant Registry as "MLflow Registry"
    participant Storage as "S3 Storage"
    
    User->>Service: POST /predict
    Service->>Registry: Load model
    Registry->>Storage: Fetch artifacts
    Storage-->>Registry: Model artifacts
    Registry-->>Service: Model
    Service->>Service: Make prediction
    Service-->>User: Return prediction
```

The deployment configuration is specified in `serve_model.yaml`, which defines:
- The import path for the service entrypoint
- The runtime environment (working directory, upload path, environment variables)
- The authentication configuration for API access

To deploy a model as a service:

```bash
# Rollout service
anyscale service rollout -f deploy/services/serve_model.yaml

# Query
curl -X POST -H "Content-Type: application/json" -H "Authorization: Bearer $SECRET_TOKEN" -d '{
  "title": "Transfer learning with transformers",
  "description": "Using transformers for transfer learning on text classification tasks."
}' $SERVICE_ENDPOINT/predict/
```

Sources: [README.md:429-467](), [README.md:312-370]()

## CI/CD Workflows

The CI/CD (Continuous Integration/Continuous Deployment) workflows automate the process of training, evaluating, and deploying models using GitHub Actions.

```mermaid
graph TD
    A["Code Changes<br>(GitHub)"] --> B["Pull Request<br>(dev -> main)"]
    B --> C["GitHub Actions<br>workloads.yaml"]
    C --> D["Run Tests"]
    C --> E["Train Model"]
    C --> F["Evaluate Model"]
    D --> G["PR Comments<br>(Test Results)"]
    E --> G["PR Comments<br>(Training Results)"]
    F --> G["PR Comments<br>(Evaluation Results)"]
    G --> H["Merge PR"]
    H --> I["GitHub Actions<br>serve.yaml"]
    I --> J["Deploy Model<br>as Service"]
```

The CI/CD process consists of two main workflows:

### Workloads Workflow

The workloads workflow is triggered when a pull request is created. It runs the `workloads.sh` script, which:

1. Runs tests on the data and code
2. Trains the model
3. Evaluates the model on the holdout dataset
4. Runs tests on the trained model
5. Saves results to S3

The workflow posts the results as comments on the PR, allowing reviewers to see the performance of the model before merging the changes.

Here's the key section from the workloads script:

```bash
# Train model
python madewithml/train.py \
    --experiment-name "$EXPERIMENT_NAME" \
    --dataset-loc "$DATASET_LOC" \
    --train-loop-config "$TRAIN_LOOP_CONFIG" \
    --num-workers 1 \
    --cpu-per-worker 10 \
    --gpu-per-worker 1 \
    --num-epochs 10 \
    --batch-size 256 \
    --results-fp $RESULTS_FILE

# Evaluate model
python madewithml/evaluate.py \
    --run-id $RUN_ID \
    --dataset-loc $HOLDOUT_LOC \
    --results-fp $RESULTS_FILE
```

Sources: [README.md:482-517](), [deploy/jobs/workloads.sh:1-54]()

### Serve Workflow

The serve workflow is triggered when changes are merged into the main branch. It deploys the trained model as an Anyscale Service, making it available for end users to make predictions.

Sources: [README.md:517-519]()

## Continual Learning

The deployment system supports continual learning through the automated CI/CD workflows. This allows for:

- Continuous improvement of the model with new data
- Automated retraining and deployment
- Easy extension to support scheduled runs, data pipelines, and monitoring systems

```mermaid
graph LR
    A["Data Sources"] --> B["Data Pipelines"]
    B --> C["Scheduled Training<br>(cron jobs)"]
    D["Monitoring"] --> E["Drift Detection"]
    E --> C
    F["Online Evaluation"] --> C
    C --> G["CI/CD Workflows"]
    G --> H["Improved Model<br>in Production"]
```

This continual learning process allows the model to adapt to changing data patterns and improve over time without manual intervention. The entire workflow is designed to maximize automation while maintaining quality through comprehensive testing and evaluation at each stage.

Sources: [README.md:522-527]()

## Local vs. Anyscale Deployment

The Made With ML codebase supports both local deployment (for development) and Anyscale deployment (for production). Here's a comparison:

| Feature | Local Deployment | Anyscale Deployment |
|---------|-----------------|---------------------|
| Environment | Uses local Python venv | Uses Anyscale cluster environment |
| Compute | Limited to local hardware | Scalable cloud resources (AWS g5.4xlarge) |
| Ray Setup | Manual `ray start --head` required | Pre-configured in workspace |
| Serving | Runs on localhost | Runs as Anyscale Service with endpoint |
| CI/CD | Manual execution | Automated via GitHub Actions |
| Storage | Local filesystem | S3 storage |

For local deployment, you need to manually start Ray:

```bash
ray start --head
python madewithml/serve.py --run_id $RUN_ID
```

For Anyscale deployment, Ray is already running:

```bash
python madewithml/serve.py --run_id $RUN_ID
```

Sources: [README.md:312-370]()

## Authentication and Security

For production deployment, authentication is required. The workflow handles this automatically through GitHub secrets:

```bash
export ANYSCALE_HOST=https://console.anyscale.com
export ANYSCALE_CLI_TOKEN=$YOUR_CLI_TOKEN
```

API endpoints are secured with a bearer token:

```bash
curl -X POST -H "Authorization: Bearer $SECRET_TOKEN" -d '...' $SERVICE_ENDPOINT/predict/
```

Sources: [README.md:495-498](), [README.md:471-472]()

By following this deployment architecture, the Made With ML project enables a smooth transition from experimentation to production, with automated workflows for continuous improvement of the deployed models.

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/cluster_compute.yaml](deploy/cluster_compute.yaml)
- [deploy/cluster_env.yaml](deploy/cluster_env.yaml)
- [deploy/jobs/workloads.sh](deploy/jobs/workloads.sh)
- [deploy/jobs/workloads.yaml](deploy/jobs/workloads.yaml)
- [deploy/services/serve_model.yaml](deploy/services/serve_model.yaml)

</details>



This page documents the environment configuration components used for deployment in the Made With ML repository. It covers the cluster environment setup, compute resource configuration, and how these configurations are applied to both batch workloads and model serving. For information on the actual model serving implementation, see [Model Serving](#3.2), and for CI/CD workflows that use these configurations, see [CI/CD Workflows](#3.3).

## Cluster Environment Overview

The cluster environment defines the base image, dependencies, and setup for all Ray clusters used in both training jobs and model serving deployments.

```mermaid
flowchart TD
    subgraph "Ray Cluster Environment"
        A["Base Image: anyscale/ray:2.7.0optimized-py310-cu118"] --> B["System Packages: curl"]
        A --> C["Post-Build Commands"]
        C --> D["pip install requirements.txt"]
    end

    E["madewithml-cluster-env"] --> A

    subgraph "Referenced By"
        F["workloads.yaml"] --> E
        G["serve_model.yaml"] --> E
    end
```

The cluster environment is defined in a YAML file that specifies:
1. Base Docker image with Ray, Python 3.10, and CUDA 11.8 support
2. System dependencies
3. Post-build commands to install Python packages

Sources: [deploy/cluster_env.yaml:1-13]()

## Compute Resource Configuration

The compute configuration defines the cloud provider, region, and instance types used for Ray clusters, along with scaling parameters and storage specifications.

```mermaid
flowchart TD
    subgraph "Ray Cluster Compute"
        A["Cloud Provider: AWS (us-west-2)"] --> B["Head Node: g5.4xlarge"]
        A --> C["Worker Nodes"]
        C --> D["Instance: g5.4xlarge"]
        C --> E["Min Workers: 1"]
        C --> F["Max Workers: 1"]
        A --> G["Storage: 500GB EBS"]
    end

    H["madewithml-cluster-compute"] --> A

    subgraph "Referenced By"
        I["workloads.yaml"] --> H
        J["serve_model.yaml"] --> H
    end
```

The compute configuration uses GPU-enabled instances (g5.4xlarge) for both head and worker nodes, with the ability to scale from 1 to 1 worker. This configuration supports both training workloads and model serving.

Sources: [deploy/cluster_compute.yaml:1-22]()

## Workload Configuration

The workload configuration defines how training and evaluation jobs are executed in the deployment environment.

```mermaid
flowchart TD
    subgraph "Workload Configuration"
        A["workloads.yaml"] --> B["Cluster Environment Reference"]
        A --> C["Compute Configuration Reference"]
        A --> D["Runtime Environment"]
        D --> E["Working Directory: ."]
        D --> F["S3 Upload Path: s3://madewithml/[username]/jobs"]
        D --> G["Environment Variables: GITHUB_USERNAME"]
        A --> H["Entrypoint: workloads.sh"]
    end

    subgraph "Workload Script Execution"
        I["workloads.sh"] --> J["Data Testing"]
        I --> K["Code Testing"]
        I --> L["Model Training"]
        I --> M["Model Evaluation"]
        I --> N["Model Testing"]
        I --> O["S3 Result Storage"]
    end
```

The workload configuration brings together the environment and compute configurations, and specifies:
1. The entrypoint script to execute
2. The working directory and S3 upload path for job artifacts
3. Environment variables needed by the workload

Sources: [deploy/jobs/workloads.yaml:1-12](), [deploy/jobs/workloads.sh:1-54]()

## Model Serving Configuration

The model serving configuration defines how trained models are deployed as a service using Ray Serve.

```mermaid
flowchart TD
    subgraph "Model Serving Configuration"
        A["serve_model.yaml"] --> B["Service Name: madewithml"]
        A --> C["Cluster Environment Reference"]
        A --> D["Compute Configuration Reference"]
        A --> E["Ray Serve Config"]
        E --> F["Import Path: deploy.services.serve_model:entrypoint"]
        E --> G["Runtime Environment"]
        G --> H["Working Directory: ."]
        G --> I["S3 Upload Path: s3://madewithml/[username]/services"]
        G --> J["Environment Variables: GITHUB_USERNAME"]
        A --> K["Rollout Strategy: ROLLOUT"]
    end
```

The model serving configuration specifies:
1. The service name and project ID
2. References to the cluster environment and compute resources
3. The Ray Serve import path to the entrypoint function
4. Runtime environment configuration including S3 storage
5. The rollout strategy for updates (ROLLOUT vs IN_PLACE)

Sources: [deploy/services/serve_model.yaml:1-13]()

## Environment Configuration Relationships

The following diagram illustrates how the different components of the environment configuration relate to each other and fit into the larger system architecture.

```mermaid
graph TD
    subgraph "Environment Configuration"
        CE["cluster_env.yaml"]
        CC["cluster_compute.yaml"]
    end

    subgraph "Deployment Configuration"
        WY["workloads.yaml"]
        SM["serve_model.yaml"]
    end

    subgraph "Execution"
        WS["workloads.sh"]
        SV["serve_model.py"]
    end

    CE --> WY
    CE --> SM
    CC --> WY
    CC --> SM
    
    WY --> WS
    SM --> SV
    
    subgraph "Infrastructure"
        RC["Ray Cluster"]
        S3["AWS S3 Storage"]
    end
    
    WS --> RC
    SV --> RC
    WS --> S3
    SV --> S3
    
    subgraph "ML Workflow"
        TR["Training Pipelines"]
        EV["Evaluation Pipelines"]
        SE["Model Serving"]
    end
    
    RC --> TR
    RC --> EV
    RC --> SE
```

This diagram shows how the environment and compute configurations are referenced by both workload jobs and model serving, which in turn leverage Ray clusters and S3 storage to execute training, evaluation, and serving pipelines.

Sources: [deploy/cluster_env.yaml:1-13](), [deploy/cluster_compute.yaml:1-22](), [deploy/jobs/workloads.yaml:1-12](), [deploy/services/serve_model.yaml:1-13]()

## Configuration Parameters

The following table summarizes key configuration parameters across the deployment files:

| Configuration File | Key Parameter | Value | Purpose |
|--------------------|---------------|-------|---------|
| cluster_env.yaml | base_image | anyscale/ray:2.7.0optimized-py310-cu118 | Base Docker image with Ray, Python, and CUDA |
| cluster_compute.yaml | cloud | education-us-west-2 | Cloud provider and region |
| cluster_compute.yaml | instance_type | g5.4xlarge | GPU-enabled EC2 instance type |
| cluster_compute.yaml | VolumeSize | 500 | EBS volume size in GB |
| workloads.yaml | project_id | prj_wn6el5cu9dqwktk6t4cv54x8zh | Anyscale project identifier |
| workloads.yaml | entrypoint | bash deploy/jobs/workloads.sh | Script to execute for workloads |
| serve_model.yaml | import_path | deploy.services.serve_model:entrypoint | Ray Serve entry point |
| serve_model.yaml | rollout_strategy | ROLLOUT | Strategy for deploying updates |

Sources: [deploy/cluster_env.yaml:1-13](), [deploy/cluster_compute.yaml:1-22](), [deploy/jobs/workloads.yaml:1-12](), [deploy/services/serve_model.yaml:1-13]()

## Workload Script Configuration

The workload script (`workloads.sh`) configures and executes several key ML pipeline steps with specific resource allocations:

```mermaid
flowchart LR
    subgraph "workloads.sh Execution Flow"
        direction TB
        A["Setup Environment"] --> B["Data Testing"]
        B --> C["Code Testing"]
        C --> D["Model Training"]
        D --> E["Save Run ID"]
        E --> F["Model Evaluation"]
        F --> G["Model Testing"]
        G --> H["S3 Storage"]
    end

    subgraph "Training Configuration"
        I["experiment_name: llm"]
        J["dataset_loc: dataset.csv"]
        K["train_loop_config: JSON parameters"]
        L["Resource Allocation"]
        L --> M["num_workers: 1"]
        L --> N["cpu_per_worker: 10"]
        L --> O["gpu_per_worker: 1"]
    end

    D --> I
    D --> J
    D --> K
    D --> L
```

The script specifies important parameters for each stage of the ML pipeline, including:
- Dataset locations for training and evaluation
- Training hyperparameters in JSON format
- Resource allocation (CPUs, GPUs, workers)
- Batch size and training epochs

Sources: [deploy/jobs/workloads.sh:1-54]()

## Summary

The environment configuration in Made With ML provides a complete specification for deploying both batch workloads and model serving applications. It leverages Ray and Anyscale for distributed computing, with GPU-accelerated instances for training and inference. The configuration files work together to create a consistent, reproducible environment for ML workflows from experimentation to production.

---

# Page: Model Serving

# Model Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/jobs/workloads.yaml](deploy/jobs/workloads.yaml)
- [deploy/services/serve_model.yaml](deploy/services/serve_model.yaml)
- [madewithml/serve.py](madewithml/serve.py)

</details>



## Purpose and Scope

This document describes the model serving system in the Made With ML codebase, which is responsible for deploying trained machine learning models as REST APIs. The Model Serving component enables real-time inference by exposing trained models through standardized API endpoints that can be accessed by client applications.

For information about training and evaluating models before serving, see [Training](#2.2) and [Evaluation](#2.4). For details on the deployment environment configuration, see [Environment Configuration](#3.1).

## Overview

The Made With ML model serving system uses Ray Serve to deploy models as scalable REST APIs. Ray Serve is a scalable model serving library that integrates with FastAPI to provide high-performance API endpoints. The system allows you to deploy any trained model (identified by its MLflow run ID) as a service that can handle prediction and evaluation requests.

```mermaid
flowchart LR
    subgraph "Model Registry"
        A["MLflow Tracking Server"]
    end

    subgraph "Serving Infrastructure"
        B["Ray Serve Deployment"]
        C["FastAPI Application"]
    end

    subgraph "Client Applications"
        D["API Consumers"]
    end

    A -->|"Load model by run_id"| B
    B -->|"Expose API"| C
    C -->|"REST endpoints"| D
    D -->|"Prediction requests"| C
```

Sources: [madewithml/serve.py:22-67]()

## Architecture

The model serving architecture consists of several key components working together to provide a robust and scalable inference service.

```mermaid
flowchart TD
    A["Client"] -->|"HTTP Request"| B["FastAPI Application"]
    
    subgraph "ModelDeployment"
        B -->|"Route request"| C["API Endpoints"]
        C -->|"Process request"| D["TorchPredictor"]
        E["MLflow Model Registry"] -->|"Load checkpoint"| D
    end
    
    subgraph "Ray Serve Infrastructure"
        F["Ray Serve Deployment"]
        G["Ray Actor"]
    end
    
    ModelDeployment -->|"Deployed as"| F
    F -->|"Managed by"| G
```

Sources: [madewithml/serve.py:22-32](), [madewithml/serve.py:70-76]()

### Key Components

#### ModelDeployment Class

The core of the serving system is the `ModelDeployment` class, which integrates Ray Serve with FastAPI to create a scalable model serving application.

```mermaid
classDiagram
    class ModelDeployment {
        +run_id: str
        +threshold: float
        +predictor: TorchPredictor
        +__init__(run_id, threshold)
        +_index()
        +_run_id()
        +_evaluate(request)
        +_predict(request)
    }
    
    class TorchPredictor {
        +from_checkpoint()
    }
    
    ModelDeployment --> TorchPredictor : uses
```

Sources: [madewithml/serve.py:22-67]()

#### API Endpoints

The model serving system exposes several API endpoints:

| Endpoint | Method | Purpose | 
|----------|--------|---------|
| `/` | GET | Health check to verify the service is running |
| `/run_id/` | GET | Get the MLflow run ID of the currently deployed model |
| `/evaluate/` | POST | Evaluate the model on a provided dataset |
| `/predict/` | POST | Make predictions using the model |

Sources: [madewithml/serve.py:33-67]()

## Deployment Configuration

The model serving system is configured and deployed using YAML configuration files that specify the deployment environment, compute resources, and runtime environment.

```mermaid
flowchart LR
    A["serve_model.yaml"] -->|"Specifies"| B["Ray Serve Config"]
    B -->|"Uses"| C["Working Directory"]
    B -->|"Uses"| D["Environment Variables"]
    B -->|"Uses"| E["Storage Path"]
    F["Ray Cluster"] -->|"Runs on"| G["ModelDeployment"]
```

Sources: [deploy/services/serve_model.yaml:1-13]()

### Deployment Parameters

The `serve_model.yaml` file defines several key parameters for deployment:

| Parameter | Description |
|-----------|-------------|
| `name` | Name of the deployment service |
| `project_id` | Anyscale project identifier |
| `cluster_env` | Environment configuration for the Ray cluster |
| `compute_config` | Compute resource configuration for the Ray cluster |
| `ray_serve_config` | Configuration for Ray Serve, including import path and runtime environment |
| `rollout_strategy` | Strategy for deploying updates (ROLLOUT or IN_PLACE) |

Sources: [deploy/services/serve_model.yaml:1-13]()

## Usage

### Deployment Process

To deploy a model as a service, you need to:

1. Train a model and record its MLflow run ID
2. Use the run ID to initialize the `ModelDeployment` class
3. Deploy the service using Ray Serve

```mermaid
sequenceDiagram
    participant User
    participant Ray
    participant ModelDeployment
    participant MLflow
    
    User->>Ray: Initialize Ray (ray.init())
    User->>Ray: Deploy model (serve.run(ModelDeployment.bind()))
    Ray->>ModelDeployment: Initialize deployment
    ModelDeployment->>MLflow: Get best checkpoint by run_id
    MLflow-->>ModelDeployment: Return model checkpoint
    ModelDeployment->>ModelDeployment: Initialize TorchPredictor
    Ray-->>User: Service deployed
```

Sources: [madewithml/serve.py:70-76]()

### Making API Requests

Once the model is deployed, clients can make HTTP requests to the exposed endpoints:

1. **Health Check**:
   - `GET /`
   - Returns a status message confirming the service is running

2. **Get Run ID**:
   - `GET /run_id/`
   - Returns the MLflow run ID of the deployed model

3. **Make Predictions**:
   - `POST /predict/`
   - Request body: JSON with `title` and `description` fields
   - Returns prediction results with class probabilities

4. **Evaluate Model**:
   - `POST /evaluate/`
   - Request body: JSON with `dataset` field pointing to a dataset location
   - Returns evaluation metrics

Sources: [madewithml/serve.py:33-67]()

## Implementation Details

### Model Loading

The `ModelDeployment` class loads the model by retrieving the best checkpoint from MLflow using the provided run ID. It then initializes a `TorchPredictor` with this checkpoint.

```python
def __init__(self, run_id: str, threshold: int = 0.9):
    """Initialize the model."""
    self.run_id = run_id
    self.threshold = threshold
    mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
    best_checkpoint = predict.get_best_checkpoint(run_id=run_id)
    self.predictor = predict.TorchPredictor.from_checkpoint(best_checkpoint)
```

Sources: [madewithml/serve.py:25-31]()

### Custom Prediction Logic

The prediction endpoint applies custom logic to handle low-confidence predictions:

```python
# Apply custom logic
for i, result in enumerate(results):
    pred = result["prediction"]
    prob = result["probabilities"]
    if prob[pred] < self.threshold:
        results[i]["prediction"] = "other"
```

Sources: [madewithml/serve.py:60-65]()

### Ray Serve Configuration

The model deployment is configured with specific resource requirements:

```python
@serve.deployment(num_replicas="1", ray_actor_options={"num_cpus": 8, "num_gpus": 0})
@serve.ingress(app)
class ModelDeployment:
    # ...
```

This configuration specifies that the deployment uses 1 replica with 8 CPUs and no GPUs.

Sources: [madewithml/serve.py:22-24]()

## Running the Model Serving System

To run the model serving system, execute the `serve.py` script with appropriate arguments:

```bash
python -m madewithml.serve --run_id <mlflow_run_id> --threshold 0.9
```

The script initializes Ray and deploys the model serving application using the specified run ID and confidence threshold.

Sources: [madewithml/serve.py:70-76]()

## Integration with CI/CD

The model serving system integrates with the CI/CD pipeline, which can automatically deploy models after successful training and evaluation. The deployment is defined in workload configuration files.

```mermaid
flowchart TD
    A["CI/CD Pipeline"] -->|"Triggers"| B["Model Training"]
    B -->|"Creates"| C["MLflow Run"]
    C -->|"Provides run_id"| D["Model Deployment"]
    D -->|"Deploys"| E["API Service"]
```

Sources: [deploy/jobs/workloads.yaml:1-12](), [deploy/services/serve_model.yaml:1-13]()

## Summary

The Model Serving component provides a robust and scalable way to deploy trained machine learning models as REST APIs. By leveraging Ray Serve and FastAPI, it delivers high-performance inference services that can handle prediction and evaluation requests. The system is designed to integrate smoothly with the rest of the MLOps pipeline, enabling seamless transitions from model training to deployment.

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/documentation.yaml](.github/workflows/documentation.yaml)
- [.github/workflows/serve.yaml](.github/workflows/serve.yaml)
- [.github/workflows/workloads.yaml](.github/workflows/workloads.yaml)

</details>



This page documents the continuous integration and continuous deployment (CI/CD) workflows in the Made With ML project. These automated workflows handle the execution of machine learning workloads, model serving, and documentation deployment. For information about the environment configuration, see [Environment Configuration](#3.1), and for details on how models are served, see [Model Serving](#3.2).

## Overview of CI/CD Workflows

The Made With ML project implements three main GitHub Actions workflows:

1. **Workloads Workflow** - Runs training and evaluation jobs and reports results on pull requests
2. **Serve Workflow** - Deploys trained models as APIs
3. **Documentation Workflow** - Builds and deploys project documentation

These workflows automate critical MLOps processes, ensuring consistent execution of ML pipelines and reliable deployment of models to production.

```mermaid
flowchart TD
    subgraph "GitHub Events"
        PR["Pull Request to main"]
        Push["Push to main branch"]
        Manual["Manual trigger"]
    end

    subgraph "CI/CD Workflows"
        W["workloads.yaml"]
        S["serve.yaml"]
        D["documentation.yaml"]
    end

    subgraph "Actions"
        Train["Train model"]
        Eval["Evaluate model"]
        Report["Report results"]
        Deploy["Deploy model API"]
        Docs["Deploy documentation"]
    end

    PR --> W
    Manual --> W
    Manual --> S
    Push --> S
    Push --> D

    W --> Train
    W --> Eval
    W --> Report
    S --> Deploy
    D --> Docs
```

Sources: [.github/workflows/workloads.yaml](), [.github/workflows/serve.yaml](), [.github/workflows/documentation.yaml]()

## Workflow Trigger Patterns

Each workflow is triggered by different events in the development lifecycle:

| Workflow | Triggers | Purpose |
|----------|----------|---------|
| Workloads | Pull requests to main, Manual | Run ML pipelines and evaluate results before merging |
| Serve | Push to main, Manual | Deploy model to production after merging |
| Documentation | Push to main | Update documentation when code changes |

This pattern ensures that models are tested before deployment and automatically served when approved changes are merged.

Sources: [.github/workflows/workloads.yaml:2-7](), [.github/workflows/serve.yaml:2-7](), [.github/workflows/documentation.yaml:2-6]()

## Workloads Workflow

The workloads workflow is triggered on pull requests to the main branch or manually. It runs the ML training and evaluation pipelines and reports results back on the pull request.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub
    participant AWS as AWS IAM
    participant Anyscale as Anyscale
    participant S3 as AWS S3
    participant PR as Pull Request

    Dev->>GH: Create PR to main
    GH->>AWS: Configure AWS credentials
    GH->>GH: Install dependencies
    GH->>Anyscale: Submit workloads job
    Note over Anyscale: Executes workloads.yaml
    Anyscale->>Anyscale: Run train.py
    Anyscale->>Anyscale: Run evaluate.py
    Anyscale->>S3: Store results
    GH->>S3: Download results
    GH->>GH: Convert JSON to MD
    GH->>PR: Comment training results
    GH->>PR: Comment evaluation results
```

### Implementation Details

1. **AWS Credentials Configuration**: The workflow first configures AWS credentials using the GitHub Actions AWS credential provider.

2. **Environment Setup**: Installs Python 3.10.11 and required dependencies (Anyscale and Typer).

3. **Job Execution**: Submits the workloads job using Anyscale:
   ```
   anyscale jobs submit deploy/jobs/workloads.yaml --wait
   ```

4. **Results Processing**:
   - Downloads results from S3 bucket
   - Converts JSON results to Markdown format
   - Posts results as comments on the pull request

This workflow enables automated testing of model training and evaluation, providing immediate feedback to developers about the performance of their changes.

Sources: [.github/workflows/workloads.yaml:10-53]()

## Serve Workflow

The serve workflow is responsible for deploying trained models as APIs. It's triggered when changes are pushed to the main branch or manually.

```mermaid
flowchart TD
    subgraph "GitHub Actions"
        trigger["Push to main or manual trigger"]
        aws["Configure AWS credentials"]
        setup["Setup Python environment"]
        deploy["Deploy model service"]
    end

    subgraph "Anyscale"
        service["serve_model.yaml"]
        model["Deployed model API"]
    end

    subgraph "Infrastructure"
        s3["AWS S3 Model Storage"]
    end

    trigger --> aws
    aws --> setup
    setup --> deploy
    deploy --> service
    service --> model
    s3 --> model
```

### Implementation Details

1. **AWS Credentials Configuration**: Similar to the workloads workflow, it configures AWS credentials first.

2. **Environment Setup**: Installs Python 3.10.11 and required dependencies.

3. **Service Deployment**: Performs a service rollout using Anyscale:
   ```
   anyscale service rollout --service-config-file deploy/services/serve_model.yaml
   ```

This workflow ensures that the latest version of the model is automatically deployed to production whenever changes are merged to the main branch, implementing the continuous deployment part of the CI/CD pipeline.

Sources: [.github/workflows/serve.yaml:10-36]()

## Documentation Workflow

The documentation workflow builds and deploys the project documentation whenever changes are pushed to the main branch.

```mermaid
flowchart LR
    push["Push to main"] --> checkout["Checkout code"]
    checkout --> setup["Setup Python"]
    setup --> install["Install MkDocs"]
    install --> deploy["Deploy documentation"]
    deploy --> pages["GitHub Pages"]
```

### Implementation Details

1. **Environment Setup**: Checks out the code and sets up Python 3.10.11.

2. **Documentation Dependencies**: Installs MkDocs and related plugins.

3. **Deployment**: Deploys the documentation to GitHub Pages:
   ```
   mkdocs gh-deploy --force
   ```

This workflow ensures that the project documentation is always up-to-date with the latest code changes.

Sources: [.github/workflows/documentation.yaml:8-22]()

## Shared Components and Infrastructure

The CI/CD workflows share several common components and interact with the same infrastructure:

```mermaid
flowchart TD
    subgraph "GitHub Actions"
        W["workloads.yaml"]
        S["serve.yaml"]
        D["documentation.yaml"]
    end

    subgraph "Shared Components"
        AWS["AWS Credentials"]
        Python["Python 3.10.11"]
        Anyscale["Anyscale CLI"]
    end

    subgraph "Infrastructure"
        S3["AWS S3 Storage"]
        Ray["Ray Distributed Computing"]
        AS["Anyscale Services"]
        GHP["GitHub Pages"]
    end

    W --> AWS
    W --> Python
    W --> Anyscale
    S --> AWS
    S --> Python
    S --> Anyscale
    D --> Python

    Anyscale --> Ray
    Anyscale --> AS
    W --> S3
    S --> S3
    D --> GHP
```

### Key Shared Elements:

1. **AWS Authentication**: Both the workloads and serve workflows use the same AWS IAM role (`github-actions-madewithml`) for authentication.

2. **Python Environment**: All workflows use Python 3.10.11.

3. **Anyscale Integration**: Workloads and serve workflows use Anyscale to manage distributed training and model serving.

4. **Secret Management**: Workflows use GitHub Secrets to store sensitive information like Anyscale tokens.

Sources: [.github/workflows/workloads.yaml:14-20](), [.github/workflows/serve.yaml:14-20]()

## Integration with ML Lifecycle

The CI/CD workflows integrate seamlessly with the machine learning lifecycle, automating the transition from development to production:

```mermaid
flowchart LR
    subgraph "Development"
        Experimentation["Jupyter Notebooks"]
        Code["Code Changes"]
    end

    subgraph "CI/CD"
        PR["Pull Request"]
        Workloads["Workloads Workflow"]
        Merge["Merge to main"]
        Serve["Serve Workflow"]
        Docs["Documentation Workflow"]
    end

    subgraph "Production"
        API["Model API Service"]
        Documentation["GitHub Pages Docs"]
    end

    Experimentation --> Code
    Code --> PR
    PR --> Workloads
    Workloads --> |"✅ Approved"| Merge
    Merge --> Serve
    Merge --> Docs
    Serve --> API
    Docs --> Documentation
```

This integration ensures:

1. **Code Quality**: Changes are tested before they're deployed
2. **Automation**: Repetitive tasks are automated
3. **Reproducibility**: Workflows run in consistent environments
4. **Traceability**: Results are documented and tracked
5. **Reliability**: Deployment process is standardized

The CI/CD workflows represent a critical part of the MLOps infrastructure, bridging the gap between development and production.

Sources: [.github/workflows/workloads.yaml](), [.github/workflows/serve.yaml](), [.github/workflows/documentation.yaml]()

## Workflow Files and Configuration

The workflows are defined in YAML files in the `.github/workflows/` directory:

| Workflow File | Purpose | Key Configuration |
|---------------|---------|-------------------|
| `workloads.yaml` | Run ML pipelines | Uses `deploy/jobs/workloads.yaml` for job config |
| `serve.yaml` | Deploy model API | Uses `deploy/services/serve_model.yaml` for service config |
| `documentation.yaml` | Deploy docs | Uses MkDocs for documentation generation |

These files define the steps, triggers, and actions for each workflow, forming the backbone of the CI/CD system.

Sources: [.github/workflows/workloads.yaml](), [.github/workflows/serve.yaml](), [.github/workflows/documentation.yaml]()

## Summary

The Made With ML project implements a comprehensive CI/CD system that automates:

1. **Continuous Integration**: Testing model training and evaluation on pull requests
2. **Continuous Deployment**: Automatically deploying models to production
3. **Documentation Updates**: Keeping documentation in sync with code changes

These workflows ensure that the ML system remains reliable, reproducible, and maintainable as it evolves.

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/madewithml.ipynb](notebooks/madewithml.ipynb)

</details>



This page provides an overview of the development environment used in the Made With ML project, including setup options, core tools, and workflows for ML model development. For information about deploying models to production, see [Deployment](#3).

## Purpose and Scope

The development environment in Made With ML enables data scientists and ML engineers to:

1. Experiment with ML models interactively
2. Develop production-ready ML code
3. Track experiments and models
4. Test code, data, and models systematically
5. Serve models locally for testing

The environment supports both local development on personal machines and cloud-based development using Anyscale.

## Environment Setup Options

The Made With ML codebase supports several development environment options to accommodate different needs and resource constraints.

```mermaid
flowchart TD
    A["Development Environment Options"]
    A --> B["Local Laptop"]
    A --> C["Anyscale Workspace"]
    A --> D["Other Options"]
    
    B --> B1["Single machine setup"]
    B --> B2["Limited resources"]
    B --> B3["Great for learning/testing"]
    
    C --> C1["Cloud-based development"]
    C --> C2["Preconfigured environment"]
    C --> C3["Access to GPUs"]
    C --> C4["Seamless transition to production"]
    
    D --> D1["AWS/GCP VMs"]
    D --> D2["Kubernetes via KubeRay"]
    D --> D3["On-premises clusters"]
```

Sources: [README.md:65-102]()

### Local Setup

For development on a personal machine:

1. Clone the repository:
```bash
git clone https://github.com/GokuMohandas/Made-With-ML.git .
```

2. Create environment variables:
```bash
touch .env
# Add GITHUB_USERNAME to the .env file
source .env
```

3. Set up a virtual environment:
```bash
export PYTHONPATH=$PYTHONPATH:$PWD
python3 -m venv venv  # Python 3.10 recommended
source venv/bin/activate
python3 -m pip install --upgrade pip setuptools wheel
python3 -m pip install -r requirements.txt
pre-commit install
pre-commit autoupdate
```

Sources: [README.md:104-142]()

### Anyscale Setup

For cloud-based development using Anyscale:

1. Create an Anyscale Workspace with the following configuration:
   - Workspace name: `madewithml`
   - Project: `madewithml`
   - Cluster environment: `madewithml-cluster-env`
   - Compute config: `madewithml-cluster-compute-g5.4xlarge`

2. Set up the environment in the workspace:
```bash
export PYTHONPATH=$PYTHONPATH:$PWD
pre-commit install
pre-commit autoupdate
```

Sources: [README.md:76-90](), [README.md:146-156]()

## Core Development Components

The Made With ML development environment consists of several interconnected components that support the ML workflow from experimentation to model serving.

```mermaid
graph TD
    A["Development Environment"] --> B["Jupyter Notebooks"]
    A --> C["Python Scripts"]
    A --> D["MLflow Tracking"]
    A --> E["Testing Framework"]
    A --> F["Local Model Serving"]
    
    subgraph "Interactive Development"
        B --> B1["madewithml.ipynb"]
        B1 --> B2["Data exploration"]
        B1 --> B3["Model prototyping"]
        B1 --> B4["Analysis visualization"]
    end
    
    subgraph "Production Code"
        C --> C1["config.py"]
        C --> C2["data.py"]
        C --> C3["models.py"]
        C --> C4["train.py"]
        C --> C5["tune.py"]
        C --> C6["evaluate.py"]
        C --> C7["predict.py"]
        C --> C8["serve.py"]
    end
    
    subgraph "Experiment Tracking"
        D --> D1["Metrics logging"]
        D --> D2["Artifact storage"]
        D --> D3["Model registry"]
        D --> D4["Experiment comparison"]
    end
    
    subgraph "Quality Assurance"
        E --> E1["Code tests"]
        E --> E2["Data tests"]
        E --> E3["Model tests"]
        E --> E4["Coverage reports"]
    end
    
    subgraph "API Testing"
        F --> F1["Ray Serve"]
        F --> F2["FastAPI endpoints"]
        F --> F3["Local client testing"]
    end
```

Sources: [README.md:158-200]()

### Jupyter Notebooks

The primary tool for interactive experimentation is a Jupyter notebook located at `notebooks/madewithml.ipynb`. This notebook allows you to:

- Explore data and visualize patterns
- Prototype model architectures
- Run and analyze training experiments
- Test prediction functionality

To start the notebook:
- **Local**: `jupyter lab notebooks/madewithml.ipynb`
- **Anyscale**: Click the Jupyter icon in the Anyscale Workspace interface

Sources: [README.md:158-181]()

### Python Scripts

The codebase is organized into modular Python scripts that implement production-ready ML workflows:

| Script | Purpose |
|--------|---------|
| `config.py` | Configuration settings and environment variables |
| `data.py` | Data loading, preprocessing, and dataset creation |
| `models.py` | Model architecture definitions |
| `train.py` | Training pipeline and experiment logging |
| `tune.py` | Hyperparameter tuning framework |
| `evaluate.py` | Model evaluation and metrics calculation |
| `predict.py` | Inference functionality and utilities |
| `serve.py` | API serving using Ray Serve and FastAPI |
| `utils.py` | Helper functions and utilities |

These scripts follow software engineering best practices including testing, documentation, logging, and modular design.

Sources: [README.md:184-199]()

### Training and Evaluation Workflow

The scripts can be executed to run training, tuning, evaluation, and prediction tasks:

```mermaid
flowchart LR
    A["Data Source"] --> B["data.py"]
    B --> C["train.py"]
    C --> D["MLflow"]
    C --> E["models.py"]
    
    B --> F["tune.py"]
    F --> C
    
    E --> G["evaluate.py"]
    G --> D
    
    E --> H["predict.py"]
    H --> I["Predictions"]
    
    E --> J["serve.py"]
    J --> K["API Endpoint"]
```

Example training command:
```bash
export EXPERIMENT_NAME="llm"
export DATASET_LOC="https://raw.githubusercontent.com/GokuMohandas/Made-With-ML/main/datasets/dataset.csv"
export TRAIN_LOOP_CONFIG='{"dropout_p": 0.5, "lr": 1e-4, "lr_factor": 0.8, "lr_patience": 3}'
python madewithml/train.py \
    --experiment-name "$EXPERIMENT_NAME" \
    --dataset-loc "$DATASET_LOC" \
    --train-loop-config "$TRAIN_LOOP_CONFIG" \
    --num-workers 1 \
    --cpu-per-worker 3 \
    --gpu-per-worker 1 \
    --num-epochs 10 \
    --batch-size 256 \
    --results-fp results/training_results.json
```

Sources: [README.md:203-237]()

### Experiment Tracking with MLflow

The development environment uses MLflow for tracking experiments, storing models, and visualizing results.

To start the MLflow server:
```bash
export MODEL_REGISTRY=$(python -c "from madewithml import config; print(config.MODEL_REGISTRY)")
mlflow server -h 0.0.0.0 -p 8080 --backend-store-uri $MODEL_REGISTRY
```

Accessing the MLflow UI:
- **Local**: http://localhost:8080/
- **Anyscale**: Access via the generated public URL

Sources: [README.md:239-265]()

### Model Serving for Development

For testing the model API locally:

**Local setup:**
```bash
# Start Ray
ray start --head

# Start the model server
export EXPERIMENT_NAME="llm"
export RUN_ID=$(python madewithml/predict.py get-best-run-id --experiment-name $EXPERIMENT_NAME --metric val_loss --mode ASC)
python madewithml/serve.py --run_id $RUN_ID
```

**Anyscale setup:**
```bash
# Ray is already running on Anyscale
export EXPERIMENT_NAME="llm"
export RUN_ID=$(python madewithml/predict.py get-best-run-id --experiment-name $EXPERIMENT_NAME --metric val_loss --mode ASC)
python madewithml/serve.py --run_id $RUN_ID
```

Once running, the model can be accessed via HTTP requests at `http://127.0.0.1:8000/predict`.

Sources: [README.md:313-372]()

### Testing Framework

The development environment includes a comprehensive testing framework:

```bash
# Code tests
python3 -m pytest tests/code --verbose --disable-warnings

# Data tests
export DATASET_LOC="https://raw.githubusercontent.com/GokuMohandas/Made-With-ML/main/datasets/dataset.csv"
pytest --dataset-loc=$DATASET_LOC tests/data --verbose --disable-warnings

# Model tests
export EXPERIMENT_NAME="llm"
export RUN_ID=$(python madewithml/predict.py get-best-run-id --experiment-name $EXPERIMENT_NAME --metric val_loss --mode ASC)
pytest --run-id=$RUN_ID tests/model --verbose --disable-warnings

# Coverage reports
python3 -m pytest tests/code --cov madewithml --cov-report html --disable-warnings
```

Sources: [README.md:374-391]()

## Development to Production Workflow

The development environment is designed to support the complete workflow from experimental development to production deployment.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Notebook as "Jupyter Notebook"
    participant Scripts as "Python Scripts"
    participant MLflow as "MLflow Tracking"
    participant Tests as "Testing Framework"
    participant Local as "Local API"
    participant CI as "CI/CD Pipeline"
    participant Prod as "Production API"
    
    Dev->>Notebook: Explore data & prototype
    Notebook->>Dev: Refine approach
    
    Dev->>Scripts: Implement in production code
    Scripts->>MLflow: Log experiments
    MLflow->>Dev: Review results
    
    Dev->>Tests: Run tests
    Tests->>Dev: Validate quality
    
    Dev->>Local: Test API locally
    Local->>Dev: Verify functionality
    
    Dev->>CI: Push code changes
    CI->>Scripts: Run training & evaluation
    Scripts->>MLflow: Log production metrics
    CI->>Dev: Report results as PR comments
    
    Dev->>Prod: Merge to main branch
    Prod->>CI: Trigger deployment
```

This workflow enables an iterative development process with a smooth transition from experimentation to production deployment.

Sources: [README.md:393-519]()

## Integration with CI/CD

The development environment integrates with CI/CD pipelines for automated testing and deployment:

1. Create a development branch:
   ```bash
   git checkout -b dev
   ```

2. Make changes to the codebase and commit them:
   ```bash
   git add .
   git commit -m "Description of changes"
   git push origin dev
   ```

3. Open a Pull Request to the `main` branch

4. When the PR is created, GitHub Actions automatically:
   - Runs training and evaluation workflows
   - Posts results as comments on the PR

5. When merged to `main`, the model is automatically deployed to production

This integration enables continuous improvement of models while maintaining production reliability, closing the loop between development and production environments.

Sources: [README.md:482-519]()

## Tools and Utilities

The development environment includes several tools to improve code quality and development workflow:

1. **Pre-commit hooks**: Configured to run formatting and linting checks before each commit
   ```bash
   pre-commit install
   pre-commit autoupdate
   ```

2. **Virtual environment management**: For isolating project dependencies

3. **Jupyter kernel management**: For configuring notebook kernels
   ```bash
   python3 -m ipykernel install --user --name=venv
   ```

4. **Environment variables**: For managing configurations and credentials

These tools help maintain code quality and consistency across the development environment.

Sources: [README.md:529-541]()

---

# Page: Notebooks

# Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/benchmarks.ipynb](notebooks/benchmarks.ipynb)
- [notebooks/clear_cell_nums.py](notebooks/clear_cell_nums.py)
- [notebooks/madewithml.ipynb](notebooks/madewithml.ipynb)

</details>



This page explains the Jupyter notebooks used within the Made With ML project for interactive development and experimentation. Notebooks serve as a critical tool in the ML workflow, allowing data scientists and ML engineers to explore data, prototype models, and visualize results before the code is refactored into production scripts.

For information about tools used to enhance the development environment, see [Tools and Utilities](#4.2).

## Purpose of Notebooks

In the Made With ML project, notebooks serve several key purposes:

1. **Experimentation Environment**: Notebooks provide an interactive environment for data exploration, visualization, and model experimentation
2. **Proof of Concept**: Code is initially developed in notebooks as a proof of concept (PoC) before being refactored into Python scripts for production
3. **Educational Tool**: Notebooks explain ML concepts and workflows through code, markdown, and visualizations
4. **Model Benchmarking**: Specialized notebooks are used to compare performance of different model architectures

## Notebook Integration in Development Workflow

The notebooks integrate with the broader MLOps infrastructure while providing an interactive development environment:

```mermaid
graph TD
    User["User"] --> NB["Jupyter Notebooks"]
    
    subgraph "Development Flow"
        NB -->|"Experiment"| PoC["Proof of Concept"]
        PoC -->|"Refactor"| Scripts["Python Scripts"]
        Scripts -->|"Deploy"| Prod["Production System"]
    end
    
    subgraph "MLOps Infrastructure"
        NB -->|"Distributed Computing"| Ray["Ray Cluster"]
        NB -->|"Experiment Tracking"| MLflow["MLflow Tracking"]
        NB -->|"Data Storage"| Storage["Shared Storage"]
    end
```

Sources: [notebooks/madewithml.ipynb:36-37]()

## Available Notebooks

### madewithml.ipynb

The main notebook contains code for data exploration and initial modeling. It serves as a proof of concept before moving code to production scripts.

```mermaid
graph TD
    subgraph "madewithml.ipynb"
        Setup["Setup"] --> Data["Data Processing"]
        Data --> EDA["Exploratory Data Analysis"]
        
        subgraph "Setup"
            Ray["Ray Initialization"]
            Resources["Cluster Resources"]
            Storage["Storage Configuration"]
        end
        
        subgraph "Data Processing"
            Ingest["Data Ingestion"]
            Split["Train/Val Split"]
            Class["Class Distribution"]
        end
        
        subgraph "EDA"
            Viz["Tag Visualization"]
            Text["Text Analysis"]
        end
    end
```

Structure and content of the notebook:

1. **Setup**:
   - Ray initialization and cluster verification
   - Resource allocation configuration
   - Storage path setup for shared EFS storage

2. **Data Processing**:
   - Loading dataset from CSV
   - Train/validation splitting with stratification
   - Analysis of class distribution

3. **Exploratory Data Analysis (EDA)**:
   - Visualization of tag frequencies
   - Text analysis including word clouds

Sources: [notebooks/madewithml.ipynb:52-166](), [notebooks/madewithml.ipynb:376-598]()

### benchmarks.ipynb

This notebook focuses on benchmarking different models, particularly comparing the BERT-based models used in the main workflow with larger generative AI models.

```mermaid
graph TD
    subgraph "benchmarks.ipynb"
        Setup["Setup"] --> Data["Data Preparation"]
        Data --> Evaluation["Model Evaluation"]
        Evaluation --> Comparison["Model Comparison"]
        
        subgraph "Setup"
            Install["Install Dependencies"]
            API["API Configuration"]
        end
        
        subgraph "Data Preparation"
            Load["Load Datasets"]
            Format["Format for Models"]
        end
        
        subgraph "Evaluation"
            Predict["Make Predictions"]
            Metrics["Calculate Metrics"]
        end
        
        subgraph "Comparison"
            Plot["Visualize Results"]
            Analyze["Compare Performance"]
        end
    end
```

Key components of the benchmarks notebook:

1. **Setup**:
   - Installing required packages
   - Configuring API connections (e.g., OpenAI)

2. **Data Preparation**:
   - Loading the same datasets used in the main workflow
   - Formatting data for different model inputs

3. **Model Evaluation**:
   - Creating utility functions for model interaction
   - Running predictions and handling potential errors
   - Calculating performance metrics

4. **Comparison**:
   - Comparing different models and approaches
   - Visualizing results through plots and tables

Sources: [notebooks/benchmarks.ipynb:61-166](), [notebooks/benchmarks.ipynb:329-599]()

## Notebook Execution Environment

The notebooks run within a Ray-enabled environment that provides distributed computing capabilities. This allows the notebooks to leverage the same infrastructure used in production:

```mermaid
graph TB
    subgraph "Notebook Execution Environment"
        NB["Jupyter Notebook"]
        Ray["Ray Runtime"]
        CPU["CPU Resources"]
        GPU["GPU Resources"]
        Storage["Shared Storage"]
    end
    
    NB -->|"Initialize"| Ray
    Ray -->|"Allocate"| CPU
    Ray -->|"Allocate"| GPU
    NB -->|"Access"| Storage
    
    subgraph "Worker Nodes"
        Worker1["Worker 1"]
        Worker2["Worker 2"]
        WorkerN["Worker N"]
    end
    
    Ray -->|"Distribute Tasks"| Worker1
    Ray -->|"Distribute Tasks"| Worker2
    Ray -->|"Distribute Tasks"| WorkerN
```

Key aspects of the execution environment:

1. **Ray Initialization**:
   - Notebooks initialize Ray at the beginning of execution
   - Available cluster resources are checked and displayed
   - Worker nodes can be configured with specific CPU/GPU allocations

2. **Resource Management**:
   - Notebooks can specify required resources for tasks
   - Worker configuration allows for distributed execution
   - Autoscaling capabilities adjust resources as needed

3. **Storage Integration**:
   - Notebooks access shared storage (EFS) for data and artifacts
   - Paths are configured to align with production environment

Sources: [notebooks/madewithml.ipynb:61-166](), [notebooks/madewithml.ipynb:209-246]()

## Utility Scripts

The repository includes a utility script for managing notebooks in a development workflow:

### clear_cell_nums.py

This Python script clears execution numbers from notebooks before committing to version control, ensuring clean diffs and easier collaboration when working with notebooks in a team environment.

```python
# Key functionality
def clear_execution_numbers(nb_path):
    # Reads notebook
    # Clears execution counts
    # Removes output execution counts
    # Saves cleaned notebook
```

The script can be run against all notebooks in the repository to prepare them for version control.

Sources: [notebooks/clear_cell_nums.py:1-24]()

## Best Practices for Using Notebooks

When working with notebooks in the Made With ML project, consider these best practices:

1. **Version Control Integration**:
   - Use `clear_cell_nums.py` before committing notebooks
   - Avoid committing large outputs that would bloat the repository
   - Consider using notebook extensions that support clean diffs

2. **Code Migration to Production**:
   - Refactor successful notebook experiments into Python scripts
   - Maintain consistency between notebook code and production code
   - Use the same configuration and environment variables in both contexts

3. **Resource Management**:
   - Be mindful of cluster resources when running compute-intensive operations
   - Release resources when they're no longer needed
   - Configure worker resources appropriately for your workload

4. **Documentation**:
   - Use markdown cells to explain the purpose and methodology
   - Document assumptions and decisions
   - Include visualizations to aid understanding

Sources: [notebooks/madewithml.ipynb:196-198](), [notebooks/clear_cell_nums.py:1-24]()

## Notebook to Production Workflow

The Made With ML project follows a workflow where code is initially developed in notebooks and then refactored into production-ready Python scripts:

```mermaid
sequenceDiagram
    participant DS as "Data Scientist"
    participant NB as "Jupyter Notebook"
    participant Git as "Version Control"
    participant Scripts as "Python Scripts"
    participant Prod as "Production System"
    
    DS->>NB: Develop PoC code
    DS->>NB: Experiment and iterate
    DS->>Git: Commit cleaned notebook
    DS->>Scripts: Refactor successful experiments
    Scripts->>Git: Commit production code
    Git->>Prod: Deploy to production
    
    note over NB,Scripts: Same underlying infrastructure (Ray, MLflow)
```

This workflow ensures that:

1. Data scientists can experiment freely in notebooks
2. Successful experiments are transformed into maintainable production code
3. Both environments use the same infrastructure, reducing inconsistencies
4. The entire process is tracked in version control

Sources: [notebooks/madewithml.ipynb:36-37]()

## Summary

Notebooks play a crucial role in the Made With ML development workflow, serving as an experimentation environment before code moves to production. They leverage the same MLOps infrastructure (Ray, MLflow) as the production system while providing the interactive benefits of Jupyter. The provided notebooks demonstrate data exploration, model development, and benchmarking, setting the stage for production-ready ML applications.

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)

</details>



This document describes the development tools, code quality utilities, and automation systems used in the Made With ML codebase. These tools help maintain code quality, ensure consistency, and streamline the development workflow. For information about interactive development environments, see [Notebooks](#4.1).

## Overview of Development Tools

The Made With ML codebase employs several tools to maintain high code quality standards and streamline the development workflow:

```mermaid
flowchart TD
    A["Code Quality Tools"] --> B["Code Formatting"]
    A --> C["Linting"]
    A --> D["Import Sorting"]
    A --> E["Python Upgrading"]
    
    F["Automation Tools"] --> G["Pre-commit Hooks"]
    F --> H["Makefile Tasks"]
    
    I["Version Control"] --> J["Git"]
    I --> K[".gitignore Configuration"]
    
    B --> B1["black"]
    C --> C1["flake8"]
    D --> D1["isort"]
    E --> E1["pyupgrade"]
    
    G --> G1["pre-commit"]
    H --> H1["style target"]
    H --> H2["clean target"]
```

Sources: [.pre-commit-config.yaml](), [Makefile]()

## Code Quality Tools

The project uses several tools to maintain code quality and consistency:

1. **Code Formatting**
   - **Black**: An opinionated code formatter that automatically formats Python code to comply with a consistent style
   
2. **Linting**
   - **Flake8**: A linting tool that checks Python code for style and syntax errors

3. **Import Organization**
   - **isort**: A utility that automatically sorts Python imports alphabetically and separates them into sections

4. **Python Upgrading**
   - **pyupgrade**: A tool that automatically upgrades syntax for newer versions of Python

These tools are configured to run both manually through the Makefile and automatically through pre-commit hooks.

Sources: [Makefile:5-11]()

## Automation Tools

### Makefile

The project includes a Makefile with the following targets:

| Target | Description | Commands |
|--------|-------------|----------|
| `style` | Runs all code quality tools | `black`, `flake8`, `isort`, `pyupgrade` |
| `clean` | Cleans up project files and runs style checks | Clears notebook cell numbers, removes caches and temporary files |

The `clean` target performs the following operations:
- Runs the `style` target
- Clears cell numbers from notebooks
- Removes macOS `.DS_Store` files
- Deletes Python cache files (`__pycache__`, `.pyc`, `.pyo`)
- Removes pytest cache directories
- Removes Jupyter notebook checkpoints
- Deletes coverage files

To run these tasks, you can use:
```
make style    # Format and lint code
make clean    # Run style checks and clean up project files
```

Sources: [Makefile:1-21]()

### Pre-commit Hooks

The project uses pre-commit hooks to automatically check code quality before commits are created:

```mermaid
flowchart TD
    A["Git Commit Process"] --> B["pre-commit Hooks"]
    B --> C["Standard Hooks"]
    B --> D["Custom Hooks"]
    
    C --> C1["trailing-whitespace"]
    C --> C2["end-of-file-fixer"]
    C --> C3["check-merge-conflict"]
    C --> C4["check-yaml"]
    C --> C5["check-added-large-files"]
    
    D --> D1["clean (make clean)"]
    
    B --> E["Pass"]
    B --> F["Fail"]
    
    E --> G["Commit Created"]
    F --> H["Fix Issues"]
    H --> A
```

The pre-commit configuration includes:

1. **Standard hooks**:
   - `trailing-whitespace`: Removes trailing whitespace
   - `end-of-file-fixer`: Ensures files end with a newline
   - `check-merge-conflict`: Checks for files with merge conflict strings
   - `check-yaml`: Validates YAML files
   - `check-added-large-files`: Prevents committing large files (>1000KB, excluding notebooks)

2. **Custom hooks**:
   - `clean`: Runs the `make clean` command to ensure code is formatted and clean

Sources: [.pre-commit-config.yaml:1-24]()

## Version Control Configuration

### .gitignore

The repository includes a comprehensive `.gitignore` file to prevent unnecessary files from being tracked in version control:

```mermaid
flowchart TD
    A[".gitignore Configuration"] --> B["Project-specific Directories"]
    A --> C["IDE Files"]
    A --> D["Python Artifacts"]
    A --> E["Environment Files"]
    A --> F["Test and Documentation"]
    A --> G["OS-specific Files"]
    
    B --> B1["logs/"]
    B --> B2["stores/"]
    B --> B3["mlflow/"]
    B --> B4["results/"]
    B --> B5["workspaces/"]
    
    C --> C1[".vscode/"]
    C --> C2[".idea/"]
    
    D --> D1["__pycache__/"]
    D --> D2["*.py[cod]"]
    D --> D3["build/ dist/"]
    D --> D4["*.egg-info/"]
    
    E --> E1[".env"]
    E --> E2["venv/"]
    
    F --> F1[".coverage"]
    F --> F2[".pytest_cache/"]
    
    G --> G1[".DS_Store"]
```

The `.gitignore` file is organized into sections:

1. **Project-specific directories**: `logs/`, `stores/`, `mlflow/`, `results/`, `workspaces/`, `efs/`
2. **IDE-specific files**: VSCode (`.vscode/`) and JetBrains (`.idea`)
3. **Python artifacts**: Compiled files, distribution packages, cache files
4. **Environment files**: Virtual environment directories and environment variables
5. **Testing artifacts**: Coverage reports and test caches
6. **Documentation**: Build directories for generated docs
7. **OS-specific files**: `.DS_Store` for macOS

Sources: [.gitignore:1-112]()

## Notebook Utilities

The project includes a utility script for notebooks:

- **Notebook Cell Number Clearing**: `notebooks/clear_cell_nums.py` is used to clear cell execution numbers from Jupyter notebooks, making version control diffs cleaner and more meaningful.

This script is automatically run as part of the `clean` target in the Makefile.

Sources: [Makefile:16]()

## Code Quality Workflow Integration

The following diagram shows how these tools integrate into the development workflow:

```mermaid
flowchart LR
    A["Developer"] --> B["Write/Edit Code"]
    B --> C["Manual Quality Check"]
    B --> D["Commit Changes"]
    
    C --> C1["make style"]
    C --> C2["make clean"]
    
    D --> D1["pre-commit Hooks"]
    
    D1 --> D2{"Checks Pass?"}
    D2 -->|"Yes"| E["Code Committed"]
    D2 -->|"No"| F["Automatic Fixes Applied"]
    F --> G["Review Changes"]
    G --> D
    
    E --> H["Push to Repository"]
    H --> I["GitHub Actions"]
    I --> J["CI Workflows"]
```

Sources: [.pre-commit-config.yaml](), [Makefile]()

## Setting Up Development Tools

To set up the development tools for this project:

1. **Install pre-commit**:
   ```
   pip install pre-commit
   pre-commit install
   ```

2. **Install required dependencies**:
   ```
   pip install black flake8 isort pyupgrade
   ```

3. **Run code quality checks manually**:
   ```
   make style    # Format and lint code
   make clean    # Clean up project files
   ```

The pre-commit hooks will automatically run before each commit, ensuring that code quality standards are maintained throughout development.

Sources: [.pre-commit-config.yaml](), [Makefile]()

## Relationship to CI/CD Workflows

The local development tools work in conjunction with CI/CD workflows. While the local tools enforce code quality during development, the CI/CD workflows (GitHub Actions) verify these standards across the entire codebase and run more extensive tests.

For more information about CI/CD workflows, see [CI/CD Workflows](#3.3).

---

# Page: Architecture and Design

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [madewithml/config.py](madewithml/config.py)
- [madewithml/models.py](madewithml/models.py)
- [madewithml/predict.py](madewithml/predict.py)
- [madewithml/serve.py](madewithml/serve.py)

</details>



This page provides a detailed overview of the core components in the Made With ML system and how they interact with each other. We'll examine the fundamental building blocks that enable the machine learning workflow from model definition to prediction and serving. For information about the MLOps infrastructure that supports these components, see [MLOps Infrastructure](#5.2).

## Component Overview

The Made With ML system is built around several key components that work together to create a complete machine learning workflow. These components handle everything from configuration management to model definition, prediction, and serving.

```mermaid
graph TD
    subgraph "Core Components"
        A["config.py<br>System Configuration"] --> B["models.py<br>Model Architecture"]
        A --> C["predict.py<br>Prediction System"]
        A --> D["serve.py<br>Serving System"]
        B --> C
        C --> D
    end
    
    subgraph "External Dependencies"
        E["MLflow<br>Experiment Tracking"]
        F["Ray<br>Distributed Computing"]
        G["FastAPI<br>API Framework"]
        H["PyTorch<br>ML Framework"]
    end
    
    A --> E
    C --> E
    C --> F
    D --> E
    D --> F
    D --> G
    B --> H
```

Sources: [madewithml/config.py](), [madewithml/models.py](), [madewithml/predict.py](), [madewithml/serve.py]()

## Configuration System

The configuration system serves as the foundation for all other components, providing directory setup, MLflow configuration, and logging functionality.

```mermaid
graph TD
    subgraph "config.py Components"
        A["ROOT_DIR<br>Project Root"] --> B["LOGS_DIR<br>Logging Directory"]
        A --> C["EFS_DIR<br>Shared Storage"]
        C --> D["MODEL_REGISTRY<br>MLflow Registry"]
        D --> E["MLFLOW_TRACKING_URI<br>MLflow Configuration"]
        F["logging_config<br>Logging Configuration"] --> G["logger<br>System Logger"]
        H["STOPWORDS<br>Text Processing Constants"]
    end
```

Key components of the configuration system include:

1. **Directory Configuration**:
   - `ROOT_DIR`: The project root directory
   - `LOGS_DIR`: Directory for storing log files
   - `EFS_DIR`: Shared storage directory (either on EFS or locally)

2. **MLflow Configuration**:
   - `MODEL_REGISTRY`: Directory for the MLflow model registry
   - `MLFLOW_TRACKING_URI`: URI for MLflow tracking

3. **Logging Setup**:
   - Configures console, info, and error handlers
   - Sets up rotating file handlers for logs
   - Creates a global logger instance

4. **Constants**:
   - `STOPWORDS`: List of common stopwords for text processing

Sources: [madewithml/config.py:9-67]()

## Model Architecture

The model architecture is defined in the `FinetunedLLM` class, which provides a framework for fine-tuning language models for specific classification tasks.

```mermaid
classDiagram
    class FinetunedLLM {
        +llm
        +dropout_p
        +embedding_dim
        +num_classes
        +dropout
        +fc1
        +forward(batch)
        +predict(batch)
        +predict_proba(batch)
        +save(dp)
        +load(args_fp, state_dict_fp)
    }
    
    class nn.Module {
        +forward()
    }
    
    FinetunedLLM --|> nn.Module : Inherits
```

The `FinetunedLLM` class:

1. **Initialization**:
   - Takes a pre-trained language model, dropout probability, embedding dimension, and number of classes
   - Sets up dropout layer and final classification layer

2. **Forward Pass**:
   - Processes input IDs and attention masks through the language model
   - Applies dropout and classification layer to produce logits

3. **Prediction Methods**:
   - `predict`: Returns class predictions (argmax of logits)
   - `predict_proba`: Returns class probabilities (softmax of logits)

4. **Serialization**:
   - `save`: Saves model arguments and state dictionary
   - `load`: Class method to load a saved model

The model uses the SciBERT variant (`allenai/scibert_scivocab_uncased`) as the base language model, which is particularly suited for scientific and technical text classification.

Sources: [madewithml/models.py:11-59]()

## Prediction System

The prediction system provides the interface for making predictions with trained models, handling the transformation of input data and formatting of prediction results.

```mermaid
graph TD
    subgraph "predict.py Components"
        A["TorchPredictor<br>Prediction Interface"] --> B["__call__<br>Basic Prediction"]
        A --> C["predict_proba<br>Probabilistic Prediction"]
        A --> D["from_checkpoint<br>Load from Checkpoint"]
        E["decode<br>Index to Label"] --> F["format_prob<br>Format Probabilities"]
        G["predict_proba<br>Dataset Prediction"] --> H["get_best_run_id<br>Get Best MLflow Run"]
        H --> I["get_best_checkpoint<br>Get Best Checkpoint"]
        I --> J["predict<br>CLI Prediction"]
    end
    
    K["MLflow<br>Model Registry"] --> I
    L["Ray Dataset<br>Data Processing"] --> G
```

Key components of the prediction system include:

1. **TorchPredictor Class**:
   - Wraps a model and preprocessor for prediction
   - Provides methods for basic prediction and probabilistic prediction
   - Includes a factory method to create an instance from a checkpoint

2. **Utility Functions**:
   - `decode`: Converts numerical indices to class labels
   - `format_prob`: Formats probabilities as a dictionary mapping class labels to probabilities
   - `get_best_run_id`: Retrieves the best run ID from MLflow based on a metric
   - `get_best_checkpoint`: Gets the best checkpoint from a specific run

3. **Prediction Functions**:
   - `predict_proba`: Predicts probabilities for a Ray dataset
   - `predict`: CLI function for predicting a single sample

The prediction system bridges the gap between trained models and practical applications, making it easy to load models and make predictions.

Sources: [madewithml/predict.py:23-160]()

## Serving System

The serving system provides a production-ready API for serving model predictions using FastAPI and Ray Serve.

```mermaid
graph TD
    subgraph "serve.py Components"
        A["FastAPI<br>Web Framework"] --> B["ModelDeployment<br>Ray Serve Deployment"]
        B --> C["_index<br>Health Check Endpoint"]
        B --> D["_run_id<br>Run ID Endpoint"]
        B --> E["_evaluate<br>Evaluation Endpoint"]
        B --> F["_predict<br>Prediction Endpoint"]
    end
    
    G["Ray Serve<br>Deployment Framework"] --> B
    H["predict.TorchPredictor<br>Prediction Interface"] --> F
    I["evaluate<br>Evaluation Module"] --> E
```

Key components of the serving system include:

1. **FastAPI Application**:
   - Defines the API with title, description, and version
   - Provides the web framework for the serving system

2. **ModelDeployment Class**:
   - Decorated with Ray Serve deployment annotations
   - Initializes with a run ID and prediction threshold
   - Loads the model and predictor during initialization

3. **API Endpoints**:
   - `/`: Health check endpoint
   - `/run_id/`: Returns the current run ID
   - `/evaluate/`: Evaluates the model on a provided dataset
   - `/predict/`: Makes predictions for provided title and description

4. **Threshold-Based Logic**:
   - Applies a threshold to the prediction probabilities
   - Assigns the "other" class if the predicted probability is below the threshold

The serving system makes the trained models available as a robust, scalable API service that can be deployed in production environments.

Sources: [madewithml/serve.py:14-67]()

## Component Interactions

The core components interact in specific ways during different phases of the machine learning workflow.

### Training to Serving Flow

```mermaid
sequenceDiagram
    participant Config as "config.py"
    participant Model as "models.py (FinetunedLLM)"
    participant MLflow as "MLflow Registry"
    participant Predictor as "predict.py (TorchPredictor)"
    participant API as "serve.py (ModelDeployment)"
    participant User as "End User"
    
    Config->>MLflow: Configure tracking URI
    Model->>MLflow: Save model checkpoint
    MLflow-->>Predictor: Load best checkpoint
    Predictor->>Model: Initialize with loaded model
    API->>Predictor: Create predictor from checkpoint
    User->>API: Request prediction
    API->>Predictor: Forward request
    Predictor->>Model: Call predict_proba
    Model-->>Predictor: Return probabilities
    Predictor-->>API: Return formatted results
    API-->>User: Return prediction response
```

Sources: [madewithml/config.py:20-24](), [madewithml/models.py:42-59](), [madewithml/predict.py:69-74](), [madewithml/serve.py:25-32]()

### Prediction Data Flow

```mermaid
graph TD
    subgraph "Input Processing"
        A["User Input<br>title/description"] --> B["Ray Dataset<br>from_items"]
        B --> C["CustomPreprocessor<br>transform"]
        C --> D["TorchPredictor<br>predict_proba"]
    end
    
    subgraph "Model Processing"
        D --> E["FinetunedLLM<br>forward"]
        E --> F["FinetunedLLM<br>predict_proba"]
        F --> G["Format Results<br>format_prob"]
    end
    
    subgraph "Threshold Logic"
        G --> H["Apply Threshold<br>prob < threshold?"]
        H -->|"Yes"| I["Set prediction<br>to 'other'"]
        H -->|"No"| J["Keep original<br>prediction"]
        I --> K["Final Results"]
        J --> K
    end
    
    K --> L["JSON Response<br>to User"]
```

Sources: [madewithml/predict.py:52-64](), [madewithml/predict.py:77-98](), [madewithml/serve.py:54-67]()

## Code to Component Mapping

To help navigate the codebase, here's a mapping between key functionality and the corresponding code files and classes:

| Functionality | Code File | Class/Function | Description |
|--------------|-----------|----------------|-------------|
| Configuration | config.py | N/A | System-wide configuration, MLflow setup, logging |
| Model Architecture | models.py | FinetunedLLM | Fine-tuned language model for classification |
| Model Prediction | predict.py | TorchPredictor | Interface for making predictions with a model |
| Probability Formatting | predict.py | format_prob | Formats probabilities as class-to-prob dictionary |
| Best Run Selection | predict.py | get_best_run_id | Gets the best run from MLflow based on metrics |
| Checkpoint Loading | predict.py | get_best_checkpoint | Loads the best checkpoint from a run |
| API Definition | serve.py | app (FastAPI) | FastAPI application definition |
| Model Deployment | serve.py | ModelDeployment | Ray Serve deployment for model serving |
| Health Check Endpoint | serve.py | _index | API endpoint for health check |
| Prediction Endpoint | serve.py | _predict | API endpoint for making predictions |
| Evaluation Endpoint | serve.py | _evaluate | API endpoint for model evaluation |

Sources: [madewithml/config.py](), [madewithml/models.py](), [madewithml/predict.py](), [madewithml/serve.py]()

## Integration with MLOps Infrastructure

The core components interact with the MLOps infrastructure (detailed in [MLOps Infrastructure](#5.2)) in several ways:

1. **MLflow Integration**:
   - Configuration system sets up the MLflow tracking URI
   - Prediction system retrieves models and checkpoints from MLflow
   - Serving system uses MLflow to load trained models

2. **Ray Integration**:
   - Prediction system uses Ray datasets for data processing
   - Serving system uses Ray Serve for model deployment
   - Both systems leverage Ray for distributed computing

3. **FastAPI Integration**:
   - Serving system uses FastAPI to define the API
   - Provides easy-to-use endpoints for model interaction

By leveraging these integrations, the core components form a cohesive system that supports the complete machine learning lifecycle from model definition to deployment.

Sources: [madewithml/config.py:20-24](), [madewithml/predict.py:7-11](), [madewithml/serve.py:6-12]()

---

# Page: MLOps Infrastructure

# MLOps Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deploy/cluster_compute.yaml](deploy/cluster_compute.yaml)
- [deploy/cluster_env.yaml](deploy/cluster_env.yaml)
- [deploy/jobs/workloads.sh](deploy/jobs/workloads.sh)
- [deploy/jobs/workloads.yaml](deploy/jobs/workloads.yaml)
- [deploy/services/serve_model.yaml](deploy/services/serve_model.yaml)

</details>



This page documents the MLOps infrastructure used in the Made With ML project for experiment tracking, distributed computing, model registry, and deployment. It provides a technical overview of how these components work together to enable efficient machine learning workflows. For information about the core ML components and their interactions, see [Core Components](#5.1).

## Overview

The MLOps infrastructure consists of four main components:

1. **MLflow Tracking** - Manages experiment tracking and model registry
2. **Ray Distributed Computing** - Enables distributed training and evaluation
3. **S3 Storage** - Stores models, artifacts, and results
4. **Anyscale Deployment** - Provides production environments for serving models

These components work together to support the complete ML lifecycle from experimentation to production.

```mermaid
flowchart TD
    subgraph "MLOps Infrastructure"
        MLflow["MLflow Tracking"]
        Ray["Ray Distributed Computing"]
        S3["S3 Storage"]
        Anyscale["Anyscale Deployment"]
    end
    
    subgraph "ML Workflow"
        DataProcessing["Data Processing"]
        Training["Model Training"]
        Evaluation["Model Evaluation"]
        Prediction["Prediction"]
        Serving["Model Serving"]
    end

    DataProcessing --> Training
    Training --> Evaluation
    Evaluation --> Prediction
    Prediction --> Serving
    
    Training --> MLflow
    Evaluation --> MLflow
    MLflow --> Prediction
    
    Training --> Ray
    Evaluation --> Ray
    Serving --> Anyscale
    
    MLflow --> S3
    Ray --> S3
    Anyscale --> S3
```

Sources: [README.md:394-402]()

## MLflow Tracking

MLflow is used for tracking experiments, logging metrics, and storing model artifacts. It provides a central repository for all model experiments, making it easier to compare different runs and select the best models for deployment.

### Architecture

```mermaid
flowchart LR
    subgraph "ML Pipeline"
        TrainPy["train.py"]
        EvalPy["evaluate.py"]
        PredictPy["predict.py"]
    end
    
    subgraph "MLflow"
        Tracking["MLflow Tracking Server"]
        ModelRegistry["Model Registry"]
        ArtifactStore["Artifact Store"]
    end
    
    TrainPy --"log_metrics()\nlog_params()\nlog_artifacts()"-> Tracking
    EvalPy --"log_metrics()"-> Tracking
    Tracking --> ModelRegistry
    Tracking --> ArtifactStore
    PredictPy --"load_model(run_id)"-> ModelRegistry
    
    S3["S3 Storage\n(MODEL_REGISTRY)"] <--> ArtifactStore
    S3 <--> ModelRegistry
```

Sources: [README.md:240-266]()

### Usage

MLflow is configured to store experiments in a local directory defined by `config.MODEL_REGISTRY`. In a production setting, this would typically be a central location accessible to all team members.

To start the MLflow server:

```bash
export MODEL_REGISTRY=$(python -c "from madewithml import config; print(config.MODEL_REGISTRY)")
mlflow server -h 0.0.0.0 -p 8080 --backend-store-uri $MODEL_REGISTRY
```

The server can be accessed via a web UI at `http://localhost:8080/` for local deployments or via a public URL for Anyscale Workspaces.

Sources: [README.md:240-266]()

## Ray Distributed Computing

Ray is used to distribute machine learning workloads across multiple workers, enabling parallel processing of training, evaluation, and hyperparameter tuning tasks.

### Architecture

```mermaid
flowchart TD
    subgraph "Ray Cluster"
        HeadNode["Head Node\n(g5.4xlarge)"]
        
        subgraph "Worker Nodes"
            Worker1["GPU Worker 1\n(g5.4xlarge)"]
            Worker2["GPU Worker 2\n(g5.4xlarge)"]
        end
        
        HeadNode <--> Worker1
        HeadNode <--> Worker2
    end
    
    subgraph "ML Workloads"
        TrainTask["train.py\n(ray.tune.run)"]
        EvalTask["evaluate.py\n(ray.data.read_csv)"]
        TuneTask["tune.py\n(ray.tune.Tuner)"]
    end
    
    TrainTask --> HeadNode
    EvalTask --> HeadNode
    TuneTask --> HeadNode
    
    subgraph "Configuration"
        ClusterEnv["cluster_env.yaml"]
        ClusterCompute["cluster_compute.yaml"]
    end
    
    ClusterEnv --> HeadNode
    ClusterCompute --> HeadNode
```

Sources: [deploy/cluster_compute.yaml:1-23](), [README.md:204-218]()

### Cluster Configuration

The Ray cluster is configured using two main files:

1. **Environment Configuration** (`cluster_env.yaml`) - Defines the software environment including the base Docker image and Python dependencies.

2. **Compute Configuration** (`cluster_compute.yaml`) - Defines the hardware resources including instance types and scaling options.

#### Environment Configuration

```
base_image: anyscale/ray:2.7.0optimized-py310-cu118
```

This configuration uses a pre-built Docker image with Ray 2.7.0, Python 3.10, and CUDA 11.8 for GPU support.

Sources: [deploy/cluster_env.yaml:1-13]()

#### Compute Configuration

```
cloud: education-us-west-2
region: us-west-2
head_node_type:
  name: head_node_type
  instance_type: g5.4xlarge
worker_node_types:
- name: gpu_worker
  instance_type: g5.4xlarge
  min_workers: 1
  max_workers: 1
```

This configuration specifies:
- AWS us-west-2 region for deployment
- g5.4xlarge instances for both head and worker nodes (with NVIDIA GPUs)
- Fixed worker count (1 min, 1 max)

Sources: [deploy/cluster_compute.yaml:1-23]()

## Storage Infrastructure

S3 is used to store models, artifacts, and results from training and evaluation runs. It serves as a persistence layer for the MLflow model registry and for sharing data between jobs and services.

### Architecture

```mermaid
flowchart TD
    subgraph "S3 Storage"
        S3Bucket["s3://madewithml/"]
        
        subgraph "User-specific Directories"
            MLflow["mlflow/\n(Model Registry)"]
            Results["results/\n(Training & Evaluation Results)"]
            Jobs["jobs/\n(Job Code Uploads)"]
            Services["services/\n(Service Code Uploads)"]
        end
        
        S3Bucket --> MLflow
        S3Bucket --> Results
        S3Bucket --> Jobs
        S3Bucket --> Services
    end
    
    subgraph "Workflows"
        TrainingWorkflow["Training\n(workloads.sh)"]
        ServingWorkflow["Serving\n(serve_model.yaml)"]
    end
    
    TrainingWorkflow --"Upload Models\nand Results"--> MLflow
    TrainingWorkflow --"Upload Results"--> Results
    ServingWorkflow --"Load Models"--> MLflow
```

Sources: [deploy/jobs/workloads.sh:51-53](), [deploy/jobs/workloads.yaml:6-7](), [deploy/services/serve_model.yaml:8-9]()

### Bucket Structure

The S3 bucket is organized by GitHub username to maintain separation between different users:

```
s3://madewithml/
├── {GITHUB_USERNAME}/
│   ├── mlflow/
│   │   └── ... (MLflow model registry files)
│   ├── results/
│   │   ├── training_results.json
│   │   ├── evaluation_results.json
│   │   ├── run_id.txt
│   │   └── ... (test results)
│   ├── jobs/
│   │   └── ... (uploaded code for jobs)
│   └── services/
│       └── ... (uploaded code for services)
```

This organization allows multiple users to share the same S3 bucket without conflicts.

Sources: [deploy/jobs/workloads.sh:51-53](), [deploy/jobs/workloads.yaml:6-9]()

## Anyscale Deployment

Anyscale is used to deploy and manage Ray clusters for both batch jobs (training, evaluation) and services (model serving).

### Architecture

```mermaid
flowchart TD
    subgraph "Anyscale Platform"
        Jobs["Anyscale Jobs"]
        Services["Anyscale Services"]
        
        subgraph "Configuration"
            ClusterEnv["cluster_env.yaml"]
            ClusterCompute["cluster_compute.yaml"]
        end
        
        subgraph "Job Definitions"
            WorkloadsYaml["workloads.yaml"]
            WorkloadsSh["workloads.sh"]
        end
        
        subgraph "Service Definitions"
            ServeModelYaml["serve_model.yaml"]
        end
    end
    
    ClusterEnv --> Jobs
    ClusterCompute --> Jobs
    WorkloadsYaml --> Jobs
    WorkloadsSh --> Jobs
    
    ClusterEnv --> Services
    ClusterCompute --> Services
    ServeModelYaml --> Services
    
    Jobs --> S3["S3 Storage"]
    Services --> S3
    
    subgraph "CI/CD"
        GitHubActions["GitHub Actions"]
    end
    
    GitHubActions --"Trigger Jobs"--> Jobs
    GitHubActions --"Deploy Services"--> Services
```

Sources: [README.md:412-478]()

### Anyscale Jobs

Anyscale Jobs are used to run batch processing tasks such as training, evaluation, and testing. They are configured using YAML files that specify the environment, compute resources, and entry point.

Key components of a job definition:

```yaml
name: workloads
project_id: prj_wn6el5cu9dqwktk6t4cv54x8zh
cluster_env: madewithml-cluster-env
compute_config: madewithml-cluster-compute
runtime_env:
  working_dir: .
  upload_path: s3://madewithml/{GITHUB_USERNAME}/jobs
  env_vars:
    GITHUB_USERNAME: {GITHUB_USERNAME}
entrypoint: bash deploy/jobs/workloads.sh
```

This configuration:
- Uses the specified cluster environment and compute configuration
- Uploads the working directory to S3
- Sets environment variables
- Executes `workloads.sh` as the entry point

The entry point script (`workloads.sh`) runs the machine learning workloads:
1. Test data validation
2. Test code functionality
3. Train the model
4. Evaluate the model
5. Test model functionality
6. Save results to S3

Sources: [deploy/jobs/workloads.yaml:1-11](), [deploy/jobs/workloads.sh:1-54]()

### Anyscale Services

Anyscale Services are used to deploy models as API endpoints for real-time inference. They are configured similarly to jobs but with an import path instead of an entry point.

Key components of a service definition:

```yaml
name: madewithml
project_id: prj_wn6el5cu9dqwktk6t4cv54x8zh
cluster_env: madewithml-cluster-env
compute_config: madewithml-cluster-compute
ray_serve_config:
  import_path: deploy.services.serve_model:entrypoint
  runtime_env:
    working_dir: .
    upload_path: s3://madewithml/{GITHUB_USERNAME}/services
    env_vars:
      GITHUB_USERNAME: {GITHUB_USERNAME}
rollout_strategy: ROLLOUT
```

This configuration:
- Uses the specified cluster environment and compute configuration
- Imports `entrypoint` from `deploy.services.serve_model`
- Uploads the working directory to S3
- Uses the `ROLLOUT` strategy for updates (as opposed to `IN_PLACE`)

Sources: [deploy/services/serve_model.yaml:1-13](), [README.md:449-478]()

## CI/CD Integration

The MLOps infrastructure is integrated with CI/CD workflows via GitHub Actions to automate training, evaluation, and deployment.

```mermaid
sequenceDiagram
    actor Developer
    participant GitHub as GitHub Repository
    participant Actions as GitHub Actions
    participant Jobs as Anyscale Jobs
    participant Services as Anyscale Services
    participant S3 as S3 Storage
    
    Developer->>GitHub: Push code to dev branch
    GitHub->>Actions: Trigger workflow on PR
    Actions->>Jobs: Submit training job
    Jobs->>S3: Store model & results
    Actions->>GitHub: Post results as PR comment
    
    Developer->>GitHub: Merge PR to main
    GitHub->>Actions: Trigger deploy workflow
    Actions->>Services: Deploy model service
    Services->>S3: Load model from registry
```

This workflow:
1. Runs ML workloads automatically when a PR is created
2. Posts results as comments on the PR
3. Deploys the model service when changes are merged to main

The workflow automates the complete MLOps lifecycle from development to production, enabling continuous integration and delivery of machine learning models.

Sources: [README.md:482-527]()

## Summary

The MLOps infrastructure in the Made With ML project provides a comprehensive foundation for developing, training, evaluating, and deploying machine learning models. It leverages modern tools and practices to enable scalable, reproducible, and automated ML workflows.

| Component | Function | Key Features |
|-----------|----------|--------------|
| MLflow | Experiment tracking & model registry | Metrics logging, artifact storage, model versioning |
| Ray | Distributed computing | Parallel training, distributed evaluation, hyperparameter tuning |
| S3 | Storage | Central storage for models, results, and code |
| Anyscale | Deployment | Managed Ray clusters, jobs, and services |

This infrastructure supports both local development and cloud-based production deployment, with a smooth transition between the two environments.

Sources: [README.md:394-527]()