# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [Dockerfile](Dockerfile)
- [INSTALL.md](INSTALL.md)
- [cloudbuild.sh](cloudbuild.sh)
- [docs/source/pages/controllers.rst](docs/source/pages/controllers.rst)
- [docs/source/pages/installation.rst](docs/source/pages/installation.rst)
- [docs/source/pages/modules/sinergym.utils.common.process_algorithm_parameters.rst](docs/source/pages/modules/sinergym.utils.common.process_algorithm_parameters.rst)
- [docs/source/pages/modules/sinergym.utils.common.process_environment_parameters.rst](docs/source/pages/modules/sinergym.utils.common.process_environment_parameters.rst)
- [poetry.lock](poetry.lock)
- [tests/__init__.py](tests/__init__.py)

</details>



This document provides a complete guide to installing and setting up Sinergym for building energy simulation and reinforcement learning experiments. It covers containerized installation (recommended), manual installation, and development environment configuration.

For information about configuring environments after installation, see [Environment Configuration](#4). For details about the core architecture components, see [Core Architecture](#3).

## Installation Overview

Sinergym supports multiple installation methods with specific dependency requirements that vary by version. The framework requires EnergyPlus for building simulation, Python for the RL interface, and various optional packages for extended functionality.

```mermaid
graph TD
    A["User Installation Choice"] --> B["Docker Container\n(Recommended)"]
    A --> C["Manual Installation"]
    A --> D["Development Setup"]
    
    B --> E["Dockerfile"]
    B --> F["docker build"]
    B --> G["SINERGYM_EXTRAS args"]
    
    C --> H["Python Environment"]
    C --> I["EnergyPlus Installation"]
    C --> J["pip/poetry install"]
    
    D --> K[".devcontainer/Dockerfile"]
    D --> L["VS Code Dev Container"]
    D --> M["poetry install --no-interaction"]
    
    E --> N["Ubuntu 24.04"]
    E --> O["EnergyPlus 24.1.0"]
    E --> P["Python 3.12"]
    E --> Q["pyproject.toml"]
    
    style B fill:#e1f5fe
    style D fill:#f3e5f5
```

**Installation Process Flow**

Sources: [Dockerfile:1-121](), [.devcontainer/Dockerfile:1-116](), [docs/source/pages/installation.rst:24-83]()

## Version Compatibility Matrix

Sinergym has specific version requirements that must be matched for proper functionality:

| **Sinergym** | **Ubuntu** | **Python** | **EnergyPlus** | **Building Format** |
|--------------|------------|------------|----------------|-------------------|
| 0.0          | 18.04 LTS  | 3.6        | 8.3.0          | IDF               |
| 1.1.0        | 18.04 LTS  | 3.6        | 9.5.0          | IDF               |
| 1.7.0        | 18.04 LTS  | 3.9        | 9.5.0          | IDF               |
| 1.9.5        | 22.04 LTS  | 3.10.6     | 9.5.0          | IDF               |
| 2.4.0        | 22.04 LTS  | 3.10.6     | 9.5.0          | epJSON            |
| 2.5.0        | 22.04 LTS  | 3.10.6     | 23.1.0         | epJSON            |
| 3.3.6        | 24.04 LTS  | 3.12.3     | 23.1.0         | epJSON            |
| **3.5.8+**   | **24.04 LTS** | **3.12.3** | **24.1.0**     | **epJSON**        |

Sources: [docs/source/pages/installation.rst:7-25](), [INSTALL.md:9-18]()

## Docker Container Installation (Recommended)

Docker provides the most reliable installation method by ensuring all dependencies and versions are correctly configured. The container includes Ubuntu, EnergyPlus, Python, and Sinergym with all necessary dependencies.

### Basic Container Build

```bash
docker build -t sinergym:latest .
```

### Container Build with Optional Dependencies

```bash
docker build -t sinergym:latest --build-arg SINERGYM_EXTRAS="drl notebooks gcloud" .
```

### Available Optional Dependencies

The `SINERGYM_EXTRAS` build argument accepts the following values based on `pyproject.toml` extras configuration:

- `drl`: Stable Baselines 3 and related RL libraries
- `notebooks`: Jupyter notebook support  
- `gcloud`: Google Cloud Platform integration
- `extras`: All optional packages

```mermaid
graph LR
    A["docker build"] --> B["Dockerfile"]
    B --> C["SINERGYM_EXTRAS arg"]
    C --> D["pyproject.toml\n[tool.poetry.extras]"]
    
    D --> E["drl:\nstable-baselines3\nwandb"]
    D --> F["notebooks:\njupyter\nipywidgets"]
    D --> G["gcloud:\ngoogle-cloud-storage\ngoogle-cloud-compute"]
    D --> H["extras:\nAll packages"]
    
    B --> I["poetry install\n--extras $SINERGYM_EXTRAS"]
```

**Docker Build Process with Optional Dependencies**

Sources: [Dockerfile:47-49,116](), [docs/source/pages/installation.rst:43-49]()

### Container Execution

Run the default example:
```bash
docker run -it --rm sinergym:latest
```

Execute custom commands:
```bash
docker run -it --rm sinergym:latest python scripts/train/train_agent.py
```

Interactive session:
```bash
docker run -it sinergym:latest /bin/bash
```

The default container command executes `python scripts/try_env.py` as defined in [Dockerfile:119]().

Sources: [Dockerfile:119](), [docs/source/pages/installation.rst:55-76]()

## Manual Installation

Manual installation requires setting up the Python environment and installing EnergyPlus separately. This approach provides more control but requires careful attention to version compatibility.

### Python Environment Setup

1. **Install Python 3.12** (matching container version)
2. **Set up virtual environment** (recommended)
3. **Install Sinergym via pip:**

```bash
pip install sinergym
```

**Or with optional dependencies:**
```bash
pip install sinergym[extras]
```

**Or from source using Poetry:**
```bash
poetry install --no-interaction --only main --extras "drl gcloud"
```

### EnergyPlus Installation

Sinergym requires **EnergyPlus 24.1.0** specifically. Download and install from the [EnergyPlus releases](https://energyplus.net/downloads) page.

After installation, the directory `EnergyPlus-24-1-0` should exist in your chosen location.

### Python Path Configuration

Add EnergyPlus Python API to your `PYTHONPATH`:

```bash
export PYTHONPATH="/usr/local/EnergyPlus-24-1-0:$PYTHONPATH"
```

This path matches the container configuration in [Dockerfile:21,28]().

```mermaid
graph TD
    A["Manual Installation"] --> B["Python 3.12 Setup"]
    A --> C["EnergyPlus 24.1.0"]
    A --> D["PYTHONPATH Config"]
    
    B --> E["pip install sinergym"]
    B --> F["poetry install"]
    
    C --> G["Download .sh installer"]
    C --> H["Execute installer"]
    C --> I["EnergyPlus-24-1-0/ directory"]
    
    D --> J["export PYTHONPATH=\n/usr/local/EnergyPlus-24-1-0"]
    
    E --> K["sinergym package"]
    F --> L["pyproject.toml dependencies"]
    
    I --> J
    J --> M["Python API Access"]
```

**Manual Installation Dependencies**

Sources: [docs/source/pages/installation.rst:95-127](), [Dockerfile:15-28]()

## Development Environment Setup

Sinergym provides comprehensive development environment support through VS Code Dev Containers and Poetry dependency management.

### VS Code Dev Container (Recommended)

The `.devcontainer` configuration automatically sets up a complete development environment:

1. **Open repository in VS Code**
2. **Click "Reopen in Container"** when prompted
3. **Wait for automatic setup** including all development dependencies

The dev container uses [.devcontainer/Dockerfile]() which installs all development packages via `poetry install --no-interaction`.

### Manual Development Setup

For development without VS Code:

```bash
# Clone repository
git clone https://github.com/ugr-sail/sinergym
cd sinergym

# Install all development dependencies
poetry install --no-interaction
```

This installs all dependency groups defined in `pyproject.toml` including testing, documentation, and formatting tools.

### Development Dependencies Structure

```mermaid
graph TD
    A["poetry install\n--no-interaction"] --> B["pyproject.toml"]
    
    B --> C["[tool.poetry.dependencies]\nMain packages"]
    B --> D["[tool.poetry.group.test]\nTesting tools"]
    B --> E["[tool.poetry.group.doc]\nDocumentation"]
    B --> F["[tool.poetry.group.format]\nCode formatting"]
    
    C --> G["gymnasium\nnumpy\npandas"]
    D --> H["pytest\npytest-cov"]
    E --> I["sphinx\nsphinx-rtd-theme"]
    F --> J["autopep8\nblack"]
    
    K[".devcontainer/devcontainer.json"] --> L["VS Code Extensions"]
    L --> M["Python\nJupyter\nDocker"]
```

**Development Environment Configuration**

Sources: [.devcontainer/Dockerfile:111](), [.devcontainer/devcontainer.json:41-81](), [docs/source/pages/installation.rst:135-151]()

## Installation Verification

Verify your installation using the automated test suite:

```bash
pytest tests/ -vv
```

This requires test dependencies to be installed. The test suite runs automatically on GitHub Actions using the same Dockerfile configuration for continuous integration.

### Basic Functionality Test

Run the default example script to verify core functionality:

```bash
python scripts/try_env.py
```

This script is the default command in both container configurations and provides a minimal working example of Sinergym operation.

Sources: [docs/source/pages/installation.rst:159-162](), [Dockerfile:119](), [tests/__init__.py:1-9]()

## Cloud Deployment Setup

Sinergym includes Google Cloud Platform integration for running experiments at scale. The `cloudbuild.sh` script automates container deployment to Google Artifact Registry:

```bash
./cloudbuild.sh -p PROJECT_ID -r REGION -e "drl gcloud"
```

This builds and pushes containerized Sinergym with cloud dependencies to GCP for distributed execution.

For detailed cloud configuration, see [Google Cloud Integration](#9.1).

Sources: [cloudbuild.sh:1-31](), [docs/source/pages/installation.rst:165-168]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/pages/environments.rst](docs/source/pages/environments.rst)
- [docs/source/pages/wrappers.rst](docs/source/pages/wrappers.rst)
- [pyproject.toml](pyproject.toml)
- [sinergym/__init__.py](sinergym/__init__.py)
- [sinergym/config/modeling.py](sinergym/config/modeling.py)
- [sinergym/envs/eplus_env.py](sinergym/envs/eplus_env.py)
- [sinergym/simulators/eplus.py](sinergym/simulators/eplus.py)
- [sinergym/utils/common.py](sinergym/utils/common.py)
- [sinergym/utils/wrappers.py](sinergym/utils/wrappers.py)
- [sinergym/version.txt](sinergym/version.txt)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_common.py](tests/test_common.py)
- [tests/test_env.py](tests/test_env.py)
- [tests/test_modeling.py](tests/test_modeling.py)
- [tests/test_simulator.py](tests/test_simulator.py)
- [tests/test_wrapper.py](tests/test_wrapper.py)

</details>



This document describes the core architectural components of Sinergym and how they work together to provide a Gymnasium-based interface for building energy simulation. The architecture is designed around a multi-layered system that integrates EnergyPlus simulation with reinforcement learning frameworks.

For information about specific environment configurations, see [Environment Configuration](#4). For details about the wrapper system functionality, see [Wrapper System](#5). For simulation deployment and infrastructure, see [Cloud Deployment and Infrastructure](#9).

## Architectural Overview

Sinergym follows a multi-layered architecture that separates concerns between the RL interface, building simulation, and configuration management. The system is built around three core components that work together to provide a seamless experience for researchers working with building energy optimization.

```mermaid
graph TB
    subgraph "User Interface Layer"
        A[gym_make] --> B["EplusEnv"]
        C[research_scripts] --> A
    end

    subgraph "RL Integration Layer"
        B --> D["BaseLoggerWrapper"]
        B --> E["NormalizeObservation"]
        B --> F["DatetimeWrapper"]
        D --> G["CSVLogger"]
        E --> H["MultiObsWrapper"]
    end

    subgraph "Core Simulation Engine"
        B --> I["ModelJSON"]
        B --> J["EnergyPlus"]
        I --> K["building.epJSON"]
        I --> L["weather.epw"]
        J --> M["pyenergyplus_api"]
    end

    subgraph "Configuration Management"
        N["environment.yaml"] --> A
        O["reward_functions"] --> B
        P["action_spaces"] --> B
        Q["observation_variables"] --> B
    end

    subgraph "Data Flow Queues"
        J --> R["obs_queue"]
        J --> S["info_queue"] 
        J --> T["act_queue"]
        J --> U["context_queue"]
    end
```

**Core Architecture Components**

The architecture is organized into distinct layers that handle different aspects of the simulation and RL integration.

Sources: [sinergym/envs/eplus_env.py:19-227](), [sinergym/config/modeling.py:29-158](), [sinergym/simulators/eplus.py:19-104]()

## Environment System (EplusEnv)

The `EplusEnv` class serves as the primary interface between Gymnasium and the EnergyPlus simulation engine. It implements the standard Gymnasium environment interface while managing the complexity of building simulation.

```mermaid
graph TB
    subgraph "EplusEnv Core"
        A["EplusEnv.__init__"] --> B["ModelJSON"]
        A --> C["EnergyPlus"]
        A --> D["reward_fn"]
        
        E["reset()"] --> F["model.set_episode_working_dir()"]
        E --> G["model.update_weather_path()"]
        E --> H["energyplus_simulator.start()"]
        
        I["step()"] --> J["act_queue.put()"]
        I --> K["obs_queue.get()"]
        I --> L["reward_fn.__call__()"]
        
        M["close()"] --> N["energyplus_simulator.stop()"]
    end

    subgraph "Communication Queues"
        O["obs_queue"] --> K
        P["info_queue"] --> I
        Q["act_queue"] --> J
        R["context_queue"] --> S["update_context()"]
    end

    subgraph "Gymnasium Interface"
        T["observation_space"] --> U["gym.spaces.Box"]
        V["action_space"] --> W["gym.spaces.Box"]
        X["metadata"] --> Y["render_modes"]
    end
```

**Key Responsibilities:**

- **Environment Lifecycle Management**: Handles initialization, reset, step execution, and cleanup
- **Queue-Based Communication**: Manages thread-safe communication with the EnergyPlus simulator
- **Space Definition**: Defines and validates observation and action spaces
- **Reward Integration**: Integrates configurable reward functions for RL training

The `EplusEnv` constructor accepts comprehensive configuration parameters including building files, weather data, variable definitions, and reward specifications. During runtime, it coordinates between the building model configuration (`ModelJSON`) and the simulation execution (`EnergyPlus`).

Sources: [sinergym/envs/eplus_env.py:36-227](), [sinergym/envs/eplus_env.py:231-328](), [sinergym/envs/eplus_env.py:333-429]()

## Building Configuration Management (ModelJSON)

The `ModelJSON` class handles all aspects of building model preparation and configuration management. It processes building files, weather data, and simulation parameters to create properly configured EnergyPlus models.

```mermaid
graph TB
    subgraph "ModelJSON Initialization"
        A["ModelJSON.__init__"] --> B["_json_path"]
        A --> C["weather_files"]
        A --> D["variables"]
        A --> E["meters"] 
        A --> F["building_config"]
    end

    subgraph "Building Model Adaptation"
        G["adapt_building_to_variables()"] --> H["Output:Variable"]
        I["adapt_building_to_meters()"] --> J["Output:Meter"]
        K["adapt_building_to_config()"] --> L["Timestep"]
        K --> M["RunPeriod"]
        N["adapt_building_to_epw()"] --> O["Site:Location"]
        N --> P["SizingPeriod:DesignDay"]
    end

    subgraph "Episode Management"
        Q["set_episode_working_dir()"] --> R["episode_path"]
        S["save_building_model()"] --> T["episode.epJSON"]
        U["apply_weather_variability()"] --> V["modified.epw"]
    end

    subgraph "File System Integration"
        W["workspace_path"] --> X["episode-1/"]
        W --> Y["episode-2/"]
        X --> Z["building.epJSON"]
        X --> AA["weather.epw"]
        X --> BB["output/"]
    end
```

**Core Functions:**

- **Building Model Processing**: Automatically updates building models based on specified variables and configuration
- **Weather Management**: Handles weather file selection and applies stochastic variability when configured
- **Episode Directory Structure**: Creates organized output directories for each simulation episode
- **Configuration Validation**: Validates building and simulation parameters before execution

The class performs automatic adaptations such as updating `Output:Variable` fields based on the `variables` parameter and modifying building location data to match the selected weather file.

Sources: [sinergym/config/modeling.py:58-158](), [sinergym/config/modeling.py:202-293](), [sinergym/config/modeling.py:325-408](), [sinergym/config/modeling.py:584-653]()

## Simulation Engine Integration (EnergyPlus)

The `EnergyPlus` class provides the interface to the EnergyPlus simulation engine using the Python API. It manages simulation execution in a separate thread and handles real-time data exchange.

```mermaid
graph TB
    subgraph "EnergyPlus Simulator"
        A["EnergyPlus.__init__"] --> B["EnergyPlusAPI"]
        A --> C["obs_queue"]
        A --> D["act_queue"]
        A --> E["info_queue"]
        A --> F["context_queue"]
    end

    subgraph "Simulation Thread Management"
        G["start()"] --> H["api.state_manager.new_state()"]
        G --> I["_run_energyplus()"]
        G --> J["threading.Thread"]
        
        K["stop()"] --> L["simulation_complete = True"]
        K --> M["thread.join()"]
        K --> N["api.state_manager.delete_state()"]
    end

    subgraph "EnergyPlus Callbacks"
        O["_collect_obs_and_info"] --> P["exchange.get_variable_value()"]
        O --> Q["obs_queue.put()"]
        
        R["_process_action"] --> S["act_queue.get()"]
        R --> T["exchange.set_actuator_value()"]
        
        U["_warmup_complete"] --> V["warmup_queue.put()"]
        
        W["_progress_update"] --> X["tqdm.update()"]
    end

    subgraph "Handler Management"
        Y["_init_handlers"] --> Z["exchange.get_variable_handle()"]
        Y --> AA["exchange.get_meter_handle()"]
        Y --> BB["exchange.get_actuator_handle()"]
    end
```

**Key Features:**

- **Thread-Safe Communication**: Uses thread-safe queues for data exchange between Gymnasium and EnergyPlus
- **Callback Management**: Registers callbacks for different simulation phases (warmup, timestep, progress)
- **Handler Initialization**: Manages EnergyPlus API handlers for variables, meters, and actuators
- **Simulation State Tracking**: Monitors simulation progress and completion status

The simulator runs EnergyPlus in a separate thread to avoid blocking the main execution thread, enabling real-time interaction during simulation.

Sources: [sinergym/simulators/eplus.py:29-104](), [sinergym/simulators/eplus.py:108-184](), [sinergym/simulators/eplus.py:185-220](), [sinergym/simulators/eplus.py:413-472]()

## Wrapper System Architecture

Sinergym provides an extensible wrapper system that allows users to modify environment behavior without changing the core implementation. Wrappers follow the Gymnasium wrapper pattern and can be stacked to combine functionality.

```mermaid
graph LR
    subgraph "Wrapper Chain"
        A["Original EplusEnv"] --> B["DatetimeWrapper"]
        B --> C["NormalizeObservation"]
        C --> D["MultiObsWrapper"]
        D --> E["LoggerWrapper"]
        E --> F["CSVLogger"]
    end

    subgraph "Data Transformation"
        G["obs_transformation"] --> H["normalize()"]
        G --> I["datetime_encoding"]
        G --> J["observation_stacking"]
    end

    subgraph "Action Processing"
        K["action_input"] --> L["IncrementalWrapper"]
        L --> M["DiscretizeEnv"]
        M --> N["continuous_action"]
    end

    subgraph "Logging and Monitoring"
        O["BaseLoggerWrapper"] --> P["LoggerStorage"]
        P --> Q["CSV output"]
        P --> R["episode_summary"]
    end
```

**Wrapper Categories:**

- **Observation Wrappers**: Transform observation data (`DatetimeWrapper`, `NormalizeObservation`, `MultiObsWrapper`)
- **Action Wrappers**: Modify action processing (`IncrementalWrapper`, `DiscretizeEnv`)
- **Logging Wrappers**: Add monitoring and data collection capabilities (`LoggerWrapper`, `CSVLogger`)
- **Utility Wrappers**: Provide additional functionality (`PreviousObservationWrapper`, `WeatherForecastingWrapper`)

Each wrapper implements the `@store_init_metadata` decorator to preserve configuration information for serialization and reproducibility.

Sources: [sinergym/utils/wrappers.py:27-44](), [sinergym/utils/wrappers.py:51-98](), [sinergym/utils/wrappers.py:862-929](), [sinergym/utils/wrappers.py:280-437]()

## Data Flow and Communication

The system uses a queue-based communication pattern to handle the asynchronous nature of building simulation while maintaining the synchronous Gymnasium interface.

```mermaid
sequenceDiagram
    participant User
    participant EplusEnv
    participant ModelJSON
    participant EnergyPlus
    participant Queues

    User->>EplusEnv: gym.make()
    EplusEnv->>ModelJSON: __init__()
    ModelJSON->>ModelJSON: adapt_building_to_config()
    
    User->>EplusEnv: reset()
    EplusEnv->>ModelJSON: set_episode_working_dir()
    EplusEnv->>EnergyPlus: start()
    EnergyPlus->>Queues: warmup_complete
    EnergyPlus->>Queues: obs_queue.put()
    Queues->>EplusEnv: obs_queue.get()
    EplusEnv->>User: observation, info

    User->>EplusEnv: step(action)
    EplusEnv->>Queues: act_queue.put()
    Queues->>EnergyPlus: act_queue.get()
    EnergyPlus->>EnergyPlus: set_actuator_value()
    EnergyPlus->>Queues: obs_queue.put()
    Queues->>EplusEnv: obs_queue.get()
    EplusEnv->>EplusEnv: reward_fn()
    EplusEnv->>User: observation, reward, terminated, truncated, info
```

**Communication Flow:**

1. **Initialization**: `EplusEnv` creates `ModelJSON` and `EnergyPlus` instances
2. **Episode Start**: Building model is configured and simulation thread starts
3. **Warmup Phase**: EnergyPlus completes initialization and signals readiness
4. **Timestep Loop**: Actions are sent via `act_queue`, observations received via `obs_queue`
5. **Episode End**: Simulation completes and resources are cleaned up

The queue-based design enables the synchronous Gymnasium interface to work with the asynchronous EnergyPlus simulation engine.

Sources: [sinergym/envs/eplus_env.py:231-328](), [sinergym/envs/eplus_env.py:333-429](), [sinergym/simulators/eplus.py:473-520](), [sinergym/simulators/eplus.py:521-580]()

## Configuration and Registration System

Sinergym uses a YAML-based configuration system to automatically register environments and manage their parameters. This system separates environment definition from code, making it easy to create new building-weather combinations.

```mermaid
graph TB
    subgraph "Configuration Processing"
        A["environment.yaml"] --> B["convert_conf_to_env_parameters()"]
        B --> C["parse_variables_settings()"]
        B --> D["parse_meters_settings()"]
        B --> E["parse_actuators_settings()"]
    end

    subgraph "Environment Registration"
        F["register_envs_from_yaml()"] --> G["gym.register()"]
        G --> H["Eplus-building-weather-continuous-v1"]
        G --> I["Eplus-building-weather-discrete-v1"]
        G --> J["Eplus-building-weather-stochastic-v1"]
    end

    subgraph "Runtime Environment Creation"
        K["gym.make()"] --> L["EplusEnv.__init__()"]
        L --> M["building_file"]
        L --> N["weather_files"]
        L --> O["action_space"]
        L --> P["variables"]
        L --> Q["reward_function"]
    end

    subgraph "Configuration Validation"
        R["_check_eplus_config()"] --> S["weather_files_exist"]
        R --> T["building_config_valid"]
        R --> U["action_space_compatible"]
    end
```

**Configuration Components:**

- **Building Specification**: Defines the epJSON building model and associated parameters
- **Weather Configuration**: Specifies weather files and optional variability settings
- **Variable Definitions**: Maps observation variables to EnergyPlus Output:Variable entries
- **Action Configuration**: Defines action spaces and actuator mappings
- **Reward Setup**: Configures reward function and its parameters

The registration system automatically creates multiple environment variants (continuous, discrete, stochastic) from a single configuration file, reducing code duplication and ensuring consistency.

Sources: [sinergym/__init__.py:89-145](), [sinergym/utils/common.py:483-550](), [sinergym/utils/common.py:415-481](), [sinergym/envs/eplus_env.py:673-750]()

---

# Page: Environment System (EplusEnv)

# Environment System (EplusEnv)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/settings.json](.vscode/settings.json)
- [README.md](README.md)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/pages/environments.rst](docs/source/pages/environments.rst)
- [docs/source/pages/introduction.rst](docs/source/pages/introduction.rst)
- [docs/source/pages/modules/sinergym.envs.eplus_env.EplusEnv.rst](docs/source/pages/modules/sinergym.envs.eplus_env.EplusEnv.rst)
- [docs/source/pages/wrappers.rst](docs/source/pages/wrappers.rst)
- [images/logo.png](images/logo.png)
- [pyproject.toml](pyproject.toml)
- [sinergym/envs/eplus_env.py](sinergym/envs/eplus_env.py)
- [sinergym/utils/wrappers.py](sinergym/utils/wrappers.py)
- [sinergym/version.txt](sinergym/version.txt)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_env.py](tests/test_env.py)
- [tests/test_stable_baselines.py](tests/test_stable_baselines.py)
- [tests/test_wrapper.py](tests/test_wrapper.py)

</details>



This document covers the core environment system in Sinergym, specifically the `EplusEnv` class and its role as the primary interface between Gymnasium and EnergyPlus simulation. The `EplusEnv` class implements the standard Gymnasium environment interface while managing building energy simulations through the EnergyPlus Python API.

For information about building model configuration and adaptation, see [Building Configuration (ModelJSON)](#3.2). For details about the underlying simulation engine integration, see [Simulation Engine Integration](#3.3).

## Core Responsibilities

The `EplusEnv` class serves as the central orchestrator for building energy simulation environments. Its primary responsibilities include:

- **Gymnasium Interface Implementation**: Provides standard `reset()`, `step()`, `close()`, and `render()` methods
- **Simulation Management**: Controls EnergyPlus simulator lifecycle and state
- **Observation/Action Space Definition**: Manages variable mappings between EnergyPlus and Gymnasium
- **Reward Calculation**: Integrates configurable reward functions for agent feedback
- **Building Model Adaptation**: Coordinates with `ModelJSON` for automatic building configuration
- **Real-time Context Management**: Handles dynamic building parameter updates during simulation

Sources: [sinergym/envs/eplus_env.py:19-227]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Gymnasium Interface Layer"
        GymEnv["gym.Env"]
        EplusEnv["EplusEnv"]
    end
    
    subgraph "Communication Layer"
        obs_queue["obs_queue"]
        act_queue["act_queue"] 
        info_queue["info_queue"]
        context_queue["context_queue"]
    end
    
    subgraph "Configuration Layer"
        ModelJSON["ModelJSON"]
        RewardFn["reward_fn"]
    end
    
    subgraph "Simulation Layer"
        EnergyPlusSimulator["EnergyPlus"]
    end
    
    subgraph "Spaces Definition"
        ActionSpace["action_space"]
        ObservationSpace["observation_space"]
        Variables["variables/meters/actuators"]
    end
    
    GymEnv --> EplusEnv
    EplusEnv --> obs_queue
    EplusEnv --> act_queue
    EplusEnv --> info_queue
    EplusEnv --> context_queue
    EplusEnv --> ModelJSON
    EplusEnv --> RewardFn
    EplusEnv --> ActionSpace
    EplusEnv --> ObservationSpace
    
    obs_queue --> EnergyPlusSimulator
    act_queue --> EnergyPlusSimulator
    info_queue --> EnergyPlusSimulator
    context_queue --> EnergyPlusSimulator
    
    ModelJSON --> Variables
    Variables --> ActionSpace
    Variables --> ObservationSpace
```

**EplusEnv Core Architecture**

The `EplusEnv` class integrates multiple components to provide a seamless Gymnasium environment interface. Communication with EnergyPlus occurs through thread-safe queues, while configuration is managed through the `ModelJSON` system.

Sources: [sinergym/envs/eplus_env.py:36-227](), [sinergym/envs/eplus_env.py:145-172]()

## Component Integration

```mermaid
graph LR
    subgraph "EplusEnv Class Structure"
        Constructor["__init__()"]
        Reset["reset()"]
        Step["step()"]
        Close["close()"]
        UpdateContext["update_context()"]
    end
    
    subgraph "Internal Attributes"
        model["self.model: ModelJSON"]
        simulator["self.energyplus_simulator: EnergyPlus"] 
        reward_fn["self.reward_fn: BaseReward"]
        queues["self.obs_queue, self.act_queue, etc."]
        spaces["self._action_space, self._observation_space"]
    end
    
    subgraph "External Dependencies"
        ModelJSONClass["ModelJSON"]
        EnergyPlusClass["EnergyPlus"] 
        RewardClasses["LinearReward, ExpReward, etc."]
        GymSpaces["gym.spaces.Box"]
    end
    
    Constructor --> model
    Constructor --> simulator
    Constructor --> reward_fn
    Constructor --> queues
    Constructor --> spaces
    
    model --> ModelJSONClass
    simulator --> EnergyPlusClass
    reward_fn --> RewardClasses
    spaces --> GymSpaces
    
    Reset --> model
    Reset --> simulator
    Step --> simulator
    Step --> reward_fn
    UpdateContext --> queues
```

**EplusEnv Component Dependencies**

The `EplusEnv` class orchestrates multiple components through well-defined interfaces. The constructor initializes all dependencies, while the main interface methods (`reset`, `step`) coordinate their interactions.

Sources: [sinergym/envs/eplus_env.py:36-78](), [sinergym/envs/eplus_env.py:129-172](), [sinergym/envs/eplus_env.py:209-212]()

## Environment Lifecycle

The `EplusEnv` follows a standard Gymnasium lifecycle with additional EnergyPlus-specific state management:

### Initialization Phase

During construction, `EplusEnv` performs several setup tasks:

1. **Variable Definition**: Processes `time_variables`, `variables`, `meters`, `actuators`, and `context` parameters
2. **Space Creation**: Automatically generates observation space from variables; requires explicit action space definition
3. **Model Setup**: Initializes `ModelJSON` instance for building configuration management
4. **Simulator Creation**: Creates `EnergyPlus` simulator instance with communication queues
5. **Reward Configuration**: Instantiates specified reward function with provided parameters

```python
# Key initialization steps
self.observation_variables = self.time_variables + \
    list(self.variables.keys()) + list(self.meters.keys())
self.action_variables = list(self.actuators.keys())

self.model = ModelJSON(
    env_name=env_name,
    json_file=self.building_file,
    weather_files=self.weather_files,
    # ... other parameters
)

self.energyplus_simulator = EnergyPlus(
    name=env_name,
    obs_queue=self.obs_queue,
    # ... other queues and parameters
)
```

Sources: [sinergym/envs/eplus_env.py:108-172](), [sinergym/envs/eplus_env.py:217-223]()

### Episode Reset Process

The `reset()` method coordinates episode initialization:

1. **Episode Management**: Increments episode counter and resets timestep
2. **Simulator Control**: Stops previous simulation thread if running
3. **Working Directory Setup**: Creates new episode output directory via `ModelJSON`
4. **Building Adaptation**: Updates building model for selected weather file
5. **Weather Processing**: Applies weather variability if configured
6. **Simulator Launch**: Starts new EnergyPlus simulation with updated files
7. **Warmup Completion**: Waits for EnergyPlus warmup to complete
8. **Initial Observation**: Retrieves first observation from simulation

Sources: [sinergym/envs/eplus_env.py:231-328]()

### Step Execution

The `step()` method implements the core interaction loop:

1. **Action Validation**: Ensures action conforms to defined action space
2. **Simulation Status Check**: Verifies EnergyPlus simulator is running correctly
3. **Action Transmission**: Sends action to EnergyPlus via `act_queue`
4. **Observation Retrieval**: Receives new state from `obs_queue` and `info_queue`
5. **Reward Calculation**: Computes reward using configured reward function
6. **Termination Logic**: Determines if episode should end based on simulation status

Sources: [sinergym/envs/eplus_env.py:333-408]()

## Configuration and Variable Management

`EplusEnv` supports flexible configuration of simulation variables and building parameters:

### Variable Categories

| Category | Parameter | Purpose | Data Structure |
|----------|-----------|---------|----------------|
| Time Variables | `time_variables` | EnergyPlus time API methods | `List[str]` |
| Output Variables | `variables` | EnergyPlus Output:Variable entries | `Dict[str, Tuple[str, str]]` |
| Meters | `meters` | EnergyPlus Output:Meter entries | `Dict[str, str]` |
| Actuators | `actuators` | Controllable building components | `Dict[str, Tuple[str, str, str]]` |
| Context | `context` | Real-time building parameters | `Dict[str, Tuple[str, str, str]]` |

### Space Definitions

The environment automatically constructs observation and action spaces based on variable definitions:

```python
# Observation space construction
self.observation_variables = self.time_variables + \
    list(self.variables.keys()) + list(self.meters.keys())

# Action space must be explicitly provided
self._action_space = action_space  # gym.spaces.Box instance
```

The observation space uses a `gym.spaces.Box` with bounds determined by the environment type, while action space bounds must align with the actuator definitions.

Sources: [sinergym/envs/eplus_env.py:118-121](), [sinergym/envs/eplus_env.py:187-206](), [sinergym/envs/eplus_env.py:466-485]()

## Communication Interface

`EplusEnv` communicates with EnergyPlus through thread-safe queues:

### Queue System

- **`obs_queue`**: Receives observation data from EnergyPlus
- **`info_queue`**: Receives metadata and simulation information  
- **`act_queue`**: Sends action commands to EnergyPlus
- **`context_queue`**: Sends real-time context updates

### Context Management

The `update_context()` method allows real-time modification of building parameters outside the standard Gymnasium control flow:

```python
def update_context(self, context_values: Union[np.ndarray, List[float]]) -> None:
    """Update real-time building context (actuators not controlled by agent)."""
    try:
        self.context_queue.put(context_values, block=False)
        self.last_context = context_values
    except Full:
        self.logger.warning(f'Context queue is full, update will be skipped.')
```

This enables dynamic modification of occupancy levels, lighting conditions, or other building parameters during simulation.

Sources: [sinergym/envs/eplus_env.py:145-154](), [sinergym/envs/eplus_env.py:432-451]()

## Error Handling and Validation

`EplusEnv` includes comprehensive validation and error handling:

### Environment Validation

The `_check_eplus_env()` method verifies environment consistency:

- **Observation Space Consistency**: Ensures observation variable count matches space dimensions
- **Action Space Consistency**: Validates action variable count against space dimensions  
- **Weather Variability Parameters**: Checks Ornstein-Uhlenbeck process parameter validity

### Runtime Error Handling

- **Simulation Failures**: Detects EnergyPlus exit codes and raises appropriate exceptions
- **Queue Timeouts**: Handles communication timeouts with fallback to last known values
- **Action Validation**: Verifies actions conform to defined action space before transmission

Sources: [sinergym/envs/eplus_env.py:466-521](), [sinergym/envs/eplus_env.py:357-389]()

## Integration Points

`EplusEnv` serves as the integration hub for Sinergym's modular architecture:

- **ModelJSON Integration**: Delegates building configuration and adaptation tasks
- **Reward System Integration**: Supports pluggable reward functions through standard interface
- **Wrapper Compatibility**: Provides standard Gymnasium interface for wrapper ecosystem
- **Logging Integration**: Maintains episode and timestep counters for logging systems

The class design emphasizes modularity and extensibility while maintaining the standard Gymnasium environment contract.

Sources: [sinergym/envs/eplus_env.py:129-137](), [sinergym/envs/eplus_env.py:209-212](), [sinergym/envs/eplus_env.py:457-464]()

---

# Page: Building Configuration (ModelJSON)

# Building Configuration (ModelJSON)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sinergym/__init__.py](sinergym/__init__.py)
- [sinergym/config/modeling.py](sinergym/config/modeling.py)
- [sinergym/data/default_configuration/1ZoneDataCenterCRAC_wApproachTemp.yaml](sinergym/data/default_configuration/1ZoneDataCenterCRAC_wApproachTemp.yaml)
- [sinergym/data/default_configuration/2ZoneDataCenterHVAC_wEconomizer.yaml](sinergym/data/default_configuration/2ZoneDataCenterHVAC_wEconomizer.yaml)
- [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml](sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml)
- [sinergym/data/default_configuration/ASHRAE901_OfficeMedium_STD2019_Denver.yaml](sinergym/data/default_configuration/ASHRAE901_OfficeMedium_STD2019_Denver.yaml)
- [sinergym/data/default_configuration/ASHRAE901_Warehouse_STD2019_Denver.yaml](sinergym/data/default_configuration/ASHRAE901_Warehouse_STD2019_Denver.yaml)
- [sinergym/data/default_configuration/LrgOff_GridStorageScheduled.yaml](sinergym/data/default_configuration/LrgOff_GridStorageScheduled.yaml)
- [sinergym/data/default_configuration/ShopWithPVandBattery.yaml](sinergym/data/default_configuration/ShopWithPVandBattery.yaml)
- [sinergym/data/default_configuration/radiant_residential_building.yaml](sinergym/data/default_configuration/radiant_residential_building.yaml)
- [sinergym/simulators/eplus.py](sinergym/simulators/eplus.py)
- [sinergym/utils/common.py](sinergym/utils/common.py)
- [tests/test_common.py](tests/test_common.py)
- [tests/test_modeling.py](tests/test_modeling.py)
- [tests/test_simulator.py](tests/test_simulator.py)

</details>



This document covers the `ModelJSON` system in Sinergym, which is responsible for managing building energy models, weather data, and simulation configurations. The `ModelJSON` class serves as the central component for loading, adapting, and preparing building models for EnergyPlus simulation execution.

For information about the core environment interface, see [Environment System (EplusEnv)](#3.1). For details about EnergyPlus simulation execution, see [Simulation Engine Integration](#3.3).

## Purpose and Scope

The `ModelJSON` class provides a comprehensive building model management system that:

- Loads and manages epJSON building model files
- Integrates weather data (EPW files) with building models  
- Adapts building configurations for specific simulation requirements
- Manages output variables, meters, and actuators
- Handles episode directory structure and file organization
- Applies weather variability using stochastic processes

The system abstracts the complexity of EnergyPlus file management and provides a clean interface for dynamic building model configuration.

Sources: [sinergym/config/modeling.py:29-52]()

## Core Architecture

```mermaid
graph TB
    subgraph "Configuration Input"
        A["YAML Configuration"]
        B["epJSON Building File"] 
        C["EPW Weather Files"]
        D["Building Config Dict"]
    end
    
    subgraph "ModelJSON Core"
        E["ModelJSON.__init__()"]
        F["self.building (Dict)"]
        G["self.weather_data (Weather)"]
        H["self.ddy_model (IDF)"]
        I["self.schedulers (Dict)"]
        J["self.runperiod (Dict)"]
    end
    
    subgraph "Adaptation Methods"
        K["adapt_building_to_epw()"]
        L["adapt_building_to_variables()"]
        M["adapt_building_to_meters()"]
        N["adapt_building_to_config()"]
    end
    
    subgraph "File Management"
        O["workspace_path"]
        P["episode_path"]
        Q["save_building_model()"]
        R["apply_weather_variability()"]
    end
    
    subgraph "Output"
        S["Adapted epJSON"]
        T["Modified EPW (optional)"]
        U["Episode Directory"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    E --> G
    E --> H
    E --> I
    E --> J
    
    F --> K
    F --> L
    F --> M
    F --> N
    
    K --> Q
    L --> Q
    M --> Q
    N --> Q
    
    O --> U
    P --> U
    Q --> S
    R --> T
```

The `ModelJSON` class operates through a clear workflow: configuration inputs are processed during initialization, building models are adapted based on requirements, and output files are generated in organized episode directories.

Sources: [sinergym/config/modeling.py:58-158](), [sinergym/config/modeling.py:294-320]()

## Building Model Management

### Model Loading and Structure

The `ModelJSON` class loads epJSON building models as Python dictionaries, enabling programmatic manipulation of EnergyPlus building definitions:

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| `self.building` | Main epJSON dictionary | [sinergym/config/modeling.py:104-106]() |
| `self.zone_names` | List of thermal zones | [sinergym/config/modeling.py:131]() |
| `self.schedulers` | Available schedule objects | [sinergym/config/modeling.py:133]() |

```mermaid
graph LR
    subgraph "epJSON Structure"
        A["building['Zone']"]
        B["building['Schedule:Compact']"]
        C["building['RunPeriod']"]
        D["building['Timestep']"]
        E["building['Output:Variable']"]
        F["building['Output:Meter']"]
    end
    
    subgraph "ModelJSON Attributes"
        G["zone_names"]
        H["schedulers"]
        I["runperiod"]
        J["timestep_per_episode"]
        K["_variables"]
        L["_meters"]
    end
    
    A --> G
    B --> H
    C --> I
    D --> J
    E --> K
    F --> L
```

### Building Model Adaptation

The system provides several adaptation methods to modify building models for specific simulation needs:

**Variable Adaptation**: The `adapt_building_to_variables()` method replaces default Output:Variable entries with custom specifications:

```mermaid
graph TD
    A["self._variables (Dict)"] --> B["adapt_building_to_variables()"]
    B --> C["Clear existing Output:Variable"]
    B --> D["Generate new Output:Variable entries"]
    D --> E["Set reporting_frequency: 'Timestep'"]
    E --> F["Update self.building['Output:Variable']"]
```

**Meter Adaptation**: The `adapt_building_to_meters()` method configures Output:Meter specifications for energy consumption monitoring.

**Configuration Adaptation**: The `adapt_building_to_config()` method applies building-specific configurations like timesteps per hour and simulation run periods.

Sources: [sinergym/config/modeling.py:202-293](), [tests/test_modeling.py:82-129]()

## Weather Data Integration

### Weather File Management

The `ModelJSON` system integrates weather data through EPW and DDY file management:

```mermaid
graph TB
    subgraph "Weather Input"
        A["weather_files (List[str])"]
        B["Random Selection"]
        C["_weather_path (EPW)"]
        D["_ddy_path (DDY)"]
    end
    
    subgraph "Weather Objects"
        E["weather_data (Weather)"]
        F["ddy_model (IDF)"]
    end
    
    subgraph "Building Adaptation"
        G["adapt_building_to_epw()"]
        H["Site:Location Update"]
        I["SizingPeriod:DesignDay Update"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    D --> F
    
    E --> G
    F --> G
    G --> H
    G --> I
```

### Weather Variability

The system supports stochastic weather generation using the Ornstein-Uhlenbeck process:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `apply_weather_variability()` | Generate modified EPW files | `weather_variability: Dict[str, Tuple[float, float, float]]` |
| `ornstein_uhlenbeck_process()` | Apply noise to weather data | `sigma`, `mu`, `tau` for each weather variable |

The weather variability configuration allows specification of noise parameters for different weather variables like dry bulb temperature and wind speed.

Sources: [sinergym/config/modeling.py:326-408](), [sinergym/utils/common.py:367-408](), [tests/test_modeling.py:205-244]()

## Episode and Directory Management

### Workspace Structure

The `ModelJSON` class manages a hierarchical directory structure for simulation episodes:

```mermaid
graph TD
    A["CWD (Current Working Directory)"] --> B["workspace_path"]
    B --> C["{env_name}-res{id}"]
    C --> D["episode_path"]
    D --> E["episode-{id}"]
    E --> F["Modified epJSON File"]
    E --> G["Modified EPW File (if variability)"]
    E --> H["Simulation Outputs"]
```

### Directory Management Methods

| Method | Purpose | Key Features |
|--------|---------|--------------|
| `_set_workspace_dir()` | Create workspace directory | Thread-safe with file locking |
| `set_episode_working_dir()` | Create episode directory | Auto-cleanup of old episodes |
| `_rm_past_history_dir()` | Remove old episodes | Maintains `max_ep_store` limit |

The system uses file locking to prevent race conditions during parallel execution and automatically manages storage limits by removing old episode directories.

Sources: [sinergym/config/modeling.py:512-657](), [tests/test_modeling.py:296-343]()

## Configuration Validation and Error Handling

### Configuration Checking

The `_check_eplus_config()` method validates configuration parameters:

```mermaid
graph TD
    A["_check_eplus_config()"] --> B["Validate Weather Files"]
    A --> C["Check Building Config"]
    B --> D["FileNotFoundError if missing"]
    C --> E["Validate timesteps_per_hour > 0"]
    C --> F["Validate runperiod tuple length = 6"]
    C --> G["Check runperiod type (tuple/list)"]
```

### Scheduler Information Extraction

The `get_schedulers()` method extracts available schedulers from the building model:

| Component | Description | Structure |
|-----------|-------------|-----------|
| Schedule Detection | Finds Schedule:Compact and Schedule:Year objects | `self.building['Schedule:Compact']` |
| Usage Mapping | Maps where each scheduler is referenced | `{scheduler_name: {object_name: {field_name, table_name}}}` |
| Type Information | Extracts schedule type limits | `schedule_type_limits_name` |

Sources: [sinergym/config/modeling.py:662-703](), [sinergym/config/modeling.py:414-452](), [tests/test_modeling.py:157-186]()

## Integration with Core System

### Connection to EplusEnv

The `ModelJSON` class integrates with the core `EplusEnv` through several key interfaces:

```mermaid
graph LR
    subgraph "EplusEnv"
        A["env_name"]
        B["variables"]
        C["meters"] 
        D["building_config"]
    end
    
    subgraph "ModelJSON"
        E["__init__()"]
        F["adapted building model"]
        G["episode_path"]
        H["weather_path"]
    end
    
    subgraph "EnergyPlus Simulator"
        I["building_path"]
        J["weather_path"]
        K["output_path"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    E --> G
    E --> H
    
    F --> I
    H --> J
    G --> K
```

### Property Interfaces

The `ModelJSON` class exposes key paths through property methods:

| Property | Returns | Usage |
|----------|---------|-------|
| `building_path` | `self._json_path` | Source epJSON file path |
| `weather_path` | `self._weather_path` | Current EPW file path |  
| `ddy_path` | `self._ddy_path` | Design day file path |
| `idd_path` | `self._idd` | EnergyPlus IDD file path |

Sources: [sinergym/config/modeling.py:708-723](), [sinergym/simulators/eplus.py:99-101]()

---

# Page: Simulation Engine Integration

# Simulation Engine Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/pages/environments.rst](docs/source/pages/environments.rst)
- [docs/source/pages/wrappers.rst](docs/source/pages/wrappers.rst)
- [pyproject.toml](pyproject.toml)
- [sinergym/__init__.py](sinergym/__init__.py)
- [sinergym/config/modeling.py](sinergym/config/modeling.py)
- [sinergym/envs/eplus_env.py](sinergym/envs/eplus_env.py)
- [sinergym/simulators/eplus.py](sinergym/simulators/eplus.py)
- [sinergym/utils/common.py](sinergym/utils/common.py)
- [sinergym/utils/wrappers.py](sinergym/utils/wrappers.py)
- [sinergym/version.txt](sinergym/version.txt)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_common.py](tests/test_common.py)
- [tests/test_env.py](tests/test_env.py)
- [tests/test_modeling.py](tests/test_modeling.py)
- [tests/test_simulator.py](tests/test_simulator.py)
- [tests/test_wrapper.py](tests/test_wrapper.py)

</details>



This document explains how Sinergym integrates with the EnergyPlus simulation engine to provide a Gymnasium-compatible environment for building energy simulation. It covers the core simulation lifecycle, thread management, and communication protocols between Sinergym and EnergyPlus.

For information about building configuration and model management, see [Building Configuration (ModelJSON)](#3.2). For details about the environment interface itself, see [Environment System (EplusEnv)](#3.1).

## Overview

Sinergym's simulation engine integration enables seamless communication between reinforcement learning agents and EnergyPlus simulations. The integration is built around three core components: the `EplusEnv` environment wrapper, the `EnergyPlus` simulator class, and queue-based inter-thread communication. This architecture allows EnergyPlus to run in a separate thread while maintaining thread-safe communication with the RL environment.

## Core Integration Architecture

The simulation engine integration follows a multi-threaded architecture where EnergyPlus runs independently from the main environment thread:

### Main Integration Components

```mermaid
graph TB
    subgraph "Main Thread"
        A["EplusEnv"]
        B["ModelJSON"]
    end
    
    subgraph "EnergyPlus Thread"
        C["EnergyPlus Simulator"]
        D["pyenergyplus API"]
    end
    
    subgraph "Communication Layer"
        E["obs_queue"]
        F["act_queue"] 
        G["info_queue"]
        H["context_queue"]
        I["warmup_queue"]
    end
    
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
```

**Core Integration Flow**

Sources: [sinergym/envs/eplus_env.py:160-172](), [sinergym/simulators/eplus.py:29-104]()

### Thread Management and Communication

The integration uses a queue-based communication system to ensure thread safety between the main environment thread and the EnergyPlus simulation thread:

```mermaid
sequenceDiagram
    participant Agent
    participant EplusEnv
    participant Queue as "Communication Queues"
    participant EnergyPlus as "EnergyPlus Thread"
    
    Agent->>EplusEnv: env.reset()
    EplusEnv->>EnergyPlus: start(building_path, weather_path, output_path)
    EnergyPlus->>Queue: warmup_complete signal
    EplusEnv->>Queue: wait for warmup_complete
    EnergyPlus->>Queue: put(observation, info)
    EplusEnv->>Queue: get(observation, info)
    EplusEnv-->>Agent: return observation, info
    
    Agent->>EplusEnv: env.step(action)
    EplusEnv->>Queue: put(action)
    EnergyPlus->>Queue: get(action)
    EnergyPlus->>Queue: put(next_observation, reward_info)
    EplusEnv->>Queue: get(next_observation, reward_info)
    EplusEnv-->>Agent: return observation, reward, terminated, truncated, info
```

**Queue-Based Communication Protocol**

Sources: [sinergym/envs/eplus_env.py:146-149](), [sinergym/simulators/eplus.py:60-68]()

## Simulation Lifecycle Management

### Environment Initialization

The simulation engine integration begins during environment initialization where the core components are set up:

```mermaid
graph LR
    A["EplusEnv.__init__()"] --> B["ModelJSON creation"]
    B --> C["EnergyPlus simulator creation"]
    C --> D["Queue initialization"]
    D --> E["Action/observation spaces setup"]
    E --> F["Ready for reset()"]
```

**Environment Initialization Flow**

During initialization, `EplusEnv` creates the `ModelJSON` instance for building management and the `EnergyPlus` simulator instance. Five communication queues are established: `obs_queue`, `act_queue`, `info_queue`, `context_queue`, and `warmup_queue`.

Sources: [sinergym/envs/eplus_env.py:129-172]()

### Episode Reset Process

The episode reset process involves preparing the building model, weather data, and starting the EnergyPlus simulation:

```mermaid
flowchart TD
    A["env.reset() called"] --> B["Increment episode counter"]
    B --> C["Stop previous EnergyPlus thread"]
    C --> D["model.set_episode_working_dir()"]
    D --> E["model.update_weather_path()"]
    E --> F["model.adapt_building_to_epw()"]
    F --> G["model.save_building_model()"]
    G --> H["model.apply_weather_variability()"]
    H --> I["energyplus_simulator.start()"]
    I --> J["Wait for warmup_complete"]
    J --> K["Get first observation"]
    K --> L["Return observation, info"]
```

**Episode Reset Sequence**

The reset process ensures that each episode uses properly configured building and weather files. The `ModelJSON` class handles file preparation while the `EnergyPlus` simulator manages the actual simulation startup.

Sources: [sinergym/envs/eplus_env.py:231-328](), [sinergym/config/modeling.py:584-615]()

### Step Execution Process

Each environment step involves action transmission to EnergyPlus and observation retrieval:

```mermaid
flowchart TD
    A["env.step(action) called"] --> B["Validate action space"]
    B --> C["Check simulation status"]
    C --> D{"Simulation complete?"}
    D -->|Yes| E["Return truncated=True"]
    D -->|No| F["act_queue.put(action)"]
    F --> G["obs_queue.get() with timeout"]
    G --> H["info_queue.get() with timeout"]
    H --> I["Calculate reward"]
    I --> J["Return obs, reward, terminated, truncated, info"]
```

**Step Execution Flow**

The step process includes validation, action queuing, and observation retrieval with timeout handling for robust operation.

Sources: [sinergym/envs/eplus_env.py:333-430]()

## EnergyPlus Simulator Integration

### Simulator Thread Management

The `EnergyPlus` class manages the EnergyPlus simulation in a separate thread using the pyenergyplus API:

```mermaid
graph TB
    subgraph "EnergyPlus Simulator"
        A["start() method"]
        B["API state creation"]
        C["Callback registration"]
        D["Thread creation"]
        E["_run_energyplus()"]
    end
    
    subgraph "Callbacks"
        F["_warmup_complete()"]
        G["_collect_obs_and_info()"]
        H["_process_action()"]
        I["_process_context()"]
        J["_progress_update()"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    C --> F
    C --> G
    C --> H
    C --> I
    C --> J
```

**EnergyPlus Simulator Architecture**

The simulator registers multiple callbacks with the EnergyPlus API to handle different simulation events and maintain communication with the environment.

Sources: [sinergym/simulators/eplus.py:108-183]()

### Callback System

The EnergyPlus integration uses a callback system to handle simulation events:

| Callback | Purpose | Queue Used |
|----------|---------|------------|
| `_warmup_complete` | Signal end of warmup period | `warmup_queue` |
| `_collect_obs_and_info` | Gather observations and metadata | `obs_queue`, `info_queue` |
| `_process_action` | Apply actions to simulation | `act_queue` |
| `_process_context` | Apply context changes | `context_queue` |
| `_progress_update` | Update simulation progress | N/A |

Sources: [sinergym/simulators/eplus.py:141-158]()

### Handler Initialization

The simulator initializes handlers for variables, meters, and actuators during the first callback execution:

```mermaid
flowchart TD
    A["First callback triggered"] --> B{"Handlers initialized?"}
    B -->|No| C["Initialize variable handlers"]
    C --> D["Initialize meter handlers"]
    D --> E["Initialize actuator handlers"]
    E --> F["Initialize context handlers"]
    F --> G["Set initialized_handlers = True"]
    G --> H["Set system_ready = True"]
    B -->|Yes| I["Process callback normally"]
    H --> I
```

**Handler Initialization Process**

Handler initialization occurs during the first EnergyPlus callback to ensure the simulation is fully ready before attempting to read/write values.

Sources: [sinergym/simulators/eplus.py:282-343]()

## Communication Protocol Details

### Queue-Based Message Passing

The integration relies on five distinct queues for different types of communication:

```mermaid
graph LR
    subgraph "Environment Side"
        A["EplusEnv"]
    end
    
    subgraph "Queues (maxsize=1)"
        B["obs_queue"]
        C["act_queue"]
        D["info_queue"]
        E["context_queue"]
        F["warmup_queue"]
    end
    
    subgraph "Simulator Side"
        G["EnergyPlus Thread"]
    end
    
    A -->|"put(action)"| C
    C -->|"get(action)"| G
    G -->|"put(obs)"| B
    B -->|"get(obs)"| A
    G -->|"put(info)"| D
    D -->|"get(info)"| A
    A -->|"put(context)"| E
    E -->|"get(context)"| G
    G -->|"put(signal)"| F
    F -->|"get(signal)"| A
```

**Queue Communication Architecture**

Each queue has a maximum size of 1 to ensure tight synchronization between environment steps and simulation timesteps.

Sources: [sinergym/envs/eplus_env.py:146-149](), [sinergym/simulators/eplus.py:60-68]()

### Error Handling and Timeout Management

The communication system includes robust error handling for various failure scenarios:

```mermaid
flowchart TD
    A["Queue operation"] --> B{"Timeout occurred?"}
    B -->|Yes| C["Handle Empty exception"]
    B -->|No| D["Process data normally"]
    C --> E["Log warning"]
    E --> F["Return cached/default data"]
    D --> G["Continue normal operation"]
    
    H["Simulation failure"] --> I["Check exit_code"]
    I --> J{"Exit code != 0?"}
    J -->|Yes| K["Raise RuntimeError"]
    J -->|No| L["Continue operation"]
```

**Error Handling Strategy**

The system handles timeouts gracefully by using cached observations and provides clear error reporting for simulation failures.

Sources: [sinergym/envs/eplus_env.py:305-327](), [sinergym/envs/eplus_env.py:357-363]()

## Integration with Building Models

### ModelJSON Integration

The `ModelJSON` class provides the bridge between Sinergym configurations and EnergyPlus-compatible building models:

```mermaid
graph TB
    subgraph "ModelJSON Responsibilities"
        A["Building file adaptation"]
        B["Weather file management"]
        C["Variable/meter configuration"]
        D["Episode directory management"]
        E["Weather variability application"]
    end
    
    subgraph "EnergyPlus Requirements"
        F["epJSON building file"]
        G["EPW weather file"]
        H["Output:Variable entries"]
        I["Output:Meter entries"]
        J["Working directory"]
    end
    
    A --> F
    B --> G
    C --> H
    C --> I
    D --> J
    E --> G
```

**ModelJSON to EnergyPlus Mapping**

The `ModelJSON` class automatically adapts Sinergym configurations to meet EnergyPlus requirements, including building model updates and weather file preparation.

Sources: [sinergym/config/modeling.py:163-292](), [sinergym/config/modeling.py:325-408]()

### File Management Integration

The integration includes comprehensive file management for each simulation episode:

| File Type | Source | Destination | Purpose |
|-----------|--------|-------------|---------|
| Building Model | Original epJSON | Episode directory | Configured for specific episode |
| Weather Data | Original EPW | Episode directory | With optional variability |
| Output Files | EnergyPlus | Episode directory | Simulation results |

Sources: [sinergym/config/modeling.py:294-320](), [sinergym/config/modeling.py:355-408]()

## Thread Lifecycle and Cleanup

### Simulation Termination

The simulation engine provides clean termination handling:

```mermaid
flowchart TD
    A["env.close() or simulation end"] --> B["energyplus_simulator.stop()"]
    B --> C["Set simulation_complete = True"]
    C --> D["Unblock action queue if needed"]
    D --> E["Join EnergyPlus thread"]
    E --> F["Flush all queues"]
    F --> G["Clear API callbacks"]
    G --> H["Delete EnergyPlus state"]
    H --> I["Reset simulator attributes"]
```

**Clean Termination Process**

The termination process ensures proper cleanup of threads, queues, and API resources to prevent memory leaks and enable multiple simulation runs.

Sources: [sinergym/simulators/eplus.py:185-220]()

### Resource Management

The integration includes automatic resource management for long-running experiments:

- **Thread cleanup**: Automatic joining and deletion of completed threads
- **Queue flushing**: Clearing of all communication queues on reset
- **State management**: Proper cleanup of EnergyPlus API states
- **File management**: Automatic cleanup of old episode directories based on `max_ep_store`

Sources: [sinergym/simulators/eplus.py:185-220](), [sinergym/config/modeling.py:617-654]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/doc_theme.css](docs/source/_static/doc_theme.css)
- [docs/source/_static/reward_structure.png](docs/source/_static/reward_structure.png)
- [docs/source/_static/reward_terms.png](docs/source/_static/reward_terms.png)
- [docs/source/pages/buildings.rst](docs/source/pages/buildings.rst)
- [sinergym/data/default_configuration/1ZoneDataCenterCRAC_wApproachTemp.yaml](sinergym/data/default_configuration/1ZoneDataCenterCRAC_wApproachTemp.yaml)
- [sinergym/data/default_configuration/2ZoneDataCenterHVAC_wEconomizer.yaml](sinergym/data/default_configuration/2ZoneDataCenterHVAC_wEconomizer.yaml)
- [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml](sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml)
- [sinergym/data/default_configuration/ASHRAE901_OfficeMedium_STD2019_Denver.yaml](sinergym/data/default_configuration/ASHRAE901_OfficeMedium_STD2019_Denver.yaml)
- [sinergym/data/default_configuration/ASHRAE901_Warehouse_STD2019_Denver.yaml](sinergym/data/default_configuration/ASHRAE901_Warehouse_STD2019_Denver.yaml)
- [sinergym/data/default_configuration/LrgOff_GridStorageScheduled.yaml](sinergym/data/default_configuration/LrgOff_GridStorageScheduled.yaml)
- [sinergym/data/default_configuration/ShopWithPVandBattery.yaml](sinergym/data/default_configuration/ShopWithPVandBattery.yaml)
- [sinergym/data/default_configuration/radiant_residential_building.yaml](sinergym/data/default_configuration/radiant_residential_building.yaml)

</details>



This page provides a comprehensive guide to configuring simulation environments in Sinergym. It covers the YAML-based configuration system that defines building models, weather specifications, observation and action spaces, and reward functions. For specific information about available building models and their characteristics, see [Building Models](#4.1). For detailed information about defining and customizing action and observation spaces, see [Action and Observation Spaces](#4.2).

## Configuration System Overview

Sinergym uses a YAML-based configuration system to define simulation environments. Each environment is specified through a configuration file that integrates multiple components: building models, weather data, observation variables, action spaces, and reward functions. The configuration system provides a declarative approach to environment setup, enabling reproducible and customizable simulations.

## Configuration Architecture

```mermaid
graph TD
    A["YAML Configuration Files"] --> B["ModelJSON Manager"]
    B --> C["Building Model Loader"]
    B --> D["Weather Data Processor"]
    B --> E["Variable Manager"]
    B --> F["Action Space Definition"]
    
    C --> |"building_file"| G["EnergyPlus Building Models"]
    D --> |"weather_specification"| H["Weather Files (.epw)"]
    E --> |"variables, meters"| I["Observation Space"]
    F --> |"actuators, action_space"| J["Action Space"]
    
    G --> K["EplusEnv Environment"]
    H --> K
    I --> K
    J --> K
    
    L["Reward Configuration"] --> |"reward, reward_kwargs"| M["Reward Functions"]
    M --> K
    
    N["Context Variables"] --> |"context"| K
    O["Weather Variability"] --> |"weather_variability"| D
```

Sources: [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:1-153](), [sinergym/data/default_configuration/LrgOff_GridStorageScheduled.yaml:1-231]()

## YAML Configuration Structure

The configuration files follow a standardized structure with clearly defined sections. Each section serves a specific purpose in the environment setup process.

### Core Configuration Sections

| Section | Purpose | Required |
|---------|---------|----------|
| `id_base` | Environment identifier base name | Yes |
| `building_file` | EnergyPlus building model file | Yes |
| `weather_specification` | Weather files and climate zones | Yes |
| `variables` | Observation variables from EnergyPlus | Yes |
| `actuators` | Controllable building systems | Yes |
| `action_space` | RL action space definition | Yes |
| `reward` | Reward function specification | Yes |
| `building_config` | Building model modifications | No |
| `weather_variability` | Stochastic weather parameters | No |
| `context` | Dynamic runtime variables | No |

Sources: [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:1-153](), [sinergym/data/default_configuration/2ZoneDataCenterHVAC_wEconomizer.yaml:1-178]()

## Configuration Workflow

```mermaid
flowchart TD
    A["Environment Creation Request"] --> B["Load YAML Configuration"]
    B --> C["Parse Configuration Sections"]
    C --> D["Validate Building File"]
    C --> E["Process Weather Specification"]
    C --> F["Define Observation Variables"]
    C --> G["Configure Action Actuators"]
    
    D --> |"building_file"| H["building_file: '5ZoneAutoDXVAV.epJSON'"]
    E --> |"weather_specification"| I["weather_files: ['USA_AZ_Davis-Monthan.AFB.722745_TMY3.epw']"]
    F --> |"variables"| J["'Zone Air Temperature': air_temperature"]
    G --> |"actuators"| K["'HTG-SETP-SCH': Heating_Setpoint_RL"]
    
    H --> L["ModelJSON Manager"]
    I --> L
    J --> L
    K --> L
    
    L --> M["Create EplusEnv Instance"]
    M --> N["Apply Reward Configuration"]
    N --> O["Setup Action/Observation Spaces"]
    O --> P["Environment Ready"]
```

Sources: [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:10-115](), [sinergym/data/default_configuration/ASHRAE901_OfficeMedium_STD2019_Denver.yaml:10-143]()

## Building and Weather Configuration

### Building Specification

The `building_file` parameter specifies the EnergyPlus model file (.epJSON format) that defines the building's physical characteristics, systems, and schedules.

```yaml
building_file: 5ZoneAutoDXVAV.epJSON
```

### Weather Specification

The `weather_specification` section defines multiple weather files and associated climate zone keys, enabling the creation of environment variants for different climates.

```yaml
weather_specification:
  weather_files:
    - USA_AZ_Davis-Monthan.AFB.722745_TMY3.epw
    - USA_NY_New.York-J.F.Kennedy.Intl.AP.744860_TMY3.epw
    - USA_WA_Port.Angeles-William.R.Fairchild.Intl.AP.727885_TMY3.epw
  keys:
    - hot
    - mixed
    - cool
```

### Weather Variability

Optional stochastic weather modifications can be applied to create probabilistic environments:

```yaml
weather_variability:
  Dry Bulb Temperature:
    - 1.0  # sigma
    - 0.0  # mu
    - 24.0 # tau
```

Sources: [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:13-37](), [sinergym/data/default_configuration/LrgOff_GridStorageScheduled.yaml:13-37]()

## Observation Variables Configuration

The observation space is defined through three categories of variables that provide environmental state information to the RL agent.

### Time Variables

EnergyPlus simulation time information:

```yaml
time_variables:
  - month
  - day_of_month
  - hour
```

### Output Variables

EnergyPlus output variables with custom naming and key specifications:

```yaml
variables:
  Site Outdoor Air DryBulb Temperature:
    variable_names: outdoor_temperature
    keys: Environment
  Zone Air Temperature:
    variable_names: air_temperature
    keys: SPACE5-1
```

### Meters

EnergyPlus meter variables for energy consumption tracking:

```yaml
meters:
  Electricity:HVAC: total_electricity_HVAC
```

Sources: [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:48-100](), [sinergym/data/default_configuration/1ZoneDataCenterCRAC_wApproachTemp.yaml:48-113]()

## Action Space Configuration

### Actuators

Controllable building systems are defined through EnergyPlus actuators:

```yaml
actuators:
  HTG-SETP-SCH:
    variable_name: Heating_Setpoint_RL
    element_type: Schedule:Compact
    value_type: Schedule Value
  CLG-SETP-SCH:
    variable_name: Cooling_Setpoint_RL
    element_type: Schedule:Compact
    value_type: Schedule Value
```

### Action Space Definition

The action space defines the valid range and structure of control actions:

```yaml
action_space: gym.spaces.Box(low=np.array([12.0, 23.25], dtype=np.float32), high=np.array([23.25, 30.0], dtype=np.float32), shape=(2,), dtype=np.float32)

action_space_discrete: gym.spaces.Discrete(10)
```

Sources: [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:106-126](), [sinergym/data/default_configuration/radiant_residential_building.yaml:209-247]()

## Reward Configuration

### Reward Function Specification

The reward function class and its parameters are defined to guide the RL agent's learning process:

```yaml
reward: sinergym.utils.rewards:LinearReward

reward_kwargs:
  temperature_variables:
    - air_temperature
  energy_variables:
    - HVAC_electricity_demand_rate
  range_comfort_winter:
    - 20.0
    - 23.5
  range_comfort_summer:
    - 23.0
    - 26.0
  energy_weight: 0.5
  lambda_energy: 1.0e-4
  lambda_temperature: 1.0
```

Sources: [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:131-152](), [sinergym/data/default_configuration/ASHRAE901_Warehouse_STD2019_Denver.yaml:138-159]()

## Advanced Configuration Features

### Context Variables

Dynamic variables that can be modified during runtime:

```yaml
context: {}
```

### Building Configuration Modifications

Optional modifications to building model parameters:

```yaml
building_config: null
```

### Episode Storage Management

Control over the number of stored episode directories:

```yaml
max_ep_store: 3
```

Sources: [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:26-119](), [sinergym/data/default_configuration/ShopWithPVandBattery.yaml:26-151]()

## Configuration Examples by Building Type

### Simple Building (5Zone)

A basic single-zone building with heating and cooling control:

```yaml
id_base: 5zone
building_file: 5ZoneAutoDXVAV.epJSON
action_space: gym.spaces.Box(low=np.array([12.0, 23.25]), high=np.array([23.25, 30.0]))
```

### Complex Building (Office Grid Storage)

A multi-zone office building with battery storage control:

```yaml
id_base: officegrid
building_file: LrgOff_GridStorageScheduled.epJSON
action_space: gym.spaces.Box(low=np.array([15.0, 22.5, 0.0, 0.0]), high=np.array([22.5, 30.0, 1.0, 1.0]))
```

### Specialized Building (Radiant Heating)

A residential building with radiant heating system:

```yaml
id_base: radiant
building_file: radiant_residential_building.epJSON
action_space: gym.spaces.Box(low=np.array([0.0, 0.0, 0.0, 0.0, 0.0, 25.0]), high=np.array([1.0, 1.0, 1.0, 1.0, 1.0, 45.0]))
only_discrete: true
```

Sources: [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:5-126](), [sinergym/data/default_configuration/LrgOff_GridStorageScheduled.yaml:5-186](), [sinergym/data/default_configuration/radiant_residential_building.yaml:5-247]()

---

# Page: Building Models

# Building Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/doc_theme.css](docs/source/_static/doc_theme.css)
- [docs/source/_static/reward_structure.png](docs/source/_static/reward_structure.png)
- [docs/source/_static/reward_terms.png](docs/source/_static/reward_terms.png)
- [docs/source/pages/buildings.rst](docs/source/pages/buildings.rst)
- [sinergym/data/buildings/1ZoneDataCenterCRAC_wApproachTemp.epJSON](sinergym/data/buildings/1ZoneDataCenterCRAC_wApproachTemp.epJSON)
- [sinergym/data/buildings/2ZoneDataCenterHVAC_wEconomizer.epJSON](sinergym/data/buildings/2ZoneDataCenterHVAC_wEconomizer.epJSON)
- [sinergym/data/buildings/5ZoneAutoDXVAV.epJSON](sinergym/data/buildings/5ZoneAutoDXVAV.epJSON)
- [sinergym/data/buildings/ASHRAE901_OfficeMedium_STD2019_Denver.epJSON](sinergym/data/buildings/ASHRAE901_OfficeMedium_STD2019_Denver.epJSON)
- [sinergym/data/buildings/ASHRAE901_Warehouse_STD2019_Denver.epJSON](sinergym/data/buildings/ASHRAE901_Warehouse_STD2019_Denver.epJSON)
- [sinergym/data/buildings/LrgOff_GridStorageScheduled.epJSON](sinergym/data/buildings/LrgOff_GridStorageScheduled.epJSON)
- [sinergym/data/buildings/ShopWithPVandBattery.epJSON](sinergym/data/buildings/ShopWithPVandBattery.epJSON)
- [sinergym/data/buildings/radiant_residential_building.epJSON](sinergym/data/buildings/radiant_residential_building.epJSON)

</details>



Building models in Sinergym represent the physical structures and systems that serve as the foundation for building energy simulation environments. These models define the building geometry, thermal properties, HVAC systems, and operational characteristics that determine how the building responds to control actions and environmental conditions. For information about how these models are configured and adapted during simulation, see [Building Configuration (ModelJSON)](#3.2).

## Overview of Available Building Models

Sinergym includes eight pre-configured building models, each representing different building types, scales, and use cases. These models are stored as EnergyPlus JSON (`.epJSON`) files in the [sinergym/data/buildings/]() directory and cover a range of applications from data centers to residential buildings.

### Building Model Architecture

```mermaid
graph TD
    subgraph "Building Model Files"
        epJSON1["1ZoneDataCenterCRAC_wApproachTemp.epJSON"]
        epJSON2["2ZoneDataCenterHVAC_wEconomizer.epJSON"]
        epJSON3["5ZoneAutoDXVAV.epJSON"]
        epJSON4["ASHRAE901_OfficeMedium_STD2019_Denver.epJSON"]
        epJSON5["ASHRAE901_Warehouse_STD2019_Denver.epJSON"]
        epJSON6["LrgOff_GridStorageScheduled.epJSON"]
        epJSON7["ShopWithPVandBattery.epJSON"]
        epJSON8["radiant_residential_building.epJSON"]
    end

    subgraph "ModelJSON System"
        ModelManager["ModelJSON Manager"]
        BuildingLoader["Building Model Loader"]
        VariableManager["Variable/Actuator Manager"]
    end

    subgraph "EnergyPlus Integration"
        EPlusAPI["EnergyPlus Python API"]
        SimulationEngine["Building Physics Engine"]
        HVACSystem["HVAC System Simulation"]
    end

    epJSON1 --> ModelManager
    epJSON2 --> ModelManager
    epJSON3 --> ModelManager
    epJSON4 --> ModelManager
    epJSON5 --> ModelManager
    epJSON6 --> ModelManager
    epJSON7 --> ModelManager
    epJSON8 --> ModelManager

    ModelManager --> BuildingLoader
    ModelManager --> VariableManager
    
    BuildingLoader --> EPlusAPI
    VariableManager --> EPlusAPI
    EPlusAPI --> SimulationEngine
    EPlusAPI --> HVACSystem
```

**Sources:** [sinergym/data/buildings/](), [docs/source/pages/buildings.rst:1-10]()

## Building Model Categories

The available building models can be categorized by their primary use case and complexity:

| Category | Building Models | Primary Use Case |
|----------|----------------|------------------|
| **Data Centers** | Small Datacenter, Datacenter | High-density computing cooling |
| **Commercial Office** | 5Zone, OfficeMedium, OfficeGridStorageSmoothing | General office building control |
| **Industrial** | Warehouse | Large-scale storage and logistics |
| **Retail/Mixed Use** | ShopWithVanBattery | Small commercial with energy storage |
| **Residential** | Radiant Residential | Residential heating systems |

### Building Model Integration Flow

```mermaid
graph LR
    subgraph "Configuration Layer"
        YAMLConfig["Environment YAML Config"]
        BuildingSpec["Building Specifications"]
    end

    subgraph "Model Processing"
        ModelJSON["ModelJSON.adapt_building_to_action_definition()"]
        WeatherProcessor["ModelJSON.adapt_building_to_weather()"]
        VariableExtractor["ModelJSON.get_current_variables()"]
    end

    subgraph "Simulation Layer"
        EplusEnv["EplusEnv"]
        EnergyPlusAPI["EnergyPlus Simulation"]
        ObservationSpace["Observation Space"]
        ActionSpace["Action Space"]
    end

    YAMLConfig --> ModelJSON
    BuildingSpec --> ModelJSON
    ModelJSON --> WeatherProcessor
    ModelJSON --> VariableExtractor
    
    WeatherProcessor --> EplusEnv
    VariableExtractor --> ObservationSpace
    VariableExtractor --> ActionSpace
    EplusEnv --> EnergyPlusAPI
```

**Sources:** [sinergym/envs/eplus_env.py](), [sinergym/utils/config.py](), [sinergym/utils/models.py]()

## Detailed Building Specifications

### Data Center Buildings

#### Small Datacenter (`1ZoneDataCenterCRAC_wApproachTemp.epJSON`)
- **Area:** Single zone data center model with air-cooled IT equipment
- **HVAC System:** CRAC system with Lieber DSE 125 and pumped refrigerant economizer
- **Key Features:** Server ITE object, fictional single-zone building with resistive walls
- **Control Variables:** Cooling return air setpoint, supply air setpoint

**Default Actuators:**
| Actuator | Variable Name | Element Type | Value Type |
|----------|---------------|--------------|------------|
| COOLING RETURN AIR SETPOINT SCHEDULE | `Cooling_Setpoint_RL` | Schedule:Compact | Schedule Value |
| SUPPLY AIR SETPOINT SCHEDULE | `Supply_Air_RL` | Schedule:Compact | Schedule Value |

#### Datacenter (`2ZoneDataCenterHVAC_wEconomizer.epJSON`)
- **Area:** 491.3 m² divided into West Zone and East Zone
- **HVAC System:** Air economizers, evaporative coolers, DX cooling coils, chilled water coils, VAV units
- **Key Features:** Asymmetrical zones, server heat generation, simultaneous setpoint control
- **Control Variables:** Heating setpoints, cooling setpoints

**Default Actuators:**
| Actuator | Variable Name | Element Type | Value Type |
|----------|---------------|--------------|------------|
| Heating Setpoints | `Heating_Setpoint_RL` | Schedule:Compact | Schedule Value |
| Cooling Setpoints | `Cooling_Setpoint_RL` | Schedule:Compact | Schedule Value |

**Sources:** [docs/source/pages/buildings.rst:12-76](), [sinergym/data/buildings/1ZoneDataCenterCRAC_wApproachTemp.epJSON:1-50](), [sinergym/data/buildings/2ZoneDataCenterHVAC_wEconomizer.epJSON:1-50]()

### Commercial Buildings

#### 5Zone (`5ZoneAutoDXVAV.epJSON`)
- **Area:** 463.6 m² single-story building with 5 zones (1 indoor, 4 outdoor)
- **HVAC System:** VAV package with DX cooling coil and gas heating coils
- **Key Features:** Fully auto-sized input, standard office layout
- **Control Variables:** Heating setpoint schedule, cooling setpoint schedule

#### OfficeMedium (`ASHRAE9012016_OfficeMedium.epJSON`)
- **Area:** 4,979.6 m² building with 3 floors
- **HVAC System:** Gas and electricity fuel types available
- **Key Features:** 4 perimeter zones and 1 core zone per floor
- **Control Variables:** Office heating schedule, office cooling schedule

#### OfficeGridStorageSmoothing (`LrgOff_GridStorageScheduled.epJSON`)
- **Area:** 46,320 m² large office building with 12 floors and basement
- **HVAC System:** Complex multi-zone system with 19 zones
- **Key Features:** Battery control for grid charging/discharging, basement, bot/mid/top levels
- **Control Variables:** Heating setpoint, cooling setpoint, charge rate, discharge rate

**Sources:** [docs/source/pages/buildings.rst:144-435](), [sinergym/data/buildings/5ZoneAutoDXVAV.epJSON:236-246](), [sinergym/data/buildings/ASHRAE901_OfficeMedium_STD2019_Denver.epJSON:1-50]()

### Industrial and Specialized Buildings

#### Warehouse (`ASHRAE901_Warehouse_STD2019_Denver.epJSON`)
- **Area:** 4,598 m² floor building divided into 3 zones
- **Zones:** Bulk storage, fine storage, office (with windows)
- **HVAC System:** Gas and electricity fuel types
- **Control Variables:** Office heating schedule, office cooling schedule

#### ShopWithVanBattery (`ShopWithPVandBattery.epJSON`)
- **Area:** 390.2 m² single-story building with 5 zones
- **Key Features:** Low-energy building with photovoltaic panels and electrical storage
- **HVAC System:** Complete HVAC system and water heating service
- **Control Variables:** Heating setpoint, cooling setpoint
- **Operation:** Small repair shop, Monday-Friday, 45 hours/week

**Sources:** [docs/source/pages/buildings.rst:205-384](), [sinergym/data/buildings/ASHRAE901_Warehouse_STD2019_Denver.epJSON:290-300](), [sinergym/data/buildings/ShopWithPVandBattery.epJSON:1-50]()

## Building Model Structure

### EnergyPlus JSON Components

Each building model `.epJSON` file contains structured definitions for:

```mermaid
graph TD
    subgraph "Building Definition"
        BuildingObj["Building Object"]
        Zones["Zone Objects"]
        Surfaces["BuildingSurface:Detailed"]
    end

    subgraph "HVAC System"
        AirLoop["AirLoopHVAC"]
        Equipment["HVAC Equipment"]
        Controllers["Controllers"]
    end

    subgraph "Thermal Properties"
        Materials["Material Objects"]
        Constructions["Construction Objects"]
        Schedules["Schedule Objects"]
    end

    subgraph "Control Interface"
        Actuators["EMS Actuators"]
        Sensors["EMS Sensors"]
        OutputVars["Output:Variable"]
    end

    BuildingObj --> Zones
    Zones --> Surfaces
    AirLoop --> Equipment
    Equipment --> Controllers
    Materials --> Constructions
    Actuators --> Controllers
    Sensors --> OutputVars
```

**Key EnergyPlus Objects:**
- `Building`: Global building properties ([example:107-116]())
- `Zone`: Thermal zone definitions 
- `BuildingSurface:Detailed`: Wall, floor, ceiling geometry
- `AirLoopHVAC`: Air system configuration
- `Schedule:Compact`: Time-based control schedules
- `Output:Variable`: Available observation variables

**Sources:** [sinergym/data/buildings/5ZoneAutoDXVAV.epJSON:236-246](), [sinergym/data/buildings/1ZoneDataCenterCRAC_wApproachTemp.epJSON:107-116]()

## Standard Observation Variables

All building models provide a consistent set of environmental and operational observation variables:

### Environmental Variables
| Variable | Base Variable Name | Description |
|----------|-------------------|-------------|
| Site Outdoor Air Drybulb Temperature | `outdoor_temperature` | External air temperature |
| Site Outdoor Air Relative Humidity | `outdoor_humidity` | External humidity level |
| Site Wind Speed | `wind_speed` | Wind velocity |
| Site Wind Direction | `wind_direction` | Wind direction |
| Site Diffuse Solar Radiation Rate per Area | `diffuse_solar_radiation` | Solar irradiance |
| Site Direct Solar Radiation Rate per Area | `direct_solar_radiation` | Direct solar energy |

### Thermal Control Variables
| Variable | Base Variable Name | Keys/Zones |
|----------|-------------------|------------|
| Zone Thermostat Heating Setpoint Temperature | `htg_setpoint` | Zone-specific |
| Zone Thermostat Cooling Setpoint Temperature | `clg_setpoint` | Zone-specific |
| Zone Air Temperature | `air_temperature` | Zone-specific |
| Zone Air Relative Humidity | `air_humidity` | Zone-specific |

### Energy Consumption Variables
| Variable | Base Variable Name | Description |
|----------|-------------------|-------------|
| Facility Total HVAC Electricity Demand Rate | `HVAC_electricity_demand_rate` | HVAC power consumption |
| Facility Total Building Electricity Demand Rate | `building_electricity_demand_rate` | Total building power |

**Sources:** [docs/source/pages/buildings.rst:35-70](), [docs/source/pages/buildings.rst:104-142]()

## Building Model Selection and Usage

Building models are selected through environment configuration files that specify the building file path and associated parameters. The `ModelJSON` system handles loading and adapting the building model for simulation use.

### Environment Configuration Example
```yaml
building_file: '5ZoneAutoDXVAV.epJSON'
weather_file: 'USA_PA_Pittsburgh-Allegheny.County.AP.725205_TMY3.epw'
action_variables:
  - Heating_Setpoint_RL
  - Cooling_Setpoint_RL
```

The building model integration process follows this flow:
1. Environment configuration specifies building file
2. `ModelJSON.adapt_building_to_action_definition()` configures actuators
3. `ModelJSON.adapt_building_to_weather()` applies weather data
4. EnergyPlus simulation engine loads the adapted model
5. Observation and action spaces are established based on model variables

**Sources:** [sinergym/utils/config.py](), [sinergym/utils/models.py](), [docs/source/pages/buildings.rst:5-10]()

---

# Page: Action and Observation Spaces

# Action and Observation Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sinergym/data/default_configuration/1ZoneDataCenterCRAC_wApproachTemp.yaml](sinergym/data/default_configuration/1ZoneDataCenterCRAC_wApproachTemp.yaml)
- [sinergym/data/default_configuration/2ZoneDataCenterHVAC_wEconomizer.yaml](sinergym/data/default_configuration/2ZoneDataCenterHVAC_wEconomizer.yaml)
- [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml](sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml)
- [sinergym/data/default_configuration/ASHRAE901_OfficeMedium_STD2019_Denver.yaml](sinergym/data/default_configuration/ASHRAE901_OfficeMedium_STD2019_Denver.yaml)
- [sinergym/data/default_configuration/ASHRAE901_Warehouse_STD2019_Denver.yaml](sinergym/data/default_configuration/ASHRAE901_Warehouse_STD2019_Denver.yaml)
- [sinergym/data/default_configuration/LrgOff_GridStorageScheduled.yaml](sinergym/data/default_configuration/LrgOff_GridStorageScheduled.yaml)
- [sinergym/data/default_configuration/ShopWithPVandBattery.yaml](sinergym/data/default_configuration/ShopWithPVandBattery.yaml)
- [sinergym/data/default_configuration/radiant_residential_building.yaml](sinergym/data/default_configuration/radiant_residential_building.yaml)
- [sinergym/utils/constants.py](sinergym/utils/constants.py)

</details>



This document describes how Sinergym defines and configures action and observation spaces for building energy simulation environments. It covers the structure of action spaces (both continuous and discrete), observation variables, and how these are configured across different building types.

For information about building models and their characteristics, see [Building Models](#4.1). For details about wrapper functionality that can modify these spaces, see [Wrapper System](#5).

## Action Space Architecture

Sinergym environments support both continuous and discrete action spaces, with building-specific configurations that define what can be controlled and the valid ranges for each control variable.

```mermaid
graph TB
    subgraph "Action Space Configuration"
        A["YAML Config Files"]
        B["action_space"]
        C["action_space_discrete"]
        D["actuators"]
        E["only_discrete"]
    end

    subgraph "Continuous Actions"
        F["gym.spaces.Box"]
        G["low bounds"]
        H["high bounds"]
        I["shape"]
    end

    subgraph "Discrete Actions"
        J["gym.spaces.Discrete"]
        K["gym.spaces.MultiDiscrete"]
        L["Discrete Mapping Functions"]
    end

    subgraph "Control Variables"
        M["Temperature Setpoints"]
        N["Battery Charge/Discharge"]
        O["Radiant System Controls"]
        P["Air Supply Controls"]
    end

    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> F
    F --> G
    F --> H
    F --> I
    
    C --> J
    C --> K
    C --> L
    
    D --> M
    D --> N
    D --> O
    D --> P

    L --> F
```

**Sources:** [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:122-126](), [sinergym/data/default_configuration/LrgOff_GridStorageScheduled.yaml:182-186](), [sinergym/utils/constants.py:41-59]()

### Continuous Action Spaces

Continuous action spaces are defined using `gym.spaces.Box` with specified bounds for each control variable. The configuration varies by building type:

| Building Type | Action Dimensions | Control Variables | Bounds |
|---------------|-------------------|-------------------|---------|
| 5Zone | 2 | Heating/Cooling Setpoints | [12.0-23.25], [23.25-30.0] |
| Office Grid | 4 | HVAC + Battery Control | [15.0-22.5], [22.5-30.0], [0.0-1.0], [0.0-1.0] |
| Datacenter | 2 | Return Air/Supply Air | [20.0-40.0], [5.0-15.0] |
| Radiant | 6 | Zone Controls + Water Temp | [0.0-1.0]×5, [25.0-45.0] |

**Sources:** [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:124](), [sinergym/data/default_configuration/LrgOff_GridStorageScheduled.yaml:184](), [sinergym/data/default_configuration/1ZoneDataCenterCRAC_wApproachTemp.yaml:138](), [sinergym/data/default_configuration/radiant_residential_building.yaml:243]()

### Discrete Action Spaces

Discrete actions are mapped to continuous values through predefined functions. The system supports both single discrete spaces and multi-discrete spaces:

```mermaid
graph LR
    subgraph "Discrete Action Processing"
        A["Discrete Action Input"]
        B["Mapping Function"]
        C["Continuous Action Output"]
        D["Actuator Control"]
    end

    subgraph "Mapping Functions"
        E["DEFAULT_5ZONE_DISCRETE_FUNCTION"]
        F["DEFAULT_DATACENTER_DISCRETE_FUNCTION"]
        G["DEFAULT_WAREHOUSE_DISCRETE_FUNCTION"]
        H["DEFAULT_OFFICE_DISCRETE_FUNCTION"]
        I["DEFAULT_RADIANT_DISCRETE_FUNCTION"]
    end

    A --> B
    B --> C
    C --> D
    
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
```

**Sources:** [sinergym/utils/constants.py:41-182]()

Example discrete mappings for the 5Zone environment:
- Action 0: [12, 30] (Heating: 12°C, Cooling: 30°C)
- Action 1: [13, 29] (Heating: 13°C, Cooling: 29°C)
- Action 9: [21, 23.25] (Heating: 21°C, Cooling: 23.25°C)

**Sources:** [sinergym/utils/constants.py:46-57]()

### Actuator Configuration

Actuators define the specific EnergyPlus elements that can be controlled. Each actuator specifies:

```yaml
actuators:
  HTGSETP_SCH:
    variable_name: Heating_Setpoint_RL
    element_type: Schedule:Compact
    value_type: Schedule Value
```

Common actuator types include:
- **Schedule Controls**: Heating/cooling setpoints, availability schedules
- **Battery Controls**: Charge/discharge rates for energy storage
- **HVAC Controls**: Air temperature, flow rates, system availability

**Sources:** [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:106-114](), [sinergym/data/default_configuration/LrgOff_GridStorageScheduled.yaml:158-174]()

## Observation Space Structure

Observation spaces are constructed from three categories of variables: time variables, output variables, and meters. The final observation space is a flattened array containing all configured variables.

```mermaid
graph TB
    subgraph "Observation Components"
        A["time_variables"]
        B["variables"]
        C["meters"]
    end

    subgraph "Time Variables"
        D["month"]
        E["day_of_month"]
        F["hour"]
    end

    subgraph "Output Variables"
        G["Weather Variables"]
        H["Zone Variables"]
        I["System Variables"]
        J["Energy Variables"]
    end

    subgraph "Variable Processing"
        K["EnergyPlus Output"]
        L["Variable Mapping"]
        M["Flattened Array"]
        N["Observation Space"]
    end

    A --> D
    A --> E
    A --> F

    B --> G
    B --> H
    B --> I
    B --> J

    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L
    L --> M
    M --> N
```

**Sources:** [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:48-52](), [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:56-95]()

### Time Variables

Time variables provide temporal context from the EnergyPlus Data Transfer API:

```yaml
time_variables:
  - month
  - day_of_month
  - hour
```

**Sources:** [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:49-52]()

### Output Variables

Output variables are mapped from EnergyPlus output variables with custom names and specific keys:

```yaml
variables:
  Site Outdoor Air DryBulb Temperature:
    variable_names: outdoor_temperature
    keys: Environment
  Zone Air Temperature:
    variable_names: air_temperature
    keys: SPACE5-1
```

Common variable categories:

| Category | Examples | Keys |
|----------|----------|------|
| Weather | Temperature, Humidity, Wind Speed | Environment |
| Zone Conditions | Air Temperature, Humidity, Occupancy | Zone Names |
| HVAC | Electricity Demand, Setpoints | Whole Building, Equipment |
| Energy Storage | Charge State, Power Flows | Battery Names |

**Sources:** [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:57-95](), [sinergym/data/default_configuration/LrgOff_GridStorageScheduled.yaml:56-148]()

### Meters

Meters provide aggregate energy consumption data:

```yaml
meters:
  Electricity:HVAC: total_electricity_HVAC
```

**Sources:** [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:98-99]()

## Building-Specific Configurations

Different building types require specialized action and observation spaces based on their systems and control requirements.

### Office Buildings

Office buildings typically control heating and cooling setpoints with extensive zone monitoring:

```yaml
# Action space for office building
action_space: gym.spaces.Box(
  low=np.array([15.0, 22.5], dtype=np.float32), 
  high=np.array([22.5, 30.0], dtype=np.float32), 
  shape=(2,), 
  dtype=np.float32
)

# Multiple zone temperature monitoring
Zone Air Temperature:
  variable_names: air_temperature
  keys:
    - Core_bottom
    - Core_mid
    - Core_top
    - Perimeter_bot_ZN_1
    # ... additional zones
```

**Sources:** [sinergym/data/default_configuration/ASHRAE901_OfficeMedium_STD2019_Denver.yaml:152](), [sinergym/data/default_configuration/ASHRAE901_OfficeMedium_STD2019_Denver.yaml:81-100]()

### Data Centers

Data centers focus on temperature and air supply control with specialized monitoring:

```yaml
# Specialized action space for data center
action_space: gym.spaces.Box(
  low=np.array([20.0, 5.0], dtype=np.float32), 
  high=np.array([40.0, 15.0], dtype=np.float32), 
  shape=(2,), 
  dtype=np.float32
)

# Data center specific variables
ITE CPU Electricity Rate:
  variable_names: cpu_demand_rate
  keys: DATA CENTER SERVERS
```

**Sources:** [sinergym/data/default_configuration/1ZoneDataCenterCRAC_wApproachTemp.yaml:138](), [sinergym/data/default_configuration/1ZoneDataCenterCRAC_wApproachTemp.yaml:99-101]()

### Radiant Systems

Radiant systems use discrete-only control with multi-dimensional action spaces:

```yaml
# Multi-dimensional discrete action space
action_space_discrete: gym.spaces.MultiDiscrete(nvec=np.array([2, 2, 2, 2, 2, 21]))
only_discrete: true

# Radiant system specific variables
Zone Radiant HVAC Outlet Temperature:
  variable_names: radiant_hvac_outlet_temperature
  keys:
    - FirstFloor:LivingRoom radiant surface
    - FirstFloor:Kitchen radiant surface
```

**Sources:** [sinergym/data/default_configuration/radiant_residential_building.yaml:245-247](), [sinergym/data/default_configuration/radiant_residential_building.yaml:148-155]()

---

# Page: Wrapper System

# Wrapper System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/pages/environments.rst](docs/source/pages/environments.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.LoggerWrapper.rst](docs/source/pages/modules/sinergym.utils.wrappers.LoggerWrapper.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.MultiObjectiveReward.rst](docs/source/pages/modules/sinergym.utils.wrappers.MultiObjectiveReward.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.MultiObsWrapper.rst](docs/source/pages/modules/sinergym.utils.wrappers.MultiObsWrapper.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.NormalizeObservation.rst](docs/source/pages/modules/sinergym.utils.wrappers.NormalizeObservation.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.OfficeGridStorageSmoothingActionConstraintsWrapper.rst](docs/source/pages/modules/sinergym.utils.wrappers.OfficeGridStorageSmoothingActionConstraintsWrapper.rst)
- [docs/source/pages/wrappers.rst](docs/source/pages/wrappers.rst)
- [pyproject.toml](pyproject.toml)
- [sinergym/envs/eplus_env.py](sinergym/envs/eplus_env.py)
- [sinergym/utils/wrappers.py](sinergym/utils/wrappers.py)
- [sinergym/version.txt](sinergym/version.txt)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_env.py](tests/test_env.py)
- [tests/test_wrapper.py](tests/test_wrapper.py)

</details>



## Purpose and Scope

This document covers Sinergym's wrapper system, which provides a modular architecture for extending and modifying environment behavior. The wrapper system allows users to transform observations, actions, and rewards, add logging capabilities, and implement custom functionality without modifying the core environment. 

For information about the core environment implementation, see [Environment System (EplusEnv)](#3.1). For details about specific wrapper configurations and usage examples, see [Available Wrappers](#5.1).

## Architecture Overview

Sinergym's wrapper system is built on Gymnasium's wrapper architecture, providing a layered approach where each wrapper can modify environment behavior while maintaining the standard Gymnasium interface. The system supports multiple wrapper categories that can be combined in different orders to achieve complex functionality.

### Wrapper Categories and Flow

```mermaid
graph TD
    subgraph "Action Processing Flow"
        A["Agent Action"] --> B["NormalizeAction"]
        B --> C["DiscretizeEnv"]
        C --> D["IncrementalWrapper"]
        D --> E["Core Environment"]
    end
    
    subgraph "Observation Processing Flow"
        E --> F["DatetimeWrapper"]
        F --> G["PreviousObservationWrapper"]
        G --> H["WeatherForecastingWrapper"]
        H --> I["NormalizeObservation"]
        I --> J["ReduceObservationWrapper"]
        J --> K["MultiObsWrapper"]
        K --> L["Agent Observation"]
    end
    
    subgraph "Logging and Monitoring"
        M["LoggerWrapper"] 
        N["CSVLogger"]
        O["WandBLogger"]
        M --> N
        M --> O
    end
    
    subgraph "Reward Processing"
        P["MultiObjectiveReward"]
        Q["EnergyCostWrapper"]
    end
```

Sources: [sinergym/utils/wrappers.py:1-2000](), [docs/source/pages/wrappers.rst:1-252]()

### Wrapper Inheritance Hierarchy

```mermaid
graph TD
    A["gym.Wrapper"] --> B["BaseLoggerWrapper"]
    A --> C["MultiObsWrapper"]
    A --> D["NormalizeObservation"]
    A --> E["WeatherForecastingWrapper"]
    A --> F["EnergyCostWrapper"]
    A --> G["MultiObjectiveReward"]
    A --> H["ReduceObservationWrapper"]
    A --> I["VariabilityContextWrapper"]
    
    J["gym.ObservationWrapper"] --> K["DatetimeWrapper"]
    J --> L["PreviousObservationWrapper"]
    J --> M["DeltaTempWrapper"]
    
    N["gym.ActionWrapper"] --> O["IncrementalWrapper"]
    N --> P["NormalizeAction"]
    N --> Q["DiscretizeEnv"]
    N --> R["DiscreteIncrementalWrapper"]
    
    B --> S["LoggerWrapper"]
    B --> T["CSVLogger"]
    B --> U["WandBLogger"]
```

Sources: [sinergym/utils/wrappers.py:52-856](), [sinergym/utils/wrappers.py:862-1500]()

## Core Wrapper Components

### Metadata Storage System

The wrapper system includes a metadata storage mechanism that preserves initialization parameters for each wrapper layer.

```mermaid
graph LR
    A["@store_init_metadata"] --> B["Decorator Function"]
    B --> C["Captures __init__ Parameters"]
    C --> D["Stores in __metadata__"]
    D --> E["Excludes 'self' and 'env'"]
```

The `store_init_metadata` decorator automatically captures wrapper initialization parameters, enabling environment serialization and configuration management.

Sources: [sinergym/utils/wrappers.py:27-44]()

### Observation Transformation Wrappers

#### DatetimeWrapper
Transforms temporal variables into more useful representations for machine learning models.

| Original Variable | Transformed Variables | Description |
|-------------------|----------------------|-------------|
| `day_of_month` | `is_weekend` | Boolean indicator for weekends |
| `hour` | `hour_cos`, `hour_sin` | Sine/cosine encoding of hour |
| `month` | `month_cos`, `month_sin` | Sine/cosine encoding of month |

Sources: [sinergym/utils/wrappers.py:52-134]()

#### PreviousObservationWrapper
Augments current observations with values from the previous timestep for specified variables.

```mermaid
graph LR
    A["Current Observation"] --> B["PreviousObservationWrapper"]
    C["Previous Values Storage"] --> B
    B --> D["Combined Observation"]
    B --> E["Update Previous Values"]
```

Sources: [sinergym/utils/wrappers.py:139-198]()

#### MultiObsWrapper
Maintains a history queue of observations and can return either flattened or stacked representations.

Sources: [sinergym/utils/wrappers.py:203-276]()

### Action Transformation Wrappers

#### IncrementalWrapper
Converts absolute action values to incremental changes relative to current setpoint values.

```mermaid
graph LR
    A["Agent Action"] --> B["Round to Step Values"]
    B --> C["Add to Current Values"]
    C --> D["Update Current Values"]
    D --> E["Send to Environment"]
```

The wrapper uses a `values_definition` dictionary mapping variable names to `(delta, step)` tuples that define increment ranges and precision.

Sources: [sinergym/utils/wrappers.py:863-1000]()

#### DiscretizeEnv
Maps discrete action spaces to continuous values using user-defined action mapping functions.

Sources: [sinergym/utils/wrappers.py:1148-1300]()

### Normalization Wrappers

#### NormalizeObservation
Implements dynamic normalization with extended functionality beyond Gymnasium's base implementation.

Key features:
- **Dynamic Calibration**: Uses `RunningMeanStd` for online statistics
- **Persistence**: Saves calibration data to files
- **Controllable Updates**: Can enable/disable calibration updates
- **File-based Initialization**: Can load calibration from saved files

```mermaid
graph TD
    A["Raw Observation"] --> B["Update Running Stats"]
    B --> C["Normalize: (obs - mean) / std"]
    C --> D["Return Normalized"]
    B --> E["Save Calibration Files"]
```

Sources: [sinergym/utils/wrappers.py:281-438]()

### Environmental Data Wrappers

#### WeatherForecastingWrapper
Incorporates future weather predictions into observations using configurable forecast horizons and variability models.

```mermaid
graph LR
    A["Current Time"] --> B["Calculate Forecast Indices"]
    B --> C["Extract Weather Data"]
    C --> D["Apply OU Noise (Optional)"]
    D --> E["Flatten and Append"]
```

Configuration parameters:
- `n`: Number of forecast steps
- `delta`: Time interval between forecasts  
- `columns`: Weather variables to include
- `forecast_variability`: Ornstein-Uhlenbeck noise parameters

Sources: [sinergym/utils/wrappers.py:441-598]()

#### EnergyCostWrapper
Adds real-time energy cost information to observations and optionally applies variability using Ornstein-Uhlenbeck processes.

Sources: [sinergym/utils/wrappers.py:601-765]()

## Logging System Integration

### Logger Wrapper Architecture

```mermaid
graph TD
    A["BaseLoggerWrapper"] --> B["Abstract Methods"]
    B --> C["calculate_custom_metrics()"]
    B --> D["get_episode_summary()"]
    
    A --> E["LoggerWrapper"]
    E --> F["Default Implementation"]
    F --> G["Episode Metrics"]
    F --> H["Custom Variables"]
    
    A --> I["CSVLogger"]
    A --> J["WandBLogger"]
    
    K["LoggerStorage"] --> E
    K --> I
    K --> J
```

The logging system uses a `LoggerStorage` instance to collect interaction data, with specialized wrappers for different output formats.

Sources: [sinergym/utils/wrappers.py:1800-2000]()

### Default Logger Metrics

The `LoggerWrapper` generates comprehensive episode summaries including:

| Metric Category | Examples |
|----------------|----------|
| **Reward Statistics** | `mean_reward`, `std_reward`, `mean_reward_comfort_term` |
| **Comfort Metrics** | `mean_abs_comfort_penalty`, `temperature_violation` |
| **Energy Metrics** | `mean_power_demand`, `cumulative_power_demand` |
| **Episode Info** | `length(timesteps)`, `time_elapsed(hours)`, `terminated` |

Sources: [tests/conftest.py:588-630]()

## Wrapper Combination and Ordering

The order of wrapper application is critical as each wrapper transforms the input/output of the next layer. Common patterns include:

1. **Action Processing**: `NormalizeAction` → `DiscretizeEnv` → `IncrementalWrapper`
2. **Observation Enhancement**: `DatetimeWrapper` → `WeatherForecastingWrapper` → `NormalizeObservation`
3. **Logging Chain**: `LoggerWrapper` → `CSVLogger` → `WandBLogger`

```mermaid
graph LR
    A["Core Environment"] --> B["Observation Wrappers"]
    B --> C["Action Wrappers"] 
    C --> D["Logging Wrappers"]
    D --> E["Agent Interface"]
```

Sources: [tests/conftest.py:633-658](), [tests/test_wrapper.py:1-1500]()

## Specialized Wrappers

### MultiObjectiveReward
Converts single scalar rewards to multi-dimensional reward vectors for multi-objective optimization scenarios.

### ReduceObservationWrapper  
Selectively removes observation variables while preserving them in the info dictionary for monitoring purposes.

### VariabilityContextWrapper
Introduces dynamic context changes during episodes based on configurable probability distributions and timing constraints.

Sources: [sinergym/utils/wrappers.py:1600-2000]()

---

# Page: Available Wrappers

# Available Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/pages/modules/sinergym.utils.wrappers.LoggerWrapper.rst](docs/source/pages/modules/sinergym.utils.wrappers.LoggerWrapper.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.MultiObjectiveReward.rst](docs/source/pages/modules/sinergym.utils.wrappers.MultiObjectiveReward.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.MultiObsWrapper.rst](docs/source/pages/modules/sinergym.utils.wrappers.MultiObsWrapper.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.NormalizeObservation.rst](docs/source/pages/modules/sinergym.utils.wrappers.NormalizeObservation.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.OfficeGridStorageSmoothingActionConstraintsWrapper.rst](docs/source/pages/modules/sinergym.utils.wrappers.OfficeGridStorageSmoothingActionConstraintsWrapper.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.ReduceObservationWrapper.rst](docs/source/pages/modules/sinergym.utils.wrappers.ReduceObservationWrapper.rst)
- [docs/source/pages/usage-example.rst](docs/source/pages/usage-example.rst)
- [examples/basic_example.ipynb](examples/basic_example.ipynb)
- [examples/change_environment.ipynb](examples/change_environment.ipynb)
- [examples/drl.ipynb](examples/drl.ipynb)
- [examples/logging_unused_variables.ipynb](examples/logging_unused_variables.ipynb)
- [examples/personalize_loggerwrapper.ipynb](examples/personalize_loggerwrapper.ipynb)
- [examples/rule_controller_example.ipynb](examples/rule_controller_example.ipynb)
- [examples/wrappers_examples.ipynb](examples/wrappers_examples.ipynb)

</details>



This document provides a comprehensive reference to all available wrappers in Sinergym's wrapper system. Wrappers extend and modify environment behavior by wrapping the core `EplusEnv` class with additional functionality. For information about the core wrapper system architecture, see [Wrapper System](#5).

The wrappers are organized into several categories based on their primary function: data transformation, action space modification, reward modification, and logging/monitoring. All wrappers follow the Gymnasium wrapper interface and can be stacked in layers to combine functionality.

## Wrapper Architecture Overview

```mermaid
graph TB
    subgraph "Core Environment"
        EplusEnv["EplusEnv"]
    end
    
    subgraph "Data Transformation Layer"
        NormalizeObservation["NormalizeObservation"]
        NormalizeAction["NormalizeAction"] 
        DatetimeWrapper["DatetimeWrapper"]
        MultiObsWrapper["MultiObsWrapper"]
        PreviousObservationWrapper["PreviousObservationWrapper"]
        WeatherForecastingWrapper["WeatherForecastingWrapper"]
        EnergyCostWrapper["EnergyCostWrapper"]
        ReduceObservationWrapper["ReduceObservationWrapper"]
    end
    
    subgraph "Action Modification Layer"
        DiscretizeEnv["DiscretizeEnv"]
        DiscreteIncrementalWrapper["DiscreteIncrementalWrapper"]
        OfficeGridStorageWrapper["OfficeGridStorageSmoothingActionConstraintsWrapper"]
    end
    
    subgraph "Reward Modification Layer"
        MultiObjectiveReward["MultiObjectiveReward"]
    end
    
    subgraph "Logging Layer"
        BaseLoggerWrapper["BaseLoggerWrapper"]
        LoggerWrapper["LoggerWrapper"]
        CSVLogger["CSVLogger"]
        WandBLogger["WandBLogger"]
    end
    
    EplusEnv --> NormalizeObservation
    EplusEnv --> NormalizeAction
    EplusEnv --> DatetimeWrapper
    EplusEnv --> MultiObsWrapper
    EplusEnv --> PreviousObservationWrapper
    EplusEnv --> WeatherForecastingWrapper
    EplusEnv --> EnergyCostWrapper
    EplusEnv --> ReduceObservationWrapper
    
    EplusEnv --> DiscretizeEnv
    EplusEnv --> DiscreteIncrementalWrapper
    EplusEnv --> OfficeGridStorageWrapper
    
    EplusEnv --> MultiObjectiveReward
    
    EplusEnv --> BaseLoggerWrapper
    BaseLoggerWrapper --> LoggerWrapper
    LoggerWrapper --> CSVLogger
    LoggerWrapper --> WandBLogger
```

Sources: [sinergym/utils/wrappers/__init__.py:1-50](), [examples/wrappers_examples.ipynb:1-820]()

## Data Transformation Wrappers

### NormalizeObservation

Transforms observations to a normalized range using dynamic normalization with running mean and variance.

**Purpose**: Normalizes observations to improve training stability for deep reinforcement learning algorithms.

**Key Features**:
- Dynamic normalization using running statistics
- Configurable normalization range (default: [-1, 1])
- Automatic update mechanism that can be enabled/disabled
- Saves calibration data for model evaluation consistency

**Usage**:
```python
from sinergym.utils.wrappers import NormalizeObservation
env = NormalizeObservation(env, automatic_update=True)
```

**Class**: `NormalizeObservation`
**Location**: [sinergym/utils/wrappers/observation.py]()

Sources: [examples/drl.ipynb:213-217](), [examples/wrappers_examples.ipynb:397-426](), [docs/source/pages/modules/sinergym.utils.wrappers.NormalizeObservation.rst:1-54]()

### NormalizeAction

Normalizes continuous action spaces to a specified range while maintaining the original action space semantics.

**Purpose**: Standardizes action spaces for algorithms that expect normalized inputs.

**Key Features**:
- Configurable normalization range (default: [-1, 1])
- Automatic scaling between normalized and original action spaces
- Preserves action space bounds and semantics

**Usage**:
```python
from sinergym.utils.wrappers import NormalizeAction
env = NormalizeAction(env, normalize_range=(-1.0, 1.0))
```

**Class**: `NormalizeAction`
**Location**: [sinergym/utils/wrappers/action.py]()

Sources: [examples/drl.ipynb:214-215](), [examples/wrappers_examples.ipynb:225-240]()

### DatetimeWrapper

Transforms datetime observations by encoding temporal information in a more machine learning-friendly format.

**Purpose**: Converts raw datetime values to cyclic encodings and boolean flags for improved learning.

**Key Features**:
- Replaces `month` and `hour` with sin/cos encodings
- Converts `day` to `is_weekend` boolean flag
- Automatically updates observation space

**Transformations**:
- `month` → `month_sin`, `month_cos`
- `hour` → `hour_sin`, `hour_cos`
- `day` → `is_weekend`

**Usage**:
```python
from sinergym.utils.wrappers import DatetimeWrapper
env = DatetimeWrapper(env)
```

**Class**: `DatetimeWrapper`
**Location**: [sinergym/utils/wrappers/observation.py]()

Sources: [examples/wrappers_examples.ipynb:176-201]()

### MultiObsWrapper

Stacks multiple observations in a history queue to provide temporal context to learning algorithms.

**Purpose**: Provides observation history for algorithms that benefit from temporal information.

**Key Features**:
- Configurable history queue size
- Optional flattening of stacked observations
- Automatic observation space adjustment

**Usage**:
```python
from sinergym.utils.wrappers import MultiObsWrapper
env = MultiObsWrapper(env, n=5, flatten=True)
```

**Class**: `MultiObsWrapper`
**Location**: [sinergym/utils/wrappers/observation.py]()

Sources: [examples/wrappers_examples.ipynb:586-612](), [docs/source/pages/modules/sinergym.utils.wrappers.MultiObsWrapper.rst:1-47]()

### PreviousObservationWrapper

Adds previous timestep values for specified observation variables to the current observation.

**Purpose**: Provides direct access to previous values of specific variables without full observation history.

**Key Features**:
- Selective variable tracking
- Automatic observation space expansion
- Configurable variable list

**Usage**:
```python
from sinergym.utils.wrappers import PreviousObservationWrapper
env = PreviousObservationWrapper(env, previous_variables=[
    'htg_setpoint', 'clg_setpoint', 'air_temperature'])
```

**Class**: `PreviousObservationWrapper`
**Location**: [sinergym/utils/wrappers/observation.py]()

Sources: [examples/wrappers_examples.ipynb:123-151]()

### WeatherForecastingWrapper

Adds weather forecast information to observations using future timesteps from the weather file.

**Purpose**: Provides weather predictions to enable proactive control strategies.

**Key Features**:
- Configurable forecast horizon
- Configurable forecast timestep interval
- Automatic observation space expansion

**Usage**:
```python
from sinergym.utils.wrappers import WeatherForecastingWrapper
env = WeatherForecastingWrapper(env, n=5, delta=1)
```

**Class**: `WeatherForecastingWrapper`
**Location**: [sinergym/utils/wrappers/observation.py]()

Sources: [examples/wrappers_examples.ipynb:641-662]()

### EnergyCostWrapper

Adds real-time energy cost information to observations based on external energy pricing data.

**Purpose**: Enables cost-aware control strategies by providing energy pricing information.

**Key Features**:
- External energy cost data integration
- Real-time cost calculation
- Automatic observation space expansion

**Usage**:
```python
from sinergym.utils.wrappers import EnergyCostWrapper
env = EnergyCostWrapper(env, energy_cost_data_path='path/to/cost/data.csv')
```

**Class**: `EnergyCostWrapper`
**Location**: [sinergym/utils/wrappers/observation.py]()

Sources: [examples/wrappers_examples.ipynb:692-712]()

### ReduceObservationWrapper

Removes specified variables from the observation space while preserving them for logging purposes.

**Purpose**: Allows monitoring of variables that are not needed for control decisions.

**Key Features**:
- Selective variable removal
- Preserves variables in info dictionary
- Must be applied after logging wrappers

**Usage**:
```python
from sinergym.utils.wrappers import ReduceObservationWrapper
env = ReduceObservationWrapper(env, obs_reduction=[
    'outdoor_temperature', 'outdoor_humidity'])
```

**Class**: `ReduceObservationWrapper`
**Location**: [sinergym/utils/wrappers/observation.py]()

Sources: [examples/logging_unused_variables.ipynb:173-179](), [docs/source/pages/modules/sinergym.utils.wrappers.ReduceObservationWrapper.rst:1-47]()

## Action Space Modification Wrappers

### DiscretizeEnv

Converts continuous action spaces to discrete action spaces using a custom action mapping function.

**Purpose**: Enables discrete control algorithms on continuous environments.

**Key Features**:
- Custom discrete action space definition
- User-defined action mapping function
- Preserves original action space semantics

**Usage**:
```python
from sinergym.utils.wrappers import DiscretizeEnv
import gymnasium as gym

discrete_space = gym.spaces.Discrete(10)
def action_mapping(action):
    # Custom mapping logic
    return [action_value_1, action_value_2]

env = DiscretizeEnv(env, discrete_space=discrete_space, 
                   action_mapping=action_mapping)
```

**Class**: `DiscretizeEnv`
**Location**: [sinergym/utils/wrappers/action.py]()

Sources: [examples/wrappers_examples.ipynb:262-300]()

### DiscreteIncrementalWrapper

Provides incremental setpoint control by converting the environment to use relative setpoint adjustments.

**Purpose**: Enables incremental control strategies where actions represent changes rather than absolute values.

**Key Features**:
- Incremental setpoint adjustment
- Configurable step size and delta range
- Automatic action space generation
- Setpoint bounds enforcement

**Usage**:
```python
from sinergym.utils.wrappers import DiscreteIncrementalWrapper
env = DiscreteIncrementalWrapper(env, 
                                initial_values=[21.0, 25.0],
                                delta_temp=2, 
                                step_temp=0.5)
```

**Class**: `DiscreteIncrementalWrapper`
**Location**: [sinergym/utils/wrappers/action.py]()

Sources: [examples/wrappers_examples.ipynb:329-364]()

### OfficeGridStorageSmoothingActionConstraintsWrapper

Applies action constraints and smoothing for office building environments with grid storage systems.

**Purpose**: Implements realistic operational constraints for grid-connected office buildings with energy storage.

**Key Features**:
- Action smoothing algorithms
- Grid storage constraints
- Office building specific limitations

**Usage**:
```python
from sinergym.utils.wrappers import OfficeGridStorageSmoothingActionConstraintsWrapper
env = OfficeGridStorageSmoothingActionConstraintsWrapper(env)
```

**Class**: `OfficeGridStorageSmoothingActionConstraintsWrapper`
**Location**: [sinergym/utils/wrappers/action.py]()

Sources: [docs/source/pages/modules/sinergym.utils.wrappers.OfficeGridStorageSmoothingActionConstraintsWrapper.rst:1-47]()

## Reward Modification Wrappers

### MultiObjectiveReward

Converts scalar rewards to vector rewards for multi-objective reinforcement learning algorithms.

**Purpose**: Enables multi-objective optimization by exposing individual reward components.

**Key Features**:
- Extracts reward terms from info dictionary
- Configurable reward term selection
- Compatible with MO-Gymnasium framework

**Usage**:
```python
from sinergym.utils.wrappers import MultiObjectiveReward
env = MultiObjectiveReward(env, reward_terms=['energy_term', 'comfort_term'])
```

**Class**: `MultiObjectiveReward`
**Location**: [sinergym/utils/wrappers/reward.py]()

Sources: [examples/wrappers_examples.ipynb:71-97](), [docs/source/pages/modules/sinergym.utils.wrappers.MultiObjectiveReward.rst:1-47]()

## Logging and Monitoring Wrappers

```mermaid
graph TB
    subgraph "Logger Hierarchy"
        BaseLogger["BaseLoggerWrapper<br/>(Abstract Base)"]
        LoggerWrapper["LoggerWrapper<br/>(Default Implementation)"]
        CustomLogger["CustomLoggerWrapper<br/>(User Implementation)"]
    end
    
    subgraph "Output Wrappers"
        CSVLogger["CSVLogger"]
        WandBLogger["WandBLogger"]
    end
    
    subgraph "Storage Backend"
        LoggerStorage["LoggerStorage"]
        CustomStorage["Custom Storage"]
    end
    
    BaseLogger --> LoggerWrapper
    BaseLogger --> CustomLogger
    LoggerWrapper --> CSVLogger
    LoggerWrapper --> WandBLogger
    LoggerWrapper --> LoggerStorage
    CustomLogger --> CustomStorage
```

Sources: [examples/personalize_loggerwrapper.ipynb:78-118]()

### BaseLoggerWrapper

Abstract base class for creating custom logging wrappers with user-defined metrics and storage backends.

**Purpose**: Provides the foundation for implementing custom logging functionality.

**Key Features**:
- Abstract methods for custom metrics calculation
- Configurable storage backend
- Episode summary generation
- Custom variable definitions

**Abstract Methods**:
- `calculate_custom_metrics()`: Define custom metrics calculation
- `get_episode_summary()`: Define episode summary generation

**Usage**:
```python
from sinergym.utils.wrappers import BaseLoggerWrapper
from sinergym.utils.logger import LoggerStorage

class CustomLoggerWrapper(BaseLoggerWrapper):
    def calculate_custom_metrics(self, obs, action, reward, info, terminated, truncated):
        return [custom_metric_1, custom_metric_2]
    
    def get_episode_summary(self):
        return {'custom_summary': value}

env = CustomLoggerWrapper(env, logger_class=LoggerStorage)
```

**Class**: `BaseLoggerWrapper`
**Location**: [sinergym/utils/wrappers/logger.py]()

Sources: [examples/personalize_loggerwrapper.ipynb:78-118]()

### LoggerWrapper

Standard logging wrapper that captures environment interactions and computes episode summaries.

**Purpose**: Provides comprehensive logging of environment interactions with default metrics.

**Key Features**:
- Automatic interaction logging
- Standard episode summary metrics
- Integration with output loggers
- Configurable storage backend

**Default Metrics**:
- Episode length and timestamps
- Reward statistics
- Energy consumption metrics
- Comfort violation statistics

**Usage**:
```python
from sinergym.utils.wrappers import LoggerWrapper
env = LoggerWrapper(env)
```

**Class**: `LoggerWrapper`
**Location**: [sinergym/utils/wrappers/logger.py]()

Sources: [examples/drl.ipynb:215-216](), [examples/wrappers_examples.ipynb:460-468](), [docs/source/pages/modules/sinergym.utils.wrappers.LoggerWrapper.rst:1-49]()

### CSVLogger

Outputs logged data to CSV files in the Sinergym output directory structure.

**Purpose**: Provides local file-based logging for analysis and post-processing.

**Key Features**:
- Episode-level CSV files
- Progress tracking CSV
- Monitor data export
- Automatic file management

**Output Files**:
- `progress.csv`: Episode summary data
- `monitor.csv`: Timestep-level data
- Custom metrics files (when using custom loggers)

**Usage**:
```python
from sinergym.utils.wrappers import CSVLogger
env = CSVLogger(env)  # Must be applied after LoggerWrapper
```

**Class**: `CSVLogger`
**Location**: [sinergym/utils/wrappers/logger.py]()

Sources: [examples/drl.ipynb:216-217](), [examples/wrappers_examples.ipynb:483-502]()

### WandBLogger

Integrates logged data with Weights & Biases for remote experiment tracking and visualization.

**Purpose**: Provides cloud-based experiment tracking with rich visualization capabilities.

**Key Features**:
- Real-time metric streaming
- Artifact management
- Experiment grouping and tagging
- Code saving and versioning
- Configurable data filtering

**Usage**:
```python
from sinergym.utils.wrappers import WandBLogger
env = WandBLogger(env,
                  entity='your_entity',
                  project_name='your_project',
                  run_name='experiment_name',
                  group='experiment_group',
                  tags=['tag1', 'tag2'],
                  save_code=True,
                  dump_frequency=1000,
                  artifact_save=True)
```

**Class**: `WandBLogger`
**Location**: [sinergym/utils/wrappers/logger.py]()

Sources: [examples/drl.ipynb:219-227](), [examples/wrappers_examples.ipynb:517-556]()

## Wrapper Composition and Order

Wrapper order is critical for achieving desired functionality. The recommended stacking order is:

```mermaid
graph TB
    Environment["EplusEnv"]
    DataTransform["Data Transformation<br/>(Normalize, DateTime, etc.)"]
    ActionMod["Action Modification<br/>(Discretize, Incremental, etc.)"]
    RewardMod["Reward Modification<br/>(MultiObjective)"]
    Logger["Logging Layer<br/>(LoggerWrapper)"]
    Output["Output Layer<br/>(CSVLogger, WandBLogger)"]
    Reduction["Observation Reduction<br/>(ReduceObservationWrapper)"]
    
    Environment --> DataTransform
    DataTransform --> ActionMod
    ActionMod --> RewardMod
    RewardMod --> Logger
    Logger --> Output
    Output --> Reduction
```

**Example Composition**:
```python
env = gym.make('Eplus-5zone-hot-continuous-v1')
env = NormalizeObservation(env)
env = NormalizeAction(env)
env = DatetimeWrapper(env)
env = LoggerWrapper(env)
env = CSVLogger(env)
env = ReduceObservationWrapper(env, obs_reduction=['variable_to_remove'])
```

Sources: [examples/wrappers_examples.ipynb:740-790](), [examples/logging_unused_variables.ipynb:155-179]()

## Wrapper Utility Functions

The wrapper system provides several utility functions for wrapper management:

| Function | Purpose | Usage |
|----------|---------|-------|
| `is_wrapped()` | Check if environment has specific wrapper | `is_wrapped(env, WrapperClass)` |
| `get_wrapper_attr()` | Access wrapped environment attributes | `env.get_wrapper_attr('attribute_name')` |
| `has_wrapper_attr()` | Check if wrapped attribute exists | `env.has_wrapper_attr('attribute_name')` |

These functions enable dynamic wrapper inspection and attribute access across the wrapper stack.

Sources: [examples/drl.ipynb:286-292](), [sinergym/utils/wrappers/base.py]()

---

# Page: Reward Functions

# Reward Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/pages/environments_registration.rst](docs/source/pages/environments_registration.rst)
- [docs/source/pages/rewards.rst](docs/source/pages/rewards.rst)
- [sinergym/utils/rewards.py](sinergym/utils/rewards.py)
- [tests/test_reward.py](tests/test_reward.py)

</details>



This document covers Sinergym's reward function system, which provides multi-objective reward signals for reinforcement learning agents operating in building energy simulation environments. The reward system balances energy consumption optimization with thermal comfort maintenance through configurable, seasonal-aware penalty functions.

For information about environment configuration and registration including reward specification, see [Environment Configuration](#4). For details about the wrapper system that can modify reward behavior, see [Wrapper System](#5).

## Overview

Sinergym's reward system implements multi-objective reward functions that combine **energy consumption** and **thermal comfort** penalties. All pre-implemented rewards follow a negative reward paradigm where optimal behavior results in a cumulative reward approaching zero. The system supports seasonal comfort ranges, customizable weighting schemes, and extensible reward architectures.

### Core Reward Architecture

```mermaid
graph TD
    A["obs_dict"] --> B["BaseReward.__call__()"]
    B --> C["_get_energy_consumed()"]
    B --> D["_get_temperature_violation()"]
    C --> E["Energy Penalty Calculation"]
    D --> F["Comfort Penalty Calculation"]
    E --> G["_get_reward()"]
    F --> G
    G --> H["Weighted Sum"]
    H --> I["reward_value"]
    H --> J["reward_terms_dict"]
    
    subgraph "Energy Processing"
        C --> C1["Extract energy_variables"]
        C1 --> C2["Sum energy values"]
        C2 --> E
    end
    
    subgraph "Comfort Processing"
        D --> D1["Determine season"]
        D1 --> D2["Select comfort range"]
        D2 --> D3["Calculate temperature violations"]
        D3 --> F
    end
```

Sources: [sinergym/utils/rewards.py:12-32](), [sinergym/utils/rewards.py:97-131]()

## Reward Function Classes

### BaseReward

The `BaseReward` class provides the abstract foundation for all reward implementations. It defines the required interface and logging infrastructure.

| Method | Purpose | Returns |
|--------|---------|---------|
| `__call__(obs_dict)` | Calculate reward from observations | `(reward_value, terms_dict)` |

Sources: [sinergym/utils/rewards.py:12-32]()

### LinearReward

The fundamental reward implementation using linear penalty functions:

```math
R = -W \cdot \lambda_E \cdot P - (1-W) \cdot \lambda_T \cdot (max(T-T_{low}, 0) + max(T_{up}-T, 0))
```

```mermaid
graph LR
    A["LinearReward"] --> A1["temperature_variables"]
    A --> A2["energy_variables"] 
    A --> A3["range_comfort_winter"]
    A --> A4["range_comfort_summer"]
    A --> A5["energy_weight"]
    A --> A6["lambda_energy"]
    A --> A7["lambda_temperature"]
    
    A1 --> B["_get_temperature_violation()"]
    A2 --> C["_get_energy_consumed()"]
    A3 --> B
    A4 --> B
    A5 --> D["_get_reward()"]
    A6 --> D
    A7 --> D
    B --> D
    C --> D
```

Sources: [sinergym/utils/rewards.py:34-184]()

### Specialized Reward Functions

#### ExpReward
Applies exponential penalty for temperature violations, creating steeper penalties for larger deviations:

```math
R = -W \cdot \lambda_E \cdot P - (1-W) \cdot \lambda_T \cdot \sum exp(violation)
```

Sources: [sinergym/utils/rewards.py:317-397]()

#### EnergyCostLinearReward
Extends `LinearReward` with energy cost considerations:

```math
R = -W_E \cdot \lambda_E \cdot P - W_T \cdot \lambda_T \cdot comfort - (1-W_E-W_T) \cdot \lambda_{EC} \cdot cost
```

Sources: [sinergym/utils/rewards.py:187-314]()

#### HourlyLinearReward
Dynamically adjusts energy weighting based on time of day, emphasizing comfort during occupied hours.

Sources: [sinergym/utils/rewards.py:400-484]()

#### MultiZoneReward
Handles buildings with zone-specific comfort ranges derived from setpoint observations rather than fixed seasonal ranges.

Sources: [sinergym/utils/rewards.py:556-696]()

## Reward Calculation Flow

```mermaid
flowchart TD
    A["Environment Step"] --> B["Generate obs_dict"]
    B --> C["reward_fn(obs_dict)"]
    
    C --> D["Extract Energy Variables"]
    D --> D1["energy_names list"]
    D1 --> D2["total_energy = sum(energy_values)"]
    D2 --> D3["energy_penalty = -total_energy"]
    
    C --> E["Extract Temperature Variables"]
    E --> E1["temp_names list"]
    E1 --> E2["Determine Season"]
    E2 --> E3["Select Comfort Range"]
    E3 --> E4["Calculate Violations"]
    E4 --> E5["comfort_penalty = -violations"]
    
    D3 --> F["Apply Weighting"]
    E5 --> F
    F --> F1["energy_term = W_energy * energy_penalty"]
    F --> F2["comfort_term = (1-W_energy) * comfort_penalty"]
    F1 --> G["reward = energy_term + comfort_term"]
    F2 --> G
    
    G --> H["Return (reward, terms_dict)"]
    
    subgraph "Seasonal Logic"
        E2 --> S1["current_dt = datetime(year, month, day)"]
        S1 --> S2["summer_start_date <= current_dt <= summer_final_date"]
        S2 --> S3["range_comfort_summer OR range_comfort_winter"]
    end
```

Sources: [sinergym/utils/rewards.py:97-131](), [sinergym/utils/rewards.py:145-168]()

## Reward Terms and Metadata

All reward functions return detailed component information through the `reward_terms` dictionary:

| Term | Description | Example Value |
|------|-------------|---------------|
| `energy_term` | Weighted energy penalty component | `-2.5` |
| `comfort_term` | Weighted comfort penalty component | `-1.2` |
| `total_power_demand` | Raw energy consumption | `5000.0` |
| `total_temperature_violation` | Raw comfort violation | `2.4` |
| `reward_weight` | Current energy weighting | `0.5` |

Sources: [sinergym/utils/rewards.py:121-129]()

## Integration with Environment System

```mermaid
graph TD
    A["gym.make()"] --> B["Environment Configuration"]
    B --> C["Reward Class Selection"]
    C --> C1["reward parameter"]
    C --> C2["reward_kwargs parameter"]
    
    C1 --> D["Reward Class Instantiation"]
    C2 --> D
    D --> E["env.reward_fn"]
    
    F["Environment Step"] --> G["Generate Observations"]
    G --> H["obs_dict creation"]
    H --> I["env.reward_fn(obs_dict)"]
    I --> J["(reward, terms)"]
    J --> K["Add terms to info dict"]
    K --> L["Return to Agent"]
    
    subgraph "YAML Configuration"
        M["reward: 'sinergym.utils.rewards:LinearReward'"]
        N["reward_kwargs: {...}"]
        M --> C1
        N --> C2
    end
```

Sources: [docs/source/pages/environments_registration.rst:57-60](), [sinergym/utils/rewards.py:27-31]()

## Custom Reward Development

### Basic Custom Reward

```python
from sinergym.utils.rewards import BaseReward

class CustomReward(BaseReward):
    def __init__(self):
        super().__init__()
    
    def __call__(self, obs_dict):
        return -1.0, {}
```

### Advanced Custom Reward

Extend `LinearReward` for sophisticated reward functions:

```python
from sinergym.utils.rewards import LinearReward

class CustomLinearReward(LinearReward):
    def _get_reward(self):
        # Override reward calculation logic
        energy_term = self.lambda_energy * self.W_energy * self.energy_penalty
        comfort_term = self.lambda_temp * (1 - self.W_energy) * self.comfort_penalty
        # Add custom logic here
        reward = energy_term + comfort_term
        return reward, energy_term, comfort_term
```

Sources: [docs/source/pages/rewards.rst:85-108]()

## Testing and Validation

The reward system includes comprehensive testing for:

- Reward function correctness and bounds
- Seasonal behavior validation
- Exception handling for invalid observation variables
- Weight parameter validation
- Multi-zone reward calculation accuracy

Sources: [tests/test_reward.py:1-144]()

---

# Page: Control Strategies

# Control Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.html](docs/index.html)
- [docs/source/pages/deep-reinforcement-learning.rst](docs/source/pages/deep-reinforcement-learning.rst)
- [docs/source/pages/gcloudAPI.rst](docs/source/pages/gcloudAPI.rst)
- [docs/source/pages/github-actions.rst](docs/source/pages/github-actions.rst)
- [scripts/try_env.py](scripts/try_env.py)
- [sinergym/utils/controllers.py](sinergym/utils/controllers.py)
- [tests/test_controller.py](tests/test_controller.py)
- [try_env.py](try_env.py)

</details>



This document provides an overview of the different control strategies available in Sinergym for managing building energy systems. Control strategies determine how HVAC systems respond to environmental conditions and occupancy demands to optimize energy efficiency, comfort, and operational costs.

This page covers the high-level architecture and types of control approaches. For detailed information about specific implementations, see [Rule-Based Controllers](#7.1), [Deep Reinforcement Learning](#7.2), and [Training and Evaluation Scripts](#7.3). For information about reward design that guides intelligent controllers, see [Reward Functions](#6).

## Control Strategy Architecture

Sinergym supports multiple control paradigms that can be categorized into rule-based and learning-based approaches. All controllers implement a common interface pattern that integrates seamlessly with the Gymnasium environment framework.

### Controller Architecture Overview

```mermaid
graph TB
    subgraph "Environment Interface"
        A[Environment] --> B["action_space"]
        A --> C["observation_space"]
        A --> D["env.step(action)"]
        A --> E["env.reset()"]
    end

    subgraph "Controller Types"
        F[RandomController] --> G["act()"]
        H[RBC5Zone] --> I["act(observation)"]
        J[RBCDatacenter] --> K["act()"]
        L[RBCIncrementalDatacenter] --> M["act(observation)"]
        N["RL Agents (SB3)"] --> O["predict(observation)"]
    end

    subgraph "Rule-Based Logic"
        P["Static Rules"]
        Q["Seasonal Rules"]
        R["Feedback Control"]
        S["ASHRAE Standards"]
    end

    subgraph "Learning Components"
        T["Neural Networks"]
        U["Policy Optimization"]
        V["Value Functions"]
        W["Experience Replay"]
    end

    G --> D
    I --> D
    K --> D
    M --> D
    O --> D

    H --> P
    H --> Q
    J --> S
    L --> R
    L --> S

    N --> T
    N --> U
    N --> V
    N --> W
```

Sources: [sinergym/utils/controllers.py:1-154](), [docs/source/pages/deep-reinforcement-learning.rst:1-170]()

## Available Control Approaches

### Random Control

The simplest control strategy randomly samples actions from the environment's action space. This approach serves as a baseline for performance comparison and system testing.

| Controller | Purpose | Interface |
|------------|---------|-----------|
| `RandomController` | Baseline testing and comparison | `act()` returns random action |

### Rule-Based Control (RBC)

Rule-based controllers implement predefined logic based on domain knowledge, standards, and heuristics. These controllers do not require training and provide interpretable, deterministic behavior.

| Controller | Building Type | Control Logic |
|------------|---------------|---------------|
| `RBC5Zone` | Office buildings | Seasonal setpoint scheduling based on ASHRAE 55-2004 |
| `RBCDatacenter` | Data centers | Static temperature ranges per ASHRAE TC9.9 (2016) |
| `RBCIncrementalDatacenter` | Data centers | Feedback control with incremental adjustments |

### Deep Reinforcement Learning (DRL)

Machine learning-based controllers that learn optimal control policies through interaction with the environment. These approaches can adapt to complex, dynamic conditions and discover non-obvious control strategies.

| Framework | Integration | Key Features |
|-----------|-------------|--------------|
| Stable Baselines 3 | Native support | PPO, A2C, SAC, TD3 algorithms |
| Custom RL | Gymnasium interface | Any framework supporting Gym API |

## Controller Interface Design

All controllers in Sinergym follow a consistent interface pattern that enables seamless integration with environments and evaluation scripts.

### Controller Interface Pattern

```mermaid
graph LR
    subgraph "Controller Interface"
        A[Controller.__init__] --> B["env: Env"]
        C[Controller.act] --> D["observation?: List[Any]"]
        C --> E["returns: Sequence[Any]"]
    end

    subgraph "Environment Integration"
        F["observation_variables"] --> G["env.get_wrapper_attr()"]
        H["action_variables"] --> G
        I["action_space"] --> J["env.action_space"]
        K["observation_space"] --> L["env.observation_space"]
    end

    subgraph "Implementation Examples"
        M["RandomController.act()"] --> N["env.action_space.sample()"]
        O["RBC5Zone.act(obs)"] --> P["seasonal_logic(obs_dict)"]
        Q["RBCIncrementalDatacenter.act(obs)"] --> R["feedback_control(temperature)"]
    end

    B --> G
    D --> P
    D --> R
    E --> J
```

Sources: [sinergym/utils/controllers.py:11-29](), [sinergym/utils/controllers.py:31-76](), [sinergym/utils/controllers.py:105-154]()

## Integration with Simulation Environment

Controllers interact with Sinergym environments through the standard Gymnasium interface. The environment provides observations containing current building state, weather conditions, and temporal information, while controllers return actions representing setpoint adjustments or equipment control signals.

### Execution Flow

1. **Environment Reset**: Initialize building simulation and controller state
2. **Observation Processing**: Controllers receive current system state
3. **Action Generation**: Controllers compute control actions using their respective strategies
4. **Environment Step**: Actions are applied to the building simulation
5. **Feedback Loop**: Process continues until episode termination

The modular design allows controllers to be easily swapped or combined with environment wrappers for normalization, logging, and evaluation without code modifications.

## Performance Characteristics

| Control Type | Training Required | Interpretability | Adaptability | Performance Ceiling |
|--------------|------------------|------------------|--------------|-------------------|
| Random | No | High | None | Low |
| Rule-Based | No | High | Limited | Medium |
| Deep RL | Yes | Low | High | High |

Rule-based controllers provide immediate deployment capability and transparent decision-making, while reinforcement learning approaches offer superior performance potential at the cost of training complexity and reduced interpretability.

Sources: [sinergym/utils/controllers.py:1-154](), [try_env.py:22-57](), [tests/test_controller.py:1-51](), [docs/source/pages/deep-reinforcement-learning.rst:35-170]()

---

# Page: Rule-Based Controllers

# Rule-Based Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/pages/modules/sinergym.utils.wrappers.ReduceObservationWrapper.rst](docs/source/pages/modules/sinergym.utils.wrappers.ReduceObservationWrapper.rst)
- [docs/source/pages/usage-example.rst](docs/source/pages/usage-example.rst)
- [examples/basic_example.ipynb](examples/basic_example.ipynb)
- [examples/change_environment.ipynb](examples/change_environment.ipynb)
- [examples/drl.ipynb](examples/drl.ipynb)
- [examples/logging_unused_variables.ipynb](examples/logging_unused_variables.ipynb)
- [examples/personalize_loggerwrapper.ipynb](examples/personalize_loggerwrapper.ipynb)
- [examples/rule_controller_example.ipynb](examples/rule_controller_example.ipynb)
- [examples/wrappers_examples.ipynb](examples/wrappers_examples.ipynb)
- [scripts/try_env.py](scripts/try_env.py)
- [sinergym/utils/controllers.py](sinergym/utils/controllers.py)
- [tests/test_controller.py](tests/test_controller.py)
- [try_env.py](try_env.py)

</details>



Rule-based controllers (RBCs) provide deterministic control strategies for building HVAC systems based on predefined rules and environmental conditions. These controllers implement expert knowledge and industry standards to maintain thermal comfort while managing energy consumption. For information about training deep reinforcement learning agents, see [Deep Reinforcement Learning](#7.2).

## Overview

Sinergym includes several pre-implemented rule-based controllers that can be used as baseline control strategies or as starting points for custom implementations. These controllers are designed to work with any Sinergym environment and provide simple yet effective control policies based on temperature setpoints, seasonal conditions, and occupancy patterns.

The controllers are implemented in the `sinergym.utils.controllers` module and follow a consistent interface pattern where each controller has an `act()` method that takes observations and returns actions.

## Available Controllers

### RandomController

The `RandomController` provides a baseline by randomly sampling actions from the environment's action space. While not practical for real applications, it serves as a useful baseline for comparison and testing.

```python
class RandomController(object):
    def __init__(self, env: Env)
    def act(self) -> Sequence[Any]
```

**Key Features:**
- Random action sampling from environment action space
- Environment-agnostic implementation
- Useful for baseline comparisons

### RBC5Zone

The `RBC5Zone` controller implements a seasonal rule-based strategy for 5-zone building environments based on ASHRAE Standard 55-2004. It adjusts heating and cooling setpoints based on the time of year to maintain thermal comfort.

```python
class RBC5Zone(object):
    def __init__(self, env: Env) -> None
    def act(self, observation: List[Any]) -> Sequence[Any]
```

**Key Features:**
- Summer setpoints: 23.0°C - 26.0°C (June 1 - September 30)
- Winter setpoints: 20.0°C - 23.5°C (October 1 - May 31)
- Date-based seasonal switching
- ASHRAE Standard 55-2004 compliance

### RBCDatacenter

The `RBCDatacenter` controller maintains constant temperature setpoints optimized for datacenter environments following ASHRAE TC9.9 (2016) recommendations.

```python
class RBCDatacenter(object):
    def __init__(self, env: Env) -> None
    def act(self) -> Sequence[Any]
```

**Key Features:**
- Constant temperature range: 18°C - 27°C
- ASHRAE TC9.9 (2016) compliance
- No seasonal variation
- Optimized for server equipment thermal requirements

### RBCIncrementalDatacenter

The `RBCIncrementalDatacenter` controller provides adaptive control for datacenter environments by making incremental adjustments to setpoints based on current zone temperatures.

```python
class RBCIncrementalDatacenter(object):
    def __init__(self, env: Env) -> None
    def act(self, observation: List[Any]) -> Sequence[Any]
```

**Key Features:**
- Target temperature range: 18°C - 27°C
- Incremental setpoint adjustments (±1°C)
- Real-time temperature feedback
- Adaptive control based on mean zone temperature

## Controller Architecture

```mermaid
graph TB
    subgraph "Environment Interface"
        A[env] --> B["action_space"]
        A --> C["observation_variables"]
        A --> D["action_variables"]
    end
    
    subgraph "Controller Base Pattern"
        E["__init__(env)"] --> F["act(observation)"]
        F --> G["return action"]
    end
    
    subgraph "Specific Controllers"
        H["RandomController"] --> I["env.action_space.sample()"]
        J["RBC5Zone"] --> K["seasonal_setpoints"]
        L["RBCDatacenter"] --> M["constant_range"]
        N["RBCIncrementalDatacenter"] --> O["adaptive_adjustment"]
    end
    
    B --> E
    C --> F
    K --> P["summer: (23.0, 26.0)"]
    K --> Q["winter: (20.0, 23.5)"]
    M --> R["range: (18, 27)"]
    O --> S["±1°C adjustment"]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
```

**Title:** Controller Architecture and Interface Pattern

Sources: [sinergym/utils/controllers.py:11-154]()

## Implementation Details

```mermaid
graph LR
    subgraph "RBC5Zone Control Logic"
        A["observation"] --> B["extract date/time"]
        B --> C{"check season"}
        C -->|"Jun-Sep"| D["summer_setpoints"]
        C -->|"Oct-May"| E["winter_setpoints"]
        D --> F["return (23.0, 26.0)"]
        E --> G["return (20.0, 23.5)"]
    end
    
    subgraph "RBCIncrementalDatacenter Logic"
        H["observation"] --> I["calculate mean_temp"]
        I --> J{"temp < 18°C?"}
        I --> K{"temp > 27°C?"}
        J -->|"Yes"| L["increase setpoints +1"]
        K -->|"Yes"| M["decrease setpoints -1"]
        J -->|"No"| N["maintain current"]
        K -->|"No"| N
        L --> O["return adjusted_setpoints"]
        M --> O
        N --> O
    end
```

**Title:** Controller Decision Logic Flow

Sources: [sinergym/utils/controllers.py:50-76](), [sinergym/utils/controllers.py:122-153]()

## Usage Examples

### Basic Controller Usage

```python
import gymnasium as gym
import sinergym
from sinergym.utils.controllers import RBC5Zone

# Create environment
env = gym.make('Eplus-5zone-hot-continuous-v1')

# Initialize controller
controller = RBC5Zone(env)

# Run simulation
obs, info = env.reset()
while not (terminated or truncated):
    action = controller.act(obs)
    obs, reward, terminated, truncated, info = env.step(action)
```

### Custom Controller Implementation

To create a custom rule-based controller, inherit from an existing controller or implement the standard interface:

```python
from sinergym.utils.controllers import RBC5Zone

class CustomRuleBasedController(RBC5Zone):
    def act(self, observation: List[Any]) -> Sequence[Any]:
        # Custom logic implementation
        obs_dict = dict(zip(self.observation_variables, observation))
        
        # Extract relevant variables
        indoor_temp = obs_dict['air_temperature']
        outdoor_temp = obs_dict['outdoor_temperature']
        hour = int(obs_dict['hour'])
        
        # Apply custom rules
        if hour in range(22, 6):  # Night hours
            return (18.0, 24.0)  # Night setpoints
        elif outdoor_temp > 30:  # Hot day
            return (22.0, 25.0)  # Aggressive cooling
        else:
            return super().act(observation)  # Default seasonal logic
```

## Controller Data Flow

```mermaid
sequenceDiagram
    participant E as "Environment"
    participant C as "Controller"
    participant A as "Agent/Script"
    
    A->>E: env.reset()
    E->>A: observation, info
    A->>C: controller.act(observation)
    
    Note over C: Process observation<br/>Apply rules<br/>Calculate action
    
    C->>A: action
    A->>E: env.step(action)
    E->>A: next_obs, reward, terminated, truncated, info
    
    loop Until Episode Complete
        A->>C: controller.act(next_obs)
        C->>A: action
        A->>E: env.step(action)
        E->>A: next_obs, reward, terminated, truncated, info
    end
```

**Title:** Controller Interaction Sequence

Sources: [examples/rule_controller_example.ipynb:262-285](), [tests/test_controller.py:15-29]()

## Testing and Validation

The controllers include comprehensive test coverage that validates:

- **Action validity**: Ensuring returned actions match environment action space
- **Interface compliance**: Verifying consistent `act()` method behavior  
- **Integration testing**: Testing with actual environment instances
- **Edge case handling**: Validation of boundary conditions

Test implementations can be found in the test suite, which demonstrates proper controller usage patterns and expected behaviors.

Sources: [tests/test_controller.py:1-51](), [sinergym/utils/controllers.py:1-154](), [examples/rule_controller_example.ipynb:1-299]()

---

# Page: Deep Reinforcement Learning

# Deep Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/settings.json](.vscode/settings.json)
- [README.md](README.md)
- [docs/index.html](docs/index.html)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/pages/deep-reinforcement-learning.rst](docs/source/pages/deep-reinforcement-learning.rst)
- [docs/source/pages/gcloudAPI.rst](docs/source/pages/gcloudAPI.rst)
- [docs/source/pages/github-actions.rst](docs/source/pages/github-actions.rst)
- [docs/source/pages/introduction.rst](docs/source/pages/introduction.rst)
- [docs/source/pages/modules/sinergym.envs.eplus_env.EplusEnv.rst](docs/source/pages/modules/sinergym.envs.eplus_env.EplusEnv.rst)
- [images/logo.png](images/logo.png)
- [tests/test_stable_baselines.py](tests/test_stable_baselines.py)

</details>



This document covers Sinergym's integration with deep reinforcement learning (DRL) frameworks, specifically Stable Baselines 3, for training intelligent building control agents. It explains the training workflow, supported algorithms, evaluation mechanisms, and configuration systems.

For information about rule-based controllers, see [Rule-Based Controllers](#7.1). For details about training and evaluation scripts, see [Training and Evaluation Scripts](#7.3).

## Integration Overview

Sinergym provides seamless integration with Stable Baselines 3 (SB3), a popular deep reinforcement learning library. This integration enables training of DRL agents for building energy optimization through the standard Gymnasium interface.

```mermaid
graph TB
    subgraph "DRL Training System"
        A["User Configuration<br/>(YAML files)"]
        B["SB3 Algorithm<br/>(PPO, A2C, SAC, etc.)"]
        C["Sinergym Environment<br/>(EplusEnv)"]
        D["Training Loop<br/>(model.learn())"]
        E["Evaluation System<br/>(LoggerEvalCallback)"]
        F["Model Storage<br/>(Best models)"]
    end
    
    subgraph "Monitoring & Logging"
        G["Logger Wrappers<br/>(WandBLogger, CSVLogger)"]
        H["Weights & Biases<br/>(Cloud tracking)"]
        I["Local Storage<br/>(CSV files, models)"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
    E --> F
    D --> G
    G --> H
    G --> I
    E --> I
```

**DRL Training Architecture in Sinergym**

Sources: [docs/source/pages/deep-reinforcement-learning.rst:1-40](), [README.md:69-69]()

## Supported Algorithms

Sinergym supports multiple DRL algorithms through Stable Baselines 3, with compatibility depending on the action space type:

| Algorithm | Continuous Actions | Discrete Actions | Description |
|-----------|-------------------|------------------|-------------|
| PPO | ✓ | ✓ | Proximal Policy Optimization |
| A2C | ✓ | ✓ | Advantage Actor-Critic |
| SAC | ✓ | ✗ | Soft Actor-Critic |
| DDPG | ✓ | ✗ | Deep Deterministic Policy Gradient |
| DQN | ✗ | ✓ | Deep Q-Network |

```mermaid
flowchart LR
    A["Environment<br/>Action Space"]
    B["Continuous<br/>(Box)"]
    C["Discrete<br/>(Discrete)"]
    D["PPO<br/>A2C<br/>SAC<br/>DDPG"]
    E["PPO<br/>A2C<br/>DQN"]
    
    A --> B
    A --> C
    B --> D
    C --> E
```

**Algorithm Compatibility Matrix**

Sources: [tests/test_stable_baselines.py:29-290]()

## Training Workflow

The DRL training process in Sinergym follows a structured workflow managed by configuration files and training scripts:

```mermaid
sequenceDiagram
    participant U as "User"
    participant S as "train_agent_local_conf.py"
    participant E as "EplusEnv"
    participant A as "SB3 Algorithm"
    participant C as "LoggerEvalCallback"
    participant W as "WandB/Storage"
    
    U->>S: "Provide YAML config"
    S->>E: "Create environment"
    S->>A: "Initialize algorithm"
    S->>C: "Setup evaluation"
    
    loop Training Episodes
        A->>E: "env.step(action)"
        E->>A: "observation, reward"
        
        Note over C: "Periodic Evaluation"
        C->>E: "Evaluate current model"
        C->>W: "Log metrics"
        C->>C: "Save best model"
    end
    
    S->>W: "Save final model"
```

**DRL Training Sequence**

Sources: [docs/source/pages/deep-reinforcement-learning.rst:63-116]()

### Key Training Components

1. **Environment Setup**: Creates and configures the Sinergym environment with specified parameters and wrappers
2. **Algorithm Initialization**: Instantiates the chosen SB3 algorithm with hyperparameters
3. **Callback Configuration**: Sets up evaluation and logging callbacks
4. **Training Execution**: Runs the `model.learn()` method with specified timesteps
5. **Model Persistence**: Saves trained models and evaluation results

Sources: [docs/source/pages/deep-reinforcement-learning.rst:63-116]()

## Evaluation and Callbacks

### LoggerEvalCallback

The `LoggerEvalCallback` is a specialized evaluation callback that extends Stable Baselines 3's `EventCallback` with Sinergym-specific enhancements:

```mermaid
classDiagram
    class LoggerEvalCallback {
        +evaluation_env: EplusEnv
        +eval_freq: int
        +n_eval_episodes: int
        +best_model_save_path: str
        +log_path: str
        +on_step() bool
        +_evaluate_policy()
        +_save_best_model()
    }
    
    class BaseLoggerWrapper {
        +logger: Logger
        +get_wrapper_attr()
        +episode_summary()
    }
    
    class WandbLoggerWrapper {
        +wandb_run: Run
        +log_episode_data()
        +upload_model()
    }
    
    LoggerEvalCallback --> BaseLoggerWrapper : "requires"
    BaseLoggerWrapper <|-- WandbLoggerWrapper
```

**Evaluation Callback Architecture**

Key features of `LoggerEvalCallback`:
- Evaluates model performance at specified intervals
- Saves the best performing model (not necessarily the final one)
- Integrates with logger wrappers for comprehensive data collection
- Automatically copies normalization parameters between training and evaluation environments

Sources: [docs/source/pages/deep-reinforcement-learning.rst:12-33]()

## Training Configuration

### YAML Configuration Structure

Training is configured through YAML files that specify all aspects of the experiment:

```mermaid
graph TD
    A["Training Config<br/>(YAML)"]
    B["Environment<br/>Parameters"]
    C["Algorithm<br/>Hyperparameters"]
    D["Wrappers<br/>Configuration"]
    E["Evaluation<br/>Settings"]
    F["Cloud Integration<br/>Options"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    
    B --> B1["env_name"]
    B --> B2["env_params"]
    
    C --> C1["algorithm"]
    C --> C2["hyperparameters"]
    
    D --> D1["wrapper_list"]
    D --> D2["wrapper_params"]
    
    E --> E1["eval_freq"]
    E --> E2["n_eval_episodes"]
    
    F --> F1["wandb_config"]
    F --> F2["remote_store"]
```

**Configuration File Structure**

### Mandatory Parameters
- **Environment**: Environment ID and configuration
- **Training Episodes**: Number of episodes for training
- **Algorithm**: SB3 algorithm name and hyperparameters

### Optional Parameters
- **Environment Parameters**: Overrides for default environment settings
- **Random Seed**: For reproducible experiments
- **Pretrained Model**: Path to existing model for continuous learning
- **Wrappers**: Environment modifications and enhancements
- **Evaluation Settings**: Frequency and configuration for model evaluation
- **Cloud Integration**: Weights & Biases and Google Cloud settings

Sources: [docs/source/pages/deep-reinforcement-learning.rst:56-126]()

## Hyperparameter Optimization

Sinergym supports automated hyperparameter optimization through Weights & Biases sweeps:

```mermaid
flowchart TB
    A["Sweep Configuration<br/>(sweep.yaml)"]
    B["Sweep Agent<br/>(wandb agent)"]
    C["Training Script<br/>(train_agent.py)"]
    D["Multiple Experiments<br/>(Parallel/Sequential)"]
    E["Hyperparameter<br/>Optimization"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    subgraph "Sweep Process"
        F["Pick Configuration"]
        G["Train Model"]
        H["Evaluate Performance"]
        I["Report Metrics"]
    end
    
    B --> F
    F --> G
    G --> H
    H --> I
    I --> F
```

**Hyperparameter Sweep Workflow**

Sources: [docs/source/pages/deep-reinforcement-learning.rst:128-138]()

## Model Loading and Evaluation

Trained models can be loaded and evaluated using the dedicated evaluation script:

### Supported Model Sources
- **Local File Path**: Direct path to saved model files
- **Google Cloud Storage**: Models stored in GCS buckets (`gs://...` format)
- **Weights & Biases Artifacts**: Models tracked in WandB experiments

```mermaid
graph LR
    A["Model Sources"]
    B["Local Files<br/>(.zip, .pkl)"]
    C["Google Cloud<br/>(gs://bucket/path)"]
    D["WandB Artifacts<br/>(run:artifact)"]
    E["load_agent.py<br/>Script"]
    F["Evaluation<br/>Environment"]
    G["Performance<br/>Results"]
    
    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
```

**Model Loading and Evaluation Pipeline**

The evaluation process includes:
1. Model download and loading from specified source
2. Environment configuration with same parameters as training
3. Policy execution for specified number of episodes
4. Results storage and analysis

Sources: [docs/source/pages/deep-reinforcement-learning.rst:139-170]()

## Integration with Cloud Services

### Weights & Biases Integration

When using `WandbLoggerWrapper`, the training system automatically logs:
- Training metrics and hyperparameters
- Environment configuration and Sinergym version
- Model artifacts and evaluation results
- Episode-level performance data

### Google Cloud Integration

For cloud-based training:
- Container-based execution on Google Compute Engine
- Automated model storage in Cloud Storage
- Integration with cloud-based WandB tracking
- Auto-removal of instances after completion

Sources: [docs/source/pages/deep-reinforcement-learning.rst:89-92](), [docs/source/pages/gcloudAPI.rst:221-231]()

---

# Page: Training and Evaluation Scripts

# Training and Evaluation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/eval/load_agent.py](scripts/eval/load_agent.py)
- [scripts/eval/load_agent_example.yaml](scripts/eval/load_agent_example.yaml)
- [scripts/train/local_confs/conf_examples/train_agent_A2C.yaml](scripts/train/local_confs/conf_examples/train_agent_A2C.yaml)
- [scripts/train/local_confs/conf_examples/train_agent_DDPG.yaml](scripts/train/local_confs/conf_examples/train_agent_DDPG.yaml)
- [scripts/train/local_confs/conf_examples/train_agent_DQN.yaml](scripts/train/local_confs/conf_examples/train_agent_DQN.yaml)
- [scripts/train/local_confs/conf_examples/train_agent_PPO.yaml](scripts/train/local_confs/conf_examples/train_agent_PPO.yaml)
- [scripts/train/local_confs/conf_examples/train_agent_SAC.yaml](scripts/train/local_confs/conf_examples/train_agent_SAC.yaml)
- [scripts/train/local_confs/conf_examples/train_agent_TD3.yaml](scripts/train/local_confs/conf_examples/train_agent_TD3.yaml)
- [scripts/train/local_confs/train_agent_local_conf.py](scripts/train/local_confs/train_agent_local_conf.py)
- [scripts/train/sweep_confs/launch_agent.py](scripts/train/sweep_confs/launch_agent.py)
- [scripts/train/sweep_confs/launch_agent_conf.yaml](scripts/train/sweep_confs/launch_agent_conf.yaml)
- [scripts/train/sweep_confs/sweep_examples/A2C_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/A2C_sweep_example.yaml)
- [scripts/train/sweep_confs/sweep_examples/DDPG_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/DDPG_sweep_example.yaml)
- [scripts/train/sweep_confs/sweep_examples/DQN_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/DQN_sweep_example.yaml)
- [scripts/train/sweep_confs/sweep_examples/PPO_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/PPO_sweep_example.yaml)
- [scripts/train/sweep_confs/sweep_examples/SAC_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/SAC_sweep_example.yaml)
- [scripts/train/sweep_confs/sweep_examples/TD3_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/TD3_sweep_example.yaml)
- [scripts/train/sweep_confs/train_agent_sweep_conf.py](scripts/train/sweep_confs/train_agent_sweep_conf.py)

</details>



This document covers Sinergym's command-line training and evaluation scripts, which provide a complete workflow for training reinforcement learning agents on building energy simulation environments and evaluating their performance. These scripts handle configuration management, model persistence, experiment tracking, and cloud deployment.

For information about the underlying RL integration and algorithms, see [Deep Reinforcement Learning](#7.2). For details about the wrapper system used by these scripts, see [Wrapper System](#5).

## Overview

Sinergym provides three main types of scripts for training and evaluating RL agents:

1. **Training Scripts** - Train agents using local configurations or hyperparameter sweeps
2. **Evaluation Scripts** - Load and evaluate pre-trained models
3. **Sweep Scripts** - Execute parallel hyperparameter optimization experiments

### Script Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        A["YAML Config Files"]
        B["Algorithm Configs"]
        C["Environment Configs"]
        D["Wrapper Configs"]
    end

    subgraph "Training Scripts"
        E["train_agent_local_conf.py"]
        F["train_agent_sweep_conf.py"]
        G["launch_agent.py"]
    end

    subgraph "Evaluation Scripts"
        H["load_agent.py"]
    end

    subgraph "Model Storage"
        I["Local Filesystem"]
        J["Google Cloud Storage"]
        K["Weights & Biases Artifacts"]
    end

    subgraph "Experiment Tracking"
        L["WandB Logger"]
        M["CSV Logs"]
        N["Evaluation Callbacks"]
    end

    A --> E
    A --> F
    A --> H
    B --> E
    C --> E
    D --> E

    E --> I
    E --> J
    E --> L
    F --> K
    F --> L
    G --> F

    H --> I
    H --> J
    H --> K
    H --> M

    E --> N
    F --> N
```

*Sources: scripts/train/local_confs/train_agent_local_conf.py, scripts/eval/load_agent.py, scripts/train/sweep_confs/train_agent_sweep_conf.py, scripts/train/sweep_confs/launch_agent.py*

## Local Training Script

The primary training script [`scripts/train/local_confs/train_agent_local_conf.py`](scripts/train/local_confs/train_agent_local_conf.py:1-321) provides comprehensive functionality for training RL agents with full configuration control.

### Key Features

| Feature | Description | Configuration Section |
|---------|-------------|----------------------|
| Algorithm Support | All Stable Baselines 3 algorithms | `algorithm` |
| Environment Configuration | Full environment parameter control | `env_params` |
| Wrapper Management | Automatic wrapper application | `wrappers` |
| Model Loading | Resume from existing models | `model` |
| Evaluation Callbacks | Periodic evaluation during training | `evaluation` |
| Cloud Integration | Google Cloud storage and auto-deletion | `cloud` |

### Training Workflow

```mermaid
flowchart TD
    A["Load YAML Configuration"] --> B["Process Experiment Name"]
    B --> C["Load Pre-trained Model?"]
    C -->|Yes| D["Download Model"]
    C -->|No| E["Create Environment"]
    D --> E
    
    E --> F["Apply Wrappers"]
    F --> G["Initialize Algorithm"]
    G --> H["Setup WandB Logging?"]
    H -->|Yes| I["Configure WandB Logger"]
    H -->|No| J["Setup Evaluation Callback?"]
    I --> J
    
    J -->|Yes| K["Create Eval Environment"]
    J -->|No| L["Start Training"]
    K --> L
    
    L --> M["model.learn()"]
    M --> N["Save Model"]
    N --> O["Upload to Cloud?"]
    O -->|Yes| P["Upload Results"]
    O -->|No| Q["Auto-delete Instance?"]
    P --> Q
    Q -->|Yes| R["Delete Cloud Instance"]
    Q -->|No| S["Complete"]
    R --> S
```

*Sources: scripts/train/local_confs/train_agent_local_conf.py:58-321*

### Usage Example

```bash
python scripts/train/local_confs/train_agent_local_conf.py \
    --configuration scripts/train/local_confs/conf_examples/train_agent_PPO.yaml
```

*Sources: scripts/train/local_confs/train_agent_local_conf.py:35-44*

## Evaluation Script

The evaluation script [`scripts/eval/load_agent.py`](scripts/eval/load_agent.py:1-223) loads pre-trained models and evaluates their performance across multiple episodes.

### Model Loading Sources

The script supports loading models from three sources:

| Source | Configuration | Description |
|--------|---------------|-------------|
| Local Path | `model.local_path` | Direct filesystem path |
| Google Cloud | `model.bucket_path` | GCS bucket path |
| Weights & Biases | `model.entity`, `model.project` | WandB artifact system |

### Evaluation Process

```mermaid
sequenceDiagram
    participant Script as "load_agent.py"
    participant Config as "YAML Config"
    participant Storage as "Model Storage"
    participant Env as "Environment"
    participant Agent as "Loaded Agent"

    Script->>Config: "Load configuration"
    Script->>Storage: "Download model"
    Storage-->>Script: "Model file"
    Script->>Env: "Create environment"
    Script->>Agent: "Load model"
    
    loop "For each episode"
        Script->>Env: "env.reset()"
        loop "Until episode ends"
            Script->>Agent: "model.predict(obs)"
            Agent-->>Script: "action"
            Script->>Env: "env.step(action)"
            Env-->>Script: "obs, reward, done, info"
        end
    end
    
    Script->>Env: "env.close()"
```

*Sources: scripts/eval/load_agent.py:174-184*

### Usage Example

```bash
python scripts/eval/load_agent.py \
    --configuration scripts/eval/load_agent_example.yaml
```

*Sources: scripts/eval/load_agent.py:29-38*

## Configuration System

All scripts use YAML configuration files that provide structured parameter management across different aspects of the experiment.

### Configuration Structure

```mermaid
graph LR
    subgraph "YAML Configuration"
        A["Basic Settings"]
        B["Algorithm Config"]
        C["Model Loading"]
        D["Environment Params"]
        E["Wrappers"]
        F["Evaluation"]
        G["Cloud Settings"]
    end

    A --> A1["experiment_name<br/>environment<br/>episodes"]
    B --> B1["name: stable_baselines3:PPO<br/>parameters<br/>log_interval"]
    C --> C1["local_path<br/>bucket_path<br/>wandb artifacts"]
    D --> D1["env_yaml_config<br/>env_params<br/>seed, reward"]
    E --> E1["wrappers_yaml_config<br/>wrapper definitions"]
    F --> F1["eval_freq<br/>eval_length"]
    G --> G1["remote_store<br/>auto_delete"]
```

*Sources: scripts/train/local_confs/conf_examples/train_agent_PPO.yaml:1-106*

### Algorithm Configuration Examples

The repository includes pre-configured examples for all supported algorithms:

| Algorithm | Configuration File | Key Parameters |
|-----------|-------------------|----------------|
| PPO | `train_agent_PPO.yaml` | `learning_rate`, `n_steps`, `batch_size` |
| A2C | `train_agent_A2C.yaml` | `learning_rate`, `n_steps`, `gae_lambda` |
| SAC | `train_agent_SAC.yaml` | `learning_rate`, `buffer_size`, `batch_size` |
| DDPG | `train_agent_DDPG.yaml` | `learning_rate`, `buffer_size`, `tau` |
| DQN | `train_agent_DQN.yaml` | `learning_rate`, `buffer_size`, `target_update_interval` |
| TD3 | `train_agent_TD3.yaml` | `learning_rate`, `policy_delay`, `target_policy_noise` |

*Sources: scripts/train/local_confs/conf_examples/train_agent_PPO.yaml, scripts/train/local_confs/conf_examples/train_agent_A2C.yaml, scripts/train/local_confs/conf_examples/train_agent_SAC.yaml, scripts/train/local_confs/conf_examples/train_agent_DDPG.yaml, scripts/train/local_confs/conf_examples/train_agent_DQN.yaml, scripts/train/local_confs/conf_examples/train_agent_TD3.yaml*

## Hyperparameter Sweeps

Sinergym integrates with Weights & Biases for systematic hyperparameter optimization through sweep configurations.

### Sweep Architecture

```mermaid
graph TB
    subgraph "Sweep Configuration"
        A["Sweep YAML"]
        B["Parameter Grid"]
        C["Method: grid/random/bayes"]
    end

    subgraph "Launch System"
        D["launch_agent.py"]
        E["Parallel Processes"]
        F["Sequential Experiments"]
    end

    subgraph "Training Execution"
        G["train_agent_sweep_conf.py"]
        H["WandB Integration"]
        I["Experiment Tracking"]
    end

    A --> D
    B --> G
    C --> G
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

*Sources: scripts/train/sweep_confs/launch_agent.py, scripts/train/sweep_confs/train_agent_sweep_conf.py*

### Sweep Configuration Structure

The sweep system uses specialized YAML files that define parameter grids:

```yaml
# From PPO_sweep_example.yaml
parameters:
  learning_rate:
    values: 
      - 3.0e-4
      - 1.0e-3
  batch_size:
    values:
      - 256
      - 512
```

*Sources: scripts/train/sweep_confs/sweep_examples/PPO_sweep_example.yaml:26-35*

### Parallel Execution

The [`launch_agent.py`](scripts/train/sweep_confs/launch_agent.py:1-104) script manages parallel sweep execution:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `parallel_agents` | Number of concurrent processes | 1 |
| `sequential_experiments` | Experiments per agent | 1 |
| `sweep_id` | WandB sweep identifier | Required |

*Sources: scripts/train/sweep_confs/launch_agent_conf.yaml:1-18*

## Model Management

The scripts provide comprehensive model management capabilities across different storage backends.

### Model Loading Process

```mermaid
flowchart TD
    A["Check Configuration"] --> B{"Local Path?"}
    B -->|Yes| C["Load from Filesystem"]
    B -->|No| D{"WandB Artifact?"}
    D -->|Yes| E["Download from WandB"]
    D -->|No| F{"Google Cloud?"}
    F -->|Yes| G["Download from GCS"]
    F -->|No| H["Train from Scratch"]
    
    C --> I["model = alg_cls.load(path)"]
    E --> J["artifact.download()"]
    G --> K["gcloud.read_from_bucket()"]
    J --> I
    K --> I
    H --> L["model = alg_cls(env=env, **params)"]
```

*Sources: scripts/train/local_confs/train_agent_local_conf.py:72-109, scripts/eval/load_agent.py:69-106*

### Model Saving

All training scripts automatically save models at completion:

- **Local saving**: [`env.get_wrapper_attr('workspace_path') + '/model'`](scripts/train/local_confs/train_agent_local_conf.py:272)
- **Cloud upload**: Configurable via `cloud.remote_store` parameter
- **WandB artifacts**: Automatic when using `WandBLogger` wrapper

*Sources: scripts/train/local_confs/train_agent_local_conf.py:272, scripts/train/local_confs/train_agent_local_conf.py:284-292*

## Cloud Integration

The scripts include comprehensive Google Cloud Platform integration for scalable experimentation.

### Cloud Features

| Feature | Configuration | Description |
|---------|---------------|-------------|
| Storage Upload | `cloud.remote_store` | Upload results to GCS bucket |
| Auto-deletion | `cloud.auto_delete` | Delete compute instances after completion |
| Model Loading | `model.bucket_path` | Load models from GCS |

### Cloud Workflow

```mermaid
sequenceDiagram
    participant Script as "Training Script"
    participant GCS as "Google Cloud Storage"
    participant Instance as "Compute Instance"

    Script->>GCS: "Download model (if specified)"
    Script->>Script: "Execute training"
    Script->>GCS: "Upload results"
    alt Auto-delete enabled
        Script->>Instance: "Delete instance"
    end
```

*Sources: scripts/train/local_confs/train_agent_local_conf.py:283-299, scripts/eval/load_agent.py:186-207*

The training and evaluation scripts provide a complete, production-ready system for managing RL experiments on building energy simulation environments, with robust configuration management, multiple storage backends, and cloud deployment capabilities.

---

# Page: Logging and Monitoring

# Logging and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/output_structure.png](docs/source/_static/output_structure.png)
- [docs/source/pages/extra-configuration.rst](docs/source/pages/extra-configuration.rst)
- [docs/source/pages/modules/sinergym.utils.common.rst](docs/source/pages/modules/sinergym.utils.common.rst)
- [docs/source/pages/modules/sinergym.utils.constants.rst](docs/source/pages/modules/sinergym.utils.constants.rst)
- [docs/source/pages/modules/sinergym.utils.controllers.rst](docs/source/pages/modules/sinergym.utils.controllers.rst)
- [docs/source/pages/modules/sinergym.utils.logger.rst](docs/source/pages/modules/sinergym.utils.logger.rst)
- [docs/source/pages/modules/sinergym.utils.rewards.rst](docs/source/pages/modules/sinergym.utils.rewards.rst)
- [docs/source/pages/modules/sinergym.utils.rst](docs/source/pages/modules/sinergym.utils.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.rst](docs/source/pages/modules/sinergym.utils.wrappers.rst)
- [docs/source/pages/output.rst](docs/source/pages/output.rst)
- [examples/sinergym_package.ipynb](examples/sinergym_package.ipynb)
- [scripts/consult_environment.py](scripts/consult_environment.py)
- [sinergym/utils/callbacks.py](sinergym/utils/callbacks.py)
- [sinergym/utils/logger.py](sinergym/utils/logger.py)

</details>



This page covers Sinergym's comprehensive logging and monitoring system, which provides multi-layered tracking capabilities for building energy simulations and reinforcement learning experiments. The system encompasses terminal output, file-based data logging, experiment tracking integration, and performance monitoring during training.

For information about the output file structure and data formats, see [Output Management](#8.1). For evaluation strategies and callback usage during training, see [Evaluation and Callbacks](#8.2).

## Logging Architecture Overview

Sinergym implements a hierarchical logging system that captures different types of information at various levels of detail. The architecture supports both real-time feedback and persistent data storage.

```mermaid
graph TB
    subgraph "Application Layer"
        A["User/Researcher"]
        B["Training Scripts"]
        C["Environment Interactions"]
    end

    subgraph "Logging Infrastructure"
        D["TerminalLogger"]
        E["LoggerStorage"]
        F["BaseLoggerWrapper"]
        G["LoggerEvalCallback"]
    end

    subgraph "Output Systems"
        H["Console Output"]
        I["CSV Files"]
        J["WandB Dashboard"]
        K["Model Checkpoints"]
    end

    subgraph "Data Storage"
        L["progress.csv"]
        M["observations.csv"]
        N["actions.csv"]
        O["rewards.csv"]
        P["evaluation_metrics.csv"]
    end

    A --> B
    B --> C
    C --> F
    
    D --> H
    E --> I
    F --> E
    G --> K
    
    F --> L
    F --> M
    F --> N
    F --> O
    G --> P
    
    F --> J
    G --> J
```

**Core Logging Architecture Components**
Sources: [sinergym/utils/logger.py:1-253](), [sinergym/utils/callbacks.py:1-236](), [sinergym/utils/wrappers.py]()

## Terminal Logging System

The terminal logging system provides real-time feedback during simulation execution and training processes. It uses customizable formatters and logging levels to control output verbosity.

```mermaid
graph LR
    A["TerminalLogger"] --> B["CustomFormatter"]
    A --> C["TqdmLoggingHandler"]
    
    B --> D["Color-coded Messages"]
    C --> E["Progress Bar Integration"]
    
    F["SimpleLogger"] --> G["Basic Message Output"]
    
    H["Log Levels"] --> I["DEBUG"]
    H --> J["INFO"] 
    H --> K["WARNING"]
    H --> L["ERROR"]
    H --> M["CRITICAL"]
```

**Terminal Logger Implementation**

The `TerminalLogger` class provides the primary interface for console output with customizable formatting and progress bar integration.

Sources: [sinergym/utils/logger.py:47-75]()

Key components:
- `CustomFormatter`: Applies color coding based on log levels [sinergym/utils/logger.py:12-33]()
- `TqdmLoggingHandler`: Integrates with tqdm progress bars to prevent output interference [sinergym/utils/logger.py:35-45]()
- `SimpleLogger`: Provides basic message output without formatting [sinergym/utils/logger.py:77-102]()

## Simulation Data Storage

The `LoggerStorage` class manages the collection and temporary storage of simulation data before writing to persistent formats.

```mermaid
graph TD
    A["LoggerStorage"] --> B["observations: List[List[float]]"]
    A --> C["normalized_observations: List[List[float]]"]
    A --> D["actions: List[Union[int, np.ndarray]]"]
    A --> E["rewards: List[float]"]
    A --> F["infos: List[Dict[str, Any]]"]
    A --> G["terminateds: List[bool]"]
    A --> H["truncateds: List[bool]"]
    A --> I["custom_metrics: List[Any]"]
    
    J["log_interaction()"] --> A
    K["log_norm_obs()"] --> A
    L["reset_data()"] --> A
```

**Data Collection Methods**

Sources: [sinergym/utils/logger.py:104-197]()

The `LoggerStorage` class provides methods for collecting different types of simulation data:
- `log_interaction()`: Records complete step interactions [sinergym/utils/logger.py:121-157]()
- `log_norm_obs()`: Stores normalized observations [sinergym/utils/logger.py:158-167]()
- `log_obs()`: Records raw observations [sinergym/utils/logger.py:168-177]()
- `log_info()`: Stores info dictionary data [sinergym/utils/logger.py:178-185]()
- `reset_data()`: Clears all stored data [sinergym/utils/logger.py:186-197]()

## WandB Integration

Sinergym provides integration with Weights & Biases for experiment tracking and visualization through the `WandBOutputFormat` class.

```mermaid
graph TB
    A["WandBOutputFormat"] --> B["SB3 Integration"]
    A --> C["Custom Metrics"]
    A --> D["Step Tracking"]
    
    B --> E["time/* metrics"]
    B --> F["train/* metrics"] 
    B --> G["rollout/* metrics"]
    
    C --> H["Evaluation/* metrics"]
    C --> I["best_model/* metrics"]
    
    D --> J["time/total_timesteps"]
    
    K["wandb.define_metric()"] --> L["X-axis Configuration"]
    M["wandb.log()"] --> N["Data Upload"]
```

**WandB Logger Configuration**

Sources: [sinergym/utils/logger.py:199-253]()

The `WandBOutputFormat` class extends Stable Baselines 3's logging capabilities:
- Defines metric step relationships for proper X-axis scaling [sinergym/utils/logger.py:209-216]()
- Filters and processes key-value pairs for logging [sinergym/utils/logger.py:217-244]()
- Integrates with SB3's native logging system

## Evaluation Callback System

The `LoggerEvalCallback` provides automated model evaluation and logging during training processes.

```mermaid
graph TD
    A["LoggerEvalCallback"] --> B["Evaluation Execution"]
    A --> C["Model Saving"]
    A --> D["Metrics Collection"]
    A --> E["WandB Logging"]
    
    B --> F["_evaluate_policy()"]
    C --> G["best_model.zip"]
    D --> H["evaluation_metrics.csv"]
    E --> I["Evaluation/* metrics"]
    
    F --> J["n_eval_episodes"]
    F --> K["deterministic actions"]
    
    L["_on_step()"] --> M["eval_freq check"]
    M --> N["_on_event()"]
    N --> B
    
    O["_sync_envs()"] --> P["NormalizeObservation sync"]
```

**Callback Workflow**

Sources: [sinergym/utils/callbacks.py:18-236]()

The evaluation callback operates through several key methods:
- `_on_step()`: Checks if evaluation should trigger based on frequency [sinergym/utils/callbacks.py:95-103]()
- `_on_event()`: Executes full evaluation cycle [sinergym/utils/callbacks.py:105-192]()
- `_evaluate_policy()`: Runs evaluation episodes and collects metrics [sinergym/utils/callbacks.py:207-235]()
- `_sync_envs()`: Synchronizes training and evaluation environments [sinergym/utils/callbacks.py:193-206]()

**Evaluation Features**:
- Configurable evaluation frequency and episode count [sinergym/utils/callbacks.py:24-49]()
- Automatic best model detection and saving [sinergym/utils/callbacks.py:162-188]()
- WandB integration for evaluation metrics [sinergym/utils/callbacks.py:84-94]()
- Normalization calibration preservation [sinergym/utils/callbacks.py:172-183]()

## Logger Configuration and Levels

Sinergym supports dynamic logger level configuration for different system components.

| Component | Default Level | Purpose |
|-----------|---------------|---------|
| ENVIRONMENT | INFO | Environment lifecycle events |
| SIMULATOR | INFO | EnergyPlus simulation status |
| MODEL | INFO | Building model operations |
| REWARD | INFO | Reward calculation details |
| WRAPPER | INFO | Wrapper operation logs |
| CALLBACK | INFO | Training callback events |

**Dynamic Level Setting**

Users can modify logging levels at runtime using the package-level configuration:

```python
import sinergym
sinergym.set_logger_level('ENVIRONMENT', 'DEBUG')
```

Sources: [examples/sinergym_package.ipynb:115-132](), [sinergym/utils/constants.py]()

## Output File Structure

The logging system generates a structured directory hierarchy containing various data files and evaluation results.

```mermaid
graph TD
    A["<env_name>-res<num>"] --> B["episode-<num>/"]
    A --> C["progress.csv"]
    A --> D["evaluation/"]
    A --> E["weather_variability_config.csv"]
    
    B --> F["monitor/"]
    B --> G["output/"]
    B --> H["environment.epJSON"]
    B --> I["weather.epw"]
    
    F --> J["observations.csv"]
    F --> K["actions.csv"]
    F --> L["rewards.csv"]
    F --> M["infos.csv"]
    F --> N["normalized_observations.csv"]
    
    D --> O["best_model.zip"]
    D --> P["evaluation_metrics.csv"]
    D --> Q["mean.txt"]
    D --> R["var.txt"]
```

**File Descriptions**

Sources: [docs/source/pages/output.rst:5-66]()

The logging system creates several types of output files:
- **progress.csv**: Episode-level summary metrics [docs/source/pages/output.rst:47-48]()
- **monitor/ directory**: Timestep-by-timestep interaction data [docs/source/pages/output.rst:24-43]()
- **evaluation/ directory**: Training evaluation results and best models [docs/source/pages/output.rst:59-66]()
- **Configuration files**: Environment and wrapper settings preservation

This comprehensive logging and monitoring system ensures complete traceability of experiments while providing real-time feedback and integration with modern MLOps tools.

---

# Page: Output Management

# Output Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/output_structure.png](docs/source/_static/output_structure.png)
- [docs/source/pages/extra-configuration.rst](docs/source/pages/extra-configuration.rst)
- [docs/source/pages/modules/sinergym.utils.common.rst](docs/source/pages/modules/sinergym.utils.common.rst)
- [docs/source/pages/modules/sinergym.utils.constants.rst](docs/source/pages/modules/sinergym.utils.constants.rst)
- [docs/source/pages/modules/sinergym.utils.controllers.rst](docs/source/pages/modules/sinergym.utils.controllers.rst)
- [docs/source/pages/modules/sinergym.utils.logger.rst](docs/source/pages/modules/sinergym.utils.logger.rst)
- [docs/source/pages/modules/sinergym.utils.rewards.rst](docs/source/pages/modules/sinergym.utils.rewards.rst)
- [docs/source/pages/modules/sinergym.utils.rst](docs/source/pages/modules/sinergym.utils.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.rst](docs/source/pages/modules/sinergym.utils.wrappers.rst)
- [docs/source/pages/output.rst](docs/source/pages/output.rst)
- [examples/sinergym_package.ipynb](examples/sinergym_package.ipynb)
- [scripts/consult_environment.py](scripts/consult_environment.py)
- [sinergym/utils/callbacks.py](sinergym/utils/callbacks.py)
- [sinergym/utils/logger.py](sinergym/utils/logger.py)

</details>



This page covers the comprehensive output management system in Sinergym, including the structure and content of simulation outputs, logging mechanisms, and data formats generated during environment interactions and training processes.

For information about configuring logging levels and wrapper-specific output settings, see [Wrapper System](#5). For details about evaluation and callback mechanisms, see [Evaluation and Callbacks](#8.2).

## Output Directory Structure

Sinergym creates a structured output directory for each simulation run, named `<env_name>-res<num_simulation>`. The directory structure follows a consistent hierarchy designed to organize different types of simulation data.

```mermaid
graph TD
    A["Root Output Directory<br/><env_name>-res<num_simulation>"] --> B["episode-<num_episode>/"]
    A --> C["progress.csv"]
    A --> D["weather_variability_config.csv"]
    A --> E["data_available.txt"]
    A --> F["env_config.pyyaml"]
    A --> G["wrappers_config.pyyaml"]
    A --> H["evaluation/"]
    A --> I["mean.txt & var.txt"]
    
    B --> J["environment.epJSON"]
    B --> K["weather.epw"]
    B --> L["monitor/"]
    B --> M["output/"]
    
    L --> N["observations.csv"]
    L --> O["agent_actions.csv"]
    L --> P["simulated_actions.csv"]
    L --> Q["rewards.csv"]
    L --> R["infos.csv"]
    L --> S["normalized_observations.csv"]
    L --> T["custom_metrics.csv"]
    
    H --> U["best_model.zip"]
    H --> V["evaluation_metrics.csv"]
    H --> W["mean.txt & var.txt"]
    
    M --> X["EnergyPlus Output Files"]
```

**Sources:** [docs/source/pages/output.rst:1-69]()

## Episode Data Management

Each simulation episode generates a dedicated directory containing all episode-specific data. The `ModelJSON` class manages the creation and organization of these directories.

### Episode Directory Contents

| File Type | Description | Generated When |
|-----------|-------------|----------------|
| `environment.epJSON` | Building model used for the episode | Always |
| `weather.epw` | Weather file (potentially modified for variability) | Always |
| `monitor/` directory | Agent-environment interaction data | When wrapped with `LoggerWrapper` and `CSVLogger` |
| `output/` directory | EnergyPlus simulation output files | Always |

The number of episode directories retained is controlled by the `max_ep_store` parameter in the environment configuration.

**Sources:** [docs/source/pages/output.rst:18-46]()

## Interaction Data Logging

The `LoggerStorage` class manages the storage of agent-environment interactions during simulation episodes. This class provides methods for logging various types of data in a structured format.

```mermaid
graph LR
    A["LoggerStorage"] --> B["log_interaction()"]
    A --> C["log_norm_obs()"]
    A --> D["log_obs()"]
    A --> E["log_info()"]
    A --> F["reset_data()"]
    
    B --> G["observations: List[List[float]]"]
    B --> H["actions: List[Union[int, np.ndarray, List[float]]]"]
    B --> I["rewards: List[float]"]
    B --> J["infos: List[Dict[str, Any]]"]
    B --> K["terminateds: List[bool]"]
    B --> L["truncateds: List[bool]"]
    
    C --> M["normalized_observations: List[List[float]]"]
```

**Sources:** [sinergym/utils/logger.py:104-197]()

### CSV Output Files

When environments are wrapped with `CSVLogger`, the following CSV files are generated in the `monitor/` directory:

| CSV File | Content | Data Source |
|----------|---------|-------------|
| `observations.csv` | Environment observations at each timestep | `LoggerStorage.observations` |
| `agent_actions.csv` | Actions taken by the agent | `LoggerStorage.actions` |
| `simulated_actions.csv` | Actual actions executed in simulation | Environment action processing |
| `rewards.csv` | Reward values at each timestep | `LoggerStorage.rewards` |
| `infos.csv` | Info dictionary contents | `LoggerStorage.infos` |
| `normalized_observations.csv` | Normalized observation values | `LoggerStorage.normalized_observations` |
| `custom_metrics.csv` | User-defined custom metrics | `LoggerStorage.custom_metrics` |

**Sources:** [docs/source/pages/output.rst:24-43]()

## Terminal and Console Logging

Sinergym provides multiple logging classes for different output destinations and formatting requirements.

```mermaid
graph TD
    A["TerminalLogger"] --> B["getLogger()"]
    C["SimpleLogger"] --> D["getLogger()"]
    E["CustomFormatter"] --> F["format()"]
    G["TqdmLoggingHandler"] --> H["emit()"]
    
    B --> I["logging.Logger with CustomFormatter"]
    D --> J["logging.Logger with simple format"]
    E --> K["Color-coded log messages"]
    G --> L["tqdm-compatible log output"]
    
    I --> M["LOG_FORMAT constant"]
    K --> N["Debug/Info/Warning/Error colors"]
    L --> O["Progress bar integration"]
```

The `TerminalLogger` class creates loggers with custom formatting and color coding, while `TqdmLoggingHandler` ensures compatibility with progress bars during simulation.

**Sources:** [sinergym/utils/logger.py:47-102]()

## Evaluation Output Management

The `LoggerEvalCallback` class manages evaluation outputs during training processes, providing comprehensive tracking of model performance and automatic best model saving.

```mermaid
graph TD
    A["LoggerEvalCallback"] --> B["_on_event()"]
    B --> C["_evaluate_policy()"]
    B --> D["_sync_envs()"]
    B --> E["Save evaluation metrics"]
    B --> F["Save best model"]
    
    C --> G["Run n_eval_episodes"]
    C --> H["Collect episode summaries"]
    C --> I["Calculate mean metrics"]
    
    D --> J["Sync normalization data"]
    D --> K["Deactivate eval env updates"]
    
    E --> L["evaluation_metrics.csv"]
    F --> M["best_model.zip"]
    F --> N["Normalization calibration files"]
    
    L --> O["evaluation/ directory"]
    M --> O
    N --> O
```

The callback evaluates agents at specified intervals and maintains a CSV file with evaluation metrics, automatically saving the best performing model based on mean reward.

**Sources:** [sinergym/utils/callbacks.py:105-192]()

### Evaluation Directory Structure

| File | Description | Creation Condition |
|------|-------------|-------------------|
| `best_model.zip` | Best performing model during training | When mean reward improves |
| `evaluation_metrics.csv` | Summary of all evaluation runs | After each evaluation |
| `mean.txt` & `var.txt` | Normalization parameters for best model | When `NormalizeObservation` wrapper is used |

**Sources:** [docs/source/pages/output.rst:59-66]()

## WandB Integration

For experiment tracking and visualization, Sinergym integrates with Weights & Biases through the `WandBOutputFormat` class and `WandBLogger` wrapper.

```mermaid
graph LR
    A["WandBOutputFormat"] --> B["write()"]
    C["WandBLogger wrapper"] --> D["_log_data()"]
    E["LoggerEvalCallback"] --> F["wandb metrics"]
    
    B --> G["Filter excluded metrics"]
    B --> H["Log to wandb.log()"]
    
    D --> I["Episode data logging"]
    D --> J["Real-time metrics"]
    
    F --> K["Evaluation/* metrics"]
    F --> L["best_model/* metrics"]
    
    H --> M["Training metrics"]
    I --> M
    K --> M
    L --> M
```

The integration defines custom metric hierarchies with step metrics for proper visualization in WandB dashboards.

**Sources:** [sinergym/utils/logger.py:203-244](), [sinergym/utils/callbacks.py:84-94]()

## Configuration Serialization

Sinergym automatically generates configuration files to ensure reproducibility and transparency of experiments.

| Configuration File | Content | Purpose |
|-------------------|---------|---------|
| `env_config.pyyaml` | Environment initialization parameters | Reproducibility of environment setup |
| `wrappers_config.pyyaml` | Applied wrapper configurations | Reproducibility of wrapper stack |
| `weather_variability_config.csv` | Weather variability parameters per episode | Tracking stochastic weather modifications |

These files enable exact reproduction of experimental conditions and provide transparency about environment modifications.

**Sources:** [docs/source/pages/output.rst:49-58]()

## Summary Metrics and Progress Tracking

The `progress.csv` file contains episode-level summary metrics generated by logger wrappers. The structure and content depend on the specific `LoggerWrapper` implementation used.

Common summary metrics include:
- Mean power consumption
- Cumulative rewards
- Comfort penalties
- Episode length statistics
- Environmental conditions summary

This file enables analysis of learning progress and environment performance across multiple episodes.

**Sources:** [docs/source/pages/output.rst:47-48]()

---

# Page: Evaluation and Callbacks

# Evaluation and Callbacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/pages/modules/sinergym.utils.wrappers.ReduceObservationWrapper.rst](docs/source/pages/modules/sinergym.utils.wrappers.ReduceObservationWrapper.rst)
- [docs/source/pages/usage-example.rst](docs/source/pages/usage-example.rst)
- [examples/basic_example.ipynb](examples/basic_example.ipynb)
- [examples/change_environment.ipynb](examples/change_environment.ipynb)
- [examples/drl.ipynb](examples/drl.ipynb)
- [examples/logging_unused_variables.ipynb](examples/logging_unused_variables.ipynb)
- [examples/personalize_loggerwrapper.ipynb](examples/personalize_loggerwrapper.ipynb)
- [examples/rule_controller_example.ipynb](examples/rule_controller_example.ipynb)
- [examples/wrappers_examples.ipynb](examples/wrappers_examples.ipynb)
- [sinergym/utils/callbacks.py](sinergym/utils/callbacks.py)
- [sinergym/utils/logger.py](sinergym/utils/logger.py)

</details>



This document covers Sinergym's callback system for deep reinforcement learning training, specifically focusing on evaluation callbacks that enable periodic model assessment, automatic best model saving, and comprehensive logging integration. For information about basic logging and output management, see [Output Management](#8.1).

## Overview

Sinergym provides specialized callbacks that extend Stable Baselines 3's callback system to support building energy simulation environments. The primary callback implementation is `LoggerEvalCallback`, which enables automatic model evaluation during training, best model tracking, and seamless integration with Sinergym's logging infrastructure.

The callback system addresses key requirements in RL training for building control:
- Periodic evaluation using separate evaluation environments
- Automatic saving of best-performing models
- Integration with experiment tracking platforms (WandB)
- Synchronization of normalization parameters between training and evaluation
- Comprehensive metrics collection and storage

## LoggerEvalCallback Architecture

```mermaid
graph TB
    subgraph "Training Process"
        A[SB3_Algorithm] --> B[LoggerEvalCallback]
        B --> C{Evaluation_Frequency_Check}
    end
    
    subgraph "Evaluation Environment Setup"
        C -->|Yes| D[Close_Training_Env]
        D --> E[Sync_Environments]
        E --> F[Run_Evaluation_Episodes]
    end
    
    subgraph "Model Assessment"
        F --> G[Calculate_Metrics]
        G --> H{Better_Than_Best?}
        H -->|Yes| I[Save_Best_Model]
        H -->|No| J[Continue]
        I --> J
    end
    
    subgraph "Logging Integration"
        G --> K[Log_to_CSV]
        G --> L[Log_to_WandB]
        I --> M[Save_Normalization_Data]
    end
    
    subgraph "Resume Training"
        J --> N[Reset_Training_Env]
        K --> N
        L --> N
        M --> N
    end
```

The `LoggerEvalCallback` operates as an event-driven callback that triggers evaluation at specified intervals during training. It manages the complete evaluation lifecycle from environment synchronization to metric logging.

Sources: [sinergym/utils/callbacks.py:18-236](), [examples/drl.ipynb:321-330]()

## Callback Implementation Details

### Core Components

```mermaid
graph LR
    subgraph "LoggerEvalCallback"
        A[__init__] --> B[_on_step]
        B --> C[_on_event]
        C --> D[_evaluate_policy]
        C --> E[_sync_envs]
    end
    
    subgraph "External Dependencies"
        F[BaseLoggerWrapper] --> A
        G[NormalizeObservation] --> E
        H[WandBLogger] --> C
        I[SB3_Model] --> D
    end
    
    subgraph "Output Management"
        C --> J[CSV_Files]
        C --> K[WandB_Metrics]
        C --> L[Best_Model_ZIP]
        C --> M[Normalization_Data]
    end
```

The callback requires several key parameters for initialization:

| Parameter | Type | Description |
|-----------|------|-------------|
| `eval_env` | `gym.Env` | Separate environment for evaluation |
| `train_env` | `gym.Env` | Training environment (must have BaseLoggerWrapper) |
| `n_eval_episodes` | `int` | Number of episodes per evaluation |
| `eval_freq_episodes` | `int` | Frequency of evaluation in training episodes |
| `deterministic` | `bool` | Whether to use deterministic policy during evaluation |
| `excluded_metrics` | `List[str]` | Metrics to exclude from evaluation summary |

Sources: [sinergym/utils/callbacks.py:24-49]()

### Evaluation Frequency and Timing

The callback calculates evaluation frequency based on timesteps rather than episodes to align with SB3's internal timestep counting:

```
eval_freq = eval_freq_episodes * timestep_per_episode - eval_freq_episodes
```

This adjustment accounts for the automatic environment reset that occurs after the last training step, ensuring evaluations trigger at the intended intervals.

Sources: [sinergym/utils/callbacks.py:62-63]()

## Environment Synchronization

### Normalization Synchronization

When both training and evaluation environments use `NormalizeObservation` wrappers, the callback synchronizes normalization parameters to ensure fair evaluation:

```mermaid
graph TB
    A[Training_Env] -->|Extract| B[Mean_Values]
    A -->|Extract| C[Variance_Values]
    B --> D[Sync_to_Eval_Env]
    C --> D
    D --> E[Deactivate_Update]
    E --> F[Set_Eval_Mean]
    F --> G[Set_Eval_Variance]
    G --> H[Ready_for_Evaluation]
```

This synchronization ensures that evaluation uses the same normalization parameters learned during training, providing consistent and comparable results.

Sources: [sinergym/utils/callbacks.py:193-206]()

### WandB Integration Management

The callback carefully manages WandB logging state during evaluation to prevent conflicts:

1. Temporarily disable WandB session finishing for training environment
2. Close training environment for evaluation
3. Re-enable WandB session finishing
4. Perform evaluation with synchronized environments

Sources: [sinergym/utils/callbacks.py:110-114]()

## Evaluation Process

### Policy Evaluation Loop

```mermaid
graph TD
    A[Start_Evaluation] --> B[Reset_Eval_Env]
    B --> C{Episode_Complete?}
    C -->|No| D[Get_Model_Action]
    D --> E[Step_Environment]
    E --> C
    C -->|Yes| F[Store_Episode_Summary]
    F --> G{More_Episodes?}
    G -->|Yes| B
    G -->|No| H[Calculate_Metrics]
    H --> I[Return_Results]
```

The evaluation process runs deterministic episodes by default, using the trained model to predict actions without exploration noise. Each episode's summary metrics are collected from the logger wrapper.

Sources: [sinergym/utils/callbacks.py:207-235]()

### Metrics Collection and Processing

The callback collects metrics from the evaluation environment's logger wrapper and processes them into summary statistics:

- **Mean reward**: Average reward across evaluation episodes
- **Standard deviation**: Reward variability measure
- **Custom metrics**: Additional metrics from logger wrapper (configurable)

Excluded metrics (e.g., `episode_num`, `length (timesteps)`, `time_elapsed (hours)`) are filtered out during processing to focus on performance indicators.

Sources: [sinergym/utils/callbacks.py:78-82](), [sinergym/utils/callbacks.py:127-133]()

## Best Model Tracking and Saving

### Model Comparison and Saving

```mermaid
graph TB
    A[Current_Evaluation] --> B{Mean_Reward > Best_Mean_Reward?}
    B -->|Yes| C[Update_Best_Reward]
    C --> D[Save_Model_ZIP]
    D --> E[Save_Normalization_Data]
    E --> F[Log_Best_Model_WandB]
    B -->|No| G[Continue_Training]
    F --> G
```

The callback maintains a running record of the best mean reward achieved during training. When a new best model is found:

1. **Model file**: Saved as `best_model.zip` in evaluation directory
2. **Normalization data**: Mean and variance saved as separate text files
3. **WandB logging**: Best model metrics logged to experiment tracking

Sources: [sinergym/utils/callbacks.py:162-188]()

### Normalization Data Persistence

When the evaluation environment uses `NormalizeObservation`, the callback saves normalization calibration data alongside the best model:

- `mean.txt`: Observation means for normalization
- `var.txt`: Observation variances for normalization

This enables proper model loading and evaluation later with consistent normalization parameters.

Sources: [sinergym/utils/callbacks.py:172-183]()

## Integration with Logging Systems

### CSV Output Management

The callback creates and maintains an `evaluation_metrics.csv` file in the evaluation directory, containing:

- Evaluation number and timestep information
- Mean rewards and standard deviations
- Custom metrics from logger wrapper
- Timestamps and training progress indicators

Sources: [sinergym/utils/callbacks.py:136-145]()

### WandB Integration

```mermaid
graph LR
    subgraph "WandB Metrics Organization"
        A[Evaluation/*] -->|step_metric| B[evaluation_num]
        C[best_model/*] -->|step_metric| D[evaluation_num]
    end
    
    subgraph "Metric Categories"
        E[Training_Metrics]
        F[Evaluation_Metrics] 
        G[Best_Model_Metrics]
    end
    
    A --> F
    C --> G
```

The callback automatically configures WandB metric organization with custom step metrics, enabling proper time-series visualization of evaluation progress alongside training metrics.

Sources: [sinergym/utils/callbacks.py:84-94]()

## Usage Examples

### Basic Callback Setup

```python
# Environment setup with required wrappers
train_env = LoggerWrapper(train_env)  # Required for callback
eval_env = LoggerWrapper(eval_env)

# Callback configuration
eval_callback = LoggerEvalCallback(
    eval_env=eval_env,
    train_env=train_env,
    n_eval_episodes=3,
    eval_freq_episodes=5,
    deterministic=True
)

# Training with callback
model.learn(total_timesteps=timesteps, callback=eval_callback)
```

### Advanced Configuration with Multiple Callbacks

```python
callbacks = []

# Evaluation callback
eval_callback = LoggerEvalCallback(
    eval_env=eval_env,
    train_env=train_env,
    n_eval_episodes=1,
    eval_freq_episodes=2,
    excluded_metrics=['episode_num', 'length (timesteps)']
)
callbacks.append(eval_callback)

# Combine with other callbacks
callback_list = CallbackList(callbacks)
model.learn(total_timesteps=timesteps, callback=callback_list)
```

Sources: [examples/drl.ipynb:321-330]()

### Environment Wrapper Requirements

The training environment must be wrapped with a `BaseLoggerWrapper` subclass for the callback to function properly. The callback validates this requirement during initialization:

```python
if not is_wrapped(train_env, BaseLoggerWrapper):
    raise ValueError("Training environment must be wrapped with BaseLoggerWrapper")
```

This ensures that evaluation metrics can be properly extracted from the environment's logger wrapper.

Sources: [sinergym/utils/callbacks.py:51-54]()

The evaluation and callback system provides essential functionality for robust RL training in building energy environments, enabling automated model assessment, best model tracking, and comprehensive experiment logging integration.

---

# Page: Cloud Deployment and Infrastructure

# Cloud Deployment and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/changelog.yml](.github/workflows/changelog.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [INSTALL.md](INSTALL.md)
- [docs/source/pages/controllers.rst](docs/source/pages/controllers.rst)
- [docs/source/pages/installation.rst](docs/source/pages/installation.rst)
- [poetry.lock](poetry.lock)
- [sinergym/utils/gcloud.py](sinergym/utils/gcloud.py)

</details>



This document covers Sinergym's cloud deployment capabilities, containerization infrastructure, and distributed computing features. It explains how to deploy Sinergym experiments on cloud platforms, use Docker containers for consistent environments, and leverage CI/CD pipelines for automated deployment.

For information about local installation and manual setup, see [Installation and Setup](#2). For details about experiment tracking and monitoring, see [Logging and Monitoring](#8).

## Container Infrastructure

Sinergym provides comprehensive Docker containerization supporting both production deployments and development environments. The container infrastructure uses a multi-stage approach with configurable dependency installation.

### Production Container Architecture

```mermaid
graph TB
    subgraph "Base Container Build Process"
        A["ubuntu:24.04"] --> B["System Package Installation"]
        B --> C["EnergyPlus 24.1.0 Installation"]
        C --> D["Python 3.12 + Poetry Setup"]
        D --> E["Application Code Copy"]
        E --> F["Poetry Dependency Installation"]
    end
    
    subgraph "Build Arguments Configuration"
        G["SINERGYM_EXTRAS"] --> H["Optional Dependencies"]
        I["WANDB_API_KEY"] --> J["Environment Variables"]
        K["ENERGYPLUS_VERSION"] --> L["EnergyPlus Configuration"]
    end
    
    subgraph "Final Container Variants"
        M["Production Container"]
        N["Development Container"]
        O["CI/CD Container"]
    end
    
    F --> M
    F --> N
    F --> O
    
    H --> F
    J --> F
    L --> C
```

**Container Build Process**

The main production container follows a structured build process defined in [Dockerfile:1-121](). The container setup includes:

- **Base System**: Ubuntu 24.04 LTS with essential build tools
- **EnergyPlus Integration**: Automated download and installation of EnergyPlus 24.1.0
- **Python Environment**: Python 3.12 with Poetry dependency management  
- **Application Deployment**: Full Sinergym codebase with configurable extras

**Build Configuration Options**

The container supports flexible configuration through build arguments:

```bash
docker build -t sinergym:latest --build-arg SINERGYM_EXTRAS="drl notebooks gcloud" .
```

Available `SINERGYM_EXTRAS` options include:
- `drl`: Deep reinforcement learning dependencies (Stable Baselines 3)
- `notebooks`: Jupyter notebook support
- `gcloud`: Google Cloud Platform integration
- `extras`: All optional dependencies

Sources: [Dockerfile:47-54](), [docs/source/pages/installation.rst:43-49]()

### Development Container Environment

```mermaid
graph LR
    subgraph "Development Container Stack"
        A["devcontainer.json"] --> B["VS Code Integration"]
        C[".devcontainer/Dockerfile"] --> D["Development Dependencies"]
        E["Poetry Configuration"] --> F["All Dependency Groups"]
    end
    
    subgraph "Development Features"
        G["Code Extensions"]
        H["Testing Tools"]  
        I["Documentation Build"]
        J["Linting & Formatting"]
    end
    
    B --> G
    D --> H
    D --> I
    D --> J
    F --> D
```

The development environment uses a specialized container configuration optimized for development workflows. The development container includes all dependency groups by default through `poetry install --no-interaction` at [.devcontainer/Dockerfile:111]().

**VS Code Integration**

The development container integrates seamlessly with Visual Studio Code through [.devcontainer/devcontainer.json:1-83](). Key features include:

- **Environment Variables**: Automatic WANDB_API_KEY injection from host
- **Extensions**: Pre-configured development extensions including Python, testing, and documentation tools
- **Terminal Configuration**: Multiple shell options (bash, zsh, fish, tmux)

Sources: [.devcontainer/Dockerfile:1-116](), [.devcontainer/devcontainer.json:1-83]()

## Google Cloud Platform Integration

Sinergym provides comprehensive Google Cloud Platform integration for distributed computing and storage operations through the `sinergym.utils.gcloud` module.

### Cloud Storage Operations

```mermaid
graph TB
    subgraph "Storage Client Operations"
        A["storage.Client"] --> B["init_storage_client()"]
        B --> C["Bucket Operations"]
    end
    
    subgraph "File Operations"
        D["read_from_bucket()"] --> E["Download Files/Directories"]
        F["upload_to_bucket()"] --> G["Upload Files/Directories"]
    end
    
    subgraph "Authentication Methods"
        H["Service Account Token"] --> I["get_service_account_token()"]
        J["Local Credentials"] --> K["Default Authentication"]
    end
    
    C --> D
    C --> F
    I --> C
    K --> C
```

**Storage Client Initialization**

The Google Cloud Storage client is initialized through `init_storage_client()` at [sinergym/utils/gcloud.py:13-21](). This function creates a storage client object that handles authentication automatically based on the environment.

**File Transfer Operations**

The module provides bidirectional file transfer capabilities:

- **Download**: `read_from_bucket(client, bucket_name, blob_prefix)` recursively downloads files from GCS to local filesystem
- **Upload**: `upload_to_bucket(client, src_path, dest_bucket_name, dest_path)` recursively uploads local files/directories to GCS

Sources: [sinergym/utils/gcloud.py:26-71]()

### Compute Engine Management

```mermaid
graph TB
    subgraph "Instance Management"
        A["Container Instance"] --> B["get_service_account_token()"]
        B --> C["Instance Group Operations"]  
    end
    
    subgraph "MIG Operations"
        D["_get_instance_group_len()"] --> E["Count Instances"]
        F["delete_instance_MIG_from_container()"] --> G["Instance Deletion"]
    end
    
    subgraph "Deletion Logic"
        H["Single Instance?"] --> I["Delete Entire MIG"]
        H --> J["Delete Specific Instance"]
    end
    
    C --> D
    C --> F
    G --> H
```

**Managed Instance Groups (MIG) Integration**

The cloud utilities support Managed Instance Groups for scalable compute deployments. The `delete_instance_MIG_from_container()` function at [sinergym/utils/gcloud.py:110-144]() provides intelligent instance management:

- **Single Instance**: Deletes the entire MIG when only one instance remains
- **Multiple Instances**: Removes only the current instance from the MIG

**Environment Configuration**

Cloud operations require specific environment variables:
- `gce_project_id`: Google Cloud project identifier
- `gce_zone`: Compute Engine zone
- `HOSTNAME`: Current instance hostname

Sources: [sinergym/utils/gcloud.py:75-144]()

## CI/CD Pipeline Architecture

The project implements automated CI/CD workflows using GitHub Actions for continuous integration and deployment processes.

### Automated Changelog Generation

```mermaid
graph LR
    subgraph "Trigger Events"
        A["Pull Request Opened"] --> D["Workflow Execution"]
        B["Pull Request Synchronized"] --> D
    end
    
    subgraph "Changelog Process"
        D --> E["Checkout Repository"]
        E --> F["Fetch All Branches"]
        F --> G["Generate Commit Log"]
        G --> H["Update PR Description"]
    end
    
    subgraph "Git Operations"
        I["git merge-base origin/main HEAD"] --> J["Find Common Ancestor"]
        J --> K["git log --pretty=format --no-merges"]
        K --> L["Format Changelog"]
    end
    
    G --> I
    L --> H
```

**Workflow Configuration**

The changelog generation workflow is defined in [.github/workflows/changelog.yml:1-43](). The workflow triggers on pull request events and automatically generates a changelog based on commit history.

**Changelog Generation Process**

The workflow performs the following operations:
1. **Repository Setup**: Checkout with full history (`fetch-depth: 0`)
2. **Branch Synchronization**: Fetch all remote branches
3. **Commit Analysis**: Generate changelog from merge base to HEAD
4. **PR Update**: Automatically update pull request description with changelog

Sources: [.github/workflows/changelog.yml:1-43]()

## Development Environment Configuration

The development environment supports multiple configuration approaches for different development workflows and deployment scenarios.

### Poetry Dependency Management

```mermaid
graph TB
    subgraph "Dependency Groups"
        A["main"] --> B["Core Dependencies"]
        C["drl"] --> D["Deep RL Libraries"]
        E["gcloud"] --> F["Google Cloud SDK"]
        G["doc"] --> H["Documentation Tools"]
        I["test"] --> J["Testing Framework"]
        K["format"] --> L["Code Formatting"]
    end
    
    subgraph "Installation Commands"
        M["poetry install --no-interaction"] --> N["All Dependencies"]
        O["poetry install --only main"] --> P["Production Only"]
        Q["poetry install --extras drl"] --> R["With Optional Extras"]
    end
    
    subgraph "Environment Types"
        S["Development"] --> N
        T["Production"] --> P
        U["Specialized"] --> R
    end
```

**Dependency Group Structure**

Poetry manages dependencies through multiple groups defined in `pyproject.toml`:

- **main**: Core application dependencies
- **drl**: Stable Baselines 3 and reinforcement learning tools
- **gcloud**: Google Cloud Platform libraries  
- **doc**: Sphinx documentation tools
- **test**: pytest and testing utilities
- **format**: autopep8 and code formatting tools

**Installation Patterns**

Different installation commands serve different use cases:
- Development: `poetry install --no-interaction` (all groups)
- Production: `poetry install --only main --extras <extras>` 
- Container: Configurable via `SINERGYM_EXTRAS` build argument

Sources: [Dockerfile:116](), [.devcontainer/Dockerfile:111](), [docs/source/pages/installation.rst:111-113]()

### Environment Variable Configuration

```mermaid
graph TB
    subgraph "Container Environment"
        A["WANDB_API_KEY"] --> B["Weights & Biases Integration"]
        C["PYTHONPATH"] --> D["EnergyPlus API Access"]
        E["LC_ALL"] --> F["Locale Configuration"]
    end
    
    subgraph "Google Cloud Environment"
        G["gce_project_id"] --> H["Project Identification"]
        I["gce_zone"] --> J["Compute Zone"]
        K["HOSTNAME"] --> L["Instance Identification"]
    end
    
    subgraph "Poetry Configuration"
        M["POETRY_NO_INTERACTION"] --> N["Non-interactive Mode"]
        O["POETRY_VIRTUALENVS_CREATE"] --> P["Virtual Environment Control"]
    end
```

**Container Environment Variables**

The container environment requires several configuration variables:

- **WANDB_API_KEY**: Authentication for Weights & Biases experiment tracking
- **PYTHONPATH**: Path to EnergyPlus Python API modules  
- **LC_ALL**: Locale setting to prevent Python locale errors

**Cloud Environment Variables**

Google Cloud operations depend on runtime environment variables:
- **gce_project_id**: Google Cloud project identifier
- **gce_zone**: Compute Engine deployment zone
- **HOSTNAME**: Instance hostname for MIG operations

Sources: [Dockerfile:20-57](), [sinergym/utils/gcloud.py:101-138]()

---

# Page: Google Cloud Integration

# Google Cloud Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/changelog.yml](.github/workflows/changelog.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [cloudbuild.sh](cloudbuild.sh)
- [docs/source/pages/modules/sinergym.utils.common.process_algorithm_parameters.rst](docs/source/pages/modules/sinergym.utils.common.process_algorithm_parameters.rst)
- [docs/source/pages/modules/sinergym.utils.common.process_environment_parameters.rst](docs/source/pages/modules/sinergym.utils.common.process_environment_parameters.rst)
- [sinergym/utils/gcloud.py](sinergym/utils/gcloud.py)
- [tests/__init__.py](tests/__init__.py)

</details>



## Purpose and Scope

This document covers Sinergym's integration with Google Cloud Platform (GCP) services, focusing on cloud storage, compute resources, and containerized deployment capabilities. The integration enables distributed experiments, cloud-based data storage, and scalable compute resources for reinforcement learning training.

For information about containerization and Docker usage, see [Cloud Deployment and Infrastructure](#9). For CI/CD workflows and automated deployment, see [CI/CD and GitHub Actions](#9.2).

## Core Google Cloud Services

Sinergym integrates with several GCP services through the `sinergym.utils.gcloud` module, providing utilities for cloud storage operations, compute instance management, and authentication.

### Google Cloud Storage Integration

#### Client Initialization and Authentication

The Google Cloud Storage integration is handled through the `storage.Client` from the Google Cloud SDK. The `init_storage_client()` function provides the entry point for all storage operations.

```mermaid
graph TD
    A["init_storage_client()"] --> B["storage.Client()"]
    B --> C["Authenticated Client"]
    C --> D["read_from_bucket()"]
    C --> E["upload_to_bucket()"]
    
    F["Service Account"] --> B
    G["Application Default Credentials"] --> B
    
    D --> H["Bucket Operations"]
    E --> H
    
    H --> I["Download Blobs"]
    H --> J["Upload Files/Directories"]
```

**Google Cloud Storage Client Flow**

The storage client supports both individual file operations and recursive directory operations, automatically handling authentication through service accounts or application default credentials.

Sources: [sinergym/utils/gcloud.py:13-21]()

#### Bucket Operations

##### Download Operations

The `read_from_bucket()` function enables downloading files or entire directory structures from GCS buckets to the local filesystem.

```mermaid
graph TD
    A["read_from_bucket()"] --> B["client.get_bucket()"]
    B --> C["bucket.list_blobs()"]
    C --> D["Filter Blobs"]
    
    D --> E{"Blob Type"}
    E -->|"Directory"| F["Skip (ends with '/')"]
    E -->|"File"| G["Extract Directory Path"]
    
    G --> H["Path.mkdir()"]
    H --> I["blob.download_to_filename()"]
    
    J["bucket_name"] --> B
    K["blob_prefix"] --> C
```

**Download Operation Flow**

Sources: [sinergym/utils/gcloud.py:26-42]()

##### Upload Operations

The `upload_to_bucket()` function handles both single file uploads and recursive directory uploads to GCS buckets.

```mermaid
graph TD
    A["upload_to_bucket()"] --> B["client.get_bucket()"]
    B --> C{"Source Type"}
    
    C -->|"File"| D["bucket.blob()"]
    D --> E["blob.upload_from_filename()"]
    
    C -->|"Directory"| F["glob.glob()"]
    F --> G["Iterate Items"]
    G --> H{"Item Type"}
    
    H -->|"File"| I["Upload File"]
    H -->|"Directory"| J["Recursive Call"]
    
    K["src_path"] --> C
    L["dest_bucket_name"] --> B
    M["dest_path"] --> D
```

**Upload Operation Flow**

Sources: [sinergym/utils/gcloud.py:45-70]()

### Compute Engine Integration

#### Service Account Authentication

For operations from within GCE instances, Sinergym provides service account token retrieval through the metadata service.

```mermaid
graph TD
    A["get_service_account_token()"] --> B["Metadata Service Request"]
    B --> C["http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token"]
    C --> D["Extract access_token"]
    
    E["Metadata-Flavor: Google"] --> B
    F["Service Account Privileges"] --> D
    
    D --> G["Authentication Token"]
    G --> H["GCP API Calls"]
```

**Service Account Token Retrieval**

Sources: [sinergym/utils/gcloud.py:75-85]()

#### Managed Instance Groups (MIG)

Sinergym includes functionality for managing Compute Engine instances within Managed Instance Groups, particularly for self-termination after experiment completion.

```mermaid
graph TD
    A["delete_instance_MIG_from_container()"] --> B["_get_instance_group_len()"]
    B --> C["GCE API: listManagedInstances"]
    C --> D{"Instance Count"}
    
    D -->|"Count = 1"| E["Delete Entire MIG"]
    D -->|"Count > 1"| F["Delete Single Instance"]
    
    E --> G["DELETE instanceGroupManagers"]
    F --> H["POST deleteInstances"]
    
    I["instance_group_name"] --> B
    J["service_account_token"] --> C
    K["gce_project_id"] --> C
    L["gce_zone"] --> C
    M["HOSTNAME"] --> H
```

**MIG Instance Management Flow**

The system uses environment variables (`gce_project_id`, `gce_zone`, `HOSTNAME`) to identify the current instance and construct appropriate API endpoints.

Sources: [sinergym/utils/gcloud.py:88-144]()

### Container Registry and Artifact Registry

#### Cloud Build Integration

The `cloudbuild.sh` script automates the process of building and pushing Docker images to Google Artifact Registry.

```mermaid
graph TD
    A["cloudbuild.sh"] --> B["Parse Arguments"]
    B --> C["Default Configuration"]
    
    C --> D["PROJECT_ID: sinergym"]
    C --> E["REGION: europe-west1"]
    C --> F["REPOSITORY: sinergym"]
    C --> G["IMAGE_NAME: sinergym-image"]
    C --> H["EXTRAS: drl gcloud"]
    
    I["gcloud auth configure-docker"] --> J["Docker Authentication"]
    J --> K["docker build"]
    K --> L["docker push"]
    
    M["SINERGYM_EXTRAS"] --> K
    N["Artifact Registry URL"] --> L
```

**Container Build and Push Pipeline**

The script supports customizable parameters for different GCP projects, regions, and image configurations through command-line flags.

| Parameter | Flag | Default | Description |
|-----------|------|---------|-------------|
| Project ID | `-p` | `sinergym` | GCP project identifier |
| Region | `-r` | `europe-west1` | GCP region for registry |
| Repository | `-R` | `sinergym` | Artifact Registry repository |
| Image Name | `-i` | `sinergym-image` | Docker image name |
| Tag | `-t` | `latest` | Image tag |
| Extras | `-e` | `drl gcloud` | Sinergym installation extras |

Sources: [cloudbuild.sh:1-31]()

## Environment Variables and Configuration

The Google Cloud integration relies on specific environment variables for proper operation within GCE instances:

| Variable | Purpose | Usage |
|----------|---------|-------|
| `gce_project_id` | GCP project identifier | MIG operations, API endpoints |
| `gce_zone` | Compute Engine zone | Instance location, API endpoints |
| `HOSTNAME` | Current instance name | Instance identification for deletion |

These variables are automatically available in GCE instances and are used by the `gcloud.py` utilities for constructing API endpoints and identifying resources.

Sources: [sinergym/utils/gcloud.py:101](), [sinergym/utils/gcloud.py:126](), [sinergym/utils/gcloud.py:131](), [sinergym/utils/gcloud.py:135-138]()

## Integration Patterns

### Experiment Data Management

The Google Cloud Storage integration supports typical experiment workflows:

1. **Pre-experiment**: Download configuration files, models, or datasets using `read_from_bucket()`
2. **Post-experiment**: Upload results, logs, and trained models using `upload_to_bucket()`
3. **Cleanup**: Terminate compute instances using `delete_instance_MIG_from_container()`

### Authentication Hierarchy

The authentication system follows Google Cloud's standard hierarchy:

1. **Service Account**: Primary method for GCE instances
2. **Application Default Credentials**: Fallback for local development
3. **User Credentials**: Manual authentication for development

Sources: [sinergym/utils/gcloud.py:13-21](), [sinergym/utils/gcloud.py:75-85]()

---

# Page: CI/CD and GitHub Actions

# CI/CD and GitHub Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/changelog.yml](.github/workflows/changelog.yml)
- [.github/workflows/create_pr.yml](.github/workflows/create_pr.yml)
- [.github/workflows/create_release.yml](.github/workflows/create_release.yml)
- [.github/workflows/merge_pr.yml](.github/workflows/merge_pr.yml)
- [.github/workflows/protection.yml](.github/workflows/protection.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/source/conf.py](docs/source/conf.py)
- [sinergym/utils/gcloud.py](sinergym/utils/gcloud.py)

</details>



This document covers Sinergym's automated CI/CD pipeline implemented through GitHub Actions. It explains how code quality is maintained, tests are executed, documentation is built, and releases are deployed automatically.

For information about cloud deployment infrastructure, see [Google Cloud Integration](#9.1). For development workflows and contribution guidelines, see [Development and Contributing](#12).

## Workflow Overview

Sinergym implements a comprehensive CI/CD pipeline through multiple GitHub Actions workflows that handle different stages of the development lifecycle:

```mermaid
flowchart TD
    subgraph "Development Phase"
        A["Developer pushes to feature branch"]
        B["Creates Pull Request"]
    end

    subgraph "PR Validation"
        C["create_pr.yml"]
        D["changelog.yml"]
        E["protection.yml"]
    end

    subgraph "PR Jobs"
        F["autopep8-isort-check"]
        G["type-check"]
        H["documentation-check"]
        I["tests"]
    end

    subgraph "Main Branch Integration"
        J["merge_pr.yml"]
        K["Code formatting"]
        L["Documentation deployment"]
        M["Testing"]
        N["Docker publishing"]
    end

    subgraph "Release Deployment"
        O["create_release.yml"]
        P["Tagged Docker images"]
        Q["PyPI publication"]
    end

    A --> B
    B --> C
    B --> D
    B --> E
    C --> F
    C --> G
    C --> H
    C --> I
    D --> R["Auto-generated changelog"]
    E --> S["Forked PR protection"]
    
    F --> T["Code quality validation"]
    G --> U["Type checking validation"]
    H --> V["Documentation build validation"]
    I --> W["Container-based testing"]
    
    T --> X["PR approval"]
    U --> X
    V --> X
    W --> X
    X --> J
    
    J --> K
    J --> L
    J --> M
    J --> N
    
    Y["Release creation"] --> O
    O --> P
    O --> Q
```

Sources: [.github/workflows/create_pr.yml:1-128](), [.github/workflows/merge_pr.yml:1-162](), [.github/workflows/create_release.yml:1-88](), [.github/workflows/changelog.yml:1-43](), [.github/workflows/protection.yml:1-33]()

## Pull Request Pipeline

The PR validation pipeline ensures code quality and functionality before merging:

```mermaid
flowchart TD
    subgraph "create_pr.yml workflow"
        A["Pull Request Created/Updated"]
        B["autopep8-isort-check job"]
        C["type-check job"]
        D["documentation-check job"]
        E["tests job"]
    end

    subgraph "Code Quality Checks"
        F["poetry run autopep8 --exit-code"]
        G["poetry run isort --check-only"]
        H["poetry run pytype -d import-error"]
    end

    subgraph "Documentation Validation"
        I["dorny/paths-filter@v3"]
        J["sphinx-build -M html"]
        K["sphinx-build -M spelling"]
    end

    subgraph "Testing Infrastructure"
        L["docker build --build-arg SINERGYM_EXTRAS=\"test\""]
        M["docker run pytest -vv --cov sinergym"]
    end

    subgraph "Parallel Workflows"
        N["changelog.yml"]
        O["protection.yml"]
    end

    A --> B
    A --> C
    A --> D
    A --> E
    A --> N
    A --> O

    B --> F
    B --> G
    C --> H
    D --> I
    I --> J
    I --> K
    E --> L
    L --> M

    N --> P["Generate commit changelog"]
    O --> Q["Check forked PR permissions"]
```

Sources: [.github/workflows/create_pr.yml:7-128](), [.github/workflows/changelog.yml:7-43](), [.github/workflows/protection.yml:4-32]()

## Main Branch Integration Pipeline

When code is merged to the main branch, the `merge_pr.yml` workflow executes multiple jobs in sequence:

| Job | Purpose | Dependencies |
|-----|---------|--------------|
| `apply-autopep8-isort` | Automatic code formatting | None |
| `apply-documentation` | Build and deploy docs | `apply-autopep8-isort` |
| `tests` | Execute test suite | `apply-autopep8-isort` |
| `update-dockerhub` | Publish Docker images | `apply-autopep8-isort` |

### Code Formatting Job

The formatting job automatically applies code style fixes:

```mermaid
flowchart LR
    A["apply-autopep8-isort job"] --> B["Install Poetry"]
    B --> C["poetry install --only format"]
    C --> D["poetry run isort ."]
    D --> E["poetry run autopep8 --in-place"]
    E --> F["stefanzweifel/git-auto-commit-action@v5"]
    F --> G["Commit format fixes"]
```

Sources: [.github/workflows/merge_pr.yml:8-47]()

### Documentation Deployment

Documentation is built and deployed to GitHub Pages using `sphinx-multiversion`:

```mermaid
flowchart TD
    A["apply-documentation job"] --> B["dorny/paths-filter@v3"]
    B --> C["Check docs/ changes"]
    C --> D["Install dependencies"]
    D --> E["sudo apt install python3-enchant pandoc"]
    E --> F["poetry install --only main,doc"]
    F --> G["poetry run sphinx-multiversion"]
    G --> H["peaceiris/actions-gh-pages@v4"]
    H --> I["Deploy to github-pages branch"]
```

Sources: [.github/workflows/merge_pr.yml:48-102]()

### Container Testing and Publishing

The pipeline builds and publishes Docker containers:

```mermaid
flowchart TD
    subgraph "Testing Job"
        A["docker build --build-arg SINERGYM_EXTRAS=\"test\""]
        B["docker run pytest --cov sinergym"]
        C["codecov/codecov-action@v4"]
    end

    subgraph "Docker Publishing Job"
        D["docker build --build-arg SINERGYM_EXTRAS=\"extras\""]
        E["docker build --build-arg SINERGYM_EXTRAS=\"test\""]
        F["docker login -u $DOCKER_USER"]
        G["docker push sinergym:latest"]
        H["docker push sinergym:latest-lite"]
    end

    A --> B
    B --> C
    D --> F
    E --> F
    F --> G
    F --> H
```

Sources: [.github/workflows/merge_pr.yml:103-162]()

## Release Pipeline

The release pipeline handles tagged releases and package publishing:

```mermaid
flowchart TD
    A["GitHub Release Published"] --> B["create_release.yml"]
    
    subgraph "upload-release-container job"
        C["abatilo/release-info-action@v1.3.0"]
        D["Extract tag version"]
        E["docker build with release tag"]
        F["docker push tagged images"]
    end

    subgraph "pypi-publish job"
        G["poetry build"]
        H["pypa/gh-action-pypi-publish@release/v1"]
        I["Publish to PyPI"]
    end

    B --> C
    C --> D
    D --> E
    E --> F
    
    B --> G
    G --> H
    H --> I
```

The release job creates both standard and lite Docker images with version tags, and publishes the Python package to PyPI using trusted publishing.

Sources: [.github/workflows/create_release.yml:1-88]()

## Environment Configuration and Secrets

The workflows rely on several environment variables and secrets:

| Variable/Secret | Usage | Workflow |
|----------------|--------|----------|
| `vars.PYTHON_VERSION` | Python version for all jobs | All workflows |
| `secrets.DOCKER_USER` | Docker Hub username | Container publishing |
| `secrets.DOCKER_PASSWORD` | Docker Hub password | Container publishing |
| `secrets.CODECOV_TOKEN` | CodeCov upload token | Test coverage |
| `secrets.GITHUB_TOKEN` | GitHub API access | Documentation, changelog |

Sources: [.github/workflows/merge_pr.yml:18-19](), [.github/workflows/merge_pr.yml:132-133](), [.github/workflows/create_release.yml:8-10]()

## Protection Mechanisms

The `protection.yml` workflow provides security for forked repository contributions:

```mermaid
flowchart TD
    A["pull_request_target event"] --> B["Check if forked PR"]
    B --> C["dorny/paths-filter@v2"]
    C --> D["Detect workflow changes"]
    C --> E["Detect test changes"]
    D --> F["Exit with error"]
    E --> G["Warning message"]
    
    H["Non-forked PR"] --> I["Skip protection checks"]
```

This prevents malicious modifications to CI/CD workflows from forked repositories while allowing legitimate contributions.

Sources: [.github/workflows/protection.yml:1-33]()

## Documentation Configuration

The documentation pipeline uses `sphinx-multiversion` for versioned documentation deployment, configured in `docs/source/conf.py`:

Key configuration elements:
- `smv_tag_whitelist = r'^v\d+\.\d+\.0$'` - Only build docs for release tags
- `smv_branch_whitelist = r'main'` - Build docs for main branch
- `smv_outputdir_format = '{ref.name}'` - Directory structure for versions

Sources: [docs/source/conf.py:65-85]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/pages/modules/sinergym.utils.wrappers.ReduceObservationWrapper.rst](docs/source/pages/modules/sinergym.utils.wrappers.ReduceObservationWrapper.rst)
- [docs/source/pages/usage-example.rst](docs/source/pages/usage-example.rst)
- [examples/basic_example.ipynb](examples/basic_example.ipynb)
- [examples/change_environment.ipynb](examples/change_environment.ipynb)
- [examples/drl.ipynb](examples/drl.ipynb)
- [examples/logging_unused_variables.ipynb](examples/logging_unused_variables.ipynb)
- [examples/personalize_loggerwrapper.ipynb](examples/personalize_loggerwrapper.ipynb)
- [examples/rule_controller_example.ipynb](examples/rule_controller_example.ipynb)
- [examples/wrappers_examples.ipynb](examples/wrappers_examples.ipynb)
- [scripts/train/sweep_confs/launch_agent.py](scripts/train/sweep_confs/launch_agent.py)
- [scripts/train/sweep_confs/launch_agent_conf.yaml](scripts/train/sweep_confs/launch_agent_conf.yaml)
- [scripts/train/sweep_confs/sweep_examples/A2C_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/A2C_sweep_example.yaml)
- [scripts/train/sweep_confs/sweep_examples/DDPG_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/DDPG_sweep_example.yaml)
- [scripts/train/sweep_confs/sweep_examples/DQN_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/DQN_sweep_example.yaml)
- [scripts/train/sweep_confs/sweep_examples/PPO_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/PPO_sweep_example.yaml)
- [scripts/train/sweep_confs/sweep_examples/SAC_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/SAC_sweep_example.yaml)
- [scripts/train/sweep_confs/sweep_examples/TD3_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/TD3_sweep_example.yaml)
- [scripts/train/sweep_confs/train_agent_sweep_conf.py](scripts/train/sweep_confs/train_agent_sweep_conf.py)

</details>



This document covers advanced usage patterns, customization techniques, and sophisticated experimentation workflows in Sinergym. For basic environment setup, see [Core Architecture](#3). For standard agent training workflows, see [Deep Reinforcement Learning](#7.2). For basic wrapper usage, see [Wrapper System](#5).

The advanced topics covered include hyperparameter optimization using Weights & Biases sweeps, custom environment and wrapper creation, advanced logging configurations, multi-objective optimization, and complex wrapper composition patterns.

## Hyperparameter Optimization and Systematic Experimentation

Sinergym provides a comprehensive framework for hyperparameter optimization using Weights & Biases (WandB) sweeps. This system enables systematic experimentation across multiple algorithm configurations and environment parameters.

### Sweep Configuration Architecture

```mermaid
graph TB
    subgraph "Sweep Configuration System"
        A[launch_agent_conf.yaml] --> B[launch_agent.py]
        B --> C[train_agent_sweep_conf.py]
        C --> D[wandb.agent]
        
        E[Algorithm YAML Files] --> F[sweep_examples/]
        F --> G[PPO_sweep_example.yaml]
        F --> H[DQN_sweep_example.yaml]
        F --> I[SAC_sweep_example.yaml]
        
        A --> J["sweep_id"]
        A --> K["entity"]
        A --> L["project"]
        A --> M["parallel_agents"]
        
        G --> N["algorithm_parameters"]
        G --> O["env_params"]
        G --> P["wrappers"]
        G --> Q["evaluation"]
    end
    
    subgraph "WandB Integration"
        D --> R["wandb.init"]
        R --> S["experiment tracking"]
        S --> T["hyperparameter logging"]
        T --> U["artifact management"]
    end
```

The sweep system uses a hierarchical configuration approach where `launch_agent_conf.yaml` defines the sweep execution parameters, while algorithm-specific YAML files define the hyperparameter search spaces.

Sources: [scripts/train/sweep_confs/launch_agent_conf.yaml:1-18](), [scripts/train/sweep_confs/launch_agent.py:15-104](), [scripts/train/sweep_confs/sweep_examples/PPO_sweep_example.yaml:1-174]()

### Training Script Integration

```mermaid
graph LR
    subgraph "Training Execution Flow"
        A["train()"] --> B["wandb.init()"]
        B --> C["experiment_name generation"]
        C --> D["model loading logic"]
        D --> E["env_params processing"]
        E --> F["wrappers configuration"]
        F --> G["create_environment()"]
        G --> H["algorithm instantiation"]
        H --> I["model.learn()"]
        I --> J["evaluation callbacks"]
        J --> K["artifact upload"]
    end
    
    subgraph "Configuration Processing"
        L["process_environment_parameters()"] --> E
        M["process_algorithm_parameters()"] --> H
        N["import_from_path()"] --> H
        O["deep_update()"] --> E
    end
    
    subgraph "Cloud Integration"
        P["gcloud.init_storage_client()"] --> D
        Q["gcloud.read_from_bucket()"] --> D
        R["wandb.Api().artifact()"] --> D
    end
```

The `train_agent_sweep_conf.py` script provides a complete training pipeline with support for model loading from various sources (local, WandB artifacts, Google Cloud), environment configuration, and automatic artifact management.

Sources: [scripts/train/sweep_confs/train_agent_sweep_conf.py:31-280]()

### Multi-Algorithm Support

The sweep system supports all major Stable Baselines 3 algorithms with algorithm-specific parameter configurations:

| Algorithm | Configuration File | Key Parameters |
|-----------|-------------------|----------------|
| PPO | `PPO_sweep_example.yaml` | `learning_rate`, `n_steps`, `batch_size`, `n_epochs` |
| DQN | `DQN_sweep_example.yaml` | `learning_rate`, `buffer_size`, `target_update_interval` |
| SAC | `SAC_sweep_example.yaml` | `learning_rate`, `batch_size`, `ent_coef` |
| TD3 | `TD3_sweep_example.yaml` | `learning_rate`, `policy_delay`, `target_policy_noise` |
| A2C | `A2C_sweep_example.yaml` | `learning_rate`, `n_steps`, `gae_lambda` |
| DDPG | `DDPG_sweep_example.yaml` | `learning_rate`, `tau`, `action_noise` |

Sources: [scripts/train/sweep_confs/sweep_examples/PPO_sweep_example.yaml:20-78](), [scripts/train/sweep_confs/sweep_examples/DQN_sweep_example.yaml:20-72](), [scripts/train/sweep_confs/sweep_examples/SAC_sweep_example.yaml:20-77]()

## Custom Environment Creation and Modification

Sinergym provides extensive capabilities for environment customization through parameter overrides and component substitution.

### Environment Parameter Override System

```mermaid
graph TB
    subgraph "Environment Customization Pipeline"
        A["gym.make(env_id)"] --> B["Base Environment"]
        B --> C["Parameter Override"]
        C --> D["Building Model Adaptation"]
        D --> E["Weather Data Processing"]
        E --> F["Action/Observation Space Updates"]
        F --> G["Customized Environment"]
        
        H["reward"] --> C
        I["weather_files"] --> C
        J["weather_variability"] --> C
        K["time_variables"] --> C
        L["variables"] --> C
        M["meters"] --> C
        N["actuators"] --> C
        O["action_space"] --> C
    end
    
    subgraph "ModelJSON System"
        D --> P["ModelJSON.adapt_variables_to_cfg_and_building()"]
        D --> Q["ModelJSON.adapt_weather_to_building()"]
        D --> R["ModelJSON.save_building_model()"]
    end
```

The environment creation system automatically handles building model adaptation when parameters are overridden, ensuring consistency between the building configuration and the simulation parameters.

Sources: [examples/change_environment.ipynb:305-381](), [examples/change_environment.ipynb:436-480]()

### Custom Reward Function Integration

```mermaid
graph LR
    subgraph "Reward System Architecture"
        A["BaseReward"] --> B["LinearReward"]
        A --> C["ExpReward"]
        A --> D["Custom Reward Classes"]
        
        E["reward_kwargs"] --> F["temperature_variables"]
        E --> G["energy_variables"]
        E --> H["range_comfort_winter"]
        E --> I["range_comfort_summer"]
        E --> J["energy_weight"]
        
        F --> K["reward calculation"]
        G --> K
        H --> K
        I --> K
        J --> K
    end
    
    subgraph "Multi-Objective Support"
        L["MultiObjectiveReward"] --> M["reward_terms"]
        M --> N["energy_term"]
        M --> O["comfort_term"]
        N --> P["reward vector"]
        O --> P
    end
```

Custom reward functions can be integrated by subclassing from `BaseReward` and defining the reward calculation logic. The `MultiObjectiveReward` wrapper enables vector-valued rewards for multi-objective optimization.

Sources: [examples/change_environment.ipynb:137-146](), [examples/wrappers_examples.ipynb:66-97]()

## Advanced Wrapper Composition Patterns

Sinergym's wrapper system supports complex composition patterns for sophisticated environment modifications.

### Wrapper Layer Architecture

```mermaid
graph TB
    subgraph "Wrapper Composition Stack"
        A["EplusEnv"] --> B["Data Transformation Layer"]
        B --> C["Action/Observation Modification Layer"]
        C --> D["Logging and Monitoring Layer"]
        D --> E["Evaluation and Callbacks Layer"]
        
        B --> F["NormalizeObservation"]
        B --> G["NormalizeAction"]
        B --> H["DatetimeWrapper"]
        B --> I["MultiObsWrapper"]
        
        C --> J["IncrementalWrapper"]
        C --> K["DiscretizeEnv"]
        C --> L["PreviousObservationWrapper"]
        C --> M["WeatherForecastingWrapper"]
        
        D --> N["LoggerWrapper"]
        D --> O["CSVLogger"]
        D --> P["WandBLogger"]
        D --> Q["ReduceObservationWrapper"]
        
        E --> R["LoggerEvalCallback"]
        E --> S["MultiObjectiveReward"]
        E --> T["EnergyCostWrapper"]
    end
```

The wrapper order is critical for proper functionality. For example, applying `LoggerWrapper` before `ReduceObservationWrapper` ensures that removed variables are still logged.

Sources: [examples/wrappers_examples.ipynb:734-756](), [examples/logging_unused_variables.ipynb:173-179]()

### Advanced Wrapper Usage Patterns

```mermaid
graph LR
    subgraph "Observation Space Manipulation"
        A["Original Observation Space"] --> B["NormalizeObservation"]
        B --> C["LoggerWrapper"]
        C --> D["ReduceObservationWrapper"]
        D --> E["Final Observation Space"]
        
        F["Variables to Monitor"] --> C
        G["Variables to Remove"] --> D
        H["Normalization Parameters"] --> B
    end
    
    subgraph "Action Space Transformation"
        I["Continuous Action Space"] --> J["NormalizeAction"]
        J --> K["DiscretizeEnv"]
        K --> L["DiscreteIncrementalWrapper"]
        L --> M["Final Action Space"]
        
        N["normalize_range"] --> J
        O["action_mapping"] --> K
        P["initial_values, delta_temp"] --> L
    end
```

Advanced wrapper patterns include observation space reduction while maintaining full logging, action space transformations with multiple layers, and complex normalization schemes.

Sources: [examples/wrappers_examples.ipynb:256-334](), [examples/wrappers_examples.ipynb:321-364](), [examples/logging_unused_variables.ipynb:26-180]()

### Custom Logger Development

```mermaid
graph TB
    subgraph "Custom Logger Architecture"
        A["BaseLoggerWrapper"] --> B["calculate_custom_metrics()"]
        A --> C["get_episode_summary()"]
        A --> D["logger_class parameter"]
        
        E["CustomLoggerWrapper"] --> F["custom_variables"]
        E --> G["summary_variables"]
        F --> H["obs combination logic"]
        G --> I["episode data processing"]
        
        J["LoggerStorage"] --> K["observations"]
        J --> L["actions"]
        J --> M["rewards"]
        J --> N["infos"]
        
        O["Output Wrappers"] --> P["CSVLogger"]
        O --> Q["WandBLogger"]
        P --> R["CSV files"]
        Q --> S["WandB artifacts"]
    end
```

Custom loggers extend `BaseLoggerWrapper` and implement abstract methods for metric calculation and episode summarization. The logging system separates data collection from output formatting.

Sources: [examples/personalize_loggerwrapper.ipynb:77-117](), [examples/personalize_loggerwrapper.ipynb:150-196]()

## Cloud Deployment and Distributed Training

The sweep system integrates with Google Cloud Platform for distributed hyperparameter optimization.

### Cloud Infrastructure Integration

```mermaid
graph LR
    subgraph "Cloud Deployment Pipeline"
        A["launch_agent.py"] --> B["multiprocessing.Process"]
        B --> C["wandb.agent()"]
        C --> D["train.train()"]
        
        E["Google Cloud Storage"] --> F["model artifacts"]
        F --> G["gcloud.read_from_bucket()"]
        G --> H["local model loading"]
        
        I["WandB Artifacts"] --> J["api.artifact()"]
        J --> K["artifact.download()"]
        K --> L["local artifact access"]
        
        M["autodelete configuration"] --> N["gcloud.delete_instance_MIG_from_container()"]
    end
    
    subgraph "Parallel Execution"
        O["parallel_agents"] --> P["Process 1"]
        O --> Q["Process 2"]
        O --> R["Process N"]
        S["sequential_experiments"] --> T["experiments per process"]
    end
```

The cloud deployment system supports automatic resource cleanup, parallel agent execution, and seamless integration with Google Cloud storage for model artifacts.

Sources: [scripts/train/sweep_confs/launch_agent.py:75-103](), [scripts/train/sweep_confs/train_agent_sweep_conf.py:88-100]()

### Multi-Environment Experimentation

```mermaid
graph TB
    subgraph "Environment Variability System"
        A["weather_variability"] --> B["weather noise injection"]
        B --> C["drybulb temperature variation"]
        B --> D["wind speed variation"]
        
        E["weather_files list"] --> F["random weather selection"]
        F --> G["building location adaptation"]
        G --> H["design day updates"]
        
        I["env_params"] --> J["seed configuration"]
        I --> K["reward function selection"]
        I --> L["timestep configuration"]
        I --> M["episode length configuration"]
    end
```

The system supports stochastic environments with weather variability, multiple weather file selection, and comprehensive environment parameter configuration for robust experimentation.

Sources: [examples/change_environment.ipynb:194-239](), [scripts/train/sweep_confs/sweep_examples/PPO_sweep_example.yaml:120-134]()

---

# Page: Hyperparameter Sweeps

# Hyperparameter Sweeps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.html](docs/index.html)
- [docs/source/pages/deep-reinforcement-learning.rst](docs/source/pages/deep-reinforcement-learning.rst)
- [docs/source/pages/gcloudAPI.rst](docs/source/pages/gcloudAPI.rst)
- [docs/source/pages/github-actions.rst](docs/source/pages/github-actions.rst)
- [scripts/train/sweep_confs/launch_agent.py](scripts/train/sweep_confs/launch_agent.py)
- [scripts/train/sweep_confs/launch_agent_conf.yaml](scripts/train/sweep_confs/launch_agent_conf.yaml)
- [scripts/train/sweep_confs/sweep_examples/A2C_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/A2C_sweep_example.yaml)
- [scripts/train/sweep_confs/sweep_examples/DDPG_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/DDPG_sweep_example.yaml)
- [scripts/train/sweep_confs/sweep_examples/DQN_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/DQN_sweep_example.yaml)
- [scripts/train/sweep_confs/sweep_examples/PPO_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/PPO_sweep_example.yaml)
- [scripts/train/sweep_confs/sweep_examples/SAC_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/SAC_sweep_example.yaml)
- [scripts/train/sweep_confs/sweep_examples/TD3_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/TD3_sweep_example.yaml)
- [scripts/train/sweep_confs/train_agent_sweep_conf.py](scripts/train/sweep_confs/train_agent_sweep_conf.py)

</details>



This document covers Sinergym's hyperparameter optimization system using Weights & Biases (WandB) sweeps. The system enables systematic exploration of hyperparameter spaces for reinforcement learning algorithms through parallel and sequential experiment execution.

For information about single training runs, see [Deep Reinforcement Learning](#7.2). For cloud infrastructure setup, see [Google Cloud Integration](#9.1).

## Architecture Overview

The hyperparameter sweep system consists of three main components: sweep configuration, agent orchestration, and training execution. The system leverages WandB's sweep functionality to coordinate multiple training runs with different hyperparameter combinations.

```mermaid
graph TB
    subgraph "Sweep Configuration"
        A[sweep_examples/*.yaml] --> B["WandB Sweep Definition"]
        C[launch_agent_conf.yaml] --> D["Agent Launch Configuration"]
    end
    
    subgraph "Agent Orchestration"
        E[launch_agent.py] --> F["Process Management"]
        F --> G["wandb.agent()"]
        G --> H["Multiple Parallel Processes"]
    end
    
    subgraph "Training Execution"
        I[train_agent_sweep_conf.py] --> J["wandb.init()"]
        J --> K["Model Training Loop"]
        K --> L["Result Logging"]
    end
    
    subgraph "External Services"
        M["WandB Server"]
        N["Google Cloud (Optional)"]
    end
    
    B --> M
    D --> E
    G --> I
    L --> M
    K --> N
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#bfb,stroke:#333,stroke-width:2px
```

Sources: [scripts/train/sweep_confs/launch_agent.py:1-104](), [scripts/train/sweep_confs/train_agent_sweep_conf.py:1-302](), [scripts/train/sweep_confs/sweep_examples/PPO_sweep_example.yaml:1-174]()

## Configuration System

### Sweep Definition Files

The system uses YAML configuration files to define hyperparameter search spaces for different algorithms. Each algorithm has its own sweep configuration template:

| Algorithm | Configuration File | Action Space |
|-----------|-------------------|--------------|
| PPO | `PPO_sweep_example.yaml` | Continuous |
| DQN | `DQN_sweep_example.yaml` | Discrete |
| SAC | `SAC_sweep_example.yaml` | Continuous |
| TD3 | `TD3_sweep_example.yaml` | Continuous |
| DDPG | `DDPG_sweep_example.yaml` | Continuous |
| A2C | `A2C_sweep_example.yaml` | Continuous |

### Configuration Structure

```mermaid
graph LR
    subgraph "Sweep Configuration Components"
        A["program: launch_agent.py"]
        B["method: grid/random/bayes"]
        C[parameters]
    end
    
    subgraph "Parameter Categories"
        D["Basic Parameters"]
        E["Algorithm Parameters"]  
        F["Environment Parameters"]
        G["Wrapper Configuration"]
        H["Evaluation Settings"]
        I["Cloud Integration"]
    end
    
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
    
    D --> D1["experiment_name"]
    D --> D2["environment"]
    D --> D3["episodes"]
    D --> D4["log_interval"]
    
    E --> E1["algorithm"]
    E --> E2["algorithm_parameters"]
    
    F --> F1["env_yaml_config"]
    F --> F2["env_params"]
    
    G --> G1["wrappers_yaml_config"]
    G --> G2["wrappers"]
    
    H --> H1["evaluation.eval_freq"]
    H --> H2["evaluation.eval_length"]
    
    I --> I1["cloud.remote_store"]
```

Sources: [scripts/train/sweep_confs/sweep_examples/PPO_sweep_example.yaml:1-174](), [scripts/train/sweep_confs/sweep_examples/DQN_sweep_example.yaml:1-166]()

### Launch Agent Configuration

The `launch_agent_conf.yaml` file controls sweep execution parameters:

```yaml
sweep_id: cos95z12              # WandB sweep ID
entity: alejandro-campoy        # WandB entity
project: test-project           # WandB project
parallel_agents: 1              # Number of parallel processes
sequential_experiments: 1       # Experiments per agent
train_script_path: /path/to/train_agent_sweep_conf.py
```

Sources: [scripts/train/sweep_confs/launch_agent_conf.yaml:1-18]()

## Sweep Execution Workflow

### Agent Launch Process

The `launch_agent.py` script orchestrates the sweep execution by managing multiple parallel processes that each run sequential experiments.

```mermaid
sequenceDiagram
    participant U as "User"
    participant LA as "launch_agent.py"
    participant MP as "multiprocessing.Process"
    participant WA as "wandb.agent()"
    participant TS as "train_agent_sweep_conf.py"
    participant WS as "WandB Server"
    
    U->>LA: "python launch_agent.py -conf config.yaml"
    LA->>LA: "Load configuration"
    LA->>LA: "Set environment variables"
    LA->>LA: "Import train script dynamically"
    
    loop "For each parallel agent"
        LA->>MP: "Create process"
        MP->>WA: "wandb.agent(sweep_id, function=train.train)"
        WA->>WS: "Request hyperparameters"
        WS->>WA: "Return parameter set"
        WA->>TS: "Call train() with parameters"
        TS->>TS: "Execute training run"
        TS->>WS: "Log results"
    end
    
    LA->>LA: "Wait for all processes"
    LA->>LA: "Optional: Auto-delete cloud resources"
```

Sources: [scripts/train/sweep_confs/launch_agent.py:75-97](), [scripts/train/sweep_confs/launch_agent.py:82-90]()

### Training Script Integration

The `train_agent_sweep_conf.py` script handles individual training runs within the sweep context:

```mermaid
graph TD
    A["wandb.init()"] --> B["Load Sweep Configuration"]
    B --> C["Generate Experiment Name"]
    C --> D{"Model Path Specified?"}
    
    D -->|Yes| E["Load Pretrained Model"]
    D -->|No| F["Create New Model"]
    
    E --> G["Process Environment Parameters"]
    F --> G
    
    G --> H["Configure Wrappers"]
    H --> I["create_environment()"]
    I --> J["Validate WandBLogger Present"]
    J --> K["Initialize Algorithm"]
    K --> L["Setup Evaluation Callback"]
    L --> M["model.learn()"]
    M --> N["Save Model"]
    N --> O["Upload to Cloud Storage"]
    O --> P["env.close()"]
    
    style J fill:#ffcccc,stroke:#333,stroke-width:2px
    style A fill:#ccffcc,stroke:#333,stroke-width:2px
```

Sources: [scripts/train/sweep_confs/train_agent_sweep_conf.py:31-302](), [scripts/train/sweep_confs/train_agent_sweep_conf.py:158-161]()

## Model Loading and Initialization

The sweep system supports loading pretrained models from multiple sources:

| Source Type | Configuration Key | Description |
|-------------|------------------|-------------|
| Local Path | `model.local_path` | Local file system path |
| WandB Artifact | `model.entity`, `model.project`, `model.artifact_name` | WandB artifact download |
| Google Cloud | `model.bucket_path` | Google Cloud Storage bucket |

### Model Loading Flow

```mermaid
graph LR
    A["wandb.config.get('model')"] --> B{"Source Type?"}
    
    B -->|local_path| C["Direct File Load"]
    B -->|entity/project| D["WandB API Download"]
    B -->|bucket_path| E["Google Cloud Download"]
    
    D --> D1["api.artifact(wandb_path)"]
    D1 --> D2["artifact.download()"]
    D2 --> F["Set Local Model Path"]
    
    E --> E1["gcloud.init_storage_client()"]
    E1 --> E2["gcloud.read_from_bucket()"]
    E2 --> F
    
    C --> F
    F --> G["alg_cls.load(model_path)"]
    G --> H["model.set_env(env)"]
```

Sources: [scripts/train/sweep_confs/train_agent_sweep_conf.py:62-101](), [scripts/train/sweep_confs/train_agent_sweep_conf.py:179-198]()

## Environment and Wrapper Configuration

### Dynamic Configuration Processing

The sweep system processes environment and wrapper configurations dynamically based on YAML definitions and sweep parameters:

```mermaid
graph TB
    subgraph "Environment Configuration"
        A["env_yaml_config"] --> B["Load Base Config"]
        C["env_params"] --> D["process_environment_parameters()"]
        B --> E["deep_update()"]
        D --> E
        E --> F["Final Environment Parameters"]
    end
    
    subgraph "Wrapper Configuration"  
        G["wrappers_yaml_config"] --> H["Load Base Wrappers"]
        I["wrappers"] --> J["Process Wrapper Definitions"]
        J --> J1["import_from_path() for callables"]
        H --> K["deep_update()"]
        J1 --> K
        K --> L["Final Wrapper Configuration"]
    end
    
    F --> M["create_environment()"]
    L --> M
    M --> N["Configured Environment"]
    
    style E fill:#ccffcc,stroke:#333,stroke-width:2px
    style K fill:#ffcccc,stroke:#333,stroke-width:2px
```

Sources: [scripts/train/sweep_confs/train_agent_sweep_conf.py:105-147](), [scripts/train/sweep_confs/train_agent_sweep_conf.py:126-147]()

## Evaluation Integration

### LoggerEvalCallback Setup

The sweep system automatically configures evaluation callbacks when evaluation parameters are specified:

```python
# Evaluation environment configuration
env_params['env_name'] = experiment_name + '_EVALUATION'

# Remove WandBLogger from evaluation environment
if wrappers:
    key_to_remove = [key for key in wrappers if 'WandBLogger' in key][0]
    del wrappers[key_to_remove]

# Create evaluation callback
eval_callback = LoggerEvalCallback(
    eval_env=eval_env,
    train_env=env,
    n_eval_episodes=wandb.config['evaluation']['eval_length'],
    eval_freq_episodes=wandb.config['evaluation']['eval_freq'],
    deterministic=True,
    excluded_metrics=['episode_num', 'length (timesteps)', 'time_elapsed (hours)'],
    verbose=1)
```

Sources: [scripts/train/sweep_confs/train_agent_sweep_conf.py:217-247]()

## Cloud Integration

### Google Cloud Storage

The sweep system integrates with Google Cloud for model storage and automatic resource cleanup:

```mermaid
graph LR
    A["Training Complete"] --> B{"Cloud Config?"}
    B -->|Yes| C["gcloud.init_storage_client()"]
    C --> D["gcloud.upload_to_bucket()"]
    D --> E["Store Results in GCS"]
    
    F["All Sweeps Complete"] --> G{"Auto-delete Enabled?"}
    G -->|Yes| H["gcloud.get_service_account_token()"]
    H --> I["gcloud.delete_instance_MIG_from_container()"]
    
    style C fill:#4285f4,color:#fff,stroke:#333,stroke-width:2px
    style I fill:#ff6b35,color:#fff,stroke:#333,stroke-width:2px
```

Sources: [scripts/train/sweep_confs/train_agent_sweep_conf.py:270-283](), [scripts/train/sweep_confs/launch_agent.py:101-103]()

## Usage Example

### Creating and Running a Sweep

1. **Define sweep configuration** (e.g., for PPO):
   ```yaml
   # PPO_sweep_example.yaml
   method: grid
   parameters:
     learning_rate:
       values: [3.0e-4, 1.0e-3]
     batch_size:
       values: [256, 512]
   ```

2. **Create WandB sweep**:
   ```bash
   wandb sweep PPO_sweep_example.yaml
   ```

3. **Configure launch agent**:
   ```yaml
   # launch_agent_conf.yaml
   sweep_id: <sweep_id_from_step_2>
   parallel_agents: 2
   sequential_experiments: 5
   ```

4. **Execute sweep**:
   ```bash
   python launch_agent.py -conf launch_agent_conf.yaml
   ```

Sources: [docs/source/pages/deep-reinforcement-learning.rst:128-138](), [scripts/train/sweep_confs/sweep_examples/PPO_sweep_example.yaml:26-35]()

## Error Handling and Recovery

The training script includes comprehensive error handling to ensure graceful shutdown and model preservation:

```python
except (Exception, KeyboardInterrupt) as err:
    print("Error or interruption in process detected")
    print(traceback.print_exc(), file=sys.stderr)
    
    # Current model state save
    model.save(env.get_wrapper_attr('workspace_path') + '/model')
    
    env.close()
    raise err
```

This ensures that partial training results are preserved even if interruptions occur during sweep execution.

Sources: [scripts/train/sweep_confs/train_agent_sweep_conf.py:293-302]()

---

# Page: Custom Environment Creation

# Custom Environment Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sinergym/__init__.py](sinergym/__init__.py)
- [sinergym/config/modeling.py](sinergym/config/modeling.py)
- [sinergym/data/default_configuration/1ZoneDataCenterCRAC_wApproachTemp.yaml](sinergym/data/default_configuration/1ZoneDataCenterCRAC_wApproachTemp.yaml)
- [sinergym/data/default_configuration/2ZoneDataCenterHVAC_wEconomizer.yaml](sinergym/data/default_configuration/2ZoneDataCenterHVAC_wEconomizer.yaml)
- [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml](sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml)
- [sinergym/data/default_configuration/ASHRAE901_OfficeMedium_STD2019_Denver.yaml](sinergym/data/default_configuration/ASHRAE901_OfficeMedium_STD2019_Denver.yaml)
- [sinergym/data/default_configuration/ASHRAE901_Warehouse_STD2019_Denver.yaml](sinergym/data/default_configuration/ASHRAE901_Warehouse_STD2019_Denver.yaml)
- [sinergym/data/default_configuration/LrgOff_GridStorageScheduled.yaml](sinergym/data/default_configuration/LrgOff_GridStorageScheduled.yaml)
- [sinergym/data/default_configuration/ShopWithPVandBattery.yaml](sinergym/data/default_configuration/ShopWithPVandBattery.yaml)
- [sinergym/data/default_configuration/radiant_residential_building.yaml](sinergym/data/default_configuration/radiant_residential_building.yaml)
- [sinergym/simulators/eplus.py](sinergym/simulators/eplus.py)
- [sinergym/utils/common.py](sinergym/utils/common.py)
- [tests/test_common.py](tests/test_common.py)
- [tests/test_modeling.py](tests/test_modeling.py)
- [tests/test_simulator.py](tests/test_simulator.py)

</details>



This page provides a comprehensive guide for creating custom building simulation environments in Sinergym. It covers both adapting existing building models and creating entirely new environments from scratch, including configuration management, building model adaptation, and environment registration.

For information about using existing environments, see [Environment Configuration](#4). For details about the wrapper system for extending environment behavior, see [Wrapper System](#5).

## Overview

Custom environment creation in Sinergym involves three main approaches:

1. **YAML Configuration Method**: Create new environments by defining YAML configuration files
2. **Building Model Adaptation**: Modify existing building models using the `ModelJSON` system
3. **Programmatic Creation**: Directly instantiate environments with custom parameters

The system provides a flexible framework that separates building physics (EnergyPlus models), environment configuration (YAML), and runtime adaptation (ModelJSON) to enable rapid prototyping and experimentation.

```mermaid
graph TB
    subgraph "Environment Creation Methods"
        A["YAML Configuration"]
        B["ModelJSON Adaptation"]
        C["Programmatic Creation"]
    end
    
    subgraph "Core Components"
        D["Building Models (.epJSON)"]
        E["Weather Data (.epw)"]
        F["Configuration Parser"]
        G["ModelJSON Manager"]
        H["Environment Registry"]
    end
    
    subgraph "Runtime Environment"
        I["EplusEnv Instance"]
        J["EnergyPlus Simulator"]
        K["Gymnasium Interface"]
    end
    
    A --> F
    B --> G
    C --> H
    
    F --> G
    G --> D
    G --> E
    
    H --> I
    I --> J
    I --> K
    
    style G fill:#ff9999,stroke:#333,stroke-width:2px
    style F fill:#99ccff,stroke:#333,stroke-width:2px
    style I fill:#99ff99,stroke:#333,stroke-width:2px
```

**Sources**: [sinergym/__init__.py:89-145](), [sinergym/utils/common.py:96-131](), [sinergym/config/modeling.py:29-158]()

## YAML Configuration Structure

The YAML configuration method is the primary approach for creating new environments. Each YAML file defines a complete environment specification that gets automatically registered when Sinergym initializes.

### Core Configuration Components

```mermaid
graph LR
    subgraph "YAML Configuration Structure"
        A["id_base"]
        B["building_file"]
        C["weather_specification"]
        D["variables"]
        E["actuators"]
        F["action_space"]
        G["reward"]
    end
    
    subgraph "Processing Functions"
        H["parse_variables_settings"]
        I["parse_actuators_settings"]
        J["parse_meters_settings"]
        K["convert_conf_to_env_parameters"]
    end
    
    subgraph "Environment Registration"
        L["register_envs_from_yaml"]
        M["gym.register"]
        N["EplusEnv"]
    end
    
    D --> H
    E --> I
    H --> K
    I --> K
    J --> K
    K --> L
    L --> M
    M --> N
    
    style K fill:#ff9999,stroke:#333,stroke-width:2px
    style L fill:#99ccff,stroke:#333,stroke-width:2px
```

**Sources**: [sinergym/utils/common.py:483-551](), [sinergym/__init__.py:89-145]()

### Required Configuration Fields

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `id_base` | string | Base name for environment IDs | `"5zone"` |
| `building_file` | string | EnergyPlus building model file | `"5ZoneAutoDXVAV.epJSON"` |
| `weather_specification` | object | Weather files and location keys | See weather section |
| `variables` | object | EnergyPlus Output:Variable definitions | See variables section |
| `actuators` | object | EnergyPlus actuator definitions | See actuators section |
| `action_space` | string | Gymnasium space definition | `"gym.spaces.Box(...)"` |
| `reward` | string | Reward function import path | `"sinergym.utils.rewards:LinearReward"` |

### Weather Specification

The weather specification defines multiple climate conditions for the same building:

```yaml
weather_specification:
  weather_files:
    - USA_AZ_Davis-Monthan.AFB.722745_TMY3.epw
    - USA_NY_New.York-J.F.Kennedy.Intl.AP.744860_TMY3.epw
    - USA_WA_Port.Angeles-William.R.Fairchild.Intl.AP.727885_TMY3.epw
  keys:
    - hot
    - mixed
    - cool
```

This creates three environment variants: `Eplus-5zone-hot-continuous-v1`, `Eplus-5zone-mixed-continuous-v1`, and `Eplus-5zone-cool-continuous-v1`.

**Sources**: [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:13-21](), [sinergym/utils/common.py:539-548]()

### Observation Variables Configuration

Variables are defined using EnergyPlus Output:Variable specifications:

```yaml
variables:
  Site Outdoor Air DryBulb Temperature:
    variable_names: outdoor_temperature
    keys: Environment
  Zone Air Temperature:
    variable_names: air_temperature
    keys: SPACE5-1
  Zone Thermostat Heating Setpoint Temperature:
    variable_names: htg_setpoint
    keys: 
      - SPACE5-1
      - SPACE5-2
```

The `parse_variables_settings` function converts this to the format expected by the EnergyPlus API:

```python
{
    'outdoor_temperature': ('Site Outdoor Air DryBulb Temperature', 'Environment'),
    'air_temperature': ('Zone Air Temperature', 'SPACE5-1'),
    'space5-1_htg_setpoint': ('Zone Thermostat Heating Setpoint Temperature', 'SPACE5-1'),
    'space5-2_htg_setpoint': ('Zone Thermostat Heating Setpoint Temperature', 'SPACE5-2')
}
```

**Sources**: [sinergym/utils/common.py:415-452](), [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:56-96]()

### Action Space and Actuators

Actuators define the controllable elements in the building:

```yaml
actuators:
  HTG-SETP-SCH:
    variable_name: Heating_Setpoint_RL
    element_type: Schedule:Compact
    value_type: Schedule Value
  CLG-SETP-SCH:
    variable_name: Cooling_Setpoint_RL
    element_type: Schedule:Compact
    value_type: Schedule Value

action_space: gym.spaces.Box(low=np.array([12.0, 23.25], dtype=np.float32), 
                            high=np.array([23.25, 30.0], dtype=np.float32), 
                            shape=(2,), dtype=np.float32)
```

The action space must match the number of actuators defined.

**Sources**: [sinergym/utils/common.py:467-481](), [sinergym/data/default_configuration/5ZoneAutoDXVAV.yaml:106-124]()

## Building Model Adaptation with ModelJSON

The `ModelJSON` class provides powerful capabilities for adapting EnergyPlus building models at runtime. This enables dynamic customization without modifying the original building files.

### ModelJSON Architecture

```mermaid
graph TB
    subgraph "ModelJSON Core Functions"
        A["ModelJSON.__init__"]
        B["adapt_building_to_variables"]
        C["adapt_building_to_meters"]
        D["adapt_building_to_config"]
        E["adapt_building_to_epw"]
    end
    
    subgraph "Building Model Components"
        F["building (epJSON dict)"]
        G["weather_data (EPW)"]
        H["ddy_model (DDY)"]
        I["variables"]
        J["meters"]
        K["building_config"]
    end
    
    subgraph "Output Management"
        L["save_building_model"]
        M["set_episode_working_dir"]
        N["apply_weather_variability"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> F
    C --> F
    D --> F
    E --> F
    E --> G
    E --> H
    
    F --> L
    M --> L
    G --> N
    
    style A fill:#ff9999,stroke:#333,stroke-width:2px
    style F fill:#99ccff,stroke:#333,stroke-width:2px
```

**Sources**: [sinergym/config/modeling.py:58-158]()

### Runtime Building Configuration

The `building_config` parameter allows runtime modifications to building parameters:

```python
building_config = {
    'timesteps_per_hour': 4,  # Simulation timestep resolution
    'runperiod': (1, 1, 1991, 31, 12, 1991)  # (start_day, start_month, start_year, end_day, end_month, end_year)
}
```

The `adapt_building_to_config` method applies these changes to the building model:

- **Timesteps**: Modifies the `Timestep` object to change simulation resolution
- **Runperiod**: Updates the `RunPeriod` object to change simulation duration
- **Automatic recalculation**: Updates episode length, step size, and timesteps per episode

**Sources**: [sinergym/config/modeling.py:245-292]()

### Weather Integration and Variability

The ModelJSON system handles weather data integration and optional stochastic variations:

```python
# Weather variability configuration
weather_variability = {
    'Dry Bulb Temperature': (1.0, 0.0, 24.0),  # (sigma, mu, tau)
    'Wind Speed': (3.0, 0.0, 35.0)
}

# Apply to environment
model.apply_weather_variability(weather_variability)
```

The `apply_weather_variability` method uses the Ornstein-Uhlenbeck process to add realistic noise to weather data, creating stochastic environment variants.

**Sources**: [sinergym/config/modeling.py:355-408](), [sinergym/utils/common.py:367-408]()

## Creating New Environments

### Method 1: YAML Configuration File

1. **Create the YAML file** in `sinergym/data/default_configuration/` or any custom location:

```yaml
# my_custom_building.yaml
id_base: mycustom

building_file: MyBuilding.epJSON

weather_specification:
  weather_files:
    - USA_AZ_Davis-Monthan.AFB.722745_TMY3.epw
  keys:
    - hot

variables:
  Site Outdoor Air DryBulb Temperature:
    variable_names: outdoor_temperature
    keys: Environment
  Zone Air Temperature:
    variable_names: air_temperature
    keys: MainZone

actuators:
  HVAC-SETP-SCH:
    variable_name: HVAC_Setpoint_RL
    element_type: Schedule:Compact
    value_type: Schedule Value

action_space: gym.spaces.Box(low=np.array([15.0], dtype=np.float32), 
                            high=np.array([30.0], dtype=np.float32), 
                            shape=(1,), dtype=np.float32)

reward: sinergym.utils.rewards:LinearReward
reward_kwargs:
  temperature_variables: [air_temperature]
  energy_variables: []
  range_comfort_winter: [20.0, 23.0]
  range_comfort_summer: [23.0, 26.0]
```

2. **Register the environment**:

```python
import sinergym
from sinergym import register_envs_from_yaml

# Register from custom YAML file
register_envs_from_yaml('path/to/my_custom_building.yaml')

# Use the environment
env = gym.make('Eplus-mycustom-hot-continuous-v1')
```

**Sources**: [sinergym/__init__.py:89-112](), [sinergym/__init__.py:147-156]()

### Method 2: Programmatic Environment Creation

```python
import gymnasium as gym
from sinergym.utils.common import create_environment
from sinergym.utils.rewards import LinearReward

env_params = {
    'building_file': 'MyBuilding.epJSON',
    'weather_files': ['USA_AZ_Davis-Monthan.AFB.722745_TMY3.epw'],
    'action_space': gym.spaces.Box(low=np.array([15.0]), high=np.array([30.0]), shape=(1,)),
    'variables': {
        'outdoor_temperature': ('Site Outdoor Air DryBulb Temperature', 'Environment'),
        'air_temperature': ('Zone Air Temperature', 'MainZone')
    },
    'actuators': {
        'HVAC_Setpoint_RL': ('Schedule:Compact', 'Schedule Value', 'HVAC-SETP-SCH')
    },
    'reward': LinearReward,
    'reward_kwargs': {
        'temperature_variables': ['air_temperature'],
        'energy_variables': [],
        'range_comfort_winter': (20.0, 23.0),
        'range_comfort_summer': (23.0, 26.0)
    },
    'env_name': 'MyCustomEnvironment'
}

wrappers = {}  # Optional wrappers configuration

env = create_environment(
    env_id='Eplus-demo-v1',  # Base environment to extend
    env_params=env_params,
    wrappers=wrappers
)
```

**Sources**: [sinergym/utils/common.py:96-131]()

## Advanced Customization

### Custom Reward Functions

Create custom reward functions by inheriting from the base reward classes:

```python
from sinergym.utils.rewards import BaseReward

class MyCustomReward(BaseReward):
    def __init__(self, my_param=1.0):
        super().__init__()
        self.my_param = my_param
    
    def __call__(self, obs_dict):
        # Implement custom reward logic
        temperature = obs_dict['air_temperature']
        energy = obs_dict.get('HVAC_electricity_demand_rate', 0)
        
        # Custom reward calculation
        comfort_reward = self.calculate_comfort(temperature)
        energy_penalty = -energy * self.my_param
        
        return comfort_reward + energy_penalty
```

Reference the custom reward in YAML:

```yaml
reward: path.to.module:MyCustomReward
reward_kwargs:
  my_param: 2.0
```

**Sources**: [sinergym/utils/common.py:523-527]()

### Building Model Schedulers

The `get_schedulers` method provides information about controllable schedulers in building models:

```python
model = ModelJSON(...)
schedulers = model.get_schedulers()

# schedulers structure:
# {
#   'HTG-SETP-SCH': {
#     'Type': 'Temperature',
#     'MainZone_Object': {
#       'field_name': 'heating_setpoint_temperature_schedule_name',
#       'table_name': 'ZoneControl:Thermostat'
#     }
#   }
# }
```

This information helps identify available actuators for control and their relationships within the building model.

**Sources**: [sinergym/config/modeling.py:414-452]()

### Environment Registration Process

```mermaid
flowchart TD
    A["YAML Configuration"] --> B["convert_conf_to_env_parameters"]
    B --> C["Environment Parameters Dict"]
    C --> D["register_envs_from_yaml"]
    D --> E["gym.register"]
    E --> F["Registry Entry"]
    
    G["gym.make"] --> H["EplusEnv.__init__"]
    H --> I["ModelJSON.__init__"]
    I --> J["Building Model Loading"]
    J --> K["Weather Data Processing"]
    K --> L["EnergyPlus Simulator Setup"]
    L --> M["Ready Environment"]
    
    F --> G
    
    style B fill:#ff9999,stroke:#333,stroke-width:2px
    style I fill:#99ccff,stroke:#333,stroke-width:2px
    style E fill:#99ff99,stroke:#333,stroke-width:2px
```

**Sources**: [sinergym/__init__.py:89-145](), [sinergym/utils/common.py:483-551]()

### Working Directory Management

The ModelJSON system automatically manages working directories for simulation outputs:

- **Workspace directory**: Created per environment instance using `_set_workspace_dir`
- **Episode directories**: Created per simulation episode using `set_episode_working_dir`
- **Automatic cleanup**: Old episode directories are removed based on `max_ep_store` parameter

```python
# Configure episode storage limit
building_config = {
    'max_ep_store': 5  # Keep only last 5 episodes
}
```

**Sources**: [sinergym/config/modeling.py:512-657]()

This comprehensive system enables users to create highly customized building simulation environments while maintaining compatibility with the Gymnasium interface and leveraging EnergyPlus's sophisticated building physics simulation capabilities.

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/pages/modules/sinergym.utils.wrappers.ReduceObservationWrapper.rst](docs/source/pages/modules/sinergym.utils.wrappers.ReduceObservationWrapper.rst)
- [docs/source/pages/usage-example.rst](docs/source/pages/usage-example.rst)
- [examples/basic_example.ipynb](examples/basic_example.ipynb)
- [examples/change_environment.ipynb](examples/change_environment.ipynb)
- [examples/drl.ipynb](examples/drl.ipynb)
- [examples/logging_unused_variables.ipynb](examples/logging_unused_variables.ipynb)
- [examples/personalize_loggerwrapper.ipynb](examples/personalize_loggerwrapper.ipynb)
- [examples/rule_controller_example.ipynb](examples/rule_controller_example.ipynb)
- [examples/wrappers_examples.ipynb](examples/wrappers_examples.ipynb)
- [scripts/try_env.py](scripts/try_env.py)
- [sinergym/utils/controllers.py](sinergym/utils/controllers.py)
- [tests/test_controller.py](tests/test_controller.py)
- [try_env.py](try_env.py)

</details>



This page provides comprehensive examples and tutorials for using Sinergym's building energy simulation framework. The tutorials progress from basic environment usage to advanced customization scenarios, covering rule-based controllers, deep reinforcement learning integration, wrapper system usage, and environment modification.

For information about the core architecture components, see [Core Architecture](#3). For deployment and infrastructure details, see [Cloud Deployment and Infrastructure](#9).

## Tutorial Categories Overview

Sinergym tutorials are organized into progressive categories that build upon each other, each targeting specific aspects of the framework:

```mermaid
graph TB
    A["Basic Usage"] --> B["Controller Strategies"]
    A --> C["Wrapper System"]
    B --> D["Deep RL Integration"]
    C --> D
    D --> E["Environment Customization"]
    C --> F["Logging & Monitoring"]
    E --> G["Advanced Topics"]
    F --> G
    
    subgraph "Code Entities"
        H["gym.make()"]
        I["sinergym.utils.controllers"]
        J["sinergym.utils.wrappers"]
        K["stable_baselines3"]
        L["EplusEnv"]
        M["ModelJSON"]
    end
    
    A -.-> H
    A -.-> L
    B -.-> I
    C -.-> J
    D -.-> K
    E -.-> M
    F -.-> J
```

Sources: [examples/basic_example.ipynb:10-25](), [examples/drl.ipynb:10-28](), [examples/wrappers_examples.ipynb:10-24](), [sinergym/utils/controllers.py:1-10]()

## Basic Environment Usage

The fundamental pattern for using Sinergym follows the standard Gymnasium API. The framework provides ready-to-use environments through the registration system.

### Simple Environment Interaction

The most basic example demonstrates environment creation, interaction loop, and resource cleanup:

```mermaid
graph LR
    A["gym.make()"] --> B["env.reset()"]
    B --> C["env.action_space.sample()"]
    C --> D["env.step(action)"]
    D --> E["env.close()"]
    
    subgraph "Returns"
        F["obs, info"]
        G["obs, reward, terminated, truncated, info"]
    end
    
    B --> F
    D --> G
    D --> C
```

**Core Components:**
- `gym.make()` - Environment factory using registered environment IDs
- `env.reset()` - Initialize episode and return initial observation
- `env.step()` - Execute action and advance simulation
- `env.action_space.sample()` - Random action sampling
- `env.close()` - Resource cleanup

Sources: [try_env.py:22-57](), [examples/basic_example.ipynb:65-171](), [scripts/try_env.py:22-58]()

### Environment Information Access

Sinergym environments expose configuration through wrapper attributes:

```mermaid
graph TB
    A["Environment Instance"] --> B["env.get_wrapper_attr()"]
    B --> C["'observation_variables'"]
    B --> D["'action_variables'"]
    B --> E["'workspace_path'"]
    B --> F["'timestep_per_episode'"]
    
    G["EplusEnv Core"] --> H["ModelJSON"]
    G --> I["Action/Observation Spaces"]
    H --> J["Building Configuration"]
    I --> K["Variable Definitions"]
```

Sources: [examples/change_environment.ipynb:360-364](), [examples/drl.ipynb:381]()

## Rule-Based Controllers

Sinergym provides pre-built rule-based controllers and supports custom controller development through the `sinergym.utils.controllers` module.

### Built-in Controllers

```mermaid
graph TB
    A["sinergym.utils.controllers"] --> B["RandomController"]
    A --> C["RBC5Zone"]
    A --> D["RBCDatacenter"]
    A --> E["RBCIncrementalDatacenter"]
    
    B --> F["act() -> random_action"]
    C --> G["act(observation) -> seasonal_setpoints"]
    D --> H["act() -> fixed_datacenter_range"]
    E --> I["act(observation) -> incremental_adjustments"]
    
    subgraph "Controller Pattern"
        J["__init__(env)"]
        K["act(observation=None)"]
        L["Returns action"]
    end
    
    F --> L
    G --> L
    H --> L
    I --> L
```

**Controller Implementations:**
- `RandomController` - Random action selection from action space
- `RBC5Zone` - Seasonal comfort ranges based on ASHRAE Standard 55-2004
- `RBCDatacenter` - Fixed temperature ranges for data centers (18-27°C)
- `RBCIncrementalDatacenter` - Dynamic temperature adjustments based on current conditions

Sources: [sinergym/utils/controllers.py:11-154](), [examples/rule_controller_example.ipynb:117-189](), [tests/test_controller.py:5-51]()

### Custom Controller Development

Controllers inherit from base classes and implement the `act()` method:

```mermaid
graph TB
    A["Base Controller Class"] --> B["__init__(env)"]
    A --> C["act(observation)"]
    
    D["Custom Controller"] --> E["Inherit from RBC5Zone"]
    D --> F["Override act() method"]
    D --> G["Access env attributes"]
    
    H["Environment Access"] --> I["env.get_wrapper_attr()"]
    H --> J["observation_variables"]
    H --> K["action_space.high/low"]
    
    F --> L["Custom Logic Implementation"]
    L --> M["Return action tuple/array"]
```

Sources: [examples/rule_controller_example.ipynb:120-189]()

## Deep Reinforcement Learning Integration

Sinergym integrates seamlessly with Stable Baselines 3 for deep reinforcement learning applications.

### Training Pipeline

```mermaid
graph TB
    A["Environment Creation"] --> B["gym.make(env_id)"]
    B --> C["Wrapper Application"]
    C --> D["Model Initialization"]
    D --> E["Training Loop"]
    E --> F["Model Saving"]
    
    subgraph "Wrappers"
        G["NormalizeObservation"]
        H["NormalizeAction"]
        I["LoggerWrapper"]
        J["CSVLogger"]
        K["WandBLogger"]
    end
    
    C --> G
    C --> H
    C --> I
    C --> J
    C --> K
    
    subgraph "SB3 Integration"
        L["stable_baselines3.PPO"]
        M["model.learn()"]
        N["LoggerEvalCallback"]
    end
    
    D --> L
    E --> M
    E --> N
```

**Key Components:**
- `stable_baselines3` algorithms (PPO, A2C, SAC, etc.)
- `LoggerEvalCallback` - Evaluation during training
- `WandBOutputFormat` - Weights & Biases integration
- Normalization wrappers for stable training

Sources: [examples/drl.ipynb:54-600]()

### Model Evaluation

```mermaid
graph TB
    A["Trained Model"] --> B["Model Loading"]
    B --> C["Evaluation Environment"]
    C --> D["Wrapper Consistency"]
    D --> E["Evaluation Loop"]
    
    F["Critical Requirements"] --> G["Same wrappers as training"]
    F --> H["Calibration data (mean/var)"]
    F --> I["automatic_update=False"]
    
    J["NormalizeObservation"] --> K["mean parameter"]
    J --> L["var parameter"]
    J --> M["automatic_update flag"]
```

Sources: [examples/drl.ipynb:677-756]()

## Wrapper System Usage

Sinergym's wrapper system provides modular functionality for observation/action transformation, logging, and environment modification.

### Wrapper Categories and Application Order

```mermaid
graph TB
    A["Base Environment"] --> B["Data Transformation"]
    B --> C["Action/Observation Modification"]
    C --> D["Logging & Monitoring"]
    D --> E["Evaluation & Callbacks"]
    
    subgraph "sinergym.utils.wrappers"
        F["NormalizeObservation"]
        G["NormalizeAction"]
        H["DatetimeWrapper"]
        I["MultiObsWrapper"]
        J["LoggerWrapper"]
        K["CSVLogger"]
        L["WandBLogger"]
        M["ReduceObservationWrapper"]
    end
    
    B --> F
    B --> G
    B --> H
    C --> I
    C --> M
    D --> J
    D --> K
    D --> L
```

**Wrapper Application Pattern:**
1. **Normalization** - Apply first for numerical stability
2. **Observation Modification** - Transform observation space
3. **Logging** - Monitor interactions before final transformations
4. **Output** - CSV/WandB logging for data persistence

Sources: [examples/wrappers_examples.ipynb:212-757]()

### Advanced Wrapper Combinations

```mermaid
graph LR
    A["MultiObjectiveReward"] --> B["PreviousObservationWrapper"]
    B --> C["DatetimeWrapper"]
    C --> D["DiscreteIncrementalWrapper"]
    D --> E["NormalizeObservation"]
    E --> F["LoggerWrapper"]
    F --> G["MultiObsWrapper"]
    
    H["Wrapper Order"] --> I["Affects Data Flow"]
    I --> J["Logger captures transformations"]
    I --> K["Final observation space"]
```

Sources: [examples/wrappers_examples.ipynb:740-757]()

## Environment Customization

Sinergym environments can be extensively customized through the `gym.make()` constructor parameters.

### Customizable Components

```mermaid
graph TB
    A["gym.make() Parameters"] --> B["reward / reward_kwargs"]
    A --> C["weather_files / weather_variability"]
    A --> D["time_variables / variables / meters / actuators"]
    A --> E["action_space"]
    A --> F["env_name / max_ep_store"]
    A --> G["config_params"]
    
    H["ModelJSON Manager"] --> I["Building Model Adaptation"]
    I --> J["Weather File Integration"]
    I --> K["Variable/Actuator Updates"]
    I --> L["Output Configuration"]
    
    B --> M["Custom Reward Function"]
    C --> N["Weather Data Modification"]
    D --> O["Observation/Action Space Redefinition"]
    G --> P["EnergyPlus Parameters"]
```

**Customization Examples:**
- **Reward Functions** - `ExpReward`, `LinearReward`, custom implementations
- **Weather Data** - Single/multiple files, stochastic variations
- **Spaces** - Custom observation variables, action actuators
- **Building Parameters** - Direct EnergyPlus configuration updates

Sources: [examples/change_environment.ipynb:99-441]()

### Building Model Integration

```mermaid
graph TB
    A["Custom Variables"] --> B["EnergyPlus Output:Variable"]
    C["Custom Meters"] --> D["EnergyPlus Output:Meter"]
    E["Custom Actuators"] --> F["EnergyPlus Actuators"]
    
    G["ModelJSON.update_building_model()"] --> H["Variable Updates"]
    G --> I["Weather Adaptation"]
    G --> J["Episode Configuration"]
    
    K["Automatic Validation"] --> L["Space Consistency"]
    K --> M["EnergyPlus Compatibility"]
    K --> N["Variable Existence"]
```

Sources: [examples/change_environment.ipynb:305-382]()

## Advanced Logging and Monitoring

### Custom Logger Development

```mermaid
graph TB
    A["BaseLoggerWrapper"] --> B["calculate_custom_metrics()"]
    A --> C["get_episode_summary()"]
    A --> D["logger_class parameter"]
    
    E["LoggerStorage"] --> F["Data Collection"]
    F --> G["observations"]
    F --> H["actions"]
    F --> I["rewards"]
    F --> J["infos"]
    
    K["Custom Implementation"] --> L["CustomLoggerWrapper"]
    L --> M["custom_variables"]
    L --> N["summary_variables"]
    
    O["Output Integration"] --> P["CSVLogger"]
    O --> Q["WandBLogger"]
```

Sources: [examples/personalize_loggerwrapper.ipynb:78-118]()

### Monitoring Unused Variables

```mermaid
graph TB
    A["Full Observation Space"] --> B["LoggerWrapper"]
    B --> C["ReduceObservationWrapper"]
    C --> D["Final Agent Observation"]
    
    E["Logging Strategy"] --> F["Monitor all variables"]
    E --> G["Remove from agent observation"]
    E --> H["Maintain in info dict"]
    
    I["info['removed_observation']"] --> J["Monitored but hidden variables"]
    K["CSV/WandB Output"] --> L["Complete variable tracking"]
```

**Use Case:** Monitor EnergyPlus variables not needed for control but useful for analysis.

Sources: [examples/logging_unused_variables.ipynb:14-246]()

## Training Scripts and Automation

### Script-Based Training

```mermaid
graph TB
    A["scripts/train_agent.py"] --> B["JSON Configuration"]
    B --> C["Environment Setup"]
    C --> D["Model Training"]
    D --> E["Evaluation"]
    E --> F["Model Saving"]
    
    G["Configuration Parameters"] --> H["Environment ID"]
    G --> I["Algorithm Settings"]
    G --> J["Training Episodes"]
    G --> K["Evaluation Frequency"]
    
    L["Output Management"] --> M["Model Files"]
    L --> N["Training Logs"]
    L --> O["Evaluation Metrics"]
```

Sources: [examples/drl.ipynb:38-41]()

### Integration with External Tools

```mermaid
graph TB
    A["Weights & Biases"] --> B["WandBLogger"]
    A --> C["Hyperparameter Tracking"]
    A --> D["Artifact Management"]
    
    E["Google Cloud Platform"] --> F["Compute Engine"]
    E --> G["Cloud Storage"]
    E --> H["Container Registry"]
    
    I["GitHub Actions"] --> J["CI/CD Pipeline"]
    I --> K["Automated Testing"]
    I --> L["Docker Building"]
```

Sources: [examples/drl.ipynb:218-357]()

# Examples and Tutorials

Examples and tutorials provide practical guidance for using Sinergym's building energy simulation framework. The tutorials are organized progressively from basic environment usage to advanced customization scenarios, covering rule-based controllers, deep reinforcement learning integration, wrapper system usage, and environment modification.

For information about the core architecture components, see [Core Architecture](#3). For deployment and infrastructure details, see [Cloud Deployment and Infrastructure](#9).

## Tutorial Categories Overview

Sinergym tutorials are organized into progressive categories that build upon each other, each targeting specific aspects of the framework:

```mermaid
graph TB
    A["Basic Usage"] --> B["Controller Strategies"]
    A --> C["Wrapper System"]
    B --> D["Deep RL Integration"]
    C --> D
    D --> E["Environment Customization"]
    C --> F["Logging & Monitoring"]
    E --> G["Advanced Topics"]
    F --> G
    
    subgraph "Code Entities"
        H["gym.make()"]
        I["sinergym.utils.controllers"]
        J["sinergym.utils.wrappers"]
        K["stable_baselines3"]
        L["EplusEnv"]
        M["ModelJSON"]
    end
    
    A -.-> H
    A -.-> L
    B -.-> I
    C -.-> J
    D -.-> K
    E -.-> M
    F -.-> J
```

Sources: [examples/basic_example.ipynb:10-25](), [examples/drl.ipynb:10-28](), [examples/wrappers_examples.ipynb:10-24](), [sinergym/utils/controllers.py:1-10]()

## Basic Environment Usage

The fundamental pattern for using Sinergym follows the standard Gymnasium API. The framework provides ready-to-use environments through the registration system.

### Simple Environment Interaction

The most basic example demonstrates environment creation, interaction loop, and resource cleanup:

```mermaid
graph LR
    A["gym.make()"] --> B["env.reset()"]
    B --> C["env.action_space.sample()"]
    C --> D["env.step(action)"]
    D --> E["env.close()"]
    
    subgraph "Returns"
        F["obs, info"]
        G["obs, reward, terminated, truncated, info"]
    end
    
    B --> F
    D --> G
    D --> C
```

**Core Components:**
- `gym.make()` - Environment factory using registered environment IDs
- `env.reset()` - Initialize episode and return initial observation
- `env.step()` - Execute action and advance simulation
- `env.action_space.sample()` - Random action sampling
- `env.close()` - Resource cleanup

Sources: [try_env.py:22-57](), [examples/basic_example.ipynb:65-171](), [scripts/try_env.py:22-58]()

### Environment Information Access

Sinergym environments expose configuration through wrapper attributes:

```mermaid
graph TB
    A["Environment Instance"] --> B["env.get_wrapper_attr()"]
    B --> C["'observation_variables'"]
    B --> D["'action_variables'"]
    B --> E["'workspace_path'"]
    B --> F["'timestep_per_episode'"]
    
    G["EplusEnv Core"] --> H["ModelJSON"]
    G --> I["Action/Observation Spaces"]
    H --> J["Building Configuration"]
    I --> K["Variable Definitions"]
```

Sources: [examples/change_environment.ipynb:360-364](), [examples/drl.ipynb:381]()

## Rule-Based Controllers

Sinergym provides pre-built rule-based controllers and supports custom controller development through the `sinergym.utils.controllers` module.

### Built-in Controllers

```mermaid
graph TB
    A["sinergym.utils.controllers"] --> B["RandomController"]
    A --> C["RBC5Zone"]
    A --> D["RBCDatacenter"]
    A --> E["RBCIncrementalDatacenter"]
    
    B --> F["act() -> random_action"]
    C --> G["act(observation) -> seasonal_setpoints"]
    D --> H["act() -> fixed_datacenter_range"]
    E --> I["act(observation) -> incremental_adjustments"]
    
    subgraph "Controller Pattern"
        J["__init__(env)"]
        K["act(observation=None)"]
        L["Returns action"]
    end
    
    F --> L
    G --> L
    H --> L
    I --> L
```

**Controller Implementations:**
- `RandomController` - Random action selection from action space
- `RBC5Zone` - Seasonal comfort ranges based on ASHRAE Standard 55-2004
- `RBCDatacenter` - Fixed temperature ranges for data centers (18-27°C)
- `RBCIncrementalDatacenter` - Dynamic temperature adjustments based on current conditions

Sources: [sinergym/utils/controllers.py:11-154](), [examples/rule_controller_example.ipynb:117-189](), [tests/test_controller.py:5-51]()

### Custom Controller Development

Controllers inherit from base classes and implement the `act()` method:

```mermaid
graph TB
    A["Base Controller Class"] --> B["__init__(env)"]
    A --> C["act(observation)"]
    
    D["Custom Controller"] --> E["Inherit from RBC5Zone"]
    D --> F["Override act() method"]
    D --> G["Access env attributes"]
    
    H["Environment Access"] --> I["env.get_wrapper_attr()"]
    H --> J["observation_variables"]
    H --> K["action_space.high/low"]
    
    F --> L["Custom Logic Implementation"]
    L --> M["Return action tuple/array"]
```

Sources: [examples/rule_controller_example.ipynb:120-189]()

## Deep Reinforcement Learning Integration

Sinergym integrates seamlessly with Stable Baselines 3 for deep reinforcement learning applications.

### Training Pipeline

```mermaid
graph TB
    A["Environment Creation"] --> B["gym.make(env_id)"]
    B --> C["Wrapper Application"]
    C --> D["Model Initialization"]
    D --> E["Training Loop"]
    E --> F["Model Saving"]
    
    subgraph "Wrappers"
        G["NormalizeObservation"]
        H["NormalizeAction"]
        I["LoggerWrapper"]
        J["CSVLogger"]
        K["WandBLogger"]
    end
    
    C --> G
    C --> H
    C --> I
    C --> J
    C --> K
    
    subgraph "SB3 Integration"
        L["stable_baselines3.PPO"]
        M["model.learn()"]
        N["LoggerEvalCallback"]
    end
    
    D --> L
    E --> M
    E --> N
```

**Key Components:**
- `stable_baselines3` algorithms (PPO, A2C, SAC, etc.)
- `LoggerEvalCallback` - Evaluation during training
- `WandBOutputFormat` - Weights & Biases integration
- Normalization wrappers for stable training

Sources: [examples/drl.ipynb:54-600]()

### Model Evaluation

```mermaid
graph TB
    A["Trained Model"] --> B["Model Loading"]
    B --> C["Evaluation Environment"]
    C --> D["Wrapper Consistency"]
    D --> E["Evaluation Loop"]
    
    F["Critical Requirements"] --> G["Same wrappers as training"]
    F --> H["Calibration data (mean/var)"]
    F --> I["automatic_update=False"]
    
    J["NormalizeObservation"] --> K["mean parameter"]
    J --> L["var parameter"]
    J --> M["automatic_update flag"]
```

Sources: [examples/drl.ipynb:677-756]()

## Wrapper System Usage

Sinergym's wrapper system provides modular functionality for observation/action transformation, logging, and environment modification.

### Wrapper Categories and Application Order

```mermaid
graph TB
    A["Base Environment"] --> B["Data Transformation"]
    B --> C["Action/Observation Modification"]
    C --> D["Logging & Monitoring"]
    D --> E["Evaluation & Callbacks"]
    
    subgraph "sinergym.utils.wrappers"
        F["NormalizeObservation"]
        G["NormalizeAction"]
        H["DatetimeWrapper"]
        I["MultiObsWrapper"]
        J["LoggerWrapper"]
        K["CSVLogger"]
        L["WandBLogger"]
        M["ReduceObservationWrapper"]
    end
    
    B --> F
    B --> G
    B --> H
    C --> I
    C --> M
    D --> J
    D --> K
    D --> L
```

**Wrapper Application Pattern:**
1. **Normalization** - Apply first for numerical stability
2. **Observation Modification** - Transform observation space
3. **Logging** - Monitor interactions before final transformations
4. **Output** - CSV/WandB logging for data persistence

Sources: [examples/wrappers_examples.ipynb:212-757]()

### Advanced Wrapper Combinations

```mermaid
graph LR
    A["MultiObjectiveReward"] --> B["PreviousObservationWrapper"]
    B --> C["DatetimeWrapper"]
    C --> D["DiscreteIncrementalWrapper"]
    D --> E["NormalizeObservation"]
    E --> F["LoggerWrapper"]
    F --> G["MultiObsWrapper"]
    
    H["Wrapper Order"] --> I["Affects Data Flow"]
    I --> J["Logger captures transformations"]
    I --> K["Final observation space"]
```

Sources: [examples/wrappers_examples.ipynb:740-757]()

## Environment Customization

Sinergym environments can be extensively customized through the `gym.make()` constructor parameters.

### Customizable Components

```mermaid
graph TB
    A["gym.make() Parameters"] --> B["reward / reward_kwargs"]
    A --> C["weather_files / weather_variability"]
    A --> D["time_variables / variables / meters / actuators"]
    A --> E["action_space"]
    A --> F["env_name / max_ep_store"]
    A --> G["config_params"]
    
    H["ModelJSON Manager"] --> I["Building Model Adaptation"]
    I --> J["Weather File Integration"]
    I --> K["Variable/Actuator Updates"]
    I --> L["Output Configuration"]
    
    B --> M["Custom Reward Function"]
    C --> N["Weather Data Modification"]
    D --> O["Observation/Action Space Redefinition"]
    G --> P["EnergyPlus Parameters"]
```

**Customization Examples:**
- **Reward Functions** - `ExpReward`, `LinearReward`, custom implementations
- **Weather Data** - Single/multiple files, stochastic variations
- **Spaces** - Custom observation variables, action actuators
- **Building Parameters** - Direct EnergyPlus configuration updates

Sources: [examples/change_environment.ipynb:99-441]()

### Building Model Integration

```mermaid
graph TB
    A["Custom Variables"] --> B["EnergyPlus Output:Variable"]
    C["Custom Meters"] --> D["EnergyPlus Output:Meter"]
    E["Custom Actuators"] --> F["EnergyPlus Actuators"]
    
    G["ModelJSON.update_building_model()"] --> H["Variable Updates"]
    G --> I["Weather Adaptation"]
    G --> J["Episode Configuration"]
    
    K["Automatic Validation"] --> L["Space Consistency"]
    K --> M["EnergyPlus Compatibility"]
    K --> N["Variable Existence"]
```

Sources: [examples/change_environment.ipynb:305-382]()

## Advanced Logging and Monitoring

### Custom Logger Development

```mermaid
graph TB
    A["BaseLoggerWrapper"] --> B["calculate_custom_metrics()"]
    A --> C["get_episode_summary()"]
    A --> D["logger_class parameter"]
    
    E["LoggerStorage"] --> F["Data Collection"]
    F --> G["observations"]
    F --> H["actions"]
    F --> I["rewards"]
    F --> J["infos"]
    
    K["Custom Implementation"] --> L["CustomLoggerWrapper"]
    L --> M["custom_variables"]
    L --> N["summary_variables"]
    
    O["Output Integration"] --> P["CSVLogger"]
    O --> Q["WandBLogger"]
```

Sources: [examples/personalize_loggerwrapper.ipynb:78-118]()

### Monitoring Unused Variables

```mermaid
graph TB
    A["Full Observation Space"] --> B["LoggerWrapper"]
    B --> C["ReduceObservationWrapper"]
    C --> D["Final Agent Observation"]
    
    E["Logging Strategy"] --> F["Monitor all variables"]
    E --> G["Remove from agent observation"]
    E --> H["Maintain in info dict"]
    
    I["info['removed_observation']"] --> J["Monitored but hidden variables"]
    K["CSV/WandB Output"] --> L["Complete variable tracking"]
```

**Use Case:** Monitor EnergyPlus variables not needed for control but useful for analysis.

Sources: [examples/logging_unused_variables.ipynb:14-246]()

## Training Scripts and Automation

### Script-Based Training

```mermaid
graph TB
    A["scripts/train_agent.py"] --> B["JSON Configuration"]
    B --> C["Environment Setup"]
    C --> D["Model Training"]
    D --> E["Evaluation"]
    E --> F["Model Saving"]
    
    G["Configuration Parameters"] --> H["Environment ID"]
    G --> I["Algorithm Settings"]
    G --> J["Training Episodes"]
    G --> K["Evaluation Frequency"]
    
    L["Output Management"] --> M["Model Files"]
    L --> N["Training Logs"]
    L --> O["Evaluation Metrics"]
```

Sources: [examples/drl.ipynb:38-41]()

### Integration with External Tools

```mermaid
graph TB
    A["Weights & Biases"] --> B["WandBLogger"]
    A --> C["Hyperparameter Tracking"]
    A --> D["Artifact Management"]
    
    E["Google Cloud Platform"] --> F["Compute Engine"]
    E --> G["Cloud Storage"]
    E --> H["Container Registry"]
    
    I["GitHub Actions"] --> J["CI/CD Pipeline"]
    I --> K["Automated Testing"]
    I --> L["Docker Building"]
```

Sources: [examples/drl.ipynb:218-357]()

## Common Usage Patterns

| Tutorial Type | Primary Files | Key Classes | Use Case |
|---------------|---------------|-------------|----------|
| Basic Usage | `try_env.py`, `basic_example.ipynb` | `gym.make()`, `EplusEnv` | First-time users, environment exploration |
| Rule Controllers | `rule_controller_example.ipynb` | `RandomController`, `RBC5Zone`, `RBCDatacenter` | Baseline comparisons, simple control strategies |
| Deep RL | `drl.ipynb` | `stable_baselines3.PPO`, `LoggerEvalCallback` | Advanced AI training, performance optimization |
| Wrappers | `wrappers_examples.ipynb` | `NormalizeAction`, `LoggerWrapper`, `CSVLogger` | Data preprocessing, logging, space transformation |
| Customization | `change_environment.ipynb` | `ModelJSON`, custom reward functions | Domain-specific adaptations, research scenarios |
| Advanced Logging | `personalize_loggerwrapper.ipynb` | `BaseLoggerWrapper`, `LoggerStorage` | Custom metrics, specialized monitoring |

Sources: [try_env.py:1-58](), [examples/basic_example.ipynb:1-249](), [examples/rule_controller_example.ipynb:1-296](), [examples/drl.ipynb:1-1127](), [examples/wrappers_examples.ipynb:1-820](), [examples/change_environment.ipynb:1-498](), [examples/personalize_loggerwrapper.ipynb:1-289]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/documentation.md](.github/ISSUE_TEMPLATE/documentation.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/ISSUE_TEMPLATE/improvement.md](.github/ISSUE_TEMPLATE/improvement.md)
- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/workflows/create_pr.yml](.github/workflows/create_pr.yml)
- [.github/workflows/create_release.yml](.github/workflows/create_release.yml)
- [.github/workflows/merge_pr.yml](.github/workflows/merge_pr.yml)
- [.github/workflows/protection.yml](.github/workflows/protection.yml)
- [CITATION.bib](CITATION.bib)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [docs/source/conf.py](docs/source/conf.py)

</details>



This document provides a comprehensive guide for developers who want to contribute to the Sinergym project. It covers the development workflow, code quality standards, testing procedures, documentation requirements, and release processes that ensure the reliability and maintainability of the codebase.

For information about installation and setup, see [Installation and Setup](#2). For details about using CI/CD and deployment infrastructure, see [CI/CD and GitHub Actions](#9.2).

## Development Workflow Overview

The Sinergym project follows a structured development workflow with automated quality checks, testing, and deployment processes. All contributions go through pull requests with mandatory validation steps before being merged into the main branch.

### Pull Request Workflow
```mermaid
flowchart TD
    A["Developer creates PR"] --> B["autopep8-isort-check"]
    A --> C["type-check"]
    A --> D["documentation-check"]
    A --> E["tests"]
    
    B --> F{Format Valid?}
    C --> G{Types Valid?}
    D --> H{Docs Valid?}
    E --> I{Tests Pass?}
    
    F -->|No| J["❌ PR Blocked"]
    G -->|No| J
    H -->|No| J
    I -->|No| J
    
    F -->|Yes| K["✅ All Checks Pass"]
    G -->|Yes| K
    H -->|Yes| K
    I -->|Yes| K
    
    K --> L["PR Ready for Review"]
    L --> M["Maintainer Review"]
    M --> N["PR Merged to main"]
    
    N --> O["apply-autopep8-isort"]
    N --> P["apply-documentation"]
    N --> Q["tests"]
    N --> R["update-dockerhub"]
    
    O --> S["Auto-format fixes"]
    P --> T["Deploy GitHub Pages"]
    Q --> U["CodeCov upload"]
    R --> V["Docker Hub update"]
```

Sources: [.github/workflows/create_pr.yml:1-128](), [.github/workflows/merge_pr.yml:1-162]()

### Post-Merge Automation Pipeline
```mermaid
flowchart LR
    A["main branch push"] --> B["apply-autopep8-isort"]
    B --> C["apply-documentation"]
    B --> D["tests"]
    B --> E["update-dockerhub"]
    
    C --> F["sphinx-multiversion"]
    F --> G["GitHub Pages deploy"]
    
    D --> H["Docker build test"]
    H --> I["pytest execution"]
    I --> J["CodeCov upload"]
    
    E --> K["Docker build latest"]
    K --> L["Docker build latest-lite"]
    L --> M["Docker Hub push"]
```

Sources: [.github/workflows/merge_pr.yml:48-162]()

## Code Quality Standards

Sinergym enforces strict code quality standards through automated tools and checks. All code must pass these validations before being accepted.

### Code Formatting and Style

The project uses `autopep8` and `isort` for consistent code formatting:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `autopep8` | PEP 8 compliance | `--aggressive --aggressive --recursive` |
| `isort` | Import sorting | Default configuration |
| `pytype` | Static type checking | Excludes import errors |

### Quality Check Pipeline
```mermaid
flowchart TD
    A["Code Submission"] --> B["autopep8 check"]
    A --> C["isort check"]
    A --> D["pytype check"]
    
    B --> E{PEP 8 compliant?}
    C --> F{Imports sorted?}
    D --> G{Type annotations valid?}
    
    E -->|No| H["❌ Format errors"]
    F -->|No| I["❌ Import errors"]
    G -->|No| J["❌ Type errors"]
    
    E -->|Yes| K["✅ Code Quality Passed"]
    F -->|Yes| K
    G -->|Yes| K
    
    H --> L["Auto-fix on merge"]
    I --> L
```

Sources: [.github/workflows/create_pr.yml:30-70](), [.github/workflows/merge_pr.yml:29-46]()

Poetry is used for dependency management with separate dependency groups:
- `format`: autopep8, isort
- `typing`: pytype
- `doc`: documentation dependencies
- `test`: testing dependencies

Sources: [.github/workflows/create_pr.yml:27-28](), [.github/workflows/merge_pr.yml:30]()

## Testing Infrastructure

The project uses Docker-based testing to ensure consistency across environments. Tests are executed using `pytest` with coverage reporting.

### Test Execution Process
```mermaid
flowchart TD
    A["Docker build"] --> B["sinergym:latest"]
    A --> C["sinergym:latest-lite"]
    
    B --> D["Full test suite"]
    C --> E["Core test suite"]
    
    D --> F["pytest -vv --cov sinergym"]
    E --> F
    
    F --> G["coverage.xml"]
    G --> H["CodeCov upload"]
    
    B --> I["Docker Hub push"]
    C --> I
```

The testing process involves:
1. Building Docker containers with different dependency sets
2. Running pytest with coverage analysis
3. Uploading coverage reports to CodeCov
4. Publishing successful builds to Docker Hub

Sources: [.github/workflows/create_pr.yml:123-127](), [.github/workflows/merge_pr.yml:112-127]()

## Documentation Requirements

Documentation is built using Sphinx with multiple extensions and deployed automatically to GitHub Pages.

### Documentation Build Process

The documentation system uses:
- **Sphinx** with `sphinx_rtd_theme`
- **sphinx-multiversion** for version management
- **nbsphinx** for Jupyter notebook integration
- **sphinx.ext.autodoc** for API documentation
- **sphinxcontrib.spelling** for spell checking

```mermaid
flowchart TD
    A["docs/source/**"] --> B["Documentation change detected"]
    B --> C["Install dependencies"]
    C --> D["sphinx-build HTML"]
    C --> E["sphinx-build spelling"]
    C --> F["sphinx-multiversion"]
    
    D --> G{Build successful?}
    E --> H{Spelling check passed?}
    F --> I["Multi-version docs"]
    
    G -->|Yes| I
    H -->|Yes| I
    
    I --> J["GitHub Pages deployment"]
    
    G -->|No| K["❌ Build failed"]
    H -->|No| L["❌ Spelling errors"]
```

Key documentation configuration:
- Version whitelist: `r'^v\d+\.\d+\.0$'` for tags, `r'main'` for branches  
- Mock imports for external dependencies
- Custom CSS and logo styling
- Global sidebar with search functionality

Sources: [.github/workflows/create_pr.yml:100-113](), [.github/workflows/merge_pr.yml:86-101](), [docs/source/conf.py:66-85]()

## Release Process

Releases are managed through GitHub releases with automated Docker container building and PyPI publishing.

### Release Workflow
```mermaid
flowchart TD
    A["GitHub Release Created"] --> B["Get release tag"]
    B --> C["Build Docker images"]
    
    C --> D["sinergym:TAG"]
    C --> E["sinergym:TAG-lite"]
    
    D --> F["Docker Hub push"]
    E --> F
    
    A --> G["Poetry build"]
    G --> H["PyPI publish"]
    
    F --> I["Release Complete"]
    H --> I
```

The release process includes:
1. **Docker containers**: Both full (`extras`) and lite (`test`) versions
2. **PyPI publishing**: Using trusted publishing with OIDC tokens
3. **Version tagging**: Following semantic versioning pattern

Release requirements:
- Must not be a pre-release
- Requires `DOCKER_USER` and `DOCKER_PASSWORD` secrets
- Uses Poetry for package building
- Automated PyPI publishing with `pypa/gh-action-pypi-publish`

Sources: [.github/workflows/create_release.yml:1-88]()

## Issue Templates and Community Guidelines

The project provides structured templates for community contributions and maintains clear guidelines for collaboration.

### Issue Types and Templates

| Issue Type | Template | Purpose |
|------------|----------|---------|
| Bug Report | `bug-report.md` | Report functionality issues |
| Feature Request | `feature-request.md` | Propose new features |
| Enhancement | `improvement.md` | Suggest improvements |
| Documentation | `documentation.md` | Report documentation issues |
| Question | `question.md` | Ask usage questions |

Each template includes:
- Clear description fields
- Required system information
- Reproduction steps (for bugs)
- Checklist for contributors
- Markdown formatting guidelines

Sources: [.github/ISSUE_TEMPLATE/bug-report.md:1-59](), [.github/ISSUE_TEMPLATE/feature-request.md:1-38](), [.github/ISSUE_TEMPLATE/improvement.md:1-45]()

### Security and Protection

For forked repositories, additional security measures are in place:

```mermaid
flowchart TD
    A["Forked PR"] --> B["Check changed files"]
    B --> C{Workflow changes?}
    B --> D{Test changes?}
    
    C -->|Yes| E["❌ Block - Contact admin"]
    D -->|Yes| F["⚠️ Warning issued"]
    
    C -->|No| G["✅ Continue"]
    D -->|No| G
```

This prevents unauthorized workflow modifications while allowing legitimate test contributions.

Sources: [.github/workflows/protection.yml:1-33]()

## Development Environment Setup

To contribute to Sinergym, developers should:

1. **Fork the repository** and create a feature branch
2. **Set up Poetry** for dependency management
3. **Install development dependencies**:
   ```bash
   poetry install --with format,typing,doc,test
   ```
4. **Use pre-commit hooks** for local validation
5. **Follow the code quality standards** outlined above
6. **Write tests** for new functionality
7. **Update documentation** as needed

The project maintains a `CODE_OF_CONDUCT.md` that establishes community standards for respectful collaboration and professional behavior.

Sources: [CODE_OF_CONDUCT.md:1-132]()

## Citation and Attribution

Contributors should be aware that Sinergym is an academic project with published research. The project provides a citation file for proper attribution:

```bibtex
@article{campoy2024sinergym,
  title     = {Sinergym--A virtual testbed for building energy optimization with Reinforcement Learning},
  author    = {Campoy-Nieves, Alejandro and Manjavacas, Antonio and Jim{\'e}nez-Raboso, Javier and Molina-Solana, Miguel and G{\'o}mez-Romero, Juan},
  journal   = {Energy and Buildings},
  pages     = {115075},
  year      = {2024},
  publisher = {Elsevier}
}
```

Sources: [CITATION.bib:1-8]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/pages/modules/sinergym.utils.wrappers.LoggerWrapper.rst](docs/source/pages/modules/sinergym.utils.wrappers.LoggerWrapper.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.MultiObjectiveReward.rst](docs/source/pages/modules/sinergym.utils.wrappers.MultiObjectiveReward.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.MultiObsWrapper.rst](docs/source/pages/modules/sinergym.utils.wrappers.MultiObsWrapper.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.NormalizeObservation.rst](docs/source/pages/modules/sinergym.utils.wrappers.NormalizeObservation.rst)
- [docs/source/pages/modules/sinergym.utils.wrappers.OfficeGridStorageSmoothingActionConstraintsWrapper.rst](docs/source/pages/modules/sinergym.utils.wrappers.OfficeGridStorageSmoothingActionConstraintsWrapper.rst)
- [sinergym/utils/constants.py](sinergym/utils/constants.py)

</details>



This document provides complete API documentation for all public modules, classes, and functions in Sinergym. It serves as a technical reference for developers integrating Sinergym into their applications or extending its functionality.

For usage examples and tutorials, see [Examples and Tutorials](#11). For information about contributing to the codebase, see [Development and Contributing](#12). For architectural concepts and how components work together, see [Core Architecture](#3).

## Module Structure Overview

Sinergy provides APIs organized into several main modules, each serving specific functionality within the building energy simulation framework.

### High-Level API Organization

```mermaid
graph TB
    subgraph "sinergym"
        A["envs/"] --> A1["EplusEnv"]
        A --> A2["ModelJSON"]
        
        B["utils/"] --> B1["wrappers/"]
        B --> B2["rewards/"]
        B --> B3["controllers/"]
        B --> B4["constants.py"]
        B --> B5["common.py"]
        B --> B6["config.py"]
        
        C["callbacks/"] --> C1["LoggerEvalCallback"]
        C --> C2["WandBCallback"]
        
        D["data/"] --> D1["buildings/"]
        D --> D2["weather/"]
        D --> D3["default_configuration/"]
    end
    
    subgraph "Entry Points"
        E["gym.make()"]
        F["sinergym.make()"]
    end
    
    E --> A1
    F --> A1
    B1 --> A1
    B2 --> A1
    B3 --> A1
    C1 --> A1
    
    style A1 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style B1 fill:#f0f8ff,stroke:#333,stroke-width:1px
    style B2 fill:#f0f8ff,stroke:#333,stroke-width:1px
```

Sources: Architectural diagrams from context, inferred from system design

### Core API Classes and Relationships

```mermaid
classDiagram
    class EplusEnv {
        +reset() 
        +step(action)
        +close()
        +render()
        +observation_space
        +action_space
        -simulator_thread
        -observation_queue
        -action_queue
    }
    
    class ModelJSON {
        +adapt_variables_to_cfg_and_building()
        +adapt_building_to_config()
        +set_experiment_working_dir()
        +apply_weather()
        +save_building_model()
    }
    
    class BaseWrapper {
        +step(action)
        +reset()
        +close()
        +class_name()
    }
    
    class LoggerWrapper {
        +get_episode_summary()
        +calculate_custom_metrics()
    }
    
    class NormalizeObservation {
        +normalize(obs)
        +set_mean(mean)
        +set_var(var)
    }
    
    class MultiObsWrapper {
        +step(action)
        +reset()
    }
    
    class BaseReward {
        +__call__(observation)
        +calculate()
    }
    
    class BaseController {
        +act(observation)
    }
    
    EplusEnv ||--|| ModelJSON : uses
    BaseWrapper ||--|| EplusEnv : wraps
    LoggerWrapper --|> BaseWrapper
    NormalizeObservation --|> BaseWrapper  
    MultiObsWrapper --|> BaseWrapper
    BaseReward ||--|| EplusEnv : calculates_rewards_for
    BaseController ||--|| EplusEnv : controls
```

Sources: [docs/source/pages/modules/sinergym.utils.wrappers.LoggerWrapper.rst:1-49](), [docs/source/pages/modules/sinergym.utils.wrappers.NormalizeObservation.rst:1-54](), [docs/source/pages/modules/sinergym.utils.wrappers.MultiObsWrapper.rst:1-47]()

## Core Environment API

The `sinergym.envs` module contains the main environment classes that implement the Gymnasium interface for building energy simulation.

### EplusEnv Class

The primary environment class implementing the Gymnasium interface with EnergyPlus simulation backend.

**Key Methods:**
- `reset(seed=None, options=None) -> Tuple[observation, info]` - Reset environment to initial state
- `step(action) -> Tuple[observation, reward, terminated, truncated, info]` - Execute one simulation step
- `close() -> None` - Clean up simulation resources
- `render(mode='human') -> None` - Render environment state

**Key Properties:**
- `observation_space: gym.Space` - Observation space definition
- `action_space: gym.Space` - Action space definition  
- `simulator_thread: Thread` - EnergyPlus simulation thread
- `obs_queue: Queue` - Queue for receiving observations from simulator

**Integration Points:**
- Uses `ModelJSON` for building model management
- Communicates with EnergyPlus via Python API
- Supports wrapper composition for extended functionality

### ModelJSON Class

Manages building model configuration and adaptation for different simulation scenarios.

**Key Methods:**
- `adapt_variables_to_cfg_and_building(configuration)` - Adapt variables based on configuration
- `adapt_building_to_config(building_file, config)` - Modify building model according to config
- `set_experiment_working_dir(parent_dir, env_name)` - Set up simulation directory structure
- `apply_weather(weather_file)` - Apply weather data to building model
- `save_building_model(output_path)` - Save modified building model

**Configuration Integration:**
- Reads YAML configuration files
- Modifies `.epJSON` building models
- Handles weather data integration

Sources: Inferred from architectural context and system design patterns

## Wrapper System API

The `sinergym.utils.wrappers` module provides a comprehensive wrapper system for extending environment functionality.

### Base Wrapper Interface

All wrappers inherit from a common base providing standard interface methods.

**Common Methods:**
- `step(action) -> Tuple[observation, reward, terminated, truncated, info]`
- `reset(**kwargs) -> Tuple[observation, info]`
- `close() -> None`
- `class_name() -> str` - Return wrapper class name
- `get_wrapper_attr(name)` - Get attribute from wrapped environment
- `set_wrapper_attr(name, value)` - Set attribute on wrapped environment

### Data Transformation Wrappers

#### NormalizeObservation

Normalizes observations using running mean and variance.

**Key Methods:**
- `normalize(obs) -> np.ndarray` - Apply normalization to observations
- `set_mean(mean) -> None` - Set normalization mean
- `set_var(var) -> None` - Set normalization variance
- `activate_update() -> None` - Enable statistics updates
- `deactivate_update() -> None` - Disable statistics updates

**Properties:**
- `mean: np.ndarray` - Current mean values
- `var: np.ndarray` - Current variance values

#### MultiObsWrapper

Provides multiple observation formats simultaneously.

**Functionality:**
- Returns observations in multiple formats (raw, normalized, etc.)
- Configurable observation combinations
- Maintains separate observation spaces for each format

### Monitoring Wrappers

#### LoggerWrapper

Comprehensive logging and episode tracking functionality.

**Key Methods:**
- `get_episode_summary() -> Dict` - Get summary statistics for completed episode
- `calculate_custom_metrics(data) -> Dict` - Calculate custom performance metrics

**Tracked Metrics:**
- Energy consumption patterns
- Comfort violations
- Control actions taken
- Environmental conditions

#### Custom Action Constraint Wrappers

##### OfficeGridStorageSmoothingActionConstraintsWrapper

Specialized wrapper for office building with energy storage systems.

**Functionality:**
- Implements smoothing constraints on storage charging/discharging
- Enforces physical limits on energy storage operations
- Optimizes grid interaction patterns

**Key Methods:**
- `action(action) -> np.ndarray` - Apply constraints to raw actions

Sources: [docs/source/pages/modules/sinergym.utils.wrappers.NormalizeObservation.rst:1-54](), [docs/source/pages/modules/sinergym.utils.wrappers.LoggerWrapper.rst:1-49](), [docs/source/pages/modules/sinergym.utils.wrappers.MultiObsWrapper.rst:1-47](), [docs/source/pages/modules/sinergym.utils.wrappers.OfficeGridStorageSmoothingActionConstraintsWrapper.rst:1-47]()

## Reward Functions API

The `sinergym.utils.rewards` module provides various reward calculation strategies for different optimization objectives.

### MultiObjectiveReward

Combines multiple reward objectives with configurable weights.

**Key Methods:**
- `__call__(observation) -> float` - Calculate combined reward
- `set_weights(weights) -> None` - Update objective weights

**Supported Objectives:**
- Energy efficiency optimization
- Thermal comfort maintenance  
- Grid interaction optimization
- Economic cost minimization

**Configuration:**
- Supports linear and non-linear objective combinations
- Configurable penalty functions for constraint violations
- Dynamic weight adjustment during training

Sources: [docs/source/pages/modules/sinergym.utils.wrappers.MultiObjectiveReward.rst:1-47]()

## Controllers API

The `sinergym.utils.controllers` module provides rule-based and intelligent control strategies.

### Base Controller Interface

**Abstract Methods:**
- `act(observation) -> action` - Generate control action based on observation

### Rule-Based Controllers

**Available Controllers:**
- Random controllers for baseline comparison
- Zone-based temperature controllers
- Schedule-based controllers
- Setpoint controllers with dead bands

**Common Patterns:**
- Observation-to-action mapping functions
- Configurable control parameters
- Integration with building-specific logic

Sources: Inferred from architectural context and control system design patterns

## Utilities and Constants API

The `sinergym.utils.constants` module provides system-wide constants and discrete action mappings.

### Global Constants

**Path Constants:**
- `PKG_DATA_PATH: str` - Path to package data directory
- `CWD: str` - Current working directory

**Simulation Constants:**
- `WEEKDAY_ENCODING: Dict[str, int]` - Weekday name to number mapping
- `YEAR: int` - Default simulation start year (1991)

**Logging Constants:**
- `LOG_*_LEVEL: str` - Logging levels for different components
- `LOG_FORMAT: str` - Standard log message format

### Discrete Action Functions

Pre-defined discrete action mappings for different building types.

#### Building-Specific Functions

**Available Functions:**
- `DEFAULT_5ZONE_DISCRETE_FUNCTION(action: int) -> np.ndarray`
- `DEFAULT_DATACENTER_DISCRETE_FUNCTION(action: int) -> np.ndarray`  
- `DEFAULT_WAREHOUSE_DISCRETE_FUNCTION(action: int) -> np.ndarray`
- `DEFAULT_OFFICE_DISCRETE_FUNCTION(action: int) -> np.ndarray`
- `DEFAULT_OFFICEGRID_DISCRETE_FUNCTION(action: int) -> np.ndarray`
- `DEFAULT_SHOP_DISCRETE_FUNCTION(action: int) -> np.ndarray`

**Function Signature Pattern:**
```python
def discrete_function(action: int) -> np.ndarray:
    """Convert discrete action index to continuous action values.
    
    Args:
        action: Discrete action index (0-9 typically)
        
    Returns:
        Continuous action array for building controls
    """
```

**Example Action Mappings (5Zone):**
- Action 0: `[12, 30]` - Heating=12°C, Cooling=30°C
- Action 9: `[21, 23.25]` - Heating=21°C, Cooling=23.25°C

#### Special Functions

**Radiant System Function:**
- `DEFAULT_RADIANT_DISCRETE_FUNCTION(action: np.ndarray) -> np.ndarray`
- Applies temperature offset to radiant control systems

Sources: [sinergym/utils/constants.py:1-228]()

## Configuration API

Environment configuration system using YAML files and programmatic interfaces.

### Configuration Structure

**Key Configuration Sections:**
- Building model specifications
- Weather data sources  
- Action/observation variable definitions
- Reward function parameters
- Wrapper configurations

### Programmatic Configuration

**Key Functions:**
- Configuration loading and validation
- Dynamic configuration modification
- Environment registration with custom configs

Sources: Inferred from system architecture and configuration management patterns

## Entry Points and Registration

### Gymnasium Integration

**Standard Interface:**
```python
import gymnasium as gym
env = gym.make('Sinergym-5zone-v0')
```

**Custom Environment Creation:**
```python
import sinergym
env = sinergym.make(
    env_id='custom-building-v0',
    config_params={...}
)
```

### Available Environment IDs

Pre-registered environments for different building types:
- `Sinergym-5zone-*` - Five zone building variants
- `Sinergym-datacenter-*` - Data center environments  
- `Sinergym-warehouse-*` - Warehouse building variants
- `Sinergym-office-*` - Office building environments
- `Sinergym-shop-*` - Retail/shop building variants

Sources: Inferred from constants and building type patterns in [sinergym/utils/constants.py:38-228]()