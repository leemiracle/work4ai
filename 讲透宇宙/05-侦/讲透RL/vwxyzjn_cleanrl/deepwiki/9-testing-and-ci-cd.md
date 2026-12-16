<!-- source: DeepWiki mcp.deepwiki.com · repo vwxyzjn/cleanrl · page 9 Testing and CI/CD · fetched 2026-11-13 -->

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

