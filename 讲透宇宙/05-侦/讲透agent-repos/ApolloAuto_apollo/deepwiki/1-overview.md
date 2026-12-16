<!-- source: DeepWiki mcp.deepwiki.com · repo ApolloAuto/apollo · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RELEASE.md](RELEASE.md)
- [collect_pre.sh](collect_pre.sh)
- [docs/01_Installation Instructions/apollo_software_installation_guide_package_method.md](docs/01_Installation Instructions/apollo_software_installation_guide_package_method.md)
- [docs/02_Quick Start/apollo_8_0_quick_start.md](docs/02_Quick Start/apollo_8_0_quick_start.md)
- [docs/02_Quick Start/demo_guide/images/Apollo_8_0.png](docs/02_Quick Start/demo_guide/images/Apollo_8_0.png)
- [docs/02_Quick Start/demo_guide/images/Apollo_Roadmap_8_0.png](docs/02_Quick Start/demo_guide/images/Apollo_Roadmap_8_0.png)
- [docs/03_Package Management/apollo_buildtool.md](docs/03_Package Management/apollo_buildtool.md)
- [docs/03_Package Management/apollo_env_manager.md](docs/03_Package Management/apollo_env_manager.md)
- [docs/03_Package Management/introduction_to_package_of_apollo.md](docs/03_Package Management/introduction_to_package_of_apollo.md)
- [docs/03_Package Management/launch_and_run_apollo_package_method.md](docs/03_Package Management/launch_and_run_apollo_package_method.md)
- [docs/README.md](docs/README.md)

</details>



## Purpose and Scope

Apollo is a comprehensive open-source autonomous driving platform that provides a complete development, testing, and deployment framework for autonomous vehicles. This document provides an architectural overview of the entire Apollo system, covering its core components, development workflows, and system organization.

The platform accelerates autonomous vehicle development through a modular, package-based architecture that enables developers to work on specific components while leveraging a robust foundation of proven algorithms and infrastructure.

