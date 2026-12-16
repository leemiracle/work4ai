<!-- source: DeepWiki mcp.deepwiki.com · repo neuml/txtai · page 10 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/minimal.yml](.github/workflows/minimal.yml)
- [.gitignore](.gitignore)
- [docker/api/Dockerfile](docker/api/Dockerfile)
- [docker/aws/Dockerfile](docker/aws/Dockerfile)
- [docker/aws/api.py](docker/aws/api.py)
- [docker/aws/workflow.py](docker/aws/workflow.py)
- [docker/base/Dockerfile](docker/base/Dockerfile)
- [docker/schedule/Dockerfile](docker/schedule/Dockerfile)
- [docker/workflow/Dockerfile](docker/workflow/Dockerfile)
- [docs/cloud.md](docs/cloud.md)
- [docs/images/cloud.excalidraw](docs/images/cloud.excalidraw)
- [docs/install.md](docs/install.md)
- [src/python/txtai/pipeline/train/mlonnx.py](src/python/txtai/pipeline/train/mlonnx.py)

</details>



This page provides a comprehensive guide for deploying txtai across various environments, ranging from local development setups to scalable cloud and containerized infrastructures. txtai follows a "build once, run anywhere" philosophy, where the same YAML configuration can power a local script, a REST API, or a serverless function.

## Overview

txtai is designed for flexibility, supporting multiple deployment modes depending on your scale requirements and infrastructure preferences.

### Deployment Architecture

The following diagram illustrates how configuration flows into different deployment runtimes and how clients interface with the resulting services.

**Title: txtai Deployment Runtimes and Interfaces**

```mermaid
flowchart TD
    subgraph "Configuration_Layer"
        [YAML_Config] -- "defines" --> [Application_Class]
        [Env_Vars] -- "configures" --> [API_Instance]
    end

    subgraph "Deployment_Runtimes"
        direction TB
        [Local_Python] --> [Embeddings_Class]
        [Docker_Container] --> [API_Router]
        [Serverless_Lambda] --> [Mangum_Adapter]
        [K8s_Knative] --> [Cluster_Service]
    end

    subgraph "Service_Endpoints"
        [API_Router] --> [REST_Endpoints]
        [API_Router] --> [OpenAI_Compatibility]
        [API_Router] --> [MCP_Protocol]
    end

    subgraph "Client_Access"
        [Language_Bindings] -- "HTTP" --> [REST_Endpoints]
        [OpenAI_SDK] -- "HTTP" --> [OpenAI_Compatibility]
        [Cursor_IDE] -- "JSON-RPC" --> [MCP_Protocol]
    end

    [Application_Class] --> [Local_Python]
    [Application_Class] --> [API_Instance]
    [API_Instance] --> [Docker_Container]
    [API_Instance] --> [Serverless_Lambda]
    [API_Instance] --> [K8s_Knative]
```
Sources: [docs/cloud.md:6-11](), [docs/cloud.md:113-115](), [docker/aws/api.py:7-27]()

---

## Installation and Setup

Before deploying, ensure the environment meets the Python 3.10+ requirement. txtai uses a modular "extras" system to keep the base installation lightweight.

*   **Standard Install**: `pip install txtai` [docs/install.md:9-12]()
*   **Full Install**: `pip install txtai[all]` [docs/install.md:26-27]()
*   **Platform Specifics**: 
    *   **Linux**: Requires `libportaudio2` and `libsndfile1` for audio pipelines [.github/workflows/build.yml:32-32]().
    *   **macOS**: May require `brew install libomp` for older Faiss versions and `portaudio` [docs/install.md:137-139]().
    *   **Windows**: Requires C++ Build Tools for certain optional dependencies [docs/install.md:143-143]().

For detailed environment-specific instructions and a full list of optional extras, see **[Installation and Setup](#10.1)**.

---

## Docker Deployment

txtai provides official Docker images for both CPU and GPU-bound workloads. These images are built to be extensible, allowing users to bake in models or configurations.

### Docker Image Variants
*   **CPU**: `neuml/txtai-cpu` - Uses a CPU-optimized version of PyTorch to reduce image size [docs/install.md:156-156]().
*   **GPU**: `neuml/txtai-gpu` - Includes CUDA support for hardware acceleration [docs/cloud.md:13-13]().

**Title: Docker Build and Caching Pipeline**

```mermaid
graph LR
    subgraph "Build_Stage"
        [Dockerfile_Base] --> [pip_install_txtai]
        [pip_install_txtai] --> [Download_NLTK_Data]
    end

    subgraph "Optimization_Stage"
        [Download_NLTK_Data] --> [Model_Caching_Run]
        [Model_Caching_Run] --> [Final_Image]
    end

    [Model_Caching_Run] -- "invokes" --> [API_init_False]
```
Sources: [docker/base/Dockerfile:21-35](), [docker/api/Dockerfile:15-15](), [docs/cloud.md:15-18]()

For details on building custom images, model caching strategies, and running scheduled workflow containers, see **[Docker Deployment](#10.2)**.

---

## Cloud Deployment

txtai applications can be deployed to major cloud providers using serverless architectures or cloud storage integrations.

### Serverless Providers
*   **AWS Lambda**: Uses the AWS SAM template and a specialized `api.py` handler [docs/cloud.md:119-151]().
*   **Google Cloud / Azure**: Supported via container-based function runtimes [docs/cloud.md:115-115]().

### Cloud Storage
txtai integrates with `apache-libcloud` and the Hugging Face Hub for persisting and recovering indexes in the cloud.

For details on SAM templates, Lambda handlers, and cloud-native storage, see **[Cloud Deployment](#10.3)**.

---

## Kubernetes and Scaling

For large-scale production workloads, txtai supports horizontal scaling through container orchestration and distributed embedding clusters.

### Scaling Strategies
*   **Knative**: Enables "scale-to-zero" and request-based scaling on Kubernetes [docs/cloud.md:174-178]().
*   **Clustering**: The `Cluster` class allows sharding a single large index across multiple physical nodes [docs/cloud.md:8-8]().

**Title: Distributed Cluster Scaling**

```mermaid
flowchart TD
    subgraph "Coordinator_Node"
        [Cluster_Class] --> [Shard_Registry]
    end

    subgraph "Worker_Shards"
        [Shard_Registry] -- "Parallel_Search" --> [Shard_0_API]
        [Shard_Registry] -- "Parallel_Search" --> [Shard_1_API]
        [Shard_Registry] -- "Parallel_Search" --> [Shard_N_API]
    end

    [Shard_0_API] -- "Results" --> [Cluster_Class]
    [Shard_1_API] -- "Results" --> [Cluster_Class]
    [Shard_N_API] -- "Results" --> [Cluster_Class]
```
Sources: [docs/cloud.md:115-116](), [docs/cloud.md:8-8]()

For details on Knative manifests, horizontal pod autoscaling, and shard configuration, see **[Kubernetes and Scaling](#10.4)**.

---

## Summary of Deployment Options

| Environment | Method | Best For |
| :--- | :--- | :--- |
| **Development** | `pip install` | Local testing, prototyping |
| **On-Premise** | `Docker` | Consistent environments, GPU usage |
| **Serverless** | `AWS Lambda` | Variable traffic, cost-efficiency |
| **Enterprise** | `Kubernetes` | High availability, massive datasets |

Sources: [docs/cloud.md:6-11](), [docs/install.md:147-156]()

---

