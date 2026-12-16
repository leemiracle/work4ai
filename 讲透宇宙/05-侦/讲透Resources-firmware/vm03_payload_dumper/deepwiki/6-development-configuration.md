<!-- source: DeepWiki mcp.deepwiki.com · repo vm03/payload_dumper · page 6 Development Configuration · fetched 2026-11-16 -->

# Development Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document covers the development setup, version control configuration, and project structure for contributors to the payload_dumper system. It provides essential information for setting up a development environment and understanding the project's organizational structure.

For information about deployment and containerization, see [Deployment](#5). For details about the directory structure from a user perspective, see [Directory Structure](#4.2).

## Version Control Configuration

The project uses a restrictive `.gitignore` strategy that excludes all files by default and explicitly includes only essential project files. This approach ensures that build artifacts, temporary files, and user-generated content are not accidentally committed to the repository.

### Inclusion Strategy

The `.gitignore` file implements a whitelist approach:

| File Type | Files Included | Purpose |
|-----------|---------------|---------|
| Core Scripts | `payload_dumper.py` | Main processing engine |
| Dependencies | `requirements.txt` | Python package dependencies |
| Data Structures | `update_metadata_pb2.py` | Protocol buffer definitions |
| Documentation | `README.md` | User documentation |
| Containerization | `Dockerfile`, `.dockerignore` | Build configuration |
| Directory Markers | `output/.gitkeep` | Preserve empty output directory |

### Git Ignore Implementation

```mermaid
flowchart TD
    subgraph "Version Control Strategy"
        DENY_ALL["# Ignore everything<br/>*"]
        ALLOW_CORE["!payload_dumper.py<br/>!update_metadata_pb2.py"]
        ALLOW_CONFIG["!requirements.txt<br/>!README.md"]
        ALLOW_DOCKER["!Dockerfile<br/>!.dockerignore"]
        ALLOW_DIRS["!output/.gitkeep"]
    end
    
    subgraph "Excluded Content"
        BUILD_ARTIFACTS["Build artifacts"]
        USER_DATA["User payload files"]
        OUTPUT_IMAGES["Generated .img files"]
        TEMP_FILES["Temporary processing files"]
        IDE_CONFIG["IDE configuration"]
    end
    
    subgraph "Included Content"
        SOURCE_CODE["Source code files"]
        PROJECT_CONFIG["Project configuration"]
        DOCUMENTATION["Documentation"]
        CONTAINER_CONFIG["Container configuration"]
    end
    
    DENY_ALL --> BUILD_ARTIFACTS
    DENY_ALL --> USER_DATA
    DENY_ALL --> OUTPUT_IMAGES
    DENY_ALL --> TEMP_FILES
    DENY_ALL --> IDE_CONFIG
    
    ALLOW_CORE --> SOURCE_CODE
    ALLOW_CONFIG --> PROJECT_CONFIG
    ALLOW_CONFIG --> DOCUMENTATION
    ALLOW_DOCKER --> CONTAINER_CONFIG
    ALLOW_DIRS --> SOURCE_CODE
```

Sources: [.gitignore:1-12]()

## Project Structure for Development

The development environment follows a minimal structure optimized for the payload processing workflow:

### Core Development Files

```mermaid
graph TB
    subgraph "Repository Root"
        MAIN["payload_dumper.py<br/>Main processing script"]
        PROTO["update_metadata_pb2.py<br/>Protocol buffer definitions"]
        DEPS["requirements.txt<br/>Python dependencies"]
        DOC["README.md<br/>Documentation"]
    end
    
    subgraph "Container Configuration"
        DOCKERFILE["Dockerfile<br/>Build instructions"]
        DOCKERIGNORE[".dockerignore<br/>Build context filter"]
    end
    
    subgraph "Version Control"
        GITIGNORE[".gitignore<br/>File inclusion rules"]
    end
    
    subgraph "Working Directories"
        OLD_DIR["old/<br/>Source images for diff"]
        OUTPUT_DIR["output/<br/>Generated partition images"]
        GITKEEP["output/.gitkeep<br/>Directory preservation"]
    end
    
    subgraph "Development Workflow"
        DEV_INPUT["Developer places payload.bin<br/>in repository root"]
        DEV_OUTPUT["Generated images appear<br/>in output/ directory"]
    end
    
    MAIN --> OLD_DIR
    MAIN --> OUTPUT_DIR
    GITKEEP --> OUTPUT_DIR
    GITIGNORE --> OLD_DIR
    GITIGNORE --> OUTPUT_DIR
    GITIGNORE --> DEV_INPUT
    
    DEV_INPUT --> MAIN
    MAIN --> DEV_OUTPUT
```

Sources: [.gitignore:5-11]()

### Development Workflow Integration

The project structure supports a streamlined development workflow where:

1. **Source Code Management**: Only essential source files are tracked
2. **Working Directory Isolation**: User data and generated files are excluded from version control
3. **Container Development**: Docker configuration is version-controlled for consistent environments
4. **Output Preservation**: The `output/.gitkeep` file ensures the output directory structure is maintained

## File Inclusion Rules

The `.gitignore` configuration implements the following inclusion logic:

### Core Application Files
- `payload_dumper.py` - Main processing engine containing functions like `main()`, `dump_part()`, and `data_for_op()`
- `update_metadata_pb2.py` - Protocol buffer definitions for `DeltaArchiveManifest` and related structures

### Configuration Files
- `requirements.txt` - Python package dependencies for libraries like `protobuf`, `brotli`, `fsspec`
- `README.md` - User documentation and usage instructions

### Container Configuration
- `Dockerfile` - Container build instructions referencing `python:3.9.7-alpine3.14` base image
- `.dockerignore` - Build context filtering for Docker builds

### Directory Structure
- `output/.gitkeep` - Preserves the output directory structure in the repository

Sources: [.gitignore:5-11]()

## Development Environment Considerations

### Excluded Content Strategy

The restrictive `.gitignore` approach automatically excludes:

| Content Type | Examples | Rationale |
|-------------|----------|-----------|
| Build Artifacts | `*.pyc`, `__pycache__/` | Generated during Python execution |
| User Input Files | `payload.bin`, `*.zip` | Provided by users, not part of source |
| Generated Output | `*.img`, extracted partition images | Created by processing, not source |
| IDE Configuration | `.vscode/`, `.idea/` | Environment-specific settings |
| System Files | `.DS_Store`, `Thumbs.db` | Operating system artifacts |

### Repository Hygiene

This configuration ensures that:
- Only essential project files are committed
- User data and generated content remain local
- Build artifacts don't pollute the repository
- The repository stays focused on source code and configuration

Sources: [.gitignore:1-3]()

## Integration with Build System

The development configuration integrates with the container build system through coordinated ignore patterns:

```mermaid
flowchart LR
    subgraph "Development Files"
        GIT_IGNORE[".gitignore<br/>Version control exclusions"]
        DOCKER_IGNORE[".dockerignore<br/>Build context exclusions"]
    end
    
    subgraph "Build Process"
        GIT_CLONE["git clone<br/>Repository checkout"]
        DOCKER_BUILD["docker build<br/>Container creation"]
    end
    
    subgraph "File Filtering"
        VCS_FILTER["Version control filtering<br/>Based on .gitignore"]
        BUILD_FILTER["Build context filtering<br/>Based on .dockerignore"]
    end
    
    GIT_IGNORE --> VCS_FILTER
    DOCKER_IGNORE --> BUILD_FILTER
    
    GIT_CLONE --> VCS_FILTER
    DOCKER_BUILD --> BUILD_FILTER
    
    VCS_FILTER --> GIT_CLONE
    BUILD_FILTER --> DOCKER_BUILD
```

Sources: [.gitignore:10-11]()

This coordinated approach ensures consistent file handling across development and deployment workflows, maintaining clean repositories and efficient container builds.