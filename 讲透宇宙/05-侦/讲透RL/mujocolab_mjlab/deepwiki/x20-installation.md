<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Installation · fetched 2026-12-07 -->

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [docs/index.rst](docs/index.rst)
- [docs/source/installation.rst](docs/source/installation.rst)
- [notebooks/create_new_task.ipynb](notebooks/create_new_task.ipynb)
- [notebooks/demo.ipynb](notebooks/demo.ipynb)
- [scripts/cloud/README.md](scripts/cloud/README.md)
- [scripts/cloud/sweep-agent.yaml](scripts/cloud/sweep-agent.yaml)
- [scripts/cloud/sweep-cluster.yaml](scripts/cloud/sweep-cluster.yaml)
- [scripts/cloud/sweep-launch.sh](scripts/cloud/sweep-launch.sh)
- [scripts/cloud/sweep.yaml](scripts/cloud/sweep.yaml)
- [scripts/run_docker.sh](scripts/run_docker.sh)
- [tests/smoke_test.py](tests/smoke_test.py)
- [tests/test_notebooks.py](tests/test_notebooks.py)

</details>



This page provides comprehensive instructions for installing `mjlab` across different platforms and use cases. `mjlab` uses the `uv` package manager for deterministic dependency resolution and supports installation from source, PyPI, or Docker containers.

---

## System Requirements

`mjlab` has specific platform and hardware requirements based on the use case:

| Component | Training | Evaluation |
|-----------|----------|------------|
| **GPU** | NVIDIA GPU required (CUDA 12.4+ recommended) [docs/source/installation.rst:17-17]() | Optional (significantly faster with GPU) |
| **OS** | Linux (x86_64) [docs/source/installation.rst:17-17]() | Linux, macOS, or Windows (WSL) [docs/source/installation.rst:18-18]() |
| **Python** | 3.10 or higher [docs/source/installation.rst:19-19]() | 3.10 or higher [docs/source/installation.rst:19-19]() |
| **CUDA** | 12.4+ (recommended) [docs/source/installation.rst:17-17]() | Not required for CPU-only eval |

**Platform Notes:**
- **Linux**: Primary platform for GPU-accelerated training using MuJoCo Warp [README.md:13-13]().
- **macOS**: Supported for evaluation and visualization only [README.md:19-19]().
- **Docker**: Recommended for consistent environments and cluster deployments [docs/source/installation.rst:189-190]().

Sources: [docs/source/installation.rst:15-21](), [README.md:19-19]()

---

## Package Manager: uv

`mjlab` leverages [uv](https://github.com/astral-sh/uv) as its primary package manager. `uv` provides high-performance dependency resolution and manages virtual environments automatically.

### Installing uv

```bash
# Install uv via the official installer
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Sources: [docs/source/installation.rst:69-73]()

---

## Installation Methods

### Method 1: Use as a Dependency (Recommended)

If you are building your own project (e.g., a custom robot repository like `anymal_c_velocity`) and want to use `mjlab` as a library [docs/source/installation.rst:59-64]():

```bash
# Initialize your project
uv init --package my_mjlab_project
cd my_mjlab_project

# Option A: Install from PyPI
uv add mjlab

# Option B: Install from GitHub source
uv add "mjlab @ git+https://github.com/mujocolab/mjlab"

# Option C: Local editable install
uv add --editable /path/to/cloned/mjlab
```

Sources: [docs/source/installation.rst:82-125]()

---

### Method 2: Develop / Contribute

If you are modifying `mjlab` itself or exploring the repository [docs/source/installation.rst:145-149]():

```bash
git clone https://github.com/mujocolab/mjlab.git && cd mjlab
uv sync
```

**Synchronization Variants:**
- **GPU (CUDA 12.8)**: `make sync` runs `uv sync --all-packages --extra cu128 --group dev` [Makefile:2-3]().
- **CPU Fallback**: `make sync-cpu` runs `uv sync --all-packages --extra cpu --group dev` [Makefile:6-7]().

Sources: [docs/source/installation.rst:150-153](), [Makefile:1-8]()

---

### Method 3: Docker Usage

For isolated environments, use the provided `Dockerfile` [Dockerfile:1-37]().

**Local Build and Run:**
```bash
./scripts/run_docker.sh uv run demo
```

**Docker Configuration Flow**
```mermaid
graph TD
    subgraph "Host_System"
        SCR["scripts/run_docker.sh"]
        DOCKER_CLI["Docker Engine"]
    end

    subgraph "Container_mjlab"
        DF["Dockerfile"]
        BASE["nvidia/cuda:12.8.0-runtime"]
        UV_BIN["/bin/uv"]
        APP["/app"]
    end

    SCR -->|"1. docker build -t mjlab"| DOCKER_CLI
    DOCKER_CLI -->|"2. process"| DF
    DF -->|"3. install"| UV_BIN
    SCR -->|"4. docker run --runtime=nvidia"| APP
    APP -->|"5. execute"| CMD["uv run demo"]
```

**Key Docker Arguments** ([scripts/run_docker.sh:9-19]()):
- `--runtime=nvidia --gpus all`: Grants the container access to host GPUs.
- `--volume .:/app`: Mounts the local source for live development.
- `--publish 8080:8080`: Maps the Viser viewer port to the host.

Sources: [Dockerfile:1-37](), [scripts/run_docker.sh:1-38]()

---

### Method 4: Classic Pip

For environments where `uv` is not used, `mjlab` is available on PyPI [README.md:10-11]():

```bash
pip install mjlab
```

Sources: [docs/source/installation.rst:172-174]()

---

## Dependency Management

`mjlab` relies on several key GPU-accelerated libraries. The installation process maps these to specific indices.

**Dependency Data Flow**
```mermaid
graph LR
    subgraph "Project_Configuration"
        PYP["pyproject.toml"]
        UVL["uv.lock"]
    end

    subgraph "Code_Entities"
        SIM["mjlab.sim.Simulation"]
        ACT["mjlab.actuator.BuiltinActuatorGroup"]
        ENV["mjlab.envs.ManagerBasedRlEnv"]
    end

    PYP -->|"Requires"| MJW["mujoco-warp"]
    PYP -->|"Requires"| MJ["mujoco >= 3.8.0"]
    PYP -->|"Requires"| TORCH["torch >= 2.7.0"]
    
    MJW -.->|"Provides GPU Kernels"| SIM
    MJ -.->|"Provides Physics Data"| SIM
    TORCH -.->|"Provides Tensors"| ENV
```

**Core Dependencies:**
- `mujoco-warp`: MuJoCo bindings for GPU acceleration [README.md:13-13]().
- `rsl-rl`: RL algorithm implementation used in training workflows [docs/index.rst:80-80]().
- `viser`: Backend for the `ViserPlayViewer` [docs/index.rst:81-81]().

Sources: [README.md:13-15](), [docs/index.rst:8-17]()

---

## Verification

After installation, verify your environment with the following commands:

### 1. Interactive Demo
The demo script [pyproject.toml:61]() verifies the simulation and viewer stack.
```bash
uv run demo
```
Sources: [README.md:35-35]()

### 2. Smoke Test
The smoke test verifies that a `ManagerBasedRlEnv` can be instantiated and closed without errors [tests/smoke_test.py:15-26]().
```bash
uv run python tests/smoke_test.py
```
Sources: [tests/smoke_test.py:1-37]()

### 3. Test Suite
Run the full test suite to ensure all components are functioning correctly [Makefile:27-28]().
```bash
make test
```
Sources: [Makefile:26-28]()

---

