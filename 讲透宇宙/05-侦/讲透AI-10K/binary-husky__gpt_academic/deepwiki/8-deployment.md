<!-- source: DeepWiki mcp.deepwiki.com · repo binary-husky/gpt_academic · page 8 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-with-latex-arm.yml](.github/workflows/build-with-latex-arm.yml)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [docs/GithubAction+NoLocal](docs/GithubAction+NoLocal)
- [docs/GithubAction+NoLocal+AudioAssistant](docs/GithubAction+NoLocal+AudioAssistant)
- [docs/GithubAction+NoLocal+Latex](docs/GithubAction+NoLocal+Latex)
- [docs/GithubAction+NoLocal+Vectordb](docs/GithubAction+NoLocal+Vectordb)
- [docs/use_audio.md](docs/use_audio.md)

</details>



This document provides comprehensive guidance for deploying GPT Academic in various environments. It covers three primary deployment methods: direct Python execution, Docker containerization, and Docker Compose multi-scheme deployment. For configuration details about API keys, proxies, and UI settings, see [Configuration System](#7). For audio feature setup, additional steps are documented in section 8.4.

---

## Deployment Architecture Overview

```mermaid
graph TB
    subgraph "Deployment Methods"
        DirectPython["Direct Python Execution<br/>python main.py"]
        Docker["Docker Container<br/>docker run"]
        Compose["Docker Compose<br/>docker-compose up"]
    end
    
    subgraph "Docker Image Variants"
        NoLocal["gpt_academic_nolocal<br/>Dockerfile<br/>No local LLMs"]
        AudioAssist["gpt_academic_audio_assistant<br/>GithubAction+NoLocal+AudioAssistant<br/>+ ffmpeg + Aliyun SDK"]
        Latex["gpt_academic_with_latex<br/>GithubAction+NoLocal+Latex<br/>+ texlive + pdflatex"]
        Vectordb["gpt_academic_vectordb<br/>GithubAction+NoLocal+Vectordb<br/>+ torch + transformers + faiss"]
        WithChatGLM["gpt_academic_chatglm_moss<br/>+ ChatGLM/Qwen/MOSS models"]
        FullCap["gpt_academic_with_all_capacity<br/>+ CUDA + LaTeX + Models"]
    end
    
    subgraph "Configuration Sources"
        EnvVars["Environment Variables<br/>Highest Priority"]
        ConfigPrivate["config_private.py<br/>Medium Priority"]
        ConfigPublic["config.py<br/>Lowest Priority"]
    end
    
    subgraph "Runtime Requirements"
        Python["Python 3.12<br/>+ uv/pip"]
        Dependencies["requirements.txt<br/>Core dependencies"]
        OptionalDeps["Optional Dependencies<br/>nougat-ocr, ffmpeg, LaTeX"]
        WarmUp["warm_up_modules()<br/>check_proxy.py<br/>Tokenizer preload"]
    end
    
    subgraph "Network Exposure"
        HostNetwork["network_mode: host<br/>Linux only"]
        PortMapping["ports: WEB_PORT:WEB_PORT<br/>All systems"]
    end
    
    DirectPython --> Python
    DirectPython --> Dependencies
    DirectPython --> ConfigPublic
    
    Docker --> NoLocal
    Docker --> AudioAssist
    Docker --> Latex
    Docker --> Vectordb
    
    Compose --> NoLocal
    Compose --> WithChatGLM
    Compose --> FullCap
    Compose --> Latex
    Compose --> AudioAssist
    
    NoLocal --> EnvVars
    AudioAssist --> EnvVars
    Latex --> EnvVars
    
    NoLocal --> WarmUp
    AudioAssist --> WarmUp
    
    Compose --> HostNetwork
    Compose --> PortMapping
    
    Python --> OptionalDeps
    Dependencies --> OptionalDeps
```

**Sources:** [Dockerfile:1-41](), [docker-compose.yml:1-234](), [docs/GithubAction+NoLocal:1-37]()

---

## 8.1 Direct Python Deployment

Direct Python deployment executes `main.py` without containerization. This method is suitable for development environments and systems where Docker is not available.

### Installation Process

```mermaid
flowchart TD
    Start["Start Installation"]
    
    subgraph "Environment Setup"
        CloneRepo["git clone repository"]
        VenvChoice{"Virtual Environment?"}
        CreateVenv["Create venv/conda/uv env"]
        ActivateVenv["Activate environment"]
    end
    
    subgraph "Dependency Installation"
        InstallCore["pip install -r requirements.txt"]
        CheckOptional{"Optional Features?"}
        InstallAudio["pip install pyOpenSSL webrtcvad<br/>aliyun SDK"]
        InstallNougat["pip install nougat-ocr<br/>x86_64 only"]
        InstallLatex["apt-get install texlive"]
    end
    
    subgraph "Configuration"
        ConfigFile{"config_private.py exists?"}
        CreateConfig["Create config_private.py"]
        SetAPIKey["Set API_KEY"]
        SetProxy["Set USE_PROXY, proxies"]
        SetModel["Set LLM_MODEL"]
    end
    
    subgraph "Execution"
        WarmUpCheck["warm_up_modules()<br/>Preload tokenizers"]
        LaunchMain["python main.py"]
        BindPort["Bind to WEB_PORT<br/>default: 12345"]
    end
    
    Start --> CloneRepo
    CloneRepo --> VenvChoice
    VenvChoice -->|Yes| CreateVenv
    VenvChoice -->|No| InstallCore
    CreateVenv --> ActivateVenv
    ActivateVenv --> InstallCore
    
    InstallCore --> CheckOptional
    CheckOptional -->|Audio| InstallAudio
    CheckOptional -->|PDF OCR| InstallNougat
    CheckOptional -->|LaTeX| InstallLatex
    CheckOptional -->|No| ConfigFile
    InstallAudio --> ConfigFile
    InstallNougat --> ConfigFile
    InstallLatex --> ConfigFile
    
    ConfigFile -->|No| CreateConfig
    ConfigFile -->|Yes| SetAPIKey
    CreateConfig --> SetAPIKey
    SetAPIKey --> SetProxy
    SetProxy --> SetModel
    
    SetModel --> WarmUpCheck
    WarmUpCheck --> LaunchMain
    LaunchMain --> BindPort
```

**Sources:** [Dockerfile:24-32](), [docs/use_audio.md:1-64]()

### Dependency Management

The base `requirements.txt` includes core dependencies. Additional features require supplementary packages:

| Feature | Dependencies | Installation Command |
|---------|-------------|---------------------|
| Core | `requirements.txt` | `pip install -r requirements.txt` |
| Audio | `pyOpenSSL`, `webrtcvad`, `scipy`, `aliyun-nls-sdk` | `pip install pyOpenSSL webrtcvad scipy git+https://github.com/aliyun/alibabacloud-nls-python-sdk.git` |
| PDF OCR | `nougat-ocr` | `pip install nougat-ocr` (x86_64 only) |
| Vector DB | `torch`, `transformers`, `faiss-cpu`, `langchain`, `sentence-transformers` | `pip install torch transformers faiss-cpu langchain sentence-transformers` |

**Sources:** [Dockerfile:25-26](), [docs/GithubAction+NoLocal+AudioAssistant:25-28](), [docs/GithubAction+NoLocal+Vectordb:26-30](), [docs/use_audio.md:4-13]()

### Virtual Environment Options

Three virtual environment managers are supported:

1. **uv (Recommended)**: Fast Python package installer
   - `uv venv --python=3.12`
   - `uv pip install -r requirements.txt`

2. **venv (Built-in)**: Standard Python virtual environment
   - `python -m venv .venv`
   - `source .venv/bin/activate` (Linux/Mac)
   - `.venv\Scripts\activate` (Windows)

3. **conda**: Anaconda environment manager
   - `conda create -n gpt-academic python=3.12`
   - `conda activate gpt-academic`

**Sources:** [Dockerfile:26-27](), [docs/GithubAction+NoLocal:23-24]()

### Launch Commands

```bash
# Basic launch
python main.py

# With custom port
WEB_PORT=50923 python main.py

# With environment variables
API_KEY="sk-xxx" LLM_MODEL="gpt-4" python main.py
```

The application reads configuration from [config.py](), [config_private.py](), and environment variables in order of priority (see [Configuration Priority and Loading](#7.1)).

**Sources:** [Dockerfile:40](), [docker-compose.yml:75]()

---

## 8.2 Docker Deployment

Docker deployment provides isolated, reproducible environments. GPT Academic maintains multiple Docker image variants optimized for different use cases.

### Docker Image Architecture

```mermaid
graph TB
    subgraph "Base Images"
        UVBase["ghcr.io/astral-sh/uv:python3.12-bookworm<br/>+ uv package manager"]
        LatexBase["menghuan1918/ubuntu_uv_ctex:latest<br/>+ TeX Live + CTeX"]
    end
    
    subgraph "Image Layers"
        MirrorConfig["Layer 1: Mirror Configuration<br/>/etc/pip.conf<br/>Aliyun PyPI mirror"]
        SystemDeps["Layer 2: System Dependencies<br/>apt-get install ffmpeg"]
        WorkDir["Layer 3: Working Directory<br/>WORKDIR /gpt"]
        CoreDeps["Layer 4: Core Dependencies<br/>COPY requirements.txt<br/>uv pip install"]
        ProjectFiles["Layer 5: Project Files<br/>COPY . ."]
        WarmUpLayer["Layer 6: Module Warm-up<br/>warm_up_modules()"]
        Entrypoint["Layer 7: Entrypoint<br/>CMD python main.py"]
    end
    
    subgraph "Image Variants"
        NoLocalImage["gpt_academic_nolocal:master<br/>FROM uv:python3.12<br/>Minimal: 1.2GB"]
        AudioImage["gpt_academic_audio_assistant:master<br/>+ Aliyun SDK<br/>Size: 1.4GB"]
        LatexImage["gpt_academic_with_latex:master<br/>FROM ubuntu_uv_ctex<br/>+ pdflatex/xelatex<br/>Size: 3.5GB"]
        VectordbImage["gpt_academic_vectordb:master<br/>+ torch + transformers<br/>Size: 2.8GB"]
    end
    
    UVBase --> MirrorConfig
    LatexBase --> MirrorConfig
    
    MirrorConfig --> SystemDeps
    SystemDeps --> WorkDir
    WorkDir --> CoreDeps
    CoreDeps --> ProjectFiles
    ProjectFiles --> WarmUpLayer
    WarmUpLayer --> Entrypoint
    
    Entrypoint --> NoLocalImage
    Entrypoint --> AudioImage
    Entrypoint --> LatexImage
    Entrypoint --> VectordbImage
```

**Sources:** [Dockerfile:7-40](), [docs/GithubAction+NoLocal+Latex:6-36](), [docs/GithubAction+NoLocal+AudioAssistant:7-43]()

### Build Process

The Dockerfile implements layer caching to accelerate rebuilds:

```dockerfile
# Layer 1-2: System configuration (rarely changes)
FROM ghcr.io/astral-sh/uv:python3.12-bookworm
RUN echo '[global]' > /etc/pip.conf && \
    echo 'index-url = https://mirrors.aliyun.com/pypi/simple/' >> /etc/pip.conf

# Layer 3-4: Dependencies (changes occasionally)
COPY requirements.txt ./
RUN uv venv --python=3.12 && uv pip install -r requirements.txt

# Layer 5-6: Project files (changes frequently)
COPY . .
RUN python -c 'from check_proxy import warm_up_modules; warm_up_modules()'

# Layer 7: Entrypoint
CMD ["bash", "-c", "python main.py"]
```

**Build commands:**

```bash
# Build minimal image
docker build -t gpt-academic .

# Build with specific Dockerfile
docker build -t gpt-academic-latex -f docs/GithubAction+NoLocal+Latex .

# Build for ARM64
docker buildx build --platform linux/arm64 -f docs/GithubAction+NoLocal+Latex .
```

**Sources:** [Dockerfile:1-41](), [docs/GithubAction+NoLocal+Latex:1-36](), [.github/workflows/build-with-latex-arm.yml:43-50]()

### Run Commands

```bash
# Linux: host network mode (shares host networking)
docker run --rm -it --net=host gpt-academic

# All systems: port mapping
docker run --rm -it -e WEB_PORT=50923 -p 50923:50923 gpt-academic

# With environment variables
docker run --rm -it \
  -e API_KEY="sk-xxx" \
  -e LLM_MODEL="gpt-4" \
  -e USE_PROXY="True" \
  -p 12345:12345 \
  gpt-academic

# With volume mounts for persistence
docker run --rm -it \
  -v /host/arxiv_cache:/root/arxiv_cache \
  -v /host/gpt_log:/gpt/gpt_log \
  --net=host \
  gpt-academic
```

**Sources:** [Dockerfile:4-5](), [docker-compose.yml:8-11]()

### Image Variant Comparison

| Image | Base | Additional Packages | Use Case | Size |
|-------|------|-------------------|----------|------|
| `gpt_academic_nolocal` | uv:python3.12 | Core dependencies only | ChatGPT, Azure, Claude | ~1.2GB |
| `gpt_academic_audio_assistant` | uv:python3.12 | ffmpeg, aliyun-nls-sdk | Voice interaction | ~1.4GB |
| `gpt_academic_with_latex` | ubuntu_uv_ctex | texlive, pdflatex, xelatex | PDF translation, LaTeX compilation | ~3.5GB |
| `gpt_academic_vectordb` | uv:python3.12 | torch (CPU), transformers, faiss | Knowledge base, RAG | ~2.8GB |
| `gpt_academic_chatglm_moss` | CUDA base | ChatGLM, Qwen, MOSS | Local LLMs | ~8GB |
| `gpt_academic_with_all_capacity` | CUDA + LaTeX | All above | Full features | ~12GB |

**Sources:** [Dockerfile:1-2](), [docker-compose.yml:28-234]()

---

## 8.3 Docker Compose Schemes

Docker Compose provides six pre-configured deployment schemes in [docker-compose.yml:1-234](). Each scheme is isolated and only one should be active.

### Deployment Schemes Overview

```mermaid
graph LR
    subgraph "Scheme Selection"
        UserChoice{"User Requirements"}
    end
    
    subgraph "Scheme 0: Full Capability"
        FullCap["gpt_academic_with_all_capacity<br/>CUDA + LaTeX + Local Models<br/>Image: ghcr.io/.../with_all_capacity:master"]
        FullCapGPU["runtime: nvidia<br/>LOCAL_MODEL_DEVICE: cuda"]
    end
    
    subgraph "Scheme 1: No Local LLMs"
        NoLocal["gpt_academic_nolocalllms<br/>Online LLMs only<br/>Image: ghcr.io/.../gpt_academic_nolocal:master"]
        NoLocalNet["network_mode: host<br/>WEB_PORT: 22303"]
    end
    
    subgraph "Scheme 2: With ChatGLM"
        ChatGLM["gpt_academic_with_chatglm<br/>ChatGLM + Qwen + MOSS<br/>Image: ghcr.io/.../chatglm_moss:master"]
        ChatGLMGPU["runtime: nvidia<br/>devices: /dev/nvidia0"]
    end
    
    subgraph "Scheme 3: With RWKV"
        RWKV["gpt_academic_with_rwkv<br/>LLAMA + RWKV + Pangu<br/>Image: ghcr.io/.../jittorllms:master"]
        RWKVGPU["runtime: nvidia<br/>AVAIL_LLM_MODELS: jittorllms_*"]
    end
    
    subgraph "Scheme 4: With LaTeX"
        Latex["gpt_academic_with_latex<br/>LaTeX compilation support<br/>Image: ghcr.io/.../with_latex:master"]
        LatexCPU["No GPU required<br/>pdflatex/xelatex available"]
    end
    
    subgraph "Scheme 5: With Audio"
        Audio["gpt_academic_with_audio<br/>Voice interaction<br/>Image: ghcr.io/.../audio_assistant:master"]
        AudioCfg["ENABLE_AUDIO: True<br/>ALIYUN_APPKEY required"]
    end
    
    UserChoice -->|All features| FullCap
    UserChoice -->|Cloud only| NoLocal
    UserChoice -->|Chinese LLMs| ChatGLM
    UserChoice -->|JittorLLMs| RWKV
    UserChoice -->|PDF translation| Latex
    UserChoice -->|Voice chat| Audio
    
    FullCap --> FullCapGPU
    NoLocal --> NoLocalNet
    ChatGLM --> ChatGLMGPU
    RWKV --> RWKVGPU
    Latex --> LatexCPU
    Audio --> AudioCfg
```

**Sources:** [docker-compose.yml:1-234]()

### Scheme 0: Full Capability

Includes all features: CUDA support, LaTeX compilation, and local model inference. Recommended for production deployments with GPU resources.

```yaml
services:
  gpt_academic_full_capability:
    image: ghcr.io/binary-husky/gpt_academic_with_all_capacity:master
    environment:
      API_KEY: 'sk-xxx'
      LLM_MODEL: 'gpt-3.5-turbo'
      AVAIL_LLM_MODELS: '["gpt-3.5-turbo", "gpt-4", "chatglm"]'
      WEB_PORT: '12345'
    # runtime: nvidia  # Uncomment for GPU
    network_mode: "host"
    command: bash -c "python3 -u main.py"
```

**Configuration points:**
- `runtime: nvidia` and `deploy.resources.reservations.devices` for GPU access
- `LOCAL_MODEL_DEVICE: 'cuda'` for GPU-accelerated local models
- Image size: ~12GB due to CUDA libraries and LaTeX packages

**Sources:** [docker-compose.yml:28-76]()

### Scheme 1: No Local LLMs

Minimal deployment for cloud-based LLM services (ChatGPT, Azure, Claude, Spark, Qianfan). No GPU required.

```yaml
services:
  gpt_academic_nolocalllms:
    image: ghcr.io/binary-husky/gpt_academic_nolocal:master
    environment:
      API_KEY: 'sk-xxx'
      USE_PROXY: 'True'
      proxies: '{ "http": "socks5h://localhost:10880", "https": "socks5h://localhost:10880" }'
      LLM_MODEL: 'gpt-3.5-turbo'
      AVAIL_LLM_MODELS: '["gpt-3.5-turbo", "gpt-4", "sparkv2"]'
      WEB_PORT: '22303'
    network_mode: "host"
```

**Characteristics:**
- Smallest image size (~1.2GB)
- No local model dependencies
- Suitable for CPU-only servers
- Built from [Dockerfile:1-41]()

**Sources:** [docker-compose.yml:78-104]()

### Scheme 2: With ChatGLM/Qwen/MOSS

Deploys local Chinese language models with GPU acceleration.

```yaml
services:
  gpt_academic_with_chatglm:
    image: ghcr.io/binary-husky/gpt_academic_chatglm_moss:master
    environment:
      AVAIL_LLM_MODELS: '["chatglm", "qwen", "moss", "gpt-3.5-turbo"]'
      LOCAL_MODEL_DEVICE: 'cuda'
      WEB_PORT: '12303'
    runtime: nvidia
    devices:
      - /dev/nvidia0:/dev/nvidia0
    network_mode: "host"
```

**GPU configuration:**
- `runtime: nvidia` enables NVIDIA Container Runtime
- `devices: [/dev/nvidia0]` exposes specific GPU
- Alternative: Use `deploy.resources.reservations.devices` for multi-GPU selection

**Sources:** [docker-compose.yml:106-141]()

### Scheme 3: With RWKV/LLAMA/Pangu

Deploys JittorLLMs framework for RWKV, LLAMA, and Pangu models.

```yaml
services:
  gpt_academic_with_rwkv:
    image: ghcr.io/binary-husky/gpt_academic_jittorllms:master
    environment:
      AVAIL_LLM_MODELS: '["jittorllms_rwkv", "jittorllms_pangualpha", "jittorllms_llama"]'
      LOCAL_MODEL_DEVICE: 'cuda'
      WEB_PORT: '12305'
    runtime: nvidia
    devices:
      - /dev/nvidia0:/dev/nvidia0
```

**Note:** JittorLLMs models are prefixed with `jittorllms_` in `AVAIL_LLM_MODELS`.

**Sources:** [docker-compose.yml:143-174]()

### Scheme 4: With LaTeX

Adds LaTeX compilation capabilities for academic paper translation and formatting.

```yaml
services:
  gpt_academic_with_latex:
    image: ghcr.io/binary-husky/gpt_academic_with_latex:master
    # For ARM64: ghcr.io/binary-husky/gpt_academic_with_latex_arm:master
    environment:
      API_KEY: 'sk-xxx'
      WEB_PORT: '12303'
    network_mode: "host"
```

**Features:**
- Includes `texlive`, `pdflatex`, `xelatex`, `latexdiff`
- Supports [LaTeX Translation and Compilation](#5.2) plugins
- ARM64 image available for Apple Silicon and Raspberry Pi
- Built from [docs/GithubAction+NoLocal+Latex:1-36]()

**Sources:** [docker-compose.yml:176-201]()

### Scheme 5: With Audio

Enables voice interaction using Aliyun speech services.

```yaml
services:
  gpt_academic_with_audio:
    image: ghcr.io/binary-husky/gpt_academic_audio_assistant:master
    environment:
      ENABLE_AUDIO: 'True'
      ALIYUN_APPKEY: 'RoP1ZrM84DnAFkZK'
      ALIYUN_TOKEN: 'f37f30e0f9934c34a992f6f64f7eba4f'
      # Optional: Auto-refresh token
      # ALIYUN_ACCESSKEY: 'LTAI5q6...'
      # ALIYUN_SECRET: 'eHmI20A...'
      WEB_PORT: '12343'
    network_mode: "host"
```

**Audio configuration:**
- Requires Aliyun account with 智能语音交互 service
- `ALIYUN_TOKEN` expires periodically; set `ALIYUN_ACCESSKEY` and `ALIYUN_SECRET` for auto-refresh
- Detailed setup in [docs/use_audio.md:1-64]()
- Built from [docs/GithubAction+NoLocal+AudioAssistant:1-43]()

**Sources:** [docker-compose.yml:203-234](), [docs/use_audio.md:15-38]()

### Network Port Exposure Methods

Two methods for exposing `WEB_PORT`:

**Method 1: Host Network (Linux only)**
```yaml
network_mode: "host"
```
- Container shares host networking stack
- Access via `http://localhost:<WEB_PORT>`
- Not supported on Windows/MacOS due to Docker Desktop limitations

**Method 2: Port Mapping (All systems)**
```yaml
ports:
  - "12345:12345"  # Must match WEB_PORT
```
- Explicit port mapping from host to container
- Requires removing `network_mode: "host"`
- Access via `http://localhost:12345`

**Sources:** [docker-compose.yml:6-23](), [docker-compose.yml:66-71]()

---

## 8.4 Environment Variables for Deployment

All configuration in [config.py]() can be overridden via environment variables, following the priority chain: **Environment Variables > config_private.py > config.py** (see [Configuration Priority and Loading](#7.1)).

### Core Environment Variables

```mermaid
graph TB
    subgraph "LLM Configuration"
        APIKey["API_KEY<br/>Comma-separated keys<br/>e.g., sk-xxx,sk-yyy"]
        LLMModel["LLM_MODEL<br/>Default model<br/>e.g., gpt-3.5-turbo"]
        AvailModels["AVAIL_LLM_MODELS<br/>JSON list of available models<br/>['gpt-4', 'claude-3']"]
        AzureConfig["AZURE_CFG_ARRAY<br/>JSON array of Azure endpoints<br/>see 3.4"]
    end
    
    subgraph "Network Configuration"
        UseProxy["USE_PROXY<br/>True/False"]
        ProxiesDict["proxies<br/>JSON dict<br/>{'http': 'socks5h://...'}"]
        APIRedirect["API_URL_REDIRECT<br/>Custom API base URL"]
    end
    
    subgraph "Server Configuration"
        WebPort["WEB_PORT<br/>HTTP server port<br/>default: 12345"]
        WorkerNum["DEFAULT_WORKER_NUM<br/>Parallel request threads<br/>default: 3"]
        Authentication["AUTHENTICATION<br/>User credentials<br/>[('user', 'pass')]"]
    end
    
    subgraph "Feature Flags"
        EnableAudio["ENABLE_AUDIO<br/>Voice interaction<br/>default: False"]
        AddWaifu["ADD_WAIFU<br/>Live2D mascot<br/>default: False"]
        LocalDevice["LOCAL_MODEL_DEVICE<br/>cuda/cpu<br/>default: cpu"]
    end
    
    subgraph "Audio Configuration"
        AliyunAppKey["ALIYUN_APPKEY<br/>Aliyun speech service"]
        AliyunToken["ALIYUN_TOKEN<br/>Auth token"]
        AliyunAccessKey["ALIYUN_ACCESSKEY<br/>For auto token refresh"]
        AliyunSecret["ALIYUN_SECRET<br/>For auto token refresh"]
    end
    
    APIKey --> LLMModel
    LLMModel --> AvailModels
    AvailModels --> AzureConfig
    
    UseProxy --> ProxiesDict
    ProxiesDict --> APIRedirect
    
    WebPort --> WorkerNum
    WorkerNum --> Authentication
    
    EnableAudio --> LocalDevice
    LocalDevice --> AddWaifu
    
    EnableAudio -.->|Requires| AliyunAppKey
    AliyunAppKey --> AliyunToken
    AliyunToken -.->|Optional| AliyunAccessKey
    AliyunAccessKey --> AliyunSecret
```

**Sources:** [docker-compose.yml:34-54](), [docker-compose.yml:85-96](), [docs/use_audio.md:22-38]()

### Critical Environment Variables Table

| Variable | Type | Default | Description | Example |
|----------|------|---------|-------------|---------|
| `API_KEY` | String | (required) | Comma-separated API keys | `"sk-xxx,sk-yyy"` |
| `LLM_MODEL` | String | `gpt-3.5-turbo` | Default LLM model | `"gpt-4"` |
| `AVAIL_LLM_MODELS` | JSON List | `["gpt-3.5-turbo"]` | Available models in UI dropdown | `'["gpt-4", "claude-3"]'` |
| `WEB_PORT` | Integer | `12345` | HTTP server port | `"50923"` |
| `USE_PROXY` | Boolean | `False` | Enable proxy | `"True"` |
| `proxies` | JSON Dict | `None` | Proxy configuration | `'{"http": "socks5h://localhost:10880"}'` |
| `DEFAULT_WORKER_NUM` | Integer | `3` | Parallel request threads | `"20"` |
| `LOCAL_MODEL_DEVICE` | String | `cpu` | Local model device | `"cuda"` |
| `ENABLE_AUDIO` | Boolean | `False` | Enable voice features | `"True"` |

**Sources:** [docker-compose.yml:36-48](), [docker-compose.yml:87-96]()

### Provider-Specific Environment Variables

**Azure OpenAI:**
```bash
AZURE_CFG_ARRAY='[{
  "api_key": "xxx",
  "api_version": "2024-02-15-preview",
  "azure_endpoint": "https://xxx.openai.azure.com/",
  "model": "gpt-4-turbo",
  "model_name": "gpt-4"
}]'
```
See [Azure OpenAI Integration](#3.4) for detailed configuration.

**Baidu Qianfan:**
```bash
BAIDU_CLOUD_API_KEY="bTUtwEAveBrQipEowUvDwYWq"
BAIDU_CLOUD_SECRET_KEY="jqXtLvXiVw6UNdjliATTS61rllG8Iuni"
```

**Xunfei Spark:**
```bash
XFYUN_APPID="53a8d816"
XFYUN_API_SECRET="MjMxNDQ4NDE4MzM0OSNlNjQ2NTlhMTkx"
XFYUN_API_KEY="95ccdec285364869d17b33e75ee96447"
```

**Aliyun Audio:**
```bash
ALIYUN_APPKEY="RoP1ZrM84DnAFkZK"
ALIYUN_TOKEN="f37f30e0f9934c34a992f6f64f7eba4f"
# Optional for auto-refresh:
ALIYUN_ACCESSKEY="LTAI5q6BrFUzoRXVGUWnekh1"
ALIYUN_SECRET="eHmI20AVWIaQZ0CiTD2bGQVsaP9i68"
```

**Sources:** [docker-compose.yml:41-53](), [docs/use_audio.md:22-38]()

### Docker Run Example with Environment Variables

```bash
docker run --rm -it \
  -e API_KEY="sk-xxx,sk-yyy" \
  -e LLM_MODEL="gpt-4" \
  -e AVAIL_LLM_MODELS='["gpt-3.5-turbo", "gpt-4", "claude-3"]' \
  -e USE_PROXY="True" \
  -e proxies='{"http": "socks5h://localhost:10880", "https": "socks5h://localhost:10880"}' \
  -e WEB_PORT="12345" \
  -e DEFAULT_WORKER_NUM="20" \
  -e THEME="Chuanhu-Small-and-Beautiful" \
  -e AUTHENTICATION='[("admin", "password123")]' \
  -p 12345:12345 \
  ghcr.io/binary-husky/gpt_academic_nolocal:master
```

**Sources:** [Dockerfile:5](), [docker-compose.yml:87-96]()

### Volume Mounts for Persistence

Recommended volume mounts to persist data across container restarts:

```bash
docker run -v /host/arxiv_cache:/root/arxiv_cache \
           -v /host/gpt_log:/gpt/gpt_log \
           -v /host/private_upload:/gpt/private_upload \
           ghcr.io/binary-husky/gpt_academic_nolocal:master
```

| Container Path | Purpose | Description |
|----------------|---------|-------------|
| `/root/arxiv_cache` | ArXiv cache | Downloaded papers and translations (see `ARXIV_CACHE_DIR` in [7.5](#7.5)) |
| `/gpt/gpt_log` | Logs and outputs | `PATH_LOGGING`, download zone, work folders |
| `/gpt/private_upload` | User uploads | `PATH_PRIVATE_UPLOAD`, uploaded files per user |

**Sources:** [docs/GithubAction+NoLocal+Latex:4]()

### GPU Configuration for Docker

**Method 1: NVIDIA Docker Runtime (docker-compose.yml)**
```yaml
runtime: nvidia
devices:
  - /dev/nvidia0:/dev/nvidia0
```

**Method 2: Docker Compose Deploy Syntax**
```yaml
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          count: 1  # or 'all'
          capabilities: [gpu]
```

**Method 3: Docker Run Command**
```bash
docker run --gpus all \
  -e LOCAL_MODEL_DEVICE="cuda" \
  ghcr.io/binary-husky/gpt_academic_chatglm_moss:master
```

**Sources:** [docker-compose.yml:56-64](), [docker-compose.yml:126-129]()

---

## Deployment Checklist

Before launching in production, verify:

1. **Configuration**
   - [ ] `API_KEY` set for chosen LLM provider
   - [ ] `USE_PROXY` and `proxies` configured if behind firewall
   - [ ] `AUTHENTICATION` set for multi-user deployments
   - [ ] `WEB_PORT` not conflicting with other services

2. **Resource Requirements**
   - [ ] Python 3.12 installed (direct deployment)
   - [ ] Docker installed and running (container deployment)
   - [ ] NVIDIA Docker runtime installed (if using GPU)
   - [ ] Sufficient disk space for Docker images

3. **Optional Features**
   - [ ] Audio: Aliyun credentials configured ([docs/use_audio.md]())
   - [ ] LaTeX: Using appropriate image variant
   - [ ] Local LLMs: GPU driver and CUDA libraries installed

4. **Network Configuration**
   - [ ] Firewall allows `WEB_PORT` access
   - [ ] Proxy settings tested with `check_proxy.py`
   - [ ] SSL certificates configured (production HTTPS)

5. **Persistence**
   - [ ] Volume mounts configured for user data
   - [ ] Backup strategy for `arxiv_cache` and `gpt_log`
   - [ ] Log rotation configured for long-running instances

**Sources:** [docker-compose.yml:1-234](), [Dockerfile:1-41](), [docs/use_audio.md:1-64]()

---

