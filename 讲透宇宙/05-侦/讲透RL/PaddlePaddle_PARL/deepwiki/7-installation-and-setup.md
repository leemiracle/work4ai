<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PARL · page 7 Installation and Setup · fetched 2026-11-13 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/unittest.yml](.github/workflows/unittest.yml)
- [.teamcity/CHANGELOG.md](.teamcity/CHANGELOG.md)
- [.teamcity/Dockerfile](.teamcity/Dockerfile)
- [.teamcity/action_build.sh](.teamcity/action_build.sh)
- [.teamcity/build.sh](.teamcity/build.sh)
- [.teamcity/requirements.txt](.teamcity/requirements.txt)
- [CMakeLists.txt](CMakeLists.txt)
- [README.cn.md](README.cn.md)
- [README.md](README.md)
- [parl/__init__.py](parl/__init__.py)
- [parl/remote/tests/log_server_test.py](parl/remote/tests/log_server_test.py)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing PARL and configuring your environment. It covers system requirements, package installation, dependency management, backend framework selection, and environment configuration.

For information about using PARL's distributed computing features after installation, see [Getting Started with XPARL](#3.1). For algorithm-specific dependencies, see [Single-Agent Algorithms](#4.1) and [Multi-Agent Algorithms](#4.2).

---

## System Requirements

PARL supports multiple platforms and Python versions with the following requirements:

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **Python Version** | 3.6+ | Python 3.8+ recommended for distributed training |
| **Operating System** | Linux, macOS, Windows | Remote features unavailable on Windows |
| **Deep Learning Backend** | PaddlePaddle or PyTorch | Optional for parallelization-only usage |
| **Memory** | 4GB+ RAM | More for complex environments |
| **Disk Space** | 1GB+ | Additional space for frameworks |

### Platform-Specific Considerations

**Windows**: The remote execution system (`xparl`) is not available on Windows platforms due to process forking limitations. Local training and algorithm development are fully supported.

**Linux/macOS**: Full feature support including distributed training capabilities.

Sources: [README.md:86-87](), [parl/__init__.py:53-54]()

---

## Package Installation

### Installation via pip

The simplest installation method is using pip:

```bash
pip install parl
```

This installs PARL version 2.2.1 with all core dependencies. The package is distributed through PyPI and includes the `xparl` command-line tool.

Sources: [README.md:91](), [setup.py:62-64]()

### Installing from Source

For development or to use the latest unreleased features:

```bash
git clone https://github.com/PaddlePaddle/PARL
cd PARL
pip install -e .
```

The `-e` flag installs in editable mode, allowing you to modify the source code without reinstalling.

Sources: [setup.py:62-101]()

### Package Structure

```mermaid
graph TB
    subgraph "PARL Package"
        EntryPoint["parl/__init__.py<br/>Version 2.2.1<br/>Entry point"]
        Core["parl/core/*<br/>Backend implementations"]
        Algorithms["parl/algorithms/*<br/>RL algorithms"]
        Remote["parl/remote/*<br/>Distributed execution"]
        Utils["parl/utils/*<br/>Utilities"]
    end
    
    subgraph "Installation Targets"
        SitePackages["site-packages/parl/"]
        CLI["xparl command<br/>(console_scripts)"]
    end
    
    EntryPoint --> SitePackages
    Core --> SitePackages
    Algorithms --> SitePackages
    Remote --> SitePackages
    Utils --> SitePackages
    
    Remote -.->|installs| CLI
    
    style EntryPoint fill:#f9f9f9
    style CLI fill:#f9f9f9
```

The installation creates the `xparl` command-line entry point via `console_scripts`, pointing to `parl.remote.scripts:main`.

Sources: [setup.py:100](), [parl/__init__.py:15]()

---

## Core Dependencies

PARL's dependencies are automatically installed via pip. Understanding them helps diagnose installation issues.

### Required Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| **termcolor** | ≥1.1.0 | Colored terminal output |
| **pyzmq** | 18.1.1 (Python <3.9)<br/>22.3.0 (Python ≥3.9) | ZeroMQ messaging for distributed system |
| **scipy** | ≥1.0.0 | Scientific computing utilities |
| **cloudpickle** | 1.3.0 (Python 2)<br/>1.6.0 (Python 3+) | Serialization for remote execution |
| **tensorboardX** | 2.5 | TensorBoard logging support |
| **tensorboard** | ≤2.11.0 | Visualization backend |
| **flask** | ≥1.0.4 | Web server for cluster monitor |
| **flask_cors** | Latest | CORS support for monitor API |
| **click** | Latest | CLI framework for xparl |
| **psutil** | ≥5.6.2 | System resource monitoring |
| **requests** | Latest | HTTP client for monitor |
| **grpcio** | 1.37.0 | gRPC for heartbeat system |
| **protobuf** | ≥3.14.0, ≤3.20.0 | Protocol buffers |
| **pynvml** | Latest | NVIDIA GPU monitoring |

