<!-- source: DeepWiki mcp.deepwiki.com · repo rll/rllab · page 4 Running Experiments · fetched 2026-11-13 -->

# Running Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user/experiments.rst](docs/user/experiments.rst)
- [docs/user/gym_integration.rst](docs/user/gym_integration.rst)
- [examples/cluster_gym_mujoco_demo.py](examples/cluster_gym_mujoco_demo.py)
- [rllab/config.py](rllab/config.py)
- [rllab/misc/instrument.py](rllab/misc/instrument.py)
- [tests/test_instrument.py](tests/test_instrument.py)

</details>



This document explains how to configure and run reinforcement learning experiments using rllab's experiment system. It covers both basic local execution and more advanced features like hyperparameter sweeping, distributed computation, and experiment logging. For information about specific algorithms, see [Algorithm System](#3.3).

## Experiment Workflow

The rllab experiment system provides a unified interface for running experiments locally or on remote computing resources. At its core, the system follows this workflow:

```mermaid
graph TD
    subgraph "Experiment Setup"
        ED["Environment Definition"] --> PD["Policy Definition"]
        PD --> BD["Baseline Definition"]
        BD --> AD["Algorithm Definition"]
        AD --> EC["Experiment Configuration"]
    end
    
    subgraph "Execution Options"
        EC --> LR["Local Runner"]
        EC --> DR["Docker Runner"]
        EC --> ER["EC2 Runner"]
        EC --> KR["Kubernetes Runner"]
    end
    
    subgraph "Results & Analysis"
        LR --> LS["Local Storage"]
        DR --> LS
        ER --> S3["S3 Storage"]
        KR --> S3
        LS --> VIS["Visualization"]
        S3 --> VIS
    end
```

Sources: [docs/user/experiments.rst:8-96](docs/user/experiments.rst:8-96)

## Basic Experiment Structure

rllab supports two main modes for running experiments:

1. **Regular mode**: Direct execution of experiment code
2. **Pickled mode**: Serialized experiment execution with more configuration options

### Regular Mode Example

In regular mode, you directly instantiate and run algorithm objects. This is straightforward but lacks support for distributed execution and other advanced features.

Sources: [docs/user/experiments.rst:8-98](docs/user/experiments.rst:8-98)

### Pickled Mode Example

The recommended way to run experiments is using "pickled" mode via the `run_experiment_lite` function. This approach separates configuration from execution and enables more advanced features.

The basic structure involves:
1. Defining a `run_task` function containing experiment logic
2. Calling `run_experiment_lite` with this function and execution parameters

```mermaid
graph TD
    subgraph "Pickled Experiment Flow"
        RT["run_task() function"] --> REL["run_experiment_lite()"]
        REL --> SER["Serialize Experiment"]
        SER --> MOD["Select Execution Mode"]
        MOD --> EXEC["Execute Experiment"]
        EXEC --> LOG["Log Results"]
    end
```

Sources: [docs/user/experiments.rst:99-156](docs/user/experiments.rst:99-156), [rllab/misc/instrument.py:338-602](rllab/misc/instrument.py:338-602)

## Using run_experiment_lite

The main entry point for running experiments is the `run_experiment_lite` function in [rllab/misc/instrument.py](rllab/misc/instrument.py).

### Key Parameters

- `stub_method_call`: The method or function to execute
- `batch_tasks`: For batch processing of multiple experiments
- `exp_prefix`: Prefix for experiment name (used in logging)
- `exp_name`: Specific name for the experiment
- `mode`: Execution mode (`local`, `local_docker`, `ec2`, or `lab_kube`)
- `use_gpu`: Whether to use GPU for computation
- `n_parallel`: Number of parallel workers for sampling
- `snapshot_mode`: When to save snapshots (`last`, `all`, `gap`, or `none`)
- `seed`: Random seed for reproducibility
- `variant`: Dictionary of experiment parameters

### Execution Modes

The system supports several execution modes:

| Mode | Description | Use Case |
|------|-------------|----------|
| `local` | Runs locally on your machine | Development, small experiments |
| `local_docker` | Runs in a Docker container locally | Isolating dependencies |
| `ec2` | Runs on Amazon EC2 instances | Large-scale experiments |
| `lab_kube` | Runs on Kubernetes cluster | Distributed computing environments |

Sources: [rllab/misc/instrument.py:338-602](rllab/misc/instrument.py:338-602)

## Hyperparameter Sweeps with VariantGenerator

For systematic exploration of hyperparameters, rllab provides the `VariantGenerator` class. This tool helps generate experiment variants with different parameter combinations.

### Basic Usage

```mermaid
graph LR
    subgraph "VariantGenerator Workflow"
        VG["VariantGenerator()"] --> ADD["Add Parameters"]
        ADD --> GV["Generate Variants"]
        GV --> RUN["Run Experiments"]
    end
```

The VariantGenerator can be used in two ways:

1. **Method-Based**: Add parameters directly with the `add` method
2. **Class-Based**: Create a subclass with `@variant` decorated methods

### Parameter Dependencies

