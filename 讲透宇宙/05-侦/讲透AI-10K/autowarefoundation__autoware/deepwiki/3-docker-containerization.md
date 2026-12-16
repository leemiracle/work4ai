<!-- source: DeepWiki mcp.deepwiki.com · repo autowarefoundation/autoware · page 3 Docker Containerization · fetched 2026-11-19 -->

# Docker Containerization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/README.md](docker/README.md)
- [docker/base-cuda.Dockerfile](docker/base-cuda.Dockerfile)
- [docker/base.Dockerfile](docker/base.Dockerfile)
- [docker/core.Dockerfile](docker/core.Dockerfile)
- [docker/docker-bake.hcl](docker/docker-bake.hcl)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [docker/universe-cuda.Dockerfile](docker/universe-cuda.Dockerfile)
- [docker/universe.Dockerfile](docker/universe.Dockerfile)
- [src/README.md](src/README.md)

</details>



This document introduces Autoware's Docker containerization infrastructure, explaining the image hierarchy, build system architecture, and the distinction between development and runtime containers. The Docker implementation provides pre-built container images that simplify development and deployment workflows by encapsulating all dependencies and build artifacts.

For native environment setup via Ansible, see [Development Environment Setup](#2). For detailed build instructions, see [Building Images Locally](#3.3). For usage patterns, see [Using Docker Containers](#3.4).

---

## Overview

Autoware's Docker infrastructure is organized as a multi-stage build system defined across several component-specific Dockerfiles: `base.Dockerfile`, `base-cuda.Dockerfile`, `core.Dockerfile`, `universe.Dockerfile`, and `universe-cuda.Dockerfile`. These produce a hierarchy of container images where each stage builds upon previous layers to optimize build times and image size.

The container ecosystem serves two primary use cases:
1. **Development images** (suffix `-devel`): Full build environment with all build dependencies, development tools, and headers.
2. **Runtime images** (no suffix): Optimized images containing only execution dependencies and stripped binaries.

All container images are published to GitHub Container Registry (`ghcr.io/autowarefoundation/autoware`) and support both `amd64` and `arm64` architectures [docker/README.md:46-48]().

**Sources:** [docker/README.md:1-45](), [docker/docker-bake.hcl:49-75]()

---

## Image Hierarchy

The Docker build system implements a pyramidal architecture. The `base` image provides the ROS 2 foundation, upon which the `core` (stable) and `universe` (experimental/extended) components are layered.

### Natural Language to Code Entity Mapping: Build Hierarchy

```mermaid
graph TD
    subgraph "Base Layer"
        BASE["base (base.Dockerfile)"]
        BASE_CUDA_RT["base-cuda-runtime (base-cuda.Dockerfile)"]
        BASE_CUDA_DEV["base-cuda-devel (base-cuda.Dockerfile)"]
    end
    
    subgraph "Core Layer (Stable)"
        CORE_DEPS["core-dependencies (core.Dockerfile)"]
        CORE_DEVEL["core-devel (core.Dockerfile)"]
        CORE_RT["core (core.Dockerfile)"]
    end
    
    subgraph "Universe Layer (Extended)"
        UNI_DEPS["universe-dependencies (universe.Dockerfile)"]
        UNI_DEVEL["universe-devel (universe.Dockerfile)"]
        UNI_RT["universe (universe.Dockerfile)"]
        
        UNI_DEPS_CUDA["universe-dependencies-cuda (universe-cuda.Dockerfile)"]
        UNI_DEVEL_CUDA["universe-devel-cuda (universe-cuda.Dockerfile)"]
        UNI_RT_CUDA["universe-cuda (universe-cuda.Dockerfile)"]
    end

    BASE --> CORE_DEPS
    BASE --> CORE_DEVEL
    BASE --> CORE_RT
    BASE --> BASE_CUDA_RT
    
    BASE_CUDA_RT --> BASE_CUDA_DEV
    
    CORE_DEVEL --> UNI_DEPS
    CORE_DEVEL --> UNI_DEVEL
    CORE_RT --> UNI_RT
    
    BASE_CUDA_DEV --> UNI_DEPS_CUDA
    CORE_DEVEL --> UNI_DEPS_CUDA
    UNI_DEPS_CUDA --> UNI_DEVEL_CUDA
    UNI_DEVEL_CUDA --> UNI_RT_CUDA
    BASE_CUDA_RT --> UNI_RT_CUDA
```

**Image Graph: Multi-stage Docker build structure** [docker/README.md:5-27]()

The hierarchy is organized into distinct functional blocks:

| Layer | Purpose | Code Reference |
|-------|---------|----------------|
| **Base** | OS, ROS 2, and RMW (CycloneDDS) foundation | [docker/base.Dockerfile:4-76]() |
| **Core** | Build/runtime for `autoware_core` packages | [docker/core.Dockerfile:5-129]() |
| **Universe** | Build/runtime for `autoware_universe` (non-CUDA) | [docker/universe.Dockerfile:6-82]() |
| **CUDA Track** | Specialized layers for NVIDIA GPU acceleration | [docker/universe-cuda.Dockerfile:6-111]() |

**Sources:** [docker/README.md:31-44](), [docker/docker-bake.hcl:49-55]()

---

## Multi-Stage Build Strategy

The build system utilizes Docker's multi-stage capabilities to separate dependency installation from source compilation.

### Dependency Resolution Flow
For each major component (Core and Universe), the build follows a specific sequence:
1. **Dependencies Stage**: Uses `rosdep install` to pull in binary packages defined in `package.xml` files [docker/core.Dockerfile:38-45]().
2. **Devel Stage**: Mounts the source code via `--mount=type=bind`, performs a `colcon build`, and installs artifacts to `/opt/autoware` [docker/core.Dockerfile:80-90]().
3. **Runtime Stage**: Starts from a clean base and uses `COPY --from=... /opt/autoware /opt/autoware` to include only compiled binaries, significantly reducing image size [docker/core.Dockerfile:114-115]().

**Sources:** [docker/core.Dockerfile:5-129](), [docker/universe.Dockerfile:6-82]()

---

## Development vs Runtime Images

Autoware provides two distinct image variants for each functional component:

### Development Images (`-devel`)
These images are intended for building and debugging. They include:
- **Build Tools**: `gcc`, `g++`, `ccache`, `colcon` [docker/core.Dockerfile:27-31]().
- **Source Dependencies**: All `-dev` headers and build-time libraries required by `rosdep` [docker/core.Dockerfile:41-44]().
- **Ansible**: Used during the build to install specific non-ROS dependencies like `acados` or `geographiclib` [docker/universe.Dockerfile:15-18]().

### Runtime Images (no suffix)
These images are optimized for deployment on vehicles or simulators. They include:
- **Stripped Binaries**: Shared objects are stripped of unneeded symbols to save space [docker/core.Dockerfile:115]().
- **Exec Dependencies**: Only the minimal libraries required to run the nodes [docker/core.Dockerfile:125-127]().
- **Environment**: `AUTOWARE_RUNTIME=1` is set to trigger runtime-specific sourcing in the entrypoint [docker/core.Dockerfile:94]().

**Sources:** [docker/README.md:31-44](), [docker/docker-entrypoint.sh:27-30]()

---

## CUDA Support

Autoware provides a parallel track of images for GPU acceleration. These images incorporate NVIDIA-specific drivers and libraries via Ansible roles.

### Code Mapping: CUDA Infrastructure

```mermaid
graph LR
    subgraph "Ansible Roles (ansible/roles/)"
        CUDA_ROLE["cuda"]
        TRT_ROLE["tensorrt"]
        SPCONV_ROLE["spconv"]
    end

    subgraph "Docker Targets (docker/base-cuda.Dockerfile)"
        CUDA_RT["base-cuda-runtime"]
        CUDA_DEV["base-cuda-devel"]
    end

    CUDA_ROLE --> CUDA_RT
    TRT_ROLE --> CUDA_RT
    SPCONV_ROLE --> CUDA_RT
    
    CUDA_RT --> CUDA_DEV
    
    subgraph "Universe CUDA (docker/universe-cuda.Dockerfile)"
        UNI_CUDA_DEVEL["universe-devel-cuda"]
        UNI_CUDA_RT["universe-cuda"]
    end
    
    CUDA_DEV --> UNI_CUDA_DEVEL
    CUDA_RT --> UNI_CUDA_RT
```

**CUDA Integration: Mapping Ansible roles to Docker stages**

The `base-cuda` images are built by applying the `install_nvidia.yaml` playbook [docker/base-cuda.Dockerfile:22-24](). This installs the CUDA Toolkit, cuDNN, and TensorRT. The `universe-cuda` variants then build perception and sensing packages that require these libraries [docker/universe-cuda.Dockerfile:6-111]().

**Sources:** [docker/base-cuda.Dockerfile:1-53](), [docker/universe-cuda.Dockerfile:1-111]()

---

## Build System Integration

The build process is managed by **Docker Buildx Bake**, which uses `docker/docker-bake.hcl` to orchestrate the complex dependency graph between images.

- **Variables**: The `ROS_DISTRO` variable defaults to `jazzy` but can be overridden for `humble` builds [docker/docker-bake.hcl:1-3]().
- **Contexts**: The `ctx(name)` function determines whether to build a dependency locally or pull it from a registry [docker/docker-bake.hcl:44-47]().
- **Local Scripts**: Developers can use `docker/build.sh` as a wrapper to simplify the build process [docker/README.md:81-100]().

For details on local builds, see [Building Images Locally](#3.3).

**Sources:** [docker/docker-bake.hcl:1-213](), [docker/README.md:81-100]()

---