Sources: [setup.py:72-89]()

### Optional Dependencies: Deep Learning Backends

PARL requires at least one deep learning backend for RL algorithm usage:

**PaddlePaddle** (Recommended):
```bash
pip install paddlepaddle>=2.3.1
# Or for GPU support:
pip install paddlepaddle-gpu>=2.3.1
```

**PyTorch**:
```bash
pip install torch
```

**Using parallelization only**: If you only use `@parl.remote_class` and distributed features without RL algorithms, no backend is required.

Sources: [README.md:87](), [parl/__init__.py:23-51]()

### Development and Testing Dependencies

For running tests or contributing to PARL:

```bash
# Core testing requirements
pip install -r .teamcity/requirements.txt
```

This includes:
- `rarfile==3.1`
- `opencv-python<=4.3.0.34` (Python 3) or `4.2.0.32` (Python 2)
- `gym` (OpenAI Gym environments)
- `details` (Test utilities)
- `parameterized` (Parameterized tests)

For PyTorch testing:
```bash
pip install -r .teamcity/requirements_torch.txt
```

Sources: [.teamcity/requirements.txt:1-8](), [.teamcity/build.sh:207]()

### System-Level Dependencies (Linux)

For building from source or running tests, install these system packages:

```bash
sudo apt-get update
sudo apt-get install -y cmake libgflags-dev libgoogle-glog-dev libomp-dev unzip
sudo apt-get install -y libgtest-dev
```

Sources: [.github/workflows/unittest.yml:46-50](), [.teamcity/Dockerfile:20-22]()

---

## Backend Framework Selection

PARL supports multiple deep learning frameworks through a runtime backend selection mechanism implemented in [parl/__init__.py:23-51]().

### Backend Selection Flow

```mermaid
graph TB
    Start["Import parl"]
    CheckEnv{"PARL_BACKEND<br/>environment variable<br/>set?"}
    EnvValue{"PARL_BACKEND<br/>value"}
    
    AutoDetect["Automatic<br/>backend detection"]
    CheckPaddle{"paddlepaddle<br/>installed?"}
    CheckFluid{"fluid<br/>installed?"}
    CheckTorch{"torch<br/>installed?"}
    
    LoadPaddle["from parl.core.paddle import *<br/>paddle.disable_signal_handler()"]
    LoadFluid["from parl.core.fluid import *<br/>from parl.core.fluid.plutils.compiler import compile"]
    LoadTorch["from parl.core.torch import *"]
    
    WarnMulti["Logger: Multiple backends<br/>detected, using paddle"]
    LogEnv["Logger: Using backend from<br/>PARL_BACKEND variable"]
    
    LoadAlgorithms["from parl import algorithms"]
    LoadRemote{"Platform == Windows?"}
    SkipRemote["Skip remote imports"]
    ImportRemote["from parl.remote import<br/>remote_class, connect"]
    
    Start --> CheckEnv
    CheckEnv -->|Yes| EnvValue
    CheckEnv -->|No| AutoDetect
    
    EnvValue -->|"paddle"| LogEnv
    EnvValue -->|"fluid"| LogEnv
    EnvValue -->|"torch"| LogEnv
    LogEnv --> LoadPaddle
    LogEnv --> LoadFluid
    LogEnv --> LoadTorch
    
    AutoDetect --> CheckPaddle
    CheckPaddle -->|Yes| CheckTorch
    CheckTorch -->|Yes| WarnMulti
    CheckTorch -->|No| LoadPaddle
    WarnMulti --> LoadPaddle
    
    CheckPaddle -->|No| CheckFluid
    CheckFluid -->|Yes| LoadFluid
    CheckFluid -->|No| CheckTorch
    CheckTorch -->|No| LoadTorch
    
    LoadPaddle --> LoadAlgorithms
    LoadFluid --> LoadAlgorithms
    LoadTorch --> LoadAlgorithms
    
    LoadAlgorithms --> LoadRemote
    LoadRemote -->|Yes| SkipRemote
    LoadRemote -->|No| ImportRemote
    
    style Start fill:#f9f9f9
    style LoadPaddle fill:#f9f9f9
    style LoadFluid fill:#f9f9f9
    style LoadTorch fill:#f9f9f9
```

