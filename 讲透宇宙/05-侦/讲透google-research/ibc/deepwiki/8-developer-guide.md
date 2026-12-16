<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/ibc · page 8 Developer Guide · fetched 2026-11-24 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/codebase_overview.md](docs/codebase_overview.md)
- [docs/mujoco_setup.md](docs/mujoco_setup.md)
- [docs/workflow.md](docs/workflow.md)
- [run_tests.sh](run_tests.sh)

</details>



This document provides practical information for developers working with the IBC (Implicit Behavioral Cloning) codebase. It covers development environment setup, codebase navigation, testing procedures, and contribution guidelines. For detailed setup instructions and running your first experiment, see [Getting Started](#8.1). For specific contribution workflows and testing procedures, see [Contributing and Testing](#8.2).

## Development Environment Overview

The IBC codebase is structured as a research framework with multiple entry points and configuration systems. The development workflow centers around experiment configuration, data collection, training, and evaluation cycles.

### Key Development Files and Entry Points

```mermaid
graph TB
    subgraph "Development Tools"
        A["run_tests.sh<br/>Test Runner"]
        B["CONTRIBUTING.md<br/>Contribution Guidelines"]
        C["docs/<br/>Documentation"]
    end
    
    subgraph "Core Development Workflow"
        D["Shell Scripts<br/>run_*.sh"]
        E["train_eval.py<br/>Main Training Loop"]
        F["policy_eval.py<br/>Data Collection & Evaluation"]
        G["Gin Config Files<br/>*.gin"]
    end
    
    subgraph "Code Organization"
        H["ibc/agents/<br/>Core Algorithms"]
        I["ibc/environments/<br/>Simulation Environments"]
        J["ibc/networks/<br/>Neural Network Models"]
        K["ibc/configs/<br/>Configuration Files"]
    end
    
    subgraph "Output & Debugging"
        L["/tmp/ibc_logs/<br/>Log Directory"]
        M["Tensorboard<br/>localhost:6006"]
        N["*.tfrecord<br/>Training Data"]
        O["operative-gin-config.txt<br/>Saved Hyperparameters"]
    end
    
    A --> H
    A --> I
    A --> J
    
    D --> E
    D --> F
    G --> E
    G --> F
    
    E --> L
    F --> N
    L --> M
    L --> O
    
    C --> B
```

**Sources:** [run_tests.sh:1-50](), [docs/codebase_overview.md:1-31](), [docs/workflow.md:1-40]()

## Codebase Architecture for Developers

Understanding the codebase structure is essential for effective development. The repository follows a modular design with clear separation between algorithms, environments, and utilities.

### Core Module Structure

```mermaid
graph TD
    subgraph "Algorithm Implementation"
        A["ibc/agents/ibc_agent.py<br/>ImplicitBCAgent Class"]
        B["ibc/agents/ibc_policy.py<br/>IbcPolicy Class"]
        C["ibc/agents/mcmc.py<br/>MCMC Optimizers"]
        D["ibc/losses/ebm_loss.py<br/>EBM Loss Functions"]
        E["ibc/losses/gradient_loss.py<br/>Gradient Penalties"]
    end
    
    subgraph "Environment System"
        F["ibc/environments/block_pushing/<br/>Manipulation Tasks"]
        G["ibc/environments/particle/<br/>Navigation Tasks"]
        H["ibc/environments/d4rl/<br/>Benchmark Tasks"]
    end
    
    subgraph "Network Architectures"
        I["ibc/networks/mlp_ebm.py<br/>MLPEBM Class"]
        J["ibc/networks/conv_mlp_ebm.py<br/>ConvMLPEBM Class"]
        K["ibc/networks/actor_network.py<br/>ActorNetwork Class"]
    end
    
    subgraph "Data Pipeline"
        L["ibc/data/get_data.py<br/>Data Loading Functions"]
        M["ibc/data/get_normalizers.py<br/>Normalization Pipeline"]
        N["policy_eval.py<br/>Data Collection Script"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> I
    B --> J
    I --> K
    J --> K
    
    F --> N
    G --> N
    H --> N
    N --> L
    L --> M
```

**Sources:** [docs/codebase_overview.md:6-26]()

## Development Workflow

The typical development cycle involves data collection, configuration setup, training, and evaluation. This workflow is optimized for large-scale experimentation and supports multiple algorithm variants.

### Standard Development Cycle

```mermaid
flowchart TD
    A["Start Development"] --> B["Configure Environment"]
    B --> C{"Data Available?"}
    C -->|No| D["Run policy_eval.py<br/>Generate Oracle Data"]
    C -->|Yes| E["Select Configuration<br/>*.gin files"]
    D --> E
    E --> F["Run Training Script<br/>run_*.sh"]
    F --> G["Monitor Progress<br/>Tensorboard + Logs"]
    G --> H{"Training Complete?"}
    H -->|No| I["Adjust Hyperparameters<br/>Modify *.gin"]
    H -->|Yes| J["Evaluate Results<br/>Check /tmp/ibc_logs/"]
    I --> F
    J --> K["Run Tests<br/>run_tests.sh"]
    K --> L{"Tests Pass?"}
    L -->|No| M["Debug & Fix Issues"]
    L -->|Yes| N["Submit Changes<br/>Follow CONTRIBUTING.md"]
    M --> K
    N --> O["Code Review Process"]
```

**Sources:** [docs/workflow.md:3-40](), [run_tests.sh:16-50](), [CONTRIBUTING.md:19-24]()

## Testing and Quality Assurance

The codebase includes a comprehensive testing framework that validates algorithm implementations, environment functionality, and data processing pipelines.

### Testing Infrastructure

| Component | File | Purpose |
|-----------|------|---------|
| Test Runner | `run_tests.sh` | Executes all Python test files |
| Unit Tests | `*_test.py` | Test individual components |
| Environment Setup | `PYTHONPATH` | Ensures proper module imports |
| Test Discovery | `find` command | Automatically locates test files |

The testing process follows this structure:

```mermaid
graph LR
    subgraph "Test Execution Flow"
        A["run_tests.sh<br/>Main Test Script"]
        B["find *_test.py<br/>Test Discovery"]
        C["PYTHONPATH Setup<br/>Module Path Configuration"]
        D["Individual Test Execution<br/>Python Unit Tests"]
        E["Test Validation<br/>Pass/Fail Results"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    subgraph "Test Coverage Areas"
        F["Agent Tests<br/>Algorithm Validation"]
        G["Environment Tests<br/>Simulation Verification"]
        H["Network Tests<br/>Model Architecture"]
        I["Data Pipeline Tests<br/>Processing Validation"]
    end
    
    B --> F
    B --> G
    B --> H
    B --> I
```

**Sources:** [run_tests.sh:20-43]()

## Configuration Management for Development

The codebase uses the Gin configuration framework extensively. Understanding how to modify and create configurations is crucial for development work.

### Configuration File Hierarchy

- **Base configurations**: Define network architectures and core parameters
- **Task-specific configurations**: Override base settings for specific environments
- **Experimental configurations**: Custom settings for research experiments

Key configuration files include:
- `ibc/configs/mlp_ebm_*.gin` - MLP-based EBM configurations
- `ibc/configs/conv_mlp_*.gin` - Convolutional network configurations  
- `ibc/configs/*_mse.gin` - MSE baseline configurations

## Development Environment Setup

### Required Dependencies

The codebase requires several key dependencies for development:

1. **Core Python packages**: TensorFlow, TF-Agents, Gin-Config
2. **Environment simulation**: PyBullet for manipulation tasks
3. **Optional components**: Mujoco and D4RL for benchmark environments

### Optional Mujoco Setup

For D4RL benchmark support, additional setup is required as documented in [docs/mujoco_setup.md:1-24]():

1. Local Mujoco installation with `~/.mujoco/mujoco200` and `~/.mujoco/mjkey.txt`
2. System dependencies: `libosmesa6-dev`, `patchelf`
3. Python packages: `mujoco_py==2.0.2.5`, D4RL from source

**Sources:** [docs/mujoco_setup.md:4-23]()

## Contributing Guidelines

All contributions must follow the established guidelines:

### Requirements

1. **Contributor License Agreement (CLA)**: Required for all contributions
2. **Code Review Process**: All submissions require review via GitHub pull requests
3. **Community Guidelines**: Follow Google's Open Source Community Guidelines

### Development Standards

- Run `run_tests.sh` before submitting changes
- Ensure all tests pass without errors
- Follow existing code organization patterns
- Document new features and algorithms appropriately

**Sources:** [CONTRIBUTING.md:6-29]()

## Monitoring and Debugging

### Log Analysis

Training and evaluation logs are stored in `/tmp/ibc_logs/` with the following structure:
- Experiment-specific subdirectories (e.g., `mlp_ebm/`)
- `operative-gin-config.txt` contains all hyperparameters used
- Tensorboard logs for visualization at `localhost:6006`

### Common Development Tasks

1. **Adding new environments**: Extend the environment system in `ibc/environments/`
2. **Implementing new algorithms**: Create new agent classes in `ibc/agents/`
3. **Modifying network architectures**: Update models in `ibc/networks/`
4. **Creating new configurations**: Add Gin config files in `ibc/configs/`

**Sources:** [docs/workflow.md:33-40]()

---

