# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.rgignore](.rgignore)
- [README.md](README.md)
- [repositories/autoware-nightly.repos](repositories/autoware-nightly.repos)
- [repositories/autoware.repos](repositories/autoware.repos)
- [repositories/tools.repos](repositories/tools.repos)

</details>



## Purpose and Scope

This document introduces the Autoware repository as an open-source, ROS 2-based meta-repository for autonomous driving software. It explains the distributed repository architecture, the role of `.repos` files in workspace construction, and the relationship between the core repositories (`autoware`, `autoware_core`, `autoware_universe`, `autoware_launch`).

For detailed information about the meta-repository pattern and workspace construction, see [Repository Structure](#1.1). For architectural principles governing code maturity and stability, see [System Architecture](#1.2). For setting up a development environment, see [Development Environment Setup](#2).

## What is Autoware?

Autoware is an open-source software stack for self-driving vehicles built on the Robot Operating System 2 (ROS 2). It provides a complete autonomous driving system including:

- **Localization**: Vehicle position estimation within a map.
- **Perception**: Object detection, classification, and tracking.
- **Planning**: Route planning, motion planning, and behavior decision-making.
- **Control**: Vehicle actuation and trajectory following.
- **Vehicle interfaces**: Hardware abstraction for sensors and actuators.

The project aims to enable individuals and organizations to contribute to open innovations in autonomous driving technology by providing a production-quality, extensible platform.

**Sources:** [README.md:55-57]()

## Meta-Repository Architecture

The `autoware` repository is a **meta-repository** that does not contain functional code itself. Instead, it orchestrates workspace construction through `.repos` files located in the `repositories/` directory.

### Repository Manifest Files

```mermaid
graph TB
    autoware["autoware repository<br/>(meta-repository)"]
    repos_file["repositories/autoware.repos"]
    nightly_repos["repositories/autoware-nightly.repos"]
    tools_repos["repositories/tools.repos"]
    
    vcstool["vcstool<br/>(vcs import command)"]
    workspace["Colcon Workspace<br/>(src/ directory)"]
    
    autoware --> repos_file
    autoware --> nightly_repos
    autoware --> tools_repos
    
    repos_file --> vcstool
    nightly_repos --> vcstool
    tools_repos --> vcstool
    
    vcstool --> workspace
    
    workspace --> core_src["core/autoware_core"]
    workspace --> universe_src["universe/autoware_universe"]
    workspace --> launch_src["launcher/autoware_launch"]
    workspace --> sensor_src["sensor_component/"]
```

**Diagram: Meta-Repository Workspace Construction**

The workspace is constructed by running `vcs import` with the `.repos` files, which clone the referenced repositories into a colcon workspace structure. This pattern allows users to:

1. Fork only the `autoware` repository for workspace customization.
2. Maintain minimal differences from upstream.
3. Version-control workspace composition without duplicating source code.
4. Selectively include/exclude repository groups (e.g., tools or nightly builds).

**Sources:** [README.md:65-67](), [repositories/autoware.repos:1-139](), [repositories/autoware-nightly.repos:1-42](), [repositories/tools.repos:1-6]()

## Distributed Repository Model

Autoware uses a distributed multi-repository architecture where functionality is separated across specialized repositories. This enables independent development cycles, clear stability boundaries, and modular composition.

```mermaid
graph TB
    subgraph "Meta Layer"
        meta["autoware foundation/autoware<br/>(meta-repository)"]
    end
    
    subgraph "Source Repositories"
        core["autoware_core<br/>(stable packages)"]
        universe["autoware_universe<br/>(experimental packages)"]
        launch["autoware_launch<br/>(launch configurations)"]
        msgs["autoware_msgs<br/>(interface definitions)"]
    end
    
    subgraph "Infrastructure Repositories"
        docs["autoware-documentation<br/>(user/developer docs)"]
        actions["autoware-github-actions<br/>(reusable CI workflows)"]
    end
    
    meta -->|"references via .repos"| core
    meta -->|"references via .repos"| universe
    meta -->|"references via .repos"| launch
    meta -->|"references via .repos"| msgs
    
    universe -->|"extends functionality"| core
    launch -->|"launches nodes from"| core
    launch -->|"launches nodes from"| universe
    
    docs -->|"documents"| meta
    docs -->|"documents"| core
    docs -->|"documents"| universe
    
    actions -->|"provides CI for"| meta
    actions -->|"provides CI for"| core
    actions -->|"provides CI for"| universe
```

**Diagram: Repository Relationships and Data Flow**

**Sources:** [README.md:63-82](), [repositories/autoware.repos:1-139]()

## Key Repositories

### autoware (Meta-Repository)

**Location:** `autowarefoundation/autoware`  
**Purpose:** Workspace orchestration and version coordination.

The meta-repository contains:
- `.repos` files defining workspace composition (e.g., `autoware.repos`, `autoware-nightly.repos`).
- Setup scripts and environment configurations.
- Docker build infrastructure.
- CI/CD workflow definitions.

This repository is designed to be frequently forked by users who need custom workspace configurations. It contains minimal code to reduce merge conflicts and divergence from upstream.

**Sources:** [README.md:65-67](), [repositories/autoware.repos:1-139]()

### autoware_core

**Location:** `autowarefoundation/autoware_core`  
**Purpose:** Stable, production-ready ROS packages.

Contains high-quality, well-tested packages that form the foundation of an autonomous driving system. Packages in `autoware_core` (referenced as `core/autoware_core` in the manifest) follow strict API stability guarantees and are suitable for production deployment.

**Sources:** [README.md:68-70](), [repositories/autoware.repos:27-30]()

### autoware_universe

**Location:** `autowarefoundation/autoware_universe`  
**Purpose:** Experimental, cutting-edge ROS packages.

Repository for research and development of new autonomous driving capabilities. Packages in `autoware_universe` (referenced as `universe/autoware_universe`) enable rapid innovation and prototyping, serving as a proving ground for features that may graduate to `autoware_core`.

**Sources:** [README.md:71-73](), [repositories/autoware.repos:45-48]()

### autoware_launch

**Location:** `autowarefoundation/autoware_launch`  
**Purpose:** Launch configurations and node parameters.

Contains ROS 2 launch files and parameter configurations (referenced as `launcher/autoware_launch`) that define standard system configurations, specify node parameter values, and configure node composition.

**Sources:** [README.md:74-75](), [repositories/autoware.repos:103-106]()

### Supporting Infrastructure

| Repository | Purpose | Key Function |
|-----------|---------|--------------|
| `autoware-github-actions` | Reusable CI workflows | Implements DRY principle for CI across repositories; provides composite actions for Docker builds and testing. |
| `autoware-documentation` | Centralized documentation | Single access point for user and developer documentation across all Autoware repositories. |
| `autoware_msgs` | Interface definitions | Standard ROS 2 message definitions used across core and universe packages. |

**Sources:** [README.md:76-81](), [repositories/autoware.repos:3-6]()

## Repository Composition File Structure

The `.repos` files follow the `vcstool` YAML format for specifying repository collections. They are categorized into directories such as `core/`, `universe/`, `launcher/`, `sensor_component/`, and `middleware/`.

| File | Description | Typical Contents |
|------|-------------|------------------|
| `autoware.repos` | Core workspace definition | References to stable versions of core, universe, and launch repositories. |
| `autoware-nightly.repos` | Bleeding edge definition | References to the `main` branch of core components for nightly builds. |
| `tools.repos` | Development utilities | References to `autoware_tools` for development and debugging. |

**Sources:** [repositories/autoware.repos:1-139](), [repositories/autoware-nightly.repos:1-42](), [repositories/tools.repos:1-6]()

## Development Philosophy

### Fork-Friendly Design

The meta-repository is intentionally minimal to facilitate forking. Users fork the `autoware` repository to customize workspace composition (e.g., changing versions in `autoware.repos`) or to maintain organization-specific configurations while minimizing merge conflicts when syncing with upstream.

**Sources:** [README.md:65-67]()

### Maturity Pipeline

Code progresses through a maturity pipeline from `autoware_universe` (experimental) to `autoware_core` (stable). This two-tier system allows researchers to rapidly iterate while production users can depend on stable APIs.

**Sources:** [README.md:68-73]()

## Autoware.AI Legacy

Autoware.AI was the previous generation based on ROS 1, which reached end-of-life in 2022. The current Autoware (ROS 2-based) incorporates lessons learned from Autoware.AI. Users are strongly recommended to transition to the ROS 2-based Core/Universe stack.

**Sources:** [README.md:83-86]()

## Community and Contribution

Autoware follows an open contribution model:

- **No formal process** to become a contributor; users can comment on issues or submit PRs directly. [README.md:89]()
- Technical questions are handled in the GitHub **Q&A category**. [README.md:92]()
- Development is coordinated through various **working groups**. [README.md:91]()

For detailed contribution guidelines, see [Contributing to Autoware](#5).

**Sources:** [README.md:87-93]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [repositories/autoware-nightly.repos](repositories/autoware-nightly.repos)
- [repositories/autoware.repos](repositories/autoware.repos)
- [repositories/extra-packages.repos](repositories/extra-packages.repos)
- [repositories/simulator.repos](repositories/simulator.repos)
- [repositories/tools-nightly.repos](repositories/tools-nightly.repos)
- [repositories/tools.repos](repositories/tools.repos)
- [src/.gitignore](src/.gitignore)

</details>



## Purpose and Scope

This document explains the repository architecture of the Autoware project, focusing on the meta-repository pattern and how individual repositories are organized and interconnected. It covers the structure and purpose of `.repos` files, the relationship between the main repositories (`autoware`, `autoware_core`, `autoware_universe`, `autoware_launch`), and how `vcstool` manages workspace construction. For information about the architectural separation between stable and experimental components, see [System Architecture](#1.2). For development environment setup using these repositories, see [Development Environment Setup](#2).

## Meta-Repository Architecture

The `autoware` repository functions as a meta-repository, meaning it does not contain functional source code itself but instead orchestrates the composition of a complete Autoware workspace by referencing other repositories. This pattern provides several benefits:

- **Minimal forking overhead**: Users can fork the meta-repository without inheriting large codebases.
- **Modular composition**: Different workspace configurations can be defined through different `.repos` files.
- **Version coordination**: A single commit in the meta-repository defines a tested, compatible set of versions across all component repositories via pinned versions in `.repos` files [repositories/autoware.repos:1-139]().
- **Separation of concerns**: Launch configurations, stable code, and experimental code are maintained independently.

### Repository Organization Diagram

```mermaid
graph TB
    subgraph "Meta-Repository Layer [autoware]"
        AUTOWARE["autoware<br/>(github.com/autowarefoundation/autoware)"]
        REPOS_DIR["repositories/"]
        AUTOWARE_REPOS["autoware.repos"]
        SIMULATOR_REPOS["simulator.repos"]
        TOOLS_REPOS["tools.repos"]
    end
    
    subgraph "Core Source Repositories"
        CORE["autoware_core<br/>(Stable ROS packages)"]
        UNIVERSE["autoware_universe<br/>(Experimental packages)"]
        LAUNCH["autoware_launch<br/>(Launch configurations)"]
    end
    
    subgraph "Supporting Infrastructure"
        MSGS["autoware_msgs<br/>(Interface definitions)"]
        UTILS["autoware_utils<br/>(Common C++ utilities)"]
    end
    
    AUTOWARE --> REPOS_DIR
    REPOS_DIR --> AUTOWARE_REPOS
    REPOS_DIR --> SIMULATOR_REPOS
    REPOS_DIR --> TOOLS_REPOS
    
    AUTOWARE_REPOS -.->|"vcs import"| CORE
    AUTOWARE_REPOS -.->|"vcs import"| UNIVERSE
    AUTOWARE_REPOS -.->|"vcs import"| LAUNCH
    AUTOWARE_REPOS -.->|"vcs import"| MSGS
    AUTOWARE_REPOS -.->|"vcs import"| UTILS
    
    LAUNCH -->|"launches nodes from"| CORE
    LAUNCH -->|"launches nodes from"| UNIVERSE
    UNIVERSE -->|"extends functionality"| CORE
    CORE -->|"uses"| MSGS
    UNIVERSE -->|"uses"| MSGS
```

**Diagram 1: Meta-repository architecture and relationships**

Sources: [repositories/autoware.repos:1-139](), [repositories/simulator.repos:1-6](), [repositories/tools.repos:1-6]()

## The .repos File Format

The `.repos` file format is a YAML-based specification used by `vcstool` (also called `vcs`) to define collections of repositories and their versions. Each entry specifies a local path, the repository URL, and a specific version (commit hash, tag, or branch).

### Standard .repos File Structure
In Autoware, these files are used to map remote git repositories to a local `src/` directory structure [repositories/autoware.repos:1-10]().

| Field | Description | Example |
|-------|-------------|---------|
| `type` | Version control system | `git` |
| `url` | Remote repository address | `https://github.com/autowarefoundation/autoware_core.git` |
| `version` | Specific commit, tag, or branch | `1.11.0` or `main` |

### Repository Categories

The `autoware` meta-repository organizes its `.repos` files in the `repositories/` directory:

| File | Purpose | Key Pointers |
|------|---------|--------------|
| `autoware.repos` | Production workspace | References `core/autoware_core` [repositories/autoware.repos:27-30]() and `universe/autoware_universe` [repositories/autoware.repos:45-48]() |
| `autoware-nightly.repos` | Bleeding-edge workspace | References `main` branches for rapid integration testing [repositories/autoware-nightly.repos:1-42]() |
| `simulator.repos` | Simulation environment | References `scenario_simulator_v2` [repositories/simulator.repos:2-5]() |
| `tools.repos` | Development utilities | References `autoware_tools` [repositories/tools.repos:2-5]() |
| `extra-packages.repos` | Optional drivers | References `tamagawa_imu_driver` and `pacmod_interface` [repositories/extra-packages.repos:1-10]() |

Sources: [repositories/autoware.repos:1-139](), [repositories/autoware-nightly.repos:1-42](), [repositories/tools.repos:1-6]()

## Core Repositories

### autoware (Meta-Repository)
The entry point for users. It contains the logic for environment setup and Docker image creation but delegates source code management to `.repos` files.

### autoware_core
Contains high-quality, stable ROS packages. These are the foundational components of the autonomous driving stack.
- **Location in workspace**: `src/core/autoware_core` [repositories/autoware.repos:27]()
- **Associated Messages**: `autoware_msgs`, `autoware_adapi_msgs` [repositories/autoware.repos:3-10]()

### autoware_universe
Contains experimental and cutting-edge ROS packages. This repository allows for rapid iteration of algorithms (sensing, perception, planning).
- **Location in workspace**: `src/universe/autoware_universe` [repositories/autoware.repos:45]()
- **External Dependencies**: Includes many third-party forks like `eagleye`, `rtklib_ros_bridge`, and `muSSP` [repositories/autoware.repos:58-73]()

### autoware_launch
The centralized repository for launch configurations and parameter files.
- **Location in workspace**: `src/launcher/autoware_launch` [repositories/autoware.repos:103]()
- **Role**: Orchestrates the startup of nodes defined in `core` and `universe`.

## Workspace Construction with vcstool

The `vcstool` utility automates the process of cloning and managing multiple repositories based on `.repos` file specifications. The `src/.gitignore` file is configured to ignore everything by default, ensuring that the cloned source code does not interfere with the meta-repository's version control [src/.gitignore:1-2]().

### Mapping Repositories to Code Entities

The following diagram bridges the YAML definitions in `.repos` files to the resulting filesystem structure in a developer's workspace.

```mermaid
graph LR
    subgraph "repositories/autoware.repos"
        R_CORE["core/autoware_core"]
        R_UNIV["universe/autoware_universe"]
        R_MSGS["core/autoware_msgs"]
        R_LAUN["launcher/autoware_launch"]
    end

    subgraph "Local Workspace (vcs import)"
        WS_SRC["src/"]
        WS_CORE["src/core/autoware_core/"]
        WS_UNIV["src/universe/autoware_universe/"]
        WS_MSGS["src/core/autoware_msgs/"]
        WS_LAUN["src/launcher/autoware_launch/"]
    end

    R_CORE -.->|"vcs import"| WS_CORE
    R_UNIV -.->|"vcs import"| WS_UNIV
    R_MSGS -.->|"vcs import"| WS_MSGS
    R_LAUN -.->|"vcs import"| WS_LAUN
    
    WS_SRC --- WS_CORE
    WS_SRC --- WS_UNIV
    WS_SRC --- WS_MSGS
    WS_SRC --- WS_LAUN
```

**Diagram 2: vcstool workspace construction mapping**

Sources: [repositories/autoware.repos:1-139](), [src/.gitignore:1-7]()

### Version Pinning Strategy

The `.repos` files in the `autoware` meta-repository pin specific commits or tags for all referenced repositories to ensure reproducibility.

- **Stable Releases**: `autoware.repos` uses specific version tags (e.g., `1.11.0`, `0.50.2`) [repositories/autoware.repos:6, 48]().
- **Nightly/Development**: `autoware-nightly.repos` uses the `main` branch to track the latest changes across the ecosystem [repositories/autoware-nightly.repos:5, 13, 29]().
- **External Dependencies**: Often pinned to specific commit hashes to prevent breaking changes from upstream repositories (e.g., `morai_msgs`, `glog`) [repositories/autoware.repos:57, 81]().

## Repository Dependency Flow

The flow of information and dependencies typically moves from core interfaces toward experimental implementations and finally to launch configurations.

```mermaid
graph TD
    subgraph "Interfaces & Utils"
        ADAPI["autoware_adapi_msgs<br/>(src/core/autoware_adapi_msgs)"]
        UTILS_LIB["autoware_utils<br/>(src/core/autoware_utils)"]
    end

    subgraph "Implementations"
        CORE_PKG["autoware_core<br/>(src/core/autoware_core)"]
        UNIV_PKG["autoware_universe<br/>(src/universe/autoware_universe)"]
    end

    subgraph "Execution"
        LAUNCH_PKG["autoware_launch<br/>(src/launcher/autoware_launch)"]
    end

    ADAPI --> CORE_PKG
    ADAPI --> UNIV_PKG
    UTILS_LIB --> CORE_PKG
    UTILS_LIB --> UNIV_PKG
    CORE_PKG --> LAUNCH_PKG
    UNIV_PKG --> LAUNCH_PKG
```

**Diagram 3: Dependency flow between repository entities**

Sources: [repositories/autoware.repos:1-106](), [repositories/autoware-nightly.repos:1-42]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/README.md](docker/README.md)
- [docker/docker-bake.hcl](docker/docker-bake.hcl)
- [repositories/autoware-nightly.repos](repositories/autoware-nightly.repos)
- [repositories/autoware.repos](repositories/autoware.repos)
- [repositories/tools.repos](repositories/tools.repos)
- [src/README.md](src/README.md)

</details>



This document provides a detailed explanation of the Autoware system architecture, focusing on the organization of core and universe components and the relationships between them. This page covers the high-level architecture, component organization, data flow, and interaction patterns that form the foundation of the Autoware autonomous driving stack.

## 1. Architectural Overview

Autoware follows a modular architecture organized around functional domains of autonomous driving. The system is designed with a clear separation between stable core components and experimental universe components to balance stability with innovation.

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "Autoware System Architecture"
        direction TB
        
        subgraph "Core Components (autoware_core)"
            core["autoware_core"]
            msgs["autoware_msgs"]
            adapi_msgs["autoware_adapi_msgs"]
            internal_msgs["autoware_internal_msgs"]
            utils["autoware_utils"]
            lanelet2["autoware_lanelet2_extension"]
            cmake["autoware_cmake"]
        end
        
        subgraph "Universe Components (autoware_universe)"
            universe["autoware_universe"]
            
            subgraph "Functional Modules"
                sensing["Sensing"]
                perception["Perception"]
                localization["Localization"]
                planning["Planning"]
                control["Control"]
                vehicle_interface["Vehicle Interface"]
            end
            
            universe --> sensing
            universe --> perception
            universe --> localization
            universe --> planning
            universe --> control
            universe --> vehicle_interface
        end
        
        subgraph "Launch Configuration"
            launch["autoware_launch"]
        end
        
        subgraph "External Dependencies"
            ext_deps["External Libraries & Tools"]
        end
        
        core <--> msgs
        core <--> adapi_msgs
        core <--> internal_msgs
        core <--> utils
        core <--> lanelet2
        core --> cmake
        
        core <--> universe
        
        universe <--> ext_deps
        core <--> ext_deps
        
        launch --> core
        launch --> universe
    end
```

Sources: [repositories/autoware.repos:1-139](), [src/README.md:1-13]()

## 2. Repository Organization

Autoware is distributed across multiple repositories to facilitate better organization, maintenance, and collaborative development. It uses a meta-repository pattern where the main `autoware` repository contains manifest files (`.repos`) to manage sub-repositories [src/README.md:1-13]().

```mermaid
graph TD
    subgraph "Autoware Repository Structure"
        meta["autoware<br>(Meta-repository)"]
        core["autoware_core<br>(Stable Components)"]
        universe["autoware_universe<br>(Experimental Components)"]
        launch["autoware_launch<br>(Launch Configuration)"]
        external["External Dependencies"]
        
        meta -->|includes| core
        meta -->|includes| universe
        meta -->|includes| launch
        meta -->|includes| external
        
        core -->|depends on| msgs["autoware_msgs"]
        core -->|depends on| adapi_msgs["autoware_adapi_msgs"]
        core -->|depends on| internal_msgs["autoware_internal_msgs"]
        core -->|depends on| utils["autoware_utils"]
        core -->|depends on| lanelet2["autoware_lanelet2_extension"]
        core -->|uses| cmake["autoware_cmake"]
        
        universe -->|uses| core
        universe -->|depends on| external
        
        launch -->|configures| core
        launch -->|configures| universe
    end
```

Sources: [repositories/autoware.repos:1-139](), [src/README.md:1-13]()

### 2.1 Repository Roles

| Repository | Role | Stability | Content |
|------------|------|-----------|---------|
| `autoware` | Meta-repository defining workspace [src/README.md:3-7]() | Stable | `.repos` files for `vcstool` [repositories/autoware.repos:1-139]() |
| `autoware_core` | Stable components [repositories/autoware.repos:27-30]() | Stable | Core libraries and foundational interfaces |
| `autoware_universe` | Experimental/Feature components [repositories/autoware.repos:45-48]() | Cutting-edge | Implementation of autonomous driving capabilities |
| `autoware_launch` | Configuration [repositories/autoware.repos:103-106]() | Configurable | Launch files and parameters for the full stack |
| External repositories | Supporting components | Varies | Third-party drivers (e.g., `nebula`, `eagleye`) [repositories/autoware.repos:66-73]() |

Sources: [repositories/autoware.repos:1-139](), [src/README.md:1-13]()

## 3. Core Architecture

The core architecture provides stable, foundational components that are essential for autonomous driving functionality.

### 3.1 Message Definitions

Autoware uses several message definition packages to standardize communication between components:

```mermaid
graph LR
    subgraph "Message Architecture"
        autoware_msgs["autoware_msgs<br>(Common Messages)"]
        adapi_msgs["autoware_adapi_msgs<br>(AD API Messages)"]
        internal_msgs["autoware_internal_msgs<br>(Internal Messages)"]
        tier4_msgs["tier4_autoware_msgs<br>(TIER IV Extensions)"]
    end
    
    autoware_msgs -->|used by| core["autoware_core"]
    adapi_msgs -->|used by| core
    internal_msgs -->|used by| core
    
    autoware_msgs -->|used by| universe["autoware_universe"]
    adapi_msgs -->|used by| universe
    internal_msgs -->|used by| universe
    tier4_msgs -->|used by| universe
```

Sources: [repositories/autoware.repos:3-14](), [repositories/autoware.repos:49-52]()

### 3.2 Core Components

Core components provide stable, foundational functionality for Autoware:

```mermaid
flowchart TD
    subgraph "Core Components"
        direction LR
        
        core["autoware_core"]
        
        subgraph "Utilities"
            utils["autoware_utils<br>(Common Utilities)"]
            lanelet2["autoware_lanelet2_extension<br>(Map Utilities)"]
            cmake["autoware_cmake<br>(Build Utilities)"]
        end
        
        subgraph "Messages"
            msgs["autoware_msgs"]
            adapi_msgs["autoware_adapi_msgs"]
            internal_msgs["autoware_internal_msgs"]
        end
        
        core --> utils
        core --> lanelet2
        core --> cmake
        core --> msgs
        core --> adapi_msgs
        core --> internal_msgs
    end
```

Sources: [repositories/autoware.repos:3-30]()

## 4. Universe Architecture

The Universe architecture provides the implementation of autonomous driving functionality organized by domains.

### 4.1 Functional Domains and Maturity

`autoware_universe` contains the majority of the functional code. Components are promoted from Universe to Core once they reach a high level of stability and standardization.

```mermaid
flowchart TD
    subgraph "autoware_universe Functional Domains"
        direction TB
        
        subgraph "Sensing"
            nebula["nebula (LiDAR)"]
            transport["transport_drivers"]
            socketcan["ros2_socketcan"]
        end
        
        subgraph "Localization"
            eagleye["eagleye"]
            rtklib["rtklib_ros_bridge"]
            llh["llh_converter"]
        end
        
        subgraph "Perception"
            bevdet["bevdet_vendor"]
            batched_nms["trt_batched_nms"]
            cuda_bb["cuda_blackboard"]
        end
        
        subgraph "Planning & Control"
            universe_pkg["autoware_universe"]
            negotiated["negotiated"]
        end
    end
```

Sources: [repositories/autoware.repos:45-101](), [repositories/autoware.repos:112-129]()

### 4.2 External Dependencies

Universe components rely on various external dependencies and vendor packages to support advanced features like GPU acceleration:

| Package | Purpose | Source |
|---------|---------|--------|
| `tier4_autoware_msgs` | TIER IV specific message extensions | [repositories/autoware.repos:49-52]() |
| `bevdet_vendor` | BEVDet TensorRT wrapper | [repositories/autoware.repos:82-85]() |
| `trt_batched_nms` | TensorRT Batched NMS plugin | [repositories/autoware.repos:86-89]() |
| `cuda_blackboard` | CUDA-based data sharing | [repositories/autoware.repos:90-93]() |
| `nebula` | LiDAR sensor driver framework | [repositories/autoware.repos:112-115]() |

Sources: [repositories/autoware.repos:44-139]()

## 5. Docker Layering Architecture

The system architecture is reflected in the Docker image hierarchy, which separates dependencies, development environments, and runtimes for both Core and Universe.

```mermaid
graph TB
    base(["base"]) --> core-deps(["core-dependencies"])
    base --> base-cuda-runtime(["base-cuda-runtime"])
    
    core-deps --> core-devel(["core-devel"])
    core-devel --> core(["core (runtime)"])
    
    core-devel --> universe-deps(["universe-dependencies"])
    universe-deps --> universe-devel(["universe-devel"])
    universe-devel --> universe(["universe (runtime)"])
    
    base-cuda-runtime --> base-cuda-devel(["base-cuda-devel"])
    base-cuda-devel --> universe-deps-cuda(["universe-dependencies-cuda"])
    universe-deps-cuda --> universe-devel-cuda(["universe-devel-cuda"])
    universe-devel-cuda --> universe-cuda(["universe-cuda (runtime)"])

    style base stroke-dasharray: 5 5
    style universe-cuda stroke-width:4px
```

Sources: [docker/README.md:5-27](), [docker/docker-bake.hcl:49-55]()

### Docker Image Roles

| Image Stage | Description |
|-------------|-------------|
| `base` | Foundation with ROS 2, Ansible, and system tools [docker/README.md:33]() |
| `core-devel` | Full development environment for `autoware_core` [docker/README.md:35]() |
| `universe-devel` | Builds all universe sources (CPU only) [docker/README.md:41]() |
| `universe-devel-cuda` | Builds all universe sources with CUDA/TensorRT support [docker/README.md:42]() |
| `universe-cuda` | Lightweight runtime image for deployment with GPU [docker/README.md:44]() |

Sources: [docker/README.md:29-44](), [docker/docker-bake.hcl:77-212]()

## 6. Maturity Pipeline

The separation between `autoware_core` and `autoware_universe` defines a maturity pipeline:

1.  **Experimental/New Features**: Developed within `autoware_universe` or as external repositories [repositories/autoware.repos:45-101]().
2.  **Stabilization**: Features are tested and refined in the Universe environment.
3.  **Promotion**: Once an interface or utility is deemed essential and stable, it is moved to `autoware_core` (e.g., `autoware_utils`, `autoware_msgs`) [repositories/autoware.repos:3-30]().
4.  **Standardization**: Core components define the APIs that all other components must follow.

Sources: [repositories/autoware.repos:1-139](), [src/README.md:1-13]()

## 7. Build and Execution Management

The system uses `vcstool` for workspace management and `colcon` for builds. The `autoware` repository provides the source of truth for versions via `.repos` files.

-   **Development**: Engineers use `core-devel` or `universe-devel` images to compile code [docker/README.md:35-42]().
-   **Nightly Builds**: Use `repositories/autoware-nightly.repos` which tracks the `main` branch of all components [repositories/autoware-nightly.repos:1-42]().
-   **Releases**: Use pinned versions in `repositories/autoware.repos` [repositories/autoware.repos:6-129]().

Sources: [src/README.md:21-29](), [docker/README.md:81-100]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ansible/playbooks/docker.yaml](ansible/playbooks/docker.yaml)
- [ansible/playbooks/install_docker.yaml](ansible/playbooks/install_docker.yaml)
- [ansible/playbooks/openadkit.yaml](ansible/playbooks/openadkit.yaml)
- [ansible/playbooks/role_rmw_implementation.yaml](ansible/playbooks/role_rmw_implementation.yaml)
- [ansible/playbooks/universe.yaml](ansible/playbooks/universe.yaml)
- [setup-dev-env.sh](setup-dev-env.sh)

</details>



This document provides an overview of the two primary methods for setting up an Autoware development environment: native installation using the setup script and Docker-based containerized development. It covers the prerequisites, workflow differences, and guidance for selecting the appropriate method based on your development needs.

For detailed information about specific setup components:
- Setup script usage and options: see [Setup Script (setup-dev-env.sh)](#2.1)
- Ansible provisioning system details: see [Ansible Roles and Playbooks](#2.2)
- GPU development environment: see [CUDA and TensorRT Installation](#2.3)
- ML model downloads: see [ML Model Artifacts](#2.4)

## Overview

Autoware supports two distinct approaches to environment provisioning:

1.  **Native Installation** - Uses `setup-dev-env.sh` to install dependencies directly on the host system via Ansible playbooks.
2.  **Docker-Based Development** - Uses containerized environments with pre-configured dependencies, orchestrated via scripts in the `docker/` directory.

Both methods support multi-architecture deployments (amd64/arm64) and multiple ROS distributions (Humble/Jazzy), with optional NVIDIA GPU acceleration.

> [!WARNING]
> The `setup-dev-env.sh` script and several Ansible playbooks are currently **deprecated** and scheduled for removal on 2026-05-24. Users are encouraged to migrate to the new Ansible command structure: `bash ansible/scripts/install-ansible.sh && ansible-playbook autoware.dev_env.install_dev_env`.

**Sources:** [setup-dev-env.sh:1-14](), [ansible/playbooks/universe.yaml:1-2]()

## Setup Method Comparison

The following table summarizes the key differences between the two setup approaches:

| Aspect | Native Installation | Docker-Based |
| :--- | :--- | :--- |
| **Entry Point** | `setup-dev-env.sh` | `docker/build.sh` |
| **Installation Target** | Host system | Container images |
| **Provisioning Method** | Ansible playbooks | Multi-stage Dockerfiles |
| **Workspace Location** | User-defined (e.g., `~/autoware`) | `/autoware` (container) |
| **GPU Support** | Optional NVIDIA libraries | Base and CUDA image variants |
| **Development Tools** | Optional (pre-commit, clang-format) | Included in `-devel` images |
| **System Impact** | Modifies host system | Isolated in containers |
| **Best For** | Active development, debugging | CI/CD, reproducible builds |

**Sources:** [setup-dev-env.sh:17-32](), [ansible/playbooks/universe.yaml:45-73](), [ansible/playbooks/docker.yaml:24-29]()

## Setup Method Selection Workflow

```mermaid
graph TB
    START["Development Environment<br/>Setup Required"]
    
    Q1{"Need to modify<br/>system dependencies<br/>or build tools?"}
    Q2{"CI/CD or<br/>multi-platform<br/>builds?"}
    Q3{"GPU-accelerated<br/>perception<br/>required?"}
    Q4{"Active code<br/>development vs<br/>runtime only?"}
    
    NATIVE_FULL["Native Installation<br/>setup-dev-env.sh"]
    NATIVE_GPU["Native + NVIDIA<br/>setup-dev-env.sh<br/>(prompt_install_nvidia=y)"]
    DOCKER_DEVEL["Docker Development<br/>(devel images)"]
    DOCKER_CUDA["Docker CUDA<br/>(cuda images)"]
    DOCKER_RUNTIME["Docker Runtime<br/>(runtime images)"]
    
    START --> Q1
    Q1 -->|Yes| NATIVE_FULL
    Q1 -->|No| Q2
    
    Q2 -->|Yes| Q4
    Q2 -->|No| Q3
    
    Q3 -->|Yes| NATIVE_GPU
    Q3 -->|No| NATIVE_FULL
    
    Q4 -->|Development| DOCKER_DEVEL
    Q4 -->|Runtime| DOCKER_RUNTIME
    
    DOCKER_DEVEL --> Q3
    Q3 -->|Yes<br/>GPU| DOCKER_CUDA
    Q3 -->|No| DOCKER_DEVEL
```

**Sources:** [setup-dev-env.sh:55-66](), [ansible/playbooks/universe.yaml:60-66]()

## Prerequisites

Both setup methods require a base Ubuntu system with specific prerequisites:

### System Requirements

| Requirement | Specification |
| :--- | :--- |
| **Operating System** | Ubuntu 22.04 or 24.04 |
| **Architecture** | x86_64 (amd64) or aarch64 (arm64) |
| **ROS Distribution** | Humble (22.04) or Jazzy (24.04) |

The setup scripts perform OS verification to ensure compatibility.

**Sources:** [ansible/playbooks/universe.yaml:27-30](), [ansible/playbooks/openadkit.yaml:11-14]()

### Required Tools

The `setup-dev-env.sh` script automatically handles the installation of bootstrap tools:
- **sudo**: For privilege escalation [setup-dev-env.sh:168-171]()
- **git**: For repository management [setup-dev-env.sh:174-177]()
- **pipx**: To manage the **Ansible** installation [setup-dev-env.sh:186-194]()

## Native Installation Architecture

The native installation workflow uses `setup-dev-env.sh` as the orchestrator, which configures and executes Ansible playbooks.

### Orchestration Flow

```mermaid
graph TB
    subgraph "Entry Point: setup-dev-env.sh"
        INIT["Initialize variables<br/>(ros-distro, data-dir)"]
        PARSE["Parse CLI Arguments<br/>(--no-nvidia, --runtime, --module)"]
    end
    
    subgraph "Bootstrap"
        INSTALL_TOOLS["Install sudo, git, pipx"]
        INSTALL_ANSIBLE["pipx install ansible==10.*"]
        GALAXY["ansible-galaxy collection install<br/>-r ansible-galaxy-requirements.yaml"]
    end
    
    subgraph "Playbook Execution"
        SELECT_PB{"Select Playbook"}
        PB_UNIVERSE["autoware.dev_env.universe"]
        PB_OPENADKIT["autoware.dev_env.openadkit"]
        PB_DOCKER["autoware.dev_env.docker"]
        
        RUN["ansible-playbook<br/>(with extra-vars)"]
    end
    
    INIT --> PARSE
    PARSE --> INSTALL_TOOLS
    INSTALL_TOOLS --> INSTALL_ANSIBLE
    INSTALL_ANSIBLE --> GALAXY
    GALAXY --> SELECT_PB
    
    SELECT_PB -->|default| PB_UNIVERSE
    SELECT_PB -->|openadkit| PB_OPENADKIT
    SELECT_PB -->|docker| PB_DOCKER
    
    PB_UNIVERSE --> RUN
    PB_OPENADKIT --> RUN
    PB_DOCKER --> RUN
```

**Sources:** [setup-dev-env.sh:35-208]()

### Native Installation Command Examples

```bash
# Full development environment with GPU support (default)
./setup-dev-env.sh

# Non-interactive CI installation, skipping NVIDIA drivers
./setup-dev-env.sh -y --no-nvidia

# Install specific ROS distribution
./setup-dev-env.sh --ros-distro jazzy

# Setup Docker engine and NVIDIA container toolkit
./setup-dev-env.sh docker
```

**Sources:** [setup-dev-env.sh:17-32](), [setup-dev-env.sh:80-83]()

## Ansible Playbook Structure

The provisioning logic is modularized into Ansible roles. The `universe.yaml` playbook serves as the primary entry point for a full Autoware Universe setup.

### Role Execution Order

The playbook executes roles in the following categories:
1.  **Base Dependencies**: `ros2`, `ros2_dev_tools`, `rmw_implementation`, `build_tools`.
2.  **Module Dependencies**: `acados`, `geographiclib`.
3.  **NVIDIA Stack**: `cuda`, `tensorrt`, `spconv` (conditional on `prompt_install_nvidia`).
4.  **Development Tools**: `dev_tools` (conditional on `install_devel`).
5.  **Artifacts**: `artifacts` (conditional on `prompt_download_artifacts`).

**Sources:** [ansible/playbooks/universe.yaml:45-77]()

## Docker-Based Development

For users preferring isolation, Autoware provides Docker-based environments. The `docker.yaml` playbook (or its successor `install_docker.yaml`) prepares the host to run these containers.

### Docker Host Setup

The setup ensures the following are installed:
- **Docker Engine**: The core container runtime.
- **NVIDIA Container Toolkit**: Enables GPU passthrough to containers.

```mermaid
graph LR
    subgraph "Host Preparation (Ansible)"
        DOCKER_ENG["role: docker_engine"]
        NV_TOOLKIT["role: nvidia_container_toolkit"]
    end
    
    subgraph "Docker Stack"
        BASE["Dockerfile.base"]
        DEVEL["-devel images"]
        RUNTIME["runtime images"]
    end
    
    DOCKER_ENG --> BASE
    NV_TOOLKIT --> DEVEL
```

**Sources:** [ansible/playbooks/docker.yaml:25-29](), [ansible/playbooks/install_docker.yaml:10-16]()

## Post-Setup: Artifacts and ML Models

Regardless of the installation method, Autoware requires various ML model artifacts (ONNX files) for perception and planning modules. These are managed by the `artifacts` role, which can be triggered during setup.

- **Data Directory**: Default is `$HOME/autoware_data`.
- **Download Option**: Enabled via `--download-artifacts` in the setup script.

**Sources:** [setup-dev-env.sh:27-29](), [setup-dev-env.sh:142-155](), [ansible/playbooks/universe.yaml:72-73]()

---

# Page: Setup Script (setup-dev-env.sh)

# Setup Script (setup-dev-env.sh)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ansible/playbooks/docker.yaml](ansible/playbooks/docker.yaml)
- [ansible/playbooks/install_dev_env.yaml](ansible/playbooks/install_dev_env.yaml)
- [ansible/playbooks/install_docker.yaml](ansible/playbooks/install_docker.yaml)
- [ansible/roles/artifacts/defaults/main.yaml](ansible/roles/artifacts/defaults/main.yaml)
- [ansible/roles/artifacts/meta/main.yaml](ansible/roles/artifacts/meta/main.yaml)
- [ansible/scripts/install-ansible.sh](ansible/scripts/install-ansible.sh)
- [setup-dev-env.sh](setup-dev-env.sh)

</details>



## Purpose and Scope

The `setup-dev-env.sh` script is the primary entry point for setting up a native Autoware development environment. It orchestrates Ansible-based provisioning to install ROS 2, build tools, optional NVIDIA libraries, development utilities, and ML artifacts on Ubuntu systems.

> [!WARNING]
> This script is **DEPRECATED** and scheduled for removal on 2026-05-24. Users are encouraged to migrate to the new installation method: `bash ansible/scripts/install-ansible.sh && ansible-playbook autoware.dev_env.install_dev_env`.
> **Sources**: [setup-dev-env.sh:2-4](), [setup-dev-env.sh:12-14]()

## Overview

The `setup-dev-env.sh` script provides a unified interface for provisioning Autoware development environments. It performs three primary functions:

1.  **Argument parsing and validation**: Processes command-line options to configure installation behavior.
2.  **Dependency bootstrapping**: Installs prerequisite tools (`sudo`, `git`, `python3-pip`, `python3-venv`, `pipx`, and `ansible`).
3.  **Ansible orchestration**: Constructs and executes `ansible-playbook` commands with appropriate variables and tags.

**Sources**: [setup-dev-env.sh:10-209]()

## Command-Line Options

The script accepts several options to customize the installation process:

| Option | Description | Default |
| :--- | :--- | :--- |
| `--help`, `-h` | Display help message and exit | N/A |
| `-y` | Use non-interactive mode (for CI) | Interactive |
| `-v` | Enable verbose debug outputs (adds `-vvv` to Ansible) | Disabled |
| `--no-nvidia` | Disable installation of NVIDIA roles (`cuda`, `tensorrt`) | Enabled |
| `--no-cuda-drivers` | Disable installation of `cuda-drivers` in the `cuda` role | Enabled |
| `--runtime` | Disable installation of dev packages (sets `ros-base`) | `desktop` |
| `--data-dir <path>` | Set directory for artifacts | `$HOME/autoware_data` |
| `--download-artifacts` | Download ML artifacts | False |
| `--module <name>` | Specify a specific module to install | `all` |
| `--ros-distro <distro>` | Specify ROS distribution (`humble` or `jazzy`) | `humble` |

**Sources**: [setup-dev-env.sh:17-33](), [setup-dev-env.sh:41-89]()

## Script Execution Flow

The following diagram illustrates the complete execution sequence from script invocation to Ansible completion:

### Execution Sequence (setup-dev-env.sh)

```mermaid
flowchart TD
    START["setup-dev-env.sh invocation"]
    PARSE["Parse CLI arguments<br/>(lines 41-89)"]
    SELECT_PLAY["Select target playbook<br/>target_playbook='autoware.dev_env.universe'<br/>(lines 92-96)"]
    CONFIRM{"Interactive mode?<br/>(option_yes)"}
    PROMPT["Display confirmation prompt<br/>(lines 105-112)"]
    CANCEL["Exit 1: Cancelled"]
    BUILD_ARGS["Build ansible_args array<br/>(lines 114-165)"]
    CHECK_SUDO{"sudo installed?"}
    INSTALL_SUDO["apt-get install sudo<br/>(lines 168-171)"]
    CHECK_GIT{"git installed?"}
    INSTALL_GIT["apt-get install git<br/>(lines 174-177)"]
    INSTALL_PIP["apt-get install python3-pip python3-venv<br/>(lines 180-183)"]
    INSTALL_PIPX["apt-get install pipx<br/>(lines 186-189)"]
    INSTALL_ANSIBLE["pipx install ansible==10.*<br/>(lines 192-194)"]
    GALAXY["ansible-galaxy collection install<br/>ansible-galaxy-requirements.yaml<br/>(lines 197-198)"]
    ANSIBLE_RUN["ansible-playbook target_playbook ansible_args<br/>(lines 201-202)"]
    SUCCESS["Exit 0: Completed"]
    FAILURE["Exit 1: Failed"]
    
    START --> PARSE
    PARSE --> SELECT_PLAY
    SELECT_PLAY --> CONFIRM
    CONFIRM -->|No: -y not set| PROMPT
    PROMPT -->|User declines| CANCEL
    PROMPT -->|User accepts| BUILD_ARGS
    CONFIRM -->|Yes: -y set| BUILD_ARGS
    BUILD_ARGS --> CHECK_SUDO
    CHECK_SUDO -->|No| INSTALL_SUDO
    CHECK_SUDO -->|Yes| CHECK_GIT
    INSTALL_SUDO --> CHECK_GIT
    CHECK_GIT -->|No| INSTALL_GIT
    CHECK_GIT -->|Yes| INSTALL_PIP
    INSTALL_GIT --> INSTALL_PIP
    INSTALL_PIP --> INSTALL_PIPX
    INSTALL_PIPX --> INSTALL_ANSIBLE
    INSTALL_ANSIBLE --> GALAXY
    GALAXY --> ANSIBLE_RUN
    ANSIBLE_RUN -->|Success| SUCCESS
    ANSIBLE_RUN -->|Failure| FAILURE
```

**Sources**: [setup-dev-env.sh:10-208]()

## Playbook Orchestration

The script maps its arguments to specific Ansible variables and playbooks.

### Playbook Selection
The target playbook is determined by the first positional argument. If none is provided, it defaults to `universe`.
*   `universe`: [ansible/playbooks/install_dev_env.yaml]() (via the `autoware.dev_env.universe` collection)
*   `docker`: [ansible/playbooks/install_docker.yaml]() (via the `autoware.dev_env.docker` collection)

**Sources**: [setup-dev-env.sh:92-96]()

### Variable Mapping (Code to Ansible)

The script translates CLI options into `--extra-vars` for Ansible:

| CLI Option | Ansible Variable | Logic |
| :--- | :--- | :--- |
| `--no-nvidia` | `prompt_install_nvidia=n` | [setup-dev-env.sh:123-124]() |
| `--no-cuda-drivers` | `cuda_install_drivers=false` | [setup-dev-env.sh:130-132]() |
| `--runtime` | `ros2_installation_type=ros-base`, `install_devel=N` | [setup-dev-env.sh:135-137]() |
| `--data-dir` | `data_dir` | [setup-dev-env.sh:155]() |
| `--download-artifacts`| `prompt_download_artifacts=y` | [setup-dev-env.sh:150-153]() |
| `--module` | `module` | [setup-dev-env.sh:158-160]() |
| `--ros-distro` | `rosdistro` | [setup-dev-env.sh:163-165]() |

### Ansible Playbook Mapping

The following diagram bridges the script's logic to the actual Ansible roles defined in the playbooks:

```mermaid
graph TD
    subgraph "setup-dev-env.sh"
        PLAYBOOK_VAR["target_playbook"]
        EXTRA_VARS["ansible_args (--extra-vars)"]
    end

    subgraph "ansible/playbooks/install_dev_env.yaml"
        ROLE_ROS2["autoware.dev_env.ros2"]
        ROLE_BUILD["autoware.dev_env.build_tools"]
        ROLE_CUDA["autoware.dev_env.cuda"]
        ROLE_TRT["autoware.dev_env.tensorrt"]
        ROLE_ART["autoware.dev_env.artifacts"]
    end

    subgraph "ansible/playbooks/install_docker.yaml"
        ROLE_DOCKER["autoware.dev_env.docker_engine"]
        ROLE_NV_CONT["autoware.dev_env.nvidia_container_toolkit"]
    end

    PLAYBOOK_VAR -- "universe" --> ROLE_ROS2
    PLAYBOOK_VAR -- "universe" --> ROLE_BUILD
    PLAYBOOK_VAR -- "universe" --> ROLE_CUDA
    PLAYBOOK_VAR -- "docker" --> ROLE_DOCKER
    PLAYBOOK_VAR -- "docker" --> ROLE_NV_CONT
    
    EXTRA_VARS -- "rosdistro" --> ROLE_ROS2
    EXTRA_VARS -- "cuda_install_drivers" --> ROLE_CUDA
    EXTRA_VARS -- "data_dir" --> ROLE_ART
```

**Sources**: [setup-dev-env.sh:92-96](), [ansible/playbooks/install_dev_env.yaml:22-71](), [ansible/playbooks/install_docker.yaml:10-15]()

## Dependency Bootstrapping Sequence

Before running Ansible, the script ensures the local machine has the necessary tools to execute the playbooks.

1.  **Sudo & Git**: Installs basic system utilities if missing. [setup-dev-env.sh:168-177]()
2.  **Python & Pip**: Installs `python3-pip` and `python3-venv` to support `pipx`. [setup-dev-env.sh:180-183]()
3.  **Pipx**: Used to install Ansible in an isolated environment to avoid system package conflicts. [setup-dev-env.sh:186-189]()
4.  **Ansible**: Specifically installs `ansible==10.*`. [setup-dev-env.sh:191-194]()
5.  **Ansible Galaxy**: Installs required collections from `ansible-galaxy-requirements.yaml`. [setup-dev-env.sh:197-198]()

## Integration with Ansible Roles

The script serves as a wrapper for the `autoware.dev_env` Ansible collection. Key roles orchestrated include:

*   **ros2**: Handles base ROS 2 installation. [ansible/playbooks/install_dev_env.yaml:24-25]()
*   **cuda**: Installs NVIDIA CUDA Toolkit and drivers. [ansible/playbooks/install_dev_env.yaml:59-60]()
*   **artifacts**: Downloads pre-trained models and data. The default directory is `{{ ansible_env.HOME }}/autoware_data`. [ansible/roles/artifacts/defaults/main.yaml:1]()
*   **docker_engine**: Installs the Docker runtime. [ansible/playbooks/install_docker.yaml:11-12]()

**Sources**: [ansible/playbooks/install_dev_env.yaml:1-71](), [ansible/playbooks/install_docker.yaml:1-16](), [ansible/roles/artifacts/defaults/main.yaml:1]()

---

# Page: Ansible Roles and Playbooks

# Ansible Roles and Playbooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ansible-lint](.ansible-lint)
- [.github/workflows/pre-commit-ansible.yaml](.github/workflows/pre-commit-ansible.yaml)
- [.pre-commit-config-ansible.yaml](.pre-commit-config-ansible.yaml)
- [ansible-galaxy-requirements.yaml](ansible-galaxy-requirements.yaml)
- [ansible/.gitignore](ansible/.gitignore)
- [ansible/COLCON_IGNORE](ansible/COLCON_IGNORE)
- [ansible/galaxy.yml](ansible/galaxy.yml)
- [ansible/playbooks/download_artifacts.yaml](ansible/playbooks/download_artifacts.yaml)
- [ansible/playbooks/install_image_deps.yaml](ansible/playbooks/install_image_deps.yaml)
- [ansible/playbooks/install_nvidia.yaml](ansible/playbooks/install_nvidia.yaml)
- [ansible/playbooks/install_rmw.yaml](ansible/playbooks/install_rmw.yaml)
- [ansible/playbooks/install_rviz_theme.yaml](ansible/playbooks/install_rviz_theme.yaml)
- [ansible/playbooks/install_spconv.yaml](ansible/playbooks/install_spconv.yaml)
- [ansible/playbooks/openadkit.yaml](ansible/playbooks/openadkit.yaml)
- [ansible/playbooks/role_rmw_implementation.yaml](ansible/playbooks/role_rmw_implementation.yaml)
- [ansible/playbooks/setup_acados.yaml](ansible/playbooks/setup_acados.yaml)
- [ansible/playbooks/telegraf.yaml](ansible/playbooks/telegraf.yaml)
- [ansible/playbooks/universe.yaml](ansible/playbooks/universe.yaml)
- [ansible/roles/build_tools/README.md](ansible/roles/build_tools/README.md)
- [ansible/roles/build_tools/tasks/main.yaml](ansible/roles/build_tools/tasks/main.yaml)
- [ansible/roles/dev_tools/tasks/main.yaml](ansible/roles/dev_tools/tasks/main.yaml)
- [ansible/roles/gdown/README.md](ansible/roles/gdown/README.md)
- [ansible/roles/gdown/tasks/main.yaml](ansible/roles/gdown/tasks/main.yaml)
- [ansible/roles/rmw_implementation/README.md](ansible/roles/rmw_implementation/README.md)
- [ansible/roles/rmw_implementation/tasks/main.yaml](ansible/roles/rmw_implementation/tasks/main.yaml)
- [ansible/roles/ros2/README.md](ansible/roles/ros2/README.md)
- [ansible/roles/ros2/tasks/main.yaml](ansible/roles/ros2/tasks/main.yaml)
- [ansible/roles/ros2_dev_tools/README.md](ansible/roles/ros2_dev_tools/README.md)
- [ansible/roles/ros2_dev_tools/tasks/main.yaml](ansible/roles/ros2_dev_tools/tasks/main.yaml)

</details>



This document explains the Ansible-based provisioning system used to automate development environment setup for Autoware. The system provides declarative, idempotent installation of ROS 2, build tools, NVIDIA libraries (CUDA, TensorRT), development utilities, and ML artifacts. For information about using the entry point script, see [Setup Script (setup-dev-env.sh)](./2.1). For details on CUDA/TensorRT installation specifics, see [CUDA and TensorRT Installation](./2.3). For ML artifact downloading, see [ML Model Artifacts](./2.4).

## Entry Point and Orchestration

The `setup-dev-env.sh` script serves as the primary orchestrator for the Ansible provisioning system. It performs environment detection, parses command-line arguments, and invokes the appropriate Ansible playbook.

### Script Flow

```mermaid
graph TB
    START["setup-dev-env.sh execution"]
    PARSE["Parse CLI arguments"]
    SELECT["Select target playbook"]
    ENV_LOAD["Load environment files"]
    DEPS["Install dependencies"]
    ANSIBLE_INSTALL["Install Ansible via pipx"]
    GALAXY["Install Ansible collections"]
    BUILD_ARGS["Build ansible_args array"]
    INVOKE["Invoke ansible-playbook"]
    
    START --> PARSE
    PARSE --> SELECT
    SELECT --> ENV_LOAD
    ENV_LOAD --> DEPS
    DEPS --> ANSIBLE_INSTALL
    ANSIBLE_INSTALL --> GALAXY
    GALAXY --> BUILD_ARGS
    BUILD_ARGS --> INVOKE
```

### Target Playbook Selection

The script determines which playbook to execute based on positional arguments. Note that many standalone playbooks are currently marked as deprecated in favor of `install_dev_env.yaml` [ansible/playbooks/universe.yaml:1-2]().

| CLI Argument | Target Playbook | Purpose |
|--------------|-----------------|---------|
| (none or `universe`) | `autoware.dev_env.universe` | Full development environment with all dependencies [ansible/playbooks/universe.yaml:4]() |
| `openadkit` | `autoware.dev_env.openadkit` | Container-focused environment [ansible/playbooks/openadkit.yaml:4]() |
| `artifacts` | `autoware.dev_env.artifacts` | Download ML models and artifacts [ansible/playbooks/download_artifacts.yaml:4]() |

**Sources:** [ansible/playbooks/universe.yaml:1-5](), [ansible/playbooks/openadkit.yaml:1-5](), [ansible/playbooks/download_artifacts.yaml:1-11]()

## Playbook Architecture

### universe.yaml Playbook

The `universe.yaml` playbook implements a comprehensive development environment setup. It includes user prompts for interactive installations and OS verification.

```mermaid
graph TB
    subgraph "Pre-tasks [ansible/playbooks/universe.yaml:26-44]"
        OS_VERIFY["Verify OS [ansible/playbooks/universe.yaml:27-30]"]
        PRINT_ARGS["Print args [ansible/playbooks/universe.yaml:32-37]"]
        WARN["NVIDIA Warning [ansible/playbooks/universe.yaml:39-44]"]
    end
    
    subgraph "Base Dependencies [ansible/playbooks/universe.yaml:47-55]"
        ROS2["autoware.dev_env.ros2"]
        ROS2_DEV["autoware.dev_env.ros2_dev_tools"]
        RMW["autoware.dev_env.rmw_implementation"]
        GDOWN["autoware.dev_env.gdown"]
        BUILD["autoware.dev_env.build_tools"]
        AGNOCAST["autoware.dev_env.agnocast"]
    end
    
    subgraph "Module Dependencies [ansible/playbooks/universe.yaml:58-65]"
        ACADOS["autoware.dev_env.acados"]
        GEO["autoware.dev_env.geographiclib"]
        CUDA["autoware.dev_env.cuda"]
        TENSORRT["autoware.dev_env.tensorrt"]
        SPCONV["autoware.dev_env.spconv"]
    end
    
    subgraph "Optional Components [ansible/playbooks/universe.yaml:68-76]"
        DEV_TOOLS["autoware.dev_env.dev_tools"]
        ARTIFACTS["autoware.dev_env.artifacts"]
        QT5["autoware.dev_env.qt5ct_setup"]
    end
    
    OS_VERIFY --> PRINT_ARGS
    PRINT_ARGS --> WARN
    WARN --> ROS2
    ROS2 --> ROS2_DEV
    ROS2_DEV --> RMW
    RMW --> GDOWN
    GDOWN --> BUILD
    BUILD --> AGNOCAST
    AGNOCAST --> ACADOS
    ACADOS --> GEO
    GEO --> CUDA
    CUDA --> TENSORRT
    TENSORRT --> SPCONV
    SPCONV --> DEV_TOOLS
    DEV_TOOLS --> ARTIFACTS
    ARTIFACTS --> QT5
```

**Sources:** [ansible/playbooks/universe.yaml:1-77]()

### User Prompts and Conditional Execution

The `universe.yaml` playbook defines three user prompts at [ansible/playbooks/universe.yaml:10-25]():

1.  **`prompt_install_nvidia`**: Controls execution of CUDA, TensorRT, and spconv roles via `when: prompt_install_nvidia == 'y'` [ansible/playbooks/universe.yaml:61,63,65]().
2.  **`prompt_download_artifacts`**: Controls execution of the `artifacts` role [ansible/playbooks/universe.yaml:73]().
3.  **`install_devel`**: Controls installation of recommended development tools [ansible/playbooks/universe.yaml:69]().

**Sources:** [ansible/playbooks/universe.yaml:10-25](), [ansible/playbooks/universe.yaml:60-74]()

## Core Role Implementations

### ROS 2 Role (`autoware.dev_env.ros2`)

This role automates the official ROS 2 installation process for Ubuntu. It fetches the latest `ros-apt-source` package from GitHub to configure the repositories [ansible/roles/ros2/tasks/main.yaml:1-21]().

**Key Tasks:**
- **Repository Setup**: Downloads and installs the `.deb` for ROS apt sources [ansible/roles/ros2/tasks/main.yaml:17-26]().
- **Package Installation**: Installs `ros-{{ rosdistro }}-{{ ros2_installation_type }}` [ansible/roles/ros2/tasks/main.yaml:39-47]().
- **Environment Setup**: Appends `source /opt/ros/{{ rosdistro }}/setup.bash` to `~/.bashrc` and `/etc/skel/.bashrc` [ansible/roles/ros2/tasks/main.yaml:54-65]().

**Sources:** [ansible/roles/ros2/tasks/main.yaml:1-65](), [ansible/roles/ros2/README.md:1-70]()

### RMW Implementation Role (`autoware.dev_env.rmw_implementation`)

Handles the selection and installation of the ROS 2 Middleware (DDS) implementation.

**Key Tasks:**
- **Package Installation**: Installs the specified RMW package (e.g., `rmw_cyclonedds_cpp`) [ansible/roles/rmw_implementation/tasks/main.yaml:17-24]().
- **Variable Export**: Ensures `export RMW_IMPLEMENTATION={{ rmw_implementation__name }}` is present in user bash configurations [ansible/roles/rmw_implementation/tasks/main.yaml:26-42]().

**Sources:** [ansible/roles/rmw_implementation/tasks/main.yaml:1-42](), [ansible/roles/rmw_implementation/README.md:1-35]()

### Development Tools Role (`autoware.dev_env.dev_tools`)

Installs various utilities required for the Autoware development workflow.

| Tool | Implementation | File Reference |
| :--- | :--- | :--- |
| Git LFS | `apt: name=git-lfs` | [ansible/roles/dev_tools/tasks/main.yaml:2-11]() |
| pipx | `apt: name=pipx` | [ansible/roles/dev_tools/tasks/main.yaml:13-18]() |
| pre-commit | `pipx: name=pre-commit` | [ansible/roles/dev_tools/tasks/main.yaml:20-23]() |
| clang-format | `pipx: name=clang-format` | [ansible/roles/dev_tools/tasks/main.yaml:25-28]() |
| PlotJuggler | `apt: name=ros-{{ rosdistro }}-plotjuggler` | [ansible/roles/dev_tools/tasks/main.yaml:37-51]() |

**Sources:** [ansible/roles/dev_tools/tasks/main.yaml:1-57]()

## Code Quality and Maintenance

The Ansible codebase is subject to automated linting and quality checks.

### Ansible Linting
The project uses `ansible-lint` to enforce best practices. Certain rules are skipped or downgraded to warnings in `.ansible-lint` [ansible/.ansible-lint:1-7]():
- `galaxy`: Skipped as the collection is not published to the public Galaxy.
- `package-latest`: Allowed to ensure development environments use the latest versions.
- `complexity`: Large task files are permitted for setup roles.

### CI Integration
A GitHub Action `pre-commit-ansible` runs on every pull request [github/workflows/pre-commit-ansible.yaml:5-9](). It installs dependencies from `ansible-galaxy-requirements.yaml` [github/workflows/pre-commit-ansible.yaml:31-33]() and executes the linting process defined in `.pre-commit-config-ansible.yaml` [github/workflows/pre-commit-ansible.yaml:35-39]().

**Sources:** [ansible/.ansible-lint:1-7](), [.pre-commit-config-ansible.yaml:1-14](), [.github/workflows/pre-commit-ansible.yaml:1-39]()

---

# Page: CUDA and TensorRT Installation

# CUDA and TensorRT Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ansible/roles/cuda/README.md](ansible/roles/cuda/README.md)
- [ansible/roles/cuda/defaults/main.yaml](ansible/roles/cuda/defaults/main.yaml)
- [ansible/roles/cuda/tasks/main.yaml](ansible/roles/cuda/tasks/main.yaml)
- [ansible/roles/nvidia_container_toolkit/README.md](ansible/roles/nvidia_container_toolkit/README.md)
- [ansible/roles/rmw_implementation/defaults/main.yaml](ansible/roles/rmw_implementation/defaults/main.yaml)
- [ansible/roles/spconv/README.md](ansible/roles/spconv/README.md)
- [ansible/roles/spconv/defaults/main.yaml](ansible/roles/spconv/defaults/main.yaml)
- [ansible/roles/spconv/tasks/main.yaml](ansible/roles/spconv/tasks/main.yaml)
- [ansible/roles/tensorrt/README.md](ansible/roles/tensorrt/README.md)
- [ansible/roles/tensorrt/defaults/main.yaml](ansible/roles/tensorrt/defaults/main.yaml)
- [ansible/roles/tensorrt/tasks/main.yaml](ansible/roles/tensorrt/tasks/main.yaml)

</details>



## Purpose and Scope

This document provides a detailed technical guide for setting up the NVIDIA GPU development environment within Autoware. This setup includes the CUDA Toolkit, cuDNN, TensorRT, and specialized libraries like `spconv`. These components are critical for GPU-accelerated tasks such as deep learning inference in perception and high-performance point cloud processing in localization.

Sources: [ansible/roles/cuda/README.md:1-6](), [ansible/roles/tensorrt/README.md:1-3](), [ansible/roles/spconv/README.md:1-4]()

## Version Compatibility

Autoware requires specific versions of the NVIDIA stack to ensure stability across the distributed repository. The current target versions are:

| Component | x86_64 (amd64) | ARM64 (sbsa/jetson) | Notes |
|-----------|----------------|---------------------|-------|
| CUDA Toolkit | `12.8` | `12.8` | Minimum driver version `570` [ansible/roles/cuda/README.md:18-19]() |
| TensorRT | `10.8.0.43-1+cuda12.8` | `10.3.0.26-1+cuda12.5` | Defined via Jinja2 in Ansible [ansible/roles/tensorrt/defaults/main.yaml:1-1]() |
| spconv / cumm | `2.3.8` / `0.5.3` | `2.3.8` / `0.5.3` | Supports `-sbsa` and `-jetson` variants [ansible/roles/spconv/README.md:8-13]() |

Sources: [ansible/roles/cuda/defaults/main.yaml:2-2](), [ansible/roles/tensorrt/defaults/main.yaml:1-1](), [ansible/roles/spconv/defaults/main.yaml:1-3]()

## System Architecture and Data Flow

The GPU environment is provisioned using Ansible roles that orchestrate the installation of binary packages and system configuration.

### Logic Flow: GPU Environment Provisioning

```mermaid
flowchart TD
    subgraph "Ansible Orchestration"
        main["setup-dev-env.sh"] --> |"Orchestrates"| play["universe.yaml"]
        play --> role_cuda["Role: cuda"]
        play --> role_trt["Role: tensorrt"]
        play --> role_spconv["Role: spconv"]
    end

    subgraph "Code Entities & Actions"
        role_cuda --> |"cuda_architecture"| task_key["Install cuda-keyring"]
        task_key --> task_libs["Install cuda-minimal-build"]
        task_libs --> task_env["Update .bashrc PATH"]
        
        role_trt --> |"tensorrt_version"| task_trt["apt install libnvinfer10"]
        task_trt --> task_hold["apt-mark hold"]
        
        role_spconv --> |"spconv_version"| task_spconv["Install cumm & spconv .deb"]
    end

    subgraph "System Configuration"
        task_env --> bashrc[".bashrc / /etc/skel/.bashrc"]
        role_cuda --> vendors["/etc/vulkan/icd.d/nvidia_icd.json"]
        role_cuda --> gl["/etc/glvnd/egl_vendor.d/10_nvidia.json"]
    end
```

Sources: [ansible/roles/cuda/tasks/main.yaml:2-85](), [ansible/roles/tensorrt/tasks/main.yaml:1-49](), [ansible/roles/spconv/tasks/main.yaml:1-33]()

## Implementation Details

### 1. CUDA Toolkit Role
The `cuda` role manages the repository lifecycle and driver installation. It dynamically determines the architecture name (e.g., `sbsa` for ARM64) to fetch the correct `cuda-keyring` [ansible/roles/cuda/tasks/main.yaml:2-9]().

Key tasks include:
- **Library Installation**: Installs `cuda-command-line-tools`, `cuda-minimal-build`, and various `dev` libraries (e.g., `libcusparse-dev`, `libcublas-dev`) if `install_devel` is set to 'y' [ansible/roles/cuda/tasks/main.yaml:29-43]().
- **Environment Setup**: Appends `/usr/local/cuda/bin` to `PATH` and `/usr/local/cuda/lib64` to `LD_LIBRARY_PATH` in both the current user's `.bashrc` and `/etc/skel/.bashrc` [ansible/roles/cuda/tasks/main.yaml:74-96]().
- **GPU Vendor Registration**: Configures JSON files for Vulkan and OpenGL to ensure the NVIDIA ICD (Installable Client Driver) is recognized by the system [ansible/roles/cuda/tasks/main.yaml:119-143]().

### 2. TensorRT Role
The `tensorrt` role ensures that high-performance inference libraries are pinned to specific versions to prevent breaking changes during system updates.

- **Package Management**: Installs `libnvinfer10`, `libnvinfer-plugin10`, and `libnvonnxparsers10` [ansible/roles/tensorrt/tasks/main.yaml:1-10]().
- **Version Pinning**: Uses `ansible.builtin.dpkg_selections` to set the package state to `hold`, preventing `apt upgrade` from moving these packages forward [ansible/roles/tensorrt/tasks/main.yaml:27-48]().

### 3. Sparse Convolution (spconv) Role
For point cloud processing, Autoware uses `spconv` and its dependency `cumm`.
- **Platform Variants**: The role detects if the target is a standard server (`-sbsa` for ARM) or an NVIDIA Jetson (`-jetson`) and downloads the corresponding `.deb` from the `autowarefoundation/spconv_cpp` repository [ansible/roles/spconv/tasks/main.yaml:3-13]().

Sources: [ansible/roles/cuda/tasks/main.yaml:1-159](), [ansible/roles/tensorrt/tasks/main.yaml:1-49](), [ansible/roles/spconv/tasks/main.yaml:1-33]()

## Code Entity Mapping

The following diagram bridges the Ansible variables and roles to the specific system packages they manage.

```mermaid
classDiagram
    class "ansible_role_cuda" {
        +cuda_version: "12.8"
        +cuda_install_drivers: bool
        +install_devel: 'y'|'N'
        +register_vulkan()
    }
    class "ansible_role_tensorrt" {
        +tensorrt_version: string
        +hold_packages()
    }
    class "System_Packages" {
        +cuda-minimal-build-12-8
        +libnvinfer10
        +libnvinfer-dev
        +nvidia-open
        +cumm_0.5.3_amd64.deb
    }

    ansible_role_cuda ..> System_Packages : manages
    ansible_role_tensorrt ..> System_Packages : manages
    ansible_role_cuda : tasks/main.yaml
    ansible_role_tensorrt : tasks/main.yaml
```

Sources: [ansible/roles/cuda/defaults/main.yaml:1-2](), [ansible/roles/tensorrt/defaults/main.yaml:1-1](), [ansible/roles/cuda/tasks/main.yaml:29-56](), [ansible/roles/tensorrt/tasks/main.yaml:5-20]()

## Manual Installation Reference

While the Ansible-based setup is recommended, manual installation can be performed by extracting versions from the role defaults.

### CUDA Manual Steps
```bash
# Extract version from defaults
cuda_version=$(sed -n 's/^cuda_version: *"\(.*\)"/\1/p' ansible/roles/cuda/defaults/main.yaml)
cuda_version_dashed=$(eval sed -e "s/[.]/-/g" <<< "${cuda_version}")

# Install Toolkit
sudo apt-get -y install cuda-toolkit-${cuda_version_dashed}
# Install Minimum Driver
sudo apt-get install -y cuda-drivers-570
```
Sources: [ansible/roles/cuda/README.md:38-64]()

### TensorRT Manual Steps
```bash
# Install core and dev libraries
sudo apt-get install -y \
  libnvinfer10=${tensorrt_version} \
  libnvinfer-dev=${tensorrt_version}
# Prevent upgrades
sudo apt-mark hold libnvinfer10 libnvinfer-dev
```
Sources: [ansible/roles/tensorrt/README.md:28-48]()

## Troubleshooting and Verification

### 1. Driver and CUDA Check
Verify the kernel driver and compiler version:
```bash
nvidia-smi
nvcc --version
```
Sources: [ansible/roles/nvidia_container_toolkit/README.md:42-60]()

### 2. GPU Vendor Configuration
Check if the NVIDIA ICD is correctly registered for Vulkan:
```bash
cat /etc/vulkan/icd.d/nvidia_icd.json
```
Sources: [ansible/roles/cuda/tasks/main.yaml:123-124]()

### 3. Package Hold Status
Ensure TensorRT packages are indeed held:
```bash
apt-mark showhold | grep nvinfer
```
Sources: [ansible/roles/tensorrt/tasks/main.yaml:27-48]()

---

# Page: ML Model Artifacts

# ML Model Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ansible/playbooks/install_dev_env.yaml](ansible/playbooks/install_dev_env.yaml)
- [ansible/roles/artifacts/README.md](ansible/roles/artifacts/README.md)
- [ansible/roles/artifacts/defaults/main.yaml](ansible/roles/artifacts/defaults/main.yaml)
- [ansible/roles/artifacts/meta/main.yaml](ansible/roles/artifacts/meta/main.yaml)
- [ansible/roles/artifacts/tasks/main.yaml](ansible/roles/artifacts/tasks/main.yaml)
- [ansible/scripts/install-ansible.sh](ansible/scripts/install-ansible.sh)

</details>



## Purpose and Scope

This document explains the machine learning (ML) model artifact download system used in Autoware. The system manages over 18 artifact categories for perception, planning, sensing, and localization models. These artifacts are distributed across three storage backends (Web.Auto, AWS S3, and Wasabi S3) and are orchestrated via the Ansible `artifacts` role.

For information about setting up the underlying GPU acceleration libraries, see [Section 2.3: CUDA and TensorRT Installation]().

## Overview of Artifact Management System

The artifact system ensures that the necessary neural network weights (ONNX), configuration parameters (YAML/JSON), and calibration tables are present in the local environment. The system is primarily managed by the `autoware.dev_env.artifacts` Ansible role, which handles directory creation, downloading, checksum verification, and extraction.

### Artifact Download Architecture

The following diagram bridges the high-level download request to the specific Ansible tasks and storage backends.

```mermaid
graph TD
    subgraph "Trigger Space"
        A["setup-dev-env.sh --download-artifacts"] --> B["ansible-playbook install_dev_env.yaml --tags artifacts"]
    end

    subgraph "Code Entity Space (Ansible)"
        B --> C["role: autoware.dev_env.artifacts"]
        C --> D["ansible/roles/artifacts/tasks/main.yaml"]
        
        D --> E["ansible.builtin.get_url"]
        D --> F["ansible.builtin.unarchive"]
    end

    subgraph "Backend Space (Storage)"
        E --> G["awf.ml.dev.web.auto (Primary)"]
        E --> H["autoware-files.s3.us-west-2.amazonaws.com"]
        E --> I["s3.ap-northeast-2.wasabisys.com"]
    end

    subgraph "FileSystem Space"
        F --> J["data_dir (default: ~/autoware_data)"]
        J --> K["/bevfusion"]
        J --> L["/lidar_centerpoint"]
        J --> M["/tensorrt_yolox"]
    end

    style C stroke-width:2px
    style D stroke-width:2px
```

Sources: [ansible/roles/artifacts/tasks/main.yaml:1-708](), [ansible/playbooks/install_dev_env.yaml:69-70](), [ansible/roles/artifacts/README.md:1-8]()

## Storage Backends and Data Flow

Artifacts are hosted across different providers based on size and regional requirements. The Ansible role `autoware.dev_env.artifacts` uses `ansible.builtin.get_url` with mandatory `checksum` parameters to ensure data integrity [ansible/roles/artifacts/tasks/main.yaml:10-14]().

| Backend | Provider | Primary Use Case |
| :--- | :--- | :--- |
| **Web.Auto** | Tier IV | Primary repository for most perception and planning models (e.g., CenterPoint, YOLOX, Diffusion Planner) |
| **AWS S3** | Amazon | Hosting large archives and specific model variants (e.g., BEVDet, RTMDet) |
| **Wasabi** | Wasabi | Regional storage for localization-related resources (e.g., YabLoc) |

Sources: [ansible/roles/artifacts/tasks/main.yaml:11,31,125]()

## Artifact Categories by Domain

The system manages 18+ categories. The `data_dir` variable (defaulting to `~/autoware_data`) defines the root of the artifact tree [ansible/roles/artifacts/defaults/main.yaml:1]().

### 1. Perception Models
Perception is the largest consumer of artifacts, utilizing ONNX models for object detection and segmentation.

*   **LiDAR-based**: 
    *   `lidar_centerpoint`: Standard and tiny variants [ansible/roles/artifacts/tasks/main.yaml:132-236]().
    *   `lidar_apollo_instance_segmentation`: Models for VLP-16, HDL-64, and VLS-128 [ansible/roles/artifacts/tasks/main.yaml:237-267]().
    *   `lidar_transfusion`: Multi-modal 3D detection [ansible/roles/artifacts/tasks/main.yaml:640-662]().
*   **Camera-based**:
    *   `tensorrt_yolox`: 2D detection + traffic light detection [ansible/roles/artifacts/tasks/main.yaml:268-394]().
    *   `traffic_light_classifier`: State classification (MobileNetV2, EfficientNet) [ansible/roles/artifacts/tasks/main.yaml:395-489]().
    *   `camera_streampetr`: StreamPETR camera-based 3D detection [ansible/roles/artifacts/tasks/main.yaml:76-114]().
*   **Fusion-based**:
    *   `bevfusion`: LiDAR-Camera fusion [ansible/roles/artifacts/tasks/main.yaml:21-75]().
    *   `image_projection_based_fusion`: PointPainting artifacts [ansible/roles/artifacts/tasks/main.yaml:135-165]().

### 2. Planning Models
*   **Diffusion Planner**: Versions 2.0 and 3.0 of the diffusion-based planning models [ansible/roles/artifacts/tasks/main.yaml:490-545]().
*   **VAD (Vectorized AD)**: End-to-end vectorized planning models [ansible/roles/artifacts/tasks/main.yaml:546-585]().

### 3. Sensing and Localization
*   **Sensing**: `calibration_status_classifier` for sensor health monitoring [ansible/roles/artifacts/tasks/main.yaml:686-708]().
*   **Localization**: `yabloc_pose_initializer` resources for initial pose estimation [ansible/roles/artifacts/tasks/main.yaml:1-20]().

## Implementation Details: Ansible Role

The `artifacts` role is structured to be idempotent. It checks for the existence of directories and files, downloading only if the checksum fails or the file is missing.

### Key Tasks in `ansible/roles/artifacts/tasks/main.yaml`

The role follows a repeating pattern of `file` (directory creation), `get_url` (download), and `unarchive` (if the artifact is a compressed bundle).

```mermaid
flowchart LR
    subgraph "Artifact Processing Pattern"
        Dir["ansible.builtin.file (directory)"] --> DL["ansible.builtin.get_url (with sha256)"]
        DL --> Check{Is .tar.gz?}
        Check -- Yes --> Ext["ansible.builtin.unarchive"]
        Check -- No --> End[Ready]
    end
```

Example implementation for `bevfusion`:
1.  **Directory**: Creates `{{ data_dir }}/bevfusion` [ansible/roles/artifacts/tasks/main.yaml:22-26]().
2.  **Download**: Fetches `bevfusion_lidar.onnx` from Web.Auto [ansible/roles/artifacts/tasks/main.yaml:28-34]().
3.  **Parameters**: Fetches `ml_package_bevfusion_lidar.param.yaml` [ansible/roles/artifacts/tasks/main.yaml:52-58]().

Sources: [ansible/roles/artifacts/tasks/main.yaml:21-75]()

## Manual Execution and Troubleshooting

Users can trigger the artifact download independently of the full environment setup.

### Commands

To install the necessary Ansible collections and run the artifact download:
```bash
# Install collections
ansible-galaxy collection install -f -r "ansible-galaxy-requirements.yaml"

# Run only the artifacts role
ansible-playbook autoware.dev_env.install_dev_env --tags artifacts -e "data_dir=$HOME/autoware_data" --ask-become-pass
```

Sources: [ansible/roles/artifacts/README.md:58-69](), [ansible/scripts/install-ansible.sh:7-8]()

### Checksum Validation
The system uses SHA256 checksums defined in the tasks. If a download fails with a checksum mismatch, it usually indicates a corrupted download or an update to the model on the server that hasn't been reflected in the Ansible role yet [ansible/roles/artifacts/tasks/main.yaml:34,42,50]().

### Commit Hash Consistency
Because models are tied to specific code versions in `autoware_universe`, the `README.md` provides a decision tree for ensuring the user is on a compatible tag or branch before downloading artifacts [ansible/roles/artifacts/README.md:15-39]().

---

# Page: Docker Containerization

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

# Page: Base Images

# Base Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [docker/base-cuda.Dockerfile](docker/base-cuda.Dockerfile)
- [docker/base.Dockerfile](docker/base.Dockerfile)
- [docker/core.Dockerfile](docker/core.Dockerfile)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [docker/files/cyclonedds.xml](docker/files/cyclonedds.xml)
- [docker/universe-cuda.Dockerfile](docker/universe-cuda.Dockerfile)
- [docker/universe.Dockerfile](docker/universe.Dockerfile)

</details>



## Purpose and Scope

This document explains the construction of Autoware's foundational Docker images: `base` and `base-cuda`. These images serve as the bottom layer of the entire Docker image hierarchy, providing ROS 2 runtime, development tools, and optional CUDA runtime support. All higher-level images (core, universe, and component-specific images) are built on top of these base images.

The primary implementation for these images is found in `docker/base.Dockerfile` and `docker/base-cuda.Dockerfile`.

## Image Variants

The base image system produces two primary variants:

| Image Name | Description | CUDA Support | Primary Use Case |
|------------|-------------|--------------|------------------|
| `base` | Minimal ROS 2 environment with development tools | No | CPU-only development and runtime |
| `base-cuda` | Extends `base` with CUDA runtime libraries | Yes | GPU-accelerated perception and planning |

The `base-cuda` variant further splits into `base-cuda-runtime` and `base-cuda-devel` stages to support both deployment and compilation environments.

**Sources:** [docker/base.Dockerfile:4](), [docker/base-cuda.Dockerfile:4](), [docker/base-cuda.Dockerfile:31]()

## Build Architecture

The build process follows a modular pattern where specialized images inherit from more general ones. The `base-cuda` images use the `base` image as their starting point.

```mermaid
graph TB
    subgraph "Base Layer Construction"
        ROS_OFFICIAL["ros:${ROS_DISTRO}-ros-base"]
        DOCKERFILE_BASE["docker/base.Dockerfile"]
        DOCKERFILE_CUDA["docker/base-cuda.Dockerfile"]
    end
    
    subgraph "Base Image Stages"
        STAGE_BASE["base<br/>(User: aw)"]
        STAGE_CUDA_RT["base-cuda-runtime<br/>(CUDA + cuDNN)"]
        STAGE_CUDA_DEV["base-cuda-devel<br/>(CUDA Devel + TensorRT)"]
    end
    
    subgraph "Configuration Entities"
        ANSIBLE_RMW["ansible/playbooks/install_rmw.yaml"]
        ANSIBLE_NV["ansible/playbooks/install_nvidia.yaml"]
        CYCLONE_XML["docker/files/cyclonedds.xml"]
        ENTRYPOINT["docker/docker-entrypoint.sh"]
    end
    
    ROS_OFFICIAL --> DOCKERFILE_BASE
    DOCKERFILE_BASE --> STAGE_BASE
    
    STAGE_BASE --> DOCKERFILE_CUDA
    DOCKERFILE_CUDA --> STAGE_CUDA_RT
    STAGE_CUDA_RT --> STAGE_CUDA_DEV
    
    ANSIBLE_RMW -.-> STAGE_BASE
    CYCLONE_XML -.-> STAGE_BASE
    ENTRYPOINT -.-> STAGE_BASE
    
    ANSIBLE_NV -.-> STAGE_CUDA_RT
    ANSIBLE_NV -.-> STAGE_CUDA_DEV
```

**Diagram: Base Image Build Flow**

**Sources:** [docker/base.Dockerfile:4-75](), [docker/base-cuda.Dockerfile:4-53]()

## Base Image Construction (`base`)

The `base` image (defined in `docker/base.Dockerfile`) creates the fundamental ROS 2 development environment.

### APT Configuration and Mirroring
To optimize build speed and reliability, the Dockerfile configures APT mirrors and persistent caching:
- It sets up Ubuntu mirrors using `azure.archive.ubuntu.com` and `archive.ubuntu.com` [docker/base.Dockerfile:17-22]().
- It disables recommended/suggested packages to minimize image size [docker/base.Dockerfile:12-13]().
- It utilizes BuildKit cache mounts for `/var/cache/apt` and `/var/lib/apt/lists` [docker/base.Dockerfile:24-25]().

### User Management
The image creates a default user `aw` (UID 1000) with sudo privileges [docker/base.Dockerfile:35-38](). This is critical for security and for mapping host permissions during local development.

### RMW Implementation
The base image defaults to `rmw_cyclonedds_cpp`. It uses Ansible to install the middleware and copies a custom configuration file:
- **Playbook:** `autoware.dev_env.install_rmw` [docker/base.Dockerfile:60]().
- **Config:** `docker/files/cyclonedds.xml` is copied to `/home/aw/cyclonedds.xml` [docker/base.Dockerfile:64]().
- **Environment:** `RMW_IMPLEMENTATION` is set to `rmw_cyclonedds_cpp` [docker/base.Dockerfile:66]().

**Sources:** [docker/base.Dockerfile:41-67]()

## CUDA Image Construction (`base-cuda`)

The `base-cuda` images (defined in `docker/base-cuda.Dockerfile`) extend the `base` image with NVIDIA-specific libraries.

### Stage: `base-cuda-runtime`
This stage installs the necessary libraries for running CUDA-accelerated applications:
- It uses the `autoware.dev_env.install_nvidia` Ansible playbook [docker/base-cuda.Dockerfile:22]().
- It sets `install_devel=N` and `cuda_install_drivers=false` to keep the image focused on runtime libraries [docker/base-cuda.Dockerfile:23-24]().
- It configures `PATH` and `LD_LIBRARY_PATH` for `/usr/local/cuda` [docker/base-cuda.Dockerfile:28-29]().

### Stage: `base-cuda-devel`
This stage extends the runtime image to include headers and development tools:
- It re-runs the `install_nvidia` playbook with `install_devel=y` [docker/base-cuda.Dockerfile:48-49]().
- This includes development files for CUDA, cuDNN, and TensorRT, which are required for building packages like `tensorrt_yolox` or `lidar_centerpoint`.

**Sources:** [docker/base-cuda.Dockerfile:4-53]()

## Entrypoint and Network Tuning

The `docker/docker-entrypoint.sh` script is the first process run when a container starts. It performs critical system-level configurations:

### User Remapping
To avoid permission issues when mounting host source code, the entrypoint can remap the `aw` user's UID and GID to match the host via `HOST_UID` and `HOST_GID` environment variables [docker/docker-entrypoint.sh:5-8]().

### DDS Network Tuning
DDS (Data Distribution Service) requires specific network settings for high-throughput autonomous driving data:
- Enables multicast on the loopback interface (`lo`) [docker/docker-entrypoint.sh:16]().
- Increases `net.core.rmem_max` to `2147483647` to prevent UDP packet loss [docker/docker-entrypoint.sh:20]().
- Adjusts IP fragmentation settings (`ipfrag_time`, `ipfrag_high_thresh`) [docker/docker-entrypoint.sh:21-22]().

```mermaid
graph LR
    subgraph "docker-entrypoint.sh Logic"
        UID_MAP["Remap UID/GID<br/>(usermod/groupmod)"]
        NET_TUNE["Network Tuning<br/>(sysctl/ip link)"]
        SOURCE_ROS["Source ROS<br/>/opt/ros/setup.bash"]
        SOURCE_AW["Source Autoware<br/>/opt/autoware/setup.bash"]
        EXEC_GOSU["exec gosu aw"]
    end
    
    UID_MAP --> NET_TUNE
    NET_TUNE --> SOURCE_ROS
    SOURCE_ROS --> SOURCE_AW
    SOURCE_AW --> EXEC_GOSU
```

**Diagram: Entrypoint Execution Flow**

**Sources:** [docker/docker-entrypoint.sh:1-33]()

## Optimization Techniques

### BuildKit Cache Mounts
The Dockerfiles extensively use `--mount=type=cache` to speed up subsequent builds:
- **APT:** `apt-cache-${ROS_DISTRO}` [docker/base.Dockerfile:24]().
- **Pipx:** `pipx-cache` [docker/base.Dockerfile:56]().
- **CCache:** `ccache-${ROS_DISTRO}` (used in higher layers like `core.Dockerfile`) [docker/core.Dockerfile:48]().

### Ansible Ephemeral Installation
To keep the final image clean, Ansible is installed via `pipx`, used to run playbooks, and then immediately uninstalled within the same `RUN` layer:
```dockerfile
pipx install --include-deps "ansible==10.*" && \
ansible-playbook ... && \
pipx uninstall ansible
```
**Sources:** [docker/base.Dockerfile:57-62](), [docker/base-cuda.Dockerfile:19-25]()

## Environment Variables

Key environment variables defined in the base images:

| Variable | Value / Purpose |
|----------|-----------------|
| `ROS_DISTRO` | Set via build argument (e.g., `humble`, `jazzy`) [docker/base.Dockerfile:72]() |
| `USERNAME` | Defaulting to `aw` [docker/base.Dockerfile:73]() |
| `RMW_IMPLEMENTATION` | `rmw_cyclonedds_cpp` [docker/base.Dockerfile:66]() |
| `CYCLONEDDS_URI` | `file:///home/aw/cyclonedds.xml` [docker/base.Dockerfile:65]() |
| `PATH` | Includes `~/.local/bin` and `/usr/local/cuda/bin` [docker/base.Dockerfile:45](), [docker/base-cuda.Dockerfile:28]() |

**Sources:** [docker/base.Dockerfile:45-73](), [docker/base-cuda.Dockerfile:28-29]()

---

# Page: Multi-Stage Dockerfile Architecture

# Multi-Stage Dockerfile Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.hadolint.yaml](.hadolint.yaml)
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



This document describes the technical architecture of the multi-stage Docker build process in Autoware. The system is designed to provide optimized development and runtime environments by leveraging Docker's multi-stage capabilities, hierarchical inheritance, and Ansible-based provisioning.

## Purpose and Scope

The Autoware Docker infrastructure provides a consistent environment for development, Continuous Integration (CI), and deployment. By using a multi-stage approach, the codebase is transformed from raw source into functional images while minimizing layer duplication and separating build-time tools from runtime binaries. The architecture supports both standard CPU-based execution and NVIDIA GPU acceleration via CUDA.

Sources: [docker/README.md:1-6](), [docker/docker-bake.hcl:22-27]()

## Build Hierarchy and Stage Inheritance

The build process is structured as a directed acyclic graph (DAG) where images inherit from foundational layers. This hierarchy is defined across several specialized Dockerfiles and orchestrated by `docker-bake.hcl`.

### Core Image Graph
The following diagram illustrates the relationship between the primary stages, from the foundational `base` image to the final `universe-cuda` runtime.

```mermaid
graph TB
    base["base"] --> core-dependencies["core-dependencies"]
    base --> core["core"]
    base --> base-cuda-runtime["base-cuda-runtime"]
    
    core-dependencies --> core-devel["core-devel"]
    core-devel --> universe-dependencies["universe-dependencies"]
    universe-dependencies --> universe-devel["universe-devel"]
    
    base-cuda-runtime --> base-cuda-devel["base-cuda-devel"]
    base-cuda-runtime --> universe-cuda["universe-cuda"]
    
    core-devel -- "COPY /opt/autoware" --> core
    core --> universe["universe"]
    
    universe-devel -- "COPY /opt/autoware" --> universe
    
    base-cuda-devel --> universe-dependencies-cuda["universe-dependencies-cuda"]
    core-devel -- "COPY /opt/autoware" --> universe-dependencies-cuda
    universe-dependencies-cuda --> universe-devel-cuda["universe-devel-cuda"]
    universe-devel-cuda -- "COPY /opt/autoware" --> universe-cuda
```

Sources: [docker/README.md:5-27](), [docker/docker-bake.hcl:49-55]()

## 1. Base Foundation (`base.Dockerfile`)

The `base` stage is the root of the entire hierarchy. It is based on the official `ros:${ROS_DISTRO}-ros-base` image and performs system-level configuration.

- **User Management**: It removes the default `ubuntu` user (UID 1000 on 24.04+) and creates the `aw` user to ensure consistent permissions across host and container [docker/base.Dockerfile:34-41]().
- **Network Tuning**: The entrypoint script `docker-entrypoint.sh` configures system-wide network settings for DDS performance, including `net.core.rmem_max` and multicast on loopback [docker/docker-entrypoint.sh:15-22]().
- **RMW Configuration**: It uses an Ansible playbook (`autoware.dev_env.install_rmw`) to install and configure the default ROS Middleware, `rmw_cyclonedds_cpp` [docker/base.Dockerfile:50-66]().

Sources: [docker/base.Dockerfile:4-76](), [docker/docker-entrypoint.sh:1-33]()

## 2. Core Build Pipeline (`core.Dockerfile`)

The Core pipeline handles the compilation of foundational Autoware packages (typically from the `autoware_core` repository).

### Stage: `core-dependencies`
This stage installs build-time dependencies using `rosdep`. It uses a "selective copy" strategy to keep the image clean:
1. It copies only `package.xml` files to `/tmp/autoware/` [docker/core.Dockerfile:31]().
2. It runs `rosdep install` against these files to fetch only what is needed for building [docker/core.Dockerfile:34-45]().
3. It compiles foundational core packages into `/opt/autoware` [docker/core.Dockerfile:52-55]().

### Stage: `core-devel`
Building upon `core-dependencies`, this stage adds the primary `autoware_core` and `autoware_rviz_plugins` source code. It performs a full `colcon build` to populate the `/opt/autoware` installation directory [docker/core.Dockerfile:85-90]().

### Stage: `core` (Runtime)
This is a lightweight runtime image. It inherits from `base` (not `core-devel`) and copies only the compiled binaries from the `core-devel` stage using `COPY --from=core-devel /opt/autoware /opt/autoware` [docker/core.Dockerfile:114](). It then installs only execution-type dependencies (`--dependency-types=exec`) to minimize image size [docker/core.Dockerfile:124-127]().

Sources: [docker/core.Dockerfile:5-129]()

## 3. CUDA and GPU Support (`base-cuda.Dockerfile`)

For hardware acceleration, Autoware provides a parallel hierarchy that incorporates NVIDIA drivers and libraries.

- **`base-cuda-runtime`**: Inherits from `base` and runs the `install_nvidia` Ansible playbook with `install_devel=N`. This provides the shared libraries (`.so`) required for execution [docker/base-cuda.Dockerfile:4-25]().
- **`base-cuda-devel`**: Inherits from `base-cuda-runtime` and runs the same playbook with `install_devel=y`, adding headers and static libraries required for compilation [docker/base-cuda.Dockerfile:31-51]().

Sources: [docker/base-cuda.Dockerfile:1-53]()

## 4. Universe Build Pipeline (`universe.Dockerfile` & `universe-cuda.Dockerfile`)

The Universe pipeline integrates the vast majority of Autoware packages, including sensing, perception, and planning.

### Optimization via `rosdep` and `ccache`
To handle the scale of `autoware_universe`, the Dockerfiles utilize advanced optimization techniques:
- **Dependency Isolation**: Like the Core pipeline, `universe-dependencies` copies all `package.xml` files first to trigger `rosdep` before copying source code, ensuring that dependency changes don't invalidate the expensive build layers [docker/universe.Dockerfile:27-42]().
- **Build Caching**: The build stages use Docker BuildKit mounts for `ccache`. This allows the C++ compiler to reuse object files across different build runs, significantly reducing CI times [docker/universe.Dockerfile:48](), [docker/universe-cuda.Dockerfile:60]().

### Component Integration
The Universe stages integrate specific external dependencies such as `acados` for MPC-based planning. These are installed via Ansible playbooks during the dependency stages [docker/universe.Dockerfile:15-20]().

| Stage | Parent | Purpose |
| :--- | :--- | :--- |
| `universe-devel` | `universe-dependencies` | Full compilation of all universe source code [docker/universe.Dockerfile:44-56]() |
| `universe` | `core` | Production runtime image without GPU support [docker/universe.Dockerfile:58-82]() |
| `universe-devel-cuda` | `universe-dependencies-cuda` | Full compilation with CUDA/TensorRT enabled [docker/universe-cuda.Dockerfile:56-67]() |
| `universe-cuda` | `base-cuda-runtime` | Production runtime image with GPU acceleration [docker/universe-cuda.Dockerfile:69-111]() |

Sources: [docker/universe.Dockerfile:1-82](), [docker/universe-cuda.Dockerfile:1-111]()

## Build Orchestration with Docker Bake

The entire multi-stage process is managed by `docker/docker-bake.hcl`. This file defines variables for the ROS distribution, registry targets, and platform architectures (amd64/arm64).

### Key Bake Functions
- **`tags(name)`**: Dynamically generates image tags based on the registry, ROS distribution, and optional date/version strings [docker/docker-bake.hcl:31-40]().
- **`ctx(name)`**: A conditional context resolver. In local builds, it refers to other targets within the same bake file (`target:name`). In CI, it can be configured to pull pre-built upstream images from a registry (`docker-image://...`) to enable parallel job execution [docker/docker-bake.hcl:44-47]().

Sources: [docker/docker-bake.hcl:1-213]()

## Summary of Data Flow

The following diagram maps the flow of source code and binaries through the Docker stages.

```mermaid
flowchart LR
    subgraph "Source Space"
        core_src["src/core"]
        univ_src["src/universe"]
    end

    subgraph "Build Space (Devel Images)"
        core_devel["core-devel\n(colcon build)"]
        univ_devel["universe-devel\n(colcon build)"]
    end

    subgraph "Installation Space"
        opt_aw["/opt/autoware\n(Compiled Binaries)"]
    end

    subgraph "Runtime Space (Runtime Images)"
        core_run["core\n(rosdep exec)"]
        univ_run["universe\n(rosdep exec)"]
    end

    core_src --> core_devel
    univ_src --> univ_devel
    core_devel -- "Install to" --> opt_aw
    univ_devel -- "Install to" --> opt_aw
    opt_aw -- "COPY --from" --> core_run
    opt_aw -- "COPY --from" --> univ_run
```

Sources: [docker/core.Dockerfile:114](), [docker/universe.Dockerfile:76](), [docker/README.md:12-15]()

---

# Page: Building Images Locally

# Building Images Locally

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cleanup-autoware-buildcache.yaml](.github/workflows/cleanup-autoware-buildcache.yaml)
- [.github/workflows/docker-build-pipeline.yaml](.github/workflows/docker-build-pipeline.yaml)
- [.github/workflows/docker-build.yaml](.github/workflows/docker-build.yaml)
- [docker/README.md](docker/README.md)
- [docker/docker-bake.hcl](docker/docker-bake.hcl)
- [src/README.md](src/README.md)

</details>



This page describes how to build Autoware Docker images locally. While the legacy `docker/build.sh` script is available, the modern workflow utilizes **Docker Buildx Bake** for orchestrating multi-stage builds. Local builds are essential for testing changes to the Docker configuration, building custom images with specific component selections, or creating images for architectures not readily available in the container registry.

## Overview

The Autoware build system uses a multi-stage Docker architecture to separate build-time dependencies from runtime artifacts. The process is orchestrated by `docker-bake.hcl`, which defines the relationships between different image stages (base, core, universe) and handles both standard and CUDA-enabled variants.

Sources: [docker/README.md:1-27](), [docker/docker-bake.hcl:1-55]()

## Prerequisites

Before building images locally, ensure the following are available:

- **Docker Engine** with BuildKit support (version 20.10 or later)
- **Docker Buildx** plugin installed
- **Git** and **vcstool** for repository management
- **Disk Space**: At least 50GB free for build cache and intermediate layers
- **Memory**: Minimum 8GB RAM, 16GB recommended for parallel builds

Sources: [docker/README.md:81-100]()

## Image Hierarchy and Targets

The build process follows a strict dependency graph. Targets beyond `base` require source repositories to be present under the `src/` directory.

### Image Dependency Graph

```mermaid
graph TB
    base(["base"]) --> core-dependencies(["core-dependencies"])
    base --> core(["core"])
    base --> base-cuda-runtime(["base-cuda-runtime"])
    
    core-dependencies --> core-devel(["core-devel"])
    core-devel --> universe-dependencies(["universe-dependencies"])
    universe-dependencies --> universe-devel(["universe-devel"])
    
    base-cuda-runtime --> base-cuda-devel(["base-cuda-devel"])
    base-cuda-runtime --> universe-cuda(["universe-cuda"])
    
    base-cuda-devel --> universe-dependencies-cuda(["universe-dependencies-cuda"])
    universe-dependencies-cuda --> universe-devel-cuda(["universe-devel-cuda"])
    
    core-devel -- "COPY /opt/autoware" --> core
    core --> universe(["universe"])
    universe-devel -- "COPY /opt/autoware" --> universe
    universe-devel-cuda -- "COPY /opt/autoware" --> universe-cuda

    subgraph "Code Entities"
        base
        core-devel
        universe-devel
        universe-cuda
    end
```

Sources: [docker/README.md:3-27](), [docker/docker-bake.hcl:49-55]()

### Target Descriptions

| Target | Description | File Reference |
| :--- | :--- | :--- |
| `base` | Foundation with ROS base, ansible, and user `aw` | [docker/docker-bake.hcl:77-84]() |
| `core-devel` | Full development image for `autoware_core` | [docker/docker-bake.hcl:99-110]() |
| `universe-devel` | Full universe development (non-CUDA) | [docker/docker-bake.hcl:170-174]() |
| `universe-devel-cuda` | Full universe development with CUDA | [docker/docker-bake.hcl:202-206]() |
| `universe-cuda` | Runtime image with compiled Autoware + GPU support | [docker/docker-bake.hcl:208-212]() |

## Local Build Workflow

### 1. Source Synchronization
Before building `core` or `universe` targets, the meta-repository must be populated with source code using `vcstool`.

```bash
# Navigate to repository root
cd autoware

# Import source repositories into src/
vcs import src < repositories/autoware.repos
```

Sources: [src/README.md:21-27](), [docker/README.md:86-87]()

### 2. Execution via Docker Bake
The build is executed using `docker buildx bake`. The system supports environment variables to toggle the ROS distribution and registry settings.

```mermaid
sequenceDiagram
    participant User
    participant Bake as Docker Buildx Bake
    participant HCL as docker-bake.hcl
    participant Docker as Docker Engine

    User->>Bake: docker buildx bake -f docker/docker-bake.hcl [target]
    Bake->>HCL: Read variables (ROS_DISTRO, REGISTRY)
    HCL->>Bake: Return Target Contexts & Args
    Bake->>Docker: Build Stages (Parallel where possible)
    Docker-->>User: Tagged Local Image (autoware:[target]-[distro])
```

**Common Build Commands:**

```bash
# Build all default targets (universe + universe-cuda)
docker buildx bake -f docker/docker-bake.hcl

# Build a specific target (e.g., core-devel)
docker buildx bake -f docker/docker-bake.hcl core-devel

# Build for a specific ROS distribution (e.g., humble)
ROS_DISTRO=humble docker buildx bake -f docker/docker-bake.hcl base
```

Sources: [docker/README.md:89-99](), [docker/docker-bake.hcl:1-3]()

## Build Configuration Logic

### HCL Functions and Contexts
The `docker-bake.hcl` file uses internal functions to determine whether to build images from scratch or pull pre-built layers from a registry (primarily used in CI).

*   **`tags(name)`**: Generates image tags based on the `REGISTRY`, `ROS_DISTRO`, and `PLATFORM` variables. For local builds, it defaults to `autoware:${name}-${ROS_DISTRO}`. [docker/docker-bake.hcl:31-40]()
*   **`ctx(name)`**: Determines the build context. In local builds (`USE_REGISTRY_CONTEXTS = false`), it points to `target:name`, forcing a local rebuild of dependencies. [docker/docker-bake.hcl:44-47]()

### Multi-Platform Support
While local builds typically target the host architecture, the bake file is designed to support `amd64` and `arm64`. In CI, these are passed via the `PLATFORM` variable.

Sources: [docker/docker-bake.hcl:9-11](), [.github/workflows/docker-build.yaml:32-35]()

## Build Optimization and Caching

The build system utilizes several caching mechanisms to reduce build times:

1.  **BuildKit Mounts**: The Dockerfiles utilize cache mounts for `apt`, `ccache`, `pip`, and `pipx`. These are persisted locally in the Docker builder. [ .github/workflows/docker-build.yaml:149-185]()
2.  **Layer Caching**: By using `target` inheritance (e.g., `universe-devel` inherits from `_universe-base`), common layers like dependency installation are shared across multiple final targets. [docker/docker-bake.hcl:164-180]()
3.  **Registry Caching (CI)**: In GitHub Actions, `cache-to=type=registry` is used to push layers to GHCR, allowing subsequent builds to pull existing layers. [.github/workflows/docker-build.yaml:17-21]()

## Troubleshooting

### Cleaning Build Cache
If builds fail due to corrupted layers or disk space issues, you can prune the Buildx cache:

```bash
docker builder prune
```

For CI environments, a specific cleanup workflow exists to remove old package versions from the registry.

Sources: [.github/workflows/cleanup-autoware-buildcache.yaml:7-34]()

### Missing Dependencies
If a build fails with "target not found" errors, ensure that `vcs import` was successful and that the `src/` directory contains the expected packages for the target stage.

Sources: [docker/README.md:83-84]()

---

# Page: Using Docker Containers

# Using Docker Containers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/core-devel/devcontainer.json](.devcontainer/core-devel/devcontainer.json)
- [.devcontainer/universe-devel-cuda/devcontainer.json](.devcontainer/universe-devel-cuda/devcontainer.json)
- [.devcontainer/universe-devel/devcontainer.json](.devcontainer/universe-devel/devcontainer.json)
- [docker/README.md](docker/README.md)
- [docker/docker-bake.hcl](docker/docker-bake.hcl)
- [docker/examples/README.md](docker/examples/README.md)
- [docker/examples/basic/README.md](docker/examples/basic/README.md)
- [docker/examples/basic/dev-cpu.compose.yaml](docker/examples/basic/dev-cpu.compose.yaml)
- [docker/examples/basic/dev-nvidia.compose.yaml](docker/examples/basic/dev-nvidia.compose.yaml)
- [docker/examples/demos/awsim/README.md](docker/examples/demos/awsim/README.md)
- [docker/examples/demos/planning-simulator/README.md](docker/examples/demos/planning-simulator/README.md)
- [src/README.md](src/README.md)

</details>



This page provides practical guidance for running Autoware Docker containers in development and runtime scenarios. It covers container selection, volume mounting for development workflows, launching Autoware nodes, and integration with VS Code Dev Containers.

## Overview of Container Images

Autoware provides a hierarchical set of Docker images optimized for different stages of the development lifecycle. These images are categorized into **base**, **devel** (development), and **runtime** variants, with additional variants for **CUDA** support.

### Image Hierarchy and Relationships

The following diagram illustrates the build dependencies between the primary Autoware images.

**Autoware Image Build Graph**
```mermaid
graph TB
    base["base (Foundation)"] --> core-deps["core-dependencies"]
    base --> core["core (Runtime)"]
    base --> base-cuda-rt["base-cuda-runtime"]
    
    core-deps --> core-devel["core-devel"]
    core-devel --> uni-deps["universe-dependencies"]
    core-devel --> uni-deps-cuda["universe-dependencies-cuda"]
    
    uni-deps --> uni-devel["universe-devel"]
    uni-deps-cuda --> uni-devel-cuda["universe-devel-cuda"]
    
    core-devel -- "COPY /opt/autoware" --> core
    core --> uni-rt["universe (Runtime)"]
    
    uni-devel -- "COPY /opt/autoware" --> uni-rt
    uni-devel-cuda -- "COPY /opt/autoware" --> uni-cuda["universe-cuda (Runtime)"]
    
    base-cuda-rt --> uni-cuda
    base-cuda-rt --> base-cuda-devel["base-cuda-devel"]
    base-cuda-devel --> uni-deps-cuda
    
    classDef base fill:#e8e8e8,stroke:#333,stroke-width:2px;
    classDef devel fill:#bbdefb,stroke:#333,stroke-width:2px;
    classDef runtime fill:#c8e6c9,stroke:#333,stroke-width:2px;
    classDef cuda fill:#e1bee7,stroke:#333,stroke-width:2px;

    class base,base-cuda-rt,base-cuda-devel base
    class core-deps,core-devel,uni-deps,uni-devel devel
    class core,uni-rt runtime
    class uni-deps-cuda,uni-devel-cuda,uni-cuda cuda
```
**Sources:** [docker/README.md:5-27](), [docker/docker-bake.hcl:49-55]()

### Devel vs. Runtime Images

| Image Type | Suffix | Description | Use Case |
| :--- | :--- | :--- | :--- |
| **Development** | `-devel` | Includes build tools (compiler, `colcon`), source headers, and debug symbols. | Compiling code, running tests, and using IDEs. |
| **Runtime** | (None) | Stripped of build tools. Contains only compiled binaries and execution dependencies. | Deployment on vehicles, lightweight simulation. |

**Sources:** [docker/README.md:31-44]()

---

## Running Containers

### Pulling Pre-built Images
Images are hosted on the GitHub Container Registry (GHCR). The tag pattern follows `<stage>-<ros_distro>[-<date>|-<version>]`.

```bash
# Pull the latest Jazzy-based universe development image
docker pull ghcr.io/autowarefoundation/autoware:universe-devel-jazzy
```
**Sources:** [docker/README.md:46-62]()

### Manual Execution with `docker run`
To run Autoware with GUI support (RViz) and GPU acceleration, specific flags are required to share the host's X server and NVIDIA drivers.

```bash
xhost +local:docker

docker run --rm -it \
  --net host \
  --privileged \
  --gpus all \
  -e DISPLAY=$DISPLAY \
  -v /tmp/.X11-unix:/tmp/.X11-unix:rw \
  -v $HOME/autoware_map:/home/aw/autoware_map \
  -v $HOME/autoware_data:/home/aw/autoware_data \
  -v $HOME/autoware:/home/aw/autoware \
  -w /home/aw/autoware \
  --runtime=nvidia \
  ghcr.io/autowarefoundation/autoware:universe-devel-cuda-jazzy \
  bash -c "source /opt/autoware/setup.bash && exec bash"
```
**Sources:** [docker/README.md:104-125]()

### Using Docker Compose Examples
The repository provides pre-configured `docker-compose.yaml` files for common scenarios in `docker/examples/`.

*   **`dev-cpu`**: Software rendering via Mesa `llvmpipe`. [docker/examples/basic/dev-cpu.compose.yaml:1-18]()
*   **`dev-dri`**: Hardware acceleration for Intel/AMD/Nouveau. [docker/examples/basic/README.md:9-9]()
*   **`dev-nvidia`**: Full NVIDIA proprietary driver support. [docker/examples/basic/dev-nvidia.compose.yaml:1-27]()

**Execution Example:**
```bash
HOST_UID=$(id -u) HOST_GID=$(id -g) \
  docker compose -f docker/examples/basic/dev-nvidia.compose.yaml run --rm autoware
```
**Sources:** [docker/examples/basic/README.md:35-37]()

---

## Development Workflow

### Mounting Source Code
To develop Autoware inside a container, you must mount your local `autoware` folder. The `universe-devel` images contain a pre-built workspace in `/opt/autoware`. To use your local modifications:

1.  Clone sources to host: `vcs import src < repositories/autoware.repos` [src/README.md:21-26]()
2.  Mount the root to `/home/aw/autoware` [docker/README.md:120-120]()
3.  Inside the container, build your changes: `colcon build --symlink-install --cmake-args -DCMAKE_BUILD_TYPE=Release`

### VS Code Dev Containers
The repository includes `.devcontainer` configurations for a seamless "IDE-inside-container" experience.

**Available Targets:**
*   **`core-devel`**: Focused on `autoware_core`. [.devcontainer/core-devel/devcontainer.json:2-6]()
*   **`universe-devel`**: Full universe stack (CPU). [.devcontainer/universe-devel/devcontainer.json:2-6]()
*   **`universe-devel-cuda`**: Full universe stack with GPU/CUDA. [.devcontainer/universe-devel-cuda/devcontainer.json:2-10]()

These configurations use a custom `Dockerfile` that sets up a non-root `autoware` user with `sudo` privileges and remapped UIDs to prevent permission issues with host-mounted files. [.devcontainer/Dockerfile:7-16]()

---

## Component-Specific Images

For CI and modular deployments, Autoware supports building images for specific component groups. This reduces image size and build times.

**Component Mapping to Code Entities**
```mermaid
graph LR
    subgraph "Codebase (src/universe/)"
        dir_perc["autoware_universe/perception/"]
        dir_plan["autoware_universe/planning/"]
        dir_loc["autoware_universe/localization/"]
    end

    subgraph "Docker Targets (docker-bake.hcl)"
        target_uni["universe-devel"]
        target_uni_cuda["universe-devel-cuda"]
        target_core["core-devel"]
    end

    dir_perc --> target_uni_cuda
    dir_plan --> target_uni
    dir_loc --> target_uni
    
    target_core --- file_core["docker/core.Dockerfile"]
    target_uni --- file_uni["docker/universe.Dockerfile"]
    target_uni_cuda --- file_uni_cuda["docker/universe-cuda.Dockerfile"]
```
**Sources:** [docker/docker-bake.hcl:86-212](), [docker/README.md:31-44]()

### Demo Scenarios
Pre-configured runtime demos are available to quickly validate the stack:
*   **Planning Simulator**: Launches `planning_simulator.launch.xml`. [docker/examples/demos/planning-simulator/README.md:1-13]()
*   **AWSIM Bridge**: Connects Autoware to the AWSIM Unity simulator. [docker/examples/demos/awsim/README.md:1-31]()

**Sources:** [docker/examples/README.md:9-14]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-build-and-push.yaml](.github/workflows/docker-build-and-push.yaml)
- [.github/workflows/github-release.yaml](.github/workflows/github-release.yaml)
- [.github/workflows/health-check-pr.yaml](.github/workflows/health-check-pr.yaml)
- [.github/workflows/health-check-reusable.yaml](.github/workflows/health-check-reusable.yaml)
- [.github/workflows/health-check.yaml](.github/workflows/health-check.yaml)
- [.github/workflows/keep-build-cache-small.yaml](.github/workflows/keep-build-cache-small.yaml)
- [.markdown-link-check.json](.markdown-link-check.json)
- [.pre-commit-config-optional.yaml](.pre-commit-config-optional.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)

