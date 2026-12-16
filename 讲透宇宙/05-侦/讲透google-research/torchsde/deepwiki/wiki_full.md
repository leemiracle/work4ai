# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DOCUMENTATION.md](DOCUMENTATION.md)
- [README.md](README.md)
- [examples/latent_sde.py](examples/latent_sde.py)
- [examples/latent_sde_lorenz.py](examples/latent_sde_lorenz.py)
- [examples/sde_gan.py](examples/sde_gan.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

The torchsde library is a PyTorch-based implementation of differentiable stochastic differential equation (SDE) solvers with GPU support and efficient backpropagation. This library enables researchers and practitioners to solve SDEs numerically while maintaining full differentiability for machine learning applications.

This document provides a high-level overview of the library's architecture, core components, and integration workflow. For detailed usage instructions, see [User Guide](#3). For specific API documentation, see [API Reference](#6). For advanced features like adjoint methods and custom solvers, see [Advanced Features](#4).

## Core Architecture

The torchsde library follows a modular architecture with clear separation between the public API, core integration engines, numerical methods, and stochastic processes:

```mermaid
graph TB
    subgraph "Public API Layer"
        INIT["torchsde.__init__.py<br/>Package Interface"]
        SDEINT["sdeint / sdeint_adjoint<br/>Core Functions"]
        BROWNIAN["BrownianInterval<br/>BrownianPath<br/>BrownianTree"]
        BASESDE["BaseSDE<br/>SDEIto<br/>SDEStratonovich"]
    end
    
    subgraph "Core Integration Engine"
        CORE_SDEINT["_core/sdeint.py<br/>Forward Integration"]
        CORE_ADJOINT["_core/adjoint.py<br/>Adjoint Integration"]
        ADJOINT_SDE["_core/adjoint_sde.py<br/>Adjoint SDE Dynamics"]
    end
    
    subgraph "Numerical Methods"
        METHODS["_core/methods/<br/>Solver Registry"]
        EULER["euler<br/>Euler-Maruyama"]
        MILSTEIN["milstein<br/>Milstein Method"]
        SRK["srk<br/>Stochastic Runge-Kutta"]
        HEUN["heun<br/>Heun Method"]
        REVERSIBLE["reversible_heun<br/>Reversible Heun"]
    end
    
    subgraph "Stochastic Processes"
        BROWNIAN_INTERVAL["_brownian/brownian_interval.py<br/>Efficient Brownian Motion"]
        BASE_BROWNIAN["_brownian/base_brownian.py<br/>Base Classes"]
    end
    
    subgraph "SDE Problem Definition"
        BASE_SDE_IMPL["_core/base_sde.py<br/>SDE Abstractions"]
        FORWARD_SDE["ForwardSDE Wrapper"]
        LOGQP_SDE["SDELogqp Wrapper"]
    end
    
    INIT --> SDEINT
    INIT --> BROWNIAN
    INIT --> BASESDE
    
    SDEINT --> CORE_SDEINT
    SDEINT --> CORE_ADJOINT
    
    CORE_SDEINT --> METHODS
    CORE_ADJOINT --> METHODS
    CORE_ADJOINT --> ADJOINT_SDE
    
    METHODS --> EULER
    METHODS --> MILSTEIN
    METHODS --> SRK
    METHODS --> HEUN
    METHODS --> REVERSIBLE
    
    BROWNIAN --> BROWNIAN_INTERVAL
    BROWNIAN --> BASE_BROWNIAN
    
    BASESDE --> BASE_SDE_IMPL
    BASE_SDE_IMPL --> FORWARD_SDE
    BASE_SDE_IMPL --> LOGQP_SDE
    
    CORE_SDEINT --> BROWNIAN_INTERVAL
    CORE_ADJOINT --> BROWNIAN_INTERVAL
```

Sources: [torchsde/__init__.py](), [_core/sdeint.py](), [_core/adjoint.py](), [_core/methods/__init__.py](), [_brownian/brownian_interval.py](), [_core/base_sde.py]()

## Main Components

### Public API Functions

The library exposes two primary integration functions:

| Function | Purpose | Memory Usage | Computation Time |
|----------|---------|--------------|------------------|
| `sdeint` | Forward SDE integration | Higher | Faster |
| `sdeint_adjoint` | Memory-efficient adjoint integration | Lower | Slower |

Both functions accept the same core parameters: an SDE object, initial conditions `y0`, and time points `ts`, returning the integrated solution.

### SDE Base Classes

The library provides base classes for defining stochastic differential equations:

```mermaid
graph TB
    BASESDE["BaseSDE<br/>Abstract Base Class"]
    SDEITO["SDEIto<br/>Ito Interpretation"]
    SDESTRATONOVICH["SDEStratonovich<br/>Stratonovich Interpretation"]
    
    USER_SDE["User SDE Class<br/>Extends SDEIto/SDEStratonovich"]
    
    BASESDE --> SDEITO
    BASESDE --> SDESTRATONOVICH
    SDEITO --> USER_SDE
    SDESTRATONOVICH --> USER_SDE
    
    METHODS_REQ["Required Methods:<br/>f(t, y) - drift<br/>g(t, y) - diffusion"]
    ATTRIBUTES_REQ["Required Attributes:<br/>sde_type<br/>noise_type"]
    
    USER_SDE --> METHODS_REQ
    USER_SDE --> ATTRIBUTES_REQ
```

Sources: [_core/base_sde.py](), [README.md:28-47]()

### Noise Types and Solver Compatibility

The library supports different noise structures that affect computational efficiency and solver availability:

| Noise Type | Description | Solver Compatibility | Use Case |
|------------|-------------|---------------------|----------|
| `scalar` | Single Brownian motion | All solvers | Simple 1D noise |
| `diagonal` | Element-wise diffusion | All solvers | Independent noise per state |
| `additive` | State-independent diffusion | All solvers | Constant noise |
| `general` | Full diffusion matrix | Limited solvers | Complex noise interactions |

### Brownian Motion Generation

The library provides multiple implementations for generating Brownian motion:

```mermaid
graph TB
    BROWNIAN_BASE["Base Brownian Motion"]
    BROWNIAN_INTERVAL["BrownianInterval<br/>Efficient tree-based sampling"]
    BROWNIAN_PATH["BrownianPath<br/>Fixed path storage"]
    BROWNIAN_TREE["BrownianTree<br/>Tree-based legacy"]
    
    BROWNIAN_BASE --> BROWNIAN_INTERVAL
    BROWNIAN_BASE --> BROWNIAN_PATH
    BROWNIAN_BASE --> BROWNIAN_TREE
    
    FEATURES_INTERVAL["Features:<br/>Memory efficient<br/>Adaptive querying<br/>Levy area support"]
    FEATURES_PATH["Features:<br/>Fixed randomness<br/>Simple interface<br/>Memory intensive"]
    FEATURES_TREE["Features:<br/>Tree structure<br/>Legacy support<br/>Deterministic"]
    
    BROWNIAN_INTERVAL --> FEATURES_INTERVAL
    BROWNIAN_PATH --> FEATURES_PATH
    BROWNIAN_TREE --> FEATURES_TREE
```

Sources: [_brownian/brownian_interval.py](), [_brownian/brownian_path.py](), [_brownian/brownian_tree.py](), [DOCUMENTATION.md:146-230]()

## Integration Workflow

The SDE integration process follows a well-defined pipeline:

```mermaid
graph TD
    USER_INPUT["User Input:<br/>SDE class, y0, ts"]
    VALIDATION["Input Validation<br/>sde_type, noise_type"]
    WRAPPER["SDE Wrapping<br/>ForwardSDE, SDELogqp"]
    METHOD_SELECT["Method Selection<br/>Based on SDE properties"]
    BM_SETUP["Brownian Motion Setup<br/>BrownianInterval creation"]
    SOLVER_INIT["Solver Initialization<br/>BaseSDESolver instance"]
    INTEGRATION["Integration Loop<br/>Repeated solver.step()"]
    INTERPOLATION["Output Interpolation<br/>Match requested time points"]
    RESULT["Solution Tensor<br/>Shape: (t_size, batch_size, state_size)"]
    
    USER_INPUT --> VALIDATION
    VALIDATION --> WRAPPER
    WRAPPER --> METHOD_SELECT
    METHOD_SELECT --> BM_SETUP
    BM_SETUP --> SOLVER_INIT
    SOLVER_INIT --> INTEGRATION
    INTEGRATION --> INTERPOLATION
    INTERPOLATION --> RESULT
    
    ADJOINT_BRANCH["Adjoint Method<br/>Memory-efficient gradients"]
    ADAPTIVE_BRANCH["Adaptive Stepping<br/>Error control"]
    
    INTEGRATION -.-> ADJOINT_BRANCH
    INTEGRATION -.-> ADAPTIVE_BRANCH
```

Sources: [_core/sdeint.py](), [_core/adjoint.py](), [_core/base_solver.py]()

## Key Applications

The library supports several important application domains:

### Machine Learning Applications

```mermaid
graph TB
    TORCHSDE["torchsde Library"]
    
    LATENT_SDE["Latent SDEs<br/>examples/latent_sde.py<br/>Variational time series modeling"]
    SDE_GAN["Neural SDE GANs<br/>examples/sde_gan.py<br/>Generative modeling"]
    CONT_DDPM["Continuous Diffusion<br/>examples/cont_ddpm.py<br/>Score-based models"]
    
    TORCHSDE --> LATENT_SDE
    TORCHSDE --> SDE_GAN
    TORCHSDE --> CONT_DDPM
    
    FEATURES_LATENT["Features:<br/>Uncertainty quantification<br/>Irregularly sampled data<br/>Posterior inference"]
    FEATURES_GAN["Features:<br/>Continuous-time generation<br/>Neural CDE discriminator<br/>Reversible integration"]
    FEATURES_DDPM["Features:<br/>Score matching<br/>Reverse-time SDEs<br/>High-quality sampling"]
    
    LATENT_SDE --> FEATURES_LATENT
    SDE_GAN --> FEATURES_GAN
    CONT_DDPM --> FEATURES_DDPM
```

Sources: [examples/latent_sde.py](), [examples/sde_gan.py](), [README.md:61-78]()

### Research and Development

The library includes comprehensive tools for research:

| Component | Purpose | Location |
|-----------|---------|----------|
| Diagnostics | Convergence analysis and method validation | `diagnostics/` |
| Benchmarks | Performance analysis and comparison | `benchmarks/` |
| Test Problems | Analytical and neural SDE test cases | `tests/problems.py` |
| Testing Framework | Gradient checking and validation | `tests/` |

## System Requirements and Installation

The library requires Python ≥3.8 and PyTorch ≥1.6.0, with additional dependencies on NumPy, SciPy, and trampoline for internal operations. Installation is available through pip:

```bash
pip install torchsde
```

The library is designed as a research project rather than a production system, with ongoing development focused on advancing the state of differentiable SDE solving.

Sources: [setup.py:42-53](), [README.md:9-14](), [README.md:112]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/latent_sde.py](examples/latent_sde.py)
- [examples/latent_sde_lorenz.py](examples/latent_sde_lorenz.py)
- [examples/sde_gan.py](examples/sde_gan.py)
- [setup.py](setup.py)

</details>



This page covers the installation process, system requirements, and initial setup procedures for the torchsde library. It provides the necessary steps to get torchsde running in your Python environment and verify that the installation is working correctly.

