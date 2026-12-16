<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Development Setup · fetched 2026-12-07 -->

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.json](.claude/settings.json)
- [.dockerignore](.dockerignore)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [RELEASING.md](RELEASING.md)
- [scripts/cloud/README.md](scripts/cloud/README.md)
- [scripts/cloud/sweep-agent.yaml](scripts/cloud/sweep-agent.yaml)
- [scripts/cloud/sweep-cluster.yaml](scripts/cloud/sweep-cluster.yaml)
- [scripts/cloud/sweep-launch.sh](scripts/cloud/sweep-launch.sh)
- [scripts/cloud/sweep.yaml](scripts/cloud/sweep.yaml)
- [tests/smoke_test.py](tests/smoke_test.py)
- [typings/mujoco/__init__.pyi](typings/mujoco/__init__.pyi)
- [typings/mujoco/_constants.pyi](typings/mujoco/_constants.pyi)
- [typings/mujoco/_enums.pyi](typings/mujoco/_enums.pyi)
- [typings/mujoco/_functions.pyi](typings/mujoco/_functions.pyi)
- [typings/mujoco/_specs.pyi](typings/mujoco/_specs.pyi)
- [typings/mujoco/_structs.pyi](typings/mujoco/_structs.pyi)

</details>



## Purpose and Scope

This page covers setting up a development environment for **contributing to mjlab**. It includes cloning the repository, installing development dependencies, running tests, and utilizing the specialized MuJoCo type stubs provided in the codebase.

