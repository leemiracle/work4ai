<!-- source: DeepWiki mcp.deepwiki.com · repo AIDC-AI/Pixelle-Video · page 6 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/postCreate.sh](.devcontainer/postCreate.sh)
- [.devcontainer/postStart.sh](.devcontainer/postStart.sh)
- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [NOTICE](NOTICE)
- [docker-compose.yml](docker-compose.yml)
- [docker-start.sh](docker-start.sh)
- [packaging/windows/config/build_config.yaml](packaging/windows/config/build_config.yaml)

</details>



This document provides an overview of deployment strategies for Pixelle-Video, covering the three primary deployment methods and their common infrastructure requirements. Pixelle-Video supports flexible deployment across development and production environments through Docker containerization, Windows portable packages, and source installation.

For detailed step-by-step instructions for each deployment method, see:
- Docker deployment: [Docker Deployment](#6.1)
- Windows portable package: [Windows Portable Package](#6.2)
- Source installation: [Source Installation](#6.3)
- Production best practices: [Production Considerations](#6.4)

For configuration details, see [Configuration Basics](#2.3) and [Configuration Management](#5.1).

---

## Deployment Methods Overview

Pixelle-Video provides three deployment strategies optimized for different use cases:

| Method | Best For | Isolation | Setup Complexity | Platform Support |
|--------|----------|-----------|------------------|------------------|
| **Docker** | Production, multi-service, cloud | Complete (containers) | Medium | Linux, macOS, Windows |
| **Windows Portable** | End users, zero-config | Process-level | Minimal (one-click) | Windows 10/11 64-bit |
| **Source Installation** | Development, customization | Virtual environment | High (manual deps) | Linux, macOS, Windows |

### Docker Deployment

Docker deployment provides complete isolation through containerization, running separate API and Web UI services with shared volumes for configuration and output.

**Key characteristics:**
- Multi-service architecture with separate API (`pixelle-video-api`) and Web (`pixelle-video-web`) containers [docker-compose.yml:36-37](), [docker-compose.yml:76-77]()
- Shared volumes for `config.yaml`, `data/`, and `output/` directories [docker-compose.yml:49-56](), [docker-compose.yml:91-98]()
- Health checks and automatic restart policies [docker-compose.yml:61-67](), [docker-compose.yml:105-111]()
- Support for China mirrors via `USE_CN_MIRROR` build argument [Dockerfile:8](), [docker-compose.yml:40-42]()

**Entry point:** [docker-compose.yml:1-122]()

### Windows Portable Package

Windows portable package provides zero-configuration deployment with embedded Python runtime, FFmpeg binaries, and launcher scripts. Users simply extract and run `start.bat`.

**Key characteristics:**
- Embedded Python 3.11 runtime with pre-installed dependencies [packaging/windows/config/build_config.yaml:10-12]()
- Portable FFmpeg binaries in `tools/ffmpeg/bin/` [packaging/windows/config/build_config.yaml:17-19]()
- Single-click launcher via `start.bat`
- Automatic port selection for multiple instances
- `PIXELLE_VIDEO_ROOT` environment variable automatically set

**Build process:** [packaging/windows/build.py:1-691]()

### Source Installation

Source installation provides maximum flexibility for development and customization, using `uv` package manager for dependency management.

**Key characteristics:**
- Manual dependency installation using `uv sync` [devcontainer/postCreate.sh:52]()
- Direct access to source code for modification
- Hot-reload support for development
- Manual FFmpeg and Chromium installation required [devcontainer/postCreate.sh:29](), [devcontainer/postCreate.sh:56]()

**Entry points:** [start_web.bat:1-42](), [start_web.sh:1-10]()

Sources: [Dockerfile:1-84](), [docker-compose.yml:1-122](), [packaging/windows/build.py:50-98](), [packaging/windows/templates/start.bat:1-43](), [start_web.bat:1-42](), [devcontainer/postCreate.sh:29](), [devcontainer/postCreate.sh:52](), [devcontainer/postCreate.sh:56]()

---

## Deployment Architecture

```mermaid
graph TB
    subgraph Docker["Docker Deployment"]
        DockerCompose["docker-compose.yml<br/>Multi-service orchestration"]
        Dockerfile["Dockerfile<br/>python:3.11-slim base"]
        
        DockerCompose --> APIContainer["pixelle-video-api<br/>Port 8000<br/>FastAPI"]
        DockerCompose --> WebContainer["pixelle-video-web<br/>Port 8501<br/>Streamlit"]
        
        APIContainer --> SharedVolumes["Shared Volumes"]
        WebContainer --> SharedVolumes
        
        SharedVolumes --> ConfigYaml["config.yaml<br/>Configuration"]
        SharedVolumes --> DataDir["data/<br/>Custom resources"]
        SharedVolumes --> OutputDir["output/<br/>Generated videos"]
    end
    
    subgraph Windows["Windows Portable Package"]
        BuildScript["packaging/windows/build.py<br/>Package builder"]
        
        BuildScript --> PythonEmbed["python/python311/<br/>Embedded Python 3.11"]
        BuildScript --> FFmpegPortable["tools/ffmpeg/bin/<br/>Portable FFmpeg"]
        BuildScript --> AppCode["Pixelle-Video/<br/>Application code"]
        
        StartBat["start.bat<br/>Launcher script"] --> SetEnv["Set PIXELLE_VIDEO_ROOT<br/>Set PATH for Python+FFmpeg"]
        SetEnv --> LaunchStreamlit["python.exe -m streamlit run"]
    end
    
    subgraph Source["Source Installation"]
        UVSync["uv sync<br/>Install dependencies"]
        
        StartWebBat["start_web.bat or<br/>start_web.sh"]
        
        StartWebBat --> UVRun["uv run streamlit run<br/>web/app.py"]
        
        ManualFFmpeg["System FFmpeg<br/>apt/brew/chocolatey"]
        ManualChrome["System Chromium<br/>For html2image"]
    end
    
    subgraph Common["Common Infrastructure"]
        RootPath["PIXELLE_VIDEO_ROOT<br/>Environment variable"]
        ResourceSystem["Resource Resolution<br/>data/* overrides defaults"]
        ConfigManagement["Configuration<br/>config.yaml hot-reload"]
        
        RootPath --> OSUtil["pixelle_video/utils/os_util.py<br/>get_pixelle_video_root_path()"]
        OSUtil --> ResourceSystem
    end
    
    Docker --> Common
    Windows --> Common
    Source --> Common
    
    style DockerCompose fill:#f9f9f9
    style StartBat fill:#f9f9f9
    style UVSync fill:#f9f9f9
    style RootPath fill:#fff3cd
```

**Deployment Method Characteristics**

This diagram illustrates the three deployment methods and their shared infrastructure:

- **Docker**: Uses containerized services defined in `docker-compose.yml`, with volumes mounting `config.yaml`, `data/`, and `output/` directories [docker-compose.yml:49-56](), [docker-compose.yml:91-98]()
- **Windows Portable**: Built by `build.py`, bundles embedded Python and FFmpeg, sets `PIXELLE_VIDEO_ROOT` in `start.bat` [packaging/windows/build.py:603-659](), [packaging/windows/templates/start.bat:22]()
- **Source**: Uses `uv` for dependency management, requires manual system dependency installation [devcontainer/postCreate.sh:52]()

All methods converge on common infrastructure: the `PIXELLE_VIDEO_ROOT` environment variable for path resolution, resource override system (`data/*` takes precedence over defaults), and configuration hot-reload.

Sources: [docker-compose.yml:1-122](), [Dockerfile:1-84](), [packaging/windows/templates/start.bat:1-43](), [pixelle_video/utils/os_util.py:27-44](), [pixelle_video/utils/os_util.py:330-377](), [packaging/windows/build.py:603-659](), [devcontainer/postCreate.sh:52]()

---

## Critical Environment Variable: PIXELLE_VIDEO_ROOT

The `PIXELLE_VIDEO_ROOT` environment variable is **critical** for reliable path resolution across all deployment methods. It defines the project root directory and is used by all path utilities.

### How It Works

```mermaid
graph LR
    subgraph "Path Resolution Flow"
        AppCode["Application Code<br/>Requests resource path"]
        
        GetRootPath["get_pixelle_video_root_path()<br/>os_util.py:27-44"]
        
        CheckEnv{"PIXELLE_VIDEO_ROOT<br/>environment variable<br/>set?"}
        
        UseEnv["Use env var path<br/>Reliable, explicit"]
        UseCwd["Fallback to cwd()<br/>Development only"]
        
        ResolveResource["get_resource_path()<br/>os_util.py:330-377"]
        
        CheckCustom{"Resource exists in<br/>data/*?"}
        
        UseCustom["Use custom resource<br/>data/resource"]
        UseDefault["Use default resource<br/>resource/"]
        
        AppCode --> GetRootPath
        GetRootPath --> CheckEnv
        CheckEnv -->|Yes| UseEnv
        CheckEnv -->|No| UseCwd
        UseEnv --> ResolveResource
        UseCwd --> ResolveResource
        
        ResolveResource --> CheckCustom
        CheckCustom -->|Yes| UseCustom
        CheckCustom -->|No| UseDefault
    end
    
    style CheckEnv fill:#fff3cd
    style UseEnv fill:#d4edda
    style UseCwd fill:#f8d7da
```

**Path Resolution Architecture**

The `PIXELLE_VIDEO_ROOT` environment variable determines the base path for all resource resolution. When set (recommended for all deployments), it provides reliable, explicit path resolution. When not set, the system falls back to `cwd()` which only works reliably in development environments.

Resources are then resolved with a two-tier priority system: custom resources in `data/*` override default resources in the root directory.

Sources: [pixelle_video/utils/os_util.py:27-44](), [pixelle_video/utils/os_util.py:330-377]()

### Environment Variable Configuration by Deployment Method

| Deployment Method | How PIXELLE_VIDEO_ROOT is Set | Configuration File |
|-------------------|--------------------------------|-------------------|
| **Docker** | Automatically set via container `WORKDIR=/app` | [Dockerfile:11]() |
| **Windows Portable** | Set by `start.bat` to `%~dp0Pixelle-Video` | [packaging/windows/templates/start.bat:22]() |
| **Source Installation** | Must be manually exported or set in shell profile | User responsibility |

### Code Implementation

The path resolution system is implemented in `os_util.py`:

**Primary function:**
```python
def get_pixelle_video_root_path() -> str:
    """Get Pixelle-Video root path using environment variable"""
    env_root = os.environ.get("PIXELLE_VIDEO_ROOT")
    if env_root and Path(env_root).exists():
        return str(Path(env_root).resolve())
    return str(Path.cwd())  # Fallback for development
```

**Usage in resource resolution:**
```python
def get_resource_path(resource_type: Literal["bgm", "templates", "workflows"], 
                     *paths: str) -> str:
    """Get resource path with custom override support
    
    Priority: data/{resource_type}/*paths > {resource_type}/*paths
    """
    custom_path = get_data_path(resource_type, *paths)  # Uses PIXELLE_VIDEO_ROOT
    default_path = get_root_path(resource_type, *paths)  # Uses PIXELLE_VIDEO_ROOT
    
    if os.path.exists(custom_path):
        return custom_path
    if os.path.exists(default_path):
        return default_path
    raise FileNotFoundError(...)
```

Sources: [pixelle_video/utils/os_util.py:27-44](), [pixelle_video/utils/os_util.py:330-377](), [Dockerfile:11](), [packaging/windows/templates/start.bat:22]()

---

## Resource Override System

Pixelle-Video implements a two-tier resource resolution system that allows custom resources to override defaults without modifying the core installation.

### Resource Priority

```
Priority 1 (Highest): data/{resource_type}/*
Priority 2 (Default):  {resource_type}/*
```

This enables users to:
- Add custom background music without modifying `bgm/`
- Create custom templates without modifying `templates/`
- Define custom workflows without modifying `workflows/`

### Resource Types and Locations

| Resource Type | Default Location | Custom Override Location | Purpose |
|---------------|------------------|--------------------------|---------|
| `bgm` | `bgm/*.mp3` | `data/bgm/*.mp3` | Background music files |
| `templates` | `templates/{size}/*.html` | `data/templates/{size}/*.html` | HTML frame templates |
| `workflows` | `workflows/{target}/*.json` | `data/workflows/{target}/*.json` | ComfyUI workflow definitions |

### Docker Volume Mounting

In Docker deployments, the `data/` directory is mounted as a volume, persisting custom resources across container restarts:

```yaml
volumes:
  - ./config.yaml:/app/config.yaml
  - ./data:/app/data
  - ./output:/app/output
```

Default resources (`bgm/`, `templates/`, `workflows/`) are baked into the Docker image, while custom resources in `data/` override them at runtime.

Sources: [docker-compose.yml:49-56](), [docker-compose.yml:91-98](), [pixelle_video/utils/os_util.py:330-377](), [pixelle_video/utils/os_util.py:380-427]()

---

## System Dependencies

All deployment methods require the following system dependencies:

### Required Dependencies

| Dependency | Purpose | Installation Method |
|------------|---------|---------------------|
| **Python 3.11+** | Application runtime | Docker: included in image<br/>Windows: embedded in package<br/>Source: manual install |
| **FFmpeg** | Video/audio processing | Docker: `apt-get install ffmpeg`<br/>Windows: bundled in `tools/ffmpeg/bin/`<br/>Source: system package manager |
| **Chromium** | HTML rendering (html2image) | Docker: `playwright install --with-deps chromium`<br/>Windows: uses system Chrome<br/>Source: `uv run playwright install --with-deps chromium` |
| **CJK Fonts** | Chinese/Japanese/Korean text | Docker: `fonts-noto-cjk`<br/>Windows/Source: system fonts |

### Docker System Dependencies

The Dockerfile installs all required system dependencies:

```dockerfile
# Install system dependencies
# - curl: for health checks and downloads
# - ffmpeg: for video/audio processing
# - fonts-noto-cjk: for CJK character support
RUN apt-get update && apt-get install -y \
    curl \
    ffmpeg \
    fonts-noto-cjk \
    && rm -rf /var/lib/apt/lists/*
```
Chromium is installed via `playwright install --with-deps chromium` later in the Dockerfile [Dockerfile:54]().

Sources: [Dockerfile:24-28](), [Dockerfile:54]()

### Windows Portable Dependencies

The Windows package builder (`build.py`) downloads and bundles Python and FFmpeg:

**Python embedded distribution:**
- Version: 3.11.9 [packaging/windows/config/build_config.yaml:10]()
- Source: `python.org/ftp/python/` or China mirror [packaging/windows/config/build_config.yaml:11-12]()
- Extracted to: `python/python311/`

**FFmpeg portable:**
- Version: 6.1.1 [packaging/windows/config/build_config.yaml:17]()
- Source: BtbN/FFmpeg-Builds GitHub releases [packaging/windows/config/build_config.yaml:18-19]()
- Extracted to: `tools/ffmpeg/bin/`

The `start.bat` launcher sets the PATH to include both:

```batch
set "PYTHON_HOME=%~dp0python\python311"
set "PATH=%PYTHON_HOME%;%PYTHON_HOME%\Scripts;%~dp0tools\ffmpeg\bin;%PATH%"
```

Sources: [packaging/windows/config/build_config.yaml:9-28](), [packaging/windows/templates/start.bat:10-12](), [packaging/windows/build.py:232-267]()

---

## Configuration Management

All deployment methods share the same configuration system based on `config.yaml`:

### Configuration File Structure

```yaml
llm:
  provider: "openai"
  api_key: "${OPENAI_API_KEY}"
  base_url: "https://api.openai.com/v1"
  model: "gpt-4o"

comfyui:
  selfhost:
    base_url: "http://127.0.0.1:8188"
  runninghub:
    api_key: "${RUNNINGHUB_API_KEY}"
    base_url: "https://cloud.runninghub.ai"

tts:
  method: "edge"  # or "comfyui"
```

### Configuration by Deployment Method

**Docker:**
- Config mounted as volume: `./config.yaml:/app/config.yaml` [docker-compose.yml:49]()
- Edit on host, changes reflected in container immediately
- Web UI can save configuration changes back to mounted file

**Windows Portable:**
- Config located in `Pixelle-Video/config.yaml`
- Created from `config.example.yaml` on first run [docker-start.sh:17-20]()
- Web UI provides configuration interface

**Source Installation:**
- Config in project root: `config.yaml`
- Copy from `config.example.yaml`: `cp config.example.yaml config.yaml`
- Hot-reload supported in Web UI

### Environment Variable Overrides

Configuration values support environment variable substitution using `${VAR_NAME}` syntax:

```yaml
llm:
  api_key: "${OPENAI_API_KEY}"  # Reads from environment
```

This enables:
- Secrets management via environment variables
- Different configurations per deployment environment
- Docker secrets integration

Sources: [docker-compose.yml:49](), [docker-compose.yml:91](), [docker-start.sh:17-20]()

---

## Deployment Decision Guide

```mermaid
graph TD
    Start["Choose Deployment Method"]
    
    Start --> Q1{"Development or<br/>Production?"}
    
    Q1 -->|Development| Q2{"Need to modify<br/>source code?"}
    Q1 -->|Production| Q3{"What platform?"}
    
    Q2 -->|Yes| SourceDev["Source Installation<br/>uv sync + manual deps<br/>Hot-reload enabled"]
    Q2 -->|No| DockerDev["Docker<br/>Fast setup<br/>Isolated environment"]
    
    Q3 -->|"Linux/macOS/Cloud"| DockerProd["Docker Deployment<br/>Multi-service<br/>Auto-restart<br/>Health checks"]
    Q3 -->|"Windows Desktop"| Q4{"Technical user?"}
    
    Q4 -->|"Yes (developer)"| DockerWin["Docker on Windows<br/>or Source Installation"]
    Q4 -->|"No (end user)"| WindowsPortable["Windows Portable<br/>One-click start<br/>Zero config"]
    
    SourceDev --> Setup1["Setup:<br/>1. uv sync<br/>2. Install FFmpeg<br/>3. Install Chromium<br/>4. cp config.example.yaml config.yaml<br/>5. uv run streamlit run web/app.py"]
    
    DockerDev --> Setup2["Setup:<br/>1. cp config.example.yaml config.yaml<br/>2. docker-compose up -d"]
    
    DockerProd --> Setup3["Setup:<br/>1. Configure config.yaml<br/>2. docker-compose up -d<br/>3. Configure reverse proxy<br/>4. Setup monitoring"]
    
    WindowsPortable --> Setup4["Setup:<br/>1. Extract ZIP<br/>2. Double-click start.bat<br/>3. Configure in Web UI"]
    
    DockerWin --> Setup5["Setup:<br/>Docker: docker-compose up -d<br/>Source: uv sync + start"]
    
    style Start fill:#f9f9f9
    style SourceDev fill:#e3f2fd
    style DockerDev fill:#e3f2fd
    style DockerProd fill:#e8f5e9
    style WindowsPortable fill:#fff3e0
    style DockerWin fill:#f3e5f5
```

**Deployment Decision Tree**

This decision tree helps select the appropriate deployment method based on use case, technical expertise, and platform requirements. Development scenarios benefit from source installation for hot-reload or Docker for isolation. Production deployments on servers should use Docker for reliability, while Windows end users should use the portable package for simplicity.

Sources: [docker-compose.yml:1-122](), [packaging/windows/templates/README.txt:1-104](), [start_web.bat:1-42]()

---

## Port Management and Multi-Instance Support

### Default Ports

| Service | Default Port | Override Method |
|---------|--------------|-----------------|
| Web UI (Streamlit) | 8501 | `--server.port` flag or `STREAMLIT_SERVER_PORT` env var [docker-compose.yml:84-85]() |
| API (FastAPI) | 8000 | `--port` flag in startup command [docker-compose.yml:43]() |

### Multi-Instance Support

**Streamlit automatic port selection:**
Streamlit automatically selects the next available port if 8501 is occupied, enabling multiple instances to run simultaneously:

```
First instance:  http://localhost:8501
Second instance: http://localhost:8502
Third instance:  http://localhost:8503
```

This is particularly useful for:
- Running multiple video generation tasks in parallel
- Testing different configurations
- Multi-user scenarios on same machine

**Docker port mapping:**
Docker deployments can map different host ports to avoid conflicts:

```yaml
services:
  web:
    ports:
      - "8501:8501"  # Change left side to use different host port
  api:
    ports:
      - "8000:8000"  # Change left side to use different host port
```

Sources: [docker-compose.yml:45](), [docker-compose.yml:87]()

---

## Health Checks and Monitoring

### Docker Health Checks

Both API and Web services implement health checks in Docker deployments:

**API health check:**
```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 10s
```

**Web UI health check:**
```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:8501/_stcore/health"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 15s
```

### Restart Policies

Docker services are configured with `restart: unless-stopped`, ensuring:
- Automatic recovery from crashes
- Services start on system boot
- Manual stops are respected

### Log Management

Docker logs are configured with rotation to prevent disk space issues:

```yaml
logging:
  driver: "json-file"
  options:
    max-size: "10m"
    max-file: "3"
```

This retains the last 3 log files of up to 10MB each, for a maximum of 30MB per service.

Sources: [docker-compose.yml:61-72](), [docker-compose.yml:105-116]()

---

## Build System for Windows Portable Package

The Windows portable package is built using an automated Python script that downloads dependencies, prepares the environment, and creates a self-contained distribution.

### Build Process Overview

```mermaid
graph TB
    Start["python build.py<br/>--cn-mirror optional"]
    
    Config["Load build_config.yaml<br/>Package metadata<br/>Python/FFmpeg versions"]
    
    Start --> Config
    
    subgraph "Download Phase"
        DownloadPython["Download Python 3.11<br/>Embedded distribution<br/>From python.org or mirror"]
        DownloadFFmpeg["Download FFmpeg<br/>Portable build<br/>From BtbN/FFmpeg-Builds"]
        
        Config --> DownloadPython
        Config --> DownloadFFmpeg
    end
    
    subgraph "Extract Phase"
        ExtractPython["Extract to<br/>build/python/python311/"]
        ExtractFFmpeg["Extract to<br/>build/tools/ffmpeg/bin/"]
        
        DownloadPython --> ExtractPython
        DownloadFFmpeg --> ExtractFFmpeg
    end
    
    subgraph "Prepare Phase"
        EnableSite["Modify python311._pth<br/>Uncomment 'import site'"]
        InstallPip["Install pip<br/>get-pip.py"]
        InstallDeps["Install dependencies<br/>uv pip install -e ."]
        
        ExtractPython --> EnableSite
        EnableSite --> InstallPip
        InstallPip --> InstallDeps
    end
    
    subgraph "Copy Phase"
        CopyProject["Copy project files<br/>to build/Pixelle-Video/<br/>Exclude: .git, venv, output, etc"]
        CopyTemplates["Generate launcher scripts<br/>start.bat, README.txt<br/>Replace {VERSION} placeholders"]
        CreateDirs["Create empty dirs<br/>data/, output/"]
        
        InstallDeps --> CopyProject
        CopyProject --> CopyTemplates
        CopyTemplates --> CreateDirs
    end
    
    subgraph "Package Phase"
        CreateZip["Create ZIP archive<br/>Package-vX.X.X-win64.zip"]
        GenerateSHA["Generate SHA256 checksum<br/>*.zip.sha256"]
        
        CreateDirs --> CreateZip
        CreateZip --> GenerateSHA
    end
    
    GenerateSHA --> Done["Build Complete<br/>Output: dist/windows/"]
    
    style Start fill:#f9f9f9
    style Config fill:#fff3cd
    style Done fill:#d4edda
```

**Windows Package Build Pipeline**

The build script (`packaging/windows/build.py`) orchestrates the complete package creation process:

1. **Download Phase**: Fetches Python embedded distribution and FFmpeg portable binaries, with optional China mirror support [packaging/windows/config/build_config.yaml:11-12](), [packaging/windows/config/build_config.yaml:18-19]()
2. **Extract Phase**: Extracts archives to standard locations within the build directory
3. **Prepare Phase**: Configures Python environment by enabling site-packages and installing project dependencies
4. **Copy Phase**: Copies project files while excluding development artifacts, generates launcher scripts from templates [packaging/windows/config/build_config.yaml:30-57]()
5. **Package Phase**: Creates compressed ZIP archive with SHA256 checksum for integrity verification [packaging/windows/config/build_config.yaml:64-66]()

The resulting package is completely self-contained, requiring no additional installations on the target Windows system.

Sources: [packaging/windows/build.py:603-659](), [packaging/windows/config/build_config.yaml:1-86]()

### Build Configuration

The build process is controlled by `build_config.yaml`:

**Key configuration sections:**

```yaml
python:
  version: "3.11.9"
  download_url: "https://www.python.org/ftp/python/..."
  mirror_url: "https://mirrors.huaweicloud.com/python/..."

ffmpeg:
  version: "6.1.1"
  download_url: "https://github.com/BtbN/FFmpeg-Builds/..."

build:
  exclude_patterns:
    - ".git"
    - "__pycache__"
    - "output/*"
    - "config.yaml"  # User-specific, not included
  use_uv: true
  pre_install_deps: true
  create_zip: true

mirrors:
  use_cn_mirror: false  # Override with --cn-mirror flag
  pypi_mirror: "https://pypi.tuna.tsinghua.edu.cn/simple"
```

Sources: [packaging/windows/config/build_config.yaml:1-86]()

### Cross-Platform Build Support

The build script supports building Windows packages on non-Windows systems (Linux/macOS):

**Cross-platform strategy:**
- Cannot execute `python.exe` on non-Windows hosts
- Uses system Python 3.11+ to install dependencies to target directory
- Installs packages using `pip install --target` pointing to embedded Python's `site-packages`

**Python version finder:**
The script searches for suitable Python 3.11+ in common locations:

```python
def _find_suitable_python(self) -> Optional[str]:
    candidates = [
        '/opt/homebrew/bin/python3',       # Homebrew
        '/usr/local/bin/python3',          # Manual install
        shutil.which('python3.11'),
        shutil.which('python3.12'),
        # ... additional candidates
    ]
    # Test each for version >= 3.11 and pip availability
```

Sources: [packaging/windows/build.py:153-214](), [packaging/windows/build.py:401-467]()

---

## Migration Between Deployment Methods

Migrating between deployment methods requires transferring configuration and custom resources:

### What to Migrate

| Resource | Location | Contents |
|----------|----------|----------|
| **Configuration** | `config.yaml` | LLM/TTS/ComfyUI settings, API keys |
| **Custom Resources** | `data/bgm/`, `data/templates/`, `data/workflows/` | User-added resources |
| **Generated Videos** | `output/` | Previous video generation results |

### Migration Paths

**Docker → Windows Portable:**
1. Copy `config.yaml` from Docker volume mount to Windows package `Pixelle-Video/config.yaml`
2. Copy `data/` directory contents to Windows package `data/`
3. Optionally copy `output/` for video history

**Windows Portable → Docker:**
1. Create `docker-compose.yml` and `Dockerfile` in deployment directory
2. Copy `Pixelle-Video/config.yaml` to Docker mount location
3. Copy `data/` to Docker mount location
4. Run `docker-compose up -d`

**Source → Docker:**
1. Ensure `config.yaml` exists in project root
2. Ensure `data/` and `output/` directories exist
3. Run `docker-compose up -d` (volumes mount from project root)

Sources: [docker-compose.yml:49-56](), [docker-compose.yml:91-98]()

---

## Next Steps

For detailed deployment instructions:

- **Docker Deployment**: See [Docker Deployment](#6.1) for step-by-step Docker setup, volume configuration, and multi-service orchestration
- **Windows Portable Package**: See [Windows Portable Package](#6.2) for download, extraction, and first-run configuration
- **Source Installation**: See [Source Installation](#6.3) for `uv` setup, dependency installation, and development environment configuration
- **Production Considerations**: See [Production Considerations](#6.4) for scaling, monitoring, security, and optimization strategies

For configuration details, refer to:
- **Configuration Basics**: [Configuration Basics](#2.3) for initial setup and API key configuration
- **Configuration Management**: [Configuration Management](#5.1) for advanced configuration, hot-reload, and environment variables

---