</details>



The Autoware CI/CD pipeline automates the building, testing, and publishing of Docker images to GitHub Container Registry (ghcr.io). The system uses GitHub Actions workflows and reusable composite actions to support multi-architecture builds (amd64, arm64) with optional CUDA acceleration.

## Pipeline Architecture

The CI/CD infrastructure consists of workflows that coordinate automated tasks across the development lifecycle, from code quality checks to complex multi-platform Docker builds.

**Title: CI/CD Workflow Organization**

```mermaid
graph TB
    subgraph "Core Build Workflows"
        dockerBuildPush["docker-build-and-push.yaml<br/>Main image builds"]
        dockerBuildPipeline["docker-build-pipeline.yaml<br/>Architecture-specific logic"]
        dockerManifest["docker-manifest.yaml<br/>Multi-arch manifest creation"]
    end
    
    subgraph "Validation Workflows"
        healthCheck["health-check.yaml<br/>Scheduled validation"]
        healthCheckPR["health-check-pr.yaml<br/>PR validation builds"]
        healthCheckReusable["health-check-reusable.yaml<br/>Reusable build logic"]
    end
    
    subgraph "Quality & Release"
        preCommit["pre-commit.yaml<br/>Code formatting"]
        githubRelease["github-release.yaml<br/>Automated release creation"]
        keepCacheSmall["keep-build-cache-small.yaml<br/>Cache maintenance"]
    end
    
    dockerBuildPush --> dockerBuildPipeline
    dockerBuildPush --> dockerManifest
    
    healthCheck --> healthCheckReusable
    healthCheckPR --> healthCheckReusable
```

