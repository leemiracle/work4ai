<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/ibc · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/codebase_overview.md](docs/codebase_overview.md)
- [docs/mujoco_setup.md](docs/mujoco_setup.md)
- [docs/workflow.md](docs/workflow.md)

</details>



## Purpose and Scope

This document provides an overview of the Implicit Behavioral Cloning (IBC) repository, which implements the IBC algorithm for robot policy learning using Energy-Based Models (EBMs). IBC treats supervised policy learning as an implicit modeling problem, using MCMC sampling to generate actions rather than explicit regression.

This overview covers the repository's core architecture, key components, and supported environments. For detailed information about specific subsystems, see:
- IBC agents and policy implementation: [Core IBC System](#2)
- Environment configurations: [Environments](#3) 
- Training procedures: [Training and Evaluation](#5)
- Setup and usage instructions: [Developer Guide](#8)

Sources: [README.md:1-327](), [docs/codebase_overview.md:1-31]()

## System Architecture

The IBC repository is organized around a core algorithm implementation with supporting infrastructure for environments, data collection, and evaluation.

#### High-Level Component Organization

```mermaid
graph TB
    subgraph "Entry Points"
        shell["Shell Scripts<br/>run_*.sh"]
        main["main.py<br/>train_eval.py"]
        config["Gin Config Files<br/>*.gin"]
    end
    
    subgraph "Core Algorithm"
        ibc_agent["ImplicitBCAgent<br/>ibc/agents/ibc_agent.py"]
        ibc_policy["IbcPolicy<br/>ibc/agents/ibc_policy.py"]
        mcmc["MCMC Sampling<br/>ibc/agents/mcmc.py"]
        losses["EBM Losses<br/>ibc/losses/ebm_loss.py"]
    end
    
    subgraph "Alternative Agents"
        mse_agent["MseBehavioralCloningAgent<br/>ibc/agents/mse_agent.py"]
        mdn_agent["MdnBehavioralCloningAgent<br/>ibc/agents/mdn_agent.py"]
    end
    
    subgraph "Data Pipeline"
        policy_eval["policy_eval.py<br/>Data Collection"]
        oracles["Oracle Policies<br/>environments/"]
        normalizers["get_normalizers.py<br/>Data Processing"]
    end
    
    subgraph "Environments"
        block_push["Block Pushing<br/>environments/"]
        particle["Particle Navigation<br/>environments/"]
        d4rl["D4RL Tasks<br/>environments/"]
    end
    
    subgraph "Neural Networks"
        mlp_ebm["MLPEBM<br/>networks/"]
        conv_ebm["ConvMLPEBM<br/>networks/"]
        resnet["ResNet Actor<br/>networks/"]
    end
    
    shell --> main
    config --> main
    main --> ibc_agent
    main --> mse_agent
    main --> mdn_agent
    
    ibc_agent --> ibc_policy
    ibc_agent --> mcmc
    ibc_agent --> losses
    ibc_policy --> mcmc
    
    policy_eval --> oracles
    oracles --> block_push
    oracles --> particle
    oracles --> d4rl
    
    ibc_agent --> mlp_ebm
    ibc_agent --> conv_ebm
    mse_agent --> resnet
```

Sources: [README.md:43-109](), [docs/codebase_overview.md:6-26]()

## Core Components

The following diagram maps the key algorithmic concepts to their concrete implementations in the codebase:

#### IBC Algorithm Implementation Mapping

```mermaid
graph TB
    subgraph "Training Process"
        train_eval["train_eval.py:main()"]
        agent_train["agent.train()"]
        compute_loss["agent._compute_loss()"]
    end
    
    subgraph "IBC Agent Core"
        ImplicitBCAgent["ImplicitBCAgent<br/>ibc/agents/ibc_agent.py"]
        ebm_loss["ebm_loss.py:info_nce()<br/>ebm_loss.py:cd_loss()"]
        mcmc_counter["mcmc.py:sample_actions()"]
        gradient_penalty["gradient_loss.py"]
    end
    
    subgraph "Policy Inference"
        IbcPolicy["IbcPolicy<br/>ibc/agents/ibc_policy.py"]
        mcmc_sampling["mcmc.py:dfo_mcmc()<br/>mcmc.py:langevin_mcmc()"]
        MappedCategorical["MappedCategorical<br/>ibc/agents/ibc_policy.py"]
    end
    
    subgraph "Network Architectures"
        MLPEBM["MLPEBM<br/>networks/mlp_ebm.py"]
        ConvMLPEBM["ConvMLPEBM<br/>networks/pixel_ebm.py"]
        SpectralNorm["SpectralNormalization<br/>networks/common.py"]
    end
    
    subgraph "Configuration"
        gin_configs["*.gin files<br/>configs/"]
        hyperparams["batch_size, learning_rate<br/>num_counter_examples"]
        mcmc_params["num_samples, noise_scale<br/>sample_from_buffer"]
    end
    
    train_eval --> ImplicitBCAgent
    ImplicitBCAgent --> agent_train
    agent_train --> compute_loss
    compute_loss --> ebm_loss
    compute_loss --> mcmc_counter
    compute_loss --> gradient_penalty
    
    ImplicitBCAgent --> IbcPolicy
    IbcPolicy --> mcmc_sampling
    IbcPolicy --> MappedCategorical
    
    ImplicitBCAgent --> MLPEBM
    ImplicitBCAgent --> ConvMLPEBM
    MLPEBM --> SpectralNorm
    ConvMLPEBM --> SpectralNorm
    
    gin_configs --> hyperparams
    gin_configs --> mcmc_params
    hyperparams --> ImplicitBCAgent
    mcmc_params --> IbcPolicy
```

Sources: [docs/codebase_overview.md:15-25](), [README.md:76-86]()

## Key Algorithmic Concepts

IBC differs from traditional behavioral cloning approaches by treating policy learning as an implicit modeling problem rather than explicit regression.

| Approach | Implementation | Key Classes | Action Generation |
|----------|---------------|-------------|-------------------|
| **IBC (Implicit)** | Energy-Based Model + MCMC | `ImplicitBCAgent`, `IbcPolicy` | MCMC sampling from energy landscape |
| **MSE (Explicit)** | Direct regression | `MseBehavioralCloningAgent` | Deterministic neural network output |
| **MDN (Explicit)** | Mixture of Gaussians | `MdnBehavioralCloningAgent` | Sampling from learned mixture distribution |

The core insight is that IBC can handle multimodal action distributions and complex behaviors that explicit models struggle with, particularly in high-dimensional action spaces and contact-rich manipulation tasks.

Sources: [README.md:16-18](), [docs/codebase_overview.md:16-23]()

## Training and Evaluation Pipeline

The system follows a standard data collection → training → evaluation workflow:

#### Training Pipeline Flow

```mermaid
flowchart TD
    subgraph "Data Collection"
        oracle_policies["Oracle Policies<br/>oriented_push_oracle.py<br/>particle_oracles.py<br/>reach_oracle.py"]
        policy_eval_collect["policy_eval.py<br/>--mode=collect"]
        tfrecords["TFRecord Files<br/>data/*.tfrecord"]
    end
    
    subgraph "Training Setup"
        get_normalizers["get_normalizers.py<br/>Compute statistics"]
        gin_config["Gin Configuration<br/>configs/*.gin"]
        train_eval_main["train_eval.py:main()"]
    end
    
    subgraph "Training Loop"
        load_data["Load batches from TFRecords"]
        agent_train["agent.train(experience)"]
        log_metrics["Log to TensorBoard"]
        save_checkpoint["Save model checkpoints"]
    end
    
    subgraph "Evaluation"
        policy_eval_eval["policy_eval.py<br/>--mode=evaluate"]
        env_rollout["Environment rollouts"]
        video_recording["MP4 video generation"]
        success_metrics["Success rate, distance metrics"]
    end
    
    oracle_policies --> policy_eval_collect
    policy_eval_collect --> tfrecords
    tfrecords --> get_normalizers
    get_normalizers --> gin_config
    gin_config --> train_eval_main
    
    train_eval_main --> load_data
    load_data --> agent_train
    agent_train --> log_metrics
    log_metrics --> save_checkpoint
    save_checkpoint --> policy_eval_eval
    
    policy_eval_eval --> env_rollout
    env_rollout --> video_recording
    env_rollout --> success_metrics
```

Sources: [docs/workflow.md:1-40](), [README.md:43-109]()

## Environment Support

The repository supports three main categories of environments for testing IBC algorithms:

| Environment | Description | Key Features | Data Generation |
|-------------|-------------|--------------|-----------------|
| **Particle** | N-dimensional navigation | Multi-goal reaching, configurable dimensionality | `particle_oracles.py` |
| **Block Pushing** | Manipulation tasks | States/pixels, REACH/PUSH/INSERT tasks | `oriented_push_oracle.py`, `reach_oracle.py` |
| **D4RL** | Benchmark suite | Human demonstrations, standardized evaluation | Pre-processed datasets |

Each environment includes oracle policies for data generation and standardized evaluation metrics for comparing different behavioral cloning approaches.

Sources: [README.md:114-299](), [docs/codebase_overview.md:8-9]()

## Repository Structure

The codebase is organized to separate algorithm-agnostic components from IBC-specific implementations:

```
ibc/
├── data/                    # Data generation and processing tools
├── environments/            # Environment implementations  
├── networks/               # Neural network architectures
└── ibc/                    # IBC-specific algorithm implementations
    ├── agents/             # Core IBC, MSE, MDN agents
    ├── losses/             # EBM loss functions
    ├── configs/            # Gin configuration files
    └── *.py               # Training utilities
```

This structure enables easy experimentation with different algorithms on the same environments and datasets, while maintaining clear separation between core algorithm logic and supporting infrastructure.

Sources: [docs/codebase_overview.md:3-11]()

---

