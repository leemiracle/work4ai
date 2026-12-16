<!-- source: DeepWiki mcp.deepwiki.com · repo vwxyzjn/cleanrl · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/get-started/installation.md](docs/get-started/installation.md)
- [docs/index.md](docs/index.md)
- [pyproject.toml](pyproject.toml)
- [requirements/requirements-cloud.txt](requirements/requirements-cloud.txt)

</details>



CleanRL provides high-quality single-file implementations of deep reinforcement learning algorithms. This section guides you through installation, basic usage, and accessing pre-trained models. Each algorithm is self-contained in a single Python file, making it easy to understand, modify, and experiment with.

## Quick Start

The fastest way to get started with CleanRL is:

```bash
git clone https://github.com/vwxyzjn/cleanrl.git && cd cleanrl
uv pip install .
uv run python cleanrl/ppo.py --env-id CartPole-v1 --total-timesteps 50000
```

This will train a PPO agent on the CartPole environment. Training metrics are automatically logged to TensorBoard in the `runs/` directory.

Sources: [README.md:48-63](), [docs/get-started/installation.md:8-13]()

## Getting Started Workflow

The typical workflow for using CleanRL follows these stages:

```mermaid
flowchart LR
    A["Installation<br/>(uv pip install)"] --> B["Choose<br/>Algorithm File"]
    B --> C["Run Training<br/>Script"]
    C --> D["Monitor via<br/>SummaryWriter/WandB"]
    D --> E["Access Pre-trained<br/>Models"]
    
    A -.->|See 2.1| A
    B -.->|See 2.2| B
    C -.->|See 2.2| C
    E -.->|See 2.3| E
```

Sources: [README.md:42-74](), [pyproject.toml:14-26]()

## File-to-Environment Mapping

CleanRL's single-file implementations are organized by algorithm and environment type. Each file contains the complete logic for that specific variant.

```mermaid
graph TD
    subgraph "Algorithm Files (cleanrl/)"
        PPO["ppo.py"]
        PPO_ATARI["ppo_atari.py"]
        PPO_CONT["ppo_continuous_action.py"]
        DQN["dqn.py"]
        DQN_ATARI["dqn_atari.py"]
        SAC["sac_continuous_action.py"]
        SAC_ATARI["sac_atari.py"]
    end
    
    subgraph "Environment Types"
        CLASSIC["Classic Control<br/>(Gymnasium)"]
        ATARI["Atari Games<br/>(ale-py)"]
        MUJOCO["MuJoCo<br/>(mujoco)"]
    end
    
    PPO --> CLASSIC
    PPO_ATARI --> ATARI
    PPO_CONT --> MUJOCO
    DQN --> CLASSIC
    DQN_ATARI --> ATARI
    SAC --> MUJOCO
    SAC_ATARI --> ATARI
```

Sources: [README.md:135-166](), [pyproject.toml:28-51]()

## Package Manager: uv

CleanRL uses `uv` as its primary package manager for fast, reliable dependency installation. The project requires Python `3.8` to `3.10`.

**Dependency Installation Pattern:**

```mermaid
graph LR
    UV["uv pip install"] --> CORE["Core Dependencies<br/>torch, gymnasium, tyro"]
    UV --> EXTRAS["Optional Extras<br/>[atari], [mujoco], [jax], [envpool]"]
    
    EXTRAS --> ATARI_ENV["Atari Environments"]
    EXTRAS --> MUJOCO_ENV["MuJoCo/dm_control"]
    EXTRAS --> JAX_IMPL["JAX/Flax Implementations"]
    EXTRAS --> OPTUNA["Hyperparameter Tuning"]
```

For details, see [Installation](#2.1).

Sources: [README.md:45-46](), [docs/get-started/installation.md:5-6](), [pyproject.toml:6,28-75]()

## Command-Line Interface Pattern

All CleanRL algorithm files follow a consistent CLI pattern using the `tyro` library to parse a central `Args` dataclass.

```mermaid
graph TD
    SCRIPT["cleanrl/ppo.py"] --> DATACLASS["@dataclass Args"]
    DATACLASS --> TYRO["tyro.cli(Args)"]
    TYRO --> PARSED["Parsed sys.argv"]
    
    DATACLASS --> ENV["env_id: str"]
    DATACLASS --> SEED["seed: int"]
    DATACLASS --> TIMESTEPS["total_timesteps: int"]
    DATACLASS --> TRACK["track: bool (WandB)"]
    DATACLASS --> SAVE["save_model: bool"]
```

For details, see [Basic Usage](#2.2).

Sources: [pyproject.toml:25](), [README.md:56-73]()

## Model Zoo and Monitoring

CleanRL integrates with `huggingface-hub` for model sharing and `Weights & Biases` for experiment tracking.

- **Experiment Tracking**: Use the `--track` flag to log metrics to WandB.
- **Model Zoo**: Download and evaluate pre-trained models using `cleanrl_utils.enjoy`.
- **HuggingFace**: Upload trained agents using the `push_to_hub` functionality.

For details, see [Model Zoo and HuggingFace Integration](#2.3).

Sources: [README.md:11-12,26](), [pyproject.toml:16,22]()

## Next Steps

- [Installation](#2.1) — Detailed guide for setting up environments and optional dependencies.
- [Basic Usage](#2.2) — Learn how to run experiments and configure hyperparameters via CLI.
- [Model Zoo and HuggingFace Integration](#2.3) — Instructions for using pre-trained models and sharing your own.

Sources: [README.md:42-126]()

---