Sources: [parl/__init__.py:23-54]()

### Explicit Backend Selection

Set the `PARL_BACKEND` environment variable before importing PARL:

```bash
# Use PaddlePaddle backend
export PARL_BACKEND=paddle
python your_script.py

# Use PyTorch backend
export PARL_BACKEND=torch
python your_script.py

# Use Fluid backend (legacy)
export PARL_BACKEND=fluid
python your_script.py
```

The value must be one of: `paddle`, `torch`, or `fluid`.

Sources: [parl/__init__.py:24-36]()

### Automatic Backend Detection

If `PARL_BACKEND` is not set, PARL automatically detects available backends in this priority order:

1. **PaddlePaddle** - If `paddlepaddle` package is installed
2. **Fluid** - If legacy fluid is available (fallback)
3. **PyTorch** - If `torch` package is installed

When both PaddlePaddle and PyTorch are installed, PARL defaults to PaddlePaddle and logs:
```
PARL detects two backend frameworks: paddle, torch. Use paddle by default.
To use torch as backend, `export PARL_BACKEND=torch` before running the scripts.
```

Sources: [parl/__init__.py:38-50]()

### Backend-Specific Code Loading

The backend selection imports different module implementations:

| Backend | Core Module | Additional Imports |
|---------|-------------|-------------------|
| **paddle** | `parl.core.paddle.*` | Signal handler disabled via `paddle.disable_signal_handler()` |
| **fluid** | `parl.core.fluid.*` | `parl.core.fluid.plutils.compiler.compile` |
| **torch** | `parl.core.torch.*` | Requires assertion `_HAS_TORCH` |

Each backend provides implementations of:
- `Model` base class
- `Algorithm` base class  
- `Agent` base class

Backend-specific algorithms are loaded from `parl.algorithms.paddle.*` or `parl.algorithms.torch.*`.

Sources: [parl/__init__.py:29-50]()

### Special Configuration: Parallelization-Only Mode

To use only PARL's distributed execution features without loading RL frameworks:

```bash
export XPARL_igonre_core=1
python your_script.py
```

This skips all core module loading and only imports `parl.remote` functionality.

Sources: [parl/__init__.py:23]()

---

## Verification and Testing

### Basic Installation Verification

After installation, verify PARL is correctly installed:

```python
import parl
print(parl.__version__)  # Should print: 2.2.1
```

Check which backend is loaded:
```python
import parl
# Look for log messages indicating backend selection
# Or check if backend-specific classes are available:
from parl import Model, Algorithm, Agent
```

Sources: [parl/__init__.py:15]()

### Testing Remote Features (Non-Windows)

Verify the distributed system is available:

```python
import parl
from parl import remote_class, connect

@remote_class
class TestActor:
    def hello(self):
        return "Hello from remote actor"

# This should work without error
print("Remote features available")
```

On Windows, this import will be skipped:
```python
import sys
if sys.platform != 'win32':
    from parl import remote_class, connect
else:
    print("Remote features not available on Windows")
```

Sources: [parl/__init__.py:53-54]()

### Running Unit Tests

The project uses CMake for test orchestration. Key test categories:

```bash
# Standard unit tests (excludes remote tests)
mkdir build && cd build
cmake ..
ctest --output-on-failure -j20

# Serial tests (cannot run in parallel)
cmake .. -DIS_TESTING_SERIALLY=ON
ctest --output-on-failure

# Remote/distributed tests
cmake .. -DIS_TESTING_REMOTE=ON
ctest --output-on-failure

# PyTorch-specific tests
cmake .. -DIS_TESTING_TORCH=ON
ctest --output-on-failure

# Import-only test
cmake .. -DIS_TESTING_IMPORT=ON
ctest --output-on-failure
```

Sources: [CMakeLists.txt:20-27](), [.teamcity/build.sh:146-169]()

### CI/CD Test Pipeline

