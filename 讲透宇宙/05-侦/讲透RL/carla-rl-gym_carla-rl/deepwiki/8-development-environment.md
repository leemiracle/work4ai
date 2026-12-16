<!-- source: DeepWiki mcp.deepwiki.com · repo carla-rl-gym/carla-rl · page 8 Development Environment · fetched 2026-12-07 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/.pep8](client/.pep8)
- [client/.pylintrc](client/.pylintrc)
- [client/Dockerfile](client/Dockerfile)

</details>



This document covers the development environment setup for the CARLA RL repository, including Docker configuration, code quality tools, and development workflow. This page focuses on the infrastructure and tooling needed to develop and maintain the codebase. For information about configuring experiments and training parameters, see [Configuration Management](#7).

## Docker Development Environment

The repository uses Docker containers to provide a consistent development environment across different systems. The main development container is defined for the client-side components.

### Client Container Configuration

The client development environment is containerized using a PyTorch-based image with additional development tools:

```mermaid
graph TB
    subgraph "Base Image"
        PYTORCH["anibali/pytorch<br/>Base Container"]
    end
    
    subgraph "Development Tools"
        VIM["vim<br/>Text Editor"]
        FFMPEG["ffmpeg<br/>Video Processing"]
    end
    
    subgraph "Python Environment"
        REQ["requirements.txt<br/>Dependencies"]
        PIP["pip install<br/>Package Manager"]
    end
    
    subgraph "Runtime"
        BASH["/bin/bash<br/>Interactive Terminal"]
        APP["/app<br/>Working Directory"]
    end
    
    PYTORCH --> VIM
    PYTORCH --> FFMPEG
    PYTORCH --> REQ
    REQ --> PIP
    PIP --> BASH
    BASH --> APP
```

The Dockerfile configuration includes:
- Base PyTorch environment with CUDA support
- Development tools (`vim` for editing, `ffmpeg` for video processing)
- Python dependencies installed from `requirements.txt`
- Interactive bash terminal for development

Sources: [client/Dockerfile:1-16]()

### Container Build Process

The container build follows a layered approach optimized for caching:

| Layer | Purpose | Files |
|-------|---------|-------|
| Base | PyTorch environment | `anibali/pytorch` |
| System | Development tools | `vim`, `ffmpeg` |
| Python | Dependencies | `requirements.txt` |
| Runtime | Interactive shell | `/bin/bash` |

The build process separates dependency installation from application code to leverage Docker layer caching effectively.

Sources: [client/Dockerfile:10-12]()

## Code Quality Configuration

The repository implements code quality standards using industry-standard Python tools with custom configurations tailored for the CARLA RL codebase.

### PEP8 Style Configuration

The PEP8 configuration defines coding style standards:

```mermaid
graph LR
    subgraph "Style Rules"
        PEP8[".pep8<br/>Configuration"]
        MAXLINE["max-line-length: 120<br/>Line Length Limit"]
    end
    
    subgraph "Enforcement"
        TOOLS["Code Quality Tools<br/>Automated Checking"]
        REVIEW["Code Review<br/>Manual Validation"]
    end
    
    PEP8 --> MAXLINE
    MAXLINE --> TOOLS
    MAXLINE --> REVIEW
```

Key configuration:
- Maximum line length set to 120 characters (extended from standard 79)
- This accommodates longer expressions common in machine learning code

Sources: [client/.pep8:1-3]()

### Pylint Configuration

The pylint configuration manages static analysis rules and exceptions:

```mermaid
graph TB
    subgraph "Pylint Configuration"
        PYLINTRC[".pylintrc<br/>Main Config"]
        TYPECHECK["[TYPECHECK]<br/>Section"]
    end
    
    subgraph "Ignored Components"
        PROTOBUF["carla_server_pb2.py<br/>Generated Protocol Buffers"]
        MODULES["ignored-modules<br/>External Dependencies"]
        CLASSES["ignored-classes<br/>External Classes"]
    end
    
    subgraph "External Dependencies"
        CONFIGPARSER["ConfigParser<br/>Python Standard Library"]
        NUMPY["numpy, numpy.random<br/>Scientific Computing"]
        PYGAME["pygame<br/>Game Development"]
        SHUTIL["shutil<br/>File Operations"]
    end
    
    subgraph "CARLA Classes"
        SOCKET["_socketobject<br/>Network Communication"]
        EPISODE["EpisodeReady<br/>Protocol Message"]
        SCENE["SceneDescription<br/>Protocol Message"]
        SENSOR["Sensor<br/>CARLA Component"]
    end
    
    PYLINTRC --> TYPECHECK
    TYPECHECK --> PROTOBUF
    TYPECHECK --> MODULES
    TYPECHECK --> CLASSES
    
    MODULES --> CONFIGPARSER
    MODULES --> NUMPY
    MODULES --> PYGAME
    MODULES --> SHUTIL
    
    CLASSES --> SOCKET
    CLASSES --> EPISODE
    CLASSES --> SCENE
    CLASSES --> SENSOR
```

Configuration details:
- **Ignored Files**: `carla_server_pb2.py` (auto-generated Protocol Buffer code)
- **Ignored Modules**: External dependencies that may not follow Python conventions
- **Ignored Classes**: CARLA-specific and external classes that trigger false positives

Sources: [client/.pylintrc:1-5]()

## Development Workflow Integration

The development environment integrates multiple tools to support the CARLA RL development workflow:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Docker as "Docker Container"
    participant PyLint as "PyLint Checker"
    participant PEP8 as "PEP8 Checker"
    participant Code as "Source Code"
    
    Dev->>Docker: docker build
    Docker->>Docker: Install dependencies
    Docker->>Dev: Ready for development
    
    Dev->>Code: Write/modify code
    Dev->>PEP8: Check style compliance
    PEP8->>Dev: Style feedback
    
    Dev->>PyLint: Run static analysis
    PyLint->>Dev: Quality feedback
    
    Dev->>Docker: Test in container
    Docker->>Dev: Execution results
    
    Note over Dev,Code: Iterative development cycle
```

### Quality Assurance Pipeline

The code quality pipeline ensures consistent standards:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| PEP8 | Style checking | Line length: 120 chars |
| PyLint | Static analysis | Ignores external deps |
| Docker | Environment consistency | PyTorch + dev tools |

Sources: [client/.pep8:1-3](), [client/.pylintrc:1-5](), [client/Dockerfile:1-16]()

## File Organization

The development environment files are organized in the client directory structure:

```mermaid
graph TD
    subgraph "client/"
        DOCKERFILE["Dockerfile<br/>Container Definition"]
        PYLINTRC[".pylintrc<br/>Static Analysis Config"]
        PEP8[".pep8<br/>Style Config"]
        REQUIREMENTS["requirements.txt<br/>Python Dependencies"]
    end
    
    subgraph "Development Process"
        BUILD["docker build<br/>Container Creation"]
        LINT["pylint check<br/>Code Analysis"]
        STYLE["pep8 check<br/>Style Validation"]
    end
    
    DOCKERFILE --> BUILD
    PYLINTRC --> LINT
    PEP8 --> STYLE
    REQUIREMENTS --> BUILD
```

This organization keeps all development configuration files co-located with the client code, making environment setup straightforward and maintainable.

Sources: [client/.pep8:1-3](), [client/.pylintrc:1-5](), [client/Dockerfile:1-16]()