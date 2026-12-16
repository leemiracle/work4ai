# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/JOSS/paper.bib](docs/JOSS/paper.bib)
- [docs/JOSS/paper.md](docs/JOSS/paper.md)
- [docs/parts/user_guide/OpenModelica.rst](docs/parts/user_guide/OpenModelica.rst)
- [docs/parts/user_guide/Pythoncode.rst](docs/parts/user_guide/Pythoncode.rst)
- [docs/parts/user_guide/controller_tuning.rst](docs/parts/user_guide/controller_tuning.rst)
- [docs/parts/user_guide/fmu.rst](docs/parts/user_guide/fmu.rst)
- [docs/pictures/OMG_flowchart.pdf](docs/pictures/OMG_flowchart.pdf)
- [docs/pictures/omg_flow.png](docs/pictures/omg_flow.png)
- [openmodelica_microgrid_gym/__init__.py](openmodelica_microgrid_gym/__init__.py)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document provides an overview of the OpenModelica Microgrid Gym (OMG) repository, which is a software toolbox for simulating and optimizing control systems for microgrids based on power electronic converters. The toolbox bridges OpenModelica's physical modeling capabilities with Python-based control optimization through the OpenAI Gym interface.

For detailed information about specific components, see [Core Components](#2), [Network Configuration](#3), [Control Systems](#4), and [FMU Models and OpenModelica](#8).

## Purpose and Scope

The OpenModelica Microgrid Gym serves as a comprehensive platform for:

- **Physical Modeling**: Creating detailed microgrid models using OpenModelica's component-based approach
- **Control Optimization**: Implementing and testing control strategies using both classical and reinforcement learning methods
- **Safe Experimentation**: Providing a simulation environment for testing control algorithms before hardware deployment
- **Research Platform**: Enabling academic and industrial research in microgrid control systems

## System Architecture

The OMG toolbox follows a layered architecture that separates physical modeling, simulation framework, and control optimization:

```mermaid
graph TB
    subgraph "Physical Modeling Layer"
        OM["OpenModelica/OMEdit<br/>Physical Grid Models"]
        GridLib["grid.mo<br/>Component Library"]
        FMUGen["create_fmu.mos<br/>FMU Generation"]
        FMU["grid.network.fmu<br/>Compiled Models"]
        
        OM --> GridLib
        GridLib --> FMUGen
        FMUGen --> FMU
    end
    
    subgraph "Simulation Framework Layer"
        ModelicaEnv["ModelicaEnv<br/>OpenAI Gym Environment"]
        PyFMIWrapper["PyFMI_Wrapper<br/>FMU Interface"]
        Network["Network<br/>Component Management"]
        
        PyFMIWrapper --> ModelicaEnv
        Network --> ModelicaEnv
    end
    
    subgraph "Control Optimization Layer"
        Runner["Runner<br/>Execution Orchestration"]
        StaticAgent["StaticControlAgent<br/>Classical Control"]
        SafeOptAgent["SafeOptAgent<br/>Bayesian Optimization"]
        Controllers["Controller Classes<br/>PI, Droop, PLL"]
        
        Runner --> StaticAgent
        Runner --> SafeOptAgent
        StaticAgent --> Controllers
        SafeOptAgent --> Controllers
    end
    
    subgraph "Configuration Layer"
        YAMLConfig["Network Configuration<br/>YAML Files"]
        Transforms["Signal Transforms<br/>abc/dq0 conversions"]
        
        YAMLConfig --> Network
        Transforms --> Controllers
    end
    
    FMU --> PyFMIWrapper
    ModelicaEnv --> Runner
    
    style OM fill:#f9f9f9
    style ModelicaEnv fill:#f9f9f9
    style SafeOptAgent fill:#f9f9f9
    style YAMLConfig fill:#f9f9f9
```

**Sources**: [README.rst:41-49](), [docs/JOSS/paper.md:35-38](), [openmodelica_microgrid_gym/__init__.py:5-7]()

## Core Components and Data Flow

The following diagram illustrates the key code entities and their relationships in the simulation execution flow:

```mermaid
sequenceDiagram
    participant User as "User Script"
    participant GymMake as "gym.make()"
    participant ModelicaEnv as "ModelicaEnv"
    participant PyFMIWrapper as "PyFMI_Wrapper"
    participant Network as "Network"
    participant Agent as "Agent"
    participant Runner as "Runner"
    
    User->>GymMake: "env = gym.make('ModelicaEnv-v1')"
    GymMake->>ModelicaEnv: "Initialize environment"
    ModelicaEnv->>PyFMIWrapper: "Load FMU"
    ModelicaEnv->>Network: "Load network config"
    
    User->>Agent: "Initialize agent with controllers"
    User->>Runner: "Create runner with env and agent"
    
    Runner->>ModelicaEnv: "env.reset()"
    ModelicaEnv->>PyFMIWrapper: "Reset FMU simulation"
    
    loop "Simulation Steps"
        Runner->>Agent: "Get control action"
        Agent->>Runner: "Return action"
        Runner->>ModelicaEnv: "env.step(action)"
        ModelicaEnv->>PyFMIWrapper: "Apply control inputs"
        PyFMIWrapper->>ModelicaEnv: "Return observations"
        ModelicaEnv->>Runner: "obs, reward, done, info"
        Runner->>Agent: "Update with experience"
    end
```

**Sources**: [README.rst:108-122](), [openmodelica_microgrid_gym/__init__.py:12-22](), [docs/JOSS/paper.md:63-67]()

## Technical Foundations

### FMI Standard Integration

The toolbox uses the Functional Mock-up Interface (FMI) 2.0 standard for model exchange between OpenModelica and Python:

| Component | Role | Implementation |
|-----------|------|----------------|
| **FMU Generation** | Compile Modelica models to FMUs | `create_fmu.mos` script |
| **FMU Interface** | Python-FMU communication | `PyFMI_Wrapper` class |
| **Model Exchange** | Solver integration | ME type FMUs with Python solvers |

### OpenAI Gym Integration

The framework implements the OpenAI Gym interface for standardized environment interaction:

```mermaid
graph LR
    subgraph "Gym Registration"
        GymRegister["gym.envs.registration.register"]
        ModelicaEnvTest["ModelicaEnv_test-v1"]
        ModelicaEnvProd["ModelicaEnv-v1"]
        
        GymRegister --> ModelicaEnvTest
        GymRegister --> ModelicaEnvProd
    end
    
    subgraph "Environment Interface"
        Reset["env.reset()"]
        Step["env.step(action)"]
        Render["env.render()"]
        Close["env.close()"]
        
        Reset --> Step
        Step --> Render
        Render --> Close
    end
    
    subgraph "Action/Observation Space"
        ActionSpace["action_space"]
        ObservationSpace["observation_space"]
        
        ActionSpace --> Step
        ObservationSpace --> Step
    end
```

**Sources**: [openmodelica_microgrid_gym/__init__.py:12-22](), [README.rst:106-122](), [docs/JOSS/paper.md:63-64]()

## Application Domains

The toolbox supports multiple control and optimization approaches:

### Classical Control Applications
- **Inner Loop Control**: Current and voltage PI controllers
- **Outer Loop Control**: Droop controllers and phase-locked loops
- **Hierarchical Control**: Primary and secondary control levels

### Reinforcement Learning Applications  
- **Safe Optimization**: SafeOpt algorithm with Gaussian processes
- **Parameter Tuning**: Automated controller parameter optimization
- **Multi-Agent Control**: Coordination of multiple inverters

### Research Applications
- **Model Validation**: Simulation-to-hardware transfer studies
- **Benchmark Comparisons**: Standardized testing environment
- **Algorithm Development**: Platform for new control methods

**Sources**: [docs/JOSS/paper.md:52-67](), [docs/JOSS/paper.md:97-100](), [docs/parts/user_guide/controller_tuning.rst:1-60]()

## Installation and Dependencies

The toolbox requires specific dependencies and installation procedures:

| Requirement | Version | Installation Method |
|-------------|---------|-------------------|
| **Python** | >= 3.7 | Standard installation |
| **OpenModelica** | v1.16+ | Platform-specific installer |
| **PyFMI** | Latest | `conda install -c conda-forge pyfmi` |
| **OMG Package** | 0.4.0 | `pip install openmodelica_microgrid_gym` |

Platform support includes Windows and Linux (64-bit), with Mac users recommended to use Linux VMs.

**Sources**: [README.rst:73-87](), [setup.py:23-35](), [docs/JOSS/paper.md:106-109]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/JOSS/paper.bib](docs/JOSS/paper.bib)
- [docs/JOSS/paper.md](docs/JOSS/paper.md)
- [docs/parts/user_guide/OpenModelica.rst](docs/parts/user_guide/OpenModelica.rst)
- [docs/parts/user_guide/Pythoncode.rst](docs/parts/user_guide/Pythoncode.rst)
- [docs/parts/user_guide/controller_tuning.rst](docs/parts/user_guide/controller_tuning.rst)
- [docs/parts/user_guide/fmu.rst](docs/parts/user_guide/fmu.rst)
- [docs/pictures/OMG_flowchart.pdf](docs/pictures/OMG_flowchart.pdf)
- [docs/pictures/omg_flow.png](docs/pictures/omg_flow.png)
- [omg_grid/create_fmu.mos](omg_grid/create_fmu.mos)
- [requirements.txt](requirements.txt)

</details>



This document describes the overall architecture of the OpenModelica Microgrid Gym (OMG) framework, explaining how the different components work together to provide a simulation and control optimization environment for microgrids. The architecture spans from physical modeling in OpenModelica through Python-based simulation to reinforcement learning algorithms.

For specific implementation details of individual components, see [ModelicaEnv Simulation Environment](#2.1), [Agent Framework](#2.2), and [FMU Integration](#2.3). For network configuration and component setup, see [Network Configuration](#3).

## Multi-Layer Architecture Overview

The OMG system follows a layered architecture that separates concerns between physical modeling, simulation orchestration, and control optimization:

**Physical Modeling Layer (OpenModelica)**
```mermaid
graph TB
    subgraph "OpenModelica Backend"
        GridMo["grid.mo<br/>Component Library"]
        CreateFMU["create_fmu.mos<br/>FMU Compilation Script"]
        FMU["grid.network.fmu<br/>Compiled Physical Model"]
        
        GridMo --> CreateFMU
        CreateFMU --> FMU
    end
    
    subgraph "Physical Components"
        Inverters["Inverter Models"]
        Filters["LC/LCL Filter Models"]
        Loads["Load Models"]
        Grid["Grid Connection Models"]
        
        Inverters --> Filters
        Filters --> Loads
        Filters --> Grid
    end
    
    GridMo --> Inverters
    GridMo --> Filters
    GridMo --> Loads
    GridMo --> Grid
```

**Simulation Framework Layer (Python)**
```mermaid
graph TB
    subgraph "Python Simulation Framework"
        GymEnv["ModelicaEnv<br/>OpenAI Gym Environment"]
        PyFMI["PyFMI_Wrapper<br/>FMU Interface"]
        Network["Network<br/>Component Management"]
        Runner["Runner<br/>Simulation Execution"]
        
        PyFMI --> GymEnv
        Network --> GymEnv
        GymEnv --> Runner
    end
    
    subgraph "Control Components"
        Agents["Agent Framework"]
        Controllers["Controller Classes"]
        SafeOpt["SafeOpt Algorithm"]
        
        Agents --> Controllers
        SafeOpt --> Agents
        Agents --> Runner
    end
    
    FMU --> PyFMI
```

Sources: [README.rst:41-49](), [docs/JOSS/paper.md:35-38](), [docs/parts/user_guide/OpenModelica.rst:20-27]()

## Core Component Integration

The system integrates multiple technologies through standardized interfaces:

**FMI Standard Integration**
```mermaid
sequenceDiagram
    participant OM as "OpenModelica"
    participant FMU as "grid.network.fmu"
    participant PyFMI as "PyFMI_Wrapper"
    participant Env as "ModelicaEnv"
    participant Agent as "Control Agent"
    
    OM->>FMU: "translateModelFMU()"
    Note over FMU: "FMI 2.0 Model Exchange"
    FMU->>PyFMI: "Load FMU binary"
    PyFMI->>Env: "Initialize simulation"
    
    loop "Simulation Steps"
        Agent->>Env: "env.step(action)"
        Env->>PyFMI: "Set control inputs"
        PyFMI->>FMU: "Simulate timestep"
        FMU->>PyFMI: "Return observations"
        PyFMI->>Env: "Process outputs"
        Env->>Agent: "obs, reward, done, info"
    end
```

**Data Flow Architecture**
```mermaid
graph LR
    subgraph "Input Layer"
        YAML["Network Config<br/>YAML Files"]
        ModelParams["model_params<br/>Simulation Parameters"]
        ControlInputs["Control Actions<br/>from Agents"]
    end
    
    subgraph "Processing Layer"
        ModelicaEnv["ModelicaEnv<br/>gym.make()"]
        PyFMI_Wrapper["PyFMI_Wrapper<br/>FMU Interface"]
        Network["Network<br/>Component Manager"]
        Transforms["Signal Transforms<br/>abc/dq0 conversions"]
    end
    
    subgraph "Output Layer"
        Observations["Observations<br/>Voltage/Current"]
        Rewards["Reward Signals"]
        Metrics["Performance Metrics"]
        Logging["Data Logging"]
    end
    
    YAML --> Network
    ModelParams --> ModelicaEnv
    ControlInputs --> ModelicaEnv
    
    ModelicaEnv --> PyFMI_Wrapper
    Network --> ModelicaEnv
    PyFMI_Wrapper --> Transforms
    
    Transforms --> Observations
    Observations --> Rewards
    Rewards --> Metrics
    Metrics --> Logging
```

Sources: [docs/parts/user_guide/fmu.rst:7-19](), [docs/parts/user_guide/Pythoncode.rst:39-42](), [requirements.txt:15-16]()

## Key Software Components

The codebase is organized around several core classes and interfaces:

| Component | Primary Classes | Purpose |
|-----------|----------------|---------|
| Environment | `ModelicaEnv` | OpenAI Gym environment wrapper |
| FMU Interface | `PyFMI_Wrapper` | Bridge between Python and FMU |
| Agent Framework | `StaticControlAgent`, `SafeOptAgent` | Control algorithm implementations |
| Network Management | `Network` | Component topology management |
| Controllers | `MultiPhaseDQ0PIPIController`, `MultiPhaseDQCurrentSourcingController` | Control system implementations |
| Optimization | `SafeOpt` | Safe Bayesian optimization |

**Component Relationship Mapping**
```mermaid
graph TB
    subgraph "gym.make() Entry Point"
        GymMake["gym.make('ModelicaEnv-v1')"]
        EnvConfig["Environment Configuration"]
        
        GymMake --> EnvConfig
    end
    
    subgraph "Core Classes"
        ModelicaEnv["ModelicaEnv<br/>Main Environment Class"]
        PyFMI_Wrapper["PyFMI_Wrapper<br/>FMU Interface"]
        Network["Network<br/>Component Manager"]
        
        ModelicaEnv --> PyFMI_Wrapper
        ModelicaEnv --> Network
    end
    
    subgraph "Agent Classes"
        StaticControlAgent["StaticControlAgent<br/>Classical Control"]
        SafeOptAgent["SafeOptAgent<br/>RL with Safety"]
        
        StaticControlAgent --> ModelicaEnv
        SafeOptAgent --> ModelicaEnv
    end
    
    subgraph "Controller Classes"
        MultiPhaseDQ0["MultiPhaseDQ0PIPIController"]
        MultiPhaseDQCurrent["MultiPhaseDQCurrentSourcingController"]
        
        MultiPhaseDQ0 --> StaticControlAgent
        MultiPhaseDQCurrent --> StaticControlAgent
    end
    
    EnvConfig --> ModelicaEnv
```

Sources: [README.rst:113-116](), [docs/parts/user_guide/Pythoncode.rst:40-78]()

## FMU Compilation and Integration Process

The system uses the Functional Mock-up Interface (FMI) standard to bridge OpenModelica models and Python control code:

**FMU Generation Process**
```mermaid
flowchart TD
    subgraph "OpenModelica Development"
        GridMo["grid.mo<br/>Modelica Package"]
        OMEdit["OMEdit<br/>Graphical Model Editor"]
        CreateScript["create_fmu.mos<br/>Compilation Script"]
        
        GridMo --> OMEdit
        OMEdit --> CreateScript
    end
    
    subgraph "FMU Compilation"
        OMC["omc create_fmu.mos"]
        CompilerFlags["Compiler Flags<br/>-d=newInst<br/>--simCodeTarget=Cpp"]
        FMUBinary["grid.network.fmu<br/>Platform-specific Binary"]
        
        CreateScript --> OMC
        CompilerFlags --> OMC
        OMC --> FMUBinary
    end
    
    subgraph "Python Integration"
        PyFMI["PyFMI Library"]
        ModelicaEnv["ModelicaEnv Class"]
        SimulationLoop["Simulation Loop"]
        
        FMUBinary --> PyFMI
        PyFMI --> ModelicaEnv
        ModelicaEnv --> SimulationLoop
    end
```

**FMU Interface Configuration**
```mermaid
graph LR
    subgraph "FMU Creation Settings"
        Version["FMI Version 2.0"]
        Type["Model Exchange (ME)"]
        Target["C++ Target Language"]
        Derivatives["Directional Derivatives"]
        
        Version --> Type
        Type --> Target
        Target --> Derivatives
    end
    
    subgraph "Python Integration"
        PyFMI_Install["conda install pyfmi"]
        SolverMethod["solver_method<br/>LSODA/BDF/Adams"]
        TimeStep["time_step<br/>1e-4 seconds"]
        
        PyFMI_Install --> SolverMethod
        SolverMethod --> TimeStep
    end
    
    Derivatives --> PyFMI_Install
```

Sources: [omg_grid/create_fmu.mos:1-6](), [docs/parts/user_guide/fmu.rst:15-19](), [docs/parts/user_guide/fmu.rst:48-54]()

## Control System Architecture

The control system implements a hierarchical structure supporting both classical and learning-based approaches:

**Control Hierarchy**
```mermaid
graph TB
    subgraph "Control Layers"
        Primary["Primary Control<br/>Frequency/Voltage Regulation"]
        Secondary["Secondary Control<br/>Load Sharing"]
        Inner["Inner Loop Control<br/>Current Control"]
        Outer["Outer Loop Control<br/>Voltage Control"]
        
        Primary --> Secondary
        Secondary --> Outer
        Outer --> Inner
    end
    
    subgraph "Implementation Classes"
        PLL["Phase-Locked Loop"]
        DroopController["Droop Controller"]
        PIController["PI Controller"]
        DQTransform["DQ0 Transform"]
        
        PLL --> Primary
        DroopController --> Secondary
        PIController --> Inner
        PIController --> Outer
        DQTransform --> PIController
    end
    
    subgraph "Optimization Layer"
        SafeOpt["SafeOpt Algorithm"]
        GaussianProcess["Gaussian Process Model"]
        SafetyConstraints["Safety Constraints"]
        
        SafeOpt --> GaussianProcess
        GaussianProcess --> SafetyConstraints
        SafetyConstraints --> PIController
    end
```

Sources: [docs/parts/user_guide/controller_tuning.rst:1-60](), [docs/JOSS/paper.md:89-93](), [requirements.txt:17-18]()

## Development and Testing Infrastructure

The system includes comprehensive development tooling and testing infrastructure:

| Component | Tools | Purpose |
|-----------|-------|---------|
| Testing | `pytest`, coverage analysis | Unit and integration testing |
| Documentation | Sphinx, JOSS paper | API docs and research publication |
| Build System | `setup.py`, `requirements.txt` | Package management |
| CI/CD | GitHub Actions | Automated testing and deployment |

**Development Workflow**
```mermaid
graph TB
    subgraph "Development Process"
        SourceCode["Source Code<br/>openmodelica_microgrid_gym/"]
        Examples["examples/<br/>Usage Examples"]
        Tests["tests/<br/>Test Suite"]
        
        SourceCode --> Examples
        SourceCode --> Tests
    end
    
    subgraph "Build and Quality"
        Setup["setup.py<br/>Package Definition"]
        Requirements["requirements.txt<br/>Dependencies"]
        Pytest["pytest Framework"]
        CI["GitHub Actions<br/>build_and_test.yml"]
        
        Setup --> Requirements
        Tests --> Pytest
        Pytest --> CI
    end
    
    subgraph "Documentation"
        Sphinx["Sphinx Documentation"]
        JOSS["JOSS Paper"]
        UserGuide["User Guide"]
        
        Sphinx --> UserGuide
        JOSS --> Sphinx
    end
    
    Examples --> Sphinx
    CI --> Sphinx
```

Sources: [README.rst:153-160](), [docs/JOSS/paper.md:104-109](), [requirements.txt:21-22]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/parts/user_guide/OpenModelica.rst](docs/parts/user_guide/OpenModelica.rst)
- [docs/parts/user_guide/Pythoncode.rst](docs/parts/user_guide/Pythoncode.rst)
- [docs/parts/user_guide/controller_tuning.rst](docs/parts/user_guide/controller_tuning.rst)
- [docs/parts/user_guide/fmu.rst](docs/parts/user_guide/fmu.rst)
- [omg_grid/create_fmu.mos](omg_grid/create_fmu.mos)
- [openmodelica_microgrid_gym/__init__.py](openmodelica_microgrid_gym/__init__.py)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This page provides a comprehensive guide for installing the OpenModelica Microgrid Gym (OMG) package and its dependencies. The installation process involves setting up a Python environment, installing platform-specific dependencies, and configuring OpenModelica for FMU generation.

For information about the overall system architecture, see [System Architecture](#1.1). For details about FMU generation workflows, see [FMU Generation](#8.2).

## System Requirements

The OMG package has specific platform and software requirements that must be met before installation:

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **Operating System** | Windows 64-bit, Linux 64-bit | Mac requires Linux VM |
| **Python Version** | ≥ 3.7, < 3.9 | Specified in `python_requires` |
| **OpenModelica** | ≥ 1.16 | Required for FMU generation |
| **Memory** | ≥ 4GB RAM | Recommended for simulation stability |

**Important**: Mac users must run OMG in a Linux virtual machine due to limited OpenModelica support on macOS.

Sources: [setup.py:23](), [README.rst:73-76](), [docs/parts/user_guide/OpenModelica.rst:18]()

## Installation Process Overview

The installation follows a specific sequence to handle platform-specific dependencies correctly:

```mermaid
flowchart TD
    A["Check System Requirements"] --> B["Setup Python Environment"]
    B --> C["Install conda/miniconda"]
    C --> D["Create conda environment"]
    D --> E["Install PyFMI via conda-forge"]
    E --> F["Install OMG via pip"]
    F --> G["Install OpenModelica"]
    G --> H["Verify Installation"]
    H --> I["Test Basic Functionality"]
    
    J["Platform Check"] --> K{Platform?}
    K -->|Windows| L["Use OpenModelica Command Prompt"]
    K -->|Linux| M["Use standard terminal"]
    K -->|Mac| N["Setup Linux VM first"]
    
    A --> J
    L --> G
    M --> G
    N --> B
```

Sources: [README.rst:67-102](), [docs/parts/user_guide/Pythoncode.rst:12-34]()

## Python Environment Setup

### Conda Environment Creation

The package requires PyFMI, which cannot be installed via pip and must be installed through conda:

```bash
# Install miniconda if not already installed
# Download from https://conda.io/en/latest/miniconda.html

# Create new environment
conda create -n omg python=3.8

# Activate environment
conda activate omg

# Install PyFMI from conda-forge
conda install -c conda-forge pyfmi
```

### Dependency Tree

The following diagram shows the core dependencies and their relationships:

```mermaid
graph TD
    OMG["openmodelica_microgrid_gym"] --> PyFMI["PyFMI>=2.5"]
    OMG --> Gym["gym>=0.15.3"]
    OMG --> NumPy["numpy>=1.17.2"]
    OMG --> SciPy["scipy>=1.3.1"]
    OMG --> Matplotlib["matplotlib>=3.1.1"]
    OMG --> Pandas["pandas>=1.0.1"]
    OMG --> PyYAML["pyyaml~=5.4"]
    
    subgraph "Optional Dependencies"
        OMG --> SafeOpt["safeopt>=0.16"]
        OMG --> GPy["GPy>=1.9.9"]
    end
    
    subgraph "Development Dependencies"
        OMG --> Pytest["pytest~=5.4.3"]
        OMG --> Tables["tables>=3.6.1"]
    end
    
    subgraph "Platform Dependencies"
        PyFMI --> FMI["FMI Standard 2.0"]
        PyFMI --> Assimulo["Assimulo (implicit)"]
    end
```

Sources: [requirements.txt:1-23](), [setup.py:13-18](), [setup.py:48]()

## Package Installation

### Standard Installation

Install the package from PyPI after setting up the conda environment:

```bash
# Activate conda environment
conda activate omg

# Install OMG package
pip install openmodelica_microgrid_gym
```

### Development Installation

For development or to access the latest features:

```bash
# Clone repository
git clone https://github.com/upb-lea/openmodelica-microgrid-gym.git
cd openmodelica-microgrid-gym

# Install in development mode
pip install -e .

# Install optional dependencies
pip install -e ".[examples]"
```

Sources: [README.rst:85-87](), [setup.py:48]()

## OpenModelica Installation

### Installation Methods

| Method | Platform | Recommended For |
|--------|----------|-----------------|
| **Direct Download** | Windows/Linux | Standard users |
| **Package Manager** | Linux | System administrators |
| **Virtual Machine** | Mac/Linux | Compatibility issues |

### Windows Installation

1. Download OMEdit from the official OpenModelica website
2. Install with default settings
3. Verify installation by opening OMEdit
4. Access OpenModelica Command Prompt via Tools menu

### Linux Installation

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install openmodelica

# Alternative: Use pre-built virtual machine
# Download from https://openmodelica.org/download/virtual-machine
```

### Configuration for OMG

After installation, ensure the OpenModelica compiler (`omc`) is accessible:

```bash
# Test compiler access
omc --version

# Windows: Use OpenModelica Command Prompt if needed
# Tools > OpenModelica Command Prompt
```

Sources: [README.rst:93-101](), [docs/parts/user_guide/OpenModelica.rst:8-18](), [omg_grid/create_fmu.mos:1-6]()

## Installation Verification

### Environment Registration

The package automatically registers OpenAI Gym environments during installation:

```mermaid
graph LR
    Init["openmodelica_microgrid_gym.__init__.py"] --> Register["gym.envs.registration.register()"]
    Register --> TestEnv["ModelicaEnv_test-v1"]
    Register --> MainEnv["ModelicaEnv-v1"]
    
    TestEnv --> Config1["log_level=DEBUG<br/>max_episode_steps=500<br/>viz_mode=episode"]
    MainEnv --> Config2["is_normalized=False"]
```

### Verification Script

Create a test script to verify proper installation:

```python
import gym
import openmodelica_microgrid_gym

# Test environment registration
try:
    env = gym.make('openmodelica_microgrid_gym:ModelicaEnv_test-v1')
    print("✓ Environment registration successful")
    env.close()
except Exception as e:
    print(f"✗ Environment registration failed: {e}")

# Test core imports
try:
    from openmodelica_microgrid_gym import Agent, Runner
    from openmodelica_microgrid_gym.env import ModelicaEnv
    print("✓ Core imports successful")
except ImportError as e:
    print(f"✗ Import failed: {e}")

# Test PyFMI availability
try:
    import pyfmi
    print("✓ PyFMI available")
except ImportError:
    print("✗ PyFMI not available - install via conda")
```

Sources: [openmodelica_microgrid_gym/__init__.py:1-23]()

## File Structure After Installation

After successful installation, the package structure includes:

```mermaid
graph TD
    Root["openmodelica_microgrid_gym/"] --> Env["env/"]
    Root --> Agents["agents/"]
    Root --> Net["net/"]
    Root --> Util["util/"]
    Root --> Exec["execution/"]
    
    Env --> ModelicaEnv["ModelicaEnv"]
    Env --> PyFMI_Wrapper["PyFMI_Wrapper"]
    
    Agents --> Agent["Agent (base)"]
    Agents --> StaticAgent["StaticControlAgent"]
    Agents --> SafeOptAgent["SafeOptAgent"]
    
    Net --> Network["Network"]
    Net --> Components["Component definitions"]
    
    Util --> Transformations["Signal transformations"]
    Util --> RandomProc["Random processes"]
    
    Exec --> Runner["Runner"]
```

Sources: [setup.py:44](), [openmodelica_microgrid_gym/__init__.py:5-7]()

## Common Installation Issues

### PyFMI Installation Problems

**Issue**: PyFMI installation fails via pip on Windows
**Solution**: 
```bash
# Use conda instead of pip
conda install -c conda-forge pyfmi
```

### OpenModelica Command Recognition

**Issue**: `omc` command not recognized on Windows
**Solution**:
1. Open OpenModelica Command Prompt from Tools menu
2. Or add OpenModelica bin directory to PATH

### FMU Creation Issues

**Issue**: FMU creation fails with missing dependencies
**Solution**:
```bash
# Verify OpenModelica installation
omc --version

# Test FMU creation
cd omg_grid
omc create_fmu.mos
```

### Import Errors

**Issue**: Cannot import openmodelica_microgrid_gym modules
**Solution**:
1. Verify conda environment is activated
2. Check Python version compatibility (3.7-3.8)
3. Reinstall package if necessary

Sources: [README.rst:75-82](), [README.rst:139](), [docs/parts/user_guide/fmu.rst:37]()

## Testing Installation

### Run Test Suite

After installation, run the test suite to verify functionality:

```bash
# Run basic tests
pytest tests/

# Run with coverage
pytest tests/ --cov=openmodelica_microgrid_gym

# Run specific test modules
pytest tests/test_modelica.py
```

**Note**: On Windows, some numerical differences in `test_modelica.py` may occur due to FMU platform differences.

### Minimal Working Example

Test the installation with a minimal example:

```python
import gym
import openmodelica_microgrid_gym

# Create environment (requires FMU file)
env = gym.make('openmodelica_microgrid_gym:ModelicaEnv-v1',
               net='path/to/net.yaml',
               model_path='path/to/model.fmu')

# Test basic functionality
obs = env.reset()
action = env.action_space.sample()
obs, reward, done, info = env.step(action)
env.close()
```

Sources: [README.rst:153-160](), [setup.cfg:20-26](), [README.rst:108-122]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.rst](HISTORY.rst)
- [openmodelica_microgrid_gym/agents/agent.py](openmodelica_microgrid_gym/agents/agent.py)
- [openmodelica_microgrid_gym/agents/safeopt.py](openmodelica_microgrid_gym/agents/safeopt.py)
- [openmodelica_microgrid_gym/agents/staticctrl.py](openmodelica_microgrid_gym/agents/staticctrl.py)
- [openmodelica_microgrid_gym/env/modelica.py](openmodelica_microgrid_gym/env/modelica.py)
- [openmodelica_microgrid_gym/execution/runner.py](openmodelica_microgrid_gym/execution/runner.py)

</details>



This document covers the primary software components that form the simulation and control framework of the OpenModelica Microgrid Gym. These components include the simulation environment, agent architecture, and execution orchestration system. For network configuration details, see [Network Configuration](#3). For control system specifics, see [Control Systems](#4).

## Component Architecture Overview

The core framework consists of three main component layers that work together to provide a complete simulation and optimization environment:

### Core Component Structure

```mermaid
graph TB
    subgraph "Simulation Layer"
        ModelicaEnv["ModelicaEnv<br/>OpenAI Gym Environment"]
        PyFMI_Wrapper["PyFMI_Wrapper<br/>FMU Interface"]
        Network["Network<br/>Component Manager"]
    end
    
    subgraph "Agent Layer"
        Agent["Agent<br/>Base Class"]
        StaticControlAgent["StaticControlAgent<br/>Controller-based Agent"]
        SafeOptAgent["SafeOptAgent<br/>Bayesian Optimization Agent"]
        EpisodicLearnerAgent["EpisodicLearnerAgent<br/>Learning Interface"]
    end
    
    subgraph "Execution Layer"
        Runner["Runner<br/>Execution Orchestrator"]
        Callback["Callback<br/>Event Handler"]
    end
    
    subgraph "Utilities"
        EmptyHistory["EmptyHistory<br/>Data Storage"]
        ObsTempl["ObsTempl<br/>Observation Template"]
        MutableParams["MutableParams<br/>Parameter Management"]
    end
    
    ModelicaEnv --> PyFMI_Wrapper
    ModelicaEnv --> Network
    
    Agent --> StaticControlAgent
    StaticControlAgent --> SafeOptAgent
    Agent --> EpisodicLearnerAgent
    SafeOptAgent --> EpisodicLearnerAgent
    
    Runner --> ModelicaEnv
    Runner --> Agent
    Runner --> Callback
    
    StaticControlAgent --> ObsTempl
    SafeOptAgent --> MutableParams
    ModelicaEnv --> EmptyHistory
    
    StaticControlAgent -.-> Controller
    Controller["Controller<br/>Auxiliary Controllers"]
```

**Sources:** [openmodelica_microgrid_gym/env/modelica.py:22-445](), [openmodelica_microgrid_gym/agents/agent.py:10-102](), [openmodelica_microgrid_gym/execution/runner.py:10-80]()

## ModelicaEnv Simulation Environment

The `ModelicaEnv` class is the central simulation environment that implements the OpenAI Gym interface for microgrid control tasks. It encapsulates FMU models and provides standardized environment interactions.

### ModelicaEnv Architecture

```mermaid
graph TB
    subgraph "OpenAI Gym Interface"
        reset["reset()<br/>Initialize Episode"]
        step["step(action)<br/>Execute Action"]
        render["render()<br/>Visualize Results"]
        close["close()<br/>Cleanup Resources"]
    end
    
    subgraph "FMU Integration"
        PyFMI_Wrapper["PyFMI_Wrapper<br/>FMU Interface"]
        _simulate["_simulate()<br/>Solver Integration"]
        _get_deriv["_get_deriv()<br/>State Derivatives"]
        _calc_jac["_calc_jac()<br/>Jacobian Matrix"]
    end
    
    subgraph "State Management"
        _state["_state<br/>Current State"]
        history["history<br/>Data History"]
        _create_state["_create_state()<br/>State Processing"]
        sim_time_interval["sim_time_interval<br/>Time Window"]
    end
    
    subgraph "Network Integration"
        net["net<br/>Network Instance"]
        model_input_names["model_input_names<br/>Input Variables"]
        model_output_names["model_output_names<br/>Output Variables"]
    end
    
    reset --> PyFMI_Wrapper
    step --> _simulate
    step --> _create_state
    
    _simulate --> _get_deriv
    _simulate --> _calc_jac
    _get_deriv --> PyFMI_Wrapper
    _calc_jac --> PyFMI_Wrapper
    
    _create_state --> _state
    _create_state --> history
    _create_state --> net
    
    step --> model_input_names
    reset --> model_output_names
    
    render --> history
    close --> render
```

**Sources:** [openmodelica_microgrid_gym/env/modelica.py:22-445]()

### Key ModelicaEnv Features

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| **FMU Integration** | `PyFMI_Wrapper.load(model_path)` | Loads and interfaces with OpenModelica FMUs |
| **Action Space** | `gym.spaces.Box(low=-1, high=1)` | Normalized continuous control actions |
| **Observation Space** | `gym.spaces.Box(low=-inf, high=inf)` | Environment state observations |
| **Reward Function** | `reward_fun(cols, obs, risk)` | Customizable episode performance evaluation |
| **Time Integration** | `scipy.integrate.solve_ivp()` | Numerical integration of differential equations |
| **Visualization** | `viz_mode` parameter | Episode or step-by-step rendering |

**Sources:** [openmodelica_microgrid_gym/env/modelica.py:30-178](), [openmodelica_microgrid_gym/env/modelica.py:225-244]()

## Agent Framework

The agent framework provides a hierarchical structure for implementing different control and optimization strategies. All agents inherit from the base `Agent` class and implement specific learning or control behaviors.

### Agent Class Hierarchy

```mermaid
graph TB
    Agent["Agent<br/>Base Class<br/>act(), observe(), render()"]
    
    StaticControlAgent["StaticControlAgent<br/>Controller-based Agent<br/>obs_template, controllers"]
    
    EpisodicLearnerAgent["EpisodicLearnerAgent<br/>Learning Interface<br/>episode-based learning"]
    
    SafeOptAgent["SafeOptAgent<br/>Bayesian Optimization<br/>mutable_params, optimizer"]
    
    Agent --> StaticControlAgent
    Agent --> EpisodicLearnerAgent
    StaticControlAgent --> SafeOptAgent
    EpisodicLearnerAgent --> SafeOptAgent
    
    subgraph "Agent Responsibilities"
        act["act(obs)<br/>Action Selection"]
        observe["observe(reward, terminated)<br/>Learning Update"]
        measure["measure(state)<br/>Environment Measurement"]
        render_agent["render()<br/>Agent Visualization"]
    end
    
    Agent --> act
    Agent --> observe
    Agent --> measure
    Agent --> render_agent
```

**Sources:** [openmodelica_microgrid_gym/agents/agent.py:10-102](), [openmodelica_microgrid_gym/agents/staticctrl.py:12-118](), [openmodelica_microgrid_gym/agents/safeopt.py:20-272]()

### Agent Implementations

#### StaticControlAgent

The `StaticControlAgent` uses pre-configured auxiliary controllers to generate control actions without learning.

```mermaid
graph LR
    subgraph "StaticControlAgent Components"
        controllers["controllers<br/>Dict[str, Controller]"]
        obs_template["obs_template<br/>ObsTempl Mapping"]
        episode_return["episode_return<br/>Performance Tracking"]
    end
    
    subgraph "Controller Integration"
        Controller1["Controller<br/>name, step(), reset()"]
        Controller2["Controller<br/>name, step(), reset()"]
        ControllerN["Controller<br/>name, step(), reset()"]
    end
    
    obs_template --> controllers
    controllers --> Controller1
    controllers --> Controller2
    controllers --> ControllerN
    
    Controller1 --> act_output["act()<br/>Concatenated Actions"]
    Controller2 --> act_output
    ControllerN --> act_output
```

**Sources:** [openmodelica_microgrid_gym/agents/staticctrl.py:12-118]()

#### SafeOptAgent

The `SafeOptAgent` extends `StaticControlAgent` with Bayesian optimization capabilities for safe parameter tuning.

```mermaid
graph TB
    subgraph "SafeOptAgent Components"
        mutable_params["mutable_params<br/>MutableParams"]
        optimizer["optimizer<br/>SafeOptSwarm"]
        kernel["kernel<br/>GPy Kernel"]
        performance["performance<br/>Episode Performance"]
    end
    
    subgraph "Optimization Process"
        observe_method["observe()<br/>Episode Completion"]
        update_params["update_params()<br/>GP Update"]
        gp_regression["GPy.models.GPRegression<br/>Gaussian Process"]
        safe_opt["SafeOptSwarm<br/>Safe Optimization"]
    end
    
    observe_method --> update_params
    update_params --> gp_regression
    gp_regression --> safe_opt
    safe_opt --> mutable_params
    
    mutable_params --> optimizer
    kernel --> gp_regression
    performance --> update_params
```

**Sources:** [openmodelica_microgrid_gym/agents/safeopt.py:20-272]()

## Runner Execution System

The `Runner` class orchestrates the interaction between agents and environments, handling episode execution, data collection, and performance tracking.

### Runner Execution Flow

```mermaid
sequenceDiagram
    participant R as "Runner"
    participant A as "Agent"
    participant E as "ModelicaEnv"
    participant C as "Callback"
    
    R->>A: reset()
    R->>E: Set measurement function
    
    loop Episode Loop
        R->>E: reset()
        opt Callback
            R->>C: reset()
        end
        
        loop Step Loop
            R->>A: observe(reward, done)
            R->>A: act(obs)
            A->>R: action
            R->>E: step(action)
            E->>R: obs, reward, done, info
            
            opt Callback
                R->>C: callback(cols, data)
            end
            
            opt Visualization
                R->>E: render()
            end
        end
        
        R->>E: close()
        R->>A: observe(reward, done)
        
        opt Visualization
            R->>A: render()
        end
        
        R->>R: Update run_data
    end
```

**Sources:** [openmodelica_microgrid_gym/execution/runner.py:35-80]()

### Runner Data Management

The `Runner` maintains execution data and performance metrics throughout the experiment:

| Data Field | Type | Purpose |
|------------|------|---------|
| `run_data['best_env_plt']` | `List[Figure]` | Environment plots from best episode |
| `run_data['best_episode_idx']` | `int` | Index of best performing episode |
| `run_data['worst_env_plt']` | `List[Figure]` | Environment plots from worst episode |
| `run_data['worst_episode_idx']` | `int` | Index of worst performing episode |
| `run_data['last_agent_plt']` | `Figure` | Most recent agent visualization |

**Sources:** [openmodelica_microgrid_gym/execution/runner.py:25-80]()

## Component Interactions

The core components interact through well-defined interfaces that enable modular composition of different simulation and control strategies.

### Complete System Interaction

```mermaid
graph TB
    subgraph "Environment Setup"
        net_config["Network Config<br/>YAML/Network"]
        fmu_model["FMU Model<br/>.fmu file"]
        model_params["model_params<br/>Dict[str, Callable]"]
    end
    
    subgraph "Runtime Interaction"
        runner_run["Runner.run()<br/>n_episodes, visualise"]
        env_reset["env.reset()<br/>Initialize Episode"]
        agent_act["agent.act(obs)<br/>Generate Actions"]
        env_step["env.step(action)<br/>Simulate Step"]
        agent_observe["agent.observe(reward, done)<br/>Update Learning"]
    end
    
    subgraph "Data Flow"
        observations["observations<br/>np.ndarray"]
        actions["actions<br/>np.ndarray"]
        rewards["rewards<br/>float"]
        history_data["history.df<br/>DataFrame"]
    end
    
    net_config --> env_reset
    fmu_model --> env_reset
    model_params --> env_reset
    
    runner_run --> env_reset
    env_reset --> observations
    observations --> agent_act
    agent_act --> actions
    actions --> env_step
    env_step --> rewards
    rewards --> agent_observe
    agent_observe --> runner_run
    
    env_step --> history_data
    agent_observe --> history_data
```

**Sources:** [openmodelica_microgrid_gym/execution/runner.py:35-80](), [openmodelica_microgrid_gym/env/modelica.py:259-367]()

## Utility Components

Several utility classes support the core components:

### Key Utility Classes

| Class | Location | Purpose |
|-------|----------|---------|
| `EmptyHistory` | `openmodelica_microgrid_gym.util` | Data storage and retrieval |
| `ObsTempl` | `openmodelica_microgrid_gym.util` | Observation template processing |
| `MutableParams` | `openmodelica_microgrid_gym.agents.util` | Parameter management for optimization |
| `Fastqueue` | `openmodelica_microgrid_gym.util` | Action delay buffer implementation |

**Sources:** [openmodelica_microgrid_gym/env/modelica.py:17](), [openmodelica_microgrid_gym/agents/staticctrl.py:9](), [openmodelica_microgrid_gym/agents/safeopt.py:14]()

The core components work together to provide a complete framework for microgrid simulation, control, and optimization. The `ModelicaEnv` provides the physical simulation environment, agents implement control strategies, and the `Runner` orchestrates the execution and data collection process.

---

# Page: ModelicaEnv Simulation Environment

# ModelicaEnv Simulation Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.rst](HISTORY.rst)
- [openmodelica_microgrid_gym/agents/agent.py](openmodelica_microgrid_gym/agents/agent.py)
- [openmodelica_microgrid_gym/agents/safeopt.py](openmodelica_microgrid_gym/agents/safeopt.py)
- [openmodelica_microgrid_gym/agents/staticctrl.py](openmodelica_microgrid_gym/agents/staticctrl.py)
- [openmodelica_microgrid_gym/env/modelica.py](openmodelica_microgrid_gym/env/modelica.py)
- [openmodelica_microgrid_gym/execution/runner.py](openmodelica_microgrid_gym/execution/runner.py)
- [tests/test_main.hd5](tests/test_main.hd5)
- [tests/test_main2.hd5](tests/test_main2.hd5)
- [tests/test_main3.hd5](tests/test_main3.hd5)
- [tests/test_main4.hd5](tests/test_main4.hd5)
- [tests/test_modelica.py](tests/test_modelica.py)
- [tests/test_runner.py](tests/test_runner.py)

</details>



This document covers the `ModelicaEnv` class, which serves as the primary OpenAI Gym-compatible simulation environment for microgrid control systems. The `ModelicaEnv` wraps OpenModelica Functional Mock-up Units (FMUs) to provide a standardized interface for reinforcement learning and control optimization research.

For information about agents that interact with this environment, see [Agent Framework](#2.2). For details about the FMU integration layer, see [FMU Integration](#2.3).

## Architecture Overview

The `ModelicaEnv` class acts as a bridge between OpenModelica's FMU models and Python-based control algorithms, implementing the OpenAI Gym interface for standardized agent interaction.

### ModelicaEnv Class Structure

```mermaid
classDiagram
    class ModelicaEnv {
        +gym.Env
        -PyFMI_Wrapper model
        -Network net
        -EmptyHistory history
        -ObsTempl _out_obs_tmpl
        -Fastqueue delay_buffer
        +__init__(net, reward_fun, model_path, ...)
        +reset() np.ndarray
        +step(action) Tuple
        +render() List[Figure] 
        +close() Tuple
        +is_done bool
        -_simulate() np.ndarray
        -_create_state(is_init) np.ndarray
    }
    
    class PyFMI_Wrapper {
        +load(model_path)
        +setup(time_start, outputs, params)
        +states
        +obs
        +deriv
        +jacc()
        +set(**kwargs)
        +set_params(**kwargs)
    }
    
    class Network {
        +load(config_path)
        +reset()
        +ts
        +in_vars()
        +out_vars()
        +augment(state, time)
        +params(action)
        +risk()
    }
    
    class EmptyHistory {
        +cols
        +reset()
        +append(data)
        +last()
        +df
        +structured_cols()
    }
    
    ModelicaEnv --> PyFMI_Wrapper : "loads FMU model"
    ModelicaEnv --> Network : "manages components"
    ModelicaEnv --> EmptyHistory : "stores observations"
    ModelicaEnv --> ObsTempl : "filters outputs"
    ModelicaEnv --> Fastqueue : "delays actions"
```

Sources: [openmodelica_microgrid_gym/env/modelica.py:22-445](), [openmodelica_microgrid_gym/env/pyfmi.py](), [openmodelica_microgrid_gym/net/base.py](), [openmodelica_microgrid_gym/util/history.py]()

## Key Components

### Core Properties

The `ModelicaEnv` class defines several essential properties for simulation management:

| Property | Type | Purpose |
|----------|------|---------|
| `action_space` | `gym.spaces.Box` | Defines valid action ranges |
| `observation_space` | `gym.spaces.Box` | Defines observation dimensions |
| `model` | `PyFMI_Wrapper` | FMU interface wrapper |
| `net` | `Network` | Component network configuration |
| `history` | `EmptyHistory` | Stores simulation data |
| `time_step_size` | `float` | Integration step size |
| `max_episode_steps` | `int` | Episode length limit |

### Visualization Modes

The environment supports three visualization modes defined in `viz_modes`:

- `'episode'`: Render plots after episode completion
- `'step'`: Render plots after each simulation step  
- `None`: Disable visualization

Sources: [openmodelica_microgrid_gym/env/modelica.py:27-28](), [openmodelica_microgrid_gym/env/modelica.py:175-178]()

### Simulation Integration

The environment uses `scipy.integrate.solve_ivp` for numerical integration with the FMU model. The integration process is handled by the `_simulate()` method, which:

1. Retrieves current model states
2. Calls `solve_ivp` with FMU derivatives
3. Updates model states with integration results
4. Returns model observations

Sources: [openmodelica_microgrid_gym/env/modelica.py:225-244]()

## Simulation Lifecycle

### Environment Execution Flow

```mermaid
sequenceDiagram
    participant Agent
    participant ModelicaEnv
    participant PyFMI_Wrapper
    participant Network
    participant scipy

    Agent->>ModelicaEnv: "gym.make('ModelicaEnv-v1')"
    ModelicaEnv->>PyFMI_Wrapper: "PyFMI_Wrapper.load(model_path)"
    ModelicaEnv->>Network: "Network.load(net_config)"
    
    Agent->>ModelicaEnv: "reset()"
    ModelicaEnv->>Network: "reset()"
    ModelicaEnv->>PyFMI_Wrapper: "setup(time_start, outputs, params)"
    ModelicaEnv->>ModelicaEnv: "_create_state(is_init=True)"
    ModelicaEnv-->>Agent: "initial_observation"
    
    loop Simulation Steps
        Agent->>ModelicaEnv: "step(action)"
        ModelicaEnv->>PyFMI_Wrapper: "set(**input_values)"
        ModelicaEnv->>Network: "params(action)"
        ModelicaEnv->>ModelicaEnv: "_simulate()"
        ModelicaEnv->>scipy: "solve_ivp(_get_deriv, interval, states)"
        scipy->>PyFMI_Wrapper: "_get_deriv(t, x)"
        PyFMI_Wrapper-->>scipy: "derivatives"
        scipy-->>ModelicaEnv: "integration_result"
        ModelicaEnv->>Network: "augment(states, time)"
        ModelicaEnv->>EmptyHistory: "append(observations)"
        ModelicaEnv-->>Agent: "obs, reward, done, info"
    end
    
    Agent->>ModelicaEnv: "close()"
    ModelicaEnv->>ModelicaEnv: "render(close=True)"
```

Sources: [openmodelica_microgrid_gym/env/modelica.py:259-287](), [openmodelica_microgrid_gym/env/modelica.py:289-367](), [openmodelica_microgrid_gym/env/modelica.py:225-244]()

### State Management

The `_create_state()` method manages observation processing:

1. **Initialization** (`is_init=True`): Uses current model observations without simulation
2. **Simulation Steps**: Calls `_simulate()` to advance model state
3. **Network Augmentation**: Adds computed values via `net.augment()`
4. **History Recording**: Stores raw and normalized observations
5. **Measurement Integration**: Includes agent measurements via `measure()`

Sources: [openmodelica_microgrid_gym/env/modelica.py:369-383]()

## Configuration Parameters

### Constructor Parameters

The `ModelicaEnv.__init__()` method accepts extensive configuration options:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `net` | `Union[str, Network]` | Required | Network configuration |
| `model_path` | `str` | `'../omg_grid/grid.network.fmu'` | FMU file path |
| `time_start` | `float` | `0` | Simulation start time |
| `max_episode_steps` | `int` | `200` | Episode step limit |
| `solver_method` | `str` | `'LSODA'` | Integration solver |
| `reward_fun` | `Callable` | `lambda: 1` | Reward function |
| `abort_reward` | `float` | `-np.inf` | Termination reward |
| `is_normalized` | `bool` | `True` | Output normalization |
| `action_time_delay` | `int` | `0` | Action delay steps |
| `model_params` | `Dict` | `None` | FMU parameters |

### Model Parameters

The `model_params` dictionary supports both static values and time-dependent functions:

```python
# Static parameter
model_params = {'component.parameter': 5.0}

# Time-dependent parameter  
model_params = {'component.parameter': lambda t: np.sin(t) if t > 0 else None}

# Initialization parameter
model_params = {'component.initial_value': lambda t: 100.0 if t == -1 else None}
```

Sources: [openmodelica_microgrid_gym/env/modelica.py:30-98](), [openmodelica_microgrid_gym/env/modelica.py:131-135]()

## Integration with Other Components

### Agent Interface

The environment implements the standard OpenAI Gym interface for agent interaction:

- `reset()`: Returns initial observation array
- `step(action)`: Returns `(observation, reward, done, info)` tuple  
- `render(mode)`: Provides visualization functionality
- `close()`: Cleanup and final rendering

### Network Integration

The `Network` component provides:
- **Variable Mapping**: Maps FMU variables to standardized names via `in_vars()` and `out_vars()`
- **State Augmentation**: Adds computed values through `augment(state, time)`
- **Parameter Management**: Converts actions to FMU parameters via `params(action)`
- **Risk Assessment**: Calculates safety metrics through `risk()`

### History Management

The `EmptyHistory` component handles data storage:
- **Structured Columns**: Organizes variables by component type
- **Data Recording**: Stores observations with `append()`
- **Data Access**: Provides pandas DataFrame interface via `df` property

Sources: [openmodelica_microgrid_gym/env/modelica.py:144-148](), [openmodelica_microgrid_gym/env/modelica.py:338-343](), [openmodelica_microgrid_gym/env/modelica.py:373-382]()

## Error Handling and Termination

The environment monitors simulation health through multiple mechanisms:

### Termination Conditions

1. **Time Limit**: Episode ends when `sim_time_interval[1] > time_end`
2. **Risk Level**: Episode aborts when `risk >= 1` 
3. **Invalid Reward**: Episode fails on `np.nan`, `-np.inf`, or `None` rewards
4. **Integration Failure**: Handled by scipy solver error reporting

### Failure Recovery

When failures occur, the environment:
- Sets `_failed = True` flag
- Returns `abort_reward` value
- Logs failure information
- Maintains model state for debugging

Sources: [openmodelica_microgrid_gym/env/modelica.py:247-257](), [openmodelica_microgrid_gym/env/modelica.py:358-363]()

---

# Page: Agent Framework

# Agent Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.rst](HISTORY.rst)
- [examples/single_inverter_current_control_safe_opt.py](examples/single_inverter_current_control_safe_opt.py)
- [examples/single_inverter_voltage_current_control_safe_opt.py](examples/single_inverter_voltage_current_control_safe_opt.py)
- [examples/two_inverter_droop_safe_opt.py](examples/two_inverter_droop_safe_opt.py)
- [examples/two_inverter_static_droop_control.py](examples/two_inverter_static_droop_control.py)
- [openmodelica_microgrid_gym/agents/agent.py](openmodelica_microgrid_gym/agents/agent.py)
- [openmodelica_microgrid_gym/agents/safeopt.py](openmodelica_microgrid_gym/agents/safeopt.py)
- [openmodelica_microgrid_gym/agents/staticctrl.py](openmodelica_microgrid_gym/agents/staticctrl.py)
- [openmodelica_microgrid_gym/env/modelica.py](openmodelica_microgrid_gym/env/modelica.py)
- [openmodelica_microgrid_gym/execution/runner.py](openmodelica_microgrid_gym/execution/runner.py)

</details>



The Agent Framework provides the interface between control optimization algorithms and the simulation environment. It implements the decision-making layer that selects actions, observes rewards, and adapts controller parameters to improve system performance. The framework supports both static control strategies and learning-based optimization approaches.

For information about the simulation environment that agents interact with, see [ModelicaEnv Simulation Environment](#2.1). For details about the underlying control systems, see [Controller Types](#4.1).

## Agent Architecture Overview

The agent framework follows a hierarchical design where the base `Agent` class defines the core interface, and specialized implementations provide specific control and optimization strategies.

### Agent Class Hierarchy

```mermaid
classDiagram
    class Agent {
        +obs_varnames: List[str]
        +history: EmptyHistory
        +env: ModelicaEnv
        +act(obs: np.ndarray) np.ndarray
        +observe(reward: float, terminated: bool)
        +measure(obs: np.ndarray) np.ndarray
        +render() Figure
        +reset()
        +prepare_episode()
        +has_improved: bool
        +has_worsened: bool
        +measurement_cols: List[Union[List, str]]
    }
    
    class StaticControlAgent {
        +controllers: Dict[str, Controller]
        +obs_template: Dict
        +episode_return: float
        +act(state: np.ndarray) np.ndarray
        +observe(reward: float, terminated: bool)
        +measure(state: np.ndarray) np.ndarray
        +prepare_episode()
    }
    
    class SafeOptAgent {
        +params: MutableParams
        +kernel: Kern
        +optimizer: SafeOptSwarm
        +performance: float
        +episode_return: float
        +update_params()
        +render() Figure
        +has_improved: bool
        +has_worsened: bool
    }
    
    class EpisodicLearnerAgent {
        <<interface>>
        +update_params()
        +performance: float
    }
    
    Agent <|-- StaticControlAgent
    Agent <|-- EpisodicLearnerAgent
    StaticControlAgent <|-- SafeOptAgent
    EpisodicLearnerAgent <|-- SafeOptAgent
```

**Sources:** [openmodelica_microgrid_gym/agents/agent.py:10-102](), [openmodelica_microgrid_gym/agents/staticctrl.py:12-118](), [openmodelica_microgrid_gym/agents/safeopt.py:20-272]()

## Agent Types and Implementations

### Base Agent Class

The `Agent` class defines the core interface for all agents in the framework. It provides the basic contract for environment interaction through the `act()` and `observe()` methods.

| Method | Purpose | Returns |
|--------|---------|---------|
| `act(obs)` | Select actions based on observations | `np.ndarray` of control actions |
| `observe(reward, terminated)` | Process environment feedback | None |
| `measure(obs)` | Take measurements for environment | `np.ndarray` of measurements |
| `render()` | Visualize agent state | `Figure` object |
| `reset()` | Reset agent for new episode | None |

**Sources:** [openmodelica_microgrid_gym/agents/agent.py:34-93]()

### StaticControlAgent

The `StaticControlAgent` implements a non-learning control strategy that uses pre-configured auxiliary controllers. It serves as the base for more complex agents and provides deterministic control behavior.

#### Key Features:
- **Controller Management**: Maintains a dictionary of `Controller` objects indexed by name
- **Observation Template**: Maps environment observations to controller inputs using `ObsTempl`
- **Deterministic Behavior**: No learning or adaptation - `has_improved` always returns `False`

#### Controller Integration:
```mermaid
graph TD
    subgraph "StaticControlAgent"
        A["obs_template"] --> B["ObsTempl.fill()"]
        B --> C["controllers[name].prepare()"]
        C --> D["controllers[name].step()"]
        D --> E["np.concatenate(controls)"]
    end
    
    F["Environment obs"] --> A
    E --> G["Environment actions"]
    
    H["MultiPhaseDQ0PIPIController"] --> C
    I["MultiPhaseDQCurrentController"] --> C
    J["Other Controllers"] --> C
```

**Sources:** [openmodelica_microgrid_gym/agents/staticctrl.py:53-107](), [examples/two_inverter_static_droop_control.py:81-85]()

### SafeOptAgent

The `SafeOptAgent` extends `StaticControlAgent` with Gaussian Process-based parameter optimization using the SafeOpt algorithm. It provides safe exploration of controller parameter space while maintaining system stability.

#### Optimization Framework:
```mermaid
graph TD
    subgraph "SafeOpt Optimization Loop"
        A["Episode Start"] --> B["params[:]"]
        B --> C["StaticControlAgent.act()"]
        C --> D["Environment Step"]
        D --> E["observe(reward, terminated)"]
        E --> F{"terminated?"}
        F -->|Yes| G["Calculate Performance"]
        G --> H["update_params()"]
        H --> I["SafeOptSwarm.optimize()"]
        I --> J["params[:] = new_values"]
        J --> K["Next Episode"]
        K --> A
        F -->|No| D
    end
    
    L["GPy.models.GPRegression"] --> I
    M["Gaussian Process Kernel"] --> L
    N["Safety Constraints"] --> I
```

#### Parameter Management:
- **MutableParams**: Container for optimization parameters with bounds checking
- **Kernel**: GPy kernel defining parameter space covariance (e.g., `GPy.kern.Matern32`)
- **SafeOptSwarm**: Optimization algorithm ensuring safe parameter exploration
- **Performance Metrics**: Normalized episode return used for optimization objective

**Sources:** [openmodelica_microgrid_gym/agents/safeopt.py:129-170](), [examples/single_inverter_current_control_safe_opt.py:160-168]()

## Agent-Environment Interaction

### Execution Flow

The `Runner` class orchestrates the interaction between agents and the environment through a standardized execution loop:

```mermaid
sequenceDiagram
    participant R as Runner
    participant A as Agent
    participant E as ModelicaEnv
    participant C as Controllers
    
    R->>A: reset()
    R->>E: reset()
    
    loop Episode
        E->>A: obs = env.reset()
        
        loop Simulation Steps
            A->>A: observe(reward, done)
            A->>A: act(obs)
            A->>C: controller.prepare(*params)
            C->>A: controller.step()
            A->>E: actions
            E->>A: obs, reward, done, info
        end
        
        E->>A: env.close()
        A->>A: observe(reward, done=True)
        A->>A: prepare_episode()
    end
```

### Observation Template System

The `ObsTempl` class provides flexible mapping between environment observations and controller inputs:

| Template Type | Description | Example |
|---------------|-------------|---------|
| Variable Names | List of strings matching observation columns | `[f'lc1.inductor{k}.i' for k in '123']` |
| Static Arrays | Fixed `np.ndarray` values | `np.zeros(3)` |
| Mixed Templates | Combination of dynamic and static values | `[['lc1.capacitor1.v'], np.array([50.0])]` |

**Sources:** [openmodelica_microgrid_gym/agents/staticctrl.py:42-51](), [openmodelica_microgrid_gym/execution/runner.py:35-80]()

## Parameter Optimization Framework

### MutableFloat and MutableParams

The parameter optimization system uses mutable containers to enable safe parameter updates during optimization:

```mermaid
graph TD
    subgraph "Parameter Management"
        A["MutableFloat(initial_value)"] --> B["MutableParams([mutable_floats])"]
        B --> C["params[:]"]
        C --> D["Controller Parameters"]
        D --> E["PI_params(kP=mutable_param)"]
        E --> F["DroopParams(gain=mutable_param)"]
    end
    
    G["SafeOptSwarm.optimize()"] --> H["new_parameters"]
    H --> I["params[:] = new_values"]
    I --> C
```

### Gaussian Process Configuration

SafeOpt optimization requires careful configuration of the Gaussian Process model:

| Parameter | Purpose | Example Values |
|-----------|---------|----------------|
| `bounds` | Parameter search limits | `[(0.0, 0.03), (0, 300)]` |
| `lengthscale` | GP kernel length scale | `[0.005, 50.0]` |
| `noise_var` | Measurement noise variance | `0.001` |
| `safe_threshold` | Safety constraint factor | `0.5` |
| `prior_var` | GP prior variance | `2.0` |

**Sources:** [openmodelica_microgrid_gym/agents/safeopt.py:53-75](), [examples/single_inverter_current_control_safe_opt.py:88-127]()

## Usage Patterns

### Static Control Example

```python
# Create controllers
ctrl = [
    MultiPhaseDQ0PIPIController(voltage_params, current_params, droop_params),
    MultiPhaseDQCurrentController(current_params, pll_params, i_lim)
]

# Create agent with observation template
agent = StaticControlAgent(
    ctrls=ctrl,
    obs_template={
        'master': [['lc1.inductor1.i', 'lc1.inductor2.i', 'lc1.inductor3.i'],
                   ['lc1.capacitor1.v', 'lc1.capacitor2.v', 'lc1.capacitor3.v']],
        'slave': [['lcl1.inductor1.i', 'lcl1.inductor2.i', 'lcl1.inductor3.i'],
                  np.zeros(3)]
    }
)
```

### SafeOpt Optimization Example

```python
# Define mutable parameters
mutable_params = {
    'currentP': MutableFloat(10e-3),
    'currentI': MutableFloat(10),
    'voltageP': MutableFloat(25e-3),
    'voltageI': MutableFloat(60)
}

# Create SafeOpt agent
agent = SafeOptAgent(
    mutable_params=mutable_params,
    abort_reward=-20,
    j_min=-2,
    kernel=GPy.kern.Matern32(input_dim=4, variance=2.0, lengthscale=[0.005, 50, 0.005, 50]),
    gp_params={
        'bounds': [(0.0, 0.03), (0, 300), (0.0, 0.03), (0, 300)],
        'noise_var': 0.001,
        'safe_threshold': 0.5
    },
    ctrls=[controller],
    obs_template={'master': [['lc1.inductor1.i', 'lc1.inductor2.i', 'lc1.inductor3.i']]}
)
```

**Sources:** [examples/two_inverter_static_droop_control.py:81-85](), [examples/single_inverter_voltage_current_control_safe_opt.py:150-161]()

---

# Page: FMU Integration

# FMU Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.rst](CONTRIBUTING.rst)
- [omg_grid/create_fmu.mos](omg_grid/create_fmu.mos)
- [openmodelica_microgrid_gym/env/pyfmi.py](openmodelica_microgrid_gym/env/pyfmi.py)
- [requirements.txt](requirements.txt)

</details>



This document covers the integration layer between OpenModelica FMUs (Functional Mock-up Units) and the Python simulation environment. The FMU integration provides the critical bridge that enables co-simulation between physical models compiled from OpenModelica and the control algorithms implemented in Python.

For information about the broader simulation environment that uses FMUs, see [ModelicaEnv Simulation Environment](#2.1). For details about the OpenModelica models and FMU generation process, see [FMU Generation](#8.2).

## FMU Role in System Architecture

FMUs serve as the compiled physical models that represent the electrical components and dynamics of the microgrid system. The integration layer handles loading, initialization, parameter setting, and real-time communication with these models during simulation.

### FMU Integration Architecture

```mermaid
graph TD
    subgraph "OpenModelica Domain"
        GridMo["grid.mo<br/>Modelica Source"]
        CreateFMU["create_fmu.mos<br/>Compilation Script"]
        FMU["grid.network.fmu<br/>Compiled Model"]
        
        GridMo --> CreateFMU
        CreateFMU --> FMU
    end
    
    subgraph "Python Domain"
        PyFMI_Wrapper["PyFMI_Wrapper<br/>Integration Layer"]
        ModelicaEnv["ModelicaEnv<br/>Gym Environment"]
        Controllers["Control Algorithms<br/>PI/Droop Controllers"]
        
        PyFMI_Wrapper --> ModelicaEnv
        ModelicaEnv --> Controllers
    end
    
    subgraph "FMI Standard Interface"
        LoadFMU["load_fmu()<br/>PyFMI Function"]
        FMI_Interface["FMI 2.0 Model Exchange<br/>Standard Interface"]
        
        LoadFMU --> FMI_Interface
    end
    
    FMU --> LoadFMU
    FMI_Interface --> PyFMI_Wrapper
    
    PyFMI_Wrapper -.->|"Parameter Updates"| FMU
    FMU -.->|"State/Output Values"| PyFMI_Wrapper
```

Sources: [omg_grid/create_fmu.mos:1-7](), [openmodelica_microgrid_gym/env/pyfmi.py:1-92]()

## PyFMI_Wrapper Class Structure

The `PyFMI_Wrapper` class provides a convenient interface for interacting with FMUs through the PyFMI library. It encapsulates the low-level FMI operations and provides a simplified API for the simulation environment.

### Core Class Methods and Properties

```mermaid
classDiagram
    class PyFMI_Wrapper {
        +model: FMU_Model
        +model_output_idx: ndarray
        +load(path) PyFMI_Wrapper
        +setup(time_start, output_names, model_params)
        +obs: ndarray
        +states: ndarray
        +deriv: ndarray
        +time: float
        +jacc(): ndarray
        +set(**kwargs)
        +set_params(**kwargs)
    }
    
    class FMU_Model {
        +reset()
        +setup_experiment(start_time)
        +initialize()
        +get_event_info()
        +enter_event_mode()
        +event_update()
        +enter_continuous_time_mode()
        +get_variable_valueref(name)
        +get_real(refs)
        +continuous_states
        +get_derivatives()
        +time
        +set(refs, values)
    }
    
    PyFMI_Wrapper --> FMU_Model : wraps
```

Sources: [openmodelica_microgrid_gym/env/pyfmi.py:12-92]()

## FMU Loading and Initialization Process

The FMU loading process involves several critical steps to ensure proper initialization and configuration for simulation.

### Loading and Setup Sequence

```mermaid
sequenceDiagram
    participant Client as "ModelicaEnv"
    participant Wrapper as "PyFMI_Wrapper"
    participant FMU as "FMU Model"
    participant PyFMI as "PyFMI Library"
    
    Client->>Wrapper: load(fmu_path)
    Wrapper->>PyFMI: load_fmu(path, log_file)
    PyFMI->>FMU: Load FMU binary
    FMU->>Wrapper: Return model instance
    
    Client->>Wrapper: setup(time_start, outputs, params)
    Wrapper->>FMU: reset()
    Wrapper->>FMU: setup_experiment(start_time)
    Wrapper->>FMU: initialize()
    
    alt If model_params provided
        Wrapper->>Wrapper: Evaluate param functions
        Wrapper->>FMU: set(param_names, param_values)
    end
    
    Wrapper->>FMU: get_event_info()
    
    loop While discrete states needed
        Wrapper->>FMU: enter_event_mode()
        Wrapper->>FMU: event_update()
        Wrapper->>FMU: get_event_info()
    end
    
    Wrapper->>FMU: enter_continuous_time_mode()
    Wrapper->>FMU: get_variable_valueref(output_names)
    Wrapper->>Wrapper: Cache output indices
```

Sources: [openmodelica_microgrid_gym/env/pyfmi.py:18-51]()

## Simulation Interface Operations

The wrapper provides several key interfaces for simulation operations, including state access, parameter updates, and derivative calculations.

### Key Interface Methods

| Method | Purpose | Return Type | Usage |
|--------|---------|-------------|-------|
| `obs` | Get current output values | `ndarray` | Observation extraction |
| `states` | Get/set continuous states | `ndarray` | State vector access |
| `deriv` | Get state derivatives | `ndarray` | Derivative calculation |
| `time` | Get/set simulation time | `float` | Time management |
| `jacc()` | Calculate Jacobian matrix | `ndarray` | Sensitivity analysis |
| `set()` | Set input variables | `None` | Input application |
| `set_params()` | Set model parameters | `None` | Parameter updates |

Sources: [openmodelica_microgrid_gym/env/pyfmi.py:52-92]()

## Parameter Management System

The wrapper handles two types of parameter updates: runtime variable setting and model parameter updates that require reinitialization.

### Parameter Update Mechanisms

```mermaid
graph TD
    subgraph "Runtime Updates"
        SetMethod["set(**kwargs)<br/>Line 85-86"]
        DirectSet["model.set(names, values)<br/>Direct FMU call"]
        
        SetMethod --> DirectSet
    end
    
    subgraph "Parameter Updates"
        SetParams["set_params(**kwargs)<br/>Line 88-92"]
        Initialize["model.initialize()<br/>Reinitialize model"]
        ParamSet["model.set(names, values)<br/>Update parameters"]
        
        SetParams --> Initialize
        Initialize --> ParamSet
    end
    
    subgraph "Initialization Parameters"
        ModelParams["model_params: Dict[str, Callable]<br/>Line 26"]
        EvalParams["values = {var: f(-1) for var, f in model_params.items()}<br/>Line 34"]
        InitSet["set_params(**values)<br/>Line 37"]
        
        ModelParams --> EvalParams
        EvalParams --> InitSet
    end
    
    InitSet --> SetParams
```

Sources: [openmodelica_microgrid_gym/env/pyfmi.py:26-92]()

## Event Handling and Discrete States

The FMU integration properly handles FMI event iteration to ensure correct initialization and discrete state updates.

### Event Iteration Process

The wrapper implements the FMI 2.0 event iteration protocol to handle discrete events and state changes:

1. **Event Detection**: Check if new discrete states are needed via `get_event_info()`
2. **Event Mode**: Enter event mode to process discrete changes
3. **Event Update**: Update discrete states and check for additional events
4. **Continuous Mode**: Return to continuous time simulation

```python
# Event iteration implementation (lines 39-47)
e_info = self.model.get_event_info()
e_info.newDiscreteStatesNeeded = True
while e_info.newDiscreteStatesNeeded:
    self.model.enter_event_mode()
    self.model.event_update()
    e_info = self.model.get_event_info()
```

Sources: [openmodelica_microgrid_gym/env/pyfmi.py:39-47]()

## Performance Optimizations

The wrapper includes several optimizations to improve simulation performance:

### Output Index Caching

The wrapper precalculates and caches variable references for efficient output retrieval:

```python
# Precalculating indices for efficient lookup (lines 49-50)
self.model_output_idx = np.array([self.model.get_variable_valueref(k) for k in output_names])
```

This optimization avoids repeated string-based variable lookups during simulation, significantly improving performance for frequent observation queries.

### Logging Configuration

The wrapper configures FMU logging with timestamped log files to aid in debugging and performance analysis:

```python
# Log file configuration (line 22)
log_file_name=datetime.now().strftime(f'%Y-%m-%d_{model_name}.txt')
```

Sources: [openmodelica_microgrid_gym/env/pyfmi.py:49-50](), [openmodelica_microgrid_gym/env/pyfmi.py:22]()

## Dependencies and Requirements

The FMU integration relies on the PyFMI library as the core dependency for FMI standard compliance:

- **PyFMI >= 2.5**: Provides the low-level FMI interface and FMU loading capabilities
- **NumPy**: Used for efficient array operations and state vector management
- **Logging**: Python standard library for debug output and monitoring

Sources: [requirements.txt:15]()

---

# Page: Network Configuration

# Network Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/network_callbacks.py](examples/network_callbacks.py)
- [net/net_singleinverter.yaml](net/net_singleinverter.yaml)
- [openmodelica_microgrid_gym/aux_ctl/base.py](openmodelica_microgrid_gym/aux_ctl/base.py)
- [openmodelica_microgrid_gym/net/base.py](openmodelica_microgrid_gym/net/base.py)
- [openmodelica_microgrid_gym/net/components.py](openmodelica_microgrid_gym/net/components.py)

</details>



## Purpose and Scope

This document covers the network configuration system in OpenModelica Microgrid Gym, which defines how microgrid topologies are structured and configured. The network configuration system provides a declarative YAML-based approach to defining component relationships, input/output mappings, and simulation parameters.

For detailed information about specific component types and their parameters, see [Component Types](#3.1). For guidance on writing network definition files, see [Network Definition](#3.2).

## System Overview

The network configuration system consists of three main elements: YAML configuration files that define network topology, the `Network` class that loads and manages components, and individual `Component` classes that implement microgrid elements like inverters and loads.

```mermaid
graph TB
    YAML["YAML Configuration Files<br/>net/*.yaml"]
    Network["Network Class<br/>openmodelica_microgrid_gym/net/base.py"]
    Components["Component Classes<br/>openmodelica_microgrid_gym/net/components.py"]
    
    YAML --> Network
    Network --> Components
    Network --> |"instantiates"| ComponentInstances["Component Instances<br/>Inverter, Load, etc."]
    Components --> ComponentInstances
    
    subgraph "Runtime Simulation"
        FMU["OpenModelica FMU<br/>grid.network.fmu"]
        ModelicaEnv["ModelicaEnv<br/>Simulation Environment"]
        
        ComponentInstances --> |"augment state"| ModelicaEnv
        ModelicaEnv --> |"simulation data"| FMU
    end
```

**Sources:** [openmodelica_microgrid_gym/net/base.py:163-310](), [openmodelica_microgrid_gym/net/components.py:1-200](), [net/net_singleinverter.yaml:1-24]()

## Network Class Architecture

The `Network` class serves as the central orchestrator for loading component configurations and managing simulation state. It provides methods for component instantiation, parameter management, and state augmentation during simulation.

```mermaid
graph TB
    Network["Network"]
    
    subgraph "Core Methods"
        load["load(configurl)<br/>Static method for YAML loading"]
        augment["augment(state, t)<br/>State processing and augmentation"]
        params["params(actions)<br/>Parameter collection from components"]
        reset["reset()<br/>Reset all components"]
    end
    
    subgraph "Properties"
        components["components: List[Component]<br/>Managed component instances"]
        ts["ts: float<br/>Simulation timestep"]
        v_nom["v_nom: float<br/>Nominal voltage"]
        freq_nom["freq_nom: float<br/>Nominal frequency"]
    end
    
    subgraph "Internal Methods"
        validate["_validate_load_data()<br/>YAML validation"]
        in_vars["in_vars()<br/>Input variable collection"]
        out_vars["out_vars()<br/>Output variable collection"]
        getitem["__getitem__()<br/>Component access by ID"]
    end
    
    Network --> load
    Network --> augment
    Network --> params
    Network --> reset
    Network --> components
    Network --> ts
    Network --> v_nom
    Network --> freq_nom
    Network --> validate
    Network --> in_vars
    Network --> out_vars
    Network --> getitem
```

**Sources:** [openmodelica_microgrid_gym/net/base.py:163-310]()

## Component Base Architecture

All network components inherit from the base `Component` class, which provides the interface for simulation integration. Components define input/output variables, parameter mappings, and state calculation methods.

```mermaid
graph TB
    Component["Component Base Class"]
    
    subgraph "Core Interface"
        init["__init__(net, id, in_vars, out_vars, out_calc)"]
        calculate["calculate() -> Dict[str, np.ndarray]<br/>State calculation and side effects"]
        normalize["normalize(calc_data)<br/>Data normalization"]
        augment["augment(state, t) -> Tuple[np.ndarray]<br/>State augmentation pipeline"]
    end
    
    subgraph "Variable Management"
        fill_tmpl["fill_tmpl(state)<br/>Map state to component variables"]
        get_in_vars["get_in_vars()<br/>Input variable names"]
        get_out_vars["get_out_vars()<br/>Output variable names"]
        set_outidx["set_outidx(keys)<br/>Pre-compute state indices"]
    end
    
    subgraph "Simulation Support"
        params["params(actions)<br/>Additional parameters"]
        reset["reset()<br/>Component reset"]
        risk["risk() -> float<br/>Risk assessment"]
        prefix_var["_prefix_var(strs)<br/>Variable name prefixing"]
    end
    
    Component --> init
    Component --> calculate
    Component --> normalize
    Component --> augment
    Component --> fill_tmpl
    Component --> get_in_vars
    Component --> get_out_vars
    Component --> set_outidx
    Component --> params
    Component --> reset
    Component --> risk
    Component --> prefix_var
```

**Sources:** [openmodelica_microgrid_gym/net/base.py:10-161]()

## YAML Configuration Structure

Network configurations are defined in YAML files that specify network parameters and component definitions. The structure includes global network settings and a components section that defines individual elements.

| Section | Purpose | Example |
|---------|---------|---------|
| `v_nom` | Nominal voltage | `230` |
| `freq_nom` | Nominal frequency | `50` |
| `ts` | Simulation timestep | `.5e-4` |
| `components` | Component definitions | See component structure below |

### Component Definition Structure

Each component in the YAML file follows this structure:

```yaml
components:
  component_key:
    cls: ComponentClassName
    id: unique_identifier
    in:
      attribute_name: [variable_names]
    out:
      attribute_name: [variable_names]
    # Additional component-specific parameters
```

**Sources:** [net/net_singleinverter.yaml:1-24](), [openmodelica_microgrid_gym/net/base.py:188-244]()

## Network Lifecycle and Data Flow

The network configuration system follows a specific lifecycle during simulation, from initial loading through runtime state management.

```mermaid
sequenceDiagram
    participant YAML as "YAML Config"
    participant Network as "Network.load()"
    participant Components as "Component Classes"
    participant Simulation as "ModelicaEnv"
    
    Network->>YAML: "Read configuration"
    Network->>Network: "_validate_load_data()"
    
    loop For each component
        Network->>Components: "Instantiate component class"
        Components->>Network: "Component instance"
        Network->>Components: "set_outidx(keys)"
    end
    
    Network->>Simulation: "Network instance"
    
    loop Simulation steps
        Simulation->>Network: "augment(state, t)"
        Network->>Components: "fill_tmpl(state)"
        Network->>Components: "calculate()"
        Network->>Components: "normalize(calc_data)"
        Components->>Network: "augmented state"
        Network->>Simulation: "raw and normalized state"
    end
```

**Sources:** [openmodelica_microgrid_gym/net/base.py:188-244](), [openmodelica_microgrid_gym/net/base.py:266-277]()

## Variable Mapping and State Management

The network system manages the mapping between FMU simulation variables and component attributes through input/output variable definitions. This enables the network to extract relevant data from the simulation state and provide augmented observations.

```mermaid
graph LR
    subgraph "FMU State Variables"
        FMU_vars["lc1.capacitor1.v<br/>lc1.inductor1.i<br/>inverter1.i_ref.0"]
    end
    
    subgraph "Component Mapping"
        in_vars["in_vars:<br/>u: [i1p1, i1p2, i1p3]"]
        out_vars["out_vars:<br/>v: [lc1.capacitor1.v, ...]<br/>i: [lc1.inductor1.i, ...]"]
    end
    
    subgraph "Component State"
        comp_attrs["Component Attributes:<br/>self.v, self.i"]
        calc_data["Calculated Data:<br/>i_ref, v_ref, phase"]
    end
    
    FMU_vars --> in_vars
    FMU_vars --> out_vars
    out_vars --> comp_attrs
    comp_attrs --> calc_data
```

**Sources:** [openmodelica_microgrid_gym/net/base.py:49-84](), [net/net_singleinverter.yaml:12-23]()

## Component Risk Assessment

The network system includes a risk assessment mechanism that monitors component safety constraints during simulation. This is particularly important for inverter components that have current and voltage limits.

| Component | Risk Metric | Implementation |
|-----------|-------------|----------------|
| `Inverter` | Current limit violation | `LimitLoadIntegral` over frequency half-cycles |
| `MasterInverter` | Inherits inverter risk | Droop controller constraints |
| `SlaveInverter` | Inherits inverter risk | PLL and droop constraints |
| `Load` | No risk assessment | Returns 0.0 |

**Sources:** [openmodelica_microgrid_gym/net/components.py:78-80](), [openmodelica_microgrid_gym/net/base.py:246-247](), [openmodelica_microgrid_gym/aux_ctl/base.py:51-79]()

---

# Page: Component Types

# Component Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/network_callbacks.py](examples/network_callbacks.py)
- [net/net_singleinverter.yaml](net/net_singleinverter.yaml)
- [openmodelica_microgrid_gym/aux_ctl/base.py](openmodelica_microgrid_gym/aux_ctl/base.py)
- [openmodelica_microgrid_gym/net/__init__.py](openmodelica_microgrid_gym/net/__init__.py)
- [openmodelica_microgrid_gym/net/base.py](openmodelica_microgrid_gym/net/base.py)
- [openmodelica_microgrid_gym/net/components.py](openmodelica_microgrid_gym/net/components.py)
- [tests/net/test_net.py](tests/net/test_net.py)

</details>



This document details the different component types available in the OpenModelica Microgrid Gym framework for building microgrid network configurations. Components represent physical electrical devices like inverters and loads that can be instantiated and configured through YAML files or programmatically.

For information about configuring networks using these components, see [Network Definition](#3.2). For controller implementations that work with these components, see [Controller Types](#4.1).

## Component System Overview

The component system is built around a base `Component` class that provides common functionality for all electrical devices in the microgrid simulation. Components handle input/output variable mapping, parameter management, state normalization, and integration with the FMU simulation backend.

**Component Architecture**

```mermaid
graph TB
    Component["Component<br/>(Base Class)"]
    Component --> Inverter["Inverter<br/>(Basic Inverter)"]
    Component --> Load["Load<br/>(Electrical Load)"]
    
    Inverter --> SlaveInverter["SlaveInverter<br/>(Current Source)"]
    Inverter --> MasterInverter["MasterInverter<br/>(Voltage Source)"]
    Inverter --> MasterInverterCurrentSourcing["MasterInverterCurrentSourcing<br/>(Current Source at Fixed Freq)"]
    
    MasterInverter --> MasterInverter_dq0["MasterInverter_dq0<br/>(DQ0 Frame Output)"]
    
    Network["Network"] --> Component
    Network --> YAMLConfig["YAML Configuration"]
    
    Component --> FMU["OpenModelica FMU<br/>(Simulation Backend)"]
```

Sources: [openmodelica_microgrid_gym/net/components.py:1-200](), [openmodelica_microgrid_gym/net/base.py:10-162]()

## Base Component Class

The `Component` class provides the foundation for all electrical devices in the system. It handles the interface between Python control logic and the OpenModelica FMU simulation.

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `net` | `Network` | Reference to the network containing this component |
| `id` | `str` | Unique identifier for the component |
| `in_vars` | `dict` | Input variable mappings from FMU |
| `out_vars` | `dict` | Output variable mappings to FMU |
| `out_calc` | `dict` | Additional calculated output variables |

### Core Methods

- **`reset()`** - Resets component state between episodes
- **`calculate()`** - Computes additional output values during simulation
- **`normalize()`** - Normalizes variables for RL agent consumption
- **`params()`** - Returns model parameters for FMU
- **`risk()`** - Calculates safety risk metric (0-1 scale)

Sources: [openmodelica_microgrid_gym/net/base.py:10-162]()

## Inverter Component Types

### Basic Inverter

The `Inverter` class represents a basic three-phase inverter with current and voltage measurement capabilities, noise modeling, and current limiting.

**Key Parameters:**
- `i_nom`: Nominal current rating (default: 20 A)
- `i_lim`: Current limit (default: 30 A)  
- `v_lim`: Voltage limit (default: 600 V)
- `v_DC`: DC link voltage (default: 1000 V)
- `i_noise`/`v_noise`: Noise configuration dictionaries

**Current Limiting:**
Uses `LimitLoadIntegral` controllers to monitor current over time and calculate risk metrics based on energy dissipation over half-frequency windows.

Sources: [openmodelica_microgrid_gym/net/components.py:13-91]()

### SlaveInverter

The `SlaveInverter` extends the basic inverter with grid-following capabilities. It uses a Phase-Locked Loop (PLL) to track the grid voltage and inverse droop controllers to respond to frequency and voltage variations.

**Control Elements:**
- **PLL**: Tracks grid voltage phase and frequency
- **Inverse Droop Controllers**: `pdroop_ctl` and `qdroop_ctl` for active/reactive power control
- **DQ0 to ABC Transformation**: Converts control signals to three-phase references

**Configuration Example:**
```yaml
components:
  slave_inv:
    cls: SlaveInverter
    pll:
      kP: 10
      kI: 200
    pdroop:
      gain: 40000.0
    qdroop:
      gain: 1000.0
```

Sources: [openmodelica_microgrid_gym/net/components.py:93-119]()

### MasterInverter

The `MasterInverter` acts as a voltage-forming inverter that establishes grid frequency and voltage. It uses droop control to share power with other inverters and includes a Direct Digital Synthesizer (DDS) for frequency control.

**Control Elements:**
- **Droop Controllers**: `pdroop_ctl` and `qdroop_ctl` for frequency and voltage droop
- **DDS**: Generates phase reference for voltage formation
- **Power Calculations**: Computes instantaneous active and reactive power

**Output Variables:**
- `i_ref`: Current reference in ABC frame
- `v_ref`: Voltage reference in ABC frame  
- `phase`: Current phase angle

Sources: [openmodelica_microgrid_gym/net/components.py:121-159]()

### MasterInverter_dq0

Variant of `MasterInverter` that returns observations in the DQ0 reference frame instead of ABC. Useful for controllers that work directly in the rotating reference frame.

Sources: [openmodelica_microgrid_gym/net/components.py:161-171]()

### MasterInverterCurrentSourcing

Specialized inverter that sources current at a fixed nominal frequency without droop control. Simpler than the full `MasterInverter` but still includes DDS for phase generation.

Sources: [openmodelica_microgrid_gym/net/components.py:173-190]()

## Load Component

The `Load` class represents electrical loads in the microgrid. It's a simple component that primarily measures current flow.

**Typical Usage:**
```yaml
components:
  load1:
    cls: Load
    id: rl1
    out:
      i: [.inductor1.i, .inductor2.i, .inductor3.i]
```

Sources: [openmodelica_microgrid_gym/net/components.py:192-200]()

## Component Configuration System

Components are typically configured through YAML files that specify the component class, parameters, and variable mappings.

**Configuration Structure:**

```mermaid
graph LR
    YAMLFile["YAML Configuration<br/>net.yaml"]
    YAMLFile --> NetworkParams["Network Parameters<br/>v_nom, freq_nom, ts"]
    YAMLFile --> ComponentsSection["components: section"]
    
    ComponentsSection --> ComponentDef["Component Definition"]
    ComponentDef --> ClassSpec["cls: ComponentClass"]
    ComponentDef --> InputVars["in: {...}"]
    ComponentDef --> OutputVars["out: {...}"]
    ComponentDef --> Parameters["Component Parameters"]
    
    Network["Network.load()"] --> YAMLFile
    Network --> ComponentInstances["Component Instances"]
```

**Variable Mapping System:**
- **Input Variables (`in`)**: Map FMU outputs to component attributes
- **Output Variables (`out`)**: Map component attributes to FMU inputs
- **Variable Names**: Use dot notation (e.g., `lc1.capacitor1.v`) to reference FMU variables

Sources: [openmodelica_microgrid_gym/net/base.py:188-244](), [net/net_singleinverter.yaml:1-24]()

## Component Lifecycle

Components follow a specific lifecycle during simulation:

1. **Initialization**: Created from YAML configuration via `Network.load()`
2. **Reset**: `reset()` called at episode start
3. **Simulation Loop**:
   - `fill_tmpl()`: Populate attributes from FMU state
   - `calculate()`: Compute additional outputs
   - `normalize()`: Normalize for RL agent
   - `params()`: Provide model parameters
4. **Risk Assessment**: `risk()` monitors safety constraints

**Component Integration Flow:**

```mermaid
sequenceDiagram
    participant Network as "Network"
    participant Component as "Component"
    participant FMU as "OpenModelica FMU"
    participant Agent as "RL Agent"
    
    Network->>Component: "fill_tmpl(state)"
    Component->>Component: "calculate()"
    Component->>Component: "normalize()"
    Component->>FMU: "params(actions)"
    Component->>Agent: "augmented_state"
    Agent->>Component: "control_actions"
    Component->>Network: "risk()"
```

Sources: [openmodelica_microgrid_gym/net/base.py:120-161]()

## Noise and Uncertainty Modeling

Components support noise injection for realistic simulation of measurement uncertainty:

**Noise Configuration:**
```yaml
components:
  inv1:
    cls: Inverter
    i_noise:
      fun:
        normal: {scale: 0.1}
      clip: {a_min: -1.0, a_max: 1.0}
    v_noise:
      fun:
        uniform: {low: -0.05, high: 0.05}
```

The noise system uses numpy random functions and supports clipping to prevent unrealistic values.

Sources: [openmodelica_microgrid_gym/net/components.py:46-58]()

---

# Page: Network Definition

# Network Definition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/omg.util.randproc.rst](docs/api/omg.util.randproc.rst)
- [docs/api/omg.util.rst](docs/api/omg.util.rst)
- [examples/network_callbacks.py](examples/network_callbacks.py)
- [examples/stocastic_load.py](examples/stocastic_load.py)
- [net/net.yaml](net/net.yaml)
- [net/net_singleinverter.yaml](net/net_singleinverter.yaml)
- [openmodelica_microgrid_gym/aux_ctl/base.py](openmodelica_microgrid_gym/aux_ctl/base.py)
- [openmodelica_microgrid_gym/net/base.py](openmodelica_microgrid_gym/net/base.py)
- [openmodelica_microgrid_gym/net/components.py](openmodelica_microgrid_gym/net/components.py)
- [openmodelica_microgrid_gym/util/randproc.py](openmodelica_microgrid_gym/util/randproc.py)
- [openmodelica_microgrid_gym/util/transforms.py](openmodelica_microgrid_gym/util/transforms.py)

</details>



This page explains how to define microgrid network topologies using YAML configuration files. The configuration system provides a declarative approach to specify network components, their parameters, and the connections between them and the simulation environment.

For information about the specific component types and their parameters, see [Component Types](#3.1). For details about the Network class implementation and augmentation process, see [Network API](#9.2).

## YAML Configuration Structure

Network topologies are defined using YAML files that specify both network-level parameters and individual component configurations. The configuration file structure follows a two-level hierarchy:

```mermaid
graph TB
    YAML["YAML Configuration File"]
    NetParams["Network Parameters"]
    Components["components"]
    
    YAML --> NetParams
    YAML --> Components
    
    NetParams --> ts["ts: sampling time"]
    NetParams --> v_nom["v_nom: nominal voltage"]
    NetParams --> freq_nom["freq_nom: nominal frequency"]
    
    Components --> CompKey1["component_key_1"]
    Components --> CompKey2["component_key_2"]
    Components --> CompKeyN["component_key_N"]
    
    CompKey1 --> cls1["cls: component class"]
    CompKey1 --> params1["component parameters"]
    CompKey1 --> in1["in: input mappings"]
    CompKey1 --> out1["out: output mappings"]
```

**Sources:** [net/net.yaml:1-51](), [openmodelica_microgrid_gym/net/base.py:188-244]()

## Network Parameters

The top-level network parameters define the simulation environment settings:

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `ts` | float | Sampling time step in seconds | `0.5e-4` |
| `v_nom` | string/float | Nominal voltage (supports expressions) | `230*sqrt(2)` |
| `freq_nom` | float | Nominal frequency in Hz | `50` |

The `v_nom` parameter supports mathematical expressions using the `numexpr` library, allowing for convenient specification of RMS values.

**Sources:** [net/net.yaml:1-3](), [openmodelica_microgrid_gym/net/base.py:171-174]()

## Component Definition Format

Each component in the `components` section follows this structure:

```yaml
component_key:
  cls: ComponentClassName
  id: component_identifier
  in:
    attribute_name: [variable_list]
  out:
    attribute_name: [variable_list]
  # Additional component-specific parameters
```

### Component Class Mapping

The configuration system dynamically imports component classes from the components module:

```mermaid
graph LR
    YAMLCls["YAML cls field"]
    ImportPath["import_module"]
    ComponentsModule["openmodelica_microgrid_gym.net.components"]
    ClassObj["Component Class Object"]
    
    YAMLCls --> ImportPath
    ImportPath --> ComponentsModule
    ComponentsModule --> ClassObj
    
    ClassObj --> MasterInverter["MasterInverter"]
    ClassObj --> SlaveInverter["SlaveInverter"]
    ClassObj --> Load["Load"]
```

**Sources:** [openmodelica_microgrid_gym/net/base.py:226-229](), [openmodelica_microgrid_gym/net/components.py:13-200]()

### Variable Mapping System

The `in` and `out` sections define how component attributes map to simulation variables:

```mermaid
graph TB
    Component["Component Instance"]
    InVars["in_vars"]
    OutVars["out_vars"]
    
    Component --> InVars
    Component --> OutVars
    
    InVars --> u["u: control inputs"]
    OutVars --> v["v: voltage measurements"]
    OutVars --> i["i: current measurements"]
    
    u --> FMUInputs["FMU Input Variables"]
    v --> FMUOutputs["FMU Output Variables"]
    i --> FMUOutputs2["FMU Output Variables"]
    
    FMUInputs --> i1p1["i1p1, i1p2, i1p3"]
    FMUOutputs --> lcv["lc1.capacitor1.v, lc1.capacitor2.v, lc1.capacitor3.v"]
    FMUOutputs2 --> lci["lc1.inductor1.i, lc1.inductor2.i, lc1.inductor3.i"]
```

**Sources:** [net/net.yaml:25-29](), [openmodelica_microgrid_gym/net/base.py:49-66]()

## Configuration Examples

### Multi-Inverter Network

The standard configuration includes a master inverter, slave inverter, and load:

```yaml
components:
  inv1:
    id: inverter1
    cls: MasterInverter
    in:
      u: [i1p1, i1p2, i1p3]
    out:
      v: [lc1.capacitor1.v, lc1.capacitor2.v, lc1.capacitor3.v]
      i: [lc1.inductor1.i, lc1.inductor2.i, lc1.inductor3.i]
  
  inv2:
    id: inverter2
    cls: SlaveInverter
    in:
      u: [i2p1, i2p2, i2p3]
    out:
      v: [lcl1.capacitor1.v, lcl1.capacitor2.v, lcl1.capacitor3.v]
      i: [lcl1.inductor1.i, lcl1.inductor2.i, lcl1.inductor3.i]
  
  load:
    id: rl1
    cls: Load
    out:
      i: [.inductor1.i, .inductor2.i, .inductor3.i]
      R: [.resistor1.R, .resistor2.R, .resistor3.R]
```

### Single Inverter Network

A simplified configuration with only one inverter:

```yaml
components:
  inv1:
    cls: MasterInverter
    id: inverter1
    in:
      u: [i1p1, i1p2, i1p3]
    out:
      v: [lc1.capacitor1.v, lc1.capacitor2.v, lc1.capacitor3.v]
      i: [lc1.inductor1.i, lc1.inductor2.i, lc1.inductor3.i]
  
  load:
    id: rl1
    cls: Load
    out:
      i: [.inductor1.i, .inductor2.i, .inductor3.i]
```

**Sources:** [net/net.yaml:5-50](), [net/net_singleinverter.yaml:5-24]()

## Variable Naming Conventions

### Absolute vs Relative Naming

Variable names can be specified in two formats:

- **Absolute names**: Full path from FMU root (e.g., `lc1.capacitor1.v`)
- **Relative names**: Prefixed with dot, resolved using component ID (e.g., `.inductor1.i` becomes `rl1.inductor1.i`)

```mermaid
graph TB
    VarName["Variable Name"]
    AbsCheck{{"Starts with '.'"}}
    Absolute["Absolute Path"]
    Relative["Relative Path"]
    ComponentID["Component ID"]
    FinalPath["Final Variable Path"]
    
    VarName --> AbsCheck
    AbsCheck -->|No| Absolute
    AbsCheck -->|Yes| Relative
    Relative --> ComponentID
    ComponentID --> FinalPath
    Absolute --> FinalPath
```

**Sources:** [openmodelica_microgrid_gym/net/base.py:86-95](), [net/net.yaml:48]()

## Component-Specific Parameters

Components can include additional parameters beyond the standard `cls`, `in`, and `out` fields:

### Noise Configuration

Inverters support noise injection for voltage and current measurements:

```yaml
inv1:
  cls: MasterInverter
  v_noise:
    fun:
      normal:
        loc: 0
        scale: 0.001
  i_noise:
    fun:
      normal:
        loc: 0
        scale: 0.001
    clip:
      a_min: -1
      a_max: 1
```

### Control Parameters

Components can specify control-related parameters:

```yaml
inv2:
  cls: SlaveInverter
  pll:
    kP: 10
    kI: 200
  pdroop:
    gain: 40000.0
  qdroop:
    gain: 1000.0
```

**Sources:** [net/net.yaml:12-24](), [openmodelica_microgrid_gym/net/components.py:14-41]()

## Loading and Validation

### Loading Process

The network configuration is loaded using the `Network.load()` class method:

```mermaid
sequenceDiagram
    participant Client
    participant Network
    participant YAML
    participant Components
    
    Client->>Network: Network.load('net.yaml')
    Network->>YAML: yaml.safe_load()
    YAML-->>Network: configuration data
    Network->>Network: _validate_load_data()
    Network->>Components: import component classes
    Components-->>Network: component class objects
    Network->>Network: instantiate components
    Network-->>Client: Network instance
```

### Validation Rules

The configuration system validates that:

1. All component inputs are disjoint (no shared input variables)
2. Component classes exist in the components module
3. Required fields are present in each component definition

**Sources:** [openmodelica_microgrid_gym/net/base.py:176-187](), [openmodelica_microgrid_gym/net/base.py:217-244]()

## Integration with Simulation Environment

Network configurations are typically loaded and passed to the simulation environment:

```python
net = Network.load('net.yaml')
env = gym.make('ModelicaEnv-v1', net=net, model_path='grid.fmu')
```

The network object provides the bridge between the YAML configuration and the running simulation, handling variable mapping, component instantiation, and state augmentation.

**Sources:** [examples/network_callbacks.py:29](), [examples/stocastic_load.py:14]()

---

# Page: Control Systems

# Control Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/single_inverter_current_control_safe_opt.py](examples/single_inverter_current_control_safe_opt.py)
- [examples/single_inverter_voltage_current_control_safe_opt.py](examples/single_inverter_voltage_current_control_safe_opt.py)
- [examples/two_inverter_droop_safe_opt.py](examples/two_inverter_droop_safe_opt.py)
- [examples/two_inverter_static_droop_control.py](examples/two_inverter_static_droop_control.py)

</details>



This document covers the control system framework used in the OpenModelica Microgrid Gym. The control systems implement various inverter control strategies including PI controllers, droop controllers, and phase-locked loops (PLLs), along with safe optimization algorithms for automatic parameter tuning.

For information about the network components that these controllers operate on, see [Network Configuration](#3). For details about the simulation environment integration, see [ModelicaEnv Simulation Environment](#2.1).

## Control System Architecture

The control system framework is built around a hierarchical architecture that separates controller implementations from optimization algorithms. Controllers are defined as standalone components that can be used with different agents and optimization strategies.

### Controller Hierarchy

```mermaid
graph TD
    Controller["Controller Base"] --> PIController["PI Controller"]
    Controller --> DroopController["Droop Controller"]
    Controller --> PLLController["PLL Controller"]
    
    PIController --> MultiPhaseDQ0PIPIController["MultiPhaseDQ0PIPIController"]
    PIController --> MultiPhaseDQCurrentSourcingController["MultiPhaseDQCurrentSourcingController"]
    PIController --> MultiPhaseDQCurrentController["MultiPhaseDQCurrentController"]
    
    DroopController --> DroopParams["DroopParams"]
    DroopController --> InverseDroopParams["InverseDroopParams"]
    
    PLLController --> PLLParams["PLLParams"]
    
    subgraph "Parameter Management"
        PI_params["PI_params"]
        MutableFloat["MutableFloat"]
        StaticFloat["Static Values"]
    end
    
    PI_params --> MultiPhaseDQ0PIPIController
    PI_params --> MultiPhaseDQCurrentSourcingController
    PI_params --> MultiPhaseDQCurrentController
    
    MutableFloat --> PI_params
    StaticFloat --> PI_params
    
    DroopParams --> MultiPhaseDQ0PIPIController
    InverseDroopParams --> MultiPhaseDQCurrentController
    PLLParams --> MultiPhaseDQCurrentController
```

Sources: [examples/single_inverter_current_control_safe_opt.py:18-19](), [examples/single_inverter_voltage_current_control_safe_opt.py:19](), [examples/two_inverter_static_droop_control.py:17-18]()

### Control System Data Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent (SafeOptAgent/StaticControlAgent)"
    participant Controller as "Controller Implementation"
    participant Optimizer as "SafeOpt Algorithm"
    participant Env as "ModelicaEnv"
    participant FMU as "OpenModelica FMU"
    
    Agent->>Controller: "Initialize with parameters"
    Controller->>Controller: "Setup PI/Droop/PLL parameters"
    
    loop "Simulation Step"
        Env->>FMU: "Get measurements (i_abc, v_abc)"
        FMU->>Controller: "Sensor data"
        Controller->>Controller: "Transform abc → dq0"
        Controller->>Controller: "Calculate PI control outputs"
        Controller->>Controller: "Apply droop corrections"
        Controller->>Controller: "Transform dq0 → abc"
        Controller->>FMU: "Control signals (PWM)"
        FMU->>Env: "Updated state"
    end
    
    Env->>Agent: "Performance metrics"
    Agent->>Optimizer: "Evaluate performance"
    Optimizer->>Agent: "New parameter suggestions"
    Agent->>Controller: "Update mutable parameters"
```

Sources: [examples/single_inverter_current_control_safe_opt.py:151-168](), [examples/single_inverter_voltage_current_control_safe_opt.py:141-161]()

## Controller Types

### Voltage-Forming Controllers

The `MultiPhaseDQ0PIPIController` implements cascaded voltage and current control for grid-forming inverters. It combines voltage control, current control, and droop control in a hierarchical structure.

**Key Features:**
- Outer voltage control loop with PI controller
- Inner current control loop with PI controller  
- Active power droop control (P/f droop)
- Reactive power droop control (Q/V droop)
- Coordinate transformation between abc and dq0 reference frames

**Implementation:**
```python
# Voltage control PI parameters
voltage_dqp_iparams = PI_params(kP=0.025, kI=60, limits=(-i_lim, i_lim))
# Current control PI parameters  
current_dqp_iparams = PI_params(kP=0.012, kI=90, limits=(-1, 1))
# Droop parameters
droop_param = DroopParams(DroopGain, 0.005, freq_nom)
qdroop_param = DroopParams(QDroopGain, 0.002, v_nom)

# Controller instantiation
ctrl = MultiPhaseDQ0PIPIController(voltage_dqp_iparams, current_dqp_iparams, 
                                   droop_param, qdroop_param, ts_sim=delta_t)
```

Sources: [examples/single_inverter_voltage_current_control_safe_opt.py:127-144](), [examples/two_inverter_static_droop_control.py:55-64]()

### Current-Sourcing Controllers

The `MultiPhaseDQCurrentSourcingController` implements current control for grid-following inverters that track current references.

**Key Features:**
- Direct current control with PI controller
- Current limiting and saturation handling
- Reference tracking in dq0 coordinates

**Implementation:**
```python
# Current control PI parameters
current_dqp_iparams = PI_params(kP=5e-3, kI=115, limits=(-1, 1))

# Controller instantiation
ctrl = MultiPhaseDQCurrentSourcingController(current_dqp_iparams, ts_sim=net.ts, 
                                            f_nom=net.freq_nom, ts_ctrl=1e-4)
```

Sources: [examples/single_inverter_current_control_safe_opt.py:139-153]()

### Grid-Following Controllers

The `MultiPhaseDQCurrentController` implements current control with phase-locked loop (PLL) for grid-following inverters.

**Key Features:**
- PLL for grid synchronization
- Current control with PI controller
- Inverse droop control for load sharing
- Frequency and voltage tracking

**Implementation:**
```python
# Current control and PLL parameters
current_dqp_iparams = PI_params(kP=0.005, kI=200, limits=(-1, 1))
pll_params = PLLParams(kP=10, kI=200, limits=None, f_nom=freq_nom)
droop_param = InverseDroopParams(DroopGain, delta_t, freq_nom, tau_filt=0.04)

# Controller instantiation
ctrl = MultiPhaseDQCurrentController(current_dqp_iparams, pll_params, i_lim,
                                    droop_param, qdroop_param, ts_sim=delta_t)
```

Sources: [examples/two_inverter_static_droop_control.py:69-78](), [examples/two_inverter_droop_safe_opt.py:157-164]()

## Parameter Management

### Mutable Parameters

The framework uses `MutableFloat` objects to enable parameter optimization while maintaining type safety and bounds checking.

```mermaid
graph TD
    MutableFloat["MutableFloat"] --> PI_params["PI_params"]
    MutableFloat --> DroopParams["DroopParams"]
    MutableFloat --> PLLParams["PLLParams"]
    
    PI_params --> kP["kP: Proportional Gain"]
    PI_params --> kI["kI: Integral Gain"]
    PI_params --> limits["limits: Output Limits"]
    
    DroopParams --> droop_gain["Droop Gain"]
    DroopParams --> tau_filt["tau_filt: Filter Time"]
    DroopParams --> nom_value["Nominal Value"]
    
    PLLParams --> pll_kP["PLL kP"]
    PLLParams --> pll_kI["PLL kI"]
    PLLParams --> f_nom["f_nom: Nominal Frequency"]
    
    subgraph "Optimization"
        SafeOptAgent["SafeOptAgent"]
        bounds["Parameter Bounds"]
        kernel["GP Kernel"]
    end
    
    SafeOptAgent --> MutableFloat
    bounds --> SafeOptAgent
    kernel --> SafeOptAgent
```

Sources: [examples/single_inverter_current_control_safe_opt.py:136-149](), [examples/single_inverter_voltage_current_control_safe_opt.py:124-125]()

### Parameter Configuration Examples

**Single Parameter Optimization:**
```python
# Optimize only proportional gain
mutable_params = dict(currentP=MutableFloat(5e-3))
current_dqp_iparams = PI_params(kP=mutable_params['currentP'], kI=115, limits=(-1, 1))
```

**Multi-Parameter Optimization:**
```python
# Optimize current and voltage controller gains
mutable_params = dict(currentP=MutableFloat(10e-3), currentI=MutableFloat(10),
                      voltageP=MutableFloat(25e-3), voltageI=MutableFloat(60))
```

Sources: [examples/single_inverter_current_control_safe_opt.py:136-149](), [examples/single_inverter_voltage_current_control_safe_opt.py:124-125]()

## Safe Optimization Framework

### SafeOpt Algorithm Integration

The `SafeOptAgent` implements safe Bayesian optimization using Gaussian processes to tune controller parameters while maintaining safety constraints.

```mermaid
graph TD
    SafeOptAgent["SafeOptAgent"] --> GPRegressor["Gaussian Process"]
    SafeOptAgent --> SafetyConstraints["Safety Constraints"]
    SafeOptAgent --> MutableParams["Mutable Parameters"]
    
    GPRegressor --> Kernel["Matern32 Kernel"]
    GPRegressor --> Hyperparams["Hyperparameters"]
    
    SafetyConstraints --> bounds["Parameter Bounds"]
    SafetyConstraints --> safe_threshold["Safe Threshold"]
    SafetyConstraints --> j_min["Minimum Performance"]
    
    MutableParams --> Controllers["Controller Parameters"]
    
    subgraph "Optimization Loop"
        EvaluateParams["Evaluate Parameters"]
        UpdateGP["Update GP Model"]
        SelectNext["Select Next Parameters"]
        CheckSafety["Check Safety Constraints"]
    end
    
    EvaluateParams --> UpdateGP
    UpdateGP --> SelectNext
    SelectNext --> CheckSafety
    CheckSafety --> EvaluateParams
    
    Controllers --> EvaluateParams
    GPRegressor --> SelectNext
    SafetyConstraints --> CheckSafety
```

Sources: [examples/single_inverter_current_control_safe_opt.py:88-128](), [examples/single_inverter_voltage_current_control_safe_opt.py:89-119]()

### Optimization Configuration

**Gaussian Process Setup:**
```python
# GP kernel configuration
kernel = GPy.kern.Matern32(input_dim=len(bounds), variance=prior_var, 
                          lengthscale=lengthscale, ARD=True)

# SafeOpt parameters
agent = SafeOptAgent(mutable_params, abort_reward, j_min, kernel,
                     dict(bounds=bounds, noise_var=noise_var, prior_mean=prior_mean,
                          safe_threshold=safe_threshold, explore_threshold=explore_threshold),
                     [ctrl], obs_template, history=FullHistory())
```

**Safety Constraints:**
- `bounds`: Parameter bounds defining feasible region
- `safe_threshold`: Minimum acceptable performance relative to initial performance
- `j_min`: Absolute minimum performance threshold
- `abort_reward`: Penalty for constraint violations

Sources: [examples/single_inverter_current_control_safe_opt.py:160-168](), [examples/two_inverter_droop_safe_opt.py:171-185]()

### Reward Functions

Custom reward functions evaluate controller performance and implement barrier functions for safety constraints.

**Current Control Reward:**
```python
def rew_fun(self, cols: List[str], data: np.ndarray, risk) -> float:
    # Calculate control error using mean-root-error metric
    error = (np.sum((np.abs((ISPabc_master - Iabc_master)) / i_lim) ** 0.5, axis=0) \
             + -np.sum(mu * np.log(1 - np.maximum(np.abs(Iabc_master) - i_nom, 0) / (i_lim - i_nom)), axis=0)) \
             / max_episode_steps
    return -error.squeeze()
```

**Voltage Control Reward:**
```python
def rew_fun(self, cols: List[str], data: np.ndarray, risk) -> float:
    # Combined current and voltage control error
    error = np.sum((np.abs((isp_abc_master - iabc_master)) / i_lim) ** 0.5, axis=0) \
            + -np.sum(mu * np.log(1 - np.maximum(np.abs(iabc_master) - i_nom, 0) / (i_lim - i_nom)), axis=0) \
            + np.sum((np.abs((vsp_abc_master - vabc_master)) / net.v_nom) ** 0.5, axis=0)
    return -error.squeeze()
```

Sources: [examples/single_inverter_current_control_safe_opt.py:54-84](), [examples/single_inverter_voltage_current_control_safe_opt.py:51-85]()

## Integration with Simulation Environment

### Agent-Controller Interface

Controllers are integrated with the simulation environment through agent classes that manage the control loop execution.

**StaticControlAgent:**
- Executes controllers with fixed parameters
- Used for validation and baseline comparison
- No parameter optimization

**SafeOptAgent:**
- Executes controllers with adaptive parameters
- Implements SafeOpt optimization algorithm
- Maintains safety constraints during optimization

```python
# Static control agent
agent = StaticControlAgent(ctrl, obs_template)

# Safe optimization agent
agent = SafeOptAgent(mutable_params, abort_reward, j_min, kernel,
                     safeopt_params, ctrl, obs_template, history=FullHistory())
```

Sources: [examples/two_inverter_static_droop_control.py:81-85](), [examples/single_inverter_current_control_safe_opt.py:160-168]()

### Observation Templates

Observation templates define which measurements from the FMU are provided to each controller.

```python
# Single inverter observation template
obs_template = dict(master=[[f'lc1.inductor{k}.i' for k in '123'],
                            [f'lc1.capacitor{k}.v' for k in '123']])

# Multi-inverter observation template  
obs_template = {'master': [[f'lc1.inductor{k}.i' for k in '123'],
                           [f'lc1.capacitor{k}.v' for k in '123']],
                'slave': [[f'lcl1.inductor{k}.i' for k in '123'],
                          [f'lcl1.capacitor{k}.v' for k in '123'],
                          np.zeros(3)]}
```

Sources: [examples/single_inverter_voltage_current_control_safe_opt.py:157-159](), [examples/two_inverter_static_droop_control.py:81-85]()

---

# Page: Controller Types

# Controller Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/network_callbacks.py](examples/network_callbacks.py)
- [examples/single_inverter_current_control_safe_opt.py](examples/single_inverter_current_control_safe_opt.py)
- [examples/single_inverter_voltage_current_control_safe_opt.py](examples/single_inverter_voltage_current_control_safe_opt.py)
- [examples/two_inverter_droop_safe_opt.py](examples/two_inverter_droop_safe_opt.py)
- [examples/two_inverter_static_droop_control.py](examples/two_inverter_static_droop_control.py)
- [net/net_singleinverter.yaml](net/net_singleinverter.yaml)
- [openmodelica_microgrid_gym/aux_ctl/base.py](openmodelica_microgrid_gym/aux_ctl/base.py)
- [openmodelica_microgrid_gym/net/base.py](openmodelica_microgrid_gym/net/base.py)
- [openmodelica_microgrid_gym/net/components.py](openmodelica_microgrid_gym/net/components.py)

</details>



This document describes the available controller implementations in the OpenModelica Microgrid Gym framework. These controllers provide the control logic for inverters in microgrid simulations, including current control, voltage control, droop control, and synchronization mechanisms.

For information about network components and their configuration, see [Component Types](#3.1). For details on optimization algorithms that tune controller parameters, see [SafeOpt Optimization](#4.2).

## Overview

The framework provides several controller types that implement different control strategies for power electronic inverters. Controllers are organized into hierarchical structures supporting both inner current control loops and outer voltage/power control loops.

## Controller Architecture

```mermaid
graph TB
    subgraph "Current Controllers"
        CurrentSrc["MultiPhaseDQCurrentSourcingController"]
        CurrentCtrl["MultiPhaseDQCurrentController"]
    end
    
    subgraph "Voltage Controllers"
        PIPI["MultiPhaseDQ0PIPIController"]
    end
    
    subgraph "Synchronization"
        PLL["PLL"]
        DDS["DDS"]
    end
    
    subgraph "Droop Control"
        Droop["DroopController"]
        InvDroop["InverseDroopController"]
    end
    
    subgraph "Parameter Structures"
        PIParams["PI_params"]
        DroopParams["DroopParams"]
        InvDroopParams["InverseDroopParams"]
        PLLParams["PLLParams"]
    end
    
    CurrentSrc --> PIParams
    CurrentCtrl --> PIParams
    CurrentCtrl --> PLLParams
    CurrentCtrl --> InvDroopParams
    
    PIPI --> PIParams
    PIPI --> DroopParams
    PIPI --> DDS
    
    PLL --> PLLParams
    
    Droop --> DroopParams
    InvDroop --> InvDroopParams
```

**Controller Type Hierarchy**

Sources: [openmodelica_microgrid_gym/aux_ctl/base.py:10-137](), [examples/single_inverter_current_control_safe_opt.py:18-19](), [examples/single_inverter_voltage_current_control_safe_opt.py:19-20](), [examples/two_inverter_static_droop_control.py:17-18]()

## Current Controllers

### MultiPhaseDQCurrentSourcingController

The `MultiPhaseDQCurrentSourcingController` implements current sourcing control in the dq0 reference frame. It is used for inverters that regulate current output rather than voltage.

| Parameter | Type | Description |
|-----------|------|-------------|
| `current_dqp_iparams` | `PI_params` | PI controller parameters for current control |
| `ts_sim` | `float` | Simulation time step |
| `f_nom` | `float` | Nominal frequency |
| `ts_ctrl` | `float` | Control time step |
| `name` | `str` | Controller identifier |

```python
# Example usage
current_dqp_iparams = PI_params(kP=5e-3, kI=115, limits=(-1, 1))
ctrl = MultiPhaseDQCurrentSourcingController(
    current_dqp_iparams, 
    ts_sim=net.ts, 
    f_nom=net.freq_nom,
    ts_ctrl=1e-4, 
    name='master'
)
```

Sources: [examples/single_inverter_current_control_safe_opt.py:152-153](), [openmodelica_microgrid_gym/aux_ctl/pi_controllers.py]()

### MultiPhaseDQCurrentController

The `MultiPhaseDQCurrentController` implements current control with PLL synchronization and inverse droop control. It is typically used for slave inverters in multi-inverter systems.

| Parameter | Type | Description |
|-----------|------|-------------|
| `current_dqp_iparams` | `PI_params` | Current PI controller parameters |
| `pll_params` | `PLLParams` | PLL parameters for synchronization |
| `i_lim` | `float` | Current limit |
| `droop_param` | `InverseDroopParams` | Active power droop parameters |
| `qdroop_param` | `InverseDroopParams` | Reactive power droop parameters |

Sources: [examples/two_inverter_static_droop_control.py:77-78](), [examples/two_inverter_droop_safe_opt.py:163-164]()

## Voltage Controllers

### MultiPhaseDQ0PIPIController

The `MultiPhaseDQ0PIPIController` implements cascaded voltage-current control with droop characteristics. It provides both voltage regulation and current limiting in a hierarchical control structure.

```mermaid
graph LR
    subgraph "Outer Loop"
        VRef["Voltage Reference"] --> VPI["Voltage PI Controller"]
    end
    
    subgraph "Inner Loop"
        VPI --> IRef["Current Reference"]
        IRef --> IPI["Current PI Controller"]
    end
    
    subgraph "Droop Control"
        Power["Measured Power"] --> PDroop["P-Droop Controller"]
        Reactive["Measured Reactive Power"] --> QDroop["Q-Droop Controller"]
        PDroop --> FreqRef["Frequency Reference"]
        QDroop --> VoltRef["Voltage Reference"]
    end
    
    subgraph "Synchronization"
        FreqRef --> DDS["Direct Digital Synthesizer"]
        DDS --> Phase["Phase Angle"]
    end
    
    Phase --> VPI
    Phase --> IPI
```

**Cascaded PI-PI Control Architecture**

| Parameter | Type | Description |
|-----------|------|-------------|
| `voltage_dqp_iparams` | `PI_params` | Voltage PI controller parameters |
| `current_dqp_iparams` | `PI_params` | Current PI controller parameters |
| `droop_param` | `DroopParams` | Active power droop parameters |
| `qdroop_param` | `DroopParams` | Reactive power droop parameters |

```python
# Example configuration
voltage_dqp_iparams = PI_params(kP=0.025, kI=60, limits=(-i_lim, i_lim))
current_dqp_iparams = PI_params(kP=0.012, kI=90, limits=(-1, 1))
droop_param = DroopParams(40000.0, 0.005, freq_nom)
qdroop_param = DroopParams(1000.0, 0.002, v_nom)

ctrl = MultiPhaseDQ0PIPIController(
    voltage_dqp_iparams, 
    current_dqp_iparams, 
    droop_param, 
    qdroop_param,
    ts_sim=delta_t, 
    ts_ctrl=2*delta_t, 
    name='master'
)
```

Sources: [examples/single_inverter_voltage_current_control_safe_opt.py:141-143](), [examples/two_inverter_static_droop_control.py:63-64]()

## Droop Controllers

### DroopController and InverseDroopController

Droop controllers implement load sharing between multiple inverters by adjusting frequency and voltage based on measured power.

```mermaid
graph TD
    subgraph "Master Inverter (Direct Droop)"
        MeasP["Measured Active Power"] --> PDroop["P-Droop Controller"]
        MeasQ["Measured Reactive Power"] --> QDroop["Q-Droop Controller"]
        PDroop --> FreqDrop["Frequency Drop"]
        QDroop --> VoltDrop["Voltage Drop"]
    end
    
    subgraph "Slave Inverter (Inverse Droop)"
        FreqMeas["Measured Frequency"] --> InvPDroop["Inverse P-Droop"]
        VoltMeas["Measured Voltage"] --> InvQDroop["Inverse Q-Droop"]
        InvPDroop --> PRef["Active Power Reference"]
        InvQDroop --> QRef["Reactive Power Reference"]
    end
    
    FreqDrop -.-> FreqMeas
    VoltDrop -.-> VoltMeas
```

**Direct and Inverse Droop Control Relationships**

### DroopParams

| Parameter | Type | Description |
|-----------|------|-------------|
| `gain` | `float` | Droop gain (W/Hz for P-droop, VAR/V for Q-droop) |
| `tau` | `float` | Filter time constant |
| `nom_value` | `float` | Nominal value (frequency or voltage) |

### InverseDroopParams

| Parameter | Type | Description |
|-----------|------|-------------|
| `gain` | `float` | Inverse droop gain |
| `tau` | `float` | Simulation time step |
| `nom_value` | `float` | Nominal value |
| `tau_filt` | `float` | Filter time constant |

Sources: [examples/two_inverter_static_droop_control.py:59-61](), [examples/two_inverter_droop_safe_opt.py:136-143](), [openmodelica_microgrid_gym/net/components.py:102-105]()

## Synchronization Controllers

### Phase-Locked Loop (PLL)

The PLL tracks the phase angle of three-phase voltages for grid synchronization.

```mermaid
graph LR
    subgraph "PLL Implementation"
        Vabc["V_abc Input"] --> AlphaBeta["abc to αβ Transform"]
        AlphaBeta --> PhaseComp["Phase Comparator"]
        PhaseComp --> PICtrl["PI Controller"]
        PICtrl --> FreqOut["Frequency Output"]
        FreqOut --> DDS["Internal DDS"]
        DDS --> PhaseOut["Phase Output"]
        PhaseOut --> CosSin["cos/sin Generation"]
        CosSin --> PhaseComp
    end
```

**PLL Control Loop Structure**

### PLLParams

| Parameter | Type | Description |
|-----------|------|-------------|
| `kP` | `float` | Proportional gain |
| `kI` | `float` | Integral gain |
| `limits` | `tuple` | Output limits |
| `f_nom` | `float` | Nominal frequency |
| `theta_0` | `float` | Initial phase angle |

Sources: [openmodelica_microgrid_gym/aux_ctl/base.py:81-137](), [examples/two_inverter_static_droop_control.py:71-72]()

### Direct Digital Synthesizer (DDS)

The DDS generates phase angles at specified frequencies for voltage forming inverters.

```python
# DDS usage in MasterInverter
self.dds = DDS(self.net.ts)
freq = self.pdroop_ctl.step(instPow)
self.phase = self.dds.step(freq)
```

Sources: [openmodelica_microgrid_gym/aux_ctl/base.py:10-49](), [openmodelica_microgrid_gym/net/components.py:130-131]()

## Parameter Structures

### PI_params

The `PI_params` structure defines PI controller parameters used throughout the control system.

| Parameter | Type | Description |
|-----------|------|-------------|
| `kP` | `float` or `MutableFloat` | Proportional gain |
| `kI` | `float` or `MutableFloat` | Integral gain |
| `limits` | `tuple` | Output saturation limits |

```python
# Mutable parameters for optimization
mutable_params = dict(currentP=MutableFloat(40e-3), currentI=MutableFloat(10))
current_dqp_iparams = PI_params(
    kP=mutable_params['currentP'], 
    kI=mutable_params['currentI'], 
    limits=(-1, 1)
)
```

Sources: [examples/single_inverter_current_control_safe_opt.py:139-149](), [examples/single_inverter_voltage_current_control_safe_opt.py:124-129]()

## Controller Integration with Components

Controllers are integrated with network components through the component system:

```mermaid
graph TB
    subgraph "Component Layer"
        MasterInv["MasterInverter"]
        SlaveInv["SlaveInverter"]
        MasterCS["MasterInverterCurrentSourcing"]
    end
    
    subgraph "Controller Layer"
        PIPI["MultiPhaseDQ0PIPIController"]
        Current["MultiPhaseDQCurrentController"]
        CurrentSrc["MultiPhaseDQCurrentSourcingController"]
    end
    
    subgraph "Control Elements"
        PDroop["P-Droop"]
        QDroop["Q-Droop"]
        PLL["PLL"]
        DDS["DDS"]
        PI["PI Controllers"]
    end
    
    MasterInv --> PIPI
    SlaveInv --> Current
    MasterCS --> CurrentSrc
    
    PIPI --> PDroop
    PIPI --> QDroop
    PIPI --> DDS
    PIPI --> PI
    
    Current --> PLL
    Current --> PI
    CurrentSrc --> PI
```

**Controller-Component Integration Architecture**

The controllers are instantiated and configured through the agent system and passed to the simulation environment where they interact with the FMU-based physical models.

Sources: [openmodelica_microgrid_gym/net/components.py:13-200](), [examples/two_inverter_static_droop_control.py:81-87](), [examples/single_inverter_current_control_safe_opt.py:164-168]()

---

# Page: SafeOpt Optimization

# SafeOpt Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/single_inverter_current_control_safe_opt.py](examples/single_inverter_current_control_safe_opt.py)
- [examples/single_inverter_voltage_current_control_safe_opt.py](examples/single_inverter_voltage_current_control_safe_opt.py)
- [examples/two_inverter_droop_safe_opt.py](examples/two_inverter_droop_safe_opt.py)
- [examples/two_inverter_static_droop_control.py](examples/two_inverter_static_droop_control.py)
- [experiments/testing_framework_control/metrics.py](experiments/testing_framework_control/metrics.py)
- [experiments/testing_framework_control/tf_innerlevel_idq.py](experiments/testing_framework_control/tf_innerlevel_idq.py)
- [experiments/testing_framework_control/tf_innerlevel_vdq.py](experiments/testing_framework_control/tf_innerlevel_vdq.py)
- [experiments/testing_framework_control/tf_primarylevel_vdq_slavefreq.py](experiments/testing_framework_control/tf_primarylevel_vdq_slavefreq.py)

</details>



SafeOpt (Safe Bayesian Optimization) is a key optimization algorithm integrated into the OpenModelica Microgrid Gym for safe parameter tuning of control systems. This document covers the SafeOpt implementation, configuration, and usage patterns for optimizing controller parameters while maintaining safety constraints.

For basic agent framework concepts, see [Agent Framework](#2.2). For controller implementation details, see [Controller Types](#4.1).

## Overview

SafeOpt enables safe optimization of controller parameters using Gaussian Processes (GP) to model the performance landscape while ensuring that the system never enters unsafe operating regions. The implementation is primarily built around the `SafeOptAgent` class and integrates seamlessly with the gym environment framework.

**SafeOpt Workflow**

```mermaid
graph TB
    subgraph "Initialization"
        A[Initialize SafeOptAgent] --> B[Configure GP Kernel]
        B --> C[Set Parameter Bounds]
        C --> D[Define Safety Constraints]
    end
    
    subgraph "Optimization Loop"
        D --> E[Propose Parameter Values]
        E --> F[Update MutableFloat Parameters]
        F --> G[Run Simulation Episode]
        G --> H[Evaluate Reward Function]
        H --> I[Update GP Model]
        I --> J{Safety Check}
        J -->|Safe| K[Accept Parameters]
        J -->|Unsafe| L[Reject Parameters]
        K --> M{Converged?}
        L --> M
        M -->|No| E
        M -->|Yes| N[Return Optimal Parameters]
    end
```

Sources: [examples/single_inverter_current_control_safe_opt.py:156-168](), [examples/single_inverter_voltage_current_control_safe_opt.py:150-161]()

## SafeOpt Agent Architecture

The `SafeOptAgent` serves as the primary interface between the SafeOpt algorithm and the microgrid simulation environment. It manages parameter optimization, safety constraints, and performance evaluation.

**SafeOpt Integration Architecture**

```mermaid
graph TB
    subgraph "SafeOpt Core Components"
        A[SafeOptAgent] --> B[MutableFloat Parameters]
        A --> C[GPy Kernel]
        A --> D[Safety Constraints]
        A --> E[Reward Function]
    end
    
    subgraph "Environment Integration"
        A --> F[Controller Updates]
        F --> G[MultiPhaseDQCurrentSourcingController]
        F --> H[MultiPhaseDQ0PIPIController]
        F --> I[MultiPhaseDQCurrentController]
        
        G --> J[ModelicaEnv]
        H --> J
        I --> J
        
        J --> K[FMU Simulation]
        K --> L[Observation Data]
        L --> E
    end
    
    subgraph "Performance Monitoring"
        E --> M[Barrier Functions]
        E --> N[Control Error Metrics]
        E --> O[Safety Violations]
        
        M --> P[Performance Score]
        N --> P
        O --> P
        
        P --> A
    end
```

Sources: [examples/single_inverter_current_control_safe_opt.py:160-168](), [examples/two_inverter_droop_safe_opt.py:171-185]()

## Key Components

### SafeOptAgent Class

The `SafeOptAgent` is instantiated with the following key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `mutable_params` | `Dict[str, MutableFloat]` | Parameters to optimize |
| `abort_reward` | `float` | Penalty for unsafe operation |
| `j_min` | `float` | Minimum allowed performance |
| `kernel` | `GPy.kern` | Gaussian Process kernel |
| `gp_params` | `dict` | GP configuration parameters |
| `ctrls` | `List[Controller]` | Controller instances |
| `obs_template` | `dict` | Observation mapping template |

Sources: [examples/single_inverter_current_control_safe_opt.py:160-168](), [examples/single_inverter_voltage_current_control_safe_opt.py:150-161]()

### MutableFloat Parameters

`MutableFloat` objects represent parameters that can be modified during optimization:

```python
# Example from current control optimization
mutable_params = dict(
    currentP=MutableFloat(5e-3),  # Proportional gain
    currentI=MutableFloat(115)    # Integral gain
)
```

**Parameter Types by Application:**

| Application | Parameters | Bounds Example |
|-------------|------------|----------------|
| Current Control | `currentP`, `currentI` | `[(0.0, 0.03), (0, 300)]` |
| Voltage Control | `voltageP`, `voltageI`, `currentP`, `currentI` | `[(0.0, 0.03), (0, 300), (0.0, 0.03), (0, 300)]` |
| Droop Control | `pDroop_master`, `pDroop_slave`, `qDroop_master`, `qDroop_slave` | `[(0, 100000), (0, 100000), (0, 3000), (0, 100)]` |

Sources: [examples/single_inverter_current_control_safe_opt.py:136-149](), [examples/single_inverter_voltage_current_control_safe_opt.py:124-125](), [examples/two_inverter_droop_safe_opt.py:130-131]()

### Gaussian Process Configuration

The GP kernel configuration controls the optimization behavior:

```python
kernel = GPy.kern.Matern32(
    input_dim=len(bounds),
    variance=prior_var,
    lengthscale=lengthscale,
    ARD=True
)
```

**GP Parameters:**

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `prior_var` | Prior variance of GP | `0.1` - `2.0` |
| `noise_var` | Measurement noise variance | `0.001` - `0.001**2` |
| `lengthscale` | Parameter variation scale | Controller-specific |
| `safe_threshold` | Safety threshold factor | `0.0` - `0.5` |
| `explore_threshold` | Exploration threshold | `0.0` - `2.0` |

Sources: [examples/single_inverter_current_control_safe_opt.py:90-127](), [examples/single_inverter_voltage_current_control_safe_opt.py:90-119]()

## Reward Functions and Safety

SafeOpt uses reward functions to evaluate controller performance while enforcing safety constraints through barrier functions.

**Reward Function Structure**

```mermaid
graph TB
    A[Observation Data] --> B[Extract Measurements]
    B --> C[Extract Set Points]
    B --> D[Transform Coordinates]
    
    C --> E[Calculate Control Error]
    D --> E
    
    E --> F[Mean Root Error MRE]
    F --> G[Normalized Error]
    
    A --> H[Check Current Limits]
    H --> I[Barrier Function]
    I --> J[Safety Penalty]
    
    G --> K[Combine Errors]
    J --> K
    
    K --> L[Negative Reward]
```

**Common Reward Function Components:**

1. **Control Error (MRE)**: `np.sum((np.abs((setpoint - measurement)) / limit) ** 0.5)`
2. **Barrier Function**: `-np.sum(mu * np.log(1 - np.maximum(np.abs(current) - i_nom, 0) / (i_lim - i_nom)))`
3. **Normalization**: Errors normalized by episode length

Sources: [examples/single_inverter_current_control_safe_opt.py:54-83](), [examples/single_inverter_voltage_current_control_safe_opt.py:51-84]()

## Usage Patterns

### 1D Parameter Optimization

For optimizing a single parameter (e.g., proportional gain):

```python
# Configuration
mutable_params = dict(currentP=MutableFloat(5e-3))
bounds = [(0.00, 0.03)]
lengthscale = [.01]
```

### 2D Parameter Optimization

For optimizing multiple parameters simultaneously:

```python
# Configuration  
mutable_params = dict(
    currentP=MutableFloat(40e-3),
    currentI=MutableFloat(10)
)
bounds = [(0.0, 0.07), (0, 300)]
lengthscale = [.02, 50.]
```

### Multi-Inverter Optimization

For droop control in multi-inverter systems:

```python
# Configuration
mutable_params = dict(
    pDroop_master=MutableFloat(30000.0),
    pDroop_slave=MutableFloat(30000.0),
    qDroop_master=MutableFloat(QDroopGain),
    qDroop_slave=MutableFloat(10)
)
```

Sources: [examples/single_inverter_current_control_safe_opt.py:133-149](), [examples/two_inverter_droop_safe_opt.py:129-143]()

## Execution Flow

**SafeOpt Execution Process**

```mermaid
graph TB
    subgraph "Setup Phase"
        A[Load Network Configuration] --> B[Initialize Controllers]
        B --> C[Create MutableFloat Parameters]
        C --> D[Configure GP Kernel]
        D --> E[Create SafeOptAgent]
        E --> F[Create ModelicaEnv]
    end
    
    subgraph "Optimization Phase"
        F --> G[Runner.run num_episodes]
        G --> H[Episode Loop]
        H --> I[Agent.reset]
        I --> J[Update Controller Parameters]
        J --> K[Environment.reset]
        K --> L[Step Loop]
        L --> M[Controller.step]
        M --> N[FMU.step]
        N --> O[Collect Observations]
        O --> P[Reward Function]
        P --> Q{Episode Complete?}
        Q -->|No| L
        Q -->|Yes| R[Update GP Model]
        R --> S{Optimization Complete?}
        S -->|No| H
        S -->|Yes| T[Return Best Parameters]
    end
```

Sources: [examples/single_inverter_current_control_safe_opt.py:206-218](), [examples/two_inverter_droop_safe_opt.py:293-307]()

## Safety Mechanisms

SafeOpt implements several safety mechanisms:

### 1. Parameter Bounds
Hard constraints on parameter values:
```python
bounds = [(0.0, 0.03), (0, 300)]  # [min, max] for each parameter
```

### 2. Performance Thresholds
- `safe_threshold`: Minimum acceptable performance relative to initial performance
- `j_min`: Absolute minimum performance threshold

### 3. Barrier Functions
Logarithmic penalties for constraint violations:
```python
barrier_penalty = -mu * np.log(1 - np.maximum(np.abs(current) - i_nom, 0) / (i_lim - i_nom))
```

### 4. Abort Conditions
Immediate termination for unsafe operation:
```python
abort_reward = 10 * j_min  # Large negative reward for unsafe states
```

Sources: [examples/single_inverter_current_control_safe_opt.py:109-124](), [examples/single_inverter_voltage_current_control_safe_opt.py:105-116]()

## Results and Analysis

SafeOpt provides comprehensive optimization results including:

- **Parameter History**: `agent.history.df` containing all tried parameters and their performance
- **Best Parameters**: Retrieved via `np.argmax(agent.history.df['J'])`
- **Convergence Plots**: Generated automatically showing parameter space exploration
- **Performance Metrics**: Stored in CSV format for analysis

The optimization results can be visualized and analyzed using the built-in plotting capabilities and saved to specified directories for further analysis.

Sources: [examples/single_inverter_current_control_safe_opt.py:213-217](), [examples/single_inverter_voltage_current_control_safe_opt.py:234-238]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/single_inverter_current_control_safe_opt.py](examples/single_inverter_current_control_safe_opt.py)
- [examples/single_inverter_voltage_current_control_safe_opt.py](examples/single_inverter_voltage_current_control_safe_opt.py)
- [examples/two_inverter_droop_safe_opt.py](examples/two_inverter_droop_safe_opt.py)
- [examples/two_inverter_static_droop_control.py](examples/two_inverter_static_droop_control.py)

</details>



This document provides practical examples and tutorials for using the OpenModelica Microgrid Gym framework. The examples demonstrate common use cases including single and multi-inverter control, SafeOpt parameter optimization, and advanced scenarios with dynamic loads.

For detailed information about the underlying components, see [Core Components](#2). For controller implementation details, see [Control Systems](#4). For network configuration specifics, see [Network Configuration](#3).

## Overview and Common Patterns

All examples in the repository follow a consistent pattern involving four main components: network configuration, controller setup, agent definition, and environment creation. The examples are located in the `examples/` directory and demonstrate progressively complex scenarios.

### Example Workflow Structure

```mermaid
graph TD
    Start["Example Script Start"] --> Config["Network Configuration"]
    Config --> Controllers["Controller Setup"]
    Controllers --> Agent["Agent Definition"]
    Agent --> Environment["Environment Creation"]
    Environment --> Runner["Runner Execution"]
    Runner --> Results["Results & Visualization"]
    
    Config --> NetLoad["Network.load()"]
    Controllers --> PIParams["PI_params"]
    Controllers --> DroopParams["DroopParams"]
    Controllers --> MultiPhaseControllers["MultiPhase*Controller"]
    Agent --> StaticAgent["StaticControlAgent"]
    Agent --> SafeOptAgent["SafeOptAgent"]
    Environment --> GymMake["gym.make()"]
    Runner --> RunnerRun["runner.run()"]
    
    style NetLoad fill:#f9f9f9
    style PIParams fill:#f9f9f9
    style DroopParams fill:#f9f9f9
    style MultiPhaseControllers fill:#f9f9f9
    style StaticAgent fill:#f9f9f9
    style SafeOptAgent fill:#f9f9f9
    style GymMake fill:#f9f9f9
    style RunnerRun fill:#f9f9f9
```

Sources: [examples/single_inverter_current_control_safe_opt.py:1-250](), [examples/single_inverter_voltage_current_control_safe_opt.py:1-248](), [examples/two_inverter_static_droop_control.py:1-108](), [examples/two_inverter_droop_safe_opt.py:1-307]()

### Key Code Entities and Their Roles

```mermaid
graph LR
    subgraph "Network Layer"
        Network["Network.load()"]
        NetFile["YAML Config Files"]
        Network --> NetFile
    end
    
    subgraph "Controller Layer"
        PIParams["PI_params"]
        DroopParams["DroopParams"]
        MultiPhaseDQ["MultiPhaseDQ*Controller"]
        PLLParams["PLLParams"]
        
        PIParams --> MultiPhaseDQ
        DroopParams --> MultiPhaseDQ
        PLLParams --> MultiPhaseDQ
    end
    
    subgraph "Agent Layer"
        StaticAgent["StaticControlAgent"]
        SafeOptAgent["SafeOptAgent"]
        MutableFloat["MutableFloat"]
        
        MutableFloat --> SafeOptAgent
    end
    
    subgraph "Environment Layer"
        GymMake["gym.make()"]
        ModelicaEnv["ModelicaEnv_test-v1"]
        PlotTmpl["PlotTmpl"]
        
        GymMake --> ModelicaEnv
        PlotTmpl --> ModelicaEnv
    end
    
    subgraph "Execution Layer"
        Runner["Runner"]
        FullHistory["FullHistory"]
        
        Runner --> FullHistory
    end
    
    Network --> StaticAgent
    Network --> SafeOptAgent
    MultiPhaseDQ --> StaticAgent
    MultiPhaseDQ --> SafeOptAgent
    StaticAgent --> Runner
    SafeOptAgent --> Runner
    ModelicaEnv --> Runner
```

Sources: [examples/single_inverter_current_control_safe_opt.py:15-21](), [examples/single_inverter_voltage_current_control_safe_opt.py:15-22](), [examples/two_inverter_static_droop_control.py:15-19](), [examples/two_inverter_droop_safe_opt.py:15-24]()

## Single Inverter Examples

### Current Control with SafeOpt

The `single_inverter_current_control_safe_opt.py` example demonstrates optimization of PI controller parameters for a current-controlled inverter using SafeOpt algorithm.

| Component | Class/Function | Purpose |
|-----------|---------------|---------|
| Network | `Network.load('../net/net_single-inv-curr.yaml')` | Load single inverter network configuration |
| Controller | `MultiPhaseDQCurrentSourcingController` | Current sourcing control with PI parameters |
| Optimization | `SafeOptAgent` | Safe Bayesian optimization of controller gains |
| Reward | `Reward.rew_fun()` | Mean-root-error with barrier function |

The example supports three optimization modes controlled by the `adjust` parameter:
- `'Kp'`: Optimize only proportional gain (1D optimization)
- `'Ki'`: Optimize only integral gain (1D optimization)  
- `'Kpi'`: Optimize both gains simultaneously (2D optimization)

Key configuration parameters:
- `max_episode_steps = 600`: Simulation steps per episode
- `num_episodes = 10`: Number of SafeOpt iterations
- `i_ref = [15, 0, 0]`: Current reference in dq0 coordinates

Sources: [examples/single_inverter_current_control_safe_opt.py:23-42](), [examples/single_inverter_current_control_safe_opt.py:130-169]()

### Voltage-Current Cascaded Control

The `single_inverter_voltage_current_control_safe_opt.py` example shows cascaded PI-PI voltage and current control optimization.

```mermaid
graph TB
    subgraph "Control Structure"
        VoltagePI["Voltage PI Controller"]
        CurrentPI["Current PI Controller"]
        DroopCtrl["Droop Controller"]
        
        VoltagePI --> CurrentPI
        DroopCtrl --> VoltagePI
    end
    
    subgraph "Optimization Parameters"
        MutableParams["mutable_params"]
        CurrentP["currentP: MutableFloat"]
        CurrentI["currentI: MutableFloat"] 
        VoltageP["voltageP: MutableFloat"]
        VoltageI["voltageI: MutableFloat"]
        
        MutableParams --> CurrentP
        MutableParams --> CurrentI
        MutableParams --> VoltageP
        MutableParams --> VoltageI
    end
    
    subgraph "Controller Implementation"
        MultiPhaseDQ0["MultiPhaseDQ0PIPIController"]
        VoltagePIParams["voltage_dqp_iparams"]
        CurrentPIParams["current_dqp_iparams"]
        
        VoltagePIParams --> MultiPhaseDQ0
        CurrentPIParams --> MultiPhaseDQ0
    end
    
    CurrentP --> CurrentPIParams
    CurrentI --> CurrentPIParams
    VoltageP --> VoltagePIParams
    VoltageI --> VoltagePIParams
```

Sources: [examples/single_inverter_voltage_current_control_safe_opt.py:124-143]()

## Multi-Inverter Examples

### Static Droop Control

The `two_inverter_static_droop_control.py` example demonstrates parallel operation of two inverters with complementary control strategies.

| Inverter | Controller Type | Role | Key Parameters |
|----------|----------------|------|----------------|
| Master | `MultiPhaseDQ0PIPIController` | Voltage forming | Voltage PI + Current PI + Droop |
| Slave | `MultiPhaseDQCurrentController` | Current sourcing | Current PI + PLL + Inverse Droop |

The example includes a dynamic load step function that doubles the load resistance after 0.2 seconds:

```python
def load_step(t, gain):
    return 1 * gain if t < .2 else 2 * gain
```

Sources: [examples/two_inverter_static_droop_control.py:38-47](), [examples/two_inverter_static_droop_control.py:49-85]()

### Droop Parameter Optimization

The `two_inverter_droop_safe_opt.py` example optimizes droop controller parameters for both inverters using SafeOpt.

```mermaid
graph TB
    subgraph "Optimization Parameters"
        MutableParams["mutable_params"]
        PDroopMaster["pDroop_master: MutableFloat"]
        PDroopSlave["pDroop_slave: MutableFloat"]
        QDroopMaster["qDroop_master: MutableFloat"]
        QDroopSlave["qDroop_slave: MutableFloat"]
        
        MutableParams --> PDroopMaster
        MutableParams --> PDroopSlave
        MutableParams --> QDroopMaster
        MutableParams --> QDroopSlave
    end
    
    subgraph "Master Controller"
        DroopParamMaster["DroopParams"]
        QDroopParamMaster["DroopParams"]
        MultiPhaseDQ0Master["MultiPhaseDQ0PIPIController"]
        
        PDroopMaster --> DroopParamMaster
        QDroopMaster --> QDroopParamMaster
        DroopParamMaster --> MultiPhaseDQ0Master
        QDroopParamMaster --> MultiPhaseDQ0Master
    end
    
    subgraph "Slave Controller"
        InverseDroopParam["InverseDroopParams"]
        InverseQDroopParam["InverseDroopParams"]
        MultiPhaseDQSlave["MultiPhaseDQCurrentController"]
        
        PDroopSlave --> InverseDroopParam
        QDroopSlave --> InverseQDroopParam
        InverseDroopParam --> MultiPhaseDQSlave
        InverseQDroopParam --> MultiPhaseDQSlave
    end
```

Sources: [examples/two_inverter_droop_safe_opt.py:130-143](), [examples/two_inverter_droop_safe_opt.py:145-164]()

## SafeOpt Optimization Framework

### Common SafeOpt Configuration Pattern

All SafeOpt examples follow a consistent configuration pattern with these key components:

| Parameter | Purpose | Typical Values |
|-----------|---------|---------------|
| `bounds` | Parameter search space | Controller-specific ranges |
| `kernel` | Gaussian Process kernel | `GPy.kern.Matern32` |
| `safe_threshold` | Safety constraint factor | 0.0 to 1.0 |
| `explore_threshold` | Exploration stopping criterion | 0.0 |
| `abort_reward` | Penalty for constraint violation | Negative multiple of `j_min` |

### Reward Function Structure

```mermaid
graph TB
    subgraph "Reward Function Components"
        RewardClass["Reward Class"]
        SetIdx["set_idx()"]
        RewFun["rew_fun()"]
        
        RewardClass --> SetIdx
        RewardClass --> RewFun
    end
    
    subgraph "Error Calculation"
        ControlError["Control Error"]
        MRE["Mean Root Error"]
        BarrierFunction["Barrier Function"]
        
        ControlError --> MRE
        ControlError --> BarrierFunction
    end
    
    subgraph "Measurements"
        Observations["observations"]
        Setpoints["setpoints"]
        Limits["current/voltage limits"]
        
        Observations --> ControlError
        Setpoints --> ControlError
        Limits --> BarrierFunction
    end
    
    RewFun --> ControlError
    MRE --> NegativeReward["Negative Reward"]
    BarrierFunction --> NegativeReward
```

Sources: [examples/single_inverter_current_control_safe_opt.py:44-84](), [examples/single_inverter_voltage_current_control_safe_opt.py:40-84]()

### Gaussian Process Configuration

The examples use `GPy.kern.Matern32` kernels with automatic relevance determination (ARD):

```python
kernel = GPy.kern.Matern32(input_dim=len(bounds), variance=prior_var, 
                          lengthscale=lengthscale, ARD=True)
```

Parameter bounds and lengthscales are controller-specific:
- Current control: `Kp` bounds `(0.00, 0.03)`, `Ki` bounds `(0, 300)`
- Voltage control: Similar ranges for both voltage and current PI parameters
- Droop control: Power droop `(0, 100000)`, reactive droop `(0, 3000)`

Sources: [examples/single_inverter_current_control_safe_opt.py:95-127](), [examples/two_inverter_droop_safe_opt.py:103-124]()

## Visualization and Results

### Plot Configuration

All examples use `PlotTmpl` for customized visualization:

```python
PlotTmpl([f'lc1.inductor{i}.i' for i in '123'], callback=xylables)
```

Common plot types include:
- **Inductor currents**: Three-phase currents through LC filter inductors
- **Capacitor voltages**: Three-phase voltages across LC filter capacitors  
- **Power measurements**: Instantaneous power for each inverter
- **Frequency**: Grid frequency from PLL measurements

### Result Storage and Analysis

SafeOpt examples save results using `FullHistory`:

```python
agent.history.df.to_csv(save_folder + '/result.csv')
```

Results include:
- Parameter values for each iteration
- Performance metric `J` values
- Best parameter set identification
- Convergence plots and performance visualization

Sources: [examples/single_inverter_voltage_current_control_safe_opt.py:175-213](), [examples/two_inverter_droop_safe_opt.py:200-252]()

## Advanced Topics

### Dynamic Load Modeling

Examples include time-varying load functions using `functools.partial`:

```python
model_params={'rl1.resistor1.R': partial(load_step, gain=20)}
```

Load step functions simulate realistic disturbances:
- Load doubling at specific times
- Resistance and inductance variations
- Coordinated multi-phase load changes

### Parameter Bounds and Safety

Safety constraints prevent parameter values that could:
- Violate current limits (`i_lim`)
- Cause system instability
- Exceed hardware capabilities

The barrier function implementation uses logarithmic penalties:

```python
barrier = -np.sum(mu * np.log(1 - np.maximum(np.abs(current) - i_nom, 0) / (i_lim - i_nom)))
```

Sources: [examples/single_inverter_current_control_safe_opt.py:79-81](), [examples/two_inverter_static_droop_control.py:94-100]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_env.py](examples/basic_env.py)
- [examples/basic_env_norm.py](examples/basic_env_norm.py)
- [examples/plotting.py](examples/plotting.py)
- [examples/simple_agent.py](examples/simple_agent.py)
- [omg_grid/grid.mo](omg_grid/grid.mo)
- [omg_grid/grid.network.fmu](omg_grid/grid.network.fmu)
- [omg_grid/grid.network_singleInverter.fmu](omg_grid/grid.network_singleInverter.fmu)
- [tests/test_main.hd5](tests/test_main.hd5)
- [tests/test_main2.hd5](tests/test_main2.hd5)
- [tests/test_main3.hd5](tests/test_main3.hd5)
- [tests/test_main4.hd5](tests/test_main4.hd5)
- [tests/test_modelica.py](tests/test_modelica.py)
- [tests/test_runner.py](tests/test_runner.py)

</details>



This page provides practical examples and step-by-step instructions for getting started with the OpenModelica Microgrid Gym framework. It covers basic environment creation, interaction patterns, and simple agent implementations. For more complex scenarios involving multiple inverters or advanced control strategies, see [Advanced Scenarios](#5.3). For detailed parameter optimization examples, see [Control Optimization Examples](#5.2).

## Environment Creation and Basic Interaction

The foundation of using OpenModelica Microgrid Gym is creating and interacting with a `ModelicaEnv` environment. The framework follows the OpenAI Gym interface, making it familiar to users of reinforcement learning libraries.

### Creating a Basic Environment

The simplest way to create an environment is using the `gym.make()` function with the appropriate environment ID:

```mermaid
graph LR
    gymMake["gym.make()"] --> ModelicaEnv["ModelicaEnv"]
    ModelicaEnv --> FMU["FMU File<br/>(grid.network.fmu)"]
    ModelicaEnv --> NetConfig["Network Config<br/>(net.yaml)"]
    ModelicaEnv --> PyFMI["PyFMI_Wrapper"]
    PyFMI --> Simulation["FMU Simulation"]
```

**Environment Creation Flow**

The environment requires two essential components:
- **FMU Model**: Compiled OpenModelica model containing the physical microgrid simulation
- **Network Configuration**: YAML file defining component parameters and connections

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `env_id` | Environment identifier | `'openmodelica_microgrid_gym:ModelicaEnv-v1'` |
| `model_path` | Path to FMU file | `'omg_grid/grid.network.fmu'` |
| `net` | Network configuration | `'net/net.yaml'` |
| `max_episode_steps` | Episode length limit | `1000` or `None` |

Sources: [examples/basic_env.py:3-7](), [tests/test_modelica.py:13-16]()

### Basic Environment Interaction Pattern

Once created, environments follow the standard gym interaction loop:

```mermaid
sequenceDiagram
    participant User
    participant ModelicaEnv
    participant PyFMI_Wrapper
    participant FMU
    
    User->>ModelicaEnv: "reset()"
    ModelicaEnv->>PyFMI_Wrapper: "reset()"
    PyFMI_Wrapper->>FMU: "fmi2_reset()"
    FMU-->>User: "initial_observation"
    
    loop Simulation Steps
        User->>ModelicaEnv: "step(action)"
        ModelicaEnv->>PyFMI_Wrapper: "do_step()"
        PyFMI_Wrapper->>FMU: "fmi2_do_step()"
        FMU-->>User: "obs, reward, done, info"
    end
    
    User->>ModelicaEnv: "close()"
```

**Basic Interaction Sequence**

The core methods for environment interaction are:

| Method | Returns | Purpose |
|--------|---------|---------|
| `reset()` | `observation` | Initialize episode, return initial state |
| `step(action)` | `obs, reward, done, info` | Execute one simulation step |
| `render()` | `None` | Display/update visualization |
| `close()` | `None` | Clean up resources |

Sources: [examples/basic_env.py:9-13](), [tests/test_modelica.py:36-51]()

## Agent-Based Control

For systematic control strategies, the framework provides an `Agent` interface and `Runner` class to orchestrate simulations.

### Simple Agent Implementation

```mermaid
classDiagram
    class Agent {
        <<abstract>>
        +act(obs: pd.Series) np.ndarray
        +reset()
    }
    
    class RndAgent {
        +act(obs: pd.Series) np.ndarray
    }
    
    class StaticControlAgent {
        +controllers: List
        +act(obs: pd.Series) np.ndarray
    }
    
    Agent <|-- RndAgent
    Agent <|-- StaticControlAgent
    
    class Runner {
        +agent: Agent
        +env: ModelicaEnv
        +run(episodes: int)
    }
    
    Runner --> Agent
    Runner --> ModelicaEnv
```

**Agent Class Hierarchy**

A minimal agent implementation requires only the `act()` method:

| Component | Responsibility | Input | Output |
|-----------|---------------|-------|--------|
| `Agent.act()` | Generate control actions | `pd.Series` (observations) | `np.ndarray` (actions) |
| `Runner.run()` | Execute episodes | `int` (episode count) | Simulation results |

Sources: [examples/simple_agent.py:8-10](), [tests/test_runner.py:169-171]()

### Using the Runner Class

The `Runner` class provides a high-level interface for executing simulation episodes:

```mermaid
graph TD
    Runner["Runner(agent, env)"] --> RunMethod["run(episodes)"]
    RunMethod --> EpisodeLoop["Episode Loop"]
    EpisodeLoop --> EnvReset["env.reset()"]
    EnvReset --> StepLoop["Simulation Steps"]
    StepLoop --> AgentAct["agent.act(obs)"]
    AgentAct --> EnvStep["env.step(action)"]
    EnvStep --> CheckDone{"done?"}
    CheckDone -->|No| StepLoop
    CheckDone -->|Yes| EpisodeLoop
    EpisodeLoop --> HistoryData["env.history.df"]
```

**Runner Execution Flow**

The `Runner` handles the complete simulation workflow, including episode management and data collection.

Sources: [examples/simple_agent.py:19-21](), [tests/test_runner.py:123-124]()

## Environment Variants and Configuration

### Environment Types

The framework provides several pre-configured environment variants:

| Environment ID | Purpose | Key Features |
|----------------|---------|--------------|
| `ModelicaEnv-v1` | Standard environment | Full feature set, configurable visualization |
| `ModelicaEnv_test-v1` | Testing environment | Simplified setup, faster execution |

### Normalization Options

Environment observations can be automatically normalized:

```mermaid
graph LR
    RawObs["Raw Observations"] --> NormCheck{"is_normalized=True?"}
    NormCheck -->|Yes| NormObs["Normalized Observations<br/>[-1, 1] range"]
    NormCheck -->|No| RawObs2["Raw Observations<br/>Physical units"]
```

**Observation Normalization Flow**

Sources: [examples/basic_env_norm.py:4-5](), [tests/test_modelica.py:22-25]()

## Visualization and Data Access

### Real-time Visualization

The environment supports real-time plotting during simulation:

```mermaid
graph TD
    VizMode["viz_mode parameter"] --> Options["Visualization Options"]
    Options --> None1["None: No visualization"]
    Options --> Episode["'episode': Plot at episode end"]
    Options --> Step["'step': Real-time plotting"]
    
    PlotTmpl["PlotTmpl objects"] --> VizCols["viz_cols parameter"]
    VizCols --> CustomPlots["Custom plot configurations"]
```

**Visualization Configuration**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `viz_mode` | `str` | Controls when plots are displayed |
| `viz_cols` | `List[PlotTmpl]` | Defines custom plot configurations |
| `PlotTmpl` | `class` | Template for individual plot specifications |

Sources: [examples/plotting.py:13-30]()

### Data Collection

Simulation data is automatically collected in the environment's history:

| Attribute | Type | Content |
|-----------|------|---------|
| `env.history.df` | `pd.DataFrame` | Complete simulation time series |
| `env.model.obs` | `np.ndarray` | Current observation vector |
| `env.action_space` | `gym.Space` | Valid action range/structure |
| `env.observation_space` | `gym.Space` | Observation vector structure |

Sources: [tests/test_runner.py:125-130](), [tests/test_modelica.py:61-66]()

## Common Usage Patterns

### Pattern 1: Random Action Exploration

```mermaid
sequenceDiagram
    participant Script
    participant Env as "ModelicaEnv"
    
    Script->>Env: "gym.make(...)"
    Script->>Env: "reset()"
    
    loop 1000 steps
        Script->>Env: "action_space.sample()"
        Script->>Env: "step(random_action)"
        Script->>Env: "render()"
    end
    
    Script->>Env: "close()"
```

### Pattern 2: Agent-Driven Simulation

```mermaid
sequenceDiagram
    participant Script
    participant Agent
    participant Runner
    participant Env as "ModelicaEnv"
    
    Script->>Agent: "RndAgent()"
    Script->>Runner: "Runner(agent, env)"
    Script->>Runner: "run(episodes=1)"
    
    Runner->>Env: "reset()"
    loop Episode steps
        Runner->>Agent: "act(observation)"
        Agent-->>Runner: "action"
        Runner->>Env: "step(action)"
    end
```

### Pattern 3: Data Analysis Workflow

```mermaid
graph LR
    Simulation["Run Simulation"] --> History["env.history.df"]
    History --> Analysis["Data Analysis"]
    Analysis --> Plotting["Custom Plotting"]
    Analysis --> Export["Export Results"]
    
    History --> Columns["Available Columns:<br/>• lc1.capacitor1.v<br/>• lc1.inductor1.i<br/>• inverter1.phase.0<br/>• master.freq"]
```

Sources: [examples/basic_env.py:9-13](), [examples/simple_agent.py:14-21](), [tests/test_runner.py:125-130]()

---

# Page: Control Optimization Examples

# Control Optimization Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/single_inverter_current_control_safe_opt.py](examples/single_inverter_current_control_safe_opt.py)
- [examples/single_inverter_voltage_current_control_safe_opt.py](examples/single_inverter_voltage_current_control_safe_opt.py)
- [examples/two_inverter_droop_safe_opt.py](examples/two_inverter_droop_safe_opt.py)
- [examples/two_inverter_static_droop_control.py](examples/two_inverter_static_droop_control.py)
- [experiments/testing_framework_control/metrics.py](experiments/testing_framework_control/metrics.py)
- [experiments/testing_framework_control/tf_innerlevel_idq.py](experiments/testing_framework_control/tf_innerlevel_idq.py)
- [experiments/testing_framework_control/tf_innerlevel_vdq.py](experiments/testing_framework_control/tf_innerlevel_vdq.py)
- [experiments/testing_framework_control/tf_primarylevel_vdq_slavefreq.py](experiments/testing_framework_control/tf_primarylevel_vdq_slavefreq.py)

</details>



This document provides practical examples of using SafeOpt (Safe Bayesian Optimization) for controller parameter optimization in microgrid systems. These examples demonstrate how to systematically find optimal controller parameters while maintaining safety constraints during the optimization process.

For basic usage examples without optimization, see [Basic Usage](#5.1). For advanced multi-inverter scenarios, see [Advanced Scenarios](#5.3).

## SafeOpt Optimization Framework

The framework uses the `SafeOptAgent` class to perform safe Bayesian optimization of controller parameters. The optimization process employs Gaussian processes to model the performance landscape and ensures safety constraints are never violated during exploration.

```mermaid
graph TD
    SafeOptAgent["SafeOptAgent"]
    MutableFloat["MutableFloat"]
    GPyKernel["GPy.kern.Matern32"]
    PIParams["PI_params"]
    MultiPhaseDQCurrentController["MultiPhaseDQCurrentController"]
    MultiPhaseDQ0PIPIController["MultiPhaseDQ0PIPIController"]
    FullHistory["FullHistory"]
    
    SafeOptAgent --> MutableFloat
    SafeOptAgent --> GPyKernel
    SafeOptAgent --> FullHistory
    MutableFloat --> PIParams
    PIParams --> MultiPhaseDQCurrentController
    PIParams --> MultiPhaseDQ0PIPIController
    
    SafeOptAgent --> |"optimizes"| MutableFloat
    MultiPhaseDQCurrentController --> |"uses"| PIParams
    MultiPhaseDQ0PIPIController --> |"uses"| PIParams
```

**SafeOpt Agent Configuration**
The `SafeOptAgent` requires several key parameters:
- `mutable_params`: Dictionary of `MutableFloat` objects representing optimizable parameters
- `abort_reward`: Penalty value for constraint violations 
- `j_min`: Minimum acceptable performance threshold
- `kernel`: Gaussian process kernel (typically `GPy.kern.Matern32`)
- `bounds`: Parameter bounds as list of tuples
- `safe_threshold`: Safety threshold as fraction of initial performance

Sources: [examples/single_inverter_current_control_safe_opt.py:160-168](), [examples/single_inverter_voltage_current_control_safe_opt.py:150-161]()

## Controller Parameter Optimization

### Single Parameter Optimization

The simplest optimization scenario involves tuning a single controller parameter. The current control example demonstrates optimizing either the proportional gain (`Kp`) or integral gain (`Ki`) of a PI controller.

```mermaid
graph LR
    adjust["adjust='Kp'|'Ki'|'Kpi'"]
    
    subgraph "Kp Optimization"
        KpBounds["bounds=[(0.00, 0.03)]"]
        KpLength["lengthscale=[.01]"]
        KpMutable["MutableFloat(5e-3)"]
    end
    
    subgraph "Ki Optimization"  
        KiBounds["bounds=[(0, 300)]"]
        KiLength["lengthscale=[50.]"]
        KiMutable["MutableFloat(10)"]
    end
    
    subgraph "PI Controller"
        PIParams["PI_params(kP, kI, limits)"]
        MultiPhaseDQCurrentController["MultiPhaseDQCurrentController"]
    end
    
    adjust --> KpBounds
    adjust --> KiBounds
    KpMutable --> PIParams
    KiMutable --> PIParams
    PIParams --> MultiPhaseDQCurrentController
```

**Parameter Bounds and Scaling**
Different parameters require different bound ranges and length scales:
- `Kp`: Bounds `(0.00, 0.03)` with lengthscale `[.01]`
- `Ki`: Bounds `(0, 300)` with lengthscale `[50.]`

The length scales reflect the typical parameter variation ranges and help the Gaussian process model learn effectively.

Sources: [examples/single_inverter_current_control_safe_opt.py:94-107](), [examples/single_inverter_current_control_safe_opt.py:133-149]()

### Multi-Parameter Optimization

For simultaneous optimization of multiple parameters, the framework supports multi-dimensional parameter spaces. The voltage-current control example optimizes four parameters simultaneously.

```mermaid
graph TD
    subgraph "Mutable Parameters"
        currentP["currentP: MutableFloat(10e-3)"]
        currentI["currentI: MutableFloat(10)"]
        voltageP["voltageP: MutableFloat(25e-3)"]
        voltageI["voltageI: MutableFloat(60)"]
    end
    
    subgraph "PI Controllers"
        voltage_dqp_iparams["voltage_dqp_iparams"]
        current_dqp_iparams["current_dqp_iparams"]
    end
    
    subgraph "Controller"
        MultiPhaseDQ0PIPIController["MultiPhaseDQ0PIPIController"]
    end
    
    currentP --> current_dqp_iparams
    currentI --> current_dqp_iparams
    voltageP --> voltage_dqp_iparams
    voltageI --> voltage_dqp_iparams
    
    voltage_dqp_iparams --> MultiPhaseDQ0PIPIController
    current_dqp_iparams --> MultiPhaseDQ0PIPIController
```

**4D Parameter Space Configuration**
```python
bounds = [(0.0, 0.03), (0, 300), (0.0, 0.03), (0, 300)]
lengthscale = [.005, 50., .005, 50.]
```

This corresponds to `[current_Kp, current_Ki, voltage_Kp, voltage_Ki]` parameter order.

Sources: [examples/single_inverter_voltage_current_control_safe_opt.py:124-129](), [examples/single_inverter_voltage_current_control_safe_opt.py:96-99]()

## Droop Control Parameter Optimization

For multi-inverter systems, droop control parameters can be optimized to improve load sharing and system stability. The two-inverter example demonstrates optimizing both active power and reactive power droop gains.

```mermaid
graph TD
    subgraph "Master Inverter"
        pDroop_master["pDroop_master: MutableFloat(30000.0)"]
        qDroop_master["qDroop_master: MutableFloat(1000.0)"]
        DroopParams_master["DroopParams"]
        MultiPhaseDQ0PIPIController["MultiPhaseDQ0PIPIController"]
    end
    
    subgraph "Slave Inverter"
        pDroop_slave["pDroop_slave: MutableFloat(30000.0)"]
        qDroop_slave["qDroop_slave: MutableFloat(10)"]
        InverseDroopParams_slave["InverseDroopParams"]
        MultiPhaseDQCurrentController["MultiPhaseDQCurrentController"]
    end
    
    pDroop_master --> DroopParams_master
    qDroop_master --> DroopParams_master
    pDroop_slave --> InverseDroopParams_slave
    qDroop_slave --> InverseDroopParams_slave
    
    DroopParams_master --> MultiPhaseDQ0PIPIController
    InverseDroopParams_slave --> MultiPhaseDQCurrentController
```

**Droop Parameter Bounds**
```python
bounds = [(0, 100000), (0, 100000), (0, 3000), (0, 100)]
lengthscale = [10000, 10000, 300., 10.]
```

This represents `[pDroop_master, pDroop_slave, qDroop_master, qDroop_slave]` optimization space.

Sources: [examples/two_inverter_droop_safe_opt.py:129-143](), [examples/two_inverter_droop_safe_opt.py:103-104]()

## Reward Function Design

The reward function quantifies controller performance and guides the optimization process. Different control objectives require different reward formulations.

### Current Control Reward

For current control optimization, the reward function typically includes:
- Mean-root-error (MRE) between setpoint and measurement
- Logarithmic barrier function for current limit violations

```mermaid
graph TD
    subgraph "Reward Function Components"
        MRE["Mean-Root-Error (MRE)"]
        Barrier["Logarithmic Barrier"]
        ISPabc["ISPabc_master (setpoints)"]
        Iabc["Iabc_master (measurements)"]
        iLimit["i_lim (current limits)"]
    end
    
    subgraph "Calculations"
        Error["error = Σ(|ISP - I|/i_lim)^0.5"]
        Penalty["+ Σ(μ * log(1 - max(|I| - i_nom, 0)/(i_lim - i_nom)))"]
        Reward["reward = -error"]
    end
    
    ISPabc --> Error
    Iabc --> Error
    iLimit --> Error
    Iabc --> Penalty
    Error --> Reward
    Penalty --> Reward
```

The barrier function parameter `μ` (typically set to 2) controls the penalty strength for approaching current limits.

Sources: [examples/single_inverter_current_control_safe_opt.py:75-83]()

### Voltage Control Reward

For voltage control, the reward function includes both current and voltage tracking terms:

```python
error = np.sum((np.abs((isp_abc_master - iabc_master)) / i_lim) ** 0.5, axis=0) \
        + np.sum((np.abs((vsp_abc_master - vabc_master)) / net.v_nom) ** 0.5, axis=0)
```

This balances current regulation with voltage tracking performance.

Sources: [examples/single_inverter_voltage_current_control_safe_opt.py:80-82]()

## Safety Constraints and Bounds

SafeOpt ensures safety by maintaining performance above a specified threshold and preventing exploration of dangerous parameter regions.

### Safety Configuration

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `safe_threshold` | Fraction of initial performance | 0.5 |
| `j_min` | Minimum acceptable performance | -2 |
| `abort_reward` | Penalty for constraint violations | -20 |
| `explore_threshold` | Exploration limit threshold | 0 |

### Gaussian Process Kernel

The `GPy.kern.Matern32` kernel is commonly used with:
- `variance`: Prior variance (typically 2.0)
- `lengthscale`: Parameter-specific scaling
- `ARD=True`: Automatic relevance determination

```python
kernel = GPy.kern.Matern32(input_dim=len(bounds), variance=prior_var, 
                          lengthscale=lengthscale, ARD=True)
```

Sources: [examples/single_inverter_current_control_safe_opt.py:126-127](), [examples/single_inverter_voltage_current_control_safe_opt.py:118-119]()

## Results Analysis and Visualization

The optimization process generates comprehensive results including parameter trajectories, performance plots, and best parameter sets.

### Performance Tracking

The `FullHistory` class records:
- Parameter values tried during optimization
- Performance (reward) for each parameter set
- Safety constraint violations
- Gaussian process confidence intervals

### Visualization Components

```mermaid
graph LR
    subgraph "Environment Plots"
        PlotTmpl["PlotTmpl"]
        InductorCurrents["'lc1.inductor{i}.i'"]
        CapacitorVoltages["'lc1.capacitor{i}.v'"]
    end
    
    subgraph "Agent Plots"
        PerformancePlot["Performance Surface"]
        ParameterTrajectory["Parameter Trajectory"]
        ConfidenceRegion["GP Confidence Region"]
    end
    
    PlotTmpl --> InductorCurrents
    PlotTmpl --> CapacitorVoltages
    PerformancePlot --> ParameterTrajectory
    PerformancePlot --> ConfidenceRegion
```

### Results Output

The optimization concludes with:
- Best parameter set identification
- Performance improvement quantification
- Plots of best episode measurements
- SafeOpt exploration visualization

Example output:
```
Experiment finished with best set:
  Kpi = [0.0234, 156.7]
  Resulting in a performance of J = -0.342
```

Sources: [examples/single_inverter_current_control_safe_opt.py:213-249](), [examples/single_inverter_voltage_current_control_safe_opt.py:234-247]()

---

# Page: Advanced Scenarios

# Advanced Scenarios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/omg.util.randproc.rst](docs/api/omg.util.randproc.rst)
- [docs/api/omg.util.rst](docs/api/omg.util.rst)
- [examples/stocastic_load.py](examples/stocastic_load.py)
- [experiments/model_validation/env/physical_testbench.py](experiments/model_validation/env/physical_testbench.py)
- [experiments/model_validation/env/testbench_voltage_ctrl.py](experiments/model_validation/env/testbench_voltage_ctrl.py)
- [experiments/model_validation/single_inverter_current_control_safe_opt_includingTB.py](experiments/model_validation/single_inverter_current_control_safe_opt_includingTB.py)
- [experiments/model_validation/single_inverter_voltage_current_control_safe_opt_includingTB.py](experiments/model_validation/single_inverter_voltage_current_control_safe_opt_includingTB.py)
- [experiments/model_validation/single_inverter_voltage_current_control_safe_opt_includingTB_4D.py](experiments/model_validation/single_inverter_voltage_current_control_safe_opt_includingTB_4D.py)
- [net/net.yaml](net/net.yaml)
- [net/net_single-inv-Paper_Loadstep.yaml](net/net_single-inv-Paper_Loadstep.yaml)
- [net/net_single-inv-curr_Paper_SC.yaml](net/net_single-inv-curr_Paper_SC.yaml)
- [openmodelica_microgrid_gym/util/randproc.py](openmodelica_microgrid_gym/util/randproc.py)
- [openmodelica_microgrid_gym/util/transforms.py](openmodelica_microgrid_gym/util/transforms.py)

</details>



This page documents complex simulation and validation scenarios that demonstrate the full capabilities of the OpenModelica Microgrid Gym framework. These examples build upon the basic usage patterns and control optimization techniques covered in earlier sections.

For basic environment setup and simple control examples, see [Basic Usage](#5.1). For fundamental SafeOpt parameter optimization, see [Control Optimization Examples](#5.2).

## Multi-Inverter Network Configurations

The framework supports complex multi-inverter topologies with master-slave relationships and various control strategies. Network configurations are defined using YAML files that specify component relationships and parameters.

### Master-Slave Inverter Configuration

```mermaid
graph TB
    subgraph "Network Configuration"
        NetYAML["net.yaml<br/>Network Definition"]
        MasterInv["inv1: MasterInverter<br/>Voltage/Frequency Control"]
        SlaveInv["inv2: SlaveInverter<br/>Current Control with PLL"]
        Load["load: Load<br/>RL Components"]
        
        NetYAML --> MasterInv
        NetYAML --> SlaveInv
        NetYAML --> Load
    end
    
    subgraph "Physical Connections"
        LC1["lc1: LC Filter<br/>Master Inverter"]
        LCL1["lcl1: LCL Filter<br/>Slave Inverter"]
        RL1["rl1: RL Load<br/>Resistive-Inductive"]
        
        MasterInv -.-> LC1
        SlaveInv -.-> LCL1
        Load -.-> RL1
    end
    
    subgraph "Control Signals"
        MasterCtrl["Master Control<br/>v_nom, freq_nom"]
        SlaveCtrl["Slave Control<br/>PLL Synchronization"]
        
        MasterInv --> MasterCtrl
        SlaveInv --> SlaveCtrl
        MasterCtrl -.-> SlaveCtrl
    end
```

The network configuration defines component hierarchies where the `MasterInverter` establishes grid voltage and frequency references, while `SlaveInverter` components synchronize using phase-locked loops.

**Sources:** [net/net.yaml:1-50]()

### Component Signal Mapping

Multi-inverter systems require careful signal routing between components. The framework uses input/output mappings to connect FMU signals to network components.

| Component | Input Signals | Output Signals | Purpose |
|-----------|---------------|----------------|---------|
| `MasterInverter` | `[i1p1, i1p2, i1p3]` | `[lc1.capacitor*.v, lc1.inductor*.i]` | Grid-forming control |
| `SlaveInverter` | `[i2p1, i2p2, i2p3]` | `[lcl1.capacitor*.v, lcl1.inductor*.i]` | Grid-following control |
| `Load` | None | `[.inductor*.i, .resistor*.R]` | Load current and resistance |

**Sources:** [net/net.yaml:25-49]()

## Stochastic Load Modeling

Advanced scenarios incorporate stochastic processes to model realistic load variations and system uncertainties. The framework provides `RandProcess` wrapper for various stochastic process types.

### Ornstein-Uhlenbeck Process Implementation

```mermaid
graph LR
    subgraph "Stochastic Process Pipeline"
        VasicekProc["VasicekProcess<br/>Ornstein-Uhlenbeck"]
        RandProc["RandProcess<br/>Wrapper Class"]
        LoadStep["load_step()<br/>Time-varying Function"]
        
        VasicekProc --> RandProc
        RandProc --> LoadStep
    end
    
    subgraph "Process Parameters"
        Speed["speed: 100<br/>Mean Reversion Rate"]
        Vol["vol: 70<br/>Volatility"]
        Mean["mean: load<br/>Long-term Mean"]
        Bounds["bounds: (11, 45)<br/>Clipping Limits"]
        
        Speed --> VasicekProc
        Vol --> VasicekProc
        Mean --> VasicekProc
        Bounds --> RandProc
    end
    
    subgraph "Environment Integration"
        ModelParams["model_params<br/>FMU Parameters"]
        ResistorR["rl1.resistor*.R<br/>Load Resistance"]
        
        LoadStep --> ModelParams
        ModelParams --> ResistorR
    end
```

The stochastic load implementation uses `VasicekProcess` (Ornstein-Uhlenbeck) to generate time-varying load parameters with mean reversion characteristics.

**Sources:** [examples/stocastic_load.py:33-34](), [openmodelica_microgrid_gym/util/randproc.py:8-29]()

### Load Step and Reserve Mechanism

The `RandProcess` class provides a reserve mechanism for handling abrupt load changes while maintaining stochastic behavior:

```mermaid
graph TB
    subgraph "Load Step Process"
        TimeCheck["t > 0.01<br/>Load Step Trigger"]
        MeanUpdate["gen.proc.mean = load * 0.55<br/>Update Process Mean"]
        ReserveSet["gen.reserve = load * 0.55<br/>Set Reserve Value"]
        
        TimeCheck --> MeanUpdate
        MeanUpdate --> ReserveSet
    end
    
    subgraph "Sample Generation"
        SampleCall["gen.sample(t)<br/>Get Current Value"]
        ReserveCheck["reserve != None<br/>Check Reserve"]
        UseReserve["_last = reserve<br/>Use Reserved Value"]
        ProcessSample["Process Sample<br/>Normal Generation"]
        
        SampleCall --> ReserveCheck
        ReserveCheck -->|"Yes"| UseReserve
        ReserveCheck -->|"No"| ProcessSample
    end
    
    ReserveSet -.-> SampleCall
```

**Sources:** [examples/stocastic_load.py:17-29](), [openmodelica_microgrid_gym/util/randproc.py:42-53]()

## Hardware-in-the-Loop Validation

The framework supports validation of simulation results against physical hardware through SSH-based testbench integration. This enables verification of control algorithms under real-world conditions.

### Testbench Integration Architecture

```mermaid
graph TB
    subgraph "Simulation Environment"
        SafeOptAgent["SafeOptAgent<br/>Parameter Optimization"]
        ModelicaEnv["ModelicaEnv<br/>FMU Simulation"]
        MonteCarloRunner["MonteCarloRunner<br/>Statistical Validation"]
        
        SafeOptAgent --> ModelicaEnv
        ModelicaEnv --> MonteCarloRunner
    end
    
    subgraph "Hardware Testbench"
        SSHClient["paramiko.SSHClient<br/>Remote Connection"]
        TestbenchEnv["TestbenchEnv<br/>Hardware Interface"]
        FPGAController["FPGA Controller<br/>Real-time Control"]
        
        SSHClient --> TestbenchEnv
        TestbenchEnv --> FPGAController
    end
    
    subgraph "Validation Workflow"
        SimResults["Simulation Results<br/>Optimal Parameters"]
        HardwareTest["Hardware Testing<br/>Real-world Validation"]
        Comparison["Performance Comparison<br/>Sim vs Hardware"]
        
        MonteCarloRunner --> SimResults
        SimResults --> HardwareTest
        TestbenchEnv --> HardwareTest
        HardwareTest --> Comparison
    end
```

The validation workflow uses `TestbenchEnv` for hardware communication and `RunnerHardware` for executing hardware experiments with optimized parameters.

**Sources:** [experiments/model_validation/env/physical_testbench.py:9-46](), [experiments/model_validation/execution/runner_hardware.py]()

### Hardware Communication Protocol

The testbench communication uses SSH command execution with parameter passing:

```mermaid
graph LR
    subgraph "Command Generation"
        ExecScript["executable_script_name<br/>my_first_hps"]
        ParamString["Parameter String<br/>-u -n -i -f -1 -2 -E"]
        SSHCommand["SSH Command<br/>Remote Execution"]
        
        ExecScript --> ParamString
        ParamString --> SSHCommand
    end
    
    subgraph "Data Acquisition"
        SSHStdout["ssh_stdout<br/>Raw Data Stream"]
        DecodeResult["__decode_result()<br/>Data Parsing"]
        NumpyArray["numpy.ndarray<br/>Structured Data"]
        
        SSHCommand --> SSHStdout
        SSHStdout --> DecodeResult
        DecodeResult --> NumpyArray
    end
    
    subgraph "Reward Calculation"
        MeasData["Measurement Data<br/>31-channel Array"]
        RewardFunc["rew_fun()<br/>Performance Metric"]
        BarrierFunc["Barrier Function<br/>Safety Constraints"]
        
        NumpyArray --> MeasData
        MeasData --> RewardFunc
        RewardFunc --> BarrierFunc
    end
```

**Sources:** [experiments/model_validation/env/physical_testbench.py:118-126](), [experiments/model_validation/env/physical_testbench.py:48-69]()

## Monte Carlo Simulation Framework

Complex scenarios use Monte Carlo methods to evaluate system performance under parameter uncertainty. The `MonteCarloRunner` executes multiple simulation runs with randomized component parameters.

### Monte Carlo Execution Flow

```mermaid
graph TB
    subgraph "Monte Carlo Setup"
        MCRunner["MonteCarloRunner<br/>Statistical Runner"]
        PrepareFunc["prepare_mc_experiment<br/>reset_loads()"]
        NumSamples["n_mc Parameter<br/>Sample Count"]
        
        MCRunner --> PrepareFunc
        MCRunner --> NumSamples
    end
    
    subgraph "Component Randomization"
        LoadReset["Load.reset()<br/>New Random Sample"]
        FilterReset["Filter.reset()<br/>Component Variation"]
        NoiseReset["Noise.reset()<br/>Measurement Noise"]
        
        PrepareFunc --> LoadReset
        PrepareFunc --> FilterReset
        PrepareFunc --> NoiseReset
    end
    
    subgraph "Parameter Sampling"
        RLoad["r_load: Load(R, 0.1*R)<br/>10% Resistance Variation"]
        LLoad["l_load: Load(L, 0.1*L)<br/>10% Inductance Variation"]
        RFilt["r_filt: Load(R_filter, 0.1*R_filter)<br/>Filter Resistance"]
        
        LoadReset --> RLoad
        LoadReset --> LLoad
        FilterReset --> RFilt
    end
    
    subgraph "Episode Execution"
        SafeOptEpisode["SafeOpt Episode<br/>Parameter Optimization"]
        Performance["Performance Collection<br/>J(θ) Evaluation"]
        HistoryUpdate["History Update<br/>Results Storage"]
        
        NumSamples --> SafeOptEpisode
        SafeOptEpisode --> Performance
        Performance --> HistoryUpdate
    end
```

**Sources:** [experiments/model_validation/single_inverter_current_control_safe_opt_includingTB.py:249-264](), [experiments/model_validation/execution/monte_carlo_runner.py]()

### Stochastic Component Implementation

The `Load` class provides Gaussian parameter sampling for component uncertainty modeling:

```mermaid
graph LR
    subgraph "Load Class Structure"
        LoadInit["Load.__init__()<br/>mean, std, balanced"]
        GiveValue["give_value(n)<br/>Phase Selection"]
        LoadStep["load_step(t)<br/>Time-varying Load"]
        
        LoadInit --> GiveValue
        GiveValue --> LoadStep
    end
    
    subgraph "Parameter Generation"
        GaussianSample["np.random.normal<br/>Parameter Sampling"]
        BalancedCheck["balanced Parameter<br/>Symmetric/Asymmetric"]
        ToleranceClip["tolerance Clipping<br/>Parameter Bounds"]
        
        GiveValue --> GaussianSample
        GaussianSample --> BalancedCheck
        BalancedCheck --> ToleranceClip
    end
    
    subgraph "FMU Integration"
        PartialFunc["partial(load.give_value, n=phase)<br/>Phase-specific Function"]
        ModelParams["model_params Dictionary<br/>FMU Parameter Mapping"]
        FMUUpdate["FMU Parameter Update<br/>Simulation Step"]
        
        LoadStep --> PartialFunc
        PartialFunc --> ModelParams
        ModelParams --> FMUUpdate
    end
```

**Sources:** [experiments/model_validation/env/stochastic_components.py]()

## Complex Control Optimization

Advanced scenarios involve simultaneous optimization of multiple controller parameters across different control loops. These scenarios demonstrate 4-dimensional parameter spaces and complex reward functions.

### Multi-Loop Controller Optimization

```mermaid
graph TB
    subgraph "Control Architecture"
        VoltageLoop["Voltage Control Loop<br/>MultiPhaseDQ0PIPIController"]
        CurrentLoop["Current Control Loop<br/>Inner Loop PI"]
        DroopControl["Droop Control<br/>P-f, Q-V"]
        
        VoltageLoop --> CurrentLoop
        VoltageLoop --> DroopControl
    end
    
    subgraph "Mutable Parameters"
        VoltageP["voltageP: MutableFloat<br/>Voltage Kp"]
        VoltageI["voltageI: MutableFloat<br/>Voltage Ki"]
        CurrentP["currentP: MutableFloat<br/>Current Kp"]
        CurrentI["currentI: MutableFloat<br/>Current Ki"]
        
        VoltageP --> VoltageLoop
        VoltageI --> VoltageLoop
        CurrentP --> CurrentLoop
        CurrentI --> CurrentLoop
    end
    
    subgraph "SafeOpt Configuration"
        Bounds4D["bounds: 4D Parameter Space<br/>[(Kp_i, Ki_i, Kp_v, Ki_v)]"]
        Lengthscale["lengthscale: GP Hyperparameters<br/>[0.005, 25, 0.003, 50]"]
        Kernel["GPy.kern.Matern32<br/>4D Kernel"]
        
        Bounds4D --> Kernel
        Lengthscale --> Kernel
    end
```

The 4-dimensional optimization simultaneously tunes both voltage and current controller parameters using a Matérn 3/2 kernel for the Gaussian process.

**Sources:** [experiments/model_validation/single_inverter_voltage_current_control_safe_opt_includingTB_4D.py:129-132](), [experiments/model_validation/single_inverter_voltage_current_control_safe_opt_includingTB_4D.py:161-167]()

### Combined Voltage-Current Reward Function

Complex scenarios use multi-objective reward functions that consider both voltage regulation and current limitation:

```mermaid
graph TB
    subgraph "Reward Components"
        VoltageError["Voltage Error<br/>|v_sp - v_meas| / v_limit"]
        CurrentError["Current Error<br/>|i_sp - i_meas| / i_limit"]
        VoltageBarrier["Voltage Barrier<br/>μ_v * log(1 - constraint)"]
        CurrentBarrier["Current Barrier<br/>μ_c * log(1 - constraint)"]
        
        VoltageError --> VoltageBarrier
        CurrentError --> CurrentBarrier
    end
    
    subgraph "Constraint Functions"
        VoltageConst["(|v_meas| - v_nominal) / (v_limit - v_nominal)"]
        CurrentConst["(|i_meas| - i_nominal) / (i_limit - i_nominal)"]
        
        VoltageConst --> VoltageBarrier
        CurrentConst --> CurrentBarrier
    end
    
    subgraph "Combined Reward"
        ErrorSum["Sum of Tracking Errors<br/>Voltage + Current"]
        BarrierSum["Sum of Barrier Penalties<br/>Safety Constraints"]
        FinalReward["J = -(Error + Barrier) / max_steps<br/>Normalized Performance"]
        
        VoltageError --> ErrorSum
        CurrentError --> ErrorSum
        VoltageBarrier --> BarrierSum
        CurrentBarrier --> BarrierSum
        ErrorSum --> FinalReward
        BarrierSum --> FinalReward
    end
```

**Sources:** [experiments/model_validation/env/rewards.py]()

## Signal Transformation and Coordinate Systems

Advanced scenarios require coordinate transformations between different reference frames for multi-phase systems. The framework provides comprehensive transformation utilities.

### Coordinate Transformation Pipeline

```mermaid
graph LR
    subgraph "ABC Frame"
        ABCVoltage["abc Voltages<br/>Three-phase Natural"]
        ABCCurrent["abc Currents<br/>Instantaneous Values"]
        
        ABCVoltage --> ABCCurrent
    end
    
    subgraph "Transformation Functions"
        ABCtoDQ0["abc_to_dq0_cos_sin<br/>Synchronous Frame"]
        DQ0toABC["dq0_to_abc_cos_sin<br/>Stationary Frame"]
        ABCtoAlphaBeta["abc_to_alpha_beta<br/>Orthogonal Frame"]
        
        ABCVoltage --> ABCtoDQ0
        DQ0toABC --> ABCVoltage
        ABCVoltage --> ABCtoAlphaBeta
    end
    
    subgraph "DQ0 Frame"
        DComponent["d-axis: Active Power<br/>Aligned with Reference"]
        QComponent["q-axis: Reactive Power<br/>Quadrature Component"]
        ZeroComponent["0-axis: Zero Sequence<br/>Unbalanced Component"]
        
        ABCtoDQ0 --> DComponent
        ABCtoDQ0 --> QComponent
        ABCtoDQ0 --> ZeroComponent
    end
    
    subgraph "Control Applications"
        PIControl["PI Controllers<br/>dq0 Reference Frame"]
        PowerCalc["Power Calculations<br/>inst_power(), inst_reactive()"]
        
        DComponent --> PIControl
        QComponent --> PIControl
        ABCVoltage --> PowerCalc
        ABCCurrent --> PowerCalc
    end
```

**Sources:** [openmodelica_microgrid_gym/util/transforms.py:13-117](), [openmodelica_microgrid_gym/util/transforms.py:170-190]()

### Performance Optimization with Precomputed Trigonometry

The transformation functions use precomputed cosine and sine values to minimize computational overhead in real-time control applications:

```mermaid
graph TB
    subgraph "Efficient Implementation"
        CosSin["cos_sin(theta)<br/>Precomputed Trig"]
        CosShift["cos_shift, sin_shift<br/>Phase Calculations"]
        Transform["Transform Calculation<br/>Matrix Operations"]
        
        CosSin --> CosShift
        CosShift --> Transform
    end
    
    subgraph "Phase Shift Calculations"
        Phase120["cos(θ - 2π/3)<br/>120° Phase Shift"]
        Phase240["cos(θ + 2π/3)<br/>240° Phase Shift"]
        
        CosShift --> Phase120
        CosShift --> Phase240
    end
    
    subgraph "Power Invariant Option"
        PowerInv["dq0_to_abc_cos_sin_power_inv<br/>√(3/2) Scaling"]
        Scaling["1.224744871391589<br/>Power Invariant Factor"]
        
        Transform --> PowerInv
        PowerInv --> Scaling
    end
```

**Sources:** [openmodelica_microgrid_gym/util/transforms.py:25-54](), [openmodelica_microgrid_gym/util/transforms.py:57-73]()

---

# Page: Utilities and Transformations

# Utilities and Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_pd_convert.py](tests/test_pd_convert.py)
- [tests/test_transforms.py](tests/test_transforms.py)

</details>



This page documents the utility functions and signal transformations provided by the OpenModelica Microgrid Gym framework. These utilities primarily handle coordinate transformations between different electrical reference frames (abc, dq0, alpha-beta) and power calculations essential for power electronics control systems.

For information about control system implementations that use these transformations, see [Controller Types](#4.1). For random process utilities used in stochastic modeling, see [Random Processes](#6.2).

## Signal Transformation Framework

The transformation utilities form a critical layer between the physical measurements from OpenModelica FMUs and the control algorithms implemented in Python. These functions handle the mathematical conversions between different coordinate systems used in power electronics.

### Coordinate System Transformations

The framework provides bidirectional transformations between the three primary coordinate systems used in electrical engineering:

```mermaid
graph TD
    ABC["abc_coords<br/>Three-phase natural frame"]
    DQ0["dq0_coords<br/>Synchronous rotating frame"]
    ALPHA_BETA["alpha_beta_coords<br/>Stationary orthogonal frame"]
    
    ABC -->|"abc_to_dq0()"| DQ0
    DQ0 -->|"dq0_to_abc()"| ABC
    ABC -->|"abc_to_alpha_beta()"| ALPHA_BETA
    
    ABC -->|"abc_to_dq0_cos_sin()"| DQ0
    DQ0 -->|"dq0_to_abc_cos_sin()"| ABC
    DQ0 -->|"dq0_to_abc_cos_sin_power_inv()"| ABC
```

**Sources:** [tests/test_transforms.py:25-47]()

### Power Calculation Functions

The utility module provides instantaneous power calculations that operate on three-phase signals:

| Function | Purpose | Input Types |
|----------|---------|-------------|
| `inst_power()` | Instantaneous active power | Voltage and current vectors |
| `inst_reactive()` | Instantaneous reactive power | Voltage and current vectors |
| `inst_rms()` | Instantaneous RMS value | Single signal vector |

These functions support real-time power monitoring and control loop feedback calculations.

**Sources:** [tests/test_transforms.py:13-23]()

## Integration with Control Systems

The transformation utilities integrate directly with the control layer, providing the necessary signal processing for modern power electronics controllers:

```mermaid
graph LR
    subgraph "FMU_Measurements"
        V_abc["v_abc<br/>Three-phase voltages"]
        I_abc["i_abc<br/>Three-phase currents"]
    end
    
    subgraph "Transform_Layer"
        ABC_TO_DQ0["abc_to_dq0()"]
        DQ0_TO_ABC["dq0_to_abc()"]
        POWER_CALC["inst_power()<br/>inst_reactive()"]
    end
    
    subgraph "Control_Layer"
        PI_VOLTAGE["MultiPhaseDQ0PIPIController"]
        PI_CURRENT["MultiPhaseDQCurrentSourcingController"]
        PLL["Phase-Locked Loop"]
    end
    
    V_abc --> ABC_TO_DQ0
    I_abc --> ABC_TO_DQ0
    V_abc --> POWER_CALC
    I_abc --> POWER_CALC
    
    ABC_TO_DQ0 --> PI_VOLTAGE
    ABC_TO_DQ0 --> PI_CURRENT
    ABC_TO_DQ0 --> PLL
    
    PI_VOLTAGE --> DQ0_TO_ABC
    PI_CURRENT --> DQ0_TO_ABC
    
    DQ0_TO_ABC --> FMU_Control_Inputs
```

**Sources:** [tests/test_transforms.py:1-48]()

## Coordinate System Variants

The framework provides multiple variants of coordinate transformations to accommodate different control strategies and computational requirements:

### Standard Transformations
- `abc_to_dq0()`: Basic three-phase to synchronous frame conversion
- `dq0_to_abc()`: Basic synchronous frame to three-phase conversion
- `abc_to_alpha_beta()`: Clarke transformation to stationary orthogonal frame

### Trigonometric Variants
- `abc_to_dq0_cos_sin()`: Uses explicit cosine/sine inputs for phase angle
- `dq0_to_abc_cos_sin()`: Inverse transformation with explicit trigonometric inputs
- `dq0_to_abc_cos_sin_power_inv()`: Power-invariant version maintaining energy conservation

The trigonometric variants allow for more flexible phase angle management, particularly useful when integrating with Phase-Locked Loop (PLL) controllers that provide continuous angle tracking.

**Sources:** [tests/test_transforms.py:29-36](), [tests/test_transforms.py:42-44]()

## Testing and Validation

The transformation utilities include comprehensive test coverage with deterministic validation:

```mermaid
graph TB
    subgraph "Test_Framework"
        SEED["np.random.seed(1)<br/>Deterministic test data"]
        FIXTURES["pytest.fixture<br/>seed()"]
    end
    
    subgraph "Validation_Functions"
        TEST_POWER["test_inst_power()"]
        TEST_REACTIVE["test_inst_reactive()"]
        TEST_RMS["test_inst_rms()"]
        TEST_DQ0_ABC["test_dq0_to_abc()"]
        TEST_ABC_DQ0["test_abc_to_dq0()"]
        TEST_ALPHA_BETA["test_abc_to_alpha_beta()"]
    end
    
    subgraph "Expected_Values"
        APPROX["pytest.approx<br/>Numerical tolerance"]
        GOLDEN_VALUES["Pre-computed reference values"]
    end
    
    SEED --> FIXTURES
    FIXTURES --> TEST_POWER
    FIXTURES --> TEST_REACTIVE
    FIXTURES --> TEST_RMS
    FIXTURES --> TEST_DQ0_ABC
    FIXTURES --> TEST_ABC_DQ0
    FIXTURES --> TEST_ALPHA_BETA
    
    TEST_POWER --> APPROX
    TEST_REACTIVE --> APPROX
    TEST_RMS --> APPROX
    TEST_DQ0_ABC --> APPROX
    TEST_ABC_DQ0 --> APPROX
    TEST_ALPHA_BETA --> APPROX
    
    APPROX --> GOLDEN_VALUES
```

Each transformation function is validated against pre-computed reference values using deterministic random inputs, ensuring mathematical correctness and numerical stability.

**Sources:** [tests/test_transforms.py:8-11](), [tests/test_transforms.py:13-48]()

## Module Structure

The transformation utilities are organized within the main utility module:

```python
from openmodelica_microgrid_gym.util import *
```

This import pattern provides access to all transformation functions, power calculations, and related utilities. The module follows a flat namespace design for ease of use in control system implementations.

**Sources:** [tests/test_transforms.py:5]()

---

# Page: Signal Transformations

# Signal Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/omg.util.randproc.rst](docs/api/omg.util.randproc.rst)
- [docs/api/omg.util.rst](docs/api/omg.util.rst)
- [examples/stocastic_load.py](examples/stocastic_load.py)
- [net/net.yaml](net/net.yaml)
- [openmodelica_microgrid_gym/util/randproc.py](openmodelica_microgrid_gym/util/randproc.py)
- [openmodelica_microgrid_gym/util/transforms.py](openmodelica_microgrid_gym/util/transforms.py)
- [tests/test_pd_convert.py](tests/test_pd_convert.py)
- [tests/test_transforms.py](tests/test_transforms.py)

</details>



This document covers the signal transformation utilities provided by the OpenModelica Microgrid Gym framework. These transformations are essential for power inverter control systems, enabling coordinate frame conversions, power calculations, and signal processing operations commonly used in microgrid applications.

For information about stochastic processes and random signal generation, see [Random Processes](#6.2). For controller implementations that use these transformations, see [Controller Types](#4.1).

## Purpose and Scope

The signal transformation system provides mathematical utilities for converting between different coordinate reference frames used in three-phase power systems. The primary functions include:

- **Coordinate transformations**: Converting between abc (natural), dq0 (synchronous rotating), and alpha-beta (stationary) reference frames
- **Power calculations**: Computing instantaneous real and reactive power from voltage and current measurements
- **Signal processing**: RMS calculations, normalization, and utility functions for trigonometric operations

These transformations are implemented in the `transforms.py` module and are extensively used throughout the control system for signal processing and controller implementations.

## Coordinate Reference Frames

The framework supports three primary coordinate reference frames commonly used in power electronics:

```mermaid
graph TD
    ABC["abc Frame<br/>(Natural Coordinates)"]
    DQ0["dq0 Frame<br/>(Synchronous Rotating)"]
    AlphaBeta["αβ Frame<br/>(Stationary)"]
    
    ABC -->|"abc_to_dq0()"| DQ0
    DQ0 -->|"dq0_to_abc()"| ABC
    ABC -->|"abc_to_alpha_beta()"| AlphaBeta
    
    ABC -.->|"Used in: Physical measurements"| PhysicalSys["Physical System"]
    DQ0 -.->|"Used in: PI controllers"| Controllers["Control System"]
    AlphaBeta -.->|"Used in: PWM generation"| PWM["PWM Modulators"]
```

**Coordinate Frame Transformation Overview**

Sources: [openmodelica_microgrid_gym/util/transforms.py:1-191]()

### ABC to DQ0 Transformation

The `abc_to_dq0()` function transforms three-phase quantities from natural coordinates to the synchronous rotating reference frame:

| Function | Parameters | Description |
|----------|------------|-------------|
| `abc_to_dq0()` | `abc: np.ndarray`, `theta: float` | Main transformation using angle theta |
| `abc_to_dq0_cos_sin()` | `abc: np.ndarray`, `cos: float`, `sin: float` | Optimized version using pre-calculated cos/sin values |

The transformation matrix implementation uses the standard Park transformation with d-axis aligned to the A-axis. The function calculates:
- **d-component**: Direct axis component (aligned with rotor flux)
- **q-component**: Quadrature axis component (90° ahead of d-axis)  
- **0-component**: Zero sequence component (average of three phases)

Sources: [openmodelica_microgrid_gym/util/transforms.py:76-117]()

### DQ0 to ABC Transformation

The inverse transformation converts from synchronous rotating frame back to natural coordinates:

| Function | Parameters | Description |
|----------|------------|-------------|
| `dq0_to_abc()` | `dq0: np.ndarray`, `theta: float` | Main inverse transformation |
| `dq0_to_abc_cos_sin()` | `dq0: np.ndarray`, `cos: float`, `sin: float` | Optimized version with pre-calculated trigonometric values |
| `dq0_to_abc_cos_sin_power_inv()` | `dq0: np.ndarray`, `cos: float`, `sin: float` | Power-invariant version (scaled by √(3/2)) |

The power-invariant transformation maintains power consistency across coordinate frames by applying a scaling factor of 1.224744871391589 (√(3/2)).

Sources: [openmodelica_microgrid_gym/util/transforms.py:13-73]()

### ABC to Alpha-Beta Transformation

The Clarke transformation converts three-phase quantities to a two-phase stationary reference frame:

```mermaid
graph LR
    A["abc[0]<br/>(Phase A)"]
    B["abc[1]<br/>(Phase B)"]
    C["abc[2]<br/>(Phase C)"]
    
    A --> Alpha["α = (2/3)(a - 0.5b - 0.5c)"]
    B --> Alpha
    C --> Alpha
    
    B --> Beta["β = (2/3)(0.866b - 0.866c)"]
    C --> Beta
    
    Alpha --> AlphaBetaOut["[α, β] Output"]
    Beta --> AlphaBetaOut
```

**Clarke Transformation Implementation**

Sources: [openmodelica_microgrid_gym/util/transforms.py:120-131]()

## Power Calculations

The framework provides instantaneous power calculation functions for real-time power monitoring and control:

```mermaid
graph TD
    VoltageInputs["Voltage Measurements<br/>varr: np.ndarray"]
    CurrentInputs["Current Measurements<br/>iarr: np.ndarray"]
    
    VoltageInputs --> InstPower["inst_power(varr, iarr)<br/>Real Power Calculation"]
    CurrentInputs --> InstPower
    
    VoltageInputs --> InstReactive["inst_reactive(varr, iarr)<br/>Reactive Power Calculation"]
    CurrentInputs --> InstReactive
    
    InstPower --> RealPower["P = v·i<br/>(Dot Product)"]
    InstReactive --> ReactivePower["Q = -0.577 × (v_shifted·i)<br/>(Line Voltage Based)"]
```

**Power Calculation Functions**

| Function | Formula | Purpose |
|----------|---------|---------|
| `inst_power()` | `varr @ iarr` | Instantaneous real power using dot product |
| `inst_reactive()` | `-0.5773502691896258 * (np.roll(varr, -1) - np.roll(varr, -2)) @ iarr` | Instantaneous reactive power using line voltages |

The reactive power calculation uses line voltages computed through numpy roll operations and applies the constant -1/√3 for proper scaling.

Sources: [openmodelica_microgrid_gym/util/transforms.py:170-191]()

## Signal Processing Utilities

### RMS and Normalization Functions

The framework provides utility functions for signal conditioning and normalization:

```mermaid
graph TD
    ABCInput["ABC Input Signals<br/>abc: np.ndarray"]
    
    ABCInput --> RMS["inst_rms(abc)<br/>RMS = ||abc|| / √3"]
    ABCInput --> Normalize["normalise_abc(abc)<br/>Normalized ABC [-1,1]"]
    
    RMS --> RMSValue["RMS Value<br/>(Scalar)"]
    Normalize --> NormalizedABC["abc_norm<br/>(Unit magnitude)"]
    
    RMS -.-> Normalize
```

**Signal Processing Function Details**

| Function | Implementation | Purpose |
|----------|---------------|---------|
| `inst_rms()` | `np.linalg.norm(arr) / 1.732050807568877` | Calculate instantaneous RMS using L2 norm divided by √3 |
| `normalise_abc()` | `abc / inst_rms(abc)` if magnitude ≠ 0 | Normalize three-phase signals to unit magnitude |

Sources: [openmodelica_microgrid_gym/util/transforms.py:144-168]()

### Trigonometric Utilities

The `cos_sin()` function provides optimized trigonometric calculations:

```python
def cos_sin(theta: float) -> np.ndarray:
    return np.array([np.cos(theta), np.sin(theta)])
```

This function is used internally by the optimized transformation functions to reduce computational overhead by calculating both cosine and sine values simultaneously.

Sources: [openmodelica_microgrid_gym/util/transforms.py:134-141]()

## Integration with Control Systems

The transformation functions are integrated throughout the control system architecture:

```mermaid
graph TD
    PhysicalMeas["Physical Measurements<br/>(abc frame)"]
    
    PhysicalMeas --> ABCtoDQ0["abc_to_dq0_cos_sin()"]
    ABCtoDQ0 --> DQControl["DQ Controllers<br/>(PI Controllers)"]
    
    DQControl --> DQ0toABC["dq0_to_abc_cos_sin()"]
    DQ0toABC --> PWMOutputs["PWM Outputs<br/>(abc frame)"]
    
    PhysicalMeas --> PowerCalc["Power Calculations<br/>inst_power(), inst_reactive()"]
    PowerCalc --> PowerControl["Power Control Loops"]
    
    PhysicalMeas --> RMSCalc["RMS Calculations<br/>inst_rms()"]
    RMSCalc --> Protection["Protection Systems"]
    
    PLL["Phase-Locked Loop"] --> ABCtoDQ0
    PLL --> DQ0toABC
```

**Transformation Usage in Control Architecture**

The transformations are primarily used in:
- **Current controllers**: Converting measured currents to dq0 frame for PI control
- **Voltage controllers**: Processing voltage measurements for regulation
- **Power calculations**: Real-time power monitoring and control
- **Protection systems**: RMS calculations for overcurrent/overvoltage protection

Sources: [openmodelica_microgrid_gym/util/transforms.py:1-191]()

## Test Coverage

The transformation functions are comprehensively tested to ensure numerical accuracy:

```mermaid
graph TD
    TestSuite["test_transforms.py<br/>Test Suite"]
    
    TestSuite --> TestPower["test_inst_power()<br/>test_inst_reactive()"]
    TestSuite --> TestRMS["test_inst_rms()"]
    TestSuite --> TestDQ0["test_dq0_to_abc()<br/>test_abc_to_dq0()"]
    TestSuite --> TestAlphaBeta["test_abc_to_alpha_beta()"]
    TestSuite --> TestCosSin["test_dq0_to_abc_cos_sin()<br/>test_abc_to_dq0_cos_sin()"]
    TestSuite --> TestPowerInv["test_dq0_to_abc_cos_sin_power_inv()"]
    
    TestPower --> PowerValidation["Power Calculation Validation"]
    TestRMS --> RMSValidation["RMS Computation Validation"]
    TestDQ0 --> CoordValidation["Coordinate Transform Validation"]
    TestAlphaBeta --> ClarkeValidation["Clarke Transform Validation"]
    TestCosSin --> OptimizedValidation["Optimized Function Validation"]
    TestPowerInv --> PowerInvValidation["Power Invariant Validation"]
```

**Test Function Coverage**

The test suite uses pytest fixtures with seeded random number generation to ensure reproducible test results. Each test function validates specific transformation accuracy using `pytest.approx()` for floating-point comparisons.

Sources: [tests/test_transforms.py:1-48]()

## Performance Optimizations

The framework includes several performance optimizations for computational efficiency:

1. **Pre-calculated trigonometric values**: Functions like `dq0_to_abc_cos_sin()` and `abc_to_dq0_cos_sin()` accept pre-calculated cosine and sine values to avoid repeated trigonometric calculations.

2. **Vectorized operations**: All transformations use numpy vectorized operations for efficient computation.

3. **Optimized angle calculations**: The cos-sin expansion is manually implemented for specific angles (±2π/3) to avoid repeated trigonometric function calls.

4. **Power-invariant scaling**: The power-invariant transformation uses a pre-calculated scaling factor (√(3/2)) to maintain computational efficiency.

Sources: [openmodelica_microgrid_gym/util/transforms.py:25-73](), [openmodelica_microgrid_gym/util/transforms.py:88-117]()

---

# Page: Random Processes

# Random Processes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/omg.util.randproc.rst](docs/api/omg.util.randproc.rst)
- [docs/api/omg.util.rst](docs/api/omg.util.rst)
- [examples/single_inverter_current_control_safe_opt.py](examples/single_inverter_current_control_safe_opt.py)
- [examples/single_inverter_voltage_current_control_safe_opt.py](examples/single_inverter_voltage_current_control_safe_opt.py)
- [examples/stocastic_load.py](examples/stocastic_load.py)
- [examples/two_inverter_droop_safe_opt.py](examples/two_inverter_droop_safe_opt.py)
- [examples/two_inverter_static_droop_control.py](examples/two_inverter_static_droop_control.py)
- [net/net.yaml](net/net.yaml)
- [openmodelica_microgrid_gym/util/randproc.py](openmodelica_microgrid_gym/util/randproc.py)
- [openmodelica_microgrid_gym/util/transforms.py](openmodelica_microgrid_gym/util/transforms.py)

</details>



This document explains how to use stochastic processes for modeling uncertain loads and disturbances in the OpenModelica Microgrid Gym. The random process utilities enable realistic simulation of time-varying, uncertain system parameters such as fluctuating electrical loads, measurement noise, and environmental disturbances.

For information about deterministic signal transformations and coordinate conversions, see [Signal Transformations](#6.1).

## Core Architecture

The random process system is built around the `RandProcess` class, which serves as a wrapper for stochastic processes from the `stochastic` library. This architecture provides bounded, time-sampled random processes that integrate seamlessly with the FMU simulation environment.

### RandProcess Class Structure

```mermaid
classDiagram
    class RandProcess {
        +BaseProcess proc
        +tuple bounds
        +float _last
        +float _last_t
        +float _reserve
        +__init__(process_cls, proc_kwargs, bounds, initial)
        +reset(initial)
        +sample(t) float
        +reserve property
    }
    
    class BaseProcess {
        <<interface>>
        +sample(n) ndarray
        +float t
    }
    
    class DiffusionProcess {
        <<interface>>
        +sample(n, initial) ndarray
    }
    
    class VasicekProcess {
        +float speed
        +float vol
        +float mean
        +sample(n, initial) ndarray
    }
    
    RandProcess --> BaseProcess
    BaseProcess <|-- DiffusionProcess
    DiffusionProcess <|-- VasicekProcess
```

Sources: [openmodelica_microgrid_gym/util/randproc.py:1-65]()

## Stochastic Process Types

The framework supports different types of stochastic processes through the `stochastic` library integration:

| Process Type | Description | Use Cases |
|-------------|-------------|-----------|
| `VasicekProcess` | Ornstein-Uhlenbeck process with mean reversion | Load fluctuations, measurement noise |
| `DiffusionProcess` | General diffusion processes | Continuous random walks |
| `BaseProcess` | Generic stochastic processes | Custom random behaviors |

### Key Process Parameters

```mermaid
flowchart TD
    ProcessConfig["Process Configuration"] --> ProcessType["process_cls"]
    ProcessConfig --> ProcKwargs["proc_kwargs"]
    ProcessConfig --> Bounds["bounds"]
    ProcessConfig --> Initial["initial"]
    
    ProcKwargs --> Speed["speed: mean reversion rate"]
    ProcKwargs --> Vol["vol: volatility"]
    ProcKwargs --> Mean["mean: long-term average"]
    
    Bounds --> Lower["lower bound"]
    Bounds --> Upper["upper bound"]
    
    Initial --> StartValue["starting value"]
```

Sources: [openmodelica_microgrid_gym/util/randproc.py:9-34](), [examples/stocastic_load.py:33-34]()

## Integration with Simulation Environment

Random processes integrate with the ModelicaEnv through the `model_params` parameter, allowing dynamic parameter updates during simulation:

### Environment Integration Flow

```mermaid
sequenceDiagram
    participant Env as "ModelicaEnv"
    participant RandProc as "RandProcess"
    participant StochLib as "stochastic.processes"
    participant FMU as "OpenModelica FMU"
    
    Env->>RandProc: sample(t)
    RandProc->>StochLib: proc.sample(1)
    StochLib->>RandProc: random_value
    RandProc->>RandProc: np.clip(value, bounds)
    RandProc->>Env: bounded_value
    Env->>FMU: set_parameter(name, value)
```

Sources: [openmodelica_microgrid_gym/util/randproc.py:35-53](), [examples/stocastic_load.py:48-58]()

## Sampling and Time Management

The `RandProcess` class manages time-based sampling with built-in state tracking:

### Sampling Mechanism

```mermaid
flowchart TD
    SampleCall["sample(t)"] --> TimeCheck{"t != _last_t?"}
    TimeCheck -->|No| ReturnLast["return _last"]
    TimeCheck -->|Yes| CheckReserve{"reserve != None?"}
    
    CheckReserve -->|Yes| UseReserve["_last = reserve<br/>reserve = None"]
    CheckReserve -->|No| UpdateProc["proc.t = t - _last_t"]
    
    UseReserve --> UpdateTime["_last_t = t"]
    UpdateProc --> DiffusionCheck{"isinstance(proc, DiffusionProcess)?"}
    
    DiffusionCheck -->|Yes| DiffusionSample["proc.sample(1, initial=_last)"]
    DiffusionCheck -->|No| BaseSample["_last + proc.sample(1)"]
    
    DiffusionSample --> ClipBounds["np.clip(value, bounds)"]
    BaseSample --> ClipBounds
    ClipBounds --> UpdateTime
    UpdateTime --> ReturnValue["return _last"]
```

Sources: [openmodelica_microgrid_gym/util/randproc.py:35-53]()

## Reserve Mechanism for Load Steps

The `reserve` property enables handling of abrupt changes in stochastic processes, useful for modeling sudden load changes:

### Load Step Implementation

```mermaid
stateDiagram-v2
    [*] --> Normal: Normal Operation
    Normal --> LoadStep: Load Step Detected
    LoadStep --> SetReserve: Set reserve value
    SetReserve --> NextSample: Next sample() call
    NextSample --> UseReserve: Use reserve value
    UseReserve --> Normal: Clear reserve
```

Sources: [openmodelica_microgrid_gym/util/randproc.py:55-64](), [examples/stocastic_load.py:17-29]()

## Configuration Examples

### Network-Level Noise Configuration

Random processes can be configured at the network level for inverter noise:

```yaml
components:
  inv1:
    v_noise:
      fun:
        normal:
          loc: 0
          scale: 0.001
    i_noise:
      fun:
        normal:
          loc: 0
          scale: 0.001
      clip:
        a_min: -1
        a_max: 1
```

Sources: [net/net.yaml:12-24]()

### Stochastic Load Implementation

```python
# Example stochastic load with Vasicek process
gen = RandProcess(
    VasicekProcess,
    proc_kwargs=dict(speed=100, vol=70, mean=load),
    initial=load,
    bounds=(lower_bound_load, upper_bound_load)
)

def load_step(t):
    if .01 < t <= .01 + net.ts:
        gen.proc.mean = load * 0.55
        gen.reserve = load * 0.55
    return gen.sample(t)
```

Sources: [examples/stocastic_load.py:33-34](), [examples/stocastic_load.py:17-29]()

## Usage Patterns

### Common Implementation Pattern

```mermaid
flowchart LR
    Create["Create RandProcess"] --> Configure["Configure Parameters"]
    Configure --> Integrate["Integrate with Environment"]
    Integrate --> Execute["Execute Simulation"]
    
    Create --> ProcessClass["process_cls: VasicekProcess"]
    Configure --> Bounds["bounds: (min, max)"]
    Configure --> InitialValue["initial: starting_value"]
    Integrate --> ModelParams["model_params: {param: function}"]
    Execute --> SampleLoop["sample(t) in time loop"]
```

### Parameter Mapping

| Environment Parameter | RandProcess Usage | Example |
|---------------------|------------------|---------|
| `model_params` | Dynamic parameter functions | `{'rl1.resistor1.R': load_step}` |
| `bounds` | Value clipping | `(11, 45)` for load resistance |
| `initial` | Starting value | `28` for nominal load |
| `reserve` | Load step handling | `load * 0.55` for step change |

Sources: [examples/stocastic_load.py:48-58](), [examples/stocastic_load.py:33-34]()

## Error Handling and Bounds

The system provides robust bounds checking and clipping:

```python
# Bounds enforcement in sample method
self._last = np.clip(value, *self.bounds).squeeze()
```

Default bounds are `(-np.inf, np.inf)` when not specified, allowing unbounded processes when appropriate.

Sources: [openmodelica_microgrid_gym/util/randproc.py:20-23](), [openmodelica_microgrid_gym/util/randproc.py:49-51]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_main.hd5](tests/test_main.hd5)
- [tests/test_main2.hd5](tests/test_main2.hd5)
- [tests/test_main3.hd5](tests/test_main3.hd5)
- [tests/test_main4.hd5](tests/test_main4.hd5)
- [tests/test_modelica.py](tests/test_modelica.py)
- [tests/test_runner.py](tests/test_runner.py)

</details>



This page covers the testing infrastructure, development workflow, and build system for the OpenModelica Microgrid Gym project. For information about the core simulation framework, see [Core Components](#2). For details about running examples and tutorials, see [Examples and Tutorials](#5).

## Testing Framework

The project uses pytest as its primary testing framework, organized into multiple test categories that ensure system reliability across different levels of integration.

### Test Structure

```mermaid
graph TB
    TestSuite["Test Suite"]
    TestSuite --> UnitTests["Unit Tests"]
    TestSuite --> IntegrationTests["Integration Tests"] 
    TestSuite --> RegressionTests["Regression Tests"]
    
    UnitTests --> test_modelica["test_modelica.py"]
    IntegrationTests --> test_runner["test_runner.py"]
    RegressionTests --> TestData["HDF5 Test Data"]
    
    test_modelica --> ModelicaEnv["ModelicaEnv Testing"]
    test_modelica --> EnvFixtures["Environment Fixtures"]
    
    test_runner --> RunnerClass["Runner Class Testing"]
    test_runner --> AgentTesting["Agent Integration"]
    test_runner --> ParameterTests["Parameter Variation"]
    
    TestData --> test_main_hd5["test_main.hd5"]
    TestData --> test_main2_hd5["test_main2.hd5"]
```

**Test Framework Architecture**

Sources: [tests/test_modelica.py:1-92](), [tests/test_runner.py:1-183]()

## Test Types

### Unit Tests

The unit test suite focuses on testing individual components of the simulation environment in isolation:

| Test Function | Purpose | Key Assertions |
|---------------|---------|----------------|
| `test_reset()` | Validates environment reset functionality | Checks exact initial state values |
| `test_step()` | Tests single simulation step execution | Verifies observation, reward, done status |
| `test_proper_reset()` | Ensures reproducible simulations | Compares state after identical action sequences |

The unit tests use pytest fixtures to create standardized test environments:

```mermaid
graph LR
    Fixtures["Test Fixtures"] --> env["env()"]
    Fixtures --> initialized_env["initialized_env()"]
    
    env --> ModelicaEnv_test["ModelicaEnv_test-v1"]
    initialized_env --> InitialConditions["Pre-set Initial Conditions"]
    
    ModelicaEnv_test --> TestFMU["test.fmu"]
    ModelicaEnv_test --> NetConfig["net_test.yaml"]
    
    InitialConditions --> CapacitorVoltages["lc1.capacitor*.v = 200"]
    InitialConditions --> InductorCurrents["lc1.inductor*.i = 5"]
```

**Unit Test Fixture Architecture**

Sources: [tests/test_modelica.py:11-34]()

### Integration Tests

Integration tests validate complete simulation workflows using the `Runner` class with various agent configurations:

```mermaid
graph TB
    IntegrationTests["Integration Tests"]
    IntegrationTests --> AgentFixtures["Agent Fixtures"]
    IntegrationTests --> TestScenarios["Test Scenarios"]
    
    AgentFixtures --> agent["agent()"]
    AgentFixtures --> agent_undersample["agent_undersample()"]
    AgentFixtures --> env_fixture["env()"]
    
    agent --> StaticControlAgent["StaticControlAgent"]
    agent --> ControllerConfig["Controller Configuration"]
    
    ControllerConfig --> PIControllers["PI Controllers"]
    ControllerConfig --> DroopControl["Droop Control"]
    ControllerConfig --> PLLParams["PLL Parameters"]
    
    TestScenarios --> test_main["test_main()"]
    TestScenarios --> test_main_paramchange["test_main_paramchange()"]
    TestScenarios --> test_main_undersample["test_main_undersample()"]
    TestScenarios --> test_simpleagent["test_simpleagent()"]
```

**Integration Test Structure**

Sources: [tests/test_runner.py:21-107](), [tests/test_runner.py:121-183]()

### Regression Testing

The project employs HDF5-based regression testing to ensure simulation results remain consistent across code changes:

| Test Data File | Purpose | Contains |
|----------------|---------|----------|
| `test_main.hd5` | Baseline simulation results | Complete simulation trajectories |
| `test_main2.hd5` | Parameter change validation | Modified parameter simulation results |
| `test_main3.hd5` | Random agent baseline | Random action sequence results |
| `test_main4.hd5` | Undersampling validation | Undersampled controller results |

Sources: [tests/test_main.hd5:1-10](), [tests/test_main2.hd5:1-10]()

## Running Tests

### Test Execution Commands

The test suite can be executed using standard pytest commands:

```bash
# Run all tests
pytest tests/

# Run specific test files
pytest tests/test_modelica.py
pytest tests/test_runner.py

# Run with verbose output
pytest -v tests/

# Run specific test functions
pytest tests/test_modelica.py::test_reset
pytest tests/test_runner.py::test_main
```

### Test Configuration

Tests are configured through pytest fixtures that provide standardized environments and agent configurations. Key configuration parameters include:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `delta_t` | 1e-4 | Simulation time step |
| `nomFreq` | 50 | Nominal frequency (Hz) |
| `nomVoltPeak` | 230 * 1.414 | Nominal peak voltage |
| `iLimit` | 30 | Current limit |
| `max_episode_steps` | 100 | Maximum simulation steps |

Sources: [tests/test_runner.py:23-29](), [tests/test_runner.py:110-118]()

## Test Data Management

### HDF5 Test Data Format

The regression tests store simulation data in HDF5 format using pandas DataFrames. The test data structure includes:

```mermaid
graph TB
    HDF5Data["HDF5 Test Data"]
    HDF5Data --> DataFrames["Pandas DataFrames"]
    HDF5Data --> Metadata["Test Metadata"]
    
    DataFrames --> SimulationStates["Simulation States"]
    DataFrames --> ControlOutputs["Control Outputs"]
    DataFrames --> SystemOutputs["System Outputs"]
    
    SimulationStates --> CapacitorVoltages["lc1.capacitor*.v"]
    SimulationStates --> InductorCurrents["lc1.inductor*.i"]
    
    ControlOutputs --> MasterController["master.*"]
    ControlOutputs --> SlaveController["slave.*"]
    
    SystemOutputs --> InverterOutputs["inverter*.i_ref.*"]
    SystemOutputs --> PhaseData["Phase information"]
```

**Test Data Structure**

### Data Validation Process

The regression testing process follows this workflow:

1. **Execute Simulation**: Run test scenario with current codebase
2. **Extract Results**: Store simulation trajectory in DataFrame
3. **Compare with Baseline**: Load expected results from HDF5 file
4. **Assert Equivalence**: Use `approx()` with specified tolerance
5. **Report Differences**: Flag any deviations beyond acceptable thresholds

Sources: [tests/test_runner.py:125-131](), [tests/test_runner.py:140-150]()

## Build System

### Development Dependencies

The project requires several key dependencies for development and testing:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| pytest | Test framework | Standard configuration |
| numpy | Numerical computations | Used in test assertions |
| pandas | Data manipulation | HDF5 test data handling |
| gym | Environment interface | OpenAI Gym compatibility |

### Development Tasks

Development workflows are managed through standard Python tooling:

```mermaid
graph LR
    DevWorkflow["Development Workflow"]
    DevWorkflow --> CodeChanges["Code Changes"]
    DevWorkflow --> TestExecution["Test Execution"]
    DevWorkflow --> ValidationCheck["Validation Check"]
    
    CodeChanges --> ModifyCode["Modify Source Code"]
    CodeChanges --> UpdateTests["Update Tests"]
    
    TestExecution --> RunTests["pytest tests/"]
    TestExecution --> CheckCoverage["Coverage Analysis"]
    
    ValidationCheck --> PassingTests["All Tests Pass"]
    ValidationCheck --> RegressionCheck["Regression Validation"]
    
    PassingTests --> Commit["Commit Changes"]
    RegressionCheck --> UpdateBaseline["Update Test Data"]
```

**Development Workflow**

## Quality Assurance

### Test Coverage Strategy

The testing strategy ensures comprehensive coverage across multiple dimensions:

| Test Category | Coverage Scope | Validation Method |
|---------------|----------------|-------------------|
| Unit Tests | Individual components | Direct assertion |
| Integration Tests | Complete workflows | End-to-end validation |
| Regression Tests | Result consistency | Historical comparison |
| Parameter Tests | Configuration robustness | Parameter variation |

### Continuous Validation

The test suite supports continuous validation through:

- **Deterministic Testing**: Fixed random seeds ensure reproducible results
- **Precision Validation**: Numerical comparisons with appropriate tolerances
- **State Consistency**: Complete simulation state validation
- **Parameter Sensitivity**: Testing across different parameter configurations

Sources: [tests/test_modelica.py:43-44](), [tests/test_runner.py:166-167]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_main.hd5](tests/test_main.hd5)
- [tests/test_main2.hd5](tests/test_main2.hd5)
- [tests/test_main3.hd5](tests/test_main3.hd5)
- [tests/test_main4.hd5](tests/test_main4.hd5)
- [tests/test_modelica.py](tests/test_modelica.py)
- [tests/test_pd_convert.py](tests/test_pd_convert.py)
- [tests/test_runner.py](tests/test_runner.py)
- [tests/test_transforms.py](tests/test_transforms.py)

</details>



The OpenModelica Microgrid Gym testing framework provides comprehensive validation of the simulation environment, control agents, and utility functions. The test suite ensures system reliability through unit tests, integration tests, and regression testing using baseline data stored in HDF5 format.

For information about the core simulation components being tested, see [ModelicaEnv Simulation Environment](#2.1) and [Agent Framework](#2.2).

## Test Structure and Organization

The testing framework is organized into several categories of tests, each targeting different aspects of the system:

```mermaid
graph TB
    TestSuite["Test Suite"]
    
    UnitTests["Unit Tests"]
    IntegrationTests["Integration Tests"] 
    RegressionTests["Regression Tests"]
    
    ModelicaTests["test_modelica.py<br/>Environment Testing"]
    RunnerTests["test_runner.py<br/>Agent-Environment Testing"]
    TransformTests["test_transforms.py<br/>Utility Function Testing"]
    
    BaselineData["HDF5 Baseline Data"]
    TestMain["test_main.hd5"]
    TestMain2["test_main2.hd5"]
    TestMain3["test_main3.hd5"]
    TestMain4["test_main4.hd5"]
    
    TestSuite --> UnitTests
    TestSuite --> IntegrationTests
    TestSuite --> RegressionTests
    
    UnitTests --> TransformTests
    UnitTests --> ModelicaTests
    IntegrationTests --> RunnerTests
    RegressionTests --> BaselineData
    
    BaselineData --> TestMain
    BaselineData --> TestMain2
    BaselineData --> TestMain3
    BaselineData --> TestMain4
    
    RunnerTests --> BaselineData
```

Sources: [tests/test_modelica.py](), [tests/test_runner.py](), [tests/test_transforms.py](), [tests/test_main.hd5](), [tests/test_main2.hd5](), [tests/test_main3.hd5](), [tests/test_main4.hd5]()

## Environment Testing

The `test_modelica.py` module provides fundamental testing of the `ModelicaEnv` class, focusing on basic environment operations and state consistency.

### Test Fixtures and Environment Setup

```mermaid
graph LR
    EnvFixture["env() fixture"]
    InitEnvFixture["initialized_env() fixture"]
    
    GymMake["gym.make()"]
    ModelicaEnv["ModelicaEnv_test-v1"]
    
    TestFMU["omg_grid/test.fmu"]
    NetConfig["net/net_test.yaml"]
    ModelParams["model_params"]
    
    EnvFixture --> GymMake
    InitEnvFixture --> GymMake
    GymMake --> ModelicaEnv
    
    ModelicaEnv --> TestFMU
    ModelicaEnv --> NetConfig
    InitEnvFixture --> ModelParams
```

The testing framework uses pytest fixtures to create standardized environment instances:

- `env()` fixture: Creates a default environment with zero initial conditions
- `initialized_env()` fixture: Creates an environment with specific initial capacitor voltages (200V) and inductor currents (5A)

Sources: [tests/test_modelica.py:11-33]()

### Core Environment Tests

| Test Function | Purpose | Validation Method |
|---------------|---------|-------------------|
| `test_reset()` | Verifies environment reset behavior | Compares reset output to expected array |
| `test_step()` | Tests single simulation step | Validates observations, rewards, and done flags |
| `test_proper_reset()` | Ensures deterministic reset behavior | Compares state consistency across resets |
| `test_reset_after_init()` | Validates initial condition setting | Checks model observations match initial parameters |

The tests use deterministic seeding (`np.random.seed(1)`) to ensure reproducible results and employ pytest's `approx()` function for floating-point comparisons.

Sources: [tests/test_modelica.py:36-92]()

## Integration Testing

The `test_runner.py` module performs high-level integration testing of the complete agent-environment interaction loop, focusing on system-level behavior and regression testing.

### Agent Configuration Testing

```mermaid
graph TB
    AgentFixture["agent() fixture"]
    AgentUndersample["agent_undersample() fixture"]
    
    ControllerSetup["Controller Setup"]
    MutableParams["MutableFloat Parameters"]
    
    MasterController["MultiPhaseDQ0PIPIController"]
    SlaveController["MultiPhaseDQCurrentController"]
    
    PIParams["PI_params"]
    DroopParams["DroopParams"]
    PLLParams["PLLParams"]
    
    StaticControlAgent["StaticControlAgent"]
    
    AgentFixture --> ControllerSetup
    AgentUndersample --> ControllerSetup
    
    ControllerSetup --> MutableParams
    ControllerSetup --> MasterController
    ControllerSetup --> SlaveController
    
    MasterController --> PIParams
    MasterController --> DroopParams
    SlaveController --> PIParams
    SlaveController --> PLLParams
    
    MasterController --> StaticControlAgent
    SlaveController --> StaticControlAgent
```

The integration tests create complex agent configurations with multiple controllers and mutable parameters to test parameter optimization scenarios.

Sources: [tests/test_runner.py:21-106]()

### Regression Testing with HDF5 Baselines

The framework employs HDF5 files to store baseline simulation trajectories for regression testing:

| Baseline File | Test Scenario | Purpose |
|---------------|---------------|---------|
| `test_main.hd5` | Standard agent run | Primary regression baseline |
| `test_main2.hd5` | Parameter change test | Validates parameter modification effects |
| `test_main3.hd5` | Random agent test | Tests with stochastic agent behavior |
| `test_main4.hd5` | Undersampled control | Tests controller subsampling |

```mermaid
sequenceDiagram
    participant Test as "Test Function"
    participant Runner as "Runner"
    participant Env as "Environment"
    participant Agent as "Agent"
    participant HDF5 as "HDF5 Baseline"
    
    Test->>Runner: "Create runner with agent and env"
    Test->>Runner: "runner.run(1)"
    Runner->>Agent: "Get actions"
    Runner->>Env: "Execute simulation steps"
    Env->>Runner: "Return trajectory data"
    Runner->>Test: "Complete simulation"
    Test->>HDF5: "Load baseline data"
    Test->>Test: "Compare trajectories with approx()"
    Test->>Test: "Assert within tolerance"
```

Sources: [tests/test_runner.py:121-183]()

## Utility Function Testing

The `test_transforms.py` module validates mathematical utility functions used throughout the system, particularly coordinate transformations and power calculations.

### Transformation Function Tests

```mermaid
graph LR
    SeedFixture["seed() fixture"]
    RandomData["np.random.random()"]
    
    InstPower["test_inst_power()"]
    InstReactive["test_inst_reactive()"]
    InstRMS["test_inst_rms()"]
    
    CoordTransforms["Coordinate Transforms"]
    DQ0ToABC["test_dq0_to_abc()"]
    ABCToDQ0["test_abc_to_dq0()"]
    
    SeedFixture --> RandomData
    RandomData --> InstPower
    RandomData --> InstReactive
    RandomData --> InstRMS
    RandomData --> CoordTransforms
    
    CoordTransforms --> DQ0ToABC
    CoordTransforms --> ABCToDQ0
```

Each test function validates specific mathematical operations with deterministic inputs:

- Power calculations: `inst_power()`, `inst_reactive()`
- Signal processing: `inst_rms()`
- Coordinate transformations: `dq0_to_abc()`, `abc_to_dq0()`

Sources: [tests/test_transforms.py:8-32]()

## Test Execution and Validation

### Pytest Integration

The testing framework leverages pytest features for robust test execution:

```mermaid
graph TB
    PytestFramework["pytest Framework"]
    
    Fixtures["Fixtures"]
    Approx["approx() Comparisons"]
    Seeding["Deterministic Seeding"]
    
    EnvFixtures["Environment Fixtures"]
    AgentFixtures["Agent Fixtures"]
    SeedFixtures["Seed Fixtures"]
    
    FloatComparison["Floating Point Comparison"]
    ArrayComparison["Array Comparison"]
    ToleranceSettings["Tolerance Settings"]
    
    PytestFramework --> Fixtures
    PytestFramework --> Approx
    PytestFramework --> Seeding
    
    Fixtures --> EnvFixtures
    Fixtures --> AgentFixtures  
    Fixtures --> SeedFixtures
    
    Approx --> FloatComparison
    Approx --> ArrayComparison
    Approx --> ToleranceSettings
```

### Baseline Data Management

The regression testing system stores and compares simulation trajectories:

- **Data Storage**: HDF5 format with pandas DataFrame serialization
- **Comparison Method**: Element-wise comparison with configurable tolerance
- **Trajectory Validation**: Full simulation state history comparison

The baseline comparison process validates that system behavior remains consistent across code changes, detecting potential regressions in simulation accuracy or agent performance.

Sources: [tests/test_runner.py:125-162](), [tests/test_main.hd5](), [tests/test_main2.hd5](), [tests/test_main3.hd5](), [tests/test_main4.hd5]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [AUTHORS.rst](AUTHORS.rst)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [requirements_dev.txt](requirements_dev.txt)

</details>



This document describes the build system, development workflow, and continuous integration pipeline for the OpenModelica Microgrid Gym repository. The build system encompasses dependency management, testing, documentation generation, and package distribution.

For information about the testing framework and test execution, see [Testing Framework](#7.1). For details about the project's directory structure and organization, see [Project Structure](#7.3).

## Overview

The build system is designed around standard Python packaging tools and GitHub Actions for continuous integration. It supports both development and production workflows, with automated testing, documentation generation, and package distribution.

### Build System Architecture

```mermaid
graph TB
    subgraph "Source Code"
        SRC["openmodelica_microgrid_gym/"]
        TESTS["tests/"]
        DOCS["docs/"]
        EXAMPLES["examples/"]
    end
    
    subgraph "Build Configuration"
        MAKEFILE["Makefile"]
        MANIFEST["MANIFEST.in"]
        REQ_DEV["requirements_dev.txt"]
        REQ_MAIN["requirements.txt"]
    end
    
    subgraph "CI/CD Pipeline"
        GH_ACTIONS[".github/workflows/build_and_test.yml"]
        BUILD_CODE["build-code job"]
        BUILD_DOC["build-doc job"]
    end
    
    subgraph "Development Tools"
        PYTEST["pytest"]
        SPHINX["Sphinx"]
        FLAKE8["flake8"]
        COVERAGE["coverage"]
    end
    
    subgraph "Distribution"
        WHEEL["*.whl"]
        SDIST["*.tar.gz"]
        PYPI["PyPI"]
        DOCS_SITE["GitHub Pages"]
    end
    
    MAKEFILE --> BUILD_CODE
    MAKEFILE --> BUILD_DOC
    GH_ACTIONS --> BUILD_CODE
    GH_ACTIONS --> BUILD_DOC
    
    BUILD_CODE --> PYTEST
    BUILD_CODE --> FLAKE8
    BUILD_CODE --> COVERAGE
    
    BUILD_DOC --> SPHINX
    BUILD_DOC --> DOCS_SITE
    
    SRC --> WHEEL
    SRC --> SDIST
    WHEEL --> PYPI
    SDIST --> PYPI
    
    TESTS --> PYTEST
    DOCS --> SPHINX
```

Sources: [.github/workflows/build_and_test.yml](), [Makefile](), [requirements_dev.txt](), [MANIFEST.in]()

## Continuous Integration Pipeline

The CI/CD pipeline is implemented using GitHub Actions and consists of two main jobs that run on every push and pull request to the `master` and `develop` branches.

### CI/CD Workflow Structure

```mermaid
graph LR
    subgraph "Triggers"
        PUSH["push to master/develop"]
        PR["pull_request"]
        MANUAL["workflow_dispatch"]
    end
    
    subgraph "Jobs"
        BUILD_CODE["build-code"]
        BUILD_DOC["build-doc"]
    end
    
    subgraph "build-code Steps"
        CHECKOUT1["actions/checkout@v2"]
        PYTHON["setup-python@v2"]
        CONDA["Add conda to PATH"]
        DEPS["Install dependencies"]
        TEST["pytest"]
    end
    
    subgraph "build-doc Steps"
        CHECKOUT2["actions/checkout@v2"]
        SPHINX_BUILD["sphinx-action@master"]
        COMMIT["Commit docs"]
        PUSH_DOCS["Push to gh-pages"]
    end
    
    PUSH --> BUILD_CODE
    PR --> BUILD_CODE
    MANUAL --> BUILD_CODE
    
    PUSH --> BUILD_DOC
    PR --> BUILD_DOC
    MANUAL --> BUILD_DOC
    
    BUILD_CODE --> CHECKOUT1
    CHECKOUT1 --> PYTHON
    PYTHON --> CONDA
    CONDA --> DEPS
    DEPS --> TEST
    
    BUILD_DOC --> CHECKOUT2
    CHECKOUT2 --> SPHINX_BUILD
    SPHINX_BUILD --> COMMIT
    COMMIT --> PUSH_DOCS
```

Sources: [.github/workflows/build_and_test.yml:3-8](), [.github/workflows/build_and_test.yml:10-34](), [.github/workflows/build_and_test.yml:35-64]()

### Build Environment

The build process uses the following environment configuration:

| Component | Version/Source |
|-----------|----------------|
| OS | `ubuntu-latest` |
| Python | `3.8` |
| Package Manager | `conda` + `pip` |
| Test Runner | `pytest` |
| Documentation | `Sphinx` |

The build installs dependencies in this order:
1. `pyfmi` from conda-forge
2. Main dependencies from `requirements.txt`
3. Package itself with `pip install .[all]`
4. Development dependencies from `requirements_dev.txt`
5. `pytest` from conda

Sources: [.github/workflows/build_and_test.yml:18-33]()

## Development Dependencies

Development dependencies are managed through `requirements_dev.txt` and support various aspects of the development workflow:

### Dependency Categories

| Category | Tools | Purpose |
|----------|-------|---------|
| Testing | `pytest>=5.2.2`, `pytest-cov`, `pytest-runner==5.1` | Unit testing and coverage |
| Documentation | `Sphinx==3.1`, `sphinx-autodoc-typehints>=1.11`, `sphinx_rtd_theme` | API docs and user guides |
| Scientific Computing | `safeopt>=0.16`, `GPy>=1.9.9`, `tables>=3.4.1` | SafeOpt optimization and data handling |
| Release Management | `bump2version==0.5.11`, `twine==1.14.0` | Version bumping and PyPI uploads |
| Development | `watchdog==0.9.0` | File watching for auto-rebuilds |

Sources: [requirements_dev.txt:1-16]()

## Build Commands

The `Makefile` provides standardized commands for common development tasks:

### Available Make Targets

```mermaid
graph TB
    subgraph "Cleaning"
        CLEAN["clean"]
        CLEAN_BUILD["clean-build"]
        CLEAN_PYC["clean-pyc"]
        CLEAN_TEST["clean-test"]
    end
    
    subgraph "Quality Assurance"
        LINT["lint"]
        TEST["test"]
        TEST_ALL["test-all"]
        COVERAGE["coverage"]
    end
    
    subgraph "Documentation"
        DOCS["docs"]
        SERVEDOCS["servedocs"]
    end
    
    subgraph "Distribution"
        DIST["dist"]
        RELEASE["release"]
        INSTALL["install"]
    end
    
    CLEAN --> CLEAN_BUILD
    CLEAN --> CLEAN_PYC
    CLEAN --> CLEAN_TEST
    
    LINT --> FLAKE8_CMD["flake8 openmodelica_microgrid_gym tests"]
    TEST --> PYTEST_CMD["pytest"]
    COVERAGE --> COV_RUN["coverage run --source openmodelica_microgrid_gym -m pytest"]
    
    DOCS --> SPHINX_APIDOC["sphinx-apidoc -o docs/ openmodelica_microgrid_gym"]
    SERVEDOCS --> WATCHMEDO["watchmedo shell-command"]
    
    DIST --> SDIST["python setup.py sdist"]
    DIST --> WHEEL["python setup.py bdist_wheel"]
    RELEASE --> TWINE["twine upload dist/*"]
```

Sources: [Makefile:29-86]()

### Key Development Commands

#### Testing
```bash
make test          # Run tests with pytest
make test-all      # Run tests with tox (all Python versions)
make coverage      # Generate coverage report
```

#### Code Quality
```bash
make lint          # Check style with flake8
make clean         # Remove all build artifacts
```

#### Documentation
```bash
make docs          # Generate Sphinx HTML documentation
make servedocs     # Watch for changes and rebuild docs
```

#### Distribution
```bash
make dist          # Build source and wheel distributions
make release       # Upload to PyPI
make install       # Install package locally
```

Sources: [Makefile:50-86]()

## Package Distribution

The package distribution system is configured through `MANIFEST.in` and setup scripts:

### Distribution Files

The `MANIFEST.in` file specifies which files to include in the source distribution:

| File Pattern | Purpose |
|-------------|---------|
| `AUTHORS.rst`, `CONTRIBUTING.rst`, `HISTORY.rst` | Project metadata |
| `LICENSE`, `README.rst` | Legal and documentation |
| `recursive-include tests *` | Test files |
| `recursive-include docs *.rst conf.py Makefile make.bat *.jpg *.png *.gif` | Documentation assets |

Excluded patterns:
- `__pycache__` directories
- `*.py[co]` compiled Python files

Sources: [MANIFEST.in:1-12]()

### Build Artifacts

The build system generates the following distribution formats:

```mermaid
graph LR
    subgraph "Source"
        SRC_CODE["Source Code"]
        SETUP_PY["setup.py"]
        MANIFEST["MANIFEST.in"]
    end
    
    subgraph "Build Process"
        SDIST_BUILD["python setup.py sdist"]
        WHEEL_BUILD["python setup.py bdist_wheel"]
    end
    
    subgraph "Artifacts"
        SDIST["*.tar.gz"]
        WHEEL["*.whl"]
    end
    
    subgraph "Distribution"
        PYPI_REPO["PyPI Repository"]
        LOCAL_INSTALL["Local Installation"]
    end
    
    SRC_CODE --> SDIST_BUILD
    SETUP_PY --> SDIST_BUILD
    MANIFEST --> SDIST_BUILD
    
    SRC_CODE --> WHEEL_BUILD
    SETUP_PY --> WHEEL_BUILD
    
    SDIST_BUILD --> SDIST
    WHEEL_BUILD --> WHEEL
    
    SDIST --> PYPI_REPO
    WHEEL --> PYPI_REPO
    WHEEL --> LOCAL_INSTALL
```

Sources: [Makefile:79-82](), [Makefile:76-77]()

## Documentation Build Process

Documentation is built automatically in the CI pipeline and can be generated locally using the make system:

### Documentation Pipeline

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant MAKE as "Makefile"
    participant SPHINX as "Sphinx"
    participant APIDOC as "sphinx-apidoc"
    participant BROWSER as "Browser"
    participant GH as "GitHub Actions"
    participant PAGES as "GitHub Pages"
    
    DEV->>MAKE: make docs
    MAKE->>APIDOC: sphinx-apidoc -o docs/ openmodelica_microgrid_gym
    MAKE->>SPHINX: make -C docs clean
    MAKE->>SPHINX: make -C docs html
    SPHINX->>BROWSER: Open docs/_build/html/index.html
    
    Note over GH,PAGES: Automated deployment
    GH->>SPHINX: Build documentation
    SPHINX->>GH: Generate HTML
    GH->>PAGES: Deploy to gh-pages branch
```

The documentation build process:
1. Removes old API documentation files
2. Generates new API docs from source code using `sphinx-apidoc`
3. Cleans previous build artifacts
4. Builds HTML documentation
5. Opens the result in a browser (local builds)
6. Deploys to GitHub Pages (CI builds)

Sources: [Makefile:65-71](), [.github/workflows/build_and_test.yml:39-63]()

## License and Legal

The project is licensed under the GNU General Public License v3.0, which is a copyleft license requiring derivative works to be distributed under the same license terms.

Sources: [LICENSE:1-10](), [MANIFEST.in:4]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/pictures/abc.png](docs/pictures/abc.png)
- [openmodelica_microgrid_gym/__init__.py](openmodelica_microgrid_gym/__init__.py)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [tests/__init__.py](tests/__init__.py)

</details>



This document provides an overview of the OpenModelica Microgrid Gym repository structure, including the package organization, build system configuration, and development artifacts. For information about the testing framework and CI/CD pipeline, see [Testing Framework](#7.1) and [Build System](#7.2).

## Repository Organization

The repository follows a standard Python package structure with additional components for FMU model integration and documentation generation.

### Top-Level Directory Structure

```mermaid
graph TB
    subgraph "Repository Root"
        setup["setup.py<br/>Package Configuration"]
        setupcfg["setup.cfg<br/>Build & Test Config"]
        gitignore[".gitignore<br/>VCS Exclusions"]
        req["requirements.txt<br/>Dependencies"]
        readme["README.rst<br/>Documentation"]
        history["HISTORY.rst<br/>Changelog"]
    end
    
    subgraph "Source Package"
        pkg["openmodelica_microgrid_gym/<br/>Main Package"]
        init["__init__.py<br/>Package Entry Point"]
        modules["*.py<br/>Core Modules"]
    end
    
    subgraph "Development"
        tests["tests/<br/>Test Suite"]
        docs["docs/<br/>Documentation"]
        examples["examples/<br/>Usage Examples"]
        experiments["experiments/<br/>Research Code"]
    end
    
    subgraph "Build Artifacts"
        dist["dist/<br/>Distribution Files"]
        build["build/<br/>Build Cache"]
        egg["*.egg-info/<br/>Package Metadata"]
        fmu["*.fmu<br/>Compiled Models"]
    end
    
    setup --> pkg
    setupcfg --> tests
    pkg --> init
    pkg --> modules
    
    style setup fill:#f9f
    style pkg fill:#bbf
    style tests fill:#bfb
    style dist fill:#ffb
```

Sources: [setup.py:1-57](), [setup.cfg:1-27](), [.gitignore:1-54](), [openmodelica_microgrid_gym/__init__.py:1-23]()

### Package Configuration

The main package configuration is defined in `setup.py` with additional build and test settings in `setup.cfg`.

```mermaid
graph LR
    subgraph "Package Definition"
        setup["setup.py"]
        name["name='openmodelica_microgrid_gym'"]
        version["version='0.4.0'"]
        author["author='LEA - Uni Paderborn'"]
        license["license='GNU General Public License v3'"]
        
        setup --> name
        setup --> version
        setup --> author
        setup --> license
    end
    
    subgraph "Dependencies"
        req["requirements.txt"]
        install["install_requires"]
        test["tests_require"]
        extras["extras_require"]
        
        req --> install
        setup --> test
        setup --> extras
    end
    
    subgraph "Entry Points"
        packages["packages=find_packages()"]
        data["include_package_data=True"]
        urls["project_urls"]
        
        setup --> packages
        setup --> data
        setup --> urls
    end
```

Sources: [setup.py:13-56](), [setup.cfg:17-25]()

## Build System Components

### Version Management

The project uses `bumpversion` for automated version management across multiple files.

```mermaid
graph TB
    subgraph "Version Configuration"
        cfg["setup.cfg<br/>[bumpversion]"]
        current["current_version = 0.4.0"]
        commit["commit = True"]
        tag["tag = True"]
        
        cfg --> current
        cfg --> commit
        cfg --> tag
    end
    
    subgraph "Version Targets"
        setuppy["setup.py<br/>version='{current_version}'"]
        initpy["__init__.py<br/>__version__ = '{current_version}'"]
        
        cfg --> setuppy
        cfg --> initpy
    end
```

Sources: [setup.cfg:1-12](), [setup.py:54](), [openmodelica_microgrid_gym/__init__.py:10]()

### Test Configuration

Testing is configured through `setup.cfg` with pytest as the test runner.

```mermaid
graph LR
    subgraph "Test Setup"
        tool["[tool:pytest]"]
        paths["testpaths = tests"]
        ignore["collect_ignore = ['setup.py']"]
        coverage["--cov=openmodelica_microgrid_gym"]
        
        tool --> paths
        tool --> ignore
        tool --> coverage
    end
    
    subgraph "Test Dependencies"
        test_req["test_requirements"]
        pytest["pytest>=3"]
        tables["tables>=3.4.1"]
        safeopt["safeopt>=0.16"]
        gpy["GPy>=1.9.9"]
        
        test_req --> pytest
        test_req --> tables
        test_req --> safeopt
        test_req --> gpy
    end
```

Sources: [setup.cfg:20-26](), [setup.py:18](), [tests/__init__.py:1]()

## Package Entry Points

The main package initializes gym environments and exposes core components.

```mermaid
graph TB
    subgraph "Package Imports"
        init["__init__.py"]
        agent["from .agents import Agent"]
        env["from .env import ModelicaEnv"]
        runner["from .execution import Runner"]
        
        init --> agent
        init --> env
        init --> runner
    end
    
    subgraph "Gym Registration"
        register["gym.envs.registration.register"]
        test_env["ModelicaEnv_test-v1"]
        prod_env["ModelicaEnv-v1"]
        
        init --> register
        register --> test_env
        register --> prod_env
    end
    
    subgraph "Environment Configuration"
        test_kwargs["log_level=DEBUG<br/>max_episode_steps=500<br/>viz_mode='episode'"]
        prod_kwargs["is_normalized=False"]
        
        test_env --> test_kwargs
        prod_env --> prod_kwargs
    end
```

Sources: [openmodelica_microgrid_gym/__init__.py:1-23]()

## Build Artifacts and Exclusions

The `.gitignore` file defines which build artifacts and temporary files are excluded from version control.

### FMU-Related Artifacts

```mermaid
graph TB
    subgraph "FMU Build Process"
        modelica["Modelica Models<br/>grid.mo"]
        script["create_fmu.mos<br/>Compilation Script"]
        fmu["grid.network.fmu<br/>Compiled Model"]
        
        modelica --> script
        script --> fmu
    end
    
    subgraph "Generated FMU Files"
        binaries["/fmu/binaries/win64/"]
        sources["/fmu/sources/"]
        makefiles["/fmu/*.makefile"]
        logs["/fmu/*.log"]
        cpp["/fmu/OMCpp*.cpp"]
        headers["/fmu/OMCpp*.h"]
        
        fmu --> binaries
        fmu --> sources
        fmu --> makefiles
        fmu --> logs
        fmu --> cpp
        fmu --> headers
    end
```

Sources: [.gitignore:16-53]()

### Python Build Artifacts

```mermaid
graph LR
    subgraph "Python Artifacts"
        pycache["__pycache__/"]
        mypy[".mypy_cache/"]
        coverage[".coverage"]
        
        pycache --> mypy
        mypy --> coverage
    end
    
    subgraph "Distribution Artifacts"
        egginfo["*.egg-info/"]
        dist["dist/"]
        build["build/"]
        eggs[".eggs/"]
        
        egginfo --> dist
        dist --> build
        build --> eggs
    end
    
    subgraph "Documentation"
        docs_build["docs/_build/"]
        
        docs_build
    end
```

Sources: [.gitignore:1-14]()

## Development Workflow

### Dependency Management

The project uses a multi-tier dependency structure for different use cases.

```mermaid
graph TB
    subgraph "Core Dependencies"
        req["requirements.txt"]
        install["install_requires"]
        
        req --> install
    end
    
    subgraph "Development Dependencies"
        setup_req["setup_requirements"]
        pytest_runner["pytest-runner"]
        
        setup_req --> pytest_runner
    end
    
    subgraph "Testing Dependencies"
        test_req["tests_require"]
        pytest["pytest>=3"]
        tables["tables>=3.4.1"]
        safeopt_test["safeopt>=0.16"]
        gpy_test["GPy>=1.9.9"]
        
        test_req --> pytest
        test_req --> tables
        test_req --> safeopt_test
        test_req --> gpy_test
    end
    
    subgraph "Optional Dependencies"
        extras["extras_require"]
        examples["examples"]
        safeopt_extra["safeopt>=0.16"]
        gpy_extra["GPy>=1.9.9"]
        
        extras --> examples
        examples --> safeopt_extra
        examples --> gpy_extra
    end
```

Sources: [setup.py:13-48]()

### Package Distribution

The package is configured for distribution with metadata and URLs.

```mermaid
graph LR
    subgraph "Package Metadata"
        name["name='openmodelica_microgrid_gym'"]
        description["description='OpenModelica Microgrid Gym'"]
        long_desc["long_description=readme + history"]
        keywords["keywords='openmodelica_microgrid_gym'"]
        
        name --> description
        description --> long_desc
        long_desc --> keywords
    end
    
    subgraph "URLs and Links"
        url["url='https://github.com/upb-lea/openmodelica-microgrid-gym'"]
        docs_url["Documentation: upb-lea.github.io/openmodelica-microgrid-gym/"]
        source_url["Source Code: github.com/upb-lea/openmodelica-microgrid-gym"]
        
        url --> docs_url
        docs_url --> source_url
    end
    
    subgraph "Classifiers"
        status["Development Status :: 3 - Alpha"]
        audience["Intended Audience :: Developers"]
        license_class["License :: OSI Approved :: GNU General Public License v3"]
        topic["Topic :: Scientific/Engineering"]
        
        status --> audience
        audience --> license_class
        license_class --> topic
    end
```

Sources: [setup.py:21-53]()

This structure provides a comprehensive foundation for development, testing, and distribution of the OpenModelica Microgrid Gym package, with clear separation of concerns between source code, build artifacts, and development tools.

---

# Page: FMU Models and OpenModelica

# FMU Models and OpenModelica

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omg_grid/create_fmu.mos](omg_grid/create_fmu.mos)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document covers the OpenModelica modeling framework and Functional Mock-up Unit (FMU) generation process used in the OpenModelica Microgrid Gym. It explains how physical microgrid models are created in OpenModelica, compiled into FMUs, and integrated with the Python simulation framework.

For information about how FMUs are loaded and interfaced with in Python, see [FMU Integration](#2.3). For details on specific grid model structures and components, see [Grid Models](#8.1). For the technical details of FMU compilation, see [FMU Generation](#8.2).

## OpenModelica Integration Architecture

The system uses OpenModelica as the physical modeling backend, with models compiled into FMUs that interface with Python through the PyFMI library. The FMI (Functional Mock-up Interface) standard enables co-simulation between the physical models and control algorithms.

### FMU Generation Workflow

```mermaid
graph TB
    subgraph "OpenModelica_Environment"
        GridMo["grid.mo<br/>Physical Model Library"]
        CreateScript["create_fmu.mos<br/>Compilation Script"]
        OMCompiler["OpenModelica Compiler<br/>omc"]
        
        GridMo --> CreateScript
        CreateScript --> OMCompiler
    end
    
    subgraph "FMU_Generation_Process"
        LoadModel["loadFile('grid.mo')"]
        SetOptions["setCommandLineOptions()"]
        TranslateFMU["translateModelFMU()"]
        
        LoadModel --> SetOptions
        SetOptions --> TranslateFMU
    end
    
    subgraph "Output_Artifacts"
        NetworkFMU["grid.network.fmu<br/>Compiled Model"]
        SourceCode["Generated C++ Code"]
        
        TranslateFMU --> NetworkFMU
        TranslateFMU --> SourceCode
    end
    
    subgraph "Python_Integration"
        PyFMI["PyFMI>=2.5<br/>FMI Interface"]
        PyFMIWrapper["PyFMI_Wrapper<br/>System Interface"]
        
        NetworkFMU --> PyFMI
        PyFMI --> PyFMIWrapper
    end
    
    OMCompiler --> LoadModel
    
    CreateScript -.->|"Commands"| LoadModel
    CreateScript -.->|"Configuration"| SetOptions
    CreateScript -.->|"Target Model"| TranslateFMU
```

Sources: [omg_grid/create_fmu.mos:1-7](), [requirements.txt:15]()

## FMU Compilation Process

The FMU generation is controlled by the `create_fmu.mos` script, which executes a series of OpenModelica commands to compile the physical models into a standardized FMU format.

### Compilation Command Sequence

```mermaid
sequenceDiagram
    participant Script as "create_fmu.mos"
    participant OM as "OpenModelica Compiler"
    participant GridModel as "grid.mo"
    participant FMU as "grid.network.fmu"
    
    Script->>OM: loadFile("grid.mo")
    OM->>GridModel: Load model library
    GridModel->>OM: Model definitions loaded
    
    Script->>OM: setCommandLineOptions("-d=newInst")
    Script->>OM: setCommandLineOptions("-d=initialization")
    Script->>OM: setCommandLineOptions("--simCodeTarget=Cpp")
    Script->>OM: setCommandLineOptions("-d=-disableDirectionalDerivatives")
    
    Script->>OM: translateModelFMU(grid.network, version="2.0", fmuType="me")
    OM->>FMU: Generate FMU 2.0 Model Exchange
    FMU->>Script: FMU compilation complete
    
    Script->>OM: getErrorString()
    OM->>Script: Return compilation status
```

Sources: [omg_grid/create_fmu.mos:1-7]()

## Compilation Configuration

The `create_fmu.mos` script configures the OpenModelica compiler with specific options for FMU generation:

| Configuration Option | Purpose |
|---------------------|---------|
| `loadFile("grid.mo")` | Load the physical model library |
| `-d=newInst` | Enable new instantiation algorithm |
| `-d=initialization` | Enable initialization debugging |
| `--simCodeTarget=Cpp` | Generate C++ simulation code |
| `-d=-disableDirectionalDerivatives` | Disable directional derivatives |
| `version="2.0"` | Generate FMI 2.0 compatible FMU |
| `fmuType="me"` | Model Exchange type FMU |

The target model `grid.network` is compiled into an FMU that can be loaded by PyFMI in the Python simulation framework.

Sources: [omg_grid/create_fmu.mos:1-7]()

## FMI Standard Integration

The system leverages the FMI (Functional Mock-up Interface) standard to enable seamless integration between OpenModelica models and Python control systems. The generated FMUs conform to FMI 2.0 Model Exchange specification.

### FMI Dependency Chain

```mermaid
graph LR
    subgraph "Standards_Layer"
        FMI20["FMI 2.0<br/>Standard"]
        ModelExchange["Model Exchange<br/>Interface"]
        
        FMI20 --> ModelExchange
    end
    
    subgraph "OpenModelica_Layer"
        GridNetwork["grid.network<br/>Modelica Model"]
        FMUFile["grid.network.fmu<br/>Compiled FMU"]
        
        GridNetwork --> FMUFile
    end
    
    subgraph "Python_Layer"
        PyFMILib["PyFMI>=2.5<br/>Python Library"]
        PyFMIWrapper["PyFMI_Wrapper<br/>System Interface"]
        ModelicaEnv["ModelicaEnv<br/>Gym Environment"]
        
        PyFMILib --> PyFMIWrapper
        PyFMIWrapper --> ModelicaEnv
    end
    
    ModelExchange --> FMUFile
    FMUFile --> PyFMILib
    
    FMI20 -.->|"Defines"| ModelExchange
    FMUFile -.->|"Implements"| ModelExchange
    PyFMILib -.->|"Supports"| ModelExchange
```

Sources: [omg_grid/create_fmu.mos:6](), [requirements.txt:15]()

## Error Handling and Diagnostics

The compilation script includes error checking after each critical operation using `getErrorString()` calls. This provides diagnostic information during the FMU generation process and helps identify compilation issues.

The error handling pattern follows OpenModelica's scripting conventions where each command can be followed by `getErrorString()` to capture any warnings or errors that occurred during execution.

Sources: [omg_grid/create_fmu.mos:1-7]()

---

# Page: Grid Models

# Grid Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_env.py](examples/basic_env.py)
- [examples/basic_env_norm.py](examples/basic_env_norm.py)
- [examples/plotting.py](examples/plotting.py)
- [examples/simple_agent.py](examples/simple_agent.py)
- [omg_grid/create_fmu.mos](omg_grid/create_fmu.mos)
- [omg_grid/grid.mo](omg_grid/grid.mo)
- [omg_grid/grid.network.fmu](omg_grid/grid.network.fmu)
- [omg_grid/grid.network_singleInverter.fmu](omg_grid/grid.network_singleInverter.fmu)
- [requirements.txt](requirements.txt)

</details>



This page documents the electrical grid models implemented in OpenModelica that form the physical foundation of the microgrid simulation environment. These models define the electrical components, their interconnections, and the complete network topologies available for simulation.

For information about compiling these models into FMUs, see [FMU Generation](#8.2). For details on how the Python simulation environment interfaces with these models, see [FMU Integration](#2.3).

## Grid Model Architecture

The grid models are organized in a hierarchical Modelica package structure within the `grid` package. The architecture follows a modular approach where basic electrical components are combined to create filters, loads, and inverters, which are then assembled into complete network topologies.

```mermaid
graph TD
    subgraph "grid Package"
        Components["grid.components<br/>Basic Electrical Elements"]
        Filter["grid.filter<br/>Filter Topologies"]
        Load["grid.load<br/>Load Models"]
        Inverter["grid.inverter<br/>Inverter Models"]
        Network["grid.network<br/>Complete Networks"]
    end
    
    Components --> Filter
    Components --> Load
    Components --> Inverter
    Filter --> Network
    Load --> Network
    Inverter --> Network
    
    subgraph "Basic Components"
        Resistor["resistor"]
        Capacitor["capacitor"]
        Inductor["inductor"]
    end
    
    subgraph "Filter Types"
        PI["pi"]
        LCL["lcl"]
        LC["lc"]
        LCLC["lclc"]
    end
    
    subgraph "Load Types"
        RL["rl"]
        RC["rc"]
        PQ["pqload"]
    end
    
    subgraph "Network Types"
        SingleInv["network_singleInverter"]
        MultiInv["network"]
    end
```

**Grid Model Package Structure**

Sources: [omg_grid/grid.mo:1-2]()

## Component Models

The foundation of the grid models consists of basic electrical components that implement standard circuit elements with configurable parameters.

### Basic Electrical Components

The `grid.components` package provides enhanced versions of standard Modelica electrical components:

| Component | Description | Key Parameters |
|-----------|-------------|----------------|
| `resistor` | Resistive element | `R` (resistance in Ohms) |
| `capacitor` | Capacitive element | `C` (capacitance in Farads) |
| `inductor` | Inductive element | `L` (inductance in Henries) |

These components extend the basic Modelica electrical library with additional features for microgrid applications.

```mermaid
graph LR
    subgraph "Component Interface"
        PinP["pin_p<br/>Positive Terminal"]
        PinN["pin_n<br/>Negative Terminal"]
        
        PinP --> Element["Electrical Element<br/>(R, L, or C)"]
        Element --> PinN
    end
    
    subgraph "Electrical Properties"
        Voltage["v = pin_p.v - pin_n.v"]
        Current["i = pin_p.i = -pin_n.i"]
    end
```

**Basic Component Interface**

Sources: [omg_grid/grid.mo:780-900]()

## Filter Models

Filter models combine inductors and capacitors to create common power electronics filter topologies used in inverter applications.

### Available Filter Types

```mermaid
graph TD
    subgraph "LC Filter"
        LC_L1["L1"] --> LC_C1["C1"]
        LC_L2["L2"] --> LC_C2["C2"] 
        LC_L3["L3"] --> LC_C3["C3"]
        LC_In["Input<br/>pin1,pin2,pin3"] --> LC_L1
        LC_In --> LC_L2
        LC_In --> LC_L3
        LC_C1 --> LC_Out["Output<br/>pin4,pin5,pin6"]
        LC_C2 --> LC_Out
        LC_C3 --> LC_Out
    end
    
    subgraph "LCL Filter"
        LCL_L1["L1"] --> LCL_C1["C1"]
        LCL_C1 --> LCL_L4["L4"]
        LCL_L2["L2"] --> LCL_C2["C2"]
        LCL_C2 --> LCL_L5["L5"]
        LCL_L3["L3"] --> LCL_C3["C3"]
        LCL_C3 --> LCL_L6["L6"]
    end
```

**Filter Topologies**

### Filter Parameters

Each filter type has configurable parameters for all inductors and capacitors:

- **LC Filter**: `L1`, `L2`, `L3` (inductances), `C1`, `C2`, `C3` (capacitances)
- **LCL Filter**: `L1`-`L6` (inductances), `C1`-`C3` (capacitances)
- **Pi Filter**: `L1`-`L3` (inductances), `C1`-`C6` (capacitances), `R1`-`R9` (resistances)
- **LCLC Filter**: `L1`-`L6` (inductances), `C1`-`C6` (capacitances), `R1`-`R12` (resistances)

Sources: [omg_grid/grid.mo:4-340]()

## Load Models

Load models represent electrical loads connected to the microgrid with different impedance characteristics.

### Load Types

```mermaid
graph TD
    subgraph "RL Load"
        RL_R["Resistor<br/>R1,R2,R3"] --> RL_L["Inductor<br/>L1,L2,L3"]
        RL_Input["3-Phase Input"] --> RL_R
        RL_L --> RL_Ground["Ground"]
    end
    
    subgraph "RC Load"
        RC_R["Resistor<br/>R1,R2,R3"] --> RC_C["Capacitor<br/>C1,C2,C3"]
        RC_Input["3-Phase Input"] --> RC_R
        RC_C --> RC_Ground["Ground"]
    end
    
    subgraph "PQ Load"
        PQ_Input["3-Phase Input"] --> PQ_Model["Constant Power<br/>P, Q"]
        PQ_Model --> PQ_Ground["Ground"]
    end
```

**Load Model Types**

### Load Parameters

| Load Type | Parameters | Description |
|-----------|------------|-------------|
| `rl` | `R1`-`R3`, `L1`-`L3` | Resistive-inductive load with separate R,L per phase |
| `rc` | `R1`-`R3`, `C1`-`C3` | Resistive-capacitive load with separate R,C per phase |
| `pqload` | `P`, `Q` | Constant power load with real and reactive power |

Sources: [omg_grid/grid.mo:460-600]()

## Inverter Models

Inverter models represent three-phase voltage source converters with controllable output voltages.

### Inverter Structure

```mermaid
graph TD
    subgraph "Inverter Model"
        Control["Control Inputs<br/>u1, u2, u3"] --> Gain["Gain Blocks<br/>gain1, gain2, gain3"]
        Gain --> Voltage["Voltage Sources<br/>signalVoltage1,2,3"]
        Voltage --> Output["3-Phase Output<br/>pin1, pin2, pin3"]
        DCBus["DC Bus<br/>v_DC"] --> Voltage
        Ground["Ground"] --> Voltage
    end
    
    subgraph "Control Interface"
        U1["u1"] --> G1["k1 * u1"]
        U2["u2"] --> G2["k2 * u2"]
        U3["u3"] --> G3["k3 * u3"]
    end
```

**Inverter Model Structure**

### Inverter Parameters

- `v_DC`: DC bus voltage (typically 1000V)
- `gain1.k`, `gain2.k`, `gain3.k`: Gain factors for each phase
- Control inputs `u1`, `u2`, `u3`: Normalized control signals (-1 to 1)

Sources: [omg_grid/grid.mo:600-760]()

## Network Models

Network models combine inverters, filters, and loads to create complete microgrid topologies that can be compiled into FMUs.

### Single Inverter Network

The `network_singleInverter` model represents a basic microgrid with one inverter:

```mermaid
graph LR
    subgraph "Single Inverter Network"
        Inv1["inverter1<br/>3-Phase Inverter"] --> LC1["lc1<br/>LC Filter"]
        LC1 --> RL1["rl1<br/>RL Load"]
        
        Control["Control Inputs<br/>i1p1, i1p2, i1p3"] --> Inv1
    end
    
    subgraph "FMU Interface"
        Inputs["Input Variables:<br/>i1p1, i1p2, i1p3"]
        States["State Variables:<br/>Capacitor voltages<br/>Inductor currents"]
        Outputs["Output Variables:<br/>All voltages & currents"]
    end
```

**Single Inverter Network Topology**

### Multi-Inverter Network

The `network` model supports multiple inverters with more complex topologies:

```mermaid
graph LR
    subgraph "Multi-Inverter Network"
        Inv1["inverter1"] --> LC1["lc1<br/>LC Filter"]
        Inv2["inverter2"] --> LC2["lc2<br/>LC Filter"]
        
        LC1 --> Common["Common Bus"]
        LC2 --> Common
        Common --> LCL1["lcl1<br/>LCL Filter"]
        LCL1 --> RL1["rl1<br/>RL Load"]
        
        Control1["i1p1, i1p2, i1p3"] --> Inv1
        Control2["i2p1, i2p2, i2p3"] --> Inv2
    end
```

**Multi-Inverter Network Topology**

Sources: [omg_grid/grid.mo:900-1200]()

## Model Parameters and Configuration

### Parameter Categories

The grid models use SI units for all parameters:

| Parameter Type | Units | Typical Ranges |
|----------------|-------|----------------|
| Resistance | Ohm (Ω) | 0.01 - 50 |
| Inductance | Henry (H) | 0.001 - 0.01 |
| Capacitance | Farad (F) | 1e-6 - 1e-4 |
| Voltage | Volt (V) | 100 - 1000 |
| Power | Watt (W) | 1000 - 10000 |

### Default Parameter Values

Common default values used in the models:

- **Filter inductances**: 0.001 - 0.002 H
- **Filter capacitances**: 1e-5 - 2e-5 F
- **Load resistances**: 10 - 50 Ω
- **Load inductances**: 0.001 H
- **DC bus voltage**: 1000 V

### FMU Variable Interface

The compiled FMU models expose the following variable types:

```mermaid
graph TD
    subgraph "FMU Variables"
        Inputs["Input Variables<br/>Control signals"]
        States["State Variables<br/>Capacitor voltages<br/>Inductor currents"]
        Outputs["Output Variables<br/>All node voltages<br/>All branch currents"]
        Parameters["Parameters<br/>Component values"]
    end
    
    subgraph "Variable Access"
        Inputs --> Control["Python Control<br/>env.step(action)"]
        States --> Solver["ODE Solver<br/>Internal state"]
        Outputs --> Observation["Observation<br/>env.observation"]
        Parameters --> Config["Model Configuration<br/>Fixed at compile time"]
    end
```

**FMU Variable Interface**

Sources: [omg_grid/grid.network.fmu:54-1000](), [omg_grid/grid.network_singleInverter.fmu:54-700]()

---

# Page: FMU Generation

# FMU Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/pictures/abc.png](docs/pictures/abc.png)
- [omg_grid/create_fmu.mos](omg_grid/create_fmu.mos)
- [requirements.txt](requirements.txt)
- [tests/__init__.py](tests/__init__.py)

</details>



This page documents the process of generating Functional Mock-up Units (FMUs) from OpenModelica models within the OpenModelica Microgrid Gym framework. FMUs serve as the compiled representation of physical microgrid models that can be executed by the Python simulation environment.

For information about using generated FMUs in simulations, see [FMU Integration](#2.3). For details about the underlying OpenModelica models, see [Grid Models](#8.1).

## Overview

FMUs (Functional Mock-up Units) are standardized, self-contained simulation models that encapsulate the physical behavior of microgrid components. In the OpenModelica Microgrid Gym architecture, FMUs act as the bridge between the OpenModelica modeling environment and the Python-based simulation framework.

```mermaid
graph TD
    subgraph "OpenModelica Environment"
        GridMo["grid.mo<br/>OpenModelica Model"]
        CreateScript["create_fmu.mos<br/>Compilation Script"]
        OMCompiler["OpenModelica Compiler"]
    end
    
    subgraph "Generated Artifacts"
        FMUFile["grid.network.fmu<br/>Compiled FMU"]
        ModelDesc["modelDescription.xml<br/>FMU Interface"]
        Binaries["Binary Libraries<br/>Platform-specific"]
        Sources["Generated C++ Sources<br/>OMCpp* files"]
    end
    
    subgraph "Python Framework"
        PyFMI["PyFMI_Wrapper"]
        ModelicaEnv["ModelicaEnv"]
    end
    
    GridMo --> CreateScript
    CreateScript --> OMCompiler
    OMCompiler --> FMUFile
    OMCompiler --> ModelDesc
    OMCompiler --> Binaries
    OMCompiler --> Sources
    
    FMUFile --> PyFMI
    PyFMI --> ModelicaEnv
```

**FMU Generation Process Overview**

Sources: [omg_grid/create_fmu.mos:1-7](), [.gitignore:16-53]()

## Generation Process

The FMU generation process is automated through the OpenModelica scripting interface. The primary compilation script orchestrates the entire build process from source models to executable FMUs.

### Compilation Script

The `create_fmu.mos` script configures the OpenModelica compiler and initiates FMU generation:

```mermaid
sequenceDiagram
    participant Script as "create_fmu.mos"
    participant OM as "OpenModelica Compiler"
    participant GridModel as "grid.mo"
    participant FMU as "grid.network.fmu"
    
    Script->>GridModel: "loadFile('grid.mo')"
    GridModel->>Script: "Model loaded"
    Script->>OM: "setCommandLineOptions('-d=newInst')"
    Script->>OM: "setCommandLineOptions('-d=initialization')"
    Script->>OM: "setCommandLineOptions('--simCodeTarget=Cpp')"
    Script->>OM: "setCommandLineOptions('-d=-disableDirectionalDerivatives')"
    Script->>OM: "translateModelFMU(grid.network, version='2.0', fmuType='me')"
    OM->>FMU: "Generate FMU package"
    FMU->>Script: "Compilation complete"
```

**FMU Compilation Sequence**

### Compiler Configuration

The compilation process applies specific OpenModelica compiler flags:

| Flag | Purpose |
|------|---------|
| `-d=newInst` | Enable new instantiation algorithm |
| `-d=initialization` | Enable initialization debugging |
| `--simCodeTarget=Cpp` | Generate C++ simulation code |
| `-d=-disableDirectionalDerivatives` | Disable directional derivatives computation |

The `translateModelFMU` function creates a Model Exchange (ME) type FMU with FMI version 2.0 specification.

Sources: [omg_grid/create_fmu.mos:1-7]()

## Build Artifacts

The FMU generation process produces multiple categories of files that are managed through the build system. The `.gitignore` configuration reveals the comprehensive set of generated artifacts.

### Generated File Categories

```mermaid
graph TB
    subgraph "Primary Output"
        FMU["grid.network.fmu<br/>Main FMU Package"]
    end
    
    subgraph "Platform Binaries"
        Win64["fmu/binaries/win64/<br/>Windows Libraries"]
    end
    
    subgraph "Source Code"
        Sources["fmu/sources/<br/>Generated C++ Sources"]
        OMCppFiles["OMCpp*.cpp<br/>Implementation Files"]
        OMCppHeaders["OMCpp*.h<br/>Header Files"]
    end
    
    subgraph "Build System"
        Makefile["*.makefile<br/>Build Configuration"]
        Logs["*.log<br/>Build Logs"]
        DefFiles["*.def<br/>Symbol Definitions"]
    end
    
    subgraph "Interface Description"
        ModelXML["modelDescription.xml<br/>FMU Interface"]
        InitXML["*_init.xml<br/>Initialization Data"]
    end
    
    FMU --> Win64
    FMU --> Sources
    FMU --> ModelXML
    Sources --> OMCppFiles
    Sources --> OMCppHeaders
    OMCppFiles --> Makefile
    Makefile --> Logs
    Makefile --> DefFiles
```

**FMU Build Artifacts Structure**

### Generated C++ Components

The OpenModelica compiler generates specific C++ modules for different simulation aspects:

| File Pattern | Purpose |
|-------------|---------|
| `OMCpp*Main.cpp` | Main simulation entry point |
| `OMCpp*Functions.cpp/h` | Model equations and functions |
| `OMCpp*Initialize.cpp/h` | Initialization routines |
| `OMCpp*Jacobian.cpp/h` | Jacobian matrix computation |
| `OMCpp*StateSelection.cpp/h` | State variable selection |
| `OMCpp*WriteOutput.cpp/h` | Output variable handling |
| `OMCpp*Mixed.cpp/h` | Mixed algebraic-differential equations |

Sources: [.gitignore:16-53]()

## Integration with Python Framework

The generated FMUs are consumed by the Python simulation framework through the PyFMI interface. This integration enables the execution of OpenModelica models within the OpenAI Gym environment.

### FMU Loading and Execution

```mermaid
graph LR
    subgraph "File System"
        FMUFile["grid.network.fmu"]
    end
    
    subgraph "Python Environment"
        PyFMI_Wrapper["PyFMI_Wrapper<br/>FMU Interface"]
        ModelicaEnv["ModelicaEnv<br/>Gym Environment"]
        NetworkConfig["Network Configuration<br/>YAML Files"]
    end
    
    subgraph "Simulation Runtime"
        FMUInstance["FMU Instance<br/>Loaded Model"]
        SimulationLoop["Simulation Loop<br/>Step Execution"]
    end
    
    FMUFile --> PyFMI_Wrapper
    NetworkConfig --> ModelicaEnv
    PyFMI_Wrapper --> ModelicaEnv
    ModelicaEnv --> FMUInstance
    FMUInstance --> SimulationLoop
```

**FMU Integration Architecture**

### Runtime Dependencies

The Python simulation framework requires specific dependencies to interface with generated FMUs:

| Component | Version | Purpose |
|-----------|---------|---------|
| PyFMI | >=2.5 | FMU loading and execution |
| NumPy | >=1.17.2 | Numerical computations |
| SciPy | >=1.3.1 | Scientific computing |

The PyFMI library provides the essential interface for loading FMU files, initializing simulation instances, and executing time-stepping operations within the Python environment.

Sources: [requirements.txt:15]()

## Build Process Management

The build system manages the complexity of FMU generation through automated processes that handle compilation, linking, and packaging. The extensive `.gitignore` configuration ensures that generated artifacts are properly excluded from version control while maintaining the source models.

### Artifact Lifecycle

Generated FMU artifacts follow a specific lifecycle:

1. **Compilation Phase**: OpenModelica generates C++ source files
2. **Build Phase**: Platform-specific binaries are compiled
3. **Packaging Phase**: All components are packaged into the FMU archive
4. **Runtime Phase**: Python framework loads and executes the FMU

The build system automatically cleans temporary files while preserving the final FMU package for simulation use.

Sources: [omg_grid/create_fmu.mos:1-7](), [.gitignore:16-53]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.rst](HISTORY.rst)
- [openmodelica_microgrid_gym/agents/agent.py](openmodelica_microgrid_gym/agents/agent.py)
- [openmodelica_microgrid_gym/agents/safeopt.py](openmodelica_microgrid_gym/agents/safeopt.py)
- [openmodelica_microgrid_gym/agents/staticctrl.py](openmodelica_microgrid_gym/agents/staticctrl.py)
- [openmodelica_microgrid_gym/env/modelica.py](openmodelica_microgrid_gym/env/modelica.py)
- [openmodelica_microgrid_gym/execution/runner.py](openmodelica_microgrid_gym/execution/runner.py)

</details>



This document provides comprehensive API documentation for all classes, methods, and interfaces in the OpenModelica Microgrid Gym framework. It covers the core simulation environment, agent framework, execution system, and utility components.

For high-level system overview and architecture, see [System Architecture](#1.1). For practical usage examples, see [Examples and Tutorials](#5). For network configuration specifics, see [Network API](#9.2).

## Core Environment API

### ModelicaEnv Class

The `ModelicaEnv` class implements the OpenAI Gym interface and serves as the primary simulation environment that wraps OpenModelica FMU models.

```mermaid
classDiagram
    class ModelicaEnv {
        +__init__(net, time_start, reward_fun, solver_method, max_episode_steps)
        +reset() np.ndarray
        +step(action) Tuple[np.ndarray, float, bool, dict]
        +render(mode) List[Figure]
        +close() Tuple[bool, Any]
        +is_done bool
        -_simulate() np.ndarray
        -_get_deriv(t, x) np.ndarray
        -_calc_jac(t, x) np.ndarray
        -_create_state(is_init) np.ndarray
        +model PyFMI_Wrapper
        +net Network
        +action_space Box
        +observation_space Box
        +history EmptyHistory
        +time_step_size float
        +max_episode_steps int
    }
    
    class gym_Env {
        <<interface>>
        +reset()
        +step(action)
        +render()
        +close()
    }
    
    ModelicaEnv --|> gym_Env
```

**Key Constructor Parameters:**
- `net`: Network configuration (path to YAML file or Network object)
- `time_start`: Simulation start time offset
- `reward_fun`: Reward function callback
- `solver_method`: Scipy solver method (default: 'LSODA')
- `max_episode_steps`: Maximum steps per episode
- `model_path`: Path to FMU file
- `viz_mode`: Visualization mode ('episode', 'step', or None)

**Core Methods:**
- `reset()`: Initializes environment and returns initial observation
- `step(action)`: Executes one simulation step with given action
- `render()`: Visualizes current state based on viz_mode
- `close()`: Cleanup and final rendering

Sources: [openmodelica_microgrid_gym/env/modelica.py:22-445]()

### Environment Initialization Flow

```mermaid
sequenceDiagram
    participant "User Code" as User
    participant "ModelicaEnv" as Env
    participant "PyFMI_Wrapper" as FMU
    participant "Network" as Net
    participant "scipy.integrate" as Solver

    User->>Env: "__init__(net, model_path, ...)"
    Env->>FMU: "PyFMI_Wrapper.load(model_path)"
    Env->>Net: "Network.load(net)"
    Env->>Env: "Setup action/observation spaces"
    
    User->>Env: "reset()"
    Env->>Net: "net.reset()"
    Env->>FMU: "model.setup(time_start, outputs, params)"
    Env->>Env: "_create_state(is_init=True)"
    Env->>User: "return observation"
    
    User->>Env: "step(action)"
    Env->>FMU: "model.set(**actions)"
    Env->>Env: "_simulate()"
    Env->>Solver: "solve_ivp(_get_deriv, interval, x0)"
    Solver->>Env: "solution"
    Env->>User: "obs, reward, done, info"
```

Sources: [openmodelica_microgrid_gym/env/modelica.py:98-136](), [openmodelica_microgrid_gym/env/modelica.py:259-287](), [openmodelica_microgrid_gym/env/modelica.py:289-367]()

## Agent Framework API

### Base Agent Class

The `Agent` class provides the abstract interface for all agent implementations.

```mermaid
classDiagram
    class Agent {
        +__init__(obs_varnames, history, env)
        +reset() void
        +act(obs) np.ndarray
        +observe(reward, terminated) void
        +measure(obs) np.ndarray
        +render() Figure
        +prepare_episode() void
        +has_improved bool
        +has_worsened bool
        +measurement_cols List[Union[List, str]]
        +obs_varnames List[str]
        +history EmptyHistory
        +env ModelicaEnv
    }
    
    class StaticControlAgent {
        +__init__(ctrls, obs_template, obs_varnames)
        +act(state) np.ndarray
        +observe(reward, terminated) void
        +measure(state) np.ndarray
        +prepare_episode() void
        +obs_template dict
        +controllers dict
        +episode_return float
    }
    
    class SafeOptAgent {
        +__init__(mutable_params, kernel, gp_params, ctrls, obs_template)
        +reset() void
        +observe(reward, terminated) void
        +update_params() void
        +render() Figure
        +prepare_episode() void
        +performance float
        +has_improved bool
        +has_worsened bool
        +params MutableParams
        +optimizer SafeOptSwarm
        +kernel Kern
    }
    
    Agent <|-- StaticControlAgent
    StaticControlAgent <|-- SafeOptAgent
```

**Agent Interface Methods:**
- `act(obs)`: Select action based on observation
- `observe(reward, terminated)`: Process environment feedback
- `measure(obs)`: Take measurements for environment augmentation
- `render()`: Visualize agent state/learning progress

Sources: [openmodelica_microgrid_gym/agents/agent.py:10-102]()

### StaticControlAgent

Implements basic controller-based agent without learning capabilities.

**Key Features:**
- `obs_template`: Maps observations to controller inputs
- `controllers`: Dictionary of Controller objects keyed by name
- `measure()`: Executes controller preparation and measurement

**ObsTemplate Structure:**
```python
obs_template = {
    'ctrl_name': [
        ['var1', 'var2'],  # Dynamic variables from observation
        np.array([1.0, 2.0])  # Static parameters
    ]
}
```

Sources: [openmodelica_microgrid_gym/agents/staticctrl.py:12-118]()

### SafeOptAgent

Extends StaticControlAgent with SafeOpt-based parameter optimization.

**Key Components:**
- `mutable_params`: Parameters to optimize
- `kernel`: GPy kernel for Gaussian process
- `gp_params`: GP configuration (bounds, noise_var, thresholds)
- `optimizer`: SafeOptSwarm instance
- `performance`: Normalized episode performance metric

**SafeOpt Integration:**
```python
# Performance calculation
performance = (episode_return - min_performance) / (initial_performance - min_performance)

# GP setup with safety constraints
gp = GPy.models.GPRegression(params, performance, kernel)
optimizer = SafeOptSwarm(gp, safe_threshold * performance, bounds=bounds)
```

Sources: [openmodelica_microgrid_gym/agents/safeopt.py:20-272]()

## Execution API

### Runner Class

The `Runner` class orchestrates the interaction between agents and environments across multiple episodes.

```mermaid
classDiagram
    class Runner {
        +__init__(agent, env, callback)
        +run(n_episodes, visualise) void
        +run_data dict
        +agent Agent
        +env ModelicaEnv
        +callback Callback
    }
    
    class Callback {
        <<interface>>
        +reset() void
        +__call__(cols, data) void
    }
    
    Runner --> Agent
    Runner --> ModelicaEnv
    Runner --> Callback
```

**Execution Flow:**
1. Agent reset and observation variable setup
2. Episode loop with environment reset
3. Step loop with agent-environment interaction
4. Performance tracking and visualization
5. Data collection in `run_data` dictionary

**Run Data Structure:**
- `'last_agent_plt'`: Final agent visualization
- `'best_env_plt'`: Best episode environment plots
- `'best_episode_idx'`: Index of best performing episode
- `'worst_env_plt'`: Worst episode environment plots
- `'worst_episode_idx'`: Index of worst performing episode

Sources: [openmodelica_microgrid_gym/execution/runner.py:10-80]()

### Execution Pattern

```mermaid
sequenceDiagram
    participant "Runner" as R
    participant "Agent" as A
    participant "ModelicaEnv" as E
    participant "Callback" as C

    R->>A: "reset()"
    R->>E: "history.cols = structured_cols + measurement_cols"
    
    loop "n_episodes"
        R->>E: "reset()"
        R->>C: "reset()"
        
        loop "max_episode_steps"
            R->>A: "observe(reward, done)"
            R->>A: "act(obs)"
            A->>R: "action"
            R->>E: "step(action)"
            E->>R: "obs, reward, done, info"
            R->>C: "__call__(cols, data)"
            
            alt "done"
                break
            end
        end
        
        R->>E: "close()"
        R->>A: "observe(reward, done)"
        R->>A: "render()"
        R->>R: "Update run_data"
    end
```

Sources: [openmodelica_microgrid_gym/execution/runner.py:35-80]()

## Key Interfaces and Patterns

### Observation Template Pattern

The `ObsTempl` class provides a flexible way to map environment observations to controller inputs.

```mermaid
graph TB
    subgraph "Environment Observation"
        obs["obs: np.ndarray"]
        cols["obs_varnames: List[str]"]
    end
    
    subgraph "ObsTemplate"
        template["obs_template: dict"]
        mapping["Variable name mapping"]
        static["Static parameters"]
    end
    
    subgraph "Controller Input"
        ctrl_params["Controller parameters"]
        ctrl_input["np.ndarray inputs"]
    end
    
    obs --> template
    cols --> mapping
    template --> ctrl_params
    mapping --> ctrl_input
    static --> ctrl_input
```

**Usage Pattern:**
```python
# Template definition
obs_template = {
    'voltage_ctrl': [['v_a', 'v_b', 'v_c'], np.array([reference_voltage])],
    'current_ctrl': [['i_a', 'i_b', 'i_c']]
}

# Runtime application
tmpl = ObsTempl(obs_varnames, template['voltage_ctrl'])
params = tmpl.fill(observation)  # Returns [voltage_values, reference_voltage]
```

Sources: [openmodelica_microgrid_gym/agents/staticctrl.py:42-51]()

### History and Measurement System

```mermaid
graph LR
    subgraph "Environment"
        env_state["Environment State"]
        env_obs["Raw Observations"]
    end
    
    subgraph "Agent"
        agent_measure["Agent.measure()"]
        agent_data["Agent Measurements"]
    end
    
    subgraph "History Storage"
        history["Environment History"]
        structured["Structured Columns"]
        measurements["Measurement Columns"]
    end
    
    env_obs --> agent_measure
    agent_measure --> agent_data
    env_state --> history
    agent_data --> measurements
    history --> structured
    measurements --> structured
```

**History Column Structure:**
- Environment variables: Direct FMU outputs
- Agent measurements: Controller states, PLL outputs, etc.
- Structured organization: Grouped by component/controller

Sources: [openmodelica_microgrid_gym/execution/runner.py:42-46](), [openmodelica_microgrid_gym/agents/staticctrl.py:87-99]()

### Action Space and Normalization

The framework uses normalized action spaces with automatic clipping:

```python
# Action space definition
action_space = gym.spaces.Box(low=np.full(n_inputs, -1), high=np.full(n_inputs, 1))

# Action processing in step()
action = np.clip(action, self.action_space.low, self.action_space.high)
```

**Action Flow:**
1. Agent generates normalized actions [-1, 1]
2. Environment clips actions to valid range
3. Optional action delay buffering
4. Mapping to FMU input variables
5. Network parameter augmentation

Sources: [openmodelica_microgrid_gym/env/modelica.py:175-178](), [openmodelica_microgrid_gym/env/modelica.py:321-342]()

---

# Page: Environment API

# Environment API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.rst](CONTRIBUTING.rst)
- [HISTORY.rst](HISTORY.rst)
- [openmodelica_microgrid_gym/agents/agent.py](openmodelica_microgrid_gym/agents/agent.py)
- [openmodelica_microgrid_gym/agents/safeopt.py](openmodelica_microgrid_gym/agents/safeopt.py)
- [openmodelica_microgrid_gym/agents/staticctrl.py](openmodelica_microgrid_gym/agents/staticctrl.py)
- [openmodelica_microgrid_gym/env/modelica.py](openmodelica_microgrid_gym/env/modelica.py)
- [openmodelica_microgrid_gym/env/pyfmi.py](openmodelica_microgrid_gym/env/pyfmi.py)
- [openmodelica_microgrid_gym/execution/runner.py](openmodelica_microgrid_gym/execution/runner.py)

</details>



This document provides comprehensive API documentation for the core environment classes in OpenModelica Microgrid Gym. The Environment API defines the simulation environment interface that wraps OpenModelica FMU models into an OpenAI Gym-compatible format.

For information about network configuration and component management, see [Network API](#9.2). For utility functions and transformations, see [Utilities API](#9.3). For basic usage examples, see [Basic Usage](#5.1).

## Overview

The Environment API consists of two primary classes that work together to provide a simulation environment:

- `ModelicaEnv` - The main OpenAI Gym environment wrapper
- `PyFMI_Wrapper` - Low-level interface to FMU models using PyFMI

## Class Architecture

The following diagram shows the core classes and their relationships:

```mermaid
classDiagram
    class ModelicaEnv {
        +gym.Env
        +model: PyFMI_Wrapper
        +net: Network
        +history: EmptyHistory
        +action_space: gym.spaces.Box
        +observation_space: gym.spaces.Box
        +reset() np.ndarray
        +step(action) Tuple
        +render() List[Figure]
        +close() Tuple
        +is_done: bool
        -_simulate() np.ndarray
        -_create_state() np.ndarray
    }
    
    class PyFMI_Wrapper {
        +model: FMUModel
        +load(path) PyFMI_Wrapper
        +setup(time_start, output_names, model_params)
        +obs: np.ndarray
        +states: np.ndarray
        +deriv: np.ndarray
        +time: float
        +set(**kwargs)
        +set_params(**kwargs)
        +jacc() np.ndarray
    }
    
    class Network {
        +ts: float
        +reset()
        +augment(state, time) Tuple
        +params(action) Dict
        +risk() float
        +in_vars() List[str]
        +out_vars() List[str]
    }
    
    class EmptyHistory {
        +cols: List[str]
        +reset()
        +append(data)
        +last() np.ndarray
        +df: DataFrame
    }
    
    ModelicaEnv --> PyFMI_Wrapper : "uses"
    ModelicaEnv --> Network : "configures"
    ModelicaEnv --> EmptyHistory : "stores data"
    PyFMI_Wrapper --> "FMU Model" : "wraps"
```

Sources: [openmodelica_microgrid_gym/env/modelica.py:22-445](), [openmodelica_microgrid_gym/env/pyfmi.py:12-92]()

## ModelicaEnv Class

The `ModelicaEnv` class is the primary interface for creating and managing microgrid simulation environments. It extends `gym.Env` to provide OpenAI Gym compatibility.

### Constructor Parameters

The `ModelicaEnv` constructor accepts numerous configuration parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `net` | `Union[str, Network]` | Network configuration file path or Network object |
| `time_start` | `float` | Simulation start time in seconds |
| `reward_fun` | `Callable` | Function to calculate episode rewards |
| `abort_reward` | `Optional[float]` | Reward returned on episode abort |
| `is_normalized` | `bool` | Whether to normalize observations |
| `max_episode_steps` | `Optional[int]` | Maximum steps per episode |
| `model_params` | `Optional[Dict]` | FMU model parameters |
| `model_path` | `str` | Path to FMU file |
| `viz_mode` | `Optional[str]` | Visualization mode ('episode', 'step', None) |
| `viz_cols` | `Optional[Union[str, List]]` | Columns to visualize |
| `history` | `EmptyHistory` | History storage object |
| `action_time_delay` | `int` | Action delay in timesteps |
| `obs_output` | `List[str]` | Observation output variables |

Sources: [openmodelica_microgrid_gym/env/modelica.py:30-98]()

### Core Methods

#### reset()

Resets the environment to its initial state and returns the first observation.

```python
def reset(self) -> np.ndarray
```

The reset process:
1. Calls `net.reset()` to reset network components
2. Executes `on_episode_reset_callback()` if provided
3. Sets up the simulation time interval
4. Calls `model.setup()` to initialize the FMU
5. Resets history and failure flags
6. Returns initial observation

Sources: [openmodelica_microgrid_gym/env/modelica.py:259-287]()

#### step()

Executes one simulation step with the given action.

```python
def step(self, action: Sequence) -> Tuple[np.ndarray, float, bool, Mapping]
```

The step process:
1. Validates and clips action to action space bounds
2. Handles action time delay using delay buffer
3. Sets model inputs using `model.set()`
4. Updates model parameters with `model.set_params()`
5. Executes simulation via `_simulate()`
6. Calculates reward using the reward function
7. Updates simulation time interval
8. Returns observation, reward, done flag, and info dict

Sources: [openmodelica_microgrid_gym/env/modelica.py:289-367]()

#### render()

Renders the environment state for visualization.

```python
def render(self, mode: str = 'human', close: bool = False) -> List[Figure]
```

Supports three visualization modes:
- `'episode'`: Renders plots after episode completion
- `'step'`: Renders plots after each step
- `None`: Disables visualization

Sources: [openmodelica_microgrid_gym/env/modelica.py:385-434]()

### Properties

#### is_done

Determines if the current episode has terminated.

```python
@property
def is_done(self) -> bool
```

Returns `True` if:
- Risk level exceeds threshold (`_failed` is True)
- Simulation time exceeds `time_end`

Sources: [openmodelica_microgrid_gym/env/modelica.py:246-257]()

#### action_space and observation_space

Defines the valid action and observation spaces for OpenAI Gym compatibility.

- `action_space`: `gym.spaces.Box` with bounds [-1, 1] for each input
- `observation_space`: `gym.spaces.Box` with bounds [-inf, inf] for each output

Sources: [openmodelica_microgrid_gym/env/modelica.py:175-178]()

## PyFMI_Wrapper Class

The `PyFMI_Wrapper` class provides a simplified interface to FMU models using the PyFMI library.

### Class Methods

#### load()

Loads an FMU model from a file path.

```python
@classmethod
def load(cls, path: str) -> PyFMI_Wrapper
```

Creates a log file with timestamp and model name for debugging.

Sources: [openmodelica_microgrid_gym/env/pyfmi.py:18-24]()

#### setup()

Initializes the FMU model for simulation.

```python
def setup(self, time_start: float, output_names: List[str], 
          model_params: Dict[str, Callable])
```

The setup process:
1. Resets and initializes the FMU model
2. Sets initial parameter values from `model_params`
3. Handles discrete event iterations
4. Enters continuous time mode
5. Precalculates output variable indices for efficiency

Sources: [openmodelica_microgrid_gym/env/pyfmi.py:26-50]()

### Properties

#### obs

Returns current model outputs.

```python
@property
def obs(self) -> np.ndarray
```

Sources: [openmodelica_microgrid_gym/env/pyfmi.py:53-54]()

#### states

Gets/sets continuous states of the FMU model.

```python
@property
def states(self) -> np.ndarray

@states.setter
def states(self, val: np.ndarray)
```

Sources: [openmodelica_microgrid_gym/env/pyfmi.py:57-62]()

#### deriv

Returns current state derivatives.

```python
@property
def deriv(self) -> np.ndarray
```

Sources: [openmodelica_microgrid_gym/env/pyfmi.py:65-66]()

#### time

Gets/sets simulation time.

```python
@property
def time(self) -> float

@time.setter
def time(self, val: float)
```

Sources: [openmodelica_microgrid_gym/env/pyfmi.py:69-74]()

## Simulation Flow

The following diagram illustrates the simulation execution flow:

```mermaid
sequenceDiagram
    participant User
    participant ModelicaEnv
    participant PyFMI_Wrapper
    participant Network
    participant History
    
    User->>ModelicaEnv: "reset()"
    ModelicaEnv->>Network: "reset()"
    ModelicaEnv->>PyFMI_Wrapper: "setup(time_start, outputs, params)"
    PyFMI_Wrapper->>PyFMI_Wrapper: "model.reset()"
    PyFMI_Wrapper->>PyFMI_Wrapper: "model.initialize()"
    ModelicaEnv->>History: "reset()"
    ModelicaEnv->>User: "initial_observation"
    
    loop "Episode Steps"
        User->>ModelicaEnv: "step(action)"
        ModelicaEnv->>PyFMI_Wrapper: "set(**input_values)"
        ModelicaEnv->>PyFMI_Wrapper: "set_params(**params)"
        ModelicaEnv->>ModelicaEnv: "_simulate()"
        ModelicaEnv->>PyFMI_Wrapper: "get states, derivatives"
        ModelicaEnv->>Network: "augment(state, time)"
        ModelicaEnv->>Network: "risk()"
        ModelicaEnv->>History: "append(data)"
        ModelicaEnv->>User: "obs, reward, done, info"
        
        alt "Episode Done"
            User->>ModelicaEnv: "render(close=True)"
            ModelicaEnv->>User: "plots"
        end
    end
```

Sources: [openmodelica_microgrid_gym/env/modelica.py:259-287](), [openmodelica_microgrid_gym/env/modelica.py:289-367]()

## Integration with Other Components

The Environment API integrates with several other system components:

### Agent Integration

The environment works with agents through the standard OpenAI Gym interface:

```mermaid
graph LR
    Agent["Agent"] --> |"act(obs)"| ModelicaEnv["ModelicaEnv"]
    ModelicaEnv --> |"obs, reward, done, info"| Agent
    Agent --> |"measure(obs)"| ModelicaEnv
    ModelicaEnv --> |"history.cols"| Agent
    
    subgraph "Agent Types"
        StaticControlAgent["StaticControlAgent"]
        SafeOptAgent["SafeOptAgent"]
    end
```

Sources: [openmodelica_microgrid_gym/execution/runner.py:35-80]()

### Network Integration

The environment delegates network-specific operations to the Network class:

```mermaid
graph TD
    ModelicaEnv --> |"net.reset()"| Network
    ModelicaEnv --> |"net.augment(state, time)"| Network
    ModelicaEnv --> |"net.risk()"| Network
    ModelicaEnv --> |"net.params(action)"| Network
    ModelicaEnv --> |"net.in_vars()"| Network
    ModelicaEnv --> |"net.out_vars()"| Network
    
    Network --> |"normalized/raw outputs"| ModelicaEnv
    Network --> |"risk level [0,1]"| ModelicaEnv
    Network --> |"parameter updates"| ModelicaEnv
```

Sources: [openmodelica_microgrid_gym/env/modelica.py:121-147]()

### History Integration

The environment stores simulation data in a history object:

```mermaid
graph LR
    ModelicaEnv --> |"history.reset()"| History["EmptyHistory"]
    ModelicaEnv --> |"history.append(data)"| History
    ModelicaEnv --> |"history.cols"| History
    History --> |"structured_cols()"| ModelicaEnv
    History --> |"df (DataFrame)"| Visualization["Visualization"]
```

Sources: [openmodelica_microgrid_gym/env/modelica.py:140-144](), [openmodelica_microgrid_gym/env/modelica.py:280-287]()

## Error Handling and Safety

The Environment API includes several safety mechanisms:

### Action Clipping

Actions are automatically clipped to the valid action space bounds:

```python
action = np.clip(action, self.action_space.low, self.action_space.high)
```

Sources: [openmodelica_microgrid_gym/env/modelica.py:321]()

### Risk Assessment

The environment monitors risk levels and terminates episodes when safety thresholds are exceeded:

```python
risk = self.net.risk()
self._failed = risk >= 1 or reward is None or np.isnan(reward) or (np.isinf(reward) and reward < 0)
```

Sources: [openmodelica_microgrid_gym/env/modelica.py:343](), [openmodelica_microgrid_gym/env/modelica.py:359]()

### Parameter Validation

Model parameters are validated and None values are filtered to prevent initialization errors:

```python
params = {k: v for k, v in params.items() if v is not None}
```

Sources: [openmodelica_microgrid_gym/env/modelica.py:340]()

---

# Page: Network API

# Network API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/network_callbacks.py](examples/network_callbacks.py)
- [net/net_singleinverter.yaml](net/net_singleinverter.yaml)
- [openmodelica_microgrid_gym/aux_ctl/base.py](openmodelica_microgrid_gym/aux_ctl/base.py)
- [openmodelica_microgrid_gym/net/__init__.py](openmodelica_microgrid_gym/net/__init__.py)
- [openmodelica_microgrid_gym/net/base.py](openmodelica_microgrid_gym/net/base.py)
- [openmodelica_microgrid_gym/net/components.py](openmodelica_microgrid_gym/net/components.py)
- [tests/net/test_net.py](tests/net/test_net.py)

</details>



The Network API provides the core component system for modeling microgrid topologies and their behavior within the OpenModelica Microgrid Gym. This API enables users to define, configure, and interact with microgrid components such as inverters, loads, and their interconnections through YAML configuration files and Python component classes.

For information about the simulation environment that uses these network components, see [Environment API](#9.1). For utility functions used with network components, see [Utilities API](#9.3).

## Network Class

The `Network` class serves as the central orchestrator for component management, configuration loading, and simulation state augmentation.

### Core Network Interface

```mermaid
graph TB
    subgraph "Network Class API"
        NetworkClass["Network"]
        LoadMethod["load()"]
        AugmentMethod["augment()"]
        ParamsMethod["params()"]
        ResetMethod["reset()"]
        RiskMethod["risk()"]
        
        NetworkClass --> LoadMethod
        NetworkClass --> AugmentMethod
        NetworkClass --> ParamsMethod
        NetworkClass --> ResetMethod
        NetworkClass --> RiskMethod
    end
    
    subgraph "Configuration System"
        YAMLConfig["YAML Configuration"]
        ComponentFactory["Component Factory"]
        ValidationLayer["Validation Layer"]
        
        YAMLConfig --> ValidationLayer
        ValidationLayer --> ComponentFactory
    end
    
    subgraph "Component Management"
        ComponentList["components: List[Component]"]
        ComponentLookup["__getitem__()"]
        VariableMapping["Variable Mapping"]
        
        ComponentList --> ComponentLookup
        ComponentList --> VariableMapping
    end
    
    LoadMethod --> YAMLConfig
    ComponentFactory --> ComponentList
    AugmentMethod --> ComponentList
```

**Network Configuration Loading**

The `Network.load()` method instantiates networks from YAML configuration files:

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `load(configurl)` | `configurl: str` | `Network` | Loads network from YAML configuration |
| `__init__(ts, v_nom, freq_nom)` | `ts: float`, `v_nom: Union[int,str]`, `freq_nom: float` | - | Initialize network with simulation parameters |

**Runtime Operations**

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `augment(state, t)` | `state: np.ndarray`, `t: float` | `Tuple[np.ndarray]` | Augments simulation state with component calculations |
| `params(actions)` | `actions` | `dict` | Collects component parameters for simulation |
| `reset()` | - | `None` | Resets all components to initial state |
| `risk()` | - | `float` | Returns maximum risk across all components |

**Variable Management**

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `in_vars()` | - | `List[str]` | Returns flattened list of input variable names |
| `out_vars(with_aug, flattened)` | `with_aug: bool`, `flattened: bool` | `List[str]` | Returns output variable names |
| `__getitem__(item)` | `item: str` | `Component` | Retrieve component by ID |

Sources: [openmodelica_microgrid_gym/net/base.py:163-310]()

## Component Base Class

The `Component` base class defines the interface that all network components must implement.

### Component Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Initialization
    Initialization --> Configuration : __init__()
    Configuration --> VariableMapping : set_outidx()
    VariableMapping --> Ready
    
    Ready --> Simulation : augment()
    Simulation --> StateUpdate : fill_tmpl()
    StateUpdate --> Calculation : calculate()
    Calculation --> Normalization : normalize()
    Normalization --> DataExtraction : extract_data()
    DataExtraction --> Ready
    
    Ready --> Reset : reset()
    Reset --> Ready
    
    Ready --> [*]
```

**Component Interface**

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `__init__(net, id, in_vars, out_vars, out_calc)` | Network reference, component ID, variable mappings | - | Initialize component |
| `reset()` | - | `None` | Reset component state |
| `calculate()` | - | `Dict[str, np.ndarray]` | Perform component calculations |
| `normalize(calc_data)` | `calc_data: dict` | `None` | Normalize calculated values |
| `params(actions)` | `actions` | `dict` | Return component parameters |
| `risk()` | - | `float` | Return component risk metric |

**Variable Management**

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `get_in_vars()` | - | `List[List[str]]` | Get input variable names |
| `get_out_vars(with_aug)` | `with_aug: bool` | `List[List[str]]` | Get output variable names |
| `fill_tmpl(state)` | `state: np.ndarray` | `None` | Map state to component variables |
| `set_outidx(keys)` | `keys: List[str]` | `None` | Set output variable indices |

Sources: [openmodelica_microgrid_gym/net/base.py:10-162]()

## Component Implementations

### Inverter Component Hierarchy

```mermaid
graph TB
    subgraph "Inverter Hierarchy"
        ComponentBase["Component"]
        InverterBase["Inverter"]
        SlaveInverter["SlaveInverter"]
        MasterInverter["MasterInverter"]
        MasterInverter_dq0["MasterInverter_dq0"]
        MasterInverterCurrentSourcing["MasterInverterCurrentSourcing"]
        
        ComponentBase --> InverterBase
        InverterBase --> SlaveInverter
        InverterBase --> MasterInverter
        InverterBase --> MasterInverterCurrentSourcing
        MasterInverter --> MasterInverter_dq0
    end
    
    subgraph "Control Systems"
        DroopController["DroopController"]
        InverseDroopController["InverseDroopController"]
        PLL["PLL"]
        DDS["DDS"]
        
        SlaveInverter --> InverseDroopController
        SlaveInverter --> PLL
        MasterInverter --> DroopController
        MasterInverter --> DDS
    end
    
    subgraph "Other Components"
        Load["Load"]
        ComponentBase --> Load
    end
```

### Inverter Base Class

The `Inverter` class provides common functionality for all inverter types:

| Parameter | Type | Description |
|-----------|------|-------------|
| `u`, `i`, `v` | Variable references | Input voltage, current, voltage measurements |
| `i_noise`, `v_noise` | `Optional[dict]` | Noise configuration for measurements |
| `i_nom`, `i_lim` | `float` | Nominal and limit current values |
| `v_lim`, `v_DC` | `float` | Voltage limit and DC link voltage |
| `i_ref` | `Tuple[float, float, float]` | Reference current values |

**Key Methods:**
- `normalize(calc_data)`: Normalizes current and voltage by their limits
- `risk()`: Returns maximum risk from integral load limiters
- `calculate()`: Adds noise to measurements and updates integral limiters

Sources: [openmodelica_microgrid_gym/net/components.py:13-91]()

### SlaveInverter

Current-controlled inverter with droop characteristics and PLL:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pll` | `dict` | `{'kP': 10, 'kI': 200}` | PLL controller parameters |
| `pdroop` | `dict` | `{'gain': 0.0}` | Active power droop parameters |
| `qdroop` | `dict` | `{'gain': 0.0}` | Reactive power droop parameters |

**Control Components:**
- `pdroop_ctl`: `InverseDroopController` for active power
- `qdroop_ctl`: `InverseDroopController` for reactive power  
- `pll`: `PLL` for phase tracking

Sources: [openmodelica_microgrid_gym/net/components.py:93-119]()

### MasterInverter

Voltage-controlled inverter with droop characteristics and DDS:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `v_ref` | `Tuple[float, float, float]` | `(1, 0, 0)` | Reference voltage |
| `pdroop` | `dict` | `{'gain': 0.0, 'tau': 0.005}` | Active power droop |
| `qdroop` | `dict` | `{'gain': 0.0, 'tau': 0.002}` | Reactive power droop |

**Control Components:**
- `pdroop_ctl`: `DroopController` for frequency control
- `qdroop_ctl`: `DroopController` for voltage control
- `dds`: `DDS` for phase generation

**Output Variables:**
- `i_ref`: Reference current in abc frame
- `v_ref`: Reference voltage in abc frame  
- `phase`: Current phase angle

Sources: [openmodelica_microgrid_gym/net/components.py:121-159]()

### Load Component

Simple load component for representing electrical loads:

| Parameter | Type | Description |
|-----------|------|-------------|
| `i` | Variable reference | Current through load |

The `Load` class provides a minimal interface for load modeling, primarily serving as a container for current measurements.

Sources: [openmodelica_microgrid_gym/net/components.py:192-200]()

## Configuration System

### YAML Configuration Structure

The network configuration uses YAML files with the following structure:

```mermaid
graph TB
    subgraph "YAML Configuration"
        YAMLFile["Configuration File"]
        NetParams["Network Parameters"]
        ComponentsSection["components:"]
        
        YAMLFile --> NetParams
        YAMLFile --> ComponentsSection
    end
    
    subgraph "Network Parameters"
        TS["ts: float"]
        VNom["v_nom: Union[int,str]"]
        FreqNom["freq_nom: float"]
        
        NetParams --> TS
        NetParams --> VNom
        NetParams --> FreqNom
    end
    
    subgraph "Component Definition"
        ComponentKey["component_key:"]
        ClsField["cls: ComponentClass"]
        IDField["id: component_id"]
        InVars["in: {attr: [var_names]}"]
        OutVars["out: {attr: [var_names]}"]
        CustomParams["custom_parameters"]
        
        ComponentsSection --> ComponentKey
        ComponentKey --> ClsField
        ComponentKey --> IDField
        ComponentKey --> InVars
        ComponentKey --> OutVars
        ComponentKey --> CustomParams
    end
```

**Configuration Example:**

```yaml
v_nom: 230
ts: .5e-4
freq_nom: 50

components:
  inv1:
    cls: MasterInverter
    id: inverter1
    in:
      u: [i1p1, i1p2, i1p3]
    out:
      v: [lc1.capacitor1.v, lc1.capacitor2.v, lc1.capacitor3.v]
      i: [lc1.inductor1.i, lc1.inductor2.i, lc1.inductor3.i]
  load:
    cls: Load
    id: rl1
    out:
      i: [.inductor1.i, .inductor2.i, .inductor3.i]
```

**Variable Naming Convention:**
- Absolute names: `lc1.capacitor1.v`
- Relative names: `.inductor1.i` (prefixed with component ID)

Sources: [openmodelica_microgrid_gym/net/base.py:188-244](), [net/net_singleinverter.yaml:1-24]()

### Configuration Validation

The network performs validation during loading:

| Validation Rule | Description |
|-----------------|-------------|
| Input Disjointness | All component inputs must be pairwise disjoint |
| Class Resolution | Component classes must exist in the components module |
| Variable Mapping | All referenced variables must be available in simulation |

**Validation Process:**

```mermaid
sequenceDiagram
    participant User as "User"
    participant Network as "Network.load()"
    participant YAML as "YAML Parser"
    participant Validator as "Validator"
    participant Factory as "Component Factory"
    
    User->>Network: load('config.yaml')
    Network->>YAML: Read configuration
    YAML->>Validator: Validate structure
    Validator->>Validator: Check input disjointness
    Validator->>Factory: Create components
    Factory->>Factory: Resolve component classes
    Factory->>Network: Return component instances
    Network->>User: Return configured network
```

Sources: [openmodelica_microgrid_gym/net/base.py:176-187]()

## Usage Patterns

### Component Access and Manipulation

```python
# Load network from configuration
net = Network.load('config.yaml')

# Access components by ID
inverter = net['inverter1']
load = net['rl1']

# Add post-calculation hooks
def custom_behavior(component, t):
    return dict(i_ref=np.array([30, 0, 0]))

net['inverter1'].post_calculate_hook = custom_behavior

# Get variable information
input_vars = net.in_vars()
output_vars = net.out_vars()
```

### Network Integration with Environment

The network integrates with the simulation environment through the augment-params cycle:

```mermaid
sequenceDiagram
    participant Env as "ModelicaEnv"
    participant Net as "Network"
    participant Comp as "Components"
    participant FMU as "FMU"
    
    Env->>Net: params(actions)
    Net->>Comp: params(actions)
    Comp->>Net: component parameters
    Net->>Env: combined parameters
    Env->>FMU: set_input_values()
    
    FMU->>Env: simulation step
    Env->>Net: augment(state, t)
    Net->>Comp: augment(state, t)
    Comp->>Net: augmented state
    Net->>Env: raw + normalized state
```

Sources: [openmodelica_microgrid_gym/net/base.py:253-277](), [examples/network_callbacks.py:29-134]()

---

# Page: Utilities API

# Utilities API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/omg.util.randproc.rst](docs/api/omg.util.randproc.rst)
- [docs/api/omg.util.rst](docs/api/omg.util.rst)
- [examples/stocastic_load.py](examples/stocastic_load.py)
- [net/net.yaml](net/net.yaml)
- [openmodelica_microgrid_gym/util/randproc.py](openmodelica_microgrid_gym/util/randproc.py)
- [openmodelica_microgrid_gym/util/transforms.py](openmodelica_microgrid_gym/util/transforms.py)
- [tests/test_pd_convert.py](tests/test_pd_convert.py)
- [tests/test_transforms.py](tests/test_transforms.py)

</details>



## Purpose and Scope

The Utilities API provides essential mathematical and signal processing functions used throughout the OpenModelica Microgrid Gym framework. This module contains coordinate transformation functions, power calculations, and stochastic process modeling utilities that support microgrid simulation and control system implementation.

For information about the core simulation environment, see [Environment API](#9.1). For network component configuration, see [Network API](#9.2).

## Signal Transformations

The signal transformation utilities provide functions for converting between different coordinate reference frames commonly used in power electronics and control systems. These transformations are essential for implementing control algorithms that operate in rotating reference frames.

### Coordinate Frame Transformations

The transformation functions support conversion between:
- **abc frame**: Three-phase natural coordinates
- **dq0 frame**: Rotating direct-quadrature-zero coordinates  
- **α-β frame**: Stationary alpha-beta coordinates

#### Core Transformation Functions

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `abc_to_dq0` | Convert abc to dq0 using angle θ | abc values, θ | dq0 values |
| `dq0_to_abc` | Convert dq0 to abc using angle θ | dq0 values, θ | abc values |
| `abc_to_dq0_cos_sin` | Convert abc to dq0 using cos/sin | abc values, cos(θ), sin(θ) | dq0 values |
| `dq0_to_abc_cos_sin` | Convert dq0 to abc using cos/sin | dq0 values, cos(θ), sin(θ) | abc values |
| `abc_to_alpha_beta` | Convert abc to stationary α-β frame | abc values | α-β values |

The cos/sin variants optimize performance by avoiding repeated trigonometric calculations when the angle components are already available.

#### Transformation Flow Diagram

```mermaid
graph TB
    subgraph "Natural Coordinates"
        abc["abc_frame<br/>[a, b, c]"]
    end
    
    subgraph "Rotating Frame"
        dq0["dq0_frame<br/>[d, q, 0]"]
        theta["theta<br/>(rotation angle)"]
        cossin["cos_sin<br/>[cos(θ), sin(θ)]"]
    end
    
    subgraph "Stationary Frame"
        alphabeta["alpha_beta_frame<br/>[α, β]"]
    end
    
    subgraph "Transformation Functions"
        abc_to_dq0_func["abc_to_dq0()"]
        dq0_to_abc_func["dq0_to_abc()"]
        abc_to_dq0_cs["abc_to_dq0_cos_sin()"]
        dq0_to_abc_cs["dq0_to_abc_cos_sin()"]
        abc_to_ab["abc_to_alpha_beta()"]
        cos_sin_func["cos_sin()"]
    end
    
    abc --> abc_to_dq0_func
    theta --> abc_to_dq0_func
    abc_to_dq0_func --> dq0
    
    dq0 --> dq0_to_abc_func
    theta --> dq0_to_abc_func
    dq0_to_abc_func --> abc
    
    abc --> abc_to_dq0_cs
    cossin --> abc_to_dq0_cs
    abc_to_dq0_cs --> dq0
    
    dq0 --> dq0_to_abc_cs
    cossin --> dq0_to_abc_cs
    dq0_to_abc_cs --> abc
    
    abc --> abc_to_ab
    abc_to_ab --> alphabeta
    
    theta --> cos_sin_func
    cos_sin_func --> cossin
```

Sources: [openmodelica_microgrid_gym/util/transforms.py:13-191]()

## Power Calculations

Power calculation utilities provide instantaneous power and reactive power measurements essential for control system feedback and monitoring.

### Power Measurement Functions

| Function | Purpose | Formula | Use Case |
|----------|---------|---------|----------|
| `inst_power` | Instantaneous real power | v · i | Power flow monitoring |
| `inst_reactive` | Instantaneous reactive power | Custom 3-phase calculation | Reactive power control |
| `inst_rms` | Instantaneous RMS value | ‖arr‖ / √3 | Magnitude normalization |
| `normalise_abc` | Normalize abc to RMS | abc / inst_rms(abc) | PLL preprocessing |

### Power Calculation Flow

```mermaid
graph LR
    subgraph "Input Measurements"
        v_abc["v_abc<br/>[va, vb, vc]"]
        i_abc["i_abc<br/>[ia, ib, ic]"]
    end
    
    subgraph "Power Functions"
        inst_power_func["inst_power()"]
        inst_reactive_func["inst_reactive()"]
        inst_rms_func["inst_rms()"]
        normalise_func["normalise_abc()"]
    end
    
    subgraph "Power Outputs"
        p_inst["P_instantaneous"]
        q_inst["Q_instantaneous"]
        rms_val["RMS_value"]
        v_norm["v_normalized"]
    end
    
    v_abc --> inst_power_func
    i_abc --> inst_power_func
    inst_power_func --> p_inst
    
    v_abc --> inst_reactive_func
    i_abc --> inst_reactive_func
    inst_reactive_func --> q_inst
    
    v_abc --> inst_rms_func
    inst_rms_func --> rms_val
    
    v_abc --> normalise_func
    normalise_func --> v_norm
```

Sources: [openmodelica_microgrid_gym/util/transforms.py:144-191]()

## Stochastic Processes

The `RandProcess` class provides a wrapper around stochastic processes for modeling time-varying, uncertain system parameters such as load variations and disturbances.

### RandProcess Class

The `RandProcess` class integrates with the `stochastic` package to provide bounded, time-aware random processes suitable for simulation environments.

#### Key Features

- **Process Wrapping**: Wraps any `BaseProcess` from the stochastic package
- **Boundary Enforcement**: Clips process outputs to specified bounds
- **Time Management**: Handles time progression and sampling
- **State Persistence**: Maintains process state across simulation steps
- **Reserve Mechanism**: Supports planned state changes for load steps

#### Class Structure

```mermaid
classDiagram
    class RandProcess {
        -BaseProcess proc
        -tuple bounds
        -float _last
        -float _last_t
        -float _reserve
        +__init__(process_cls, proc_kwargs, bounds, initial)
        +reset(initial)
        +sample(t) float
        +reserve property
    }
    
    class BaseProcess {
        <<interface>>
        +sample(n)
        +t
    }
    
    class DiffusionProcess {
        +sample(n, initial)
    }
    
    class VasicekProcess {
        +speed
        +vol
        +mean
    }
    
    RandProcess --> BaseProcess
    BaseProcess <|-- DiffusionProcess
    DiffusionProcess <|-- VasicekProcess
```

Sources: [openmodelica_microgrid_gym/util/randproc.py:8-65]()

### Usage in Load Modeling

The stochastic processes are commonly used to model time-varying loads that represent realistic power consumption patterns.

#### Stochastic Load Implementation

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant RandProc as "RandProcess"
    participant StochProc as "VasicekProcess"
    participant Env as "ModelicaEnv"
    
    User->>RandProc: __init__(VasicekProcess, bounds, initial)
    RandProc->>StochProc: Create process instance
    
    User->>RandProc: Define load_step function
    Note over User,RandProc: Function calls RandProc.sample(t)
    
    User->>Env: gym.make() with model_params
    Note over User,Env: model_params contains load_step function
    
    loop Simulation Steps
        Env->>User: Call load_step(t)
        User->>RandProc: sample(t)
        RandProc->>StochProc: Generate sample
        StochProc->>RandProc: Return value
        RandProc->>RandProc: Apply bounds clipping
        RandProc->>User: Return bounded value
        User->>Env: Return load value
        Env->>Env: Update FMU parameters
    end
```

Sources: [examples/stocastic_load.py:17-29](), [openmodelica_microgrid_gym/util/randproc.py:35-53]()

## Integration with Control Systems

The utilities integrate with the broader control system architecture to provide essential mathematical operations for controller implementation.

### Utility Function Integration

```mermaid
graph TD
    subgraph "Control Layer"
        PLL["PLL<br/>(Phase-Locked Loop)"]
        PIController["PI_Controller"]
        DroopController["Droop_Controller"]
    end
    
    subgraph "Utility Functions"
        abc_to_dq0_transform["abc_to_dq0_cos_sin()"]
        dq0_to_abc_transform["dq0_to_abc_cos_sin()"]
        normalise_func["normalise_abc()"]
        inst_power_func["inst_power()"]
        cos_sin_func["cos_sin()"]
    end
    
    subgraph "Measurements"
        v_abc["v_abc_measurements"]
        i_abc["i_abc_measurements"]
        theta["theta_estimate"]
    end
    
    subgraph "Control Outputs"
        u_abc["u_abc_commands"]
        power_feedback["power_feedback"]
    end
    
    v_abc --> normalise_func
    normalise_func --> PLL
    PLL --> theta
    
    theta --> cos_sin_func
    cos_sin_func --> abc_to_dq0_transform
    cos_sin_func --> dq0_to_abc_transform
    
    v_abc --> abc_to_dq0_transform
    i_abc --> abc_to_dq0_transform
    abc_to_dq0_transform --> PIController
    
    PIController --> dq0_to_abc_transform
    dq0_to_abc_transform --> u_abc
    
    v_abc --> inst_power_func
    i_abc --> inst_power_func
    inst_power_func --> power_feedback
    power_feedback --> DroopController
```

Sources: [openmodelica_microgrid_gym/util/transforms.py:13-191]()

## API Reference

### Transform Functions

#### `abc_to_dq0(abc: np.ndarray, theta: float) -> np.ndarray`
Transforms three-phase abc coordinates to dq0 rotating reference frame.

#### `dq0_to_abc(dq0: np.ndarray, theta: float) -> np.ndarray`
Transforms dq0 rotating reference frame to three-phase abc coordinates.

#### `abc_to_dq0_cos_sin(abc: np.ndarray, cos: float, sin: float) -> np.ndarray`
Optimized abc to dq0 transformation using precomputed cos/sin values.

#### `dq0_to_abc_cos_sin(dq0: np.ndarray, cos: float, sin: float) -> np.ndarray`
Optimized dq0 to abc transformation using precomputed cos/sin values.

#### `dq0_to_abc_cos_sin_power_inv(dq0: np.ndarray, cos: float, sin: float) -> np.ndarray`
Power-invariant dq0 to abc transformation (multiplied by √(3/2)).

#### `abc_to_alpha_beta(abc: np.ndarray) -> np.ndarray`
Transforms three-phase abc coordinates to stationary α-β reference frame.

### Power Functions

#### `inst_power(varr: np.ndarray, iarr: np.ndarray) -> float`
Calculates instantaneous real power from voltage and current arrays.

#### `inst_reactive(varr: np.ndarray, iarr: np.ndarray) -> float`
Calculates instantaneous reactive power using line voltage method.

#### `inst_rms(arr: np.ndarray) -> float`
Calculates instantaneous RMS value of three-phase array.

#### `normalise_abc(abc: np.ndarray) -> np.ndarray`
Normalizes three-phase array to unit RMS magnitude.

### RandProcess Class

#### `RandProcess.__init__(process_cls: Type[BaseProcess], proc_kwargs=None, bounds=None, initial=0)`
Initializes random process wrapper with specified stochastic process class and parameters.

#### `RandProcess.sample(t: float) -> float`
Samples the process at time t, returning a bounded value.

#### `RandProcess.reset(initial: float) -> None`
Resets the process state to initial value.

#### `RandProcess.reserve` Property
Gets/sets reserved value for planned state changes.

Sources: [openmodelica_microgrid_gym/util/transforms.py:13-191](), [openmodelica_microgrid_gym/util/randproc.py:8-65](), [tests/test_transforms.py:13-48]()