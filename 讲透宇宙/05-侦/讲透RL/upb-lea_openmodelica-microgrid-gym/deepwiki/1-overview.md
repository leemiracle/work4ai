<!-- source: DeepWiki mcp.deepwiki.com · repo upb-lea/openmodelica-microgrid-gym · page 1 Overview · fetched 2026-12-07 -->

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

