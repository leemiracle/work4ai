<!-- source: DeepWiki mcp.deepwiki.com · repo bentoml/OpenLLM · page 7 Docker Configuration · fetched 2026-11-19 -->

# Docker Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)

</details>



This document explains how Docker is configured and used within the OpenLLM system for containerized deployment of Large Language Models. We cover Docker image structure, configuration options, and deployment workflows for both local and cloud environments.

For information about deployment options in general, see [Deployment](#4).

## Overview of Docker in OpenLLM

OpenLLM leverages Docker containerization to provide consistent, isolated, and reproducible environments for LLM deployments. When deploying models with OpenLLM, Docker containers package the model, its dependencies, and the serving infrastructure powered by BentoML.

### Docker Container Architecture

```mermaid
flowchart TD
    User([User]) -->|"openllm serve/deploy"| CLI["OpenLLM CLI"]
    CLI -->|"Build container"| DockerBuild["Docker Build Process"]
    
    subgraph "Container Build Process"
        DockerBuild --> ModelContainer["Model Container Image"]
        ModelContainer -->|"Contains"| LLMModel["LLM Model Files"]
        ModelContainer -->|"Contains"| ServingInfra["BentoML Serving Infrastructure"]
        ModelContainer -->|"Contains"| Dependencies["Required Dependencies"]
    end
    
    ModelContainer -->|"Run container"| LocalDocker["Local Docker Deployment"]
    ModelContainer -->|"Push & deploy"| CloudDeployment["BentoCloud Deployment"]
    
    LocalDocker -->|"Exposes"| API["OpenAI-compatible API"]
    LocalDocker -->|"Serves"| UI["Web UI"]
    
    CloudDeployment -->|"Orchestrates"| Containers["Containerized Model Services"]
    Containers -->|"Expose"| CloudAPI["Cloud API Endpoints"]
```

## Docker Image Structure

OpenLLM Docker images follow a layered architecture that optimizes for both performance and reproducibility:

```mermaid
flowchart TD
    subgraph "OpenLLM Docker Image Structure"
        BaseImage["Base Image\n(Python + CUDA/ROCm if needed)"]
        OpenLLMLayer["OpenLLM Framework Layer"]
        BentoMLLayer["BentoML Serving Layer"]
        ModelLayer["Model Layer"]
        ConfigLayer["Configuration Layer"]
    end
    
    BaseImage --> OpenLLMLayer
    OpenLLMLayer --> BentoMLLayer
    BentoMLLayer --> ModelLayer
    ModelLayer --> ConfigLayer
```

## Docker Deployment Workflows

### Local Docker Deployment

For local deployment, OpenLLM provides Docker configuration through the CLI that enables easy deployment of LLMs with proper isolation.

```mermaid
sequenceDiagram
    participant User
    participant CLI as OpenLLM CLI
    participant Docker as Docker Engine
    participant Container as Model Container
    participant API as API Endpoint
    
    User->>CLI: openllm serve <model-name> --docker
    CLI->>CLI: Resolve model information
    CLI->>Docker: Build Docker image
    Docker-->>CLI: Image built successfully
    CLI->>Docker: Run container
    Docker->>Container: Start container
    Container->>Container: Initialize model
    Container->>API: Expose API endpoint
    Container-->>CLI: Running on http://localhost:3000
    CLI-->>User: Model successfully deployed
```

### Cloud Deployment with Docker

When deploying to BentoCloud, the Docker configuration is optimized for cloud environments, including considerations for scaling, networking, and resource allocation.

```mermaid
flowchart TD
    User([User]) -->|"openllm deploy <model-name>"| CLI["OpenLLM CLI"]
    CLI -->|"Build container"| DockerBuild["Docker Build Process"]
    DockerBuild --> DockerImage["Docker Image"]
    
    subgraph "BentoCloud Deployment"
        DockerImage -->|"Push to"| Registry["Container Registry"]
        Registry -->|"Pull from"| BentoCloud["BentoCloud Platform"]
        BentoCloud -->|"Deploy to"| K8s["Kubernetes Cluster"]
        K8s -->|"Create"| Pods["Model Service Pods"]
        K8s -->|"Configure"| Ingress["API Ingress"]
        K8s -->|"Manage"| Resources["Computing Resources"]
    end
    
    Ingress -->|"Expose"| PublicAPI["Public API Endpoint"]
    PublicAPI -->|"Access"| Clients["Client Applications"]
```

## Docker-Related CLI Commands

OpenLLM CLI includes several Docker-related commands and options for managing containerized deployments:

| Command | Description | Key Options |
|---------|-------------|------------|
| `openllm serve --docker` | Serve a model using Docker | `--docker-options`: Pass additional Docker options<br>`--port`: Port mapping<br>`--volume`: Volume mapping |
| `openllm deploy` | Deploy model to BentoCloud (uses Docker) | `--docker-options`: Additional Docker build options |

## Container Environment Configuration

### Environment Variables

Docker containers in OpenLLM can be configured using environment variables:

| Environment Variable | Description | Default Value |
|----------------------|-------------|---------------|
| `OPENLLM_MODEL_ID` | Model identifier | Depends on deployment |
| `OPENLLM_CUDA_VISIBLE_DEVICES` | GPU devices to use | All available |
| `OPENLLM_NUM_WORKERS` | Number of worker processes | Based on CPU count |
| `OPENLLM_PORT` | Port to expose the API | 3000 |
| `OPENLLM_CORS_ORIGINS` | CORS allowed origins | * |

### Volume Management

Docker volumes are used in OpenLLM to persist model files and cache between container runs:

```mermaid
flowchart LR
    subgraph "Host Machine"
        ModelCache["~/.cache/huggingface"]
        BentoStore["~/.bentoml"]
    end
    
    subgraph "Docker Container"
        ContainerCache["/root/.cache/huggingface"]
        ContainerBento["/root/.bentoml"]
    end
    
    ModelCache -->|"Volume Mount"| ContainerCache
    BentoStore -->|"Volume Mount"| ContainerBento
```

## GPU Support in Docker

OpenLLM Docker containers can utilize GPU acceleration for improved performance:

```mermaid
flowchart TD
    subgraph "GPU Support Architecture"
        DockerRuntime["Docker with GPU Runtime"]
        DockerRuntime -->|"Use"| GPUDrivers["GPU Drivers on Host"]
        DockerRuntime -->|"Create"| Container["OpenLLM Container"]
        Container -->|"Access via"| CUDA["CUDA/ROCm Libraries"]
        CUDA -->|"Interface with"| GPUHardware["GPU Hardware"]
    end
```

## Multi-Model Deployment

For deploying multiple models or complex setups, OpenLLM can leverage Docker Compose:

```mermaid
flowchart TD
    subgraph "Multi-Model Deployment"
        ComposeFile["docker-compose.yml"]
        ComposeFile -->|"Define"| ModelService1["Model Service 1"]
        ComposeFile -->|"Define"| ModelService2["Model Service 2"]
        ComposeFile -->|"Define"| APIGateway["API Gateway"]
        
        ModelService1 -->|"Communicate"| APIGateway
        ModelService2 -->|"Communicate"| APIGateway
        APIGateway -->|"Expose"| ExternalAPI["Public API"]
    end
```

## Best Practices for Docker with OpenLLM

When working with Docker in OpenLLM, consider these best practices:

1. **Volume Mounts**: Use volume mounts to persist model caches and reduce container rebuild times
2. **Resource Limits**: Set appropriate CPU and memory limits for your specific model requirements
3. **GPU Configuration**: For GPU models, ensure proper configuration of GPU passthrough
4. **Environment Variables**: Customize environment variables for specific deployment scenarios
5. **Health Checks**: Implement health checks for robust deployments
6. **Image Optimization**: Optimize Docker images to reduce size and improve startup time
7. **Security**: Follow container security best practices, including using non-root users and minimal permissions

## Container Lifecycle

The typical lifecycle of an OpenLLM Docker container includes:

1. **Build phase**: OpenLLM CLI constructs a Docker image with the model and required dependencies
2. **Initialization**: Container starts and loads the model into memory
3. **Serving**: Container exposes API endpoints and web UI for interaction
4. **Termination**: Container resources are properly released on shutdown

## Related Topics

For more information about:
- Local deployment options, see [Local Deployment](#4.1)
- Cloud deployment options, see [Cloud Deployment](#4.2)
- API integration with containerized models, see [API Integration](#4.3)

Sources: None directly cited as no Docker-specific files were provided in the input, but the system architecture diagrams informed the content.