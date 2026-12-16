<!-- source: DeepWiki mcp.deepwiki.com · repo rll/rllab · page 7 Examples and Tutorials · fetched 2026-11-13 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cluster_demo.py](examples/cluster_demo.py)
- [examples/ddpg_cartpole.py](examples/ddpg_cartpole.py)
- [examples/trpo_cartpole_recurrent.py](examples/trpo_cartpole_recurrent.py)
- [examples/trpo_gym_cartpole.py](examples/trpo_gym_cartpole.py)
- [examples/trpo_gym_pendulum.py](examples/trpo_gym_pendulum.py)
- [examples/trpo_gym_tf_cartpole.py](examples/trpo_gym_tf_cartpole.py)

</details>



This page provides a collection of practical examples and tutorials for using rllab in reinforcement learning tasks. These examples demonstrate how to implement different algorithms, work with various environments, and utilize rllab's experiment management features. For information on specific components like environments, policies, or algorithms, please refer to their respective documentation pages in the [Core Components](#3) section.

## Common Example Structure

Most examples in rllab follow a consistent structure with these key elements:

```mermaid
graph TD
    A["Import rllab components"] --> B["Define run_task function"]
    B --> C["Create and normalize environment"]
    B --> D["Initialize policy"]
    B --> E["Set up baseline"]
    C & D & E --> F["Configure algorithm"]
    F --> G["Train agent"]
    B --> H["Call run_experiment_lite"]
```

This structure allows for clean separation of experiment configuration from execution, enabling features like hyperparameter tuning and distributed execution.

Sources: [examples/trpo_gym_cartpole.py:1-49](), [examples/trpo_gym_pendulum.py:1-48]()

## Basic Algorithm Examples

### TRPO with Discrete Action Spaces (CartPole)

The CartPole example demonstrates using Trust Region Policy Optimization (TRPO) with an environment that has a discrete action space:

```mermaid
graph LR
    ENV["GymEnv (CartPole-v0)"] --> NORM["normalize()"]
    NORM --> TRPO["TRPO algorithm"]
    POL["CategoricalMLPPolicy"] --> TRPO
    BASE["LinearFeatureBaseline"] --> TRPO
    TRPO --> TRAIN["algo.train()"]
```

Key components:
- `GymEnv` for OpenAI Gym integration
- `normalize` wrapper for observation/reward normalization
- `CategoricalMLPPolicy` for discrete action spaces
- `LinearFeatureBaseline` for value function approximation

Sources: [examples/trpo_gym_cartpole.py:1-36]()

### TRPO with Continuous Action Spaces (Pendulum)

The Pendulum example demonstrates TRPO with a continuous action space environment:

```mermaid
graph LR
    ENV["GymEnv (Pendulum-v0)"] --> NORM["normalize()"]
    NORM --> TRPO["TRPO algorithm"]
    POL["GaussianMLPPolicy"] --> TRPO
    BASE["LinearFeatureBaseline"] --> TRPO
    TRPO --> TRAIN["algo.train()"]
```

Key components:
- `GaussianMLPPolicy` for continuous action spaces (instead of `CategoricalMLPPolicy`)
- Same baseline and algorithm structure as the discrete case

Sources: [examples/trpo_gym_pendulum.py:1-36]()

### Comparison of Policy Types

| Environment | Action Space | Policy Type | Example File |
|-------------|--------------|-------------|--------------|
| CartPole-v0 | Discrete | `CategoricalMLPPolicy` | trpo_gym_cartpole.py |
| Pendulum-v0 | Continuous | `GaussianMLPPolicy` | trpo_gym_pendulum.py |

### DDPG Example

Deep Deterministic Policy Gradient (DDPG) is an off-policy algorithm designed for continuous action spaces:

```mermaid
graph TD
    ENV["CartpoleEnv"] --> NORM["normalize()"]
    NORM --> DDPG["DDPG algorithm"]
    POL["DeterministicMLPPolicy"] --> DDPG
    QF["ContinuousMLPQFunction"] --> DDPG
    ES["OUStrategy"] --> DDPG
    DDPG --> TRAIN["algo.train()"]
```

Key components:
- `DeterministicMLPPolicy` instead of stochastic policies
- `OUStrategy` for exploration (Ornstein-Uhlenbeck process)
- `ContinuousMLPQFunction` for Q-value estimation

Sources: [examples/ddpg_cartpole.py:1-40]()

## Advanced Usage Examples

### Recurrent Policies

rllab supports recurrent neural network policies for environments with partial observability:

