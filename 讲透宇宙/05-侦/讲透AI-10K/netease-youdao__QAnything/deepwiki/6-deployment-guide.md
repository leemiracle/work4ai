<!-- source: DeepWiki mcp.deepwiki.com · repo netease-youdao/QAnything · page 6 Deployment Guide · fetched 2026-11-19 -->

# Deployment Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose-linux.yaml](docker-compose-linux.yaml)
- [docker-compose-mac.yaml](docker-compose-mac.yaml)
- [docker-compose-win.yaml](docker-compose-win.yaml)
- [qanything_kernel/connector/llm/__init__.py](qanything_kernel/connector/llm/__init__.py)
- [qanything_kernel/connector/llm/llm_for_openai_api.py](qanything_kernel/connector/llm/llm_for_openai_api.py)
- [run.sh](run.sh)

</details>



This guide provides detailed instructions for deploying QAnything in various environments. The QAnything system is primarily deployed using Docker Compose, which orchestrates multiple services to create a complete RAG (Retrieval-Augmented Generation) system. 

For information about the system architecture, see [System Architecture](#2). For details about core components, see [Core Components](#3).

## 1. Deployment Architecture

QAnything uses a containerized architecture with multiple services coordinated through Docker Compose. The deployment architecture consists of the following components:

```mermaid
graph TD
    subgraph "User Environment"
        run_sh["run.sh Script"]
        User["User"]
    end
    
    User -->|"Executes"| run_sh
    run_sh -->|"Configures"| DockerCompose["Docker Compose"]
    
    DockerCompose -->|"Starts"| Containers
    
    subgraph "Service Containers"
        QAnything["qanything_local Container"]
        Milvus["standalone Container<br>(Milvus Vector DB)"]
        MySQL["mysql Container<br>(MySQL Database)"]
        ElasticSearch["elasticsearch Container<br>(Elasticsearch)"]
        Etcd["etcd Container<br>(Configuration Store)"]
        MinIO["minio Container<br>(Object Storage)"]
    end
    
    subgraph "QAnything Container Services"
        QAnything -->|"Runs"| EntrypointSh["entrypoint.sh"]
        EntrypointSh -->|"Starts"| Services
        
        subgraph "Services"
            MainServer["Main Sanic API Server"]
            InsertServer["Insert Files Server"]
            EmbedServer["Embedding Server"]
            RerankServer["Rerank Server"]
            PDFServer["PDF Parser Server"]
            OCRServer["OCR Server"]
            LLMServer["LLM Server"]
        end
    end
    
    QAnything --> Milvus
    QAnything --> MySQL
    QAnything --> ElasticSearch
    Milvus --> Etcd
    Milvus --> MinIO
```

Sources: [docker-compose-linux.yaml:1-134](), [docker-compose-mac.yaml:1-134](), [run.sh:139-157]()

## 2. System Requirements

Before deploying QAnything, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Operating System | Linux, macOS, or Windows |
| Docker | Docker Engine 20.10.0+ |
| Docker Compose | Version 2.23.3+ recommended |
| Disk Space | 10GB+ for container images and volumes |
| Memory | 8GB+ RAM (16GB+ recommended) |
| CPU | 4+ cores recommended |
| GPU (Optional) | NVIDIA GPU with CUDA support for GPU acceleration |

Sources: [run.sh:37-47](), [docker-compose-linux.yaml:105-129]()

## 3. Deployment Options

QAnything provides deployment options for different operating systems through specialized Docker Compose configuration files.

### 3.1 Linux Deployment

The Linux deployment uses the `docker-compose-linux.yaml` configuration file and supports both CPU and GPU acceleration.

```mermaid
flowchart LR
    User["User"] -->|"Execute"| RunSh["run.sh -i <device_id>"]
    RunSh -->|"Check OS"| Linux{"Is Linux?"}
    Linux -->|"Yes"| DCLinux["docker-compose -f<br>docker-compose-linux.yaml up -d"]
    Linux -->|"No"| CheckMac{"Is macOS?"}
    CheckMac -->|"Yes"| DCMac["docker-compose -f<br>docker-compose-mac.yaml up -d"]
    CheckMac -->|"No"| Unsupported["Unsupported OS"]
    
    subgraph "Environment Variables"
        GPUID["GPUID (-1 for CPU, 0-n for GPU)"]
        USER_IP["USER_IP (Server IP or localhost)"]
    end
    
    RunSh -.->|"Set"| GPUID
    RunSh -.->|"Set"| USER_IP
```

Sources: [run.sh:56-90](), [docker-compose-linux.yaml:105-129]()

### 3.2 macOS Deployment

The macOS deployment uses the `docker-compose-mac.yaml` configuration file and runs in CPU-only mode.

Sources: [run.sh:149-156](), [docker-compose-mac.yaml:109-130]()

### 3.3 Windows Deployment

While a `docker-compose-win.yaml` file exists, native Windows deployment is not fully supported in the current version.

Sources: [run.sh:130-137](), [docker-compose-win.yaml:105-128]()

## 4. Deployment Procedure

Follow these steps to deploy QAnything:

### 4.1 Prerequisites

1. Install Docker and Docker Compose
2. Clone the QAnything repository:
   ```
   git clone https://github.com/netease-youdao/QAnything
   cd QAnything
   ```

### 4.2 Configure Deployment

The deployment is configured through environment variables that can be set in the `.env` file. The `run.sh` script helps manage these variables.

Key configuration parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| USER_IP | IP address where the service will be accessible | localhost |
| GPUID | GPU device ID (-1 for CPU, 0-n for specific GPU) | -1 |
| DOCKER_VOLUME_DIRECTORY | Base directory for Docker volumes | ./ |

Sources: [run.sh:3-35](), [run.sh:91-127]()

### 4.3 Execute Deployment

Run the `run.sh` script with appropriate options:

```bash
# For CPU deployment
./run.sh -i -1

# For GPU deployment (using GPU 0)
./run.sh -i 0
```

The script will:
1. Detect the operating system
2. Configure environment variables
3. Execute the appropriate Docker Compose command
4. Start all required containers

Sources: [run.sh:56-90](), [run.sh:139-157]()

## 5. Service Configuration

QAnything consists of multiple services that can be configured through environment variables and configuration files.

### 5.1 LLM Integration

QAnything supports integration with Large Language Models (LLMs) through API services like OpenAI. The configuration for LLM services is set through environment variables or configuration files.

```mermaid
flowchart TD
    QAnything["QAnything Container"] -->|"Import"| LLMInit["llm/__init__.py"]
    LLMInit -->|"Import"| OpenAILLM["OpenAILLM Class"]
    
    subgraph "Configuration Parameters"
        APIBase["api_base URL"]
        APIKey["api_key"]
        Model["model name"]
        MaxToken["max_token"]
        ContextLength["api_context_length"]
        TopP["top_p"]
        Temperature["temperature"]
    end
    
    OpenAILLM -->|"Initialize with"| Config["LLM Configuration"]
    Config -.->|"Includes"| APIBase
    Config -.->|"Includes"| APIKey
    Config -.->|"Includes"| Model
    Config -.->|"Includes"| MaxToken
    Config -.->|"Includes"| ContextLength
    Config -.->|"Includes"| TopP
    Config -.->|"Includes"| Temperature
    
    OpenAILLM -->|"Creates"| Client["OpenAI Client"]
    Client -->|"Communicates with"| OpenAIAPI["OpenAI API"]
```

Sources: [qanything_kernel/connector/llm/llm_for_openai_api.py:10-43](), [qanything_kernel/connector/llm/__init__.py:1-2]()

### 5.2 Database Configuration

The system uses multiple databases that are automatically configured by Docker Compose:

| Service | Purpose | Default Port |
|---------|---------|-------------|
| MySQL | Stores metadata, knowledge bases, and file information | 3316 |
| Milvus | Vector database for embeddings | 19540 |
| Elasticsearch | Text search engine | 9210 |
| MinIO | Object storage for file contents | Internal |

Sources: [docker-compose-linux.yaml:1-90](), [docker-compose-mac.yaml:1-90]()

## 6. Accessing QAnything

Once deployed, QAnything services are available at:

- Web UI: `http://<USER_IP>:8777/qanything/`
- API Service: `http://<USER_IP>:8777/api/`

Where `<USER_IP>` is the IP address configured during deployment.

Sources: [run.sh:98-105]()

## 7. Troubleshooting

### 7.1 Common Issues

| Issue | Possible Cause | Resolution |
|-------|----------------|------------|
| Docker Compose version error | Docker Compose < v2.23.3 | Upgrade Docker Compose to v2.23.3+ |
| Services fail to start | Resource constraints | Increase Docker resource limits |
| Container networking issues | Host network conflicts | Check for port conflicts on the host machine |
| OpenAI API failures | Invalid API key or URL | Check OpenAI configuration in environment variables |

Sources: [run.sh:39-47](), [run.sh:135-136]()

### 7.2 Checking Container Status

To check the status of all containers:

```bash
docker ps
```

To view container logs:

```bash
# For Linux
docker compose -f docker-compose-linux.yaml logs -f qanything_local

# For macOS
docker compose -f docker-compose-mac.yaml logs -f qanything_local
```

Sources: [run.sh:145-146](), [run.sh:155-156]()

## 8. Advanced Configuration

For advanced deployment scenarios, you can modify the Docker Compose files directly. Key areas for customization include:

- Container resource limits
- Storage volumes configuration
- Network settings
- Environment variables for individual services

Sources: [docker-compose-linux.yaml:1-134](), [docker-compose-mac.yaml:1-134]()

---