```mermaid
graph LR
    subgraph "GitHub Actions Workflow"
        CheckStyle["CheckStyle<br/>Python 3.7"]
        PaddleTest["UnitTestPaddle<br/>Python 3.8, 3.9"]
        TorchTest["UnitTestTorch<br/>Python 3.8"]
        ExampleTest["TestExamples<br/>Python 3.8"]
    end
    
    subgraph "Test Stages"
        Style["pre-commit hooks<br/>Code formatting"]
        Import["Import test<br/>pip install + import parl"]
        CoreTests["Core tests<br/>DIS_TESTING_SERIALLY<br/>DIS_TESTING_REMOTE"]
        Examples["Example scripts<br/>QuickStart, DQN, PPO, etc."]
    end
    
    CheckStyle --> Style
    PaddleTest --> Import
    PaddleTest --> CoreTests
    TorchTest --> Import
    TorchTest --> CoreTests
    ExampleTest --> Examples
    
    style CheckStyle fill:#f9f9f9
    style PaddleTest fill:#f9f9f9
    style TorchTest fill:#f9f9f9
    style ExampleTest fill:#f9f9f9
```

The CI pipeline validates:
- Code style compliance
- Package installation across Python 3.8 and 3.9
- Core functionality with both PaddlePaddle and PyTorch backends
- Example scripts execution
- Distributed features (when applicable)

Sources: [.github/workflows/unittest.yml:1-114](), [.teamcity/action_build.sh:175-224]()

---

## Environment Configuration

### Critical Environment Variables

| Variable | Purpose | Values | Default |
|----------|---------|--------|---------|
| `PARL_BACKEND` | Select deep learning backend | `paddle`, `torch`, `fluid` | Auto-detect |
| `XPARL_igonre_core` | Skip loading RL frameworks | `1` (any value) | Not set |
| `CUDA_VISIBLE_DEVICES` | Control GPU visibility | GPU indices (e.g., `0,1`) | All GPUs |
| `FLAGS_fraction_of_gpu_memory_to_use` | Limit GPU memory (PaddlePaddle) | Float 0.0-1.0 | 1.0 |
| `LC_ALL`, `LANG` | Character encoding | `C.UTF-8` | System default |
| `LD_LIBRARY_PATH` | Library search path | Colon-separated paths | System default |

Sources: [parl/__init__.py:24](), [.teamcity/build.sh:26-29,126]()

### GPU Configuration

**Setting visible GPUs:**
```bash
# Use only GPU 0
export CUDA_VISIBLE_DEVICES=0
python train.py

# Use GPUs 0 and 2
export CUDA_VISIBLE_DEVICES=0,2
python train.py

# CPU-only mode
export CUDA_VISIBLE_DEVICES=""
python train.py
```

**Limiting GPU memory usage (PaddlePaddle):**
```bash
# Use only 5% of GPU memory per process
export FLAGS_fraction_of_gpu_memory_to_use=0.05
python train.py
```

This is particularly useful when running multiple processes or tests.

Sources: [.teamcity/build.sh:126]()

### Python Path Configuration

For development installations or when PaddlePaddle is in a non-standard location:

```bash
export PYTHONPATH=/path/to/parl:$PYTHONPATH
export PADDLE_PYTHON_PATH=/path/to/paddlepaddle
```

The `PADDLE_PYTHON_PATH` is used by CMake tests.

Sources: [CMakeLists.txt:29]()

---

## Platform-Specific Installation

### Linux Installation

Standard installation process. Ensure system dependencies are installed:

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y cmake libgflags-dev libgoogle-glog-dev libomp-dev

# Install PARL
pip install parl

# Install backend
pip install paddlepaddle>=2.3.1
# Or for GPU
pip install paddlepaddle-gpu>=2.3.1
```

Sources: [.github/workflows/unittest.yml:46-50]()

### macOS Installation

```bash
# Install via pip (no system dependencies required for basic usage)
pip install parl

# Install backend
pip install paddlepaddle>=2.3.1
```

macOS supports all features except GPU acceleration (unless using eGPU).

### Windows Installation

```bash
# Install PARL
pip install parl

# Install backend
pip install paddlepaddle>=2.3.1
```

**Important Windows Limitations:**
- `xparl` distributed features are **not available**
- `@parl.remote_class` decorator is not imported
- `parl.connect()` function is not available
- Local training and algorithm development work normally

The remote module is conditionally imported only on non-Windows platforms:
```python
if not _IS_WINDOWS:
    from parl.remote import remote_class, connect
