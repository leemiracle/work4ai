<!-- source: DeepWiki mcp.deepwiki.com · repo autowarefoundation/autoware · page 1 Overview · fetched 2026-11-19 -->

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

