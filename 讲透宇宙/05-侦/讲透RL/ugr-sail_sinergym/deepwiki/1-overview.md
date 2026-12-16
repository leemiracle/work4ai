<!-- source: DeepWiki mcp.deepwiki.com · repo ugr-sail/sinergym · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/settings.json](.vscode/settings.json)
- [README.md](README.md)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/pages/introduction.rst](docs/source/pages/introduction.rst)
- [docs/source/pages/modules/sinergym.envs.eplus_env.EplusEnv.rst](docs/source/pages/modules/sinergym.envs.eplus_env.EplusEnv.rst)
- [images/logo.png](images/logo.png)
- [tests/test_stable_baselines.py](tests/test_stable_baselines.py)

</details>



This document provides a comprehensive overview of Sinergym, a Gymnasium-based framework for building energy optimization using reinforcement learning. It covers the system's purpose, key features, and high-level architecture. For detailed installation instructions, see [Installation and Setup](#2). For core implementation details, see [Core Architecture](#3).

## Purpose and Scope

Sinergym is a virtual testbed that provides a standardized interface for building energy optimization using reinforcement learning (RL) agents. The framework bridges the gap between building energy simulation engines (primarily EnergyPlus) and modern RL algorithms through the Gymnasium API, enabling researchers and practitioners to develop, test, and benchmark control strategies for building energy management systems.

**Sources:** [README.md:51-55](), [docs/source/pages/introduction.rst:1-2]()

## What is Sinergym

Sinergym transforms building energy simulation into a Gymnasium-compatible environment where RL agents can learn optimal control policies for HVAC systems, lighting, and other building actuators. The framework abstracts the complexity of EnergyPlus simulation while providing flexible interfaces for experimentation and evaluation.

### Core System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        A["gym.make()"]
        B["Command Line Scripts"]
        C["Notebook Examples"]
    end

    subgraph "RL Integration Layer"
        D["EplusEnv (Gymnasium Interface)"]
        E["Stable Baselines 3 Integration"]
        F["Wrapper System"]
        G["Controller Agents"]
    end

    subgraph "Core Simulation Engine"
        H["ModelJSON Manager"]
        I["EnergyPlus Python API"]
        J["Building Models (.epJSON)"]
        K["Weather Data (.epw)"]
    end

    subgraph "Configuration Management"
        L["YAML Configurations"]
        M["Environment Registration"]
        N["Reward Functions"]
    end

    subgraph "Output & Monitoring"
        O["CSV Logging"]
        P["Weights & Biases"]
        Q["Episode Management"]
    end

    A --> D
    B --> E
    C --> G
    
    D --> H
    E --> G
    F --> D
    G --> D
    
    H --> I
    I --> J
    I --> K
    
    L --> H
    M --> D
    N --> D
    
    D --> O
    D --> P
    D --> Q

    style D fill:#f9f9f9,stroke:#333,stroke-width:3px
    style H fill:#f9f9f9,stroke:#333,stroke-width:2px
    style I fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:47-49](), [README.md:82-84](), [docs/source/pages/introduction.rst:3-6]()

## Key Features and Capabilities

| Feature | Description | Code Components |
|---------|-------------|-----------------|
| **Simulation Engine Compatibility** | EnergyPlus Python API integration | `EplusEnv`, `ModelJSON` |
| **Benchmark Environments** | Pre-configured building environments | Environment registration system |
| **Custom Experimentation** | Flexible environment configuration | YAML configuration files, wrapper system |
| **Automatic Building Adaptation** | Dynamic building model modification | `ModelJSON` manager |
| **Actuator Control** | Seamless HVAC and building system control | Action space management |
| **Stable Baselines 3 Integration** | RL algorithm compatibility | SB3 wrappers and callbacks |
| **Controller Agnostic** | Support for any Gymnasium-compatible controller | Standard Gymnasium interface |
| **Cloud Execution** | Google Cloud Platform support | Docker containers, CI/CD workflows |
| **Experiment Tracking** | Automated logging and monitoring | Weights & Biases integration, CSV logging |

**Sources:** [README.md:57-79](), [docs/source/pages/introduction.rst:18-40]()

### System Data Flow