```

Sources: [parl/__init__.py:53-54]()

---

## Installation Workflow Summary

```mermaid
graph TB
    Start["Installation<br/>Decision"]
    
    CheckPlatform{"Platform?"}
    Linux["Linux/macOS"]
    Windows["Windows"]
    
    SystemDeps["Install system dependencies<br/>cmake, libgflags, etc.<br/>(Linux only)"]
    
    InstallMethod{"Installation<br/>Method?"}
    PipInstall["pip install parl"]
    SourceInstall["git clone && pip install -e ."]
    
    SelectBackend["Choose Backend:<br/>paddlepaddle or torch"]
    InstallBackend["pip install paddlepaddle>=2.3.1<br/>or<br/>pip install torch"]
    
    SetEnv["Optional: Set environment<br/>export PARL_BACKEND=paddle"]
    
    Verify["Verification:<br/>import parl<br/>print(parl.__version__)"]
    
    TestRemote{"Need distributed<br/>features?"}
    WindowsNote["Note: Not available<br/>on Windows"]
    StartXparl["Test with xparl:<br/>xparl start --port 8080"]
    
    Done["Installation Complete"]
    
    Start --> CheckPlatform
    CheckPlatform --> Linux
    CheckPlatform --> Windows
    
    Linux --> SystemDeps
    Windows --> InstallMethod
    SystemDeps --> InstallMethod
    
    InstallMethod --> PipInstall
    InstallMethod --> SourceInstall
    
    PipInstall --> SelectBackend
    SourceInstall --> SelectBackend
    
    SelectBackend --> InstallBackend
    InstallBackend --> SetEnv
    SetEnv --> Verify
    
    Verify --> TestRemote
    TestRemote -->|Yes + Windows| WindowsNote
    TestRemote -->|Yes + Linux/macOS| StartXparl
    TestRemote -->|No| Done
    
    WindowsNote --> Done
    StartXparl --> Done
    
    style Start fill:#f9f9f9
    style Done fill:#f9f9f9
```

Sources: [README.md:84-94](), [parl/__init__.py:23-54](), [setup.py:62-101]()

---

## Common Installation Issues

### Issue: Import Error - No Module Named 'parl'

**Symptom:**
```python
>>> import parl
ModuleNotFoundError: No module named 'parl'
```

**Solution:**
Ensure PARL is installed in the current Python environment:
```bash
pip install parl
# Verify installation
pip show parl
```

### Issue: Backend Not Detected

**Symptom:**
```
No backend framework found (paddle/torch)
```

**Solution:**
Install at least one backend:
```bash
pip install paddlepaddle>=2.3.1
# Or
pip install torch
```

Verify detection:
```python
import parl
# Check for log messages about backend selection
```

### Issue: Remote Features Not Available on Windows

**Symptom:**
```python
>>> from parl import remote_class
ImportError: cannot import name 'remote_class'
```

**Solution:**
Remote features are not supported on Windows. Use Linux or macOS for distributed training, or use Windows for local development only.

Sources: [parl/__init__.py:53-54]()

### Issue: PyZMQ Version Conflict

**Symptom:**
```
ERROR: pyzmq X.X.X does not match required version
```

**Solution:**
PARL requires specific PyZMQ versions based on Python version:
```bash
# For Python < 3.9
pip install pyzmq==18.1.1

# For Python >= 3.9
pip install pyzmq==22.3.0
```

Sources: [setup.py:74-75]()

### Issue: gRPC Protobuf Version Conflict

**Symptom:**
```
TypeError: Descriptors cannot not be created directly
```

**Solution:**
Ensure protobuf version is compatible:
```bash
pip install "protobuf>=3.14.0,<=3.20.0"
```

Sources: [setup.py:87]()

### Issue: TensorBoard Import Error

**Symptom:**
```
ImportError: cannot import name 'SummaryWriter'
```

**Solution:**
Reinstall TensorBoard dependencies:
```bash
pip install tensorboardX==2.5
pip install "tensorboard<=2.11.0"
```

Sources: [setup.py:79-80]()

---

## Next Steps

After successful installation:

1. **For local RL development**: See [Tutorial Examples](#5) for beginner and advanced tutorials
2. **For distributed training**: See [Getting Started with XPARL](#3.1) to set up a cluster
3. **For specific algorithms**: See [Single-Agent Algorithms](#4.1) or [Multi-Agent Algorithms](#4.2)
4. **For contributing**: See [Development and Testing](#8) for development environment setup

The installation provides access to all PARL features appropriate for your platform and chosen backend framework.

---