Sources: [.github/workflows/docker-build-and-push.yaml:1-10](), [.github/workflows/health-check.yaml:1-15](), [.github/workflows/health-check-pr.yaml:1-15]()

## Trigger Mechanisms

The CI/CD pipeline responds to multiple event types that control when builds and checks execute:

| Event Type | Workflow | Trigger Condition |
|------------|----------|-------------------|
| `push` to `main` | `docker-build-and-push.yaml` | Automatic build on merge |
| Tag push (`*.*.*`) | `docker-build-and-push.yaml` | Release builds |
| `workflow_dispatch` | Multiple workflows | Manual trigger |
| `pull_request` | `health-check-pr.yaml` | PR validation (requires `run:health-check` label) |
| `schedule` (cron) | `health-check.yaml` | Daily validation at 12:00 UTC |

Sources: [.github/workflows/docker-build-and-push.yaml:3-10](), [.github/workflows/health-check.yaml:3-9](), [.github/workflows/health-check-pr.yaml:3-9]()

## Build Pipeline Flow

The primary workflow `docker-build-and-push.yaml` orchestrates a multi-stage build process. It first checks for changed files to determine if a build is necessary, then triggers parallel builds for `amd64` and `arm64` architectures.

**Title: docker-build-and-push.yaml Job Execution Flow**