For **user installation** instructions, see [Installation](#2.1).  
For comprehensive **testing documentation**, see [Testing](#5.3).

---

## Prerequisites

### Required Tools

| Tool | Purpose | Installation |
|------|---------|--------------|
| **uv** | Fast Python package manager | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| **git** | Version control | System package manager |
| **CUDA 12.x** | GPU acceleration | [NVIDIA CUDA Downloads](https://developer.nvidia.com/cuda-downloads) |

**Note**: The development environment is optimized for `uv`. Always use `uv run` rather than calling `python` directly to ensure the correct environment and dependencies are used [CLAUDE.md:3]().

Sources: [CLAUDE.md:3](), [Dockerfile:5-6]()

---

## Cloning and Installing for Development

### Step 1: Clone the Repository

```bash
git clone https://github.com/mujocolab/mjlab.git
cd mjlab
```

### Step 2: Install with Development Dependencies

The project uses a `Makefile` to wrap common `uv` synchronization commands.

```bash
# Install mjlab and dev dependencies for GPU (CUDA 12.8)
make sync

# Or for CPU-only development
make sync-cpu
```

The `make sync` command executes `uv sync --all-packages --extra cu128 --group dev` [Makefile:2-3](). This synchronizes the local environment with the pinned versions in `uv.lock` and installs the project in editable mode.

Sources: [Makefile:1-8](), [CLAUDE.md:10-20](), [Dockerfile:26]()

---

## Docker Development

Docker provides a reproducible environment with pre-configured CUDA 12.8 and system dependencies like `libegl-dev` required for MuJoCo's EGL rendering [Dockerfile:5-13]().

### Building the Docker Image

The `Dockerfile` utilizes a multi-stage build pattern, copying the `uv` binary from its official image to handle high-performance dependency management [Dockerfile:6]().

```bash
# Build using the Makefile shortcut
make docker-build

# Or directly via docker
docker build -t mjlab:latest .
```

### Docker Configuration and Optimization

The container environment is configured for high-performance simulation and development:
- **`MUJOCO_GL=egl`**: Set for hardware-accelerated headless rendering [Dockerfile:33]().
- **`UV_COMPILE_BYTECODE=1`**: Compiles Python files to `.pyc` during build for faster execution [Dockerfile:15]().
- **`UV_LINK_MODE=copy`**: Optimized for container file systems [Dockerfile:16]().
- **`UV_PYTHON_PREFERENCE=only-managed`**: Ensures the container uses the `uv` installed Python 3.13 [Dockerfile:17-19]().

### Docker Architecture and Data Flow

```mermaid
graph TD
    subgraph "Host_Filesystem"
        Source["Source Code"]
        Configs["pyproject.toml / uv.lock"]
    end

    subgraph "Docker_Build_Engine"
        Base["nvidia/cuda:12.8.0-runtime-ubuntu24.04"]
        UV_Install["uv python install 3.13"]
        Sync_Step1["uv sync --no-install-project --no-dev"]
        Sync_Step2["uv sync --no-dev"]
    end

    subgraph "Running_Container"
        Env_Vars["MUJOCO_GL=egl"]
        App_Code["/app/"]
        Entry["tests/smoke_test.py"]
    end

    Configs -->|"COPY"| Sync_Step1
    Base --> UV_Install
    UV_Install --> Sync_Step1
    Source -->|"ADD ."| App_Code
    Sync_Step1 --> Sync_Step2
    Sync_Step2 --> App_Code
    App_Code --> Entry
```

Sources: [Dockerfile:1-36](), [Makefile:72-74]()

---

## MuJoCo Type Stubs

To support robust static analysis and IDE autocompletion, `mjlab` includes a comprehensive set of type stubs for the MuJoCo Python bindings located in `typings/`. These are critical because the MuJoCo Python package is largely compiled C extensions.

### Structure of typings/
The stubs mirror the internal structure of the `mujoco` package:
- **`typings/mujoco/_structs.pyi`**: Type definitions for core MuJoCo structures like `MjModel`, `MjData`, and `MjContact` [typings/mujoco/_structs.pyi:7-134]().
- **`typings/mujoco/_functions.pyi`**: Signatures for the MuJoCo API functions (e.g., `mj_step`, `mj_forward`) [typings/mujoco/_functions.pyi:10-58]().
- **`typings/mujoco/_enums.pyi`**: Type-safe definitions for MuJoCo enumerations like `mjtGeom` or `mjtJoint` [typings/mujoco/_enums.pyi:3-127]().
- **`typings/mujoco/_constants.pyi`**: Definitions for MuJoCo constants and strings [typings/mujoco/_constants.pyi:1-38]().
- **`typings/mujoco/_specs.pyi`**: Definitions for `MjSpec` and related element types [typings/mujoco/_specs.pyi:1-182]().

Developers can regenerate these stubs using the Makefile:
```bash
make stubs
```
This runs the script at `typings/generate_mujoco_stubs.sh` [Makefile:19-21]().

Sources: [typings/mujoco/_structs.pyi:1-134](), [typings/mujoco/_functions.pyi:1-58](), [typings/mujoco/_enums.pyi:1-127](), [Makefile:19-21]()

---

## Development Workflow

Developers should follow the cycle defined in `CLAUDE.md` to maintain code quality.

### Code Quality Tools
- **Linter/Formatter**: `ruff` is used for both linting and formatting [CLAUDE.md:18-19]().
- **Type Checker**: `ty` (fast check) and `pyright` (thorough check) [CLAUDE.md:10-11]().
- **Verification**: Always run `make check` before committing [CLAUDE.md:33]().

### Makefile Shortcuts
The project includes a `Makefile` to simplify common tasks [Makefile:9-43]():

| Command | Action |
|---------|--------|
| `make format` | Runs `ruff format` and `ruff check --fix` [Makefile:9-12](). |
| `make type` | Runs `ty check` and `pyright` [Makefile:14-17](). |
| `make check` | Combines `format` and `type` [Makefile:23-24](). |
| `make test` | Runs the full `pytest` suite [Makefile:26-28](). |
| `make test-fast` | Runs tests excluding those marked as "slow" [Makefile:30-32](). |
| `make test-cpu` | Runs tests with `FORCE_CPU=1` environment variable [Makefile:34-36](). |

### Natural Language to Code Entity Map

```mermaid
graph LR
    subgraph "Natural_Language_Tasks"
        T1["'Format and lint my code'"]
        T2["'Run the test suite'"]
        T3["'Perform type checking'"]
        T4["'Generate MuJoCo stubs'"]
        T5["'Prepare for release'"]
    end

    subgraph "Code_Entity_Space"
        E1["Makefile: format"]
        E2["Makefile: test"]
        E3["Makefile: type"]
        E4["Makefile: stubs"]
        E5["RELEASING.md"]
        E6["uv run ruff format"]
        E7["uv run pytest"]
        E8["uv run pyright"]
    end

    T1 --> E1
    E1 --> E6
    T2 --> E2
    E2 --> E7
    T3 --> E3
    E3 --> E8
    T4 --> E4
    T5 --> E5
```

Sources: [CLAUDE.md:1-31](), [Makefile:1-74](), [RELEASING.md:1-25]()

---

## Testing Implementation

Tests are located in the `tests/` directory. The project follows a functional testing philosophy, favoring fixtures over test classes [CLAUDE.md:57-58]().

### Smoke Testing
The `tests/smoke_test.py` script verifies that `mjlab` can successfully create and close a `ManagerBasedRlEnv` using a standard robot configuration like the `unitree_go1_flat_env_cfg` [tests/smoke_test.py:17-26](). This is used as the default command in the Docker container [Dockerfile:36]().

### Test Execution
```bash
# Run a specific test file
uv run pytest tests/smoke_test.py

# Run only fast tests (excluding simulation-heavy ones)
make test-fast
```

Sources: [CLAUDE.md:14-31](), [Dockerfile:36](), [tests/smoke_test.py:1-37]()

---

