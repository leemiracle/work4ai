<!-- source: DeepWiki mcp.deepwiki.com · repo rll/rllab · extra page TRPO and Policy Gradient Methods · fetched 2026-11-13 -->

# TRPO and Policy Gradient Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/trpo_gym_cartpole.py](examples/trpo_gym_cartpole.py)
- [examples/trpo_gym_pendulum.py](examples/trpo_gym_pendulum.py)
- [examples/trpo_gym_tf_cartpole.py](examples/trpo_gym_tf_cartpole.py)
- [rllab/algos/batch_polopt.py](rllab/algos/batch_polopt.py)
- [rllab/algos/tnpg.py](rllab/algos/tnpg.py)
- [rllab/algos/trpo.py](rllab/algos/trpo.py)
- [rllab/sampler/base.py](rllab/sampler/base.py)
- [scripts/resume_training.py](scripts/resume_training.py)
- [scripts/run_experiment_lite.py](scripts/run_experiment_lite.py)

</details>



## Purpose

This document explains the implementation and usage of Trust Region Policy Optimization (TRPO) and related Policy Gradient methods in rllab. It covers the base architecture for batch policy optimization algorithms, details of the TRPO implementation, and how to use these algorithms in practice. For information about evolutionary methods like CEM and CMA-ES, see [Evolutionary Methods](#3.3.3), and for details about DDPG, see [DDPG](#3.3.2).

## Policy Gradient Methods Overview

Policy Gradient methods are a family of reinforcement learning algorithms that directly optimize a policy by estimating the gradient of expected return with respect to the policy parameters. In rllab, these methods are implemented through a common base class called `BatchPolopt` (Batch Policy Optimization).

```mermaid
graph TD
    subgraph "Policy Gradient Architecture"
        BatchPolopt["BatchPolopt (Batch Policy Optimization)"]
        NPO["NPO (Natural Policy Optimization)"]
        VPG["VPG (Vanilla Policy Gradient)"]
        TRPO["TRPO (Trust Region Policy Optimization)"]
        TNPG["TNPG (Truncated Natural Policy Gradient)"]
        
        BatchPolopt --> NPO
        BatchPolopt --> VPG
        NPO --> TRPO
        NPO --> TNPG
    end
    
    subgraph "Core Components Used"
        Policy["Policy (GaussianMLP, CategoricalMLP, etc.)"]
        Baseline["Baseline (LinearFeatureBaseline, etc.)"]
        Env["Environment (GymEnv, MujocoEnv, etc.)"]
        Sampler["BatchSampler"]
        CG["ConjugateGradientOptimizer"]
    end
    
    TRPO --> CG
    TNPG --> CG
    BatchPolopt --> Sampler
    BatchPolopt --> Policy
    BatchPolopt --> Baseline
    BatchPolopt --> Env
```

Sources:
- [rllab/algos/batch_polopt.py]()
- [rllab/algos/trpo.py]()
- [rllab/algos/tnpg.py]()

## Batch Policy Optimization

The `BatchPolopt` class is the foundation for implementing batch sampling-based policy optimization methods in rllab. It provides a structured workflow for collecting experience samples and updating policy parameters.

### Key Components of BatchPolopt

| Component | Description |
|-----------|-------------|
| Environment | The simulation environment the agent interacts with |
| Policy | Determines the agent's behavior (stochastic or deterministic) |
| Baseline | Used to reduce variance in policy gradient estimation |
| BatchSampler | Collects samples from the environment |
| Optimizer | Updates policy parameters based on collected samples |

### BatchPolopt Workflow

```mermaid
sequenceDiagram
    participant Driver as "Training Driver"
    participant BatchPolopt
    participant Sampler as "BatchSampler"
    participant Policy
    participant Baseline
    participant Environment

    Driver->>BatchPolopt: train()
    activate BatchPolopt
    BatchPolopt->>BatchPolopt: start_worker()
    BatchPolopt->>BatchPolopt: init_opt()
    
    loop For each iteration
        BatchPolopt->>Sampler: obtain_samples(itr)
        activate Sampler
        Sampler->>Policy: get_param_values()
        Sampler->>Environment: sample_paths()
        Sampler-->>BatchPolopt: return paths
        deactivate Sampler
        
        BatchPolopt->>Sampler: process_samples(itr, paths)
        activate Sampler
        Sampler->>Baseline: predict(paths)
        Sampler->>Sampler: calculate advantages and returns
        Sampler->>Baseline: fit(paths)
        Sampler-->>BatchPolopt: return samples_data
        deactivate Sampler
        
        BatchPolopt->>BatchPolopt: log_diagnostics(paths)
        BatchPolopt->>BatchPolopt: optimize_policy(itr, samples_data)
        BatchPolopt->>BatchPolopt: get_itr_snapshot(itr, samples_data)
        BatchPolopt->>BatchPolopt: save snapshot
    end
    
    BatchPolopt->>BatchPolopt: shutdown_worker()
    BatchPolopt-->>Driver: return
    deactivate BatchPolopt
```

The key method in `BatchPolopt` is `train()`, which implements the main training loop for policy optimization algorithms. The workflow is as follows:

1. Start workers (for parallel sampling if needed)
2. Initialize optimization procedure
3. For each iteration:
   - Collect samples using the current policy
   - Process samples to compute advantages, returns, etc.
   - Log diagnostics from environment, policy, and baseline
   - Optimize policy using collected samples
   - Save a snapshot of the current state
4. Shut down workers when training is complete

Sources:
- [rllab/algos/batch_polopt.py:37-165]()
- [rllab/sampler/base.py:41-182]()

## Trust Region Policy Optimization (TRPO)

TRPO is a policy optimization algorithm that improves upon standard policy gradient methods by limiting the size of policy updates to ensure stable learning. It uses a constraint on the KL divergence between the old and new policies to create a "trust region" in which the optimization is performed.

### TRPO Implementation

In rllab, TRPO inherits from the `NPO` (Natural Policy Optimization) class and uses a `ConjugateGradientOptimizer` to solve the constrained optimization problem efficiently.

```mermaid
classDiagram
    class RLAlgorithm {
        +train()
    }
    
    class BatchPolopt {
        +env
        +policy
        +baseline
        +sampler
        +batch_size
        +max_path_length
        +discount
        +train()
        +init_opt()
        +optimize_policy()
        +get_itr_snapshot()
    }
    
    class NPO {
        +optimizer
        +init_opt()
        +optimize_policy()
        +get_itr_snapshot()
    }
    
    class TRPO {
        +__init__(optimizer=ConjugateGradientOptimizer)
    }
    
    class ConjugateGradientOptimizer {
        +optimize()
    }
    
    RLAlgorithm <|-- BatchPolopt
    BatchPolopt <|-- NPO
    NPO <|-- TRPO
    TRPO --> ConjugateGradientOptimizer
```

TRPO's implementation in rllab is compact because most of the functionality is inherited from the `NPO` class. The main difference is that TRPO uses a `ConjugateGradientOptimizer` by default, which is specifically designed to efficiently solve the constrained optimization problem in TRPO.

Sources:
- [rllab/algos/trpo.py:1-21]()

### Related Algorithm: TNPG

Truncated Natural Policy Gradient (TNPG) is closely related to TRPO. Like TRPO, it also inherits from `NPO` and uses a `ConjugateGradientOptimizer`. The main difference is in the optimizer configuration:

- TNPG uses `max_backtracks=1` by default
- This makes TNPG more aggressive in its updates compared to TRPO

Sources:
- [rllab/algos/tnpg.py:1-24]()

## Using TRPO in rllab

### Basic Example

Here's how to use TRPO with a discrete action space environment (CartPole):

```mermaid
graph TD
    subgraph "TRPO CartPole Example Implementation"
        A["1. Create and normalize environment"]
        B["2. Create policy (CategoricalMLPPolicy)"]
        C["3. Create baseline (LinearFeatureBaseline)"]
        D["4. Configure TRPO algorithm"]
        E["5. Train the policy"]
        
        A --> B
        B --> C
        C --> D
        D --> E
    end
```

The key components in the example are:

1. **Environment**: GymEnv with normalization wrapper
2. **Policy**: CategoricalMLPPolicy for discrete action spaces
3. **Baseline**: LinearFeatureBaseline for variance reduction
4. **Algorithm**: TRPO with configured hyperparameters
5. **Runner**: run_experiment_lite for experiment management

For continuous action space environments (like Pendulum), the structure is similar but uses a GaussianMLPPolicy instead.

Sources:
- [examples/trpo_gym_cartpole.py:1-49]()
- [examples/trpo_gym_pendulum.py:1-48]()

### Key Configuration Parameters

When using TRPO, the following parameters are important to configure:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| batch_size | Number of samples to collect per iteration | 4000 |
| max_path_length | Maximum length of a single trajectory | env.horizon |
| n_itr | Number of iterations to train | 50 |
| discount | Discount factor for future rewards | 0.99 |
| step_size | Maximum KL divergence between old and new policy | 0.01 |
| gae_lambda | Lambda parameter for Generalized Advantage Estimation | 1 |
| center_adv | Whether to normalize advantages | True |

Sources:
- [examples/trpo_gym_cartpole.py:24-34]()
- [examples/trpo_gym_pendulum.py:23-33]()
- [rllab/algos/batch_polopt.py:43-84]()

## Sampling and Advantage Calculation

A critical component of policy gradient methods is how samples are collected and processed to compute advantage estimates.

### Sample Processing Workflow

```mermaid
flowchart TD
    subgraph "Sample Processing in BaseSampler"
        A["1. Collect trajectories (paths)"]
        B["2. Predict baselines for each path"]
        C["3. Calculate deltas (rewards + discounted next baseline - current baseline)"]
        D["4. Calculate advantages using GAE"]
        E["5. Calculate returns (discounted rewards)"]
        F["6. Process observations, actions, rewards, etc."]
        G["7. Center advantages (if center_adv=True)"]
        H["8. Shift advantages to positive (if positive_adv=True)"]
        I["9. Fit baseline using collected data"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
        G --> H
        H --> I
    end
```

The `BaseSampler.process_samples` method performs these operations:

1. Predicts baseline values for each path
2. Computes advantage estimates using Generalized Advantage Estimation (GAE)
3. Computes discounted returns
4. Normalizes advantages (if configured)
5. Fits the baseline to the collected data
6. Logs metrics like average return, entropy, etc.

Sources:
- [rllab/sampler/base.py:48-182]()

## Running Experiments with TRPO

The `run_experiment_lite` function provides a convenient way to run TRPO experiments with proper logging and snapshot management.

```mermaid
graph TD
    subgraph "TRPO Experiment Workflow"
        A["Define environment, policy, baseline"]
        B["Configure TRPO algorithm"]
        C["Create run_task function"]
        D["Call run_experiment_lite"]
        E["Training executes and logs results"]
        
        A --> B
        B --> C
        C --> D
        D --> E
    end
    
    subgraph "run_experiment_lite parameters"
        P1["n_parallel: Number of parallel workers"]
        P2["snapshot_mode: How to save snapshots"]
        P3["seed: Random seed for reproducibility"]
        P4["plot: Whether to generate plots"]
    end
    
    D --> P1
    D --> P2
    D --> P3
    D --> P4
```

The `run_experiment_lite` function handles:

1. Setting up logging directories
2. Managing random seeds
3. Parallel sampling (if configured)
4. Saving snapshots of the algorithm state
5. Generating plots (if enabled)

Sources:
- [examples/trpo_gym_cartpole.py:39-49]()
- [examples/trpo_gym_pendulum.py:38-48]()
- [scripts/run_experiment_lite.py:22-134]()

## TensorFlow Implementation

rllab also provides a TensorFlow implementation of TRPO in the `sandbox.rocky.tf.algos.trpo` module, which can be used with TensorFlow policies. The usage is similar to the theano version, but it requires wrapping environments in a `TfEnv`.

Sources:
- [examples/trpo_gym_tf_cartpole.py:1-42]()

## Resuming Training

If training is interrupted, it can be resumed from a saved snapshot using the `resume_from` parameter or the `resume_training.py` script.

Sources:
- [scripts/resume_training.py:1-59]()

---