For guidance on basic usage after installation, see [Quick Start](#1.2). For comprehensive API documentation, see [API Reference](#6).

## System Requirements

The torchsde library has specific minimum requirements that must be met before installation:

| Component | Minimum Version | Notes |
|-----------|----------------|-------|
| Python | 3.8+ | Core runtime requirement |
| PyTorch | 1.6.0+ | Primary tensor computation backend |
| NumPy | 1.19+ | Numerical operations |
| SciPy | 1.5+ | Statistical functions |

### Platform Support

The library is tested and supported on multiple operating systems:

```mermaid
graph TB
    subgraph "Supported Platforms"
        UBUNTU["ubuntu-latest<br/>Linux Distribution"]
        MACOS["macOS-latest<br/>Apple Silicon & Intel"]  
        WINDOWS["windows-latest<br/>Windows 10/11"]
    end
    
    subgraph "Python Versions"
        PY38["Python 3.8<br/>Minimum Supported"]
    end
    
    subgraph "Testing Matrix"
        CI["GitHub Actions CI<br/>Automated Testing"]
    end
    
    UBUNTU --> CI
    MACOS --> CI
    WINDOWS --> CI
    PY38 --> CI
```

**Testing Framework Configuration**
The continuous integration setup validates compatibility across platforms using automated testing workflows.

Sources: [.github/workflows/run_tests.yml:14-19](), [setup.py:48]()

## Installation Methods

### Standard Installation

The recommended installation method uses the Python Package Index (PyPI):

```bash
pip install torchsde
```

This command installs torchsde along with all required dependencies automatically.

### Development Installation

For development work or to access the latest features, install from source:

```bash
git clone https://github.com/google-research/torchsde
cd torchsde
pip install -e .
```

The `-e` flag creates an editable installation, allowing changes to the source code to be reflected immediately.

### Installation with Specific PyTorch Builds

For CPU-only PyTorch installations or specific CUDA versions:

```bash
pip install torchsde --extra-index-url https://download.pytorch.org/whl/cpu
```

```mermaid
flowchart TD
    START["Installation Request"]
    
    subgraph "Package Resolution"
        PYPI["PyPI Repository<br/>torchsde package"]
        TORCH_INDEX["PyTorch Index<br/>download.pytorch.org/whl"]
    end
    
    subgraph "Core Dependencies"
        NUMPY["numpy>=1.19"]
        SCIPY["scipy>=1.5"] 
        TORCH["torch>=1.6.0"]
        TRAMPOLINE["trampoline>=0.1.2"]
    end
    
    subgraph "Installation Result"
        TORCHSDE["torchsde Package<br/>Installed and Ready"]
    end
    
    START --> PYPI
    PYPI --> NUMPY
    PYPI --> SCIPY
    PYPI --> TORCH
    PYPI --> TRAMPOLINE
    
    TORCH_INDEX --> TORCH
    
    NUMPY --> TORCHSDE
    SCIPY --> TORCHSDE
    TORCH --> TORCHSDE
    TRAMPOLINE --> TORCHSDE
```

**Dependency Resolution Process**
The installation process automatically resolves and installs all required dependencies from their respective repositories.

Sources: [README.md:10-12](), [setup.py:42-47](), [.github/workflows/run_tests.yml:32-34]()

## Installation Verification

### Basic Import Test

Verify the installation by importing the main module:

```python
import torchsde
print(f"torchsde version: {torchsde.__version__}")
```

### Core Functionality Test

Test basic SDE integration functionality:

```python
import torch
import torchsde

# Verify core functions are available
assert hasattr(torchsde, 'sdeint')
assert hasattr(torchsde, 'sdeint_adjoint') 
assert hasattr(torchsde, 'BrownianInterval')

# Test device availability
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f"Using device: {device}")
```

### Complete Integration Test

Run a minimal SDE to verify full functionality:

```python
import torch
import torchsde

class TestSDE(torch.nn.Module):
    noise_type = 'scalar'
    sde_type = 'ito'
    
    def f(self, t, y):
        return -y  # Simple drift
    
    def g(self, t, y):
        return torch.ones_like(y) * 0.1  # Constant diffusion

# Test integration
sde = TestSDE()
y0 = torch.tensor([1.0])
ts = torch.linspace(0, 1, 10)
ys = torchsde.sdeint(sde, y0, ts)
print(f"Integration successful. Final value: {ys[-1].item():.4f}")
```

```mermaid
graph TB
    subgraph "Verification Steps"
        IMPORT["import torchsde<br/>Basic Module Import"]
        ATTRS["Check Attributes<br/>sdeint, BrownianInterval"]
        DEVICE["Device Detection<br/>CUDA availability"]
        TESTSDE["TestSDE Class<br/>f(), g() methods"]
        INTEGRATE["torchsde.sdeint()<br/>Full Integration Test"]
    end
    
    subgraph "Expected Results"
        VERSION["Version String<br/>__version__ attribute"]
        FUNCTIONS["Core Functions<br/>Available and Callable"]
        GPU_CPU["Device Selection<br/>cuda or cpu"]
        SOLUTION["Numerical Solution<br/>Tensor Output"]
    end
    
    IMPORT --> VERSION
    ATTRS --> FUNCTIONS
    DEVICE --> GPU_CPU
    TESTSDE --> INTEGRATE
    INTEGRATE --> SOLUTION
```

**Installation Verification Workflow**
The verification process tests progressively more complex functionality to ensure all components are working correctly.

Sources: [README.md:21-54](), [examples/latent_sde.py:406]()

## Optional Dependencies

### Example Dependencies

To run the provided examples, install additional packages:

```bash
# For latent SDE examples
pip install matplotlib tqdm

# For SDE GAN examples  
pip install fire
pip install git+https://github.com/patrick-kidger/torchcde.git

# For Lorenz attractor example
pip install fire matplotlib
```

### Development Dependencies

For development and testing:

```bash
pip install pytest flake8
```

| Package | Purpose | Required For |
|---------|---------|--------------|
| `matplotlib` | Plotting and visualization | Most examples |
| `tqdm` | Progress bars | Training loops |
| `fire` | Command-line interfaces | Advanced examples |
| `torchcde` | Neural CDEs | SDE GAN example |
| `pytest` | Unit testing | Development |
| `flake8` | Code linting | Development |

Sources: [examples/latent_sde.py:24-28](), [examples/sde_gan.py:25-27](), [.github/workflows/run_tests.yml:51-54]()

## Common Setup Patterns

### Device Configuration

Standard device selection pattern used throughout the codebase:

```python
import torch

# Automatic device selection
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Manual device override for CPU-only
device = torch.device('cpu')  # Force CPU usage
```

### Random Seed Management

For reproducible results across experiments:

```python
import random
import numpy as np
import torch

def manual_seed(seed: int):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)

# Set seed for reproducibility
manual_seed(42)
```

### Memory Management

For large-scale computations:

```python
# Enable memory-efficient adjoint methods
import torchsde

# Use adjoint method for backpropagation
ys = torchsde.sdeint_adjoint(sde, y0, ts)

# Clear GPU cache periodically
if torch.cuda.is_available():
    torch.cuda.empty_cache()
```

```mermaid
graph LR
    subgraph "Setup Components"
        DEVICE["Device Selection<br/>torch.device()"]
        SEED["Random Seeds<br/>manual_seed()"]
        MEMORY["Memory Management<br/>adjoint methods"]
    end
    
    subgraph "Configuration Options"
        GPU["CUDA Available<br/>GPU acceleration"]
        CPU["CPU Fallback<br/>Compatibility mode"]
        REPRO["Reproducible<br/>Fixed random state"]
        EFFICIENT["Memory Efficient<br/>Adjoint backprop"]
    end
    
    DEVICE --> GPU
    DEVICE --> CPU
    SEED --> REPRO
    MEMORY --> EFFICIENT
```

**Common Setup Configuration**
These patterns are consistently used across examples and provide best practices for torchsde usage.

Sources: [examples/latent_sde.py:74-77](), [examples/latent_sde.py:406](), [examples/latent_sde.py:415]()

## Troubleshooting

### Common Installation Issues

**PyTorch Version Conflicts**
If you encounter PyTorch version issues:
```bash
pip install torch>=1.6.0 --upgrade
pip install torchsde --no-deps --force-reinstall
pip install numpy scipy trampoline
```

**CUDA Compatibility**
For CUDA-related issues:
```bash
# Check PyTorch CUDA support
python -c "import torch; print(torch.cuda.is_available())"

# Install CPU-only version if needed
pip install torch torchsde --extra-index-url https://download.pytorch.org/whl/cpu
```

**Import Errors**
If `import torchsde` fails:
1. Verify Python version: `python --version`
2. Check installed packages: `pip list | grep torchsde`
3. Try fresh virtual environment installation

### Performance Verification

Test computational performance:

```python
import time
import torch
import torchsde

# Performance benchmark
class PerfSDE(torch.nn.Module):
    noise_type = 'scalar'
    sde_type = 'ito'
    
    def f(self, t, y): return -0.5 * y
    def g(self, t, y): return 0.1 * torch.ones_like(y)

sde = PerfSDE()
y0 = torch.randn(1000, 10)  # Large batch
ts = torch.linspace(0, 1, 100)

start_time = time.time()
ys = torchsde.sdeint(sde, y0, ts)
elapsed = time.time() - start_time
print(f"Integration time: {elapsed:.2f}s for {y0.shape[0]} trajectories")
```

Sources: [setup.py:42-53](), [.github/workflows/run_tests.yml:32-37](), [README.md:14]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [README.md](README.md)
- [benchmarks/brownian.py](benchmarks/brownian.py)
- [examples/latent_sde.py](examples/latent_sde.py)
- [examples/latent_sde_lorenz.py](examples/latent_sde_lorenz.py)
- [examples/sde_gan.py](examples/sde_gan.py)
- [setup.py](setup.py)
- [torchsde/__init__.py](torchsde/__init__.py)
- [torchsde/_brownian/__init__.py](torchsde/_brownian/__init__.py)
- [torchsde/_core/adaptive_stepping.py](torchsde/_core/adaptive_stepping.py)

</details>



This page provides a minimal working example to get you started with torchsde's basic SDE integration functionality. It covers the essential workflow from defining an SDE to obtaining numerical solutions.

For detailed information about SDE mathematical foundations, see [Core Concepts](#2). For comprehensive API documentation, see [API Reference](#6). For advanced features like adjoint methods and custom solvers, see [Advanced Features](#4).

## Overview

The torchsde library follows a simple three-step workflow: define your SDE by implementing drift and diffusion functions, specify initial conditions and time points, then call the integration function. The library handles the numerical integration and returns the solution trajectory.

**Basic Workflow**
```mermaid
graph LR
    A["Define SDE Class"] --> B["Set Initial Conditions"]
    B --> C["Call torchsde.sdeint()"]
    C --> D["Get Solution Trajectory"]
    
    A1["Inherit from SDEIto/SDEStratonovich"] --> A
    A2["Implement f() and g() methods"] --> A
    A3["Set noise_type and sde_type"] --> A
```

Sources: [README.md:21-55](), [torchsde/__init__.py:15-25]()

## Core Components

The library's main interface consists of integration functions, SDE base classes, and Brownian motion generators. Understanding these components is essential for effective usage.

**Key Classes and Functions**
```mermaid
graph TD
    User["User SDE Class"] --> BaseSDE["torchsde.BaseSDE"]
    BaseSDE --> SDEIto["torchsde.SDEIto"]
    BaseSDE --> SDEStratonovich["torchsde.SDEStratonovich"]
    
    User --> Methods["f() - Drift Function<br/>g() - Diffusion Function"]
    User --> Attributes["noise_type<br/>sde_type"]
    
    Integration["torchsde.sdeint()"] --> Solver["Numerical Solver"]
    IntegrationAdj["torchsde.sdeint_adjoint()"] --> SolverAdj["Adjoint Solver"]
    
    Brownian["BrownianInterval<br/>BrownianPath<br/>BrownianTree"] --> Integration
    Brownian --> IntegrationAdj
    
    User --> Integration
    User --> IntegrationAdj
```

Sources: [torchsde/__init__.py:15-19](), [torchsde/_core/base_sde.py]()

## Minimal Working Example

Here's a complete example that demonstrates the basic usage pattern. This SDE represents a linear system with general noise structure.

```python
import torch
import torchsde

# Problem dimensions
batch_size, state_size, brownian_size = 32, 3, 2
t_size = 20

class SDE(torch.nn.Module):
    noise_type = 'general'  # Options: 'diagonal', 'additive', 'scalar', 'general'
    sde_type = 'ito'        # Options: 'ito', 'stratonovich'

    def __init__(self):
        super().__init__()
        self.mu = torch.nn.Linear(state_size, state_size)
        self.sigma = torch.nn.Linear(state_size, state_size * brownian_size)

    def f(self, t, y):
        """Drift function: deterministic part of the SDE"""
        return self.mu(y)  # Shape: (batch_size, state_size)

    def g(self, t, y):
        """Diffusion function: stochastic part of the SDE"""
        return self.sigma(y).view(batch_size, state_size, brownian_size)

# Initialize and solve
sde = SDE()
y0 = torch.full((batch_size, state_size), 0.1)  # Initial condition
ts = torch.linspace(0, 1, t_size)               # Time points
ys = torchsde.sdeint(sde, y0, ts)               # Solution: (t_size, batch_size, state_size)
```

Sources: [README.md:21-55]()

## Integration Process

The `sdeint` function orchestrates the numerical integration by selecting appropriate solvers, generating Brownian motion, and managing the stepping process.

**Integration Pipeline**
```mermaid
graph TD
    Input["SDE Object + y0 + ts"] --> Validation["Contract Validation"]
    Validation --> MethodSelect["Method Selection<br/>(euler, milstein, srk, etc.)"]
    MethodSelect --> BrownianGen["Brownian Motion Generation<br/>BrownianInterval"]
    BrownianGen --> SolverInit["Initialize BaseSDESolver"]
    SolverInit --> StepLoop["Integration Loop<br/>solver.step()"]
    StepLoop --> Interpolation["Output Interpolation"]
    Interpolation --> Solution["ys: (T, batch_size, d)"]
    
    AdaptiveStep["Adaptive Stepping<br/>(optional)"] --> StepLoop
    ErrorControl["Error Control<br/>rtol, atol"] --> AdaptiveStep
```

Sources: [torchsde/_core/sdeint.py](), [torchsde/_core/adaptive_stepping.py:21-40]()

## Key Parameters

The integration functions accept several important parameters that control the numerical method and accuracy:

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `method` | Numerical solver | `'euler'` | `'euler'`, `'milstein'`, `'srk'`, `'heun'`, `'midpoint'`, `'reversible_heun'` |
| `dt` | Step size | `1e-3` | Float > 0 |
| `adaptive` | Enable adaptive stepping | `False` | `True`/`False` |
| `rtol` | Relative tolerance | `1e-5` | Float > 0 |
| `atol` | Absolute tolerance | `1e-4` | Float > 0 |
| `bm` | Brownian motion object | Auto-generated | `BrownianInterval`, `BrownianPath`, `BrownianTree` |

Sources: [torchsde/_core/sdeint.py](), [examples/latent_sde.py:149-158]()

## SDE Class Requirements

Your SDE class must inherit from `SDEIto` or `SDEStratonovich` and implement the required methods and attributes:

**Required Attributes:**
- `noise_type`: String specifying noise structure (`'diagonal'`, `'additive'`, `'scalar'`, `'general'`)
- `sde_type`: String specifying interpretation (`'ito'`, `'stratonovich'`)

**Required Methods:**
- `f(self, t, y)`: Drift function returning tensor of shape `(batch_size, state_size)`
- `g(self, t, y)`: Diffusion function returning tensor with shape depending on `noise_type`

**Diffusion Function Output Shapes:**
```mermaid
graph LR
    NoiseType["noise_type"] --> Diagonal["'diagonal'<br/>(batch_size, state_size)"]
    NoiseType --> Additive["'additive'<br/>(state_size,)"]
    NoiseType --> Scalar["'scalar'<br/>(batch_size, state_size, 1)"]
    NoiseType --> General["'general'<br/>(batch_size, state_size, brownian_size)"]
```

Sources: [torchsde/_core/base_sde.py](), [README.md:28-47]()

## Common Usage Patterns

**Basic Integration:**
```python
ys = torchsde.sdeint(sde, y0, ts)
```

**Memory-Efficient Training:**
```python
ys = torchsde.sdeint_adjoint(sde, y0, ts, method='euler')
```

**Custom Brownian Motion:**
```python
bm = torchsde.BrownianInterval(t0=0, t1=1, size=(batch_size, brownian_size))
ys = torchsde.sdeint(sde, y0, ts, bm=bm)
```

**Adaptive Stepping:**
```python
ys = torchsde.sdeint(sde, y0, ts, adaptive=True, rtol=1e-4, atol=1e-5)
```

Sources: [examples/latent_sde.py:149-167](), [benchmarks/brownian.py:142-146]()

## Next Steps

After successfully running the minimal example, explore these areas:

- **[Defining SDEs](#3.1)**: Learn about different SDE types and noise structures
- **[Numerical Methods](#3.3)**: Understand when to use different solvers
- **[Brownian Motion Classes](#3.4)**: Configure stochastic processes for your problem
- **[Examples and Applications](#5)**: See real-world usage in machine learning contexts

For immediate experimentation, try modifying the drift and diffusion functions in the example above, or explore the interactive notebook at `examples/demo.ipynb`.

Sources: [README.md:57-59](), [examples/latent_sde.py](), [examples/sde_gan.py]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DOCUMENTATION.md](DOCUMENTATION.md)
- [tests/test_sdeint.py](tests/test_sdeint.py)
- [torchsde/_core/base_sde.py](torchsde/_core/base_sde.py)

</details>



This document explains the mathematical foundations and key abstractions that underpin the torchsde library. It covers the mathematical formulation of stochastic differential equations (SDEs), the different types of SDEs and noise structures supported, and how these concepts map to the library's core classes and architecture.

For practical usage guidance, see [User Guide](#3). For implementation details of specific numerical methods, see [Numerical Methods](#3.3).

## Mathematical Foundation of SDEs

The torchsde library solves stochastic differential equations of the general form:

```
dy(t) = f(t, y(t)) dt + g(t, y(t)) dW(t)    with    y(t₀) = y₀
```

Where:
- `y(t)` is the **state vector** of dimension `d` 
- `f(t, y(t))` is the **drift function** returning a vector of size `d`
- `g(t, y(t))` is the **diffusion function** returning a matrix of size `d × m`
- `W(t)` is **Brownian motion** of dimension `m`
- `t` is time (scalar)

### SDE Mathematical Components to Code Mapping

```mermaid
graph TB
    subgraph "Mathematical SDE"
        MATH_Y["y(t)<br/>State Vector"]
        MATH_F["f(t,y)<br/>Drift Function"]
        MATH_G["g(t,y)<br/>Diffusion Function"] 
        MATH_W["W(t)<br/>Brownian Motion"]
        MATH_SDE["dy = f dt + g dW"]
    end
    
    subgraph "torchsde Code Entities"
        CODE_Y0["y0: Tensor<br/>Initial state"]
        CODE_F_METHOD["sde.f(t, y)<br/>Method implementation"]
        CODE_G_METHOD["sde.g(t, y)<br/>Method implementation"]
        CODE_BM["BrownianInterval<br/>BrownianPath<br/>BrownianTree"]
        CODE_SDEINT["sdeint(sde, y0, ts)<br/>Integration function"]
    end
    
    subgraph "Core Classes"
        BASESDE["BaseSDE<br/>Abstract base class"]
        SDEITO["SDEIto<br/>Ito interpretation"]
        SDESTRAT["SDEStratonovich<br/>Stratonovich interpretation"]
    end
    
    MATH_Y --> CODE_Y0
    MATH_F --> CODE_F_METHOD
    MATH_G --> CODE_G_METHOD
    MATH_W --> CODE_BM
    MATH_SDE --> CODE_SDEINT
    
    CODE_F_METHOD --> BASESDE
    CODE_G_METHOD --> BASESDE
    BASESDE --> SDEITO
    BASESDE --> SDESTRAT
    
    CODE_SDEINT --> BASESDE
```

Sources: [DOCUMENTATION.md:3-12](), [torchsde/_core/base_sde.py:25-40]()

## SDE Types and Interpretations

The library supports two fundamental interpretations of stochastic calculus, each with different mathematical properties and numerical requirements.

| SDE Type | Code Class | Mathematical Interpretation | Use Cases |
|----------|------------|----------------------------|-----------|
| **Ito** | `SDEIto` | Forward-looking stochastic integral | Most common in finance, filtering |
| **Stratonovich** | `SDEStratonovich` | Symmetric stochastic integral | Physics, chain rule preservation |

### SDE Type Classification in Code

```mermaid
graph TB
    subgraph "SDE_TYPES Enum"
        ITO_ENUM["SDE_TYPES.ito"]
        STRAT_ENUM["SDE_TYPES.stratonovich"]
    end
    
    subgraph "Base Classes"
        BASESDE["BaseSDE<br/>Abstract base<br/>noise_type + sde_type"]
        SDEITO["SDEIto<br/>sde_type = ito"]
        SDESTRAT["SDEStratonovich<br/>sde_type = stratonovich"]
    end
    
    subgraph "Numerical Methods"
        ITO_SOLVERS["Ito Solvers:<br/>euler<br/>milstein<br/>srk"]
        STRAT_SOLVERS["Stratonovich Solvers:<br/>midpoint<br/>heun<br/>reversible_heun"]
    end
    
    ITO_ENUM --> SDEITO
    STRAT_ENUM --> SDESTRAT
    BASESDE --> SDEITO
    BASESDE --> SDESTRAT
    
    SDEITO --> ITO_SOLVERS
    SDESTRAT --> STRAT_SOLVERS
```

Sources: [torchsde/_core/base_sde.py:227-236](), [torchsde/settings.py](), [DOCUMENTATION.md:70-83]()

## Noise Types and Structure

The diffusion function `g(t, y(t))` can have different structural forms, each enabling specific optimizations and solver choices. The `noise_type` attribute determines the shape and interpretation of the diffusion output.

| Noise Type | Diffusion Output Shape | Brownian Dimension | Description |
|------------|----------------------|-------------------|-------------|
| **scalar** | `(batch, d, 1)` | 1 | Single Brownian drives all dimensions |
| **diagonal** | `(batch, d)` | `d` | Element-wise multiplication |
| **additive** | `(batch, d, m)` | `m` | State-independent diffusion |
| **general** | `(batch, d, m)` | `m` | Full matrix diffusion |

### Noise Type Impact on Computation

```mermaid
graph TB
    subgraph "NOISE_TYPES Enum"
        SCALAR["NOISE_TYPES.scalar"]
        DIAGONAL["NOISE_TYPES.diagonal"] 
        ADDITIVE["NOISE_TYPES.additive"]
        GENERAL["NOISE_TYPES.general"]
    end
    
    subgraph "Computational Complexity"
        SCALAR_COMP["O(d) operations<br/>Shared Brownian motion"]
        DIAG_COMP["O(d) operations<br/>Element-wise products"]
        ADD_COMP["O(dm) operations<br/>Matrix-vector products<br/>No state dependence"]
        GEN_COMP["O(dm) operations<br/>Full matrix products<br/>State-dependent diffusion"]
    end
    
    subgraph "Solver Compatibility"
        SCALAR_SOLVERS["All solvers available"]
        DIAG_SOLVERS["All solvers available<br/>Optimized implementations"]
        ADD_SOLVERS["Most solvers available<br/>Special optimizations"]
        GEN_SOLVERS["Limited solver support<br/>No Milstein/SRK"]
    end
    
    SCALAR --> SCALAR_COMP --> SCALAR_SOLVERS
    DIAGONAL --> DIAG_COMP --> DIAG_SOLVERS  
    ADDITIVE --> ADD_COMP --> ADD_SOLVERS
    GENERAL --> GEN_COMP --> GEN_SOLVERS
```

Sources: [DOCUMENTATION.md:35-41](), [torchsde/_core/base_sde.py:62-74](), [tests/test_sdeint.py:131-132]()

## Core Library Architecture

The library uses a layered architecture with abstract base classes, wrapper classes for internal processing, and specialized implementations for different SDE and noise type combinations.

### Core Class Hierarchy and Responsibilities

```mermaid
graph TB
    subgraph "User Interface Layer"
        BASESDE["BaseSDE<br/>Abstract base class<br/>Validates noise_type + sde_type"]
        SDEITO["SDEIto<br/>User inherits for Ito SDEs"]
        SDESTRAT["SDEStratonovich<br/>User inherits for Stratonovich SDEs"]
    end
    
    subgraph "Internal Wrapper Layer"
        FORWARDSDE["ForwardSDE<br/>Performance optimizations<br/>Method dispatch<br/>Specialized implementations"]
        SDELOGQP["SDELogqp<br/>KL divergence calculation<br/>Augmented state space"]
        RENAMEMETHODS["RenameMethodsSDE<br/>Method name remapping<br/>API flexibility"]
    end
    
    subgraph "Core Methods (User Implements)"
        F_METHOD["f(t, y)<br/>Drift function"]
        G_METHOD["g(t, y)<br/>Diffusion function"]  
        H_METHOD["h(t, y)<br/>Prior drift (optional)"]
        SPECIALIZED["f_and_g(t, y)<br/>g_prod(t, y, v)<br/>f_and_g_prod(t, y, v)"]
    end
    
    BASESDE --> SDEITO
    BASESDE --> SDESTRAT
    
    SDEITO --> FORWARDSDE
    SDESTRAT --> FORWARDSDE
    BASESDE --> SDELOGQP
    BASESDE --> RENAMEMETHODS
    
    SDEITO -.-> F_METHOD
    SDEITO -.-> G_METHOD
    SDESTRAT -.-> F_METHOD
    SDESTRAT -.-> G_METHOD
    
    FORWARDSDE --> SPECIALIZED
    SDELOGQP --> H_METHOD
```

Sources: [torchsde/_core/base_sde.py:25-307]()

### Integration Processing Pipeline

The integration process transforms user-defined SDEs through multiple wrapper layers before numerical solution, enabling optimizations and special features like KL divergence calculation.

```mermaid
graph LR
    subgraph "User Definition"
        USER_SDE["User SDE Class<br/>extends SDEIto/SDEStratonovich<br/>implements f(), g()"]
    end
    
    subgraph "Wrapper Processing"
        VALIDATION["Contract Validation<br/>noise_type ∈ NOISE_TYPES<br/>sde_type ∈ SDE_TYPES"]
        FORWARDING["ForwardSDE Wrapping<br/>Method optimization<br/>Performance dispatch"]
        RENAMING["RenameMethodsSDE<br/>names parameter handling"]
        LOGQP["SDELogqp<br/>KL divergence augmentation"]
    end
    
    subgraph "Numerical Integration"
        METHOD_SELECT["Method Selection<br/>Based on sde_type + noise_type"]
        SOLVER_EXEC["Solver Execution<br/>BaseSDESolver concrete class"]
    end
    
    USER_SDE --> VALIDATION
    VALIDATION --> FORWARDING
    FORWARDING --> RENAMING
    RENAMING --> LOGQP
    LOGQP --> METHOD_SELECT
    METHOD_SELECT --> SOLVER_EXEC
```

Sources: [torchsde/_core/base_sde.py:42-210](), [torchsde/_core/sdeint.py]()

## Key Implementation Details

### Performance Optimizations in ForwardSDE

The `ForwardSDE` wrapper class implements several performance optimizations based on noise type and available methods:

- **Method dispatch**: One-time cost setup of optimal function calls based on available SDE methods
- **Noise-type specialization**: Different implementations for `prod()`, `g_prod_and_gdg_prod()` based on `noise_type`
- **Specialized method support**: Automatic detection and use of `f_and_g()`, `g_prod()`, `f_and_g_prod()` if provided

### Memory and Computational Trade-offs

The choice of `noise_type` significantly impacts both memory usage and computational complexity:

- `scalar` and `diagonal` noise enable the most efficient solvers and memory usage
- `general` noise requires full matrix operations but provides maximum flexibility  
- `additive` noise offers a middle ground with specialized optimizations for state-independent diffusion

Sources: [torchsde/_core/base_sde.py:44-74](), [DOCUMENTATION.md:35-41]()

---

# Page: Stochastic Differential Equations

# Stochastic Differential Equations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DOCUMENTATION.md](DOCUMENTATION.md)
- [diagnostics/stratonovich_scalar.py](diagnostics/stratonovich_scalar.py)
- [tests/problems.py](tests/problems.py)
- [torchsde/_core/methods/heun.py](torchsde/_core/methods/heun.py)

</details>



This page introduces the mathematical foundations of Stochastic Differential Equations (SDEs) as implemented in torchsde. It covers the basic mathematical formulation, the distinction between Ito and Stratonovich interpretations, and how these concepts map to the library's core abstractions. For practical guidance on implementing SDEs in code, see [Defining SDEs](#3.1). For information about numerical methods used to solve SDEs, see [Numerical Methods](#3.3).

## Mathematical Formulation

A Stochastic Differential Equation in torchsde takes the general form:

```
dy(t) = f(t, y(t)) dt + g(t, y(t)) dW(t)        y(t₀) = y₀
```

Where:
- `t` is time (scalar)
- `y(t)` is the state vector of size `n`
- `f(t, y(t))` is the drift function, returning a vector of size `n`
- `g(t, y(t))` is the diffusion function, returning a matrix of size `n × m`
- `W(t)` is Brownian motion, a vector of size `m`
- `y₀` is the initial condition at time `t₀`

### SDE Mathematical Components

```mermaid
graph TB
    subgraph "Mathematical SDE"
        STATE["y(t)<br/>State Vector<br/>Size: n"]
        TIME["t<br/>Time<br/>Scalar"]
        DRIFT["f(t, y(t))<br/>Drift Function<br/>Output: n"]
        DIFFUSION["g(t, y(t))<br/>Diffusion Function<br/>Output: n × m"]
        BROWNIAN["W(t)<br/>Brownian Motion<br/>Size: m"]
        INITIAL["y₀<br/>Initial Condition<br/>Size: n"]
    end
    
    subgraph "torchsde Implementation"
        SDE_CLASS["BaseSDE<br/>SDEIto / SDEStratonovich"]
        F_METHOD["f(t, y)<br/>drift method"]
        G_METHOD["g(t, y)<br/>diffusion method"]
        Y0_TENSOR["y0<br/>initial tensor"]
        BM_CLASS["BrownianInterval<br/>BrownianPath<br/>BrownianTree"]
    end
    
    STATE --> SDE_CLASS
    DRIFT --> F_METHOD
    DIFFUSION --> G_METHOD
    INITIAL --> Y0_TENSOR
    BROWNIAN --> BM_CLASS
    TIME --> F_METHOD
    TIME --> G_METHOD
```

Sources: [DOCUMENTATION.md:3-12](), [tests/problems.py:35-36]()

## Ito vs Stratonovich Interpretations

The torchsde library supports both Ito and Stratonovich interpretations of stochastic calculus, which differ in how they handle the stochastic integral:

### Ito Interpretation
- Uses forward differencing in the stochastic integral
- The drift function `f(t, y)` appears as written
- Martingale properties are preserved
- Chain rule requires Ito's lemma with correction terms

### Stratonovich Interpretation  
- Uses symmetric differencing in the stochastic integral
- Requires correction terms in the drift function
- Ordinary chain rule applies
- More intuitive for physical applications

### Implementation Differences

```mermaid
graph LR
    subgraph "SDE Type Selection"
        SDE_TYPES["settings.SDE_TYPES<br/>ito<br/>stratonovich"]
    end
    
    subgraph "Ito Implementation"
        ITO_SDE["SDEIto<br/>sde_type = 'ito'"]
        ITO_DRIFT["f_ito(t, y)<br/>μ * y"]
    end
    
    subgraph "Stratonovich Implementation"
        STRAT_SDE["SDEStratonovich<br/>sde_type = 'stratonovich'"]
        STRAT_DRIFT["f_stratonovich(t, y)<br/>μ * y - 0.5 * σ² * y"]
    end
    
    SDE_TYPES --> ITO_SDE
    SDE_TYPES --> STRAT_SDE
    ITO_SDE --> ITO_DRIFT
    STRAT_SDE --> STRAT_DRIFT
```

The key difference is visible in the example implementations where Stratonovich SDEs include correction terms:

| Aspect | Ito | Stratonovich |
|--------|-----|--------------|
| Drift term | `μ * y` | `μ * y - 0.5 * σ² * y` |
| Stochastic integral | Forward | Symmetric |
| Chain rule | Ito's lemma | Ordinary calculus |

Sources: [tests/problems.py:52-60](), [tests/problems.py:83-91](), [torchsde/_core/methods/heun.py:15-18]()

## Noise Type Classifications

The torchsde library categorizes SDEs based on the structure of their diffusion function `g(t, y)`, which affects both computational efficiency and solver availability:

### Noise Type Hierarchy

```mermaid
graph TD
    GENERAL["NOISE_TYPES.general<br/>g: (batch_size, n, m)<br/>Full matrix diffusion"]
    
    ADDITIVE["NOISE_TYPES.additive<br/>g: (batch_size, n, m)<br/>g independent of y"]
    
    DIAGONAL["NOISE_TYPES.diagonal<br/>g: (batch_size, n)<br/>Element-wise diffusion"]
    
    SCALAR["NOISE_TYPES.scalar<br/>g: (batch_size, n, 1)<br/>Single noise source"]
    
    GENERAL --> ADDITIVE
    GENERAL --> DIAGONAL
    GENERAL --> SCALAR
    
    ADDITIVE -.-> |"Enables optimization"| OPT1["Precomputed diffusion"]
    DIAGONAL -.-> |"Enables optimization"| OPT2["Vectorized operations"]
    SCALAR -.-> |"Enables optimization"| OPT3["Broadcast operations"]
```

### Noise Type Examples

Each noise type is demonstrated in the test problems:

| Noise Type | Class Example | Diffusion Output Shape | Key Characteristic |
|------------|---------------|------------------------|-------------------|
| `scalar` | `ExScalar` | `(batch_size, n, 1)` | Single Brownian motion affects all components |
| `diagonal` | `ExDiagonal` | `(batch_size, n)` | Independent noise per state component |
| `additive` | `ExAdditive` | `(batch_size, n, m)` | Diffusion independent of state `y` |
| `general` | `NeuralGeneral` | `(batch_size, n, m)` | Full coupling between state and noise |

Sources: [tests/problems.py:39-40](), [tests/problems.py:75-76](), [tests/problems.py:106-107](), [tests/problems.py:226-227]()

## SDE Base Classes and Type System

The mathematical SDE concepts are realized through torchsde's type system:

### Class Hierarchy Mapping

```mermaid
graph TB
    subgraph "Abstract Base"
        BASE_SDE["BaseSDE<br/>sde_type: SDE_TYPES<br/>noise_type: NOISE_TYPES"]
    end
    
    subgraph "Interpretation Classes"
        SDE_ITO["SDEIto<br/>sde_type = 'ito'"]
        SDE_STRAT["SDEStratonovich<br/>sde_type = 'stratonovich'"]
    end
    
    subgraph "Required Methods"
        F_METHOD["f(t, y)<br/>Drift implementation"]
        G_METHOD["g(t, y)<br/>Diffusion implementation"]
        H_METHOD["h(t, y)<br/>Prior drift (optional)"]
    end
    
    subgraph "Example Implementations"
        EX_DIAG["ExDiagonal<br/>noise_type = 'diagonal'"]
        EX_SCALAR["ExScalar<br/>noise_type = 'scalar'"]
        NEURAL_GEN["NeuralGeneral<br/>noise_type = 'general'"]
    end
    
    BASE_SDE --> SDE_ITO
    BASE_SDE --> SDE_STRAT
    
    SDE_ITO --> F_METHOD
    SDE_ITO --> G_METHOD
    SDE_ITO --> H_METHOD
    
    SDE_ITO --> EX_DIAG
    BASE_SDE --> EX_SCALAR
    BASE_SDE --> NEURAL_GEN
```

### Implementation Pattern

All SDE implementations follow this pattern:

1. **Inherit** from `BaseSDE`, `SDEIto`, or `SDEStratonovich`
2. **Declare** `noise_type` as a class attribute  
3. **Implement** required methods (`f`, `g`, optionally `h`)
4. **Handle** SDE type differences in method implementations

For Ito vs Stratonovich differences, implementations can either:
- Use different base classes (`SDEIto` vs `SDEStratonovich`)
- Implement conditional logic with separate methods (`f_ito` vs `f_stratonovich`)

Sources: [tests/problems.py:39-73](), [tests/problems.py:258-275](), [torchsde/settings.py]()

## Mathematical Properties and Solver Compatibility

Different SDE formulations enable different numerical methods:

### Solver Availability Matrix

| SDE Type | Noise Type | Available Methods | Strong Order |
|----------|------------|-------------------|--------------|
| Ito | scalar, diagonal, additive | euler, milstein, srk | 0.5, 1.0, 1.0 |
| Ito | general | euler | 0.5 |
| Stratonovich | scalar, diagonal, additive | euler_heun, heun, midpoint, milstein | 0.5, 1.0, 1.0, 1.0 |
| Stratonovich | general | euler_heun, heun, midpoint | 0.5, 0.5, 1.0 |

The mathematical structure directly impacts computational capabilities:
- **Milstein methods** require computing derivatives, limiting them to simpler noise structures
- **General noise** increases computational complexity and memory requirements  
- **Stratonovich SDEs** enable more efficient adjoint computations

Sources: [DOCUMENTATION.md:64-98](), [torchsde/_core/methods/heun.py:25-33](), [diagnostics/stratonovich_scalar.py:36-38]()

---

# Page: Noise Types and SDE Classifications

# Noise Types and SDE Classifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_sdeint.py](tests/test_sdeint.py)
- [torchsde/_core/base_sde.py](torchsde/_core/base_sde.py)
- [torchsde/_core/methods/__init__.py](torchsde/_core/methods/__init__.py)
- [torchsde/settings.py](torchsde/settings.py)

</details>



This document explains the different noise types and SDE (Stochastic Differential Equation) classifications supported by torchsde, their mathematical meanings, and their computational implications. These classifications determine which numerical methods can be used and how efficiently the SDE can be solved.

For information about the numerical methods themselves, see [Numerical Methods](#3.3). For details on defining SDE classes, see [Defining SDEs](#3.1).

## Noise Type Classifications

The torchsde library supports four distinct noise types that describe the structure of the diffusion term in an SDE. Each type represents different assumptions about how the noise affects the system, leading to different computational efficiencies and method availability.

### Noise Type Hierarchy

The following diagram shows the relationship between noise types and their mathematical structure:

```mermaid
graph TD
    SDE["Stochastic Differential Equation<br/>dy = f(t,y)dt + g(t,y)dW"]
    
    SDE --> GENERAL["NOISE_TYPES.general<br/>g: R^d → R^(d×m)<br/>Full diffusion matrix"]
    SDE --> DIAGONAL["NOISE_TYPES.diagonal<br/>g: R^d → R^d<br/>Diagonal diffusion"]
    SDE --> SCALAR["NOISE_TYPES.scalar<br/>g: R^d → R<br/>Single noise source"]
    SDE --> ADDITIVE["NOISE_TYPES.additive<br/>g: R^d → R^(d×m)<br/>State-independent"]
    
    GENERAL --> GENERAL_DESC["Most flexible<br/>Highest computational cost<br/>Matrix operations required"]
    DIAGONAL --> DIAGONAL_DESC["Element-wise operations<br/>Moderate efficiency<br/>No matrix inversions"]
    SCALAR --> SCALAR_DESC["Single Brownian motion<br/>Highest efficiency<br/>Simplest computations"]
    ADDITIVE --> ADDITIVE_DESC["g(t,y) = g(t)<br/>Gradient-free optimizations<br/>Simplified derivatives"]
```

**Sources:** [torchsde/settings.py:41-46](), [torchsde/_core/base_sde.py:62-74]()

### General Noise

General noise represents the most flexible case where the diffusion matrix `g(t,y)` can be any `d×m` matrix-valued function. This allows for complex correlations between different components of the noise and state variables.

**Mathematical form:** `dy = f(t,y)dt + g(t,y)dW` where `g: ℝᵈ → ℝᵈˣᵐ`

**Computational characteristics:**
- Requires matrix-vector products via `batch_mvp`
- Complex derivative computations for adjoint methods
- Support for advanced Lévy area approximations
- Highest memory and computational overhead

### Diagonal Noise

Diagonal noise assumes that each state component is affected by its own independent noise source, with no cross-correlations. The diffusion function returns a vector rather than a matrix.

**Mathematical form:** `dy_i = f_i(t,y)dt + g_i(t,y)dW_i` for each component `i`

**Computational characteristics:**
- Element-wise operations replace matrix products
- Simplified gradient computations
- More efficient memory usage
- Compatible with most numerical methods

### Scalar Noise

Scalar noise represents the case where a single Brownian motion drives all components of the system, though each component can be affected differently.

**Mathematical form:** `dy = f(t,y)dt + g(t,y)dW` where `g: ℝᵈ → ℝᵈ` and `W` is 1-dimensional

**Computational characteristics:**
- Most efficient noise type
- Single random variable generation
- Simplified Lévy area computations
- Fastest convergence for many methods

### Additive Noise

Additive noise is state-independent, meaning the diffusion term does not depend on the current state `y`. This leads to significant computational simplifications, especially for gradient-based optimization.

**Mathematical form:** `dy = f(t,y)dt + g(t)dW`

**Computational characteristics:**
- Zero derivatives of `g` with respect to `y`
- Simplified adjoint computations
- Automatic gradient-free optimizations available
- Compatible with all numerical methods

## SDE Type Classifications

The torchsde library supports both major interpretations of stochastic differential equations, which differ in how they handle the stochastic integral.

### SDE Type Implementation

```mermaid
graph LR
    subgraph "Base Classes"
        BaseSDE["BaseSDE<br/>Abstract base class"]
        SDEIto["SDEIto<br/>Inherits from BaseSDE"]
        SDEStratonovich["SDEStratonovich<br/>Inherits from BaseSDE"]
    end
    
    subgraph "Properties"
        BaseSDE --> PROPS["Properties:<br/>noise_type: NOISE_TYPES<br/>sde_type: SDE_TYPES"]
    end
    
    subgraph "Method Compatibility"
        ITO_METHODS["Itô Methods:<br/>euler<br/>milstein<br/>srk"]
        STRAT_METHODS["Stratonovich Methods:<br/>euler_heun<br/>heun<br/>midpoint<br/>log_ode"]
        BOTH_METHODS["Both Types:<br/>milstein (different impl)"]
    end
    
    SDEIto --> ITO_METHODS
    SDEStratonovich --> STRAT_METHODS
    ITO_METHODS --> BOTH_METHODS
    STRAT_METHODS --> BOTH_METHODS
```

**Sources:** [torchsde/_core/base_sde.py:227-236](), [torchsde/settings.py:48-51](), [torchsde/_core/methods/__init__.py:26-48]()

### Itô SDEs

Itô SDEs use the Itô interpretation of stochastic calculus, where the stochastic integral is defined as a limit of left-endpoint Riemann sums. This interpretation leads to the famous Itô's lemma for stochastic calculus.

**Key characteristics:**
- Martingale property preserved
- Chain rule includes correction term (Itô's lemma)
- Forward-looking in time
- Compatible with methods: `euler`, `milstein`, `srk`

### Stratonovich SDEs

Stratonovich SDEs use the Stratonovich interpretation, where the stochastic integral uses symmetric (midpoint) approximations. This interpretation preserves ordinary calculus rules but breaks the martingale property.

**Key characteristics:**
- Ordinary chain rule applies
- Symmetric interpretation
- More intuitive for physical systems
- Compatible with methods: `euler_heun`, `heun`, `midpoint`, `log_ode`

## Computational Implications

The combination of noise type and SDE type determines which numerical methods are available and their computational efficiency.

### Method Compatibility Matrix

| Method | Itô | Stratonovich | General | Diagonal | Scalar | Additive |
|--------|-----|--------------|---------|----------|--------|----------|
| `euler` | ✓ | - | ✓ | ✓ | ✓ | ✓ |
| `milstein` | ✓ | ✓ | - | ✓ | ✓ | ✓ |
| `srk` | ✓ | - | - | ✓ | ✓ | ✓ |
| `heun` | - | ✓ | ✓ | ✓ | ✓ | ✓ |
| `midpoint` | - | ✓ | ✓ | ✓ | ✓ | ✓ |
| `log_ode` | - | ✓ | ✓ | ✓ | ✓ | ✓ |

**Sources:** [tests/test_sdeint.py:124-136](), [torchsde/_core/methods/__init__.py:26-48]()

### Performance Optimizations by Noise Type

The `ForwardSDE` wrapper class implements different computational strategies based on the noise type:

```mermaid
graph TD
    ForwardSDE["ForwardSDE Wrapper"]
    
    ForwardSDE --> PROD["prod() method selection"]
    ForwardSDE --> G_PROD_GDG["g_prod_and_gdg_prod() selection"]
    ForwardSDE --> DG_GA_JVP["dg_ga_jvp_column_sum() selection"]
    
    PROD --> PROD_DIAG["DIAGONAL:<br/>prod_diagonal()<br/>g * v (element-wise)"]
    PROD --> PROD_DEFAULT["OTHERS:<br/>prod_default()<br/>batch_mvp(g, v)"]
    
    G_PROD_GDG --> GDG_DIAG["DIAGONAL:<br/>g_prod_and_gdg_prod_diagonal()<br/>Simplified VJP computation"]
    G_PROD_GDG --> GDG_ADD["ADDITIVE:<br/>g_prod_and_gdg_prod_additive()<br/>Returns 0 for derivatives"]
    G_PROD_GDG --> GDG_DEFAULT["GENERAL:<br/>g_prod_and_gdg_prod_default()<br/>Full VJP computation"]
    
    DG_GA_JVP --> JVP_GENERAL["GENERAL:<br/>dg_ga_jvp_column_sum_v1/v2()<br/>Complex JVP operations"]
    DG_GA_JVP --> JVP_ZERO["OTHERS:<br/>_return_zero()<br/>No computation needed"]
```

**Sources:** [torchsde/_core/base_sde.py:62-74](), [torchsde/_core/base_sde.py:98-210]()

## Code Implementation Details

### Base Class Structure

The noise and SDE type system is implemented through a hierarchy of classes that enforce type constraints and provide appropriate computational methods:

```mermaid
classDiagram
    class BaseSDE {
        +noise_type: NOISE_TYPES
        +sde_type: SDE_TYPES
        +__init__(noise_type, sde_type)
    }
    
    class SDEIto {
        +__init__(noise_type)
    }
    
    class SDEStratonovich {
        +__init__(noise_type)
    }
    
    class ForwardSDE {
        +_base_sde: BaseSDE
        +f()
        +g()
        +g_prod()
        +f_and_g_prod()
        +prod()
        +g_prod_and_gdg_prod()
        +dg_ga_jvp_column_sum()
    }
    
    BaseSDE <|-- SDEIto
    BaseSDE <|-- SDEStratonovich
    BaseSDE <|-- ForwardSDE
```

**Sources:** [torchsde/_core/base_sde.py:25-40](), [torchsde/_core/base_sde.py:227-236](), [torchsde/_core/base_sde.py:42-210]()

### Validation and Type Checking

The system enforces type constraints at initialization time to ensure compatibility between SDE definitions and numerical methods:

- **Noise type validation:** [torchsde/_core/base_sde.py:33-34]()
- **SDE type validation:** [torchsde/_core/base_sde.py:35-36]()
- **Method compatibility:** [tests/test_sdeint.py:124-136]()

The `NOISE_TYPES` and `SDE_TYPES` enums use a metaclass to provide membership testing and enumeration capabilities, ensuring that only valid combinations are accepted by the solver framework.

**Sources:** [torchsde/settings.py:16-26](), [torchsde/settings.py:41-51]()

---

# Page: Brownian Motion

# Brownian Motion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [tests/test_brownian_interval.py](tests/test_brownian_interval.py)
- [tests/test_brownian_path.py](tests/test_brownian_path.py)
- [tests/test_brownian_tree.py](tests/test_brownian_tree.py)
- [torchsde/_brownian/brownian_interval.py](torchsde/_brownian/brownian_interval.py)
- [torchsde/_core/methods/srk.py](torchsde/_core/methods/srk.py)

</details>



This document describes the Brownian motion generation system in torchsde, which provides efficient sampling of Brownian paths for stochastic differential equation solving. The system implements multiple strategies for generating Brownian motion with different performance characteristics and capabilities.

For information about defining SDEs that use these Brownian motion classes, see [Defining SDEs](#3.1). For details on numerical methods that consume Brownian motion, see [Numerical Methods](#3.3).

## Overview

The torchsde library provides three distinct implementations of Brownian motion generation, each optimized for different use cases:

- **BrownianInterval**: Binary tree-based implementation optimized for interval queries with caching
- **BrownianPath**: Simple linear interpolation between fixed endpoints  
- **BrownianTree**: Dyadic tree structure for deterministic path generation

```mermaid
graph TB
    subgraph "Brownian Motion Implementations"
        BaseBrownian["BaseBrownian<br/>(Abstract Base)"]
        
        BrownianInterval["BrownianInterval<br/>Binary tree + caching<br/>Optimal for adaptive stepping"]
        BrownianPath["BrownianPath<br/>Linear interpolation<br/>Simple endpoint-to-endpoint"]
        BrownianTree["BrownianTree<br/>Dyadic tree structure<br/>Deterministic path generation"]
        
        BaseBrownian --> BrownianInterval
        BaseBrownian --> BrownianPath
        BaseBrownian --> BrownianTree
    end
    
    subgraph "Core Integration"
        SDESolver["BaseSDESolver.bm<br/>Brownian motion queries"]
        SRK["SRK solver<br/>Requires Levy area"]
        Euler["Euler solver<br/>Basic increments only"]
    end
    
    subgraph "Features"
        LevyArea["Levy Area Support<br/>space-time, davie, foster"]
        Caching["LRU Caching<br/>Performance optimization"]
        Entropy["Deterministic Generation<br/>Reproducible results"]
    end
    
    BrownianInterval --> SDESolver
    BrownianPath --> SDESolver
    BrownianTree --> SDESolver
    
    SDESolver --> SRK
    SDESolver --> Euler
    
    BrownianInterval --> LevyArea
    BrownianInterval --> Caching
    BrownianInterval --> Entropy
```

Sources: [torchsde/_brownian/brownian_interval.py:1-786](), [tests/test_brownian_tree.py:1-104](), [tests/test_brownian_path.py:1-97](), [torchsde/_core/methods/srk.py:1-112]()

## BrownianInterval Implementation

The `BrownianInterval` class implements the most sophisticated Brownian motion generation strategy using a binary tree data structure with intelligent caching.

### Binary Tree Architecture

```mermaid
graph TD
    subgraph "BrownianInterval Tree Structure"
        Root["Root Interval<br/>[t0, t1]<br/>entropy=seed"]
        
        Left1["Left Child<br/>[t0, tmid]<br/>_is_left=True"]
        Right1["Right Child<br/>[tmid, t1]<br/>_is_left=False"]
        
        Left2["[t0, t0.25]"]
        Right2["[t0.25, tmid]"]
        Left3["[tmid, t0.75]"]
        Right3["[t0.75, t1]"]
        
        Root --> Left1
        Root --> Right1
        Left1 --> Left2
        Left1 --> Right2
        Right1 --> Left3
        Right1 --> Right3
    end
    
    subgraph "Key Components"
        Interval["_Interval<br/>Tree node implementation"]
        Cache["_LRUDict<br/>Result caching"]
        Seeds["SeedSequence<br/>Deterministic PRNG"]
        
        Interval --> Cache
        Interval --> Seeds
    end
    
    subgraph "Query Resolution"
        LocInner["_loc_inner()<br/>Recursive interval search"]
        IncrementLevy["_increment_and_levy_area()<br/>Brownian increment computation"]
        Trampoline["trampoline.trampoline()<br/>Stack overflow prevention"]
        
        LocInner --> IncrementLevy
        IncrementLevy --> Trampoline
    end
```

Sources: [torchsde/_brownian/brownian_interval.py:129-351](), [torchsde/_brownian/brownian_interval.py:353-786]()

### Core Data Structures

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `_Interval` | Tree node representing time interval | [torchsde/_brownian/brownian_interval.py:129-351]() |
| `_LRUDict` | Cache with size limit | [torchsde/_brownian/brownian_interval.py:114-127]() |
| `_EmptyDict` | Disabled caching option | [torchsde/_brownian/brownian_interval.py:106-112]() |
| `BrownianInterval` | Main public interface | [torchsde/_brownian/brownian_interval.py:353-786]() |

### Levy Area Approximation

The system supports multiple Levy area approximation methods for higher-order SDE solvers:

```mermaid
graph LR
    subgraph "Levy Area Types"
        None["LEVY_AREA_APPROXIMATIONS.none<br/>No Levy area computation"]
        SpaceTime["LEVY_AREA_APPROXIMATIONS.space_time<br/>Space-time Levy area H"]
        Davie["LEVY_AREA_APPROXIMATIONS.davie<br/>Davie approximation"]
        Foster["LEVY_AREA_APPROXIMATIONS.foster<br/>Foster correction"]
    end
    
    subgraph "Computation Methods"
        DavieFoster["_davie_foster_approximation()<br/>Antisymmetric correction"]
        HtoU["_H_to_U()<br/>Convert H to U integral"]
        RandnLevy["_randn_levy()<br/>Generate Levy noise"]
    end
    
    SpaceTime --> DavieFoster
    Davie --> DavieFoster
    Foster --> DavieFoster
    
    DavieFoster --> HtoU
    DavieFoster --> RandnLevy
```

Sources: [torchsde/_brownian/brownian_interval.py:78-99](), [torchsde/_brownian/brownian_interval.py:102-104](), [torchsde/_brownian/brownian_interval.py:253-255]()

### Performance Optimization

The `BrownianInterval` implementation includes several performance optimizations:

#### Caching Strategy
- **LRU Cache**: Recently computed intervals cached to avoid recomputation [torchsde/_brownian/brownian_interval.py:517-522]()
- **Last Interval Tracking**: Search starts from most recently accessed interval [torchsde/_brownian/brownian_interval.py:524-526]()
- **Dependency Tree**: Binary tree structure prevents O(N²) backward pass [torchsde/_brownian/brownian_interval.py:564-575]()

#### Adaptive Tree Construction
```python
# Pseudocode showing adaptive tree construction logic
if dt is None:
    estimate_dt_from_queries()
    if average_dt < 0.5 * tree_dt:
        refine_dependency_tree()
```

Sources: [torchsde/_brownian/brownian_interval.py:623-634](), [torchsde/_brownian/brownian_interval.py:689-712]()

## BrownianPath and BrownianTree

### BrownianPath
Simple implementation using linear interpolation between fixed endpoints. Suitable for problems where the Brownian path endpoints are known in advance.

### BrownianTree  
Uses dyadic tree structure for deterministic path generation. Provides reproducible results independent of query order when `halfway_tree=True`.

```mermaid
graph LR
    subgraph "Usage Patterns"
        FixedEnd["Fixed Endpoints<br/>BrownianPath"]
        AdaptiveQuery["Adaptive Queries<br/>BrownianInterval"]
        Deterministic["Order-Independent<br/>BrownianTree"]
    end
    
    subgraph "Trade-offs"
        Memory["Memory Usage<br/>BrownianInterval > BrownianTree > BrownianPath"]
        Speed["Query Speed<br/>BrownianPath > BrownianInterval > BrownianTree"]  
        Flexibility["Flexibility<br/>BrownianInterval > BrownianTree > BrownianPath"]
    end
    
    FixedEnd --> Memory
    AdaptiveQuery --> Speed
    Deterministic --> Flexibility
```

Sources: [tests/test_brownian_path.py:43-48](), [tests/test_brownian_tree.py:43-48]()

## Integration with SDE Solvers

Brownian motion classes integrate with SDE solvers through the `bm` attribute in `BaseSDESolver`:

```mermaid
graph TB
    subgraph "SDE Solver Integration"
        BaseSDESolver["BaseSDESolver<br/>self.bm attribute"]
        
        EulerCall["Euler.step()<br/>I_k = self.bm(t0, t1)"]
        SRKCall["SRK.step()<br/>I_k, I_k0 = self.bm(t0, t1, return_U=True)"]
        MilsteinCall["Milstein.step()<br/>I_k, A = self.bm(t0, t1, return_A=True)"]
    end
    
    subgraph "Brownian Motion Query Types"
        BasicQuery["W = bm(ta, tb)<br/>Basic increment"]
        LevyQuery["W, U = bm(ta, tb, return_U=True)<br/>With space-time Levy area"]
        FullQuery["W, U, A = bm(ta, tb, return_U=True, return_A=True)<br/>Full Levy area approximation"]
    end
    
    BaseSDESolver --> EulerCall
    BaseSDESolver --> SRKCall
    BaseSDESolver --> MilsteinCall
    
    EulerCall --> BasicQuery
    SRKCall --> LevyQuery
    MilsteinCall --> FullQuery
```

Sources: [torchsde/_core/methods/srk.py:62-88](), [tests/test_brownian_interval.py:589-687]()

## Key Configuration Options

| Parameter | Purpose | Default | Notes |
|-----------|---------|---------|-------|
| `entropy` | Deterministic seed | `None` (random) | Ensures reproducible results |
| `levy_area_approximation` | Levy area method | `'none'` | Required for higher-order solvers |
| `cache_size` | LRU cache size | `45` | `None` for infinite cache |
| `dt` | Expected step size | `None` | Optimizes tree structure |
| `tol` | Quantization tolerance | `0.0` | Finite precision control |
| `halfway_tree` | Deterministic tree | `False` | Order-independent results |

Sources: [torchsde/_brownian/brownian_interval.py:394-457]()

## Statistical Properties and Testing

The implementation maintains correct statistical properties of Brownian motion:

- **Normality**: Increments follow normal distribution [tests/test_brownian_interval.py:166-195]()
- **Independence**: Non-overlapping increments are independent
- **Consistency**: `W(ta,tc) = W(ta,tb) + W(tb,tc)` [tests/test_brownian_interval.py:263-289]()
- **Levy Area Properties**: Higher-order moments for SDE accuracy [tests/test_brownian_interval.py:228-258]()

Sources: [tests/test_brownian_interval.py:1-335](), [tests/test_brownian_path.py:1-97](), [tests/test_brownian_tree.py:1-104]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/brownian.py](benchmarks/brownian.py)
- [torchsde/__init__.py](torchsde/__init__.py)
- [torchsde/_brownian/__init__.py](torchsde/_brownian/__init__.py)
- [torchsde/_core/adaptive_stepping.py](torchsde/_core/adaptive_stepping.py)
- [torchsde/_core/adjoint.py](torchsde/_core/adjoint.py)
- [torchsde/_core/sdeint.py](torchsde/_core/sdeint.py)

</details>



This document provides a comprehensive guide for using torchsde's main features and functions. It covers the essential workflows for defining SDEs, performing numerical integration, and configuring Brownian motion processes. For mathematical foundations and theoretical background, see [Core Concepts](#2). For detailed API specifications, see [API Reference](#6). For advanced features like custom solvers, see [Advanced Features](#4).

## Overview and Main Components

The torchsde library provides a PyTorch-native interface for solving stochastic differential equations with automatic differentiation support. The main workflow involves three key components: defining an SDE problem, configuring Brownian motion, and calling integration functions.

### Core Integration Workflow

```mermaid
graph TD
    subgraph "SDE Definition"
        USER_SDE["MyCustomSDE(SDEIto)"]
        USER_SDE --> F_METHOD["f(t, y): drift function"]
        USER_SDE --> G_METHOD["g(t, y): diffusion function"]
        USER_SDE --> NOISE_TYPE["noise_type: 'diagonal'|'additive'|'scalar'|'general'"]
    end
    
    subgraph "Initial Conditions"
        Y0["y0: torch.Tensor<br/>shape (batch_size, state_dim)"]
        TS["ts: torch.Tensor<br/>evaluation times"]
    end
    
    subgraph "Brownian Motion"
        BM_DEFAULT["BrownianInterval (default)"]
        BM_PATH["BrownianPath"]
        BM_TREE["BrownianTree"]
    end
    
    subgraph "Integration Functions"
        SDEINT["sdeint(sde, y0, ts, bm, method)"]
        SDEINT_ADJ["sdeint_adjoint(sde, y0, ts, bm, method)"]
    end
    
    subgraph "Output"
        YS["ys: torch.Tensor<br/>shape (len(ts), batch_size, state_dim)"]
        EXTRAS["Optional: logqp, extra_solver_state"]
    end
    
    USER_SDE --> SDEINT
    USER_SDE --> SDEINT_ADJ
    Y0 --> SDEINT
    Y0 --> SDEINT_ADJ
    TS --> SDEINT
    TS --> SDEINT_ADJ
    BM_DEFAULT --> SDEINT
    BM_PATH --> SDEINT_ADJ
    
    SDEINT --> YS
    SDEINT_ADJ --> YS
    SDEINT --> EXTRAS
    SDEINT_ADJ --> EXTRAS
    
    style USER_SDE fill:#f9f,stroke:#333,stroke-width:2px
    style SDEINT fill:#bbf,stroke:#333,stroke-width:2px
    style SDEINT_ADJ fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [torchsde/__init__.py:15-19](), [torchsde/_core/sdeint.py:27-42](), [torchsde/_core/adjoint.py:130-151]()

### Class Hierarchy and API Structure

```mermaid
graph TB
    subgraph "Public API (torchsde.__init__)"
        SDEINT_FUNC["sdeint()"]
        SDEINT_ADJ_FUNC["sdeint_adjoint()"]
        BASE_SDE["BaseSDE"]
        SDE_ITO["SDEIto"]
        SDE_STRAT["SDEStratonovich"]
        BASE_BROWNIAN["BaseBrownian"]
        BROWNIAN_INTERVAL["BrownianInterval"]
        BROWNIAN_PATH["BrownianPath"]
        BROWNIAN_TREE["BrownianTree"]
    end
    
    subgraph "Core Implementation"
        SDEINT_CORE["_core.sdeint.sdeint"]
        ADJOINT_CORE["_core.adjoint.sdeint_adjoint"]
        BASE_SDE_CORE["_core.base_sde.BaseSDE"]
        BROWNIAN_CORE["_brownian.brownian_interval.BrownianInterval"]
    end
    
    subgraph "Internal Wrappers"
        FORWARD_SDE["_core.base_sde.ForwardSDE"]
        LOGQP_SDE["_core.base_sde.SDELogqp"]
        RENAME_SDE["_core.base_sde.RenameMethodsSDE"]
    end
    
    BASE_SDE --> BASE_SDE_CORE
    SDE_ITO --> BASE_SDE_CORE
    SDE_STRAT --> BASE_SDE_CORE
    SDEINT_FUNC --> SDEINT_CORE
    SDEINT_ADJ_FUNC --> ADJOINT_CORE
    BROWNIAN_INTERVAL --> BROWNIAN_CORE
    
    SDEINT_CORE --> FORWARD_SDE
    ADJOINT_CORE --> FORWARD_SDE
    SDEINT_CORE --> LOGQP_SDE
    BASE_SDE_CORE --> RENAME_SDE
    
    style SDEINT_FUNC fill:#e1f5fe,stroke:#0277bd,stroke-width:2px
    style SDEINT_ADJ_FUNC fill:#e1f5fe,stroke:#0277bd,stroke-width:2px
    style SDE_ITO fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style SDE_STRAT fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
```

Sources: [torchsde/__init__.py:15-19](), [torchsde/_core/sdeint.py:27](), [torchsde/_core/adjoint.py:130](), [torchsde/_core/base_sde.py]()

## Basic Usage Pattern

### Minimal Example

The most common usage pattern involves defining an SDE class and calling `sdeint`:

```python
import torch
import torchsde

class MySDE(torchsde.SDEIto):
    def __init__(self):
        super().__init__(noise_type="diagonal")
    
    def f(self, t, y):
        # Drift function
        return -0.5 * y
    
    def g(self, t, y):
        # Diffusion function  
        return 0.3 * torch.ones_like(y)

sde = MySDE()
y0 = torch.randn(100, 2)  # batch_size=100, state_dim=2
ts = torch.linspace(0, 1, 11)  # 11 time points from 0 to 1
ys = torchsde.sdeint(sde, y0, ts)
```

Sources: [benchmarks/brownian.py:131-140](), [torchsde/_core/sdeint.py:43-89]()

### Integration Function Signatures

The two main integration functions have similar signatures but different computational properties:

| Function | Purpose | Memory Usage | Gradient Computation |
|----------|---------|--------------|----------------------|
| `sdeint` | Standard integration | High (stores trajectory) | Backpropagation through solver |
| `sdeint_adjoint` | Memory-efficient integration | Low (checkpointing) | Adjoint sensitivity method |

Key parameters for both functions:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `sde` | `nn.Module` | SDE object with `f`, `g` methods | Required |
| `y0` | `Tensor` | Initial state, shape `(batch, state_dim)` | Required |
| `ts` | `Tensor` | Evaluation times, strictly increasing | Required |
| `bm` | `BaseBrownian` | Brownian motion object | `BrownianInterval` |
| `method` | `str` | Numerical solver method | Auto-selected |
| `dt` | `float` | Step size | `1e-3` |
| `adaptive` | `bool` | Use adaptive time-stepping | `False` |

Sources: [torchsde/_core/sdeint.py:27-89](), [torchsde/_core/adjoint.py:130-224]()

## Method Selection and Solver Compatibility

The library automatically selects appropriate numerical methods based on SDE type and noise type:

### Default Method Selection

```mermaid
graph TD
    subgraph "SDE Types"
        ITO["SDEIto"]
        STRAT["SDEStratonovich"]
    end
    
    subgraph "Noise Types"
        DIAGONAL["diagonal"]
        ADDITIVE["additive"]
        SCALAR["scalar"]
        GENERAL["general"]
    end
    
    subgraph "Default Methods"
        SRK["srk (Stochastic Runge-Kutta)"]
        EULER["euler (Euler-Maruyama)"]
        MIDPOINT["midpoint"]
    end
    
    ITO --> DIAGONAL
    ITO --> ADDITIVE
    ITO --> SCALAR
    ITO --> GENERAL
    
    DIAGONAL --> SRK
    ADDITIVE --> SRK
    SCALAR --> SRK
    GENERAL --> EULER
    
    STRAT --> MIDPOINT
    
    style ITO fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    style STRAT fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    style SRK fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
    style EULER fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
    style MIDPOINT fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
```

Sources: [torchsde/_core/sdeint.py:147-156](), [torchsde/settings.py]()

### Available Methods

The following numerical methods are available:

| Method | SDE Type | Noise Type | Strong Order | Description |
|--------|----------|------------|--------------|-------------|
| `euler` | Ito | All | 0.5 | Euler-Maruyama method |
| `milstein` | Ito | diagonal | 1.0 | Milstein method |
| `srk` | Ito | diagonal/additive/scalar | 1.0 | Stochastic Runge-Kutta |
| `midpoint` | Stratonovich | All | 1.0 | Stratonovich midpoint |
| `heun` | Ito | All | 0.5 | Heun method |
| `reversible_heun` | Ito | All | 0.5 | Reversible Heun (special) |

Sources: [torchsde/_core/methods/__init__.py](), [torchsde/settings.py]()

## Brownian Motion Configuration

### Brownian Motion Classes

Three main classes provide different trade-offs between memory usage and query flexibility:

```mermaid
graph LR
    subgraph "Brownian Motion Classes"
        BI["BrownianInterval"]
        BP["BrownianPath"]
        BT["BrownianTree"]
    end
    
    subgraph "Characteristics"
        BI_PROPS["Memory: O(log T)<br/>Query: O(log T)<br/>Use: Default, efficient"]
        BP_PROPS["Memory: O(T)<br/>Query: O(1)<br/>Use: Pre-generated paths"]
        BT_PROPS["Memory: O(queries)<br/>Query: O(log T)<br/>Use: Irregular queries"]
    end
    
    BI --> BI_PROPS
    BP --> BP_PROPS
    BT --> BT_PROPS
    
    style BI fill:#e3f2fd,stroke:#1976d2,stroke-width:2px
    style BP fill:#f1f8e9,stroke:#689f38,stroke-width:2px
    style BT fill:#fff8e1,stroke:#f57c00,stroke-width:2px
```

Sources: [torchsde/_brownian/__init__.py:15-17](), [benchmarks/brownian.py:44-57]()

### BrownianInterval Usage

The default and most commonly used Brownian motion class:

```python
# Automatic creation (recommended)
bm = None  # sdeint will create BrownianInterval automatically

# Manual creation with options
bm = torchsde.BrownianInterval(
    t0=0.0, t1=1.0, 
    size=(batch_size, noise_dim),
    dtype=torch.float32,
    device='cuda',
    levy_area_approximation='space-time'  # for SRK methods
)
```

Sources: [torchsde/_core/sdeint.py:262-270](), [torchsde/_brownian/brownian_interval.py]()

## Error Handling and Validation

The integration functions perform extensive validation of inputs:

### Common Error Conditions

| Error Type | Cause | Solution |
|------------|-------|----------|
| `ValueError: sde does not have attribute noise_type` | Missing `noise_type` in SDE class | Add `noise_type` parameter to `__init__` |
| `ValueError: y0 must be 2-dimensional` | Wrong `y0` shape | Ensure `y0.shape = (batch_size, state_dim)` |
| `ValueError: ts must be strictly increasing` | Non-monotonic time points | Sort `ts` or check for duplicates |
| `ValueError: Batch sizes not consistent` | Mismatched dimensions | Check `y0`, `bm`, and SDE output shapes |

Sources: [torchsde/_core/sdeint.py:115-281]()

### Shape Requirements

The library enforces strict shape consistency:

```mermaid
graph TD
    subgraph "Input Shapes"
        Y0_SHAPE["y0: (batch_size, state_dim)"]
        TS_SHAPE["ts: (num_times,)"]
        BM_SHAPE["bm: (batch_size, noise_dim)"]
    end
    
    subgraph "SDE Method Outputs"
        F_SHAPE["f(t, y): (batch_size, state_dim)"]
        G_DIAG["g(t, y) diagonal: (batch_size, state_dim)"]
        G_GENERAL["g(t, y) general: (batch_size, state_dim, noise_dim)"]
    end
    
    subgraph "Output Shape"
        YS_SHAPE["ys: (num_times, batch_size, state_dim)"]
    end
    
    Y0_SHAPE --> F_SHAPE
    Y0_SHAPE --> G_DIAG
    Y0_SHAPE --> G_GENERAL
    BM_SHAPE --> G_GENERAL
    
    F_SHAPE --> YS_SHAPE
    G_DIAG --> YS_SHAPE
    G_GENERAL --> YS_SHAPE
    
    style Y0_SHAPE fill:#ffebee,stroke:#c62828,stroke-width:2px
    style YS_SHAPE fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
```

Sources: [torchsde/_core/sdeint.py:168-253]()

## Advanced Options

### Adaptive Time-Stepping

Enable adaptive stepping for automatic error control:

```python
ys = torchsde.sdeint(
    sde, y0, ts,
    adaptive=True,
    rtol=1e-5,  # relative tolerance
    atol=1e-4,  # absolute tolerance
    dt_min=1e-6  # minimum step size
)
```

The adaptive stepping algorithm uses embedded Runge-Kutta methods to estimate local errors and adjust step sizes automatically.

Sources: [torchsde/_core/adaptive_stepping.py:21-39](), [torchsde/_core/sdeint.py:33-36]()

### Method-Specific Options

Some solvers accept additional configuration through the `options` parameter:

```python
options = {
    'trapezoidal_rule': True,  # for SRK methods
    'levy_area_approximation': 'space-time'  # for higher-order methods
}
ys = torchsde.sdeint(sde, y0, ts, options=options)
```

Sources: [torchsde/_core/sdeint.py:37](), [torchsde/settings.py]()

### Memory-Efficient Gradients

For training neural SDEs, use `sdeint_adjoint` to reduce memory usage:

```python
# Standard backpropagation (high memory)
ys = torchsde.sdeint(sde, y0, ts)
loss = loss_fn(ys)
loss.backward()

# Adjoint method (low memory)
ys = torchsde.sdeint_adjoint(sde, y0, ts)
loss = loss_fn(ys)
loss.backward()  # Uses adjoint sensitivity method
```

The adjoint method is particularly beneficial for long time series or large batch sizes, as it uses constant memory regardless of the number of time steps.

Sources: [torchsde/_core/adjoint.py:152-224](), [benchmarks/brownian.py:158-164]()

---

# Page: Defining SDEs

# Defining SDEs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diagnostics/stratonovich_scalar.py](diagnostics/stratonovich_scalar.py)
- [tests/problems.py](tests/problems.py)
- [tests/test_sdeint.py](tests/test_sdeint.py)
- [torchsde/_core/base_sde.py](torchsde/_core/base_sde.py)
- [torchsde/_core/methods/heun.py](torchsde/_core/methods/heun.py)

</details>



This page explains how to define Stochastic Differential Equations (SDEs) in torchsde by creating custom SDE classes. It covers the base classes, required methods, noise types, and implementation patterns. For information about the mathematical foundations of SDEs, see [Core Concepts](#2). For details on integration functions, see [Integration Functions](#3.2).

## Base Classes Overview

The torchsde library provides several base classes for defining SDEs, each with specific purposes and requirements:

```mermaid
graph TB
    subgraph "ABC Layer"
        BaseSDE["BaseSDE<br/>(Abstract Base)"]
    end
    
    subgraph "Interpretation Layer"
        SDEIto["SDEIto<br/>(Ito Interpretation)"]
        SDEStratonovich["SDEStratonovich<br/>(Stratonovich Interpretation)"]
    end
    
    subgraph "Wrapper Layer"
        ForwardSDE["ForwardSDE<br/>(Performance Wrapper)"]
        RenameMethodsSDE["RenameMethodsSDE<br/>(Method Aliasing)"]
        SDELogqp["SDELogqp<br/>(KL Divergence Tracking)"]
    end
    
    subgraph "User Implementation"
        UserSDE["User SDE Classes<br/>(Custom Implementation)"]
    end
    
    BaseSDE --> SDEIto
    BaseSDE --> SDEStratonovich
    BaseSDE --> ForwardSDE
    BaseSDE --> RenameMethodsSDE
    BaseSDE --> SDELogqp
    
    SDEIto --> UserSDE
    SDEStratonovich --> UserSDE
    
    UserSDE --> ForwardSDE
    UserSDE --> RenameMethodsSDE
    UserSDE --> SDELogqp
```

**Sources:** [torchsde/_core/base_sde.py:25-40](), [torchsde/_core/base_sde.py:227-237]()

## Core SDE Methods

Every SDE implementation must define the mathematical components that describe the stochastic differential equation. The following diagram shows the relationship between mathematical concepts and code methods:

```mermaid
graph LR
    subgraph "Mathematical SDE"
        MathSDE["dy = f(t,y)dt + g(t,y)dW<br/>+ h(t,y)dt (prior)"]
    end
    
    subgraph "Code Methods"
        F["f(t, y)<br/>Drift Function"]
        G["g(t, y)<br/>Diffusion Function"]
        H["h(t, y)<br/>Prior Drift (optional)"]
    end
    
    subgraph "Optimized Methods"
        FG["f_and_g(t, y)<br/>Combined Computation"]
        GProd["g_prod(t, y, v)<br/>Diffusion-Vector Product"]
        FGProd["f_and_g_prod(t, y, v)<br/>Combined with Product"]
    end
    
    MathSDE --> F
    MathSDE --> G
    MathSDE --> H
    
    F --> FG
    G --> FG
    G --> GProd
    F --> FGProd
    GProd --> FGProd
```

**Sources:** [torchsde/_core/base_sde.py:78-120](), [tests/problems.py:153-162]()

### Required Methods

| Method | Purpose | Required | Shape |
|--------|---------|----------|-------|
| `f(t, y)` | Drift function | Yes | `(batch_size, d)` |
| `g(t, y)` | Diffusion function | Yes | Depends on noise type |
| `h(t, y)` | Prior drift | Optional | `(batch_size, d)` |

### Optional Performance Methods

| Method | Purpose | Benefit |
|--------|---------|---------|
| `f_and_g(t, y)` | Combined drift/diffusion | Reduces function calls |
| `g_prod(t, y, v)` | Diffusion-vector product | Avoids matrix multiplication |
| `f_and_g_prod(t, y, v)` | Combined with product | Maximum efficiency |

**Sources:** [torchsde/_core/base_sde.py:51-74](), [tests/problems.py:378-407]()

## Noise Types and SDE Types

SDEs are classified by their noise structure and mathematical interpretation. This affects both the shape of the diffusion function and which numerical methods are available:

```mermaid
graph TD
    subgraph "Noise Types"
        Scalar["NOISE_TYPES.scalar<br/>g: (batch, d, 1)"]
        Diagonal["NOISE_TYPES.diagonal<br/>g: (batch, d)"]
        Additive["NOISE_TYPES.additive<br/>g: (batch, d, m)"]
        General["NOISE_TYPES.general<br/>g: (batch, d, m)"]
    end
    
    subgraph "SDE Types"
        Ito["SDE_TYPES.ito<br/>Ito Interpretation"]
        Strat["SDE_TYPES.stratonovich<br/>Stratonovich Interpretation"]
    end
    
    subgraph "Solver Compatibility"
        ItoSolvers["euler, milstein, srk"]
        StratSolvers["euler_heun, heun, midpoint, log_ode"]
    end
    
    Ito --> ItoSolvers
    Strat --> StratSolvers
    
    Scalar -.-> |"Single noise source"| ItoSolvers
    Diagonal -.-> |"Independent noise per dimension"| ItoSolvers
    Additive -.-> |"State-independent diffusion"| ItoSolvers
    General -.-> |"Full diffusion matrix"| ItoSolvers
```

**Sources:** [torchsde/settings.py](), [torchsde/_core/base_sde.py:31-39](), [tests/test_sdeint.py:125-136]()

## Implementation Examples

### Basic Diagonal Noise SDE

```python
class ExampleDiagonalSDE(torchsde.SDEIto):
    def __init__(self, d):
        super().__init__(noise_type="diagonal")
        self.mu = nn.Parameter(torch.randn(d))
        self.sigma = nn.Parameter(torch.randn(d))
    
    def f(self, t, y):
        return self.mu * y
    
    def g(self, t, y):
        return self.sigma * y
    
    def h(self, t, y):
        return torch.zeros_like(y)
```

### Neural Network SDE

```python
class NeuralSDE(torchsde.SDEIto):
    def __init__(self, d, hidden_size=64):
        super().__init__(noise_type="diagonal")
        self.f_net = nn.Sequential(
            nn.Linear(d + 1, hidden_size),
            nn.Tanh(),
            nn.Linear(hidden_size, d)
        )
        self.g_net = nn.Sequential(
            nn.Linear(d + 1, hidden_size),
            nn.Tanh(),
            nn.Linear(hidden_size, d),
            nn.Sigmoid()
        )
    
    def f(self, t, y):
        ty = torch.cat([t.expand(y.size(0), 1), y], dim=1)
        return self.f_net(ty)
    
    def g(self, t, y):
        ty = torch.cat([t.expand(y.size(0), 1), y], dim=1)
        return self.g_net(ty)
```

**Sources:** [tests/problems.py:39-73](), [tests/problems.py:135-163]()

### Additive Noise SDE

```python
class AdditiveNoiseSDE(torchsde.SDEIto):
    def __init__(self, d, m):
        super().__init__(noise_type="additive")
        self.d = d
        self.m = m
        self.drift_net = nn.Linear(d + 1, d)
        # Diffusion is state-independent for additive noise
        self.diffusion_matrix = nn.Parameter(torch.randn(d, m))
    
    def f(self, t, y):
        ty = torch.cat([t.expand(y.size(0), 1), y], dim=1)
        return self.drift_net(ty)
    
    def g(self, t, y):
        # Shape: (batch_size, d, m)
        return self.diffusion_matrix.expand(y.size(0), -1, -1)
```

**Sources:** [tests/problems.py:106-133](), [tests/problems.py:195-224]()

## Wrapper Classes

The library provides several wrapper classes that extend SDE functionality without requiring reimplementation:

### ForwardSDE Performance Wrapper

```mermaid
graph LR
    subgraph "User SDE"
        UserF["f(t, y)"]
        UserG["g(t, y)"]
    end
    
    subgraph "ForwardSDE Wrapper"
        OptimizedMethods["Optimized Method Dispatch"]
        FastCompute["fast_dg_ga_jvp_column_sum"]
        NoiseSpecific["Noise-Type Specific Optimizations"]
    end
    
    subgraph "Solver Interface"
        SolverCalls["Solver Method Calls"]
    end
    
    UserF --> OptimizedMethods
    UserG --> OptimizedMethods
    OptimizedMethods --> SolverCalls
    FastCompute --> OptimizedMethods
    NoiseSpecific --> OptimizedMethods
```

The `ForwardSDE` wrapper automatically selects the most efficient method combinations based on what the user has implemented:

**Sources:** [torchsde/_core/base_sde.py:42-74](), [torchsde/_core/base_sde.py:98-210]()

### RenameMethodsSDE

Allows aliasing of method names for compatibility with different naming conventions:

| Original Name | Alias Parameter | Purpose |
|---------------|-----------------|---------|
| `f` | `drift` | Drift function |
| `g` | `diffusion` | Diffusion function |
| `h` | `prior_drift` | Prior drift function |
| `g_prod` | `diffusion_prod` | Diffusion product |

**Sources:** [torchsde/_core/base_sde.py:212-225](), [tests/test_sdeint.py:51-68]()

### SDELogqp for Variational Inference

The `SDELogqp` wrapper augments an SDE to track the KL divergence between the SDE solution and a prior process:

```mermaid
graph TB
    subgraph "Original SDE"
        OrigF["f(t, y): drift"]
        OrigG["g(t, y): diffusion"]
        OrigH["h(t, y): prior drift"]
    end
    
    subgraph "Augmented State"
        AugState["[y, logqp]<br/>State + Log-Density"]
    end
    
    subgraph "SDELogqp Wrapper"
        AugF["Modified f: includes KL term"]
        AugG["Modified g: zero for logqp"]
        KLCompute["KL = 0.5 * ||u||² where u = (f-h)/g"]
    end
    
    OrigF --> AugF
    OrigG --> AugG  
    OrigH --> KLCompute
    KLCompute --> AugF
    AugF --> AugState
    AugG --> AugState
```

**Sources:** [torchsde/_core/base_sde.py:240-307](), [tests/test_sdeint.py:61-68]()

## Best Practices

### Performance Optimization

1. **Implement combined methods**: Provide `f_and_g` when both drift and diffusion are computed together
2. **Use appropriate noise types**: Choose the most restrictive noise type that fits your problem
3. **Leverage `g_prod`**: For general noise, implement `g_prod` to avoid explicit matrix multiplication

### Numerical Stability

1. **Use stable division**: For KL divergence computations, use `misc.stable_division` to avoid division by zero
2. **Initialize parameters carefully**: Avoid exploding behaviors by initializing with appropriate scales
3. **Consider noise magnitude**: Small noise coefficients help with gradient computation stability

### Code Organization

1. **Inherit from appropriate base**: Use `SDEIto` or `SDEStratonovich` rather than `BaseSDE` directly
2. **Set noise_type as class attribute**: This helps with code readability and debugging
3. **Implement `h` method**: Even if it returns zeros, explicit implementation is clearer than relying on defaults

**Sources:** [tests/problems.py:46-50](), [torchsde/_core/misc.py](), [tests/problems.py:158-159]()

---

# Page: Integration Functions

# Integration Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DOCUMENTATION.md](DOCUMENTATION.md)
- [torchsde/_core/adjoint.py](torchsde/_core/adjoint.py)
- [torchsde/_core/sdeint.py](torchsde/_core/sdeint.py)

</details>



This document covers the two core integration functions that provide the primary interface for solving stochastic differential equations (SDEs) in torchsde: `sdeint` for standard integration and `sdeint_adjoint` for memory-efficient gradient computation using the adjoint method.

For information about defining SDE classes that work with these functions, see [Defining SDEs](#3.1). For details about the underlying numerical methods used by these functions, see [Numerical Methods](#3.3).

## Overview

The torchsde library provides two main integration functions that solve SDEs of the form:

```
dy(t) = f(t, y(t)) dt + g(t, y(t)) dW(t)    with y(t0) = y0
```

Both functions share the same core functionality but differ in their gradient computation approach:

- **`sdeint`**: Standard integration with gradients computed by backpropagating through solver operations
- **`sdeint_adjoint`**: Integration with memory-efficient gradient computation using the adjoint method

## Function Signatures and Parameters

### Core Integration Function: sdeint

The `sdeint` function provides the standard approach to SDE integration:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sde` | Module | Required | SDE object with `f`, `g` methods and `sde_type`, `noise_type` attributes |
| `y0` | Tensor | Required | Initial state of shape `(batch_size, state_size)` |
| `ts` | Vector | Required | Time points for integration in non-descending order |
| `bm` | BaseBrownian | None | Brownian motion object; defaults to `BrownianInterval` |
| `method` | str | Auto-selected | Numerical integration method |
| `dt` | float | 1e-3 | Step size or initial step size for adaptive methods |
| `adaptive` | bool | False | Enable adaptive time-stepping |
| `rtol` | float | 1e-5 | Relative tolerance for adaptive stepping |
| `atol` | float | 1e-4 | Absolute tolerance for adaptive stepping |
| `dt_min` | float | 1e-5 | Minimum allowed step size |
| `options` | Dict | None | Method-specific options |
| `names` | Dict | None | Custom method names for drift/diffusion |
| `logqp` | bool | False | Return log-ratio penalty for KL divergence |
| `extra` | bool | False | Return additional solver state |
| `extra_solver_state` | Tensors | None | Initial values for additional solver state |

### Adjoint Integration Function: sdeint_adjoint  

The `sdeint_adjoint` function extends `sdeint` with additional parameters for adjoint method configuration:

| Additional Parameter | Type | Default | Description |
|---------------------|------|---------|-------------|
| `adjoint_method` | str | Auto-selected | Numerical method for backward adjoint solve |
| `adjoint_adaptive` | bool | False | Enable adaptive time-stepping for adjoint |
| `adjoint_rtol` | float | 1e-5 | Relative tolerance for adjoint solve |
| `adjoint_atol` | float | 1e-4 | Absolute tolerance for adjoint solve |
| `adjoint_options` | Dict | None | Method-specific options for adjoint solve |
| `adjoint_params` | Tensors | `sde.parameters()` | Parameters for gradient computation |

## Integration Function Workflow

The following diagram shows the internal workflow shared by both integration functions:

```mermaid
graph TD
    START["Integration Function Call"] --> CONTRACT["check_contract()"]
    CONTRACT --> VALIDATE["Validate SDE attributes<br/>sde_type, noise_type"]
    VALIDATE --> WRAP["Wrap SDE with ForwardSDE<br/>Handle method renaming"]
    WRAP --> BM_SETUP["Setup Brownian Motion<br/>BrownianInterval creation"]
    BM_SETUP --> METHOD_SELECT["methods.select()<br/>Choose solver class"]
    METHOD_SELECT --> SOLVER_INIT["Initialize solver instance<br/>Configure dt, tolerances"]
    SOLVER_INIT --> EXTRA_STATE["Initialize extra_solver_state<br/>solver.init_extra_solver_state()"]
    EXTRA_STATE --> INTEGRATE["solver.integrate(y0, ts, extra_state)"]
    INTEGRATE --> PARSE["parse_return()<br/>Format output based on flags"]
    PARSE --> RETURN["Return ys, optional extras"]

    style CONTRACT fill:#f9f9f9,stroke:#333
    style METHOD_SELECT fill:#f9f9f9,stroke:#333
    style INTEGRATE fill:#e1f5fe,stroke:#0277bd
```

Sources: [torchsde/_core/sdeint.py:93-112](), [torchsde/_core/sdeint.py:115-281]()

## Function Implementation Comparison

### sdeint Implementation

The `sdeint` function follows a straightforward integration approach:

```mermaid
graph TD
    SDEINT["sdeint()"] --> CONTRACT["check_contract()"]
    CONTRACT --> SOLVER_CREATE["Create solver instance"]
    SOLVER_CREATE --> DIRECT_INTEGRATE["solver.integrate()"]
    DIRECT_INTEGRATE --> PARSE_RETURN["parse_return()"]
    PARSE_RETURN --> OUTPUT["Return results"]

    style SDEINT fill:#4caf50,stroke:#2e7d32
    style DIRECT_INTEGRATE fill:#fff3e0,stroke:#f57c00
```

Sources: [torchsde/_core/sdeint.py:27-112]()

### sdeint_adjoint Implementation

The `sdeint_adjoint` function wraps the integration in an autograd function for efficient gradient computation:

```mermaid
graph TD
    SDEINT_ADJ["sdeint_adjoint()"] --> CONTRACT_ADJ["check_contract()"]
    CONTRACT_ADJ --> ADJOINT_SETUP["Setup adjoint parameters<br/>Select adjoint_method"]
    ADJOINT_SETUP --> AUTOGRAD_WRAP["_SdeintAdjointMethod.apply()"]
    AUTOGRAD_WRAP --> FORWARD_PASS["Forward: solver.integrate()"]
    AUTOGRAD_WRAP --> BACKWARD_PASS["Backward: AdjointSDE integration"]
    FORWARD_PASS --> PARSE_ADJ["parse_return()"]
    BACKWARD_PASS --> GRADIENTS["Efficient gradient computation"]
    PARSE_ADJ --> OUTPUT_ADJ["Return results"]

    style SDEINT_ADJ fill:#9c27b0,stroke:#4a148c
    style AUTOGRAD_WRAP fill:#f44336,stroke:#c62828
    style BACKWARD_PASS fill:#f44336,stroke:#c62828
```

Sources: [torchsde/_core/adjoint.py:130-278](), [torchsde/_core/adjoint.py:29-128]()

## Parameter Processing and Validation

Both functions perform extensive parameter validation through the `check_contract` function:

### Contract Validation Process

```mermaid
graph TD
    CHECK_CONTRACT["check_contract()"] --> RENAME["Handle names parameter<br/>RenameMethodsSDE wrapper"]
    RENAME --> VALIDATE_ATTRS["Validate SDE attributes<br/>noise_type, sde_type"]
    VALIDATE_ATTRS --> VALIDATE_Y0["Validate y0 tensor<br/>Shape: (batch, channels)"]
    VALIDATE_Y0 --> LOGQP_WRAP["Optional: SDELogqp wrapper<br/>if logqp=True"]
    LOGQP_WRAP --> METHOD_DEFAULT["Set default method<br/>Based on SDE/noise types"]
    METHOD_DEFAULT --> VALIDATE_TS["Validate time points ts<br/>Strictly increasing"]
    VALIDATE_TS --> SHAPE_CHECK["Check shape consistency<br/>Batch, state, noise sizes"]
    SHAPE_CHECK --> FORWARD_WRAP["Wrap with ForwardSDE"]
    FORWARD_WRAP --> BM_DEFAULT["Create default BrownianInterval<br/>if bm=None"]
    BM_DEFAULT --> RETURN_CONTRACT["Return validated objects"]

    style CHECK_CONTRACT fill:#f9f9f9,stroke:#333
    style VALIDATE_ATTRS fill:#ffeb3b,stroke:#f57f17
    style SHAPE_CHECK fill:#ffeb3b,stroke:#f57f17
```

Sources: [torchsde/_core/sdeint.py:115-281]()

## Default Method Selection Logic

Both functions use intelligent defaults for method selection based on SDE and noise types:

| SDE Type | Noise Type | Default Method |
|----------|------------|----------------|
| Ito | diagonal | `srk` |
| Ito | additive | `srk` |
| Ito | scalar | `srk` |
| Ito | general | `euler` |
| Stratonovich | all | `midpoint` |

For `sdeint_adjoint`, the adjoint method selection follows different defaults optimized for the backward pass:

| Forward Method | Adjoint Method |
|----------------|----------------|
| `reversible_heun` | `adjoint_reversible_heun` |
| Other Ito methods | Method based on noise type |
| Stratonovich methods | `midpoint` |

Sources: [torchsde/_core/sdeint.py:147-156](), [torchsde/_core/adjoint.py:281-296]()

## Return Value Processing

The `parse_return` function handles different output formats based on optional flags:

### Return Value Combinations

| Flags | Return Value |
|-------|--------------|
| Default | `ys` |
| `extra=True` | `(ys, extra_solver_state)` |
| `logqp=True` | `(ys, log_ratio_increments)` |
| `extra=True, logqp=True` | `(ys, log_ratio_increments, extra_solver_state)` |

The output tensor `ys` has shape `(t_size, batch_size, state_size)` representing the SDE solution at each time point in `ts`.

Sources: [torchsde/_core/sdeint.py:284-301]()

## Usage Patterns

### Basic Integration

```python
import torchsde

# Define SDE, initial conditions, time points
ys = torchsde.sdeint(sde, y0, ts)
```

### Integration with Custom Parameters

```python
ys = torchsde.sdeint(
    sde=my_sde,
    y0=initial_state,
    ts=time_points,
    method='euler',
    dt=1e-4,
    adaptive=True,
    rtol=1e-6
)
```

### Adjoint Method for Memory Efficiency

```python
ys = torchsde.sdeint_adjoint(
    sde=my_sde,
    y0=initial_state,
    ts=time_points,
    method='reversible_heun',
    adjoint_method='adjoint_reversible_heun'
)
```

## Key Implementation Details

### Gradient Computation Differences

- **`sdeint`**: Gradients flow through all solver operations, requiring memory proportional to the number of time steps
- **`sdeint_adjoint`**: Uses `_SdeintAdjointMethod` autograd function to solve a backward adjoint SDE, requiring constant memory regardless of time steps

### Special Handling for Reversible Methods

The `reversible_heun` method receives special treatment in `sdeint_adjoint` to enable highly accurate gradient computation by reconstructing the exact forward trajectory during the backward pass.

Sources: [torchsde/_core/adjoint.py:54-61](), [torchsde/_core/adjoint.py:243-257]()

---

# Page: Numerical Methods

# Numerical Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [torchsde/_core/methods/__init__.py](torchsde/_core/methods/__init__.py)
- [torchsde/_core/methods/euler.py](torchsde/_core/methods/euler.py)
- [torchsde/_core/methods/midpoint.py](torchsde/_core/methods/midpoint.py)
- [torchsde/_core/methods/milstein.py](torchsde/_core/methods/milstein.py)
- [torchsde/settings.py](torchsde/settings.py)

</details>



This page provides an overview of the numerical methods available for SDE integration in torchsde, their mathematical properties, and guidance on when to use each method. For information about implementing custom solvers, see [Custom Solvers](#4.3). For details about the integration API itself, see [Integration Functions](#3.2).

## Method Selection and Properties

The torchsde library provides multiple numerical methods for solving SDEs, each with different accuracy orders, stability properties, and computational requirements. Method selection is handled automatically based on compatibility with the SDE type and noise structure, or can be specified explicitly by the user.

### Method Selection Process

```mermaid
graph TD
    A["User specifies method or 'auto'"] --> B{Method specified?}
    B -->|Yes| C["torchsde._core.methods.select()"]
    B -->|No| D["Automatic selection based on SDE properties"]
    
    C --> E["Method validation"]
    D --> E
    
    E --> F{Compatible with SDE?}
    F -->|No| G["ValueError raised"]
    F -->|Yes| H["Solver class instantiated"]
    
    H --> I["BaseSDESolver.step() called"]
    
    subgraph "Available Methods"
        J["Euler"]
        K["MilsteinIto"]
        L["MilsteinStratonovich"] 
        M["SRK"]
        N["Midpoint"]
        O["Heun"]
        P["ReversibleHeun"]
        Q["LogODEMidpoint"]
        R["EulerHeun"]
    end
    
    C --> J
    C --> K
    C --> L
    C --> M
    C --> N
    C --> O
    C --> P
    C --> Q
    C --> R
```

Sources: [torchsde/_core/methods/__init__.py:26-48](), [torchsde/settings.py:29-38]()

### Method Properties Matrix

| Method | Strong Order | Weak Order | SDE Type | Noise Types | Key Features |
|--------|-------------|------------|----------|-------------|--------------|
| `Euler` | 0.5/1.0* | 1.0 | Itô | All | Simple, robust, general-purpose |
| `MilsteinIto` | 1.0 | 1.0 | Itô | Additive, Diagonal, Scalar | Higher accuracy than Euler |
| `MilsteinStratonovich` | 1.0 | 1.0 | Stratonovich | Additive, Diagonal, Scalar | Stratonovich version of Milstein |
| `Midpoint` | 0.5/1.0** | 1.0 | Stratonovich | All | Stratonovich midpoint rule |
| `SRK` | 1.5 | 1.0 | Itô | All | Stochastic Runge-Kutta |
| `Heun` | 0.5/1.0 | 1.0 | Itô | All | Predictor-corrector |
| `ReversibleHeun` | 1.0 | 1.0 | Itô | All | Time-reversible, high accuracy |
| `LogODEMidpoint` | High | High | Both | All | Log-ODE method for high precision |
| `EulerHeun` | 0.5 | 1.0 | Itô | All | Hybrid Euler-Heun |

*Strong order 1.0 for additive noise, 0.5 otherwise  
**Strong order 1.0 for non-general noise, 0.5 for general noise

Sources: [torchsde/_core/methods/euler.py:20-26](), [torchsde/_core/methods/milstein.py:22-26](), [torchsde/_core/methods/midpoint.py:20-26]()

## Individual Method Details

### Euler Method

The Euler-Maruyama method is the most basic and widely applicable SDE solver. It provides first-order weak convergence and is compatible with all noise types and SDE structures.

```mermaid
graph LR
    A["y0, t0"] --> B["Euler.step()"]
    B --> C["f_and_g_prod()"]
    C --> D["y1 = y0 + f*dt + g_prod"]
    D --> E["y1, t1"]
    
    subgraph "Implementation Details"
        F["dt = t1 - t0"]
        G["I_k = bm(t0, t1)"]
        H["f, g_prod = sde.f_and_g_prod(t0, y0, I_k)"]
    end
    
    B --> F
    B --> G
    C --> H
```

**Properties:**
- Strong order: 0.5 (general), 1.0 (additive noise)
- Weak order: 1.0
- Memory efficient and numerically stable
- Works with all SDE types and noise structures

Sources: [torchsde/_core/methods/euler.py:19-37]()

### Milstein Methods

The Milstein methods achieve higher strong convergence order by including additional correction terms involving derivatives of the diffusion coefficient.

#### MilsteinIto

```python
# Step implementation (conceptual)
v = I_k**2 - dt  # Itô correction term
y1 = y0 + f*dt + g_prod_I_k + gdg_prod
```

#### MilsteinStratonovich  

```python  
# Step implementation (conceptual)
v = I_k**2  # Stratonovich correction term
y1 = y0 + f*dt + g_prod_I_k + gdg_prod
```

**Key Features:**
- Strong order: 1.0 for supported noise types
- Requires computation or approximation of diffusion derivatives
- `grad_free` option available for derivative-free implementation
- Limited to additive, diagonal, and scalar noise types

Sources: [torchsde/_core/methods/milstein.py:77-94]()

### Specialized Methods

#### ReversibleHeun
A time-reversible method providing excellent stability and accuracy properties, particularly useful for long-time integration and applications requiring time-reversibility.

#### LogODEMidpoint  
Implements the Log-ODE method for high-precision integration, converting the SDE to an ODE on the manifold of probability measures.

#### SRK (Stochastic Runge-Kutta)
Higher-order method achieving strong order 1.5, providing superior accuracy at the cost of increased computational complexity.

Sources: Inferred from [torchsde/_core/methods/__init__.py:15-22]()

## Method Selection Guidelines

### By Application Type

```mermaid
graph TD
    A["Choose Method"] --> B{Accuracy Requirements?}
    
    B -->|Standard| C{Noise Type?}
    B -->|High| D{SDE Type?}
    B -->|Very High| E["LogODEMidpoint or ReversibleHeun"]
    
    C -->|General| F["Euler"]
    C -->|Diagonal/Scalar| G["MilsteinIto/Stratonovich"]
    C -->|Additive| H["Euler or Milstein"]
    
    D -->|Itô| I["SRK or ReversibleHeun"]
    D -->|Stratonovich| J["MilsteinStratonovich or Midpoint"]
    
    subgraph "Special Cases"
        K["Long-time integration: ReversibleHeun"]
        L["Memory constrained: Euler"]  
        M["ML training: Euler or ReversibleHeun"]
        N["Scientific computing: SRK or LogODEMidpoint"]
    end
```

### Performance Considerations

| Scenario | Recommended Method | Rationale |
|----------|-------------------|-----------|
| Machine learning training | `Euler`, `ReversibleHeun` | Balance of accuracy and computational cost |
| High-precision scientific computing | `LogODEMidpoint`, `SRK` | Maximum accuracy |
| Long-time integration | `ReversibleHeun` | Time-reversibility and stability |
| Memory-constrained environments | `Euler` | Minimal memory footprint |
| General-purpose applications | `Euler` | Robustness and broad compatibility |

Sources: Inferred from method properties and typical SDE solver applications

## Usage Examples

### Explicit Method Selection

```python
# Select method explicitly
result = torchsde.sdeint(sde, y0, ts, method='milstein')

# With method-specific options
result = torchsde.sdeint(
    sde, y0, ts, 
    method='milstein',
    options={'grad_free': True}  # For Milstein methods
)
```

### Automatic Method Selection

```python
# Library chooses appropriate method based on SDE properties
result = torchsde.sdeint(sde, y0, ts)  # method='auto' (default)
```

The method selection system in [torchsde._core.methods.select()]() automatically validates compatibility between the chosen method and the SDE's properties, raising informative errors for incompatible combinations.

Sources: [torchsde/_core/methods/__init__.py:26-48](), [torchsde/_core/methods/milstein.py:28-42]()

---

# Page: Brownian Motion Classes

# Brownian Motion Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/brownian.py](benchmarks/brownian.py)
- [torchsde/__init__.py](torchsde/__init__.py)
- [torchsde/_brownian/__init__.py](torchsde/_brownian/__init__.py)
- [torchsde/_brownian/brownian_interval.py](torchsde/_brownian/brownian_interval.py)
- [torchsde/_core/adaptive_stepping.py](torchsde/_core/adaptive_stepping.py)
- [torchsde/_core/methods/srk.py](torchsde/_core/methods/srk.py)

</details>



This document covers the Brownian motion classes available in torchsde, which provide efficient generation of Brownian motion samples and Levy areas needed for SDE integration. These classes implement different strategies for generating and caching Brownian increments, with varying trade-offs between memory usage, computation speed, and query patterns.

For information about the mathematical foundations of Brownian motion, see [Brownian Motion](#2.3). For details on using these classes with SDE solvers, see [Integration Functions](#3.2).

## Overview

torchsde provides three main Brownian motion classes, each optimized for different use cases:

| Class | Best For | Memory Usage | Query Pattern |
|-------|----------|--------------|---------------|
| `BrownianInterval` | General purpose, interval queries | Configurable cache | Flexible |
| `BrownianPath` | Sequential access | Low | Forward-only |
| `BrownianTree` | High precision, random access | High | Any |

### Class Hierarchy

```mermaid
classDiagram
    class BaseBrownian {
        <<abstract>>
        +__call__(ta, tb)
    }
    
    class BrownianInterval {
        -_Interval
        +__init__(t0, t1, size, dtype, device, entropy, ...)
        +__call__(ta, tb, return_U, return_A)
        +_increment_and_levy_area()
        +_loc(ta, tb)
    }
    
    class BrownianPath {
        +__init__(t0, w0)
        +__call__(ta, tb)
    }
    
    class BrownianTree {
        +__init__(t0, t1, w0, tol)
        +__call__(ta, tb)
    }
    
    class ReverseBrownian {
        +__init__(brownian)
        +__call__(ta, tb)
    }
    
    BaseBrownian <|-- BrownianInterval
    BaseBrownian <|-- BrownianPath
    BaseBrownian <|-- BrownianTree
    BaseBrownian <|-- ReverseBrownian
    
    BrownianInterval --> _Interval : inherits
```

Sources: [torchsde/_brownian/__init__.py:15-17](), [torchsde/_brownian/brownian_interval.py:353]()

## BrownianInterval

`BrownianInterval` is the most sophisticated and flexible Brownian motion implementation, using a binary tree data structure for efficient interval-based queries with configurable caching and Levy area support.

### Core Architecture

```mermaid
graph TB
    subgraph "BrownianInterval Structure"
        BI["BrownianInterval"]
        
        subgraph "Binary Tree (_Interval)"
            ROOT["Root Interval [t0, t1]"]
            LEFT["Left Child [t0, tmid]"]
            RIGHT["Right Child [tmid, t1]"]
            LEAF1["Leaf Interval"]
            LEAF2["Leaf Interval"]
            
            ROOT --> LEFT
            ROOT --> RIGHT
            LEFT --> LEAF1
            RIGHT --> LEAF2
        end
        
        subgraph "Caching System"
            LRU["_LRUDict Cache"]
            EMPTY["_EmptyDict (cache_size=0)"]
            UNLIMITED["dict (cache_size=None)"]
        end
        
        subgraph "Random Generation"
            ENTROPY["Global Entropy Seed"]
            SEEDSEQ["numpy.random.SeedSequence"]
            WSEED["W_seed (increments)"]
            HSEED["H_seed (space-time Levy)"]
            ASEED["A_seed (Levy area)"]
        end
    end
    
    BI --> ROOT
    BI --> LRU
    BI --> ENTROPY
    ENTROPY --> SEEDSEQ
    SEEDSEQ --> WSEED
    SEEDSEQ --> HSEED
    SEEDSEQ --> ASEED
```

Sources: [torchsde/_brownian/brownian_interval.py:129-351](), [torchsde/_brownian/brownian_interval.py:114-127](), [torchsde/_brownian/brownian_interval.py:335-340]()

### Key Configuration Parameters

The `BrownianInterval` constructor accepts numerous parameters for fine-tuning performance and behavior:

```python
BrownianInterval(
    t0=0.,                    # Initial time
    t1=1.,                    # Terminal time
    size=None,                # Shape of Brownian samples
    dtype=None,               # Tensor dtype
    device=None,              # Tensor device
    entropy=None,             # Global seed for reproducibility
    dt=None,                  # Expected step size hint
    tol=0.,                   # Tolerance for quantization
    pool_size=8,              # Entropy pool size
    cache_size=45,            # LRU cache size
    halfway_tree=False,       # Use dyadic tree structure
    levy_area_approximation='none',  # Levy area computation
    W=None,                   # Pre-specified increment
    H=None                    # Pre-specified space-time Levy area
)
```

Sources: [torchsde/_brownian/brownian_interval.py:394-408]()

### Levy Area Approximations

`BrownianInterval` supports multiple Levy area approximation methods required by higher-order SDE solvers:

| Approximation | Description | Use Case |
|---------------|-------------|----------|
| `'none'` | No Levy area computation | First-order methods (Euler-Maruyama) |
| `'space-time'` | Space-time Levy area only | Some second-order methods |
| `'davie'` | Davie's approximation | Higher-order methods |
| `'foster'` | Foster's correction to Davie | Highest accuracy |

The approximation is computed in `_davie_foster_approximation()`:

Sources: [torchsde/_brownian/brownian_interval.py:78-100](), [torchsde/_brownian/brownian_interval.py:425-429]()

### Binary Tree Query Algorithm

The interval location algorithm uses a recursive binary tree search to efficiently find or create the intervals needed for a query:

```mermaid
graph TD
    QUERY["Query [ta, tb]"]
    CHECK_BOUNDS{"Within [start, end]?"}
    DELEGATE["Delegate to parent"]
    EXACT_MATCH{"Exact match?"}
    RETURN_SELF["Return self"]
    
    HAS_CHILDREN{"Has children?"}
    SPLIT["Split at midpoint"]
    ROUTE_LEFT["Route to left child"]
    ROUTE_RIGHT["Route to right child"]
    ROUTE_BOTH["Route to both children"]
    
    LEFT_ONLY{"tb <= midway?"}
    RIGHT_ONLY{"ta >= midway?"}
    
    QUERY --> CHECK_BOUNDS
    CHECK_BOUNDS -->|No| DELEGATE
    CHECK_BOUNDS -->|Yes| EXACT_MATCH
    EXACT_MATCH -->|Yes| RETURN_SELF
    EXACT_MATCH -->|No| HAS_CHILDREN
    
    HAS_CHILDREN -->|No| SPLIT
    SPLIT --> ROUTE_LEFT
    SPLIT --> ROUTE_RIGHT
    
    HAS_CHILDREN -->|Yes| LEFT_ONLY
    LEFT_ONLY -->|Yes| ROUTE_LEFT
    LEFT_ONLY -->|No| RIGHT_ONLY
    RIGHT_ONLY -->|Yes| ROUTE_RIGHT
    RIGHT_ONLY -->|No| ROUTE_BOTH
```

Sources: [torchsde/_brownian/brownian_interval.py:271-315]()

### Usage Examples

Basic interval query:
```python
# Create Brownian motion over [0, 1]
bm = BrownianInterval(t0=0.0, t1=1.0, size=(128, 5))

# Query increment over [0.2, 0.7]
W = bm(0.2, 0.7)

# Query with space-time Levy area
bm_levy = BrownianInterval(t0=0.0, t1=1.0, size=(128, 5), 
                          levy_area_approximation='davie')
W, U = bm_levy(0.2, 0.7, return_U=True)
```

Sources: [torchsde/_brownian/brownian_interval.py:589-687]()

## BrownianPath and BrownianTree

While `BrownianPath` and `BrownianTree` implementations are not detailed in the provided files, benchmarks show their typical usage patterns:

### BrownianPath
- Optimized for sequential forward access
- Requires initial value `w0`
- Lowest memory footprint
- Best performance for sequential queries

### BrownianTree  
- Supports arbitrary query patterns
- Requires tolerance parameter for precision control
- Higher memory usage but deterministic structure
- Good for random access patterns

### Performance Comparison

Based on benchmark results, the three implementations show different performance characteristics:

```mermaid
graph LR
    subgraph "Query Patterns"
        SEQ["Sequential Access"]
        RAND["Random Access"]
        SOLVER["SDE Integration"]
    end
    
    subgraph "Performance Rankings"
        BP["BrownianPath: Fast sequential"]
        BT["BrownianTree: Balanced"]
        BI["BrownianInterval: Flexible"]
    end
    
    SEQ --> BP
    RAND --> BT
    SOLVER --> BI
```

Sources: [benchmarks/brownian.py:44-57](), [benchmarks/brownian.py:167-180]()

## Integration with SDE Solvers

Brownian motion classes integrate directly with SDE solvers through their `__call__` method. Higher-order solvers like SRK require Levy area approximations:

```mermaid
graph TB
    subgraph "SDE Solver Requirements"
        EULER["Euler-Maruyama<br/>Requires: W only"]
        HEUN["Heun<br/>Requires: W only"]
        SRK["SRK<br/>Requires: W, U, A"]
    end
    
    subgraph "BrownianInterval Response"
        BASIC_CALL["bm(t0, t1)<br/>Returns: W"]
        LEVY_CALL["bm(t0, t1, return_U=True, return_A=True)<br/>Returns: W, U, A"]
    end
    
    EULER --> BASIC_CALL
    HEUN --> BASIC_CALL
    SRK --> LEVY_CALL
```

Sources: [torchsde/_core/methods/srk.py:62](), [torchsde/_brownian/brownian_interval.py:678-687]()

## Configuration Guidelines

### Cache Size Selection
- `cache_size=None`: Unlimited cache, fastest but memory-intensive
- `cache_size=45`: Default balanced setting
- `cache_size=0`: No caching, minimal memory but slower

### Dependency Tree Optimization
The `dt` parameter helps optimize the internal binary tree structure:
- Provide `dt` if using fixed-step solvers
- Leave `None` for adaptive solvers (auto-estimated)
- Controls depth of dependency tree for efficient backpropagation

### Tolerance and Quantization
The `tol` parameter quantizes time values to reduce tree depth:
- `tol=0.`: Full floating-point precision (default)
- `tol>0.`: Quantize to specified tolerance
- Useful with `halfway_tree=True` for deterministic trees

Sources: [torchsde/_brownian/brownian_interval.py:430-439](), [torchsde/_brownian/brownian_interval.py:689-712](), [torchsde/_brownian/brownian_interval.py:536-540]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [torchsde/_core/adjoint.py](torchsde/_core/adjoint.py)
- [torchsde/_core/adjoint_sde.py](torchsde/_core/adjoint_sde.py)
- [torchsde/_core/sdeint.py](torchsde/_core/sdeint.py)
- [torchsde/types.py](torchsde/types.py)

</details>



This document covers sophisticated features of torchsde designed for research and production use cases requiring memory efficiency, numerical accuracy, and extensibility. These features include adjoint sensitivity analysis for memory-efficient gradient computation, adaptive time-stepping for automatic error control, and custom solver implementation.

For basic SDE integration, see [User Guide](#3). For specific examples of these features in action, see [Examples and Applications](#5).

## Adjoint Methods

Adjoint methods provide memory-efficient gradient computation for training neural SDEs by avoiding the storage of intermediate states during the forward pass. This is particularly important for long time series or large batch sizes where storing the entire trajectory would exceed memory limits.

### Implementation Architecture

The adjoint method implementation centers around the `sdeint_adjoint` function and supporting infrastructure:

```mermaid
graph TB
    subgraph "User Interface"
        SDEINT_ADJ["sdeint_adjoint()"]
    end
    
    subgraph "Autograd Integration"
        ADJ_METHOD["_SdeintAdjointMethod"]
        ADJ_METHOD --> FORWARD["forward()"]  
        ADJ_METHOD --> BACKWARD["backward()"]
    end
    
    subgraph "Adjoint SDE System"
        ADJ_SDE["AdjointSDE"]
        ADJ_SDE --> F_METHODS["f_uncorrected()<br/>f_corrected_default()<br/>f_corrected_diagonal()"]
        ADJ_SDE --> G_METHODS["g_prod()<br/>f_and_g_prod_*()"]
    end
    
    subgraph "Reverse Integration"
        REV_BM["ReverseBrownian"]
        SOLVER_SELECT["methods.select()"]
    end
    
    SDEINT_ADJ --> ADJ_METHOD
    FORWARD --> SOLVER_SELECT
    BACKWARD --> ADJ_SDE
    BACKWARD --> REV_BM
    ADJ_SDE --> VJP["misc.vjp()<br/>misc.jvp()"]
    
    FORWARD -.-> |"Stores: ys, ts, params"| CTX["Context"]
    CTX -.-> BACKWARD
```

Sources: [torchsde/_core/adjoint.py:29-128](), [torchsde/_core/adjoint_sde.py:23-44]()

### Forward Pass Operation

The forward pass executes the SDE integration normally while storing minimal information for the backward pass:

| Component | Purpose | Stored Information |
|-----------|---------|-------------------|
| `y0.detach()` | Break gradient history | Initial state without gradients |
| `extra_solver_state` | Solver-specific state | Method-dependent state variables |
| `adjoint_params` | Parameters requiring gradients | SDE model parameters |

The forward pass returns the integrated solution while preparing for efficient backward computation.

Sources: [torchsde/_core/adjoint.py:32-62]()

### Backward Pass Dynamics

The backward pass constructs and solves an augmented adjoint SDE in reverse time:

```mermaid
graph LR
    subgraph "Augmented State"
        Y["y(t)"]
        ADJ_Y["adj_y(t)"] 
        GRAD_PARAMS["grad_params"]
    end
    
    subgraph "Adjoint SDE Components"
        F_ADJ["f_adjoint = -f + corrections"]
        G_ADJ["g_adjoint computed via VJP"]
    end
    
    subgraph "Correction Terms"
        ITO_CORR["Ito correction:<br/>dg/dy @ g terms"]
        STRAT_CORR["Stratonovich correction:<br/>0.5 * div(g) terms"]
    end
    
    Y --> F_ADJ
    ADJ_Y --> F_ADJ
    ADJ_Y --> G_ADJ
    
    F_ADJ --> ITO_CORR
    F_ADJ --> STRAT_CORR
    
    G_ADJ --> VJP_COMP["Vector-Jacobian Products<br/>via torch.autograd"]
```

Sources: [torchsde/_core/adjoint_sde.py:111-231](), [torchsde/_core/adjoint.py:74-127]()

### Noise Type Specific Implementations

The `AdjointSDE` class provides specialized implementations based on the forward SDE's noise structure:

| Noise Type | Forward Method | Adjoint Method | Correction Required |
|------------|---------------|----------------|-------------------|
| `additive` | `f_uncorrected` | `f_and_g_prod_uncorrected` | No |
| `diagonal` | `f_corrected_diagonal` | `f_and_g_prod_corrected_diagonal` | Yes - simplified |
| `scalar` | `f_corrected_default` | `f_and_g_prod_corrected_default` | Yes - full |
| `general` | `f_corrected_default` | `f_and_g_prod_corrected_default` | Yes - full |

The correction terms handle the difference between Ito and Stratonovich calculus during backward integration.

Sources: [torchsde/_core/adjoint_sde.py:48-68](), [torchsde/_core/adjoint_sde.py:176-217]()

### Usage Patterns

```python
# Basic adjoint usage
ys = sdeint_adjoint(sde, y0, ts, method='euler', adjoint_method='euler')

# Different tolerances for forward/backward passes  
ys = sdeint_adjoint(sde, y0, ts, 
                   rtol=1e-4, atol=1e-5,           # Forward pass
                   adjoint_rtol=1e-3, adjoint_atol=1e-4)  # Backward pass

# Specify parameters for gradient computation
ys = sdeint_adjoint(sde, y0, ts, adjoint_params=tuple(sde.parameters()))
```

Sources: [torchsde/_core/adjoint.py:130-224]()

## Adaptive Stepping

Adaptive stepping automatically adjusts time step sizes during integration to maintain specified error tolerances while maximizing computational efficiency. This feature is available in both `sdeint` and `sdeint_adjoint`.

### Error Control Mechanism

```mermaid
graph TB
    subgraph "Step Size Control"
        CURRENT_DT["Current dt"]
        ERROR_EST["Error Estimate"]
        TOL_CHECK{"Error < Tolerance?"}
        
        CURRENT_DT --> INTEGRATION["Integration Step"]
        INTEGRATION --> ERROR_EST
        ERROR_EST --> TOL_CHECK
    end
    
    subgraph "Accept/Reject Logic"  
        TOL_CHECK -->|"Yes"| ACCEPT["Accept Step"]
        TOL_CHECK -->|"No"| REJECT["Reject Step"]
        
        ACCEPT --> INCREASE_DT["Increase dt<br/>(within limits)"]
        REJECT --> DECREASE_DT["Decrease dt<br/>(above dt_min)"]
    end
    
    subgraph "Tolerance Parameters"
        RTOL["rtol: Relative tolerance"]
        ATOL["atol: Absolute tolerance"]  
        DT_MIN["dt_min: Minimum step size"]
    end
    
    INCREASE_DT --> CURRENT_DT
    DECREASE_DT --> CURRENT_DT
    RTOL --> TOL_CHECK
    ATOL --> TOL_CHECK
    DT_MIN --> DECREASE_DT
```

Sources: [torchsde/_core/sdeint.py:32-42](), [torchsde/_core/adjoint.py:136-143]()

### Configuration Parameters

| Parameter | Purpose | Default | Usage |
|-----------|---------|---------|-------|
| `adaptive` | Enable adaptive stepping | `False` | Forward pass control |
| `rtol` | Relative error tolerance | `1e-5` | Forward pass tolerance |
| `atol` | Absolute error tolerance | `1e-4` | Forward pass tolerance |
| `dt_min` | Minimum allowed step size | `1e-5` | Stability limit |
| `adjoint_adaptive` | Adaptive for backward pass | `False` | Adjoint-specific |
| `adjoint_rtol` | Adjoint relative tolerance | `1e-5` | Backward pass control |
| `adjoint_atol` | Adjoint absolute tolerance | `1e-4` | Backward pass control |

### Method Compatibility

Adaptive stepping support varies by numerical method:

```mermaid
graph LR
    subgraph "Fully Supported"
        EULER["euler"]
        MILSTEIN["milstein"] 
        HEUN["heun"]
    end
    
    subgraph "Limited Support"
        SRK["srk<br/>(Stochastic Runge-Kutta)"]
        MIDPOINT["midpoint"]
    end
    
    subgraph "Warnings Generated"
        EULER_NON_ADD["euler + non-additive noise"]
        REV_HEUN["reversible_heun + adaptive"]
    end
    
    EULER_NON_ADD -.-> WARNING1["Convergence not guaranteed"]
    REV_HEUN -.-> WARNING2["Time step recording limitation"]
```

Sources: [torchsde/_core/sdeint.py:277-279](), [torchsde/_core/adjoint.py:246-257]()

### Practical Considerations

For Euler-Maruyama with non-additive noise, adaptive stepping may not converge to the correct solution. The library issues warnings in such cases:

Sources: [torchsde/_core/sdeint.py:277-279]()

The `reversible_heun` method has limitations with adaptive stepping due to time step recording requirements:

Sources: [torchsde/_core/adjoint.py:243-257]()

## Custom Solvers

The torchsde library provides a framework for implementing custom numerical methods by extending the base solver infrastructure. This allows researchers to implement specialized algorithms for specific SDE types or research applications.

### Solver Architecture

```mermaid
graph TB
    subgraph "Base Infrastructure"
        BASE_SOLVER["BaseSDESolver"]
        BASE_SOLVER --> INIT_STATE["init_extra_solver_state()"]
        BASE_SOLVER --> INTEGRATE["integrate()"]
        BASE_SOLVER --> STEP["step()"]
    end
    
    subgraph "Method Selection"
        METHODS_SELECT["methods.select()"]
        METHODS_SELECT --> SDE_TYPE{"sde_type"}
        METHODS_SELECT --> NOISE_TYPE{"noise_type"}
    end
    
    subgraph "Concrete Solvers"
        EULER_SOLVER["EulerSolver"]
        MILSTEIN_SOLVER["MilsteinSolver"] 
        SRK_SOLVER["SRKSolver"]
        CUSTOM_SOLVER["CustomSolver"]
    end
    
    SDE_TYPE --> EULER_SOLVER
    SDE_TYPE --> MILSTEIN_SOLVER
    SDE_TYPE --> SRK_SOLVER
    SDE_TYPE --> CUSTOM_SOLVER
    
    BASE_SOLVER --> EULER_SOLVER
    BASE_SOLVER --> MILSTEIN_SOLVER
    BASE_SOLVER --> SRK_SOLVER
    BASE_SOLVER --> CUSTOM_SOLVER
```

Sources: [torchsde/_core/sdeint.py:97-107](), [torchsde/_core/adjoint.py:259-269]()

### Solver Registration Process

Custom solvers must be registered with the method selection system to be available through `sdeint` and `sdeint_adjoint`:

| Component | Responsibility | Implementation Required |
|-----------|---------------|------------------------|
| Method constant | Unique identifier | Add to `METHODS` enum |
| Solver class | Numerical implementation | Extend `BaseSDESolver` |
| Registration | Method selection | Add to `methods.select()` dispatch |
| SDE compatibility | Type constraints | Specify supported SDE/noise types |

### Implementation Requirements

Custom solvers must implement the base solver interface for integration with the torchsde framework:

```mermaid
graph LR
    subgraph "Required Methods"
        INIT["init_extra_solver_state()"]
        INTEGRATE["integrate()"]
        STEP["step()"]
    end
    
    subgraph "Optional Enhancements"
        ADAPTIVE["Adaptive stepping support"]
        ADJOINT["Adjoint compatibility"]
        PROD_OPS["Product operations"]
    end
    
    subgraph "Framework Integration"
        ERROR_CONTROL["Error estimation"]
        STATE_MGMT["State management"]
        TYPE_CHECKS["Type validation"]
    end
    
    INIT --> STATE_MGMT
    INTEGRATE --> ERROR_CONTROL
    STEP --> ADAPTIVE
    
    ADAPTIVE --> ADJOINT
    PROD_OPS --> ADJOINT
```

### Extension Points

The framework provides several extension points for custom solver development:

| Extension Point | Use Case | Implementation Notes |
|----------------|----------|---------------------|
| Error estimation | Adaptive stepping | Must return error estimates |
| Product operations | Memory efficiency | Support `g_prod` interface |
| Extra solver state | Stateful methods | Handle auxiliary variables |
| Adjoint support | Gradient computation | Ensure reversibility |

Sources: [torchsde/_core/sdeint.py:108-111](), [torchsde/_core/adjoint.py:94-96]()

Custom solvers integrate with the existing tolerance and adaptive stepping infrastructure automatically once the base interface is properly implemented.

Sources: [torchsde/_core/sdeint.py:98-107](), [torchsde/_core/adjoint.py:83-93]()

---

# Page: Adjoint Methods

# Adjoint Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_adjoint.py](tests/test_adjoint.py)
- [torchsde/_core/adjoint.py](torchsde/_core/adjoint.py)
- [torchsde/_core/sdeint.py](torchsde/_core/sdeint.py)

</details>



This document covers the adjoint sensitivity analysis implementation in torchsde, which enables memory-efficient gradient computation through stochastic differential equations. Adjoint methods are essential for training neural SDEs on long time series or with large batch sizes, as they provide a way to compute gradients without storing intermediate states during forward integration.

For basic SDE integration without gradient computation, see [Integration Functions](#3.2). For information about custom numerical solvers, see [Custom Solvers](#4.3).

## Overview and Purpose

Adjoint methods solve the fundamental memory problem in training neural SDEs: standard backpropagation through numerical SDE solvers requires storing all intermediate states along the integration path, leading to memory usage that grows linearly with the number of time steps. The adjoint method circumvents this by solving a separate "adjoint SDE" backward in time to compute gradients, using constant memory regardless of integration length.

The core mathematical insight is that gradients with respect to initial conditions and parameters can be computed by integrating a related SDE backward from the final time, using the gradient of the loss function as initial conditions for the adjoint solve.

**Sources:** [torchsde/_core/adjoint.py:152-224]()

## Implementation Architecture

The adjoint method implementation centers around two main components: the `sdeint_adjoint` function that provides the public API, and the `_SdeintAdjointMethod` class that implements the custom autograd function.

```mermaid
graph TB
    USER["User Code"] --> SDEINT_ADJ["sdeint_adjoint()"]
    SDEINT_ADJ --> ADJ_METHOD_APPLY["_SdeintAdjointMethod.apply()"]
    
    ADJ_METHOD_APPLY --> FORWARD["forward()"]
    ADJ_METHOD_APPLY --> BACKWARD["backward()"]
    
    FORWARD --> SOLVER_INTEGRATE["solver.integrate()"]
    FORWARD --> SAVE_STATE["save_for_backward()"]
    
    BACKWARD --> CREATE_AUG["Create augmented state"]
    BACKWARD --> ADJ_SDE["AdjointSDE()"]
    BACKWARD --> REV_BM["ReverseBrownian()"]
    BACKWARD --> ADJ_SOLVE["Adjoint solve loop"]
    
    ADJ_SOLVE --> ADJ_METHOD_APPLY
    
    SOLVER_INTEGRATE --> RESULT["Integration result"]
    ADJ_SOLVE --> GRADIENTS["Parameter gradients"]
    
    subgraph "External Dependencies"
        ADJ_SDE_FILE["adjoint_sde.py"]
        BROWNIAN["_brownian module"]
        METHODS["methods module"]
    end
    
    ADJ_SDE --> ADJ_SDE_FILE
    REV_BM --> BROWNIAN
    ADJ_SOLVE --> METHODS
```

**Sources:** [torchsde/_core/adjoint.py:29-128](), [torchsde/_core/adjoint.py:130-279]()

## Core Components

### The _SdeintAdjointMethod Class

The `_SdeintAdjointMethod` class extends `torch.autograd.Function` to implement custom forward and backward passes:

| Method | Purpose | Key Operations |
|--------|---------|---------------|
| `forward` | Standard SDE integration | Calls `solver.integrate()`, saves necessary state for backward pass |
| `backward` | Adjoint gradient computation | Creates augmented state, instantiates `AdjointSDE`, solves backward |

The forward pass is straightforward - it performs regular SDE integration using the specified solver and saves minimal state needed for the backward computation.

The backward pass implements the core adjoint algorithm:

```mermaid
graph TB
    START["backward() called"] --> AUG_STATE["Create augmented state:<br/>[y(T), grad_y(T), grad_extra, grad_params]"]
    AUG_STATE --> ADJ_SDE_INST["Instantiate AdjointSDE"]
    ADJ_SDE_INST --> REV_BM_INST["Create ReverseBrownian"]
    REV_BM_INST --> SOLVER_SELECT["Select adjoint solver"]
    SOLVER_SELECT --> LOOP_START["Start reverse time loop"]
    
    LOOP_START --> RECURSIVE_CALL["Recursive _SdeintAdjointMethod.apply()"]
    RECURSIVE_CALL --> UPDATE_STATE["Update augmented state"]
    UPDATE_STATE --> CHECK_DONE{"More time steps?"}
    CHECK_DONE -->|Yes| RECURSIVE_CALL
    CHECK_DONE -->|No| EXTRACT_GRADS["Extract gradients from<br/>augmented state"]
    EXTRACT_GRADS --> RETURN["Return gradients"]
```

**Sources:** [torchsde/_core/adjoint.py:31-62](), [torchsde/_core/adjoint.py:64-127]()

### The sdeint_adjoint Function

The `sdeint_adjoint` function provides the main public interface with the same signature as regular `sdeint` but with additional adjoint-specific parameters:

| Parameter Category | Key Parameters | Purpose |
|-------------------|----------------|---------|
| Adjoint Method | `adjoint_method`, `adjoint_options` | Configure numerical method for backward solve |
| Adjoint Tolerances | `adjoint_rtol`, `adjoint_atol`, `adjoint_adaptive` | Control accuracy of adjoint integration |
| Parameter Selection | `adjoint_params` | Specify which parameters need gradients |

The function performs input validation, selects appropriate default adjoint methods, and wraps the computation in the custom autograd function.

**Sources:** [torchsde/_core/adjoint.py:130-279]()

## Method Selection and Compatibility

The library automatically selects appropriate adjoint methods based on the forward SDE type and noise structure:

```mermaid
graph TB
    SDE_TYPE{"SDE Type"}
    SDE_TYPE -->|Ito| ITO_BRANCH["Ito SDE"]
    SDE_TYPE -->|Stratonovich| STRAT_BRANCH["Stratonovich SDE"]
    
    ITO_BRANCH --> NOISE_TYPE{"Noise Type"}
    NOISE_TYPE -->|diagonal| MILSTEIN["milstein"]
    NOISE_TYPE -->|additive| EULER["euler"]
    NOISE_TYPE -->|scalar| EULER
    NOISE_TYPE -->|general| EULER
    
    STRAT_BRANCH --> MIDPOINT["midpoint"]
    
    SPECIAL_CASE["Special: reversible_heun"] --> ADJ_REV_HEUN["adjoint_reversible_heun"]
```

The `_select_default_adjoint_method` function implements this logic, with special handling for the reversible Heun method which has its own specialized adjoint implementation.

**Sources:** [torchsde/_core/adjoint.py:281-296]()

## Memory Efficiency Analysis

The adjoint method provides significant memory savings compared to standard backpropagation:

| Approach | Memory Usage | Gradient Accuracy | Use Case |
|----------|--------------|-------------------|----------|
| Standard Backprop | O(T × batch_size × state_dim) | Exact | Short integrations |
| Adjoint Method | O(batch_size × state_dim) | Approximate | Long integrations, large batches |

Where T is the number of integration time steps. The memory usage is independent of integration length for adjoint methods, making them essential for practical neural SDE training.

**Sources:** [torchsde/_core/adjoint.py:152-224]()

## Usage Examples and Testing

The adjoint method is validated through comprehensive testing that compares gradients against:
1. Numerical differentiation using finite differences
2. Standard backpropagation through `sdeint`

Key test scenarios include different SDE types, noise structures, and integration methods:

```python
# Example test pattern from test_adjoint.py
ys_adjoint = torchsde.sdeint_adjoint(sde, y0, ts, method=method, 
                                     adjoint_method=adjoint_method)
ys_standard = torchsde.sdeint(sde, y0, ts, method=method)
```

The testing framework verifies both solution accuracy and gradient correctness across different parameter combinations.

**Sources:** [tests/test_adjoint.py:45-89](), [tests/test_adjoint.py:104-155]()

## Technical Limitations and Considerations

### Reversible Heun Method

The reversible Heun method has special requirements when used with adjoint computation:

- Must use `adjoint_reversible_heun` as the adjoint method
- Limited accuracy with adaptive time-stepping due to step size saving limitations
- Requires integer multiples of `dt` between time points for optimal accuracy

**Sources:** [torchsde/_core/adjoint.py:243-257]()

### Double-Backward Support

The implementation supports second-order derivatives (gradients of gradients) for Stratonovich SDEs by recursively applying the adjoint method to the adjoint computation itself.

**Sources:** [torchsde/_core/adjoint.py:217-223]()

### State Management

The implementation carefully manages tensor detachment to prevent computational graph issues:

```python
# Critical detachment for adjoint correctness
y0 = y0.detach()
extra_solver_state = tuple(x.detach() for x in extra_solver_state)
```

This ensures the adjoint computation constructs its own computational graph independent of the forward pass.

**Sources:** [torchsde/_core/adjoint.py:48-51]()

---

# Page: Adaptive Stepping

# Adaptive Stepping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/brownian.py](benchmarks/brownian.py)
- [torchsde/__init__.py](torchsde/__init__.py)
- [torchsde/_brownian/__init__.py](torchsde/_brownian/__init__.py)
- [torchsde/_core/adaptive_stepping.py](torchsde/_core/adaptive_stepping.py)
- [torchsde/_core/base_solver.py](torchsde/_core/base_solver.py)

</details>



## Purpose and Scope

This document explains the adaptive time-stepping mechanism in torchsde, which automatically adjusts step sizes during SDE integration to balance computational efficiency with numerical accuracy. Adaptive stepping is implemented as an optional feature that can be enabled when calling integration functions.

For information about the numerical methods that use adaptive stepping, see [Numerical Methods](#3.3). For details about integration function parameters, see [Integration Functions](#3.2).

## Overview

Adaptive stepping dynamically adjusts the integration step size based on local error estimates. Rather than using a fixed step size throughout the integration, the algorithm monitors the numerical error at each step and increases or decreases the step size accordingly. This approach maintains solution accuracy while minimizing computational cost.

The adaptive stepping mechanism is built into the `BaseSDESolver` framework and can be enabled by setting the `adaptive=True` parameter in integration functions like `sdeint` and `sdeint_adjoint`.

**Adaptive Stepping Control Flow**

```mermaid
flowchart TD
    Start["Integration Start"] --> InitStep["Initialize step_size = dt"]
    InitStep --> CheckAdaptive{"adaptive = True?"}
    CheckAdaptive -->|No| FixedStep["Take fixed step using step()"]
    CheckAdaptive -->|Yes| FullStep["Take 1 full step: step(t, t+dt)"]
    
    FullStep --> HalfStep1["Take 1st half step: step(t, t+dt/2)"]
    HalfStep1 --> HalfStep2["Take 2nd half step: step(t+dt/2, t+dt)"]
    
    HalfStep2 --> ComputeError["compute_error(y_full, y_half)"]
    ComputeError --> UpdateStepSize["update_step_size(error_estimate)"]
    
    UpdateStepSize --> CheckAccept{"error_estimate <= 1 OR step_size <= dt_min?"}
    CheckAccept -->|Yes| Accept["Accept step, advance time"]
    CheckAccept -->|No| Reject["Reject step, retry with smaller dt"]
    
    Accept --> CheckComplete{"t >= t_end?"}
    Reject --> FullStep
    FixedStep --> CheckComplete
    CheckComplete -->|No| CheckAdaptive
    CheckComplete -->|Yes| End["Integration Complete"]
```

Sources: [torchsde/_core/base_solver.py:114-149]()

## Error Estimation Algorithm

The adaptive stepping algorithm estimates local truncation error by comparing solutions obtained with different step sizes. This is known as the "embedded method" or "step doubling" approach.

### Error Computation Process

1. **Full Step**: Compute `y_full` by taking one step of size `dt` from `t` to `t+dt`
2. **Half Steps**: Compute `y_half` by taking two steps of size `dt/2` from `t` to `t+dt/2` to `t+dt`  
3. **Error Estimate**: Compare `y_full` and `y_half` using relative and absolute tolerances

The error estimate is computed as a root-mean-square (RMS) norm of the scaled differences:

**Error Estimation Implementation**

```mermaid
flowchart LR
    subgraph Inputs["Input Tensors"]
        Y11["y_full<br/>(1 full step)"]
        Y12["y_half<br/>(2 half steps)"]
        RTOL["rtol<br/>(relative tolerance)"]
        ATOL["atol<br/>(absolute tolerance)"]
    end
    
    subgraph Computation["Error Computation"]
        TOL["tol = rtol * max(|y_full|, |y_half|) + atol"]
        DIFF["diff = (y_full - y_half) / tol"]
        RMS["error = sqrt(sum(diff²) / numel(diff))"]
    end
    
    subgraph Output["Output"]
        ERROR["error_estimate<br/>(scalar)"]
    end
    
    Y11 --> TOL
    Y12 --> TOL
    RTOL --> TOL
    ATOL --> TOL
    
    TOL --> DIFF
    Y11 --> DIFF
    Y12 --> DIFF
    
    DIFF --> RMS
    RMS --> ERROR
```

Sources: [torchsde/_core/adaptive_stepping.py:42-76]()

The `compute_error` function handles both single tensors and sequences of tensors, making it compatible with different SDE formulations and solver states.

## Step Size Control

The step size adaptation algorithm uses a proportional-integral (PI) controller to update the step size based on the current and previous error estimates.

### Update Algorithm

The `update_step_size` function implements the following logic:

| Condition | P-Factor | I-Factor | Description |
|-----------|----------|----------|-------------|
| `error_estimate > 1` | 0 | 1/1.5 | Step rejected, reduce size |
| `error_estimate ≤ 1` | 0.13 | 1/4.5 | Step accepted, potentially increase size |

The new step size is computed as:
```
factor = (safety/error_estimate)^I * (current_ratio/prev_ratio)^P
new_step_size = prev_step_size * clamp(factor, facmin, facmax)
```

### Control Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `safety` | 0.9 | Safety factor to prevent aggressive step size increases |
| `facmin` | 0.2 | Minimum step size reduction factor |
| `facmax` | 1.4 | Maximum step size increase factor |
| `dt_min` | User-specified | Minimum allowed step size |

Sources: [torchsde/_core/adaptive_stepping.py:21-39]()

## Integration with Solver Framework

Adaptive stepping is integrated into the `BaseSDESolver` class through the `integrate` method. The solver maintains state for the adaptive algorithm and coordinates between step size control and the numerical method.

**Solver Integration Architecture**

```mermaid
classDiagram
    class BaseSDESolver {
        +bool adaptive
        +Scalar rtol
        +Scalar atol  
        +Scalar dt_min
        +integrate(y0, ts, extra0)
        +step(t0, t1, y0, extra0)*
    }
    
    class adaptive_stepping {
        +compute_error(y11, y12, rtol, atol)
        +update_step_size(error_estimate, prev_step_size)
    }
    
    class ConcreteSDESolver {
        +step(t0, t1, y0, extra0)
    }
    
    BaseSDESolver --> adaptive_stepping : "uses"
    ConcreteSDESolver --|> BaseSDESolver : "extends"
    
    note for BaseSDESolver : "Coordinates adaptive stepping\nwith numerical method"
    note for adaptive_stepping : "Provides error estimation\nand step size control"
```

Sources: [torchsde/_core/base_solver.py:29-67](), [torchsde/_core/base_solver.py:117-142]()

### Solver State Management

During adaptive integration, the solver maintains:

- **Current State**: `curr_t`, `curr_y`, `curr_extra` representing the current time, solution, and solver-specific state
- **Previous State**: `prev_t`, `prev_y` for interpolation to output times
- **Step Size**: `step_size` that gets updated based on error estimates
- **Error History**: `prev_error_ratio` for the PI controller

The solver ensures that output times are reached exactly through linear interpolation between integration steps.

## Configuration and Usage

Adaptive stepping is controlled through parameters passed to integration functions:

```python
# Enable adaptive stepping
ys = torchsde.sdeint(sde, y0, ts, bm, 
                     adaptive=True,
                     rtol=1e-3,
                     atol=1e-6,
                     dt_min=1e-5)
```

### Parameter Guidelines

| Parameter | Typical Range | Effect |
|-----------|---------------|---------|
| `rtol` | 1e-2 to 1e-6 | Relative error tolerance; smaller values increase accuracy |
| `atol` | 1e-4 to 1e-8 | Absolute error tolerance; should be smaller than solution scale |
| `dt_min` | 1e-6 to 1e-3 | Prevents infinite step size reduction; problem-dependent |

### Minimum Step Size Handling

When the adaptive algorithm reduces the step size below `dt_min`, the solver:
1. Issues a warning about hitting the minimum step size
2. Forces the step size to `dt_min`
3. Resets the error ratio history
4. Continues integration with the minimum step size

This prevents the solver from getting stuck in regions where the error estimate cannot be reduced below the tolerance.

Sources: [torchsde/_core/base_solver.py:134-137]()

## Performance Considerations

Adaptive stepping provides computational benefits for problems with varying solution dynamics:

- **Smooth Regions**: Larger step sizes reduce computational cost
- **Rapid Changes**: Smaller step sizes maintain accuracy
- **Stiff Problems**: Automatic step size reduction prevents instability

However, adaptive stepping has overhead:
- Each step requires three function evaluations (one full step + two half steps)
- Error estimation and step size updates add computational cost
- Memory overhead for maintaining solver state

For problems with uniform dynamics, fixed step sizes may be more efficient.

---

# Page: Custom Solvers

# Custom Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [torchsde/_core/base_solver.py](torchsde/_core/base_solver.py)
- [torchsde/_core/methods/euler.py](torchsde/_core/methods/euler.py)
- [torchsde/_core/methods/midpoint.py](torchsde/_core/methods/midpoint.py)
- [torchsde/_core/methods/milstein.py](torchsde/_core/methods/milstein.py)

</details>



This document explains how to implement custom numerical methods for stochastic differential equation (SDE) integration by extending the `BaseSDESolver` class. Custom solvers allow researchers to implement specialized numerical schemes not included in the built-in methods.

For information about using the existing numerical methods, see [Numerical Methods](#3.3). For details about the solver selection and dispatch mechanism, see [Integration Functions](#3.2).

## BaseSDESolver Interface

All SDE solvers in torchsde inherit from the `BaseSDESolver` abstract base class, which defines the interface that custom solvers must implement. The base class handles integration logic, adaptive time-stepping, and compatibility validation, while concrete solvers implement the specific numerical schemes.

### Class Hierarchy

```mermaid
graph TD
    BaseSDESolver["BaseSDESolver<br/>(Abstract Base Class)"]
    
    BaseSDESolver --> Euler["Euler<br/>(Euler-Maruyama)"]
    BaseSDESolver --> Midpoint["Midpoint<br/>(Stratonovich Midpoint)"]
    BaseSDESolver --> BaseMilstein["BaseMilstein<br/>(Abstract)"]
    BaseSDESolver --> CustomSolver["YourCustomSolver<br/>(User Implementation)"]
    
    BaseMilstein --> MilsteinIto["MilsteinIto"]
    BaseMilstein --> MilsteinStratonovich["MilsteinStratonovich"]
    
    subgraph "Required Attributes"
        Attrs["strong_order<br/>weak_order<br/>sde_type<br/>noise_types<br/>levy_area_approximations"]
    end
    
    subgraph "Required Methods"
        Methods["step(t0, t1, y0, extra0)<br/>Returns: (y1, extra1)"]
    end
    
    BaseSDESolver -.-> Attrs
    BaseSDESolver -.-> Methods
```

Sources: [torchsde/_core/base_solver.py:29-150](), [torchsde/_core/methods/euler.py:19-37](), [torchsde/_core/methods/midpoint.py:19-45](), [torchsde/_core/methods/milstein.py:22-95]()

## Required Attributes and Methods

### Abstract Attributes

Every custom solver must define these class attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `strong_order` | `float` | Strong convergence order of the method |
| `weak_order` | `float` | Weak convergence order of the method |  
| `sde_type` | `SDE_TYPES` | Whether method is for Itô or Stratonovich SDEs |
| `noise_types` | `tuple` | Supported noise structures (scalar, diagonal, additive, general) |
| `levy_area_approximations` | `tuple` | Required Brownian motion Lévy area approximations |

### Abstract Methods

The core method that must be implemented:

```python
def step(self, t0: Scalar, t1: Scalar, y0: Tensor, extra0: Tensors) -> Tuple[Tensor, Tensors]:
    """Advance solution from t0 to t1 with current state y0."""
```

### Optional Methods

```python
def init_extra_solver_state(self, t0, y0) -> Tensors:
    """Initialize any extra state needed by the solver."""
    return ()  # Default: no extra state
```

Sources: [torchsde/_core/base_solver.py:32-90]()

## Implementation Pattern

### Basic Solver Structure

```mermaid
graph TD
    subgraph "Custom Solver Implementation"
        Init["__init__(self, sde, **kwargs)<br/>• Set strong_order if dynamic<br/>• Call super().__init__()"]
        
        Step["step(self, t0, t1, y0, extra0)<br/>• Calculate dt = t1 - t0<br/>• Get Brownian increments<br/>• Evaluate SDE functions<br/>• Apply numerical scheme<br/>• Return (y1, extra1)"]
        
        Attrs["Class Attributes<br/>• strong_order / weak_order<br/>• sde_type<br/>• noise_types<br/>• levy_area_approximations"]
    end
    
    subgraph "SDE Interface"
        SDEMethods["self.sde.f_and_g_prod(t, y, I_k)<br/>self.sde.f(t, y)<br/>self.sde.g_prod_and_gdg_prod(...)"]
    end
    
    subgraph "Brownian Motion"
        BrownianCall["self.bm(t0, t1)<br/>Returns: Brownian increments"]
    end
    
    Step --> SDEMethods
    Step --> BrownianCall
    
    Attrs -.-> "Compatibility Validation"
    Init -.-> "Parameter Validation"
```

### Typical Step Method Pattern

The `step` method typically follows this pattern:

1. **Calculate time increment**: `dt = t1 - t0`
2. **Get Brownian increments**: `I_k = self.bm(t0, t1)`
3. **Evaluate SDE terms**: Use `self.sde.f_and_g_prod()` or similar methods
4. **Apply numerical scheme**: Implement the specific update rule
5. **Return updated state**: `(y1, extra1)`

Sources: [torchsde/_core/methods/euler.py:29-37](), [torchsde/_core/methods/midpoint.py:29-45]()

## Validation and Compatibility

The `BaseSDESolver` constructor performs automatic validation to ensure compatibility between the solver, SDE, and Brownian motion:

```mermaid
graph TD
    subgraph "Solver Initialization"
        Constructor["BaseSDESolver.__init__()"]
    end
    
    subgraph "Validation Checks"
        SDETypeCheck["sde.sde_type == self.sde_type<br/>Itô vs Stratonovich compatibility"]
        NoiseTypeCheck["sde.noise_type in self.noise_types<br/>Scalar/Diagonal/General noise support"]
        LevyAreaCheck["bm.levy_area_approximation<br/>in self.levy_area_approximations<br/>Required Brownian motion features"]
        ScalarNoiseCheck["Scalar noise: bm.shape[1:] == (1,)<br/>Dimension consistency"]
    end
    
    Constructor --> SDETypeCheck
    SDETypeCheck --> NoiseTypeCheck
    NoiseTypeCheck --> LevyAreaCheck  
    LevyAreaCheck --> ScalarNoiseCheck
    
    SDETypeCheck -->|"Mismatch"| ValueError1["ValueError:<br/>SDE type incompatible"]
    NoiseTypeCheck -->|"Unsupported"| ValueError2["ValueError:<br/>Noise type unsupported"]
    LevyAreaCheck -->|"Missing"| ValueError3["ValueError:<br/>Lévy area approximation required"]
    ScalarNoiseCheck -->|"Wrong dim"| ValueError4["ValueError:<br/>Scalar noise dimension mismatch"]
```

Sources: [torchsde/_core/base_solver.py:49-59]()

## Examples from Built-in Solvers

### Simple Solver: Euler-Maruyama

The Euler solver demonstrates the minimal implementation pattern:

```python
class Euler(base_solver.BaseSDESolver):
    weak_order = 1.0
    sde_type = SDE_TYPES.ito
    noise_types = NOISE_TYPES.all()
    levy_area_approximations = LEVY_AREA_APPROXIMATIONS.all()

    def __init__(self, sde, **kwargs):
        self.strong_order = 1.0 if sde.noise_type == NOISE_TYPES.additive else 0.5
        super(Euler, self).__init__(sde=sde, **kwargs)

    def step(self, t0, t1, y0, extra0):
        del extra0  # No extra state needed
        dt = t1 - t0
        I_k = self.bm(t0, t1)
        
        f, g_prod = self.sde.f_and_g_prod(t0, y0, I_k)
        
        y1 = y0 + f * dt + g_prod
        return y1, ()
```

Sources: [torchsde/_core/methods/euler.py:19-37]()

### Multi-Stage Solver: Stratonovich Midpoint

The Midpoint solver shows how to implement multi-stage methods:

```python  
class Midpoint(base_solver.BaseSDESolver):
    weak_order = 1.0
    sde_type = SDE_TYPES.stratonovich
    noise_types = NOISE_TYPES.all()
    levy_area_approximations = LEVY_AREA_APPROXIMATIONS.all()

    def step(self, t0, t1, y0, extra0):
        del extra0
        dt = t1 - t0
        I_k = self.bm(t0, t1)

        # First stage
        f, g_prod = self.sde.f_and_g_prod(t0, y0, I_k)
        half_dt = 0.5 * dt
        
        # Predictor step
        t_prime = t0 + half_dt
        y_prime = y0 + half_dt * f + 0.5 * g_prod

        # Second stage 
        f_prime, g_prod_prime = self.sde.f_and_g_prod(t_prime, y_prime, I_k)
        
        # Final update
        y1 = y0 + dt * f_prime + g_prod_prime
        return y1, ()
```

Sources: [torchsde/_core/methods/midpoint.py:19-45]()

### Complex Solver: Milstein Methods

The Milstein solvers demonstrate more advanced features including method options and inheritance hierarchies:

```mermaid
graph TD
    BaseMilstein["BaseMilstein<br/>(Abstract Base)"]
    BaseMilstein --> MilsteinIto["MilsteinIto<br/>v_term = I_k² - dt"]
    BaseMilstein --> MilsteinStratonovich["MilsteinStratonovich<br/>v_term = I_k²"]
    
    subgraph "Method Options"
        GradFree["METHOD_OPTIONS.grad_free<br/>• Use finite differences<br/>• Avoid derivative computation"]
    end
    
    subgraph "SDE Interface Usage"
        WithGrad["With gradients:<br/>sde.g_prod_and_gdg_prod()"]
        WithoutGrad["Grad-free:<br/>sde.f_and_g() + sde.g()"]
    end
    
    BaseMilstein -.-> GradFree
    GradFree -->|"True"| WithoutGrad
    GradFree -->|"False"| WithGrad
```

Sources: [torchsde/_core/methods/milstein.py:22-95]()

## Advanced Features

### Extra Solver State

Solvers can maintain additional state between steps by using the `extra` parameter:

```python
def init_extra_solver_state(self, t0, y0):
    # Initialize any extra state needed
    return (previous_derivative, error_estimate)

def step(self, t0, t1, y0, extra0):
    previous_derivative, error_estimate = extra0
    # Use extra state in computation
    # ...
    new_extra = (current_derivative, new_error_estimate)
    return y1, new_extra
```

### Integration with Adaptive Stepping

Custom solvers automatically work with adaptive time-stepping. The `BaseSDESolver.integrate()` method handles:

- Error estimation using Richardson extrapolation (full step vs two half steps)
- Step size adjustment based on error tolerance
- Minimum step size enforcement

Sources: [torchsde/_core/base_solver.py:117-132]()

---

# Page: Examples and Applications

# Examples and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [README.md](README.md)
- [examples/cont_ddpm.py](examples/cont_ddpm.py)
- [examples/latent_sde.py](examples/latent_sde.py)
- [examples/latent_sde_lorenz.py](examples/latent_sde_lorenz.py)
- [examples/sde_gan.py](examples/sde_gan.py)
- [setup.py](setup.py)
- [tests/__init__.py](tests/__init__.py)
- [torchsde/_core/methods/log_ode.py](torchsde/_core/methods/log_ode.py)
- [torchsde/_core/methods/reversible_heun.py](torchsde/_core/methods/reversible_heun.py)

</details>



This page provides an overview of real-world applications of torchsde in machine learning and scientific computing. It showcases how the library's core functionality can be applied to solve practical problems across different domains, from time series modeling to generative models.

The examples demonstrate key patterns for using torchsde effectively, including SDE definition, integration methods, adjoint computation, and advanced techniques like variational inference. For detailed implementation tutorials, see [Latent SDEs for Time Series](#5.1), [Neural SDEs as GANs](#5.2), and [Continuous Diffusion Models](#5.3).

## Application Domains

torchsde serves three primary application domains, each leveraging different aspects of the library's capabilities:

```mermaid
graph TB
    subgraph "Machine Learning Applications"
        LATENT["Latent SDEs<br/>Time Series Modeling"]
        GAN["Neural SDE GANs<br/>Generative Modeling"] 
        DIFFUSION["Diffusion Models<br/>Score Matching"]
    end
    
    subgraph "Scientific Computing"
        CHAOTIC["Chaotic Systems<br/>Lorenz Attractor"]
        INFERENCE["Variational Inference<br/>Uncertainty Quantification"]
    end
    
    subgraph "Core torchsde Features"
        SDEINT["sdeint / sdeint_adjoint"]
        METHODS["Numerical Methods"]
        BROWNIAN["Brownian Motion"]
        ADJOINT["Adjoint Methods"]
    end
    
    LATENT --> SDEINT
    LATENT --> ADJOINT
    GAN --> SDEINT
    GAN --> METHODS
    DIFFUSION --> SDEINT
    DIFFUSION --> METHODS
    
    CHAOTIC --> SDEINT
    INFERENCE --> ADJOINT
    
    SDEINT --> BROWNIAN
    ADJOINT --> BROWNIAN
```

Sources: [README.md:19-78](), [examples/latent_sde.py:1-418](), [examples/sde_gan.py:1-442](), [examples/cont_ddpm.py:1-345]()

## Example Code Structure

The examples follow consistent patterns for SDE definition and integration:

```mermaid
graph TB
    subgraph "SDE Definition Pattern"
        BASE_SDE["torchsde.SDEIto<br/>torchsde.SDEStratonovich"]
        USER_SDE["User SDE Class<br/>f(), g(), h() methods"]
        PROPERTIES["noise_type, sde_type<br/>class attributes"]
    end
    
    subgraph "Integration Patterns"
        FORWARD["torchsde.sdeint<br/>Forward Integration"]
        ADJOINT_INT["torchsde.sdeint_adjoint<br/>Memory-Efficient Training"]
        METHODS_USED["euler, milstein, srk<br/>reversible_heun"]
    end
    
    subgraph "Example Implementations"
        LATENT_CLASS["LatentSDE"]
        GENERATOR_CLASS["GeneratorFunc"]
        SCORE_CLASS["ScoreMatchingSDE"]
        LORENZ_CLASS["StochasticLorenz"]
    end
    
    BASE_SDE --> USER_SDE
    USER_SDE --> PROPERTIES
    
    USER_SDE --> FORWARD
    USER_SDE --> ADJOINT_INT
    FORWARD --> METHODS_USED
    ADJOINT_INT --> METHODS_USED
    
    LATENT_CLASS -.-> USER_SDE
    GENERATOR_CLASS -.-> USER_SDE  
    SCORE_CLASS -.-> USER_SDE
    LORENZ_CLASS -.-> USER_SDE
```

Sources: [examples/latent_sde.py:85-181](), [examples/sde_gan.py:77-102](), [examples/cont_ddpm.py:69-156](), [examples/latent_sde_lorenz.py:56-97]()

## Latent SDEs for Time Series

The latent SDE approach treats time series modeling as a variational inference problem where both prior and posterior are SDEs. This enables uncertainty quantification and handling of irregular time series data.

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| **Prior SDE** | `h(t, y)` method | Ornstein-Uhlenbeck process |
| **Posterior SDE** | `f(t, y)` method | Neural network with positional encoding |
| **Shared Diffusion** | `g(t, y)` method | Fixed noise level |
| **KL Computation** | `f_aug`, `g_aug` methods | Path-wise KL divergence |

The `LatentSDE` class in [examples/latent_sde.py:85-181]() demonstrates this pattern:

```mermaid
graph LR
    subgraph "Data Flow"
        DATA["Irregular Time Series<br/>ts_, ys_"]
        ENCODING["Positional Encoding<br/>sin(t), cos(t)"]
        POSTERIOR["Posterior Drift<br/>self.net(...)"]
    end
    
    subgraph "SDE Components" 
        PRIOR_DRIFT["h(): Prior Drift<br/>theta * (mu - y)"]
        POST_DRIFT["f(): Posterior Drift<br/>Neural Network"]
        DIFFUSION["g(): Shared Diffusion<br/>sigma parameter"]
    end
    
    subgraph "Training Objectives"
        LIKELIHOOD["Log Likelihood<br/>Normal/Laplace"]
        KL_DIV["KL Divergence<br/>logqp0 + logqp_path"]
        LOSS["Total Loss<br/>-logpy + kl * scheduler"]
    end
    
    DATA --> ENCODING
    ENCODING --> POSTERIOR
    POSTERIOR --> POST_DRIFT
    
    POST_DRIFT --> LIKELIHOOD
    PRIOR_DRIFT --> KL_DIV  
    DIFFUSION --> KL_DIV
    
    LIKELIHOOD --> LOSS
    KL_DIV --> LOSS
```

Sources: [examples/latent_sde.py:85-181](), [examples/latent_sde.py:341-367]()

## Neural SDEs as GANs

The SDE GAN approach uses SDEs as generators and neural CDEs as discriminators. This creates a continuous-time generative model that can handle irregular time series data.

The generator architecture in [examples/sde_gan.py:77-138]() follows this structure:

| Layer | Class | Function |
|-------|-------|----------|
| **Initial Condition** | `MLP` | Maps noise to hidden state |
| **SDE Dynamics** | `GeneratorFunc` | Defines drift and diffusion |
| **Readout** | `Linear` | Projects to data space |
| **Interpolation** | `torchcde.linear_interpolation_coeffs` | Creates CDE input |

```mermaid
graph TB
    subgraph "Generator Pipeline"
        NOISE["Initial Noise<br/>torch.randn(batch, noise_size)"]
        INITIAL["self._initial<br/>MLP(noise_size, hidden_size)"]
        SDE_SOLVE["torchsde.sdeint_adjoint<br/>method='reversible_heun'"]
        READOUT["self._readout<br/>Linear(hidden, data_size)"]
        INTERP["torchcde.linear_interpolation_coeffs<br/>Add time channel"]
    end
    
    subgraph "SDE Definition"
        F_DRIFT["f_and_g()<br/>_drift MLP"]
        G_DIFF["f_and_g()<br/>_diffusion MLP"] 
        TANH["Tanh Activation<br/>Constrains dynamics"]
    end
    
    subgraph "Discriminator Pipeline"
        CDE_INPUT["Linear Interpolation<br/>Time + Data channels"]
        CDE_SOLVE["torchcde.cdeint<br/>Neural CDE discriminator"]
        SCORE["Final Score<br/>Real vs Generated"]
    end
    
    NOISE --> INITIAL
    INITIAL --> SDE_SOLVE
    SDE_SOLVE --> READOUT
    READOUT --> INTERP
    
    F_DRIFT --> SDE_SOLVE
    G_DIFF --> SDE_SOLVE
    TANH --> F_DRIFT
    TANH --> G_DIFF
    
    INTERP --> CDE_INPUT
    CDE_INPUT --> CDE_SOLVE
    CDE_SOLVE --> SCORE
```

Sources: [examples/sde_gan.py:107-138](), [examples/sde_gan.py:149-188]()

## Continuous Diffusion Models  

The continuous DDPM implementation demonstrates score-based generative modeling using the variance preserving SDE formulation. This connects discrete denoising diffusion models to continuous-time SDEs.

The `ScoreMatchingSDE` class in [examples/cont_ddpm.py:69-156]() implements:

| Method | Purpose | Mathematical Form |
|--------|---------|------------------|
| `f(t, y)` | Forward drift | `-0.5 * β(t) * y` |
| `g(t, y)` | Forward diffusion | `√β(t)` |
| `analytical_sample` | Sampling from transition | `N(mean_coeff * x₀, var)` |
| `analytical_score` | True score function | `-(x_t - mean) / var` |

```mermaid
graph TB
    subgraph "Forward SDE Process"
        BETA["β(t) Schedule<br/>beta_min to beta_max"]
        FORWARD_DRIFT["f(t,y) = -0.5*β(t)*y<br/>Drift toward origin"]
        FORWARD_DIFF["g(t,y) = √β(t)<br/>Isotropic diffusion"]
    end
    
    subgraph "Score Network Training"
        SCORE_NET["self.denoiser<br/>UNet architecture"]
        ANALYTICAL["analytical_score<br/>Ground truth score"]
        SCORE_LOSS["Score Matching Loss<br/>λ(t) * ||s_θ - ∇log p||²"]
    end
    
    subgraph "Reverse Sampling"
        REVERSE_SDE["ReverseDiffeqWrapper<br/>Reverse-time SDE"]
        ODE_SAMPLE["ode_sample<br/>torchdiffeq.odeint"]
        SDE_SAMPLE["sde_sample<br/>torchsde.sdeint"]
        TWEEDIE["tweedie_correction<br/>One-step denoising"]
    end
    
    BETA --> FORWARD_DRIFT
    BETA --> FORWARD_DIFF
    
    FORWARD_DRIFT --> ANALYTICAL
    FORWARD_DIFF --> ANALYTICAL
    ANALYTICAL --> SCORE_LOSS
    SCORE_NET --> SCORE_LOSS
    
    SCORE_NET --> REVERSE_SDE
    REVERSE_SDE --> ODE_SAMPLE
    REVERSE_SDE --> SDE_SAMPLE
    SDE_SAMPLE --> TWEEDIE
```

Sources: [examples/cont_ddpm.py:69-156](), [examples/cont_ddpm.py:158-230]()

## Scientific Computing Applications

### Stochastic Lorenz Attractor

The Lorenz example in [examples/latent_sde_lorenz.py:56-97]() demonstrates modeling chaotic dynamical systems with stochastic perturbations:

```mermaid
graph LR
    subgraph "Lorenz SDE Definition"
        PARAMS_A["Parameters a<br/>(10, 28, 8/3)"]
        PARAMS_B["Noise levels b<br/>(0.1, 0.28, 0.3)"]
        DRIFT_EQ["f(t,y): Lorenz equations<br/>σ(x₂-x₁), ρx₁-x₂-x₁x₃, x₁x₂-βx₃"]
        NOISE_EQ["g(t,y): Diagonal noise<br/>b₁x₁, b₂x₂, b₃x₃"]
    end
    
    subgraph "Learning Pipeline"
        ENCODER_GRU["Encoder: GRU<br/>Process irregular data"]
        LATENT_SDE_NET["LatentSDE<br/>f_net, h_net, g_nets"]
        PROJECTOR["Projector<br/>latent → observation"]
    end
    
    PARAMS_A --> DRIFT_EQ
    PARAMS_B --> NOISE_EQ
    DRIFT_EQ --> ENCODER_GRU
    NOISE_EQ --> ENCODER_GRU
    ENCODER_GRU --> LATENT_SDE_NET
    LATENT_SDE_NET --> PROJECTOR
```

Sources: [examples/latent_sde_lorenz.py:56-97](), [examples/latent_sde_lorenz.py:111-209]()

## Integration with Advanced Methods

All examples leverage torchsde's advanced numerical methods and adjoint computation capabilities:

| Example | Method Used | Adjoint | Purpose |
|---------|------------|---------|---------|
| **Latent SDE** | `euler`, `milstein`, `srk` | `sdeint_adjoint` | Memory-efficient training |
| **SDE GAN** | `reversible_heun` | `sdeint_adjoint` | Accurate gradients |
| **Continuous DDPM** | `euler` | Not used | Fast sampling |
| **Lorenz** | `euler` | `sdeint_adjoint` | Parameter learning |

The reversible Heun method used in SDE GANs provides exact gradients through algebraic reversibility, as implemented in [torchsde/_core/methods/reversible_heun.py:48-74]().

Sources: [examples/latent_sde.py:149-172](), [examples/sde_gan.py:129-130](), [examples/cont_ddpm.py:186-189](), [torchsde/_core/methods/reversible_heun.py:48-74]()

---

# Page: Latent SDEs for Time Series

# Latent SDEs for Time Series

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [README.md](README.md)
- [examples/latent_sde.py](examples/latent_sde.py)
- [examples/latent_sde_lorenz.py](examples/latent_sde_lorenz.py)
- [examples/sde_gan.py](examples/sde_gan.py)
- [setup.py](setup.py)
- [torchsde/_core/adjoint.py](torchsde/_core/adjoint.py)
- [torchsde/_core/sdeint.py](torchsde/_core/sdeint.py)

</details>



This document covers the implementation and usage of latent stochastic differential equations (SDEs) for time series modeling using variational inference. Latent SDEs provide a continuous-time approach to modeling sequential data with uncertainty quantification, combining neural parameterization with SDE integration for flexible time series modeling.

For basic SDE integration without latent variable modeling, see [Integration Functions](#3.2). For advanced adjoint sensitivity methods used in latent SDE training, see [Adjoint Methods](#4.1).

## Mathematical Foundation

Latent SDEs model observed time series data through a latent continuous-time process. The approach uses variational inference to learn both the latent dynamics and the mapping to observations.

### Variational Formulation

The framework consists of three key components:

```mermaid
graph TB
    Prior[Prior_Process]
    Posterior[Approximate_Posterior] 
    Observations[Observed_Data]
    
    Prior --> KL_Divergence[KL_Divergence_Term]
    Posterior --> KL_Divergence
    Posterior --> Likelihood[Likelihood_Term]
    Observations --> Likelihood
    
    KL_Divergence --> Loss[Total_Loss]
    Likelihood --> Loss
    
    Prior --> |"h(t, y)"|OU_Process["Ornstein-Uhlenbeck Process"]
    Posterior --> |"f(t, y)"|Neural_Drift["Neural Network Drift"]
    
    style Prior fill:#f9f9f9
    style Posterior fill:#f9f9f9
    style Loss fill:#e6f3ff
```

**Prior Process**: An Ornstein-Uhlenbeck process with drift `h(t, y) = θ(μ - y)`
**Approximate Posterior**: Neural network parameterized drift `f(t, y)` with shared diffusion `g(t, y)`
**KL Divergence**: Regularization term encouraging posterior to stay close to prior

Sources: [examples/latent_sde.py:85-181]()

## Implementation Architecture

### Core LatentSDE Class

The main implementation revolves around the `LatentSDE` class which inherits from `torchsde.SDEIto`:

```mermaid
graph TB
    LatentSDE["LatentSDE"]
    SDEIto["torchsde.SDEIto"]
    
    LatentSDE --> SDEIto
    
    subgraph "Core Methods"
        f_method["f(t, y)<br/>Posterior Drift"]
        g_method["g(t, y)<br/>Shared Diffusion"]
        h_method["h(t, y)<br/>Prior Drift"]
    end
    
    subgraph "Augmented Methods"
        f_aug["f_aug(t, y)<br/>Augmented Drift"]
        g_aug["g_aug(t, y)<br/>Augmented Diffusion"]
    end
    
    subgraph "Sampling Methods"
        sample_p["sample_p()<br/>Prior Sampling"]
        sample_q["sample_q()<br/>Posterior Sampling"]
        forward["forward()<br/>Training Forward Pass"]
    end
    
    LatentSDE --> f_method
    LatentSDE --> g_method
    LatentSDE --> h_method
    LatentSDE --> f_aug
    LatentSDE --> g_aug
    LatentSDE --> sample_p
    LatentSDE --> sample_q
    LatentSDE --> forward
    
    style LatentSDE fill:#e6f3ff
    style SDEIto fill:#f9f9f9
```

**Key Attributes**:
- `noise_type = "diagonal"` - Uses diagonal noise structure
- `sde_type = "ito"` - Implements Ito interpretation
- `net` - Neural network for posterior drift parameterization
- `theta`, `mu`, `sigma` - Prior Ornstein-Uhlenbeck parameters

Sources: [examples/latent_sde.py:85-181]()

### Integration Flow

The training and inference process follows this computational flow:

```mermaid
graph TD
    subgraph "Input Processing"
        y0["Initial_State_y0"]
        ts["Time_Points_ts"]
        batch_size["Batch_Size"]
    end
    
    subgraph "SDE Integration"
        sdeint_fn["sdeint_fn<br/>(sdeint or sdeint_adjoint)"]
        aug_dynamics["Augmented_Dynamics<br/>f_aug, g_aug"]
        names["names={'drift': 'f_aug',<br/>'diffusion': 'g_aug'}"]
    end
    
    subgraph "Loss Computation" 
        likelihood_dist["Likelihood_Distribution<br/>(Normal or Laplace)"]
        kl_term["KL_Divergence_Term"]
        logpy["Log_Likelihood_logpy"]
        total_loss["Total_Loss"]
    end
    
    y0 --> sdeint_fn
    ts --> sdeint_fn
    aug_dynamics --> sdeint_fn
    names --> sdeint_fn
    
    sdeint_fn --> likelihood_dist
    sdeint_fn --> kl_term
    likelihood_dist --> logpy
    logpy --> total_loss
    kl_term --> total_loss
    
    style sdeint_fn fill:#e6f3ff
    style total_loss fill:#ffe6e6
```

**Integration Selection**: The system supports both `torchsde.sdeint` and `torchsde.sdeint_adjoint` based on the `--adjoint` flag, with adjoint methods providing memory efficiency for gradient computation.

Sources: [examples/latent_sde.py:415](), [examples/latent_sde.py:149-162]()

## Key Components

### Neural Network Architecture

The posterior drift is parameterized using a neural network with positional encoding:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| **Input Encoding** | Time positional encoding | `torch.cat((torch.sin(t), torch.cos(t), y), dim=-1)` |
| **Hidden Layers** | Fully connected with Tanh | `nn.Linear(3, 200), nn.Tanh(), nn.Linear(200, 200), nn.Tanh()` |
| **Output Layer** | Linear projection | `nn.Linear(200, 1)` |
| **Initialization** | Zero initialization | `weight.data.fill_(0.), bias.data.fill_(0.)` |

The zero initialization ensures the posterior starts close to the prior during training.

Sources: [examples/latent_sde.py:101-110]()

### Augmented Dynamics for KL Computation

The KL divergence is computed using augmented dynamics that track the log-density ratio:

```mermaid
graph LR
    subgraph "Standard SDE"
        y_state["y<br/>(State)"]
        f_drift["f(t, y)<br/>(Posterior Drift)"]
        g_diff["g(t, y)<br/>(Diffusion)"]
    end
    
    subgraph "Augmented SDE"
        aug_state["[y, logqp]<br/>(Augmented State)"]
        f_aug_drift["f_aug(t, [y, logqp])<br/>(Augmented Drift)"]
        g_aug_diff["g_aug(t, [y, logqp])<br/>(Augmented Diffusion)"]
    end
    
    y_state --> aug_state
    f_drift --> f_aug_drift
    g_diff --> g_aug_diff
    
    f_aug_drift --> |"u = (f-h)/g<br/>f_logqp = 0.5 * u²"|kl_computation["KL_Computation"]
    
    style aug_state fill:#e6f3ff
    style kl_computation fill:#ffe6e6
```

The augmented drift computes `u = (f - h) / g` where the KL density increment is `0.5 * ||u||²`.

Sources: [examples/latent_sde.py:128-139]()

### Data Generation and Preprocessing

The system includes synthetic data generators for experimentation:

**Segmented Cosine Data**:
- Time points: `np.concatenate((np.linspace(0.3, 0.8, 10), np.linspace(1.2, 1.5, 10)))`
- Values: `np.cos(ts * 2π)`

**Irregular Sine Data**:
- Random time points: `np.random.uniform(low=0.4, high=1.6, size=16)`
- Values: `np.sin(ts * 2π) * 0.8`

Sources: [examples/latent_sde.py:183-214]()

## Advanced Example: Lorenz System

The Lorenz example demonstrates a more sophisticated latent SDE with encoder-decoder architecture:

```mermaid
graph TB
    subgraph "Data Generation"
        StochasticLorenz["StochasticLorenz<br/>Ground Truth SDE"]
        lorenz_data["3D_Lorenz_Data<br/>xs: (T, batch, 3)"]
    end
    
    subgraph "Encoder-Decoder Model"
        Encoder_GRU["Encoder<br/>GRU + Linear"]
        context["Context<br/>ctx: (T, batch, context_size)"]
        LatentSDE_Lorenz["LatentSDE<br/>With Context"]
        Projector["Projector<br/>Linear(latent_size, data_size)"]
    end
    
    subgraph "SDE Components"
        f_net["f_net<br/>Context-Conditioned Drift"]
        h_net["h_net<br/>Prior Drift"]
        g_nets["g_nets<br/>Element-wise Diffusion"]
    end
    
    StochasticLorenz --> lorenz_data
    lorenz_data --> Encoder_GRU
    Encoder_GRU --> context
    context --> LatentSDE_Lorenz
    
    LatentSDE_Lorenz --> f_net
    LatentSDE_Lorenz --> h_net
    LatentSDE_Lorenz --> g_nets
    LatentSDE_Lorenz --> Projector
    
    style StochasticLorenz fill:#f9f9f9
    style LatentSDE_Lorenz fill:#e6f3ff
```

**Key Features**:
- **Contextualization**: `contextualize((ts, ctx))` method stores time-varying context
- **Element-wise Diffusion**: `ModuleList` of networks for diagonal noise structure
- **Adjoint Parameters**: Manual specification for memory-efficient gradients

Sources: [examples/latent_sde_lorenz.py:111-209]()

## Training Configuration

### Hyperparameter Management

| Parameter | Purpose | Default Value |
|-----------|---------|---------------|
| `--adjoint` | Use adjoint methods | `False` |
| `--method` | Numerical solver | `'euler'` |
| `--dt` | Integration time step | `1e-2` |
| `--batch-size` | Training batch size | `512` |
| `--kl-anneal-iters` | KL annealing schedule | `100` |
| `--likelihood` | Observation model | `'laplace'` |
| `--scale` | Observation noise scale | `0.05` |

### Training Loop Structure

```mermaid
graph TD
    subgraph "Training Iteration"
        forward_pass["Forward_Pass<br/>model(ts_ext, batch_size)"]
        likelihood["Likelihood_Computation<br/>distributions.Laplace(loc=zs, scale=scale)"]
        kl_computation["KL_Computation<br/>From augmented dynamics"]
        loss_computation["Loss_Computation<br/>-logpy + kl * kl_scheduler.val"]
    end
    
    subgraph "Optimization"
        backward["loss.backward()"]
        optimizer_step["optimizer.step()"]
        scheduler_step["scheduler.step()"]
        kl_scheduler_step["kl_scheduler.step()"]
    end
    
    forward_pass --> likelihood
    forward_pass --> kl_computation
    likelihood --> loss_computation
    kl_computation --> loss_computation
    loss_computation --> backward
    backward --> optimizer_step
    optimizer_step --> scheduler_step
    scheduler_step --> kl_scheduler_step
    
    style loss_computation fill:#ffe6e6
```

The KL annealing scheduler gradually increases the KL weight from 0 to 1 over the specified iterations, allowing the model to first fit the data before enforcing prior regularization.

Sources: [examples/latent_sde.py:341-367]()

## Integration with torchsde Core

### Method Selection and Solver Configuration

The latent SDE implementation leverages torchsde's core integration functions:

```mermaid
graph LR
    subgraph "User Configuration"
        adjoint_flag["--adjoint<br/>Command Line Flag"]
        method_choice["--method<br/>(euler, milstein, srk)"]
        adaptive_flag["--adaptive<br/>Adaptive Stepping"]
    end
    
    subgraph "Integration Function Selection"
        sdeint_fn["sdeint_fn<br/>Function Pointer"]
        torchsde_sdeint["torchsde.sdeint"]
        torchsde_sdeint_adjoint["torchsde.sdeint_adjoint"]
    end
    
    subgraph "SDE Solver"
        solver_selection["Solver_Selection<br/>methods.select()"]
        brownian_motion["BrownianInterval<br/>With levy_area_approximation"]
    end
    
    adjoint_flag --> sdeint_fn
    sdeint_fn --> torchsde_sdeint
    sdeint_fn --> torchsde_sdeint_adjoint
    
    method_choice --> solver_selection
    method_choice --> brownian_motion
    
    torchsde_sdeint --> solver_selection
    torchsde_sdeint_adjoint --> solver_selection
    
    style sdeint_fn fill:#e6f3ff
```

**Memory Efficiency**: When using `sdeint_adjoint`, the `adjoint_params` must include context tensors that aren't part of the standard SDE parameters but are used in the drift computation.

Sources: [examples/latent_sde.py:415](), [examples/latent_sde_lorenz.py:182-187]()

### Brownian Motion Configuration

For SRK methods requiring Levy area approximation:

```python
bm = torchsde.BrownianInterval(
    t0=ts_vis[0], t1=ts_vis[-1],
    size=(vis_batch_size, 1),
    device=device,
    levy_area_approximation='space-time'
)
```

This configuration enables higher-order strong convergence methods while maintaining computational efficiency.

Sources: [examples/latent_sde.py:240-246](), [examples/latent_sde_lorenz.py:305-306]()

---

# Page: Neural SDEs as GANs

# Neural SDEs as GANs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [README.md](README.md)
- [examples/latent_sde.py](examples/latent_sde.py)
- [examples/latent_sde_lorenz.py](examples/latent_sde_lorenz.py)
- [examples/sde_gan.py](examples/sde_gan.py)
- [setup.py](setup.py)
- [torchsde/_core/adjoint.py](torchsde/_core/adjoint.py)
- [torchsde/_core/sdeint.py](torchsde/_core/sdeint.py)

</details>



## Purpose and Scope

This document covers the implementation of Neural Stochastic Differential Equations (SDEs) as Generative Adversarial Networks (GANs) in torchsde. The approach treats SDEs as generators in a GAN framework, where the SDE generates continuous-time trajectories that are evaluated by a neural Controlled Differential Equation (CDE) discriminator.

For general SDE integration and solving, see [3.2](#3.2). For latent SDE modeling with variational inference, see [5.1](#5.1).

## Core Concept

Neural SDEs as GANs represent a novel approach to generative modeling where:
- The **generator** is a parameterized SDE that produces continuous-time trajectories
- The **discriminator** is a neural CDE that distinguishes between real and generated time series
- Training follows standard GAN adversarial dynamics with specialized techniques for SDE stability

This approach enables generation of realistic time series data while maintaining the mathematical rigor of stochastic differential equations.

Sources: [README.md:72-77](), [examples/sde_gan.py:15-31]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Generator SDE System"
        InitNoise[Initial_Noise] --> Initial["MLP _initial"]
        Initial --> X0["x0: Hidden State"]
        X0 --> GeneratorFunc["GeneratorFunc"]
        GeneratorFunc --> |"f_and_g(t, x)"| SDE_Solve["torchsde.sdeint_adjoint"]
        SDE_Solve --> XS["xs: SDE Trajectory"]
        XS --> Readout["Linear _readout"]
        Readout --> YS["ys: Generated Data"]
    end
    
    subgraph "Discriminator CDE System"
        YS --> LinInterp["torchcde.linear_interpolation_coeffs"]
        RealData["Real Data"] --> LinInterp
        LinInterp --> YS_Coeffs["ys_coeffs"]
        YS_Coeffs --> DiscrimFunc["DiscriminatorFunc"]
        DiscrimFunc --> |"forward(t, h)"| CDE_Solve["torchcde.cdeint"]
        CDE_Solve --> Score["Discriminator Score"]
    end
    
    subgraph "Training Loop"
        Score --> GANLoss["GAN Loss"]
        GANLoss --> GenOpt["Generator Optimizer"]
        GANLoss --> DiscOpt["Discriminator Optimizer"]
        GenOpt --> GeneratorFunc
        DiscOpt --> DiscrimFunc
    end
    
    style GeneratorFunc fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DiscrimFunc fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SDE_Solve fill:#e1f5fe,stroke:#0277bd,stroke-width:2px
    style CDE_Solve fill:#fff3e0,stroke:#f57c00,stroke-width:2px
```

Sources: [examples/sde_gan.py:77-188](), [examples/sde_gan.py:334-441]()

## Generator Implementation

The generator consists of three main components implemented as `torch.nn.Module` classes:

### GeneratorFunc Class

The core SDE dynamics are defined in `GeneratorFunc`:

| Attribute | Value | Purpose |
|-----------|--------|---------|
| `sde_type` | `'stratonovich'` | SDE interpretation type |
| `noise_type` | `'general'` | Supports full noise matrix |
| `_drift` | `MLP` | Parameterizes drift function |
| `_diffusion` | `MLP` | Parameterizes diffusion function |

The `f_and_g` method combines drift and diffusion computation:
- Input: `(t, x)` where `t` is time scalar, `x` has shape `(batch_size, hidden_size)`
- Output: drift `f(t,x)` and diffusion matrix `g(t,x)` with shape `(batch_size, hidden_size, noise_size)`

### Generator Class

The complete generator wraps `GeneratorFunc` with initialization and readout layers:

```mermaid
graph LR
    InitNoise["Initial Noise<br/>(batch_size, initial_noise_size)"] --> InitMLP["_initial MLP"]
    InitMLP --> X0["x0<br/>(batch_size, hidden_size)"]
    X0 --> SDE["SDE Integration<br/>sdeint_adjoint"]
    SDE --> XS["xs<br/>(batch_size, t_size, hidden_size)"]
    XS --> ReadoutLinear["_readout Linear"]
    ReadoutLinear --> YS["ys<br/>(batch_size, t_size, data_size)"]
    YS --> TimeAugment["Add Time Channel"]
    TimeAugment --> Coeffs["Linear Interpolation Coeffs"]
```

Key implementation details:
- Uses `torchsde.sdeint_adjoint` with `method='reversible_heun'` for memory efficiency
- Applies `adjoint_method='adjoint_reversible_heun'` for gradient computation
- Time augmentation creates `(batch_size, t_size, 1 + data_size)` tensor for discriminator

Sources: [examples/sde_gan.py:77-139]()

## Discriminator Implementation

The discriminator uses a neural CDE architecture to process time series data:

### DiscriminatorFunc Class

Implements the CDE dynamics:
- Takes `(t, h)` where `h` has shape `(batch_size, hidden_size)` 
- Returns tensor of shape `(batch_size, hidden_size, 1 + data_size)`
- Uses `MLP` with `tanh=True` for stability

### Discriminator Class

Complete discriminator processing pipeline:

| Component | Type | Purpose |
|-----------|------|---------|
| `_initial` | `MLP` | Maps initial data to hidden state |
| `_func` | `DiscriminatorFunc` | CDE dynamics |
| `_readout` | `Linear` | Produces final score |

The forward pass:
1. Creates `torchcde.LinearInterpolation` from input coefficients
2. Initializes hidden state `h0` from initial data point
3. Solves CDE using `torchcde.cdeint` with `method='reversible_heun'`
4. Applies readout to final hidden state

Sources: [examples/sde_gan.py:149-188]()

## Training Process

```mermaid
graph TD
    subgraph "Data Generation"
        RealSDE["OrnsteinUhlenbeckSDE"] --> RealTrajectories["Real Trajectories"]
        RealTrajectories --> Normalize["Normalize Data"]
        Normalize --> AddTime["Add Time Channel"]
        AddTime --> RealCoeffs["Real ys_coeffs"]
    end
    
    subgraph "Training Step"
        RealCoeffs --> RealScore["discriminator(real_samples)"]
        Generator --> |"generator(ts, batch_size)"| GenCoeffs["Generated ys_coeffs"]
        GenCoeffs --> GenScore["discriminator(generated_samples)"]
        GenScore --> Loss["loss = gen_score - real_score"]
        RealScore --> Loss
    end
    
    subgraph "Optimization"
        Loss --> BackProp["loss.backward()"]
        BackProp --> FlipGenGrad["Flip Generator Gradients"]
        FlipGenGrad --> GenOptStep["generator_optimiser.step()"]
        BackProp --> DiscOptStep["discriminator_optimiser.step()"]
    end
    
    subgraph "Regularization"
        DiscOptStep --> ClipWeights["Clip Discriminator Weights"]
        GenOptStep --> SWA["Stochastic Weight Averaging"]
        ClipWeights --> SWA
    end
```

### Key Training Techniques

The implementation employs several techniques for stable GAN training:

1. **Stochastic Weight Averaging**: Uses `torch.optim.swa_utils.AveragedModel` after `swa_step_start` steps
2. **Weight Clipping**: Constrains discriminator Lipschitz constant by clipping `Linear` layer weights
3. **Adadelta Optimizer**: Found more effective than SGD or Adam for SDE-GANs
4. **Weight Decay**: Reduces oscillations in GAN training
5. **Architecture Constraints**: Final `tanh` nonlinearities prevent model divergence

Sources: [examples/sde_gan.py:334-441]()

## Data Generation

The example uses synthetic data from a time-dependent Ornstein-Uhlenbeck process:

### OrnsteinUhlenbeckSDE Class

```python
class OrnsteinUhlenbeckSDE(torch.nn.Module):
    sde_type = 'ito'
    noise_type = 'scalar'
    
    def f(self, t, y):  # Drift
        return self.mu * t - self.theta * y
    
    def g(self, t, y):  # Diffusion  
        return self.sigma * (2 * t / t_size)
```

Data preprocessing steps:
1. Generate trajectories using `torchsde.sdeint`
2. Add irregular sampling by setting random points to `NaN`
3. Normalize with respect to initial condition statistics
4. Augment with time channel for discriminator input

Sources: [examples/sde_gan.py:193-251]()

## Key Technical Features

### Memory Efficiency
- Uses `sdeint_adjoint` with `reversible_heun` method for O(1) memory scaling
- Adjoint method enables backpropagation through SDE without storing intermediate states

### Numerical Stability
- `LipSwish` activation functions constrain Lipschitz constants
- Final `tanh` nonlinearities in vector fields prevent explosion
- Careful weight initialization based on data statistics

### Data Handling
- Supports irregular time series through `NaN` masking
- Linear interpolation coefficients enable efficient CDE evaluation
- Time augmentation treats time as additional data channel

### Solver Configuration
| Parameter | Value | Purpose |
|-----------|-------|---------|
| `method` | `'reversible_heun'` | High-order SDE solver |
| `adjoint_method` | `'adjoint_reversible_heun'` | Memory-efficient gradients |
| `dt` | `1.0` | Integration step size |
| `backend` | `'torchsde'` | CDE solver backend |

Sources: [examples/sde_gan.py:126-130](), [examples/sde_gan.py:183-186]()

## Usage Example

The complete training script can be executed with:

```bash
pip install fire
pip install git+https://github.com/patrick-kidger/torchcde.git
python -m examples.sde_gan
```

Key hyperparameters for the toy example:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `initial_noise_size` | 5 | Dimensions of initial noise |
| `noise_size` | 3 | Brownian motion dimensions |
| `hidden_size` | 16 | SDE and CDE hidden dimensions |
| `generator_lr` | 2e-4 | Generator learning rate |
| `discriminator_lr` | 1e-3 | Discriminator learning rate |
| `steps` | 10000 | Training iterations |
| `swa_step_start` | 5000 | When to start weight averaging |

The trained model generates realistic time series that match the distributional properties of the original Ornstein-Uhlenbeck data.

Sources: [examples/sde_gan.py:334-356]()

---

# Page: Continuous Diffusion Models

# Continuous Diffusion Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [examples/cont_ddpm.py](examples/cont_ddpm.py)
- [tests/__init__.py](tests/__init__.py)
- [torchsde/_core/adjoint.py](torchsde/_core/adjoint.py)
- [torchsde/_core/methods/log_ode.py](torchsde/_core/methods/log_ode.py)
- [torchsde/_core/methods/reversible_heun.py](torchsde/_core/methods/reversible_heun.py)
- [torchsde/_core/sdeint.py](torchsde/_core/sdeint.py)

</details>



This page covers the implementation of continuous-time diffusion models using score matching and reverse SDEs. These models provide a continuous-time formulation of denoising diffusion probabilistic models (DDPMs) that can be trained and sampled using the torchsde library's SDE integration capabilities.

For discrete diffusion model implementations, see [Neural SDEs as GANs](#5.2). For basic SDE concepts and mathematical foundations, see [Stochastic Differential Equations](#2.1).

## Mathematical Foundation

Continuous diffusion models are based on a forward SDE that gradually adds noise to data, and a reverse SDE that can generate samples by denoising. The forward process is defined by a variance-preserving SDE:

```
dy = -0.5 * β(t) * y dt + √β(t) dW
```

Where `β(t)` is a time-dependent noise schedule. The reverse process involves learning the score function (gradient of log-density) and using it to define a reverse SDE for sampling.

## System Architecture

The continuous diffusion model implementation consists of several key components that work together:

**Continuous Diffusion Model Architecture**
```mermaid
graph TB
    subgraph "Forward Process"
        SM["ScoreMatchingSDE"] --> SF["f()"]
        SM --> SG["g()"] 
        SM --> AS["analytical_sample()"]
        SM --> ASC["analytical_score()"]
    end
    
    subgraph "Reverse Process"  
        RDW["ReverseDiffeqWrapper"] --> RF["f()"]
        RDW --> RG["g()"]
        RDW --> OS["ode_sample()"]
        RDW --> SS["sde_sample()"]
    end
    
    subgraph "Training"
        SM --> LOSS["score_matching_loss"]
        DENOISER["UNet Denoiser"] --> SM
    end
    
    subgraph "Integration"
        SDEINT["torchsde.sdeint"] --> RF
        SDEINT --> RG
        ODEINT["torchdiffeq.odeint"] --> RDW
    end
    
    LOSS --> OPTIMIZER["Adam Optimizer"]
    OS --> SAMPLES["ODE Samples"]
    SS --> SAMPLES2["SDE Samples"] 
```

Sources: [examples/cont_ddpm.py:69-230]()

## Forward Diffusion Process

The `ScoreMatchingSDE` class implements the forward diffusion process with analytical solutions for training efficiency:

**Forward Process Components**
```mermaid
graph LR
    subgraph "ScoreMatchingSDE Class"
        INIT["__init__()"] --> BETA["_beta()"]
        INIT --> IINT["_indefinite_int()"]
        
        BETA --> F["f(t,y)"]
        BETA --> G["g(t,y)"]
        
        IINT --> AM["analytical_mean()"]
        IINT --> AV["analytical_var()"]
        
        AM --> ASAMP["analytical_sample()"]
        AV --> ASAMP
        
        AM --> ASCOR["analytical_score()"]  
        AV --> ASCOR
        
        DENOISER["denoiser network"] --> SCORE["score(t,y)"]
    end
```

| Method | Purpose | Mathematical Form |
|--------|---------|-------------------|
| `f(t, y)` | Drift coefficient | `-0.5 * β(t) * y` |
| `g(t, y)` | Diffusion coefficient | `√β(t)` |
| `analytical_mean(t, x_t0)` | Exact mean at time t | `x_t0 * exp(-0.5 ∫β(s)ds)` |
| `analytical_var(t, x_t0)` | Exact variance at time t | `1 - exp(-∫β(s)ds)` |

Sources: [examples/cont_ddpm.py:77-137]()

## Reverse Process and Sampling

The `ReverseDiffeqWrapper` class implements both ODE and SDE-based sampling by defining the reverse dynamics:

**Reverse Process Implementation**
```mermaid
graph TB
    subgraph "ReverseDiffeqWrapper"
        FORWARD_METHOD["forward(t,y)"] --> ODE_DYNAMICS["ODE Dynamics"]
        F_METHOD["f(t,y)"] --> SDE_DRIFT["SDE Drift"]  
        G_METHOD["g(t,y)"] --> SDE_DIFFUSION["SDE Diffusion"]
        
        ODE_DYNAMICS --> ODE_SAMPLE["ode_sample()"]
        SDE_DRIFT --> SDE_SAMPLE["sde_sample()"]
        SDE_DIFFUSION --> SDE_SAMPLE
        
        ODE_SAMPLE --> TORCHDIFFEQ["torchdiffeq.odeint"]
        SDE_SAMPLE --> TORCHSDE["torchsde.sdeint"]
        
        SDE_SAMPLE --> TWEEDIE["tweedie_correction()"]
    end
    
    subgraph "Sampling Methods"
        TORCHDIFFEQ --> ODE_RESULT["ODE Samples"]
        TORCHSDE --> SDE_RESULT["SDE Samples"] 
        TWEEDIE --> CORRECTED["Corrected Samples"]
    end
```

The reverse SDE formulations are:

| Sampling Method | Drift | Diffusion | Implementation |
|----------------|-------|-----------|---------------|
| ODE | `-(f(-t,y) - 0.5*g(-t,y)²*score(-t,y))` | 0 | [examples/cont_ddpm.py:173-174]() |
| SDE | `-(f(-t,y) - g(-t,y)²*score(-t,y))` | `-g(-t,y)` | [examples/cont_ddpm.py:177-185]() |

Sources: [examples/cont_ddpm.py:158-230]()

## Training via Score Matching

The training process uses a score matching objective that doesn't require explicit density computation:

**Training Loop Architecture**
```mermaid
graph LR
    subgraph "Training Process"
        DATA["Training Data x_t0"] --> PREPROCESS["preprocess()"]
        PREPROCESS --> SAMPLE_T["Sample t ~ Uniform"]
        
        SAMPLE_T --> ANALYTICAL_SAMPLE["analytical_sample(t, x_t0)"]
        ANALYTICAL_SAMPLE --> PRED_SCORE["score_network(t, x_t)"]
        
        ANALYTICAL_SAMPLE --> TRUE_SCORE["analytical_score(t, x_t, x_t0)"]
        
        PRED_SCORE --> LOSS["weighted_mse_loss"]
        TRUE_SCORE --> LOSS
        
        LOSS --> BACKWARD["backward()"]
        BACKWARD --> OPTIMIZER["optimizer.step()"]
    end
```

The score matching loss is computed as:
```
L = λ(t) * ||score_network(t, x_t) - analytical_score(t, x_t, x_t0)||²
```

Where `λ(t)` is a time-dependent weighting function and `analytical_score` provides the ground truth score.

Sources: [examples/cont_ddpm.py:138-155]()

## Numerical Methods and Considerations

Continuous diffusion models benefit from high-accuracy numerical methods available in torchsde:

**Recommended Methods for Diffusion Models**

| SDE Type | Method | Use Case | File Reference |
|----------|--------|----------|---------------|
| Stratonovich | `reversible_heun` | Memory-efficient training | [torchsde/_core/methods/reversible_heun.py:48-74]() |
| Stratonovich | `log_ode_midpoint` | High-accuracy sampling | [torchsde/_core/methods/log_ode.py:25-56]() |
| General | `sdeint_adjoint` | Gradient computation | [torchsde/_core/adjoint.py:130-278]() |

Key considerations:

- **Reversible Heun**: Provides exact gradients through algebraic reversibility, crucial for stable training
- **Log-ODE methods**: Use Lévy area approximations for improved accuracy in sampling
- **Adjoint methods**: Enable memory-efficient gradient computation for long sequences

Sources: [torchsde/_core/methods/reversible_heun.py:16-38](), [torchsde/_core/methods/log_ode.py:15-18]()

## Usage Example

Here's how to implement and train a continuous diffusion model:

**Basic Usage Pattern**
```mermaid
graph TB
    subgraph "Model Setup"
        UNET["UNet Denoiser"] --> FORWARD["ScoreMatchingSDE"]
        FORWARD --> REVERSE["ReverseDiffeqWrapper"]
    end
    
    subgraph "Training"
        FORWARD --> LOSS_COMP["Loss Computation"]
        LOSS_COMP --> OPTIMIZER["Adam Optimizer"]
    end
    
    subgraph "Sampling"
        REVERSE --> ODE_SAMPLING["ODE Sampling"]
        REVERSE --> SDE_SAMPLING["SDE Sampling"]
        
        ODE_SAMPLING --> DETERMINISTIC["Deterministic Samples"]
        SDE_SAMPLING --> STOCHASTIC["Stochastic Samples"]
    end
```

The complete implementation follows this pattern:

1. **Model Definition**: Create denoiser network and wrap with `ScoreMatchingSDE`
2. **Training Loop**: Sample timesteps, compute score matching loss, optimize
3. **Sampling**: Use `ReverseDiffeqWrapper` with either ODE or SDE integration
4. **Postprocessing**: Apply inverse data transformations and optional Tweedie correction

The `examples/cont_ddpm.py` demonstrates training on MNIST with both logit transformation preprocessing and temperature-controlled sampling.

Sources: [examples/cont_ddpm.py:279-342]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DOCUMENTATION.md](DOCUMENTATION.md)
- [benchmarks/brownian.py](benchmarks/brownian.py)
- [torchsde/__init__.py](torchsde/__init__.py)
- [torchsde/_brownian/__init__.py](torchsde/_brownian/__init__.py)
- [torchsde/_core/adaptive_stepping.py](torchsde/_core/adaptive_stepping.py)

</details>



This page provides complete reference documentation for all public classes, functions, and methods in the torchsde library. It covers the core integration functions, SDE base classes, Brownian motion implementations, and available numerical solvers.

For usage examples and tutorials, see [User Guide](#3). For mathematical background on the concepts, see [Core Concepts](#2). For advanced features like adjoint methods, see [Advanced Features](#4).

## Public API Overview

The torchsde library exposes its functionality through a clean public interface defined in [torchsde/__init__.py:15-19](). The API is organized into four main categories:

```mermaid
graph TB
    subgraph "Core Integration Functions"
        SDEINT["sdeint()"]
        SDEINT_ADJ["sdeint_adjoint()"]
    end
    
    subgraph "SDE Base Classes"
        BASESDE["BaseSDE"]
        SDEITO["SDEIto"] 
        SDESTRAT["SDEStratonovich"]
    end
    
    subgraph "Brownian Motion Classes"
        BASEBROWNIAN["BaseBrownian"]
        BROWNIANINTERVAL["BrownianInterval"]
        BROWNIANPATH["BrownianPath"]
        BROWNIANTREE["BrownianTree"]
        REVERSEBROWNIAN["ReverseBrownian"]
    end
    
    subgraph "Utility Functions"
        BROWNIAN_LIKE["brownian_interval_like()"]
    end
    
    SDEINT --> BASESDE
    SDEINT --> BROWNIANINTERVAL
    SDEINT_ADJ --> BASESDE  
    SDEINT_ADJ --> BROWNIANINTERVAL
    
    SDEITO --> BASESDE
    SDESTRAT --> BASESDE
    
    BROWNIANPATH --> BASEBROWNIAN
    BROWNIANTREE --> BASEBROWNIAN
    BROWNIANINTERVAL --> BASEBROWNIAN
    REVERSEBROWNIAN --> BASEBROWNIAN
    
    style SDEINT fill:#e1f5fe,stroke:#0277bd,stroke-width:3px
    style SDEINT_ADJ fill:#e1f5fe,stroke:#0277bd,stroke-width:3px
```

**Core Integration Functions**
The primary entry points for solving SDEs, providing both standard and memory-efficient adjoint integration.

**SDE Base Classes** 
Abstract base classes that users extend to define their stochastic differential equations.

**Brownian Motion Classes**
Different implementations for generating and querying Brownian motion, optimized for various use cases.

Sources: [torchsde/__init__.py:15-19]()

## Function Signatures and Parameters

The following diagram shows the key parameters and relationships between the main API functions:

```mermaid
graph TD
    subgraph "sdeint Parameters"
        SDE_PARAM["sde: BaseSDE"]
        Y0_PARAM["y0: Tensor"]
        TS_PARAM["ts: Tensor"] 
        BM_PARAM["bm: Optional[BaseBrownian]"]
        METHOD_PARAM["method: Optional[str]"]
        DT_PARAM["dt: float = 1e-3"]
        ADAPTIVE_PARAM["adaptive: bool = False"]
        RTOL_PARAM["rtol: float = 1e-5"]
        ATOL_PARAM["atol: float = 1e-4"]
    end
    
    subgraph "sdeint_adjoint Additional Parameters"
        ADJ_METHOD["adjoint_method: Optional[str]"]
        ADJ_ADAPTIVE["adjoint_adaptive: Optional[bool]"]
        ADJ_RTOL["adjoint_rtol: Optional[float]"]
        ADJ_ATOL["adjoint_atol: Optional[float]"]
        ADJ_PARAMS["adjoint_params: Optional[Sequence]"]
    end
    
    subgraph "BrownianInterval Parameters"
        T0_PARAM["t0: Union[float, Tensor]"]
        T1_PARAM["t1: Union[float, Tensor]"]
        SIZE_PARAM["size: Tuple[int, ...]"]
        DTYPE_PARAM["dtype: Optional[torch.dtype]"]
        DEVICE_PARAM["device: Optional[Device]"]
        ENTROPY_PARAM["entropy: Optional[int]"]
        LEVY_AREA["levy_area_approximation: str"]
    end
    
    subgraph "BaseSDE Required Methods"
        F_METHOD["f(t, y) -> Tensor"]
        G_METHOD["g(t, y) -> Tensor"] 
        SDE_TYPE["sde_type: str"]
        NOISE_TYPE["noise_type: str"]
    end
    
    SDE_PARAM --> F_METHOD
    SDE_PARAM --> G_METHOD
    SDE_PARAM --> SDE_TYPE
    SDE_PARAM --> NOISE_TYPE
    
    BM_PARAM --> T0_PARAM
    BM_PARAM --> T1_PARAM
    BM_PARAM --> SIZE_PARAM
```

Sources: [DOCUMENTATION.md:43-55](), [DOCUMENTATION.md:183-203]()

## Parameter Reference Tables

### Core Integration Functions

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sde` | `BaseSDE` | Required | SDE object with `f`, `g`, `sde_type`, `noise_type` |
| `y0` | `Tensor` | Required | Initial state of shape `(batch_size, state_size)` |
| `ts` | `Tensor` | Required | Time points of shape `(t_size,)` |
| `bm` | `BaseBrownian` | `None` | Brownian motion object for controlling randomness |
| `method` | `str` | Auto-selected | Numerical solver method name |
| `dt` | `float` | `1e-3` | Step size (constant or initial for adaptive) |
| `adaptive` | `bool` | `False` | Enable adaptive time-stepping |
| `rtol` | `float` | `1e-5` | Relative tolerance for adaptive stepping |
| `atol` | `float` | `1e-4` | Absolute tolerance for adaptive stepping |
| `dt_min` | `float` | `1e-5` | Minimum step size for adaptive stepping |
| `names` | `dict` | `{}` | Alternate method names (e.g., `{"drift": "foo"}`) |
| `logqp` | `bool` | `False` | Calculate KL divergence estimate |
| `extra` | `bool` | `False` | Return additional solver state variables |

### Adjoint-Specific Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `adjoint_method` | `str` | Same as `method` | Solver for backward pass |
| `adjoint_adaptive` | `bool` | Same as `adaptive` | Adaptive stepping for backward pass |
| `adjoint_rtol` | `float` | Same as `rtol` | Relative tolerance for backward pass |
| `adjoint_atol` | `float` | Same as `atol` | Absolute tolerance for backward pass |
| `adjoint_params` | `Sequence` | `sde.parameters()` | Parameters to compute gradients for |

Sources: [DOCUMENTATION.md:43-55](), [DOCUMENTATION.md:105-109]()

### BrownianInterval Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `t0` | `float` or `Tensor` | Required | Initial time |
| `t1` | `float` or `Tensor` | Required | Terminal time |
| `size` | `Tuple[int, ...]` | Required | Shape of Brownian samples |
| `dtype` | `torch.dtype` | PyTorch default | Data type of samples |
| `device` | `str` or `torch.device` | CPU | Device for computation |
| `entropy` | `int` | `None` | Random seed for reproducibility |
| `levy_area_approximation` | `str` | `"none"` | Type of Lévy area approximation |
| `dt` | `float` or `Tensor` | Estimated | Expected average solver step size |
| `tol` | `float` or `Tensor` | `0.0` | Brownian motion resolution tolerance |
| `pool_size` | `int` | Default | Size of entropy pool |
| `cache_size` | `int` | Default | Cache size (`None` for unlimited) |
| `halfway_tree` | `bool` | `False` | Use dyadic tree structure |
| `W` | `Tensor` | Generated | Brownian increment over `[t0, t1]` |
| `H` | `Tensor` | Generated | Space-time Lévy area over `[t0, t1]` |

Sources: [DOCUMENTATION.md:183-203]()

## SDE Types and Noise Types

The library supports different SDE interpretations and noise structures through enumerated types:

### SDE Types

| Type | Description | Solver Compatibility |
|------|-------------|---------------------|
| `"ito"` | Itô interpretation | `euler`, `milstein`, `srk` |
| `"stratonovich"` | Stratonovich interpretation | `euler_heun`, `heun`, `midpoint`, `milstein`, `reversible_heun` |

### Noise Types

| Type | Diffusion Shape | Brownian Dimension | Use Case |
|------|----------------|-------------------|----------|
| `"scalar"` | `(batch_size, state_size, 1)` | 1D | Single noise source |
| `"diagonal"` | `(batch_size, state_size)` | `state_size`-D | Independent noise per state |
| `"additive"` | `(batch_size, state_size, brownian_size)` | `brownian_size`-D | State-independent noise |
| `"general"` | `(batch_size, state_size, brownian_size)` | `brownian_size`-D | Full generality |

Sources: [DOCUMENTATION.md:35-41](), [DOCUMENTATION.md:69-85]()

## Available Numerical Methods

```mermaid
graph TB
    subgraph "Itô Solvers"
        EULER["euler"]
        MILSTEIN["milstein"] 
        SRK["srk"]
    end
    
    subgraph "Stratonovich Solvers"
        EULER_HEUN["euler_heun"]
        HEUN["heun"]
        MIDPOINT["midpoint"]
        MILSTEIN_STRAT["milstein"]
        REV_HEUN["reversible_heun"]
        ADJ_REV_HEUN["adjoint_reversible_heun"]
    end
    
    subgraph "Noise Type Restrictions"
        GENERAL_OK["scalar, diagonal, additive, general"]
        NO_GENERAL["scalar, diagonal, additive only"]
    end
    
    EULER --> GENERAL_OK
    EULER_HEUN --> GENERAL_OK
    HEUN --> GENERAL_OK
    MIDPOINT --> GENERAL_OK
    REV_HEUN --> GENERAL_OK
    ADJ_REV_HEUN --> GENERAL_OK
    
    MILSTEIN --> NO_GENERAL
    SRK --> NO_GENERAL
    MILSTEIN_STRAT --> NO_GENERAL
    
    style EULER fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    style REV_HEUN fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
    style SRK fill:#fff3e0,stroke:#f57c00,stroke-width:2px
```

### Method Selection Guidelines

| Scenario | Recommended Method | Rationale |
|----------|-------------------|-----------|
| Itô SDE, accuracy priority | `srk` | Highest order method |
| Itô SDE, speed priority | `euler` | Minimal computational cost |
| Stratonovich SDE, training without adjoint | `reversible_heun` | Good speed/accuracy balance |
| Stratonovich SDE, training with adjoint | `reversible_heun` + `adjoint_reversible_heun` | Minimal numerical error |
| General noise, high accuracy needed | `heun` or `midpoint` | Only high-order methods supporting general noise |

Sources: [DOCUMENTATION.md:69-97]()

## Return Value Specifications  

### Standard Integration Returns

```python
# sdeint returns
ys: Tensor  # Shape: (t_size, batch_size, state_size)

# With logqp=True
ys: Tensor, logqp: Tensor  # logqp shape: (t_size-1, batch_size)

# With extra=True  
ys: Tensor, extra_state: Tensor  # extra_state shape depends on solver
```

### Adjoint Integration Returns

```python
# sdeint_adjoint returns (same as sdeint)
ys: Tensor  # Shape: (t_size, batch_size, state_size)
# Gradients computed via backward pass through adjoint SDE
```

Sources: [DOCUMENTATION.md:33](), [DOCUMENTATION.md:123-143]()

---

# Page: Core Functions

# Core Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DOCUMENTATION.md](DOCUMENTATION.md)
- [torchsde/_core/adjoint.py](torchsde/_core/adjoint.py)
- [torchsde/_core/sdeint.py](torchsde/_core/sdeint.py)

</details>



This page documents the primary integration functions that form the core API of torchsde: `sdeint` and `sdeint_adjoint`. These functions provide the main interface for numerically solving stochastic differential equations (SDEs) with PyTorch tensors.

For information about SDE base classes and problem definition, see [SDE Base Classes](#6.2). For details about numerical solver implementations, see [Numerical Solvers](#6.4). For Brownian motion generation, see [Brownian Motion API](#6.3).

## Function Overview

The torchsde library exposes two primary integration functions that handle the numerical solution of SDEs:

```mermaid
graph TD
    subgraph "Public API"
        SDEINT["sdeint()"]
        SDEINT_ADJ["sdeint_adjoint()"]
    end
    
    subgraph "Core Implementation"
        SDEINT_CORE["_core/sdeint.py<br/>sdeint()"]
        ADJOINT_CORE["_core/adjoint.py<br/>sdeint_adjoint()"]
        ADJOINT_METHOD["_core/adjoint.py<br/>_SdeintAdjointMethod"]
    end
    
    subgraph "Internal Functions"
        CHECK_CONTRACT["check_contract()"]
        PARSE_RETURN["parse_return()"]
        SELECT_ADJOINT["_select_default_adjoint_method()"]
    end
    
    SDEINT --> SDEINT_CORE
    SDEINT_ADJ --> ADJOINT_CORE
    ADJOINT_CORE --> ADJOINT_METHOD
    
    SDEINT_CORE --> CHECK_CONTRACT
    ADJOINT_CORE --> CHECK_CONTRACT
    SDEINT_CORE --> PARSE_RETURN
    ADJOINT_CORE --> PARSE_RETURN
    ADJOINT_CORE --> SELECT_ADJOINT
    
    CHECK_CONTRACT --> |"Validates"| SDE_WRAPPER["base_sde.ForwardSDE<br/>base_sde.RenameMethodsSDE<br/>base_sde.SDELogqp"]
    
    style SDEINT fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style SDEINT_ADJ fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

Sources: [torchsde/_core/sdeint.py:27-301](), [torchsde/_core/adjoint.py:130-297]()

## sdeint Function

The `sdeint` function performs forward numerical integration of SDEs using automatic differentiation through the solver operations.

### Function Signature

```python
def sdeint(sde,
           y0: Tensor,
           ts: Vector,
           bm: Optional[BaseBrownian] = None,
           method: Optional[str] = None,
           dt: Scalar = 1e-3,
           adaptive: bool = False,
           rtol: Scalar = 1e-5,
           atol: Scalar = 1e-4,
           dt_min: Scalar = 1e-5,
           options: Optional[Dict[str, Any]] = None,
           names: Optional[Dict[str, str]] = None,
           logqp: bool = False,
           extra: bool = False,
           extra_solver_state: Optional[Tensors] = None,
           **unused_kwargs) -> TensorOrTensors
```

### Integration Workflow

```mermaid
graph TD
    INPUT["User Inputs<br/>sde, y0, ts, bm, method, ..."]
    
    CONTRACT["check_contract()<br/>line 93"]
    CONTRACT_STEPS["Contract Validation<br/>• SDE type/noise validation<br/>• Tensor shape checking<br/>• Method name wrapping<br/>• Brownian motion setup"]
    
    SOLVER_SELECT["methods.select()<br/>line 97"]
    SOLVER_INIT["Solver Initialization<br/>line 98-107"]
    
    INTEGRATION["solver.integrate()<br/>line 110"]
    
    PARSE["parse_return()<br/>line 112"]
    OUTPUT["Return ys, logqp, extra"]
    
    INPUT --> CONTRACT
    CONTRACT --> CONTRACT_STEPS
    CONTRACT_STEPS --> SOLVER_SELECT
    SOLVER_SELECT --> SOLVER_INIT
    SOLVER_INIT --> INTEGRATION
    INTEGRATION --> PARSE
    PARSE --> OUTPUT
    
    style CONTRACT fill:#fff3e0,stroke:#e65100,stroke-width:2px
    style INTEGRATION fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
```

Sources: [torchsde/_core/sdeint.py:27-112](), [torchsde/_core/sdeint.py:115-281]()

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `sde` | `torch.nn.Module` | SDE object with `f()` and `g()` methods, `sde_type` and `noise_type` attributes |
| `y0` | `Tensor` | Initial state of shape `(batch_size, state_size)` |
| `ts` | `Vector` | Time points for evaluation in non-descending order |
| `bm` | `BaseBrownian` | Brownian motion object (defaults to `BrownianInterval`) |
| `method` | `str` | Numerical integration method (auto-selected if None) |
| `dt` | `Scalar` | Step size for integration |
| `adaptive` | `bool` | Enable adaptive time-stepping |
| `logqp` | `bool` | Return KL divergence estimate |
| `extra` | `bool` | Return extra solver state |

Sources: [torchsde/_core/sdeint.py:27-42](), [torchsde/_core/sdeint.py:45-89]()

## sdeint_adjoint Function

The `sdeint_adjoint` function implements memory-efficient gradient computation using the adjoint sensitivity method, which solves a backward SDE to compute gradients instead of storing intermediate states.

### Function Architecture

```mermaid
graph TD
    subgraph "Forward Pass"
        FWD_INPUT["sdeint_adjoint() call<br/>line 130"]
        FWD_CONTRACT["Contract validation<br/>line 233"]
        FWD_SOLVER["Forward solver setup<br/>line 259-269"]
        FWD_APPLY["_SdeintAdjointMethod.apply()<br/>line 273-276"]
    end
    
    subgraph "_SdeintAdjointMethod"
        FORWARD_METHOD["forward() method<br/>line 32-62"]
        BACKWARD_METHOD["backward() method<br/>line 65-127"]
    end
    
    subgraph "Backward Pass (Gradient Computation)"
        ADJOINT_SDE["AdjointSDE creation<br/>line 80"]
        REVERSE_BM["ReverseBrownian<br/>line 81"]
        ADJOINT_SOLVER["Adjoint solver setup<br/>line 83-93"]
        BACKWARD_INTEGRATION["Backward time integration<br/>line 97-120"]
    end
    
    FWD_INPUT --> FWD_CONTRACT
    FWD_CONTRACT --> FWD_SOLVER
    FWD_SOLVER --> FWD_APPLY
    FWD_APPLY --> FORWARD_METHOD
    
    FORWARD_METHOD -.-> |"During backward pass"| BACKWARD_METHOD
    BACKWARD_METHOD --> ADJOINT_SDE
    BACKWARD_METHOD --> REVERSE_BM
    BACKWARD_METHOD --> ADJOINT_SOLVER
    BACKWARD_METHOD --> BACKWARD_INTEGRATION
    
    style FORWARD_METHOD fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style BACKWARD_METHOD fill:#ffebee,stroke:#c62828,stroke-width:2px
```

Sources: [torchsde/_core/adjoint.py:29-127](), [torchsde/_core/adjoint.py:130-278]()

### Adjoint Method Parameters

The `sdeint_adjoint` function accepts all parameters from `sdeint` plus additional adjoint-specific parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `adjoint_method` | `str` | Numerical method for backward pass |
| `adjoint_adaptive` | `bool` | Adaptive stepping for adjoint solve |
| `adjoint_rtol` | `Scalar` | Relative tolerance for adjoint |
| `adjoint_atol` | `Scalar` | Absolute tolerance for adjoint |
| `adjoint_options` | `Dict` | Options for adjoint solver |
| `adjoint_params` | `Sequence` | Parameters to compute gradients for |

Sources: [torchsde/_core/adjoint.py:130-151](), [torchsde/_core/adjoint.py:170-201]()

## Contract Validation

Both core functions use `check_contract()` to validate inputs and prepare the SDE for integration.

### Validation Process

```mermaid
graph TD
    INPUT_VALIDATION["Input Validation<br/>• SDE attributes check<br/>• Tensor shape validation<br/>• Time vector verification"]
    
    SDE_WRAPPING["SDE Wrapping<br/>• RenameMethodsSDE (if names provided)<br/>• SDELogqp (if logqp=True)<br/>• ForwardSDE wrapper"]
    
    METHOD_SELECTION["Method Selection<br/>• Auto-select based on sde_type<br/>• Auto-select based on noise_type<br/>• Validate method compatibility"]
    
    BM_SETUP["Brownian Motion Setup<br/>• Create BrownianInterval if None<br/>• Set levy_area_approximation<br/>• Validate dimensions"]
    
    SHAPE_CHECKING["Shape Consistency<br/>• Batch size matching<br/>• State size matching<br/>• Noise size matching"]
    
    INPUT_VALIDATION --> SDE_WRAPPING
    SDE_WRAPPING --> METHOD_SELECTION
    METHOD_SELECTION --> BM_SETUP
    BM_SETUP --> SHAPE_CHECKING
    
    style INPUT_VALIDATION fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    style SDE_WRAPPING fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
```

Sources: [torchsde/_core/sdeint.py:115-281]()

### SDE Method Requirements

The contract validation verifies that the SDE object implements required methods based on the solver needs:

| Method | Purpose | Required For |
|--------|---------|--------------|
| `f(t, y)` | Drift function | All solvers |
| `g(t, y)` | Diffusion function | All solvers |
| `f_and_g(t, y)` | Combined evaluation | Optional optimization |
| `g_prod(t, y, v)` | Diffusion-vector product | Optional optimization |
| `f_and_g_prod(t, y, v)` | Combined with product | Optional optimization |

Sources: [torchsde/_core/sdeint.py:199-243]()

## Return Value Processing

The `parse_return()` function handles the formatting of integration results based on user options.

### Return Value Structure

```mermaid
graph TD
    INTEGRATION_RESULT["Integration Result<br/>ys, extra_solver_state"]
    
    LOGQP_CHECK{"logqp flag?"}
    EXTRA_CHECK{"extra flag?"}
    
    LOGQP_SPLIT["Split logqp from ys<br/>line 286-290"]
    LOGQP_INCREMENTS["Compute log_ratio_increments<br/>line 287-290"]
    
    BASIC_RETURN["Return ys only"]
    YS_EXTRA["Return ys, extra_solver_state"]
    YS_LOGQP["Return ys, log_ratio_increments"]
    FULL_RETURN["Return ys, log_ratio_increments, extra_solver_state"]
    
    INTEGRATION_RESULT --> LOGQP_CHECK
    LOGQP_CHECK -->|Yes| LOGQP_SPLIT
    LOGQP_CHECK -->|No| EXTRA_CHECK
    
    LOGQP_SPLIT --> LOGQP_INCREMENTS
    LOGQP_INCREMENTS --> EXTRA_CHECK
    
    EXTRA_CHECK -->|No, No logqp| BASIC_RETURN
    EXTRA_CHECK -->|Yes, No logqp| YS_EXTRA
    EXTRA_CHECK -->|No, Yes logqp| YS_LOGQP
    EXTRA_CHECK -->|Yes, Yes logqp| FULL_RETURN
    
    style LOGQP_SPLIT fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    style FULL_RETURN fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
```

Sources: [torchsde/_core/sdeint.py:284-301]()

## Default Method Selection

For `sdeint_adjoint`, the `_select_default_adjoint_method()` function automatically chooses appropriate adjoint methods based on the forward SDE properties.

### Adjoint Method Selection Logic

| Forward Method | SDE Type | Noise Type | Default Adjoint Method |
|----------------|----------|------------|----------------------|
| `reversible_heun` | Any | Any | `adjoint_reversible_heun` |
| Any | `ito` | `diagonal` | `milstein` |
| Any | `ito` | `additive`/`scalar`/`general` | `euler` |
| Any | `stratonovich` | Any | `midpoint` |

Sources: [torchsde/_core/adjoint.py:281-296]()

---

# Page: SDE Base Classes

# SDE Base Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diagnostics/stratonovich_scalar.py](diagnostics/stratonovich_scalar.py)
- [tests/problems.py](tests/problems.py)
- [tests/test_sdeint.py](tests/test_sdeint.py)
- [torchsde/_core/base_sde.py](torchsde/_core/base_sde.py)
- [torchsde/_core/methods/heun.py](torchsde/_core/methods/heun.py)

</details>



This document covers the abstract base classes and wrapper classes that form the foundation of the SDE system in torchsde. These classes provide the interface contracts, type validation, and performance optimizations that enable efficient SDE integration.

For information about using these base classes to define custom SDEs, see [Defining SDEs](#3.1). For details about the integration functions that work with these classes, see [Core Functions](#6.1).

## Overview

The SDE base class system provides a hierarchical structure for defining stochastic differential equations with proper type validation, method dispatch optimization, and compatibility layers. The system consists of core abstract base classes that define the SDE interface and several wrapper classes that provide enhanced functionality and backwards compatibility.

## Class Hierarchy

The SDE base classes form a clear inheritance hierarchy designed for both user-facing SDE definitions and internal optimization:

```mermaid
graph TB
    subgraph "Core Base Classes"
        BaseSDE["BaseSDE<br/>abc.ABC, nn.Module"]
        SDEIto["SDEIto<br/>Ito interpretation"]
        SDEStratonovich["SDEStratonovich<br/>Stratonovich interpretation"]
    end
    
    subgraph "Wrapper Classes"
        ForwardSDE["ForwardSDE<br/>Optimized method dispatch"]
        RenameMethodsSDE["RenameMethodsSDE<br/>Method renaming"]
        SDELogqp["SDELogqp<br/>Log-density computation"]
    end
    
    subgraph "User SDE Classes"
        UserSDE["User-defined SDEs<br/>ExDiagonal, NeuralGeneral, etc."]
    end
    
    BaseSDE --> SDEIto
    BaseSDE --> SDEStratonovich
    BaseSDE --> ForwardSDE
    BaseSDE --> RenameMethodsSDE
    BaseSDE --> SDELogqp
    
    SDEIto --> UserSDE
    SDEStratonovich --> UserSDE
    
    UserSDE -.-> ForwardSDE
    UserSDE -.-> RenameMethodsSDE
    ForwardSDE -.-> SDELogqp
```

Sources: [torchsde/_core/base_sde.py:25-237](), [tests/problems.py:39-441]()

## Core Base Classes

### BaseSDE

The `BaseSDE` class serves as the foundational abstract base class for all SDE definitions. It inherits from both `abc.ABC` and `nn.Module` to provide abstract method contracts and PyTorch module functionality.

| Attribute | Type | Purpose |
|-----------|------|---------|
| `noise_type` | str | Defines noise structure (scalar, diagonal, additive, general) |
| `sde_type` | str | Specifies interpretation (ito, stratonovich) |

The constructor validates that both `noise_type` and `sde_type` are from the allowed sets defined in `settings.NOISE_TYPES` and `settings.SDE_TYPES`.

```mermaid
graph LR
    Constructor["BaseSDE.__init__<br/>(noise_type, sde_type)"]
    Validation["Validation<br/>against NOISE_TYPES<br/>and SDE_TYPES"]
    Properties["Set attributes<br/>self.noise_type<br/>self.sde_type"]
    
    Constructor --> Validation
    Validation --> Properties
```

Sources: [torchsde/_core/base_sde.py:25-40](), [torchsde/settings.py]()

### SDEIto and SDEStratonovich

These convenience classes provide pre-configured base classes for the two main SDE interpretations:

- `SDEIto`: Sets `sde_type=SDE_TYPES.ito`
- `SDEStratonovich`: Sets `sde_type=SDE_TYPES.stratonovich`

Both require only a `noise_type` parameter during initialization, making them simpler to use than `BaseSDE` directly.

Sources: [torchsde/_core/base_sde.py:227-236](), [tests/problems.py:258-354]()

## Wrapper Classes

### ForwardSDE

The `ForwardSDE` wrapper provides critical performance optimizations through intelligent method dispatch. It analyzes the wrapped SDE at initialization time and pre-selects optimal implementations for different operations based on the SDE's `noise_type`.

```mermaid
graph TD
    subgraph "Initialization Analysis"
        SDE["Input SDE"]
        Analysis["Analyze available methods<br/>f, g, f_and_g, g_prod, etc."]
        Dispatch["Register optimal<br/>method implementations"]
    end
    
    subgraph "Method Dispatch Table"
        F_AND_G_PROD["f_and_g_prod<br/>• f_and_g_prod (direct)<br/>• f_and_g_prod_default1<br/>• f_and_g_prod_default2"]
        PROD["prod<br/>• prod_diagonal<br/>• prod_default"]
        G_PROD_AND_GDG["g_prod_and_gdg_prod<br/>• diagonal variant<br/>• additive variant<br/>• general variant"]
        DG_GA_JVP["dg_ga_jvp_column_sum<br/>• v1 (memory efficient)<br/>• v2 (faster)"]
    end
    
    SDE --> Analysis
    Analysis --> Dispatch
    Dispatch --> F_AND_G_PROD
    Dispatch --> PROD
    Dispatch --> G_PROD_AND_GDG
    Dispatch --> DG_GA_JVP
```

The dispatch system eliminates runtime conditionals by making method selection a one-time initialization cost. Different `noise_type` values trigger different optimization paths:

| Noise Type | Optimizations |
|------------|---------------|
| `diagonal` | Element-wise multiplication for `prod`, specialized gradient computations |
| `additive` | Zero gradients for certain operations, simplified computations |
| `general` | Full matrix operations, choice between memory/speed tradeoffs |

Sources: [torchsde/_core/base_sde.py:42-211]()

### RenameMethodsSDE

This wrapper enables method name customization for SDE classes, allowing users to use different naming conventions while maintaining compatibility with the solver interface.

```mermaid
graph LR
    subgraph "Method Mapping"
        DEFAULT["Default Names<br/>f, g, h<br/>g_prod, f_and_g<br/>f_and_g_prod"]
        CUSTOM["Custom Names<br/>drift, diffusion<br/>prior_drift, etc."]
        WRAPPER["RenameMethodsSDE<br/>getattr mapping"]
    end
    
    CUSTOM --> WRAPPER
    WRAPPER --> DEFAULT
```

Common use cases include renaming `f` to `drift` or `forward`, making the code more readable for domain-specific applications.

Sources: [torchsde/_core/base_sde.py:212-225](), [tests/test_sdeint.py:51-68]()

### SDELogqp

The `SDELogqp` wrapper augments an SDE with log-density computation capabilities, essential for variational inference applications. It extends the state space to include an additional dimension tracking the log-density of the SDE path.

The wrapper implements specialized versions of `f` and `g` methods for different noise types:

```mermaid
graph TD
    subgraph "SDELogqp State Augmentation"
        ORIGINAL["Original SDE<br/>y ∈ R^d"]
        AUGMENTED["Augmented SDE<br/>[y, logqp] ∈ R^(d+1)"]
        LOGQP_TERM["Log-density term<br/>0.5 * ||u||²"]
    end
    
    subgraph "Method Variants"
        DIAGONAL["diagonal noise<br/>f_diagonal, g_diagonal"]
        GENERAL["general noise<br/>f_general, g_general"]
    end
    
    ORIGINAL --> AUGMENTED
    AUGMENTED --> LOGQP_TERM
    LOGQP_TERM --> DIAGONAL
    LOGQP_TERM --> GENERAL
```

The log-density computation uses the formula involving the score function `u = g⁻¹(f - h)`, where `h` represents the prior drift.

Sources: [torchsde/_core/base_sde.py:240-307](), [tests/test_sdeint.py:61-68]()

## Method Interface Specification

The SDE base classes define a standard interface that solvers expect. User-defined SDE classes should implement these methods:

| Method | Signature | Purpose |
|--------|-----------|---------|
| `f(t, y)` | `(Tensor, Tensor) -> Tensor` | Drift function |
| `g(t, y)` | `(Tensor, Tensor) -> Tensor` | Diffusion function |
| `h(t, y)` | `(Tensor, Tensor) -> Tensor` | Prior drift (for logqp) |

Optional optimized methods that can provide performance benefits:

| Method | Signature | Purpose |
|--------|-----------|---------|
| `f_and_g(t, y)` | `(Tensor, Tensor) -> (Tensor, Tensor)` | Combined drift/diffusion |
| `g_prod(t, y, v)` | `(Tensor, Tensor, Tensor) -> Tensor` | Diffusion-vector product |
| `f_and_g_prod(t, y, v)` | `(Tensor, Tensor, Tensor) -> (Tensor, Tensor)` | Combined with product |

Sources: [torchsde/_core/base_sde.py:78-121](), [tests/problems.py:364-441]()

## Integration with Solver System

The base classes integrate seamlessly with the solver infrastructure through the `ForwardSDE` wrapper, which the integration functions use internally:

```mermaid
graph LR
    subgraph "User Code"
        USER_SDE["User SDE Class<br/>extends SDEIto"]
        SDEINT["sdeint(sde, y0, ts)"]
    end
    
    subgraph "Internal Processing"
        FORWARD_SDE["ForwardSDE wrapper<br/>optimization layer"]
        SOLVER["Numerical Solver<br/>euler, milstein, etc."]
        BROWNIAN["Brownian Motion<br/>BrownianInterval"]
    end
    
    USER_SDE --> SDEINT
    SDEINT --> FORWARD_SDE
    FORWARD_SDE --> SOLVER
    SOLVER --> BROWNIAN
```

This architecture ensures that user-defined SDEs automatically benefit from performance optimizations without requiring changes to the solver implementations.

Sources: [torchsde/_core/sdeint.py](), [torchsde/_core/base_sde.py:42-211]()

---

# Page: Brownian Motion API

# Brownian Motion API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [tests/test_brownian_interval.py](tests/test_brownian_interval.py)
- [tests/test_brownian_path.py](tests/test_brownian_path.py)
- [tests/test_brownian_tree.py](tests/test_brownian_tree.py)
- [torchsde/_brownian/brownian_interval.py](torchsde/_brownian/brownian_interval.py)
- [torchsde/_core/methods/srk.py](torchsde/_core/methods/srk.py)

</details>



This document provides complete reference documentation for torchsde's Brownian motion classes: `BrownianInterval`, `BrownianPath`, and `BrownianTree`. These classes generate samples from Brownian motion (Wiener processes) with different optimization strategies and use cases.

For information about using Brownian motion in SDE integration, see [Integration Functions](#3.2). For the mathematical foundations of Brownian motion, see [Brownian Motion](#2.3).

## Overview

The torchsde library provides three distinct Brownian motion implementations, each optimized for different access patterns:

| Class | Primary Use Case | Key Features |
|-------|------------------|--------------|
| `BrownianInterval` | Interval-based queries with caching | Binary tree structure, Lévy area approximation, adaptive dependency tree |
| `BrownianPath` | Linear interpolation between endpoints | Simple interpolation, minimal memory usage |
| `BrownianTree` | Fixed binary tree structure | Deterministic tree structure, endpoint conditioning |

### Class Hierarchy

```mermaid
graph TB
    subgraph "Brownian Motion Classes"
        BaseBrownian["brownian_base.BaseBrownian<br/>Abstract Base Class"]
        
        BrownianInterval["BrownianInterval<br/>Interval-based sampling<br/>with binary tree caching"]
        
        BrownianPath["BrownianPath<br/>Linear interpolation<br/>between fixed endpoints"]
        
        BrownianTree["BrownianTree<br/>Binary tree structure<br/>with endpoint conditioning"]
    end
    
    subgraph "Internal Components"
        IntervalClass["_Interval<br/>Binary tree node<br/>increment computation"]
        
        LevyApprox["Lévy Area Approximations<br/>davie, foster, space-time"]
        
        CacheSystem["_LRUDict / _EmptyDict<br/>Caching strategies"]
    end
    
    BaseBrownian --> BrownianInterval
    BaseBrownian --> BrownianPath
    BaseBrownian --> BrownianTree
    
    BrownianInterval --> IntervalClass
    BrownianInterval --> LevyApprox
    BrownianInterval --> CacheSystem
```

Sources: [torchsde/_brownian/brownian_interval.py:353](), [tests/test_brownian_interval.py:29](), [tests/test_brownian_path.py:29](), [tests/test_brownian_tree.py:29]()

## BrownianInterval

`BrownianInterval` is the primary Brownian motion class, optimized for efficient interval-based queries using a binary tree data structure with LRU caching.

### Constructor

```python
BrownianInterval(
    t0: Optional[Scalar] = 0.,
    t1: Optional[Scalar] = 1.,
    size: Optional[Tuple[int, ...]] = None,
    dtype: Optional[torch.dtype] = None,
    device: Optional[Union[str, torch.device]] = None,
    entropy: Optional[int] = None,
    dt: Optional[Scalar] = None,
    tol: Scalar = 0.,
    pool_size: int = 8,
    cache_size: Optional[int] = 45,
    halfway_tree: bool = False,
    levy_area_approximation: str = "none",
    W: Optional[Tensor] = None,
    H: Optional[Tensor] = None
)
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `t0` | `Scalar` | Initial time (default: 0.0) |
| `t1` | `Scalar` | Terminal time (default: 1.0) |
| `size` | `Tuple[int, ...]` | Shape of each Brownian sample |
| `dtype` | `torch.dtype` | Data type (defaults to PyTorch default) |
| `device` | `str` or `torch.device` | Device placement |
| `entropy` | `int` | Random seed (None for random entropy) |
| `dt` | `Scalar` | Expected average step size for optimization |
| `tol` | `Scalar` | Tolerance for Brownian motion resolution |
| `pool_size` | `int` | Size of entropy pool for randomness quality |
| `cache_size` | `int` | LRU cache size (None for infinite cache) |
| `halfway_tree` | `bool` | Use deterministic dyadic tree structure |
| `levy_area_approximation` | `str` | Lévy area computation method |
| `W` | `Tensor` | Pre-specified increment over [t0, t1] |
| `H` | `Tensor` | Pre-specified space-time Lévy area |

### Lévy Area Approximations

| Value | Description |
|-------|-------------|
| `"none"` | No Lévy area computation |
| `"space-time"` | Space-time Lévy area only |
| `"davie"` | Davie's approximation to full Lévy area |
| `"foster"` | Foster's correction to Davie's approximation |

### Call Interface

```python
def __call__(self, ta, tb=None, return_U=False, return_A=False)
```

**Returns:**
- If `return_U=False, return_A=False`: `W` (Brownian increment)
- If `return_U=True, return_A=False`: `(W, U)` where `U` is integrated Brownian motion
- If `return_U=False, return_A=True`: `(W, A)` where `A` is Lévy area
- If `return_U=True, return_A=True`: `(W, U, A)`

### Binary Tree Architecture

```mermaid
graph TD
    subgraph "BrownianInterval Internal Structure"
        TopLevel["Root Interval [t0, t1]<br/>_start, _end, _w_h"]
        
        Cache["_LRUDict Cache<br/>Recent query results<br/>cache_size entries"]
        
        LeftChild["Left Child<br/>[t0, midway]<br/>_left_child"]
        RightChild["Right Child<br/>[midway, t1]<br/>_right_child"]
        
        Computation["_increment_and_levy_area()<br/>Recursive computation<br/>using parent values"]
        
        Seeds["Splittable PRNG<br/>_W_seed, _H_seed<br/>_left_a_seed, _right_a_seed"]
    end
    
    subgraph "Query Process"
        Query["bm(ta, tb)"]
        Locate["_loc(ta, tb)<br/>Find covering intervals"]
        Aggregate["Sum increments<br/>from multiple intervals"]
    end
    
    TopLevel --> Cache
    TopLevel --> LeftChild
    TopLevel --> RightChild
    
    LeftChild --> Computation
    RightChild --> Computation
    Computation --> Seeds
    
    Query --> Locate
    Locate --> Aggregate
    
    Cache -.-> Computation
```

Sources: [torchsde/_brownian/brownian_interval.py:394-457](), [torchsde/_brownian/brownian_interval.py:589-687](), [torchsde/_brownian/brownian_interval.py:129-351]()

## BrownianPath

`BrownianPath` provides simple linear interpolation between fixed Brownian motion endpoints.

### Constructor and Usage

Based on test patterns, `BrownianPath` supports:

```python
# Basic construction
bm = torchsde.BrownianPath(t0=t0, w0=w0)

# Point evaluation  
sample = bm(t)  # Returns interpolated value at time t
```

### Key Characteristics

- **Linear Interpolation**: Values between endpoints computed via linear interpolation
- **Fixed Endpoints**: Requires specification of initial values `w0`
- **Memory Efficient**: Minimal storage compared to `BrownianInterval`
- **Deterministic**: Same seed produces identical results

Sources: [tests/test_brownian_path.py:43-48](), [tests/test_brownian_path.py:56-58]()

## BrownianTree

`BrownianTree` implements a fixed binary tree structure with endpoint conditioning.

### Constructor and Usage

```python
# Construction with endpoint conditioning
bm = torchsde.BrownianTree(
    t0=t0, t1=t1, 
    w0=w0,           # Initial values
    w1=w1,           # Terminal values (optional)
    entropy=entropy,
    pool_size=pool_size,
    tol=tolerance
)

# Point evaluation
sample = bm(t)   # Returns value at time t
```

### Key Features

- **Endpoint Conditioning**: Can specify both initial (`w0`) and terminal (`w1`) values
- **Binary Tree Structure**: Fixed tree structure for consistent sampling
- **High Precision**: Supports very low tolerance values (e.g., `tol=1e-14`)
- **Brownian Bridge**: When both endpoints specified, implements Brownian bridge

Sources: [tests/test_brownian_tree.py:43-48](), [tests/test_brownian_tree.py:88-91]()

## Usage Patterns

### Performance Optimization

```mermaid
graph LR
    subgraph "Access Pattern Optimization"
        IntervalQueries["Frequent Interval Queries<br/>[ta, tb] access patterns"]
        PointQueries["Point Evaluations<br/>Single time point access"]
        ConditionedPaths["Endpoint Conditioned<br/>Fixed w0, w1 values"]
    end
    
    subgraph "Recommended Classes"
        UseInterval["BrownianInterval<br/>Binary tree + caching<br/>Optimal for intervals"]
        UsePath["BrownianPath<br/>Linear interpolation<br/>Simple and fast"]
        UseTree["BrownianTree<br/>Fixed tree structure<br/>High precision conditioning"]
    end
    
    IntervalQueries --> UseInterval
    PointQueries --> UsePath
    ConditionedPaths --> UseTree
```

### Cache Configuration

For `BrownianInterval`, cache settings affect performance:

| `cache_size` | Memory Usage | Performance | Use Case |
|--------------|--------------|-------------|----------|
| `0` | Minimal | Slowest | Memory-constrained |
| `45` (default) | Moderate | Good | General use |
| `None` | High | Fastest | Performance-critical |

### Tolerance and Tree Structure

- `tol=0.0`: Full floating-point precision
- `tol>0`: Quantized precision, useful with `halfway_tree=True`
- `halfway_tree=True`: Deterministic structure, slower but reproducible

Sources: [torchsde/_brownian/brownian_interval.py:517-522](), [torchsde/_brownian/brownian_interval.py:477-485](), [tests/test_brownian_interval.py:304-308]()

## Properties and Methods

### BrownianInterval Properties

All properties are read-only:

```python
bm.shape        # Tensor shape
bm.dtype        # Data type  
bm.device       # Device placement
bm.entropy      # Random seed used
bm.dt           # Expected step size
bm.tol          # Resolution tolerance
bm.cache_size   # Cache configuration
```

### Debugging Methods

```python
# Display internal binary tree structure
bm.display_binary_tree()

# Get size information
bm.size()  # Returns shape tuple
```

Sources: [torchsde/_brownian/brownian_interval.py:744-786](), [torchsde/_brownian/brownian_interval.py:733-742]()

## Implementation Details

### Random Number Generation

`BrownianInterval` uses splittable PRNGs via NumPy's `SeedSequence`:

```python
# Entropy pool generation
generator = np.random.SeedSequence(
    entropy=self._entropy,
    spawn_key=(self._spawn_key, self._depth),
    pool_size=self._pool_size
)
```

### Dependency Tree Creation

The class automatically creates binary dependency trees to optimize both forward and backward passes:

- **Forward Pass**: O(N) complexity
- **Backward Pass**: O(N log N) with dependency tree vs O(N²) without

Sources: [torchsde/_brownian/brownian_interval.py:336-340](), [torchsde/_brownian/brownian_interval.py:564-575](), [torchsde/_brownian/brownian_interval.py:689-712]()

---

# Page: Numerical Solvers

# Numerical Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diagnostics/stratonovich_additive.py](diagnostics/stratonovich_additive.py)
- [diagnostics/stratonovich_diagonal.py](diagnostics/stratonovich_diagonal.py)
- [diagnostics/stratonovich_general.py](diagnostics/stratonovich_general.py)
- [torchsde/_core/methods/euler.py](torchsde/_core/methods/euler.py)
- [torchsde/_core/methods/euler_heun.py](torchsde/_core/methods/euler_heun.py)
- [torchsde/_core/methods/midpoint.py](torchsde/_core/methods/midpoint.py)
- [torchsde/_core/methods/milstein.py](torchsde/_core/methods/milstein.py)

</details>



This page provides API reference documentation for all numerical methods available in torchsde for solving stochastic differential equations. Each solver implements specific algorithms with different accuracy, stability, and computational characteristics.

For guidance on when to use each method, see [Numerical Methods](#3.3). For implementing custom solvers, see [Custom Solvers](#4.3).

## Available Methods

torchsde provides several classes of numerical solvers, each optimized for different SDE types and noise structures:

### Method Classification by SDE Type

```mermaid
graph TD
    Methods["BaseSDESolver"]
    
    ItoMethods["Ito SDE Methods"]
    StratMethods["Stratonovich SDE Methods"]
    
    Methods --> ItoMethods
    Methods --> StratMethods
    
    ItoMethods --> Euler["Euler"]
    ItoMethods --> MilsteinIto["MilsteinIto"]
    
    StratMethods --> Midpoint["Midpoint"]
    StratMethods --> EulerHeun["EulerHeun"] 
    StratMethods --> Heun["Heun"]
    StratMethods --> ReversibleHeun["ReversibleHeun"]
    StratMethods --> MilsteinStratonovich["MilsteinStratonovich"]
    StratMethods --> LogODE["LogODE"]
    
    Euler --> EulerProps["strong_order: 0.5-1.0<br/>weak_order: 1.0<br/>noise_types: all"]
    MilsteinIto --> MilsteinItoProps["strong_order: 1.0<br/>weak_order: 1.0<br/>noise_types: additive, diagonal, scalar"]
    
    Midpoint --> MidpointProps["strong_order: 0.5-1.0<br/>weak_order: 1.0<br/>noise_types: all"]
    EulerHeun --> EulerHeunProps["strong_order: 0.5-1.0<br/>weak_order: 1.0<br/>noise_types: all"]
```

Sources: [torchsde/_core/methods/euler.py:19-27](), [torchsde/_core/methods/milstein.py:22-26](), [torchsde/_core/methods/midpoint.py:19-27](), [torchsde/_core/methods/euler_heun.py:19-27]()

### Method Selection Matrix

| Method | SDE Type | Noise Types | Strong Order | Weak Order | Special Features |
|--------|----------|-------------|--------------|------------|------------------|
| `Euler` | Ito | All | 0.5 (general), 1.0 (additive) | 1.0 | Simple, robust |
| `MilsteinIto` | Ito | Additive, Diagonal, Scalar | 1.0 | 1.0 | Higher accuracy |
| `MilsteinStratonovich` | Stratonovich | Additive, Diagonal, Scalar | 1.0 | 1.0 | Higher accuracy |
| `Midpoint` | Stratonovich | All | 0.5 (general), 1.0 (others) | 1.0 | Good stability |
| `EulerHeun` | Stratonovich | All | 0.5 (general), 1.0 (others) | 1.0 | Predictor-corrector |
| `Heun` | Stratonovich | All | 0.5 (general), 1.0 (others) | 1.0 | Higher accuracy |
| `ReversibleHeun` | Stratonovich | All | 0.5 (general), 1.0 (others) | 1.0 | Time-reversible |
| `LogODE` | Stratonovich | All | High | High | Matrix Lie groups |

Sources: [torchsde/_core/methods/euler.py:20-26](), [torchsde/_core/methods/milstein.py:23-25](), [torchsde/_core/methods/midpoint.py:20-26](), [torchsde/_core/methods/euler_heun.py:20-26](), [diagnostics/stratonovich_diagonal.py:36-38]()

## Base Solver Interface

All numerical methods inherit from `BaseSDESolver` and implement the following interface:

### Method Properties

Each solver class defines these class attributes:

- `strong_order`: Float indicating strong convergence order
- `weak_order`: Float indicating weak convergence order  
- `sde_type`: Compatible SDE type (`SDE_TYPES.ito` or `SDE_TYPES.stratonovich`)
- `noise_types`: Tuple of supported noise types
- `levy_area_approximations`: Supported Levy area approximation methods

### Core Methods

- `__init__(sde, options=None, **kwargs)`: Initialize solver with SDE and options
- `step(t0, t1, y0, extra0)`: Perform one integration step from `t0` to `t1`

Sources: [torchsde/_core/base_solver.py]()

## Detailed Method Reference

### Euler

```python
class Euler(BaseSDESolver)
```

The Euler-Maruyama method is the simplest and most robust solver for Ito SDEs.

**Properties:**
- Strong order: 0.5 for general noise, 1.0 for additive noise
- Weak order: 1.0
- SDE type: Ito
- Supported noise types: All (additive, diagonal, scalar, general)

**Algorithm:**
The step function implements: `y1 = y0 + f*dt + g_prod`

Where `f` is the drift term, `dt` is the time step, and `g_prod` is the stochastic integral term.

Sources: [torchsde/_core/methods/euler.py:19-37]()

### Milstein Methods

```python
class MilsteinIto(BaseMilstein)
class MilsteinStratonovich(BaseMilstein) 
```

The Milstein method provides higher accuracy by including second-order terms involving derivatives of the diffusion coefficient.

**Properties:**
- Strong order: 1.0
- Weak order: 1.0
- Supported noise types: Additive, diagonal, scalar (not general)
- Special options: `grad_free` mode for derivative-free computation

**Key Features:**
- Higher accuracy than Euler for supported noise types
- Two computation modes: gradient-based and gradient-free
- Cannot be used with adjoint SDEs in gradient-free mode

**Algorithm Differences:**
- Ito version: Uses `v_term = I_k² - dt` 
- Stratonovich version: Uses `v_term = I_k²`

Sources: [torchsde/_core/methods/milstein.py:22-95]()

### Midpoint

```python
class Midpoint(BaseSDESolver)
```

The midpoint method for Stratonovich SDEs uses a predictor-corrector approach.

**Properties:**
- Strong order: 0.5 for general noise, 1.0 for others
- Weak order: 1.0
- SDE type: Stratonovich
- Supported noise types: All

**Algorithm:**
1. Compute predictor: `y_prime = y0 + 0.5*dt*f + 0.5*g_prod`
2. Evaluate at midpoint: `t_prime = t0 + 0.5*dt`
3. Compute corrector: `y1 = y0 + dt*f_prime + g_prod_prime`

Sources: [torchsde/_core/methods/midpoint.py:19-45]()

### EulerHeun

```python
class EulerHeun(BaseSDESolver)
```

A predictor-corrector method that combines Euler prediction with Heun correction.

**Properties:**
- Strong order: 0.5 for general noise, 1.0 for others
- Weak order: 1.0  
- SDE type: Stratonovich
- Supported noise types: All

**Algorithm:**
1. Euler predictor: `y_prime = y0 + g_prod`
2. Heun corrector: `y1 = y0 + dt*f + 0.5*(g_prod + g_prod_prime)`

Sources: [torchsde/_core/methods/euler_heun.py:19-42]()

## Method Selection Guidelines

### Code Entity Integration

```mermaid
graph LR
    SDE["BaseSDE/SDEIto/SDEStratonovich"] --> MethodSelection["Method Selection Logic"]
    NoiseType["sde.noise_type"] --> MethodSelection
    SDEType["sde.sde_type"] --> MethodSelection
    
    MethodSelection --> EulerChoice["NOISE_TYPES.all() → Euler"]
    MethodSelection --> MilsteinChoice["NOISE_TYPES.diagonal/scalar → Milstein"] 
    MethodSelection --> GeneralChoice["NOISE_TYPES.general → EulerHeun/Midpoint"]
    
    EulerChoice --> EulerSolver["torchsde._core.methods.euler.Euler"]
    MilsteinChoice --> MilsteinSolver["torchsde._core.methods.milstein.MilsteinIto/MilsteinStratonovich"]
    GeneralChoice --> GeneralSolvers["torchsde._core.methods.euler_heun.EulerHeun<br/>torchsde._core.methods.midpoint.Midpoint"]
    
    Options["METHOD_OPTIONS.grad_free"] --> MilsteinSolver
```

Sources: [torchsde/_core/methods/euler.py:22](), [torchsde/_core/methods/milstein.py:25](), [torchsde/settings.py]()

### Recommended Usage Patterns

**For Ito SDEs:**
- Use `Euler` for general robustness and all noise types
- Use `MilsteinIto` for higher accuracy with diagonal/scalar noise

**For Stratonovich SDEs:**
- Use `Midpoint` for good stability across all noise types
- Use `MilsteinStratonovich` for higher accuracy with restricted noise types
- Use `ReversibleHeun` for time-reversible applications
- Use `LogODE` for matrix Lie group problems

**Noise Type Considerations:**
- General noise: Limited to `Euler`, `Midpoint`, `EulerHeun`, `Heun`, `ReversibleHeun`, `LogODE`
- Diagonal/scalar noise: All methods available, `Milstein` recommended for accuracy
- Additive noise: All methods available, strong order often improved

Sources: [diagnostics/stratonovich_general.py:36-39](), [diagnostics/stratonovich_diagonal.py:36-38](), [diagnostics/stratonovich_additive.py:38-40]()

## Special Options

### Gradient-Free Milstein

The Milstein method supports a `grad_free=True` option that avoids computing derivatives of the diffusion coefficient:

```python
adjoint_options = dict(grad_free=True)
```

**Limitations:**
- Cannot be used with adjoint SDEs
- Automatically disabled for additive noise (where it provides no benefit)
- Only available for `MilsteinIto` and `MilsteinStratonovich`

Sources: [torchsde/_core/methods/milstein.py:28-42](), [torchsde/_core/methods/milstein.py:58-67]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diagnostics/ito_additive.py](diagnostics/ito_additive.py)
- [diagnostics/ito_diagonal.py](diagnostics/ito_diagonal.py)
- [diagnostics/ito_scalar.py](diagnostics/ito_scalar.py)
- [tests/utils.py](tests/utils.py)

</details>



This page covers the testing infrastructure, diagnostic tools, and development utilities that support the torchsde library. It provides guidance for developers contributing to the library and explains the comprehensive validation framework used to ensure correctness and performance of SDE solvers.

For information about using torchsde's features, see [User Guide](#3). For implementation details of specific components, see [Utilities and Internals](#7.3).

## Testing Infrastructure Overview

The torchsde library employs a multi-layered testing approach that combines automated gradient validation, convergence analysis, and performance diagnostics. The testing system is designed to verify both the mathematical correctness of SDE integration and the reliability of automatic differentiation through stochastic processes.

**Testing Architecture**
```mermaid
graph TB
    subgraph "Main Library"
        CORE["torchsde/_core/"]
        METHODS["torchsde/_core/methods/"]
        BROWNIAN["torchsde/_brownian/"]
    end
    
    subgraph "Test Framework"
        TEST_UTILS["tests/utils.py<br/>gradcheck()<br/>assert_allclose()"]
        TEST_PROBLEMS["tests/problems.py<br/>NeuralScalar<br/>NeuralDiagonal<br/>NeuralAdditive"]
        UNIT_TESTS["tests/*.py<br/>Unit Tests"]
    end
    
    subgraph "Diagnostic Tools"
        DIAG_SCALAR["diagnostics/ito_scalar.py<br/>Scalar noise diagnostics"]
        DIAG_DIAGONAL["diagnostics/ito_diagonal.py<br/>Diagonal noise diagnostics"] 
        DIAG_ADDITIVE["diagnostics/ito_additive.py<br/>Additive noise diagnostics"]
        INSPECTION["diagnostics/inspection.py<br/>inspect_samples()<br/>inspect_orders()"]
        DIAG_UTILS["diagnostics/utils.py<br/>Utility functions"]
    end
    
    subgraph "Validation Outputs"
        GRAD_CHECK["Gradient Validation<br/>vjp/jvp correctness"]
        CONVERGENCE["Convergence Analysis<br/>Strong/weak order plots"]
        PERFORMANCE["Performance Metrics<br/>Speed & accuracy"]
    end
    
    TEST_UTILS --> GRAD_CHECK
    TEST_PROBLEMS --> UNIT_TESTS
    TEST_PROBLEMS --> DIAG_SCALAR
    TEST_PROBLEMS --> DIAG_DIAGONAL
    TEST_PROBLEMS --> DIAG_ADDITIVE
    
    DIAG_SCALAR --> INSPECTION
    DIAG_DIAGONAL --> INSPECTION
    DIAG_ADDITIVE --> INSPECTION
    
    INSPECTION --> CONVERGENCE
    DIAG_UTILS --> PERFORMANCE
    
    CORE --> TEST_UTILS
    METHODS --> DIAG_SCALAR
    BROWNIAN --> DIAG_DIAGONAL
```

Sources: [diagnostics/ito_scalar.py:1-58](), [diagnostics/ito_diagonal.py:1-58](), [diagnostics/ito_additive.py:1-58](), [tests/utils.py:1-148]()

## Gradient Checking Framework

The gradient checking system in `tests/utils.py` provides comprehensive validation of automatic differentiation through SDE integration. This is critical because computing gradients through stochastic processes requires careful handling of the adjoint method and proper treatment of Brownian motion dependencies.

### Core Gradient Validation

The `gradcheck` function at [tests/utils.py:32-131]() performs finite-difference validation against PyTorch's automatic differentiation:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `eps` | Finite difference step size | 1e-6 |
| `atol` | Absolute tolerance | 1e-5 |
| `rtol` | Relative tolerance | 1e-3 |
| `grad_inputs` | Check input gradients | False |
| `grad_params` | Check parameter gradients | False |
| `gradgrad_inputs` | Check second-order input gradients | False |
| `gradgrad_params` | Check second-order parameter gradients | False |

**Gradient Checking Process**
```mermaid
graph TD
    INPUT_FUNC["Function f(inputs, modules)"]
    SCALAR_CONVERT["_make_scalar_valued_func()<br/>Convert to scalar output"]
    
    subgraph "Finite Difference"
        FD_PLUS["f(x + eps)"]
        FD_MINUS["f(x - eps)"] 
        FD_GRAD["(f(x+eps) - f(x-eps)) / (2*eps)"]
    end
    
    subgraph "Automatic Differentiation"
        AD_BACKWARD["torch.autograd.grad()"]
        AD_GRAD["Computed gradients"]
    end
    
    subgraph "Validation"
        TOLERANCE_CHECK["torch.testing.assert_allclose()<br/>rtol=1e-3, atol=1e-2"]
        RESULT["Pass/Fail"]
    end
    
    INPUT_FUNC --> SCALAR_CONVERT
    SCALAR_CONVERT --> FD_PLUS
    SCALAR_CONVERT --> FD_MINUS
    FD_PLUS --> FD_GRAD
    FD_MINUS --> FD_GRAD
    
    SCALAR_CONVERT --> AD_BACKWARD
    AD_BACKWARD --> AD_GRAD
    
    FD_GRAD --> TOLERANCE_CHECK
    AD_GRAD --> TOLERANCE_CHECK
    TOLERANCE_CHECK --> RESULT
```

Sources: [tests/utils.py:32-131](), [tests/utils.py:133-147]()

### Tolerance Configuration

The testing framework uses relaxed tolerances compared to standard numerical tests due to the stochastic nature of SDE integration. The `assert_allclose` function at [tests/utils.py:25-29]() sets default tolerances of `rtol=1e-3` and `atol=1e-2`, which account for:

- Monte Carlo sampling variance in SDE solutions
- Numerical discretization errors in SDE solvers  
- Accumulated floating-point errors in adjoint computations

## Diagnostic Tools

The diagnostic system provides comprehensive analysis of solver performance, convergence properties, and numerical accuracy. Located in the `diagnostics/` directory, these tools evaluate different aspects of SDE integration across various noise structures.

### SDE-Specific Diagnostics

The library includes specialized diagnostic scripts for different SDE noise types:

| Script | SDE Type | Noise Structure | Test Problems |
|--------|----------|-----------------|---------------|
| [diagnostics/ito_scalar.py]() | Ito scalar | 1D noise | `NeuralScalar` |
| [diagnostics/ito_diagonal.py]() | Ito diagonal | Diagonal noise | `NeuralDiagonal` |
| [diagnostics/ito_additive.py]() | Ito additive | Multi-dimensional additive | `NeuralAdditive` |

Each diagnostic script follows a common pattern:

1. **Setup**: Configure device, batch sizes, and time discretization
2. **SDE Definition**: Instantiate appropriate neural SDE test problem  
3. **Brownian Motion**: Create `BrownianInterval` with proper noise dimensions
4. **Method Comparison**: Test multiple solvers (Euler, Milstein, SRK)
5. **Analysis**: Generate sample trajectories and convergence plots

**Diagnostic Evaluation Process**
```mermaid
graph TD
    CONFIG["Configuration<br/>device, batch_size, time_grid"]
    SDE_PROBLEM["Test SDE Problem<br/>NeuralScalar/Diagonal/Additive"]
    BM_SETUP["BrownianInterval Setup<br/>levy_area_approximation"]
    
    subgraph "Method Testing"
        EULER_TEST["Euler Method<br/>options=None"]
        MILSTEIN_TEST["Milstein Method<br/>options=None"]
        GRAD_FREE_TEST["Gradient-Free Milstein<br/>options=dict(grad_free=True)"]
        SRK_TEST["SRK Method<br/>options=None"]
    end
    
    subgraph "Analysis Functions"
        INSPECT_SAMPLES["inspection.inspect_samples()<br/>Sample path visualization"]
        INSPECT_ORDERS["inspection.inspect_orders()<br/>Convergence rate analysis"]
    end
    
    subgraph "Outputs"
        SAMPLE_PLOTS["Sample Trajectory Plots<br/>diagnostics/plots/*/samples/"]
        CONVERGENCE_PLOTS["Strong Order Plots<br/>diagnostics/plots/*/convergence/"]
        PERFORMANCE_DATA["Performance Metrics<br/>Runtime & accuracy"]
    end
    
    CONFIG --> SDE_PROBLEM
    CONFIG --> BM_SETUP
    SDE_PROBLEM --> EULER_TEST
    SDE_PROBLEM --> MILSTEIN_TEST
    SDE_PROBLEM --> GRAD_FREE_TEST
    SDE_PROBLEM --> SRK_TEST
    BM_SETUP --> EULER_TEST
    BM_SETUP --> MILSTEIN_TEST
    BM_SETUP --> GRAD_FREE_TEST
    BM_SETUP --> SRK_TEST
    
    EULER_TEST --> INSPECT_SAMPLES
    MILSTEIN_TEST --> INSPECT_SAMPLES
    GRAD_FREE_TEST --> INSPECT_SAMPLES
    SRK_TEST --> INSPECT_SAMPLES
    
    EULER_TEST --> INSPECT_ORDERS
    MILSTEIN_TEST --> INSPECT_ORDERS
    GRAD_FREE_TEST --> INSPECT_ORDERS
    SRK_TEST --> INSPECT_ORDERS
    
    INSPECT_SAMPLES --> SAMPLE_PLOTS
    INSPECT_ORDERS --> CONVERGENCE_PLOTS
    INSPECT_ORDERS --> PERFORMANCE_DATA
```

Sources: [diagnostics/ito_scalar.py:26-57](), [diagnostics/ito_diagonal.py:26-57](), [diagnostics/ito_additive.py:26-57]()

### Convergence Analysis Configuration

The diagnostic scripts use systematic parameter configurations to ensure reliable convergence analysis:

- **Small batch size**: 16 trajectories for detailed sample visualization
- **Large batch size**: 16,384 trajectories for statistical convergence analysis  
- **Time discretization**: `dts = tuple(2 ** -i for i in range(1, 7))` providing step sizes from 0.5 to 1/64
- **Levy area approximation**: `LEVY_AREA_APPROXIMATIONS.space_time` for higher-order methods
- **Precision**: `torch.float64` for numerical accuracy in convergence studies

## Development Workflow

### Running Gradient Checks

The gradient checking utilities are integrated throughout the test suite. To validate gradients for a custom SDE:

```python
from tests.utils import gradcheck

def test_custom_sde_gradients():
    # Define your SDE and initial conditions
    sde = CustomSDE()
    y0 = torch.randn(batch_size, state_dim, requires_grad=True)
    ts = torch.linspace(0., 1., steps=10)
    
    # Define integration function
    def integrate_func(inputs, modules):
        y0, = inputs
        return torchsde.sdeint(modules[0], y0, ts)
    
    # Run gradient check
    gradcheck(
        integrate_func, 
        inputs=(y0,), 
        modules=(sde,),
        grad_inputs=True,
        grad_params=True
    )
```

### Running Diagnostic Analysis

Execute diagnostic scripts directly to generate convergence plots and performance analysis:

```bash
python -m diagnostics.ito_scalar     # Scalar noise diagnostics
python -m diagnostics.ito_diagonal   # Diagonal noise diagnostics  
python -m diagnostics.ito_additive   # Additive noise diagnostics
```

Each script generates plots in `diagnostics/plots/` subdirectories, organized by SDE type and analysis method.

### Integration with Test Problems

The diagnostic system relies on standardized test problems defined in `tests/problems.py`. These neural network-based SDE problems provide:

- **Consistent parameterization**: All problems use similar network architectures
- **Known mathematical properties**: Enable theoretical convergence rate validation
- **Gradient testability**: Support both forward and adjoint sensitivity analysis
- **Scalable complexity**: Configurable state and noise dimensions

Sources: [diagnostics/ito_scalar.py:19](), [diagnostics/ito_diagonal.py:19](), [diagnostics/ito_additive.py:19](), [tests/utils.py:32-131]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_adjoint.py](tests/test_adjoint.py)
- [tests/utils.py](tests/utils.py)

</details>



This document describes the comprehensive testing infrastructure used in torchsde, focusing on gradient checking procedures, validation methods, and the organization of test suites. The testing framework ensures correctness of SDE integration methods and their gradient computations, which is critical for machine learning applications.

For information about diagnostic tools and performance evaluation, see [Diagnostics and Benchmarking](#7.2). For details about the internal utility functions used throughout the library, see [Utilities and Internals](#7.3).

## Testing Infrastructure Overview

The torchsde testing framework is built around validating two critical aspects: numerical accuracy of SDE solvers and correctness of gradient computations through the adjoint method. The framework uses pytest for test organization and includes custom gradient checking utilities that extend PyTorch's built-in capabilities.

```mermaid
graph TB
    subgraph "Test Organization"
        PYTEST["pytest Framework"]
        PARAMETRIZE["@pytest.mark.parametrize<br/>Method x SDE Type x Noise Type"]
        TEST_RUNNER["Test Runner<br/>Automated CI/CD"]
    end
    
    subgraph "Core Test Files"
        TEST_ADJOINT["tests/test_adjoint.py<br/>Adjoint gradient validation"]
        TEST_UTILS["tests/utils.py<br/>Custom gradient checking"]
        TEST_PROBLEMS["tests/problems.py<br/>Reference SDE problems"]
    end
    
    subgraph "Validation Types"
        GRADIENT_CHECK["gradcheck()<br/>Finite difference validation"]
        NUMERICAL_COMPARE["Numerical Comparison<br/>sdeint vs sdeint_adjoint"]
        ANALYTICAL_COMPARE["Analytical Comparison<br/>Known solution validation"]
    end
    
    subgraph "Test Coverage"
        SDE_TYPES["SDE Types<br/>Ito, Stratonovich"]
        NOISE_TYPES["Noise Types<br/>scalar, diagonal, additive, general"]
        METHODS["Solver Methods<br/>milstein, srk, midpoint, reversible_heun"]
        ADAPTIVE["Adaptive Stepping<br/>Fixed and adaptive dt"]
    end
    
    PYTEST --> PARAMETRIZE
    PARAMETRIZE --> TEST_ADJOINT
    TEST_ADJOINT --> TEST_UTILS
    TEST_ADJOINT --> TEST_PROBLEMS
    
    TEST_UTILS --> GRADIENT_CHECK
    TEST_ADJOINT --> NUMERICAL_COMPARE
    TEST_ADJOINT --> ANALYTICAL_COMPARE
    
    GRADIENT_CHECK --> SDE_TYPES
    NUMERICAL_COMPARE --> NOISE_TYPES
    ANALYTICAL_COMPARE --> METHODS
    METHODS --> ADAPTIVE
```

Sources: [tests/test_adjoint.py:1-182](), [tests/utils.py:1-148]()

## Gradient Checking Framework

The core of torchsde's testing framework is the custom gradient checking system implemented in `utils.py`. This system extends PyTorch's built-in gradient checking to handle the specific requirements of SDE computations, including support for both input and parameter gradients.

### Custom gradcheck Function

The `gradcheck` function provides comprehensive gradient validation using finite differences:

```mermaid
graph TD
    subgraph "Gradient Checking Process"
        INPUT["func(inputs, modules)<br/>User-defined test function"]
        SCALAR["_make_scalar_valued_func()<br/>Convert to scalar output"]
        
        subgraph "Validation Types"
            GRAD_INPUTS["grad_inputs=True<br/>∇_inputs func"]
            GRADGRAD_INPUTS["gradgrad_inputs=True<br/>∇²_inputs func"]
            GRAD_PARAMS["grad_params=True<br/>∇_params func"]
            GRADGRAD_PARAMS["gradgrad_params=True<br/>∇²_params func"]
        end
        
        subgraph "Numerical Methods"
            FINITE_DIFF["Finite Difference<br/>(f(x+ε) - f(x-ε)) / 2ε"]
            AUTOGRAD["torch.autograd.grad()<br/>Automatic differentiation"]
            COMPARISON["torch.testing.assert_allclose()<br/>Tolerance-based comparison"]
        end
    end
    
    INPUT --> SCALAR
    SCALAR --> GRAD_INPUTS
    SCALAR --> GRADGRAD_INPUTS
    SCALAR --> GRAD_PARAMS
    SCALAR --> GRADGRAD_PARAMS
    
    GRAD_INPUTS --> FINITE_DIFF
    GRAD_PARAMS --> FINITE_DIFF
    FINITE_DIFF --> AUTOGRAD
    AUTOGRAD --> COMPARISON
```

Sources: [tests/utils.py:32-131]()

### Tolerance Management

The testing framework uses different tolerance levels based on the numerical characteristics of different SDE types and solvers:

| Test Type | Relative Tolerance | Absolute Tolerance | Use Case |
|-----------|-------------------|-------------------|-----------|
| Reversible Heun | 1e-6 | 1e-6 | High-precision methods |
| Standard Methods | 1e-2 | 1e-2 | General SDE solvers |
| Ito SDEs | 1e-3 | 1e-2 | Stochastic integrals |
| Stratonovich SDEs | 1e-3 | 1e-2 | Geometric SDEs |

Sources: [tests/test_adjoint.py:77-78](), [tests/test_adjoint.py:94-97](), [tests/utils.py:23-29]()

## Test Categories and Organization

The testing framework organizes tests into several categories based on what aspects of the system they validate:

### Adjoint Method Validation

The primary test suite in `test_adjoint.py` focuses on validating the correctness of gradient computations through the adjoint method:

```mermaid
graph LR
    subgraph "Test Functions"
        TEST_NUMERICAL["test_against_numerical()<br/>Compare adjoint vs finite diff"]
        TEST_SDEINT["test_against_sdeint()<br/>Compare adjoint vs forward"]
        TEST_BASIC["test_basic()<br/>Basic functionality"]
    end
    
    subgraph "Test Parameters"
        SDE_CLASSES["SDE Classes<br/>ExDiagonal, ExScalar<br/>ExAdditive, NeuralGeneral"]
        METHOD_OPTIONS["Method Options<br/>sde_type, method, options"]
        DT_TOL["Step Size & Tolerance<br/>dt, rtol, atol"]
    end
    
    subgraph "Validation Approach"
        PARAMETRIZED["@pytest.mark.parametrize<br/>Cartesian product testing"]
        SKIP_LOGIC["Skip Logic<br/>Method-noise compatibility"]
        ASSERT_CLOSE["torch.testing.assert_allclose<br/>Numerical comparison"]
    end
    
    TEST_NUMERICAL --> SDE_CLASSES
    TEST_SDEINT --> METHOD_OPTIONS
    TEST_BASIC --> DT_TOL
    
    SDE_CLASSES --> PARAMETRIZED
    METHOD_OPTIONS --> SKIP_LOGIC
    DT_TOL --> ASSERT_CLOSE
```

Sources: [tests/test_adjoint.py:41-89](), [tests/test_adjoint.py:100-155](), [tests/test_adjoint.py:157-181]()

### Method Compatibility Matrix

The testing framework includes logic to handle method-noise type compatibility:

| Noise Type | Milstein | SRK | Midpoint | Reversible Heun |
|------------|----------|-----|----------|-----------------|
| Scalar | ✓ | ✓ | ✓ | ✓ |
| Diagonal | ✓ | ✓ | ✓ | ✓ |
| Additive | ✓ | ✓ | ✓ | ✓ |
| General | ✗ | ✗ | ✓ | ✓ |

Sources: [tests/test_adjoint.py:46-48](), [tests/test_adjoint.py:105-107]()

## Validation Procedures

### Forward-Adjoint Consistency

The `test_against_sdeint` function validates that `sdeint_adjoint` produces identical results to `sdeint` while computing gradients correctly:

```mermaid
sequenceDiagram
    participant Test as "Test Function"
    participant Forward as "torchsde.sdeint"
    participant Adjoint as "torchsde.sdeint_adjoint"
    participant Validation as "Gradient Validation"
    
    Test->>Forward: sdeint(sde, y0, ts, ...)
    Forward->>Test: ys_true
    Test->>Test: ys_true.backward(grad)
    Test->>Test: Store true_grad
    
    Test->>Adjoint: sdeint_adjoint(sde, y0, ts, ...)
    Adjoint->>Test: ys_test
    Test->>Test: ys_test.backward(grad)
    Test->>Test: Store test_grad
    
    Test->>Validation: assert_allclose(ys_true, ys_test)
    Test->>Validation: assert_allclose(true_grad, test_grad)
```

Sources: [tests/test_adjoint.py:139-154]()

### Parameter Count Validation

The testing framework includes checks to ensure that the number of differentiable parameters remains consistent throughout the adjoint computation:

```python
def _count_differentiable_params(module):
    return len([p for p in module.parameters() if p.requires_grad])
```

This prevents subtle bugs where parameters might be inadvertently modified during the adjoint computation.

Sources: [tests/test_adjoint.py:169-181]()

### Brownian Motion Consistency

The framework ensures that the same Brownian motion realization is used across forward and adjoint computations by explicitly constructing `BrownianInterval` objects:

```mermaid
graph TD
    subgraph "Brownian Motion Setup"
        BM_CONFIG["BrownianInterval Configuration<br/>t0, t1, size, dtype, device"]
        LEVY_AREA["Levy Area Approximation<br/>Based on solver method"]
        BM_INSTANCE["BrownianInterval Instance<br/>Shared across tests"]
    end
    
    subgraph "Test Execution"
        FORWARD_PASS["Forward Pass<br/>sdeint(bm=bm_instance)"]
        ADJOINT_PASS["Adjoint Pass<br/>sdeint_adjoint(bm=bm_instance)"]
        COMPARISON["Gradient Comparison<br/>Using same noise realization"]
    end
    
    BM_CONFIG --> LEVY_AREA
    LEVY_AREA --> BM_INSTANCE
    BM_INSTANCE --> FORWARD_PASS
    BM_INSTANCE --> ADJOINT_PASS
    FORWARD_PASS --> COMPARISON
    ADJOINT_PASS --> COMPARISON
```

Sources: [tests/test_adjoint.py:67-70](), [tests/test_adjoint.py:127-130]()

## Running Tests

### Test Execution Commands

The testing framework supports various execution modes:

```bash
# Run all adjoint tests
pytest tests/test_adjoint.py

# Run with specific parameters
pytest tests/test_adjoint.py::test_against_numerical -v

# Run with coverage reporting
pytest tests/test_adjoint.py --cov=torchsde
```

### Device and Precision Configuration

Tests automatically detect available hardware and configure precision:

```python
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
torch.set_default_dtype(torch.float64)
```

The framework uses double precision (`torch.float64`) by default to ensure numerical stability in gradient computations.

Sources: [tests/test_adjoint.py:28-31]()

---

# Page: Diagnostics and Benchmarking

# Diagnostics and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diagnostics/ito_additive.py](diagnostics/ito_additive.py)
- [diagnostics/ito_diagonal.py](diagnostics/ito_diagonal.py)
- [diagnostics/ito_scalar.py](diagnostics/ito_scalar.py)
- [diagnostics/stratonovich_scalar.py](diagnostics/stratonovich_scalar.py)
- [tests/problems.py](tests/problems.py)
- [torchsde/_core/methods/heun.py](torchsde/_core/methods/heun.py)

</details>



This document covers the diagnostic tools and benchmarking framework provided by torchsde for evaluating solver performance, validating convergence properties, and analyzing numerical accuracy. These tools help developers verify that numerical methods are working correctly and provide insights into solver behavior across different SDE configurations.

For information about the testing framework used for continuous integration, see [Testing Framework](#7.1). For details about internal utility functions, see [Utilities and Internals](#7.3).

## Overview of Diagnostic Framework

The torchsde library includes a comprehensive diagnostics system located in the `diagnostics/` directory that provides tools for:

- **Convergence Analysis**: Verification of strong and weak convergence orders for numerical methods
- **Performance Benchmarking**: Evaluation of solver speed and memory usage across different configurations  
- **Visual Inspection**: Generation of plots and visualizations for solver behavior analysis
- **Method Comparison**: Side-by-side comparison of different numerical solvers on standardized test problems

The diagnostic framework is built around two main analysis functions: `inspect_samples` for visual analysis of solution trajectories and `inspect_orders` for convergence order verification.

```mermaid
graph TB
    subgraph "Test Problems"
        PROBLEMS["tests/problems.py<br/>Test SDE Definitions"]
        NEURAL["Neural SDE Problems<br/>NeuralDiagonal, NeuralScalar<br/>NeuralAdditive, NeuralGeneral"]
        ANALYTICAL["Analytical Problems<br/>ExDiagonal, ExScalar<br/>ExAdditive"]
        BASIC["Basic Test Cases<br/>BasicSDE1-4"]
    end
    
    subgraph "Diagnostic Scripts"
        ITO_DIAG["diagnostics/ito_diagonal.py"]
        ITO_SCALAR["diagnostics/ito_scalar.py"] 
        ITO_ADD["diagnostics/ito_additive.py"]
        STRAT_SCALAR["diagnostics/stratonovich_scalar.py"]
    end
    
    subgraph "Analysis Tools"
        INSPECTION["diagnostics/inspection.py<br/>inspect_samples()<br/>inspect_orders()"]
        UTILS["diagnostics/utils.py<br/>Utility Functions"]
        PLOTS["Plot Generation<br/>Convergence Plots<br/>Solution Trajectories"]
    end
    
    PROBLEMS --> ITO_DIAG
    PROBLEMS --> ITO_SCALAR
    PROBLEMS --> ITO_ADD
    PROBLEMS --> STRAT_SCALAR
    
    ITO_DIAG --> INSPECTION
    ITO_SCALAR --> INSPECTION
    ITO_ADD --> INSPECTION  
    STRAT_SCALAR --> INSPECTION
    
    INSPECTION --> PLOTS
    UTILS --> INSPECTION
```

Sources: [diagnostics/ito_diagonal.py:1-58](), [diagnostics/ito_scalar.py:1-58](), [diagnostics/stratonovich_scalar.py:1-58](), [diagnostics/ito_additive.py:1-58]()

## Test Problem Library

The `tests/problems.py` module provides a comprehensive collection of SDE test problems designed to validate different aspects of numerical solvers. These problems cover various noise types, SDE interpretations, and complexity levels.

### Analytical Test Problems

| Problem Class | Noise Type | Description | Reference |
|---------------|------------|-------------|-----------|
| `ExDiagonal` | Diagonal | Linear SDE with diagonal noise structure | Rackauckas & Nie (2017) |
| `ExScalar` | Scalar | Trigonometric SDE with scalar noise | Rackauckas & Nie (2017) |
| `ExAdditive` | Additive | Time-dependent additive noise problem | Rackauckas & Nie (2017) |

These analytical problems are derived from established literature and provide known convergence properties for method validation.

```mermaid
graph LR
    subgraph "Analytical Problems"
        EX_DIAG["ExDiagonal<br/>Linear drift: μ*y<br/>Diagonal diffusion: σ*y"]
        EX_SCALAR["ExScalar<br/>Trigonometric drift<br/>Scalar noise"]  
        EX_ADD["ExAdditive<br/>Time-dependent drift<br/>Additive noise"]
    end
    
    subgraph "Properties"
        DIAGONAL_NOISE["NOISE_TYPES.diagonal"]
        SCALAR_NOISE["NOISE_TYPES.scalar"]
        ADDITIVE_NOISE["NOISE_TYPES.additive"]
        
        SDE_ITO["SDE_TYPES.ito"]
        SDE_STRAT["SDE_TYPES.stratonovich"]
    end
    
    EX_DIAG --> DIAGONAL_NOISE
    EX_SCALAR --> SCALAR_NOISE
    EX_ADD --> ADDITIVE_NOISE
    
    EX_DIAG --> SDE_ITO
    EX_DIAG --> SDE_STRAT
    EX_SCALAR --> SDE_ITO
    EX_SCALAR --> SDE_STRAT
```

Sources: [tests/problems.py:39-133]()

### Neural Network Test Problems

The library includes neural network-based SDE problems that use simple neural networks to define drift and diffusion functions:

- **`NeuralDiagonal`**: Uses neural networks for both drift (`f_net`) and diffusion (`g_net`) with diagonal noise
- **`NeuralScalar`**: Neural network-based problem with scalar noise structure  
- **`NeuralAdditive`**: Additive noise problem where diffusion depends only on time
- **`NeuralGeneral`**: Most general case with neural network diffusion depending on both time and state

These problems are particularly useful for testing gradient computation and adjoint methods since they contain trainable parameters.

Sources: [tests/problems.py:135-256]()

### Basic Test Cases

The `BasicSDE1-4` classes provide simple test cases for validation scenarios with different parameter configurations:

- Different combinations of trainable and non-trainable parameters
- Edge cases for gradient computation
- Simple mathematical functions for predictable behavior

Sources: [tests/problems.py:258-330]()

## Diagnostic Script Architecture

Each diagnostic script follows a consistent pattern for systematic evaluation of numerical methods across different SDE configurations.

### Standard Diagnostic Workflow

```mermaid
graph TD
    subgraph "Setup Phase"
        DEVICE["Device Selection<br/>CUDA/CPU"]
        DTYPE["Set Default Dtype<br/>torch.float64"]
        SEED["Manual Seed<br/>Reproducibility"]
    end
    
    subgraph "Problem Configuration"
        BATCH_SIZES["Batch Size Setup<br/>small_batch_size: 16<br/>large_batch_size: 16384"]
        TIME_CONFIG["Time Configuration<br/>t0=0, t1=2, steps=10<br/>dt=1e-1"]
        DT_SEQUENCE["Step Size Sequence<br/>dts = (2^-i for i in 1..7)"]
        SDE_INIT["SDE Initialization<br/>Problem-specific parameters"]
    end
    
    subgraph "Method Testing"
        METHODS["Method Selection<br/>euler, milstein, srk, heun"]
        OPTIONS["Method Options<br/>grad_free variants"]
        BROWNIAN["Brownian Motion Setup<br/>BrownianInterval configuration"]
    end
    
    subgraph "Analysis Execution"
        SAMPLE_INSPECT["inspect_samples()<br/>Visual trajectory analysis"]
        ORDER_INSPECT["inspect_orders()<br/>Convergence order verification"]
        PLOT_GEN["Plot Generation<br/>Save to img_dir"]
    end
    
    DEVICE --> BATCH_SIZES
    DTYPE --> TIME_CONFIG
    SEED --> DT_SEQUENCE
    
    BATCH_SIZES --> METHODS
    TIME_CONFIG --> OPTIONS
    DT_SEQUENCE --> BROWNIAN
    SDE_INIT --> METHODS
    
    METHODS --> SAMPLE_INSPECT
    OPTIONS --> ORDER_INSPECT
    BROWNIAN --> PLOT_GEN
```

Sources: [diagnostics/ito_diagonal.py:26-54](), [diagnostics/ito_scalar.py:26-54]()

### Ito Diagonal Noise Diagnostics

The `ito_diagonal.py` script tests methods suitable for diagonal noise SDEs:

- **Methods tested**: `euler`, `milstein`, `milstein` (gradient-free), `srk`
- **Brownian motion**: Diagonal structure with `LEVY_AREA_APPROXIMATIONS.space_time`
- **Problem**: `NeuralDiagonal` with 5-dimensional state space

```python
# Key configuration from diagnostics/ito_diagonal.py
methods = ('euler', 'milstein', 'milstein', 'srk')
options = (None, None, dict(grad_free=True), None)
labels = ('euler', 'milstein', 'gradient-free milstein', 'srk')
```

Sources: [diagnostics/ito_diagonal.py:35-39]()

### Ito Scalar Noise Diagnostics

The `ito_scalar.py` script focuses on scalar noise problems:

- **Methods tested**: Same as diagonal case but with scalar Brownian motion
- **Brownian motion**: Single-dimensional with `size=(batch_size, 1)`
- **Problem**: `NeuralScalar` optimized for scalar noise testing

Sources: [diagnostics/ito_scalar.py:35-44]()

### Stratonovich Scalar Diagnostics

The `stratonovich_scalar.py` script tests Stratonovich-specific methods:

- **Methods tested**: `euler_heun`, `heun`, `midpoint`, `reversible_heun`, `milstein`, `milstein` (gradient-free), `log_ode`
- **Levy area**: Uses `LEVY_AREA_APPROXIMATIONS.foster` for Stratonovich calculations
- **Problem**: `NeuralScalar` with `sde_type=SDE_TYPES.stratonovich`

The expanded method list reflects the additional options available for Stratonovich SDEs, including higher-order methods like `reversible_heun` and `log_ode`.

Sources: [diagnostics/stratonovich_scalar.py:35-39]()

## Convergence Analysis

The diagnostic framework provides systematic convergence analysis through the `inspect_orders` function, which evaluates how numerical errors decrease as step size is reduced.

### Strong Order Analysis

Strong convergence analysis examines how the mean-square error between numerical and exact solutions decreases with step size. The diagnostic scripts test multiple step sizes in powers of 2:

```python
dts = tuple(2 ** -i for i in range(1, 7))  # Step sizes: 0.5, 0.25, 0.125, ...
```

### Method Comparison Framework

The diagnostics compare multiple methods simultaneously on the same problem:

```mermaid
graph LR
    subgraph "Method Variants"
        EULER["Euler<br/>Order 0.5"]
        MILSTEIN["Milstein<br/>Order 1.0"]
        MILSTEIN_GF["Milstein<br/>Gradient-Free<br/>Order 1.0"]
        SRK["SRK<br/>Order 1.0"]
        HEUN["Heun<br/>Order 1.0"]
        LOG_ODE["LogODE<br/>High Order"]
    end
    
    subgraph "Analysis Metrics"
        STRONG_ORDER["Strong Convergence<br/>Mean-Square Error"]
        WEAK_ORDER["Weak Convergence<br/>Statistical Moments"]
        COMPUTATIONAL_COST["Computational Cost<br/>Function Evaluations"]
    end
    
    EULER --> STRONG_ORDER
    MILSTEIN --> STRONG_ORDER
    MILSTEIN_GF --> STRONG_ORDER
    SRK --> STRONG_ORDER
    HEUN --> STRONG_ORDER
    LOG_ODE --> STRONG_ORDER
    
    STRONG_ORDER --> COMPUTATIONAL_COST
    WEAK_ORDER --> COMPUTATIONAL_COST
```

Sources: [diagnostics/ito_diagonal.py:34-38](), [diagnostics/stratonovich_scalar.py:36-38]()

## Performance Benchmarking

The diagnostic scripts include performance testing through batch size variation and computational cost analysis.

### Batch Size Testing

Two distinct batch sizes are used to evaluate performance characteristics:

| Batch Size | Purpose | Use Case |
|------------|---------|----------|
| 16 | Small batch | Visual inspection, detailed analysis |
| 16384 | Large batch | Performance benchmarking, statistical analysis |

The large batch size tests solver scalability and memory efficiency, while small batches enable detailed trajectory visualization.

### Function Evaluation Counting

Test problems include `nfe` (number of function evaluations) tracking:

```python
# Example from ExDiagonal class
def f_ito(self, t, y):
    self._nfe += 1
    return self.mu * y

@property  
def nfe(self):
    return self._nfe
```

This enables computational cost analysis across different methods and step sizes.

Sources: [tests/problems.py:44-72]()

## Brownian Motion Configuration

The diagnostic framework carefully configures Brownian motion generation to match the requirements of different SDE types and numerical methods.

### Levy Area Approximations

Different approximation methods are used based on SDE characteristics:

- **`LEVY_AREA_APPROXIMATIONS.space_time`**: Used for Ito SDEs, provides space-time Levy areas
- **`LEVY_AREA_APPROXIMATIONS.foster`**: Used for Stratonovich SDEs, implements Foster's method

### Noise Dimension Matching

Brownian motion dimensions are carefully matched to SDE noise structure:

```python
# Diagonal noise: BM dimension matches state dimension  
bm = BrownianInterval(size=(batch_size, d))

# Scalar noise: Single BM drives all components
bm = BrownianInterval(size=(batch_size, 1)) 

# Additive noise: BM dimension matches noise dimension m
bm = BrownianInterval(size=(batch_size, m))
```

Sources: [diagnostics/ito_diagonal.py:42-45](), [diagnostics/ito_scalar.py:42-45](), [diagnostics/stratonovich_scalar.py:42-45]()

## Visualization and Output

The diagnostic framework generates comprehensive visualizations saved to problem-specific directories:

- **`plots/ito_diagonal/`**: Results for diagonal noise Ito problems
- **`plots/ito_scalar/`**: Results for scalar noise Ito problems  
- **`plots/stratonovich_scalar/`**: Results for scalar noise Stratonovich problems
- **`plots/ito_additive/`**: Results for additive noise problems

The visualization system supports both sample trajectory inspection and convergence order analysis, providing visual validation of numerical method performance.

Sources: [diagnostics/ito_diagonal.py:39](), [diagnostics/ito_scalar.py:39](), [diagnostics/stratonovich_scalar.py:39](), [diagnostics/ito_additive.py:39]()

---

# Page: Utilities and Internals

# Utilities and Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diagnostics/utils.py](diagnostics/utils.py)
- [examples/__init__.py](examples/__init__.py)
- [torchsde/_core/misc.py](torchsde/_core/misc.py)

</details>



This page documents the internal utility functions and core infrastructure components that support the torchsde library's operation. These utilities provide foundational capabilities for tensor manipulation, gradient computation, numerical stability, and diagnostic operations that enable the main SDE integration functionality.

For information about the main integration functions that use these utilities, see [Core Functions](#6.1). For details about the testing framework that validates these utilities, see [Testing Framework](#7.1).

## Core Mathematical Utilities

The torchsde library provides several mathematical utility functions that ensure numerical stability and correctness throughout the SDE integration process.

### Gradient Computation

The library implements custom vector-Jacobian product (VJP) and Jacobian-vector product (JVP) functions that are essential for the adjoint method implementation:

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `vjp` | Vector-Jacobian product computation | Handles tensor sequences, includes PyTorch bug workarounds |
| `jvp` | Jacobian-vector product computation | Avoids repeated forward computation, supports create_graph |

Both functions include special handling for tensor sequences and workarounds for PyTorch limitations [torchsde/_core/misc.py:74]() and [torchsde/_core/misc.py:88]().

### Numerical Stability

Several functions ensure numerical robustness:

- `stable_division`: Prevents division by zero with configurable epsilon threshold [torchsde/_core/misc.py:66-68]()
- `is_nan`: Efficient NaN detection across tensors [torchsde/_core/misc.py:50-51]()
- `is_strictly_increasing`: Validates monotonic time sequences [torchsde/_core/misc.py:46-47]()

Sources: torchsde/_core/misc.py

## Tensor Manipulation Utilities

### Sequence Operations

The library provides utilities for working with sequences of tensors, which are common in SDE problems with multiple state variables:

```mermaid
graph TD
    subgraph "Tensor Sequence Operations"
        seq_add["seq_add()"]
        seq_sub["seq_sub()"]
        flatten["flatten()"]
        flat_to_shape["flat_to_shape()"]
    end
    
    subgraph "Gradient Handling"
        make_seq_requires_grad["make_seq_requires_grad()"]
        convert_none_to_zeros["convert_none_to_zeros()"]
    end
    
    subgraph "Validation"
        assert_no_grad["assert_no_grad()"]
        handle_unused_kwargs["handle_unused_kwargs()"]
    end
    
    seq_add --> |"Element-wise sum"| flatten
    seq_sub --> |"Element-wise difference"| flatten
    flatten --> |"Concatenated vector"| flat_to_shape
    flat_to_shape --> |"Restored shapes"| make_seq_requires_grad
    
    make_seq_requires_grad --> assert_no_grad
    convert_none_to_zeros --> assert_no_grad
```

### Shape Manipulation

Key functions for reshaping operations:

- `flatten`: Concatenates tensor sequences into flat vectors [torchsde/_core/misc.py:34-35]()
- `flat_to_shape`: Reconstructs shaped tensors from flat representations [torchsde/_core/misc.py:102-108]()
- `batch_mvp`: Batch matrix-vector products for efficient computation [torchsde/_core/misc.py:62-63]()

Sources: torchsde/_core/misc.py

## Integration with Core Systems

The utilities integrate with the main SDE integration pipeline as follows:

```mermaid
graph TB
    subgraph "User Input"
        sde_class["SDE Class"]
        initial_conditions["Initial Conditions"]
        time_points["Time Points"]
    end
    
    subgraph "Input Validation"
        assert_no_grad_func["assert_no_grad()"]
        is_strictly_increasing_func["is_strictly_increasing()"]
        handle_unused_kwargs_func["handle_unused_kwargs()"]
    end
    
    subgraph "Core Integration"
        sdeint_core["sdeint() / sdeint_adjoint()"]
        solver_step["Solver.step()"]
    end
    
    subgraph "Tensor Operations"
        seq_operations["seq_add() / seq_sub()"]
        flatten_ops["flatten() / flat_to_shape()"]
        batch_mvp_func["batch_mvp()"]
    end
    
    subgraph "Gradient Computation"
        vjp_func["vjp()"]
        jvp_func["jvp()"]
        make_seq_requires_grad_func["make_seq_requires_grad()"]
    end
    
    subgraph "Numerical Stability"
        stable_division_func["stable_division()"]
        is_nan_func["is_nan()"]
    end
    
    sde_class --> assert_no_grad_func
    initial_conditions --> assert_no_grad_func
    time_points --> is_strictly_increasing_func
    
    assert_no_grad_func --> sdeint_core
    is_strictly_increasing_func --> sdeint_core
    handle_unused_kwargs_func --> sdeint_core
    
    sdeint_core --> solver_step
    solver_step --> seq_operations
    solver_step --> batch_mvp_func
    solver_step --> stable_division_func
    
    seq_operations --> flatten_ops
    batch_mvp_func --> is_nan_func
    
    sdeint_core --> vjp_func
    sdeint_core --> jvp_func
    vjp_func --> make_seq_requires_grad_func
    jvp_func --> make_seq_requires_grad_func
```

Sources: torchsde/_core/misc.py

## Diagnostic and Testing Utilities

### Data Conversion and Metrics

The diagnostic utilities support testing and analysis workflows:

| Function | Purpose | Location |
|----------|---------|-----------|
| `to_numpy` | Convert PyTorch tensors to numpy arrays | [diagnostics/utils.py:27-39]() |
| `mse` | Mean squared error computation | [diagnostics/utils.py:42-44]() |
| `mae` | Mean absolute error with custom test functions | [diagnostics/utils.py:47-50]() |

### Reproducibility and Visualization

Testing infrastructure includes:

- `manual_seed`: Sets seeds across PyTorch, NumPy, and Python random generators [diagnostics/utils.py:123-127]()
- `swiss_knife_plotter`: Multi-purpose plotting function for diagnostic visualization [diagnostics/utils.py:63-121]()

### Statistical Analysis

Mathematical utilities for convergence analysis:

- `log`: Element-wise logarithm for arrays [diagnostics/utils.py:53-55]()
- `linregress_slope`: Linear regression slope computation for convergence rate analysis [diagnostics/utils.py:58-60]()

Sources: diagnostics/utils.py

## Error Handling and Validation

The utilities implement comprehensive error checking and user feedback mechanisms:

```mermaid
graph LR
    subgraph "Input Validation"
        user_input["User Input"]
        assert_no_grad_check["assert_no_grad()"]
        type_checks["Type & Shape Checks"]
    end
    
    subgraph "Runtime Validation"
        nan_detection["is_nan()"]
        monotonic_check["is_strictly_increasing()"]
        unused_args["handle_unused_kwargs()"]
    end
    
    subgraph "Error Actions"
        value_error["ValueError"]
        warning["Warning"]
        zero_substitute["Zero Substitution"]
    end
    
    user_input --> assert_no_grad_check
    user_input --> type_checks
    
    assert_no_grad_check --> |"requires_grad=True"| value_error
    nan_detection --> |"NaN detected"| warning  
    monotonic_check --> |"Non-monotonic"| value_error
    unused_args --> |"Unexpected kwargs"| warning
    
    type_checks --> zero_substitute
```

The error handling strategy prioritizes:
- **Fail-fast validation**: Critical errors like gradient requirements are caught early [torchsde/_core/misc.py:20-23]()
- **Graceful degradation**: Missing values are converted to zeros where appropriate [torchsde/_core/misc.py:38-39]()
- **User feedback**: Warnings for non-critical issues like unused arguments [torchsde/_core/misc.py:26-31]()

Sources: torchsde/_core/misc.py, diagnostics/utils.py