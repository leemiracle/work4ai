<!-- source: DeepWiki mcp.deepwiki.com · repo dynamicslab/hydrogym · page 1 HydroGym Overview · fetched 2026-11-13 -->

# HydroGym Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [.github/workflows/yapf.yml](.github/workflows/yapf.yml)
- [README.md](README.md)
- [docs/user_docs/ray.rst](docs/user_docs/ray.rst)
- [hydrogym/__init__.py](hydrogym/__init__.py)
- [hydrogym/firedrake/envs/cavity/fine.msh](hydrogym/firedrake/envs/cavity/fine.msh)
- [hydrogym/firedrake/envs/cavity/medium.msh](hydrogym/firedrake/envs/cavity/medium.msh)
- [hydrogym/firedrake/envs/cylinder/fine.msh](hydrogym/firedrake/envs/cylinder/fine.msh)
- [hydrogym/firedrake/envs/cylinder/medium.msh](hydrogym/firedrake/envs/cylinder/medium.msh)
- [hydrogym/firedrake/envs/pinball/fine.msh](hydrogym/firedrake/envs/pinball/fine.msh)
- [hydrogym/firedrake/envs/pinball/medium.msh](hydrogym/firedrake/envs/pinball/medium.msh)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document provides a comprehensive overview of HydroGym, an open-source reinforcement learning benchmarking environment for fluid dynamics. It covers the framework's architecture, core components, and integration patterns that enable researchers to apply machine learning techniques to computational fluid dynamics problems. 