For specific subsystem details:
- Build system and development environment setup: see [Build and Development Environment](#2)
- Real-time framework and communication: see [Core Runtime Framework (Cyber RT)](#3)  
- Individual autonomous driving modules: see [Prediction System](#4), [Planning System](#5), [Control System](#6)
- Visualization and debugging tools: see [Dreamview Visualization System](#7)

## System Architecture Overview

Apollo employs a layered architecture with clear separation between development infrastructure, runtime framework, and autonomous driving algorithms.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Development Infrastructure"
        DOCKER["Docker Environment<br/>dev_start.sh<br/>Container Management"]
        APOLLO_SH["Apollo Orchestration<br/>apollo.sh<br/>Build & Runtime Control"]
        BAZEL["Bazel Build System<br/>WORKSPACE<br/>Cross-platform Compilation"]
        PACKAGE["Package Management<br/>cyberfile.xml<br/>Modular Dependencies"]
    end
    
    subgraph "Runtime Framework"
        CYBER["CyberRT Framework<br/>Real-time Communication<br/>Task Scheduling"]
        MONITOR["Monitor Module<br/>System Health<br/>Resource Tracking"]
    end
    
    subgraph "Autonomous Driving Stack"
        PERCEPTION["Perception Module<br/>Sensor Processing<br/>Environment Detection"]
        PREDICTION["Prediction Module<br/>Behavior Forecasting<br/>Trajectory Estimation"]
        PLANNING["Planning Module<br/>Path Generation<br/>Decision Making"]
        CONTROL["Control Module<br/>Vehicle Actuation<br/>Feedback Control"]
        LOCALIZATION["Localization Module<br/>Position Estimation<br/>Map Alignment"]
    end
    
    subgraph "User Interface & Tools"
        DREAMVIEW["Dreamview<br/>Visualization & Debugging<br/>Web-based Interface"]
        HMI["HMI System<br/>Human-Machine Interface<br/>System Control"]
    end
    
    DOCKER --> APOLLO_SH
    APOLLO_SH --> BAZEL
    BAZEL --> PACKAGE
    PACKAGE --> CYBER
    
    CYBER --> PERCEPTION
    CYBER --> PREDICTION  
    CYBER --> PLANNING
    CYBER --> CONTROL
    CYBER --> LOCALIZATION
    CYBER --> MONITOR
    
    PERCEPTION --> PREDICTION
    PREDICTION --> PLANNING
    PLANNING --> CONTROL
    
    CYBER --> DREAMVIEW
    CYBER --> HMI
    DREAMVIEW --> HMI
```

Sources: [README.md:1-274](), [RELEASE.md:1-293](), [docs/README.md:1-31]()

### Development and Runtime Data Flow

```mermaid
graph LR
    subgraph "Development Phase"
        DEV["Developer<br/>Source Code"]
        AEM["apollo-neo-env-manager-dev<br/>Container Management"]
        BUILDTOOL["buildtool<br/>Package Compilation"]
        WORKSPACE_DIR["Workspace<br/>cyberfile.xml<br/>BUILD files"]
    end
    
    subgraph "Build System"
        BAZEL_BUILD["Bazel Compiler<br/>Cross-platform Build"]
        DEPS["Dependency Resolution<br/>Package Downloads"]
        ARTIFACTS["Build Artifacts<br/>/opt/apollo/neo/packages"]
    end
    
    subgraph "Runtime Environment"
        MAINBOARD["mainboard<br/>Process Launcher"]
        DAG_FILES["DAG Files<br/>Component Configuration"]
        CYBER_SCHED["Cyber Scheduler<br/>Real-time Task Management"]
        CHANNELS["Cyber Channels<br/>Inter-process Communication"]
    end
    
    DEV --> AEM
    AEM --> WORKSPACE_DIR
    WORKSPACE_DIR --> BUILDTOOL
    BUILDTOOL --> BAZEL_BUILD
    BAZEL_BUILD --> DEPS
    DEPS --> ARTIFACTS
    
    ARTIFACTS --> MAINBOARD
    DAG_FILES --> MAINBOARD
    MAINBOARD --> CYBER_SCHED
    CYBER_SCHED --> CHANNELS
```

Sources: [docs/01_Installation Instructions/apollo_software_installation_guide_package_method.md:1-110](), [docs/03_Package Management/apollo_buildtool.md:1-436](), [docs/03_Package Management/apollo_env_manager.md:1-150]()

## Core System Components

### Package Management Architecture

Apollo uses a sophisticated package management system that organizes functionality into reusable, composable modules.

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| `cyberfile.xml` | Package metadata and dependencies | Module root directories |
| `BUILD` files | Bazel build configuration | Throughout source tree |
| `buildtool` | Package compilation and installation | Container environment |
| `aem` | Environment and container management | Host system |

### Runtime Communication Framework

The CyberRT framework provides the foundation for all inter-module communication and task scheduling:

```mermaid
graph TB
    subgraph "CyberRT Core"
        SCHEDULER["Scheduler<br/>choreography_scheduler<br/>classic_scheduler"]
        TRANSPORT["Transport Layer<br/>Shared Memory<br/>Message Passing"]
        COMPONENT["Component Framework<br/>Timer Components<br/>Event-driven Components"]
    end
    
    subgraph "Module Integration"
        NODES["Cyber Nodes<br/>Module Containers"]
        CHANNELS_MSG["Channels<br/>Message Topics"]
        SERVICES["Services<br/>Request-Response"]
    end
    
    SCHEDULER --> COMPONENT
    TRANSPORT --> CHANNELS_MSG
    COMPONENT --> NODES
    NODES --> CHANNELS_MSG
    CHANNELS_MSG --> SERVICES
```

Sources: [docs/04_CyberRT/README.md](), [RELEASE.md:9-10]()

### Development Environment Stack

Apollo provides a comprehensive containerized development environment:

```mermaid
graph TB
    subgraph "Host System"
        UBUNTU["Ubuntu 18.04/20.04/22.04<br/>NVIDIA Driver >= 520.61.05<br/>Docker-CE >= 19.03"]
        NVIDIA_TOOLKIT["NVIDIA Container Toolkit<br/>GPU Support"]
    end
    
    subgraph "Container Images"
        BASE_IMG["apollo-env-base<br/>Ubuntu + Dependencies"]
        CYBER_IMG["apollo-env-cyber<br/>CyberRT Framework"]
        DEV_IMG["apollo-env-dev<br/>Development Tools"]
        GPU_IMG["apollo-env-gpu<br/>CUDA/ROCm Support"]
    end
    
    subgraph "Development Tools"
        DEV_START["dev_start.sh<br/>Container Launcher"]
        APOLLO_SCRIPT["apollo.sh<br/>Build Orchestration"]
        AEM_TOOL["aem<br/>Environment Manager"]
    end
    
    UBUNTU --> NVIDIA_TOOLKIT
    NVIDIA_TOOLKIT --> BASE_IMG
    BASE_IMG --> CYBER_IMG
    CYBER_IMG --> DEV_IMG
    DEV_IMG --> GPU_IMG
    
    GPU_IMG --> DEV_START
    GPU_IMG --> APOLLO_SCRIPT  
    GPU_IMG --> AEM_TOOL
```

Sources: [README.md:36-78](), [docs/01_Installation Instructions/apollo_software_installation_guide_package_method.md:24-110]()

## System Evolution and Versions

Apollo has evolved through multiple major releases, each adding significant capabilities:

### Version Progression Overview

| Version | Key Focus | Major Features |
|---------|-----------|----------------|
| Apollo 1.0-2.5 | Basic autonomous driving | GPS waypoint following, lane keeping, highway driving |
| Apollo 3.0-5.5 | Urban road capabilities | Complex scenarios, 360° visibility, curb-to-curb driving |
| Apollo 6.0-7.0 | Deep learning integration | New ML models, data pipelines, Apollo Studio |
| Apollo 8.0 | Package architecture | Modular packages, extensible framework |
| Apollo 9.0 | Developer experience | Dreamview Plus, package management v2.0 |
| Apollo 10.0 | Production readiness | Performance optimization, safety framework, ecosystem expansion |

### Current Architecture (Apollo 10.0)

Apollo 10.0 represents the current state-of-the-art with focus on production deployment:

- **Performance**: 10x improvement in CyberRT framework performance with microsecond-level latency
- **Safety**: ISO 26262 and ISO 21448 compliant functional safety framework  
- **Ecosystem**: Support for 73+ hardware devices from 32+ manufacturers
- **Development**: Enhanced package management, ROS integration, ARM architecture support

Sources: [README.md:82-171](), [RELEASE.md:1-23]()

### Module Deployment Architecture

```mermaid
graph TB
    subgraph "Deployment Options"
        SOURCE["Source Installation<br/>Full Development<br/>Custom Modifications"]
        PACKAGE["Package Installation<br/>Binary Deployment<br/>Production Use"]
        HYBRID["Hybrid Installation<br/>Binary + Source<br/>Selective Development"]
    end
    
    subgraph "Installation Methods"
        AEM_INSTALL["aem install<br/>Package Installation"]
        BUILDTOOL_BUILD["buildtool build<br/>Source Compilation"]
        APT_INSTALL["apt install<br/>System Packages"]
    end
    
    subgraph "Runtime Configurations"
        LAUNCH_FILES["Launch Files<br/>.launch Configuration"]
        DAG_CONFIG["DAG Files<br/>Component Topology"]
        PARAM_FILES["Parameter Files<br/>Module Configuration"]
    end
    
    SOURCE --> BUILDTOOL_BUILD
    PACKAGE --> AEM_INSTALL
    PACKAGE --> APT_INSTALL
    HYBRID --> BUILDTOOL_BUILD
    HYBRID --> AEM_INSTALL
    
    BUILDTOOL_BUILD --> LAUNCH_FILES
    AEM_INSTALL --> DAG_CONFIG
    APT_INSTALL --> PARAM_FILES
```

Sources: [docs/03_Package Management/launch_and_run_apollo_package_method.md:1-198](), [docs/02_Quick Start/apollo_8_0_quick_start.md:1-589]()

Apollo's architecture enables rapid development and deployment of autonomous driving systems through its modular design, comprehensive tooling, and flexible installation options. The system scales from research and development environments to production-ready deployments while maintaining consistency across the development lifecycle.

---