```mermaid
flowchart TD
    A["User: gym.make(env_id)"] --> B["Environment Registration"]
    B --> C["YAML Config Loading"]
    C --> D["ModelJSON.from_config()"]
    
    D --> E["Building Model Adaptation"]
    E --> F["Weather Data Processing"]
    F --> G["EnergyPlus API Setup"]
    
    G --> H["EplusEnv Initialization"]
    H --> I["Wrapper Application"]
    I --> J["Ready Environment"]
    
    J --> K["Agent Interaction Loop"]
    K --> L["env.reset()"]
    L --> M["env.step(action)"]
    M --> N["EnergyPlus Simulation"]
    N --> O["Observation Processing"]
    O --> P["Reward Calculation"]
    
    P --> Q["Logging & Monitoring"]
    Q --> R{Episode Complete?}
    R -->|No| M
    R -->|Yes| S["Episode Summary"]
    S --> T{Continue?}
    T -->|Yes| L
    T -->|No| U["env.close()"]
    
    subgraph "Parallel Processes"
        V["WandB Logging"]
        W["CSV Output"]
        X["Cloud Storage"]
    end
    
    Q --> V
    Q --> W
    Q --> X

    style H fill:#f9f9f9,stroke:#333,stroke-width:2px
    style N fill:#f9f9f9,stroke:#333,stroke-width:2px
    style P fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:104-127](), [tests/test_stable_baselines.py:29-66]()

## Core Components Mapping

### Primary Classes and Their Roles

| Component | File Location | Primary Responsibility |
|-----------|---------------|------------------------|
| `EplusEnv` | `sinergym/envs/eplus_env.py` | Main Gymnasium environment interface |
| `ModelJSON` | `sinergym/utils/config.py` | Building model management and adaptation |
| Environment Registration | `sinergym/__init__.py` | Gymnasium environment registration |
| Wrapper System | `sinergym/utils/wrappers/` | Environment modification and enhancement |
| Reward Functions | `sinergym/utils/rewards.py` | Reward calculation strategies |
| Controllers | `sinergym/utils/controllers.py` | Rule-based and RL controllers |
| Logging System | `sinergym/utils/logger.py` | Output management and monitoring |

**Sources:** [docs/source/pages/modules/sinergym.envs.eplus_env.EplusEnv.rst:1-71](), [README.md:90-95]()

### Integration Ecosystem

```mermaid
graph LR
    subgraph "External Libraries"
        A["Gymnasium"]
        B["Stable Baselines 3"]
        C["EnergyPlus Python API"]
        D["Weights & Biases"]
        E["Google Cloud SDK"]
    end

    subgraph "Sinergym Core"
        F["EplusEnv"]
        G["ModelJSON"]
        H["Wrapper System"]
        I["Controllers"]
        J["Logging"]
    end

    subgraph "Infrastructure"
        K["Docker Containers"]
        L["GitHub Actions"]
        M["PyPI Package"]
    end

    A --> F
    B --> I
    C --> G
    D --> J
    E --> K
    
    F --> G
    F --> H
    F --> I
    F --> J
    
    K --> L
    L --> M

    style F fill:#f9f9f9,stroke:#333,stroke-width:3px
    style G fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:69-76](), [tests/test_stable_baselines.py:10-14](), [.gitignore:24-28]()

## Project Structure

The Sinergym codebase is organized into the following key directories:

- **`sinergym/`**: Core framework implementation including environments, utilities, and wrappers
- **`docs/`**: Comprehensive documentation with API references and tutorials  
- **`examples/`**: Jupyter notebook examples demonstrating various use cases
- **`tests/`**: Unit tests ensuring code quality and functionality
- **`scripts/`**: Auxiliary scripts for deployment and utilities

**Sources:** [README.md:86-95]()

## Development and Deployment

Sinergym supports multiple deployment scenarios:

- **Local Development**: Direct Python installation with EnergyPlus
- **Containerized Deployment**: Docker containers for consistent environments
- **Cloud Execution**: Google Cloud Platform integration for scalable experiments
- **CI/CD Pipeline**: Automated testing, building, and deployment through GitHub Actions

The framework maintains compatibility with Python 3.8+ and integrates seamlessly with the broader Python scientific computing ecosystem.

**Sources:** [README.md:37-39](), [.vscode/settings.json:5-12](), [.gitignore:1-58]()

---

