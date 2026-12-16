<!-- source: DeepWiki mcp.deepwiki.com · repo chatchat-space/Langchain-Chatchat · page 7 Deployment · fetched 2026-11-13 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-build.yaml](.github/workflows/docker-build.yaml)
- [README.md](README.md)
- [README_en.md](README_en.md)
- [docker/.dockerignore](docker/.dockerignore)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/data.tar.gz](docker/data.tar.gz)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [docs/install/README_docker.md](docs/install/README_docker.md)
- [libs/chatchat-server/README.md](libs/chatchat-server/README.md)
- [libs/chatchat-server/README_en.md](libs/chatchat-server/README_en.md)
- [libs/chatchat-server/chatchat/cli.py](libs/chatchat-server/chatchat/cli.py)

</details>



This page covers production deployment of Langchain-Chatchat, including containerized deployment using Docker, model backend configuration, CI/CD pipelines, and operational considerations. For development setup, see [Development](#8). For initial configuration and installation, see [Getting Started](#2).

## Deployment Architecture

Langchain-Chatchat uses a **two-service architecture** for production deployments:

1. **Model Backend Service**: Runs the LLM inference framework (Xinference, Ollama, etc.)
2. **Application Service**: Runs the Chatchat API server and WebUI

This separation allows independent scaling of compute-intensive model inference from the application layer.

### Service Architecture

```mermaid
graph TB
    subgraph "Docker Host"
        subgraph "Xinference Container"
            XinService["xinference-local<br/>Port: 9997<br/>Image: xprobe/xinference:v0.12.3"]
            XinCache["Model Cache<br/>~/xinference"]
            GPU["NVIDIA GPU<br/>runtime: nvidia"]
        end
        
        subgraph "Chatchat Container"
            ChatService["chatchat start -a<br/>Ports: 7861, 8501<br/>Image: chatimage/chatchat"]
            ChatData["CHATCHAT_ROOT<br/>Optional: ~/chatchat"]
        end
        
        HostNetwork["Host Network Mode<br/>network_mode: host"]
    end
    
    subgraph "Client Access"
        Browser["Web Browser"]
        APIClient["API Client"]
    end
    
    Browser -->|":8501"| ChatService
    APIClient -->|":7861"| ChatService
    ChatService -->|"Model API :9997"| XinService
    XinService --> XinCache
    XinService --> GPU
    ChatService --> ChatData
    
    XinService -.-> HostNetwork
    ChatService -.-> HostNetwork
    
    style XinService fill:#f9f9f9
    style ChatService fill:#f9f9f9
    style GPU fill:#f9f9f9
```

**Sources**: [docker/docker-compose.yaml:1-37](), [README.md:304-314](), [docs/install/README_docker.md:1-173]()

### Port Allocation

| Service | Port | Protocol | Purpose |
|---------|------|----------|---------|
| Xinference API | 9997 | HTTP | Model inference endpoint (OpenAI-compatible) |
| Chatchat API | 7861 | HTTP | FastAPI backend server |
| Chatchat WebUI | 8501 | HTTP | Streamlit web interface |

**Sources**: [docker/docker-compose.yaml:7-33](), [README.md:290-293]()

## Docker Compose Deployment

The recommended production deployment method uses Docker Compose to orchestrate both services.

### Prerequisites

1. **Docker and Docker Compose**: Version 2.27.3+ recommended
2. **NVIDIA Container Toolkit**: Required for GPU support
3. **Disk Space**: Minimum 20GB for models and data
4. **GPU**: NVIDIA GPU with CUDA support (optional but recommended)

**Sources**: [docs/install/README_docker.md:9-29]()

### Docker Compose Configuration

The [docker/docker-compose.yaml:1-37]() file defines the complete stack:

```yaml
version: '3.9'
services:
  xinference:
    image: xprobe/xinference:v0.12.3
    restart: always
    command: xinference-local -H 0.0.0.0
    network_mode: "host"
    volumes:
      - ~/xinference:/root/.xinference
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]
    runtime: nvidia
    
  chatchat:
    image: chatimage/chatchat:0.3.1.3-93e2c87-20240829
    restart: always
    network_mode: "host"
    # volumes:
    #   - ~/chatchat:/root/chatchat_data
```

**Key configuration options**:

- **`network_mode: "host"`**: Both services use host networking for direct port access without port mapping overhead
- **`restart: always`**: Automatic restart on failure or system reboot
- **`volumes`**: Persistent storage for models (Xinference) and data (Chatchat)
- **`runtime: nvidia`**: Enables GPU access in Xinference container

**Sources**: [docker/docker-compose.yaml:1-37]()

### Deployment Steps

#### 1. Prepare Directories

```shell
mkdir -p ~/xinference  # Model cache
mkdir -p ~/chatchat    # Application data (optional)
```

**Sources**: [docs/install/README_docker.md:33-35](), [docs/install/README_docker.md:86-90]()

#### 2. Download Compose Configuration

```shell
wget https://github.com/chatchat-space/Langchain-Chatchat/blob/master/docker/docker-compose.yaml
```

**Sources**: [docs/install/README_docker.md:37-41]()

#### 3. Start Services

```shell
docker-compose up -d
```

This command:
- Downloads container images (first run only)
- Creates and starts both containers
- Configures networking and GPU access
- Mounts persistent volumes

Expected output:
```
[+] Running 2/2
 ✔ Container root-chatchat-1    Started
 ✔ Container root-xinference-1  Started
```

**Sources**: [docs/install/README_docker.md:43-53]()

#### 4. Verify Services

```shell
docker-compose ps
ss -anptl | grep -E '(8501|7861|9997)'
```

All three ports should be listening:
```
LISTEN 0  128  0.0.0.0:9997  0.0.0.0:*
LISTEN 0  128  0.0.0.0:8501  0.0.0.0:*
LISTEN 0  128  0.0.0.0:7861  0.0.0.0:*
```

**Sources**: [docs/install/README_docker.md:55-73]()

### Persistent Data Configuration

To persist Chatchat application data across container restarts, uncomment the volume mount in [docker/docker-compose.yaml:36-37]():

```yaml
chatchat:
  volumes:
    - ~/chatchat:/root/chatchat_data
```

Then initialize the data directory structure:

```shell
cd ~/chatchat
wget https://github.com/chatchat-space/Langchain-Chatchat/blob/master/docker/data.tar.gz
tar -xvf data.tar.gz
```

This creates the following structure:
```
~/chatchat/data/
├── knowledge_base/  # Vector store data
├── logs/           # Application logs
├── media/          # Uploaded files
├── nltk_data/      # NLP resources
└── temp/           # Temporary files
```

**Sources**: [docs/install/README_docker.md:86-143]()

## Container Image Architecture

### Chatchat Image Build Process

The [docker/Dockerfile:1-43]() defines the image build:

```mermaid
graph LR
    Base["python:3.11<br/>Base Image"] --> Env["Environment Setup<br/>Timezone, Dependencies"]
    Env --> Poetry["Install Poetry<br/>Package Manager"]
    Poetry --> Clone["Clone Repository<br/>Langchain-Chatchat"]
    Clone --> Install["poetry install<br/>Install Dependencies"]
    Install --> Init["chatchat init<br/>Generate Config"]
    Init --> Data["Extract data.tar.gz<br/>Initialize KB Files"]
    Data --> Final["Final Image<br/>EXPOSE 7861 8501"]
```

**Key build stages**:

1. **Base Image** ([Dockerfile:2]()): `python:3.11` provides Python runtime
2. **Environment** ([Dockerfile:10-16]()): System packages (git, libgl1, libglib2.0-0)
3. **Poetry Installation** ([Dockerfile:17-22]()): Installed via pipx for reproducible builds
4. **Repository Clone** ([Dockerfile:25]()): Pulls latest Chatchat code
5. **Dependency Installation** ([Dockerfile:28-30]()): `poetry install --with lint,test -E xinference`
6. **Initialization** ([Dockerfile:36-40]()): Runs `chatchat init` and extracts sample data
7. **Entrypoint** ([Dockerfile:43]()): `python cli.py start -a` starts all services

**Sources**: [docker/Dockerfile:1-43]()

### Environment Variables

The container uses these environment variables:

| Variable | Default | Purpose |
|----------|---------|---------|
| `CHATCHAT_ROOT` | `/root/chatchat_data` | Data directory root path |
| `PYTHONPATH` | `/root/Langchain-Chatchat/libs/chatchat-server:...` | Python module search path |
| `PATH` | `/root/.local/bin:...` | Includes Poetry binaries |
| `TZ` | `Asia/Shanghai` | Timezone for logs |

**Sources**: [docker/Dockerfile:7](), [docker/Dockerfile:22](), [docker/Dockerfile:33]()

## CI/CD Pipeline

### Automated Image Building

The [.github/workflows/docker-build.yaml:1-144]() workflow automates multi-platform image builds:

```mermaid
graph TB
    Trigger["Push to master<br/>or PR merge"]
    
    subgraph "Build Pipeline"
        Optimize["Optimize Disk Space<br/>Remove unnecessary tools"]
        Checkout["Checkout Repository"]
        Version["Extract Version<br/>__version__ from __init__.py"]
        Tag["Generate Image Tag<br/>{version}-{commit}-{date}"]
        Setup["Setup QEMU & Buildx<br/>Multi-platform support"]
        Build["Build & Push<br/>AMD64 + ARM64"]
    end
    
    subgraph "Registry Targets"
        DockerHub["Docker Hub<br/>chatimage/chatchat"]
        TencentCCR["Tencent CCR<br/>ccr.ccs.tencentyun.com"]
    end
    
    subgraph "Post-Build"
        UpdateDocs["Update README<br/>docker-compose.yaml"]
        CreatePR["Create Pull Request<br/>Automated PR"]
    end
    
    Trigger --> Optimize
    Optimize --> Checkout
    Checkout --> Version
    Version --> Tag
    Tag --> Setup
    Setup --> Build
    Build --> DockerHub
    Build --> TencentCCR
    DockerHub --> UpdateDocs
    TencentCCR --> UpdateDocs
    UpdateDocs --> CreatePR
```

**Sources**: [.github/workflows/docker-build.yaml:1-144]()

### Image Tagging Strategy

Version tags are generated from three components ([.github/workflows/docker-build.yaml:85-92]()):

```python
# Extracted from workflow
VERSION = __version__  # e.g., "0.3.1.3"
COMMIT = git rev-parse --short HEAD  # e.g., "93e2c87"
DATE = date +%Y%m%d  # e.g., "20240829"

image_tag = f"{VERSION}-{COMMIT}-{DATE}"
# Result: "0.3.1.3-93e2c87-20240829"
```

**Registry locations**:
- **Docker Hub**: `chatimage/chatchat:{tag}`
- **Tencent CCR** (China): `ccr.ccs.tencentyun.com/langchain-chatchat/chatchat:{tag}`

**Sources**: [.github/workflows/docker-build.yaml:85-92](), [.github/workflows/docker-build.yaml:97-107](), [.github/workflows/docker-build.yaml:116-118]()

### Multi-Platform Support

The workflow builds for both AMD64 and ARM64 architectures ([.github/workflows/docker-build.yaml:119-120]()):

```yaml
platforms: |
  linux/amd64, linux/arm64
```

This enables deployment on:
- x86_64 servers (Intel/AMD)
- ARM servers (AWS Graviton, Apple Silicon)
- Development machines (M1/M2 Macs)

**Sources**: [.github/workflows/docker-build.yaml:93-120]()

## Model Backend Configuration

For detailed model backend setup, see [Model Backend Deployment](#7.2). This section covers deployment-specific considerations.

### Xinference Container Configuration

The Xinference service requires specific configuration for production use:

**Volume Mounts** ([docker/docker-compose.yaml:12-15]()):
```yaml
volumes:
  - ~/xinference:/root/.xinference  # Model cache
  # - ~/xinference/cache/huggingface:/root/.cache/huggingface
  # - ~/xinference/cache/modelscope:/root/.cache/modelscope
```

**GPU Configuration** ([docker/docker-compose.yaml:16-23]()):
```yaml
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          count: all
          capabilities: [gpu]
runtime: nvidia
```

**Model Source** ([docker/docker-compose.yaml:24-26]()):
```yaml
# Uncomment to use ModelScope (China) instead of HuggingFace
# environment:
#   - XINFERENCE_MODEL_SRC=modelscope
```

**Sources**: [docker/docker-compose.yaml:3-26]()

### Model Loading Workflow

After deploying Xinference, models must be loaded before Chatchat can function:

1. Access Xinference UI at `http://<host>:9997`
2. Load required models:
   - **LLM model** (e.g., `glm4-chat`, `qwen2-instruct`)
   - **Embedding model** (e.g., `bge-large-zh-v1.5`)
3. Verify models are running via API: `GET http://<host>:9997/v1/models`
4. Update Chatchat configuration to reference loaded models

**Sources**: [docs/install/README_docker.md:75-80](), [README.md:154-212]()

## Environment Configuration

### Configuration File Management

Chatchat uses YAML configuration files stored in `CHATCHAT_ROOT`:

| File | Purpose | Key Settings |
|------|---------|--------------|
| `basic_settings.yaml` | Paths, logging, server | `DEFAULT_BIND_HOST`, `LOG_PATH`, `DATA_PATH` |
| `model_settings.yaml` | Model platforms | `DEFAULT_LLM_MODEL`, `MODEL_PLATFORMS` |
| `kb_settings.yaml` | Knowledge base | `DEFAULT_VS_TYPE`, `CHUNK_SIZE` |
| `tool_settings.yaml` | Tool configurations | Tool enable/disable, API keys |
| `prompt_settings.yaml` | System prompts | Model-specific templates |

**Sources**: [README.md:172-224](), [libs/chatchat-server/README.md:58-71]()

### Network Binding Configuration

By default, Chatchat binds to `127.0.0.1`, restricting access to localhost. For remote access, modify [basic_settings.yaml]()`DEFAULT_BIND_HOST`:

```yaml
# For access via machine IP
DEFAULT_BIND_HOST: 0.0.0.0

# Public host for reverse proxy scenarios
API_SERVER:
  host: 0.0.0.0
  port: 7861
  public_host: your-domain.com  # Optional: for generating public URLs
  public_port: 443
```

**Sources**: [README.md:290-293](), [libs/chatchat-server/README.md:92-98]()

### Command-Line Initialization

The [libs/chatchat-server/chatchat/cli.py:21-77]() provides initialization commands:

```shell
# Set data root directory
export CHATCHAT_ROOT=/path/to/chatchat_data

# Initialize with default config
chatchat init

# Initialize with custom model endpoints
chatchat init \
  --xinference-endpoint http://192.168.1.100:9997/v1 \
  --llm-model qwen2-instruct \
  --embed-model bge-large-zh-v1.5 \
  --recreate-kb
```

**Initialization steps** ([cli.py:48-76]()):
1. Create data directories
2. Copy sample knowledge base
3. Initialize database tables
4. Generate YAML configuration templates
5. Optionally recreate knowledge bases

**Sources**: [libs/chatchat-server/chatchat/cli.py:21-77](), [README.md:170-276]()

## Operational Considerations

### Resource Requirements

**Minimum Requirements**:
- **CPU**: 4 cores
- **RAM**: 8GB (16GB+ recommended with LLM loaded)
- **Disk**: 20GB (50GB+ for multiple models)
- **GPU**: Optional, but significantly improves inference speed

**With GPU**:
- **VRAM**: Depends on model size (8GB for 7B models, 16GB+ for 13B+)
- **CUDA**: Version compatible with chosen LLM framework

**Sources**: [README.md:130-134](), [README_en.md:136-141]()

### Service Management

**Start services**:
```shell
docker-compose up -d
```

**Stop services**:
```shell
docker-compose down
```

**Restart specific service**:
```shell
docker-compose restart chatchat
```

**View logs**:
```shell
docker-compose logs -f chatchat
docker-compose logs -f xinference
```

**Update to latest image**:
```shell
docker-compose pull
docker-compose up -d
```

**Sources**: [docs/install/README_docker.md:43-53](), [docs/install/README_docker.md:144-172]()

### Log Management

Logs are stored in `$CHATCHAT_ROOT/data/logs/` ([cli.py:9]()):

```
logs/
├── chatchat.log          # Main application log
├── api_server.log        # API server specific
└── webui.log            # WebUI specific
```

Configure logging via `basic_settings.yaml`:
```yaml
LOG_PATH: /path/to/logs
LOG_FORMAT: "%(asctime)s - %(filename)s[line:%(lineno)d] - %(levelname)s: %(message)s"
```

**Sources**: [libs/chatchat-server/chatchat/cli.py:9-13]()

### Data Backup

Critical data to backup:

1. **Knowledge Base Data**: `$CHATCHAT_ROOT/data/knowledge_base/`
   - Vector store files (FAISS indices, etc.)
   - Original uploaded documents
   - Metadata database (`info.db`)

2. **Configuration Files**: `$CHATCHAT_ROOT/*_settings.yaml`

3. **Conversation History**: SQLite/PostgreSQL database files

4. **Xinference Models**: `~/xinference/` (large, can be re-downloaded)

**Backup command**:
```shell
tar -czf chatchat-backup-$(date +%Y%m%d).tar.gz \
  $CHATCHAT_ROOT/data/knowledge_base \
  $CHATCHAT_ROOT/*_settings.yaml
```

**Sources**: [docs/install/README_docker.md:119-120]()

### Scaling Considerations

**Horizontal Scaling**:
- Deploy multiple Chatchat instances behind a load balancer
- Share database and vector store via networked storage (Milvus, PostgreSQL)
- Use external model serving platform (e.g., multiple Xinference instances)

**Vertical Scaling**:
- Increase GPU count for Xinference (supports multi-GPU)
- Increase memory for larger models or concurrent requests
- Use faster storage (NVMe) for vector databases

For distributed vector stores, see [Vector Store Backends](#5.2).

## Troubleshooting

### Common Issues

**Port conflicts**:
```shell
# Check if ports are already in use
ss -anptl | grep -E '(8501|7861|9997)'

# Solution: Stop conflicting services or change ports in docker-compose.yaml
```

**GPU not detected**:
```shell
# Verify NVIDIA runtime
docker run --rm --gpus all nvidia/cuda:11.0-base nvidia-smi

# Solution: Install NVIDIA Container Toolkit
```

**Xinference models not loading**:
- Verify sufficient disk space in `~/xinference`
- Check VRAM availability: `nvidia-smi`
- Review Xinference logs: `docker-compose logs xinference`

**Chatchat cannot connect to Xinference**:
- Verify Xinference is running: `curl http://localhost:9997/v1/models`
- Check `model_settings.yaml` has correct `api_base_url`
- Ensure host network mode is enabled

**Sources**: [docs/install/README_docker.md:55-73]()

### Health Checks

**Xinference API**:
```shell
curl http://localhost:9997/v1/models
```

**Chatchat API**:
```shell
curl http://localhost:7861/
```

**WebUI Access**:
```shell
curl -I http://localhost:8501
```

### Version Migration

When upgrading from 0.2.x to 0.3.x:

1. Backup existing knowledge base directory
2. Follow fresh installation steps
3. Copy knowledge base files to new `$CHATCHAT_ROOT/data/knowledge_base/`
4. Recreate vector indices: `chatchat kb -r`

**Warning**: 0.3.x has significant structural changes; migration is not guaranteed to be 100% compatible.

**Sources**: [README.md:315-321](), [README_en.md:494-503]()

## Related Documentation

- **[Docker Deployment](#7.1)**: Detailed Docker setup and configuration
- **[Model Backend Deployment](#7.2)**: Xinference, Ollama, and other model backend setup
- **[CI/CD and Image Building](#7.3)**: Automated build pipeline details
- **[Getting Started](#2)**: Initial installation and configuration
- **[Development](#8)**: Development environment setup

---