VariantGenerator supports dependencies between parameters by defining parameters as functions of other parameters. This is useful when certain parameter combinations only make sense in specific contexts.

Sources: [rllab/misc/instrument.py:164-287](rllab/misc/instrument.py:164-287), [examples/cluster_gym_mujoco_demo.py:10-52](examples/cluster_gym_mujoco_demo.py:10-52)

## Example: Hyperparameter Sweep

Here's how to use VariantGenerator for a hyperparameter sweep:

```mermaid
graph TD
    subgraph "Hyperparameter Sweep Example"
        VGC["Define VariantGenerator Class"] --> SS["Specify Step Sizes"]
        SS --> SSEEDs["Specify Seeds"] 
        SSEEDs --> GV["Generate Variants"]
        GV --> LP["Loop Through Variants"]
        LP --> REL["Call run_experiment_lite"]
    end
```

The example in [examples/cluster_gym_mujoco_demo.py](examples/cluster_gym_mujoco_demo.py) demonstrates:
1. Creating a subclass of VariantGenerator
2. Defining parameters as decorated methods
3. Generating variants
4. Running experiments with different parameters

Sources: [examples/cluster_gym_mujoco_demo.py:1-72](examples/cluster_gym_mujoco_demo.py:1-72)

## Distributed Execution

rllab supports running experiments on cloud infrastructure, which is particularly valuable for large-scale experiments.

### EC2 Execution

When using `mode="ec2"`, experiments are executed on Amazon EC2 instances. The system handles:
- Instance creation
- Code synchronization
- Experiment execution
- Result synchronization to S3
- Instance termination (optional)

```mermaid
graph TD
    subgraph "EC2 Execution Flow"
        REL["run_experiment_lite()"] --> SYNC["Sync Code to S3"]
        SYNC --> LAUNCH["Launch EC2 Instance"]
        LAUNCH --> SETUP["Setup Environment"]
        SETUP --> RUN["Run Experiment"]
        RUN --> LOGS["Sync Logs to S3"]
        LOGS --> TERM["Terminate Instance"]
    end
```

Configuration parameters for EC2 are specified in `rllab/config.py` and can be overridden in your local `config_personal.py`.

Sources: [rllab/misc/instrument.py:743-921](rllab/misc/instrument.py:743-921), [rllab/config.py:20-48](rllab/config.py:20-48)

### Docker and Kubernetes

rllab also supports execution in Docker containers (locally or remotely) and on Kubernetes clusters. These modes provide isolated environments with controlled dependencies.

Sources: [rllab/misc/instrument.py:668-735](rllab/misc/instrument.py:668-735), [rllab/misc/instrument.py:548-602](rllab/misc/instrument.py:548-602)

## Logging and Result Management

Experiment results are saved according to the configuration:

1. **Local Mode**: Results are saved to a local directory specified by `log_dir`
2. **EC2/Kubernetes Mode**: Results are synced to S3 specified by `AWS_S3_PATH`

The system can be configured to sync logs periodically during execution and/or upon termination, which is useful for monitoring long-running experiments.

### Snapshot Management

The `snapshot_mode` parameter controls when experiment snapshots are saved:
- `last`: Save only the final state
- `all`: Save after each iteration
- `gap`: Save at specific intervals
- `none`: Don't save snapshots

Sources: [rllab/misc/instrument.py:461-476](rllab/misc/instrument.py:461-476), [rllab/misc/instrument.py:835-892](rllab/misc/instrument.py:835-892)

## OpenAI Gym Integration

rllab provides seamless integration with OpenAI Gym environments. You can use the `GymEnv` wrapper to run rllab algorithms on Gym environments and submit results to the Gym leaderboard.

Sources: [docs/user/gym_integration.rst:1-93](docs/user/gym_integration.rst:1-93)

## Example Workflow: From Definition to Execution

This diagram illustrates the complete workflow from defining an experiment to execution and result collection:

```mermaid
graph TD
    subgraph "Complete Experiment Workflow"
        ENV["Define Environment"] --> POL["Define Policy"]
        POL --> BASE["Define Baseline"]
        BASE --> ALGO["Define Algorithm"]
        
        ALGO --> TASK["Create run_task() Function"]
        
        VG["Create VariantGenerator"] --> ADD["Add Parameter Variants"]
        ADD --> VAR["Generate Variants"]
        
        TASK --> REL["Call run_experiment_lite()"]
        VAR --> REL
        
        REL --> MODE{"Select Mode"}
        MODE -->|"local"| LOCAL["Execute Locally"]
        MODE -->|"ec2"| EC2["Execute on EC2"]
        MODE -->|"docker"| DOCKER["Execute in Docker"]
        MODE -->|"kube"| KUBE["Execute on Kubernetes"]
        
        LOCAL --> RESULT["Collect Results"]
        EC2 --> RESULT
        DOCKER --> RESULT
        KUBE --> RESULT
    end
```

Sources: [docs/user/experiments.rst:99-156](docs/user/experiments.rst:99-156), [rllab/misc/instrument.py:338-602](rllab/misc/instrument.py:338-602)

---

