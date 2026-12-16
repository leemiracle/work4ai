# Page: Overview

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

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/get-started/installation.md](docs/get-started/installation.md)
- [docs/index.md](docs/index.md)
- [pyproject.toml](pyproject.toml)
- [requirements/requirements-atari.txt](requirements/requirements-atari.txt)
- [requirements/requirements-cloud.txt](requirements/requirements-cloud.txt)
- [requirements/requirements-dm_control.txt](requirements/requirements-dm_control.txt)
- [requirements/requirements-docs.txt](requirements/requirements-docs.txt)
- [requirements/requirements-envpool.txt](requirements/requirements-envpool.txt)
- [requirements/requirements-jax.txt](requirements/requirements-jax.txt)
- [requirements/requirements-mujoco.txt](requirements/requirements-mujoco.txt)
- [requirements/requirements-pettingzoo.txt](requirements/requirements-pettingzoo.txt)
- [requirements/requirements.txt](requirements/requirements.txt)

</details>



This page provides technical instructions for installing CleanRL and its dependencies. CleanRL utilizes `uv` for modern, high-performance dependency management while maintaining compatibility with `pip` via generated requirements files.

## System Requirements

CleanRL requires Python 3.8 to 3.10 [pyproject.toml:6](). It is designed for high-quality single-file implementations that can scale from local machines to cloud clusters [README.md:15-21]().

## Installation Methods

### Using `uv` (Recommended)

`uv` is the primary tool for managing CleanRL environments. It provides significantly faster installation and reliable dependency resolution [docs/get-started/installation.md:6]().

#### 1. Clone and Basic Install
```bash
git clone https://github.com/vwxyzjn/cleanrl.git && cd cleanrl
uv pip install .
```
Sources: [README.md:51-52](), [docs/get-started/installation.md:11-12]()

#### 2. Running Algorithms
You can use `uv run` to execute scripts within a virtual environment without manual activation:
```bash
uv run python cleanrl/ppo.py --env-id CartPole-v0 --total-timesteps 50000
```
Sources: [README.md:56-59]()

### Using `pip`
For environments where `uv` is not available, CleanRL provides autogenerated requirements files located in the `requirements/` directory [docs/get-started/installation.md:29-33]().

```bash
# Core dependencies
pip install -r requirements/requirements.txt

# Optional dependencies (e.g., Atari)
pip install -r requirements/requirements-atari.txt
```
Sources: [README.md:79-80](), [docs/get-started/installation.md:33-45]()

## Optional Dependencies and Extras

CleanRL uses `project.optional-dependencies` in `pyproject.toml` to manage environment-specific requirements. This allows users to install only what is necessary for their specific research task.

### Installation via Extras
```bash
uv pip install ".[atari]"
uv pip install ".[jax]"
uv pip install ".[envpool]"
```
Sources: [docs/get-started/installation.md:57-67](), [README.md:105, 112]()

### Dependency Groups Mapping
The following table maps the `pyproject.toml` extras to their primary code entities and libraries:

| Extra | Key Code Entities | Primary Libraries |
|:---|:---|:---|
| `atari` | `ppo_atari.py`, `dqn_atari.py` | `ale-py`, `AutoROM`, `shimmy` |
| `jax` | `ppo_jax.py`, `dqn_jax.py` | `jax`, `flax`, `optax`, `chex` |
| `envpool` | `ppo_atari_envpool.py` | `envpool` |
| `mujoco` | `ppo_continuous_action.py` | `mujoco`, `imageio` |
| `pettingzoo`| `ppo_pettingzoo_ma_atari.py` | `PettingZoo`, `SuperSuit` |
| `cloud` | `cleanrl_utils/submit_exp.py` | `boto3`, `awscli` |

Sources: [pyproject.toml:28-73](), [README.md:106-126]()

## Code Entity Association

The following diagrams bridge the gap between installation commands and the code entities they enable.

### Extra to Implementation Mapping
This diagram shows how specific installation "extras" provide the dependencies required by specific single-file implementations.

```mermaid
graph TD
    subgraph "pyproject.toml [project.optional-dependencies]"
        ATARI_EXTRA["'atari'"]
        JAX_EXTRA["'jax'"]
        MUJOCO_EXTRA["'mujoco'"]
        ENVPOOL_EXTRA["'envpool'"]
    end

    subgraph "cleanrl/ [Single-file Scripts]"
        PPO_ATARI["ppo_atari.py"]
        DQN_JAX["dqn_jax.py"]
        PPO_CONT["ppo_continuous_action.py"]
        PPO_POOL["ppo_atari_envpool.py"]
    end

    ATARI_EXTRA -->|"provides ale-py"| PPO_ATARI
    JAX_EXTRA -->|"provides jax/flax"| DQN_JAX
    MUJOCO_EXTRA -->|"provides mujoco"| PPO_CONT
    ENVPOOL_EXTRA -->|"provides envpool"| PPO_POOL
```
Sources: [pyproject.toml:28-59](), [README.md:106-116]()

### Dependency Flow for Atari Environments
Atari environments require a multi-step setup process involving specific libraries defined in the `atari` extra.

```mermaid
graph TD
    subgraph "Installation Space"
        INST["uv pip install '.[atari]'"]
    end

    subgraph "Library Space"
        AR["AutoROM"]
        ALE["ale-py"]
        SHIM["shimmy"]
    end

    subgraph "Execution Space"
        ROM["ROM License/Files"]
        SCRIPT["ppo_atari.py"]
    end

    INST --> AR
    INST --> ALE
    INST --> SHIM
    AR -->|"python -m AutoROM --accept-license"| ROM
    ROM --> SCRIPT
    ALE --> SCRIPT
    SHIM --> SCRIPT
```
Sources: [pyproject.toml:29-34](), [README.md:105-108](), [requirements/requirements-atari.txt:6, 10, 229]()

## Implementation Details

### `pyproject.toml` Structure
The project uses `hatchling` as the build backend [pyproject.toml:94](). Core dependencies include `gymnasium`, `torch`, `tyro`, and `wandb` [pyproject.toml:14-26](). 

### Handling CUDA Versions
By default, CleanRL installs `torch` versions compatible with common CUDA setups. However, for newer GPUs, manual overrides might be necessary:
```bash
uv pip install "torch==2.4.1" --upgrade --extra-index-url https://download.pytorch.org/whl/cu121
```
Sources: [docs/get-started/installation.md:18-24](), [pyproject.toml:19]()

### JAX and XLA
JAX implementations require `jax`, `jaxlib`, and `flax` [pyproject.toml:52-59](). These are essential for scripts like `ppo_atari_envpool_xla_jax_scan.py` which leverage XLA for 3-4x speedups [README.md:111-116]().

Sources:
- [pyproject.toml:1-94]()
- [README.md:42-126]()
- [docs/get-started/installation.md:1-68]()
- [requirements/requirements.txt:1-265]()
- [requirements/requirements-atari.txt:1-291]()
- [requirements/requirements-jax.txt:1-305]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanrl/dqn.py](cleanrl/dqn.py)
- [cleanrl/dqn_atari.py](cleanrl/dqn_atari.py)
- [cleanrl/ppo.py](cleanrl/ppo.py)
- [cleanrl/ppo_continuous_action.py](cleanrl/ppo_continuous_action.py)
- [docs/get-started/basic-usage.md](docs/get-started/basic-usage.md)

</details>



This page provides technical instructions on how to run and utilize CleanRL's reinforcement learning algorithm implementations. It covers command-line execution, the `Args` dataclass pattern powered by `tyro`, and the standard training loop structure found across the codebase.

## Command Line Execution

CleanRL uses `uv` for dependency management and environment isolation. There are two primary workflows for executing scripts:

1.  **Direct Execution**: Using `uv run` to execute a script within the project's environment.
2.  **Activated Environment**: Activating the virtual environment with `uv venv` and running scripts directly with `python`.

```bash
# Workflow 1: Direct execution
uv run python cleanrl/ppo.py --env-id CartPole-v1 --seed 1

# Workflow 2: Activated environment
uv venv
source .venv/bin/activate # or equivalent for your shell
python cleanrl/ppo.py --env-id CartPole-v1 --seed 1
```

### Common Flags and Features
*   **Help Documentation**: Use `--help` to view all available hyperparameters and descriptions, which are automatically generated from the code's docstrings [docs/get-started/basic-usage.md:101-106]().
*   **Video Capture**: Adding `--capture-video` records agent gameplay using `gym.wrappers.RecordVideo` [cleanrl/ppo.py:83-85](), [docs/get-started/basic-usage.md:87-95]().
*   **Experiment Tracking**: Use `--track` to initialize Weights & Biases logging [cleanrl/ppo.py:135-146]().
*   **Metric Visualization**: Metrics are saved to a `runs/` directory and can be viewed via TensorBoard [docs/get-started/basic-usage.md:73-82]().

Sources: [docs/get-started/basic-usage.md:1-100](), [cleanrl/ppo.py:135-146]()

## Configuration via Tyro and Dataclasses

CleanRL utilizes the `tyro` library to transform a Python `dataclass` into a command-line interface. This pattern ensures that hyperparameters are typed, documented, and easily accessible throughout the script.

### The Args Dataclass Pattern
Each script defines an `Args` class. The fields in this class serve as the experiment's configuration schema.

```python
@dataclass
class Args:
    exp_name: str = os.path.basename(__file__)[: -len(".py")]
    """the name of this experiment"""
    seed: int = 1
    """seed of the experiment"""
    torch_deterministic: bool = True
    """if toggled, `torch.backends.cudnn.deterministic=False`"""
    # ... algorithm specific arguments
    learning_rate: float = 2.5e-4
    """the learning rate of the optimizer"""
```

In the `__main__` block, the arguments are parsed using `tyro.cli(Args)` [cleanrl/dqn.py:112](), [cleanrl/ppo.py:130]().

### Data Flow: From CLI to Logic
The following diagram illustrates how configuration flows from the terminal into the code entities.

**Configuration Mapping (CLI to Code Entities)**

```mermaid
graph TD
    subgraph "Terminal / CLI"
        CLI["python ppo.py --learning-rate 3e-4 --seed 42"]
    end

    subgraph "Code Entity Space"
        ARGS["class Args (dataclass)"]
        TYRO["tyro.cli(Args)"]
        OPT["torch.optim.Adam"]
        ENV["gym.vector.SyncVectorEnv"]
        SEED["random.seed / np.random.seed"]
    end

    CLI --> TYRO
    TYRO --> ARGS
    ARGS -- "args.learning_rate" --> OPT
    ARGS -- "args.seed" --> SEED
    ARGS -- "args.env_id" --> ENV
```
Sources: [cleanrl/dqn.py:19-71](), [cleanrl/ppo.py:18-79](), [cleanrl/dqn.py:112-139]()

## Core Training Loop Structure

CleanRL follows a "single-file implementation" philosophy where the entire logic—from environment setup to the training loop—resides in one file.

### Implementation Workflow
The scripts generally follow this sequence:
1.  **Argument Parsing**: Initialize `Args` via `tyro` [cleanrl/ppo.py:130]().
2.  **Environment Setup**: Initialize vectorized environments using `make_env` helpers [cleanrl/ppo.py:162-164]().
3.  **Agent Initialization**: Define and instantiate neural network modules (e.g., `Agent` or `QNetwork`) [cleanrl/ppo.py:167]().
4.  **Training Loop**:
    *   **Rollout Collection**: Interact with the environment to collect transitions [cleanrl/ppo.py:192-225]().
    *   **Optimization**: Perform gradient updates on the networks [cleanrl/ppo.py:261-295]().
    *   **Logging**: Write statistics to `SummaryWriter` [cleanrl/ppo.py:298-310]().

### Algorithm Flow Diagram

```mermaid
flowchart TD
    START(["if __name__ == '__main__':"]) --> PARSE["args = tyro.cli(Args)"]
    PARSE --> SEED["Seeding (random, np, torch)"]
    SEED --> ENVS["envs = gym.vector.SyncVectorEnv(...)"]
    ENVS --> AGENT["agent = Agent(envs)"]
    AGENT --> LOOP_START{"for iteration in range(...)"}
    
    subgraph "Interaction & Storage"
        STEP["envs.step(actions)"]
        BUFF["Store in Rollout Storage / ReplayBuffer"]
    end
    
    subgraph "Optimization"
        GRAD["Loss Calculation & .backward()"]
        OPT["optimizer.step()"]
    end
    
    LOOP_START --> STEP
    STEP --> BUFF
    BUFF --> GRAD
    GRAD --> OPT
    OPT --> LOG["writer.add_scalar(...)"]
    LOG --> LOOP_START
    LOOP_START -- "Finished" --> END([Close Envs])
```
Sources: [cleanrl/ppo.py:129-312](), [cleanrl/dqn.py:111-256]()

## Environment Wrappers and Vectorization

CleanRL scripts use `gym.vector.SyncVectorEnv` to manage multiple environments in parallel [cleanrl/ppo.py:162](). This is paired with the `make_env` utility function which applies standard wrappers:

*   **RecordEpisodeStatistics**: Essential for tracking episodic return and length [cleanrl/ppo.py:88]().
*   **RecordVideo**: Triggered when `capture_video` is True, specifically for the first environment index [cleanrl/ppo.py:83-85]().
*   **Normalization**: Algorithms like `ppo_continuous_action.py` apply `NormalizeObservation` and `NormalizeReward` to stabilize training [cleanrl/ppo_continuous_action.py:97-99]().
*   **Atari Preprocessing**: `dqn_atari.py` includes a suite of wrappers such as `NoopResetEnv`, `MaxAndSkipEnv`, and `FrameStack` to match the Nature DQN paper [cleanrl/dqn_atari.py:91-99]().

Sources: [cleanrl/ppo.py:81-91](), [cleanrl/dqn_atari.py:82-104](), [cleanrl/ppo_continuous_action.py:87-103]()

## Key Implementation Details

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Arguments** | `Args` (dataclass) | Defines hyperparameters and experiment settings [cleanrl/ppo.py:18](). |
| **Neural Network** | `Agent` or `QNetwork` (nn.Module) | Defines the policy and/or value function architecture [cleanrl/ppo.py:100](), [cleanrl/dqn.py:91](). |
| **Optimizer** | `optim.Adam` | Handles parameter updates [cleanrl/ppo.py:168](). |
| **Buffer** | `ReplayBuffer` or `obs` tensors | Stores experience for training [cleanrl/dqn.py:152](), [cleanrl/ppo.py:171](). |
| **Logger** | `SummaryWriter` | Logs metrics to TensorBoard [cleanrl/ppo.py:147](). |

Sources: [cleanrl/ppo.py:18-176](), [cleanrl/dqn.py:16-158]()

---

# Page: Model Zoo and HuggingFace Integration

# Model Zoo and HuggingFace Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanrl_utils/huggingface.py](cleanrl_utils/huggingface.py)
- [docs/get-started/experiment-tracking.md](docs/get-started/experiment-tracking.md)
- [docs/get-started/zoo.md](docs/get-started/zoo.md)

</details>



## Purpose and Scope

This page documents CleanRL's integration with HuggingFace's Model Hub, which enables sharing and loading pre-trained reinforcement learning models. This integration is currently in experimental phase and supports a subset of CleanRL's algorithms [docs/get-started/zoo.md:6-7](). The page covers how to download and evaluate models from the [cleanrl organization on HuggingFace](https://huggingface.co/cleanrl), use the `cleanrl_utils.enjoy` evaluation utility, and upload your own trained models with the `--save-model` and `--upload-model` flags [docs/get-started/zoo.md:50-57]().

For information about training algorithms from scratch, see [Basic Usage](#2.2). For benchmarking and performance tracking, see [Experiment Tracking](#7.2).

---

## Supported Algorithms

CleanRL's HuggingFace integration currently supports the following algorithm variants [docs/get-started/zoo.md:9-22]():

| Algorithm | PyTorch Variants | JAX Variants |
|-----------|-----------------|--------------|
| **DQN** | `dqn.py`, `dqn_atari.py` | `dqn_jax.py`, `dqn_atari_jax.py` |
| **C51** | `c51.py`, `c51_atari.py` | `c51_jax.py`, `c51_atari_jax.py` |
| **DDPG** | `ddpg_continuous_action.py` | `ddpg_continuous_action_jax.py` |
| **TD3** | `td3_continuous_action.py` | `td3_continuous_action_jax.py` |

Each algorithm supports both classic control environments (e.g., CartPole-v1) and, where applicable, Atari environments with CNN-based processing [docs/get-started/zoo.md:25-39]().

**Sources:** [docs/get-started/zoo.md:1-23](), [docs/get-started/zoo.md:25-39]()

---

## HuggingFace Integration Architecture

The following diagram shows how CleanRL integrates with HuggingFace Hub for model persistence and sharing:

```mermaid
graph TB
    subgraph "Training Phase"
        TRAIN["Algorithm Script<br/>(e.g., dqn.py)"]
        QNET["Q-Network<br/>QNetwork class"]
        AGENT["Agent class<br/>with .save_model()"]
    end
    
    subgraph "Local Storage"
        RUNS["runs/ directory"]
        MODELFILE["model.cleanrl_model<br/>(serialized weights)"]
    end
    
    subgraph "HuggingFace Hub"
        HFAPI["huggingface_hub.HfApi"]
        PUSH_TO_HUB["cleanrl_utils.huggingface.push_to_hub()"]
        REPO["cleanrl/{exp-name}<br/>repository"]
    end
    
    subgraph "Evaluation Phase"
        ENJOY["cleanrl_utils.enjoy<br/>module"]
        DOWNLOADFN["snapshot_download()"]
        EVALSCRIPT["evals/{algo}_eval.py"]
        ENV["Gymnasium Environment"]
    end
    
    TRAIN -->|"--save-model"| QNET
    QNET --> AGENT
    AGENT -->|"torch.save() or<br/>flax.serialization.to_bytes()"| RUNS
    RUNS --> MODELFILE
    
    MODELFILE -->|"--upload-model"| PUSH_TO_HUB
    PUSH_TO_HUB --> HFAPI
    HFAPI --> REPO
    
    ENJOY -->|"model name + env"| DOWNLOADFN
    DOWNLOADFN --> HFAPI
    REPO --> HFAPI
    
    DOWNLOADFN --> EVALSCRIPT
    EVALSCRIPT -->|"load weights"| QNET
    EVALSCRIPT --> ENV
    ENV -->|"observations"| QNET
    QNET -->|"actions"| ENV
```

**Diagram: CleanRL HuggingFace Integration Flow**

The integration follows a three-phase workflow:

1. **Training Phase**: Algorithm scripts create network instances wrapped in agent classes that implement model serialization.
2. **Local Storage**: Models are saved to the `runs/` directory with the `.cleanrl_model` extension [docs/get-started/zoo.md:52]().
3. **Upload Phase**: The `push_to_hub` function in `cleanrl_utils/huggingface.py` handles the creation of the repository, generation of a model card, and uploading of weights, code, and metadata [cleanrl_utils/huggingface.py:15-143]().
4. **Evaluation Phase**: The `cleanrl_utils.enjoy` module fetches models and runs them in environments [docs/get-started/zoo.md:27-31]().

**Sources:** [docs/get-started/zoo.md:44-57](), [cleanrl_utils/huggingface.py:15-143]()

---

## Loading Models from HuggingFace Hub

### Using cleanrl_utils.enjoy

The primary method for loading and evaluating pre-trained models is the `cleanrl_utils.enjoy` command-line utility. This module automatically downloads models from HuggingFace and runs them in the specified environment [docs/get-started/zoo.md:27-31]().

**Basic usage examples:**

```bash
# DQN on CartPole (PyTorch)
uv pip install ".[dqn]"
uv run python -m cleanrl_utils.enjoy --exp-name dqn --env-id CartPole-v1

# DQN on CartPole (JAX)
uv pip install ".[dqn, jax]"
uv run python -m cleanrl_utils.enjoy --exp-name dqn_jax --env-id CartPole-v1
```

The `--exp-name` parameter specifies which algorithm variant to load (corresponding to the script name without `.py`), while `--env-id` specifies the Gymnasium environment to run [docs/get-started/zoo.md:31-38]().

**Sources:** [docs/get-started/zoo.md:25-42]()

---

## Model Evaluation Pipeline

The internal execution flow when using the `cleanrl_utils.enjoy` module involves specific evaluation scripts:

```mermaid
sequenceDiagram
    participant USER as "User CLI"
    participant ENJOY as "cleanrl_utils.enjoy"
    participant HF as "huggingface_hub"
    participant EVAL as "evals/{algo}_eval.py"
    participant NET as "Network Class"
    participant GYM as "gymnasium.make()"
    
    USER->>ENJOY: python -m cleanrl_utils.enjoy<br/>--exp-name dqn<br/>--env-id CartPole-v1
    
    ENJOY->>HF: snapshot_download(<br/>"cleanrl/dqn-CartPole-v1")
    HF-->>ENJOY: local_model_path
    
    ENJOY->>EVAL: import dqn_eval
    EVAL->>NET: QNetwork(env)
    EVAL->>NET: load_state_dict(path)
    
    loop Evaluation Episodes
        EVAL->>GYM: env.reset()
        GYM-->>EVAL: obs, info
        
        loop Episode Steps
            EVAL->>NET: forward(obs)
            NET-->>EVAL: q_values
            EVAL->>EVAL: action = argmax(q_values)
            EVAL->>GYM: env.step(action)
            GYM-->>EVAL: next_obs, reward, done, info
        end
        
        EVAL->>USER: Episode Return: {total_reward}
    end
```

**Diagram: Model Evaluation Sequence**

A minimal version of the evaluation script can be found at `cleanrl_utils/evals/dqn_eval.py` [docs/get-started/zoo.md:46-48]().

**Sources:** [docs/get-started/zoo.md:44-48]()

---

## Saving and Uploading Models

### Saving Models Locally

To save a trained model to the local `runs/` directory, add the `--save-model` flag when running any supported algorithm [docs/get-started/zoo.md:52]().

```bash
# Save DQN model on CartPole
uv run python cleanrl/dqn.py --env-id CartPole-v1 --save-model
```

### Uploading to HuggingFace Hub

To upload a trained model to HuggingFace Hub, use both `--save-model` and `--upload-model` flags [docs/get-started/zoo.md:52]().

```bash
# Upload to your default HuggingFace entity (username)
uv run python cleanrl/dqn_jax.py --env-id CartPole-v1 --save-model --upload-model
```

**Flag descriptions [docs/get-started/zoo.md:52-57]():**

| Flag | Default | Description |
|------|---------|-------------|
| `--save-model` | `False` | Saves model weights to local `runs/` directory |
| `--upload-model` | `False` | Uploads saved model to HuggingFace Hub |
| `--hf-entity` | username | HuggingFace organization or user account to upload to |

**Sources:** [docs/get-started/zoo.md:50-57]()

---

## Model Persistence Implementation

The `push_to_hub` function in `cleanrl_utils/huggingface.py` automates the repository setup and file management:

```mermaid
graph TB
    subgraph "huggingface.py: push_to_hub()"
        STEP1["Step 1: Create Repo<br/>HfApi.create_repo()"]
        STEP2["Step 2: Cleanup<br/>CommitOperationDelete(.tfevents, .mp4)"]
        STEP3["Step 3: Model Card<br/>metadata_eval_result()"]
        STEP4["Step 4: Fetch Videos<br/>Path.glob('*.mp4')"]
        STEP5["Step 5: Source Code<br/>sys.argv[0] + pyproject.toml"]
        COMMIT["Step 6: Commit<br/>HfApi.create_commit()"]
    end
    
    STEP1 --> STEP2
    STEP2 --> STEP3
    STEP3 --> STEP4
    STEP4 --> STEP5
    STEP5 --> COMMIT
```

**Diagram: push_to_hub Implementation Steps**

Key implementation details in `push_to_hub`:
- **Model Card Generation**: Automatically creates a `README.md` with performance metrics (`mean_reward`) and the command to reproduce the training [cleanrl_utils/huggingface.py:48-110]().
- **Source Code Preservation**: Uploads the exact training script (`sys.argv[0]`), `pyproject.toml`, and `poetry.lock` to the repository [cleanrl_utils/huggingface.py:129-135]().
- **Video Previews**: Automatically finds the latest recorded `.mp4` and renames it to `replay.mp4` for the HuggingFace video preview [cleanrl_utils/huggingface.py:113-121]().
- **Automatic Cleanup**: Deletes previous TensorBoard event files and videos in the repository before pushing new ones to avoid clutter [cleanrl_utils/huggingface.py:40-46]().

**Sources:** [cleanrl_utils/huggingface.py:15-143](), [docs/get-started/zoo.md:50-57]()

---

## Limitations and Future Roadmap

The HuggingFace integration is currently in **experimental** status [docs/get-started/zoo.md:6]():

| Limitation | Details |
|------------|---------|
| **Algorithm Coverage** | Only DQN, C51, DDPG, and TD3 variants supported [docs/get-started/zoo.md:9-22]() |
| **Missing Algorithms** | PPO, SAC, and advanced algorithms not yet integrated |
| **Retry Logic** | The upload process uses a retry mechanism (10 attempts, 3s wait) to handle network instability [cleanrl_utils/huggingface.py:14-15]() |

**Sources:** [docs/get-started/zoo.md:6-23](), [cleanrl_utils/huggingface.py:14-15]()

---

# Page: Core Algorithms

# Core Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanrl/dqn.py](cleanrl/dqn.py)
- [cleanrl/dqn_atari.py](cleanrl/dqn_atari.py)
- [cleanrl/ppo.py](cleanrl/ppo.py)
- [cleanrl/ppo_continuous_action.py](cleanrl/ppo_continuous_action.py)
- [docs/rl-algorithms/overview.md](docs/rl-algorithms/overview.md)
- [docs/rl-algorithms/ppo.md](docs/rl-algorithms/ppo.md)
- [mkdocs.yml](mkdocs.yml)

</details>



This page provides a technical overview of the main reinforcement learning algorithms implemented in CleanRL. CleanRL distinguishes itself by providing high-quality, single-file implementations of popular RL algorithms that are easy to understand while maintaining research-grade performance. This document covers the core algorithms, their implementation structure, and key architecture components.

## Algorithm Implementation Philosophy

CleanRL implements all algorithms following a consistent, single-file approach. Each implementation includes all the necessary components to understand and run the algorithm, without requiring additional imports from other parts of the codebase (except for environment wrappers and utilities).

Title: Single-File Algorithm Component Mapping
```mermaid
graph TD
    subgraph "Single-File Algorithm Structure"
        A["Args Dataclass"] --> B["make_env() Function"]
        B --> C["Agent/QNetwork (nn.Module)"]
        C --> D["Main Training Loop"]
        D --> E["SummaryWriter (Tensorboard)"]
        D --> F["save_model Logic"]
        
        G["tyro.cli(Args)"] --> A
    end
```
Sources: [cleanrl/ppo.py:18-78](), [cleanrl/dqn.py:18-71](), [cleanrl/ppo_continuous_action.py:18-85]()

## Common Architecture Across Algorithms

Despite implementing different algorithms, CleanRL maintains a consistent structure across files, making it easy to understand and compare implementations.

Title: Bridge: Natural Language Space to Code Entity Space
```mermaid
graph LR
    subgraph "Conceptual Concept"
        CC1["Hyperparameters"]
        CC2["Environment Factory"]
        CC3["Neural Architecture"]
        CC4["Data Storage"]
        CC5["Optimization Step"]
    end

    subgraph "Code Entity Space"
        CE1["@dataclass Args"]
        CE2["def make_env()"]
        CE3["class Agent(nn.Module)"]
        CE4["ReplayBuffer or Tensor Storage"]
        CE5["optimizer.step()"]
    end

    CC1 --- CE1
    CC2 --- CE2
    CC3 --- CE3
    CC4 --- CE4
    CC5 --- CE5
```
Sources: [cleanrl/ppo.py:100-126](), [cleanrl/dqn.py:91-103](), [cleanrl/ppo_continuous_action.py:112-142]()

## Major Algorithm Families

CleanRL implements several popular RL algorithm families, each with variants for different environment types.

### Proximal Policy Optimization (PPO)

PPO is an on-policy algorithm that uses a clipped surrogate objective to prevent large policy updates. It is widely used due to its sample efficiency and stability. For details, see [PPO (Proximal Policy Optimization)](#3.1).

Key components:
- **Actor-Critic Architecture**: Separate networks for policy (`actor`) and value function (`critic`) [cleanrl/ppo.py:103-116]().
- **Generalized Advantage Estimation (GAE)**: For computing advantages with controlled bias/variance.
- **Implementation Details**: Includes orthogonal initialization via `layer_init` [cleanrl/ppo.py:94-97]() and learning rate annealing [cleanrl/ppo.py:187-190]().

Sources: [cleanrl/ppo.py:100-126](), [cleanrl/ppo.py:185-293]()

### Deep Q-Network (DQN)

DQN is a value-based algorithm that uses a neural network to approximate the Q-function, with experience replay and target networks to stabilize training. For details, see [DQN (Deep Q-Network)](#3.2).

Key components:
- **Q-Network**: Neural network approximating action-values [cleanrl/dqn.py:91-100]().
- **Target Network**: Periodically updated copy of Q-network for stable TD targets [cleanrl/dqn.py:149-150]().
- **Experience Replay**: Uses `ReplayBuffer` for storing transitions [cleanrl/dqn.py:152-158]().
- **Exploration**: Employs `linear_schedule` for epsilon-greedy exploration [cleanrl/dqn.py:106-108]().

Sources: [cleanrl/dqn.py:90-102](), [cleanrl/dqn.py:171-226]()

### Soft Actor-Critic (SAC)

SAC is an off-policy actor-critic algorithm that maximizes both expected return and entropy, making it effective for exploration while being sample-efficient. For details, see [SAC (Soft Actor-Critic)](#3.3).

Key components:
- **Entropy Regularization**: Automatic tuning of the temperature parameter `alpha`.
- **Reparameterization Trick**: Used in the stochastic policy to allow gradients to flow through samples.
- **Dual Q-Networks**: Mitigates overestimation bias in value estimation.

Sources: [docs/rl-algorithms/overview.md:24-25](), [mkdocs.yml:46]()

### DDPG and TD3

Deep Deterministic Policy Gradient (DDPG) and Twin Delayed Deep Deterministic Policy Gradient (TD3) are off-policy algorithms designed for continuous action spaces. TD3 addresses issues in DDPG with several improvements. For details, see [DDPG and TD3](#3.4).

Key components:
- **Deterministic Policy**: Maps states directly to specific actions.
- **TD3 Improvements**: Clipped double Q-learning, delayed policy updates, and target policy smoothing.

Sources: [docs/rl-algorithms/overview.md:26-29](), [mkdocs.yml:45-47]()

### Advanced Algorithms

CleanRL includes several advanced and specialized algorithms. For details, see [Advanced Algorithms](#3.5).

- **Phasic Policy Gradient (PPG)**: Separates training into policy and auxiliary phases [docs/rl-algorithms/overview.md:30]().
- **Categorical DQN (C51)**: Learns a distribution over possible returns [docs/rl-algorithms/overview.md:20]().
- **Rainbow**: Combines multiple DQN improvements [docs/rl-algorithms/overview.md:34]().
- **Qdagger**: A distillation-based approach [docs/rl-algorithms/overview.md:32]().
- **RND**: Random Network Distillation for exploration [docs/rl-algorithms/overview.md:31]().

## Common Implementation Features

### Args Dataclass Structure
All algorithms use a dataclass for hyperparameters, providing self-documentation via `tyro`.
Sources: [cleanrl/ppo.py:17-78](), [cleanrl/dqn.py:18-71](), [cleanrl/dqn_atari.py:26-80]()

### Environment Wrappers
CleanRL uses standard `gymnasium` wrappers and custom wrappers for specific needs like Atari preprocessing.
- **Atari**: Includes `NoopResetEnv`, `MaxAndSkipEnv`, and `FrameStack` [cleanrl/dqn_atari.py:91-99]().
- **Continuous**: Includes `NormalizeObservation` and `NormalizeReward` [cleanrl/ppo_continuous_action.py:97-99]().

### Logging and Metrics
Consistent logging is performed using `torch.utils.tensorboard.SummaryWriter`.
- **Standard Metrics**: `charts/episodic_return`, `charts/episodic_length`, and `charts/SPS` (Steps Per Second).
Sources: [cleanrl/dqn.py:176-181](), [cleanrl/ppo.py:147]()

## Conclusion
CleanRL's core algorithms provide clear, standalone implementations of major reinforcement learning algorithms. Each implementation contains all necessary components in a single file, making it easy to understand, modify, and extend. The consistent structure across different algorithms allows for easy comparison and learning.

---

# Page: PPO (Proximal Policy Optimization)

# PPO (Proximal Policy Optimization)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/ppo.sh](benchmark/ppo.sh)
- [benchmark/rpo.sh](benchmark/rpo.sh)
- [cleanrl/ppo.py](cleanrl/ppo.py)
- [cleanrl/ppo_atari.py](cleanrl/ppo_atari.py)
- [cleanrl/ppo_atari_lstm.py](cleanrl/ppo_atari_lstm.py)
- [cleanrl/ppo_atari_multigpu.py](cleanrl/ppo_atari_multigpu.py)
- [cleanrl/ppo_continuous_action.py](cleanrl/ppo_continuous_action.py)
- [docs/rl-algorithms/overview.md](docs/rl-algorithms/overview.md)
- [docs/rl-algorithms/ppo.md](docs/rl-algorithms/ppo.md)
- [docs/rl-algorithms/rpo.md](docs/rl-algorithms/rpo.md)
- [mkdocs.yml](mkdocs.yml)

</details>



This document details the implementation and variants of the Proximal Policy Optimization (PPO) algorithm in CleanRL. PPO is a popular policy gradient method that improves training stability through a clipped surrogate objective function. All PPO implementations in CleanRL are augmented with the "13 core implementation details" identified in the study of `openai/baselines` [docs/rl-algorithms/ppo.md:81-100]().

## Overview of PPO

PPO is designed to balance sample efficiency, implementation simplicity, and performance. It addresses the challenge of determining appropriate step sizes when optimizing policies by using a "clipped" objective function that restricts policy updates to a reasonable range.

```mermaid
flowchart TB
    subgraph "PPO Algorithm Flow (ppo.py)"
        A["Data Collection (Rollout)"] --> B["GAE Calculation"]
        B --> C["Policy Update (Actor)"]
        C --> D["Value Function Update (Critic)"]
        D --> A
    end

    subgraph "Natural Language to Code Space"
        E["Clipped Surrogate Objective"] -.-> F["pg_loss2 in ppo.py:269"]
        G["Generalized Advantage Estimation"] -.-> H["lastgaelam in ppo.py:230"]
        I["Orthogonal Initialization"] -.-> J["layer_init in ppo.py:94"]
        K["Learning Rate Annealing"] -.-> L["args.anneal_lr in ppo.py:187"]
    end
```

Sources: [cleanrl/ppo.py:94-97](), [cleanrl/ppo.py:187-190](), [cleanrl/ppo.py:217-232](), [cleanrl/ppo.py:269-271](), [docs/rl-algorithms/ppo.md:4-19]()

## Implementation Details

### Core Components

The CleanRL PPO implementation consists of several key components defined in a single file for transparency:

```mermaid
graph LR
    subgraph "Code Structure"
        A["Args Dataclass"] --> B["make_env Function"]
        B --> C["Agent Class"]
        C --> D["Rollout Phase"]
        D --> E["GAE Phase"]
        E --> F["Update Phase (Minibatches)"]
        F --> D
    end
    
    A --> |"hyperparameters"| G["clip_coef, gae_lambda, ent_coef"]
    C --> |"nn.Module"| H["actor & critic networks"]
    F --> |"loss"| I["pg_loss + vf_coef * v_loss - ent_coef * entropy"]
```

Sources: [cleanrl/ppo.py:17-79](), [cleanrl/ppo.py:100-126](), [cleanrl/ppo.py:217-232](), [cleanrl/ppo.py:241-291]()

### Agent Architecture

The `Agent` class implements both policy (actor) and value (critic) networks. CleanRL uses `layer_init` to perform orthogonal initialization, which is a critical detail for performance [cleanrl/ppo.py:94-97]().

For discrete action spaces (e.g., `ppo.py` for `CartPole-v1`):
- **Critic**: Three linear layers with `Tanh` activation [cleanrl/ppo.py:103-109]().
- **Actor**: Three linear layers with `Tanh` activation, outputting logits for `Categorical` distribution [cleanrl/ppo.py:110-116]().

For continuous action spaces (e.g., `ppo_continuous_action.py`):
- **Actor**: Learns `actor_mean` via a network and maintains a separate `actor_logstd` parameter [cleanrl/ppo_continuous_action.py:122-129]().
- **Distribution**: Uses `torch.distributions.normal.Normal` [cleanrl/ppo_continuous_action.py:138]().

Sources: [cleanrl/ppo.py:100-126](), [cleanrl/ppo_continuous_action.py:112-141]()

### Data Flow and Loss Functions

1.  **GAE Calculation**: CleanRL calculates advantages using the `lastgaelam` variable to track the recursive GAE term [cleanrl/ppo.py:217-232]().
2.  **Clipped Surrogate Objective**: The policy loss is the minimum of the unclipped and clipped ratios [cleanrl/ppo.py:266-271]().
3.  **Value Loss Clipping**: CleanRL supports clipping the value function loss to prevent the value function from changing too much in a single update [cleanrl/ppo.py:274-284]().

```python
# ppo.py:266-271
ratio = (newlogprob - b_logprobs[mb_inds]).exp()
pg_loss1 = -mb_advantages[mb_inds] * ratio
pg_loss2 = -mb_advantages[mb_inds] * torch.clamp(ratio, 1 - args.clip_coef, 1 + args.clip_coef)
pg_loss = torch.max(pg_loss1, pg_loss2).mean()
```

Sources: [cleanrl/ppo.py:217-232](), [cleanrl/ppo.py:266-271](), [cleanrl/ppo.py:274-284]()

## PPO Variants in CleanRL

CleanRL provides several specialized PPO variants:

| Variant | File | Key Feature |
| :--- | :--- | :--- |
| **Standard** | `ppo.py` | MLP for low-dimensional discrete tasks [cleanrl/ppo.py]() |
| **Atari** | `ppo_atari.py` | CNN with Nature DQN architecture and Atari wrappers [cleanrl/ppo_atari.py]() |
| **Continuous** | `ppo_continuous_action.py` | Gaussian policy for MuJoCo/dm_control [cleanrl/ppo_continuous_action.py]() |
| **LSTM** | `ppo_atari_lstm.py` | LSTM layer for POMDPs without frame stacking [cleanrl/ppo_atari_lstm.py]() |
| **Multi-GPU** | `ppo_atari_multigpu.py` | `DistributedDataParallel` via `torchrun` [cleanrl/ppo_atari_multigpu.py]() |
| **EnvPool** | `ppo_atari_envpool.py` | C++ vectorized environments for speed [docs/rl-algorithms/ppo.md:30]() |
| **Robust (RPO)** | `rpo_continuous_action.py` | Perturbed action mean for better exploration [docs/rl-algorithms/rpo.md:5]() |

### Atari PPO
Uses a specific CNN architecture: three `Conv2d` layers followed by a `Linear` layer [cleanrl/ppo_atari.py:120-130](). It incorporates `NoopResetEnv`, `MaxAndSkipEnv`, `EpisodicLifeEnv`, and `FrameStack` wrappers [cleanrl/ppo_atari.py:97-105]().

### LSTM PPO
Integrates an `nn.LSTM` between the CNN extractor and the actor/critic heads [cleanrl/ppo_atari_lstm.py:131](). It handles state resetting by multiplying the hidden state by `(1.0 - done)` [cleanrl/ppo_atari_lstm.py:152-153]().

### Multi-GPU Training
Uses `torch.distributed` to synchronize gradients across ranks [cleanrl/ppo_atari_multigpu.py:175](). The local batch size is multiplied by the world size to determine the global batch size [cleanrl/ppo_atari_multigpu.py:168-172]().

Sources: [cleanrl/ppo_atari.py:120-130](), [cleanrl/ppo_atari_lstm.py:131-158](), [cleanrl/ppo_atari_multigpu.py:163-176](), [docs/rl-algorithms/ppo.md:21-35]()

## Hyperparameters and Logging

CleanRL uses `tyro` for command-line arguments and `SummaryWriter` for logging. Key metrics include:
- `losses/policy_loss`: The clipped surrogate objective [cleanrl/ppo.py:307]().
- `losses/approx_kl`: Measured by `(logratio.exp() - 1) - logratio` (k3 estimator) [cleanrl/ppo.py:304]().
- `losses/explained_variance`: How well the value function predicts returns [cleanrl/ppo.py:311]().
- `charts/SPS`: Steps Per Second [cleanrl/ppo.py:302]().

### Default Hyperparameters
- `learning_rate`: `2.5e-4` (annealed by default) [cleanrl/ppo.py:41, 47]().
- `num_steps`: `128` per environment [cleanrl/ppo.py:45]().
- `update_epochs`: `4` [cleanrl/ppo.py:55]().
- `clip_coef`: `0.2` [cleanrl/ppo.py:59]().

Sources: [cleanrl/ppo.py:17-79](), [cleanrl/ppo.py:301-312](), [docs/rl-algorithms/ppo.md:64-79]()

## Implementation Optimization Features

CleanRL's PPO implementations include several optimizations:

1.  **Advantage Normalization**: Stabilizes updates by standardizing advantages within a minibatch [cleanrl/ppo.py:261-262]().
2.  **Learning Rate Annealing**: Linearly decays the learning rate based on total iterations [cleanrl/ppo.py:187-190]().
3.  **Gradient Clipping**: Uses `nn.utils.clip_grad_norm_` to prevent exploding gradients [cleanrl/ppo.py:289]().
4.  **Orthogonal Initialization**: Specific `std` values for actor (0.01) and critic (1.0) to improve convergence [cleanrl/ppo.py:108, 115]().

Sources: [cleanrl/ppo.py:94-97](), [cleanrl/ppo.py:108-115](), [cleanrl/ppo.py:187-190](), [cleanrl/ppo.py:261-262](), [cleanrl/ppo.py:289]()

---

# Page: DQN (Deep Q-Network)

# DQN (Deep Q-Network)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/ddpg.sh](benchmark/ddpg.sh)
- [benchmark/dqn.sh](benchmark/dqn.sh)
- [benchmark/td3.sh](benchmark/td3.sh)
- [cleanrl/ddpg_continuous_action_jax.py](cleanrl/ddpg_continuous_action_jax.py)
- [cleanrl/dqn.py](cleanrl/dqn.py)
- [cleanrl/dqn_atari.py](cleanrl/dqn_atari.py)
- [cleanrl/dqn_atari_jax.py](cleanrl/dqn_atari_jax.py)
- [cleanrl/dqn_jax.py](cleanrl/dqn_jax.py)
- [cleanrl/td3_continuous_action_jax.py](cleanrl/td3_continuous_action_jax.py)
- [docs/rl-algorithms/ddpg.md](docs/rl-algorithms/ddpg.md)
- [docs/rl-algorithms/dqn.md](docs/rl-algorithms/dqn.md)
- [docs/rl-algorithms/td3.md](docs/rl-algorithms/td3.md)

</details>



## Purpose and Scope

This document describes CleanRL's implementation of Deep Q-Network (DQN), a value-based reinforcement learning algorithm for discrete action spaces. DQN extends Q-learning with neural network function approximation, experience replay, and target networks to achieve stable training on high-dimensional state spaces.

This page covers the four DQN variants implemented in CleanRL:
- Classic control environments ([cleanrl/dqn.py]())
- Atari games with CNN architecture ([cleanrl/dqn_atari.py]())
- JAX/Flax implementations for both ([cleanrl/dqn_jax.py](), [cleanrl/dqn_atari_jax.py]())

For other value-based algorithms, see [Advanced Algorithms](#3.5). For policy gradient methods, see [PPO (Proximal Policy Optimization)](#3.1). For continuous action spaces, see [DDPG and TD3](#3.4) or [SAC (Soft Actor-Critic)](#3.3).

**Sources:** [docs/rl-algorithms/dqn.md:1-25](), [cleanrl/dqn.py:1-20]()

## Algorithm Overview

DQN learns a Q-function $Q(s, a)$ that estimates the expected cumulative reward from taking action $a$ in state $s$. The algorithm introduces two key innovations over tabular Q-learning:

1. **Experience Replay**: Stores transitions $(s, a, r, s')$ in a replay buffer and samples mini-batches for training, breaking correlation between consecutive samples.
2. **Target Network**: Maintains a separate, slowly-updated copy of the Q-network to compute stable TD targets.

The core update minimizes the temporal difference (TD) error:

$$L(\theta) = \mathbb{E}_{(s,a,r,s') \sim \mathcal{D}} \left[ \left( r + \gamma \max_{a'} Q(s', a'; \theta^{-}) - Q(s, a; \theta) \right)^2 \right]$$

where $\theta$ are the Q-network parameters, $\theta^{-}$ are the target network parameters, and $\mathcal{D}$ is the replay buffer.

**Sources:** [docs/rl-algorithms/dqn.md:3-11](), [cleanrl/dqn.py:196-201]()

## Implemented Variants

| Variant | Environment Type | Framework | Key Features |
|---------|-----------------|-----------|--------------|
| [cleanrl/dqn.py:91-103]() | Classic Control | PyTorch | Simple MLP, small replay buffer |
| [cleanrl/dqn_atari.py:108-125]() | Atari | PyTorch | CNN architecture, Atari wrappers, memory optimization |
| [cleanrl/dqn_jax.py:89-99]() | Classic Control | JAX/Flax | Functional programming style, JIT compilation |
| [cleanrl/dqn_atari_jax.py:109-126]() | Atari | JAX/Flax | Nature CNN, 2-4x faster than PyTorch version |

**Sources:** [docs/rl-algorithms/dqn.md:13-22](), [cleanrl/dqn_atari_jax.py:1-80]()

## Core Components

### QNetwork Architecture

The architecture varies significantly between classic control (vector inputs) and Atari (pixel inputs).

```mermaid
graph TB
    subgraph "Classic Control: dqn.py"
        ObsCC["Observation<br/>(low-dim features)"]
        L1["Linear(obs_dim, 120)"]
        R1["ReLU"]
        L2["Linear(120, 84)"]
        R2["ReLU"]
        L3["Linear(84, n_actions)"]
        QValsCC["Q-values<br/>(1 per action)"]
        
        ObsCC --> L1 --> R1 --> L2 --> R2 --> L3 --> QValsCC
    end
    
    subgraph "Atari: dqn_atari.py"
        ObsAtari["Observation<br/>(84x84x4 frames)"]
        Norm["Normalize /255.0"]
        C1["Conv2d(4, 32, 8, stride=4)"]
        RC1["ReLU"]
        C2["Conv2d(32, 64, 4, stride=2)"]
        RC2["ReLU"]
        C3["Conv2d(64, 64, 3, stride=1)"]
        RC3["ReLU"]
        Flat["Flatten"]
        L4["Linear(3136, 512)"]
        R4["ReLU"]
        L5["Linear(512, n_actions)"]
        QValsAtari["Q-values<br/>(1 per action)"]
        
        ObsAtari --> Norm --> C1 --> RC1 --> C2 --> RC2 --> C3 --> RC3 --> Flat --> L4 --> R4 --> L5 --> QValsAtari
    end
```

**Classic Control Network** ([cleanrl/dqn.py:91-103]()):
- Input: Low-dimensional observation vector.
- Architecture: Simple 3-layer MLP (120 → 84 → n_actions).

**Atari Network** ([cleanrl/dqn_atari.py:108-125]()):
- Input: 4 stacked 84×84 grayscale frames.
- Architecture: Nature DQN CNN (3 conv layers + 2 FC layers).
- Pixel normalization: Divides by 255.0 at forward pass ([cleanrl/dqn_atari.py:125]()).

**Sources:** [cleanrl/dqn.py:91-103](), [cleanrl/dqn_atari.py:108-125]()

### ReplayBuffer

The replay buffer stores experience tuples and samples random mini-batches for training. CleanRL uses a specialized `ReplayBuffer` class from `cleanrl_utils.buffers`.

```mermaid
graph LR
    Env["Environment<br/>Interaction"]
    Add["rb.add()<br/>Store transition"]
    Buffer["ReplayBuffer<br/>capacity: buffer_size"]
    Sample["rb.sample()<br/>Random batch"]
    Train["TD Loss<br/>Computation"]
    
    Env -->|"obs, action, reward, next_obs, done"| Add
    Add --> Buffer
    Buffer --> Sample
    Sample -->|"batch_size transitions"| Train
```

**Key Configuration:**
- **Classic Control** ([cleanrl/dqn.py:53-54]()): `buffer_size=10000`.
- **Atari** ([cleanrl/dqn_atari.py:60-61]()): `buffer_size=1000000`, with `optimize_memory_usage=True` to save RAM by not duplicating stacked frames ([cleanrl/dqn_atari.py:179]()).

**Sources:** [cleanrl/dqn.py:152-158](), [cleanrl/dqn_atari.py:174-181]()

### Target Network Updates

DQN maintains two copies of the Q-network: the online `q_network` and the `target_network`.

```mermaid
graph TB
    QNet["q_network<br/>(online network)"]
    Target["target_network<br/>(target network)"]
    Opt["optimizer.step()<br/>Updates θ"]
    Copy["Polyak/Hard Update<br/>θ⁻ ← τ·θ + (1-τ)·θ⁻"]
    
    QNet -->|"Every train_frequency steps"| Opt
    QNet -.->|"Every target_network_frequency steps"| Copy
    Copy --> Target
    Target -.->|"Compute TD targets"| QNet
    
    style QNet fill:#e1f5ff
    style Target fill:#fff4e1
```

**Update Mechanism** ([cleanrl/dqn.py:215-219]()):
CleanRL supports both hard and soft (Polyak) updates. If `tau=1.0`, it performs a hard copy.
```python
if global_step % args.target_network_frequency == 0:
    for target_param, q_param in zip(target_network.parameters(), q_network.parameters()):
        target_param.data.copy_(
            args.tau * q_param.data + (1.0 - args.tau) * target_param.data
        )
```

**Sources:** [cleanrl/dqn.py:57-60](), [cleanrl/dqn.py:215-219](), [cleanrl/dqn_atari.py:238-242]()

### Epsilon-Greedy Exploration

Exploration uses a linearly annealed epsilon-greedy policy defined by `linear_schedule` ([cleanrl/dqn.py:106-108]()).

```mermaid
graph LR
    Schedule["linear_schedule()"]
    Epsilon["ε(t)"]
    Random["Random<br/>Exploration"]
    Greedy["Greedy<br/>argmax Q(s,a)"]
    Action["Selected Action"]
    
    Schedule --> Epsilon
    Epsilon -->|"prob = ε"| Random
    Epsilon -->|"prob = 1-ε"| Greedy
    Random --> Action
    Greedy --> Action
```

**Default Schedules:**
- **Classic Control**: ε: 1.0 → 0.05 over 50% of training steps ([cleanrl/dqn.py:63-68]()).
- **Atari**: ε: 1.0 → 0.01 over 10% of training steps ([cleanrl/dqn_atari.py:70-75]()).

**Sources:** [cleanrl/dqn.py:106-108](), [cleanrl/dqn.py:165-170](), [cleanrl/dqn_atari.py:188-193]()

## Training Loop Architecture

The training process follows a standard sequence of experience collection and gradient updates.

```mermaid
stateDiagram-v2
    [*] --> Initialize
    
    state Initialize {
        [*] --> ParseArgs: "tyro.cli(Args)"
        ParseArgs --> Seed: "random.seed(), torch.manual_seed()"
        Seed --> CreateEnv: "gym.vector.SyncVectorEnv()"
        CreateEnv --> InitNetworks: "QNetwork(envs), target_network"
        InitNetworks --> InitOptimizer: "optim.Adam()"
        InitOptimizer --> InitBuffer: "ReplayBuffer()"
        InitBuffer --> [*]
    }
    
    Initialize --> CollectExperience
    
    state CollectExperience {
        [*] --> EpsilonGreedy: "linear_schedule()"
        EpsilonGreedy --> EnvStep: "envs.step(actions)"
        EnvStep --> LogMetrics: "writer.add_scalar()"
        LogMetrics --> StoreTransition: "rb.add(obs, next_obs, ...)"
        StoreTransition --> [*]
    }
    
    CollectExperience --> CheckLearningStarts
    
    state CheckLearningStarts <<choice>>
    CheckLearningStarts --> CollectExperience: "global_step < learning_starts"
    CheckLearningStarts --> Training: "global_step ≥ learning_starts"
    
    state Training {
        [*] --> CheckFrequency
        CheckFrequency --> SampleBatch: "if global_step % train_frequency == 0"
        SampleBatch --> ComputeTDTarget: "target_network(next_obs).max()"
        ComputeTDTarget --> ComputeLoss: "F.mse_loss(Q, target)"
        ComputeLoss --> BackwardPass: "loss.backward()"
        BackwardPass --> OptimizerStep: "optimizer.step()"
        OptimizerStep --> UpdateTarget: "if global_step % target_network_frequency == 0"
        UpdateTarget --> [*]
    }
    
    Training --> CheckDone
    
    state CheckDone <<choice>>
    CheckDone --> CollectExperience: "Continue"
    CheckDone --> Evaluate: "Done"
    
    Evaluate --> [*]
```

**Sources:** [cleanrl/dqn.py:111-248](), [cleanrl/dqn_atari.py:133-271]()

## Implementation Details

### Atari Environment Wrappers

Atari environments use a specific preprocessing pipeline to convert raw RGB frames into stacked grayscale observations ([cleanrl/dqn_atari.py:82-104]()):

1. **NoopResetEnv**: Up to 30 random no-op actions at reset ([cleanrl_utils/atari_wrappers.py:12]()).
2. **MaxAndSkipEnv**: Repeat action for 4 frames, return max over last 2 ([cleanrl_utils/atari_wrappers.py:97]()).
3. **EpisodicLifeEnv**: End episode when a life is lost ([cleanrl_utils/atari_wrappers.py:61]()).
4. **FireResetEnv**: Execute FIRE action at reset for specific games ([cleanrl_utils/atari_wrappers.py:41]()).
5. **ClipRewardEnv**: Clip rewards to {-1, 0, 1} ([cleanrl_utils/atari_wrappers.py:125]()).
6. **Resize/GrayScale/FrameStack**: Standard Gymnasium wrappers to output 84x84x4 tensors.

**Sources:** [cleanrl/dqn_atari.py:82-104](), [cleanrl_utils/atari_wrappers.py:1-130]()

### Truncation Handling

Both implementations properly handle truncation (time limits) vs termination (death) by retrieving the `final_observation` from the environment `infos` ([cleanrl/dqn.py:184-188]()):

```python
real_next_obs = next_obs.copy()
for idx, trunc in enumerate(truncations):
    if trunc:
        real_next_obs[idx] = infos["final_observation"][idx]
rb.add(obs, real_next_obs, actions, rewards, terminations, infos)
```

**Sources:** [cleanrl/dqn.py:184-188](), [cleanrl/dqn_atari.py:207-211]()

### Loss Function

The TD loss is computed as the Mean Squared Error (MSE) between the predicted Q-values and the Bellman target ([cleanrl/dqn.py:196-201]()):

```python
data = rb.sample(args.batch_size)
with torch.no_grad():
    target_max, _ = target_network(data.next_observations).max(dim=1)
    td_target = data.rewards.flatten() + args.gamma * target_max * (1 - data.dones.flatten())
old_val = q_network(data.observations).gather(1, data.actions).squeeze()
loss = F.mse_loss(td_target, old_val)
```

**Sources:** [cleanrl/dqn.py:196-201](), [cleanrl/dqn_atari.py:219-224]()

## JAX Implementation Details

The JAX variants ([cleanrl/dqn_jax.py](), [cleanrl/dqn_atari_jax.py]()) use the `TrainState` pattern from Flax to manage model parameters and optimizer state ([cleanrl/dqn_jax.py:102-103]()).

**Key Features:**
- **JIT Compilation**: The `update` function is decorated with `@jax.jit` to compile the gradient descent step into optimized XLA code ([cleanrl/dqn_jax.py:166]()).
- **Functional State**: Instead of `optimizer.step()`, the update function returns a new `q_state` ([cleanrl/dqn_jax.py:179]()).
- **Memory Management**: For Atari, `XLA_PYTHON_CLIENT_MEM_FRACTION` is set to `0.7` to prevent JAX from pre-allocating all GPU memory ([cleanrl/dqn_atari_jax.py:8]()).

**Sources:** [cleanrl/dqn_jax.py:147-179](), [cleanrl/dqn_atari_jax.py:176-218]()

## Differences from Original Paper

CleanRL's implementation differs from the Nature DQN paper (Mnih et al., 2015) in several ways:

1. **Optimizer**: Uses Adam ([cleanrl/dqn_atari.py:170]()) instead of RMSprop.
2. **Target Network Frequency**: Uses 1,000 steps ([cleanrl/dqn_atari.py:66-67]()) instead of 10,000.
3. **Loss Function**: Uses standard MSE instead of clipped error (Huber-like) loss ([docs/rl-algorithms/dqn.md:102]()).
4. **Soft Updates**: Supports Polyak updates via `--tau` ([cleanrl/dqn_atari.py:64-65]()).

**Sources:** [docs/rl-algorithms/dqn.md:76-103](), [cleanrl/dqn_atari.py:50-80]()

## Usage Examples

### Classic Control (PyTorch)
```bash
uv run python cleanrl/dqn.py --env-id CartPole-v1
```

### Atari (JAX)
```bash
uv pip install ".[atari,jax]"
uv run python cleanrl/dqn_atari_jax.py --env-id BreakoutNoFrameskip-v4
```

**Sources:** [docs/rl-algorithms/dqn.md:36-57](), [benchmark/dqn.sh:1-30]()

---

# Page: SAC (Soft Actor-Critic)

# SAC (Soft Actor-Critic)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [benchmark/sac.sh](benchmark/sac.sh)
- [benchmark/sac_atari.sh](benchmark/sac_atari.sh)
- [cleanrl/ddpg_continuous_action.py](cleanrl/ddpg_continuous_action.py)
- [cleanrl/sac_atari.py](cleanrl/sac_atari.py)
- [cleanrl/sac_continuous_action.py](cleanrl/sac_continuous_action.py)
- [cleanrl/td3_continuous_action.py](cleanrl/td3_continuous_action.py)
- [docs/get-started/examples.md](docs/get-started/examples.md)
- [docs/rl-algorithms/sac.md](docs/rl-algorithms/sac.md)
- [docs/rl-algorithms/sac/BeamRiderNoFrameskip-v4.png](docs/rl-algorithms/sac/BeamRiderNoFrameskip-v4.png)
- [docs/rl-algorithms/sac/BreakoutNoFrameskip-v4.png](docs/rl-algorithms/sac/BreakoutNoFrameskip-v4.png)
- [docs/rl-algorithms/sac/PongNoFrameskip-v4.png](docs/rl-algorithms/sac/PongNoFrameskip-v4.png)

</details>



This document provides a detailed technical explanation of the Soft Actor-Critic (SAC) algorithm as implemented in CleanRL. SAC is an off-policy actor-critic reinforcement learning algorithm that incorporates entropy regularization for improved exploration and sample efficiency. CleanRL provides implementations for both continuous and discrete action spaces, allowing SAC to be applied to a wide range of environments from control tasks to Atari games.

For information about related algorithms like DDPG and TD3, see [DDPG and TD3](#3.4).

## Algorithm Overview

Soft Actor-Critic (SAC) extends the DDPG algorithm by using a stochastic policy and incorporating **entropy regularization** [docs/rl-algorithms/sac.md:5-7](). This serves as a built-in, state-dependent exploration heuristic. Additionally, it uses two **Soft Q-networks** to reduce the overestimation bias issue common in Q-learning methods [docs/rl-algorithms/sac.md:7-8]().

### Core Logic and Data Flow

```mermaid
graph TD
    subgraph "Training Loop (sac_continuous_action.py)"
        STEP["global_step"] --> ACT["Actor.get_action(obs)"]
        ACT --> ENV["envs.step(action)"]
        ENV --> RB["ReplayBuffer.add(...)"]
        RB --> SAMPLE["ReplayBuffer.sample(batch_size)"]
        
        subgraph "Optimization Step"
            SAMPLE --> Q_UPDATE["Update SoftQNetwork (qf1, qf2)"]
            Q_UPDATE --> PI_UPDATE["Update Actor (actor)"]
            PI_UPDATE --> ALPHA_UPDATE["Update Alpha (if autotune)"]
            ALPHA_UPDATE --> TARGET_UPDATE["Soft Update Target Networks"]
        end
        
        TARGET_UPDATE --> STEP
    end
    
    subgraph "Data Entities"
        qf1["qf1: SoftQNetwork"]
        qf2["qf2: SoftQNetwork"]
        actor["actor: Actor"]
        rb_inst["rb: ReplayBuffer"]
    end
```
**Sources:** [cleanrl/sac_continuous_action.py:228-329](), [docs/rl-algorithms/sac.md:70-110]()

## Implementation Variants

CleanRL provides two primary implementations of SAC:

1.  **Continuous Action SAC** (`sac_continuous_action.py`): Designed for `Box` action spaces, commonly used in MuJoCo [cleanrl/sac_continuous_action.py:188-190]().
2.  **Discrete Action SAC** (`sac_atari.py`): Adapted for discrete action settings like Atari, using a categorical policy [cleanrl/sac_atari.py:164-172]().

## Network Architecture

SAC utilizes an actor-critic architecture with twin Q-networks to address overestimation bias.

### Continuous Action Space Architecture
In `sac_continuous_action.py`, the networks are defined as follows:

*   **SoftQNetwork**: A Multi-Layer Perceptron (MLP) that concatenates state and action inputs to predict a single Q-value [cleanrl/sac_continuous_action.py:84-99]().
*   **Actor**: An MLP that outputs the `mean` and `log_std` of a Gaussian distribution [cleanrl/sac_continuous_action.py:106-137](). It uses a **reparameterization trick** (rsample) to allow gradients to flow through the stochastic sampling process [cleanrl/sac_continuous_action.py:143]().

### Discrete Action Space Architecture
In `sac_atari.py`, the architecture is adapted for image inputs:
*   **SoftQNetwork**: Uses a CNN encoder (Nature DQN style) followed by linear layers to output Q-values for all possible discrete actions [cleanrl/sac_atari.py:112-135]().
*   **Actor**: A separate CNN encoder that outputs logits for a `Categorical` distribution [cleanrl/sac_atari.py:138-162](). Note: Sharing encoders between actor and critics is discouraged in SAC as actor gradients can degrade the representation [cleanrl/sac_atari.py:109-111]().

```mermaid
classDiagram
    class Actor {
        +fc_mean: Linear
        +fc_logstd: Linear
        +action_scale: Tensor
        +action_bias: Tensor
        +forward(x)
        +get_action(x)
    }
    class SoftQNetwork {
        +fc1: Linear
        +fc2: Linear
        +fc3: Linear
        +forward(x, a)
    }
    class ReplayBuffer {
        +observations: Tensor
        +actions: Tensor
        +rewards: Tensor
        +dones: Tensor
        +add(...)
        +sample(batch_size)
    }
    Actor --> SoftQNetwork : "Action for Q-estimation"
    SoftQNetwork --> Actor : "Q-values for Policy Gradient"
```
**Sources:** [cleanrl/sac_continuous_action.py:84-152](), [cleanrl/sac_atari.py:112-172]()

## Key Implementation Specifics

### Reparameterization and Tanh Squashing
For continuous actions, SAC samples from a Normal distribution and applies a `tanh` transformation to keep actions within bounds [cleanrl/sac_continuous_action.py:144-145](). The log-probability is adjusted to account for this transformation [cleanrl/sac_continuous_action.py:148-149]().

### Automatic Entropy Tuning (Autotune)
CleanRL implements automatic tuning of the entropy coefficient $\alpha$ by default [cleanrl/sac_continuous_action.py:65-66](). The agent learns the optimal $\alpha$ by minimizing a dedicated alpha loss, ensuring the policy maintains a target entropy [cleanrl/sac_continuous_action.py:203-213](), [cleanrl/sac_continuous_action.py:296-304]().

### Optimization Details
*   **Target Networks**: Uses soft updates for target Q-networks via a smoothing coefficient `tau` (default 0.005) [cleanrl/sac_continuous_action.py:49-50](), [cleanrl/sac_continuous_action.py:321-325]().
*   **Learning Rates**: Typically uses $3 \times 10^{-4}$ for the policy and $1 \times 10^{-3}$ for Q-networks [cleanrl/sac_continuous_action.py:55-58]().
*   **Delayed Policy Updates**: The policy and entropy coefficient are updated less frequently than the Q-networks (controlled by `policy_frequency`) [cleanrl/sac_continuous_action.py:59-60](), [cleanrl/sac_continuous_action.py:282-284]().

## Hyperparameters

| Parameter | Description | Default (Continuous) |
| :--- | :--- | :--- |
| `buffer_size` | Size of the replay memory | 1,000,000 [cleanrl/sac_continuous_action.py:45]() |
| `learning_starts` | Steps before optimization begins | 5,000 [cleanrl/sac_continuous_action.py:53]() |
| `batch_size` | Samples per optimization step | 256 [cleanrl/sac_continuous_action.py:51]() |
| `tau` | Target smoothing coefficient | 0.005 [cleanrl/sac_continuous_action.py:49]() |
| `alpha` | Entropy regularization coefficient | 0.2 [cleanrl/sac_continuous_action.py:63]() |
| `q_lr` | Learning rate for Q-networks | 1e-3 [cleanrl/sac_continuous_action.py:57]() |
| `policy_lr` | Learning rate for Actor | 3e-4 [cleanrl/sac_continuous_action.py:55]() |

**Sources:** [cleanrl/sac_continuous_action.py:20-67](), [cleanrl/sac_atari.py:28-75]()

## Usage Examples

### Continuous Control (MuJoCo)
```bash
python cleanrl/sac_continuous_action.py --env-id Hopper-v4 --autotune True
```
**Sources:** [docs/rl-algorithms/sac.md:55](), [benchmark/sac.sh:4]()

### Discrete Control (Atari)
```bash
python cleanrl/sac_atari.py --env-id BreakoutNoFrameskip-v4
```
**Sources:** [docs/get-started/examples.md:11](), [benchmark/sac_atari.sh:4]()

---

# Page: DDPG and TD3

# DDPG and TD3

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/ddpg.sh](benchmark/ddpg.sh)
- [benchmark/dqn.sh](benchmark/dqn.sh)
- [benchmark/td3.sh](benchmark/td3.sh)
- [cleanrl/ddpg_continuous_action.py](cleanrl/ddpg_continuous_action.py)
- [cleanrl/ddpg_continuous_action_jax.py](cleanrl/ddpg_continuous_action_jax.py)
- [cleanrl/dqn_atari_jax.py](cleanrl/dqn_atari_jax.py)
- [cleanrl/dqn_jax.py](cleanrl/dqn_jax.py)
- [cleanrl/sac_continuous_action.py](cleanrl/sac_continuous_action.py)
- [cleanrl/td3_continuous_action.py](cleanrl/td3_continuous_action.py)
- [cleanrl/td3_continuous_action_jax.py](cleanrl/td3_continuous_action_jax.py)
- [docs/rl-algorithms/ddpg.md](docs/rl-algorithms/ddpg.md)
- [docs/rl-algorithms/dqn.md](docs/rl-algorithms/dqn.md)
- [docs/rl-algorithms/td3.md](docs/rl-algorithms/td3.md)

</details>



This page documents CleanRL's implementations of Deep Deterministic Policy Gradient (DDPG) and Twin Delayed Deep Deterministic Policy Gradient (TD3), both off-policy actor-critic algorithms designed for continuous action spaces. These algorithms learn deterministic policies through the use of replay buffers, target networks, and (for TD3) additional stabilization techniques.

For on-policy continuous control algorithms, see [PPO (Proximal Policy Optimization)](#3.1). For stochastic actor-critic methods with entropy regularization, see [SAC (Soft Actor-Critic)](#3.3). For discrete action spaces, see [DQN (Deep Q-Network)](#3.2).

## Algorithm Overview

DDPG and TD3 are both **deterministic policy gradient** algorithms that directly output continuous actions without sampling from a distribution. Unlike DQN which operates on discrete action spaces, these algorithms extend the actor-critic framework to continuous control by concatenating observations and actions as input to critic networks.

**Key Characteristics:**

| Feature | DDPG | TD3 |
|---------|------|-----|
| Policy Type | Deterministic | Deterministic |
| Action Space | Continuous (Box) | Continuous (Box) |
| Sample Efficiency | Off-policy | Off-policy |
| Exploration | Gaussian noise | Gaussian noise |
| Q-Networks | Single | Twin (Clipped Double Q-Learning) |
| Policy Updates | Every step | Delayed (every N steps) |
| Target Policy | Direct copy | Smoothed with noise |

TD3 improves upon DDPG by addressing overestimation bias through three core techniques: clipped double Q-learning, delayed policy updates, and target policy smoothing regularization.

**Sources:** [docs/rl-algorithms/ddpg.md:4-17](), [docs/rl-algorithms/td3.md:4-17]()

## Algorithm Family Positioning

```mermaid
graph TB
    subgraph "Actor-Critic Algorithms for Continuous Control"
        DPG["Deterministic Policy Gradient<br/>━━━━━━━━<br/>Foundation"]
        
        DDPG["DDPG<br/>━━━━━━━━<br/>ddpg_continuous_action.py<br/>Single Q-Network<br/>Direct Policy Updates"]
        
        TD3["TD3<br/>━━━━━━━━<br/>td3_continuous_action.py<br/>Twin Q-Networks<br/>Delayed Updates<br/>Target Smoothing"]
        
        SAC["SAC<br/>━━━━━━━━<br/>sac_continuous_action.py<br/>Stochastic Policy<br/>Entropy Maximization"]
    end
    
    subgraph "Core Techniques"
        REPLAY["ReplayBuffer<br/>━━━━━━━━<br/>Off-policy learning<br/>Experience replay"]
        
        TARGET["Target Networks<br/>━━━━━━━━<br/>Soft updates (τ=0.005)<br/>Stabilizes training"]
        
        EXPLORE["Exploration Noise<br/>━━━━━━━━<br/>Gaussian N(0, σ)<br/>Action space noise"]
    end
    
    subgraph "TD3 Innovations"
        DOUBLE["Clipped Double Q<br/>━━━━━━━━<br/>min(Q1, Q2)<br/>Reduces overestimation"]
        
        DELAY["Delayed Updates<br/>━━━━━━━━<br/>policy_frequency=2<br/>Less frequent actor updates"]
        
        SMOOTH["Target Smoothing<br/>━━━━━━━━<br/>Add noise to target actions<br/>Regularization"]
    end
    
    DPG --> DDPG
    DDPG --> TD3
    DDPG --> SAC
    
    DDPG --> REPLAY & TARGET & EXPLORE
    TD3 --> REPLAY & TARGET & EXPLORE
    TD3 --> DOUBLE & DELAY & SMOOTH
```

**Sources:** [cleanrl/ddpg_continuous_action.py:19-65](), [cleanrl/td3_continuous_action.py:19-71](), [docs/rl-algorithms/ddpg.md:4-17](), [docs/rl-algorithms/td3.md:4-17]()

## Core Network Components

### Actor Network Architecture

Both DDPG and TD3 use deterministic actors that map observations directly to continuous actions through a feedforward network with tanh output activation and action rescaling.

```mermaid
graph LR
    subgraph "Actor Network"
        OBS["Observation<br/>━━━━━━━━<br/>env.single_observation_space"]
        
        FC1["fc1: Linear<br/>━━━━━━━━<br/>obs_dim → 256<br/>ReLU activation"]
        
        FC2["fc2: Linear<br/>━━━━━━━━<br/>256 → 256<br/>ReLU activation"]
        
        MU["fc_mu: Linear<br/>━━━━━━━━<br/>256 → action_dim<br/>tanh activation"]
        
        SCALE["Action Rescaling<br/>━━━━━━━━<br/>action_scale<br/>action_bias"]
        
        ACTION["Continuous Action<br/>━━━━━━━━<br/>[-1,1] → [low, high]"]
    end
    
    OBS --> FC1
    FC1 --> FC2
    FC2 --> MU
    MU --> SCALE
    SCALE --> ACTION
```

The `Actor` class handles asymmetric action spaces through `action_scale` and `action_bias` buffers:

- **action_scale** = (action_high - action_low) / 2.0 [cleanrl/ddpg_continuous_action.py:105-105]()
- **action_bias** = (action_high + action_low) / 2.0 [cleanrl/ddpg_continuous_action.py:108-108]()
- **Final action** = tanh(fc_mu(x)) * action_scale + action_bias [cleanrl/ddpg_continuous_action.py:115-115]()

**Sources:** [cleanrl/ddpg_continuous_action.py:97-116](), [cleanrl/td3_continuous_action.py:106-133]()

### Critic Network Architecture

The critic (Q-network) estimates state-action values by concatenating observations and actions as input.

```mermaid
graph LR
    subgraph "QNetwork (Critic)"
        OBS2["Observation"]
        ACT2["Action"]
        
        CONCAT["Concatenate<br/>━━━━━━━━<br/>torch.cat([obs, action], 1)"]
        
        QFC1["fc1: Linear<br/>━━━━━━━━<br/>(obs_dim + action_dim) → 256<br/>ReLU"]
        
        QFC2["fc2: Linear<br/>━━━━━━━━<br/>256 → 256<br/>ReLU"]
        
        QFC3["fc3: Linear<br/>━━━━━━━━<br/>256 → 1<br/>Q-value output"]
        
        QVAL["Q(s, a)"]
    end
    
    OBS2 --> CONCAT
    ACT2 --> CONCAT
    CONCAT --> QFC1
    QFC1 --> QFC2
    QFC2 --> QFC3
    QFC3 --> QVAL
```

**DDPG:** Uses a single Q-network (`qf1`) and its target counterpart (`qf1_target`). [cleanrl/ddpg_continuous_action.py:152-153]()

**TD3:** Uses two Q-networks (`qf1`, `qf2`) with corresponding targets (`qf1_target`, `qf2_target`) for clipped double Q-learning. [cleanrl/td3_continuous_action.py:172-175]()

**Sources:** [cleanrl/ddpg_continuous_action.py:82-95](), [cleanrl/td3_continuous_action.py:88-103]()

## DDPG Implementation Details

### DDPG Training Components

```mermaid
graph TB
    subgraph "Network Initialization"
        ACTOR["actor: Actor(envs)<br/>━━━━━━━━<br/>Main policy network"]
        TARGET_ACTOR["target_actor: Actor(envs)<br/>━━━━━━━━<br/>Initialized from actor"]
        QF1["qf1: QNetwork(envs)<br/>━━━━━━━━<br/>Main Q-network"]
        QF1_TARGET["qf1_target: QNetwork(envs)<br/>━━━━━━━━<br/>Initialized from qf1"]
    end
    
    subgraph "Optimizers"
        Q_OPT["q_optimizer<br/>━━━━━━━━<br/>Adam(qf1.parameters(), lr=3e-4)"]
        ACTOR_OPT["actor_optimizer<br/>━━━━━━━━<br/>Adam(actor.parameters(), lr=3e-4)"]
    end
    
    subgraph "Storage"
        RB["ReplayBuffer<br/>━━━━━━━━<br/>buffer_size=1e6<br/>Off-policy storage"]
    end
    
    ACTOR --> TARGET_ACTOR
    QF1 --> QF1_TARGET
    QF1 --> Q_OPT
    ACTOR --> ACTOR_OPT
```

**Key Hyperparameters (Args dataclass):**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `learning_rate` | 3e-4 | Learning rate for both actor and critic [cleanrl/ddpg_continuous_action.py:49-50]() |
| `buffer_size` | 1e6 | Replay buffer capacity [cleanrl/ddpg_continuous_action.py:51-52]() |
| `gamma` | 0.99 | Discount factor [cleanrl/ddpg_continuous_action.py:53-54]() |
| `tau` | 0.005 | Soft update coefficient for target networks [cleanrl/ddpg_continuous_action.py:55-56]() |
| `batch_size` | 256 | Sample batch size from replay buffer [cleanrl/ddpg_continuous_action.py:57-58]() |
| `exploration_noise` | 0.1 | Scale of Gaussian exploration noise [cleanrl/ddpg_continuous_action.py:59-60]() |
| `learning_starts` | 25e3 | Steps before learning begins [cleanrl/ddpg_continuous_action.py:61-62]() |
| `policy_frequency` | 2 | Actor update frequency (steps) [cleanrl/ddpg_continuous_action.py:63-64]() |

**Sources:** [cleanrl/ddpg_continuous_action.py:19-65](), [cleanrl/ddpg_continuous_action.py:151-167]()

### DDPG Loss Functions

**Critic Loss (Q-function):**
The critic minimizes the mean squared temporal difference error [cleanrl/ddpg_continuous_action.py:214-214]().

**Actor Loss (Policy):**
The actor maximizes expected Q-values via policy gradient: `actor_loss = -qf1(data.observations, actor(data.observations)).mean()` [cleanrl/ddpg_continuous_action.py:223-223]().

**Target Network Updates (Soft Updates):**
CleanRL uses Polyak averaging (soft updates) with `tau` [cleanrl/ddpg_continuous_action.py:226-229]().

**Sources:** [cleanrl/ddpg_continuous_action.py:206-229]()

## TD3 Improvements Over DDPG

TD3 extends DDPG with three key techniques to reduce overestimation bias and improve stability:

### 1. Clipped Double Q-Learning

```mermaid
graph TB
    subgraph "Twin Q-Networks"
        OBS["Observation"]
        NEXT_ACT["Next Action from<br/>target_actor"]
        
        Q1T["qf1_target(next_obs, next_action)"]
        Q2T["qf2_target(next_obs, next_action)"]
        
        MIN["min(Q1_target, Q2_target)<br/>━━━━━━━━<br/>Take minimum to reduce<br/>overestimation"]
        
        TD_TARGET["TD Target<br/>━━━━━━━━<br/>rewards + γ * min_q_target"]
    end
    
    subgraph "Loss Computation"
        Q1["qf1(obs, actions)"]
        Q2["qf2(obs, actions)"]
        
        LOSS1["qf1_loss = MSE(Q1, td_target)"]
        LOSS2["qf2_loss = MSE(Q2, td_target)"]
        
        TOTAL["qf_loss = qf1_loss + qf2_loss"]
    end
    
    OBS --> Q1T
    OBS --> Q2T
    NEXT_ACT --> Q1T
    NEXT_ACT --> Q2T
    Q1T --> MIN
    Q2T --> MIN
    MIN --> TD_TARGET
    
    TD_TARGET --> LOSS1
    TD_TARGET --> LOSS2
    Q1 --> LOSS1
    Q2 --> LOSS2
    LOSS1 --> TOTAL
    LOSS2 --> TOTAL
```

TD3 maintains two Q-networks and uses the minimum Q-value for computing targets [cleanrl/td3_continuous_action.py:242-243]().

**Sources:** [cleanrl/td3_continuous_action.py:172-175](), [cleanrl/td3_continuous_action.py:239-248]()

### 2. Delayed Policy Updates

The actor network is updated less frequently than the critic networks (default: every 2 critic updates) [cleanrl/td3_continuous_action.py:255-255]().

**Sources:** [cleanrl/td3_continuous_action.py:255-267]()

### 3. Target Policy Smoothing

TD3 adds clipped noise to the target policy actions to smooth out Q-values over similar actions [cleanrl/td3_continuous_action.py:231-238]().

**Key Hyperparameters:**
- `policy_noise` = 0.2 (scale of smoothing noise) [cleanrl/td3_continuous_action.py:61-62]()
- `noise_clip` = 0.5 (maximum absolute value of noise) [cleanrl/td3_continuous_action.py:69-70]()

**Sources:** [cleanrl/td3_continuous_action.py:61-70](), [cleanrl/td3_continuous_action.py:231-238]()

## TD3 vs DDPG Implementation Comparison

| Feature | DDPG | TD3 |
|---------|------|-----|
| **File** | `ddpg_continuous_action.py` | `td3_continuous_action.py` |
| **Q-Networks** | 1 (`qf1`) | 2 (`qf1`, `qf2`) |
| **Actor Update Frequency** | Every step | Every `policy_frequency` steps (default: 2) |
| **Target Action Noise** | None | Gaussian with clipping |

**Sources:** [cleanrl/ddpg_continuous_action.py:151-229](), [cleanrl/td3_continuous_action.py:171-267]()

## Action Space Handling

Both implementations handle asymmetric and non-standard action spaces through action rescaling [cleanrl/ddpg_continuous_action.py:104-115]().

**Sources:** [cleanrl/ddpg_continuous_action.py:104-109](), [cleanrl/td3_continuous_action.py:113-126](), [docs/rl-algorithms/ddpg.md:104-118]()

## Exploration Strategy

Both algorithms use additive Gaussian noise for exploration during data collection [cleanrl/ddpg_continuous_action.py:179-179]().

**Sources:** [cleanrl/ddpg_continuous_action.py:174-180](), [cleanrl/td3_continuous_action.py:198-204]()

## JAX Variants

CleanRL provides JAX/Flax/Optax implementations for both DDPG and TD3, utilizing `TrainState` for parameter management [cleanrl/ddpg_continuous_action_jax.py:109-110]().

| Variant | File |
|---------|------|
| DDPG JAX | `ddpg_continuous_action_jax.py` |
| TD3 JAX | `td3_continuous_action_jax.py` |

**Sources:** [cleanrl/ddpg_continuous_action_jax.py:1-200](), [cleanrl/td3_continuous_action_jax.py:1-213](), [benchmark/ddpg.sh:12-22](), [benchmark/td3.sh:12-22]()

## Benchmark Results

### DDPG Performance (1M timesteps)
DDPG is evaluated on environments like `Hopper-v4` [cleanrl/ddpg_continuous_action.py:45-45]().

### TD3 Performance (1M timesteps)
TD3 benchmark scripts cover multiple MuJoCo environments [benchmark/td3.sh:3-3]().

**Sources:** [docs/rl-algorithms/ddpg.md:227-246](), [docs/rl-algorithms/td3.md:122-141](), [benchmark/ddpg.sh:1-10](), [benchmark/td3.sh:1-10]()

## Logged Metrics

Metrics logged to TensorBoard:
- `charts/episodic_return`: [cleanrl/ddpg_continuous_action.py:189-189]()
- `losses/qf1_loss`: [cleanrl/ddpg_continuous_action.py:218-218]()
- `losses/actor_loss`: [cleanrl/ddpg_continuous_action.py:231-231]()

**Sources:** [cleanrl/ddpg_continuous_action.py:188-236](), [cleanrl/td3_continuous_action.py:213-281]()

## Model Saving and HuggingFace Integration

Both implementations support model checkpointing [cleanrl/ddpg_continuous_action.py:238-262]().

**Sources:** [cleanrl/ddpg_continuous_action.py:238-262](), [cleanrl/td3_continuous_action.py:283-314]()

## Usage Examples

### Basic Training

```bash
# DDPG on MuJoCo
uv run python cleanrl/ddpg_continuous_action.py --env-id Hopper-v4

# TD3 on MuJoCo
uv run python cleanrl/td3_continuous_action.py --env-id Hopper-v4
```

**Sources:** [docs/rl-algorithms/ddpg.md:37-54](), [docs/rl-algorithms/td3.md:36-52]()

---

# Page: Advanced Algorithms

# Advanced Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/pqn_plot.sh](benchmark/pqn_plot.sh)
- [benchmark/rainbow.sh](benchmark/rainbow.sh)
- [benchmark/rnd.sh](benchmark/rnd.sh)
- [cleanrl/c51.py](cleanrl/c51.py)
- [cleanrl/c51_atari.py](cleanrl/c51_atari.py)
- [cleanrl/c51_atari_jax.py](cleanrl/c51_atari_jax.py)
- [cleanrl/c51_jax.py](cleanrl/c51_jax.py)
- [cleanrl/ppg_procgen.py](cleanrl/ppg_procgen.py)
- [cleanrl/ppo_procgen.py](cleanrl/ppo_procgen.py)
- [cleanrl/pqn.py](cleanrl/pqn.py)
- [cleanrl/pqn_atari_envpool.py](cleanrl/pqn_atari_envpool.py)
- [cleanrl/pqn_atari_envpool_lstm.py](cleanrl/pqn_atari_envpool_lstm.py)
- [cleanrl/qdagger_dqn_atari_impalacnn.py](cleanrl/qdagger_dqn_atari_impalacnn.py)
- [cleanrl/qdagger_dqn_atari_jax_impalacnn.py](cleanrl/qdagger_dqn_atari_jax_impalacnn.py)
- [cleanrl/rpo_continuous_action.py](cleanrl/rpo_continuous_action.py)
- [docs/blog/posts/cleanrl-v1.md](docs/blog/posts/cleanrl-v1.md)
- [docs/rl-algorithms/ppg.md](docs/rl-algorithms/ppg.md)
- [docs/rl-algorithms/ppo-rnd.md](docs/rl-algorithms/ppo-rnd.md)
- [docs/rl-algorithms/ppo-trxl.md](docs/rl-algorithms/ppo-trxl.md)
- [docs/rl-algorithms/pqn/pqn.png](docs/rl-algorithms/pqn/pqn.png)
- [docs/rl-algorithms/pqn/pqn_lstm.png](docs/rl-algorithms/pqn/pqn_lstm.png)
- [docs/rl-algorithms/pqn/pqn_state.png](docs/rl-algorithms/pqn/pqn_state.png)
- [docs/rl-algorithms/qdagger.md](docs/rl-algorithms/qdagger.md)
- [docs/rl-algorithms/rainbow.md](docs/rl-algorithms/rainbow.md)
- [docs/rl-algorithms/rainbow/rainbow_c51_dqn_bars.png](docs/rl-algorithms/rainbow/rainbow_c51_dqn_bars.png)
- [docs/rl-algorithms/rainbow/rainbow_env_curves.png](docs/rl-algorithms/rainbow/rainbow_env_curves.png)
- [docs/rl-algorithms/rainbow/rainbow_sample_eff.png](docs/rl-algorithms/rainbow/rainbow_sample_eff.png)

</details>



This page covers the implementation details of advanced reinforcement learning algorithms in the CleanRL repository. These algorithms extend beyond the core methods by introducing novel mechanisms such as auxiliary training phases, distributional value estimation, robust policy optimization, and imitation learning.

## Phasic Policy Gradient (PPG)

Phasic Policy Gradient (PPG) separates policy and value function training by introducing an auxiliary phase. It alternates between a **Policy Phase** (standard PPO) and an **Auxiliary Phase** that distill knowledge and optimize value functions using stored rollouts.

### Algorithm Flow and Architecture
PPG uses a shared backbone with three heads: a policy head, a value head, and an auxiliary value head.

```mermaid
graph TD
    subgraph "PPG Training Cycle"
        PP["Policy Phase: N_pi iterations"] --> AP["Auxiliary Phase: E_aux epochs"]
        AP --> PP
    end

    subgraph "Agent Architecture [Agent]"
        OBS["Observation"] --> BACKBONE["Impala CNN Backbone"]
        BACKBONE --> ACTOR["Actor Head (Linear)"]
        BACKBONE --> CRITIC["Critic Head (Linear)"]
        BACKBONE --> AUX_CRITIC["Auxiliary Critic Head (Linear)"]
    end

    subgraph "Data Flow"
        ENV["Environments"] -- "Rollouts" --> PP
        PP -- "Store in Buffer" --> BUF["Auxiliary Replay Buffer"]
        BUF -- "Sample Full Rollouts" --> AP
    end
```

### Implementation Details
*   **Auxiliary Buffer**: Unlike PPO, PPG stores experiences in `aux_obs` and `aux_returns` over multiple iterations to be used during the auxiliary phase [cleanrl/ppg_procgen.py:255-275]().
*   **Joint Loss**: During the auxiliary phase, the agent minimizes a joint loss comprising the KL divergence between the current and old policy (behavior cloning) and the auxiliary value loss [cleanrl/ppg_procgen.py:440-475]().
*   **Normalized Initialization**: PPG uses a specific initialization scheme where weights are divided by their L2 norm and scaled [cleanrl/ppg_procgen.py:101-105]().

Sources: [cleanrl/ppg_procgen.py:168-211](), [docs/rl-algorithms/ppg.md:72-91]()

## Categorical DQN (C51)

C51 models the distribution of returns rather than just the expected value. It uses a set of `n_atoms` to represent the probability mass function (PMF) of the value distribution.

### Distributional Update Logic
The core of C51 is the projection of the Bellman update onto the fixed support (atoms).

```mermaid
graph TD
    subgraph "C51 System Components"
        QN["QNetwork [QNetwork]"] -- "Outputs PMF" --> SELECT["Action Selection (Argmax Q)"]
        SELECT -- "Execute" --> ENV["Environment"]
        ENV -- "r, s'" --> RB["ReplayBuffer"]
        RB -- "Batch" --> PROJ["L2-Projection Step"]
        PROJ -- "Target PMF" --> LOSS["Cross-Entropy Loss"]
    end

    subgraph "Code Entities"
        QN_CLASS["class QNetwork(nn.Module)"]
        PROJ_FUNC["update() function with jax.jit"]
        ATOMS["self.atoms: linspace(v_min, v_max)"]
    end
```

### Key Implementation Features
*   **Support (Atoms)**: The support is defined as a linear space from `v_min` to `v_max` [cleanrl/c51.py:99-100]().
*   **Projection**: In JAX, the projection is handled by calculating the indices `l` and `u` (lower and upper bounds) for the Bellman-updated atoms and distributing probability mass [cleanrl/c51_jax.py:181-215]().
*   **Network Output**: The network outputs `action_dim * n_atoms` which is reshaped and softmaxed to produce valid probabilities [cleanrl/c51_atari.py:128-134]().

Sources: [cleanrl/c51.py:94-116](), [cleanrl/c51_jax.py:176-220](), [cleanrl/c51_atari_jax.py:113-133]()

## Robust Policy Optimization (RPO)

RPO is a variant of PPO designed for continuous control. It introduces stochasticity into the policy during the optimization phase to improve robustness.

### Stochastic Policy Update
In RPO, during the `get_action_and_value` call used for optimization, a random noise vector `z` (scaled by `rpo_alpha`) is added to the action mean.

```mermaid
graph LR
    subgraph "RPO Action Logic [Agent.get_action_and_value]"
        X["Input State"] --> MEAN["Actor Mean"]
        MEAN --> BRANCH{Is Action Provided?}
        BRANCH -- "No (Sampling)" --> SAMPLE["Sample from Normal"]
        BRANCH -- "Yes (Optimization)" --> NOISE["Add Uniform Noise [-alpha, alpha]"]
        NOISE --> NEW_DIST["New Normal Distribution"]
        NEW_DIST --> LOGPROB["Compute Log Prob"]
    end
```

*   **Alpha Parameter**: The `rpo_alpha` controls the range of the uniform noise added to the action mean [cleanrl/rpo_continuous_action.py:109-111]().
*   **Noise Injection**: The noise is sampled using `torch.uniform_(-self.rpo_alpha, self.rpo_alpha)` [cleanrl/rpo_continuous_action.py:140-141]().

Sources: [cleanrl/rpo_continuous_action.py:108-144]()

## QDagger (Q-Distillation)

QDagger is a distillation algorithm where a "Student" DQN model learns from a "Teacher" model (often a pre-trained high-performance agent).

### Distillation Process
1.  **Teacher Loading**: The teacher model is downloaded from HuggingFace [cleanrl/qdagger_dqn_atari_impalacnn.py:87-90]().
2.  **KL Divergence Loss**: The student minimizes a distillation loss (KL Divergence) between the teacher's Q-logits and the student's Q-logits [cleanrl/qdagger_dqn_atari_impalacnn.py:192-194]().

```mermaid
graph TD
    subgraph "QDagger Data Flow"
        TEACHER["Teacher Model [TeacherModel]"] -- "Target Logits" --> KL["KL Divergence Loss"]
        STUDENT["Student Model [QNetwork]"] -- "Prediction Logits" --> KL
        KL --> OPT["Optimizer Update"]
    end
```

Sources: [cleanrl/qdagger_dqn_atari_impalacnn.py:164-184](), [cleanrl/qdagger_dqn_atari_jax_impalacnn.py:163-178]()

## Random Network Distillation (RND)

RND provides an exploration bonus by training a predictor network to mimic a fixed random target network. The prediction error serves as an intrinsic reward.

*   **Curiosity Reward**: The intrinsic reward is the MSE between the `predictor` and `target` networks [cleanrl/ppo_rnd_envpool.py:70-72]().
*   **Normalization**: Observations are normalized using running statistics before being fed to the RND networks [cleanrl/ppo_rnd_envpool.py:77-79]().

Sources: [docs/rl-algorithms/ppo-rnd.md:68-79]()

## Parallel Q-Network (PQN)

PQN is a simplified DQN variant that removes the target network and replay buffer, using parallel environments and Q(λ) returns for stability.

*   **Architecture**: Uses `LayerNorm` after layers to stabilize training without a target network [cleanrl/pqn.py:88-104]().
*   **Q(λ)**: Combines n-step returns and current estimates [cleanrl/pqn.py:198-215]().

Sources: [cleanrl/pqn.py:88-104](), [docs/rl-algorithms/pqn.md]()

---

# Page: JAX Implementations

# JAX Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/ddpg.sh](benchmark/ddpg.sh)
- [benchmark/dqn.sh](benchmark/dqn.sh)
- [benchmark/td3.sh](benchmark/td3.sh)
- [cleanrl/ddpg_continuous_action_jax.py](cleanrl/ddpg_continuous_action_jax.py)
- [cleanrl/dqn_atari_jax.py](cleanrl/dqn_atari_jax.py)
- [cleanrl/dqn_jax.py](cleanrl/dqn_jax.py)
- [cleanrl/ppo_atari_envpool_xla_jax_scan.py](cleanrl/ppo_atari_envpool_xla_jax_scan.py)
- [cleanrl/td3_continuous_action_jax.py](cleanrl/td3_continuous_action_jax.py)
- [docs/rl-algorithms/ddpg.md](docs/rl-algorithms/ddpg.md)
- [docs/rl-algorithms/dqn.md](docs/rl-algorithms/dqn.md)
- [docs/rl-algorithms/ppo/ppo_atari_envpool_xla_jax_scan/compare-time.png](docs/rl-algorithms/ppo/ppo_atari_envpool_xla_jax_scan/compare-time.png)
- [docs/rl-algorithms/ppo/ppo_atari_envpool_xla_jax_scan/compare.png](docs/rl-algorithms/ppo/ppo_atari_envpool_xla_jax_scan/compare.png)
- [docs/rl-algorithms/td3.md](docs/rl-algorithms/td3.md)
- [tests/test_jax_compute_gae.py](tests/test_jax_compute_gae.py)

</details>



This page documents the JAX-based reinforcement learning algorithm implementations in CleanRL. JAX implementations provide significant performance improvements over PyTorch equivalents while maintaining the clean, single-file design philosophy of CleanRL. For information on PyTorch-based implementations, refer to the appropriate algorithm-specific documentation in the Core Algorithms section.

## Introduction to JAX in CleanRL

JAX is a high-performance numerical computing library developed by Google that combines NumPy's familiar API with the benefits of hardware acceleration and just-in-time (JIT) compilation. CleanRL provides JAX implementations for several key reinforcement learning algorithms, offering 2.5-4x speedups compared to equivalent PyTorch implementations.

### JAX Ecosystem Overview
The JAX stack in CleanRL relies on **Flax** for neural network definitions and **Optax** for gradient transformation and optimization.

```mermaid
graph TD
    subgraph "JAX Ecosystem in CleanRL"
        JAX["JAX Core Library"]
        FLAX["FLAX (nn.Module)"]
        OPTAX["OPTAX (Optimizers)"]
        JIT["jax.jit (Compilation)"]
        
        JAX --> FLAX
        JAX --> OPTAX
        JAX --> JIT
    end
    
    subgraph "CleanRL Entities"
        TrainState["TrainState (State Management)"]
        UpdateFn["@jax.jit update() (Logic)"]
        Storage["@flax.struct.dataclass Storage"]
    end

    FLAX --> TrainState
    OPTAX --> TrainState
    JIT --> UpdateFn
    TrainState --> UpdateFn
```
Sources: [cleanrl/dqn_jax.py:7-18](), [cleanrl/ddpg_continuous_action_jax.py:7-15](), [cleanrl/ppo_atari_envpool_xla_jax_scan.py:10-19]()

## Performance Benefits

JAX implementations offer substantial performance improvements over their PyTorch counterparts, typically ranging from 2x to 4x speedups depending on the hardware and environment complexity.

| Algorithm | Environment | JAX Speedup | Key Optimization |
|-----------|------------|-------------|------------------|
| DQN       | CartPole   | ~2.5x      | `jax.jit` updates |
| DQN       | Atari      | ~3x        | XLA Fusion |
| DDPG/TD3  | MuJoCo     | ~3x        | Functional gradients |
| PPO       | Atari      | ~4x        | `jax.lax.scan` + EnvPool |

Sources: [cleanrl/dqn_jax.py:154-180](), [cleanrl/ppo_atari_envpool_xla_jax_scan.py:22-26](), [benchmark/ddpg.sh:12-22]()

## Core Architecture Patterns

The JAX implementations in CleanRL follow a consistent architecture pattern while leveraging JAX-specific optimizations:

### TrainState Pattern
Unlike PyTorch where models and optimizers are stateful objects, JAX is functional. CleanRL uses the `TrainState` pattern to bundle parameters, the optimizer state, and target parameters into a single immutable container.

```python
class TrainState(TrainState):
    target_params: flax.core.FrozenDict
```
Sources: [cleanrl/dqn_jax.py:102-103](), [cleanrl/ddpg_continuous_action_jax.py:109-110](), [cleanrl/td3_continuous_action_jax.py:113-114]()

### JIT Compilation and XLA
Performance is largely driven by `jax.jit`, which compiles Python/JAX functions into XLA (Accelerated Linear Algebra) kernels. CleanRL typically JIT-compiles the entire update step to minimize Python overhead.

```python
@jax.jit
def update(q_state, observations, actions, next_observations, rewards, dones):
    # ... computation ...
    (loss_value, q_pred), grads = jax.value_and_grad(mse_loss, has_aux=True)(q_state.params)
    q_state = q_state.apply_gradients(grads=grads)
    return loss_value, q_pred, q_state
```
Sources: [cleanrl/dqn_jax.py:166-179](), [cleanrl/ddpg_continuous_action_jax.py:178-200]()

### XLA Memory Management
To prevent OOM (Out of Memory) issues common with JAX's default memory pre-allocation, CleanRL scripts often configure the XLA client memory fraction.

```python
os.environ["XLA_PYTHON_CLIENT_MEM_FRACTION"] = "0.7"
```
Sources: [cleanrl/dqn_atari_jax.py:8](), [cleanrl/ppo_atari_envpool_xla_jax_scan.py:23]()

## Child Pages

### [JAX Algorithm Implementations](#4.1)
Details the JAX versions of DQN, DDPG, TD3, and C51. It explains the functional update steps, the use of `jax.value_and_grad`, and how `optax` is used for gradient updates.
For details, see [JAX Algorithm Implementations](#4.1).

### [EnvPool XLA Integration](#4.2)
Explains the highly optimized PPO implementation that uses EnvPool's XLA interface. This section covers the `jax.lax.scan` pattern for environment rollouts and the `EpisodeStatistics` dataclass used for tracking metrics within the JIT-compiled loop.
For details, see [EnvPool XLA Integration](#4.2).

## Comparison: JAX vs PyTorch

| Feature | PyTorch Versions | JAX Versions |
|---------|------------------|--------------|
| **State** | Stateful objects (`nn.Module`) | Functional/Immutable (`TrainState`) |
| **Optimization** | `optimizer.step()` | `state.apply_gradients(grads)` |
| **Speed** | Standard | High (JIT/XLA) |
| **Randomness** | `torch.manual_seed` | Explicit `jax.random.PRNGKey` |
| **Vectorization** | `SyncVectorEnv` | `jax.vmap` or `jax.lax.scan` |

Sources: [cleanrl/dqn_jax.py:163-164](), [cleanrl/ppo_atari_envpool_xla_jax_scan.py:320-330](), [docs/rl-algorithms/ddpg.md:83-119]()

---

# Page: JAX Algorithm Implementations

# JAX Algorithm Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanrl/c51_atari_jax.py](cleanrl/c51_atari_jax.py)
- [cleanrl/c51_jax.py](cleanrl/c51_jax.py)
- [cleanrl/ddpg_continuous_action_jax.py](cleanrl/ddpg_continuous_action_jax.py)
- [cleanrl/dqn_atari_jax.py](cleanrl/dqn_atari_jax.py)
- [cleanrl/dqn_jax.py](cleanrl/dqn_jax.py)
- [cleanrl/qdagger_dqn_atari_impalacnn.py](cleanrl/qdagger_dqn_atari_impalacnn.py)
- [cleanrl/qdagger_dqn_atari_jax_impalacnn.py](cleanrl/qdagger_dqn_atari_jax_impalacnn.py)
- [cleanrl/td3_continuous_action_jax.py](cleanrl/td3_continuous_action_jax.py)
- [docs/rl-algorithms/ddpg-jax/HalfCheetah-v2-time.png](docs/rl-algorithms/ddpg-jax/HalfCheetah-v2-time.png)
- [docs/rl-algorithms/ddpg-jax/HalfCheetah-v2.png](docs/rl-algorithms/ddpg-jax/HalfCheetah-v2.png)
- [docs/rl-algorithms/ddpg-jax/Hopper-v2-time.png](docs/rl-algorithms/ddpg-jax/Hopper-v2-time.png)
- [docs/rl-algorithms/ddpg-jax/Hopper-v2.png](docs/rl-algorithms/ddpg-jax/Hopper-v2.png)
- [docs/rl-algorithms/ddpg-jax/Walker2d-v2-time.png](docs/rl-algorithms/ddpg-jax/Walker2d-v2-time.png)
- [docs/rl-algorithms/ddpg-jax/Walker2d-v2.png](docs/rl-algorithms/ddpg-jax/Walker2d-v2.png)
- [docs/rl-algorithms/dqn/jax/Acrobot-v1-time.png](docs/rl-algorithms/dqn/jax/Acrobot-v1-time.png)
- [docs/rl-algorithms/dqn/jax/Acrobot-v1.png](docs/rl-algorithms/dqn/jax/Acrobot-v1.png)
- [docs/rl-algorithms/dqn/jax/CartPole-v1-time.png](docs/rl-algorithms/dqn/jax/CartPole-v1-time.png)
- [docs/rl-algorithms/dqn/jax/CartPole-v1.png](docs/rl-algorithms/dqn/jax/CartPole-v1.png)
- [docs/rl-algorithms/dqn/jax/MountainCar-v0-time.png](docs/rl-algorithms/dqn/jax/MountainCar-v0-time.png)
- [docs/rl-algorithms/dqn/jax/MountainCar-v0.png](docs/rl-algorithms/dqn/jax/MountainCar-v0.png)
- [docs/rl-algorithms/qdagger.md](docs/rl-algorithms/qdagger.md)
- [docs/rl-algorithms/td3-jax/HalfCheetah-v2-time.png](docs/rl-algorithms/td3-jax/HalfCheetah-v2-time.png)
- [docs/rl-algorithms/td3-jax/HalfCheetah-v2.png](docs/rl-algorithms/td3-jax/HalfCheetah-v2.png)
- [docs/rl-algorithms/td3-jax/Hopper-v2-time.png](docs/rl-algorithms/td3-jax/Hopper-v2-time.png)
- [docs/rl-algorithms/td3-jax/Hopper-v2.png](docs/rl-algorithms/td3-jax/Hopper-v2.png)
- [docs/rl-algorithms/td3-jax/Walker2d-v2-time.png](docs/rl-algorithms/td3-jax/Walker2d-v2-time.png)
- [docs/rl-algorithms/td3-jax/Walker2d-v2.png](docs/rl-algorithms/td3-jax/Walker2d-v2.png)

</details>



CleanRL provides high-performance JAX implementations for several core reinforcement learning algorithms. These implementations typically offer a 2-4x speedup over their PyTorch counterparts by leveraging XLA compilation and functional programming patterns.

## Architecture Overview

The JAX implementations follow a functional paradigm, separating state from logic. Unlike the PyTorch versions where models hold their own parameters, CleanRL's JAX scripts use a centralized `TrainState` to manage parameters, target parameters, and optimizer states.

### Key Components

1.  **Flax `nn.Module`**: Defines the neural network architecture using the `@nn.compact` pattern `[cleanrl/dqn_jax.py:89-99]()`.
2.  **Optax Optimizers**: Used for gradient transformations and updates `[cleanrl/dqn_jax.py:151]()`.
3.  **`TrainState` Management**: A container that holds the model parameters, optimizer state, and specifically for RL, `target_params` `[cleanrl/dqn_jax.py:102-103]()`.
4.  **Functional Updates**: Core logic is encapsulated in `jax.jit` decorated functions that take the current state and a batch of data, returning a new state `[cleanrl/dqn_jax.py:166-179]()`.

### Data Flow and State Management

The following diagram illustrates how the `TrainState` interacts with the functional update steps in a typical JAX implementation.

**Diagram: JAX Functional Update Loop**
```mermaid
graph TD
    subgraph "State Management"
        TS["TrainState (params, target_params, opt_state)"]
    end

    subgraph "Update Step (jax.jit)"
        direction TB
        LossFn["mse_loss / actor_loss"]
        Grads["jax.value_and_grad"]
        ApplyGrads["state.apply_gradients(grads)"]
    end

    RB["ReplayBuffer"] -->|Sample Batch| LossFn
    TS -->|Current Params| LossFn
    LossFn --> Grads
    Grads --> ApplyGrads
    ApplyGrads -->|New State| TS
    TS -.->|Periodic Copy| TargetParams["target_params"]
```
**Sources:** `[cleanrl/dqn_jax.py:102-103]()`, `[cleanrl/dqn_jax.py:147-152]()`, `[cleanrl/dqn_jax.py:166-179]()`.

---

## DQN and C51 Implementations

DQN and its distributional variant, C51, are implemented for both classic control (MLP-based) and Atari (CNN-based) environments.

### DQN (Deep Q-Network)
The JAX implementation of DQN uses a `QNetwork` class `[cleanrl/dqn_jax.py:89-99]()`. The update step calculates the TD target using `q_state.target_params` and updates the online network via `jax.value_and_grad` `[cleanrl/dqn_jax.py:167-178]()`.

### C51 (Categorical DQN)
C51 extends the DQN architecture to output a probability mass function (PMF) over a discrete set of "atoms" representing the return distribution `[cleanrl/c51_jax.py:93-106]()`. 
*   **Atoms**: Initialized as a linear space between `v_min` and `v_max` `[cleanrl/c51_jax.py:160]()`.
*   **Projection Step**: The target distribution is projected back onto the support of the atoms using a specialized binning logic `[cleanrl/c51_jax.py:182-204]()`.

**Sources:** `[cleanrl/dqn_jax.py:89-99]()`, `[cleanrl/c51_jax.py:93-106]()`, `[cleanrl/c51_jax.py:176-204]()`.

---

## Continuous Control: DDPG and TD3

Continuous control algorithms in JAX follow a multi-state pattern where the Actor and Critic maintain separate `TrainState` objects.

### DDPG (Deep Deterministic Policy Gradient)
DDPG maintains an `Actor` `[cleanrl/ddpg_continuous_action_jax.py:92-106]()` and a `QNetwork` (Critic) `[cleanrl/ddpg_continuous_action_jax.py:80-89]()`. 
*   **Update Logic**: The critic is updated to minimize MSE loss against the Bellman target `[cleanrl/ddpg_continuous_action_jax.py:179-199]()`, while the actor is updated to maximize the critic's output `[cleanrl/ddpg_continuous_action_jax.py:201-213]()`.

### TD3 (Twin Delayed DDPG)
TD3 improves DDPG by adding clipped double Q-learning and target policy smoothing.
*   **Clipped Double-Q**: Uses two critic states (`qf1_state`, `qf2_state`) and takes the minimum of their target values to prevent overestimation `[cleanrl/td3_continuous_action_jax.py:217-220]()`.
*   **Target Policy Smoothing**: Adds noise to the actions sampled from the target actor network `[cleanrl/td3_continuous_action_jax.py:203-210]()`.

**Sources:** `[cleanrl/ddpg_continuous_action_jax.py:80-106]()`, `[cleanrl/td3_continuous_action_jax.py:161-184]()`, `[cleanrl/td3_continuous_action_jax.py:189-231]()`.

---

## Implementation Details: Natural Language to Code Mapping

The transition from RL theory to JAX/Flax code involves mapping mathematical entities to specific JAX constructs.

| RL Concept | Code Entity (Symbol) | File Reference |
| :--- | :--- | :--- |
| **Q-Function** | `QNetwork` (nn.Module) | `[cleanrl/dqn_jax.py:89]()` |
| **Target Network** | `q_state.target_params` | `[cleanrl/dqn_jax.py:130]()` |
| **Gradient Update** | `q_state.apply_gradients` | `[cleanrl/dqn_jax.py:178]()` |
| **Soft Update ($\tau$)** | `optax.incremental_update` | `[cleanrl/dqn_jax.py:156]()` |
| **Bellman Target** | `next_q_value` | `[cleanrl/dqn_jax.py:170]()` |

**Diagram: Entity Relationship (DQN JAX)**
```mermaid
classDiagram
    class Args {
        +learning_rate: float
        +gamma: float
        +target_network_frequency: int
    }
    class QNetwork {
        +__call__(x)
    }
    class TrainState {
        +params
        +target_params
        +tx: optax.GradientTransformation
        +apply_gradients(grads)
    }
    class ReplayBuffer {
        +sample(batch_size)
    }
    
    QNetwork --|> TrainState : provides apply_fn
    Args --> TrainState : configures tx
    TrainState ..> ReplayBuffer : updated via samples
```
**Sources:** `[cleanrl/dqn_jax.py:31-81]()`, `[cleanrl/dqn_jax.py:89-99]()`, `[cleanrl/dqn_jax.py:102-103]()`, `[cleanrl/dqn_jax.py:187-194]()`.

---

## Performance Considerations

### XLA Memory Management
CleanRL JAX scripts often set the `XLA_PYTHON_CLIENT_MEM_FRACTION` environment variable (typically to `0.7`) to prevent JAX from pre-allocating all available GPU memory, which allows sidecar processes like `RecordVideo` or `SummaryWriter` to function without OOM errors `[cleanrl/dqn_atari_jax.py:8]()`.

### JIT Compilation
The core update functions (e.g., `update`, `update_critic`, `update_actor`) are wrapped in `@jax.jit` `[cleanrl/dqn_jax.py:166]()`. This compiles the Python logic into highly optimized XLA kernels. Note that the first call to these functions will be slow due to compilation, but subsequent calls will be extremely fast.

**Sources:** `[cleanrl/dqn_atari_jax.py:7-8]()`, `[cleanrl/dqn_jax.py:166]()`, `[cleanrl/ddpg_continuous_action_jax.py:178]()`.

---

# Page: EnvPool XLA Integration

# EnvPool XLA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanrl/ppo_atari_envpool.py](cleanrl/ppo_atari_envpool.py)
- [cleanrl/ppo_atari_envpool_xla_jax_scan.py](cleanrl/ppo_atari_envpool_xla_jax_scan.py)
- [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py](cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py)
- [cleanrl/ppo_pettingzoo_ma_atari.py](cleanrl/ppo_pettingzoo_ma_atari.py)
- [cleanrl/ppo_rnd_envpool.py](cleanrl/ppo_rnd_envpool.py)
- [docs/rl-algorithms/ppo/ppo_atari_envpool_xla_jax_scan/compare-time.png](docs/rl-algorithms/ppo/ppo_atari_envpool_xla_jax_scan/compare-time.png)
- [docs/rl-algorithms/ppo/ppo_atari_envpool_xla_jax_scan/compare.png](docs/rl-algorithms/ppo/ppo_atari_envpool_xla_jax_scan/compare.png)
- [tests/test_jax_compute_gae.py](tests/test_jax_compute_gae.py)

</details>



This section explains the integration of **EnvPool**'s XLA interface with **JAX** to achieve high-performance reinforcement learning. By leveraging `jax.lax.scan` for rollout optimization and XLA-compatible data structures, this implementation minimizes Python overhead and maximizes GPU/TPU utilization.

## Overview of EnvPool XLA

EnvPool provides a C++ based vectorized environment interface that can be exposed directly to XLA. This allows the environment transitions to be part of the JAX computational graph, enabling the entire reinforcement learning loop (acting and learning) to be compiled and executed with minimal host-device communication.

Key components of this integration include:
*   **XLA Interface**: Direct mapping of environment steps to JAX tensors.
*   **jax.lax.scan**: Used to unroll the environment steps during policy rollouts, replacing Python loops with a single compiled XLA primitive.
*   **Flax TrainState**: Management of agent parameters and optimizer state within the functional JAX paradigm.

### Data Flow Architecture

The diagram below illustrates the flow of data between the JAX agent and the EnvPool XLA environments.

**System Data Flow: JAX to EnvPool XLA**
```mermaid
graph TD
    subgraph "JAX / XLA Graph"
        A["jax.lax.scan (Rollout Loop)"] --> B["Agent.get_action_and_value"]
        B --> C["EnvPool.step (XLA)"]
        C --> D["EpisodeStatistics Update"]
        D --> A
    end
    
    subgraph "Storage (flax.struct.dataclass)"
        E["Storage.obs"]
        E --> F["Storage.actions"]
        F --> G["Storage.rewards"]
    end

    C -.-> E
    A --> H["Loss Calculation (PPO)"]
    H --> I["TrainState.apply_gradients"]
```
Sources: [cleanrl/ppo_atari_envpool_xla_jax_scan.py:177-195](), [cleanrl/ppo_atari_envpool_xla_jax_scan.py:400-450]()

## Implementation Details

### EpisodeStatistics Dataclass Pattern
In JAX, state must be handled functionally. The `EpisodeStatistics` class is defined as a `flax.struct.dataclass` to track cumulative rewards and lengths across vectorized environments within the JIT-compiled loop.

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `episode_returns` | `jnp.array` | Running sum of rewards for active episodes. |
| `episode_lengths` | `jnp.array` | Running count of steps for active episodes. |
| `returned_episode_returns` | `jnp.array` | The final total reward of the last completed episode. |
| `returned_episode_lengths` | `jnp.array` | The final total length of the last completed episode. |

Sources: [cleanrl/ppo_atari_envpool_xla_jax_scan.py:189-195]()

### Rollout Optimization with jax.lax.scan
The core performance gain in `ppo_atari_envpool_xla_jax_scan.py` comes from using `jax.lax.scan` for the collection phase. Instead of a Python `for` loop that calls `env.step()`, `scan` compiles the rollout into a single XLA operation.

**Code Entity Mapping: Rollout Logic**
```mermaid
graph LR
    subgraph "Natural Language Concept"
        RL["Rollout Step"]
        GAE["Advantage Estimation"]
    end

    subgraph "Code Entities"
        STEP_FN["step_fn"]
        SCAN["jax.lax.scan"]
        GAE_FN["compute_gae_once"]
    end

    RL --> STEP_FN
    STEP_FN --> SCAN
    GAE --> GAE_FN
```
Sources: [cleanrl/ppo_atari_envpool_xla_jax_scan.py:330-350](), [tests/test_jax_compute_gae.py:20-27]()

### Environment Setup
The environment is initialized using `envpool.make` with the `env_type="gym"` argument. Crucially, for the XLA implementation, the script sets `envs.is_vector_env = True` to ensure compatibility with vectorized processing [cleanrl/ppo_atari_envpool_xla_jax_scan.py:101-113]().

## Performance and XLA Configuration

To prevent memory fragmentation and ensure determinism, specific XLA environment variables are configured at the start of the script:
*   `XLA_PYTHON_CLIENT_MEM_FRACTION`: Set to "0.6" to prevent JAX from pre-allocating all GPU memory, leaving room for EnvPool's C++ buffers [cleanrl/ppo_atari_envpool_xla_jax_scan.py:23-23]().
*   `TF_XLA_FLAGS`: Configured for deterministic reductions and GPU autotuning levels [cleanrl/ppo_atari_envpool_xla_jax_scan.py:25-26]().

### GAE Calculation Comparison
CleanRL implements Generalized Advantage Estimation (GAE) using both standard Python loops and optimized XLA scans. The `tests/test_jax_compute_gae.py` file provides a reference for how `jax.lax.scan` with `reverse=True` can replace the traditional reversed `for` loop used in PyTorch implementations.

| Method | Implementation Style | Performance |
| :--- | :--- | :--- |
| `compute_gae_python_loop` | Sequential `storage.replace` in loop | Slow (Host-side overhead) |
| `compute_gae_scan` | `jax.lax.scan(..., reverse=True)` | Fast (Fused XLA Kernel) |

Sources: [tests/test_jax_compute_gae.py:29-64]()

## Summary of `ppo_atari_envpool_xla_jax_scan.py`

This script represents the state-of-the-art in CleanRL for Atari throughput. 

1.  **Initialization**: Sets up Flax `Network`, `Actor`, and `Critic` modules [cleanrl/ppo_atari_envpool_xla_jax_scan.py:118-168]().
2.  **State Management**: Uses `AgentParams` to bundle frozen parameter dictionaries for the three sub-networks [cleanrl/ppo_atari_envpool_xla_jax_scan.py:170-175]().
3.  **Update Loop**: The `update_fn` is JIT-compiled, handling the entire PPO loss calculation and gradient application in one XLA call [cleanrl/ppo_atari_envpool_xla_jax_scan.py:260-310]().
4.  **Efficiency**: By combining EnvPool's fast C++ execution with JAX's `scan`, this implementation often achieves 2-4x higher Steps Per Second (SPS) compared to pure PyTorch versions.

Sources: [cleanrl/ppo_atari_envpool_xla_jax_scan.py:1-400](), [docs/rl-algorithms/ppo/ppo_atari_envpool_xla_jax_scan/compare-time.png]()

---

# Page: Environment Integrations

# Environment Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/get-started/installation.md](docs/get-started/installation.md)
- [docs/index.md](docs/index.md)
- [docs/rl-algorithms/overview.md](docs/rl-algorithms/overview.md)
- [docs/rl-algorithms/ppo.md](docs/rl-algorithms/ppo.md)
- [mkdocs.yml](mkdocs.yml)

</details>



## Purpose and Scope

This document provides an overview of how CleanRL integrates with different reinforcement learning environment libraries. CleanRL supports six major environment families, each requiring specific preprocessing pipelines, wrappers, and dependencies. For detailed implementation specifics of each environment type, see the child pages: [Classic Control](#5.1), [Atari Games](#5.2), [MuJoCo and Continuous Control](#5.3), [Procgen and Generalization](#5.4), [Multi-agent Environments](#5.5), and [Isaac Gym Integration](#5.6). For high-performance vectorized environments, see [EnvPool Integration](#6).

Sources: [README.md:1-29](), [mkdocs.yml:31-63](), [docs/index.md:1-40]()

## Supported Environment Types

CleanRL supports the following environment families, each with specific installation requirements and algorithm variants:

| Environment Type | Library | Action Space | Observation Space | Installation Extra | Primary Use Case |
|-----------------|---------|--------------|-------------------|-------------------|------------------|
| Classic Control | `gymnasium` | Discrete/Box | Box (low-dim) | Core dependency | Simple testing, debugging |
| Atari | `gymnasium` + `ale-py` | Discrete | Box (84×84×4) | `[atari]` | Discrete action, visual input |
| MuJoCo | `gymnasium` + `mujoco` | Box (continuous) | Box (low-dim) | `[mujoco]` | Continuous control |
| dm_control | `shimmy` + `dm_control` | Box (continuous) | Box (low-dim) | `[dm_control]` | Physics simulation |
| Procgen | `procgen` | Discrete | Box (64×64×3) | `[procgen]` | Generalization testing |
| PettingZoo | `pettingzoo` | Discrete | Box (84×84×4) | `[pettingzoo]` | Multi-agent scenarios |
| Isaac Gym | `isaacgym` | Box (continuous) | Box (low-dim) | Manual install | GPU-accelerated physics |
| EnvPool | `envpool` | Discrete | Box (84×84×4) | `[envpool]` | High-throughput training |

Sources: [README.md:99-126](), [docs/get-started/installation.md:48-67](), [docs/rl-algorithms/overview.md:5-33]()

## Installation Architecture

CleanRL uses optional dependency groups defined in `pyproject.toml` to manage environment-specific dependencies. Each environment type requires a separate installation extra:

```mermaid
graph TB
    subgraph "Core Installation"
        CORE["uv pip install ."]
    end
    
    subgraph "Optional Environment Dependencies"
        ATARI["[atari]<br/>━━━━━━<br/>ale-py<br/>gymnasium[atari]<br/>AutoROM"]
        MUJOCO["[mujoco]<br/>━━━━━━<br/>mujoco<br/>gymnasium[mujoco]"]
        DM["[dm_control]<br/>━━━━━━<br/>dm_control<br/>shimmy[dm-control]"]
        PROCGEN["[procgen]<br/>━━━━━━<br/>procgen"]
        ENVPOOL["[envpool]<br/>━━━━━━<br/>envpool"]
        PETTING["[pettingzoo]<br/>━━━━━━<br/>pettingzoo<br/>supersuit"]
    end
    
    subgraph "Usage Commands"
        ATARI_CMD["python cleanrl/ppo_atari.py<br/>--env-id BreakoutNoFrameskip-v4"]
        MUJOCO_CMD["python cleanrl/ppo_continuous_action.py<br/>--env-id Hopper-v4"]
        DM_CMD["python cleanrl/ppo_continuous_action.py<br/>--env-id dm_control/cartpole-balance-v0"]
        PROCGEN_CMD["python cleanrl/ppo_procgen.py<br/>--env-id starpilot"]
        ENVPOOL_CMD["python cleanrl/ppo_atari_envpool.py<br/>--env-id Breakout-v5"]
        PETTING_CMD["python cleanrl/ppo_pettingzoo_ma_atari.py<br/>--env-id pong_v3"]
    end
    
    CORE --> ATARI & MUJOCO & DM & PROCGEN & ENVPOOL & PETTING
    ATARI --> ATARI_CMD
    MUJOCO --> MUJOCO_CMD
    DM --> DM_CMD
    PROCGEN --> PROCGEN_CMD
    ENVPOOL --> ENVPOOL_CMD
    PETTING --> PETTING_CMD
```

**Installation pattern:**
```bash
# Install core dependencies
uv pip install .

# Install environment-specific extras
uv pip install ".[atari]"
uv pip install ".[mujoco]"
uv pip install ".[dm_control]"
uv pip install ".[procgen]"
uv pip install ".[envpool]"
uv pip install ".[pettingzoo]"
```

Sources: [README.md:76-93](), [docs/get-started/installation.md:48-67]()

## Algorithm Variant Naming Convention

CleanRL uses a systematic file naming convention to indicate environment-specific algorithm variants. The pattern follows: `{algorithm}_{environment_type}_{optional_modifiers}.py`

```mermaid
graph LR
    subgraph "Naming Pattern"
        BASE["algorithm"]
        ENV["environment_type"]
        MOD["optional_modifiers"]
        
        BASE --> ENV
        ENV --> MOD
    end
    
    subgraph "Examples"
        PPO_BASE["ppo.py<br/>(Classic Control)"]
        PPO_ATARI["ppo_atari.py<br/>(Atari games)"]
        PPO_CONT["ppo_continuous_action.py<br/>(MuJoCo/dm_control)"]
        PPO_PROCGEN["ppo_procgen.py<br/>(Procgen)"]
        PPO_PETTING["ppo_pettingzoo_ma_atari.py<br/>(Multi-agent Atari)"]
        PPO_ISAAC["ppo_continuous_action_isaacgym.py<br/>(Isaac Gym)"]
        PPO_ENVPOOL["ppo_atari_envpool.py<br/>(EnvPool Atari)"]
        PPO_LSTM["ppo_atari_lstm.py<br/>(Atari + LSTM)"]
        PPO_JAX["ppo_atari_envpool_xla_jax.py<br/>(EnvPool + JAX)"]
    end
    
    BASE -.-> PPO_BASE & PPO_ATARI & PPO_CONT
    ENV -.-> PPO_PROCGEN & PPO_PETTING & PPO_ISAAC
    MOD -.-> PPO_ENVPOOL & PPO_LSTM & PPO_JAX
```

**Naming components:**

| Component | Purpose | Examples |
|-----------|---------|----------|
| Algorithm | Base RL algorithm | `ppo`, `dqn`, `sac`, `ddpg`, `td3` |
| Environment Type | Target environment family | `atari`, `continuous_action`, `procgen`, `pettingzoo_ma_atari` |
| Modifiers | Additional features | `lstm`, `envpool`, `multigpu`, `isaacgym`, `jax` |

Sources: [README.md:135-167](), [docs/rl-algorithms/ppo.md:24-35](), [docs/rl-algorithms/overview.md:5-33]()

## Environment Wrapper Architecture

All CleanRL environment integrations follow a common pattern: environment creation through wrapper chains. Each environment type uses specific wrappers for preprocessing.

```mermaid
graph TB
    subgraph "Base Environment Creation"
        GYM_MAKE["gym.make(env_id)"]
    end
    
    subgraph "Common Wrappers (All Environments)"
        RECORD["gym.wrappers.RecordEpisodeStatistics"]
        VIDEO["gym.wrappers.RecordVideo<br/>(if --capture-video)"]
    end
    
    subgraph "Atari-Specific Wrappers"
        NOOP["NoopResetEnv<br/>(Random no-ops at reset)"]
        MAXSKIP["MaxAndSkipEnv<br/>(Frame skipping)"]
        EPISODIC["EpisodicLifeEnv<br/>(Life as episode)"]
        FIRE["FireResetEnv<br/>(Auto-fire action)"]
        RESIZE["ResizeObservation<br/>(84x84)"]
        GRAY["GrayScaleObservation"]
        CLIP["ClipRewardEnv<br/>(Reward clipping)"]
        FRAME["FrameStack<br/>(4 frames)"]
    end
    
    subgraph "Continuous Control Wrappers"
        NORM_OBS["VecNormalize<br/>(Observation normalization)"]
        CLIP_OBS["ObservationClipping"]
        REWARD_SCALE["RewardScaling"]
        REWARD_CLIP["RewardClipping"]
    end
    
    subgraph "Vectorization"
        SYNC["gym.vector.SyncVectorEnv"]
        ASYNC["gym.vector.AsyncVectorEnv"]
        ENVPOOL["envpool.make<br/>(High-performance)"]
    end
    
    GYM_MAKE --> RECORD
    RECORD --> VIDEO
    
    VIDEO --> NOOP
    NOOP --> MAXSKIP
    MAXSKIP --> EPISODIC
    EPISODIC --> FIRE
    FIRE --> RESIZE
    RESIZE --> GRAY
    GRAY --> CLIP
    CLIP --> FRAME
    
    VIDEO --> NORM_OBS
    NORM_OBS --> CLIP_OBS
    CLIP_OBS --> REWARD_SCALE
    REWARD_SCALE --> REWARD_CLIP
    
    FRAME --> SYNC
    REWARD_CLIP --> SYNC
    SYNC --> ASYNC
    ASYNC --> ENVPOOL
```

Sources: [docs/rl-algorithms/ppo.md:174-183](), [README.md:111-116]()

## Environment-Specific make_env Functions

Each algorithm variant implements a `make_env` function that returns a thunk (zero-argument callable) for lazy environment creation. This pattern enables proper environment seeding and video capture.

### Classic Control Pattern

The standard PPO implementation for classic control tasks uses a basic wrapper setup.

```python
# Conceptual pattern used in ppo.py
def make_env(env_id, seed, idx, capture_video, run_name):
    def thunk():
        if capture_video and idx == 0:
            env = gym.make(env_id, render_mode="rgb_array")
            env = gym.wrappers.RecordVideo(env, f"videos/{run_name}")
        else:
            env = gym.make(env_id)
        env = gym.wrappers.RecordEpisodeStatistics(env)
        env.action_space.seed(seed)
        return env
    return thunk
```

### Atari Pattern

Atari implementations include a standard set of wrappers defined in the script to match the "Nature DQN" preprocessing.

```python
# Conceptual pattern used in ppo_atari.py
def make_env(env_id, seed, idx, capture_video, run_name):
    def thunk():
        if capture_video and idx == 0:
            env = gym.make(env_id, render_mode="rgb_array")
            env = gym.wrappers.RecordVideo(env, f"videos/{run_name}")
        else:
            env = gym.make(env_id)
        env = gym.wrappers.RecordEpisodeStatistics(env)
        
        env = NoopResetEnv(env, noop_max=30)
        env = MaxAndSkipEnv(env, skip=4)
        env = EpisodicLifeEnv(env)
        if "FIRE" in env.unwrapped.get_action_meanings():
            env = FireResetEnv(env)
        env = ClipRewardEnv(env)
        env = gym.wrappers.ResizeObservation(env, (84, 84))
        env = gym.wrappers.GrayScaleObservation(env)
        env = gym.wrappers.FrameStack(env, 4)
        
        env.action_space.seed(seed)
        return env
    return thunk
```

Sources: [docs/rl-algorithms/ppo.md:174-183](), [README.md:20-21]()

## Environment Integration Mapping

The following table maps CleanRL algorithm files to their supported environment types:

| Algorithm Files | Classic Control | Atari | MuJoCo | dm_control | Procgen | PettingZoo | Isaac Gym | EnvPool |
|----------------|----------------|-------|--------|------------|---------|------------|-----------|---------|
| `ppo.py` | ✓ | | | | | | | |
| `ppo_atari.py` | | ✓ | | | | | | |
| `ppo_continuous_action.py` | | | ✓ | ✓ | | | | |
| `ppo_procgen.py` | | | | | ✓ | | | |
| `ppo_pettingzoo_ma_atari.py` | | | | | | ✓ | | |
| `ppo_continuous_action_isaacgym.py` | | | | | | | ✓ | |
| `ppo_atari_envpool.py` | | | | | | | | ✓ |
| `ppo_atari_lstm.py` | | ✓ | | | | | | |
| `dqn.py` | ✓ | | | | | | | |
| `dqn_atari.py` | | ✓ | | | | | | |
| `sac_continuous_action.py` | | | ✓ | | | | | |
| `sac_atari.py` | | ✓ | | | | | | |

Sources: [docs/rl-algorithms/ppo.md:24-35](), [docs/rl-algorithms/overview.md:5-33](), [README.md:135-167]()

## Action and Observation Space Handling

CleanRL algorithms automatically detect and handle different space types.

```mermaid
graph TB
    subgraph "Space Detection"
        ENV["Environment Created"]
        OBS_SPACE["envs.single_observation_space"]
        ACT_SPACE["envs.single_action_space"]
    end
    
    subgraph "Observation Space Types"
        BOX_LOW["Box (low-dim)<br/>━━━━━━<br/>Shape: (n,)<br/>CartPole, MuJoCo"]
        BOX_IMG["Box (image)<br/>━━━━━━<br/>Shape: (C,H,W)<br/>Atari: (4,84,84)"]
    end
    
    subgraph "Action Space Types"
        DISCRETE["Discrete<br/>━━━━━━<br/>gym.spaces.Discrete<br/>Atari, Classic Control"]
        CONTINUOUS["Box (continuous)<br/>━━━━━━<br/>gym.spaces.Box<br/>MuJoCo, dm_control"]
    end
    
    subgraph "Network Architecture Selection"
        MLP["MLP Network<br/>━━━━━━<br/>Low-dim observations"]
        CNN["CNN Network<br/>━━━━━━<br/>Nature CNN (Atari)<br/>IMPALA CNN (Procgen)"]
        CATEGORICAL["Categorical Policy<br/>━━━━━━<br/>Discrete actions"]
        GAUSSIAN["Gaussian Policy<br/>━━━━━━<br/>Continuous actions"]
    end
    
    ENV --> OBS_SPACE & ACT_SPACE
    OBS_SPACE --> BOX_LOW & BOX_IMG
    ACT_SPACE --> DISCRETE & CONTINUOUS
    
    BOX_LOW --> MLP
    BOX_IMG --> CNN
    DISCRETE --> CATEGORICAL
    CONTINUOUS --> GAUSSIAN
```

Sources: [docs/rl-algorithms/ppo.md:43-45](), [README.md:21]()

## Environment-Specific Implementation Details

Each environment type requires specific preprocessing and implementation details:

### Classic Control
- **Observation**: Box space with low-dimensional features.
- **Action**: Discrete or Box.
- **Preprocessing**: Minimal (`RecordEpisodeStatistics` only).
- **Network**: Simple MLP.
- **See**: [Classic Control](#5.1)

### Atari Games  
- **Observation**: Box (210, 160, 3) RGB images.
- **Action**: Discrete.
- **Preprocessing**: `NoopReset`, `MaxAndSkip`, `EpisodicLife`, `FireReset`, `ClipReward`, `Resize`, `GrayScale`, `FrameStack`.
- **Network**: Nature CNN (3 conv layers).
- **See**: [Atari Games](#5.2)

### MuJoCo and Continuous Control
- **Observation**: Box space with proprioceptive state.
- **Action**: Box (continuous).
- **Preprocessing**: `NormalizeObservation` and `NormalizeReward` wrappers.
- **Network**: Separate MLPs for actor/critic with Gaussian policy.
- **See**: [MuJoCo and Continuous Control](#5.3)

### Procgen
- **Observation**: Box (64, 64, 3) RGB images.
- **Action**: Discrete.
- **Preprocessing**: Handled internally by `procgen`.
- **Network**: IMPALA-style residual network.
- **See**: [Procgen and Generalization](#5.4)

### PettingZoo Multi-Agent
- **Observation**: Per-agent observations.
- **Action**: Per-agent discrete actions.
- **Preprocessing**: `SuperSuit` wrappers for vectorization and Atari-like preprocessing.
- **See**: [Multi-agent Environments](#5.5)

### Isaac Gym
- **Observation**: GPU-resident observation tensors.
- **Action**: Box (continuous).
- **Preprocessing**: High-speed parallel environment vectorization on GPU.
- **See**: [Isaac Gym Integration](#5.6)

Sources: [docs/rl-algorithms/ppo.md:24-35](), [README.md:104-126]()

---

# Page: Classic Control

# Classic Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanrl/dqn.py](cleanrl/dqn.py)
- [cleanrl/dqn_atari.py](cleanrl/dqn_atari.py)
- [cleanrl/ppo.py](cleanrl/ppo.py)
- [cleanrl/ppo_continuous_action.py](cleanrl/ppo_continuous_action.py)
- [cleanrl_utils/evals/c51_eval.py](cleanrl_utils/evals/c51_eval.py)
- [cleanrl_utils/evals/c51_jax_eval.py](cleanrl_utils/evals/c51_jax_eval.py)
- [tests/test_atari.py](tests/test_atari.py)
- [tests/test_atari_gymnasium.py](tests/test_atari_gymnasium.py)
- [tests/test_atari_jax_gymnasium.py](tests/test_atari_jax_gymnasium.py)
- [tests/test_classic_control.py](tests/test_classic_control.py)
- [tests/test_classic_control_gymnasium.py](tests/test_classic_control_gymnasium.py)
- [tests/test_mujoco.py](tests/test_mujoco.py)

</details>



This page documents how CleanRL works with classic control environments, which are the simplest benchmark problems in reinforcement learning. These environments have low-dimensional state spaces and simple dynamics, making them ideal for learning reinforcement learning concepts and testing algorithm implementations. For more complex environments such as Atari games, see [Atari Games](#5.2), and for continuous control tasks like MuJoCo, see [MuJoCo and Continuous Control](#5.3).

## What are Classic Control Environments?

Classic control environments in reinforcement learning refer to a set of simple control problems originally from the control theory literature that have become standard benchmarks. In CleanRL, these environments are implemented through the Gymnasium library (formerly OpenAI Gym).

The main classic control environments include:

| Environment | Description | Observation Space | Action Space | Default Episode Limit |
|-------------|-------------|------------------|--------------|----------------------|
| CartPole-v1 | Balance a pole on a moving cart | 4D vector (cart position, cart velocity, pole angle, pole angular velocity) | Discrete(2) | 500 steps |
| MountainCar-v0 | Drive an underpowered car up a mountain | 2D vector (position, velocity) | Discrete(3) | 200 steps |
| Acrobot-v1 | Swing up a two-link robot | 6D vector (sin/cos of angles, angular velocities) | Discrete(3) | 500 steps |
| Pendulum-v1 | Swing a pendulum to an upright position | 3D vector (sin/cos of angle, angular velocity) | Continuous(1) | 200 steps |

Sources: [cleanrl/ppo.py:37-38](), [cleanrl/dqn.py:44-45](), [cleanrl/ppo_continuous_action.py:43-44]()

## Environment Setup in CleanRL

CleanRL provides a consistent pattern for setting up environments, including classic control environments. The following diagram illustrates the environment setup process:

### Environment Creation Flow
```mermaid
flowchart TD
    subgraph "Environment Creation (make_env)"
        A["make_env function"] --> B["thunk closure"]
        B --> C["gym.make(env_id)"]
        C --> D["Apply wrappers"]
        D --> D1["RecordEpisodeStatistics"]
        D --> D2["RecordVideo (optional)"]
        D1 --> D3["gym.spaces.Discrete.seed"]
    end
    
    subgraph "Environment Vectorization"
        E["gym.vector.SyncVectorEnv"] --> F["Multiple env instances"]
        F --> G["Parallel execution"]
    end
    
    A --> E
```

The environment setup in CleanRL follows these steps:

1. Define a `make_env` function that returns a "thunk" (function that creates an environment) [cleanrl/ppo.py:81-91]().
2. The thunk creates an environment using `gym.make(env_id)` (where `env_id` is something like "CartPole-v1") [cleanrl/dqn.py:78-81]().
3. Apply common wrappers like `RecordEpisodeStatistics` for tracking performance metrics like `episodic_return` [cleanrl/dqn.py:82](), [cleanrl/ppo.py:88]().
4. Optionally apply `RecordVideo` for capturing agent behavior [cleanrl/dqn.py:79]().
5. Create multiple instances using `SyncVectorEnv` for parallel training [cleanrl/ppo.py:162-164]().

Sources: [cleanrl/ppo.py:81-91](), [cleanrl/dqn.py:74-86](), [cleanrl/dqn.py:142-144]()

## Network Architectures for Classic Control

Due to the simple nature of classic control environments (low-dimensional state spaces), CleanRL uses simple multi-layer perceptron (MLP) architectures for these environments:

### MLP Network Entities
```mermaid
flowchart LR
    subgraph "Agent (PPO)"
        direction TB
        A1["Observation Input"] --> B1["layer_init(Linear(obs_dim, 64))"]
        B1 --> C1["Tanh"]
        C1 --> D1["Linear(64, 64)"]
        D1 --> E1["Tanh"]
        E1 --> F1["layer_init(Linear(64, action_space.n), std=0.01)"]
        F1 --> G1["Actor Output (Logits)"]
        
        A2["Observation Input"] --> B2["layer_init(Linear(obs_dim, 64))"]
        B2 --> C2["Tanh"]
        C2 --> D2["Linear(64, 64)"]
        D2 --> E2["Tanh"]
        E2 --> F2["layer_init(Linear(64, 1), std=1.0)"]
        F2 --> G2["Critic Output (Value)"]
    end
    
    subgraph "QNetwork (DQN)"
        direction TB
        A3["Observation Input"] --> B3["Linear(obs_dim, 120)"]
        B3 --> C3["ReLU"]
        C3 --> D3["Linear(120, 84)"]
        D3 --> E3["ReLU"]
        E3 --> F3["Linear(84, action_space.n)"]
        F3 --> G3["Q-Values Output"]
    end
```

Key differences between network architectures in CleanRL:

- **PPO**: Uses an `Agent` class containing both `actor` and `critic` networks with `Tanh` activations and 64-unit hidden layers [cleanrl/ppo.py:100-116](). It uses orthogonal initialization via `layer_init` [cleanrl/ppo.py:94-97]().
- **DQN**: Uses a `QNetwork` class with `ReLU` activations and 120/84 hidden units [cleanrl/dqn.py:91-103]().
- **Continuous PPO**: Uses an `actor_mean` network and a separate `actor_logstd` parameter for Gaussian action distributions [cleanrl/ppo_continuous_action.py:122-129]().

Sources: [cleanrl/ppo.py:100-116](), [cleanrl/dqn.py:91-103](), [cleanrl/ppo_continuous_action.py:112-132]()

## Algorithm Implementation Details for Classic Control

CleanRL's algorithm implementations include specific adaptations and default hyperparameters for classic control environments. The training flow follows a standardized structure:

### Training Execution Loop
```mermaid
flowchart TD
    A["tyro.cli(Args)"] --> B["gym.vector.SyncVectorEnv"]
    B --> C["Agent/QNetwork Initialization"]
    C --> D["ReplayBuffer / Storage Tensors"]
    D --> E["Main Training Loop"]
    
    subgraph "Step Logic"
        E1["envs.step(actions)"] --> E2["RecordEpisodeStatistics (infos)"]
        E2 --> E3["rb.add / Storage Update"]
        E3 --> E4["Optimizer.step()"]
    end
    
    E --> Step Logic
```

Key hyperparameters for classic control environments:

| Algorithm | Learning Rate | Network Size | Batch Size | Total Timesteps | Default Environment |
|-----------|---------------|--------------|------------|-----------------|---------------------|
| PPO       | 2.5e-4        | 64-64        | 128        | 500,000         | CartPole-v1         |
| DQN       | 2.5e-4        | 120-84       | 128        | 500,000         | CartPole-v1         |

Sources: [cleanrl/ppo.py:41-45](), [cleanrl/dqn.py:47-51](), [cleanrl/dqn.py:61]()

## Testing and Validation

Classic control environments serve as the primary target for automated testing in CleanRL to ensure algorithm correctness with minimal compute resources. Tests typically run for a very small number of timesteps to verify the code path executes without error.

- **PPO Test**: Executes `ppo.py` with 1 environment and 256 total timesteps [tests/test_classic_control.py:4-9]().
- **DQN Test**: Executes `dqn.py` with specific `learning-starts` and `total-timesteps` [tests/test_classic_control_gymnasium.py:4-9]().
- **Evaluation**: The `cleanrl_utils.evals` module provides scripts like `c51_eval.py` to load saved models and evaluate them on environments like `CartPole-v1` [cleanrl_utils/evals/c51_eval.py:54-64]().

Sources: [tests/test_classic_control.py:4-9](), [tests/test_classic_control_gymnasium.py:4-9](), [cleanrl_utils/evals/c51_eval.py:49-64]()

## Practical Usage

To train a PPO agent on CartPole-v1:

```bash
python cleanrl/ppo.py
```

To train a DQN agent on CartPole-v1:

```bash
python cleanrl/dqn.py
```

To customize the environment or hyperparameters using the `Args` dataclass:

```bash
python cleanrl/ppo.py --env-id MountainCar-v0 --total-timesteps 1000000 --learning-rate 3e-4
```

All CleanRL implementations for classic control follow the same pattern:

1. Parse command-line arguments using `tyro` [cleanrl/dqn.py:112]().
2. Set up the environment and agent [cleanrl/dqn.py:142-147]().
3. Train the agent in a main loop [cleanrl/dqn.py:163]().
4. Optionally save the model and evaluate performance [cleanrl/dqn.py:37-40]().
5. Log metrics using `SummaryWriter` for TensorBoard [cleanrl/dqn.py:127]().

Sources: [cleanrl/dqn.py:112-147](), [cleanrl/ppo.py:130-167]()

---

# Page: Atari Games

# Atari Games

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanrl/dqn.py](cleanrl/dqn.py)
- [cleanrl/dqn_atari.py](cleanrl/dqn_atari.py)
- [cleanrl/ppo_atari.py](cleanrl/ppo_atari.py)
- [cleanrl/ppo_atari_lstm.py](cleanrl/ppo_atari_lstm.py)
- [cleanrl/ppo_atari_multigpu.py](cleanrl/ppo_atari_multigpu.py)
- [cleanrl_utils/atari_wrappers.py](cleanrl_utils/atari_wrappers.py)
- [requirements/requirements-atari.txt](requirements/requirements-atari.txt)
- [requirements/requirements-envpool.txt](requirements/requirements-envpool.txt)
- [requirements/requirements-pettingzoo.txt](requirements/requirements-pettingzoo.txt)

</details>



This wiki page provides technical documentation for working with Atari environments in CleanRL. It covers the specific environment wrappers, network architectures, and implementation details for running reinforcement learning algorithms on Atari games.

For general or Classic Control environments, see [Classic Control](#5.1). For continuous action environments, see [MuJoCo and Continuous Control](#5.3).

## Environment Setup

Atari environments in CleanRL utilize a standardized preprocessing pipeline to transform the raw Atari game observations into a format suitable for reinforcement learning algorithms. This preprocessing is crucial for stabilizing training and improving sample efficiency.

### Atari Wrappers

The following wrappers are applied in sequence to all Atari environments via the `make_env` utility function:

**Atari Preprocessing Pipeline**
```mermaid
graph LR
    A["gym.make(env_id)"] --> B["RecordVideo (Optional)"]
    B --> C["RecordEpisodeStatistics"]
    C --> D["NoopResetEnv"]
    D --> E["MaxAndSkipEnv"]
    E --> F["EpisodicLifeEnv"]
    F --> G["FireResetEnv (Conditional)"]
    G --> H["ClipRewardEnv"]
    H --> I["ResizeObservation (84, 84)"]
    I --> J["GrayScaleObservation"]
    J --> K["FrameStack (4)"]
    K --> L["Processed VectorEnv"]
```

Each wrapper serves a specific purpose:

| Wrapper | Purpose | Implementation |
|---------|---------|----------------|
| `NoopResetEnv` | Performs random number of no-ops on reset (up to 30) to randomize starting positions. | [cleanrl_utils/atari_wrappers.py:62-92]() |
| `MaxAndSkipEnv` | Returns only every 4th frame and takes max of last 2 frames to handle flickering. | [cleanrl_utils/atari_wrappers.py:168-212]() |
| `EpisodicLifeEnv` | Treats loss of life as episode termination to improve value estimation, but only resets on true game over. | [cleanrl_utils/atari_wrappers.py:117-166]() |
| `FireResetEnv` | Presses FIRE button to start games that require it (checked via `get_action_meanings`). | [cleanrl_utils/atari_wrappers.py:94-115]() |
| `ClipRewardEnv` | Clips rewards to {-1, 0, 1} to stabilize training across different games. | [cleanrl_utils/atari_wrappers.py:246-255]() |
| `ResizeObservation` | Resizes images to 84×84 pixels for consistent CNN input. | [cleanrl/dqn_atari.py:97-97]() |
| `GrayScaleObservation` | Converts RGB to grayscale to reduce input dimensions by 3x. | [cleanrl/dqn_atari.py:98-98]() |
| `FrameStack` | Stacks 4 consecutive frames to capture temporal information (velocity). | [cleanrl/dqn_atari.py:99-99]() |

Sources: [cleanrl/dqn_atari.py:82-104](), [cleanrl/ppo_atari.py:89-108](), [cleanrl_utils/atari_wrappers.py:20-255]()

## Neural Network Architectures

Atari implementations use CNN-based architectures based on the "Nature DQN" design to process image observations.

### Nature CNN Architecture

The architecture takes a `(4, 84, 84)` tensor (stacked grayscale frames) and processes it through three convolutional layers followed by a fully connected layer.

**CNN Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        Input["obs (4, 84, 84)"]
    end
    
    subgraph "Feature Extractor (Nature CNN)"
        Input --> Norm["x / 255.0"]
        Norm --> Conv1["Conv2d(4, 32, 8, stride=4)"]
        Conv1 --> ReLU1["ReLU"]
        ReLU1 --> Conv2["Conv2d(32, 64, 4, stride=2)"]
        Conv2 --> ReLU2["ReLU"]
        ReLU2 --> Conv3["Conv2d(64, 64, 3, stride=1)"]
        Conv3 --> ReLU3["ReLU"]
        ReLU3 --> Flat["Flatten"]
        Flat --> FC1["Linear(3136, 512)"]
        FC1 --> ReLU4["ReLU"]
    end

    subgraph "Algorithm Heads"
        ReLU4 --> DQN["DQN: Linear(512, n_actions)"]
        ReLU4 --> PPO_A["PPO Actor: Linear(512, n_actions)"]
        ReLU4 --> PPO_C["PPO Critic: Linear(512, 1)"]
    end
```

In PPO, the convolutional layers and the first linear layer are encapsulated in `self.network`, while the actor and critic are separate heads. Orthogonal initialization is applied using `layer_init` for PPO.

Sources: [cleanrl/dqn_atari.py:108-126](), [cleanrl/ppo_atari.py:117-143](), [cleanrl/ppo_atari.py:111-114]()

## Algorithm Implementations for Atari

CleanRL provides several algorithm implementations specifically optimized for Atari:

### DQN (Deep Q-Network)
The `dqn_atari.py` script implements the standard DQN with a large replay buffer and epsilon-greedy exploration.

- **Replay Buffer**: Uses `optimize_memory_usage=True` to store observations efficiently.
- **Exploration**: Linear annealing from `start_e` (1.0) to `end_e` (0.01) over the `exploration_fraction` of total timesteps.
- **Training**: Samples batches of size 32 every 4 environment steps.

Sources: [cleanrl/dqn_atari.py:68-79](), [cleanrl/dqn_atari.py:174-181]()

### PPO (Proximal Policy Optimization)
The `ppo_atari.py` script implements PPO with parallel environment sampling.

- **Vectorization**: Uses `SyncVectorEnv` to run 8 parallel environments by default.
- **Normalization**: Pixel values are divided by 255.0 inside the forward pass.
- **GAE**: Uses Generalized Advantage Estimation with `gae_lambda=0.95`.

Sources: [cleanrl/ppo_atari.py:51-60](), [cleanrl/ppo_atari.py:134-143]()

## Advanced Implementations

### PPO with LSTM
The `ppo_atari_lstm.py` implementation handles partial observability by replacing the frame stack with a recurrent LSTM layer.
- **FrameStack**: Set to 1 in `make_env`.
- **LSTM Layer**: A `nn.LSTM(512, 128)` layer processes the CNN features.
- **State Management**: The LSTM hidden and cell states are tracked per environment and reset when an episode ends (`1.0 - d`).

Sources: [cleanrl/ppo_atari_lstm.py:105-105](), [cleanrl/ppo_atari_lstm.py:131-158]()

### PPO with Multi-GPU Support
`ppo_atari_multigpu.py` uses PyTorch's distributed backend for high-throughput training.
- **Distributed Setup**: Initializes process groups via `dist.init_process_group`.
- **Gradient Sync**: Uses `DistributedDataParallel` (DDP) to wrap the agent.
- **Batching**: Calculates `local_batch_size` based on the rank's local environments.

Sources: [cleanrl/ppo_atari_multigpu.py:175-183](), [cleanrl/ppo_atari_multigpu.py:218-218]()

## ROM Licensing and Installation

Running Atari games requires the Arcade Learning Environment (ALE) and the game ROMs. CleanRL uses `AutoROM` to handle ROM installation.

- **Requirements**: The `requirements-atari.txt` includes `ale-py`, `autorom`, and `shimmy`.
- **License**: Users must accept the Atari ROM license. This is typically done via `AutoROM --accept-rom-license` or by installing `autorom-accept-rom-license`.

Sources: [requirements/requirements-atari.txt:6-12](), [requirements/requirements-atari.txt:229-230]()

## Memory Efficiency and Performance

For Atari environments, memory optimization is particularly important due to large observation spaces (84x84 grayscale images).

1.  **Replay Buffer Optimization**: In `dqn_atari.py`, the buffer is initialized with `optimize_memory_usage=True`. This avoids storing redundant frames in the `FrameStack`.
2.  **Pixel Normalization**: To save memory, observations are stored as `uint8` (0-255) and converted to `float32` and normalized (divided by 255.0) only when passed to the GPU/Network.

Sources: [cleanrl/dqn_atari.py:179-179](), [cleanrl/dqn_atari.py:125-125](), [cleanrl/ppo_atari.py:138-138]()

## Usage Example

To train a DQN agent on Breakout:
```bash
python cleanrl/dqn_atari.py --env-id BreakoutNoFrameskip-v4 --total-timesteps 10000000
```

To train a PPO agent with 16 parallel environments:
```bash
python cleanrl/ppo_atari.py --env-id BreakoutNoFrameskip-v4 --num-envs 16
```

Sources: [cleanrl/dqn_atari.py:52-54](), [cleanrl/ppo_atari.py:45-51]()

---

# Page: MuJoCo and Continuous Control

# MuJoCo and Continuous Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanrl/ddpg_continuous_action.py](cleanrl/ddpg_continuous_action.py)
- [cleanrl/ppo.py](cleanrl/ppo.py)
- [cleanrl/ppo_continuous_action.py](cleanrl/ppo_continuous_action.py)
- [cleanrl/sac_continuous_action.py](cleanrl/sac_continuous_action.py)
- [cleanrl/td3_continuous_action.py](cleanrl/td3_continuous_action.py)
- [cleanrl_utils/evals/c51_eval.py](cleanrl_utils/evals/c51_eval.py)
- [cleanrl_utils/evals/c51_jax_eval.py](cleanrl_utils/evals/c51_jax_eval.py)
- [requirements/requirements-dm_control.txt](requirements/requirements-dm_control.txt)
- [requirements/requirements-docs.txt](requirements/requirements-docs.txt)
- [requirements/requirements-jax.txt](requirements/requirements-jax.txt)
- [tests/test_atari.py](tests/test_atari.py)
- [tests/test_atari_gymnasium.py](tests/test_atari_gymnasium.py)
- [tests/test_atari_jax_gymnasium.py](tests/test_atari_jax_gymnasium.py)
- [tests/test_classic_control.py](tests/test_classic_control.py)
- [tests/test_classic_control_gymnasium.py](tests/test_classic_control_gymnasium.py)
- [tests/test_mujoco.py](tests/test_mujoco.py)

</details>



This page documents CleanRL's implementation of reinforcement learning algorithms for continuous control, specifically focusing on MuJoCo physics environments. It covers core components, architectures, and implementation details common across different continuous control algorithms in the repository, including integration with `dm_control` via `Shimmy`.

## Introduction to MuJoCo and Continuous Control

MuJoCo (Multi-Joint dynamics with Contact) is a physics engine designed for robotics and biomechanics simulation. Continuous control involves producing real-valued action vectors, requiring algorithms to handle infinite action spaces. CleanRL implements several key algorithms for these tasks:

1.  **DDPG** (Deep Deterministic Policy Gradient): [cleanrl/ddpg_continuous_action.py]()
2.  **TD3** (Twin Delayed Deep Deterministic Policy Gradient): [cleanrl/td3_continuous_action.py]()
3.  **SAC** (Soft Actor-Critic): [cleanrl/sac_continuous_action.py]()
4.  **PPO** for continuous actions: [cleanrl/ppo_continuous_action.py]()

Sources: [cleanrl/ddpg_continuous_action.py:1-46](), [cleanrl/td3_continuous_action.py:1-46](), [cleanrl/sac_continuous_action.py:1-40](), [cleanrl/ppo_continuous_action.py:1-44]()

## Environment Setup and dm_control Integration

CleanRL uses `gymnasium` for environment management. For `dm_control` environments, it utilizes `Shimmy` to provide a Gymnasium-compatible interface. The `make_env` utility in continuous PPO demonstrates a robust pipeline for preparing these environments.

### Environment Preprocessing Pipeline

Continuous control environments, particularly MuJoCo and `dm_control` suites, benefit significantly from specific wrappers to handle observation scaling and reward magnitude.

```mermaid
graph TD
    subgraph "make_env Pipeline [cleanrl/ppo_continuous_action.py]"
        A["gym.make(env_id)"] --> B["FlattenObservation"]
        B --> C["RecordEpisodeStatistics"]
        C --> D["ClipAction"]
        D --> E["NormalizeObservation"]
        E --> F["TransformObservation (clip -10, 10)"]
        F --> G["NormalizeReward"]
        G --> H["TransformReward (clip -10, 10)"]
    end
    
    subgraph "Shimmy / dm_control"
        B -.->|"Handles Dict Obs"| I["dm_control/cartpole-balance-v0"]
    end
```

- **`FlattenObservation`**: Essential for `dm_control` which often returns nested dictionaries [cleanrl/ppo_continuous_action.py:94]().
- **`ClipAction`**: Ensures the agent's sampled actions do not exceed the environment's `action_space.high/low` [cleanrl/ppo_continuous_action.py:96]().
- **`NormalizeObservation` / `NormalizeReward`**: Tracks running means and standard deviations to scale inputs and outputs, which is critical for the convergence of MLP-based actors and critics [cleanrl/ppo_continuous_action.py:97-99]().

Sources: [cleanrl/ppo_continuous_action.py:87-103](), [requirements/requirements-dm_control.txt:253-254]()

## Continuous Action Architectures

Continuous control agents in CleanRL typically utilize Multi-Layer Perceptrons (MLPs) with specific output treatments for continuous spaces.

### Actor and Critic Entities

The following diagram bridges the natural language concepts of "Actor" and "Critic" to the specific class definitions and their internal `torch.nn` components.

```mermaid
graph LR
    subgraph "Code Entity Space"
        subgraph "Actor Class [cleanrl/sac_continuous_action.py]"
            AM["fc_mean"]
            AS["fc_logstd"]
            AB["action_bias"]
            ASC["action_scale"]
        end
        
        subgraph "SoftQNetwork Class [cleanrl/sac_continuous_action.py]"
            Q1["fc1 (Obs + Action)"]
            Q2["fc2"]
            Q3["fc3 (Value)"]
        end
    end

    subgraph "Natural Language Space"
        Policy["Stochastic Policy"] --- AM
        Policy --- AS
        Rescaling["Action Rescaling"] --- AB
        Rescaling --- ASC
        ValueFn["Q-Function"] --- Q1
    end
```

### Action Rescaling Logic
In DDPG, TD3, and SAC, the network outputs are passed through a `tanh` activation (yielding `[-1, 1]`) and then rescaled to the environment's specific bounds using `action_scale` and `action_bias` [cleanrl/sac_continuous_action.py:113-127]().

```python
# From cleanrl/sac_continuous_action.py
self.register_buffer(
    "action_scale", torch.tensor((env.single_action_space.high - env.single_action_space.low) / 2.0)
)
self.register_buffer(
    "action_bias", torch.tensor((env.single_action_space.high + env.single_action_space.low) / 2.0)
)
# Inside get_action:
action = torch.tanh(x_t) * self.action_scale + self.action_bias
```

Sources: [cleanrl/sac_continuous_action.py:106-151](), [cleanrl/td3_continuous_action.py:106-132](), [cleanrl/ddpg_continuous_action.py:97-115]()

## Algorithm Comparison

| Feature | PPO (Continuous) | SAC | TD3 |
| :--- | :--- | :--- | :--- |
| **Action Type** | Stochastic (Gaussian) | Stochastic (Gaussian) | Deterministic + Noise |
| **Exploration** | Entropy + Gaussian Sampling | Entropy Maximization | Gaussian Action Noise |
| **Architecture** | 1 Actor, 1 Critic | 1 Actor, 2 Critics | 1 Actor, 2 Critics |
| **Optimization** | On-policy (GAE) | Off-policy (Maximum Entropy) | Off-policy (Target Smoothing) |
| **Action Rescaling** | Via Wrappers/Normal | Internal to Actor class | Internal to Actor class |

Sources: [cleanrl/ppo_continuous_action.py:112-141](), [cleanrl/sac_continuous_action.py:84-151](), [cleanrl/td3_continuous_action.py:88-132]()

## Implementation Details: Reparameterization and Noise

### SAC Reparameterization
SAC uses the reparameterization trick (`rsample()`) to allow gradients to flow through the stochastic sampling process [cleanrl/sac_continuous_action.py:143](). It also applies a correction to the log probability to account for the `tanh` squashing [cleanrl/sac_continuous_action.py:148]().

### TD3 Target Policy Smoothing
TD3 adds noise to the actions used for calculating target Q-values, which serves as a regularizer [cleanrl/td3_continuous_action.py:61-70]().

```python
# From cleanrl/td3_continuous_action.py
noise = (torch.randn_like(next_state_actions) * args.policy_noise).clamp(
    -args.noise_clip, args.noise_clip
)
next_state_actions = (next_state_actions + noise).clamp(
    envs.single_action_space.low[0], envs.single_action_space.high[0]
)
```

Sources: [cleanrl/sac_continuous_action.py:139-151](), [cleanrl/td3_continuous_action.py:228-235]()

## Testing and Validation

CleanRL includes a dedicated test suite for MuJoCo to ensure algorithm stability across versions. Tests cover standard `Hopper-v4` and `dm_control` environments using `subprocess` to execute the single-file scripts with minimal timesteps.

```mermaid
graph TD
    subgraph "test_mujoco.py"
        T1["test_ddpg()"] --> D1["ddpg_continuous_action.py"]
        T1 --> D2["ddpg_continuous_action_jax.py"]
        T2["test_td3()"] --> D3["td3_continuous_action.py"]
        T3["test_sac()"] --> D4["sac_continuous_action.py"]
        T4["test_ppo()"] --> D5["ppo_continuous_action.py"]
        T4 --> D6["dm_control/cartpole-balance-v0"]
    end
```

Sources: [tests/test_mujoco.py:4-63]()

---

# Page: Procgen and Generalization

# Procgen and Generalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanrl/ppg_procgen.py](cleanrl/ppg_procgen.py)
- [cleanrl/ppo_procgen.py](cleanrl/ppo_procgen.py)
- [docs/rl-algorithms/ppg/BigFish.png](docs/rl-algorithms/ppg/BigFish.png)
- [docs/rl-algorithms/ppg/BossFight.png](docs/rl-algorithms/ppg/BossFight.png)
- [docs/rl-algorithms/ppg/StarPilot.png](docs/rl-algorithms/ppg/StarPilot.png)
- [docs/rl-algorithms/ppg/comparison/BigFish.png](docs/rl-algorithms/ppg/comparison/BigFish.png)
- [docs/rl-algorithms/ppg/comparison/BossFight.png](docs/rl-algorithms/ppg/comparison/BossFight.png)
- [docs/rl-algorithms/ppg/comparison/StarPilot.png](docs/rl-algorithms/ppg/comparison/StarPilot.png)
- [requirements/requirements-procgen.txt](requirements/requirements-procgen.txt)

</details>



This page documents CleanRL's integration with Procgen (Procedurally Generated) environments and the Phasic Policy Gradient (PPG) algorithm. Procgen is a benchmark suite designed to measure generalization in reinforcement learning by providing procedurally generated game levels with fixed mechanics but unlimited variations.

**Key Characteristics:**
- 16 procedurally generated game environments [cleanrl/ppo_procgen.py:39]().
- Designed to test generalization, not memorization.
- RGB observations (64×64×3) [cleanrl/ppo_procgen.py:129-130]().
- Discrete action spaces [cleanrl/ppo_procgen.py:143]().
- Configurable difficulty modes: `easy`, `hard` [cleanrl/ppo_procgen.py:191]().
- Native vectorization support [cleanrl/ppo_procgen.py:191]().

## 1. Installation

Procgen requires specific dependencies defined in the project extras.

```bash
# Using uv
uv pip install ".[procgen]"

# Using pip
pip install cleanrl[procgen]
```

Sources: [requirements/requirements-procgen.txt:177]().

## 2. Available Implementations

CleanRL provides two primary algorithm implementations for Procgen:

| File | Algorithm | Description |
|------|-----------|-------------|
| `cleanrl/ppo_procgen.py` | PPO | Standard Proximal Policy Optimization for Procgen [cleanrl/ppo_procgen.py:1](). |
| `cleanrl/ppg_procgen.py` | PPG | Phasic Policy Gradient with auxiliary phase [cleanrl/ppg_procgen.py:1](). |

**Diagram: Procgen Implementation Structure**

```mermaid
graph TB
    subgraph "Procgen Environment"
        ProcgenEnv["ProcgenEnv\n(procgen library)"]
    end
    
    subgraph "Algorithm Files"
        ppo_procgen["ppo_procgen.py"]
        ppg_procgen["ppg_procgen.py"]
    end
    
    subgraph "Network Architecture"
        ResidualBlock["ResidualBlock"]
        ConvSequence["ConvSequence"]
        Agent["Agent\n(IMPALA CNN)"]
    end
    
    subgraph "Training Phases"
        PolicyPhase["Policy Phase\n(PPO-like updates)"]
        AuxPhase["Auxiliary Phase\n(PPG only)"]
    end
    
    ProcgenEnv --> ppo_procgen
    ProcgenEnv --> ppg_procgen
    
    ResidualBlock --> ConvSequence
    ConvSequence --> Agent
    
    Agent --> ppo_procgen
    Agent --> ppg_procgen
    
    ppg_procgen --> PolicyPhase
    ppg_procgen --> AuxPhase
```

Sources: [cleanrl/ppo_procgen.py:13-155](), [cleanrl/ppg_procgen.py:13-212]().

## 3. Environment Setup and Preprocessing

Procgen environments in CleanRL use a specific wrapper stack to handle the `dict` observations and standardize rewards.

```mermaid
flowchart TD
    procgenEnv["ProcgenEnv"] --> transformObs["TransformObservation\n(Extract 'rgb' key)"]
    transformObs --> recordStats["RecordEpisodeStatistics"]
    recordStats --> recordVideo["RecordVideo\n(Optional)"]
    recordVideo --> normalizeReward["NormalizeReward"]
    normalizeReward --> clipReward["TransformReward\n(Clip to [-10, 10])"]
```

The environment initialization follows this pattern:
[cleanrl/ppo_procgen.py:191-201]()
```python
envs = ProcgenEnv(num_envs=args.num_envs, env_name=args.env_id, num_levels=0, start_level=0, distribution_mode="easy")
envs = gym.wrappers.TransformObservation(envs, lambda obs: obs["rgb"])
envs.single_action_space = envs.action_space
envs.single_observation_space = envs.observation_space["rgb"]
envs.is_vector_env = True
envs = gym.wrappers.RecordEpisodeStatistics(envs)
if args.capture_video:
    envs = gym.wrappers.RecordVideo(envs, f"videos/{run_name}")
envs = gym.wrappers.NormalizeReward(envs, gamma=args.gamma)
envs = gym.wrappers.TransformReward(envs, lambda reward: np.clip(reward, -10, 10))
```

Setting `num_levels=0` [cleanrl/ppo_procgen.py:191]() enables the full procedural generation mode, where every episode can be a new level, testing the agent's generalization capability.

Sources: [cleanrl/ppo_procgen.py:191-201](), [cleanrl/ppg_procgen.py:252-262]().

## 4. IMPALA CNN Architecture

Both Procgen scripts utilize the IMPALA-style residual network, which is significantly deeper than the standard Nature DQN CNN.

### 4.1 Residual Blocks and Sequences
The network is built from `ResidualBlock` [cleanrl/ppo_procgen.py:89-101]() and `ConvSequence` [cleanrl/ppo_procgen.py:104-124]() components.

**Diagram: IMPALA CNN Component Mapping**

```mermaid
classDiagram
    class Agent {
        +nn.Sequential network
        +nn.Linear actor
        +nn.Linear critic
        +get_value(x)
        +get_action_and_value(x)
    }
    class ConvSequence {
        +nn.Conv2d conv
        +ResidualBlock res_block0
        +ResidualBlock res_block1
        +get_output_shape()
    }
    class ResidualBlock {
        +nn.Conv2d conv0
        +nn.Conv2d conv1
        +forward(x)
    }
    Agent *-- ConvSequence
    ConvSequence *-- ResidualBlock
```

### 4.2 Architectural Differences
- **PPO Procgen**: Uses standard orthogonal initialization via `layer_init` [cleanrl/ppo_procgen.py:82-85]().
- **PPG Procgen**: Uses a custom `layer_init_normed` [cleanrl/ppg_procgen.py:101-105]() and includes an additional `aux_critic` head [cleanrl/ppg_procgen.py:192]().

Sources: [cleanrl/ppo_procgen.py:82-144](), [cleanrl/ppg_procgen.py:101-192]().

## 5. Phasic Policy Gradient (PPG) Specifics

PPG separates the training into a **Policy Phase** and an **Auxiliary Phase** to mitigate the interference between policy and value function learning.

### 5.1 Training Loop Logic
PPG iterates through `num_phases` [cleanrl/ppg_procgen.py:95](). Each phase consists of:
1.  **Policy Phase**: Runs for `n_iteration` [cleanrl/ppg_procgen.py:73](). It performs standard PPO-like updates and stores observations and returns in `aux_obs` and `aux_returns` [cleanrl/ppg_procgen.py:274-277]().
2.  **Auxiliary Phase**: Runs for `e_auxiliary` epochs [cleanrl/ppg_procgen.py:79](). It optimizes a joint loss to distill the policy and improve the value function.

### 5.2 Auxiliary Phase Data Flow
During the auxiliary phase, CleanRL samples from the stored rollouts.

**Diagram: PPG Auxiliary Phase Data Flow**

```mermaid
flowchart TD
    subgraph "Data Preparation"
        obs_buf["aux_obs\n(Stored Rollouts)"]
        ret_buf["aux_returns\n(Stored Returns)"]
    end

    subgraph "Forward Pass"
        Agent_get_pi["Agent.get_pi_value_and_aux_value()"]
    end

    subgraph "Loss Computation"
        kl_loss["KL Divergence\n(Policy Distillation)"]
        val_loss["MSE Loss\n(Value Function)"]
        aux_val_loss["MSE Loss\n(Aux Value Function)"]
    end

    obs_buf --> Agent_get_pi
    Agent_get_pi --> kl_loss
    Agent_get_pi --> val_loss
    Agent_get_pi --> aux_val_loss
    ret_buf --> val_loss
    ret_buf --> aux_val_loss
```

The joint loss is defined as:
`joint_loss = aux_value_loss + args.beta_clone * kl_loss` [cleanrl/ppg_procgen.py:458]().

Sources: [cleanrl/ppg_procgen.py:72-86](), [cleanrl/ppg_procgen.py:420-478]().

## 6. Generalization Testing

The primary goal of the Procgen integration is to evaluate generalization across procedurally generated levels.

### 6.1 Configuration for Generalization
To test generalization, CleanRL scripts allow configuring the number of levels:
- **Training**: Often done on a fixed set (e.g., `num_levels=200`) or unlimited (`num_levels=0`) [cleanrl/ppo_procgen.py:191]().
- **Evaluation**: Performed on a separate set of levels (e.g., `start_level=1000`) to ensure the agent hasn't simply memorized the training seeds.

### 6.2 Implementation Utilities
CleanRL includes helper functions to manage the high-dimensional data typical of Procgen:
- `flatten01(arr)`: Flattens the environment and step dimensions for batch processing [cleanrl/ppg_procgen.py:108-109]().
- `unflatten01(arr, targetshape)`: Restores the original dimensions [cleanrl/ppg_procgen.py:112-113]().

Sources: [cleanrl/ppo_procgen.py:191](), [cleanrl/ppg_procgen.py:108-113]().

---

# Page: Multi-agent Environments

# Multi-agent Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanrl/ppo_atari_envpool.py](cleanrl/ppo_atari_envpool.py)
- [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py](cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py)
- [cleanrl/ppo_pettingzoo_ma_atari.py](cleanrl/ppo_pettingzoo_ma_atari.py)
- [cleanrl/ppo_rnd_envpool.py](cleanrl/ppo_rnd_envpool.py)
- [docs/rl-algorithms/ppo/pong_v3.png](docs/rl-algorithms/ppo/pong_v3.png)
- [docs/rl-algorithms/ppo/surround_v2.png](docs/rl-algorithms/ppo/surround_v2.png)
- [docs/rl-algorithms/ppo/tennis_v3.png](docs/rl-algorithms/ppo/tennis_v3.png)
- [requirements/requirements-atari.txt](requirements/requirements-atari.txt)
- [requirements/requirements-envpool.txt](requirements/requirements-envpool.txt)
- [requirements/requirements-pettingzoo.txt](requirements/requirements-pettingzoo.txt)
- [tests/test_pettingzoo_ma_atari.py](tests/test_pettingzoo_ma_atari.py)

</details>



This page documents CleanRL's integration with PettingZoo for multi-agent reinforcement learning scenarios. It covers the implementation of competitive and cooperative multi-agent algorithms, focusing on the Atari multi-agent environment setup.

For single-agent Atari environments, see [Atari Games](#5.2). For GPU-accelerated parallel environments, see [Isaac Gym Integration](#5.6).

---

## Overview

CleanRL supports multi-agent environments through the PettingZoo library, specifically implementing PPO for competitive Atari games. The implementation handles multiple agents within the same environment, where agents may compete or cooperate. The key implementation is `ppo_pettingzoo_ma_atari.py`, which adapts single-agent PPO to handle multiple simultaneous players.

**Key Features:**
- Support for PettingZoo's Atari environments (e.g., `pong_v3`, `tennis_v3`, `boxing_v3`) [[cleanrl/ppo_pettingzoo_ma_atari.py:40-41]()]
- Competitive two-player scenarios with shared policy networks [[cleanrl/ppo_pettingzoo_ma_atari.py:87-117]()]
- Agent-specific observation encoding through indicator channels [[cleanrl/ppo_pettingzoo_ma_atari.py:157]()]
- Parallel vectorized environment execution [[cleanrl/ppo_pettingzoo_ma_atari.py:158-159]()]
- Per-player episodic return tracking [[cleanrl/ppo_pettingzoo_ma_atari.py:210-215]()]

Sources: [cleanrl/ppo_pettingzoo_ma_atari.py:1-314]()

---

## PettingZoo Integration Architecture

```mermaid
graph TB
    subgraph "Environment Creation"
        ENV_ID["env_id='pong_v3'"]
        IMPORT["importlib.import_module<br/>pettingzoo.atari.{env_id}"]
        PARALLEL["parallel_env()<br/>Multi-agent API"]
    end
    
    subgraph "SuperSuit Wrapper Chain"
        MAX_OBS["ss.max_observation_v0<br/>env, 2<br/>Max pool last 2 frames"]
        FRAME_SKIP["ss.frame_skip_v0<br/>env, 4<br/>Repeat actions"]
        CLIP_REW["ss.clip_reward_v0<br/>env, -1, 1<br/>Reward clipping"]
        COLOR_RED["ss.color_reduction_v0<br/>env, mode='B'<br/>Grayscale"]
        RESIZE["ss.resize_v1<br/>env, 84x84<br/>Downscale"]
        FRAME_STACK["ss.frame_stack_v1<br/>env, 4<br/>Stack frames"]
        AGENT_IND["ss.agent_indicator_v0<br/>env, type_only=False<br/>Add agent channels"]
    end
    
    subgraph "Vectorization"
        VEC_CONV["ss.pettingzoo_env_to_vec_env_v1<br/>Convert to vector API"]
        CONCAT["ss.concat_vec_envs_v1<br/>env, num_envs//2<br/>Parallel instances"]
        GYM_WRAP["gym.wrappers.RecordEpisodeStatistics<br/>Track returns per player"]
    end
    
    ENV_ID --> IMPORT
    IMPORT --> PARALLEL
    PARALLEL --> MAX_OBS
    MAX_OBS --> FRAME_SKIP
    FRAME_SKIP --> CLIP_REW
    CLIP_REW --> COLOR_RED
    COLOR_RED --> RESIZE
    RESIZE --> FRAME_STACK
    FRAME_STACK --> AGENT_IND
    AGENT_IND --> VEC_CONV
    VEC_CONV --> CONCAT
    CONCAT --> GYM_WRAP
```

**PettingZoo Environment Pipeline**

The multi-agent environment setup follows a structured preprocessing pipeline. The base PettingZoo environment is wrapped with seven SuperSuit transformations before vectorization, creating a gym-compatible interface that can run multiple two-player games in parallel.

Sources: [cleanrl/ppo_pettingzoo_ma_atari.py:149-165]()

---

## Installation

Multi-agent environments require the PettingZoo package and its dependencies, including the multi-agent Atari ROM handler.

### Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `pettingzoo` | 1.18.1 | Multi-agent environment API [[requirements/requirements-pettingzoo.txt:161]()] |
| `supersuit` | 3.4.0 | Preprocessing wrappers [[requirements/requirements-pettingzoo.txt:225]()] |
| `multi-agent-ale-py` | 0.1.11 | Multi-agent Atari emulator [[requirements/requirements-pettingzoo.txt:100]()] |

Sources: [requirements/requirements-pettingzoo.txt:1-281]()

### Installation Commands

```bash
# Using uv
uv pip install ".[pettingzoo, atari]"
uv run AutoROM --accept-license

# Using pip
pip install -e ".[pettingzoo, atari]"
AutoROM --accept-license
```

The `AutoROM` command downloads and installs the Atari ROM files required for gameplay.

---

## Network Architecture Modifications

```mermaid
graph TB
    subgraph "Input Processing"
        OBS["Observation Tensor<br/>Shape: (batch, 84, 84, 6)<br/>6 channels = 4 frames + 2 indicators"]
        CLONE["x.clone()<br/>Prepare for normalization"]
        NORM["x[:,:,:,[0,1,2,3]] /= 255.0<br/>Normalize only frame channels"]
        PERMUTE["x.permute((0,3,1,2))<br/>NHWC → NCHW"]
    end
    
    subgraph "Agent Network"
        CONV1["Conv2d(6, 32, 8, stride=4)<br/>Orthogonal init"]
        RELU1["ReLU"]
        CONV2["Conv2d(32, 64, 4, stride=2)<br/>Orthogonal init"]
        RELU2["ReLU"]
        CONV3["Conv2d(64, 64, 3, stride=1)<br/>Orthogonal init"]
        RELU3["ReLU"]
        FLATTEN["Flatten<br/>Output: 64*7*7=3136"]
        FC["Linear(3136, 512)<br/>Orthogonal init"]
        RELU4["ReLU"]
    end
    
    subgraph "Output Heads"
        ACTOR["Linear(512, n_actions)<br/>std=0.01"]
        CRITIC["Linear(512, 1)<br/>std=1.0"]
        LOGITS["Action logits"]
        VALUE["State value"]
    end
    
    OBS --> CLONE
    CLONE --> NORM
    NORM --> PERMUTE
    PERMUTE --> CONV1
    CONV1 --> RELU1
    RELU1 --> CONV2
    CONV2 --> RELU2
    RELU2 --> CONV3
    CONV3 --> RELU3
    RELU3 --> FLATTEN
    FLATTEN --> FC
    FC --> RELU4
    RELU4 --> ACTOR
    RELU4 --> CRITIC
    ACTOR --> LOGITS
    CRITIC --> VALUE
```

**Agent Network with Multi-channel Input**

The network architecture in `ppo_pettingzoo_ma_atari.py` differs from single-agent implementations in two key ways:
1. **Input channels**: Processes 6 channels instead of 4 (4 stacked frames + 2 agent indicator channels) [[cleanrl/ppo_pettingzoo_ma_atari.py:91]()]
2. **Selective normalization**: Only the first 4 channels (RGB frames) are normalized by 255; agent indicator channels remain unnormalized [[cleanrl/ppo_pettingzoo_ma_atari.py:106]()]

The agent indicator channels encode which player is observing the state, allowing the shared policy network to condition its behavior on player identity.

Sources: [cleanrl/ppo_pettingzoo_ma_atari.py:87-117]()

---

## Multi-agent PPO Training Loop

```mermaid
stateDiagram-v2
    [*] --> Initialize
    
    state Initialize {
        [*] --> ParseArgs
        ParseArgs --> SetupEnv
        SetupEnv --> CreateAgent
        CreateAgent --> AllocateStorage
    }
    
    Initialize --> RolloutPhase
    
    state RolloutPhase {
        [*] --> CollectStep
        CollectStep --> ExecuteAction: "action from shared policy"
        ExecuteAction --> StoreTransition
        StoreTransition --> LogPerPlayer: "if episode done"
        LogPerPlayer --> CheckBatch
        CheckBatch --> CollectStep: "more steps needed"
        CheckBatch --> [*]: "batch complete"
    }
    
    RolloutPhase --> ComputeAdvantages
    
    state ComputeAdvantages {
        [*] --> BootstrapValues
        BootstrapValues --> GAEComputation
        GAEComputation --> ComputeReturns
    }
    
    ComputeAdvantages --> UpdatePhase
    
    state UpdatePhase {
        [*] --> ShuffleBatch
        ShuffleBatch --> ForwardPass
        ForwardPass --> ComputeLosses: "policy, value, entropy"
        ComputeLosses --> BackwardPass
        BackwardPass --> ClipGradients
        ClipGradients --> OptimizerStep
        OptimizerStep --> CheckEpoch
        CheckEpoch --> ShuffleBatch: "more epochs"
        CheckEpoch --> [*]: "done"
    }
    
    UpdatePhase --> LogMetrics
    
    state LogMetrics {
        [*] --> LogLosses
        LogLosses --> LogPlayerReturns
        LogPlayerReturns --> LogSPS
    }
    
    LogMetrics --> CheckTermination
    CheckTermination --> RolloutPhase: "continue training"
    CheckTermination --> [*]: "training complete"
    
    note right of RolloutPhase
        Collects from all agents
        in parallel environments
        num_envs = 16 (8 games × 2 players)
    end note
    
    note right of LogPerPlayer
        Tracks returns separately:
        charts/episodic_return-player0
        charts/episodic_return-player1
    end note
```

**Multi-agent Training State Machine**

The training loop maintains the same structure as single-agent PPO but handles multiple players within each environment instance. The key difference is in the rollout phase, where actions are sampled from a shared policy network for all agents simultaneously [[cleanrl/ppo_pettingzoo_ma_atari.py:199-201]()].

Sources: [cleanrl/ppo_pettingzoo_ma_atari.py:186-311]()

---

## Observation and Action Handling

### Observation Space

The observation space for multi-agent Atari environments has shape `(84, 84, 6)` [[cleanrl/ppo_pettingzoo_ma_atari.py:91]()]:

| Channels | Content | Preprocessing |
|----------|---------|---------------|
| 0-3 | Stacked grayscale frames | Normalized by 255 [[cleanrl/ppo_pettingzoo_ma_atari.py:106]()] |
| 4-5 | Agent indicator | One-hot encoding of player ID [[cleanrl/ppo_pettingzoo_ma_atari.py:157]()] |

The agent indicator allows the shared policy network to differentiate between players, enabling competitive strategies.

### Vectorized Environment Structure

```python
# Environment dimensions
num_envs = 16              # Total number of agents
num_games = num_envs // 2  # Number of simultaneous games (8)
num_players = 2            # Players per game
```

Each game instance contains two players. With `num_envs=16`, the system runs 8 parallel games, providing experience from 16 agent perspectives simultaneously [[cleanrl/ppo_pettingzoo_ma_atari.py:159]()].

Sources: [cleanrl/ppo_pettingzoo_ma_atari.py:46-47](), [cleanrl/ppo_pettingzoo_ma_atari.py:159]()

---

## Per-Player Logging

```mermaid
graph TB
    subgraph "Episode Completion"
        STEP["envs.step(actions)<br/>Execute actions"]
        INFO["info dict<br/>Contains episode data"]
        ITER["Iterate over info"]
    end
    
    subgraph "Player Identification"
        IDX["idx = environment index"]
        CALC["player_idx = idx % 2<br/>0=Player 0, 1=Player 1"]
    end
    
    subgraph "Logging"
        CHECK["if 'episode' in info"]
        PRINT["print episodic_return"]
        TB_P0["writer.add_scalar<br/>charts/episodic_return-player0"]
        TB_P1["writer.add_scalar<br/>charts/episodic_return-player1"]
        LEN_P0["writer.add_scalar<br/>charts/episodic_length-player0"]
        LEN_P1["writer.add_scalar<br/>charts/episodic_length-player1"]
    end
    
    STEP --> INFO
    INFO --> ITER
    ITER --> IDX
    IDX --> CALC
    CALC --> CHECK
    CHECK --> PRINT
    PRINT --> TB_P0
    PRINT --> TB_P1
    PRINT --> LEN_P0
    PRINT --> LEN_P1
```

**Per-player Metric Tracking**

The implementation tracks episodic returns separately for each player by using modulo arithmetic on the environment index [[cleanrl/ppo_pettingzoo_ma_atari.py:211]()]. This allows monitoring whether the shared policy learns balanced competitive behavior.

Sources: [cleanrl/ppo_pettingzoo_ma_atari.py:210-215]()

---

## Usage and Configuration

### Basic Training Command

```bash
python cleanrl/ppo_pettingzoo_ma_atari.py \
    --env-id pong_v3 \
    --total-timesteps 20000000 \
    --num-envs 16 \
    --num-steps 128
```

### Key Hyperparameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--env-id` | `pong_v3` | PettingZoo Atari environment [[cleanrl/ppo_pettingzoo_ma_atari.py:40]()] |
| `--total-timesteps` | 20000000 | Total training steps [[cleanrl/ppo_pettingzoo_ma_atari.py:42]()] |
| `--num-envs` | 16 | Number of parallel agents (must be even) [[cleanrl/ppo_pettingzoo_ma_atari.py:46]()] |
| `--num-steps` | 128 | Steps per rollout [[cleanrl/ppo_pettingzoo_ma_atari.py:48]()] |
| `--learning-rate` | 2.5e-4 | Adam learning rate [[cleanrl/ppo_pettingzoo_ma_atari.py:44]()] |
| `--clip-coef` | 0.1 | PPO clipping coefficient [[cleanrl/ppo_pettingzoo_ma_atari.py:62]()] |
| `--update-epochs` | 4 | PPO update epochs per batch [[cleanrl/ppo_pettingzoo_ma_atari.py:58]()] |

Sources: [cleanrl/ppo_pettingzoo_ma_atari.py:19-78]()

---

## Testing

The CI/CD pipeline includes automated testing for PettingZoo environments. A dedicated test file `tests/test_pettingzoo_ma_atari.py` ensures the script runs with reduced parameters.

```python
def test_ppo():
    subprocess.run(
        "python cleanrl/ppo_pettingzoo_ma_atari.py --num-steps 32 --num-envs 6 --total-timesteps 256",
        shell=True,
        check=True,
    )
```

Sources: [tests/test_pettingzoo_ma_atari.py:1-10]()

---

## Implementation Differences from Single-agent PPO

| Aspect | Single-agent PPO (Atari) | Multi-agent PPO (PettingZoo) |
|--------|------------------|-----------------|
| **Input channels** | 4 (stacked frames) [[cleanrl/ppo_atari_envpool.py:127]()] | 6 (frames + agent indicator) [[cleanrl/ppo_pettingzoo_ma_atari.py:91]()] |
| **Environment API** | `envpool.make()` [[cleanrl/ppo_atari_envpool.py:185]()] | `pettingzoo.atari.{env_id}.parallel_env()` [[cleanrl/ppo_pettingzoo_ma_atari.py:150]()] |
| **Vectorization** | EnvPool C++ Vector [[cleanrl/ppo_atari_envpool.py:185]()] | `ss.concat_vec_envs_v1()` [[cleanrl/ppo_pettingzoo_ma_atari.py:159]()] |
| **Logging** | Single episodic return [[cleanrl/ppo_atari_envpool.py:107]()] | Per-player episodic returns [[cleanrl/ppo_pettingzoo_ma_atari.py:212-215]()] |
| **Network input processing** | `x / 255.0` [[cleanrl/ppo_atari_envpool.py:141]()] | `x[:,:,:,[0,1,2,3]] / 255.0` [[cleanrl/ppo_pettingzoo_ma_atari.py:106]()] |

Sources: [cleanrl/ppo_pettingzoo_ma_atari.py:87-117](), [cleanrl/ppo_atari_envpool.py:123-149]()

---

## Algorithm Details

### Shared Policy Architecture

The implementation uses a **shared policy network** [[cleanrl/ppo_pettingzoo_ma_atari.py:87]()] where both players are controlled by the same neural network parameters. The agent indicator channels allow the network to condition its outputs on player identity, enabling it to learn asymmetric strategies when appropriate.

### GAE Computation

Generalized Advantage Estimation (GAE) is computed using the same discount factor (`gamma=0.99`) [[cleanrl/ppo_pettingzoo_ma_atari.py:52]()] and GAE lambda (`gae_lambda=0.95`) [[cleanrl/ppo_pettingzoo_ma_atari.py:54]()] as standard PPO. The advantages are calculated independently for each agent's experience in the vectorized buffer.

### Loss Functions

The loss function combines three terms [[cleanrl/ppo_pettingzoo_ma_atari.py:264-285]()]:
- **Policy loss**: Clipped surrogate objective [[cleanrl/ppo_pettingzoo_ma_atari.py:267]()]
- **Value loss**: MSE between predicted and actual returns [[cleanrl/ppo_pettingzoo_ma_atari.py:281]()]
- **Entropy loss**: Encourages exploration [[cleanrl/ppo_pettingzoo_ma_atari.py:277]()]

Sources: [cleanrl/ppo_pettingzoo_ma_atari.py:19-78](), [cleanrl/ppo_pettingzoo_ma_atari.py:264-285]()

---

# Page: Isaac Gym Integration

# Isaac Gym Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanrl/ppo_atari_envpool.py](cleanrl/ppo_atari_envpool.py)
- [cleanrl/ppo_continuous_action_isaacgym/isaacgym/pyproject.toml](cleanrl/ppo_continuous_action_isaacgym/isaacgym/pyproject.toml)
- [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py](cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py)
- [cleanrl/ppo_pettingzoo_ma_atari.py](cleanrl/ppo_pettingzoo_ma_atari.py)
- [cleanrl/ppo_rnd_envpool.py](cleanrl/ppo_rnd_envpool.py)
- [docs/rl-algorithms/ppo-isaacgymenvs.md](docs/rl-algorithms/ppo-isaacgymenvs.md)

</details>



## Purpose and Scope

This document covers CleanRL's integration with NVIDIA Isaac Gym for GPU-accelerated physics simulation in reinforcement learning. Isaac Gym enables massively parallel environment execution (thousands of environments simultaneously) with all computation occurring on the GPU, making it suitable for robotics and continuous control tasks.

The implementation is specific to continuous action spaces using PPO. For discrete action environments, see [Atari Games](#5.2). For standard continuous control with MuJoCo, see [MuJoCo and Continuous Control](#5.3). For high-performance discrete action environments, see [EnvPool Integration](#6).

**Sources:** [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:1-394]()

---

## Architecture Overview

Isaac Gym differs fundamentally from traditional RL environments by keeping all data on the GPU and simulating thousands of environments in parallel using GPU physics computation.

```mermaid
graph TB
    subgraph "Isaac Gym Environment Creation"
        IG_MAKE["isaacgymenvs.make()"]
        IG_CONFIG["Configuration<br/>━━━━━━━━<br/>task='Ant'<br/>num_envs=4096<br/>sim_device='cuda:0'<br/>rl_device='cuda:0'"]
        
        IG_ENV["IsaacGym Environment<br/>━━━━━━━━<br/>GPU Physics Simulation<br/>Tensor-based I/O"]
    end
    
    subgraph "CleanRL Wrappers"
        EXTRACT["ExtractObsWrapper<br/>━━━━━━━━<br/>obs = obs['obs']"]
        
        RECORD["RecordEpisodeStatisticsTorch<br/>━━━━━━━━<br/>Tracks returns/lengths<br/>on GPU tensors"]
    end
    
    subgraph "Agent Network"
        AGENT["Agent(nn.Module)<br/>━━━━━━━━<br/>actor_mean: 256→256→action_dim<br/>actor_logstd: learnable<br/>critic: 256→256→1"]
    end
    
    subgraph "Training Loop"
        ROLLOUT["Rollout Collection<br/>━━━━━━━━<br/>num_steps × num_envs<br/>All on GPU"]
        
        UPDATE["PPO Update<br/>━━━━━━━━<br/>Multiple epochs<br/>Mini-batches on GPU"]
    end
    
    IG_CONFIG --> IG_MAKE
    IG_MAKE --> IG_ENV
    IG_ENV --> EXTRACT
    EXTRACT --> RECORD
    RECORD --> AGENT
    AGENT --> ROLLOUT
    ROLLOUT --> UPDATE
    UPDATE --> AGENT
```

**Sources:** [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:225-250](), [docs/rl-algorithms/ppo-isaacgymenvs.md:38-42]()

---

## Environment Setup and Configuration

### Isaac Gym Environment Creation

The `isaacgymenvs.make()` function creates GPU-accelerated environments with specific device configurations:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `task` | `"Ant"` | Environment task name |
| `num_envs` | `4096` | Number of parallel environments |
| `sim_device` | `"cuda:0"` | Device for physics simulation |
| `rl_device` | `"cuda:0"` | Device for RL computations |
| `graphics_device_id` | `0` | GPU ID for rendering |
| `headless` | `False` | Whether to render graphics |
| `multi_gpu` | `False` | Multi-GPU support (not used in CleanRL) |
| `virtual_screen_capture` | `args.capture_video` | Enable video recording |
| `force_render` | `False` | Force rendering every step |

**Sources:** [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:225-236]()

### Wrapper Architecture

```mermaid
graph LR
    subgraph "Wrapper Stack"
        RAW["Raw Isaac Gym Env<br/>━━━━━━━━<br/>obs: dict with 'obs' key<br/>reward/done: GPU tensors"]
        
        EXT["ExtractObsWrapper<br/>━━━━━━━━<br/>Extracts obs['obs']"]
        
        REC["RecordEpisodeStatisticsTorch<br/>━━━━━━━━<br/>episode_returns<br/>episode_lengths<br/>GPU torch.Tensor"]
        
        FINAL["Final Environment<br/>━━━━━━━━<br/>obs: GPU tensor<br/>Tracked statistics"]
    end
    
    RAW --> EXT
    EXT --> REC
    REC --> FINAL
```

#### ExtractObsWrapper

Simplifies the observation space by extracting the `"obs"` key from Isaac Gym's dictionary observations:

**Sources:** [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:187-189]()

#### RecordEpisodeStatisticsTorch

Unlike standard gym wrappers that use NumPy arrays, this wrapper maintains all statistics as GPU tensors to avoid CPU-GPU transfer overhead:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `episode_returns` | `torch.Tensor` | Cumulative rewards per environment |
| `episode_lengths` | `torch.Tensor` | Step counts per environment |
| `returned_episode_returns` | `torch.Tensor` | Returns at episode termination |
| `returned_episode_lengths` | `torch.Tensor` | Lengths at episode termination |

**Sources:** [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:115-146]()

---

## Key Differences from Standard PPO

### GPU-Native Data Flow

All observations, actions, rewards, and intermediate computations remain on the GPU throughout training:

```mermaid
sequenceDiagram
    participant Env as "Isaac Gym<br/>(GPU)"
    participant Storage as "Rollout Storage<br/>(GPU Tensors)"
    participant Agent as "Agent Network<br/>(GPU)"
    participant Optimizer as "Adam Optimizer"
    
    Note over Env,Optimizer: No CPU-GPU transfers during rollout
    
    loop For num_steps
        Agent->>Env: action (GPU tensor)
        Env->>Storage: obs, reward, done (GPU tensors)
    end
    
    Note over Storage,Agent: All PPO updates on GPU
    
    loop For update_epochs
        Storage->>Agent: minibatch (GPU)
        Agent->>Agent: forward pass
        Agent->>Agent: compute losses
        Agent->>Optimizer: gradients
        Optimizer->>Agent: update parameters
    end
```

**Sources:** [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:255-261](), [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:277-290]()

### Configuration Differences

Isaac Gym environments use different hyperparameters compared to standard MuJoCo PPO, primarily derived from [rl-games](https://github.com/Denys88/rl_games) configurations:

| Hyperparameter | Isaac Gym | Standard PPO | Rationale |
|----------------|-----------|--------------|-----------|
| `num_envs` | `4096` | `1-8` | GPU can simulate thousands simultaneously |
| `num_steps` | `16` | `2048` | Shorter rollouts due to massive parallelization |
| `learning_rate` | `0.0026` | `3e-4` | Tuned for large batch sizes |
| `num_minibatches` | `2` | `32` | Fewer minibatches for large batches |
| `update_epochs` | `4` | `10` | Fewer epochs per update |
| `vf_coef` | `2.0` | `0.5` | Higher value function coefficient |
| `clip_vloss` | `False` | `True` | No value clipping |
| `anneal_lr` | `False` | `True` | No learning rate annealing |
| `ent_coef` | `0.0` | `0.0` | No entropy bonus |

The effective batch size is `num_envs * num_steps = 65,536`, much larger than typical PPO implementations.

**Sources:** [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:67-112](), [docs/rl-algorithms/ppo-isaacgymenvs.md:122-132]()

---

## Network Architecture

### Agent Structure

The agent uses separate actor and critic networks with hidden layers using Tanh activations:

```mermaid
graph TB
    subgraph "Actor Network"
        A_IN["Input:<br/>observation_dim"]
        A_L1["Linear(obs_dim, 256)<br/>+ Tanh"]
        A_L2["Linear(256, 256)<br/>+ Tanh"]
        A_MEAN["Linear(256, action_dim)<br/>actor_mean"]
        A_LOGSTD["actor_logstd<br/>nn.Parameter<br/>(1, action_dim)"]
        
        A_DIST["Normal Distribution<br/>mean=actor_mean<br/>std=exp(actor_logstd)"]
    end
    
    subgraph "Critic Network"
        C_IN["Input:<br/>observation_dim"]
        C_L1["Linear(obs_dim, 256)<br/>+ Tanh"]
        C_L2["Linear(256, 256)<br/>+ Tanh"]
        C_OUT["Linear(256, 1)<br/>Value estimate"]
    end
    
    A_IN --> A_L1 --> A_L2 --> A_MEAN
    A_LOGSTD --> A_DIST
    A_MEAN --> A_DIST
    
    C_IN --> C_L1 --> C_L2 --> C_OUT
```

**Implementation Details:**

- **Orthogonal initialization** with `std=sqrt(2)` for hidden layers [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:159-169]()
- **Actor mean** initialized with `std=0.01` for conservative initial policy [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:170]()
- **Actor log std** is a learnable parameter initialized to zero [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:172]()
- **Critic** uses `std=1.0` for output layer initialization [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:163]()
- **Activation function:** Tanh (instead of ReLU used in Atari PPO) [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:160]()

**Sources:** [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:155-184]()

### Layer Initialization

The `layer_init` function ensures proper weight initialization using orthogonal weights:

```python
def layer_init(layer, std=np.sqrt(2), bias_const=0.0):
    torch.nn.init.orthogonal_(layer.weight, std)
    torch.nn.init.constant_(layer.bias, bias_const)
    return layer
```

**Sources:** [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:149-152]()

---

## Training Loop Implementation

### Data Storage

All rollout data is preallocated on the GPU device to avoid repeated allocations:

| Tensor | Shape | Type |
|--------|-------|------|
| `obs` | `(num_steps, num_envs, *obs_shape)` | `torch.float` |
| `actions` | `(num_steps, num_envs, *action_shape)` | `torch.float` |
| `logprobs` | `(num_steps, num_envs)` | `torch.float` |
| `rewards` | `(num_steps, num_envs)` | `torch.float` |
| `dones` | `(num_steps, num_envs)` | `torch.float` |
| `values` | `(num_steps, num_envs)` | `torch.float` |

**Sources:** [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:255-262]()

### Rollout Collection Flow

```mermaid
graph TB
    subgraph "Rollout Phase"
        START["Start: next_obs (GPU)"]
        
        STEP1["For step in num_steps"]
        
        ACTION["agent.get_action_and_value()<br/>━━━━━━━━<br/>action ~ Normal(mean, std)<br/>logprob, entropy, value"]
        
        ENV_STEP["envs.step(action)<br/>━━━━━━━━<br/>Returns GPU tensors:<br/>next_obs, reward, done, info"]
        
        STORE["Store in GPU tensors:<br/>━━━━━━━━<br/>obs[step] = next_obs<br/>rewards[step] = reward<br/>dones[step] = done<br/>values[step] = value"]
        
        NEXT["next_obs = new observation"]
    end
    
    START --> STEP1
    STEP1 --> ACTION
    ACTION --> ENV_STEP
    ENV_STEP --> STORE
    NEXT --> STEP1
```

**Sources:** [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:277-302]()

### Advantage Computation

GAE (Generalized Advantage Estimation) is computed entirely on the GPU. The implementation uses a reverse loop to compute advantages and returns:

**Sources:** [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:304-318]()

### PPO Update Phase

The update phase flattens the collected rollouts and performs gradient updates using `Adam` optimizer:

1. **Flattening**: The tensors are reshaped from `(num_steps, num_envs)` to `(batch_size)`. [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:328-333]()
2. **Minibatching**: The batch is split into `num_minibatches` for stochastic gradient descent. [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:339-340]()
3. **Loss Calculation**: Includes policy loss with clipping, unclipped value loss (by default), and entropy bonus. [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:348-372]()
4. **Gradient Clipping**: Uses `nn.utils.clip_grad_norm_` with `max_grad_norm`. [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:376]()

**Sources:** [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:328-379]()

---

## Performance Characteristics

### Throughput Analysis

Isaac Gym achieves high sample efficiency through GPU parallelization:

| Metric | Value | Explanation |
|--------|-------|-------------|
| Parallel environments | 4,096 | Simulated simultaneously on GPU |
| Steps per rollout | 16 | Short rollouts due to massive parallelization |
| Samples per iteration | 65,536 | `num_envs × num_steps` |
| Expected Timesteps | 30M+ | Standard training length for robotics |

**Sources:** [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:69-76](), [docs/rl-algorithms/ppo-isaacgymenvs.md:126-129]()

### Installation Requirements

Isaac Gym requires a specific installation procedure as it is not a standard PyPI package:
- Download `IsaacGym_Preview_4_Package.tar.gz` from NVIDIA.
- Extract and move the `python` folder content to the local `isaacgym` directory.
- Use `poetry install --with isaacgym` or `pip install -e .` in the isaacgym folder.

**Sources:** [docs/rl-algorithms/ppo-isaacgymenvs.md:59-80](), [cleanrl/ppo_continuous_action_isaacgym/isaacgym/pyproject.toml:1-27]()

---

## Usage and Configuration

### Basic Usage

```bash
# Run with default Ant task
uv run python cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py --env-id Ant
```

**Sources:** [docs/rl-algorithms/ppo-isaacgymenvs.md:78-79]()

### Arguments Configuration

The `Args` dataclass defines all configurable parameters, including a `reward_scaler` which is often used in Isaac Gym tasks to stabilize training.

**Sources:** [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:47-112]()

### Supported Tasks

Isaac Gym provides various robotics tasks. The CleanRL implementation works with most but has known issues or needs tuning for:
- AnymalTerrain
- FrankaCabinet
- ShadowHandOpenAI_FF
- ShadowHandOpenAI_LSTM
- Trifinger
- Ingenuity Quadcopter

**Sources:** [docs/rl-algorithms/ppo-isaacgymenvs.md:46-54]()

### Video Recording Configuration

Video recording is handled via `gym.wrappers.RecordVideo` and requires Isaac Gym to be configured with `virtual_screen_capture=True`. CleanRL allows setting the frequency of video capture via `record_video_step_frequency`.

**Sources:** [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:103-104](), [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py:237-245]()

---

## Troubleshooting and Limitations

### Common Issues

1. **Python Version Compatibility**: Isaac Gym officially supports Python 3.7 and 3.8.
2. **Shared Libraries**: Errors like `libpython3.8.so.1.0: cannot open shared object file` require installing development headers (e.g., `libpython3.8-dev`).
3. **GPU Requirements**: NVIDIA 30xx series GPUs require specific CUDA 11.3 wheels.

**Sources:** [docs/rl-algorithms/ppo-isaacgymenvs.md:61-77](), [docs/rl-algorithms/ppo-isaacgymenvs.md:87-110]()

### Limitations

- **Deprecation Warning**: The Isaac Gym implementation in CleanRL is temporarily deprecated; users are encouraged to check out version `v1.0.0` for the most stable experience.
- **Continuous actions only** - The `ppo_continuous_action_isaacgym.py` implementation is specialized for `Box` action spaces.

**Sources:** [docs/rl-algorithms/ppo-isaacgymenvs.md:27-36]()

---

# Page: EnvPool Integration

# EnvPool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanrl/ppo_atari_envpool.py](cleanrl/ppo_atari_envpool.py)
- [cleanrl/ppo_atari_envpool_xla_jax_scan.py](cleanrl/ppo_atari_envpool_xla_jax_scan.py)
- [cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py](cleanrl/ppo_continuous_action_isaacgym/ppo_continuous_action_isaacgym.py)
- [cleanrl/ppo_pettingzoo_ma_atari.py](cleanrl/ppo_pettingzoo_ma_atari.py)
- [cleanrl/ppo_rnd_envpool.py](cleanrl/ppo_rnd_envpool.py)
- [cleanrl_utils/evals/dqn_eval.py](cleanrl_utils/evals/dqn_eval.py)
- [cleanrl_utils/evals/dqn_jax_eval.py](cleanrl_utils/evals/dqn_jax_eval.py)
- [docs/rl-algorithms/ppo/ppo_atari_envpool_xla_jax_scan/compare-time.png](docs/rl-algorithms/ppo/ppo_atari_envpool_xla_jax_scan/compare-time.png)
- [docs/rl-algorithms/ppo/ppo_atari_envpool_xla_jax_scan/compare.png](docs/rl-algorithms/ppo/ppo_atari_envpool_xla_jax_scan/compare.png)
- [tests/test_envpool.py](tests/test_envpool.py)
- [tests/test_jax_compute_gae.py](tests/test_jax_compute_gae.py)

</details>



## Purpose and Scope

This document provides technical details on CleanRL's integration with **EnvPool**, a high-performance environment execution engine. EnvPool dramatically accelerates reinforcement learning training by implementing environments in C++ and providing efficient vectorization. This page covers creating and using EnvPool environments, performance benefits, and specifics on both PyTorch and JAX implementations.

For information about other environment types supported by CleanRL, see [Environment Integrations](#5).

## Overview of EnvPool

EnvPool is a high-throughput, concurrent reinforcement learning environment execution engine developed by Garena AI Lab. It implements popular environments like Atari in C++ with optimized parallelism and a unified Python interface, allowing for significantly faster sampling compared to traditional Python-based environments.

### System Architecture

The following diagram bridges the high-level EnvPool architecture with specific CleanRL code entities.

**Diagram: EnvPool to Code Entity Mapping**
```mermaid
graph TD
    subgraph "EnvPool C++ Core"
        A["C++ Threaded Workers"] --> B["Batched Interface"]
    end
    
    subgraph "CleanRL Environment Logic"
        C["envpool.make()"] -- "Instantiates" --> B
        D["RecordEpisodeStatistics"] -- "Wraps" --> C
        E["make_env()"] -- "Factory for" --> C
    end

    subgraph "Execution Flow"
        F["ppo_atari_envpool.py"] -- "Calls" --> E
        G["ppo_atari_envpool_xla_jax_scan.py"] -- "Calls" --> E
        H["Agent.get_action_and_value()"] -- "Predicts for" --> C
    end

    subgraph "JAX XLA Interface"
        I["envs.xla()"] -- "Provides" --> J["step_env"]
        J -- "Compiled into" --> K["jax.lax.scan"]
    end
```
Sources: [cleanrl/ppo_atari_envpool.py:185-196](), [cleanrl/ppo_atari_envpool_xla_jax_scan.py:99-115](), [cleanrl/ppo_atari_envpool_xla_jax_scan.py:235-252]()

EnvPool provides significant performance advantages over standard Gym environments and even other vectorized implementations:

| Environment | Standard Gym | gym.vector | EnvPool | Speedup |
|-------------|--------------|------------|---------|---------|
| Atari       | 50-100 SPS   | 200-400 SPS| 2000-5000 SPS | 10-20x |
| Classic Control | 1000 SPS | 3000 SPS   | 20000+ SPS | 7-10x |

## Implementation Details

### Creating EnvPool Environments

The core function for creating EnvPool environments in CleanRL is the `make_env` function (or direct `envpool.make` calls in PyTorch scripts).

**Diagram: Environment Data Flow**
```mermaid
flowchart LR
    subgraph "Initialization"
        A["Args.env_id"] --> B["envpool.make"]
        C["Args.num_envs"] --> B
        D["Args.seed"] --> B
    end
    
    subgraph "Wrapping"
        B --> E["RecordEpisodeStatistics"]
        E --> F["envs.single_action_space"]
        E --> G["envs.single_observation_space"]
    end
    
    subgraph "Training Loop"
        F --> H["Agent Class"]
        G --> H
        H -- "actions" --> B
        B -- "obs, rewards, dones, infos" --> E
    end
```
Sources: [cleanrl/ppo_atari_envpool.py:185-197](), [cleanrl/ppo_atari_envpool_xla_jax_scan.py:99-115]()

EnvPool is initialized with parameters specific to the environment type:
- `env_type`: Set to `"gym"` for Gym-compatible interface [cleanrl/ppo_atari_envpool.py:187]().
- `num_envs`: Number of parallel environments [cleanrl/ppo_atari_envpool.py:188]().
- `episodic_life`: Set to `True` for Atari to treat each life as an episode [cleanrl/ppo_atari_envpool.py:189]().
- `reward_clip`: Set to `True` to clip rewards to [-1, 1] [cleanrl/ppo_atari_envpool.py:190]().

### JAX-specific Integration

CleanRL's JAX implementations utilize EnvPool's XLA interface for even faster environment stepping by eliminating Python call overhead. The integration uses `jax.lax.scan` to fold the environment stepping into the compiled XLA graph.

**Data Structures for XLA Integration:**
- `AgentParams`: A dataclass holding `network_params`, `actor_params`, and `critic_params` [cleanrl/ppo_atari_envpool_xla_jax_scan.py:171-174]().
- `Storage`: A JAX-compatible dataclass for rollouts including `obs`, `actions`, `logprobs`, `dones`, `values`, `advantages`, `returns`, and `rewards` [cleanrl/ppo_atari_envpool_xla_jax_scan.py:178-186]().
- `EpisodeStatistics`: Tracks `episode_returns` and `episode_lengths` across steps within the XLA scan [cleanrl/ppo_atari_envpool_xla_jax_scan.py:190-194]().

Sources: [cleanrl/ppo_atari_envpool_xla_jax_scan.py:170-196]()

## Advanced Features

### JAX Scan Optimization

The `ppo_atari_envpool_xla_jax_scan.py` implementation uses JAX's scan operation to optimize the training loop. This allows the entire rollout loop to be JIT-compiled as a single operation.

**GAE Computation via Scan:**
CleanRL implements GAE using `jax.lax.scan` in reverse to compute advantages efficiently.
```python
def compute_gae_once(carry, inp, gamma, gae_lambda):
    advantages = carry
    nextdone, nextvalues, curvalues, reward = inp
    nextnonterminal = 1.0 - nextdone
    delta = reward + gamma * nextvalues * nextnonterminal - curvalues
    advantages = delta + gamma * gae_lambda * nextnonterminal * advantages
    return advantages, advantages
```
Sources: [tests/test_jax_compute_gae.py:20-27](), [cleanrl/ppo_atari_envpool_xla_jax_scan.py:330-352]()

### Performance Considerations

When running EnvPool-based algorithms, specific configurations are required to handle memory and determinism:

1.  **Memory Management**: To prevent JAX from pre-allocating all GPU memory, CleanRL sets `XLA_PYTHON_CLIENT_MEM_FRACTION` [cleanrl/ppo_atari_envpool_xla_jax_scan.py:23]().
2.  **Determinism**: Specific XLA flags are set for deterministic reductions [cleanrl/ppo_atari_envpool_xla_jax_scan.py:25-26]().
3.  **Speedups**:
    *   `ppo_atari_envpool.py` (PyTorch) provides a baseline speedup via C++ vectorization.
    *   `ppo_atari_envpool_xla_jax_scan.py` (JAX) provides maximum throughput by running the environment and policy updates inside the same XLA device context.

Sources: [cleanrl/ppo_atari_envpool_xla_jax_scan.py:22-26](), [tests/test_envpool.py:4-41]()

## Testing

CleanRL includes automated tests to verify EnvPool integrations:
- `test_ppo_atari_envpool`: Verifies the PyTorch Atari implementation [tests/test_envpool.py:4-9]().
- `test_ppo_rnd_envpool`: Verifies Random Network Distillation with EnvPool [tests/test_envpool.py:12-17]().
- `test_ppo_atari_envpool_xla_jax_scan`: Verifies the high-performance JAX implementation [tests/test_envpool.py:28-33]().

Sources: [tests/test_envpool.py:1-42]()

---

# Page: Benchmarking and Evaluation

# Benchmarking and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/issue_template.md](.github/issue_template.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/utils_test.yaml](.github/workflows/utils_test.yaml)
- [benchmark/ppg.sh](benchmark/ppg.sh)
- [cleanrl_utils/benchmark.py](cleanrl_utils/benchmark.py)
- [docs/get-started/benchmark-utility.md](docs/get-started/benchmark-utility.md)

</details>



This page describes CleanRL's infrastructure for benchmarking algorithms, tracking experiments, and evaluating performance. It covers the benchmark orchestration system, experiment tracking integrations, and how results are published to public dashboards.

For information about running individual training scripts, see [Basic Usage](#2.2). For hyperparameter optimization with Optuna, see [Hyperparameter Tuning with Optuna](#7.3). For model evaluation using pre-trained weights, see [Model Zoo and HuggingFace Integration](#2.3).

---

## Benchmarking Philosophy

CleanRL's benchmarking system is designed around **reproducibility**, **transparency**, and **statistical rigor**. All benchmarks:

- Run with **multiple random seeds** (typically 3-10) to capture variance.
- Log to **public tracking services** (Weights & Biases) for full transparency.
- Use **standardized hyperparameters** specified in benchmark scripts.
- Support **distributed execution** via SLURM or AWS Batch for scaling.
- Integrate with **OpenRL Benchmark** (benchmark.cleanrl.dev) for comparison.

The system separates concerns into three layers:

1. **Algorithm implementations**: Single-file scripts (e.g., `cleanrl/ppo.py`).
2. **Benchmark orchestration**: Shell scripts in `benchmark/*.sh` and the `cleanrl_utils.benchmark` module.
3. **Results aggregation**: OpenRL Benchmark dashboards and W&B reports.

**Sources:** [.github/pull_request_template.md:22-32](), [cleanrl_utils/benchmark.py:13-37](), [docs/get-started/benchmark-utility.md:1-5]()

---

## Benchmark Orchestration System

### System Architecture

```mermaid
graph TB
    subgraph "Benchmark Definition"
        SHELL["Benchmark Shell Script<br/>━━━━━━━━<br/>benchmark/ppg.sh<br/>benchmark/ppo.sh"]
        CONFIG["Configuration<br/>━━━━━━━━<br/>--env-ids<br/>--num-seeds<br/>--command"]
    end
    
    subgraph "Orchestration Layer"
        BENCHMARK_MODULE["cleanrl_utils.benchmark<br/>━━━━━━━━<br/>Python module"]
        WORKER_POOL["Worker Pool<br/>━━━━━━━━<br/>concurrent.futures.ThreadPoolExecutor<br/>--workers N"]
    end
    
    subgraph "Execution Backends"
        LOCAL["Local Execution<br/>━━━━━━━━<br/>subprocess.Popen"]
        SLURM["SLURM Cluster<br/>━━━━━━━━<br/>sbatch --parsable<br/>--slurm-template-path"]
    end
    
    subgraph "Individual Runs"
        ALGO1["cleanrl/ppo.py<br/>--seed 1<br/>--env-id CartPole-v1"]
        ALGO2["cleanrl/ppo.py<br/>--seed 2<br/>--env-id CartPole-v1"]
    end
    
    subgraph "Tracking & Storage"
        WANDB["W&B Logging<br/>━━━━━━━━<br/>--track flag<br/>autotag()"]
        TB["TensorBoard<br/>━━━━━━━━<br/>SummaryWriter<br/>local runs/"]
    end
    
    SHELL --> CONFIG
    CONFIG --> BENCHMARK_MODULE
    BENCHMARK_MODULE --> WORKER_POOL
    
    WORKER_POOL --> LOCAL
    WORKER_POOL --> SLURM
    
    LOCAL --> ALGO1 & ALGO2
    SLURM --> ALGO1 & ALGO2
    
    ALGO1 & ALGO2 --> WANDB
    ALGO1 & ALGO2 --> TB
```

**Diagram: Benchmark Orchestration Flow**

The benchmark system uses a three-tier architecture where shell scripts define parameters, the `cleanrl_utils.benchmark` module expands these into individual commands, and the `ThreadPoolExecutor` or SLURM backend handles execution.

**Sources:** [cleanrl_utils/benchmark.py:110-116](), [cleanrl_utils/benchmark.py:150-152](), [docs/get-started/benchmark-utility.md:62-74]()

---

### Benchmark Script Structure

Benchmark scripts in the `benchmark/` directory follow a consistent pattern:

| Script Component | Purpose | Example |
|-----------------|---------|---------|
| **Dependency Installation** | Install optional extras | `uv pip install ".[procgen]"` |
| **Environment IDs** | List of test environments | `--env-ids starpilot bossfight` |
| **Command Template** | Algorithm script with flags | `uv run python cleanrl/ppo.py --track` |
| **Seed Count** | Number of random seeds | `--num-seeds 3` |
| **Parallelism** | Concurrent worker count | `--workers 1` |
| **SLURM Config** | Cluster resource requests | `--slurm-gpus-per-task 1` |

**Sources:** [benchmark/ppg.sh:3-8](), [docs/get-started/benchmark-utility.md:55-60]()

---

## Experiment Tracking Integration

### Dual Tracking System

CleanRL supports both local and cloud-based experiment tracking. The standard implementation uses a `SummaryWriter` for TensorBoard and optionally initializes `wandb` when `--track` is provided.

| Tracking System | Trigger | Storage Location | Use Case |
|----------------|---------|------------------|----------|
| **TensorBoard** | Always enabled | `runs/{run_name}/` | Local visualization, debugging |
| **Weights & Biases** | `--track` flag | W&B cloud servers | Collaboration, public benchmarks |
| **Video Capture** | `--capture-video` flag | `videos/{run_name}/` | Gameplay visualization |

**Sources:** [docs/get-started/benchmark-utility.md:79-82](), [.github/pull_request_template.md:25]()

---

### Standard Metrics Logged

All CleanRL algorithms log a consistent set of metrics to ensure comparability across different experiments.

| Metric Category | Metric Name | Description |
|----------------|-------------|-------------|
| **Performance** | `charts/episodic_return` | Total reward per episode |
| **Throughput** | `charts/SPS` | Steps per second |
| **Diagnostic** | `losses/explained_variance` | Value function fit quality |
| | `losses/approx_kl` | KL divergence approximation |

**Sources:** [.github/pull_request_template.md:19](), [docs/get-started/benchmark-utility.md:90]()

---

## Distributed Execution

### SLURM Cluster Integration

The `cleanrl_utils.benchmark` module automates job submission to SLURM clusters by populating a template file (e.g., `benchmark/cleanrl_1gpu.slurm_template`).

```mermaid
graph LR
    subgraph "cleanrl_utils.benchmark"
        ARGS["Args class<br/>━━━━━━━━<br/>slurm_ntasks<br/>slurm_nodes<br/>slurm_gpus_per_task"]
        PARSE["Template Parser<br/>━━━━━━━━<br/>replaces {{array}}<br/>replaces {{command}}"]
    end
    
    subgraph "Output"
        SLURM_FILE["slurm/*.slurm<br/>━━━━━━━━<br/>Generated job script"]
        SBATCH["sbatch command"]
    end
    
    ARGS --> PARSE
    PARSE --> SLURM_FILE
    SLURM_FILE --> SBATCH
```

**Diagram: SLURM Job Generation**

**Sources:** [cleanrl_utils/benchmark.py:121-148](), [docs/get-started/benchmark-utility.md:103-122]()

---

## Reproducibility and Validation

### Seeding and Auto-tagging

To ensure results can be traced back to specific code versions, the benchmark utility includes an `autotag()` function.

- **Git Integration**: It automatically retrieves the current git tag or commit hash using `git describe` or `git rev-parse`.
- **PR Tracking**: It attempts to query the GitHub API to associate the run with a specific Pull Request number.
- **W&B Tags**: These identifiers are injected into the `WANDB_TAGS` environment variable.

**Sources:** [cleanrl_utils/benchmark.py:54-87](), [cleanrl_utils/benchmark.py:92-99]()

### CI/CD Testing

The project maintains a rigorous testing suite via GitHub Actions to prevent regressions.

- **Environment Matrix**: Tests are run across Python 3.8, 3.9, and 3.10.
- **Scope**: Includes tests for `classic_control`, `atari`, `procgen`, `mujoco`, `envpool`, and `pettingzoo`.
- **Utility Tests**: Specifically validates the tuner and core utilities.

**Sources:** [.github/workflows/tests.yaml:9-13](), [.github/workflows/tests.yaml:41-44](), [.github/workflows/utils_test.yaml:1-33]()

---

## Child Pages

For detailed instructions on specific evaluation topics, refer to the following pages:

*   **[Running Benchmarks](#7.1)**: How to use `benchmark/*.sh` and the benchmark module for multi-seed runs.
*   **[Experiment Tracking](#7.2)**: Detailed setup for TensorBoard, W&B, and the `SummaryWriter` pattern.
*   **[Hyperparameter Tuning with Optuna](#7.3)**: Using the `Tuner` class for automated hyperparameter search.

**Sources:** [cleanrl_utils/tuner.py](), [docs/get-started/benchmark-utility.md:1-100]()

---

# Page: Running Benchmarks

# Running Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/issue_template.md](.github/issue_template.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/utils_test.yaml](.github/workflows/utils_test.yaml)
- [benchmark/ddpg.sh](benchmark/ddpg.sh)
- [benchmark/dqn.sh](benchmark/dqn.sh)
- [benchmark/ppg.sh](benchmark/ppg.sh)
- [benchmark/ppo.sh](benchmark/ppo.sh)
- [benchmark/rpo.sh](benchmark/rpo.sh)
- [benchmark/td3.sh](benchmark/td3.sh)
- [cleanrl_utils/benchmark.py](cleanrl_utils/benchmark.py)
- [docs/get-started/benchmark-utility.md](docs/get-started/benchmark-utility.md)
- [docs/rl-algorithms/ddpg.md](docs/rl-algorithms/ddpg.md)
- [docs/rl-algorithms/dqn.md](docs/rl-algorithms/dqn.md)
- [docs/rl-algorithms/rpo.md](docs/rl-algorithms/rpo.md)
- [docs/rl-algorithms/td3.md](docs/rl-algorithms/td3.md)

</details>



This page describes CleanRL's benchmarking infrastructure for evaluating RL algorithms across multiple environments, seeds, and hardware configurations. Benchmarking is essential for ensuring implementation quality by comparing results against reference implementations and for understanding algorithm performance characteristics.

For information about experiment tracking with W&B and TensorBoard during individual training runs, see [7.2](). For hyperparameter optimization using Optuna, see [7.3]().

---

## Overview

CleanRL provides shell scripts in `benchmark/` for systematically evaluating algorithms across multiple environments and random seeds. These scripts use the `cleanrl_utils.benchmark` module to orchestrate parallel experiment execution, optionally leveraging SLURM clusters for large-scale benchmarking.

**Key Features:**

- **Multi-environment testing**: Run the same algorithm across multiple environments in parallel.
- **Multi-seed evaluation**: Execute multiple random seeds per environment for statistical reliability.
- **Local and cloud execution**: Support for both local machines and SLURM-managed clusters.
- **Automated tracking**: Integration with Weights & Biases for result aggregation.
- **Auto-tagging**: Automatic tagging of runs with Git metadata and Pull Request numbers.

Sources: [`cleanrl_utils/benchmark.py:1-37`](), [`benchmark/ppo.sh:1-12`]()

---

## Benchmark Script Architecture

```mermaid
flowchart TB
    subgraph "Benchmark Shell Scripts"
        PPO_SH["benchmark/ppo.sh"]
        DQN_SH["benchmark/dqn.sh"]
        DDPG_SH["benchmark/ddpg.sh"]
        TD3_SH["benchmark/td3.sh"]
    end
    
    subgraph "cleanrl_utils.benchmark Module"
        BENCHMARK_MOD["python -m cleanrl_utils.benchmark"]
        ARGS["Args Dataclass<br/>env_ids: List[str]<br/>command: str<br/>num_seeds: int<br/>workers: int"]
        AUTOTAG["autotag() function"]
    end
    
    subgraph "Execution Modes"
        LOCAL["Local Execution<br/>ThreadPoolExecutor"]
        SLURM["SLURM Cluster<br/>sbatch submission"]
    end
    
    subgraph "Algorithm Scripts"
        ALGO1["cleanrl/ppo.py"]
        ALGO2["cleanrl/dqn_atari.py"]
        ALGO3["cleanrl/ddpg_continuous_action.py"]
    end
    
    subgraph "Result Collection"
        WANDB["Weights & Biases<br/>WANDB_TAGS"]
        TB["TensorBoard<br/>runs/ directory"]
    end
    
    PPO_SH --> BENCHMARK_MOD
    DQN_SH --> BENCHMARK_MOD
    DDPG_SH --> BENCHMARK_MOD
    TD3_SH --> BENCHMARK_MOD
    
    BENCHMARK_MOD --> ARGS
    BENCHMARK_MOD --> AUTOTAG
    ARGS --> LOCAL
    ARGS --> SLURM
    
    LOCAL --> ALGO1
    LOCAL --> ALGO2
    SLURM --> ALGO3
    
    ALGO1 --> WANDB
    ALGO1 --> TB
    ALGO2 --> WANDB
    ALGO3 --> WANDB
```

**Benchmark Script Workflow**

Sources: [`cleanrl_utils/benchmark.py:14-37`](), [`cleanrl_utils/benchmark.py:110-153`](), [`benchmark/ppo.sh:4-12`]()

---

## Benchmark Command Structure

All benchmark scripts follow a common pattern using the `cleanrl_utils.benchmark` module, which utilizes `tyro` for command-line parsing of the `Args` dataclass [`cleanrl_utils/benchmark.py:14-37`]().

```bash
python -m cleanrl_utils.benchmark \
    --env-ids <environment_list> \
    --command "<algorithm_command>" \
    --num-seeds <seed_count> \
    --workers <parallel_workers> \
    [--slurm-gpus-per-task <gpu_count>] \
    [--slurm-ntasks <task_count>] \
    [--slurm-total-cpus <cpu_count>] \
    [--slurm-template-path <template_file>]
```

### Core Parameters ([`cleanrl_utils/benchmark.py:14-26`]())

| Parameter | Type | Purpose |
|-----------|------|---------|
| `--env-ids` | `List[str]` | Environment IDs to benchmark (e.g., `CartPole-v1`, `BreakoutNoFrameskip-v4`). |
| `--command` | `str` | Base command template to execute, with algorithm flags. |
| `--num-seeds` | `int` | Number of random seeds per environment (default: 3). |
| `--workers` | `int` | Number of parallel worker processes. If 0, only prints commands. |
| `--auto-tag` | `bool` | Toggles git and PR tagging (default: True). |

### SLURM Parameters ([`cleanrl_utils/benchmark.py:27-36`]())

| Parameter | Type | Purpose |
|-----------|------|---------|
| `--slurm-gpus-per-task` | `int` | GPUs allocated per SLURM task. |
| `--slurm-ntasks` | `int` | Number of tasks in SLURM job. |
| `--slurm-total-cpus` | `int` | Total CPUs allocated to the job. |
| `--slurm-template-path` | `str` | Path to SLURM job template file (e.g., `benchmark/cleanrl_1gpu.slurm_template`). |

Sources: [`cleanrl_utils/benchmark.py:14-37`]()

---

## Implementation Details

### Auto-Tagging and Metadata
The `autotag()` function in `cleanrl_utils/benchmark.py` retrieves Git metadata to populate the `WANDB_TAGS` environment variable [`cleanrl_utils/benchmark.py:54-87`]():
1. It identifies the git tag via `git describe --tags` [`cleanrl_utils/benchmark.py:59`]().
2. If no tag exists, it generates one using the commit count and short hash (e.g., `no-tag-123-gabc123`) [`cleanrl_utils/benchmark.py:67`]().
3. It queries the GitHub API to find associated Pull Request numbers for the current commit hash [`cleanrl_utils/benchmark.py:76-83`]().

### Local Execution
When `args.workers > 0` and no SLURM template is provided, the module uses `concurrent.futures.ThreadPoolExecutor` to run experiments in parallel [`cleanrl_utils/benchmark.py:110-116`](). The `run_experiment` function uses `subprocess.Popen` to execute the generated commands [`cleanrl_utils/benchmark.py:39-52`]().

### SLURM Integration
If `args.slurm_template_path` is provided, the script generates a `.slurm` file in the `slurm/` directory [`cleanrl_utils/benchmark.py:121-149`](). It performs string replacement on placeholders within the template:
- `{{array}}`: Configures the SLURM job array (e.g., `0-8%9`) [`cleanrl_utils/benchmark.py:129`]().
- `{{env_ids}}` and `{{seeds}}`: Injects the lists of environments and seeds [`cleanrl_utils/benchmark.py:130-134`]().
- `{{cpus_per_gpu}}`: Calculated as `math.ceil(args.slurm_total_cpus / (args.slurm_gpus_per_task * args.slurm_ntasks))` [`cleanrl_utils/benchmark.py:138-140`]().

Sources: [`cleanrl_utils/benchmark.py:39-153`]()

---

## Running Benchmarks: Step-by-Step

### 1. Classic Control Benchmarks (PPO Example)

```bash
uv pip install .
OMP_NUM_THREADS=1 xvfb-run -a uv run python -m cleanrl_utils.benchmark \
    --env-ids CartPole-v1 Acrobot-v1 MountainCar-v0 \
    --command "uv run python cleanrl/ppo.py --no_cuda --track --capture_video" \
    --num-seeds 3 \
    --workers 9 \
    --slurm-gpus-per-task 1 \
    --slurm-ntasks 1 \
    --slurm-total-cpus 10 \
    --slurm-template-path benchmark/cleanrl_1gpu.slurm_template
```

Sources: [`benchmark/ppo.sh:3-12`]()

### 2. Continuous Control Benchmarks (DDPG Example)

```bash
uv pip install ".[mujoco]"
python -m cleanrl_utils.benchmark \
    --env-ids HalfCheetah-v4 Walker2d-v4 Hopper-v4 InvertedPendulum-v4 Humanoid-v4 Pusher-v4 \
    --command "uv run python cleanrl/ddpg_continuous_action.py --track" \
    --num-seeds 3 \
    --workers 18 \
    --slurm-gpus-per-task 1 \
    --slurm-ntasks 1 \
    --slurm-total-cpus 10 \
    --slurm-template-path benchmark/cleanrl_1gpu.slurm_template
```

Sources: [`benchmark/ddpg.sh:1-10`]()

---

## OpenRL Benchmark Integration

CleanRL integrates with the `openrlbenchmark` utility for performance analysis and "RLops". This is a requirement for performance-impacting changes in the contribution guide [`.github/pull_request_template.md:22-32`]().

**Workflow for Contributors:**
1. Obtain access to the `openrlbenchmark` W&B team [`.github/pull_request_template.md:24`]().
2. Submit experiments using `cleanrl_utils.benchmark` with the `--track` flag [`.github/pull_request_template.md:25`]().
3. Generate comparison tables and learning curves using `python -m openrlbenchmark.rlops` [`.github/pull_request_template.md:26-32`]().

### Example Plotting Command
CleanRL provides scripts like `benchmark/pqn_plot.sh` to visualize results:
```bash
python -m openrlbenchmark.rlops \
    --filters '?we=openrlbenchmark&wpn=cleanrl&ceik=env_id&cen=exp_name&metric=charts/episodic_return' \
    'pqn?tag=v1.0.0b1-12-g2b3635a' \
    --env-ids CartPole-v1 Acrobot-v1 MountainCar-v0 \
    --pc.ncols 3 \
    --output-filename benchmark/cleanrl/pqn
```

Sources: [`.github/pull_request_template.md:22-32`](), [`benchmark/ppo.sh:72`]()

---

## Summary of Benchmark Scripts

| Algorithm | Script | Implementation Variants Covered |
|-----------|--------|--------------------------------|
| **PPO** | `benchmark/ppo.sh` | Standard, Atari, LSTM, EnvPool, JAX, Multi-GPU, PettingZoo, IsaacGym [`benchmark/ppo.sh:1-131`]() |
| **DQN** | `benchmark/dqn.sh` | Classic Control, Atari, JAX variants [`benchmark/dqn.sh:1-29`]() |
| **DDPG** | `benchmark/ddpg.sh` | PyTorch and JAX variants [`benchmark/ddpg.sh:1-23`]() |
| **TD3** | `benchmark/td3.sh` | PyTorch and JAX variants [`benchmark/td3.sh:1-23`]() |
| **RPO** | `benchmark/rpo.sh` | Robust Policy Optimization variants |
| **PPG** | `benchmark/ppg.sh` | Phasic Policy Gradient variants |

Sources: [`benchmark/ppo.sh:1-146`](), [`benchmark/dqn.sh:1-29`](), [`benchmark/ddpg.sh:1-23`](), [`benchmark/td3.sh:1-23`]()

---

# Page: Experiment Tracking

# Experiment Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleanrl/ppo.py](cleanrl/ppo.py)
- [cleanrl/ppo_continuous_action.py](cleanrl/ppo_continuous_action.py)
- [cleanrl_utils/paper_plot.py](cleanrl_utils/paper_plot.py)
- [cleanrl_utils/plot.py](cleanrl_utils/plot.py)
- [docs/get-started/experiment-tracking.md](docs/get-started/experiment-tracking.md)

</details>



## Purpose and Scope

This document describes CleanRL's experiment tracking infrastructure, which provides both local and cloud-based monitoring of training metrics, hyperparameters, and agent behavior. CleanRL supports two tracking backends: TensorBoard for local visualization and Weights & Biases (W&B) for cloud-based experiment management.

All CleanRL algorithms include built-in experiment tracking with a consistent interface. TensorBoard tracking is always active, while W&B tracking is optional and activated via command-line flags.

**Sources:** [cleanrl/ppo.py:27-34](), [docs/get-started/experiment-tracking.md:1-9]()

---

## Tracking Architecture Overview

CleanRL uses a "SummaryWriter" pattern where metrics are collected during the training loop and dispatched to logging backends.

```mermaid
graph TB
    subgraph "Training Loop Space"
        TRAIN["Training Execution<br/>ppo.py / ppo_continuous_action.py"]
        METRICS["Metric Computation<br/>SPS, episodic_return, approx_kl"]
        HPARAMS["Hyperparameters<br/>Args dataclass"]
    end
    
    subgraph "Configuration Entities"
        ARGS["Args Dataclass"]
        TRACK_FLAG["--track flag"]
        VIDEO_FLAG["--capture_video flag"]
        WANDB_PROJECT["wandb_project_name"]
    end
    
    subgraph "Logging Entities"
        TB_WRITER["SummaryWriter<br/>torch.utils.tensorboard"]
        WANDB_INIT["wandb.init()"]
        RECORD_VIDEO["gym.wrappers.RecordVideo"]
    end
    
    subgraph "Storage Backends"
        TB_FILES["runs/{run_name}/<br/>tfevents files"]
        WANDB_CLOUD["W&B Cloud Storage"]
        VIDEO_FILES["videos/{run_name}/*.mp4"]
    end
    
    ARGS --> TRAIN
    TRACK_FLAG --> WANDB_INIT
    VIDEO_FLAG --> RECORD_VIDEO
    
    TRAIN --> METRICS
    TRAIN --> HPARAMS
    
    METRICS --> TB_WRITER
    HPARAMS --> TB_WRITER
    TB_WRITER --> TB_FILES
    
    TRACK_FLAG --> |"sync_tensorboard=True"| WANDB_INIT
    METRICS -.-> WANDB_CLOUD
    
    RECORD_VIDEO --> VIDEO_FILES
    VIDEO_FILES --> WANDB_CLOUD
```

**Experiment Tracking Flow:** Configuration flags control which tracking backends are activated. TensorBoard is always initialized via `SummaryWriter` [cleanrl/ppo.py:147](), while W&B requires the `--track` flag [cleanrl/ppo.py:135]().

**Sources:** [cleanrl/ppo.py:135-151](), [cleanrl/ppo_continuous_action.py:150-166]()

---

## Configuration Pattern

All CleanRL algorithms use a consistent `Args` dataclass pattern for experiment tracking configuration.

```mermaid
classDiagram
    class Args {
        +str exp_name
        +int seed
        +bool track
        +str wandb_project_name
        +str wandb_entity
        +bool capture_video
        +str env_id
    }
    
    class tyro_cli {
        <<function>>
        +cli(Args)
    }
    
    class wandb_init {
        +project: str
        +entity: str
        +sync_tensorboard: bool
        +config: dict
        +name: str
    }
    
    class SummaryWriter {
        +log_dir: str
        +add_scalar(tag, value, step)
        +add_text(tag, text)
    }
    
    tyro_cli ..> Args : "parses into"
    Args --> wandb_init : "if track=True"
    Args --> SummaryWriter : "always"
```

**Configuration Flow:** The `tyro.cli(Args)` function parses command-line arguments into the `Args` dataclass [cleanrl/ppo.py:130](). TensorBoard's `SummaryWriter` is always initialized [cleanrl/ppo.py:147](), while `wandb.init()` is called conditionally based on `args.track` [cleanrl/ppo.py:138]().

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--track` | bool | False | Enable W&B tracking [cleanrl/ppo.py:27]() |
| `--wandb-project-name` | str | "cleanRL" | W&B project name [cleanrl/ppo.py:29]() |
| `--wandb-entity` | str | None | W&B team/user name [cleanrl/ppo.py:31]() |
| `--capture-video` | bool | False | Record gameplay videos [cleanrl/ppo.py:33]() |
| `--exp-name` | str | filename | Experiment identifier [cleanrl/ppo.py:19]() |

**Sources:** [cleanrl/ppo.py:17-34](), [cleanrl/ppo_continuous_action.py:17-41]()

---

## TensorBoard Integration

### Initialization and File Organization

TensorBoard tracking is initialized immediately after argument parsing. The run name is generated using the environment ID, experiment name, seed, and a timestamp [cleanrl/ppo.py:134]().

**Run Name Generation:**
`run_name = f"{args.env_id}__{args.exp_name}__{args.seed}__{int(time.time())}"`

The `SummaryWriter` logs to `runs/{run_name}` [cleanrl/ppo.py:147]().

**Sources:** [cleanrl/ppo.py:134-147](), [cleanrl/ppo_continuous_action.py:149-162]()

### Hyperparameter Logging

Hyperparameters are logged as markdown tables to TensorBoard using `writer.add_text` [cleanrl/ppo.py:148-151](). This ensures every run's configuration is stored alongside its results.

**Sources:** [cleanrl/ppo.py:148-151](), [cleanrl/ppo_continuous_action.py:163-166]()

---

## Weights & Biases Integration

### Conditional Initialization

W&B is initialized only when `args.track` is True. CleanRL uses `sync_tensorboard=True` to automatically bridge TensorBoard logs to the W&B cloud dashboard [cleanrl/ppo.py:141]().

**W&B Initialization Parameters:**
- `project`: Taken from `args.wandb_project_name` [cleanrl/ppo.py:139]().
- `config`: Stores all hyperparameters from `vars(args)` [cleanrl/ppo.py:142]().
- `monitor_gym`: Automatically tracks environment stats [cleanrl/ppo.py:144]().
- `save_code`: Uploads the training script for exact reproduction [cleanrl/ppo.py:145]().

**Sources:** [cleanrl/ppo.py:135-146](), [docs/get-started/experiment-tracking.md:3-9]()

---

## Video Capture

Video capture is implemented using gymnasium's `RecordVideo` wrapper. To save compute and storage, it is typically applied only to the first environment (`idx == 0`) in a vectorized setup [cleanrl/ppo.py:83-85]().

**Implementation:**
- `env = gym.make(env_id, render_mode="rgb_array")` [cleanrl/ppo.py:84]()
- `env = gym.wrappers.RecordVideo(env, f"videos/{run_name}")` [cleanrl/ppo.py:85]()

When W&B is enabled, these videos are automatically detected and uploaded to the run dashboard [docs/get-started/experiment-tracking.md:3-4]().

**Sources:** [cleanrl/ppo.py:81-91](), [cleanrl/ppo_continuous_action.py:87-103]()

---

## Standard Metrics Reference

CleanRL algorithms log a standardized set of metrics to facilitate benchmarking and debugging.

### Training Performance and Environment Metrics
| Metric Tag | Description | Code Reference |
|------------|-------------|----------------|
| `charts/episodic_return` | Total reward per episode | [cleanrl/ppo.py:214]() |
| `charts/episodic_length` | Number of steps per episode | [cleanrl/ppo.py:215]() |
| `charts/SPS` | Steps Per Second (throughput) | [cleanrl/ppo.py:308]() |
| `charts/learning_rate` | Current (possibly annealed) LR | [cleanrl/ppo.py:300]() |

### Algorithm Diagnostics (PPO Example)
| Metric Tag | Description | Code Reference |
|------------|-------------|----------------|
| `losses/value_loss` | MSE of the value function | [cleanrl/ppo.py:301]() |
| `losses/policy_loss` | PPO surrogate loss | [cleanrl/ppo.py:302]() |
| `losses/entropy` | Policy entropy (exploration) | [cleanrl/ppo.py:303]() |
| `losses/approx_kl` | Approximate KL divergence | [cleanrl/ppo.py:305]() |
| `losses/explained_variance` | Variance explained by value function | [cleanrl/ppo.py:307]() |

**Sources:** [cleanrl/ppo.py:210-215](), [cleanrl/ppo.py:300-309]()

---

## Post-Experiment Analysis

CleanRL provides utilities for aggregating and plotting data from W&B across multiple seeds and experiments.

- **`cleanrl_utils/plot.py`**: A script to fetch data from W&B using the `wandb.Api()` [cleanrl_utils/plot.py:44]() and generate comparison plots using `seaborn` [cleanrl_utils/plot.py:137]().
- **Smoothing**: Both `plot.py` and `paper_plot.py` implement exponential moving average smoothing for clearer visualization of training trends [cleanrl_utils/plot.py:119-127]().
- **Caching**: The plotting scripts cache W&B data locally in `cache.pkl` to speed up repeated plot generation [cleanrl_utils/plot.py:69-72]().

**Sources:** [cleanrl_utils/plot.py:17-44](), [cleanrl_utils/paper_plot.py:17-68]()

---

# Page: Hyperparameter Tuning with Optuna

# Hyperparameter Tuning with Optuna

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [cleanrl_utils/tuner.py](cleanrl_utils/tuner.py)
- [docs/advanced/hyperparameter-tuning.md](docs/advanced/hyperparameter-tuning.md)
- [docs/advanced/optuna-dashboard-1.png](docs/advanced/optuna-dashboard-1.png)
- [docs/advanced/optuna-dashboard-2.png](docs/advanced/optuna-dashboard-2.png)
- [docs/advanced/optuna-results.png](docs/advanced/optuna-results.png)
- [docs/static/pre-commit.png](docs/static/pre-commit.png)
- [requirements/requirements-optuna.txt](requirements/requirements-optuna.txt)
- [tuner_example.py](tuner_example.py)

</details>



This document describes CleanRL's hyperparameter tuning system built on [Optuna](https://optuna.org/), which provides automated hyperparameter search for RL algorithms. The `Tuner` class orchestrates trials across multiple seeds and environments, integrates with Weights & Biases for tracking, and supports advanced Optuna features like pruning and custom samplers.

The primary philosophy of the `Tuner` is to find a single set of hyperparameters that work well across multiple tasks of a similar type (e.g., one set for all MuJoCo tasks) rather than over-tuning per individual task [docs/advanced/hyperparameter-tuning.md:3-3]().

## Overview

The hyperparameter tuning system is implemented in the `cleanrl_utils.tuner` module and provides:

- **Automated hyperparameter search** using Optuna's optimization algorithms (TPE, CMA-ES, etc.) [cleanrl_utils/tuner.py:135-136]()
- **Multi-seed evaluation** to mitigate the impact of randomness on results [docs/advanced/hyperparameter-tuning.md:73-73]()
- **Multi-environment support** with score normalization across different reward scales [docs/advanced/hyperparameter-tuning.md:54-57]()
- **Early stopping** via Optuna's pruning mechanisms [cleanrl_utils/tuner.py:119-122]()
- **Persistent storage** using SQLite for resumable and parallelizable studies [cleanrl_utils/tuner.py:36-36]()
- **W&B integration** for tracking trial results [cleanrl_utils/tuner.py:75-83]()

## Architecture

### System Components

The following diagram bridges the Natural Language concepts to the Code Entity Space by showing how the `Tuner` class interacts with Optuna and CleanRL algorithm scripts.

```mermaid
graph TB
    subgraph "User Space (e.g., tuner_example.py)"
        UserScript["tuner_example.py"]
        ParamsFn["params_fn(trial)"]
    end
    
    subgraph "Tuner Class (cleanrl_utils/tuner.py)"
        TunerInit["Tuner.__init__()"]
        TuneMethod["Tuner.tune()"]
        Objective["objective(trial)"]
        HiddenPrints["HiddenPrints()"]
    end
    
    subgraph "Optuna Framework"
        Study["optuna.create_study()"]
        Trial["optuna.Trial"]
        Sampler["optuna.samplers.TPESampler"]
        Pruner["optuna.pruners.MedianPruner"]
    end
    
    subgraph "Algorithm Execution"
        RunPy["runpy.run_path()"]
        AlgoScript["cleanrl/ppo.py"]
        SysArgv["sys.argv"]
    end
    
    subgraph "Metric Collection"
        TBWriter["SummaryWriter (TensorBoard)"]
        EventAccum["event_accumulator.EventAccumulator"]
    end
    
    subgraph "Tracking & Storage"
        WandB["wandb.init()"]
        SQLite["cleanrl_hpopt.db"]
    end
    
    UserScript --> ParamsFn
    UserScript --> TunerInit
    TunerInit --> TuneMethod
    ParamsFn --> Objective
    
    TuneMethod --> Study
    Study --> Trial
    
    TuneMethod --> Objective
    Objective --> Trial
    Objective --> WandB
    Objective --> RunPy
    Objective --> HiddenPrints
    
    RunPy --> SysArgv
    RunPy --> AlgoScript
    AlgoScript --> TBWriter
    
    Objective --> EventAccum
    EventAccum --> TBWriter
    
    Study --> SQLite
```

**Sources:** [cleanrl_utils/tuner.py:14-147](), [tuner_example.py:1-31](), [docs/advanced/hyperparameter-tuning.md:10-42]()

### Data Flow and Metric Extraction

The `Tuner` extracts performance data directly from TensorBoard event files generated by the algorithm scripts.

```mermaid
sequenceDiagram
    participant T as Tuner.tune()
    participant O as objective(trial)
    participant A as Algorithm (runpy)
    participant TB as TensorBoard Log
    participant EA as EventAccumulator

    T->>O: Run Optimization
    loop Seed Loop
        O->>A: Execute script with sys.argv
        A->>TB: Write charts/episodic_return
        A-->>O: Return experiment['run_name']
        O->>EA: Load runs/{run_name}
        EA->>TB: ea.Reload()
        EA-->>O: Get last N average values
        O->>O: Normalize & Aggregate
        O->>T: Report trial.report()
    end
    O-->>T: Return averaged normalized score
```

**Sources:** [cleanrl_utils/tuner.py:85-128]()

## Tuner Class

### Initialization

The `Tuner` class is configured with the search space and the target metrics.

| Parameter | Type | Description |
|-----------|------|-------------|
| `script` | `str` | Path to the single-file algorithm (e.g., `"cleanrl/ppo.py"`) [cleanrl_utils/tuner.py:27]() |
| `metric` | `str` | The TensorBoard tag to optimize (e.g., `"charts/episodic_return"`) [cleanrl_utils/tuner.py:28]() |
| `target_scores` | `Dict` | Env IDs mapped to `[min, max]` scores for normalization [cleanrl_utils/tuner.py:29]() |
| `params_fn` | `Callable` | Lambda/function suggesting parameters via `trial.suggest_*` [cleanrl_utils/tuner.py:30]() |
| `aggregation_type` | `str` | Strategy for multi-env/multi-seed: `average`, `median`, `max`, `min` [cleanrl_utils/tuner.py:32]() |
| `storage` | `str` | SQLite connection string (default: `sqlite:///cleanrl_hpopt.db`) [cleanrl_utils/tuner.py:36]() |

**Sources:** [cleanrl_utils/tuner.py:24-69]()

### Score Normalization and Aggregation

Because different environments have different reward scales, the `Tuner` uses `target_scores` to normalize performance before aggregation [docs/advanced/hyperparameter-tuning.md:54-57]().

1.  **Normalization**: For each environment, the raw metric $x$ is transformed to $z = (x - min) / (max - min)$ [cleanrl_utils/tuner.py:104-107]().
2.  **Aggregation**: Scores across environments are combined using `aggregation_fn` (e.g., `np.average` or `np.median`) [cleanrl_utils/tuner.py:52-61]().
3.  **Final Value**: The objective returns the average of the aggregated normalized scores across all seeds [cleanrl_utils/tuner.py:126-128]().

**Sources:** [cleanrl_utils/tuner.py:51-61, 103-114, 126-128]()

## Usage Pattern: tuner_example.py

The `tuner_example.py` file demonstrates the standard usage pattern.

```python
# Example of params_fn defining the search space
params_fn=lambda trial: {
    "learning-rate": trial.suggest_float("learning-rate", 0.0003, 0.003, log=True),
    "num-minibatches": trial.suggest_categorical("num-minibatches", [1, 2, 4]),
    "update-epochs": trial.suggest_categorical("update-epochs", [1, 2, 4, 8]),
    "num-steps": trial.suggest_categorical("num-steps", [5, 16, 32, 64, 128]),
    "total-timesteps": 100000,
    "num-envs": 16,
}
```

### Running the Tuner
To use the tuner, install the `optuna` extra:
```bash
uv pip install ".[optuna]"
python tuner_example.py
```
**Sources:** [tuner_example.py:15-24](), [docs/advanced/hyperparameter-tuning.md:47-49](), [requirements/requirements-optuna.txt:172]()

## Visualization and Management

### Optuna Dashboard
Running the tuner creates a SQLite database `./cleanrl_hpopt.db` [.gitignore:13](). This database can be visualized using `optuna-dashboard`:

```bash
uv run optuna-dashboard sqlite:///cleanrl_hpopt.db
```
The dashboard provides:
- **Optimization History**: View normalized scores across trials [docs/advanced/hyperparameter-tuning.md:113-115]().
- **Parallel Coordinates**: Visualize relationships between hyperparameters and performance [docs/advanced/hyperparameter-tuning.md:117-119]().

### Parallel Tuning
The `Tuner` prints a command to launch additional workers for the same study, allowing for distributed tuning across multiple processes or machines using the shared SQLite database [cleanrl_utils/tuner.py:137-140]().

**Sources:** [cleanrl_utils/tuner.py:130-140](), [docs/advanced/hyperparameter-tuning.md:107-111]()

---

# Page: Cloud Deployment

# Cloud Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitpod.Dockerfile](.gitpod.Dockerfile)
- [.gitpod.yml](.gitpod.yml)
- [Dockerfile](Dockerfile)
- [cloud/main.tf](cloud/main.tf)
- [cloud/modules/cleanrl/main.tf](cloud/modules/cleanrl/main.tf)
- [cloud/modules/cleanrl/setups.tf](cloud/modules/cleanrl/setups.tf)
- [cloud/modules/cleanrl/variables.tf](cloud/modules/cleanrl/variables.tf)

</details>



## Purpose and Scope

This document provides an overview of CleanRL's cloud deployment infrastructure, which enables large-scale distributed training and benchmarking of RL algorithms across multiple environments and seeds. Cloud deployment is essential for reproducing the benchmark results published at [benchmark.cleanrl.dev](https://benchmark.cleanrl.dev) and for running experiments that exceed local compute capacity.

The cloud infrastructure consists of two primary components:
- **AWS Batch compute environments** provisioned via Terraform for elastic GPU/CPU allocation.
- **Docker containers** that encapsulate CleanRL algorithms with all dependencies for reproducible execution.

For detailed instructions on configuring AWS Batch resources, see [AWS Batch Setup](#8.1). For Docker container specifications and development environments, see [Docker Containers](#8.2). For information on how to trigger cloud benchmarks from your local machine, see [Running Benchmarks](#7.1).

**Sources:** [cloud/main.tf:1-29](), [cloud/modules/cleanrl/main.tf:1-74]()

---

## Cloud Deployment Architecture

CleanRL's cloud deployment uses AWS Batch as the primary orchestration platform, with Terraform managing infrastructure as code. The system supports both cost-optimized spot instances and guaranteed on-demand instances, with automatic fallback strategies.

### High-Level Infrastructure Overview

```mermaid
graph TB
    subgraph "Local Development"
        DEV["Developer Machine"]
        BENCH_SCRIPT["benchmark/*.sh<br/>Shell scripts"]
    end
    
    subgraph "Terraform Infrastructure<br/>(cloud/)"
        MAIN_TF["cloud/main.tf<br/>Root configuration"]
        MODULE["cloud/modules/cleanrl/<br/>Reusable module"]
        VARS["variables.tf<br/>Instance types, vCPUs"]
        SETUPS["setups.tf<br/>IAM roles, VPC"]
    end
    
    subgraph "AWS Batch Resources"
        COMPUTE_ENV_SPOT["aws_batch_compute_environment<br/>Spot instances<br/>bid_percentage: 50%"]
        COMPUTE_ENV_DEMAND["aws_batch_compute_environment<br/>On-demand instances"]
        JOB_QUEUE_SPOT["aws_batch_job_queue<br/>Priority: 100<br/>Spot"]
        JOB_QUEUE_DEMAND["aws_batch_job_queue<br/>Priority: 100<br/>On-demand"]
    end
    
    subgraph "Compute Instances"
        GPU_LARGE["g4dn.4xlarge<br/>16 vCPU, 64GB, GPU<br/>$1.204/hr"]
        GPU_SMALL["g4dn.xlarge<br/>4 vCPU, 16GB, GPU<br/>$0.526/hr"]
        CPU_MEM["r5ad.large<br/>2 vCPU, 16GB<br/>$0.131/hr"]
        CPU_COMPUTE["c5a.large<br/>2 vCPU, 4GB<br/>$0.077/hr"]
        ARM["c6g.medium<br/>1 vCPU, 2GB<br/>$0.034/hr"]
    end
    
    subgraph "Docker Images"
        CUDA_BASE["nvidia/cuda:11.4.2-runtime-ubuntu20.04<br/>Base image"]
        CLEANRL_IMAGE["CleanRL Container<br/>Algorithm + deps"]
    end
    
    subgraph "Experiment Tracking"
        WANDB["Weights & Biases<br/>Cloud logging"]
    end
    
    DEV --> BENCH_SCRIPT
    BENCH_SCRIPT -.->|"Submit jobs"| JOB_QUEUE_SPOT
    BENCH_SCRIPT -.->|"Fallback"| JOB_QUEUE_DEMAND
    
    MAIN_TF --> MODULE
    MODULE --> VARS
    MODULE --> SETUPS
    VARS -->|"terraform apply"| COMPUTE_ENV_SPOT
    VARS -->|"terraform apply"| COMPUTE_ENV_DEMAND
    SETUPS -->|"IAM roles"| COMPUTE_ENV_SPOT
    SETUPS -->|"IAM roles"| COMPUTE_ENV_DEMAND
    
    COMPUTE_ENV_SPOT --> JOB_QUEUE_SPOT
    COMPUTE_ENV_DEMAND --> JOB_QUEUE_DEMAND
    
    JOB_QUEUE_SPOT --> GPU_LARGE
    JOB_QUEUE_SPOT --> GPU_SMALL
    JOB_QUEUE_SPOT --> CPU_MEM
    JOB_QUEUE_SPOT --> CPU_COMPUTE
    JOB_QUEUE_SPOT --> ARM
    
    JOB_QUEUE_DEMAND --> GPU_LARGE
    JOB_QUEUE_DEMAND --> GPU_SMALL
    
    CUDA_BASE --> CLEANRL_IMAGE
    CLEANRL_IMAGE -.->|"Runs on"| GPU_LARGE
    CLEANRL_IMAGE -.->|"Runs on"| GPU_SMALL
    CLEANRL_IMAGE -.->|"Runs on"| CPU_MEM
    
    GPU_LARGE --> WANDB
    GPU_SMALL --> WANDB
    CPU_MEM --> WANDB
```

**Diagram: CleanRL Cloud Deployment Architecture**

This architecture enables cost-efficient large-scale experimentation through:
1. **Dual provisioning strategy**: Spot instances (configured with `spot_bid_percentage = "50"`) with on-demand fallback [cloud/main.tf:19]().
2. **Instance diversity**: Multiple instance types ranging from ARM-based `c6g.medium` to GPU-accelerated `g4dn.4xlarge` [cloud/main.tf:20-28]().
3. **Infrastructure as code**: All AWS resources managed through Terraform for reproducibility [cloud/main.tf:1-15]().
4. **Containerized execution**: Docker ensures consistent environments across all instance types using a standard `Dockerfile` [Dockerfile:1-22]().

**Sources:** [cloud/main.tf:17-29](), [cloud/modules/cleanrl/main.tf:1-74](), [cloud/modules/cleanrl/variables.tf:25-36](), [Dockerfile:1-22]()

---

## Terraform Module Structure

The cloud infrastructure is organized as a reusable Terraform module that provisions AWS Batch compute environments and job queues. The module creates separate resources for spot and on-demand instances, each with dedicated job queues.

### Resource Provisioning Pattern

```mermaid
graph LR
    subgraph "Terraform Module Inputs<br/>(variables.tf)"
        VAR_INSTANCES["instance_types<br/>list(string)"]
        VAR_VCPUS["max_vcpus<br/>default: 2000"]
        VAR_SPOT_BID["spot_bid_percentage<br/>default: 50"]
        VAR_ALLOC["allocation_strategy<br/>BEST_FIT"]
    end
    
    subgraph "IAM Resources<br/>(setups.tf)"
        ROLE_ECS["aws_iam_role<br/>ecs_instance_role"]
        ROLE_BATCH["aws_iam_role<br/>aws_batch_service_role"]
        ROLE_SPOT["aws_iam_role<br/>AWS_EC2_spot_fleet_role"]
        PROFILE["aws_iam_instance_profile<br/>ecs_instance_role"]
    end
    
    subgraph "Network Resources<br/>(setups.tf)"
        VPC["aws_default_vpc<br/>sample"]
        SUBNETS["aws_subnet_ids<br/>all_default_subnets"]
        SG["aws_security_group<br/>sample"]
    end
    
    subgraph "Compute Environments<br/>(main.tf)"
        SPOT_ENV["aws_batch_compute_environment.spot<br/>count: length(instance_types)<br/>type: SPOT"]
        DEMAND_ENV["aws_batch_compute_environment.on_demand<br/>count: length(instance_types)<br/>type: EC2"]
    end
    
    subgraph "Job Queues<br/>(main.tf)"
        SPOT_QUEUE["aws_batch_job_queue.spot<br/>priority: 100"]
        DEMAND_QUEUE["aws_batch_job_queue.on_demand<br/>priority: 100"]
    end
    
    VAR_INSTANCES --> SPOT_ENV
    VAR_INSTANCES --> DEMAND_ENV
    VAR_VCPUS --> SPOT_ENV
    VAR_VCPUS --> DEMAND_ENV
    VAR_SPOT_BID --> SPOT_ENV
    
    ROLE_ECS --> PROFILE
    PROFILE --> SPOT_ENV
    PROFILE --> DEMAND_ENV
    ROLE_BATCH --> SPOT_ENV
    ROLE_BATCH --> DEMAND_ENV
    ROLE_SPOT --> SPOT_ENV
    
    VPC --> SUBNETS
    SUBNETS --> SPOT_ENV
    SUBNETS --> DEMAND_ENV
    SG --> SPOT_ENV
    SG --> DEMAND_ENV
    
    SPOT_ENV --> SPOT_QUEUE
    DEMAND_ENV --> DEMAND_QUEUE
```

**Diagram: Terraform Resource Dependencies**

The module creates resources in this order:
1. **IAM setup**: Three roles (`ecs_instance_role`, `aws_batch_service_role`, `aws_spot_fleet_service_role`) with appropriate policies [cloud/modules/cleanrl/setups.tf:1-75]().
2. **Network setup**: Default VPC with security group `aws_batch_compute_environment_security_group` allowing egress [cloud/modules/cleanrl/setups.tf:77-96]().
3. **Compute environments**: One per instance type for spot and on-demand [cloud/modules/cleanrl/main.tf:5-25, 41-63]().
4. **Job queues**: Linked to corresponding compute environments [cloud/modules/cleanrl/main.tf:27-35, 65-73]().

**Sources:** [cloud/modules/cleanrl/main.tf:1-74](), [cloud/modules/cleanrl/setups.tf:1-96](), [cloud/modules/cleanrl/variables.tf:1-37]()

---

## Instance Type Configuration

CleanRL's default configuration provisions several instance types optimized for different workloads. The Terraform module uses a `count` parameter to create parallel resources for each instance type.

### Instance Type Matrix

| Instance Type | vCPUs | Memory | GPU | Primary Use Case |
|--------------|-------|---------|-----|------------------|
| `g4dn.4xlarge` | 16 | 64 GB | NVIDIA T4 | Multi-GPU training, Atari with CNN [cloud/main.tf:21]() |
| `g4dn.xlarge` | 4 | 16 GB | NVIDIA T4 | Single-GPU training, MuJoCo [cloud/main.tf:22]() |
| `r5ad.large` | 2 | 16 GB | None | Memory-intensive CPU tasks [cloud/main.tf:23]() |
| `c5a.large` | 2 | 4 GB | None | Compute-optimized CPU tasks [cloud/main.tf:24]() |
| `c6g.medium` | 1 | 2 GB | None (ARM) | Lightweight testing, classic control [cloud/main.tf:26]() |
| `m6gd.medium` | 1 | 4 GB | None (ARM) | ARM-based development [cloud/main.tf:27]() |

Each instance type receives two compute environments (spot and on-demand) and two job queues, resulting in 12 total job queues for the default configuration [cloud/modules/cleanrl/main.tf:1-74]().

**Sources:** [cloud/main.tf:20-28](), [cloud/modules/cleanrl/variables.tf:25-36]()

---

## Docker and Environment Setup

The codebase includes comprehensive support for containerized execution and remote development environments.

### Docker Containerization
The primary `Dockerfile` uses `nvidia/cuda:11.4.2-runtime-ubuntu20.04` as a base [Dockerfile:1](). It installs essential system dependencies like `xvfb`, `ffmpeg`, and `python-opengl` for rendering environment frames [Dockerfile:6](). Python dependencies are managed using `uv` for high-performance installation [Dockerfile:11-14]().

### Gitpod Integration
For developers who prefer cloud-based IDEs, CleanRL provides a `.gitpod.yml` and `.gitpod.Dockerfile` [ .gitpod.yml:1-27](). This setup includes:
- **VNC Support**: Uses `workspace-full-vnc` for rendering GUI-based environments [ .gitpod.Dockerfile:1]().
- **Automated Setup**: Runs `uv pip install .` on initialization [ .gitpod.yml:5]().
- **MuJoCo Dependencies**: Pre-installs system libraries required for `mujoco_py` [ .gitpod.Dockerfile:16-20]().

For detailed specifications on the Docker build process and entrypoints, see [Docker Containers](#8.2).

**Sources:** [Dockerfile:1-22](), [ .gitpod.Dockerfile:1-21](), [ .gitpod.yml:1-27](), [.dockerignore:1-10]()

---

## Cost Optimization and Scaling

The cloud infrastructure implements several strategies to minimize costs:

1. **Spot Instances**: Leverages AWS Spot instances with a configurable `spot_bid_percentage` (default 50%) [cloud/modules/cleanrl/variables.tf:19-23]().
2. **Auto-scaling**: Compute environments are configured with `min_vcpus = 0` and `max_vcpus = 2000`, ensuring resources are only provisioned during active training [cloud/modules/cleanrl/variables.tf:1-5]().
3. **Allocation Strategies**: Supports `BEST_FIT` and `SPOT_CAPACITY_OPTIMIZED` to ensure jobs are placed on the most cost-effective or available hardware [cloud/modules/cleanrl/variables.tf:7-17]().

For a deep dive into configuring these AWS resources, see [AWS Batch Setup](#8.1).

**Sources:** [cloud/modules/cleanrl/main.tf:41-63](), [cloud/modules/cleanrl/variables.tf:1-23]()

---

# Page: AWS Batch Setup

# AWS Batch Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [cleanrl_utils/plot_individual.py](cleanrl_utils/plot_individual.py)
- [cleanrl_utils/submit_exp.py](cleanrl_utils/submit_exp.py)
- [cloud/main.tf](cloud/main.tf)
- [cloud/modules/cleanrl/main.tf](cloud/modules/cleanrl/main.tf)
- [cloud/modules/cleanrl/setups.tf](cloud/modules/cleanrl/setups.tf)
- [cloud/modules/cleanrl/variables.tf](cloud/modules/cleanrl/variables.tf)
- [docs/cloud/installation.md](docs/cloud/installation.md)
- [docs/cloud/submit-experiments.md](docs/cloud/submit-experiments.md)

</details>



## Purpose and Scope

This document describes the infrastructure and tooling for deploying CleanRL experiments on AWS Batch. It covers the Terraform configuration for compute environments (on-demand and spot g4dn instances), IAM roles, and networking. Additionally, it details the `cleanrl_utils/submit_exp.py` utility used to programmatically build Docker containers and submit multi-seed experiments to AWS Batch.

## Infrastructure Architecture

The AWS Batch infrastructure is defined using Terraform modules in the `cloud/` directory. The setup creates parallel compute environments for both on-demand and spot instances across multiple instance types.

**Terraform Infrastructure Architecture**

```mermaid
graph TB
    subgraph "Root Module"
        RootTF["cloud/main.tf<br/>Terraform Entry Point"]
    end
    
    subgraph "CleanRL Module"
        ModuleTF["modules/cleanrl/main.tf<br/>Compute Resources"]
        SetupsTF["modules/cleanrl/setups.tf<br/>IAM & Networking"]
        VariablesTF["modules/cleanrl/variables.tf<br/>Configuration"]
    end
    
    subgraph "AWS Batch Resources"
        OnDemandCE["aws_batch_compute_environment.on_demand<br/>EC2 Instances"]
        SpotCE["aws_batch_compute_environment.spot<br/>Spot Instances"]
        OnDemandQueue["aws_batch_job_queue.on_demand<br/>Priority: 100"]
        SpotQueue["aws_batch_job_queue.spot<br/>Priority: 100"]
    end
    
    subgraph "IAM Roles"
        ECSRole["aws_iam_role.ecs_instance_role<br/>EC2 Container Service"]
        BatchRole["aws_iam_role.aws_batch_service_role<br/>Batch Service"]
        SpotRole["aws_iam_role.AWS_EC2_spot_fleet_role<br/>Spot Fleet Management"]
    end
    
    subgraph "Networking"
        VPC["aws_default_vpc.sample<br/>Default VPC"]
        SG["aws_security_group.sample<br/>Egress Only"]
        Subnets["data.aws_subnet_ids<br/>All Default Subnets"]
    end
    
    RootTF -->|"module.cleanrl"| ModuleTF
    RootTF --> VariablesTF
    ModuleTF --> OnDemandCE
    ModuleTF --> SpotCE
    OnDemandCE --> OnDemandQueue
    SpotCE --> SpotQueue
    
    SetupsTF --> ECSRole
    SetupsTF --> BatchRole
    SetupsTF --> SpotRole
    SetupsTF --> VPC
    SetupsTF --> SG
    
    OnDemandCE --> ECSRole
    OnDemandCE --> BatchRole
    OnDemandCE --> SG
    OnDemandCE --> Subnets
    
    SpotCE --> ECSRole
    SpotCE --> BatchRole
    SpotCE --> SpotRole
    SpotCE --> SG
    SpotCE --> Subnets
    
    VPC --> Subnets
```

Sources: [cloud/main.tf:1-29](), [cloud/modules/cleanrl/main.tf:1-74](), [cloud/modules/cleanrl/setups.tf:1-96]()

## Instance Type Configuration

The root Terraform configuration instantiates the CleanRL module with specific instance types. The module is invoked from [cloud/main.tf:17-29]() with the following key parameters:

| Instance Type | vCPUs | Memory | GPU | Use Case |
|---------------|-------|--------|-----|----------|
| `g4dn.4xlarge` | 16 | 64GB | 1x T4 | Large GPU workloads [cloud/main.tf:21]() |
| `g4dn.xlarge` | 4 | 16GB | 1x T4 | Standard GPU experiments [cloud/main.tf:22]() |
| `r5ad.large` | 2 | 16GB | No | Memory-intensive CPU [cloud/main.tf:23]() |
| `c5a.large` | 2 | 4GB | No | Compute-optimized CPU [cloud/main.tf:24]() |
| `c6g.medium` | 1 | 2GB | No | ARM-based lightweight [cloud/main.tf:26]() |
| `m6gd.medium` | 1 | 4GB | No | ARM-based balanced [cloud/main.tf:27]() |

Sources: [cloud/main.tf:20-28](), [cloud/modules/cleanrl/variables.tf:25-36]()

## Experiment Submission Utility

The `cleanrl_utils/submit_exp.py` script automates the process of containerization and AWS Batch job submission. It supports local Docker dry-runs and remote AWS execution.

### Key Functions and Workflow

1.  **Docker Build/Push**: If `--build` is toggled, it uses `docker buildx` to create images for specified architectures [cleanrl_utils/submit_exp.py:51-57]().
2.  **W&B Integration**: It automatically retrieves the W&B API key from `.netrc` if not provided, ensuring experiments are tracked [cleanrl_utils/submit_exp.py:59-64]().
3.  **Command Generation**: It expands a single base command into multiple seed-specific commands [cleanrl_utils/submit_exp.py:67-69]().
4.  **AWS Batch Submission**: For `provider == "aws"`, it uses `boto3` to register job definitions and submit jobs to the specified queue [cleanrl_utils/submit_exp.py:90-142]().

**Submission Data Flow**

```mermaid
graph TD
    subgraph "Local Environment"
        CLI["CLI Arguments<br/>(submit_exp.py)"]
        DockerBuild["docker buildx build<br/>--platform linux/amd64"]
        NetRC["~/.netrc<br/>(W&B Key)"]
    end

    subgraph "AWS Cloud"
        BatchClient["boto3.client('batch')"]
        JobDef["register_job_definition()"]
        SubmitJob["submit_job()"]
        Queue["aws_batch_job_queue"]
    end

    CLI --> DockerBuild
    CLI --> NetRC
    NetRC --> BatchClient
    CLI --> BatchClient
    BatchClient --> JobDef
    JobDef --> SubmitJob
    SubmitJob -->|"jobQueue"| Queue
    SubmitJob -->|"containerOverrides"| Container["Container Config<br/>(vcpus, memory, gpu)"]
```

### Resource Allocation
When submitting to AWS, the script maps CLI arguments to `containerOverrides` and `resourceRequirements`:
- **GPU Allocation**: If `num_gpu` > 0, it adds a `GPU` type to `resourceRequirements` [cleanrl_utils/submit_exp.py:97-100]().
- **Environment Variables**: Injects `WANDB_API_KEY`, `WANDB_RESUME`, and a generated `WANDB_RUN_ID` into the container [cleanrl_utils/submit_exp.py:123-127]().
- **Timeout**: Sets `attemptDurationSeconds` based on `num_hours` [cleanrl_utils/submit_exp.py:131]().

Sources: [cleanrl_utils/submit_exp.py:12-48](), [cleanrl_utils/submit_exp.py:90-132]()

## Deployment and Usage

### 1. Infrastructure Setup
To spin up the compute environments and job queues:
```bash
uv pip install ".[cloud]"
cd cloud
terraform init
terraform apply
```
Sources: [docs/cloud/installation.md:14-20]()

### 2. Submitting GPU Experiments
To run an Atari experiment on a `g4dn.xlarge` spot instance:
```bash
uv run python -m cleanrl_utils.submit_exp \
    --docker-tag vwxyzjn/cleanrl:latest \
    --command "uv run python cleanrl/ppo_atari.py --env-id BreakoutNoFrameskip-v4 --track" \
    --job-queue g4dn-xlarge-spot \
    --num-seed 3 \
    --num-vcpu 1 \
    --num-gpu 1 \
    --num-memory 4000 \
    --provider aws
```
Sources: [docs/cloud/submit-experiments.md:33-45]()

### 3. Multi-Architecture Builds
The script supports building images for ARM instances (e.g., `m6gd.medium`) which are often cheaper than X86:
```bash
uv run python -m cleanrl_utils.submit_exp \
    --docker-tag vwxyzjn/cleanrl:latest \
    --archs linux/arm64,linux/amd64 \
    --build --push
```
Sources: [docs/cloud/submit-experiments.md:104-109]()

## Resource Naming Convention

Terraform systematically names resources to match the `job-queue` argument in `submit_exp.py`:
- **On-demand**: `replace(instance_type, ".", "-")` (e.g., `g4dn-xlarge`) [cloud/modules/cleanrl/main.tf:7]()
- **Spot**: `replace("${instance_type}-spot", ".", "-")` (e.g., `g4dn-xlarge-spot`) [cloud/modules/cleanrl/main.tf:43]()

Sources: [cloud/modules/cleanrl/main.tf:1-74]()

---

# Page: Docker Containers

# Docker Containers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitpod.Dockerfile](.gitpod.Dockerfile)
- [.gitpod.yml](.gitpod.yml)
- [Dockerfile](Dockerfile)
- [pyproject.toml](pyproject.toml)
- [requirements/requirements-cloud.txt](requirements/requirements-cloud.txt)

</details>



## Purpose and Scope

This document covers CleanRL's Docker containerization strategy for reproducible training environments. It explains the main production Dockerfile configuration, the Gitpod-based development environment, and the dependency installation workflow using `uv`. For information about using these containers in cloud infrastructure, see [AWS Batch Setup](8.1). For local development without containers, see [Installation](2.1).

## Container Architecture Overview

CleanRL provides two Docker configurations: a production container for cloud deployment and a Gitpod container for browser-based development. Both share a common dependency installation strategy but differ in base images and use cases.

```mermaid
graph TB
    subgraph "Production Container"
        PROD_BASE["nvidia/cuda:11.4.2-runtime-ubuntu20.04"]
        PROD_DEPS["System Dependencies<br/>python3-pip, xvfb, ffmpeg, git"]
        PROD_UV["uv Package Manager"]
        PROD_PYPROJECT["pyproject.toml + uv.lock"]
        PROD_ENTRYPOINT["entrypoint.sh"]
        PROD_CLEANRL["cleanrl/ directory"]
        
        PROD_BASE --> PROD_DEPS
        PROD_DEPS --> PROD_UV
        PROD_UV --> PROD_PYPROJECT
        PROD_PYPROJECT --> PROD_ENTRYPOINT
        PROD_ENTRYPOINT --> PROD_CLEANRL
    end
    
    subgraph "Gitpod Container"
        GIT_BASE["gitpod/workspace-full-vnc:latest"]
        GIT_DEPS["System Dependencies<br/>xvfb, ffmpeg, MuJoCo libraries"]
        GIT_UV["uv Package Manager"]
        GIT_CONFIG["PIP_USER=no environment"]
        GIT_VENV["virtualenvs.in-project true"]
        
        GIT_BASE --> GIT_CONFIG
        GIT_CONFIG --> GIT_DEPS
        GIT_DEPS --> GIT_UV
        GIT_UV --> GIT_VENV
    end
    
    PROD_CLEANRL -.->|"Used by"| AWS["AWS Batch Jobs"]
    PROD_CLEANRL -.->|"Used by"| SLURM["SLURM Clusters"]
    
    GIT_VENV -.->|"Used by"| GITPOD["Gitpod Workspaces"]
    GIT_VENV -.->|"Used by"| PR["Pull Request Reviews"]
```

**Sources:** [Dockerfile:1-22](), [.gitpod.Dockerfile:1-21](), [.gitpod.yml:1-27]()

## Main Production Dockerfile

The production Dockerfile builds a CUDA-enabled container optimized for GPU training on cloud infrastructure. It uses a multi-stage approach to minimize image size while maintaining necessary runtime dependencies.

### Base Image Selection

```mermaid
graph LR
    BASE["nvidia/cuda:11.4.2-runtime-ubuntu20.04"]
    
    subgraph "Components"
        CUDA["CUDA 11.4.2 Runtime"]
        UBUNTU["Ubuntu 20.04 LTS"]
        NVIDIA["NVIDIA Container Toolkit"]
    end
    
    BASE --> CUDA
    BASE --> UBUNTU
    BASE --> NVIDIA
    
    CUDA --> GPU_OPS["GPU Operations"]
    UBUNTU --> SYS_LIBS["System Libraries"]
    NVIDIA --> GPU_ACCESS["GPU Device Access"]
```

The base image `nvidia/cuda:11.4.2-runtime-ubuntu20.04` provides CUDA runtime libraries without the full development toolkit, reducing image size. This is declared at [Dockerfile:1]().

**Sources:** [Dockerfile:1]()

### System Dependencies Installation

The container installs essential system packages in a single `apt-get` layer to minimize image layers:

| Package | Purpose | Used By |
|---------|---------|---------|
| `python3-pip` | Python package management | `uv` installation |
| `xvfb` | Virtual framebuffer | Headless rendering |
| `ffmpeg` | Video encoding | Video capture utilities |
| `git` | Version control | Pip git dependencies |
| `build-essential` | C/C++ compilation | Native extension builds |
| `python-opengl` | OpenGL bindings | Gym rendering |

The `DEBIAN_FRONTEND=noninteractive` environment variable prevents apt prompts during build [Dockerfile:4](). Implementation of system package installation occurs at [Dockerfile:5-6]().

```mermaid
graph TD
    APT_UPDATE["apt-get update"]
    APT_INSTALL["apt-get -y install"]
    
    subgraph "Packages"
        PKG1["python3-pip"]
        PKG2["xvfb"]
        PKG3["ffmpeg"]
        PKG4["git"]
        PKG5["build-essential"]
        PKG6["python-opengl"]
    end
    
    SYMLINK["ln -s /usr/bin/python3 /usr/bin/python"]
    
    APT_UPDATE --> APT_INSTALL
    APT_INSTALL --> PKG1
    APT_INSTALL --> PKG2
    APT_INSTALL --> PKG3
    APT_INSTALL --> PKG4
    APT_INSTALL --> PKG5
    APT_INSTALL --> PKG6
    PKG1 --> SYMLINK
```

The symbolic link from `python3` to `python` at [Dockerfile:7]() ensures compatibility with scripts using `#!/usr/bin/env python`.

**Sources:** [Dockerfile:4-7]()

## Dependency Installation with uv

CleanRL uses the `uv` package manager for fast, reproducible dependency installation. The installation process follows a specific sequence to leverage Docker layer caching.

```mermaid
graph TB
    MKDIR["mkdir cleanrl_utils<br/>touch cleanrl_utils/__init__.py"]
    INSTALL_UV["pip install uv --upgrade"]
    COPY_PROJ["COPY pyproject.toml"]
    COPY_LOCK["COPY uv.lock"]
    UV_INSTALL["uv pip install ."]
    
    MKDIR --> INSTALL_UV
    INSTALL_UV --> COPY_PROJ
    COPY_PROJ --> COPY_LOCK
    COPY_LOCK --> UV_INSTALL
    
    subgraph "Layer Caching Strategy"
        CACHE1["cleanrl_utils directory<br/>Rarely changes"]
        CACHE2["uv binary<br/>Version pinned"]
        CACHE3["pyproject.toml + uv.lock<br/>Changes with deps"]
        CACHE4["Installed packages<br/>Cached if deps unchanged"]
    end
    
    MKDIR -.-> CACHE1
    INSTALL_UV -.-> CACHE2
    COPY_PROJ -.-> CACHE3
    UV_INSTALL -.-> CACHE4
```

The `cleanrl_utils` directory creation at [Dockerfile:10]() occurs before `uv` installation to satisfy package discovery. The `pyproject.toml` and `uv.lock` files are copied separately from source code at [Dockerfile:12-13]() to maximize cache hits when only code changes. The final installation is performed via `uv pip install .` [Dockerfile:14]().

**Dependencies Defined in pyproject.toml:**

- **Core:** `torch==2.4.1`, `gymnasium==0.29.1`, `numpy>=1.24.4` [pyproject.toml:14-26](), [requirements/requirements-cloud.txt:121-252]()
- **Monitoring:** `tensorboard>=2.10.0`, `wandb>=0.13.11` [pyproject.toml:15-16]()
- **CLI:** `tyro>=0.5.10` [pyproject.toml:25]()
- **Optional extras:** `atari`, `jax`, `mujoco`, `envpool`, `cloud` [pyproject.toml:28-75]()

**Sources:** [Dockerfile:10-14](), [pyproject.toml:1-75](), [requirements/requirements-cloud.txt:1-292]()

## Entrypoint Configuration

The container uses a custom entrypoint script for initialization and command execution.

```mermaid
graph LR
    COPY["COPY entrypoint.sh<br/>/usr/local/bin/"]
    CHMOD["chmod 777<br/>/usr/local/bin/entrypoint.sh"]
    ENTRYPOINT["ENTRYPOINT<br/>['/usr/local/bin/entrypoint.sh']"]
    
    COPY --> CHMOD
    CHMOD --> ENTRYPOINT
    
    ENTRYPOINT --> EXEC["Execute user command<br/>via shell expansion"]
```

The entrypoint script is copied at [Dockerfile:16](), made executable at [Dockerfile:17](), and configured as the container entrypoint at [Dockerfile:18](). The `chmod 777` permissions ensure execution regardless of the user running the container.

**Sources:** [Dockerfile:16-18]()

## CleanRL Source Code

The algorithm implementations are copied last to avoid invalidating cached layers during development:

```mermaid
graph LR
    COPY_CLEANRL["COPY ./cleanrl /cleanrl"]
    
    COPY_CLEANRL --> ALG_FILES["Algorithm Files<br/>ppo.py, dqn.py, sac.py, etc."]
    COPY_CLEANRL --> UTILS["cleanrl_utils/<br/>Utility modules"]
    
    ALG_FILES --> RUN["Execute training<br/>python cleanrl/ppo.py"]
```

This occurs at [Dockerfile:21]() after all dependencies are installed. Changes to algorithm files only rebuild this final layer, preserving all dependency layers in Docker cache.

**Sources:** [Dockerfile:21]()

## Gitpod Development Environment

The Gitpod Dockerfile extends the `gitpod/workspace-full-vnc` base image to provide a browser-based development environment with VNC access for visual debugging.

### Gitpod Base Configuration

```mermaid
graph TB
    GIT_BASE["gitpod/workspace-full-vnc:latest"]
    
    subgraph "Included Features"
        VNC["VNC Server<br/>Visual debugging"]
        BROWSER["Browser-based IDE<br/>VS Code"]
        FULL_WS["Full development tools<br/>Node, Python, Docker"]
    end
    
    GIT_BASE --> VNC
    GIT_BASE --> BROWSER
    GIT_BASE --> FULL_WS
    
    USER["USER gitpod"]
    BASHRC["PIP_USER=no in .bashrc"]
    
    GIT_BASE --> USER
    USER --> BASHRC
```

The base image at [.gitpod.Dockerfile:1]() provides a complete development environment. The `PIP_USER=no` environment variable at [.gitpod.Dockerfile:3]() prevents pip from installing packages to the user directory, ensuring isolation within the workspace.

**Sources:** [.gitpod.Dockerfile:1-3]()

### Gitpod System Dependencies

Gitpod requires additional packages for MuJoCo and OpenGL rendering:

| Package Category | Packages | Purpose |
|-----------------|----------|---------|
| Basic Tools | `xvfb`, `ffmpeg`, `git`, `build-essential` | Same as production |
| MuJoCo Support | `wget`, `unzip`, `libosmesa6-dev`, `patchelf` | MuJoCo installation |
| OpenGL | `libgl1-mesa-dev`, `libgl1-mesa-glx`, `libglew-dev` | GPU rendering |

These are installed at [.gitpod.Dockerfile:7-20]() to support physics simulation environments like MuJoCo.

**Sources:** [.gitpod.Dockerfile:5-20]()

### UV Configuration for Gitpod

```mermaid
graph TB
    MKDIR["mkdir cleanrl_utils<br/>touch cleanrl_utils/__init__.py"]
    PIP_UV["pip install uv --upgrade"]
    UV_CONFIG["uv config virtualenvs.in-project true"]
    
    MKDIR --> PIP_UV
    PIP_UV --> UV_CONFIG
    
    UV_CONFIG --> VENV[".venv/ directory<br/>in project root"]
    VENV --> ISOLATION["Workspace isolation<br/>per Gitpod instance"]
```

The `virtualenvs.in-project true` configuration at [.gitpod.Dockerfile:13]() creates virtual environments within the project directory, ensuring each Gitpod workspace has isolated dependencies.

**Sources:** [.gitpod.Dockerfile:11-13]()

## Gitpod Workspace Configuration

The `.gitpod.yml` file configures workspace behavior and prebuild settings.

### Initialization Task

The `init` task at [.gitpod.yml:5]() runs `uv pip install .` during workspace creation. This installs CleanRL and its dependencies before the user accesses the workspace, reducing startup time.

### Prebuild Configuration

CleanRL enables aggressive prebuilding for the `master` branch and all other branches, including Pull Requests from forks [.gitpod.yml:12-20](). This ensures that the environment is ready for review as soon as a PR is opened.

| Setting | Value | Effect |
|---------|-------|--------|
| `master` | `true` | Prebuild main branch |
| `branches` | `true` | Prebuild all branches |
| `pullRequests` | `true` | Prebuild internal PRs |
| `pullRequestsFromForks` | `true` | Prebuild fork PRs |
| `addLabel` | `prebuilt-in-gitpod` | Label prebuilt PRs |

**Sources:** [.gitpod.yml:1-27]()

## Dependency Layer Optimization

The production `Dockerfile` employs strategic layer ordering to maximize cache efficiency:

```mermaid
graph TD
    L1["Layer 1: Base Image [Dockerfile:1]<br/>Rarely changes"]
    L2["Layer 2: System Packages [Dockerfile:5-6]<br/>Stable dependencies"]
    L3["Layer 3: uv Installation [Dockerfile:11]<br/>Version pinned"]
    L4["Layer 4: pyproject.toml + uv.lock [Dockerfile:12-13]<br/>Changes with requirements"]
    L5["Layer 5: Python Packages [Dockerfile:14]<br/>Cached if L4 unchanged"]
    L6["Layer 6: Entrypoint Script [Dockerfile:16-18]<br/>Rarely changes"]
    L7["Layer 7: CleanRL Source [Dockerfile:21]<br/>Frequent changes"]
    
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> L5
    L5 --> L6
    L6 --> L7
```

This ordering ensures that frequent code changes in the `cleanrl/` directory only rebuild the final layer [Dockerfile:21](), while dependency changes in `pyproject.toml` or `uv.lock` rebuild layers from layer 4 onwards [Dockerfile:12-14]().

**Sources:** [Dockerfile:1-22]()

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/utils_test.yaml](.github/workflows/utils_test.yaml)
- [benchmark/ppg.sh](benchmark/ppg.sh)
- [cleanrl_utils/evals/c51_eval.py](cleanrl_utils/evals/c51_eval.py)
- [cleanrl_utils/evals/c51_jax_eval.py](cleanrl_utils/evals/c51_jax_eval.py)
- [cleanrl_utils/evals/ddpg_eval.py](cleanrl_utils/evals/ddpg_eval.py)
- [cleanrl_utils/evals/ddpg_jax_eval.py](cleanrl_utils/evals/ddpg_jax_eval.py)
- [cleanrl_utils/evals/dqn_eval.py](cleanrl_utils/evals/dqn_eval.py)
- [cleanrl_utils/evals/dqn_jax_eval.py](cleanrl_utils/evals/dqn_jax_eval.py)
- [cleanrl_utils/evals/ppo_eval.py](cleanrl_utils/evals/ppo_eval.py)
- [cleanrl_utils/evals/td3_eval.py](cleanrl_utils/evals/td3_eval.py)
- [cleanrl_utils/evals/td3_jax_eval.py](cleanrl_utils/evals/td3_jax_eval.py)
- [tests/test_atari.py](tests/test_atari.py)
- [tests/test_atari_gymnasium.py](tests/test_atari_gymnasium.py)
- [tests/test_atari_jax_gymnasium.py](tests/test_atari_jax_gymnasium.py)
- [tests/test_classic_control.py](tests/test_classic_control.py)
- [tests/test_classic_control_gymnasium.py](tests/test_classic_control_gymnasium.py)
- [tests/test_envpool.py](tests/test_envpool.py)
- [tests/test_mujoco.py](tests/test_mujoco.py)

</details>



This document covers the test suite organization, GitHub Actions CI/CD workflows, environment-specific testing, and test execution patterns in CleanRL. The testing infrastructure ensures that all algorithm implementations work correctly across different Python versions, environments, and dependencies.

For information about benchmarking and performance evaluation, see [Benchmarking and Evaluation](). For details on dependency management and development workflows, see [Development Guide]().

---

## Overview

CleanRL's testing infrastructure is designed to validate algorithm implementations across multiple dimensions:

- **Python version compatibility**: Tests run on Python 3.8, 3.9, and 3.10 [.github/workflows/tests.yaml:13]().
- **Environment family coverage**: Separate test jobs for classic control, Atari, MuJoCo, EnvPool, PettingZoo, and Procgen [.github/workflows/tests.yaml:9-180]().
- **Framework variants**: Both PyTorch and JAX implementations are tested (JAX on Linux/macOS only) [.github/workflows/tests.yaml:31-40]().
- **Fast feedback**: Tests use minimal timesteps (16-256) to run in seconds rather than hours [tests/test_atari.py:6]().

The test suite executes actual algorithm scripts via subprocess, ensuring integration-level validation rather than unit testing. This approach verifies that command-line interfaces, argument parsing, environment setup, and full training loops work end-to-end.

Sources: [.github/workflows/tests.yaml:1-202](), [tests/test_atari.py:4-17]()

---

## Test Suite Structure

### Test File Organization

```mermaid
graph TB
    subgraph "tests/"
        CLASSIC["test_classic_control.py<br/>PPO on CartPole"]
        CLASSIC_GYM["test_classic_control_gymnasium.py<br/>DQN, C51 on CartPole"]
        CLASSIC_JAX["test_classic_control_jax_gymnasium.py<br/>JAX variants"]
        
        ATARI["test_atari.py<br/>PPO, PPO-LSTM"]
        ATARI_GYM["test_atari_gymnasium.py<br/>DQN, C51, Rainbow, SAC<br/>QDagger variants"]
        ATARI_JAX["test_atari_jax_gymnasium.py<br/>DQN JAX, C51 JAX<br/>QDagger JAX"]
        
        MUJOCO["test_mujoco.py<br/>Continuous control"]
        PROCGEN["test_procgen.py<br/>PPG on Procgen"]
        ENVPOOL["test_envpool.py<br/>EnvPool variants"]
        PETTING["test_pettingzoo_ma_atari.py<br/>Multi-agent"]
        MULTIGPU["test_atari_multigpu.py<br/>Distributed PPO"]
        
        UTILS["test_utils.py<br/>Utility functions"]
        TUNER["test_tuner.py<br/>Optuna integration"]
        JAX_GAE["test_jax_compute_gae.py<br/>GAE computation"]
    end
    
    CLASSIC --> CLASSIC_GYM
    CLASSIC_GYM --> CLASSIC_JAX
    
    ATARI --> ATARI_GYM
    ATARI_GYM --> ATARI_JAX
```

**Test Execution Pattern**

All algorithm tests follow a consistent pattern using `subprocess.run()` to execute complete training scripts with minimal hyperparameters [tests/test_atari.py:5-9]():

```python
def test_ppo():
    subprocess.run(
        "python cleanrl/ppo_atari.py --num-envs 1 --num-steps 64 --total-timesteps 256",
        shell=True,
        check=True,
    )
```

This pattern ensures:
- Command-line argument parsing works correctly.
- Environment setup completes successfully.
- Training loop executes without errors.
- No import or dependency issues exist.

Tests intentionally use small values for `--total-timesteps`, `--num-steps`, and `--buffer-size` to complete in seconds [tests/test_atari_gymnasium.py:6]().

Sources: [tests/test_classic_control.py:4-9](), [tests/test_atari.py:4-17](), [tests/test_atari_gymnasium.py:4-73]()

---

## CI/CD Workflows

### Main Test Workflow Architecture

```mermaid
graph LR
    subgraph "Pull Request Trigger"
        PR["Pull Request<br/>(excludes README, docs, cloud)"]
    end
    
    subgraph "Parallel Test Jobs"
        CORE["test-core-envs<br/>━━━━━━━━━━<br/>Classic control<br/>JAX variants<br/>Tuner"]
        ATARI["test-atari-envs<br/>━━━━━━━━━━<br/>Atari games<br/>DQN family<br/>JAX variants"]
        PROCGEN["test-procgen-envs<br/>━━━━━━━━━━<br/>PPG algorithm<br/>Procgen envs"]
        MUJOCO["test-mujoco-envs<br/>━━━━━━━━━━<br/>Continuous control<br/>Xvfb display"]
        ENVPOOL["test-envpool-envs<br/>━━━━━━━━━━<br/>Vectorized envs<br/>JAX interface"]
        MULTIGPU["test-atari-multigpu-envs<br/>━━━━━━━━━━<br/>Multi-GPU PPO"]
        PETTING["test-pettingzoo-envs<br/>━━━━━━━━━━<br/>Multi-agent<br/>AutoROM"]
    end
    
    subgraph "Python Version Matrix"
        PY38["Python 3.8"]
        PY39["Python 3.9"]
        PY310["Python 3.10"]
    end
    
    subgraph "OS Configuration"
        UBUNTU["Ubuntu 22.04"]
    end
    
    PR --> CORE & ATARI & PROCGEN & MUJOCO & ENVPOOL & MULTIGPU & PETTING
    
    CORE --> PY38 & PY39 & PY310
    ATARI --> PY38 & PY39 & PY310
    PROCGEN --> PY38 & PY39 & PY310
    MUJOCO --> PY38 & PY39 & PY310
    ENVPOOL --> PY38 & PY39 & PY310
    MULTIGPU --> PY38 & PY39 & PY310
    PETTING --> PY38 & PY39 & PY310
    
    PY38 & PY39 & PY310 --> UBUNTU
```

The main test workflow `.github/workflows/tests.yaml` defines seven parallel test jobs, each running on a matrix of three Python versions (3.8, 3.9, 3.10) on Ubuntu 22.04 [.github/workflows/tests.yaml:12-14](). This creates 21 parallel test executions per pull request.

Sources: [.github/workflows/tests.yaml:8-202]()

---

### Test Job: Core Environments

**Purpose**: Tests basic algorithms on classic control environments and JAX variants.

**Steps**:
1. Install core dependencies via `uv pip install ".[pytest]"` [.github/workflows/tests.yaml:27]().
2. Run `pytest tests/test_classic_control.py` (PPO on CartPole) [.github/workflows/tests.yaml:29]().
3. Conditionally install JAX on Linux/macOS: `uv pip install ".[pytest, jax]"` [.github/workflows/tests.yaml:32]().
4. Run Gymnasium tests: `pytest tests/test_classic_control_gymnasium.py` [.github/workflows/tests.yaml:34]().
5. Run JAX tests: `pytest tests/test_classic_control_jax_gymnasium.py` [.github/workflows/tests.yaml:37]().
6. Run GAE computation tests: `pytest tests/test_jax_compute_gae.py` [.github/workflows/tests.yaml:40]().
7. Install and test Optuna integration: `pytest tests/test_tuner.py` [.github/workflows/tests.yaml:44]().

**JAX Conditional Logic**: JAX tests only run on Linux or macOS due to platform limitations. Windows is excluded via [.github/workflows/tests.yaml:31]():

```yaml
if: runner.os == 'Linux' || runner.os == 'macOS'
```

Sources: [.github/workflows/tests.yaml:9-44]()

---

### Test Job: Atari Environments

**Purpose**: Tests value-based algorithms (DQN, C51, Rainbow, SAC) on Atari games.

**Dependencies**: Requires Atari-specific packages via `uv pip install ".[pytest, atari]"` [.github/workflows/tests.yaml:64]().
Additional migration dependencies are installed for Gymnasium support [.github/workflows/tests.yaml:71]():
- `gymnasium[atari,accept-rom-license]==0.28.1`
- `ale-py==0.8.1`

**Tested Algorithms**:
- `ppo_atari.py`, `ppo_atari_lstm.py` (from `tests/test_atari.py`) [tests/test_atari.py:4-17]().
- `dqn_atari.py`, `c51_atari.py`, `rainbow_atari.py`, `sac_atari.py` [tests/test_atari_gymnasium.py:4-73]().
- `qdagger_dqn_atari_impalacnn.py` [tests/test_atari_gymnasium.py:20]().
- JAX variants: `dqn_atari_jax.py`, `c51_atari_jax.py`, `qdagger_dqn_atari_jax_impalacnn.py` [tests/test_atari_jax_gymnasium.py:4-50]().

**Model Persistence Testing**: Several tests include `--save-model` flag to verify checkpoint saving [tests/test_atari_gymnasium.py:14]():

```python
def test_dqn_eval():
    subprocess.run(
        "python cleanrl/dqn_atari.py --save-model --learning-starts 10 ...",
        shell=True,
        check=True,
    )
```

Sources: [.github/workflows/tests.yaml:46-76](), [tests/test_atari_gymnasium.py:4-73](), [tests/test_atari_jax_gymnasium.py:4-50]()

---

### Test Job: MuJoCo Environments

**Purpose**: Tests continuous control algorithms with physics simulation.

**Special Requirements**:

1. **Virtual Display Setup** (Xvfb for headless rendering) [.github/workflows/tests.yaml:118-122]():
```yaml
- name: Setup virtual display
  run: |
    sudo apt-get update
    sudo apt-get install -y xvfb
    export DISPLAY=:99
    Xvfb :99 -screen 0 1024x768x24 > /dev/null 2>&1 &
```

2. **MuJoCo System Libraries** [.github/workflows/tests.yaml:129]():
```yaml
- name: install mujoco dependencies
  run: |
    sudo apt-get update && sudo apt-get -y install libgl1-mesa-glx libosmesa6 libglfw3
```

3. **Environment Variable**: Tests run with `DISPLAY=:99` to use the virtual framebuffer [.github/workflows/tests.yaml:132-133]().

**Dependencies**: Includes both MuJoCo and dm_control extras [.github/workflows/tests.yaml:126]():
```bash
uv pip install ".[pytest, mujoco, dm_control, jax]"
```

Sources: [.github/workflows/tests.yaml:102-133](), [tests/test_mujoco.py:1-78]()

---

### Test Job: EnvPool Environments

**Purpose**: Tests high-performance vectorized environments with optional JAX interface.

**Key Features**:
- Installs `envpool` and `jax` extras [.github/workflows/tests.yaml:153]().
- Tests both standard and XLA-accelerated variants (e.g., `ppo_atari_envpool_xla_jax_scan.py`) [tests/test_envpool.py:28-33]().

**Installation**:
```bash
uv pip install ".[pytest, envpool, jax]"
```

Sources: [.github/workflows/tests.yaml:135-155](), [tests/test_envpool.py:4-41]()

---

### Test Job: PettingZoo Multi-Agent

**Purpose**: Tests multi-agent reinforcement learning implementations.

**Unique Step - ROM Installation** [.github/workflows/tests.yaml:199]():
```yaml
- name: Install ROMs
  run: uv run AutoROM --accept-license
```

This step is required because PettingZoo's multi-agent Atari environments need ROM files that must be explicitly accepted due to licensing.

**Dependencies**:
```bash
uv pip install ".[pytest, pettingzoo, atari]"
```

Sources: [.github/workflows/tests.yaml:179-201]()

---

### Test Job: Procgen Environments

**Purpose**: Tests Phasic Policy Gradient (PPG) algorithm on procedurally generated environments.

**Special Requirement - Setuptools Downgrade** [.github/workflows/tests.yaml:98]():
```yaml
- name: Downgrade setuptools
  run: uv run pip install setuptools==59.5.0
```

This workaround is necessary for `procgen` package compatibility. The specific setuptools version 59.5.0 resolves installation issues with the Procgen environment library.

Sources: [.github/workflows/tests.yaml:78-100](), [tests/test_procgen.py:1-100]()

---

### Utils Test Workflow

```mermaid
graph TB
    PR["Pull Request<br/>(excludes README, docs, cloud)"]
    
    subgraph "utils_test.yaml"
        SETUP["Setup Python 3.8/3.9/3.10<br/>Install uv"]
        DEPS["Install Dependencies<br/>━━━━━━━━━━<br/>uv pip install '.[pytest]'<br/>uv pip install '.[pytest, cloud]'"]
        SETUPTOOLS["Downgrade setuptools==59.5.0"]
        RUN["Run Utils Tests<br/>━━━━━━━━━━<br/>uv run pytest tests/test_utils.py"]
    end
    
    PR --> SETUP
    SETUP --> DEPS
    DEPS --> SETUPTOOLS
    SETUPTOOLS --> RUN
```

This workflow tests utility functions in `cleanrl_utils/`, including benchmark utilities and AWS Batch helpers [.github/workflows/utils_test.yaml:32]().

**Cloud Dependencies**: The workflow installs cloud extras for AWS integration testing [.github/workflows/utils_test.yaml:28]():
```bash
uv pip install ".[pytest, cloud]"
```

Sources: [.github/workflows/utils_test.yaml:1-32]()

---

### Pre-commit Workflow

```mermaid
graph TB
    PR["Pull Request<br/>(any changes)"]
    
    subgraph "pre-commit.yml"
        SETUP["Setup Python 3.9<br/>Checkout with submodules"]
        HOOKS["Run pre-commit<br/>━━━━━━━━━━<br/>--hook-stage manual<br/>--all-files"]
    end
    
    subgraph "Code Quality Checks"
        RUFF["Ruff linter<br/>Fast Python linting"]
        BLACK["Black formatter<br/>Code formatting"]
        OTHER["Other hooks<br/>Trailing whitespace, etc."]
    end
    
    PR --> SETUP
    SETUP --> HOOKS
    HOOKS --> RUFF & BLACK & OTHER
```

The pre-commit workflow enforces code quality standards before tests run [.github/workflows/pre-commit.yml:23-25](). It uses the `pre-commit/action@v3.0.1` GitHub Action.

Sources: [.github/workflows/pre-commit.yml:1-25]()

---

## Evaluation Test Scripts

CleanRL provides evaluation modules in `cleanrl_utils/evals/` to verify trained models. These scripts follow a standardized `evaluate` function pattern.

### Evaluation Implementation Details

```mermaid
graph TD
    subgraph "cleanrl_utils.evals"
        TD3_EVAL["td3_eval.py<br/>evaluate()"]
        TD3_JAX_EVAL["td3_jax_eval.py<br/>evaluate()"]
        PPO_EVAL["ppo_eval.py<br/>evaluate()"]
    end

    subgraph "Code Entities"
        HF_HUB["hf_hub_download()"]
        SYNC_ENV["gym.vector.SyncVectorEnv"]
        ACTOR_LOAD["actor.load_state_dict()"]
        JAX_LOAD["flax.serialization.from_bytes()"]
    end

    TD3_EVAL --> HF_HUB
    TD3_EVAL --> SYNC_ENV
    TD3_EVAL --> ACTOR_LOAD

    TD3_JAX_EVAL --> HF_HUB
    TD3_JAX_EVAL --> JAX_LOAD
    TD3_JAX_EVAL --> SYNC_ENV
```

**PyTorch Evaluation (TD3 Example)**:
The `evaluate` function in `cleanrl_utils/evals/td3_eval.py` performs the following steps:
1. Initializes a `SyncVectorEnv` with `make_env` [cleanrl_utils/evals/td3_eval.py:19]().
2. Loads model parameters using `torch.load` [cleanrl_utils/evals/td3_eval.py:23]().
3. Sets the actor to evaluation mode with `actor.eval()` [cleanrl_utils/evals/td3_eval.py:25]().
4. Runs episodes until `eval_episodes` is reached, collecting `episodic_return` from `info["episode"]["r"]` [cleanrl_utils/evals/td3_eval.py:34-46]().

**JAX Evaluation (TD3 Example)**:
The `evaluate` function in `cleanrl_utils/evals/td3_jax_eval.py` handles XLA-specific logic:
1. Loads parameters using `flax.serialization.from_bytes` [cleanrl_utils/evals/td3_jax_eval.py:40]().
2. JIT-compiles the model apply function: `actor.apply = jax.jit(actor.apply)` [cleanrl_utils/evals/td3_jax_eval.py:44]().
3. Clips actions based on `envs.single_action_space` bounds [cleanrl_utils/evals/td3_jax_eval.py:55]().

Sources: [cleanrl_utils/evals/td3_eval.py:8-49](), [cleanrl_utils/evals/td3_jax_eval.py:10-68]()

---

## Running Tests Locally

### Complete Test Suite

Run all tests with uv:

```bash
# Install test dependencies
uv pip install ".[pytest]"

# Run all tests
uv run pytest tests/
```

### Environment-Specific Testing

**Atari**:
```bash
uv pip install ".[pytest, atari]"
uv run pytest tests/test_atari.py
```

**MuJoCo**:
```bash
uv pip install ".[pytest, mujoco, dm_control, jax]"
# Ensure Xvfb or a display is available
uv run pytest tests/test_mujoco.py
```

**JAX Variants** (Linux/macOS only):
```bash
uv pip install ".[pytest, jax]"
uv run pytest tests/test_atari_jax_gymnasium.py
```

Sources: [.github/workflows/tests.yaml:27-29](), [.github/workflows/tests.yaml:64-66](), [.github/workflows/tests.yaml:126-131]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [cleanrl/sac_atari.py](cleanrl/sac_atari.py)
- [cleanrl_utils/buffers.py](cleanrl_utils/buffers.py)
- [cleanrl_utils/reproduce.py](cleanrl_utils/reproduce.py)
- [cleanrl_utils/resume.py](cleanrl_utils/resume.py)
- [cleanrl_utils/tuner.py](cleanrl_utils/tuner.py)
- [docs/advanced/optuna-dashboard-1.png](docs/advanced/optuna-dashboard-1.png)
- [docs/advanced/optuna-dashboard-2.png](docs/advanced/optuna-dashboard-2.png)
- [docs/advanced/optuna-results.png](docs/advanced/optuna-results.png)
- [docs/get-started/examples.md](docs/get-started/examples.md)
- [docs/rl-algorithms/sac.md](docs/rl-algorithms/sac.md)
- [docs/static/pre-commit.png](docs/static/pre-commit.png)
- [pyproject.toml](pyproject.toml)
- [requirements/requirements-cloud.txt](requirements/requirements-cloud.txt)
- [uv.lock](uv.lock)

</details>



This document explains the development workflow, project structure, dependency management, code quality tools, and shared utilities for CleanRL. It covers the technical setup required for contributing to the codebase, running tests locally, and understanding the CI/CD pipeline.

---

## Project Structure

CleanRL follows a flat, single-file implementation philosophy where each algorithm is self-contained. The project structure is organized to minimize abstraction layers while maintaining clear separation between algorithms, utilities, and infrastructure.

```mermaid
graph TB
    ROOT["Repository Root"]
    
    subgraph "Core Implementation"
        CLEANRL["cleanrl/"]
        PPO["cleanrl/ppo.py"]
        SAC_ATARI["cleanrl/sac_atari.py"]
        OTHER["cleanrl/dqn_*.py<br/>cleanrl/ddpg_*.py"]
    end
    
    subgraph "Shared Utilities"
        UTILS["cleanrl_utils/"]
        BUFFERS["cleanrl_utils/buffers.py"]
        TUNER["cleanrl_utils/tuner.py"]
        RESUME["cleanrl_utils/resume.py"]
        REPRODUCE["cleanrl_utils/reproduce.py"]
    end
    
    subgraph "Dependency & Config"
        PYPROJECT["pyproject.toml"]
        UVLOCK["uv.lock"]
        PRECOMMIT[".pre-commit-config.yaml"]
    end
    
    ROOT --> CLEANRL & UTILS & PYPROJECT
    CLEANRL --> PPO & SAC_ATARI & OTHER
    UTILS --> BUFFERS & TUNER & RESUME & REPRODUCE
    PYPROJECT --> UVLOCK & PRECOMMIT
```

**Directory and File Organization:**

| Directory/File | Purpose | Key Contents |
|---------------|---------|--------------|
| `cleanrl/` | Algorithm implementations | Single-file RL algorithms (PPO, DQN, SAC, etc.) |
| `cleanrl_utils/` | Shared utilities | `buffers.py`, `tuner.py`, `resume.py`, `reproduce.py` |
| `requirements/` | Exported dependencies | Autogenerated `.txt` files for various extras |
| `pyproject.toml` | Package configuration | Dependencies, metadata, and optional extras |
| `uv.lock` | Dependency lock file | Exact versions for reproducibility |

Sources: [pyproject.toml:1-95](), [cleanrl/sac_atari.py:1-25](), [cleanrl_utils/buffers.py:38-44]()

---

## Dependency Management with uv

CleanRL uses `uv` as its primary package manager. `uv` provides significantly faster installation times and robust environment management.

### Installation with Extras
The project defines several optional dependencies in `pyproject.toml` to keep the core installation lightweight while supporting diverse RL environments.

```bash
# Install with specific environment support
uv pip install ".[atari]"
uv pip install ".[mujoco,jax]"
uv pip install ".[optuna]"
```

### Dependency Categories
| Extra Key | Purpose | Key Packages |
|-----------|---------|--------------|
| `atari` | Atari game support | `ale-py`, `AutoROM`, `shimmy` |
| `jax` | JAX implementations | `jax`, `flax`, `optax` |
| `mujoco` | Physics simulation | `mujoco`, `imageio` |
| `optuna` | Hyperparameter tuning | `optuna`, `optuna-dashboard` |
| `cloud` | AWS deployment | `boto3`, `awscli` |

Sources: [pyproject.toml:28-75](), [uv.lock:1-23]()

---

## Code Quality and Pre-commit Hooks

To maintain high standards across single-file implementations, CleanRL uses `pre-commit` hooks. These are configured in `.pre-commit-config.yaml` to run formatting, linting, and dependency export checks.

### Pre-commit Workflow
1. **Formatting**: Uses `black` with a line length of 127 [ .pre-commit-config.yaml:16-22 ]().
2. **Import Sorting**: Uses `isort` with the black profile [ .pre-commit-config.yaml:8-15 ]().
3. **Upgrade**: Uses `pyupgrade` to ensure modern Python syntax [ .pre-commit-config.yaml:2-7 ]().
4. **Dependency Sync**: Automatically exports `requirements/*.txt` files using `uv-export` to ensure they match `pyproject.toml` [ .pre-commit-config.yaml:30-76 ]().

Sources: [.pre-commit-config.yaml:1-80](), [pyproject.toml:77-78]()

---

## Shared Utilities (cleanrl_utils)

While CleanRL emphasizes single-file algorithms, certain complex or boilerplate components are centralized in `cleanrl_utils` to improve maintainability.

### Buffers (`buffers.py`)
Provides `ReplayBuffer` and `RolloutBuffer` classes adapted from Stable Baselines3.
- **ReplayBuffer**: Used for off-policy algorithms like DQN and SAC. It handles sampling transitions `(s, a, s', r, d)` [ cleanrl_utils/buffers.py:56-62 ]().
- **RolloutBuffer**: Used for on-policy algorithms like PPO. It stores additional metadata like `advantages` and `log_probs` [ cleanrl_utils/buffers.py:47-53 ]().

### Hyperparameter Tuning (`tuner.py`)
The `Tuner` class integrates with **Optuna** to automate hyperparameter search.
- **Metric Aggregation**: Supports `average`, `median`, `max`, and `min` across multiple seeds [ cleanrl_utils/tuner.py:51-61 ]().
- **Weights & Biases Integration**: Logs tuning progress and best trials directly to W&B [ cleanrl_utils/tuner.py:75-83 ]().

### Data Flow: Tuner to Algorithm
```mermaid
graph LR
    TUNER["Tuner.tune()"] --> TRIAL["Optuna Trial"]
    TRIAL --> PARAMS["params_fn(trial)"]
    PARAMS --> RUNPY["runpy.run_path(script)"]
    RUNPY --> ALGO["cleanrl/algo.py"]
    ALGO --> TB["Tensorboard Event"]
    TB --> EVAL["event_accumulator"]
    EVAL --> TUNER
```
Sources: [cleanrl_utils/buffers.py:38-62](), [cleanrl_utils/tuner.py:24-70]()

---

## Development Workflow

### Coding Conventions
1. **Args Dataclass**: Every algorithm must use a `dataclass` for arguments, parsed via `tyro` [ cleanrl/sac_atari.py:27-75 ]().
2. **Layer Initialization**: Standardized `layer_init` function for consistent weight initialization [ cleanrl/sac_atari.py:102-106 ]().
3. **Seeding**: Manual seeding of `random`, `numpy`, and `torch` is mandatory at the start of the script [ cleanrl/sac_atari.py:195-199 ]().

### Reproducibility and Resuming
- **Resume**: `cleanrl_utils/resume.py` provides utilities to restart training from checkpoints.
- **Reproduce**: `cleanrl_utils/reproduce.py` helps in re-running experiments with identical seeds and configurations.

Sources: [cleanrl/sac_atari.py:27-201](), [cleanrl_utils/resume.py:1-10](), [cleanrl_utils/reproduce.py:1-10]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/issue_template.md](.github/issue_template.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [cleanrl_utils/benchmark.py](cleanrl_utils/benchmark.py)
- [cleanrl_utils/tuner.py](cleanrl_utils/tuner.py)
- [docs/advanced/optuna-dashboard-1.png](docs/advanced/optuna-dashboard-1.png)
- [docs/advanced/optuna-dashboard-2.png](docs/advanced/optuna-dashboard-2.png)
- [docs/advanced/optuna-results.png](docs/advanced/optuna-results.png)
- [docs/blog/.authors.yml](docs/blog/.authors.yml)
- [docs/blog/.meta.yml](docs/blog/.meta.yml)
- [docs/blog/index.md](docs/blog/index.md)
- [docs/cleanrl-supported-papers-projects.md](docs/cleanrl-supported-papers-projects.md)
- [docs/contribution.md](docs/contribution.md)
- [docs/get-started/benchmark-utility.md](docs/get-started/benchmark-utility.md)
- [docs/static/pre-commit.png](docs/static/pre-commit.png)

</details>



This guide explains how to contribute to CleanRL, a library focused on high-quality single-file implementations of reinforcement learning algorithms. It covers the development environment setup, contribution workflow, code standards, testing, benchmarking, and documentation processes required to successfully contribute to the project.

## Development Environment Setup

Before contributing to CleanRL, you'll need to set up your development environment properly.

### Prerequisites

* Python >=3.8,<3.11 (as specified in `pyproject.toml`)
* [uv](https://github.com/astral-sh/uv) - Fast Python package installer
* Git for version control

Sources:
- [CONTRIBUTING.md:1]()
- [docs/contribution.md:9-13]()

### Installation Steps

1. Clone the repository:

```bash
git clone https://github.com/vwxyzjn/cleanrl.git
cd cleanrl
```

2. Install uv (if not already installed).

3. Create a virtual environment and install dependencies:

```bash
uv venv
uv pip install "."
```

4. For specific environment support, install optional dependencies:

```bash
# For Atari environments
uv pip install ".[atari]"

# For MuJoCo environments
uv pip install ".[mujoco]"

# For JAX implementations
uv pip install ".[jax]"

# For documentation development
uv pip install ".[docs]"
```

5. Set up pre-commit hooks for code quality:

```bash
uv run pre-commit run --all-files
```

Sources:
- [docs/contribution.md:9-13]()
- [docs/contribution.md:41]()
- [.github/issue_template.md:5]()

### Pre-commit Hooks

CleanRL uses pre-commit hooks to ensure code quality. The hooks run automatically on `git commit`, but you can also run them manually.

The pre-commit checks include:
* **pyupgrade**: Upgrades syntax for newer versions of the language.
* **isort**: Sorts imported dependencies.
* **black**: Enforces uniform code style.
* **codespell**: Avoids common incorrect spelling.

Sources:
- [docs/contribution.md:31-42]()
- [.github/pull_request_template.md:15]()

## Contribution Workflow

The following diagram illustrates the contribution workflow for CleanRL:

```mermaid
flowchart TD
    A["Identify Issue/Feature"] --> B["Open GitHub Issue"]
    B --> C["Discuss Implementation Plan"]
    C --> D["Setup Development Environment"]
    D --> E["Implement Changes"]
    E --> F["Run Pre-commit Hooks"]
    F --> G["Write/Update Tests"]
    G --> H["Run Tests Locally"]
    H --> I["Create Pull Request"]
    
    subgraph "Performance-Impacting Changes"
        I --> J["Run Benchmarks"]
        J --> K["Perform RLops Analysis"]
        K --> L["Update Documentation with Results"]
    end
    
    subgraph "Non-Performance-Impacting Changes"
        I --> M["Update Documentation if Needed"]
    end
    
    L --> N["Code Review"]
    M --> N
    N --> O["Address Feedback"]
    O --> P["Merge PR"]
```

Sources:
- [docs/contribution.md:3-5]()
- [docs/contribution.md:50-68]()
- [.github/pull_request_template.md:1-21]()

### Types of Contributions

CleanRL categorizes contributions into two main types:

1. **Non-performance-impacting changes**: Changes that don't affect the algorithm's performance, such as:
   - Documentation fixes.
   - Variable renaming.
   - Removing unused code.

2. **Performance-impacting changes**: Changes that influence the algorithm's performance, such as:
   - Modification to hyperparameters (e.g., `gamma` in PPO).
   - Bug fixes in the training logic.
   - New algorithm implementations.

Sources:
- [docs/contribution.md:60-66]()
- [.github/pull_request_template.md:5-9]()

### Opening Issues

Before making significant contributions, start by opening an issue using the `issue_template.md` to discuss your proposed changes. This ensures alignment with the project's goals.

Sources:
- [docs/contribution.md:53-56]()
- [.github/issue_template.md:1-25]()

## RLops Process for Performance-Impacting Changes

For contributions that impact algorithm performance, CleanRL uses the "RLops" process to ensure quality and prevent regressions.

```mermaid
flowchart TD
    subgraph "RLops Process"
        A["1. Run Benchmark Experiments"] --> B["2. Regression Check"]
        B --> C["3. Update Documentation"]
        C --> D["4. Update Test Cases"]
        D --> E["5. Merge PR"]
    end
    
    A1["Create PR Branch"] --> A
    
    subgraph "Benchmark Execution"
        A --> A2["cleanrl_utils.benchmark"]
        A2 --> A3["Auto-tag with PR number"]
        A3 --> A4["Submit to W&B"]
    end
    
    subgraph "Regression Analysis"
        B --> B1["openrlbenchmark.rlops"]
        B1 --> B2["Check runtime metrics"]
        B2 --> B3["Check episodic return"]
        B3 --> B4["Generate reports"]
    end
```

Sources:
- [docs/contribution.md:69-72]()
- [cleanrl_utils/benchmark.py:13-37]()

### Running Benchmarks

To run benchmark experiments, use the `cleanrl_utils.benchmark` utility. This script automatically invokes an `--autotag` feature to tag experiments with git information and PR numbers.

```bash
xvfb-run -a python -m cleanrl_utils.benchmark \
    --env-ids HalfCheetah-v4 Walker2d-v4 \
    --command "uv run python cleanrl/ddpg_continuous_action.py --track --capture_video" \
    --num-seeds 3 \
    --workers 1
```

Sources:
- [docs/contribution.md:76-90]()
- [cleanrl_utils/benchmark.py:54-87]()
- [docs/get-started/benchmark-utility.md:9-48]()

### Regression Check

Verify performance using the `openrlbenchmark.rlops` CLI:

```bash
python -m openrlbenchmark.rlops \
    --filters '?we=openrlbenchmark&wpn=cleanrl&ceik=env_id&cen=exp_name&metric=charts/episodic_return' \
        'ddpg_continuous_action?tag=pr-299' \
        'ddpg_continuous_action?tag=rlops-pilot' \
    --output-filename compare \
    --scan-history \
    --report
```

Sources:
- [docs/contribution.md:93-104]()
- [.github/pull_request_template.md:26-32]()

## Testing System

CleanRL uses `pytest` for unit and integration testing.

### Running Tests Locally

To run the tests locally, ensure you have all extras installed:

```bash
uv run install --all-extras
uv run pytest tests/.
```

Sources:
- [docs/contribution.md:22-27]()

## Hyperparameter Tuning

CleanRL provides a `Tuner` class in `cleanrl_utils/tuner.py` for automated hyperparameter search using **Optuna**.

| Feature | Description |
| :--- | :--- |
| **Storage** | Defaults to `sqlite:///cleanrl_hpopt.db` [cleanrl_utils/tuner.py:36]() |
| **Aggregation** | Supports `average`, `median`, `max`, `min` [cleanrl_utils/tuner.py:52-61]() |
| **Pruning** | Integrated with Optuna's `trial.should_prune()` [cleanrl_utils/tuner.py:119]() |
| **Logging** | Integrates with W&B for study tracking [cleanrl_utils/tuner.py:75-83]() |

Sources:
- [cleanrl_utils/tuner.py:24-69]()
- [cleanrl_utils/tuner.py:72-128]()

## Documentation

CleanRL uses `mkdocs` for documentation.

### Building Documentation

To build and serve the documentation locally:

```bash
uv pip install ".[docs]"
uv run mkdocs serve
```

Sources:
- [docs/contribution.md:9-19]()

## Pull Request Checklist

When submitting a PR, follow the checklist in the `pull_request_template.md`:

1.  **General**: Summary of changes and type of change (Bug fix, New feature, etc.).
2.  **Quality**: Ensure `pre-commit run --all-files` passes.
3.  **Documentation**: Update `mkdocs` and explain note-worthy implementation details.
4.  **Performance**: If applicable, include W&B learning curves and regression tables.

Sources:
- [.github/pull_request_template.md:1-34]()
- [docs/contribution.md:14-19]()

## License and Attribution

Contributions are licensed under the **MIT License**. If you adapt code from other repositories (e.g., `sfujim/TD3` or `haarnoja/sac`), you must include the appropriate copyright notices in the code and `LICENSE` file.

Sources:
- [LICENSE:1-21]()
- [LICENSE:26-74]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/utils_test.yaml](.github/workflows/utils_test.yaml)
- [README.md](README.md)
- [benchmark/ppg.sh](benchmark/ppg.sh)
- [cleanrl/c51.py](cleanrl/c51.py)
- [cleanrl/c51_atari.py](cleanrl/c51_atari.py)
- [cleanrl/ddpg_continuous_action.py](cleanrl/ddpg_continuous_action.py)
- [cleanrl/ddpg_continuous_action_jax.py](cleanrl/ddpg_continuous_action_jax.py)
- [cleanrl/dqn.py](cleanrl/dqn.py)
- [cleanrl/dqn_atari.py](cleanrl/dqn_atari.py)
- [cleanrl/dqn_atari_jax.py](cleanrl/dqn_atari_jax.py)
- [cleanrl/dqn_jax.py](cleanrl/dqn_jax.py)
- [cleanrl/ppo.py](cleanrl/ppo.py)
- [cleanrl/ppo_continuous_action.py](cleanrl/ppo_continuous_action.py)
- [cleanrl/sac_continuous_action.py](cleanrl/sac_continuous_action.py)
- [cleanrl/td3_continuous_action.py](cleanrl/td3_continuous_action.py)
- [cleanrl/td3_continuous_action_jax.py](cleanrl/td3_continuous_action_jax.py)
- [docs/get-started/installation.md](docs/get-started/installation.md)
- [docs/index.md](docs/index.md)
- [pyproject.toml](pyproject.toml)
- [requirements/requirements-cloud.txt](requirements/requirements-cloud.txt)

</details>



This glossary provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the CleanRL project. It is designed to help onboarding engineers navigate the unique "single-file" architecture and reinforcement learning (RL) specific implementations.

## Core Project Concepts

### Single-file Implementation
The central philosophy of CleanRL. Every detail of an algorithm variant is contained within one standalone script (e.g., `ppo_atari.py`). This includes the neural network architecture, environment setup, and the training loop [README.md:19-21](). This approach prioritizes readability and easy debugging over modularity [README.md:40-41]().

### Args Dataclass Pattern
CleanRL uses a `dataclass` named `Args` at the top of every script to define hyperparameters and experiment settings [cleanrl/ppo.py:17-80](). These are automatically parsed from the command line using `tyro` [cleanrl/ppo.py:130]().

### Track (WandB)
A boolean flag in the `Args` dataclass. When `--track` is toggled, the experiment logs metrics, hyperparameters, and system information to Weights & Biases (WandB) [cleanrl/ppo.py:27-32]().

### SPS (Steps Per Second)
A common performance metric in CleanRL scripts, calculated by dividing the total global steps by the elapsed time. It measures the throughput of the training implementation [cleanrl/ppo.py:321]().

---

## RL Domain Concepts in Code

### Vectorized Environments
CleanRL utilizes `gymnasium.vector` to run multiple environment instances in parallel. This is typically managed via `SyncVectorEnv` or `AsyncVectorEnv` [cleanrl/ppo.py:162-164]().

### GAE (Generalized Advantage Estimation)
A method for calculating advantages used in policy gradient methods like PPO. It balances bias and variance using a `gae_lambda` hyperparameter [cleanrl/ppo.py:51-52]().

### Replay Buffer
A data structure used in off-policy algorithms (DQN, SAC, DDPG) to store and sample past transitions `(s, a, r, s', done)`. In CleanRL, this is implemented in `cleanrl_utils.buffers.ReplayBuffer` [cleanrl/dqn.py:16-16]().

### Target Network
A copy of the main neural network used in Q-learning (DQN, TD3) to stabilize training. It is updated periodically or via "soft" updates controlled by `tau` [cleanrl/dqn.py:57-60]().

### Entropy Tuning (Autotune)
Specifically used in Soft Actor-Critic (SAC). It automatically adjusts the temperature parameter $\alpha$ to match a `target_entropy` [cleanrl/sac_continuous_action.py:65-66]().

---

## Code-to-Entity Mapping

The following diagram illustrates how high-level RL concepts map to specific classes and variables within a CleanRL script (using `ppo.py` and `dqn.py` as primary references).

### Diagram: Algorithm Structure Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        HParams["Hyperparameters"]
        Env["Environment Factory"]
        Net["Neural Network"]
        Step["Training Iteration"]
        Store["Experience Storage"]
    end

    subgraph "Code Entity Space"
        HParams -->|Defined in| Args["class Args (dataclass)"]
        Env -->|Created by| make_env["def make_env()"]
        Net -->|Inherits from| Agent["class Agent(nn.Module)"]
        Net -->|Inherits from| QNet["class QNetwork(nn.Module)"]
        Step -->|Looping over| global_step["for global_step in range(...)"]
        Store -->|Rollout Buffer| obs_var["obs = torch.zeros(...)"]
        Store -->|Off-policy| RB["ReplayBuffer class"]
    end

    Args --- [cleanrl/ppo.py:18-80]()
    make_env --- [cleanrl/ppo.py:81-91]()
    Agent --- [cleanrl/ppo.py:100-127]()
    QNet --- [cleanrl/dqn.py:91-103]()
    RB --- [cleanrl/dqn.py:152-158]()
```

### Diagram: Data Flow in PPO Implementation
This diagram shows how data flows through the entities defined in `ppo.py`.

```mermaid
graph LR
    subgraph "Environment Interaction"
        envs["envs (SyncVectorEnv)"]
        next_obs["next_obs"]
    end

    subgraph "Storage (Rollout)"
        obs_buf["obs buffer"]
        act_buf["actions buffer"]
        rew_buf["rewards buffer"]
    end

    subgraph "Optimization"
        agent["Agent (Actor-Critic)"]
        opt["optimizer (Adam)"]
    end

    envs -->|step| next_obs
    next_obs -->|stored in| obs_buf
    agent -->|get_action_and_value| act_buf
    obs_buf -->|minibatch| agent
    agent -->|loss.backward| opt
    opt -->|updates| agent

    envs --- [cleanrl/ppo.py:162]()
    agent --- [cleanrl/ppo.py:100]()
    obs_buf --- [cleanrl/ppo.py:171]()
    opt --- [cleanrl/ppo.py:168]()
```

---

## Technical Abbreviations

| Abbreviation | Full Term | Context in Code |
| :--- | :--- | :--- |
| **PPO** | Proximal Policy Optimization | `ppo.py`, `ppo_atari.py` [cleanrl/ppo.py:1]() |
| **DQN** | Deep Q-Network | `dqn.py`, `dqn_atari.py` [cleanrl/dqn.py:1]() |
| **SAC** | Soft Actor-Critic | `sac_continuous_action.py` [cleanrl/sac_continuous_action.py:1]() |
| **TD3** | Twin Delayed DDPG | `td3_continuous_action.py` [cleanrl/td3_continuous_action.py:1]() |
| **GAE** | Generalized Advantage Estimation | Advantage calculation logic [cleanrl/ppo.py:218-235]() |
| **KL** | Kullback–Leibler Divergence | Used for early stopping in PPO [cleanrl/ppo.py:69-70]() |
| **VF** | Value Function | Critic network coefficient `vf_coef` [cleanrl/ppo.py:65-66]() |

---

## Environment Wrappers

CleanRL uses several standard and custom wrappers to preprocess environment data, particularly for Atari games.

*   **RecordEpisodeStatistics**: Gym wrapper that tracks episodic return and length, logged via `writer.add_scalar` [cleanrl/ppo.py:88]().
*   **NoopResetEnv**: Resets the environment with a random number of no-op actions to provide different starting states [cleanrl/dqn_atari.py:91]().
*   **MaxAndSkipEnv**: Returns only every `skip`-th frame and the max of the last two frames [cleanrl/dqn_atari.py:92]().
*   **EpisodicLifeEnv**: Signals "done" when a life is lost in Atari games [cleanrl/dqn_atari.py:93]().
*   **FrameStack**: Stacks $N$ recent frames to provide temporal information to the agent [cleanrl/dqn_atari.py:99]().

**Sources:**
- [README.md:1-41]()
- [cleanrl/ppo.py:17-195]()
- [cleanrl/dqn.py:16-188]()
- [cleanrl/dqn_atari.py:82-126]()
- [cleanrl/sac_continuous_action.py:19-151]()
- [cleanrl/td3_continuous_action.py:19-132]()