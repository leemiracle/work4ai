<!-- source: DeepWiki mcp.deepwiki.com · repo vm03/payload_dumper · page 5 Deployment · fetched 2026-11-16 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)

</details>



This document covers the containerized deployment strategy for the payload_dumper system using Docker. It explains the build configuration, runtime setup, and volume management for deploying the OTA payload extraction tool in isolated container environments.

For information about the core application architecture, see [Core Architecture](#3). For details about Python dependencies and system requirements, see [Dependencies and Environment](#4).

## Container-Based Deployment Strategy

The payload_dumper system uses Docker containerization to provide a consistent, isolated runtime environment. The deployment approach leverages Alpine Linux as the base system to minimize container size while providing all necessary dependencies for OTA payload processing.

The containerization strategy includes:
- Lightweight Alpine Linux base image with Python 3.9.7
- Minimal build context containing only essential application files
- Volume mounting for input/output data persistence
- Direct script execution via container entrypoint

**Container Build Process**
```mermaid
flowchart TD
    subgraph "Build Context"
        PD["payload_dumper.py"]
        REQ["requirements.txt"]
        META["update_metadata_pb2.py"]
        IGNORE[".dockerignore"]
    end
    
    subgraph "Base Image"
        PYTHON["python:3.9.7-alpine3.14"]
    end
    
    subgraph "Build Steps"
        UPGRADE["apk upgrade && apk add xz"]
        WORKDIR["WORKDIR /app"]
        VOLUME["VOLUME ['/app']"]
        COPY["COPY . /app"]
        DEPS["pip install -r requirements.txt"]
    end
    
    subgraph "Runtime Configuration"
        ENTRY["ENTRYPOINT python payload_dumper.py"]
    end
    
    IGNORE --> PD
    IGNORE --> REQ  
    IGNORE --> META
    
    PYTHON --> UPGRADE
    UPGRADE --> WORKDIR
    WORKDIR --> VOLUME
    VOLUME --> COPY
    
    PD --> COPY
    REQ --> COPY
    META --> COPY
    
    COPY --> DEPS
    REQ --> DEPS
    DEPS --> ENTRY
```

Sources: [Dockerfile:1-16](), [.dockerignore:1-5]()

## Build Configuration

The Docker build process is configured through a multi-stage approach that optimizes for both functionality and container size. The build configuration uses Alpine Linux's package manager to install system dependencies and Python's pip to handle application dependencies.

### Base System Setup

The container uses `python:3.9.7-alpine3.14` as the foundation, providing a minimal Linux distribution with Python runtime. System packages are installed using Alpine's `apk` package manager:

- System upgrade via `apk upgrade`
- XZ compression utility via `apk add xz`
- Build dependencies temporarily installed and removed to minimize final image size

### Build Context Filtering

The `.dockerignore` file implements a whitelist approach to build context management:

| Pattern | Purpose |
|---------|---------|
| `*` | Exclude all files by default |
| `!payload_dumper.py` | Include main application script |
| `!requirements.txt` | Include Python dependency definitions |
| `!update_metadata_pb2.py` | Include Protocol Buffer definitions |

This approach ensures minimal build context size and faster build times by excluding unnecessary files.

**Build Dependency Management**
```mermaid
flowchart LR
    subgraph "System Dependencies"
        APK["apk packages"]
        XZ["xz compression"]
        BUILD_BASE["build-base (temporary)"]
    end
    
    subgraph "Python Dependencies"
        PIP["pip installer"]
        REQUIREMENTS["requirements.txt"]
        PACKAGES["Python packages"]
    end
    
    subgraph "Build Process"
        INSTALL["Install build-base"]
        PIP_INSTALL["pip install -r requirements.txt"]
        CLEANUP["apk del .build-deps"]
    end
    
    APK --> XZ
    APK --> BUILD_BASE
    BUILD_BASE --> INSTALL
    INSTALL --> PIP_INSTALL
    PIP --> PIP_INSTALL
    REQUIREMENTS --> PIP_INSTALL
    PIP_INSTALL --> PACKAGES
    PIP_INSTALL --> CLEANUP
    CLEANUP --> BUILD_BASE
```

Sources: [Dockerfile:3-4](), [Dockerfile:11-13](), [.dockerignore:1-5]()

## Runtime Configuration

The container runtime is configured for direct script execution with volume mounting support for data persistence. The working directory `/app` serves as both the application location and the mount point for external data.

### Container Execution Model

The container uses a direct execution model where `payload_dumper.py` serves as the entrypoint. This allows the container to be used as a command-line tool with arguments passed directly to the Python script.

Key runtime characteristics:
- Working directory: `/app`
- Volume mount point: `/app`
- Entrypoint: `python payload_dumper.py`
- Argument passthrough to main script

### Volume Management Strategy

The volume configuration at `/app` enables:
- Input payload file access from host filesystem
- Output image file persistence to host filesystem
- Source image directory mounting for incremental updates
- Configuration file access if needed

**Container Runtime Architecture**
```mermaid
flowchart TD
    subgraph "Host System"
        INPUT_DIR["Input Directory<br/>(payload files)"]
        OUTPUT_DIR["Output Directory<br/>(extracted images)"]
        OLD_DIR["Old Directory<br/>(source images)"]
    end
    
    subgraph "Container Runtime"
        WORKDIR["WORKDIR /app"]
        VOLUME_MOUNT["VOLUME ['/app']"]
        ENTRYPOINT_EXEC["ENTRYPOINT python payload_dumper.py"]
    end
    
    subgraph "Application Files"
        PAYLOAD_DUMPER["payload_dumper.py"]
        REQUIREMENTS["requirements.txt"]
        UPDATE_META["update_metadata_pb2.py"]
    end
    
    INPUT_DIR --> VOLUME_MOUNT
    OUTPUT_DIR --> VOLUME_MOUNT
    OLD_DIR --> VOLUME_MOUNT
    
    VOLUME_MOUNT --> WORKDIR
    WORKDIR --> ENTRYPOINT_EXEC
    
    PAYLOAD_DUMPER --> ENTRYPOINT_EXEC
    UPDATE_META --> ENTRYPOINT_EXEC
```

Sources: [Dockerfile:6-7](), [Dockerfile:15](), [Dockerfile:9]()

## Container Usage Patterns

The containerized deployment supports several usage patterns depending on the type of OTA payload processing required:

### Full OTA Processing
For complete image extraction from full OTA payloads, the container requires:
- Input payload file mounted to `/app`
- Output directory for extracted partition images
- Command-line arguments passed to specify payload location

### Incremental OTA Processing  
For differential updates requiring source images, the container needs:
- Input payload file access
- Source image directory (`old/`) containing original partition images
- Output directory for updated partition images
- Proper directory structure maintained through volume mounting

### Build and Deployment Commands

The container can be built and deployed using standard Docker commands:

```bash
# Build container image
docker build -t payload_dumper .

# Run for full OTA processing
docker run -v /host/data:/app payload_dumper payload.bin

# Run for incremental OTA processing with old images
docker run -v /host/data:/app payload_dumper --old old/ payload.bin
```

The volume mounting strategy allows flexible host directory mapping while maintaining the expected `/app` working directory structure within the container.

Sources: [Dockerfile:1-16](), [.dockerignore:1-5]()

---

