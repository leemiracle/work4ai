<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-engine · page 7 Deployment and Tools · fetched 2026-11-13 -->

# Deployment and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/algo_test.yml](.github/workflows/algo_test.yml)
- [.github/workflows/badge.yml](.github/workflows/badge.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/doc.yml](.github/workflows/doc.yml)
- [.github/workflows/envpool_test.yml](.github/workflows/envpool_test.yml)
- [.github/workflows/platform_test.yml](.github/workflows/platform_test.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/release_conda.yml](.github/workflows/release_conda.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.github/workflows/unit_test.yml](.github/workflows/unit_test.yml)
- [cloc.sh](cloc.sh)
- [conda/conda_build_config.yaml](conda/conda_build_config.yaml)
- [ding/framework/middleware/tests/test_trainer.py](ding/framework/middleware/tests/test_trainer.py)
- [ding/utils/render_helper.py](ding/utils/render_helper.py)
- [dizoo/atari/config/serial/pong/pong_dqn_render_config.py](dizoo/atari/config/serial/pong/pong_dqn_render_config.py)
- [dizoo/dmc2gym/__init__.py](dizoo/dmc2gym/__init__.py)
- [dizoo/dmc2gym/entry/dmc2gym_save_replay_example.py](dizoo/dmc2gym/entry/dmc2gym_save_replay_example.py)
- [dizoo/dmc2gym/envs/__init__.py](dizoo/dmc2gym/envs/__init__.py)
- [dizoo/dmc2gym/envs/dmc2gym_env.py](dizoo/dmc2gym/envs/dmc2gym_env.py)
- [dizoo/dmc2gym/envs/test_dmc2gym_env.py](dizoo/dmc2gym/envs/test_dmc2gym_env.py)
- [dizoo/image_classification/imagenet.png](dizoo/image_classification/imagenet.png)
- [docker/Dockerfile.base](docker/Dockerfile.base)
- [docker/Dockerfile.env](docker/Dockerfile.env)
- [docker/Dockerfile.rpc](docker/Dockerfile.rpc)

</details>



## Purpose and Scope

