<!-- source: DeepWiki mcp.deepwiki.com · repo ARISE-Initiative/robosuite · page 9 Development and Deployment · fetched 2026-11-13 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yaml](.github/workflows/pre-commit.yaml)
- [.github/workflows/run-tests.yaml](.github/workflows/run-tests.yaml)
- [requirements-extra.txt](requirements-extra.txt)
- [robosuite/demos/demo_gym_functionality.py](robosuite/demos/demo_gym_functionality.py)
- [robosuite/scripts/print_robosuite_info.py](robosuite/scripts/print_robosuite_info.py)
- [robosuite/wrappers/gym_wrapper.py](robosuite/wrappers/gym_wrapper.py)

</details>



This document covers the development workflow, testing infrastructure, and deployment processes for the robosuite framework. It provides guidance for contributors and maintainers working on the codebase, including continuous integration, package management, and integration with external frameworks.

For information about testing infrastructure and CI/CD pipelines, see [Testing and CI](#9.1). For details about package structure and distribution, see [Package Deployment](#9.2).

## Development Workflow Overview

The robosuite development process follows standard open-source practices with automated testing, code quality checks, and integration validation. The framework is designed to be extensible and integrates with multiple external libraries and frameworks.

### CI/CD Pipeline Architecture

```mermaid
graph TD
    subgraph "Trigger Events"
        PUSH["Push to main/master"]
        PR["Pull Request"]
    end
    
    subgraph "GitHub Actions Workflows"
        PRECOMMIT[".github/workflows/pre-commit.yaml"]
        TESTS[".github/workflows/run-tests.yaml"]
    end
    
    subgraph "Test Environment Setup"
        UBUNTU["Ubuntu Latest"]
        PYTHON["Python 3.10"]
        MESA["Mesa OpenGL Dependencies"]
        OSMESA["OSMesa Headless Rendering"]
    end
    
    subgraph "Quality Checks"
        FLAKE8["flake8 Linting"]
        PRECOMMIT_HOOKS["pre-commit Hooks"]
    end
    
    subgraph "Testing Phase"
        PYTEST["pytest Test Suite"]
        MUJOCO_GL["MUJOCO_GL=osmesa"]
        PYOPENGL["PYOPENGL_PLATFORM=osmesa"]
    end
    
    subgraph "Package Installation"
        PIP_INSTALL["pip install -e ."]
        REQ_BASE["requirements.txt"]
        REQ_EXTRA["requirements-extra.txt"]
        MINK_INSTALL["pip install mink"]
    end
    
    PUSH --> PRECOMMIT
    PUSH --> TESTS
    PR --> PRECOMMIT
    PR --> TESTS
    
    TESTS --> UBUNTU
    UBUNTU --> PYTHON
    PYTHON --> MESA
    MESA --> OSMESA
    
    OSMESA --> PIP_INSTALL
    PIP_INSTALL --> REQ_BASE
    REQ_BASE --> REQ_EXTRA
    REQ_EXTRA --> MINK_INSTALL
    
    MINK_INSTALL --> FLAKE8
    PRECOMMIT --> PRECOMMIT_HOOKS
    
    FLAKE8 --> PYTEST
    PYTEST --> MUJOCO_GL
    MUJOCO_GL --> PYOPENGL
```

Sources: [.github/workflows/run-tests.yaml:1-62](), [.github/workflows/pre-commit.yaml:1-14]()

### Package Dependencies and Integration

The robosuite framework maintains a modular dependency structure with core requirements and optional integrations:

```mermaid
graph TB
    subgraph "Core Dependencies"
        NUMPY["numpy"]
        MUJOCO["mujoco"]
        LXML["lxml"]
    end
    
    subgraph "Optional Dependencies (requirements-extra.txt)"
        GYM["gymnasium<br/>OpenAI Gym Integration"]
        HIDAPI["hidapi<br/>macOS Device Support"]
        H5PY["h5py<br/>Demonstration Storage"]
        MINK["mink<br/>IK Solving"]
        MODELS["robosuite-models==1.0.0<br/>Additional Robot Models"]
        USD["usd-core<br/>USD Export/Rendering"]
    end
    
    subgraph "Integration Wrappers"
        GYM_WRAPPER["GymWrapper<br/>robosuite/wrappers/gym_wrapper.py"]
        DATA_WRAPPER["DataCollectionWrapper"]
        VIZ_WRAPPER["VisualizationWrapper"]
    end
    
    subgraph "External Framework Support"
        GYMNASIUM["Gymnasium/OpenAI Gym"]
        ISAAC["NVIDIA Isaac Sim"]
        ROBOMIMIC["robomimic"]
        BASELINES["OpenAI Baselines"]
    end
    
    GYM --> GYM_WRAPPER
    H5PY --> DATA_WRAPPER
    USD --> VIZ_WRAPPER
    MINK --> GYM_WRAPPER
    
    GYM_WRAPPER --> GYMNASIUM
    GYM_WRAPPER --> BASELINES
    USD --> ISAAC
    H5PY --> ROBOMIMIC
```

Sources: [requirements-extra.txt:1-18](), [robosuite/wrappers/gym_wrapper.py:9-22]()

## Integration Framework Architecture

The robosuite framework provides multiple integration points for external libraries and frameworks:

### Gymnasium/OpenAI Gym Integration

The `GymWrapper` class provides seamless integration with OpenAI Gym and Gymnasium APIs:

| Component | Description | Location |
|-----------|-------------|----------|
| `GymWrapper` | Main wrapper class implementing gym.Env interface | [robosuite/wrappers/gym_wrapper.py:26-185]() |
| `spaces.Box` | Action and observation space definitions | [robosuite/wrappers/gym_wrapper.py:82-100]() |
| `_flatten_obs()` | Observation flattening for gym compatibility | [robosuite/wrappers/gym_wrapper.py:102-119]() |
| `reset()` | Gym-compatible reset with seed support | [robosuite/wrappers/gym_wrapper.py:127-143]() |
| `step()` | Gym-compatible step returning 5-tuple | [robosuite/wrappers/gym_wrapper.py:145-163]() |

```mermaid
graph LR
    subgraph "Robosuite Environment"
        ENV["MujocoEnv/ManipulationEnv"]
        OBS_DICT["OrderedDict Observations"]
        ACTION_SPEC["action_spec (low, high)"]
    end
    
    subgraph "GymWrapper Translation Layer"
        WRAPPER["GymWrapper"]
        FLATTEN["_flatten_obs()"]
        FILTER["_filter_obs()"]
        SPACES["gym.spaces.Box"]
    end
    
    subgraph "Gym/Gymnasium Interface"
        GYM_ENV["gym.Env"]
        RESET["reset(seed, options)"]
        STEP["step(action)"]
        OBS_SPACE["observation_space"]
        ACTION_SPACE["action_space"]
    end
    
    ENV --> WRAPPER
    OBS_DICT --> FLATTEN
    OBS_DICT --> FILTER
    ACTION_SPEC --> SPACES
    
    WRAPPER --> GYM_ENV
    FLATTEN --> RESET
    FILTER --> RESET
    SPACES --> ACTION_SPACE
    RESET --> STEP
```

Sources: [robosuite/wrappers/gym_wrapper.py:26-185](), [robosuite/demos/demo_gym_functionality.py:31-62]()

## Developer Tools and Utilities

The framework includes several developer utilities for inspection and debugging:

### System Information Script

The `print_robosuite_info.py` script provides comprehensive system information:

```mermaid
graph TD
    subgraph "Registry Sources"
        REGISTERED_ENVS["REGISTERED_ENVS<br/>environments/base.py"]
        REGISTERED_ROBOTS["REGISTERED_ROBOTS<br/>models/robots/robot_model.py"]
        ROBOT_CLASS_MAPPING["ROBOT_CLASS_MAPPING<br/>robots/__init__.py"]
        BASE_MAPPING["BASE_MAPPING<br/>models/bases/__init__.py"]
    end
    
    subgraph "Information Extraction"
        GET_ROBOT_INFO["get_robot_info_dict()"]
        ROBOT_INSTANTIATION["Robot Model Instantiation"]
        BASE_TYPE["get_base_type()"]
    end
    
    subgraph "Output Formatting"
        ENV_LIST["Environment List Display"]
        ROBOT_INFO["Robot Information Display"]
        BOLD_GREEN["bold_green_text() Formatting"]
    end
    
    REGISTERED_ENVS --> ENV_LIST
    REGISTERED_ROBOTS --> GET_ROBOT_INFO
    ROBOT_CLASS_MAPPING --> BASE_TYPE
    BASE_MAPPING --> ROBOT_INSTANTIATION
    
    GET_ROBOT_INFO --> ROBOT_INFO
    BASE_TYPE --> ROBOT_INFO
    BOLD_GREEN --> ENV_LIST
    BOLD_GREEN --> ROBOT_INFO
```

Sources: [robosuite/scripts/print_robosuite_info.py:1-53]()

### Test Environment Configuration

The testing infrastructure uses specific environment variables for headless operation:

| Variable | Value | Purpose |
|----------|-------|---------|
| `PYOPENGL_PLATFORM` | `"osmesa"` | Use OSMesa for OpenGL rendering |
| `MUJOCO_GL` | `"osmesa"` | Configure MuJoCo for headless rendering |
| `NUMBA_DISABLE_JIT` | `1` | Disable Numba JIT compilation for testing |

Sources: [.github/workflows/run-tests.yaml:58-60]()

### Development Dependencies

The CI pipeline installs specific system and Python dependencies:

```mermaid
graph TD
    subgraph "System Dependencies"
        MESA_SEARCH["apt-cache search mesa"]
        APT_UPDATE["apt update"]
        MESA_PACKAGES["libglx-mesa0<br/>libgl1-mesa-dev<br/>libosmesa6-dev<br/>python3-opengl<br/>mesa-utils"]
    end
    
    subgraph "Python Dependencies"
        PIP_UPGRADE["pip install --upgrade pip"]
        FLAKE8["pip install flake8"]
        PYTEST["pip install pytest"]
        ROBOSUITE["pip install -e ."]
    end
    
    subgraph "Optional Dependencies"
        REQ_TXT["requirements.txt"]
        REQ_EXTRA["requirements-extra.txt"]
        MINK_FORCE["pip install mink"]
        MODELS_UNINSTALL["pip uninstall robosuite-models"]
    end
    
    MESA_SEARCH --> APT_UPDATE
    APT_UPDATE --> MESA_PACKAGES
    MESA_PACKAGES --> PIP_UPGRADE
    
    PIP_UPGRADE --> FLAKE8
    FLAKE8 --> PYTEST
    PYTEST --> ROBOSUITE
    
    ROBOSUITE --> REQ_TXT
    REQ_TXT --> MINK_FORCE
    REQ_EXTRA --> MODELS_UNINSTALL
```

Sources: [.github/workflows/run-tests.yaml:23-44]()

The development and deployment infrastructure ensures code quality, compatibility across environments, and seamless integration with external frameworks. The modular dependency structure allows users to install only required components while supporting advanced features through optional dependencies.

---