```mermaid
graph LR
    ENV["CartpoleEnv"] --> NORM["normalize()"]
    NORM --> TRPO["TRPO algorithm"]
    POL["GaussianGRUPolicy"] --> TRPO
    BASE["LinearFeatureBaseline"] --> TRPO
    OPT["ConjugateGradientOptimizer"] --> TRPO
    TRPO --> TRAIN["algo.train()"]
```

Key differences from standard examples:
- `GaussianGRUPolicy` instead of MLP policies
- Custom optimizer configuration with finite difference Hessian-vector product approach

Sources: [examples/trpo_cartpole_recurrent.py:1-37]()

### TensorFlow Integration

rllab provides TensorFlow integration through the `sandbox.rocky.tf` module:

```mermaid
graph TD
    GYM["GymEnv (CartPole-v0)"] --> NORM["normalize()"]
    NORM --> TFENV["TfEnv wrapper"]
    TFENV --> TRPO["TF TRPO algorithm"]
    POL["TF CategoricalMLPPolicy"] --> TRPO
    BASE["LinearFeatureBaseline"] --> TRPO
    TRPO --> TRAIN["algo.train()"]
```

Key differences:
- `TfEnv` wrapper for environments
- TensorFlow-specific policy implementation from `sandbox.rocky.tf.policies`
- TensorFlow-specific algorithm implementation from `sandbox.rocky.tf.algos`

Sources: [examples/trpo_gym_tf_cartpole.py:1-42]()

## Experiment Management

### Hyperparameter Sweeps

The `cluster_demo.py` example demonstrates how to run multiple experiments with different hyperparameters:

```mermaid
graph TD
    HP["Hyperparameter Loop"] --> EXP["run_experiment_lite"]
    TASK["run_task function"] --> EXP
    EXP -- "mode=ec2" --> CLOUD["EC2 Execution"]
    EXP -- "mode=local" --> LOCAL["Local Execution"]
    VARIANT["variant dictionary"] --> TASK
```

The example shows:
- Nested loops for hyperparameter combinations
- Passing parameters through the `variant` dictionary
- Configuring execution mode (local or EC2)

Sources: [examples/cluster_demo.py:10-54]()

### Common `run_experiment_lite` Parameters

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `n_parallel` | Number of parallel workers for sampling | 1, 4, 8 |
| `snapshot_mode` | When to save snapshots | "last", "all", "gap" |
| `seed` | Random seed for reproducibility | 1, 42, etc. |
| `mode` | Execution mode | "local", "ec2", "docker" |
| `variant` | Dictionary of experiment-specific parameters | `dict(step_size=0.01)` |
| `plot` | Enable plotting (commented out in examples) | True, False |

Sources: [examples/trpo_gym_cartpole.py:39-49](), [examples/cluster_demo.py:38-53]()

## Component Interaction in Examples

This diagram illustrates how the components interact in a typical rllab experiment:

```mermaid
graph TD
    ENV["Environment (GymEnv/CartpoleEnv)"]
    POL["Policy (GaussianMLPPolicy, etc.)"]
    BASE["Baseline (LinearFeatureBaseline)"]
    ALGO["Algorithm (TRPO, DDPG)"]
    SAMP["Sampler (inside algorithm)"]
    EXP["Experiment Runner (run_experiment_lite)"]

    ENV -- "observations" --> POL
    POL -- "actions" --> ENV
    ENV -- "rewards, next states" --> ALGO
    BASE -- "value estimates" --> ALGO
    ALGO -- "policy updates" --> POL
    ALGO -- "collect samples" --> SAMP
    SAMP -- "interacts with" --> ENV
    SAMP -- "executes" --> POL
    EXP -- "configures" --> ALGO
    EXP -- "executes" --> ALGO
```

This diagram shows the flow of information and control in a typical reinforcement learning experiment using rllab.

Sources: [examples/trpo_gym_cartpole.py:9-36](), [examples/ddpg_cartpole.py:10-40]()

## Example Code Workflow

The general workflow for an rllab example follows this pattern:

```mermaid
graph TD
    A["1. Define run_task function"] --> B["2. Create environment"]
    B --> C["3. Initialize policy"]
    C --> D["4. Create baseline"]
    D --> E["5. Configure algorithm"]
    E --> F["6. Train agent (algo.train())"]
    A --> G["7. Configure run_experiment_lite"]
    G --> H["8. Execute experiment"]
```

For more detailed information about specific components:
- For environments, see the [Environment System](#3.1) page
- For policies, see the [Policy System](#3.2) page
- For algorithms, see the [Algorithm System](#3.3) page
- For experiment execution, see the [Running Experiments](#4) page

Sources: [examples/trpo_gym_cartpole.py:1-49](), [examples/trpo_gym_pendulum.py:1-48](), [examples/ddpg_cartpole.py:1-52]()

---

