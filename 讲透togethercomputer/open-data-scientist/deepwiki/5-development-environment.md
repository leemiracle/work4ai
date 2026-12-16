<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/open-data-scientist · page 5 Development Environment · fetched 2026-12-02 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [interpreter/Dockerfile](interpreter/Dockerfile)
- [interpreter/docker-compose.yml](interpreter/docker-compose.yml)

</details>



This document covers setting up a local development environment for the Open Data Scientist system, including the containerized interpreter service, dependency management, and development workflow. For detailed information about the interpreter service APIs and endpoints, see [Docker Interpreter Service](#5.1). For testing procedures and test suite execution, see [Testing Framework](#5.2). For automated deployment and CI/CD processes, see [CI/CD Pipeline](#5.3).

## Prerequisites and System Requirements

The development environment requires Docker and Docker Compose for running the containerized interpreter service locally. The system is designed to work with Python 3.12 and includes comprehensive machine learning dependencies.

### Required Software

| Component | Version | Purpose |
|-----------|---------|---------|
| Docker | Latest | Container runtime for interpreter service |
| Docker Compose | Latest | Service orchestration |
| Python | 3.12+ | Development and testing |
| curl | Any | Health check validation |

## Local Development Setup

### Docker Environment Architecture

The development environment centers around a containerized interpreter service that provides isolated code execution capabilities.

```mermaid
graph TB
    subgraph "Host Development Machine"
        DevCode["Developer Code"]
        DockerCompose["docker-compose.yml"]
        TestSuite["Test Suite"]
    end
    
    subgraph "Docker Container :8123"
        FastAPI["FastAPI Web Server"]
        PythonRuntime["Python 3.12 Runtime"]
        MLStack["ML Dependencies<br/>pandas, numpy, sklearn"]
        AppDirectory["/app (Working Directory)"]
        
        subgraph "Data Directories"
            CustomData["/app/custom_data/<br/>(User uploads)"]
            DownloadedData["/app/downloaded_data/<br/>(Pre-provisioned)"]
            SpookyMount["/app/spooky<br/>(Volume mount)"]
            JigsawMount["/app/jigsaw<br/>(Volume mount)"]
        end
        
        subgraph "API Endpoints"
            HealthEndpoint["/health"]
            SessionsEndpoint["/sessions"]
            ExecuteEndpoint["/execute"]
            UploadEndpoint["/upload"]
        end
    end
    
    subgraph "Host Volume Mounts"
        SpookyData["../eval/kaggle_data/spooky"]
        JigsawData["../eval/kaggle_data/jigsaw"]
    end
    
    DockerCompose --> FastAPI
    DevCode --> HealthEndpoint
    TestSuite --> SessionsEndpoint
    TestSuite --> ExecuteEndpoint
    
    FastAPI --> PythonRuntime
    PythonRuntime --> MLStack
    PythonRuntime --> AppDirectory
    
    SpookyData --> SpookyMount
    JigsawData --> JigsawMount
    
    AppDirectory --> CustomData
    AppDirectory --> DownloadedData
```

Sources: [interpreter/docker-compose.yml:1-18](), [interpreter/Dockerfile:1-47]()

### Container Build Process

The Docker container follows a specific build sequence to ensure all dependencies and data are properly configured.

```mermaid
graph TD
    BaseImage["python:3.12-slim"]
    SystemDeps["Install gcc + system deps"]
    WorkDir["Set WORKDIR=/app"]
    CustomDataDir["Create /app/custom_data"]
    
    CopyReqs["Copy requirements.txt"]
    InstallPython["Install Python dependencies"]
    InstallML["Install ML packages<br/>huggingface_hub, transformers"]
    
    CopyApp["Copy application code"]
    CreateDownloaded["mkdir -p /app/downloaded_data"]
    DownloadData["Run download_data.py"]
    DebugFilesystem["Debug filesystem state"]
    
    ExposePort["EXPOSE 8000"]
    RunApp["CMD python run.py"]
    
    BaseImage --> SystemDeps
    SystemDeps --> WorkDir
    WorkDir --> CustomDataDir
    CustomDataDir --> CopyReqs
    CopyReqs --> InstallPython
    InstallPython --> InstallML
    InstallML --> CopyApp
    CopyApp --> CreateDownloaded
    CreateDownloaded --> DownloadData
    DownloadData --> DebugFilesystem
    DebugFilesystem --> ExposePort
    ExposePort --> RunApp
```

Sources: [interpreter/Dockerfile:1-47]()

## Environment Configuration

### Docker Compose Service Definition

The `docker-compose.yml` configures the interpreter service with specific port mappings, volume mounts, and health monitoring.

| Configuration | Value | Purpose |
|---------------|--------|---------|
| Service Name | `interpreter` | Container identifier |
| Port Mapping | `8123:8123` | External access to API |
| Restart Policy | `unless-stopped` | Automatic recovery |
| Health Check | `curl -f http://localhost:8123/health` | Service monitoring |

**Volume Mounts:**
- `../eval/kaggle_data/spooky:/app/spooky:rw` - Kaggle Spooky dataset
- `../eval/kaggle_data/jigsaw:/app/jigsaw:rw` - Kaggle Jigsaw dataset

**Environment Variables:**
- `PYTHONPATH=/app` - Python module resolution
- `PYTHONDONTWRITEBYTECODE=1` - Disable .pyc files
- `PYTHONUNBUFFERED=1` - Real-time output

Sources: [interpreter/docker-compose.yml:1-18](), [interpreter/Dockerfile:10-13]()

### Health Check Configuration

The service includes comprehensive health monitoring with specific timing parameters:

- **Interval:** 30 seconds between checks
- **Timeout:** 10 seconds per check
- **Retries:** 3 attempts before failure
- **Start Period:** 40 seconds initial grace period

Sources: [interpreter/docker-compose.yml:12-17]()

## Development Workflow

### Starting the Development Environment

1. **Build and Start Services:**
   ```bash
   cd interpreter
   docker-compose up --build
   ```

2. **Verify Service Health:**
   ```bash
   curl -f http://localhost:8123/health
   ```

3. **Monitor Logs:**
   ```bash
   docker-compose logs -f interpreter
   ```

### File System Layout

The container organizes files into specific directories for different purposes:

```mermaid
graph TB
    AppRoot["/app (Container Root)"]
    
    subgraph "Application Code"
        PythonModules["Python modules"]
        RunScript["run.py (Entry point)"]
        DownloadScript["download_data.py"]
        Requirements["requirements.txt"]
    end
    
    subgraph "Data Directories"
        CustomData["/app/custom_data/<br/>(Runtime uploads)"]
        DownloadedData["/app/downloaded_data/<br/>(Build-time data)"]
        SpookyData["/app/spooky<br/>(Kaggle mount)"]
        JigsawData["/app/jigsaw<br/>(Kaggle mount)"]
    end
    
    AppRoot --> PythonModules
    AppRoot --> RunScript
    AppRoot --> DownloadScript
    AppRoot --> Requirements
    AppRoot --> CustomData
    AppRoot --> DownloadedData
    AppRoot --> SpookyData
    AppRoot --> JigsawData
```

Sources: [interpreter/Dockerfile:5-42](), [interpreter/docker-compose.yml:9-10]()

### Debugging Build Issues

The Dockerfile includes extensive debugging output to troubleshoot data download and filesystem issues:

**Debug Commands in Build:**
- List `/app` contents after download script
- Recursively list `/app/downloaded_data` contents  
- Global search for `payments.csv`
- Current working directory verification

These debug statements help identify issues with the `download_data.py` script execution and file placement.

Sources: [interpreter/Dockerfile:37-42]()

## Development Integration Points

### Port Configuration

The development environment uses specific port mappings to avoid conflicts:

- **Container Internal:** Port 8000 (exposed in Dockerfile)
- **Host External:** Port 8123 (mapped in docker-compose)
- **Health Check:** Uses port 8123 for external validation

This configuration allows the interpreter service to run alongside other development services without port conflicts.

Sources: [interpreter/Dockerfile:44](), [interpreter/docker-compose.yml:5](), [interpreter/docker-compose.yml:13]()

### Data Volume Strategy

The system uses a hybrid approach for data management:

1. **Build-time Data:** Downloaded during container build via `download_data.py`
2. **Runtime Data:** Uploaded via API to `/app/custom_data/`
3. **Evaluation Data:** Mounted from host filesystem for Kaggle datasets

This strategy balances performance (pre-downloaded data) with flexibility (runtime uploads) and evaluation needs (external datasets).

Sources: [interpreter/Dockerfile:35](), [interpreter/Dockerfile:8](), [interpreter/docker-compose.yml:9-10]()

---

