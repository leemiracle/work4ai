<!-- source: DeepWiki mcp.deepwiki.com · repo GokuMohandas/Made-With-ML · page 4 Development Environment · fetched 2026-11-19 -->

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

