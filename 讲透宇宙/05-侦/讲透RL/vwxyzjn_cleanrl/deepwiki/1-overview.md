<!-- source: DeepWiki mcp.deepwiki.com · repo vwxyzjn/cleanrl · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/get-started/installation.md](docs/get-started/installation.md)
- [docs/index.md](docs/index.md)
- [docs/rl-algorithms/overview.md](docs/rl-algorithms/overview.md)
- [docs/rl-algorithms/ppo.md](docs/rl-algorithms/ppo.md)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [requirements/requirements-cloud.txt](requirements/requirements-cloud.txt)

</details>



CleanRL is a Deep Reinforcement Learning (DRL) library that provides high-quality, single-file implementations of reinforcement learning algorithms. Unlike traditional modular libraries, CleanRL prioritizes readability and research transparency by implementing each algorithm variant as a standalone script. This design choice allows users to understand the entire implementation—from environment wrappers to neural network updates—without navigating complex inheritance or class hierarchies.

The library is specifically designed for researchers, practitioners, and educators who need to understand exactly how an algorithm works or who wish to prototype advanced features with minimal overhead.

Sources: [README.md:15-27](), [README.md:37-40](), [docs/index.md:16-26](), [docs/index.md:38-40]()

## Philosophy and Design Principles

The core philosophy of CleanRL is "Single-file implementation." Every detail about an algorithm variant is contained within a single standalone file. For instance, `ppo_atari.py` contains all the logic for PPO, Atari-specific convolutional architectures, and environment preprocessing in approximately 340 lines of code.

**Key Principles:**
- **No Abstractions:** Avoid complex class hierarchies and modular components that hide implementation details.
- **Standalone Scripts:** Scripts are not meant to be imported as a library; they are meant to be executed or modified directly. [docs/index.md:38-40]()
- **Feature Rich:** Despite their simplicity, scripts include Tensorboard logging, local reproducibility via seeding, video capture, and Weights & Biases integration. [README.md:21-26]()
- **Research Friendly:** Performance is benchmarked against established baselines (7+ algorithms across 34+ games). [README.md:22-22]()

Sources: [README.md:19-27](), [docs/index.md:18-26]()

## System Architecture

CleanRL organizes its codebase by algorithm family and environment target. The following diagram bridges the conceptual algorithm space to the specific file entities in the repository.

**Algorithm to File Mapping**
```mermaid
graph TD
    subgraph "Algorithm Implementation Files"
        [ppo.py] --> [ppo_atari.py]
        [ppo.py] --> [ppo_continuous_action.py]
        [dqn.py] --> [dqn_atari.py]
        [sac_continuous_action.py] --> [sac_atari.py]
        [ddpg_continuous_action.py] --> [ddpg_continuous_action_jax.py]
    end
    
    subgraph "Environment Targets"
        [Classic_Control] --> [ppo.py]
        [Atari_Games] --> [ppo_atari.py]
        [MuJoCo] --> [ppo_continuous_action.py]
        [Procgen] --> [ppo_procgen.py]
    end
    
    subgraph "Backend Tech"
        [PyTorch] --- [ppo.py]
        [JAX_Flax] --- [dqn_jax.py]
        [EnvPool_C++] --- [ppo_atari_envpool.py]
    end
```
Sources: [README.md:135-167](), [docs/rl-algorithms/overview.md:3-33]()

## Algorithm Implementation Structure

Every CleanRL script follows a standardized layout. This consistency allows users to quickly locate specific components (like the loss function or the environment setup) across different files.

**Code Entity Space: Standard File Layout**
```mermaid
graph TD
    subgraph "Script Structure"
        A["parse_args()"] --> B["Args Dataclass"]
        B --> C["make_env() Wrapper"]
        C --> D["Agent Class (nn.Module)"]
        D --> E["Training Loop"]
    end

    subgraph "Execution Flow"
        E --> F["rollout_phase"]
        F --> G["advantage_calculation"]
        G --> H["update_phase"]
        H --> I["logging_phase"]
    end

    subgraph "External Integrations"
        I --> J["SummaryWriter (Tensorboard)"]
        I --> K["wandb.log()"]
    end
```

### Key Components:
1.  **`Args` Dataclass**: Uses `tyro` to define command-line arguments directly from a Python dataclass. [pyproject.toml:25-25]()
2.  **`make_env()`**: A utility function to create and wrap environments (e.g., adding `RecordEpisodeStatistics`). [docs/rl-algorithms/ppo.md:174-182]()
3.  **Agent/QNetwork**: Neural network definitions using `torch.nn.Module` or Flax `nn.Module`. [docs/rl-algorithms/ppo.md:86-86]()
4.  **Training Loop**: The main block where experience collection and gradient updates occur.

Sources: [ppo.py](), [dqn.py](), [docs/rl-algorithms/ppo.md:83-92]()

## Core Algorithm Variants

CleanRL provides a wide array of implementations tailored for specific performance or environment needs:

| Algorithm | PyTorch Implementation | JAX Implementation | Target Environments |
| :--- | :--- | :--- | :--- |
| **PPO** | `ppo.py` | `ppo_atari_envpool_xla_jax.py` | Classic, Atari, MuJoCo, Procgen |
| **DQN** | `dqn.py` | `dqn_jax.py` | Classic, Atari |
| **SAC** | `sac_continuous_action.py` | - | MuJoCo, Atari |
| **C51** | `c51.py` | `c51_jax.py` | Classic, Atari |
| **DDPG** | `ddpg_continuous_action.py` | `ddpg_continuous_action_jax.py` | MuJoCo |
| **TD3** | `td3_continuous_action.py` | `td3_continuous_action_jax.py` | MuJoCo |

Sources: [README.md:135-167](), [docs/rl-algorithms/overview.md:3-33]()

## Environment Integrations

CleanRL integrates with several environment suites, often using specialized wrappers to match the original papers' performance.

```mermaid
graph LR
    subgraph "Environment Ecosystem"
        Gym["Gym/Gymnasium"] --> Wrappers["Wrappers"]
        Wrappers --> Vec["Vectorized Envs"]
    end

    subgraph "Specific Suites"
        Vec --> Atari["ale-py (Atari)"]
        Vec --> MuJoCo["mujoco"]
        Vec --> Proc["procgen"]
        Vec --> EP["EnvPool (High Perf)"]
    end
```

- **Atari**: Uses standard preprocessing like `NoopResetEnv`, `MaxAndSkipEnv`, and `FrameStack`. [pyproject.toml:29-34]()
- **MuJoCo**: Often requires `NormalizeObservation` and `NormalizeReward` wrappers. [pyproject.toml:37-40]()
- **EnvPool**: Provides a 3-4x speedup by using C++ based vectorization and XLA interfaces for JAX. [README.md:111-116](), [pyproject.toml:35-35]()

Sources: [pyproject.toml:28-59](), [docs/rl-algorithms/ppo.md:30-32]()

## Scaling and Cloud Deployment

While the implementations are single-file, CleanRL is designed to scale.
- **Experiment Tracking**: Integrated with `TensorBoard` and `Weights & Biases` via simple flags (e.g., `--track`). [README.md:65-74]()
- **AWS Batch**: Infrastructure can be provisioned via `terraform/` to run thousands of experiments in parallel. [README.md:27-27](), [pyproject.toml:70-73]()
- **Docker**: Provides reproducible environments for cloud execution. [README.md:27-27]()

Sources: [README.md:15-27](), [pyproject.toml:70-73]()

---

