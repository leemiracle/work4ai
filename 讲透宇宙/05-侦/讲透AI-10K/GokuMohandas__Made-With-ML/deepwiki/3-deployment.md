<!-- source: DeepWiki mcp.deepwiki.com · repo GokuMohandas/Made-With-ML · page 3 Deployment · fetched 2026-11-19 -->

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

