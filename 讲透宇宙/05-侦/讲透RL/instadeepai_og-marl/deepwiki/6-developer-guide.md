<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/og-marl · page 6 Developer Guide · fetched 2026-12-07 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [og_marl/wrapped_environments/__init__.py](og_marl/wrapped_environments/__init__.py)
- [og_marl/wrapped_environments/base.py](og_marl/wrapped_environments/base.py)
- [og_marl/wrapped_environments/flatland_wrapper.py](og_marl/wrapped_environments/flatland_wrapper.py)
- [og_marl/wrapped_environments/mpe_omar.py](og_marl/wrapped_environments/mpe_omar.py)

</details>



This guide provides resources and information for developers contributing to or extending OG-MARL. It covers the development environment setup, code quality standards, testing procedures, and documentation infrastructure.

For information about using OG-MARL as an end-user (downloading datasets, training systems), see the [Quick Start Guide](#1.2). For API reference documentation, see [API Reference](#7).

---

## Purpose and Scope

This Developer Guide is intended for:

- **Contributors**: Developers adding new features, algorithms, or environments to OG-MARL
- **Maintainers**: Team members managing code quality, releases, and infrastructure
- **Extenders**: Researchers building custom systems on top of OG-MARL's infrastructure

The guide covers:
- Project structure and organization
- Development environment setup and Docker configuration
- Code quality standards and testing workflows
- Documentation system and automated generation tools

Detailed information for each area is provided in the child pages:
- [Development Environment Setup](#6.1): Virtual environments and dependencies
- [Docker Environment](#6.2): Containerized development with CUDA support
- [Code Quality and Testing](#6.3): Linters, formatters, and CI/CD
- [Documentation System](#6.4): MkDocs, dataset cards, and GitHub Pages deployment

Sources: [Dockerfile:1-53]()

---

## Project Structure

OG-MARL is organized into distinct modules with clear separation of concerns:

```mermaid
graph TB
    subgraph "Repository Root"
        Docker["Dockerfile<br/>CUDA 12.0 + Ubuntu 22.04"]
        Setup["setup.py<br/>pyproject.toml"]
        RunExps["run_exps.py<br/>CLI entry point"]
    end
    
    subgraph "og_marl Package"
        Envs["wrapped_environments/<br/>Environment wrappers"]
        CustomEnvs["custom_environments/<br/>Environment implementations"]
        Systems["tf2/, jax/, torch/<br/>Training systems"]
        VaultUtils["vault_utils/<br/>Dataset management"]
        Loggers["loggers/<br/>Logging infrastructure"]
        ReplayBuffers["replay_buffers/<br/>Buffer implementations"]
    end
    
    subgraph "Installation Scripts"
        InstallEnvs["install_environments/<br/>smacv1.sh, smacv2.sh<br/>mamujoco.sh, flatland.sh<br/>pettingzoo.sh"]
    end
    
    subgraph "Documentation"
        Docs["docs/<br/>Markdown files"]
        MkDocs["mkdocs.yml<br/>Site configuration"]
        Notebooks["examples/<br/>Jupyter notebooks"]
    end
    
    subgraph "Configuration"
        Baselines["baselines/<br/>Hydra configs"]
        PreCommit[".pre-commit-config.yaml<br/>Code quality hooks"]
        GitHub[".github/workflows/<br/>CI/CD pipelines"]
    end
    
    Docker --> Setup
    Setup --> Envs
    Setup --> Systems
    Setup --> VaultUtils
    
    InstallEnvs --> Envs
    
    Docs --> MkDocs
    Notebooks --> Docs
    
    Baselines --> RunExps
    RunExps --> Systems
```

**Directory Breakdown:**

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `og_marl/wrapped_environments/` | Environment wrappers implementing `BaseEnvironment` | `base.py`, `flatland_wrapper.py`, `smac_*.py`, `mamujoco_*.py` |
| `og_marl/custom_environments/` | Custom environment implementations | MPE, RWARE environments |
| `og_marl/tf2/`, `og_marl/jax/`, `og_marl/torch/` | Framework-specific training systems | IDDPG, IQL, MADDPG, QMIX, Oryx, BC, MAICQ |
| `og_marl/vault_utils/` | Dataset download, analysis, manipulation | `download.py`, `analyse.py`, `subsample.py` |
| `og_marl/loggers/` | Logging infrastructure | `base_logger.py`, `terminal_logger.py`, `wandb_logger.py` |
| `og_marl/replay_buffers/` | Experience replay implementations | `flashbax_buffer.py` |
| `install_environments/` | Environment installation scripts | Shell scripts for each environment |
| `baselines/` | Hydra configuration files | Task, system, and network configs |
| `docs/` | Documentation source | Markdown files, dataset cards |
| `examples/` | Jupyter notebooks | API demos, analysis examples |

Sources: [Dockerfile:27-31]()

---

## Base Environment Interface

All environment wrappers in OG-MARL implement the `BaseEnvironment` interface, which provides a standardized API for multi-agent interactions:

```mermaid
graph TB
    subgraph "BaseEnvironment Interface"
        Base["BaseEnvironment<br/>base.py"]
        ResetSig["reset() → Tuple[Observations, Info]"]
        StepSig["step(actions) → StepReturn"]
        RenderSig["render() → Any"]
        GetStats["get_stats() → Dict"]
    end
    
    subgraph "Type Definitions"
        Obs["Observations = Dict[str, np.ndarray]"]
        Rewards["Rewards = Dict[str, np.ndarray]"]
        Terminals["Terminals = Dict[str, np.ndarray]"]
        Truncations["Truncations = Dict[str, np.ndarray]"]
        Info["Info = Dict[str, Any]"]
        StepReturn["StepReturn = Tuple[<br/>NextObservations,<br/>Rewards,<br/>Terminals,<br/>Truncations,<br/>Info]"]
    end
    
    subgraph "Concrete Implementations"
        SMAC["SMACv1, SMACv2<br/>smacv1.py, smacv2.py"]
        MAMuJoCo["MAMuJoCo variants<br/>mamujoco_*.py"]
        Flatland["Flatland<br/>flatland_wrapper.py"]
        RWARE["RWARE<br/>rware_wrapper.py"]
        PettingZoo["PettingZoo<br/>pettingzoo_wrapper.py"]
        MPE["MPE-OMAR<br/>mpe_omar.py"]
    end
    
    Base --> ResetSig
    Base --> StepSig
    Base --> RenderSig
    Base --> GetStats
    
    ResetSig --> Obs
    ResetSig --> Info
    StepSig --> StepReturn
    StepReturn --> Obs
    StepReturn --> Rewards
    StepReturn --> Terminals
    StepReturn --> Truncations
    StepReturn --> Info
    
    Base --> SMAC
    Base --> MAMuJoCo
    Base --> Flatland
    Base --> RWARE
    Base --> PettingZoo
    Base --> MPE
```

**Key Patterns:**

1. **Agent Identification**: Environments maintain a list of agent IDs as strings (e.g., `["0", "1", "2"]`), used as dictionary keys
2. **Observations**: Each agent receives its own observation as `np.ndarray`
3. **Info Dictionary**: Contains auxiliary information like global state, legal actions, and environment-specific metadata
4. **Terminal vs Truncation**: Separate flags distinguish episode completion (terminal) from time limits (truncation)

**Example Implementation Pattern:**

The `Flatland` wrapper demonstrates the standard implementation pattern:

- **Initialization** [og_marl/wrapped_environments/flatland_wrapper.py:74-117](): Sets up environment, defines action/observation spaces, creates info spec
- **Reset** [og_marl/wrapped_environments/flatland_wrapper.py:123-136](): Returns observations and info dictionary with state and legal actions
- **Step** [og_marl/wrapped_environments/flatland_wrapper.py:138-171](): Processes actions, returns five-tuple with observations, rewards, terminals, truncations, and info
- **Helper Methods** [og_marl/wrapped_environments/flatland_wrapper.py:173-228](): Environment-specific utilities for legal actions, state representation, and observation conversion

Sources: [og_marl/wrapped_environments/base.py:1-76](), [og_marl/wrapped_environments/flatland_wrapper.py:74-228](), [og_marl/wrapped_environments/mpe_omar.py:12-71]()

---

## Development Workflow

The typical development workflow follows this sequence:

```mermaid
graph LR
    subgraph "1. Setup"
        Clone["Clone Repository<br/>git clone"]
        VenvOrDocker["Choose Environment<br/>Virtual Env or Docker"]
        InstallDeps["Install Dependencies<br/>pip install -e ."]
    end
    
    subgraph "2. Development"
        Branch["Create Branch<br/>git checkout -b feature"]
        Code["Write Code<br/>Implement feature"]
        PreCommit["Pre-commit Hooks<br/>Auto-format"]
    end
    
    subgraph "3. Testing"
        LocalTest["Run Tests<br/>pytest"]
        Lint["Run Linters<br/>flake8, mypy"]
        Manual["Manual Testing<br/>Run experiments"]
    end
    
    subgraph "4. Documentation"
        Docstrings["Add Docstrings<br/>Google style"]
        UpdateDocs["Update Markdown<br/>docs/ folder"]
        GenCards["Generate Cards<br/>if dataset changes"]
    end
    
    subgraph "5. Submit"
        Push["Push Branch<br/>git push"]
        PR["Create PR<br/>GitHub"]
        CI["CI/CD Checks<br/>GitHub Actions"]
    end
    
    Clone --> VenvOrDocker
    VenvOrDocker --> InstallDeps
    InstallDeps --> Branch
    Branch --> Code
    Code --> PreCommit
    PreCommit --> LocalTest
    LocalTest --> Lint
    Lint --> Manual
    Manual --> Docstrings
    Docstrings --> UpdateDocs
    UpdateDocs --> GenCards
    GenCards --> Push
    Push --> PR
    PR --> CI
```

**Development Checklist:**

| Phase | Action | Command/Tool |
|-------|--------|--------------|
| Setup | Clone repository | `git clone https://github.com/instadeepai/og-marl` |
| Setup | Install development dependencies | `pip install -e .` + environment scripts |
| Setup | Install pre-commit hooks | `pre-commit install` |
| Development | Create feature branch | `git checkout -b feature-name` |
| Development | Write code with type hints | Use `mypy`-compatible annotations |
| Testing | Run unit tests | `pytest` (when available) |
| Testing | Check formatting | `black .` and `isort .` |
| Testing | Run linters | `flake8` and `mypy` |
| Documentation | Add/update docstrings | Google-style format |
| Documentation | Update markdown docs | Edit files in `docs/` |
| Submission | Push and create PR | GitHub workflow |
| Submission | Pass CI checks | Automated via GitHub Actions |

Sources: [Dockerfile:1-53]()

---

## Docker Development Environment

OG-MARL provides a Docker-based development environment for consistent, reproducible builds:

```mermaid
graph TB
    subgraph "Base Image"
        CUDA["nvidia/cuda:12.0.1-cudnn8-runtime-ubuntu22.04"]
    end
    
    subgraph "System Dependencies"
        Python["Python 3.9<br/>from deadsnakes PPA"]
        SystemPkgs["System Packages<br/>opencv, swig, ffmpeg<br/>git, unzip, wget<br/>mesa, glfw, patchelf"]
    end
    
    subgraph "Python Environment"
        Venv["Virtual Environment<br/>/og-marl"]
        CoreDeps["Core Dependencies<br/>pip install -e ."]
        Flashbax["flashbax==0.1.2"]
    end
    
    subgraph "Optional Environments (Commented)"
        SC2["StarCraft II<br/>smacv1.sh, smacv2.sh<br/>SC2PATH env var"]
        MuJoCo["MuJoCo<br/>mamujoco.sh<br/>LD_LIBRARY_PATH"]
        Other["PettingZoo<br/>Flatland<br/>pettingzoo.sh, flatland.sh"]
    end
    
    subgraph "Working Directory"
        AppFolder["/home/app/og-marl"]
        CodeMount["Mounted Code<br/>./og_marl, ./install_environments<br/>setup.py, run_exps.py"]
    end
    
    CUDA --> Python
    Python --> SystemPkgs
    SystemPkgs --> Venv
    Venv --> CoreDeps
    CoreDeps --> Flashbax
    
    Flashbax -.Optional.-> SC2
    Flashbax -.Optional.-> MuJoCo
    Flashbax -.Optional.-> Other
    
    Venv --> AppFolder
    AppFolder --> CodeMount
```

**Key Configuration Points:**

1. **Base Image** [Dockerfile:1](): NVIDIA CUDA 12.0.1 with cuDNN 8 on Ubuntu 22.04
2. **Python Version** [Dockerfile:7-15](): Python 3.9 installed from deadsnakes PPA, configured as default
3. **Virtual Environment** [Dockerfile:13](): Created at `/og-marl` and activated via ENV variables
4. **Working Directory** [Dockerfile:25](): Set to `/home/app/og-marl`
5. **Dependencies** [Dockerfile:34-36](): Core package installed in editable mode with Flashbax
6. **Optional Environments** [Dockerfile:38-48](): Installation scripts commented out, uncomment as needed

**Environment Variables:**

| Variable | Value | Purpose |
|----------|-------|---------|
| `DEBIAN_FRONTEND` | `noninteractive` | Prevent interactive prompts during install |
| `PYTHONUNBUFFERED` | `1` | Ensure Python output is not buffered |
| `VIRTUAL_ENV` | `/og-marl` | Virtual environment location |
| `PATH` | `/og-marl/bin:$PATH` | Include venv binaries in PATH |
| `SC2PATH` | `~/StarCraftII` | StarCraft II installation path (when enabled) |
| `LD_LIBRARY_PATH` | MuJoCo paths | MuJoCo library paths (when enabled) |
| `SUPPRESS_GR_PROMPT` | `1` | Suppress MuJoCo graphics prompt |

For detailed Docker usage instructions, see [Docker Environment](#6.2).

Sources: [Dockerfile:1-53]()

---

## Code Organization Patterns

OG-MARL follows consistent patterns across its codebase:

### 1. Environment Wrapper Pattern

All environment wrappers follow the same structure:

```mermaid
graph TB
    subgraph "Wrapper Structure"
        Init["__init__(scenario, **kwargs)<br/>Initialize underlying env<br/>Set num_agents, agents list<br/>Define action/observation spaces<br/>Create info_spec"]
        
        Reset["reset() → ResetReturn<br/>Call underlying env.reset()<br/>Process observations<br/>Compute legal actions<br/>Build state representation<br/>Return (observations, info)"]
        
        Step["step(actions) → StepReturn<br/>Convert action format<br/>Call underlying env.step()<br/>Process observations/rewards<br/>Compute terminals/truncations<br/>Build info dict<br/>Return five-tuple"]
        
        Helpers["Helper Methods<br/>_get_legal_actions()<br/>_make_state_representation()<br/>_convert_observations()"]
        
        GetAttr["__getattr__(name)<br/>Expose underlying env attributes"]
    end
    
    Init --> Reset
    Reset --> Step
    Step --> Helpers
    Helpers --> GetAttr
```

**Example: Flatland Wrapper**

- `__init__` [flatland_wrapper.py:75-117](): Creates `RailEnv`, sets up tree observation builder, defines spaces
- `reset` [flatland_wrapper.py:123-136](): Resets environment, builds observations and state
- `step` [flatland_wrapper.py:138-171](): Processes actions, handles rewards, checks termination
- `_get_legal_actions` [flatland_wrapper.py:173-189](): Computes action masks based on agent state
- `_make_state_representation` [flatland_wrapper.py:191-209](): Builds global state from agent positions
- `_convert_observations` [flatland_wrapper.py:211-228](): Normalizes tree observations and adds agent state

### 2. Type Annotation Pattern

All modules use consistent type annotations defined in `base.py`:

```python
Observations = Dict[str, np.ndarray]
NextObservations = Observations
Rewards = Dict[str, np.ndarray]
Terminals = Dict[str, np.ndarray]
Truncations = Dict[str, np.ndarray]
Info = Dict[str, Any]

ResetReturn = Tuple[Observations, Info]
StepReturn = Tuple[NextObservations, Rewards, Terminals, Truncations, Info]
```

These types are imported and used throughout the codebase for consistency and type safety [base.py:22-30]().

### 3. Agent Dictionary Pattern

All multi-agent operations use dictionaries keyed by agent ID strings:

```python
agents = ["0", "1", "2"]  # List of agent IDs
observations = {agent: np.ndarray(...) for agent in agents}
actions = {agent: action_array for agent in agents}
rewards = {agent: reward_value for agent in agents}
```

This pattern enables heterogeneous agents and consistent indexing across all systems.

Sources: [og_marl/wrapped_environments/base.py:15-76](), [og_marl/wrapped_environments/flatland_wrapper.py:74-228](), [og_marl/wrapped_environments/mpe_omar.py:12-71]()

---

## Adding New Components

### Adding a New Environment

To add a new environment to OG-MARL:

```mermaid
graph LR
    subgraph "1. Create Wrapper"
        Inherit["Inherit from<br/>BaseEnvironment"]
        Implement["Implement reset()<br/>and step()"]
        DefineSpaces["Define action_spaces<br/>observation_spaces<br/>info_spec"]
    end
    
    subgraph "2. Register Environment"
        Factory["Add to get_environment()<br/>in environment_factory.py"]
        ImportStmt["Add import statement"]
        MatchCase["Add case to routing logic"]
    end
    
    subgraph "3. Installation"
        InstallScript["Create install script<br/>install_environments/myenv.sh"]
        Dockerfile["Add to Dockerfile<br/>(commented)"]
        Docs["Document dependencies<br/>in docs/"]
    end
    
    subgraph "4. Configuration"
        Configs["Create Hydra configs<br/>baselines/task/myenv/"]
        TaskYAML["Define scenarios<br/>task.yaml files"]
    end
    
    Inherit --> Implement
    Implement --> DefineSpaces
    DefineSpaces --> Factory
    Factory --> ImportStmt
    ImportStmt --> MatchCase
    MatchCase --> InstallScript
    InstallScript --> Dockerfile
    Dockerfile --> Docs
    Docs --> Configs
    Configs --> TaskYAML
```

**Checklist:**

1. Create wrapper class in `og_marl/wrapped_environments/myenv_wrapper.py`
2. Implement `BaseEnvironment` interface with proper type annotations
3. Add import and routing logic to environment factory
4. Create installation script in `install_environments/myenv.sh`
5. Add commented section to `Dockerfile`
6. Create Hydra configuration files in `baselines/task/myenv/`
7. Document the environment in `docs/` markdown files
8. Add unit tests (if test infrastructure exists)

### Adding a New Training System

To add a new training algorithm:

```mermaid
graph LR
    subgraph "1. Choose Framework"
        TF2["TensorFlow 2<br/>og_marl/tf2/"]
        JAX["JAX<br/>og_marl/jax/"]
        Torch["PyTorch<br/>og_marl/torch/"]
    end
    
    subgraph "2. Implement System"
        BaseClass["Inherit from<br/>Base*System"]
        Networks["Define networks<br/>policies, critics"]
        Training["Implement train()<br/>and update()"]
        Logging["Add logging calls"]
    end
    
    subgraph "3. Configuration"
        SystemConfig["Create system config<br/>baselines/system/mysystem.yaml"]
        NetworkConfig["Create network configs<br/>baselines/network/mysystem/"]
        Defaults["Set default hyperparameters"]
    end
    
    subgraph "4. Integration"
        RunExps["Add to run_exps.py<br/>system routing"]
        Test["Test on simple scenario"]
        Baseline["Run baseline experiments"]
    end
    
    TF2 --> BaseClass
    JAX --> BaseClass
    Torch --> BaseClass
    BaseClass --> Networks
    Networks --> Training
    Training --> Logging
    Logging --> SystemConfig
    SystemConfig --> NetworkConfig
    NetworkConfig --> Defaults
    Defaults --> RunExps
    RunExps --> Test
    Test --> Baseline
```

**Key Requirements:**

1. Inherit from framework-specific base system class
2. Implement network architectures compatible with framework
3. Use `FlashbaxReplayBuffer` or framework-specific buffer
4. Integrate with logging infrastructure (terminal, WandB, JSON)
5. Support Hydra configuration for all hyperparameters
6. Document algorithm and provide baseline results

Sources: [Dockerfile:27-48]()

---

## Development Tools Reference

### Pre-commit Hooks

OG-MARL uses pre-commit hooks for automatic code formatting:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `black` | Code formatting | `.pre-commit-config.yaml` |
| `isort` | Import sorting | `.pre-commit-config.yaml` |
| `flake8` | Linting | `.pre-commit-config.yaml` |
| `mypy` | Type checking | `.pre-commit-config.yaml` |

Install with: `pre-commit install`

Run manually: `pre-commit run --all-files`

For detailed information, see [Code Quality and Testing](#6.3).

### CI/CD Pipeline

GitHub Actions automatically run checks on all pull requests:

| Workflow | File | Purpose |
|----------|------|---------|
| Tests and Linters | `.github/workflows/tests_linters.yml` | Run pytest, flake8, mypy |
| Documentation | `.github/workflows/ghp.yml` | Build and deploy MkDocs site |

For detailed information, see [Code Quality and Testing](#6.3).

### Documentation Generation

Automated documentation tools:

| Tool | Purpose | Location |
|------|---------|----------|
| MkDocs | Site generation | `mkdocs.yml` |
| Dataset card generator | Auto-generate dataset documentation | Jupyter notebook in `examples/` |
| Plot generator | Batch-generate visualizations | Jupyter notebook in `examples/` |

For detailed information, see [Documentation System](#6.4).

---

## Common Development Tasks

### Running Experiments Locally

```bash
# Run with default config
python run_exps.py

# Override specific parameters
python run_exps.py task.source=og_marl task.env=smac task.scenario=3m system.name=iql

# Use specific config file
python run_exps.py --config-name my_config
```

### Downloading and Analyzing Datasets

```python
from og_marl import download_and_unzip_vault, analyse_vault

# Download dataset
download_and_unzip_vault(source="og_marl", env="smac", scenario="3m", dataset_id="Good")

# Analyze dataset
analyse_vault(source="og_marl", env="smac", scenario="3m", dataset_id="Good")
```

### Testing Environment Wrapper

```python
from og_marl.environments import get_environment

# Create environment
env = get_environment(source="smac", env_name="smac_v1", scenario="3m")

# Test reset
observations, info = env.reset()
print(f"Agents: {env.agents}")
print(f"Observation keys: {observations.keys()}")
print(f"Info keys: {info.keys()}")

# Test step
actions = {agent: env.action_spaces[agent].sample() for agent in env.agents}
next_obs, rewards, terminals, truncations, info = env.step(actions)
```

### Creating Custom Training Loop

```python
from og_marl.replay_buffers import FlashbaxReplayBuffer
from og_marl.loggers import TerminalLogger

# Initialize components
buffer = FlashbaxReplayBuffer(...)
logger = TerminalLogger()

# Training loop
for episode in range(num_episodes):
    obs, info = env.reset()
    done = False
    
    while not done:
        actions = system.select_actions(obs, info)
        next_obs, rewards, terminals, truncations, info = env.step(actions)
        
        # Add to buffer
        buffer.add(obs, actions, rewards, next_obs, terminals)
        
        # Train
        if buffer.can_sample():
            batch = buffer.sample()
            metrics = system.train(batch)
            logger.write(metrics)
        
        obs = next_obs
        done = all(terminals.values())
```

Sources: [og_marl/wrapped_environments/base.py:33-55]()

---

## Best Practices

### Code Style

1. **Type Hints**: Use type hints for all function parameters and return values
2. **Docstrings**: Follow Google-style docstrings with clear parameter and return descriptions
3. **Naming**: Use descriptive variable names; avoid single-letter names except for standard math notation
4. **Imports**: Group imports (standard library, third-party, local) and sort with `isort`

### Environment Wrappers

1. **Agent IDs**: Always use string IDs for agents (e.g., `"0"`, `"1"`, `"agent_0"`)
2. **Info Dict**: Include at minimum `"state"` (global state) and `"legals"` (action masks)
3. **Array Types**: Use `float32` for observations and rewards, ensure consistent dtypes
4. **Reset Return**: Always return `(observations, info)` tuple
5. **Step Return**: Always return five-tuple `(next_obs, rewards, terminals, truncations, info)`

### Training Systems

1. **Hyperparameters**: Make all hyperparameters configurable via Hydra
2. **Logging**: Log metrics at consistent intervals and include all relevant information
3. **Checkpointing**: Support saving and loading model checkpoints
4. **Reproducibility**: Set random seeds and document all sources of randomness

### Testing

1. **Unit Tests**: Write tests for individual components when possible
2. **Integration Tests**: Test environment wrappers with full reset/step cycles
3. **Manual Testing**: Run experiments on simple scenarios before full benchmarks
4. **Baseline Comparison**: Compare new implementations against existing baselines

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Import errors for environments | Environment not installed | Run appropriate install script from `install_environments/` |
| CUDA errors in Docker | NVIDIA runtime not available | Install nvidia-docker2 and use `--gpus all` flag |
| Pre-commit hooks fail | Code formatting issues | Run `black .` and `isort .` manually |
| Type checking errors | Missing type hints | Add type annotations or add `# type: ignore` comment |
| StarCraft II not found | SC2PATH not set | Set environment variable or update path in wrapper |
| MuJoCo rendering issues | Missing graphics libraries | Install mesa, glfw, or run headless |

### Debug Mode

Enable verbose logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

Run with Hydra debug mode:

```bash
python run_exps.py hydra.verbose=true
```

### Getting Help

1. Check existing GitHub issues for similar problems
2. Review documentation in `docs/` folder
3. Examine example notebooks in `examples/`
4. Consult API reference for specific modules
5. Open new GitHub issue with minimal reproducible example

---

## Next Steps

- **[Development Environment Setup](#6.1)**: Detailed instructions for local development setup
- **[Docker Environment](#6.2)**: Complete Docker configuration and usage guide  
- **[Code Quality and Testing](#6.3)**: Standards, tools, and CI/CD workflows
- **[Documentation System](#6.4)**: MkDocs, automated generation, and deployment

For API details, see:
- **[Vault Utilities API](#7.1)**: Dataset management functions
- **[Dataset API](#7.2)**: Flashbax Vault interface
- **[Environment API](#7.3)**: BaseEnvironment and wrappers

Sources: [Dockerfile:1-53](), [og_marl/wrapped_environments/base.py:1-76](), [og_marl/wrapped_environments/flatland_wrapper.py:1-428]()

---

