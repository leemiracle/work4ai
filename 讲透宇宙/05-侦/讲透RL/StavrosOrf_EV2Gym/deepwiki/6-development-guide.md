<!-- source: DeepWiki mcp.deepwiki.com · repo StavrosOrf/EV2Gym · page 6 Development Guide · fetched 2026-12-07 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tutorials/CreateYourCustomRLAlgorithm.ipynb](tutorials/CreateYourCustomRLAlgorithm.ipynb)

</details>



This document provides guidance for developers who want to extend, modify, or contribute to the EV2Gym codebase. It covers setting up a development environment, understanding the codebase architecture, and implementing custom extensions.

For specific tutorials on implementing algorithms, see [Creating Custom Algorithms](#6.1). For detailed information about extending system components, see [Extending the System](#6.2). For documentation maintenance, see [Documentation System](#6.3).

## Development Environment Setup

### Prerequisites and Dependencies

The EV2Gym development environment requires Python 3.6 or higher and several key dependencies for simulation, optimization, and machine learning functionality.

| Dependency | Version | Purpose |
|------------|---------|---------|
| `gymnasium` | 0.29.0 | RL environment interface |
| `pandas` | 2.0 | Data manipulation and analysis |
| `numpy` | 1.23 | Numerical computations |
| `matplotlib` | 3.7 | Visualization and plotting |
| `networkx` | 3.0 | Graph-based network modeling |
| `gurobipy` | Latest | Optimization solver |
| `pyyaml` | Latest | Configuration file parsing |

Sources: [setup.py:29-36](), [requirements.txt:1-7]()

### Development Installation

For development work, install EV2Gym in editable mode to enable real-time code changes:

```bash
git clone https://github.com/StavrosOrf/EV2Gym
cd EV2Gym
pip install -e .
```

This approach links the installed package directly to your source code, allowing immediate testing of modifications without reinstallation.

Sources: [setup.py:9-37]()

## Codebase Architecture Overview

### Package Structure and Entry Points

Development Package Structure:
```mermaid
graph TD
    subgraph "ev2gym Package Structure"
        ROOT["ev2gym/"]
        CORE["core/"]
        ALGORITHMS["algorithms/"]
        ENVS["environments/"] 
        MODELS["models/"]
        UTILS["utilities/"]
        DATA["data/"]
        CONFIG["config/"]
    end
    
    subgraph "Core Components"
        ENV_CLASS["EV2Gym Environment Class"]
        REWARD_FUNCS["Reward Functions"]
        STATE_FUNCS["State Functions"]
        ACTION_WRAPPERS["Action Wrappers"]
    end
    
    subgraph "Algorithm Implementations"
        HEURISTIC_AGENTS["Heuristic Agents"]
        MPC_CONTROLLERS["MPC Controllers"]  
        RL_AGENTS["RL Agent Wrappers"]
        OPTIMAL_SOLVERS["Optimal Solvers"]
    end
    
    subgraph "Physical Models"
        EV_MODEL["ElectricVehicle"]
        CS_MODEL["ChargingStation"]
        TRANSFORMER_MODEL["Transformer"]
        GRID_MODEL["Grid Components"]
    end
    
    ROOT --> CORE
    ROOT --> ALGORITHMS
    ROOT --> ENVS
    ROOT --> MODELS
    ROOT --> UTILS
    ROOT --> DATA
    ROOT --> CONFIG
    
    CORE --> ENV_CLASS
    CORE --> REWARD_FUNCS
    CORE --> STATE_FUNCS
    CORE --> ACTION_WRAPPERS
    
    ALGORITHMS --> HEURISTIC_AGENTS
    ALGORITHMS --> MPC_CONTROLLERS
    ALGORITHMS --> RL_AGENTS
    ALGORITHMS --> OPTIMAL_SOLVERS
    
    MODELS --> EV_MODEL
    MODELS --> CS_MODEL
    MODELS --> TRANSFORMER_MODEL
    MODELS --> GRID_MODEL
```

Sources: [setup.py:18](), [setup.py:25-28]()

### Development Extension Points

Key areas where developers commonly add functionality:

Extension Points and Implementation Patterns:
```mermaid
graph TB
    subgraph "Algorithm Extensions"
        CUSTOM_AGENT["Custom Agent Class"]
        AGENT_INTERFACE["Agent Interface Methods"]
        GET_ACTION["get_action()"]
        RESET_METHOD["reset()"]
    end
    
    subgraph "Environment Extensions"
        REWARD_CUSTOM["Custom Reward Function"]
        STATE_CUSTOM["Custom State Function"] 
        OBS_WRAPPER["Observation Wrapper"]
        ACTION_WRAPPER["Action Wrapper"]
    end
    
    subgraph "Physical Model Extensions"
        CUSTOM_EV["Custom EV Model"]
        CUSTOM_CS["Custom CS Model"]
        BATTERY_DYNAMICS["Battery Dynamics"]
        POWER_ELECTRONICS["Power Electronics"]
    end
    
    subgraph "Configuration Extensions"
        YAML_SCHEMA["YAML Schema"]
        PARAM_VALIDATION["Parameter Validation"]
        CONFIG_LOADER["Configuration Loader"]
    end
    
    subgraph "Evaluation Extensions"
        CUSTOM_METRICS["Custom Metrics"]
        COMPARISON_LOGIC["Comparison Logic"]
        VISUALIZATION["Visualization Methods"]
        EXPORT_FORMATS["Export Formats"]
    end
    
    CUSTOM_AGENT --> AGENT_INTERFACE
    AGENT_INTERFACE --> GET_ACTION
    AGENT_INTERFACE --> RESET_METHOD
    
    REWARD_CUSTOM --> Environment Extensions
    STATE_CUSTOM --> Environment Extensions
    OBS_WRAPPER --> Environment Extensions
    ACTION_WRAPPER --> Environment Extensions
    
    CUSTOM_EV --> Physical Model Extensions
    CUSTOM_CS --> Physical Model Extensions
    BATTERY_DYNAMICS --> Physical Model Extensions
    POWER_ELECTRONICS --> Physical Model Extensions
    
    YAML_SCHEMA --> Configuration Extensions
    PARAM_VALIDATION --> Configuration Extensions
    CONFIG_LOADER --> Configuration Extensions
    
    CUSTOM_METRICS --> Evaluation Extensions
    COMPARISON_LOGIC --> Evaluation Extensions
    VISUALIZATION --> Evaluation Extensions
    EXPORT_FORMATS --> Evaluation Extensions
```

Sources: [setup.py:16](), [setup.py:25-28]()

## Development Workflows

### Algorithm Development Cycle

The typical workflow for developing and testing new control algorithms follows this pattern:

Algorithm Development Flow:
```mermaid
flowchart TD
    START([Start Development]) --> SPEC_DESIGN["Define Algorithm Specification"]
    SPEC_DESIGN --> IMPLEMENT["Implement Agent Class"]
    IMPLEMENT --> UNIT_TEST["Unit Test Agent Methods"]
    UNIT_TEST --> CONFIG_TEST["Test with Basic Config"]
    CONFIG_TEST --> INTEGRATION["Integration Testing"]
    
    INTEGRATION --> BASELINE_COMP["Compare vs Baselines"]
    BASELINE_COMP --> PERFORMANCE_OK{"Performance Acceptable?"}
    
    PERFORMANCE_OK -->|No| DEBUG["Debug & Optimize"]
    DEBUG --> IMPLEMENT
    
    PERFORMANCE_OK -->|Yes| DOCUMENTATION["Document Algorithm"]
    DOCUMENTATION --> CODE_REVIEW["Code Review Process"]
    CODE_REVIEW --> MERGE["Merge to Main Branch"]
    
    MERGE --> RELEASE["Include in Next Release"]
    RELEASE --> END([Complete])
    
    subgraph "Testing Environment"
        SINGLE_RUN["Single Simulation Run"]
        MULTI_SCENARIO["Multiple Scenarios"] 
        COMPARISON_SUITE["Full Comparison Suite"]
    end
    
    CONFIG_TEST --> SINGLE_RUN
    INTEGRATION --> MULTI_SCENARIO
    BASELINE_COMP --> COMPARISON_SUITE
```

Sources: [setup.py:40-45]()

### Testing and Validation Framework

Developers should validate extensions at multiple levels:

| Testing Level | Scope | Validation Methods |
|---------------|-------|-------------------|
| Unit Tests | Individual methods/functions | Assert expected outputs for known inputs |
| Integration Tests | Component interactions | Test agent-environment communication |
| Scenario Tests | Multi-episode simulations | Validate behavior across different configs |
| Benchmark Tests | Algorithm comparison | Compare against established baselines |
| System Tests | Full simulation pipeline | End-to-end workflow validation |

### Package Build and Distribution

The package uses `setuptools` for building and distribution. Development versions can be built locally for testing:

```bash
rm -rf build dist *.egg-info
python -m build
```

For PyPI distribution, the package supports both source and wheel distributions with proper metadata and dependency specification.

Sources: [setup.py:40-45]()

## Development Best Practices

### Code Organization Principles

- **Modularity**: Keep algorithm implementations, physical models, and utility functions in separate modules
- **Configuration-driven**: Use YAML configuration files to parameterize simulations rather than hard-coding values
- **Gymnasium compatibility**: Maintain compatibility with standard RL interfaces for broad ecosystem integration
- **Data inclusion**: Package necessary data files (CSV, JSON, YAML, NPY, PNG) with the distribution

### Extension Guidelines

When extending EV2Gym:

1. **Follow existing patterns**: Study current implementations before creating new components
2. **Maintain backwards compatibility**: Ensure existing configurations continue to work
3. **Document thoroughly**: Add docstrings and update relevant documentation
4. **Test comprehensively**: Validate both isolated functionality and system integration
5. **Consider performance**: Profile computational performance for algorithms that will run many timesteps

Sources: [setup.py:25-28](), [setup.py:16]()

---