For detailed implementation of specific flow environments, see [Flow Environments](#3). For solver configuration and numerical methods, see [Solvers and Time Integration](#4). For reinforcement learning training workflows, see [Reinforcement Learning Integration](#5).

## What is HydroGym

HydroGym is a Python framework designed to bridge computational fluid dynamics (CFD) with reinforcement learning and control theory. It provides a standardized interface for fluid control problems while maintaining compatibility with popular machine learning libraries and distributed computing frameworks.

### Key Features

HydroGym offers a **hierarchical design** that accommodates users at different levels of abstraction:

- **High-level**: `FlowEnv` classes implementing the OpenAI `gym.Env` interface for reinforcement learning
- **Intermediate**: Traditional CFD interface through `FlowConfig` and `TransientSolver` classes  
- **Low-level**: Direct access to linearized operators and sparse matrices for advanced analysis

The framework emphasizes **scalability** through Ray-based distributed computing and **modularity** through abstract base classes that separate interface definitions from solver implementations.

**Sources:** [README.md:19-31](), [pyproject.toml:12]()

## Overall System Architecture

The following diagram illustrates HydroGym's layered architecture, showing how different user types interact with the system through various abstraction levels:

### System Architecture Overview

```mermaid
graph TB
    subgraph "User Interfaces"
        RLUser["RL Researcher"]
        CFDUser["CFD Researcher"]
        DevUser["Developer"]
    end
    
    subgraph "High-Level APIs"
        FlowEnv["FlowEnv<br/>(OpenAI Gym Interface)"]
        IntegrateFunc["integrate()<br/>(High-level Integration)"]
    end
    
    subgraph "Core Framework (hydrogym.core)"
        PDEBase["PDEBase<br/>(Abstract PDE Interface)"]
        TransientSolver["TransientSolver<br/>(Time-stepping Base)"]
        CallbackBase["CallbackBase<br/>(Monitoring/Logging)"]
    end
    
    subgraph "Firedrake Implementation (hydrogym.firedrake)"
        FlowConfig["FlowConfig<br/>(Navier-Stokes Implementation)"]
        BDFSolvers["BDF Solvers<br/>(SemiImplicitBDF, LinearizedBDF)"]
        FlowEnvironments["Flow Environments<br/>(Cylinder, Pinball, Cavity, Step)"]
    end
    
    subgraph "External Dependencies"
        Ray["Ray<br/>(Distributed Computing)"]
        Firedrake["Firedrake<br/>(Finite Element Library)"]
        OpenAIGym["OpenAI Gym<br/>(RL Interface Standard)"]
    end
    
    RLUser --> FlowEnv
    CFDUser --> IntegrateFunc
    DevUser --> PDEBase
    
    FlowEnv --> PDEBase
    IntegrateFunc --> TransientSolver
    
    PDEBase <--> FlowConfig
    TransientSolver <--> BDFSolvers
    CallbackBase --> FlowConfig
    
    FlowConfig --> FlowEnvironments
    FlowConfig --> Firedrake
    BDFSolvers --> Firedrake
    
    FlowEnv --> Ray
    FlowEnv --> OpenAIGym
```

**Sources:** [hydrogym/__init__.py:1-2](), [README.md:25-31]()

## Code Entity Mapping

The following diagram maps the conceptual architecture to specific Python classes and modules in the codebase:

### Core Class Hierarchy

```mermaid
graph TD
    subgraph "hydrogym.core"
        PDEBase_class["PDEBase<br/>(Abstract Base Class)"]
        TransientSolver_class["TransientSolver<br/>(Abstract Time Integration)"]
        CallbackBase_class["CallbackBase<br/>(Abstract Callback Interface)"]
        FlowEnv_class["FlowEnv<br/>(Gym Environment Wrapper)"]
    end
    
    subgraph "hydrogym.firedrake"
        FlowConfig_class["FlowConfig<br/>(Firedrake PDE Implementation)"]
        SemiImplicitBDF_class["SemiImplicitBDF<br/>(BDF Time Integration)"]
        LinearizedBDF_class["LinearizedBDF<br/>(Linearized BDF Solver)"]
    end
    
    subgraph "hydrogym.firedrake.envs"
        Cylinder_class["Cylinder<br/>(Flow Around Cylinder)"]
        Pinball_class["Pinball<br/>(Three-Cylinder Configuration)"]
        Cavity_class["Cavity<br/>(Lid-Driven Cavity)"]
        Step_class["Step<br/>(Backwards-Facing Step)"]
    end
    
    subgraph "hydrogym.distributed"
        DistributedEnv["Distributed Training<br/>(Ray Integration)"]
    end
    
    PDEBase_class <|-- FlowConfig_class
    TransientSolver_class <|-- SemiImplicitBDF_class
    SemiImplicitBDF_class <|-- LinearizedBDF_class
    
    FlowConfig_class <|-- Cylinder_class
    FlowConfig_class <|-- Pinball_class
    FlowConfig_class <|-- Cavity_class
    FlowConfig_class <|-- Step_class
    
    FlowEnv_class --> PDEBase_class
    FlowEnv_class --> DistributedEnv
    
    CallbackBase_class --> FlowConfig_class
```

**Sources:** [hydrogym/__init__.py:2]()

## Flow Environment Ecosystem

HydroGym provides several canonical fluid dynamics problems as standardized environments. Each environment represents a different class of flow physics and control challenges:

### Available Flow Configurations

| Environment | Reynolds Number | Physics | Control Mechanism | Key Applications |
|-------------|----------------|---------|-------------------|------------------|
| `Cylinder` | Re=100 | Periodic vortex shedding | Cylinder rotation | Wake stabilization, drag reduction |
| `Pinball` | Re=130 | Chaotic dynamics | Multi-cylinder rotation | Complex flow control, chaos suppression |
| `Cavity` | Re=7500 | Boundary layer separation | Wall actuation | Noise amplification, stability analysis |
| `Step` | Re=600 | Flow separation/reattachment | Wall suction/blowing | Separation control, turbulence |

### Flow Environment Architecture

```mermaid
graph LR
    subgraph "Environment Types"
        Cylinder_env["Cylinder<br/>(Periodic Wake)"]
        Pinball_env["Pinball<br/>(Chaotic Flow)"] 
        Cavity_env["Cavity<br/>(High-Re Separation)"]
        Step_env["Step<br/>(Reattachment Flow)"]
    end
    
    subgraph "Control Mechanisms"
        RotaryControl["Cylinder Rotation<br/>(Angular Velocity)"]
        WallActuation["Wall Actuation<br/>(Suction/Blowing)"]
        MultiActuator["Multi-Point Control<br/>(Multiple Inputs)"]
    end
    
    subgraph "Observations"
        ForceCoeffs["Force Coefficients<br/>(CL, CD)"]
        WallStress["Wall Stress<br/>(Pressure, Shear)"]
        Probes["Field Probes<br/>(Pressure, Velocity)"]
    end
    
    subgraph "Computational Meshes"
        CoarseMesh["coarse.msh"]
        MediumMesh["medium.msh"] 
        FineMesh["fine.msh"]
    end
    
    Cylinder_env --> RotaryControl
    Pinball_env --> MultiActuator
    Cavity_env --> WallActuation
    Step_env --> WallActuation
    
    Cylinder_env --> ForceCoeffs
    Pinball_env --> ForceCoeffs
    Cavity_env --> WallStress
    Step_env --> WallStress
    
    Cylinder_env --> MediumMesh
    Pinball_env --> MediumMesh
    Cavity_env --> MediumMesh
    Step_env --> CoarseMesh
```

**Sources:** [README.md:100-107](), [hydrogym/firedrake/envs/cylinder/medium.msh:1](), [hydrogym/firedrake/envs/pinball/medium.msh:1](), [hydrogym/firedrake/envs/cavity/medium.msh:1]()

## Reinforcement Learning Integration

HydroGym integrates with the reinforcement learning ecosystem through standardized interfaces and distributed computing capabilities:

### RL Integration Pattern

```mermaid
graph TB
    subgraph "RL Framework Stack"
        RLAgent["RL Agent<br/>(PPO, SAC, etc.)"]
        RayRLLib["Ray RLLib<br/>(Distributed Training)"]
        OpenAIGym["OpenAI Gym<br/>(Environment API)"]
    end
    
    subgraph "HydroGym RL Bridge"
        FlowEnv_rl["FlowEnv<br/>(gym.Env Implementation)"]
        EnvConfig["env_config<br/>(Configuration Dictionary)"]
    end
    
    subgraph "Fluid Simulation Backend"
        FlowType["Flow Configuration<br/>(Cylinder, Pinball, etc.)"]
        SolverConfig["Solver Configuration<br/>(BDF Methods, Stabilization)"]
        CallbackSystem["Callback System<br/>(Logging, Checkpointing)"]
    end
    
    subgraph "Distributed Infrastructure"
        RayCluster["Ray Cluster<br/>(Head + Worker Nodes)"]
        CPUResources["CPU Resources<br/>(Parallel Environment Instances)"]
    end
    
    RLAgent <--> RayRLLib
    RayRLLib <--> OpenAIGym
    OpenAIGym <--> FlowEnv_rl
    
    FlowEnv_rl --> EnvConfig
    EnvConfig --> FlowType
    EnvConfig --> SolverConfig
    EnvConfig --> CallbackSystem
    
    RayRLLib <--> RayCluster
    RayCluster --> CPUResources
    
    FlowEnv_rl -.->|"Observations<br/>(Forces, Pressures)"| RLAgent
    RLAgent -.->|"Actions<br/>(Control Inputs)"| FlowEnv_rl
```

**Sources:** [README.md:30](), [docs/user_docs/ray.rst:1-45]()

## Installation and Dependencies

HydroGym is designed with a modular dependency structure that separates core functionality from solver backends:

### Dependency Architecture

```mermaid
graph TB
    subgraph "Core Dependencies (PyPI)"
        CorePkg["hydrogym<br/>(pip install hydrogym)"]
        Control["control ^0.9.2<br/>(Control Systems)"]
        Gym["gym ^0.26.2<br/>(RL Interface)"]
        Torch["torch ^2.0<br/>(Neural Networks)"]
        Gmsh["gmsh ^4.11.1<br/>(Mesh Generation)"]
    end
    
    subgraph "Solver Backend (Separate Install)"
        Firedrake["Firedrake<br/>(Finite Element Library)"]
        PETSc["PETSc<br/>(Linear Solvers)"]
        SLEPc["SLEPc<br/>(Eigenvalue Problems)"]
    end
    
    subgraph "Development Tools"
        Ruff["ruff ^0.1.6<br/>(Linting)"]
        Yapf["yapf ^0.40.2<br/>(Code Formatting)"]
        Pytest["pytest ^8.1.1<br/>(Testing)"]
        Codespell["codespell ^2.2.6<br/>(Spell Checking)"]
    end
    
    subgraph "Data Management"
        GitLFS["Git LFS<br/>(Mesh File Storage)"]
        MeshFiles["*.msh files<br/>(Computational Meshes)"]
    end
    
    CorePkg --> Control
    CorePkg --> Gym
    CorePkg --> Torch
    CorePkg --> Gmsh
    
    CorePkg -.->|"runtime dependency"| Firedrake
    Firedrake --> PETSc
    Firedrake --> SLEPc
    
    GitLFS --> MeshFiles
```

**Sources:** [pyproject.toml:43-49](), [pyproject.toml:51-57](), [README.md:32-65](), [.gitattributes:1]()

## Usage Patterns

HydroGym supports multiple usage patterns depending on the user's needs and level of abstraction:

### Basic Usage Example

The simplest way to use HydroGym for reinforcement learning:

```python
import hydrogym.firedrake as hgym
env = hgym.FlowEnv({"flow": hgym.Cylinder})
for i in range(num_steps):
    action = 0.0   # Control law
    (lift, drag), reward, done, info = env.step(action)
```

### Development and Testing

For development work, the framework includes automated testing and code quality tools:

```mermaid
graph LR
    subgraph "Code Quality Pipeline"
        Ruff_check["ruff check .<br/>(Linting)"]
        Yapf_format["yapf --diff --recursive .<br/>(Format Check)"]
        Codespell_check["codespell --toml pyproject.toml<br/>(Spelling)"]
        Pytest_run["pytest<br/>(Unit Tests)"]
    end
    
    subgraph "CI/CD Automation"
        GitHubActions["GitHub Actions<br/>(Automated Checks)"]
        PythonMatrix["Python 3.10<br/>(Version Matrix)"]
    end
    
    Ruff_check --> GitHubActions
    Yapf_format --> GitHubActions
    Codespell_check --> GitHubActions
    
    GitHubActions --> PythonMatrix
```

**Sources:** [README.md:77-83](), [.github/workflows/ruff.yml:1-26](), [.github/workflows/yapf.yml:1-23]()

## Summary

HydroGym provides a comprehensive framework for applying reinforcement learning to fluid dynamics problems. Its hierarchical architecture enables users to work at their preferred level of abstraction while maintaining access to lower-level components when needed. The framework's modular design separates interface definitions from solver implementations, making it extensible and maintainable.

The core value proposition lies in bridging the gap between computational fluid dynamics and machine learning communities by providing standardized interfaces, canonical benchmark problems, and scalable distributed computing capabilities. This enables researchers to focus on algorithm development rather than infrastructure concerns.

**Sources:** [README.md:15-31](), [hydrogym/__init__.py:1-2]()

---