```mermaid
flowchart TD
    trigger["Workflow Trigger<br/>(push/tag/manual)"]
    
    trigger --> changedFiles["changed-files job<br/>Checks docker/, ansible/, .repos"]
    
    changedFiles -->|should-build| amd64Build["humble-amd64<br/>(docker-build-pipeline)"]
    changedFiles -->|should-build| arm64Build["humble-arm64<br/>(docker-build-pipeline)"]
    
    amd64Build --> manifest["humble-manifest<br/>(docker-manifest)"]
    arm64Build --> manifest
    
    subgraph "Pipeline Logic"
        vcsImport["vcs import<br/>autoware.repos"]
        dockerBake["docker/bake-action<br/>targets: universe-devel"]
    end
```

Sources: [.github/workflows/docker-build-and-push.yaml:16-99](), [.github/workflows/health-check-reusable.yaml:102-107](), [.github/workflows/health-check-reusable.yaml:179-193]()

For details, see [Docker Build Workflows](#4.2).

## Reusable GitHub Actions

To maintain consistency, the pipeline utilizes reusable workflows and actions. The `health-check-reusable.yaml` workflow encapsulates the complex logic for setting up the environment, importing source code via `vcs`, and executing Docker builds using `docker/bake-action`.

Key components include:
- **`vcs import`**: Shallow clones repositories defined in `autoware.repos`.
- **`docker/bake-action`**: Uses `docker/docker-bake.hcl` to build specific targets like `universe-devel`.
- **`buildkit-cache-dance`**: Injects and extracts BuildKit cache mounts (apt, ccache, pip) to speed up subsequent runs.

For details, see [Reusable GitHub Actions](#4.1).

## Health Checks and Testing

Validation is performed via the `health-check` workflows. These validate that the current codebase can be built successfully in various configurations:
- **`main`**: Standard amd64 build.
- **`nightly`**: Build using `autoware-nightly.repos` to test against experimental upstream changes.
- **`main-arm64`**: Validation on ARM64 architecture using `ubuntu-24.04-arm` runners.

For details, see [Health Checks and Testing](#4.3).

Sources: [.github/workflows/health-check.yaml:16-37](), [.github/workflows/health-check-reusable.yaml:108-112]()

## Code Quality Automation

The repository enforces strict code quality through `pre-commit` hooks. These hooks run automatically on every PR and can be run locally.

| Tool | Purpose |
|------|---------|
| `clang-format` | C++/CUDA code formatting |
| `black` / `isort` | Python formatting and import sorting |
| `shellcheck` | Bash script linting |
| `hadolint` | Dockerfile linting |
| `markdownlint` | Documentation style |

For details, see [Code Quality Automation](#4.4).

Sources: [.pre-commit-config.yaml:76-87](), [.pre-commit-config.yaml:59-62](), [.pre-commit-config.yaml:117-122]()

## Release Management

Automated release management is handled by the `github-release.yaml` workflow. When a version tag (e.g., `1.0.0`) is pushed, the system:
1. Generates a changelog using `git-cliff` based on semantic commit messages.
2. Creates a draft release on GitHub with the generated notes.

Maintenance workflows like `keep-build-cache-small.yaml` ensure the GitHub Container Registry doesn't accumulate excessive build cache by deleting images that exceed defined size thresholds (e.g., 7GB-11GB depending on the image type).

For details, see [Release Management](#4.5).

Sources: [.github/workflows/github-release.yaml:43-48](), [.github/workflows/keep-build-cache-small.yaml:12-42]()

---

# Page: Reusable GitHub Actions

# Reusable GitHub Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/free-disk-space/action.yaml](.github/actions/free-disk-space/action.yaml)
- [.github/workflows/docker-build-and-push.yaml](.github/workflows/docker-build-and-push.yaml)
- [.github/workflows/health-check-pr.yaml](.github/workflows/health-check-pr.yaml)
- [.github/workflows/health-check-reusable.yaml](.github/workflows/health-check-reusable.yaml)
- [.github/workflows/health-check.yaml](.github/workflows/health-check.yaml)
- [.github/workflows/keep-build-cache-small.yaml](.github/workflows/keep-build-cache-small.yaml)

</details>



This document describes the composite GitHub Actions defined in `.github/actions/` that encapsulate Docker build, cache management, and image push logic. These actions are invoked by CI workflows to build and publish Autoware Docker images to GitHub Container Registry (ghcr.io). For information about the workflows that orchestrate these actions, see [Docker Build Workflows](#4.2). For details on the multi-stage Dockerfile architecture being built, see [Multi-Stage Dockerfile Architecture](#3.2).

## Overview

Autoware defines several composite actions and reusable workflows that standardize the Docker image build process. While the repository contains specialized actions for pushing images, the core build logic for validation and health checks is centralized in reusable workflows.

| Action/Workflow Name | Purpose | Target Images | Key Feature |
|-------------|---------|---------------|-------------|
| `docker-build-and-push` | Build and push non-CUDA images | Core and Universe images (18 variants) | Multi-target build with component modularity |
| `docker-build-and-push-cuda` | Build and push CUDA-enabled images | CUDA-accelerated perception images (5 variants) | GPU support for sensing-perception |
| `docker-build-and-push-tools` | Build and push tool images | Visualizer and scenario-simulator | Simulation and visualization tools |
| `health-check-reusable.yaml` | Reusable build validation | `universe-devel` | Advanced BuildKit mount caching and registry-based layer caching |

All actions share common patterns: `vcstool` repository import, Docker Buildx setup, cache restoration/injection, and metadata generation.

**Sources:** [.github/actions/docker-build-and-push/action.yaml:1-10](), [.github/actions/docker-build-and-push-cuda/action.yaml:1-10](), [.github/actions/docker-build-and-push-tools/action.yaml:1-10](), [.github/workflows/health-check-reusable.yaml:1-22]()

## Action Architecture

The following diagram shows how the composite actions relate to the image build hierarchy and the workflows that invoke them:

```mermaid
graph TB
    subgraph "CI Workflows"
        WF1["docker-build-and-push.yaml<br/>Multi-arch workflow"]
        WF2["health-check.yaml<br/>Validation workflow"]
        WF3["health-check-pr.yaml<br/>PR validation"]
    end
    
    subgraph "Composite Actions & Reusable Workflows"
        ACT1["docker-build-and-push"]
        ACT2["docker-build-and-push-cuda"]
        ACT3["docker-build-and-push-tools"]
        RW1["health-check-reusable.yaml"]
    end
    
    subgraph "Build Orchestration"
        BAKE1["docker/docker-bake.hcl<br/>Non-CUDA targets"]
        BAKE2["docker/docker-bake-cuda.hcl<br/>CUDA targets"]
        BAKE3["docker/tools/docker-bake.hcl<br/>Tools targets"]
    end
    
    subgraph "Image Categories"
        CORE["Core Images<br/>core-common-devel<br/>core-devel<br/>core"]
        UNIVERSE["Universe Component Images<br/>sensing-perception<br/>localization-mapping<br/>planning-control<br/>vehicle-system<br/>visualization<br/>api"]
        UNIV_FULL["Universe Complete<br/>universe-devel<br/>universe"]
        CUDA_IMGS["CUDA Images<br/>universe-common-devel-cuda<br/>sensing-perception-*-cuda<br/>universe-*-cuda"]
        TOOLS["Tools Images<br/>visualizer<br/>scenario-simulator"]
    end
    
    WF1 -->|"invokes"| ACT1
    WF1 -->|"invokes"| ACT2
    WF1 -->|"invokes"| ACT3
    WF2 -->|"invokes"| RW1
    WF3 -->|"invokes"| RW1
    
    ACT1 -->|"uses docker/bake-action"| BAKE1
    ACT2 -->|"uses docker/bake-action"| BAKE2
    ACT3 -->|"uses docker/bake-action"| BAKE3
    RW1 -->|"uses docker/bake-action"| BAKE1
    
    BAKE1 -->|"builds"| CORE
    BAKE1 -->|"builds"| UNIVERSE
    BAKE1 -->|"builds"| UNIV_FULL
    BAKE2 -->|"builds"| CUDA_IMGS
    BAKE3 -->|"builds"| TOOLS
```

**Sources:** [.github/actions/docker-build-and-push/action.yaml:32-368](), [.github/actions/docker-build-and-push-cuda/action.yaml:19-173](), [.github/workflows/health-check-reusable.yaml:181-193]()

## Common Functionality

### Repository Import and Environment Setup

All actions and reusable workflows begin with identical setup steps to prepare the source code workspace:

1. **Permission Fixes**: Ensure the workspace is owned by the current user [.github/workflows/health-check-reusable.yaml:65-68]().
2. **Install dependencies**: `pipx`, `vcs`, and `vcs2l`.
3. **Run vcstool import**: Execute `vcs import --shallow src < repositories/autoware.repos` [.github/workflows/health-check-reusable.yaml:102-107]().
4. **Nightly Overlays**: If the build-type is `nightly`, `repositories/autoware-nightly.repos` is imported with `--force` [.github/workflows/health-check-reusable.yaml:108-111]().
5. **Setup Docker Buildx**: Configure buildkitd with custom parallelism settings (default `max-parallelism = 2`) [.github/workflows/health-check-reusable.yaml:113-119]().

**Sources:** [.github/workflows/health-check-reusable.yaml:102-119](), [.github/actions/docker-build-and-push/action.yaml:35-54]()

## Caching Strategy

### Advanced Three-Tier Cache System

The `health-check-reusable.yaml` workflow implements a sophisticated three-tier caching strategy to minimize build times for development validation:

```mermaid
graph LR
    subgraph "GitHub Actions Cache (actions/cache)"
        CCACHE["ccache<br/>Compiler object cache<br/>~/.ccache"]
        APT["apt-get cache<br/>Package manager cache<br/>/var/cache/apt"]
        PIPX["pip/pipx cache<br/>Python tools cache"]
    end
    
    subgraph "GHCR Registry Layer Cache"
        REG_CACHE["ghcr.io/.../buildcache<br/>Docker layer cache<br/>cache-to=type=registry"]
    end
    
    subgraph "Cache Injection"
        DANCE["buildkit-cache-dance<br/>Actions cache → Docker RUN mounts"]
    end
    
    subgraph "Build Process"
        DOCKER["Docker Build<br/>universe-devel target"]
    end
    
    CCACHE -->|"restore"| DANCE
    APT -->|"restore"| DANCE
    DANCE -->|"inject mounts"| DOCKER
    REG_CACHE -->|"cache-from"| DOCKER
    
    DOCKER -->|"save (main push only)"| CCACHE
    DOCKER -->|"save (main push only)"| APT
    DOCKER -->|"cache-to"| REG_CACHE
```

**Sources:** [.github/workflows/health-check-reusable.yaml:1-21](), [.github/workflows/health-check-reusable.yaml:120-171]()

### BuildKit Mount Cache (`buildkit-cache-dance`)

The `reproducible-containers/buildkit-cache-dance` action bridges GitHub Actions cache to Docker build `RUN` mounts [.github/workflows/health-check-reusable.yaml:138-171](). This allows high-performance caching of:
- **apt-cache**: `/var/cache/apt` [.github/workflows/health-check-reusable.yaml:143-146]()
- **ccache**: `/home/aw/.ccache` [.github/workflows/health-check-reusable.yaml:151-156]()
- **pip/pipx**: Python package caches [.github/workflows/health-check-reusable.yaml:157-168]()

**Policy**: Only pushes to `main` write to the GHA mount cache. Other refs (like PRs) are read-only to prevent cache pollution [.github/workflows/health-check-reusable.yaml:8-14]().

### Registry Layer Cache

The build process uses `cache-to=type=registry` to store Docker layers directly in GHCR [.github/workflows/health-check-reusable.yaml:16-21]().
- **Lineage**: Keyed on `{build-type}-{ros-distro}-{platform}`.
- **PR Isolation**: Each PR branch gets its own tag in the registry cache to avoid conflicts, but bootstraps from the `main` tag of the same lineage [.github/workflows/health-check-reusable.yaml:190-192]().

## Cache Maintenance

To prevent storage exhaustion, the `keep-build-cache-small.yaml` workflow runs daily to prune oversized registry caches [.github/workflows/keep-build-cache-small.yaml:1-6]().

| Cache Lineage | Threshold (GB) |
|---------------|----------------|
| `ci-base-humble-amd64-main` | 7.0 |
| `ci-base-cuda-humble-arm64-main` | 11.0 |
| `ci-universe-humble-arm64-main` | 9.0 |

The workflow uses `skopeo` to inspect the sum of layer sizes in the `autoware-buildcache` image [.github/workflows/keep-build-cache-small.yaml:81-87](). If the size exceeds the `cache_threshold_gb`, the specific tag is deleted via `ghcr-delete-image-action` [.github/workflows/keep-build-cache-small.yaml:104-111]().

**Sources:** [.github/workflows/keep-build-cache-small.yaml:13-42](), [.github/workflows/keep-build-cache-small.yaml:81-111]()

## docker-build-and-push Action

### Metadata Generation

The action generates Docker metadata for 18 distinct image targets using `docker/metadata-action@v5`. Each target receives three tag variants [.github/actions/docker-build-and-push/action.yaml:300-325]():

1. **Rolling tag**: `universe-devel-amd64` (always points to latest)
2. **Date tag**: `universe-devel-20250130-amd64` (immutable snapshot)
3. **Release tag**: `universe-devel-v1.2.3-amd64` (triggered by Git tags)

### Build Target Selection

The action conditionally selects build targets based on the `core-only` input [.github/actions/docker-build-and-push/action.yaml:333-337](). When `core-only: true`, only `core-common-devel` is built. Otherwise, all 18 targets (core + universe) are built in dependency order using `docker/docker-bake.hcl`.

## Health Check Integration

The `health-check.yaml` and `health-check-pr.yaml` workflows leverage `health-check-reusable.yaml` to validate the buildability of the `universe-devel` target across multiple architectures.

### PR Validation Logic
The `health-check-pr.yaml` workflow uses `step-security/changed-files` to determine if a build is necessary [.github/workflows/health-check-pr.yaml:25-36](). It triggers on changes to:
- `repositories/*.repos`
- `ansible/**`
- `docker/**`
- Workflow definitions

It also requires the `run:health-check` label to be present on the PR before executing the heavy Docker build job [.github/workflows/health-check-pr.yaml:37-43]().

**Sources:** [.github/workflows/health-check-pr.yaml:16-43](), [.github/workflows/health-check-reusable.yaml:181-187]()

## Utility Actions

### free-disk-space
A composite action used by the health check workflow to clear approximately 6GB of disk space on the runner [.github/actions/free-disk-space/action.yaml:1-20](). It removes unnecessary toolsets like Android, .NET, and Haskell to provide more room for large Docker builds [.github/actions/free-disk-space/action.yaml:21-30]().

**Sources:** [.github/actions/free-disk-space/action.yaml:15-30](), [.github/workflows/health-check-reusable.yaml:89-91]()

---

# Page: Docker Build Workflows

# Docker Build Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cleanup-autoware-buildcache.yaml](.github/workflows/cleanup-autoware-buildcache.yaml)
- [.github/workflows/docker-build-and-push.yaml](.github/workflows/docker-build-and-push.yaml)
- [.github/workflows/docker-build-pipeline.yaml](.github/workflows/docker-build-pipeline.yaml)
- [.github/workflows/docker-build.yaml](.github/workflows/docker-build.yaml)
- [.github/workflows/docker-manifest.yaml](.github/workflows/docker-manifest.yaml)
- [.github/workflows/health-check-pr.yaml](.github/workflows/health-check-pr.yaml)
- [.github/workflows/health-check-reusable.yaml](.github/workflows/health-check-reusable.yaml)
- [.github/workflows/health-check.yaml](.github/workflows/health-check.yaml)
- [.github/workflows/keep-build-cache-small.yaml](.github/workflows/keep-build-cache-small.yaml)

</details>



This document explains the automated Docker image build and publish workflows that run in GitHub Actions. These workflows build multi-architecture images for both CPU-only and GPU-accelerated configurations, manage build caching, and publish images to GitHub Container Registry (ghcr.io).

## Workflow Overview

The primary workflow is defined in [.github/workflows/docker-build-and-push.yaml:1-99](). It orchestrates the building and publishing of Autoware Docker images across multiple architectures and ROS distributions.

**Triggers:**
- Push to `main` branch [.github/workflows/docker-build-and-push.yaml:4-6]()
- Version tags (format `*.*.*`) [.github/workflows/docker-build-and-push.yaml:7-8]()
- Manual dispatch via GitHub UI [.github/workflows/docker-build-and-push.yaml:9]()

**Concurrency Control:** The workflow uses GitHub's concurrency groups to prevent redundant runs while allowing tag builds to finish [.github/workflows/docker-build-and-push.yaml:11-13]().

```mermaid
graph TB
    TRIGGER["Workflow Triggers"]
    CHECK_FILES["changed-files job"]
    
    subgraph "Humble Pipeline (amd64/arm64)"
        HUMBLE_AMD64["humble-amd64<br/>(docker-build-pipeline)"]
        HUMBLE_ARM64["humble-arm64<br/>(docker-build-pipeline)"]
        HUMBLE_MANIFEST["humble-manifest<br/>(docker-manifest)"]
    end
    
    subgraph "Jazzy Pipeline (amd64/arm64)"
        JAZZY_AMD64["jazzy-amd64<br/>(docker-build-pipeline)"]
        JAZZY_ARM64["jazzy-arm64<br/>(docker-build-pipeline)"]
        JAZZY_MANIFEST["jazzy-manifest<br/>(docker-manifest)"]
    end
    
    TRIGGER --> CHECK_FILES
    CHECK_FILES --> HUMBLE_AMD64
    CHECK_FILES --> HUMBLE_ARM64
    CHECK_FILES --> JAZZY_AMD64
    CHECK_FILES --> JAZZY_ARM64
    
    HUMBLE_AMD64 --> HUMBLE_MANIFEST
    HUMBLE_ARM64 --> HUMBLE_MANIFEST
    
    JAZZY_AMD64 --> JAZZY_MANIFEST
    JAZZY_ARM64 --> JAZZY_MANIFEST
```

**Sources:** [.github/workflows/docker-build-and-push.yaml:1-99]()

## Changed Files Detection

The `changed-files` job optimizes CI usage by determining if a build is necessary based on file changes since the last successful build [.github/workflows/docker-build-and-push.yaml:16-55]().

**Logic Flow:**
1. Find the last successful build commit on `main` branch [.github/workflows/docker-build-and-push.yaml:25-40]().
2. Compare current HEAD against that commit [.github/workflows/docker-build-and-push.yaml:42-45]().
3. Build if:
    - Relevant files (docker/, ansible/, .repos, workflows) changed [.github/workflows/docker-build-and-push.yaml:46-55]().
    - It is a manual dispatch or a tag push [.github/workflows/docker-build-and-push.yaml:19]().
    - No previous successful build was found [.github/workflows/docker-build-and-push.yaml:19]().

**Sources:** [.github/workflows/docker-build-and-push.yaml:16-55]()

## Multi-Architecture Pipeline

The workflow uses a reusable pipeline [.github/workflows/docker-build-pipeline.yaml:1-69]() to build images for both `amd64` and `arm64` architectures. This pipeline sequences builds from base images up to the full universe stack.

| Job | Dependency | Bake Group | Purpose |
|---|---|---|---|
| `build-base` | - | `ci-base` | Build foundation images [.github/workflows/docker-build-pipeline.yaml:20-27]() |
| `build-core` | `build-base` | `ci-core` | Build core components [.github/workflows/docker-build-pipeline.yaml:29-38]() |
| `build-universe` | `build-core` | `ci-universe` | Build experimental components [.github/workflows/docker-build-pipeline.yaml:40-48]() |
| `build-base-cuda` | `build-base` | `ci-base-cuda` | Build GPU foundation [.github/workflows/docker-build-pipeline.yaml:50-58]() |
| `build-universe-cuda` | `build-core`, `build-base-cuda` | `ci-universe-cuda` | Build GPU universe [.github/workflows/docker-build-pipeline.yaml:60-69]() |

**Sources:** [.github/workflows/docker-build-pipeline.yaml:1-69]()

## Build Implementation (`docker-build.yaml`)

The `docker-build.yaml` reusable workflow handles the low-level `docker buildx bake` execution for a single platform [.github/workflows/docker-build.yaml:1-222]().

### Runner Assignment
Runners are assigned based on the architecture [.github/workflows/docker-build.yaml:67]():
- **amd64**: `ubuntu-24.04` [.github/workflows/docker-build.yaml:39]()
- **arm64**: `ubuntu-24.04-arm` [.github/workflows/docker-build.yaml:43]()

### Build and Cache Flow

```mermaid
graph TB
    START["docker-build job"]
    SYNC["vcs import (if needs-source)"]
    TAGS["Compute target tags from HCL"]
    RESTORE["Restore BuildKit cache mounts<br/>(actions/cache)"]
    INJECT["Inject mounts via buildkit-cache-dance"]
    BAKE["docker buildx bake"]
    PRUNE["Post-build Cache Pruning"]
    
    START --> SYNC
    SYNC --> TAGS
    TAGS --> RESTORE
    RESTORE --> INJECT
    INJECT --> BAKE
    BAKE --> PRUNE
```

**Caching Mechanisms:**
1. **GHA Mount Cache**: Caches `/var/cache/apt`, `/home/aw/.ccache`, and pip caches as tarballs [.github/workflows/docker-build.yaml:159-181]().
2. **Registry Cache**: Uses `type=registry` to cache image layers directly on `ghcr.io` [.github/workflows/docker-build.yaml:17-21]().

**Sources:** [.github/workflows/docker-build.yaml:1-181]()

## Multi-Arch Manifest Creation

After individual architecture images (e.g., `-amd64` and `-arm64`) are pushed, the `docker-manifest.yaml` workflow stitches them into a single multi-arch manifest [.github/workflows/docker-manifest.yaml:1-135]().

**Manifest Logic:**
1. **Discovery**: Queries `docker/docker-bake.hcl` for the `default` group to find all image targets [.github/workflows/docker-manifest.yaml:50-51]().
2. **Tag Generation**: Replicates the `tags()` logic from the Bake file to generate dated, versioned, and ref-named tags [.github/workflows/docker-manifest.yaml:63-103]().
3. **Creation**: Executes `docker manifest create` for each tag, combining the amd64 and arm64 variants [.github/workflows/docker-manifest.yaml:105-118]().

**Sources:** [.github/workflows/docker-manifest.yaml:1-135]()

## Cache Management and Health Checks

### Cache Size Maintenance
To prevent cache bloat and stay within GitHub's 10GB limit, the `keep-build-cache-small.yaml` workflow runs daily [.github/workflows/keep-build-cache-small.yaml:1-153](). It calculates the size of the `autoware-buildcache` image on GHCR using `skopeo` and deletes the tag if it exceeds a threshold (e.g., 7GB-11GB depending on the image type) [.github/workflows/keep-build-cache-small.yaml:19-42, 83-112]().

### Health Check Workflow
The `health-check.yaml` workflow validates that the codebase can still be built successfully on `main` and nightly schedules [.github/workflows/health-check.yaml:1-37](). It uses a specialized `health-check-reusable.yaml` workflow that builds the `universe-devel` target with strict caching lineages to isolate build environments [.github/workflows/health-check-reusable.yaml:1-21, 186]().

**Sources:** [.github/workflows/keep-build-cache-small.yaml:1-153](), [.github/workflows/health-check.yaml:1-37](), [.github/workflows/health-check-reusable.yaml:1-186]()

---

# Page: Health Checks and Testing

# Health Checks and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-build-and-push.yaml](.github/workflows/docker-build-and-push.yaml)
- [.github/workflows/health-check-ansible-artifacts.yaml](.github/workflows/health-check-ansible-artifacts.yaml)
- [.github/workflows/health-check-ansible.yaml](.github/workflows/health-check-ansible.yaml)
- [.github/workflows/health-check-pr.yaml](.github/workflows/health-check-pr.yaml)
- [.github/workflows/health-check-reusable.yaml](.github/workflows/health-check-reusable.yaml)
- [.github/workflows/health-check.yaml](.github/workflows/health-check.yaml)
- [.github/workflows/keep-build-cache-small.yaml](.github/workflows/keep-build-cache-small.yaml)
- [.webauto-ci.yaml](.webauto-ci.yaml)
- [.webauto-ci/main/autoware-build/run.sh](.webauto-ci/main/autoware-build/run.sh)
- [.webauto-ci/main/autoware-setup/run.sh](.webauto-ci/main/autoware-setup/run.sh)
- [.webauto-ci/main/environment-setup/run.sh](.webauto-ci/main/environment-setup/run.sh)
- [ansible/README.md](ansible/README.md)
- [ansible/roles/dev_tools/README.md](ansible/roles/dev_tools/README.md)

</details>



This page explains the automated validation mechanisms that ensure Docker builds are functional and that the Autoware system operates correctly in end-to-end scenarios. Autoware utilizes a combination of GitHub Actions for standard CI validation and Web.Auto for specialized planning simulation validation.

## Health Check Workflows

The health check workflows validate Docker image builds and Ansible-based environment setups without pushing artifacts to the registry. This provides fast feedback on whether changes to Dockerfiles, Ansible roles, or dependencies will result in functional environments.

### Docker Health Check (`health-check.yaml`)

The `health-check` workflow validates Docker image builds across multiple platforms. It utilizes a reusable workflow, `health-check-reusable.yaml`, to execute builds for different architectures and repository sets.

**Workflow Triggers:**
- Pull requests with the `run:health-check` label (managed by `health-check-pr.yaml`).
- Scheduled execution daily at 12:00 UTC.
- Manual workflow dispatch.

Sources: [.github/workflows/health-check.yaml:3-9](), [.github/workflows/health-check-pr.yaml:3-9](), [.github/workflows/health-check-pr.yaml:42-43]()

#### Build Matrix and Platform Configuration

The workflow tests three distinct build configurations to ensure compatibility:

| Build Type | Platform | Runner | Purpose |
|------------|----------|--------|---------|
| `main` | amd64 | `ubuntu-24.04` | Standard x86_64 build validation. |
| `nightly` | amd64 | `ubuntu-24.04` | Validation of bleeding-edge dependencies using `autoware-nightly.repos`. |
| `main-arm64` | arm64 | `ubuntu-24.04-arm` | ARM64 platform validation. |

Sources: [.github/workflows/health-check.yaml:19-30](), [.github/workflows/health-check-reusable.yaml:108-111]()

#### Execution Flow and Caching Strategy

The `health-check-reusable.yaml` workflow implements a sophisticated caching strategy to minimize build times. It uses both GitHub Actions GHA mount caches (via `actions/cache`) for BuildKit `RUN` mounts and GHCR registry layer caches.

```mermaid
graph TB
    subgraph "Setup Phase"
        CHECKOUT["actions/checkout"]
        FREE_DISK["free-disk-space"]
        VCS_IMPORT["vcs import src < autoware.repos"]
        NIGHTLY_OVERLAY["vcs import src < autoware-nightly.repos<br/>(if nightly)"]
    end
    
    subgraph "Caching Engine"
        RESTORE_GHA["actions/cache/restore<br/>(BuildKit mounts)"]
        DANCE_INJECT["buildkit-cache-dance<br/>(Inject mounts)"]
    end
    
    subgraph "Build Phase"
        BAKE["docker/bake-action<br/>target: universe-devel"]
        CACHE_FROM["--cache-from=type=registry,ref=...-main"]
        CACHE_TO["--cache-to=type=registry,ref=...-${ref_name}"]
    end

    CHECKOUT --> FREE_DISK
    FREE_DISK --> VCS_IMPORT
    VCS_IMPORT --> NIGHTLY_OVERLAY
    NIGHTLY_OVERLAY --> RESTORE_GHA
    RESTORE_GHA --> DANCE_INJECT
    DANCE_INJECT --> BAKE
    BAKE --> CACHE_FROM
    BAKE --> CACHE_TO
```

**Diagram: Reusable Health Check Execution**

The `buildkit-cache-dance` action injects specific directories into the Docker BuildKit environment:
- `/var/cache/apt` and `/var/lib/apt/lists` for package management.
- `/home/aw/.ccache` for C++ compilation acceleration.
- `/home/aw/.cache/pip` and `/home/aw/.cache/pipx` for Python dependencies.

Sources: [.github/workflows/health-check-reusable.yaml:102-111](), [.github/workflows/health-check-reusable.yaml:138-169](), [.github/workflows/health-check-reusable.yaml:181-192]()

### Ansible Health Check (`health-check-ansible.yaml`)

This workflow validates that the Autoware development environment can be installed correctly on raw Ubuntu systems using the Ansible playbooks.

- **Targets**: `ubuntu:22.04` and `ubuntu:24.04`.
- **Core Function**: Executes `ansible/scripts/install-ansible.sh` followed by `ansible-playbook autoware.dev_env.install_dev_env`.
- **Metrics**: It reports the installation disk footprint to the GitHub Step Summary.

Sources: [.github/workflows/health-check-ansible.yaml:48-53](), [.github/workflows/health-check-ansible.yaml:77-82](), [.github/workflows/health-check-ansible.yaml:84-95]()

## Web.Auto CI Integration

Autoware integrates with the **Web.Auto CI/CD** tool for automated planning simulation validation. This configuration is defined in `.webauto-ci.yaml` and orchestrates a multi-phase build and simulation process.

### Build Phases

The Web.Auto CI pipeline consists of three sequential phases that construct the Autoware environment and build the software:

1.  **environment-setup**: Runs `.webauto-ci/main/environment-setup/run.sh`. It installs core system dependencies (Ansible, sudo, curl) and creates the `autoware` user.
2.  **autoware-setup**: Runs `.webauto-ci/main/autoware-setup/run.sh`. It uses Ansible to install the ROS 2 base and development environment while skipping the `dev_tools` and `artifacts` tags to keep the image lean.
3.  **autoware-build**: Runs `.webauto-ci/main/autoware-build/run.sh`. This phase performs the actual `colcon build`.

Sources: [.webauto-ci.yaml:26-55](), [.webauto-ci/main/environment-setup/run.sh:3-15](), [.webauto-ci/main/autoware-setup/run.sh:10-14]()

### Planning Simulation Validation

Once the `autoware-build` phase produces the `main` artifact, Web.Auto executes a planning simulation test.

```mermaid
graph LR
    subgraph "Web.Auto CI Pipeline"
        direction TB
        ENV["environment-setup"]
        SETUP["autoware-setup"]
        BUILD["autoware-build"]
        ARTIFACT["Artifact: main"]
    end

    subgraph "Simulation: lexus_planning_sim"
        direction TB
        LAUNCH["planning_simulator.launch.xml"]
        PKG["autoware_launch"]
        V_MODEL["sample_vehicle"]
        S_MODEL["sample_sensor_kit"]
    end

    ENV --> SETUP
    SETUP --> BUILD
    BUILD --> ARTIFACT
    ARTIFACT --> LAUNCH
    LAUNCH --- PKG
    LAUNCH --- V_MODEL
    LAUNCH --- S_MODEL
```

**Diagram: Web.Auto Planning Simulation Flow**

The simulation configuration uses the `planning_sim_v2` type and targets the `lexus_planning_sim` scenario. It specifically launches the `planning_simulator.launch.xml` from the `autoware_launch` package.

Sources: [.webauto-ci.yaml:77-94](), [.webauto-ci/main/autoware-build/run.sh:40-45]()

## Cache Management

To maintain CI performance, Autoware includes automated tasks to manage the size of build caches stored in the GitHub Container Registry (GHCR).

### Cache Size Monitoring (`keep-build-cache-small.yaml`)

The `keep-build-cache-small.yaml` workflow runs daily to inspect the size of build cache images (e.g., `ghcr.io/autowarefoundation/autoware-buildcache`).

- **Thresholds**: Specific GB limits are set per image type (e.g., `ci-universe-humble-amd64-main` is limited to 7.0 GB).
- **Enforcement**: If an image exceeds its threshold, it is deleted using the `bots-house/ghcr-delete-image-action` to force a fresh, clean cache on the next build.

Sources: [.github/workflows/keep-build-cache-small.yaml:15-42](), [.github/workflows/keep-build-cache-small.yaml:83-111]()

## Summary of Testing Quality Gates

| Workflow | Scope | Trigger | Outcome |
|----------|-------|---------|---------|
| `health-check` | Docker Builds | PR Label / Daily | Validates Dockerfile/Ansible integrity. |
| `health-check-ansible` | Native Install | PR Label | Validates `setup-dev-env.sh` and playbooks. |
| `Web.Auto CI` | End-to-End Sim | Push/PR | Validates planning logic in simulation. |
| `docker-build-and-push` | Release Images | Push to `main` | Produces production-ready images. |

Sources: [.github/workflows/health-check.yaml:3-9](), [.github/workflows/health-check-ansible.yaml:4-9](), [.webauto-ci.yaml:1-5](), [.github/workflows/docker-build-and-push.yaml:3-9]()

---

# Page: Code Quality Automation

# Code Quality Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ansible-lint](.ansible-lint)
- [.clang-format](.clang-format)
- [.clang-tidy](.clang-tidy)
- [.clang-tidy-ci](.clang-tidy-ci)
- [.github/workflows/comment-on-pr.yaml](.github/workflows/comment-on-pr.yaml)
- [.github/workflows/github-release.yaml](.github/workflows/github-release.yaml)
- [.github/workflows/pre-commit-ansible.yaml](.github/workflows/pre-commit-ansible.yaml)
- [.github/workflows/pre-commit-optional.yaml](.github/workflows/pre-commit-optional.yaml)
- [.github/workflows/pre-commit.yaml](.github/workflows/pre-commit.yaml)
- [.github/workflows/semantic-pull-request.yaml](.github/workflows/semantic-pull-request.yaml)
- [.github/workflows/spell-check-daily.yaml](.github/workflows/spell-check-daily.yaml)
- [.github/workflows/spell-check-differential.yaml](.github/workflows/spell-check-differential.yaml)
- [.github/workflows/sync-files.yaml](.github/workflows/sync-files.yaml)
- [.markdown-link-check.json](.markdown-link-check.json)
- [.markdownlint.yaml](.markdownlint.yaml)
- [.pre-commit-config-ansible.yaml](.pre-commit-config-ansible.yaml)
- [.pre-commit-config-optional.yaml](.pre-commit-config-optional.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.prettierignore](.prettierignore)
- [.prettierrc.yaml](.prettierrc.yaml)
- [.shellcheckrc](.shellcheckrc)
- [.yamllint.yaml](.yamllint.yaml)
- [setup.cfg](setup.cfg)

</details>



This page documents the automated code quality tools and checks used in the Autoware repository to maintain high standards of code quality, consistency, and reliability. These checks are integrated into the Continuous Integration (CI) pipeline and can also be run locally during development.

## Overview of Code Quality System

Autoware employs a comprehensive set of code quality tools to ensure that contributions meet project standards. These tools include linters, formatters, static analyzers, and specialized checkers that operate on various file types.

### Code Quality Orchestration

The following diagram maps the natural language requirements to the specific code entities and workflows that implement them.

**Diagram: Code Quality Infrastructure Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        N1["Code Formatting"]
        N2["Static Analysis"]
        N3["Documentation Quality"]
        N4["CI/CD Enforcement"]
    end

    subgraph "Code Entity Space"
        direction LR
        E1[".pre-commit-config.yaml"]
        E2[".clang-tidy"]
        E3["spell-check-differential.yaml"]
        E4["pre-commit.yaml"]
        E5["semantic-pull-request.yaml"]
    end

    N1 --> E1
    N2 --> E2
    N3 --> E3
    N4 --> E4
    N4 --> E5
```
Sources: [.pre-commit-config.yaml:1-122](), [.clang-tidy:1-205](), [.github/workflows/pre-commit.yaml:1-36](), [.github/workflows/spell-check-differential.yaml:1-28]()

## Pre-commit Hooks

Autoware uses the [pre-commit](https://pre-commit.com/) framework to manage automated checks that run before code is committed.

### Standard Pre-commit Hooks
The primary configuration file `.pre-commit-config.yaml` manages hooks for a wide variety of file types:
- **General Hooks**: Includes `check-json`, `check-yaml`, `end-of-file-fixer`, and `trailing-whitespace` from the standard pre-commit-hooks repository [[.pre-commit-config.yaml:12-25]]().
- **C++/CUDA**: Uses `clang-format` for code style [[.pre-commit-config.yaml:82-87]]() and `cpplint` for static analysis [[.pre-commit-config.yaml:88-94]]().
- **Python**: Enforces style via `black` [[.pre-commit-config.yaml:76-81]](), sorts imports with `isort` [[.pre-commit-config.yaml:70-75]](), and performs linting with `flake8-ros` [[.pre-commit-config.yaml:52]]().
- **ROS 2 Specific**: Utilizes `pre-commit-hooks-ros` for `ros-include-guard`, `sort-package-xml`, and specialized formatters for `xacro` and `launch-xml` [[.pre-commit-config.yaml:49-58]]().
- **Shell Scripts**: Validates via `shellcheck` [[.pre-commit-config.yaml:59-63]]() and formats with `shfmt` [[.pre-commit-config.yaml:64-69]]().
- **Docker**: Lints Dockerfiles using `hadolint` [[.pre-commit-config.yaml:117-122]]().

### Specialized Hook Configurations
- **Ansible**: A dedicated configuration `.pre-commit-config-ansible.yaml` runs `ansible-lint` on the `ansible/` directory [[.pre-commit-config-ansible.yaml:6-14]]().
- **Optional Checks**: The `.pre-commit-config-optional.yaml` includes `markdown-link-check` to validate the integrity of documentation links [[.pre-commit-config-optional.yaml:12-17]]().

Sources: [.pre-commit-config.yaml:12-122](), [.pre-commit-config-ansible.yaml:6-14](), [.pre-commit-config-optional.yaml:12-17]()

## Spell Checking

Autoware implements two distinct spell-checking workflows to maintain documentation quality:

1.  **Differential Spell Check**: Triggered on every `pull_request`, this workflow checks only the changes introduced in the PR [[.github/workflows/spell-check-differential.yaml:5-9]](). It pulls custom dictionaries from the `autoware-spell-check-dict` repository [[.github/workflows/spell-check-differential.yaml:22-28]]().
2.  **Daily Spell Check**: A scheduled workflow that runs every day at 00:00 UTC to ensure the entire repository remains clean as dictionaries evolve [[.github/workflows/spell-check-daily.yaml:8-9]]().

Sources: [.github/workflows/spell-check-differential.yaml:1-28](), [.github/workflows/spell-check-daily.yaml:1-28]()

## C++ Static Analysis (Clang-Tidy)

Autoware utilizes `clang-tidy` for deep static analysis. The configuration is split between local development and CI:

- **Full Configuration**: `.clang-tidy` contains an extensive list of checks including `bugprone-*`, `modernize-*`, `performance-*`, and `readability-*` [[.clang-tidy:5-165]](). Many of these are treated as errors via `WarningsAsErrors` [[.clang-tidy:167-205]]().
- **CI Configuration**: `.clang-tidy-ci` provides a streamlined set of checks specifically for the CI pipeline to ensure fast feedback loops [[.clang-tidy-ci:1-14]]().

Sources: [.clang-tidy:1-205](), [.clang-tidy-ci:1-22]()

## Pull Request Validation

### Semantic PR Titles
To ensure clean and readable git history, the `semantic-pull-request` workflow validates that PR titles follow the Conventional Commits specification (e.g., `feat(sensor): add support for new lidar`) [[.github/workflows/semantic-pull-request.yaml:1-17]]().

### Automated Tool Updates and Syncing
- **Sync Files**: The `sync-files.yaml` workflow runs daily to keep configuration files (like `.pre-commit-config.yaml`) synchronized across all Autoware foundation repositories using templates from `sync-file-templates` [[.github/workflows/sync-files.yaml:1-35]]().
- **Pre-commit Auto-update**: The `pre-commit.ci` configuration is set to automatically update hook versions quarterly [[.pre-commit-config.yaml:6-9]]().

### Release Management Automation
When a tag is pushed, the `github-release.yaml` workflow triggers:
1.  **Changelog Generation**: Uses `git-cliff` to generate notes based on the git history [[.github/workflows/github-release.yaml:43-48]]().
2.  **Release Creation**: Automatically creates or edits a GitHub Draft Release with the generated notes [[.github/workflows/github-release.yaml:63-72]]().

Sources: [.github/workflows/semantic-pull-request.yaml:1-17](), [.github/workflows/sync-files.yaml:1-35](), [.github/workflows/github-release.yaml:1-72](), [.pre-commit-config.yaml:6-9]()

## CI Execution Flow

The following diagram illustrates how GitHub Actions orchestrate these quality checks during the lifecycle of a Pull Request.

**Diagram: CI Quality Gate Execution**
```mermaid
sequenceDiagram
    participant Developer
    participant GitHub as GitHub Actions Runner
    participant PC as pre-commit.ci
    participant SC as Spell Checker

    Developer->>GitHub: Push Pull Request
    par Standard Checks
        GitHub->>PC: Execute pre-commit.yaml
        PC-->>GitHub: style(pre-commit): autofix (if needed)
    and Spell Check
        GitHub->>SC: Execute spell-check-differential.yaml
    and Semantic Check
        GitHub->>GitHub: Execute semantic-pull-request.yaml
    and Ansible Check
        GitHub->>GitHub: Execute pre-commit-ansible.yaml
    end
    
    Note over GitHub: All checks must pass for Merge
```
Sources: [.github/workflows/pre-commit.yaml:1-36](), [.github/workflows/spell-check-differential.yaml:1-28](), [.github/workflows/semantic-pull-request.yaml:1-17](), [.github/workflows/pre-commit-ansible.yaml:1-39]()

---

# Page: Release Management

# Release Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/sync-files.yaml](.github/sync-files.yaml)
- [.github/workflows/backport.yaml](.github/workflows/backport.yaml)
- [.github/workflows/bump-repo-versions-autoware.yaml](.github/workflows/bump-repo-versions-autoware.yaml)
- [.github/workflows/bump-repo-versions-simulator.yaml](.github/workflows/bump-repo-versions-simulator.yaml)
- [.github/workflows/bump-repo-versions-tools.yaml](.github/workflows/bump-repo-versions-tools.yaml)
- [.github/workflows/dco.yaml](.github/workflows/dco.yaml)
- [.github/workflows/github-release.yaml](.github/workflows/github-release.yaml)
- [.github/workflows/mirror-main-branch.yaml](.github/workflows/mirror-main-branch.yaml)
- [.markdown-link-check.json](.markdown-link-check.json)
- [.pre-commit-config-optional.yaml](.pre-commit-config-optional.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)

</details>



This page documents the automated release management workflow in Autoware, covering how version releases are created, changelogs are generated, and releases are published. The system uses semantic versioning and automated GitHub workflows to ensure consistent software delivery across its distributed repository architecture.

## Release Process Overview

Autoware's release process is primarily implemented through the `github-release.yaml` workflow, which automates changelog generation using `git-cliff` and creates draft GitHub releases. The workflow supports both tag-triggered and manual release creation, allowing flexibility while maintaining consistency.

### Release Workflow Architecture

The following diagram maps the release process from the triggering events to the specific GitHub Action steps and CLI commands used to generate the release artifacts.

```mermaid
flowchart TD
    subgraph "Triggers"
        A["Tag Push<br>([0-9]+.[0-9]+.[0-9]+)"] 
        B["workflow_dispatch<br>(tag-name input)"]
    end

    subgraph "github-release.yaml Workflow"
        C["set-tag-name"] --> D["actions/checkout@v4"]
        D --> E["generate-changelog<br>(git-cliff)"]
        E --> F["select-verb<br>(gh release view)"]
        F --> G["gh release create/edit"]
    end

    A --> C
    B --> C
    G --> H[("GitHub Draft Release")]

    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
```

Sources: [.github/workflows/github-release.yaml:1-72]()

## Workflow Triggers

The `github-release` workflow is triggered by two methods, defined in the workflow's `on` configuration.

### Tag Push Trigger

The primary trigger is pushing a semantic version tag matching the pattern `[0-9]+.[0-9]+.[0-9]+` [[.github/workflows/github-release.yaml:8-10](). When a tag like `1.0.0` or `2.3.1` is pushed, the workflow automatically executes.

### Manual Trigger

The workflow also supports manual execution via `workflow_dispatch`, which requires specifying the tag name as input [[.github/workflows/github-release.yaml:11-17]():

| Input Field | Type | Required | Description |
|------------|------|----------|-------------|
| `tag-name` | string | Yes | The name of the tag to release |

## Implementation Details

### Tag Name Resolution
The `set-tag-name` step determines the reference name. If triggered manually, it uses `github.event.inputs.tag-name`; otherwise, it defaults to `github.ref_name` [[.github/workflows/github-release.yaml:26-35]().

### Automated Changelog Generation
The workflow utilizes `git-cliff` via the `autowarefoundation/autoware-github-actions/generate-changelog@v1` action [[.github/workflows/github-release.yaml:43-47](). 
- **Pattern Matching**: It uses `--tag-pattern "^(\d+)\.(\d+)\.(\d+)$"` to identify release points.
- **Scope**: The `--latest` flag restricts the changelog to changes since the last version tag.

### Release State Management
The system checks if a draft already exists for the given tag using the GitHub CLI:
`gh release view --json isDraft -q ".isDraft"` [[.github/workflows/github-release.yaml:52]().
- If a draft exists, the `verb` is set to `edit`.
- If no draft exists, the `verb` is set to `create`.

The final step executes `gh release ${{ steps.select-verb.outputs.verb }}` to push the `$NOTES` (generated changelog) to the GitHub Release page as a draft [[.github/workflows/github-release.yaml:64-71]().

Sources: [.github/workflows/github-release.yaml:23-72]()

## Version Synchronization and Maintenance

Release management also involves keeping the repository's metadata and dependencies up to date.

### Branch Mirroring
To maintain compatibility with ROS 2 Humble, Autoware employs a mirroring strategy. The `mirror-main-branch.yaml` workflow triggers on every push to the `main` branch [[.github/workflows/mirror-main-branch.yaml:4-6](). It uses `zofrex/mirror-branch@v1` to automatically synchronize the `main` branch state to the `humble` branch [[.github/workflows/mirror-main-branch.yaml:17-20]().

### Automated Dependency Bumping
Three dedicated workflows run on a cron schedule (every 6 hours) to create Pull Requests that update the versions in the `.repos` files:
- `bump-repo-versions-autoware.yaml`: Updates `repositories/autoware.repos` [[.github/workflows/bump-repo-versions-autoware.yaml:34]().
- `bump-repo-versions-simulator.yaml`: Updates `repositories/simulator.repos` [[.github/workflows/bump-repo-versions-simulator.yaml:34]().
- `bump-repo-versions-tools.yaml`: Updates `repositories/tools.repos` [[.github/workflows/bump-repo-versions-tools.yaml:34]().

These workflows use the `create-prs-to-update-vcs-repositories@v1` action to target `major`, `minor`, and `patch` updates [[.github/workflows/bump-repo-versions-autoware.yaml:31]().

### Backporting
When a fix is merged into `main`, it can be backported to stable branches using the `backport.yaml` workflow [[.github/workflows/backport.yaml:5-11](). This is triggered when a PR is closed or labeled with a `backport` label [[.github/workflows/backport.yaml:17-25](). The workflow automatically requests a review from the original PR author for the newly created backport PR [[.github/workflows/backport.yaml:40-59]().

## Release Integrity and Compliance

### Developer Certificate of Origin (DCO)
To ensure legal compliance for releases, the `dco.yaml` workflow runs on all pull requests [[.github/workflows/dco.yaml:4](). It uses `dco-check` to verify that all commits are signed off, excluding automated commits from `pre-commit-ci[bot]` [[.github/workflows/dco.yaml:20-21]().

### File Synchronization
Release configurations and CI workflows are kept consistent across Autoware Foundation repositories using the `sync-files.yaml` configuration [[.github/sync-files.yaml:1](). This ensures that `github-release.yaml`, `.pre-commit-config.yaml`, and other critical release management files are identical across the ecosystem [[.github/sync-files.yaml:11-25]().

Sources: [.github/workflows/mirror-main-branch.yaml:1-20](), [.github/workflows/bump-repo-versions-autoware.yaml:1-36](), [.github/workflows/backport.yaml:1-60](), [.github/workflows/dco.yaml:1-22](), [.github/sync-files.yaml:1-35]()

---

# Page: Contributing to Autoware

# Contributing to Autoware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/simple-issue.yaml](.github/ISSUE_TEMPLATE/simple-issue.yaml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DISCLAIMER.md](DISCLAIMER.md)
- [NOTICE](NOTICE)

</details>



This page provides an overview of the contribution process for the Autoware project, including the quality gates that contributions must pass and the automated tools that enforce code standards. It covers the general workflow from initial contribution to merge, and explains the tooling infrastructure that maintains code quality across all Autoware repositories.

For detailed information about the pull request process and automated checks, see [Pull Request Workflow](#5.1). For specifics on code formatting, linting tools, and pre-commit hook configuration, see [Code Style and Pre-commit Hooks](#5.2).

## Contribution Process Overview

Autoware follows an open contribution model. Any developer can contribute by commenting on existing issues, opening new issues, or submitting pull requests to any Autoware repository. The project maintains code quality through automated validation and community-led reviews.

The primary repositories accepting contributions include:
- `autowarefoundation/autoware_core` - Stable, production-ready packages.
- `autowarefoundation/autoware_universe` - Experimental and research packages.
- `autowarefoundation/autoware_launch` - Launch configurations and parameters.
- `autowarefoundation/autoware` - Meta-repository and workspace configuration.

Before starting work on significant changes, contributors are encouraged to search existing issues to avoid duplication [[.github/ISSUE_TEMPLATE/simple-issue.yaml:11-12]()] and use the Q&A discussion forum to validate technical approaches.

Sources: [.github/ISSUE_TEMPLATE/simple-issue.yaml:1-20]()

## Contribution Workflow

```mermaid
graph TB
    DEV["Developer<br/>Fork Repository"]
    ISSUE["Create/Comment<br/>on Issue"]
    QA["Q&A Discussion<br/>(Optional)"]
    LOCAL["Local Development<br/>Pre-commit Hooks"]
    PR["Open Pull Request<br/>(PR Template)"]
    
    subgraph "Automated Quality Gates"
        PRECOMMIT_CI["pre-commit.ci<br/>Auto-fix"]
        SEMANTIC["Semantic PR Title<br/>Validation"]
        SPELL_DIFF["Differential Spell<br/>Check"]
        BUILD["Docker Build<br/>amd64 + arm64"]
        HEALTH["Health Check<br/>Validation"]
    end
    
    REVIEW["Code Review<br/>(CODEOWNERS)"]
    MERGE["Merge to main"]
    
    subgraph "Post-merge Workflows"
        REGISTRY["Push to<br/>ghcr.io"]
        SCENARIO["Scenario<br/>Tests"]
    end
    
    DEV --> ISSUE
    DEV --> QA
    ISSUE --> LOCAL
    QA --> LOCAL
    LOCAL --> PR
    
    PR --> PRECOMMIT_CI
    PR --> SEMANTIC
    PR --> SPELL_DIFF
    PR --> BUILD
    PR --> HEALTH
    
    PRECOMMIT_CI --> REVIEW
    SEMANTIC --> REVIEW
    SPELL_DIFF --> REVIEW
    BUILD --> REVIEW
    HEALTH --> REVIEW
    
    REVIEW --> MERGE
    MERGE --> REGISTRY
    MERGE --> SCENARIO
```

**Contribution Workflow and Quality Gates**

This diagram shows the path from development to merge. Contributors interact with GitHub Issues and Discussions before creating pull requests using the standard template [[.github/pull_request_template.md:1-4]()]. All PRs trigger automated quality gates. Human review is guided by the `CODEOWNERS` file, which assigns specific maintainers to components like `docker/`, `ansible/`, and `.github/` workflows [[.github/CODEOWNERS:1-7]()].

Sources: [.github/pull_request_template.md:1-4](), [.github/CODEOWNERS:1-7](), [.github/ISSUE_TEMPLATE/simple-issue.yaml:1-20]()

## Community Standards and Legal

Contributors must adhere to the **Contributor Covenant Code of Conduct**, which pledges a harassment-free experience and outlines standards for positive behavior, such as demonstrating empathy and accepting constructive feedback [[CODE_OF_CONDUCT.md:1-27]()]. Unacceptable behaviors, including trolling or harassment, are subject to enforcement actions ranging from warnings to permanent bans [[CODE_OF_CONDUCT.md:28-113]()].

All contributions are provided under the **Apache License 2.0** [[DISCLAIMER.md:3-7]()]. By contributing, users acknowledge the project disclaimer, which states that the Autoware Foundation makes no warranties regarding fitness for purpose or non-infringement [[DISCLAIMER.md:9-21]()].

Sources: [CODE_OF_CONDUCT.md:1-133](), [DISCLAIMER.md:1-47](), [NOTICE:1-9]()

## Automated Quality Enforcement

Autoware enforces code quality through multiple layers of automated checks. These checks execute both locally (via pre-commit hooks) and remotely (via GitHub Actions).

### Quality Gate Categories

| Category | Tools | Trigger | Auto-fix |
|----------|-------|---------|----------|
| **File Format Validation** | `check-json`, `check-yaml`, `check-xml` | Local + CI | No |
| **Security Checks** | `detect-private-key` | Local + CI | No |
| **Code Formatting** | `prettier`, `black`, `clang-format` | Local + CI | Yes |
| **Code Linting** | `flake8-ros`, `cpplint`, `shellcheck` | Local + CI | No |
| **ROS-Specific** | `ros-include-guard`, `sort-package-xml` | Local + CI | Partial |
| **Container Quality** | `hadolint` | Local + CI | No |

For details on configuring these tools, see [Code Style and Pre-commit Hooks](#5.2).

## Language-Specific Tooling Overview

### Python and C++ Quality
Python files are validated using `black` for formatting and `flake8-ros` for ROS-specific linting. C++ and CUDA files use `clang-format` to maintain consistent style and `cpplint` to validate compliance with the Google C++ Style Guide.

### ROS Package Validation
Specialized hooks ensure that ROS `package.xml` files are correctly sorted and that C++ header guards follow project conventions. These tools help maintain the modular architecture required for a large-scale ROS 2 system.

## Getting Started with Contributions

### Initial Setup
1. Fork the target repository.
2. Clone your fork locally.
3. Install pre-commit hooks to ensure local validation before pushing code.
4. Review the `CONTRIBUTING.md` file in the repository root for the latest links to documentation [[CONTRIBUTING.md:1-4]()].

### Submitting Pull Requests
1. Create a feature branch.
2. Use the provided PR template to describe changes and testing procedures [[.github/pull_request_template.md:1-4]()].
3. Monitor automated checks. If formatting issues are found, the `pre-commit.ci` service may automatically push fixes to your branch.
4. Address feedback from the assigned `CODEOWNERS` [[.github/CODEOWNERS:1-7]()].

Sources: [CONTRIBUTING.md:1-4](), [.github/pull_request_template.md:1-4](), [.github/CODEOWNERS:1-7]()

---

# Page: Pull Request Workflow

# Pull Request Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/DISCUSSION_TEMPLATE/general.yaml](.github/DISCUSSION_TEMPLATE/general.yaml)
- [.github/ISSUE_TEMPLATE/bug.yaml](.github/ISSUE_TEMPLATE/bug.yaml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/simple-issue.yaml](.github/ISSUE_TEMPLATE/simple-issue.yaml)
- [.github/ISSUE_TEMPLATE/task.yaml](.github/ISSUE_TEMPLATE/task.yaml)
- [.github/dependabot.yaml](.github/dependabot.yaml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/stale.yml](.github/stale.yml)
- [.github/workflows/backport.yaml](.github/workflows/backport.yaml)
- [.github/workflows/dco.yaml](.github/workflows/dco.yaml)
- [CPPLINT.cfg](CPPLINT.cfg)

</details>



This document describes the process for submitting, reviewing, and merging Pull Requests (PRs) in the Autoware repository. It covers the standard contributor workflow, automation processes, quality gates, and the integration of the Q&A discussion forum.

## Overview of the Pull Request Process

Pull Requests are the primary method for contributing changes to Autoware. The workflow is designed to ensure code quality, maintain project standards, and facilitate effective collaboration through a series of automated and manual gates.

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Create Branch"]
    B --> C["Make Changes & Sign-off"]
    C --> D["Create Pull Request"]
    D --> E["Automated Quality Gates"]
    E --> F["Maintainer Review"]
    F --> G["Address Feedback"]
    G -->|"Changes Needed"| F
    F -->|"Approved"| H["Merge PR"]
    
    subgraph "Quality Gates (Code Entities)"
        E1["dco-check"]
        E2["pre-commit hooks"]
        E3["GitHub Actions CI"]
    end
    
    D -.-> E1
    D -.-> E2
    D -.-> E3
```

Sources: [.github/workflows/dco.yaml:1-22](), [.github/pull_request_template.md:1-4]()

## Pre-PR Coordination

Before opening a PR, contributors are encouraged to coordinate via GitHub Issues or Discussions to ensure the proposed change aligns with the project roadmap.

### Discussion Forum and Issue Templates
Autoware uses structured templates to categorize contributions:
*   **Q&A/Questions**: Handled via GitHub Discussions to keep the issue tracker focused on actionable tasks [[.github/ISSUE_TEMPLATE/config.yml:7-9]()]
*   **Feature Requests/Ideas**: Also directed to Discussions for community feedback [[.github/ISSUE_TEMPLATE/config.yml:11-17]()]
*   **Bug Reports**: Require version information (OS, ROS 2, Autoware) and reproduction steps [[.github/ISSUE_TEMPLATE/bug.yaml:54-62]()]
*   **Tasks**: Used for planned work agreed upon with maintainers [[.github/ISSUE_TEMPLATE/task.yaml:17-18]()]

Sources: [.github/ISSUE_TEMPLATE/config.yml:5-18](), [.github/ISSUE_TEMPLATE/bug.yaml:5-76](), [.github/ISSUE_TEMPLATE/task.yaml:5-47](), [.github/DISCUSSION_TEMPLATE/general.yaml:1-14]()

## Creating a Pull Request

### PR Template and Requirements
When creating a PR, the `pull_request_template.md` must be completed. This includes a description of changes and a mandatory section on how the PR was tested [[.github/pull_request_template.md:1-4]()].

### Developer Certificate of Origin (DCO)
Every commit must be signed off to certify that the contributor has the right to submit the code. The `dco-check` tool validates this in the CI pipeline [[.github/workflows/dco.yaml:20-21]()].

```mermaid
flowchart LR
    subgraph "DCO Verification Logic"
        Check["dco-check --exclude-pattern 'pre-commit-ci'"]
    end
    Commit["git commit -s"] --> Check
    Check -->|"Success"| Pass["CI Status: Success"]
    Check -->|"Failure"| Fail["CI Status: Failure"]
```

Sources: [.github/workflows/dco.yaml:16-22]()

## Automated Quality Gates

The repository employs several automated workflows to maintain code health:

| Workflow | Purpose | Trigger |
| :--- | :--- | :--- |
| `dco.yaml` | Validates DCO sign-offs on all commits | `pull_request` [[.github/workflows/dco.yaml:4]()] |
| `backport.yaml` | Automatically creates backport PRs when a 'backport' label is applied to a merged PR | `pull_request_target` [[.github/workflows/backport.yaml:7-10]()] |
| `stale.yml` | Marks inactive PRs with `status:stale` | Scheduled [[.github/stale.yml:11]()] |
| `dependabot.yaml` | Updates GitHub Action versions monthly | Scheduled [[.github/dependabot.yaml:10-11]()] |

### Code Style (CPPLINT)
C++ code is validated against specific rules defined in `CPPLINT.cfg`. This includes a line length limit of 100 characters and specific filters to allow C++17 features like `<filesystem>` [[CPPLINT.cfg:7-10]()].

Sources: [.github/workflows/dco.yaml:1-22](), [.github/workflows/backport.yaml:12-25](), [CPPLINT.cfg:6-20]()

## Review and Maintenance

### Ownership and Reviewers
Reviewers are automatically assigned based on the `CODEOWNERS` file. Specific paths like `.devcontainer/`, `ansible/`, and `docker/` have designated experts to ensure infrastructure changes are vetted [[.github/CODEOWNERS:3-6]()].

### Post-Merge: Backporting
The `backport` workflow simplifies maintaining multiple ROS distributions. When a PR is merged and has the `backport` label, the `tibdex/backport` action creates a new PR for the target branch and requests a review from the original author [[.github/workflows/backport.yaml:34-59]()].

```mermaid
sequenceDiagram
    participant PR as Original PR (Merged)
    participant Action as backport.yaml
    participant Bot as tibdex/backport
    participant Author as Original Author

    PR->>Action: Labeled 'backport'
    Action->>Bot: Generate Token & Trigger
    Bot->>PR: Extract PR Numbers
    Bot->>Author: gh pr edit --add-reviewer
```

Sources: [.github/workflows/backport.yaml:13-60](), [.github/CODEOWNERS:1-7]()

## Summary of PR Flow
1.  **Coordinate**: Use Discussions for questions/ideas and Issues for bugs/tasks.
2.  **Develop**: Implement changes, ensuring `git commit -s` is used for DCO compliance.
3.  **Validate**: Ensure local linting (via `CPPLINT.cfg`) and tests pass.
4.  **Submit**: Fill out the PR template.
5.  **Iterate**: Address feedback from `CODEOWNERS`.
6.  **Maintain**: Use the `backport` label if the fix is required in older ROS distributions.

---

# Page: Code Style and Pre-commit Hooks

# Code Style and Pre-commit Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ansible-lint](.ansible-lint)
- [.clang-format](.clang-format)
- [.clang-tidy](.clang-tidy)
- [.clang-tidy-ci](.clang-tidy-ci)
- [.github/workflows/github-release.yaml](.github/workflows/github-release.yaml)
- [.github/workflows/pre-commit-ansible.yaml](.github/workflows/pre-commit-ansible.yaml)
- [.hadolint.yaml](.hadolint.yaml)
- [.markdown-link-check.json](.markdown-link-check.json)
- [.markdownlint.yaml](.markdownlint.yaml)
- [.pre-commit-config-ansible.yaml](.pre-commit-config-ansible.yaml)
- [.pre-commit-config-optional.yaml](.pre-commit-config-optional.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.prettierignore](.prettierignore)
- [.prettierrc.yaml](.prettierrc.yaml)
- [.shellcheckrc](.shellcheckrc)
- [.yamllint.yaml](.yamllint.yaml)
- [setup.cfg](setup.cfg)

</details>



## Purpose and Scope

This page documents the code quality enforcement system used in the Autoware repository, specifically the pre-commit hook framework and associated configuration. Pre-commit hooks automatically validate and format code before commits are made, ensuring consistent style and catching common errors. This system is a critical quality gate that all contributions must pass before being merged.

For information about the broader PR workflow and quality gates, see [Pull Request Workflow](#5.1).

**Sources:** [.pre-commit-config.yaml:1-116]()

---

## Pre-commit Framework Overview

Autoware uses the [pre-commit](https://pre-commit.com/) framework, which manages and executes a collection of Git hooks. The framework provides:

- **Automatic hook installation**: Hooks are installed into the Git repository's `.git/hooks/` directory.
- **Dependency management**: Each hook's dependencies are automatically installed in isolated environments.
- **Selective execution**: Hooks only run on files that match their configured patterns.
- **CI integration**: The same hooks run locally and in GitHub Actions via [pre-commit.ci](https://pre-commit.ci/).

The framework is configured through several YAML files:
- `.pre-commit-config.yaml`: Mandatory hooks that run on all commits.
- `.pre-commit-config-ansible.yaml`: Specific hooks for Ansible playbooks and roles.
- `.pre-commit-config-optional.yaml`: Optional hooks for additional validation (e.g., link checking).

**Sources:** [.pre-commit-config.yaml:1-11](), [.pre-commit-config-ansible.yaml:1-14](), [.pre-commit-config-optional.yaml:1-11]()

---

## Hook Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Files"
        MAIN["`.pre-commit-config.yaml`<br/>Mandatory hooks"]
        ANSIBLE_CFG["`.pre-commit-config-ansible.yaml`<br/>Ansible hooks"]
        OPTIONAL["`.pre-commit-config-optional.yaml`<br/>Optional hooks"]
    end
    
    subgraph "Supporting Configurations"
        MDLINT["`.markdownlint.yaml`<br/>Markdown rules"]
        MDLINK["`.markdown-link-check.json`<br/>Link check config"]
        YAMLLINT["`.yamllint.yaml`<br/>YAML rules"]
        ANS_LINT["`.ansible-lint`<br/>Ansible rules"]
    end
    
    subgraph "Execution Contexts"
        LOCAL["Local Development<br/>`pre-commit run`"]
        CI_PRE["GitHub Actions<br/>pre-commit.ci"]
        CI_ANS["GHA Workflow<br/>pre-commit-ansible.yaml"]
    end
    
    MAIN --> LOCAL
    MAIN --> CI_PRE
    ANSIBLE_CFG --> CI_ANS
    OPTIONAL --> LOCAL
    
    MDLINT -.->|used by| MAIN
    MDLINK -.->|used by| OPTIONAL
    YAMLLINT -.->|used by| MAIN
    ANS_LINT -.->|used by| ANSIBLE_CFG
```

**Pre-commit.ci Configuration**

The configuration files include settings for the pre-commit.ci service to automate style fixes:

| Setting | Value | Purpose |
|---------|-------|---------|
| `autofix_commit_msg` | `"style(pre-commit): autofix"` | Commit message format for automatic fixes [.pre-commit-config.yaml:7]() |
| `autoupdate_schedule` | `quarterly` | Frequency of dependency version updates [.pre-commit-config.yaml:8]() |
| `autoupdate_commit_msg` | `"ci(pre-commit): quarterly autoupdate"` | Commit message for dependency updates [.pre-commit-config.yaml:9]() |

**Sources:** [.pre-commit-config.yaml:5-10](), [.pre-commit-config-ansible.yaml:1-14](), [.pre-commit-config-optional.yaml:5-10]()

---

## Mandatory Hooks

### General File Checks

The `pre-commit-hooks` repository provides fundamental file validation:

```mermaid
graph TB
    HOOKS["pre-commit/pre-commit-hooks@v6.0.0"]
    
    HOOKS --> JSON["check-json<br/>Validate JSON syntax"]
    HOOKS --> MERGE["check-merge-conflict<br/>Detect merge markers"]
    HOOKS --> TOML["check-toml<br/>Validate TOML syntax"]
    HOOKS --> XML["check-xml<br/>Validate XML syntax"]
    HOOKS --> YAML["check-yaml<br/>Validate YAML syntax<br/>--unsafe flag"]
    HOOKS --> KEY["detect-private-key<br/>Find exposed secrets"]
    HOOKS --> EOF["end-of-file-fixer<br/>Ensure newline at EOF"]
    HOOKS --> LINE["mixed-line-ending<br/>Normalize line endings"]
    HOOKS --> TRAIL["trailing-whitespace<br/>Remove trailing spaces"]
```

**Notable Configuration:**
- `check-yaml` uses the `--unsafe` flag to allow custom YAML tags common in ROS [.pre-commit-config.yaml:20]().
- `trailing-whitespace` preserves intentional double-space line breaks in Markdown using `--markdown-linebreak-ext=md` [.pre-commit-config.yaml:25]().

**Sources:** [.pre-commit-config.yaml:12-26]()

---

### Markdown and Documentation

Two complementary tools enforce documentation standards:

| Tool | Purpose | Repository | Version | Configuration |
|------|---------|------------|---------|---------------|
| `markdownlint` | Style and consistency rules | igorshubovych/markdownlint-cli | v0.47.0 | `.markdownlint.yaml` |
| `prettier` | Formatting and beautification | pre-commit/mirrors-prettier | v4.0.0-alpha.8 | Built-in defaults |

**markdownlint Rules Configuration:**
The `.markdownlint.yaml` file disables or modifies rules to suit Autoware's documentation needs:
- `MD013` (Line length): Disabled to allow long code blocks and tables [.markdownlint.yaml:7]().
- `MD024` (Duplicate headers): Restricted to `siblings_only` [.markdownlint.yaml:8-9]().
- `MD033` (Inline HTML): Disabled to allow HTML tags for complex layouts [.markdownlint.yaml:12]().

**Sources:** [.pre-commit-config.yaml:27-37](), [.markdownlint.yaml:1-18]()

---

### YAML and Ansible Linting

#### yamllint
`yamllint` provides advanced YAML validation beyond basic syntax checks. Its configuration in `.yamllint.yaml` ignores `*.param.yaml` files [.yamllint.yaml:8]() and delegates line-length enforcement to Prettier [.yamllint.yaml:20]().

#### ansible-lint
For repository maintenance and setup scripts, `ansible-lint` is executed via `.pre-commit-config-ansible.yaml` [.pre-commit-config-ansible.yaml:9](). It is configured via `.ansible-lint` to skip certain rules like `galaxy` and `package-latest` [.ansible-lint:1-3]().

**Sources:** [.pre-commit-config.yaml:39-43](), [.pre-commit-config-ansible.yaml:1-14](), [.ansible-lint:1-7](), [.yamllint.yaml:1-27]()

---

### ROS-Specific Checks

Autoware uses specialized hooks for the ROS 2 ecosystem:

| Hook ID | Source Repo | Purpose |
|---------|-------------|---------|
| `check-package-depends` | `autoware-guideline-check` | Validates `package.xml` dependencies [.pre-commit-config.yaml:47]() |
| `flake8-ros` | `pre-commit-hooks-ros` | ROS-aware Python linting [.pre-commit-config.yaml:52]() |
| `prettier-launch-xml` | `pre-commit-hooks-ros` | Formats ROS 2 XML launch files [.pre-commit-config.yaml:54]() |
| `ros-include-guard` | `pre-commit-hooks-ros` | Enforces ROS header guard naming [.pre-commit-config.yaml:56]() |
| `sort-package-xml` | `pre-commit-hooks-ros` | Alphabetically sorts package dependencies [.pre-commit-config.yaml:57]() |

**Sources:** [.pre-commit-config.yaml:44-58]()

---

### Language-Specific Formatting Pipeline

#### Python
Python code is processed by `isort` for import sorting [.pre-commit-config.yaml:73]() and `black` for formatting [.pre-commit-config.yaml:79](). Both are configured for a **100-character** line length [.pre-commit-config.yaml:74, 80]().

#### C++ / CUDA
`clang-format` handles C++, C, and CUDA files [.pre-commit-config.yaml:85-86](). It is guided by the `.clang-format` file, which is based on the **Google** style [.clang-format:7]() with specific overrides:
- `ColumnLimit: 100` [.clang-format:18]()
- `PointerAlignment: Middle` [.clang-format:22]()
- `BreakBeforeBraces: Custom` with `AfterFunction: true` [.clang-format:14, 17]()

#### Shell Scripts
`shellcheck` performs static analysis [.pre-commit-config.yaml:62](), while `shfmt` enforces a 4-space indentation style [.pre-commit-config.yaml:68]().

**Sources:** [.pre-commit-config.yaml:59-93](), [.clang-format:1-52]()

---

### Static Analysis (C++)

In addition to pre-commit formatters, Autoware uses `clang-tidy` for deep static analysis.

- **`.clang-tidy`**: Contains the full set of checks, including `bugprone-*`, `modernize-*`, and `performance-*` [.clang-tidy:5-165](). Many checks are promoted to errors via `WarningsAsErrors` [.clang-tidy:167-205]().
- **`.clang-tidy-ci`**: A optimized subset of checks used in CI environments to focus on high-impact bugs [.clang-tidy-ci:1-14]().

**Sources:** [.clang-tidy:1-207](), [.clang-tidy-ci:1-22]()

---

## Optional Hooks

The `.pre-commit-config-optional.yaml` file contains hooks that are computationally expensive or require network access:

```yaml
- repo: https://github.com/tcort/markdown-link-check
  rev: v3.14.2
  hooks:
    - id: markdown-link-check
      args: [--quiet, --config=.markdown-link-check.json]
```

### markdown-link-check
Validates that all hyperlinks in Markdown files are accessible. The configuration in `.markdown-link-check.json` ignores `localhost` and specific GitHub URLs [.markdown-link-check.json:3-13]().

**Sources:** [.pre-commit-config-optional.yaml:12-17](), [.markdown-link-check.json:1-17]()

---

## Hook Execution Flow

```mermaid
graph LR
    subgraph "Local Workspace"
        FILE["Source Code"] --> PC_RUN["`pre-commit run`"]
    end
    
    subgraph "CI Pipelines"
        PR["Pull Request"] --> PC_CI["pre-commit.ci"]
        PR --> ANS_GHA["pre-commit-ansible.yaml"]
    end
    
    PC_RUN --> LINT_RES["Linting Results"]
    PC_CI --> AUTOFIX["Autofix Commits"]
    ANS_GHA --> ANS_RES["Ansible Lint Status"]
    
    subgraph "Code Entities"
        LINT_RES --> CLANG_FMT["clang-format"]
        LINT_RES --> BLACK_PY["black"]
        ANS_RES --> ANS_LINT_TOOL["ansible-lint"]
    end
```

### Manual Execution
To run all mandatory hooks on the entire codebase:
```bash
pre-commit run --all-files
```

To run Ansible-specific checks:
```bash
pre-commit run --config .pre-commit-config-ansible.yaml --all-files
```

**Sources:** [.pre-commit-config.yaml:1-11](), [.github/workflows/pre-commit-ansible.yaml:35-39]()

---

## CI Integration for Ansible

While most hooks are handled by `pre-commit.ci`, Ansible linting is handled by a dedicated GitHub Action workflow `.github/workflows/pre-commit-ansible.yaml` [.github/workflows/pre-commit-ansible.yaml:5]().

This workflow:
1. Sets up Python 3.14 [.github/workflows/pre-commit-ansible.yaml:24]().
2. Installs Ansible Galaxy dependencies [.github/workflows/pre-commit-ansible.yaml:31-33]().
3. Executes pre-commit using the Ansible-specific configuration [.github/workflows/pre-commit-ansible.yaml:38]().

**Sources:** [.github/workflows/pre-commit-ansible.yaml:1-39]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/github-release.yaml](.github/workflows/github-release.yaml)
- [.markdown-link-check.json](.markdown-link-check.json)
- [.pre-commit-config-optional.yaml](.pre-commit-config-optional.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.webauto-ci.yaml](.webauto-ci.yaml)
- [ansible/playbooks/docker.yaml](ansible/playbooks/docker.yaml)
- [ansible/playbooks/install_docker.yaml](ansible/playbooks/install_docker.yaml)
- [ansible/roles/agnocast/README.md](ansible/roles/agnocast/README.md)
- [ansible/roles/agnocast/defaults/main.yaml](ansible/roles/agnocast/defaults/main.yaml)
- [ansible/roles/agnocast/meta/main.yaml](ansible/roles/agnocast/meta/main.yaml)
- [ansible/roles/agnocast/tasks/main.yaml](ansible/roles/agnocast/tasks/main.yaml)
- [ansible/roles/artifacts/README.md](ansible/roles/artifacts/README.md)
- [ansible/roles/artifacts/tasks/main.yaml](ansible/roles/artifacts/tasks/main.yaml)
- [ansible/roles/cuda/README.md](ansible/roles/cuda/README.md)
- [ansible/roles/dev_tools/README.md](ansible/roles/dev_tools/README.md)
- [ansible/roles/tensorrt/README.md](ansible/roles/tensorrt/README.md)
- [ansible/roles/tensorrt/tasks/main.yaml](ansible/roles/tensorrt/tasks/main.yaml)
- [docker/README.md](docker/README.md)
- [docker/docker-bake.hcl](docker/docker-bake.hcl)
- [repositories/autoware-nightly.repos](repositories/autoware-nightly.repos)
- [repositories/autoware.repos](repositories/autoware.repos)
- [repositories/tools.repos](repositories/tools.repos)
- [setup-dev-env.sh](setup-dev-env.sh)
- [src/README.md](src/README.md)

</details>



This page provides definitions for codebase-specific terms, jargon, and architectural concepts used within the Autoware repository. It serves as a technical reference for onboarding engineers to navigate the system's modular structure and specialized tooling.

## Core Architectural Terms

### Autoware Core
The foundational layer of the Autoware system. It contains stable, high-maturity packages that define the primary interfaces and utilities used across the entire stack.
*   **Repository Pointer:** `core/autoware_core` [repositories/autoware.repos:27-30]()
*   **Key Messages:** `autoware_msgs` [repositories/autoware.repos:3-6]() and `autoware_adapi_msgs` [repositories/autoware.repos:7-10]().

### Autoware Universe
The extended functional layer containing the majority of Autoware's features, including perception, planning, and localization algorithms. It is designed to be modular, allowing for experimental or specialized components.
*   **Repository Pointer:** `universe/autoware_universe` [repositories/autoware.repos:45-48]()
*   **External Dependencies:** Includes various third-party and Tier IV extensions like `tier4_autoware_msgs` [repositories/autoware.repos:49-52]().

### Meta-Repository
The main `autowarefoundation/autoware` repository functions as a meta-repository. It does not contain the source code of the modules directly but uses `.repos` files to manage a collection of sub-repositories.
*   **Implementation:** Managed via `vcstool`.
*   **Definition Files:** `repositories/autoware.repos` [repositories/autoware.repos:1-139]() and `repositories/autoware-nightly.repos` [repositories/autoware-nightly.repos:1-42]().

---

## Infrastructure and Tooling

### Agnocast
A specialized middleware component used for high-performance data transport, often involving zero-copy operations or specific kernel-level optimizations.
*   **Implementation:** Includes a kernel module (`agnocast-kmod`) and a heap hook (`agnocast-heaphook`).
*   **Ansible Role:** `ansible/roles/agnocast` [ansible/roles/agnocast/tasks/main.yaml:1-200]()
*   **Source:** `middleware/external/agnocast` [repositories/autoware.repos:135-138]()

### Artifacts
Pre-trained Machine Learning models and large binary resources required for perception and localization tasks. These are downloaded during setup to avoid bloating source repositories.
*   **Storage:** Hosted on AWS S3 and Web.Auto.
*   **Management:** Handled by the `artifacts` Ansible role [ansible/roles/artifacts/tasks/main.yaml:1-75]().
*   **Examples:** `bevfusion` ONNX models [ansible/roles/artifacts/tasks/main.yaml:28-51]() and `yabloc` resources [ansible/roles/artifacts/tasks/main.yaml:8-15]().

### setup-dev-env.sh
The primary entry point for configuring a local development environment. It orchestrates Ansible playbooks to install ROS, CUDA, and other dependencies.
*   **Script Path:** `setup-dev-env.sh` [setup-dev-env.sh:1-209]()
*   **Key Options:** `--no-nvidia` [setup-dev-env.sh:55-58](), `--ros-distro` [setup-dev-env.sh:80-83](), and `--download-artifacts` [setup-dev-env.sh:72-75]().

---

## Docker Image Hierarchy

The Autoware Docker infrastructure uses a multi-stage build process to separate development environments from slim runtime images.

### Image Relationship Diagram
This diagram maps the natural language descriptions of images to their internal build targets defined in `docker/docker-bake.hcl`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        BaseImg["Base Image"]
        CoreDev["Core Development"]
        UniDev["Universe Development"]
        UniCUDA["Universe CUDA Runtime"]
    end

    subgraph "Code Entity Space (docker-bake.hcl)"
        target_base["target 'base'"]
        target_core_devel["target 'core-devel'"]
        target_universe_devel["target 'universe-devel'"]
        target_universe_cuda["target 'universe-cuda'"]
    end

    BaseImg -.-> target_base
    CoreDev -.-> target_core_devel
    UniDev -.-> target_universe_devel
    UniCUDA -.-> target_universe_cuda

    target_base --> target_core_devel
    target_core_devel --> target_universe_devel
    target_universe_devel --> target_universe_cuda
```
*Sources: [docker/README.md:5-27](), [docker/docker-bake.hcl:49-55]()*

### Key Docker Targets
| Target Name | Description | Code Reference |
| :--- | :--- | :--- |
| `base` | ROS base, Ansible, and system-level utilities. | [docker/docker-bake.hcl:77-84]() |
| `core-devel` | Contains compiled Autoware Core packages and headers. | [docker/docker-bake.hcl:99-110]() |
| `universe-devel-cuda` | Full development environment with CUDA/TensorRT support. | [docker/docker-bake.hcl:202-206]() |
| `universe-cuda` | Slim runtime image for deployment on GPU-enabled hardware. | [docker/docker-bake.hcl:208-212]() |

---

## Domain Concepts

### Lanelet2 Extension
An extension of the Lanelet2 library tailored for Autoware's specific map handling requirements, such as traffic light associations and lane connectivity.
*   **Repository:** `core/autoware_lanelet2_extension` [repositories/autoware.repos:23-26]()

### ADAPI (Autonomous Driving API)
A standardized interface for external applications (like HMIs or remote operators) to interact with the Autoware system.
*   **Messages:** `core/autoware_adapi_msgs` [repositories/autoware.repos:7-10]()

---

## Quality Control Concepts

### Pre-commit Hooks
Automated checks that run before every commit to ensure code quality and style consistency.
*   **Configuration:** `.pre-commit-config.yaml` [pre-commit-config.yaml:1-122]()
*   **Key Hooks:** `clang-format` for C++ [pre-commit-config.yaml:82-87](), `black` for Python [pre-commit-config.yaml:76-81](), and `shellcheck` [pre-commit-config.yaml:59-63]().

### Data Flow: Environment Setup to Build
The following diagram illustrates how setup scripts and Ansible roles translate user intent into the filesystem state required for building Autoware.

```mermaid
flowchart LR
    User(["User Input"]) --> Script["setup-dev-env.sh"]
    Script --> Ansible["Ansible Playbook: autoware.dev_env.universe"]
    
    subgraph "Ansible Roles (ansible/roles/)"
        RoleCUDA["cuda"]
        RoleTRT["tensorrt"]
        RoleArt["artifacts"]
    end

    Ansible --> RoleCUDA
    Ansible --> RoleTRT
    Ansible --> RoleArt

    RoleCUDA --> FS_CUDA["/usr/local/cuda"]
    RoleTRT --> FS_TRT["TensorRT Libs"]
    RoleArt --> FS_Data["~/autoware_data/"]

    FS_CUDA --> Build["colcon build"]
    FS_TRT --> Build
    FS_Data --> Runtime["Autoware Runtime"]
```
*Sources: [setup-dev-env.sh:91-96](), [ansible/roles/cuda/README.md:31-55](), [ansible/roles/artifacts/tasks/main.yaml:2-6]()*

---

## Abbreviations Table

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **VCS** | Version Control System | Usually refers to `vcstool` used to manage `.repos` files. |
| **GHCR** | GitHub Container Registry | Where Autoware Docker images are hosted [docker/README.md:46-48](). |
| **PPA** | Personal Package Archive | Used for distributing Agnocast and other TIER IV software [ansible/roles/agnocast/tasks/main.yaml:1-3](). |
| **DKMS** | Dynamic Kernel Module Support | Used to manage the `agnocast-kmod` installation [ansible/roles/agnocast/tasks/main.yaml:176-181](). |
| **HCL** | HashiCorp Configuration Language | Used for Docker Bake configurations [docker/docker-bake.hcl:1-40](). |

---
**Sources:**
*   [repositories/autoware.repos:1-139]()
*   [setup-dev-env.sh:1-209]()
*   [docker/README.md:1-80]()
*   [docker/docker-bake.hcl:1-212]()
*   [ansible/roles/artifacts/tasks/main.yaml:1-75]()
*   [ansible/roles/agnocast/tasks/main.yaml:1-200]()
*   [ansible/roles/cuda/README.md:1-104]()
*   [.pre-commit-config.yaml:1-122]()