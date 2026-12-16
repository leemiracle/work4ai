<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Getting Started · fetched 2026-12-07 -->

# Getting Started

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
- [tests/smoke_test.py](tests/smoke_test.py)
- [tests/test_notebooks.py](tests/test_notebooks.py)

</details>



This page guides you through initial setup and first steps with mjlab. You'll learn how to install the framework, verify your installation, and run your first training and evaluation workflows.

For detailed installation instructions across different platforms and methods, see [Installation](#2.1). For a walkthrough of running the demo script and interactive notebook, see [Quick Demo](#2.2).

**Sources:** [README.md:16-37](), [docs/index.rst:32-37]()

---

## Prerequisites

Before installing mjlab, ensure your system meets the following requirements:

| Requirement | Details |
|------------|---------|
| **Python** | 3.10 or higher [docs/source/installation.rst:19]() |
| **Operating System** | Linux (x86_64) or macOS (arm64) [README.md:19]() |
| **GPU** | NVIDIA GPU required for training [README.md:18]() |
| **CUDA** | CUDA 12.4+ (12.8 recommended in Docker) [docs/source/installation.rst:17](), [Dockerfile:5]() |

**Important platform notes:**
- **Linux with NVIDIA GPU** is required for training [README.md:18]().
- **macOS** is supported for evaluation only [README.md:18]().
- **Headless rendering** uses EGL by default in containerized environments [Dockerfile:33]().

**Sources:** [README.md:18-19](), [docs/source/installation.rst:13-21](), [Dockerfile:5-33]()

---

## Installation Overview

mjlab is designed for minimal setup friction using the `uv` package manager [docs/index.rst:23-24]().

### Quick Start (No Installation)
You can run the demo immediately without cloning the repository using `uvx`:
```bash
uvx --from mjlab --refresh demo
```
[README.md:25](), [docs/index.rst:36]()

### Installation Methods
Select the method that best fits your workflow. For details, see [Installation](#2.1).

**Installation Flow: Use Cases to Commands**

```mermaid
graph TB
    Start["Choose Installation Method"]
    
    subgraph "Natural Language Space"
        Try["I want to try it quickly"]
        Dev["I want to develop/contribute"]
        Dep["I want to use it as a dependency"]
        Cloud["I want to run on a cluster"]
    end

    subgraph "Code Entity Space"
        UVX["uvx demo<br/>[README.md:25]"]
        Sync["uv sync<br/>[docs/source/installation.rst:153]"]
        Add["uv add mjlab<br/>[docs/source/installation.rst:103]"]
        Docker["Dockerfile<br/>[Dockerfile:1-37]"]
    end
    
    Try --> UVX
    Dev --> Sync
    Dep --> Add
    Cloud --> Docker
```

**Sources:** [README.md:20-37](), [docs/source/installation.rst:24-55](), [Dockerfile:1-37]()

---

## Verification and Demos

After installation, verify your setup by running the built-in demo. This confirms that MuJoCo Warp, PyTorch, and the viewer are correctly configured.

### Demo Execution
```bash
uv run demo
```
[README.md:34](), [docs/source/installation.rst:140]()

The `demo` command launches a visualization of a pre-trained agent. It uses the `ViserPlayViewer` to serve a web-based 3D visualization, often on port 8081 [notebooks/demo.ipynb:53-70]().

### Interactive Notebooks
For a guided introduction, explore the interactive notebooks:
- **`demo.ipynb`**: Basic environment interaction [notebooks/demo.ipynb:1-99]().
- **`create_new_task.ipynb`**: Step-by-step tutorial on creating a CartPole task, defining `EntityCfg` and `XmlActuatorCfg` [notebooks/create_new_task.ipynb:19-187]().

For details, see [Quick Demo](#2.2).

**Sources:** [README.md:28-34](), [notebooks/demo.ipynb:53-70](), [notebooks/create_new_task.ipynb:19-187]()

---

## Training and Evaluation

mjlab provides high-level scripts for training RL policies and playing back results.

### Training Your First Policy
Train a Unitree G1 humanoid to follow velocity commands:
```bash
uv run train Mjlab-Velocity-Flat-Unitree-G1 --env.scene.num-envs 4096
```
[README.md:46]()

For multi-GPU training, use the `--gpu-ids` flag [README.md:49-55]().

### Evaluating Results
Evaluate a trained policy by loading its checkpoint from Weights & Biases (W&B):
```bash
uv run play Mjlab-Velocity-Flat-Unitree-G1 --wandb-run-path <entity>/mjlab/<run-id>
```
[README.md:62]()

### System Flow
The following diagram bridges user-facing CLI operations to the internal script entry points:

```mermaid
graph LR
    subgraph "User CLI"
        T_CMD["uv run train"]
        P_CMD["uv run play"]
        D_CMD["uv run demo"]
        T_ALL["make test-all"]
    end

    subgraph "mjlab Entry Points"
        T_SCRIPT["mjlab.scripts.train:main"]
        P_SCRIPT["mjlab.scripts.play:main"]
        D_SCRIPT["mjlab.scripts.demo:main"]
        M_FILE["Makefile<br/>[Makefile:42]"]
    end

    T_CMD --> T_SCRIPT
    P_CMD --> P_SCRIPT
    D_CMD --> D_SCRIPT
    T_ALL --> M_FILE
```

**Sources:** [README.md:41-85](), [Makefile:26-43](), [docs/source/installation.rst:133-141]()

---

## Next Steps

- **Installation Details**: See [Installation](#2.1) for Docker and classic `pip` instructions.
- **Run the Demo**: See [Quick Demo](#2.2) for a walkthrough of the interactive visualization.
- **Understand the Architecture**: Explore the [Core Architecture](#3) to learn about the Manager-based API and the Entity system.
- **Create a Task**: Follow the tutorial in [Creating Custom Tasks](#4.3) to build your first environment from an MJCF file.

**Sources:** [docs/index.rst:41-102]()

---

