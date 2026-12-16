<!-- source: DeepWiki mcp.deepwiki.com · repo LAION-AI/Open-Assistant · page 6 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-frontend.yaml](.github/workflows/build-frontend.yaml)
- [.github/workflows/deploy-to-node.yaml](.github/workflows/deploy-to-node.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [ansible/.gitignore](ansible/.gitignore)
- [ansible/deploy-to-node.yaml](ansible/deploy-to-node.yaml)
- [ansible/inference/deploy-server.yaml](ansible/inference/deploy-server.yaml)
- [ansible/inference/deploy-worker.yaml](ansible/inference/deploy-worker.yaml)
- [ansible/inference/redis.conf](ansible/inference/redis.conf)
- [ansible/inference/test.inventory.ini](ansible/inference/test.inventory.ini)
- [docker/inference/Dockerfile.server](docker/inference/Dockerfile.server)
- [docker/inference/Dockerfile.worker-full](docker/inference/Dockerfile.worker-full)
- [inference/server/server_main.sh](inference/server/server_main.sh)
- [inference/worker/download_model.py](inference/worker/download_model.py)
- [inference/worker/run_worker_container.sh](inference/worker/run_worker_container.sh)
- [inference/worker/worker_full_main.sh](inference/worker/worker_full_main.sh)
- [website/src/flags.ts](website/src/flags.ts)

</details>



This page documents the deployment system for Open Assistant, which manages how all the components of the project are packaged, configured, and deployed to different environments. The deployment system uses Ansible playbooks, Docker containers, and GitHub Actions for continuous integration and deployment (CI/CD).

For information about setting up development and production environments, see [Environment Setup](#6.3).

## Deployment Architecture Overview

The Open Assistant deployment system follows a modern containerized architecture pattern with automated CI/CD pipelines. All components are packaged as Docker containers and deployed using Ansible playbooks, which are triggered either manually or via GitHub Actions workflows.

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        GithubRepo["GitHub Repository"] --> GithubActions["GitHub Actions"]
        GithubActions --> BuildImages["Build Docker Images"]
        GithubActions --> DeployWorkflow["Deploy to Node Workflow"]
    end
    
    DeployWorkflow --> AnsiblePlaybooks["Ansible Playbooks"]
    
    subgraph "Deployment System"
        AnsiblePlaybooks --> CoreDeploy["Core System Playbook"]
        AnsiblePlaybooks --> InferenceDeploy["Inference System Playbook"]
        
        CoreDeploy --> DockerCore["Docker Compose"]
        InferenceDeploy --> DockerInference["Docker Compose"]
    end
    
    subgraph "Hosted Services"
        DockerCore --> WebContainer["Web Frontend Container"]
        DockerCore --> BackendContainer["Backend API Container"]
        DockerCore --> CeleryContainer["Celery Workers Container"]
        DockerCore --> PostgresDB["PostgreSQL Databases"]
        DockerCore --> RedisCache["Redis Cache"]
        
        DockerInference --> InferenceServer["Inference Server Container"]
        DockerInference --> InferenceWorker["Inference Worker Container"]
        DockerInference --> InferenceRedis["Inference Redis Cache"]
        DockerInference --> InferencePostgres["Inference PostgreSQL"]
    end
```

Sources: [.github/workflows/deploy-to-node.yaml:1-154](), [ansible/deploy-to-node.yaml:1-298](), [ansible/inference/deploy-server.yaml:1-169]()

## CI/CD Pipeline

The CI/CD pipeline is implemented using GitHub Actions and consists of several key workflows:

### Release Workflow

The main entry point for the deployment process is the release workflow, which triggers on pushes to the main branch or when a release is created:

```mermaid
flowchart TD
    subgraph "Release Workflow"
        Trigger["Push to main/Release"] --> PreCommit["Pre-commit Checks"]
        PreCommit --> BuildBackend["Build Backend Image"]
        PreCommit --> BuildWebFrontend["Build Web Frontend Image"]
        PreCommit --> BuildInferenceServer["Build Inference Server Image"]
        PreCommit --> BuildWorkers["Build Worker Images"]
        
        BuildBackend --> DeployToNode["Deploy to Node"]
        BuildWebFrontend --> DeployToNode
        BuildInferenceServer --> DeployToNode
        BuildWorkers --> DeployToNode
    end
    
    subgraph "Environment Selection"
        DeployToNode --> |"Push to main"| DevEnvironment["Development Environment"]
        DeployToNode --> |"Release created"| StagingEnvironment["Staging Environment"]
    end
```

The workflow builds multiple Docker images for different components:
- `oasst-backend` - Backend API service
- `oasst-backend-worker` - Background worker for backend
- `oasst-web` - Web frontend
- `oasst-inference-server` - Inference API server
- `oasst-inference-worker-*` - Various worker images for different model serving needs

Sources: [.github/workflows/release.yaml:1-104](), [.github/workflows/build-frontend.yaml:1-30]()

### Deploy to Node Workflow

This workflow handles the actual deployment to target environments:

```mermaid
flowchart TD
    DeployWorkflow["deploy-to-node Workflow"] --> SetEnvironment["Set Environment Variables"]
    SetEnvironment --> RunCorePlaybook["Run Core Deployment Playbook"]
    RunCorePlaybook --> RunInferencePlaybook["Run Inference Deployment Playbook"]
    
    RunCorePlaybook --> |"Uses Ansible"| CorePlaybook["deploy-to-node.yaml"]
    RunInferencePlaybook --> |"Uses Ansible"| InferencePlaybook["inference/deploy-server.yaml"]
```

The workflow uses environment-specific secrets and variables to configure the deployment, including:
- API keys and credentials
- Database connection parameters
- Service URLs and ports
- Feature flags and configuration options

Sources: [.github/workflows/deploy-to-node.yaml:1-154]()

## Core System Deployment

The core system deployment is managed by the main Ansible playbook:

```mermaid
flowchart TD
    DeployPlaybook["deploy-to-node.yaml"] --> CreateNetwork["Create Docker Network"]
    CreateNetwork --> SetupRedis["Set up Redis Cache"]
    SetupRedis --> CreateVolumes["Create PostgreSQL Volumes"]
    CreateVolumes --> SetupPostgres["Set up PostgreSQL Containers"]
    SetupPostgres --> RunBackend["Deploy Backend API"]
    RunBackend --> SetupCelery["Setup Celery Worker"]
    SetupCelery --> SetupCeleryBeat["Setup Celery Beat"]
    SetupCeleryBeat --> RunWebFrontend["Deploy Web Frontend"]
    
    SetupRedis --> RedisContainer["oasst-{stack_name}-redis"]
    SetupPostgres --> PostgresBackend["oasst-{stack_name}-postgres-backend"]
    SetupPostgres --> PostgresWeb["oasst-{stack_name}-postgres-web"]
    RunBackend --> BackendContainer["oasst-{stack_name}-backend"]
    SetupCelery --> CeleryContainer["oasst-{stack_name}-celery-worker"]
    SetupCeleryBeat --> BeatContainer["oasst-{stack_name}-celery-worker-beat"]
    RunWebFrontend --> WebContainer["oasst-{stack_name}-web"]
```

The playbook performs the following steps:

1. Creates a Docker network named `oasst-{stack_name}`
2. Sets up Redis for caching and message queuing
3. Creates PostgreSQL volumes for data persistence (separate for backend and web)
4. Deploys the backend API container with environment-specific configuration
5. Sets up Celery workers and scheduler for background tasks
6. Deploys the web frontend container

All components are configured with appropriate environment variables and connected to the shared Docker network.

Sources: [ansible/deploy-to-node.yaml:1-298]()

## Inference System Deployment

The inference system deployment is handled by a separate Ansible playbook:

```mermaid
flowchart TD
    InferencePlaybook["inference/deploy-server.yaml"] --> CreateNetwork["Create Docker Network"]
    CreateNetwork --> SetupRedis["Set up Inference Redis"]
    SetupRedis --> CreateVolume["Create PostgreSQL Volume"]
    CreateVolume --> SetupPostgres["Set up PostgreSQL Container"]
    SetupPostgres --> DeployServer["Deploy Inference Server"]
    
    SetupRedis --> RedisContainer["oasst-inference-{stack_name}-redis"]
    SetupPostgres --> PostgresContainer["oasst-inference-{stack_name}-postgres"]
    DeployServer --> ServerContainer["oasst-inference-{stack_name}-server"]
```

The inference playbook:

1. Reuses the same Docker network as the core system (`oasst-{stack_name}`)
2. Sets up a dedicated Redis instance for inference tasks
3. Creates a PostgreSQL volume and container for inference data
4. Deploys the inference server container with appropriate configuration

The inference server is responsible for managing model inference requests and distributing tasks to worker nodes.

Sources: [ansible/inference/deploy-server.yaml:1-169]()

## Worker Deployment

Worker nodes handle the actual model execution and can be deployed in several ways:

### Container-based Worker Deployment

Workers can be deployed as Docker containers using either Ansible or a shell script:

```mermaid
flowchart TD
    DeployWorker["Worker Deployment"] --> AnsibleMethod["Via Ansible Playbook"]
    DeployWorker --> ScriptMethod["Via Shell Script"]
    
    AnsibleMethod --> WorkerPlaybook["inference/deploy-worker.yaml"]
    ScriptMethod --> RunScript["run_worker_container.sh"]
    
    WorkerPlaybook --> WorkerContainer1["Worker Container"]
    RunScript --> WorkerContainer2["Worker Container"]
    
    subgraph "Worker Types"
        WorkerFull["Full Worker"]
        WorkerHF["HuggingFace Worker"]
        WorkerStandalone["Standalone Worker"]
    end
```

Workers connect to the inference server via WebSockets and process inference requests. Multiple worker types are available:

- **Full Worker**: Includes an integrated text-generation-inference server
- **HuggingFace Worker**: Optimized for Hugging Face models
- **Standalone Worker**: Connects to an external model server

Sources: [ansible/inference/deploy-worker.yaml:1-40](), [inference/worker/run_worker_container.sh:1-53](), [inference/worker/worker_full_main.sh:1-56]()

## Server Startup and Scaling

The server containers use specific startup scripts to handle initialization and scaling:

### Inference Server Startup

```mermaid
flowchart TD
    ServerStart["server_main.sh"] --> CheckWorkers["Check GUNICORN_WORKERS"]
    CheckWorkers --> |"workers = 1"| SingleWorker["Use uvicorn directly"]
    CheckWorkers --> |"workers > 1"| MultiWorker["Use gunicorn with multiple workers"]
    
    SingleWorker --> DisablePrometheus["Disable Prometheus Multi-processing"]
    MultiWorker --> SetupPrometheus["Setup Prometheus Directory"]
    
    DisablePrometheus --> StartUvicorn["Start uvicorn server"]
    SetupPrometheus --> StartGunicorn["Start gunicorn with uvicorn workers"]
```

The inference server can run in either single-worker mode (using uvicorn directly) or multi-worker mode (using gunicorn with multiple uvicorn workers) for better performance on multi-core systems.

Sources: [inference/server/server_main.sh:1-15](), [docker/inference/Dockerfile.server:1-100]()

### Worker Startup

```mermaid
flowchart TD
    WorkerStart["worker_full_main.sh"] --> SetupHF["Set up HuggingFace cache"]
    SetupHF --> LoadConfig["Load model configuration"]
    LoadConfig --> DownloadModel["Download model files"]
    DownloadModel --> CheckGPUs["Check available CUDA devices"]
    
    CheckGPUs --> |"No GPU"| SingleWorker["Start single worker process"]
    CheckGPUs --> |"Multiple GPUs"| MultiWorker["Start worker per GPU"]
    
    SingleWorker --> StartTGI["Start text-generation-inference server"]
    SingleWorker --> StartWorker["Start worker process"]
    
    MultiWorker --> LoopGPUs["Loop through GPUs"]
    LoopGPUs --> StartTGIPerGPU["Start TGI server on GPU"]
    StartTGIPerGPU --> StartWorkerPerGPU["Start worker process for GPU"]
```

The worker startup script handles model loading, GPU allocation, and launching both the text-generation-inference server and the worker client that connects to the main inference server.

Sources: [inference/worker/worker_full_main.sh:1-56](), [inference/worker/download_model.py:1-22](), [docker/inference/Dockerfile.worker-full:1-35]()

## Environment Configuration

The deployment system uses a comprehensive set of environment variables to configure the components for different deployment environments:

| Category | Environment Variables | Purpose |
|----------|----------------------|---------|
| Authentication | `WEB_DISCORD_CLIENT_ID`, `WEB_DISCORD_CLIENT_SECRET`, `NEXTAUTH_SECRET` | Authentication service configuration |
| Database | `POSTGRES_PASSWORD`, `POSTGRES_HOST` | Database connection parameters |
| Infrastructure | `BACKEND_PORT`, `WEBSITE_PORT`, `INFERENCE_SERVER_PORT` | Network port configuration |
| Feature Flags | `DEBUG_USE_SEED_DATA`, `ENABLE_CHAT`, `MAINTENANCE_MODE` | Feature enablement |
| Performance | `MAX_WORKERS`, `GUNICORN_WORKERS` | Scaling and performance tuning |
| Security | `API_KEY`, `TRUSTED_CLIENT_KEYS`, `AUTH_SECRET` | Security configuration |
| Model Configuration | `ALLOWED_MODEL_CONFIG_NAMES`, `MODEL_CONFIG_NAME` | Model selection and configuration |

These variables are set in GitHub repository secrets and variables, and are passed to the Ansible playbooks during deployment.

Sources: [ansible/deploy-to-node.yaml:6-13](), [.github/workflows/deploy-to-node.yaml:32-112]()

## Deployment Environments

The deployment system supports multiple environments:

1. **Development (dev)**: Used for testing new features and integration
   - Deployed on pushes to the main branch
   - Feature flags set for development (e.g., `DEBUG_USE_SEED_DATA: true`)

2. **Staging**: Used for pre-production verification
   - Deployed when a GitHub release is created
   - More restrictive configuration than development

3. **Production**: Production environment (manual deployment)
   - Strict security settings
   - Performance-optimized configuration

The environment is determined by the `stack_name` variable in the Ansible playbooks and corresponding GitHub Actions workflows.

Sources: [.github/workflows/release.yaml:86-103]()

## Deployment Management

### Adding a New Component

To add a new component to the deployment pipeline:

1. Create a Dockerfile for the component
2. Add a build job to the release workflow
3. Update the relevant Ansible playbook to deploy the component
4. Configure environment variables and networking

### Updating Deployment Configuration

To modify deployment configuration:

1. Update environment variables in GitHub repository settings
2. For structural changes, modify the Ansible playbooks
3. For container changes, update the relevant Dockerfiles
4. For CI/CD changes, update the GitHub Actions workflows

Sources: [ansible/deploy-to-node.yaml:1-298](), [.github/workflows/deploy-to-node.yaml:1-154]()

## Troubleshooting

Common deployment issues and their solutions:

| Issue | Troubleshooting Steps |
|-------|----------------------|
| Container fails to start | Check Docker logs: `docker logs oasst-{stack_name}-{component}` |
| Database connection errors | Verify PostgreSQL container is running and passwords match |
| Redis connection issues | Check Redis container health and network configuration |
| Worker not processing jobs | Verify WebSocket connection to inference server |
| Authentication failures | Check authentication configuration variables |

Sources: [ansible/.gitignore:1-4]()

---