This document covers the deployment options and tooling ecosystem for DI-engine, explaining how to package, distribute, and deploy reinforcement learning environments and algorithms using Docker containers, CI/CD pipelines, and various deployment targets. It also describes utilities for rendering and recording training sessions. For information on the core architecture of DI-engine, see [Core Architecture](#2).

## Docker Containerization

DI-engine provides a comprehensive Docker containerization system for creating reproducible environments across various platforms and deployment scenarios.

### Container Architecture

```mermaid
flowchart TD
    subgraph "Base Images"
        base["opendilab/ding:nightly
        (PyTorch + DI-engine)"]
        doc["opendilab/ding:nightly-doc
        (Documentation Build)"]
    end

    subgraph "Environment Images"
        atari["opendilab/ding:nightly-atari"]
        mujoco["opendilab/ding:nightly-mujoco"]
        smac["opendilab/ding:nightly-smac"]
        grf["opendilab/ding:nightly-grf"]
        dmc2gym["opendilab/ding:nightly-dmc2gym"]
        metaworld["opendilab/ding:nightly-metaworld"]
        cityflow["opendilab/ding:nightly-cityflow"]
        evogym["opendilab/ding:nightly-evogym"]
        d4rl["opendilab/ding:nightly-d4rl"]
    end

    subgraph "RPC Images"
        rpc_base["opendilab/ding:nightly-rpc-base"]
    end

    base --> atari
    base --> mujoco
    base --> smac
    base --> grf
    base --> dmc2gym
    base --> cityflow
    base --> evogym
    mujoco --> metaworld
    mujoco --> d4rl
```

Sources: [docker/Dockerfile.base](), [docker/Dockerfile.env](), [docker/Dockerfile.rpc](), [.github/workflows/deploy.yml]()

### Base Images

The base image (`opendilab/ding:nightly`) is built on PyTorch 1.12.1 with CUDA 11.3 support and includes all core DI-engine dependencies. A separate documentation image (`opendilab/ding:nightly-doc`) is available for documentation building.

The base image is defined in [docker/Dockerfile.base]() with the following key characteristics:

- Built on PyTorch 1.12.1 CUDA 11.3 cuDNN8 runtime
- Includes system dependencies for graphics rendering and development
- Pre-installs DI-engine with fast and test dependencies

### Environment-Specific Images

DI-engine provides specialized Docker images for different simulation environments, each extending the base image with environment-specific dependencies:

| Image | Environment | Key Features |
|-------|------------|--------------|
| `opendilab/ding:nightly-atari` | Atari games | Includes AutoROM for automatic ROM installation |
| `opendilab/ding:nightly-mujoco` | MuJoCo physics simulation | Pre-installed MuJoCo 2.1.0, OpenGL support |
| `opendilab/ding:nightly-smac` | StarCraft Multi-Agent Challenge | StarCraftII 4.10.0, SMAC environment |
| `opendilab/ding:nightly-grf` | Google Research Football | GFootball simulator, rendering support |
| `opendilab/ding:nightly-dmc2gym` | DeepMind Control Suite | DMC environment with gym wrapper |
| `opendilab/ding:nightly-metaworld` | Meta-World | Robotic manipulation benchmarks |
| `opendilab/ding:nightly-cityflow` | CityFlow | Traffic simulation environment |
| `opendilab/ding:nightly-evogym` | Evolution Gym | Co-optimization of robot design and control |
| `opendilab/ding:nightly-d4rl` | D4RL | Datasets for offline RL |

Sources: [docker/Dockerfile.env](), [.github/workflows/deploy.yml]()

## CI/CD Pipeline

DI-engine implements a comprehensive CI/CD pipeline using GitHub Actions to automate testing, building, and deployment processes.

### CI/CD Architecture

```mermaid
flowchart TD
    subgraph "Code Validation"
        style_check["Style Checks
        (flake8, yapf)"]
        unit_test["Unit Tests
        (Python 3.8/3.9/3.10)"]
        algo_test["Algorithm Tests
        (Policy/Model changes)"]
        platform_test["Platform Tests
        (macOS, Windows)"]
        envpool_test["EnvPool Tests"]
        benchmark["Benchmark Tests"]
    end

    subgraph "Artifact Creation"
        doc_build["Documentation Build"]
        docker_base["Docker Base Image Build"]
        pypi_package["PyPI Package Build"]
        conda_package["Conda Package Build"]
    end

    subgraph "Deployment"
        gh_pages["GitHub Pages
        (Documentation)"]
        dockerhub["DockerHub
        (Container Registry)"]
        pypi["PyPI Registry"]
        anaconda["Anaconda Registry"]
    end

    style_check --> unit_test
    unit_test --> algo_test
    algo_test --> doc_build
    platform_test --> doc_build
    envpool_test --> doc_build
    benchmark --> doc_build
    
    unit_test --> docker_base
    docker_base --> docker_env["Docker Environment Images"]
    
    unit_test --> pypi_package
    unit_test --> conda_package
    
    doc_build --> gh_pages
    docker_base --> dockerhub
    docker_env --> dockerhub
    pypi_package --> pypi
    conda_package --> anaconda
```

Sources: [.github/workflows/unit_test.yml](), [.github/workflows/algo_test.yml](), [.github/workflows/platform_test.yml](), [.github/workflows/envpool_test.yml](), [.github/workflows/style.yml](), [.github/workflows/doc.yml](), [.github/workflows/deploy.yml](), [.github/workflows/release.yml](), [.github/workflows/release_conda.yml](), [.github/workflows/badge.yml]()

### GitHub Actions Workflows

DI-engine uses several GitHub Actions workflows to automate different parts of the CI/CD process:

| Workflow | Purpose | Trigger | 
|----------|---------|---------|
| `style.yml` | Check code style with flake8 and yapf | Push, Pull Request |
| `unit_test.yml` | Run unit tests and upload coverage | Push, Pull Request |
| `algo_test.yml` | Test RL algorithms | Changes to policy, model, or RL utils |
| `platform_test.yml` | Test on macOS and Windows | Push, Pull Request |
| `envpool_test.yml` | Test EnvPool integration | Push, Pull Request |
| `doc.yml` | Build and deploy documentation | Push to main or doc branches |
| `deploy.yml` | Build and push Docker images | Push to main or deploy/docker branches |
| `release.yml` | Publish package to PyPI | Tag creation |
| `release_conda.yml` | Publish package to Conda | Tag creation or commit message with "conda" |
| `badge.yml` | Update repository badges | Push to main, badge, or doc branches |

Sources: [.github/workflows/]()

### Docker Image Deployment

The Docker image deployment workflow (`deploy.yml`) builds multiple Docker images:

1. Base image (`opendilab/ding:nightly`)
2. Documentation image (`opendilab/ding:nightly-doc`)
3. Environment-specific images (atari, mujoco, etc.)

The workflow builds images using Docker BuildX for cross-platform compatibility and pushes them to Docker Hub.

Sources: [.github/workflows/deploy.yml]()

### Package Deployment

DI-engine can be deployed as both PyPI and Conda packages:

1. **PyPI Deployment**: The `release.yml` workflow builds sdist and wheel packages and publishes them to PyPI when a new tag is created.

2. **Conda Deployment**: The `release_conda.yml` workflow builds Conda packages and publishes them to Anaconda.org when a new tag is created or a commit message contains "conda".

Sources: [.github/workflows/release.yml](), [.github/workflows/release_conda.yml](), [conda/conda_build_config.yaml]()

## Testing Infrastructure

DI-engine has an extensive testing infrastructure to ensure code quality and functionality:

### Test Types

| Test Type | Purpose | Configuration |
|-----------|---------|---------------|
| Unit Tests | Test individual components | Running with specific Python versions (3.8, 3.9, 3.10) |
| Algorithm Tests | Test RL algorithms | Triggered by changes to policy, model, or RL utils |
| Environment Tests | Test environment integrations | EnvPool and specific environment tests |
| Platform Tests | Test cross-platform compatibility | macOS and Windows testing |
| Benchmark Tests | Performance benchmarking | Included as part of unit test workflow |

Sources: [.github/workflows/unit_test.yml](), [.github/workflows/algo_test.yml](), [.github/workflows/platform_test.yml](), [.github/workflows/envpool_test.yml]()

### K8s Integration

DI-engine includes Kubernetes integration tools for distributed training and deployment. These are installed as part of the test environment setup:

```bash
./ding/scripts/install-k8s-tools.sh
```

Sources: [.github/workflows/unit_test.yml:29]()

## Environment Recording and Rendering

DI-engine provides tools for recording environment interactions as videos and rendering environments for visualization.

### Recording Architecture

```mermaid
flowchart LR
    subgraph "Environment Components"
        BaseEnv["BaseEnv"]
        BaseEnvManager["BaseEnvManager"]
    end

    subgraph "Rendering Utilities"
        render["render(env)"]
        fps["fps(env_manager)"]
        render_env["render_env(gym_env)"]
    end

    subgraph "Recording Tools"
        enable_save_replay["enable_save_replay(path)"]
        video_recorder["gym.wrappers.RecordVideo"]
    end

    BaseEnv --> enable_save_replay
    enable_save_replay --> video_recorder
    BaseEnv --> render
    render --> render_env
    BaseEnvManager --> fps
```

Sources: [ding/utils/render_helper.py](), [dizoo/dmc2gym/envs/dmc2gym_env.py]()

### Enable Replay Saving

The `enable_save_replay` method on environment classes allows recording interactions to video:

```python
env.enable_save_replay(replay_path)
```

This configuration is demonstrated in [dizoo/dmc2gym/entry/dmc2gym_save_replay_example.py]() and [dizoo/atari/config/serial/pong/pong_dqn_render_config.py]().

For specific environments like DMC2Gym, video recording is implemented using Gym's `RecordVideo` wrapper:

```python
self._env = gym.wrappers.RecordVideo(
    self._env,
    video_folder=self._replay_path,
    episode_trigger=lambda episode_id: True,
    name_prefix='rl-video-{}'.format(id(self))
)
```

Sources: [dizoo/dmc2gym/envs/dmc2gym_env.py:181-187]()

### Rendering Utilities

The `render_helper.py` module provides utilities for rendering environments:

- `render(env)`: Renders a DI-engine environment's current frame
- `render_env(env)`: Renders a raw gym environment's current frame
- `fps(env_manager)`: Gets the frames per second for an environment

These utilities handle different environment types automatically, including MuJoCo environments that require special rendering setup.

Sources: [ding/utils/render_helper.py]()

## Documentation Tools

DI-engine includes a dedicated documentation build system and Docker image.

### Documentation Build

Documentation is built using Sphinx and deployed to GitHub Pages. The process is automated through the `doc.yml` GitHub Actions workflow, which:

1. Clones the DI-engine-docs repository
2. Installs documentation dependencies
3. Builds the HTML documentation
4. Deploys to GitHub Pages

The documentation Docker image (`opendilab/ding:nightly-doc`) includes all tools necessary for building documentation.

Sources: [docker/Dockerfile.base:30-72](), [.github/workflows/doc.yml]()

## Repository Metrics

DI-engine includes tools for calculating and displaying repository metrics as badges, including:

- Lines of code
- Comment percentage

These metrics are calculated using the `cloc.sh` script and updated automatically by the `badge.yml` workflow.

Sources: [cloc.sh](), [.github/workflows/badge.yml]()

---

