# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/matrix_test.yml](.github/workflows/matrix_test.yml)
- [README.md](README.md)
- [bayesianbandits/__init__.py](bayesianbandits/__init__.py)
- [docs/installation.rst](docs/installation.rst)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

The `bayesianbandits` library is a Python microframework for implementing Bayesian multi-armed bandit algorithms. It provides production-ready implementations of bandit policies, Bayesian estimators, and supporting infrastructure for contextual and adversarial bandit problems. The library is designed to integrate seamlessly with the scikit-learn ecosystem while offering specialized functionality for online learning and sequential decision-making.

This overview covers the library's architecture, core components, and integration patterns. For detailed installation instructions, see [Installation and Setup](#1.1). For information about the internal package organization, see [Package Structure](#1.2).

Sources: [bayesianbandits/__init__.py:1-23](), [README.md:6-13](), [pyproject.toml:1-14]()

## Library Architecture

The `bayesianbandits` library follows a layered architecture with three main abstraction levels: the Agent API for user interaction, core protocols for extensibility, and concrete implementations for specific use cases.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Agent API Layer"
        Agent["Agent"]
        ContextualAgent["ContextualAgent"]
        LipschitzContextualAgent["LipschitzContextualAgent"]
    end
    
    subgraph "Core Protocols"
        Arm["Arm"]
        Learner["Learner"]
        Policy["Policy"]
    end
    
    subgraph "Bayesian Estimators"
        DirichletClassifier["DirichletClassifier"]
        GammaRegressor["GammaRegressor"]
        NormalRegressor["NormalRegressor"]
        NormalInverseGammaRegressor["NormalInverseGammaRegressor"]
        BayesianGLM["BayesianGLM"]
    end
    
    subgraph "Policy Implementations"
        ThompsonSampling["ThompsonSampling"]
        UpperConfidenceBound["UpperConfidenceBound"]
        EpsilonGreedy["EpsilonGreedy"]
        EXP3A["EXP3A"]
    end
    
    subgraph "Feature Engineering"
        ArmFeaturizer["ArmFeaturizer"]
        AgentPipeline["AgentPipeline"]
        LearnerPipeline["LearnerPipeline"]
    end
    
    Agent --> Arm
    ContextualAgent --> Arm
    LipschitzContextualAgent --> Arm
    
    Arm --> Learner
    Arm --> Policy
    
    Learner --> DirichletClassifier
    Learner --> GammaRegressor
    Learner --> NormalRegressor
    Learner --> NormalInverseGammaRegressor
    Learner --> BayesianGLM
    
    Policy --> ThompsonSampling
    Policy --> UpperConfidenceBound
    Policy --> EpsilonGreedy
    Policy --> EXP3A
    
    ContextualAgent --> ArmFeaturizer
    LipschitzContextualAgent --> ArmFeaturizer
    
    Agent --> AgentPipeline
    ContextualAgent --> AgentPipeline
    LipschitzContextualAgent --> AgentPipeline
    
    DirichletClassifier --> LearnerPipeline
    GammaRegressor --> LearnerPipeline
    NormalRegressor --> LearnerPipeline
    NormalInverseGammaRegressor --> LearnerPipeline
    BayesianGLM --> LearnerPipeline
```

Sources: [bayesianbandits/__init__.py:101-143](), [README.md:14-24]()

### Core Component Relationships

```mermaid
graph LR
    subgraph "User Interaction"
        pull["agent.pull(context)"]
        update["agent.update(context, reward)"]
    end
    
    subgraph "Agent Implementation"
        Agent_pull["Agent.__call__"]
        Agent_update["Agent.update"]
    end
    
    subgraph "Policy Layer"
        Policy_call["Policy.__call__"]
        ThompsonSampling_impl["ThompsonSampling"]
        UpperConfidenceBound_impl["UpperConfidenceBound"]
        EpsilonGreedy_impl["EpsilonGreedy"]
    end
    
    subgraph "Arm Management"
        Arm_sample["Arm.sample"]
        Arm_partial_fit["Arm.partial_fit"]
    end
    
    subgraph "Bayesian Learning"
        Learner_sample["Learner.sample"]
        Learner_partial_fit["Learner.partial_fit"]
        Learner_predict["Learner.predict"]
    end
    
    pull --> Agent_pull
    update --> Agent_update
    
    Agent_pull --> Policy_call
    Agent_update --> Arm_partial_fit
    
    Policy_call --> ThompsonSampling_impl
    Policy_call --> UpperConfidenceBound_impl
    Policy_call --> EpsilonGreedy_impl
    
    ThompsonSampling_impl --> Arm_sample
    UpperConfidenceBound_impl --> Arm_sample
    EpsilonGreedy_impl --> Arm_sample
    
    Arm_sample --> Learner_sample
    Arm_partial_fit --> Learner_partial_fit
    
    Learner_sample --> Learner_predict
    Learner_partial_fit --> Learner_predict
```

Sources: [bayesianbandits/__init__.py:15-22](), [README.md:16]()

## Key Features

### Production-Ready Agent API

The library provides a stable, type-safe API designed for production environments. The main entry points are three agent classes that handle different bandit scenarios:

| Agent Type | Use Case | Key Features |
|------------|----------|--------------|
| `Agent` | Non-contextual bandits | Simple A/B testing, individual arm models |
| `ContextualAgent` | Context-dependent decisions | Per-arm contextual learning |
| `LipschitzContextualAgent` | Shared model learning | Cross-arm knowledge sharing, large action spaces |

Sources: [bayesianbandits/__init__.py:24-42](), [README.md:39-91]()

### Bayesian Estimators

The library includes conjugate prior implementations for fast, exact Bayesian inference:

- **`DirichletClassifier`**: Multinomial classification with Dirichlet priors
- **`GammaRegressor`**: Gamma-distributed rewards with conjugate priors
- **`NormalRegressor`**: Normal-distributed rewards with known variance
- **`NormalInverseGammaRegressor`**: Normal-distributed rewards with unknown variance
- **`BayesianGLM`**: Generalized linear models with Laplace approximation

Sources: [bayesianbandits/__init__.py:69-88](), [bayesianbandits/__init__.py:103-109]()

### Policy Algorithms

Multiple exploration-exploitation strategies are available:

- **`ThompsonSampling`**: Bayesian approach using posterior sampling
- **`UpperConfidenceBound`**: Optimistic approach with confidence intervals
- **`EpsilonGreedy`**: Simple random exploration strategy
- **`EXP3A`**: Adversarial bandit algorithm for non-stationary environments

Sources: [bayesianbandits/__init__.py:38-41](), [bayesianbandits/__init__.py:120](), [README.md:20-21]()

### Scikit-learn Integration

The library integrates deeply with the scikit-learn ecosystem through:

- **`AgentPipeline`**: Preprocessing at the agent level
- **`LearnerPipeline`**: Preprocessing at the individual learner level
- **Sparse matrix support**: Efficient handling of high-dimensional features
- **Standard estimator interface**: Compatible with scikit-learn transformers

Sources: [bayesianbandits/__init__.py:44-53](), [README.md:19]()

## Dependencies and Compatibility

### Core Dependencies

The library has minimal dependencies to ensure stability and performance:

| Package | Version | Purpose |
|---------|---------|---------|
| `numpy` | ≥1.23.5 | Numerical computations |
| `scipy` | ≥1.14.0 | Statistical functions and sparse matrices |
| `scikit-learn` | ≥1.4.2 | Machine learning utilities |
| `attrs` | ≥21.2.0 | Class definition utilities |
| `typing-extensions` | ≥4.8.0 | Type hints compatibility |

### Optional Dependencies

- **`scikit-sparse`**: Enables CHOLMOD sparse matrix operations for improved performance
- **Development tools**: Testing, documentation, and code quality tools

Sources: [pyproject.toml:8-14](), [pyproject.toml:36]()

### Platform Support

The library supports Python 3.10+ and is tested across multiple versions:

- Python versions: 3.10, 3.11, 3.12, 3.13
- Scikit-learn versions: 1.4.2, 1.5.2, 1.6.1, 1.7.0
- Operating systems: Linux (primary), with cross-platform compatibility

Sources: [pyproject.toml:6](), [README.md:27](), [.github/workflows/matrix_test.yml:16-48]()

## Usage Patterns

### Basic Multi-Armed Bandit

The simplest usage pattern involves creating arms with learners and a policy:

```python
from bayesianbandits import Agent, Arm, NormalRegressor, ThompsonSampling

# Create arms with individual learners
arms = [Arm(i, learner=NormalRegressor()) for i in range(3)]
agent = Agent(arms, policy=ThompsonSampling())

# Pull and update
selected_arm = agent.pull()
agent.update(reward=1.5)
```

### Contextual Bandits

For context-dependent decisions, use `ContextualAgent`:

```python
from bayesianbandits import ContextualAgent, Arm, NormalInverseGammaRegressor, UpperConfidenceBound

arms = [Arm(i, learner=NormalInverseGammaRegressor()) for i in range(4)]
agent = ContextualAgent(arms, policy=UpperConfidenceBound(alpha=0.84))

# Pull with context and update
context = np.array([[1, 0, 0, 0]])
selected_arm = agent.pull(context)
agent.update(context, reward=np.array([15.0]))
```

### Shared Learning

For scenarios with many arms sharing knowledge, use `LipschitzContextualAgent`:

```python
from bayesianbandits import LipschitzContextualAgent, ArmColumnFeaturizer, NormalRegressor

agent = LipschitzContextualAgent(
    arms=[Arm(i) for i in range(100)],
    learner=NormalRegressor(),
    arm_featurizer=ArmColumnFeaturizer(column_name='article_id'),
    policy=ThompsonSampling()
)
```

Sources: [README.md:37-91]()

## Development and Testing

The library maintains high code quality through comprehensive testing and continuous integration:

- **Test coverage**: Nearly 100% coverage with doctests and unit tests
- **Type checking**: Full type annotations with `pyright`
- **Code quality**: Automated formatting with `black` and linting with `flake8`
- **CI/CD**: Matrix testing across Python and scikit-learn versions

Sources: [pyproject.toml:44-57](), [README.md:23](), [.github/workflows/matrix_test.yml:1-71]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/matrix_test.yml](.github/workflows/matrix_test.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [README.md](README.md)
- [docs/installation.rst](docs/installation.rst)
- [pyproject.toml](pyproject.toml)

</details>



This document provides comprehensive instructions for installing and configuring the `bayesianbandits` library. It covers system requirements, basic installation, optional dependencies, and development setup. For information about the package structure and module organization, see [Package Structure](#1.2).

## System Requirements

The `bayesianbandits` library requires Python 3.10 or higher and depends on several scientific Python packages for numerical computing and machine learning.

### Python Version Support

The library is tested and supported on the following Python versions:

| Python Version | Status |
|----------------|---------|
| 3.10 | ✅ Supported |
| 3.11 | ✅ Supported |  
| 3.12 | ✅ Supported |
| 3.13 | ✅ Supported |

### scikit-learn Compatibility

The library maintains compatibility with multiple `scikit-learn` versions:

| scikit-learn Version | Python 3.10 | Python 3.11 | Python 3.12 | Python 3.13 |
|---------------------|--------------|--------------|--------------|--------------|
| 1.4.2 | ✅ | ✅ | ✅ | ❌ |
| 1.5.2 | ✅ | ✅ | ✅ | ✅ |
| 1.6.1 | ✅ | ✅ | ✅ | ✅ |
| 1.7.0 | ✅ | ✅ | ✅ | ✅ |

**Sources:** [pyproject.toml:6](), [README.md:27](), [.github/workflows/matrix_test.yml:14-48]()

## Basic Installation

### Standard Installation

Install the library from PyPI using pip:

```bash
pip install -U bayesianbandits
```

This command installs the core package with all required dependencies.

### Dependency Installation Flow

```mermaid
graph TD
    User["User runs pip install"] --> PyPI["PyPI Package Registry"]
    PyPI --> Core["bayesianbandits Core Package"]
    Core --> Scipy["scipy>=1.14.0"]
    Core --> Numpy["numpy>=1.23.5"]
    Core --> Sklearn["scikit-learn>=1.4.2"]
    Core --> Attrs["attrs>=21.2.0"]
    Core --> TypingExt["typing-extensions>=4.8.0"]
    
    Scipy --> NumpyDep["numpy (transitive)"]
    Sklearn --> NumpyDep2["numpy (transitive)"]
    Sklearn --> ScipyDep["scipy (transitive)"]
    
    subgraph "Required Dependencies"
        Scipy
        Numpy
        Sklearn
        Attrs
        TypingExt
    end
    
    subgraph "Transitive Dependencies"
        NumpyDep
        NumpyDep2
        ScipyDep
    end
```

**Sources:** [pyproject.toml:8-14](), [README.md:31-35]()

## Optional Dependencies

### Sparse Matrix Support (CHOLMOD)

For enhanced performance with sparse matrices, install the CHOLMOD dependency group:

```bash
pip install -U "bayesianbandits[cholmod]"
```

This installs `scikit-sparse>=0.4.15` which provides access to the SuiteSparse library for efficient sparse matrix operations.

#### System Dependencies for CHOLMOD

On Ubuntu/Debian systems, install the required system libraries:

```bash
sudo apt-get install -y swig libsuitesparse-dev
```

### Sparse Matrix Integration Architecture

```mermaid
graph TB
    subgraph "bayesianbandits Core"
        NormalRegressor["NormalRegressor"]
        NormalInverseGamma["NormalInverseGammaRegressor"]
        BayesianGLM["BayesianGLM"]
    end
    
    subgraph "Optional Sparse Support"
        ScikitSparse["scikit-sparse"]
        CHOLMOD["CHOLMOD Solver"]
        SuiteSparse["SuiteSparse Library"]
    end
    
    subgraph "System Dependencies"
        SWIG["SWIG (Build Tool)"]
        LibSuiteSparse["libsuitesparse-dev"]
    end
    
    NormalRegressor --> ScikitSparse
    NormalInverseGamma --> ScikitSparse
    BayesianGLM --> ScikitSparse
    
    ScikitSparse --> CHOLMOD
    CHOLMOD --> SuiteSparse
    SuiteSparse --> LibSuiteSparse
    ScikitSparse --> SWIG
```

**Sources:** [pyproject.toml:36](), [README.md:18](), [.github/workflows/matrix_test.yml:60-62]()

## Development Installation

### Setting up Development Environment

For development work, install the package with development dependencies:

```bash
# Clone the repository
git clone https://github.com/bayesianbandits/bayesianbandits.git
cd bayesianbandits

# Install with development dependencies
pip install -e ".[dev,cholmod]"
```

### Development Dependency Groups

The development setup includes the following tools:

| Category | Dependencies |
|----------|-------------|
| Testing | `pytest>=8.1.1`, `pytest-cov>=5.0.0`, `coverage>=7.4.4` |
| Code Quality | `black>=24.3.0`, `flake8>=7.0.0`, `pyright==1.1.402` |
| Documentation | `sphinx>=7.2.6`, `numpydoc>=1.7.0`, `nbsphinx>=0.9.3` |
| Jupyter | `ipython>=8.16.1`, `ipykernel>=6.25.2`, `ipywidgets>=8.1.5` |
| Analysis | `pandas>=2.2.3`, `matplotlib>=3.8.4`, `optuna>=4.0.0` |
| Profiling | `line-profiler>=4.1.1` |

### Development Tool Configuration

```mermaid
graph LR
    subgraph "Code Quality"
        Black["black (formatter)"]
        Flake8["flake8 (linter)"]
        Pyright["pyright (type checker)"]
    end
    
    subgraph "Testing"
        Pytest["pytest (test runner)"]
        Coverage["coverage (code coverage)"]
        Doctests["doctest integration"]
    end
    
    subgraph "Documentation"
        Sphinx["sphinx (doc generator)"]
        Numpydoc["numpydoc (numpy style)"]
        Nbsphinx["nbsphinx (jupyter integration)"]
    end
    
    subgraph "Source Code"
        BayesianBandits["bayesianbandits/"]
        Tests["tests/"]
        Docs["docs/"]
    end
    
    BayesianBandits --> Black
    BayesianBandits --> Flake8
    BayesianBandits --> Pyright
    
    Tests --> Pytest
    Tests --> Coverage
    BayesianBandits --> Doctests
    
    Docs --> Sphinx
    Docs --> Numpydoc
    Docs --> Nbsphinx
```

**Sources:** [pyproject.toml:17-35](), [pyproject.toml:44-49](), [pyproject.toml:55-57]()

## Installation Verification

### Basic Functionality Test

After installation, verify the setup by running a simple test:

```python
import numpy as np
from bayesianbandits import (
    Arm,
    NormalInverseGammaRegressor,
    ContextualAgent,
    UpperConfidenceBound,
)

# Create arms and policy
arms = [
    Arm(1, learner=NormalInverseGammaRegressor()),
    Arm(2, learner=NormalInverseGammaRegressor()),
]
policy = UpperConfidenceBound(alpha=0.84)

# Instantiate agent
agent = ContextualAgent(arms, policy)

# Test basic functionality
context = np.array([[1, 0]])
selected_arm = agent.pull(context)
agent.update(context, np.array([1.0]))

print(f"Successfully selected arm: {selected_arm}")
```

### Running Tests

For development installations, run the full test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=bayesianbandits

# Run specific test module
pytest tests/test_agents.py
```

**Sources:** [README.md:37-76](), [pyproject.toml:55-57]()

## Troubleshooting

### Common Installation Issues

#### CHOLMOD Installation Failures

If the CHOLMOD installation fails, ensure system dependencies are installed:

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y build-essential swig libsuitesparse-dev

# macOS (using Homebrew)
brew install suite-sparse swig

# Then retry installation
pip install -U "bayesianbandits[cholmod]"
```

#### Import Errors

If you encounter import errors, verify the installation:

```python
# Check installed version
import bayesianbandits
print(bayesianbandits.__version__)

# Check available components
from bayesianbandits import Agent, ContextualAgent, LipschitzContextualAgent
```

#### Version Compatibility Issues

Ensure your Python and scikit-learn versions are compatible by checking the support matrix above. You can verify your versions:

```python
import sys
import sklearn

print(f"Python version: {sys.version}")
print(f"scikit-learn version: {sklearn.__version__}")
```

### Build System Integration

The package uses `hatchling` as the build backend with `uv` for dependency resolution in development environments:

```mermaid
graph TB
    subgraph "Build System"
        PyprojectToml["pyproject.toml"]
        Hatchling["hatchling (build backend)"]
        UvLock["uv.lock (dependency resolution)"]
    end
    
    subgraph "Package Distribution"
        PyPI["PyPI Registry"]
        WheelFile["Built Wheel"]
        SdistFile["Source Distribution"]
    end
    
    subgraph "Development Environment"
        UV["uv (dependency manager)"]
        VirtualEnv["Virtual Environment"]
        DevDependencies["Development Dependencies"]
    end
    
    PyprojectToml --> Hatchling
    Hatchling --> WheelFile
    Hatchling --> SdistFile
    WheelFile --> PyPI
    SdistFile --> PyPI
    
    PyprojectToml --> UV
    UvLock --> UV
    UV --> VirtualEnv
    UV --> DevDependencies
```

**Sources:** [pyproject.toml:51-53](), [pyproject.toml:38-42](), [.readthedocs.yaml:14-15](), [.github/workflows/matrix_test.yml:58-70]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bayesianbandits/__init__.py](bayesianbandits/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



This document explains the organization of the `bayesianbandits` package and its main modules. It covers the package's modular architecture, import structure, and dependency configuration. For detailed information about specific components, see [Core Concepts](#2) and [Bayesian Estimators](#3).

## Package Organization

The `bayesianbandits` package follows a modular design with clear separation of concerns. The main entry point exposes a curated public API while organizing internal components into logical modules.

### Module Hierarchy

```mermaid
graph TB
    subgraph "bayesianbandits Package"
        Init["__init__.py<br/>Public API"]
        
        subgraph "Core Components"
            Arm["_arm.py<br/>Arm"]
            ArmFeaturizer["_arm_featurizer.py<br/>ArmFeaturizer"]
            Estimators["_estimators.py<br/>Bayesian Models"]
            Gaussian["_gaussian.py<br/>LaplaceApproximator"]
        end
        
        subgraph "Agent Interface"
            API["api/<br/>Agent Classes"]
            Policies["policies.py<br/>EXP3A"]
        end
        
        subgraph "Feature Engineering"
            Pipelines["pipelines.py<br/>AgentPipeline, LearnerPipeline"]
            Featurizers["featurizers.py<br/>ArmColumnFeaturizer, FunctionArmFeaturizer"]
        end
        
        subgraph "Configuration"
            PyProject["pyproject.toml<br/>Dependencies & Build"]
            UvLock["uv.lock<br/>Dependency Pinning"]
        end
    end
    
    Init --> Arm
    Init --> ArmFeaturizer
    Init --> Estimators
    Init --> Gaussian
    Init --> API
    Init --> Policies
    Init --> Pipelines
    Init --> Featurizers
    
    PyProject --> Init
```

**Sources:** [bayesianbandits/__init__.py:101-122](), [pyproject.toml:1-58]()

## Public API Structure

The package's public API is organized into logical groups that correspond to different aspects of bandit algorithms:

### Agent API Components

```mermaid
graph LR
    subgraph "Agent API"
        Agent["Agent<br/>Non-contextual bandits"]
        ContextualAgent["ContextualAgent<br/>Context-dependent decisions"]
        LipschitzAgent["LipschitzContextualAgent<br/>Shared model learning"]
    end
    
    subgraph "Policy Classes"
        EpsilonGreedy["EpsilonGreedy<br/>Simple exploration"]
        ThompsonSampling["ThompsonSampling<br/>Bayesian sampling"]
        UpperConfidenceBound["UpperConfidenceBound<br/>UCB strategy"]
        EXP3A["EXP3A<br/>Adversarial bandits"]
    end
    
    subgraph "Core Abstractions"
        Arm["Arm<br/>Action representation"]
    end
    
    Agent --> Arm
    ContextualAgent --> Arm
    LipschitzAgent --> Arm
    
    Agent --> EpsilonGreedy
    Agent --> ThompsonSampling
    Agent --> UpperConfidenceBound
    ContextualAgent --> EXP3A
```

**Sources:** [bayesianbandits/__init__.py:111-118](), [bayesianbandits/__init__.py:32-42]()

### Bayesian Estimators

| Estimator | Purpose | Module |
|-----------|---------|--------|
| `DirichletClassifier` | Categorical reward modeling | `_estimators.py` |
| `GammaRegressor` | Positive continuous rewards | `_estimators.py` |
| `NormalRegressor` | Gaussian reward modeling | `_estimators.py` |
| `NormalInverseGammaRegressor` | Conjugate Bayesian regression | `_estimators.py` |
| `BayesianGLM` | Generalized linear models | `_estimators.py` |

**Sources:** [bayesianbandits/__init__.py:103-109](), [bayesianbandits/__init__.py:80-87]()

### Feature Engineering Components

```mermaid
graph TB
    subgraph "Preprocessing Pipelines"
        AgentPipeline["AgentPipeline<br/>Agent-level preprocessing"]
        LearnerPipeline["LearnerPipeline<br/>Learner-level preprocessing"]
    end
    
    subgraph "Arm Featurizers"
        ArmFeaturizer["ArmFeaturizer<br/>Base featurizer protocol"]
        ArmColumnFeaturizer["ArmColumnFeaturizer<br/>Column-based features"]
        FunctionArmFeaturizer["FunctionArmFeaturizer<br/>Function-based features"]
    end
    
    subgraph "Utilities"
        LaplaceApproximator["LaplaceApproximator<br/>Gaussian posterior approximation"]
    end
    
    AgentPipeline --> ArmFeaturizer
    LearnerPipeline --> ArmFeaturizer
    ArmFeaturizer --> ArmColumnFeaturizer
    ArmFeaturizer --> FunctionArmFeaturizer
```

**Sources:** [bayesianbandits/__init__.py:119-121](), [bayesianbandits/__init__.py:44-66](), [bayesianbandits/__init__.py:110]()

## Import Structure

The package follows a clean import pattern where internal modules are imported into the main `__init__.py` and re-exported as the public API:

### Internal Module Imports

```python
# Core components
from ._arm import Arm
from ._arm_featurizer import ArmFeaturizer
from ._estimators import (...)
from ._gaussian import LaplaceApproximator

# Agent interface
from .api import (...)
from .policies import EXP3A

# Feature engineering
from .pipelines import AgentPipeline, LearnerPipeline
from .featurizers import ArmColumnFeaturizer, FunctionArmFeaturizer
```

The `__all__` list explicitly defines the public API, ensuring only intended components are exposed when using `from bayesianbandits import *`.

**Sources:** [bayesianbandits/__init__.py:101-122](), [bayesianbandits/__init__.py:123-143]()

## Dependencies and Configuration

### Core Dependencies

The package has minimal but essential dependencies defined in `pyproject.toml`:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `scipy` | ≥1.14.0 | Scientific computing and sparse matrices |
| `numpy` | ≥1.23.5 | Numerical operations |
| `scikit-learn` | ≥1.4.2 | Machine learning utilities |
| `attrs` | ≥21.2.0 | Data class functionality |
| `typing-extensions` | ≥4.8.0 | Type hints support |

### Optional Dependencies

```mermaid
graph LR
    subgraph "Development Dependencies"
        Testing["pytest, coverage<br/>Testing framework"]
        Linting["black, flake8<br/>Code formatting"]
        Docs["sphinx, numpydoc<br/>Documentation"]
        Notebook["jupyter, matplotlib<br/>Interactive development"]
    end
    
    subgraph "Optional Features"
        Cholmod["scikit-sparse<br/>Efficient sparse operations"]
        Extras["pandas, optuna<br/>Extended functionality"]
    end
    
    Testing --> Cholmod
    Docs --> Extras
```

**Sources:** [pyproject.toml:8-36](), [pyproject.toml:38-42]()

### Build Configuration

The package uses modern Python packaging standards:

- **Build System**: `hatchling` backend for PEP 517 compliant builds
- **Python Version**: Requires Python ≥3.10
- **Type Checking**: Configured with `pyright` for static analysis
- **Testing**: Uses `pytest` with doctest integration

**Sources:** [pyproject.toml:51-57](), [pyproject.toml:44-49](), [pyproject.toml:6]()

## Module Responsibilities

Each module has a clear, focused responsibility:

- **`_arm.py`**: Defines the `Arm` class that represents actions in the bandit
- **`_estimators.py`**: Contains all Bayesian learning models
- **`api/`**: Provides the main user-facing agent classes
- **`pipelines.py`**: Integrates with scikit-learn's preprocessing pipeline
- **`featurizers.py`**: Handles feature transformation for contextual bandits
- **`policies.py`**: Implements exploration-exploitation strategies

This modular design allows users to import only the components they need while maintaining a clean separation between different aspects of the bandit system.

**Sources:** [bayesianbandits/__init__.py:101-122](), [bayesianbandits/__init__.py:15-22]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/matrix_test.yml](.github/workflows/matrix_test.yml)
- [README.md](README.md)
- [bayesianbandits/_arm.py](bayesianbandits/_arm.py)
- [bayesianbandits/api.py](bayesianbandits/api.py)
- [docs/installation.rst](docs/installation.rst)

</details>



This page explains the fundamental abstractions and design patterns that form the foundation of the bayesianbandits library. These core concepts provide the building blocks for all bandit algorithms, regardless of complexity or specific use case.

For specific implementations of Bayesian estimators, see [Bayesian Estimators](#3). For detailed usage examples and tutorials, see [Examples and Tutorials](#6).

## Architecture Overview

The bayesianbandits library follows a three-layer architecture built around protocol-based abstractions that enable flexible composition of bandit algorithms.

### Core Abstractions

```mermaid
graph TB
    subgraph "Protocol Layer"
        Learner["Learner Protocol<br/>• sample()<br/>• partial_fit()<br/>• predict()<br/>• decay()"]
        PolicyProtocol["PolicyProtocol<br/>• __call__()<br/>• update()<br/>• select()"]
        RewardFunction["RewardFunction<br/>Callable[[NDArray], NDArray]"]
    end
    
    subgraph "Composition Layer"
        Arm["Arm[ContextType, TokenType]<br/>• action_token: TokenType<br/>• learner: Learner<br/>• reward_function: RewardFunction"]
    end
    
    subgraph "Agent Layer"
        Agent["Agent<br/>Non-contextual bandits"]
        ContextualAgent["ContextualAgent<br/>Context-dependent decisions"]
        LipschitzAgent["LipschitzContextualAgent<br/>Shared model learning"]
    end
    
    Learner --> Arm
    RewardFunction --> Arm
    Arm --> Agent
    Arm --> ContextualAgent
    Arm --> LipschitzAgent
    PolicyProtocol --> Agent
    PolicyProtocol --> ContextualAgent
    PolicyProtocol --> LipschitzAgent
```

**Sources**: [bayesianbandits/api.py:84-153](), [bayesianbandits/_arm.py:38-54](), [bayesianbandits/_arm.py:82-137]()

## Fundamental Abstractions

### Arm: The Basic Decision Unit

The `Arm` class represents a single decision option in a bandit problem. Each arm combines three essential components:

| Component | Type | Purpose |
|-----------|------|---------|
| `action_token` | `TokenType` | Unique identifier for the decision option |
| `learner` | `Learner[ContextType]` | Bayesian model for reward prediction |
| `reward_function` | `RewardFunction` | Transforms model outputs to rewards |

```mermaid
graph LR
    subgraph "Arm Lifecycle"
        Pull["pull()<br/>Returns action_token"]
        Sample["sample(X, size)<br/>Gets reward predictions"]
        Update["update(X, y)<br/>Learns from feedback"]
        Decay["decay(X)<br/>Forgets old information"]
    end
    
    Pull --> Sample
    Sample --> Update
    Update --> Decay
    Decay --> Sample
```

The `@requires_learner` decorator ensures that arm operations fail fast when no learner is configured, preventing runtime errors during bandit execution.

**Sources**: [bayesianbandits/_arm.py:82-137](), [bayesianbandits/_arm.py:64-76]()

### Learner: The Bayesian Model Interface

The `Learner` protocol defines the contract for all Bayesian models in the system:

```mermaid
graph TB
    subgraph "Learner Interface"
        Sample["sample(X, size)<br/>Draw from posterior"]
        PartialFit["partial_fit(X, y)<br/>Bayesian update"]
        Predict["predict(X)<br/>Point estimate"]
        Decay["decay(X)<br/>Exponential forgetting"]
    end
    
    subgraph "Implementations"
        NormalRegressor["NormalRegressor"]
        GammaRegressor["GammaRegressor"]
        DirichletClassifier["DirichletClassifier"]
        BayesianGLM["BayesianGLM"]
    end
    
    Sample --> NormalRegressor
    PartialFit --> NormalRegressor
    Sample --> GammaRegressor
    PartialFit --> GammaRegressor
    Sample --> DirichletClassifier
    PartialFit --> DirichletClassifier
    Sample --> BayesianGLM
    PartialFit --> BayesianGLM
```

The protocol uses contravariant typing (`X_contra`) to ensure type safety when learners are shared across different context types.

**Sources**: [bayesianbandits/_arm.py:38-54](), [bayesianbandits/_arm.py:56-62]()

### Policy: The Decision Strategy

The `PolicyProtocol` defines how agents select arms based on model predictions:

```mermaid
graph TB
    subgraph "Policy Methods"
        Call["__call__(arms, X, rng)<br/>Select best arm(s)"]
        Update["update(arm, X, y)<br/>Policy-specific learning"]
        Select["select(samples, arms, rng)<br/>Choose from samples"]
    end
    
    subgraph "Decision Flow"
        Samples["Model Samples<br/>Shape: (n_arms, n_contexts, samples_needed)"]
        Selection["Arm Selection<br/>Thompson Sampling, UCB, etc."]
        Actions["Action Tokens<br/>List[TokenType]"]
    end
    
    Call --> Samples
    Select --> Samples
    Samples --> Selection
    Selection --> Actions
```

The protocol supports both single-arm selection and top-k selection through method overloading.

**Sources**: [bayesianbandits/api.py:84-153]()

## Agent Architecture

### Type System and Generics

The library uses a sophisticated type system to ensure correctness across different bandit scenarios:

```mermaid
graph TB
    subgraph "Type Parameters"
        ContextType["ContextType<br/>Input data type<br/>Must be Sized"]
        TokenType["TokenType<br/>Action identifier type<br/>Unrestricted"]
    end
    
    subgraph "Agent Specializations"
        Agent["Agent[TokenType]<br/>ContextType = NDArray[float64]<br/>Non-contextual bandits"]
        ContextualAgent["ContextualAgent[ContextType, TokenType]<br/>Full generics<br/>Contextual bandits"]
        LipschitzAgent["LipschitzContextualAgent[TokenType]<br/>ContextType = Sized<br/>Shared model bandits"]
    end
    
    ContextType --> ContextualAgent
    TokenType --> Agent
    TokenType --> ContextualAgent
    TokenType --> LipschitzAgent
```

**Sources**: [bayesianbandits/_arm.py:30-36](), [bayesianbandits/api.py:155-226](), [bayesianbandits/api.py:437-492]()

### Pull-Update Cycle

All agents follow the same fundamental interaction pattern:

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant Policy
    participant Arms
    participant Learner
    
    User->>Agent: pull(context)
    Agent->>Policy: __call__(arms, context, rng)
    Policy->>Arms: sample(context, size)
    Arms->>Learner: sample(context, size)
    Learner-->>Arms: posterior samples
    Arms-->>Policy: reward predictions
    Policy-->>Agent: selected arm
    Agent-->>User: action_token
    
    Note over User: Execute action, observe reward
    
    User->>Agent: update(context, reward)
    Agent->>Policy: update(arm, context, reward)
    Policy->>Arms: update(context, reward)
    Arms->>Learner: partial_fit(context, reward)
```

The `arm_to_update` attribute tracks which arm should receive the next reward signal, enabling fluent chaining with `select_for_update()`.

**Sources**: [bayesianbandits/api.py:324-349](), [bayesianbandits/api.py:396-417]()

## Advanced Patterns

### Shared Model Architecture

The `LipschitzContextualAgent` demonstrates advanced composition patterns for large action spaces:

```mermaid
graph TB
    subgraph "Shared Model Components"
        ArmFeaturizer["ArmFeaturizer<br/>Enriches context with arm features"]
        SharedLearner["Single Learner Instance<br/>Shared across all arms"]
        VectorizedOps["Vectorized Operations<br/>Batch processing all arms"]
    end
    
    subgraph "Execution Flow"
        Context["Context X<br/>Shape: (n_contexts, n_features)"]
        Enriched["Enriched Features<br/>Shape: (n_contexts*n_arms, n_features_enriched)"]
        Samples["Model Samples<br/>Shape: (n_arms, n_contexts, samples_needed)"]
        Selection["Arm Selection<br/>Standard policy interface"]
    end
    
    Context --> ArmFeaturizer
    ArmFeaturizer --> Enriched
    Enriched --> SharedLearner
    SharedLearner --> VectorizedOps
    VectorizedOps --> Samples
    Samples --> Selection
```

This pattern enables efficient learning across hundreds or thousands of arms by sharing statistical strength.

**Sources**: [bayesianbandits/api.py:678-761](), [bayesianbandits/api.py:964-1004]()

### Batched Operations

The library includes optimizations for scenarios where multiple arms share the same underlying model:

```mermaid
graph TB
    subgraph "Batch Detection"
        CanBatch["can_batch_arms()<br/>Check if arms share model"]
        BatchSample["batch_sample_arms()<br/>Vectorized sampling"]
        StackFeatures["stack_features()<br/>Handle sparse/dense/DataFrame"]
    end
    
    subgraph "Conditions"
        SameModel["Same final_estimator<br/>All arms share model instance"]
        HasTransform["Has transform()<br/>Pipeline-based learners"]
        CompatibleShapes["Compatible shapes<br/>Feature dimensions match"]
    end
    
    CanBatch --> SameModel
    CanBatch --> HasTransform
    BatchSample --> StackFeatures
    BatchSample --> CompatibleShapes
```

**Sources**: [bayesianbandits/_arm.py:139-163](), [bayesianbandits/_arm.py:205-288](), [bayesianbandits/_arm.py:165-203]()

## Integration Points

The core abstractions integrate seamlessly with the broader Python ecosystem:

| Integration | Purpose | Key Classes |
|-------------|---------|-------------|
| scikit-learn | Preprocessing pipelines | `LearnerWithTransform` |
| scipy.sparse | High-dimensional features | `stack_features()` |
| numpy | Numerical operations | `NDArray` type annotations |
| pandas | Data manipulation | DataFrame support in `stack_features()` |

**Sources**: [bayesianbandits/_arm.py:56-62](), [bayesianbandits/_arm.py:165-203]()

This architecture provides the foundation for all bandit algorithms while maintaining flexibility for specialized use cases. The protocol-based design enables easy extension and customization without breaking existing code.

---

# Page: Arms and Learners

# Arms and Learners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bayesianbandits/_arm.py](bayesianbandits/_arm.py)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_exp3a.py](tests/test_exp3a.py)

</details>



This document explains the foundational abstractions that enable bandit learning in the bayesianbandits library: the `Learner` protocol and the `Arm` class. These components form the core building blocks that connect machine learning models to the bandit decision-making process.

For information about how Arms and Learners integrate with decision-making policies, see [Policies](#2.3). For details on specific Bayesian model implementations, see [Bayesian Estimators](#3).

## Core Abstractions

The Arms and Learners system provides a clean separation between **what** actions are available (Arms) and **how** to learn from feedback (Learners). This design enables flexible composition of different learning algorithms with various action representations.

### System Architecture

```mermaid
graph TB
    subgraph "Learner Protocol"
        LearnerProtocol["Learner[X_contra]"]
        sample["sample(X, size)"]
        partial_fit["partial_fit(X, y, sample_weight)"]
        decay["decay(X, decay_rate)"]
        predict["predict(X)"]
        random_state["random_state property"]
    end
    
    subgraph "Arm Class"
        ArmClass["Arm[ContextType, TokenType]"]
        action_token["action_token: TokenType"]
        reward_function["reward_function: RewardFunction"]
        learner_ref["learner: Learner[ContextType]"]
    end
    
    subgraph "Concrete Learners"
        DirichletClassifier["DirichletClassifier"]
        GammaRegressor["GammaRegressor"]
        NormalRegressor["NormalRegressor"]
        NormalInverseGammaRegressor["NormalInverseGammaRegressor"]
    end
    
    subgraph "Arm Operations"
        pull["pull()"]
        arm_sample["sample(X, size)"]
        update["update(X, y, sample_weight)"]
        arm_decay["decay(X, decay_rate)"]
    end
    
    LearnerProtocol --> sample
    LearnerProtocol --> partial_fit
    LearnerProtocol --> decay
    LearnerProtocol --> predict
    LearnerProtocol --> random_state
    
    ArmClass --> action_token
    ArmClass --> reward_function
    ArmClass --> learner_ref
    
    DirichletClassifier --> LearnerProtocol
    GammaRegressor --> LearnerProtocol
    NormalRegressor --> LearnerProtocol
    NormalInverseGammaRegressor --> LearnerProtocol
    
    ArmClass --> pull
    ArmClass --> arm_sample
    ArmClass --> update
    ArmClass --> arm_decay
    
    learner_ref --> LearnerProtocol
    arm_sample --> sample
    update --> partial_fit
    arm_decay --> decay
```

Sources: [bayesianbandits/_arm.py:38-54](), [bayesianbandits/_arm.py:82-137](), [tests/test_api.py:28-51]()

## The Learner Protocol

The `Learner` protocol defines the interface that all learning algorithms must implement to participate in the bandit system. It uses contravariant typing to ensure type safety across different context types.

### Protocol Definition

```mermaid
classDiagram
    class Learner {
        <<protocol>>
        +sample(X, size=1) NDArray[float64]
        +partial_fit(X, y, sample_weight=None) Self
        +decay(X, decay_rate=None) None
        +predict(X) NDArray[float64]
        +random_state Union[Generator, int, None]
    }
    
    class LearnerWithTransform {
        <<protocol>>
        +transform(X) Any
        +final_estimator Learner
    }
    
    class ConcreteImplementations {
        DirichletClassifier
        GammaRegressor
        NormalRegressor
        NormalInverseGammaRegressor
        BayesianGLM
    }
    
    Learner <|-- LearnerWithTransform
    Learner <|-- ConcreteImplementations
```

Sources: [bayesianbandits/_arm.py:38-54](), [bayesianbandits/_arm.py:56-62]()

### Method Responsibilities

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `sample()` | Generate posterior samples for decision making | Context `X`, sample `size` | Array of shape `(size, n_contexts)` |
| `partial_fit()` | Update model with new observations | Context `X`, rewards `y`, optional `sample_weight` | Updated self |
| `decay()` | Apply temporal decay to model parameters | Context `X`, optional `decay_rate` | None (in-place update) |
| `predict()` | Generate point predictions | Context `X` | Array of predicted values |
| `random_state` | Control randomness for reproducibility | Generator, int, or None | Setter/getter for random state |

The contravariant typing `X_contra` ensures that a learner accepting a general context type can be used with more specific context types, maintaining type safety throughout the system.

Sources: [bayesianbandits/_arm.py:38-54]()

## The Arm Class

The `Arm` class represents a single action in the bandit problem, combining an action identifier, a reward transformation function, and a learning algorithm. It provides a type-safe interface using generics.

### Arm Structure

```mermaid
graph TB
    subgraph "Arm[ContextType, TokenType]"
        action_token["action_token: TokenType<br/>Unique identifier for this action"]
        reward_function["reward_function: RewardFunction<br/>Transforms learner output to reward"]
        learner["learner: Learner[ContextType]<br/>Learning algorithm instance"]
    end
    
    subgraph "Arm Operations"
        pull["pull() → TokenType<br/>Returns action token"]
        sample["sample(X, size) → NDArray<br/>Generate reward predictions"]
        update["update(X, y, sample_weight)<br/>Learn from feedback"]
        decay["decay(X, decay_rate)<br/>Apply temporal decay"]
    end
    
    subgraph "Type Safety"
        ContextType["ContextType: Input array type"]
        TokenType["TokenType: Action identifier type"]
    end
    
    action_token --> pull
    learner --> sample
    learner --> update
    learner --> decay
    reward_function --> sample
    
    ContextType --> learner
    TokenType --> action_token
```

Sources: [bayesianbandits/_arm.py:82-137]()

### Reward Function System

The reward function transforms the raw output of the learner into the final reward value used for arm selection. By default, it uses the identity function, but can be customized for specific reward transformations.

```mermaid
graph LR
    subgraph "Reward Transformation Pipeline"
        context["Context X"]
        learner_output["Learner.sample(X)"]
        reward_function["reward_function()"]
        final_reward["Final Reward"]
    end
    
    context --> learner_output
    learner_output --> reward_function  
    reward_function --> final_reward
    
    subgraph "Common Patterns"
        identity["identity(x) = x<br/>Default behavior"]
        classification["x → x[..., 0]<br/>Classification reward"]
        custom["Custom transformations<br/>Domain-specific logic"]
    end
```

Sources: [bayesianbandits/_arm.py:78-80](), [bayesianbandits/_arm.py:94-98](), [tests/test_api.py:87-95]()

## Integration and Lifecycle

The Arms and Learners system follows a consistent lifecycle pattern that integrates with the broader bandit framework through the pull-update cycle.

### Pull-Update Cycle

```mermaid
sequenceDiagram
    participant Agent
    participant Policy
    participant Arm
    participant Learner
    
    Note over Agent,Learner: Pull Phase - Action Selection
    Agent->>Policy: select(context)
    Policy->>Arm: sample(context, size)
    Arm->>Learner: sample(context, size)
    Learner-->>Arm: posterior_samples
    Arm-->>Policy: reward_function(samples)
    Policy-->>Agent: selected_action_token
    
    Note over Agent,Learner: Update Phase - Learning
    Agent->>Arm: update(context, reward, sample_weight)
    Arm->>Learner: partial_fit(context, reward, sample_weight)
    Learner-->>Arm: updated_parameters
    
    Note over Agent,Learner: Optional Decay Phase
    Agent->>Arm: decay(context, decay_rate)
    Arm->>Learner: decay(context, decay_rate)
```

Sources: [bayesianbandits/_arm.py:104-131](), [tests/test_api.py:114-157]()

### Requires Learner Decorator

The `@requires_learner` decorator ensures that arm operations cannot be performed without a properly configured learner, providing runtime safety.

```mermaid
graph TB
    subgraph "Decorator Pattern"
        requires_learner["@requires_learner"]
        method_call["Arm method call"]
        learner_check["Check if learner is None"]
        execute["Execute original method"]
        raise_error["Raise ValueError"]
    end
    
    requires_learner --> method_call
    method_call --> learner_check
    learner_check -->|learner exists| execute
    learner_check -->|learner is None| raise_error
```

Sources: [bayesianbandits/_arm.py:64-76]()

## Advanced Features

### Batch Processing

The system supports efficient batch processing when multiple arms share the same underlying model, a common pattern in recommendation systems.

```mermaid
graph TB
    subgraph "Batch Processing Decision Tree"
        check_batch["can_batch_arms(arms)"]
        check_transform["All learners have transform()"]
        check_estimator["All share same final_estimator"]
        batch_path["batch_sample_arms()"]
        individual_path["Individual arm.sample()"]
    end
    
    subgraph "Batch Execution"
        transform_features["Transform features per arm"]
        stack_features["stack_features()"]
        batch_sample["Single model.sample()"]
        reshape_results["Reshape to (n_arms, n_contexts)"]
        apply_rewards["Apply reward_function per arm"]
    end
    
    check_batch --> check_transform
    check_transform -->|Yes| check_estimator
    check_transform -->|No| individual_path
    check_estimator -->|Yes| batch_path
    check_estimator -->|No| individual_path
    
    batch_path --> transform_features
    transform_features --> stack_features
    stack_features --> batch_sample
    batch_sample --> reshape_results
    reshape_results --> apply_rewards
```

Sources: [bayesianbandits/_arm.py:139-163](), [bayesianbandits/_arm.py:205-288]()

### Feature Stacking

The `stack_features()` function handles heterogeneous data types including pandas DataFrames, sparse matrices, and dense numpy arrays.

| Input Type | Stacking Method | Output Format |
|------------|-----------------|---------------|
| pandas DataFrame | `pd.concat()` | DataFrame |
| Sparse matrices | `sparse_vstack()` | CSR matrix |
| Dense arrays | `np.vstack()` | Dense array |
| Mixed types | Raises ValueError | Error |

Sources: [bayesianbandits/_arm.py:165-202]()

### Type Safety and Generics

The system uses advanced Python typing to ensure compile-time safety:

```mermaid
graph LR
    subgraph "Generic Type Parameters"
        ContextType["ContextType: bound=Sized<br/>Input data type"]
        TokenType["TokenType: unbounded<br/>Action identifier type"]
        X_contra["X_contra: contravariant<br/>Learner input type"]
    end
    
    subgraph "Type Constraints"
        sized_constraint["Sized constraint enables len()"]
        contravariant_safety["Contravariance enables safe substitution"]
        generic_composition["Generic composition across components"]
    end
    
    ContextType --> sized_constraint
    X_contra --> contravariant_safety
    ContextType --> generic_composition
    TokenType --> generic_composition
```

Sources: [bayesianbandits/_arm.py:30-36](), [bayesianbandits/_arm.py:82-89]()

---

# Page: Agent Types

# Agent Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/matrix_test.yml](.github/workflows/matrix_test.yml)
- [README.md](README.md)
- [bayesianbandits/api.py](bayesianbandits/api.py)
- [docs/installation.rst](docs/installation.rst)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_exp3a.py](tests/test_exp3a.py)

</details>



This page explains the three main agent classes in the bayesianbandits library: `Agent`, `ContextualAgent`, and `LipschitzContextualAgent`. These classes provide different interfaces for multi-armed bandit problems based on whether context is used and how learning is shared across arms.

For information about the underlying arm and learner abstractions, see [Arms and Learners](#2.1). For details about policy implementations, see [Policies](#2.3).

## Agent Architecture Overview

The bayesianbandits library implements a three-tier agent architecture where each agent type serves different use cases:

```mermaid
graph TB
    subgraph "Agent Types"
        Agent["Agent<br/>Non-contextual MAB<br/>Simple A/B testing"]
        ContextualAgent["ContextualAgent<br/>Contextual MAB<br/>Individual arm learning"]
        LipschitzAgent["LipschitzContextualAgent<br/>Shared model learning<br/>Large action spaces"]
    end
    
    subgraph "Core Components"
        Arms["List[Arm]<br/>action_token, learner, reward_function"]
        Policy["PolicyProtocol<br/>__call__, update, select"]
        Learners["Learner instances<br/>sample(), partial_fit(), predict()"]
    end
    
    subgraph "Learning Patterns"
        Individual["Individual Learning<br/>Each arm has own learner"]
        Shared["Shared Learning<br/>Single learner for all arms"]
    end
    
    Agent --> Arms
    ContextualAgent --> Arms
    LipschitzAgent --> Arms
    
    Arms --> Policy
    Arms --> Learners
    
    ContextualAgent --> Individual
    LipschitzAgent --> Shared
    
    Agent -.-> ContextualAgent
```

Sources: [bayesianbandits/api.py:155-1072]()

## Agent Class

The `Agent` class implements non-contextual multi-armed bandits where no context information is available for decision making. It is essentially a wrapper around `ContextualAgent` that automatically synthesizes a context matrix containing only an intercept column.

```mermaid
graph LR
    subgraph "Agent Internal Structure"
        Agent["Agent"]
        Inner["_inner: ContextualAgent"]
        DummyContext["X_dummy = [[1.0]]"]
    end
    
    subgraph "API Methods"
        Pull["pull() -> List[TokenType]"]
        Update["update(y) -> None"]
        Decay["decay() -> None"]
    end
    
    subgraph "Internal Delegation"
        InnerPull["_inner.pull(X_dummy)"]
        InnerUpdate["_inner.update(X_update, y)"]
        InnerDecay["_inner.decay(X_dummy)"]
    end
    
    Agent --> Inner
    Inner --> DummyContext
    
    Pull --> InnerPull
    Update --> InnerUpdate
    Decay --> InnerDecay
```

### Key Characteristics

| Feature | Description |
|---------|-------------|
| **Context** | No context - automatically uses intercept-only design matrix |
| **Use Case** | Traditional A/B testing, simple multi-armed bandits |
| **Learning** | Each arm maintains its own learner instance |
| **Performance** | Suitable for small numbers of arms (typically 2-10) |

### Example Usage

The `Agent` class is ideal for simple scenarios like email subject line testing:

```python
# Create arms with different learners
arms = [
    Arm(0, learner=NormalInverseGammaRegressor()),
    Arm(1, learner=NormalInverseGammaRegressor()),
]

# No context needed
agent = Agent(arms, ThompsonSampling(), random_seed=0)

# Pull and update without context
selected_arm = agent.pull()  # Returns [0] or [1]
agent.update(np.array([1.0]))  # Reward observation
```

Sources: [bayesianbandits/api.py:437-676](), [tests/test_api.py:362-377]()

## ContextualAgent Class

The `ContextualAgent` class implements contextual multi-armed bandits where context information is available for each decision. Each arm maintains its own learner instance that learns from contexts specific to that arm.

```mermaid
graph TB
    subgraph "ContextualAgent Architecture"
        ContextualAgent["ContextualAgent"]
        Arms["arms: List[Arm]"]
        Policy["policy: PolicyProtocol"]
        ArmToUpdate["arm_to_update: Arm"]
    end
    
    subgraph "Learning Model"
        Arm0["Arm(0)<br/>learner: NormalRegressor"]
        Arm1["Arm(1)<br/>learner: NormalRegressor"]
        ArmN["Arm(n)<br/>learner: NormalRegressor"]
    end
    
    subgraph "Workflow"
        Context["X: Context Matrix"]
        PolicyCall["policy(arms, X, rng)"]
        Selected["Selected Arms"]
        Rewards["y: Reward Vector"]
        LearnerUpdate["learner.partial_fit(X, y)"]
    end
    
    ContextualAgent --> Arms
    ContextualAgent --> Policy
    ContextualAgent --> ArmToUpdate
    
    Arms --> Arm0
    Arms --> Arm1
    Arms --> ArmN
    
    Context --> PolicyCall
    PolicyCall --> Selected
    Selected --> Rewards
    Rewards --> LearnerUpdate
```

### Key Characteristics

| Feature | Description |
|---------|-------------|
| **Context** | Explicit context matrix `X` required for all operations |
| **Use Case** | Personalized recommendations, contextual decision making |
| **Learning** | Independent learners per arm - no knowledge sharing |
| **Performance** | Efficient for moderate numbers of arms (10-100) |

### API Methods

The `ContextualAgent` provides both single-arm and top-k selection capabilities:

```python
# Single arm selection
def pull(self, X: ContextType) -> List[TokenType]

# Top-k arm selection  
def pull(self, X: ContextType, *, top_k: int) -> List[List[TokenType]]

# Update with context and rewards
def update(self, X: ContextType, y: NDArray[np.float64], 
          sample_weight: Optional[NDArray[np.float64]] = None) -> None
```

### Batch Operations

The `ContextualAgent` supports batch operations where multiple contexts can be processed simultaneously:

```python
# Multiple contexts at once
X = np.array([[1.0, 25], [1.0, 35], [1.0, 45]])  # 3 contexts
tokens = agent.pull(X)  # Returns 3 arm selections
agent.update(X, np.array([1.0, 0.5, 0.8]))  # Update with rewards
```

Sources: [bayesianbandits/api.py:155-435](), [tests/test_api.py:123-138]()

## LipschitzContextualAgent Class

The `LipschitzContextualAgent` class is designed for large action spaces where arms share knowledge through a single learner instance. It uses arm featurizers to transform contexts with arm-specific features, enabling efficient batch operations.

```mermaid
graph TB
    subgraph "LipschitzContextualAgent Architecture"
        LipschitzAgent["LipschitzContextualAgent"]
        Arms["arms: List[Arm]"]
        SharedLearner["learner: Learner<br/>(shared across all arms)"]
        ArmFeaturizer["arm_featurizer: ArmFeaturizer"]
        Policy["policy: PolicyProtocol"]
    end
    
    subgraph "Vectorized Operations"
        Context["X: Context Matrix"]
        ActionTokens["action_tokens: [token1, token2, ...]"]
        Transform["arm_featurizer.transform(X, action_tokens)"]
        EnrichedContext["X_enriched: (n_contexts * n_arms, n_features)"]
        LearnerSample["learner.sample(X_enriched, size)"]
        Samples["samples: (n_arms, n_contexts, size)"]
    end
    
    subgraph "Efficiency Benefits"
        SingleCall["Single featurizer call<br/>vs N separate calls"]
        BatchedOps["Batched learner operations<br/>vs N individual operations"]
        SharedKnowledge["Shared knowledge<br/>across all arms"]
    end
    
    LipschitzAgent --> Arms
    LipschitzAgent --> SharedLearner
    LipschitzAgent --> ArmFeaturizer
    LipschitzAgent --> Policy
    
    Context --> Transform
    ActionTokens --> Transform
    Transform --> EnrichedContext
    EnrichedContext --> LearnerSample
    LearnerSample --> Samples
    
    Transform --> SingleCall
    LearnerSample --> BatchedOps
    SharedLearner --> SharedKnowledge
```

### Key Characteristics

| Feature | Description |
|---------|-------------|
| **Context** | Context enriched with arm features via `ArmFeaturizer` |
| **Use Case** | Large action spaces (100+ arms), hybrid bandits |
| **Learning** | Single shared learner across all arms |
| **Performance** | Optimized for large-scale scenarios with vectorized operations |

### Vectorized Efficiency

The `LipschitzContextualAgent` achieves significant performance improvements through vectorization:

```python
# During pull(): Single vectorized call for all arms
X_enriched = self.arm_featurizer.transform(X, action_tokens=action_tokens)
samples = self.learner.sample(X_enriched, size=self.policy.samples_needed)

# During update(): Only for selected arm
X_enriched = self.arm_featurizer.transform(X, action_tokens=[self.arm_to_update.action_token])
```

### Reshape Operations

The class includes sophisticated reshaping logic to handle different learner output formats:

```python
def _reshape_samples(self, samples: NDArray[np.float64], n_arms: int, n_contexts: int) -> NDArray[np.float64]:
    """Converts learner output to (n_arms, n_contexts, size, ...) for policy consumption."""
    if samples.ndim == 2:
        # 2D case: (size, n_contexts*n_arms) -> (n_arms, n_contexts, size)
        return samples.T.reshape(n_arms, n_contexts, -1)
    else:
        # 3D+ case: (size, n_contexts*n_arms, ...) -> (n_arms, n_contexts, size, ...)
        samples_moved = np.moveaxis(samples, 0, 1)
        new_shape = (n_arms, n_contexts) + samples_moved.shape[1:]
        return samples_moved.reshape(new_shape)
```

Sources: [bayesianbandits/api.py:678-1072](), [bayesianbandits/api.py:800-829]()

## Agent Comparison and Selection Guide

The following table summarizes when to use each agent type:

| Scenario | Agent Type | Rationale |
|----------|------------|-----------|
| **A/B Testing** | `Agent` | No context needed, simple binary choices |
| **Email Subject Lines** | `Agent` | Non-contextual, small action space |
| **Product Recommendations** | `ContextualAgent` | User context important, moderate action space |
| **Content Personalization** | `ContextualAgent` | Rich context, independent arm learning |
| **Large Catalog Recommendation** | `LipschitzContextualAgent` | 100+ products, shared learning beneficial |
| **Dynamic Pricing** | `LipschitzContextualAgent` | Large price space, cross-arm knowledge sharing |

### Performance Characteristics

```mermaid
graph LR
    subgraph "Performance Trade-offs"
        ActionSpace["Action Space Size"]
        Agent["Agent<br/>2-10 arms"]
        Contextual["ContextualAgent<br/>10-100 arms"]
        Lipschitz["LipschitzContextualAgent<br/>100+ arms"]
    end
    
    subgraph "Learning Efficiency"
        Independent["Independent Learning<br/>Slower convergence"]
        Shared["Shared Learning<br/>Faster convergence"]
    end
    
    subgraph "Computational Complexity"
        Linear["O(n) per arm"]
        Vectorized["O(1) vectorized"]
    end
    
    Agent --> Independent
    Contextual --> Independent
    Lipschitz --> Shared
    
    Agent --> Linear
    Contextual --> Linear
    Lipschitz --> Vectorized
```

### Migration Path

The API design enables easy migration between agent types:

```python
# From Agent to ContextualAgent
agent = Agent(arms, policy)
contextual_agent = ContextualAgent(arms, policy)

# From ContextualAgent to LipschitzContextualAgent  
contextual_agent = ContextualAgent(arms, policy)
lipschitz_agent = LipschitzContextualAgent(
    arms=arms,
    policy=policy,
    arm_featurizer=ArmColumnFeaturizer(column_name='action_id'),
    learner=NormalRegressor()
)
```

Sources: [bayesianbandits/api.py:31-34](), [README.md:78-90]()

---

# Page: Policies

# Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bayesianbandits/policies/__init__.py](bayesianbandits/policies/__init__.py)
- [bayesianbandits/policies/_base.py](bayesianbandits/policies/_base.py)
- [bayesianbandits/policies/_exp3a.py](bayesianbandits/policies/_exp3a.py)
- [bayesianbandits/policies/_thompson_sampling.py](bayesianbandits/policies/_thompson_sampling.py)
- [bayesianbandits/policies/_upper_confidence_bound.py](bayesianbandits/policies/_upper_confidence_bound.py)
- [setup.cfg](setup.cfg)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_batch_pull.py](tests/test_batch_pull.py)
- [tests/test_exp3a.py](tests/test_exp3a.py)

</details>



## Purpose and Scope

This document covers the policy implementations in the bayesianbandits library, which handle the exploration-exploitation tradeoff in multi-armed bandit problems. Policies determine which arm to select given the current state of all arms' posterior distributions.

For information about the agents that use these policies, see [Agent Types](#2.2). For details about the underlying learning models that policies operate on, see [Arms and Learners](#2.1).

## Policy Protocol Interface

All policies in bayesianbandits implement a common interface defined by the `PolicyProtocol`. The core methods that policies must implement are:

- `__call__()`: Select arm(s) for a given context
- `select()`: Select arm(s) from pre-generated samples  
- `update()`: Update policy state after observing rewards
- `samples_needed`: Property indicating how many samples per arm are required

### Core Policy Interface

```mermaid
graph TB
    subgraph "Policy Protocol"
        PolicyProtocol["PolicyProtocol[ContextType, TokenType]"]
        call_method["__call__(arms, X, rng, top_k=None)"]
        select_method["select(samples, arms, rng, top_k=None)"]
        update_method["update(arm, X, y, all_arms, rng, sample_weight=None)"]
        samples_needed["samples_needed: int"]
    end
    
    subgraph "Policy Implementations"
        ThompsonSampling["ThompsonSampling"]
        UpperConfidenceBound["UpperConfidenceBound"]
        EpsilonGreedy["EpsilonGreedy"]
        EXP3A["EXP3A"]
    end
    
    subgraph "Base Classes"
        PolicyDefaultUpdate["PolicyDefaultUpdate[ContextType, TokenType]"]
        default_update["update() -> arm.update(X, y, sample_weight)"]
    end
    
    PolicyProtocol --> call_method
    PolicyProtocol --> select_method
    PolicyProtocol --> update_method
    PolicyProtocol --> samples_needed
    
    ThompsonSampling --> PolicyDefaultUpdate
    UpperConfidenceBound --> PolicyDefaultUpdate
    EpsilonGreedy --> PolicyProtocol
    EXP3A --> PolicyProtocol
    
    PolicyDefaultUpdate --> default_update
```

*Sources: [bayesianbandits/api.py:25](), [bayesianbandits/policies/_base.py:17-28](), [tests/test_api.py:54-58]()*

## Available Policy Implementations

### Thompson Sampling

`ThompsonSampling` implements the classic Thompson sampling algorithm, which selects the arm with the highest posterior sample. It requires only one sample per arm per context.

```python
from bayesianbandits import ThompsonSampling

policy = ThompsonSampling()
```

Key characteristics:
- **Samples needed**: 1 per arm per context
- **Selection strategy**: Argmax of single posterior samples
- **Parameters**: None (parameter-free)

*Sources: [bayesianbandits/policies/_thompson_sampling.py:19-41](), [bayesianbandits/policies/_thompson_sampling.py:42-46]()*

### Upper Confidence Bound

`UpperConfidenceBound` computes confidence intervals from posterior samples and selects the arm with the highest upper bound.

```python
from bayesianbandits import UpperConfidenceBound

policy = UpperConfidenceBound(alpha=0.68, samples=1000)
```

Key characteristics:
- **Samples needed**: Configurable (default 1000)
- **Selection strategy**: Argmax of `alpha`-quantile of samples
- **Parameters**: `alpha` (confidence level), `samples` (number of samples)

*Sources: [bayesianbandits/policies/_upper_confidence_bound.py:19-51](), [bayesianbandits/policies/_upper_confidence_bound.py:85-87]()*

### Epsilon Greedy

`EpsilonGreedy` implements the epsilon-greedy strategy, which explores with probability `epsilon` and exploits with probability `1-epsilon`.

```python
from bayesianbandits import EpsilonGreedy

policy = EpsilonGreedy(epsilon=0.1)
```

Key characteristics:
- **Exploration**: Random arm selection with probability `epsilon`
- **Exploitation**: Greedy selection based on posterior means
- **Parameters**: `epsilon` (exploration probability)

*Sources: [tests/test_api.py:54-58]()*

### EXP3A (Adversarial Bandits)

`EXP3A` implements an adversarial bandit algorithm with importance weighting, designed for non-stationary and adversarial environments.

```python
from bayesianbandits import EXP3A

# EXP3-IX variant (default, recommended)
policy = EXP3A(eta=2.0)  # ix_gamma defaults to eta/2

# Standard EXP3 with forced exploration
policy = EXP3A(gamma=0.1, eta=2.0, ix_gamma=0.0)
```

Key characteristics:
- **Adversarial robustness**: Uses importance weighting to handle adversarial rewards
- **Forced exploration**: Optional via `gamma` parameter
- **Anytime algorithm**: No need to know time horizon in advance
- **Parameters**: `gamma` (exploration rate), `eta` (temperature), `ix_gamma` (regularization), `samples` (Monte Carlo samples)

*Sources: [bayesianbandits/policies/_exp3a.py:17-152](), [bayesianbandits/policies/_exp3a.py:304-358]()*

## Policy Selection and Arm Sampling

### Sample-Based Selection Process

All policies follow a common pattern for arm selection:

```mermaid
graph TB
    subgraph "Policy Selection Flow"
        context["Context X"]
        batch_check["batch_sample_arms(arms, X, size)"]
        batch_success["Batched Sampling"]
        individual_sample["Individual arm.sample()"]
        transpose["Transpose to (n_arms, n_contexts, size)"]
        select_method["policy.select(samples, arms, rng, top_k)"]
        result["Selected Arms"]
    end
    
    context --> batch_check
    batch_check -->|"Can batch"| batch_success
    batch_check -->|"Cannot batch"| individual_sample
    batch_success --> select_method
    individual_sample --> transpose
    transpose --> select_method
    select_method --> result
```

*Sources: [bayesianbandits/policies/_thompson_sampling.py:121-126](), [bayesianbandits/policies/_upper_confidence_bound.py:132-137](), [bayesianbandits/_arm.py:batch_sample_arms]()*

### Top-K Selection Support

All policies support selecting multiple arms per context via the `top_k` parameter:

| `top_k` Value | Return Type | Description |
|---------------|-------------|-------------|
| `None` (default) | `List[TokenType]` | Single best arm per context |
| `int` | `List[List[TokenType]]` | Top-k arms per context |

*Sources: [tests/test_api.py:275-401](), [bayesianbandits/policies/_thompson_sampling.py:47-91]()*

## Policy Update Mechanisms

### Default Update Behavior

Most policies use the default update mechanism that simply passes through to the arm's learner:

```mermaid
graph LR
    subgraph "Standard Policy Update"
        policy_update["policy.update(arm, X, y, all_arms, rng, sample_weight)"]
        arm_update["arm.update(X, y, sample_weight)"]
        learner_update["learner.partial_fit(X, y, sample_weight)"]
    end
    
    policy_update --> arm_update
    arm_update --> learner_update
```

*Sources: [bayesianbandits/policies/_base.py:17-28]()*

### Importance-Weighted Updates (EXP3A)

`EXP3A` implements a more sophisticated update mechanism with importance weighting:

```mermaid
graph TB
    subgraph "EXP3A Update Flow"
        observed_reward["Observed Reward y"]
        recompute_probs["Recompute Selection Probabilities"]
        compute_importance["importance_weight = 1/(prob + ix_gamma)"]
        multiply_weights["final_weight = importance_weight * sample_weight"]
        update_arm["arm.update(X, y, sample_weight=final_weight)"]
    end
    
    observed_reward --> recompute_probs
    recompute_probs --> compute_importance
    compute_importance --> multiply_weights
    multiply_weights --> update_arm
```

*Sources: [bayesianbandits/policies/_exp3a.py:304-358]()*

## Policy Configuration Guidelines

### Choosing the Right Policy

| Use Case | Recommended Policy | Key Parameters |
|----------|-------------------|----------------|
| **Standard contextual bandits** | `ThompsonSampling` | None (parameter-free) |
| **Conservative exploration** | `UpperConfidenceBound` | `alpha=0.95`, `samples=1000` |
| **Fixed exploration budget** | `EpsilonGreedy` | `epsilon=0.1` |
| **Adversarial/non-stationary** | `EXP3A` | `eta=2.0` (EXP3-IX variant) |
| **Long-running experiments** | `EXP3A` | `gamma=0.1`, `eta=1.0` (standard EXP3) |

### Parameter Tuning Guidelines

**Thompson Sampling**: No parameters to tune, works well out of the box.

**Upper Confidence Bound**: 
- `alpha`: Higher values (0.9-0.99) for more conservative exploration
- `samples`: More samples (1000-10000) for better accuracy at higher computational cost

**Epsilon Greedy**:
- `epsilon`: Typically 0.05-0.2 depending on exploration needs
- Consider decaying epsilon over time for better performance

**EXP3A**:
- `eta`: Scale inversely with reward magnitude (smaller eta for larger rewards)
- `gamma`: 0.1-0.3 for forced exploration in adversarial settings
- `ix_gamma`: Use default `eta/2` for EXP3-IX variant

*Sources: [bayesianbandits/policies/_exp3a.py:70-97](), [bayesianbandits/policies/_upper_confidence_bound.py:28-32]()*

## Advanced Features

### Batch Sampling Optimization

The library optimizes policy performance through batch sampling when arms share the same underlying model:

```python
# Automatic batching when possible
samples = batch_sample_arms(arms, X, size=policy.samples_needed)
if samples is not None:
    # Use efficient batched samples
    return policy.select(samples, arms, rng, top_k)
else:
    # Fall back to individual sampling
    samples = np.array([arm.sample(X, size) for arm in arms])
```

*Sources: [bayesianbandits/_arm.py:batch_sample_arms](), [tests/test_batch_pull.py:199-324]()*

### Sample Weight Integration

All policies support sample weights for handling biased feedback scenarios:

```python
# Position-biased feedback example
for rank, job_id in enumerate(recommendations):
    weight = 1.0 if clicked else 0.1 / (1 + rank)
    agent.select_for_update(job_id).update(
        X, y, sample_weight=np.array([weight])
    )
```

*Sources: [tests/test_api.py:446-467](), [bayesianbandits/policies/_base.py:17-28]()*

---

# Page: Bayesian Estimators

# Bayesian Estimators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bayesianbandits/_estimators.py](bayesianbandits/_estimators.py)
- [bayesianbandits/_sparse_bayesian_linear_regression.py](bayesianbandits/_sparse_bayesian_linear_regression.py)
- [docs/generated/_autosummary/bayesianbandits.NormalInverseGammaRegressor.rst](docs/generated/_autosummary/bayesianbandits.NormalInverseGammaRegressor.rst)
- [docs/generated/_autosummary/bayesianbandits.NormalRegressor.rst](docs/generated/_autosummary/bayesianbandits.NormalRegressor.rst)
- [tests/test_estimators.py](tests/test_estimators.py)

</details>



This section covers the core Bayesian learning models that perform posterior inference for bandit arms. These estimators implement conjugate prior models and advanced Bayesian linear regression techniques that enable efficient online learning with uncertainty quantification.

For information about how these estimators integrate with the bandit framework, see [Arms and Learners](#2.1). For policy algorithms that use these estimators' uncertainty estimates, see [Policies](#2.3). For advanced generalized linear models, see [Generalized Linear Models](#3.3).

## Estimator Architecture

The Bayesian estimators in this library implement the `Learner` protocol and follow sklearn conventions while providing posterior sampling capabilities essential for Thompson Sampling and other Bayesian bandit algorithms.

```mermaid
graph TB
    subgraph "Learner Protocol"
        LearnerInterface[Learner]
        LearnerInterface --> sample["sample()"]
        LearnerInterface --> partial_fit["partial_fit()"]
        LearnerInterface --> predict["predict()"]
        LearnerInterface --> decay["decay()"]
    end
    
    subgraph "Conjugate Prior Models"
        DirichletClassifier["DirichletClassifier<br/>Classification with<br/>Dirichlet-Multinomial"]
        GammaRegressor["GammaRegressor<br/>Count regression with<br/>Gamma-Poisson"]
    end
    
    subgraph "Bayesian Linear Regression"
        NormalRegressor["NormalRegressor<br/>Known variance<br/>Normal-Normal"]
        NormalInverseGammaRegressor["NormalInverseGammaRegressor<br/>Unknown variance<br/>Normal-Inverse-Gamma"]
    end
    
    subgraph "Advanced Models"
        BayesianGLM["BayesianGLM<br/>Generalized Linear Models<br/>with Laplace Approximation"]
    end
    
    LearnerInterface --> DirichletClassifier
    LearnerInterface --> GammaRegressor
    LearnerInterface --> NormalRegressor
    LearnerInterface --> NormalInverseGammaRegressor
    LearnerInterface --> BayesianGLM
```

**Estimator Hierarchy and Capabilities**

Sources: [bayesianbandits/_estimators.py:51-119](), [bayesianbandits/_estimators.py:299-361](), [bayesianbandits/_estimators.py:559-642]()

## Core Estimator Types

### Classification Models

The `DirichletClassifier` implements intercept-only multinomial classification using the Dirichlet-Multinomial conjugate prior model. It maintains separate posterior parameters for each unique feature value.

```mermaid
graph LR
    subgraph "DirichletClassifier Implementation"
        Input[X_context] --> FeatureExtract["X[:, 0].item()"]
        FeatureExtract --> AlphaLookup["known_alphas_[key]"]
        AlphaLookup --> PosteriorUpdate["alphas = prior + weighted_counts"]
        PosteriorUpdate --> Sample["dirichlet.rvs(alphas)"]
        Sample --> ClassProbs["Class probabilities"]
        
        Prior["alphas: Dict[int|str, float]"] --> AlphaLookup
        SampleWeights["sample_weight"] --> PosteriorUpdate
        LearningRate["learning_rate"] --> PosteriorUpdate
    end
```

**DirichletClassifier Data Flow**

The classifier groups observations by feature values and updates posterior Dirichlet parameters with optional importance weighting for adversarial bandit scenarios.

Sources: [bayesianbandits/_estimators.py:51-297](), [bayesianbandits/_estimators.py:222-250]()

### Regression Models

The `GammaRegressor` models count data using the Gamma-Poisson conjugate prior, making it suitable for click-through rates, conversion counts, and other discrete outcomes.

```mermaid
graph TB
    subgraph "Regression Model Comparison"
        GammaReg["GammaRegressor<br/>• Count data (Poisson likelihood)<br/>• Gamma prior on rate parameter<br/>• Intercept-only model"]
        NormalReg["NormalRegressor<br/>• Continuous data (Normal likelihood)<br/>• Normal prior on coefficients<br/>• Full linear model with features"]
        NormalInvGamma["NormalInverseGammaRegressor<br/>• Unknown variance extension<br/>• Normal-Inverse-Gamma prior<br/>• Multivariate-t posterior sampling"]
    end
    
    subgraph "Shared Capabilities"
        PartialFit["partial_fit() - Online learning"]
        SampleWeights["sample_weight support"]
        LearningRateDecay["learning_rate decay"]
        PosteriorSampling["sample() method"]
    end
    
    GammaReg --> PartialFit
    NormalReg --> PartialFit
    NormalInvGamma --> PartialFit
    
    GammaReg --> SampleWeights
    NormalReg --> SampleWeights
    NormalInvGamma --> SampleWeights
```

**Regression Model Architecture**

Sources: [bayesianbandits/_estimators.py:299-538](), [bayesianbandits/_estimators.py:559-901](), [bayesianbandits/_estimators.py:903-1241]()

## Implementation Patterns

### Conjugate Prior Updates

All estimators follow a consistent pattern for Bayesian updates with optional learning rate decay for non-stationary environments.

```mermaid
graph TB
    subgraph "Update Pattern"
        PriorParams["Prior Parameters<br/>alphas, mu, lambda, a, b"]
        ObservedData["Observed Data<br/>X, y, sample_weight"]
        LearningRate["learning_rate"]
        
        PriorParams --> Stack["Stack with weighted observations"]
        ObservedData --> Stack
        
        Stack --> DecayCalc["Apply decay: lr^(age_index)"]
        LearningRate --> DecayCalc
        
        DecayCalc --> PosteriorSum["Sum to get posterior params"]
        PosteriorSum --> PosteriorParams["Updated Parameters"]
        
        PosteriorParams --> Prediction["predict() - Posterior mean"]
        PosteriorParams --> Sampling["sample() - Posterior samples"]
    end
```

**Bayesian Update Mechanism**

This pattern enables recursive Bayesian estimation where recent observations can be weighted more heavily than historical data, implementing a form of Kalman filtering for bandit problems.

Sources: [bayesianbandits/_estimators.py:222-250](), [bayesianbandits/_estimators.py:429-460](), [bayesianbandits/_estimators.py:727-789]()

### Sample Weight Support

All estimators support importance sampling through the `sample_weight` parameter, enabling techniques like adversarial bandits and offline policy evaluation.

```mermaid
graph LR
    subgraph "Sample Weight Processing"
        RawWeights["sample_weight: Optional[NDArray]"]
        DefaultWeights["Default: ones(n_samples)"]
        WeightValidation["Validate shape matches X"]
        
        RawWeights --> Check{sample_weight is None?}
        Check -->|Yes| DefaultWeights
        Check -->|No| WeightValidation
        
        WeightValidation --> GroupBy["Group by X values"]
        DefaultWeights --> GroupBy
        
        GroupBy --> WeightedUpdate["weighted_obs = obs * weights"]
        WeightedUpdate --> PosteriorUpdate["Update posterior parameters"]
    end
```

**Sample Weight Integration**

The weighting mechanism allows for importance sampling corrections and enables the estimators to work with biased training data by reweighting observations according to their true importance.

Sources: [bayesianbandits/_estimators.py:225-241](), [bayesianbandits/_estimators.py:432-441](), [bayesianbandits/_estimators.py:739-748]()

## Linear Regression Models

### Dense vs Sparse Computation

The `NormalRegressor` and `NormalInverseGammaRegressor` support both dense and sparse matrix operations for high-dimensional feature spaces.

```mermaid
graph TB
    subgraph "Matrix Backend Selection"
        SparseFlag["sparse: bool parameter"]
        SparseFlag --> Check{sparse=True?}
        
        Check -->|Yes| SparseBackend["Sparse Backend"]
        Check -->|No| DenseBackend["Dense Backend"]
        
        SparseBackend --> CholmodCheck{CHOLMOD available?}
        CholmodCheck -->|Yes| Cholmod["CovViaSparsePrecision<br/>with CHOLMOD"]
        CholmodCheck -->|No| SuperLU["CovViaSparsePrecision<br/>with SuperLU"]
        
        DenseBackend --> ScipyLinalg["scipy.linalg.solve<br/>scipy.linalg.cholesky"]
        
        Cholmod --> SparseSampling["multivariate_normal_sample_from_sparse_covariance"]
        SuperLU --> SparseSampling
        ScipyLinalg --> DenseSampling["multivariate_normal.rvs"]
    end
```

**Matrix Computation Backends**

The sparse backend uses specialized algorithms for efficient computation with high-dimensional sparse feature matrices, automatically selecting the best available solver.

Sources: [bayesianbandits/_estimators.py:706-709](), [bayesianbandits/_sparse_bayesian_linear_regression.py:45-55](), [bayesianbandits/_sparse_bayesian_linear_regression.py:150-191]()

### Precision Matrix Updates

Linear regression models maintain precision matrices (inverse covariance) for efficient Bayesian updates.

```mermaid
graph TB
    subgraph "Precision Matrix Update"
        PriorPrecision["Prior: alpha * I"]
        NewData["X, y, sample_weight"]
        LearningRate["learning_rate decay"]
        
        PriorPrecision --> PriorDecay["prior_decay * cov_inv_"]
        LearningRate --> PriorDecay
        
        NewData --> EffectiveWeights["compute_effective_weights()"]
        EffectiveWeights --> WeightedX["X * sqrt(weights)"]
        
        WeightedX --> DataPrecision["beta * X_w.T @ X_w"]
        PriorDecay --> PrecisionSum["cov_inv = prior + data"]
        DataPrecision --> PrecisionSum
        
        PrecisionSum --> MeanSolve["solve_precision_weighted_mean()"]
        NewData --> LinearTerm["beta * X.T @ (y * weights)"]
        LinearTerm --> MeanSolve
        
        MeanSolve --> PosteriorMean["Updated coef_"]
        PrecisionSum --> PosteriorPrecision["Updated cov_inv_"]
    end
```

**Precision Matrix Computation**

This approach enables efficient online learning by maintaining the precision matrix and using specialized solvers for both dense and sparse cases.

Sources: [bayesianbandits/_estimators.py:750-788](), [bayesianbandits/_gaussian.py:104-129](), [bayesianbandits/_sparse_bayesian_linear_regression.py:231-281]()

## Advanced Features

### Learning Rate Decay

All estimators support learning rate decay for non-stationary environments where recent observations should be weighted more heavily.

```mermaid
graph LR
    subgraph "Decay Mechanism"
        ObsStack["Stacked observations<br/>[prior, obs1, obs2, ...]"]
        DecayIdx["Decay indices<br/>[n-1, n-2, ..., 1, 0]"]
        LearningRate["learning_rate^idx"]
        
        ObsStack --> Apply["Apply decay weights"]
        DecayIdx --> Apply
        LearningRate --> Apply
        
        Apply --> WeightedSum["Sum weighted observations"]
        WeightedSum --> PosteriorParams["Updated parameters"]
    end
```

**Learning Rate Implementation**

The decay mechanism implements a form of exponential forgetting where older observations have exponentially decreasing influence on the posterior.

Sources: [bayesianbandits/_estimators.py:247-249](), [bayesianbandits/_estimators.py:455-459](), [bayesianbandits/_estimators.py:750-756]()

### Model Persistence

Estimators support serialization through sklearn's standard mechanisms, with special handling for sparse matrix backends.

```mermaid
graph TB
    subgraph "Serialization Support"
        ModelState["Model Parameters<br/>coef_, cov_inv_, etc."]
        CachedProps["Cached Properties<br/>cov_, shape_"]
        
        ModelState --> Serialize["__getstate__()"]
        CachedProps --> Invalidate["Delete cached properties"]
        
        Invalidate --> Serialize
        Serialize --> Pickle["joblib.dump()"]
        
        Pickle --> Deserialize["joblib.load()"]
        Deserialize --> ModelRestore["Restored model"]
        ModelRestore --> LazyRecompute["Recompute cached properties"]
    end
```

**Model Persistence Architecture**

The serialization system handles the complex C objects used in sparse matrix computations by invalidating cached properties before serialization.

Sources: [bayesianbandits/_estimators.py:659-663](), [bayesianbandits/_estimators.py:1024-1028](), [bayesianbandits/_estimators.py:541-556]()

## Integration with Bandit Framework

### Learner Protocol Implementation

All estimators implement the `Learner` protocol required by the `Arm` class for bandit algorithms.

```mermaid
graph TB
    subgraph "Learner Protocol Methods"
        sample["sample(X, size=1)<br/>Thompson Sampling"]
        partial_fit["partial_fit(X, y, sample_weight)<br/>Online learning"]
        predict["predict(X)<br/>Point estimates"]
        decay["decay(X, decay_rate)<br/>Forgetting mechanism"]
    end
    
    subgraph "Bandit Integration"
        Arm["Arm class"]
        Policy["Policy (Thompson, UCB, etc)"]
        Agent["Agent classes"]
    end
    
    sample --> Policy
    partial_fit --> Arm
    predict --> Policy
    decay --> Agent
    
    Arm --> Agent
    Policy --> Agent
```

**Learner Protocol Integration**

The protocol ensures consistent interfaces across all estimator types while providing the uncertainty quantification needed for exploration-exploitation algorithms.

Sources: [bayesianbandits/_estimators.py:271-284](), [bayesianbandits/_estimators.py:510-526](), [bayesianbandits/_estimators.py:841-873]()

---

# Page: Classification and Regression Models

# Classification and Regression Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bayesianbandits/_estimators.py](bayesianbandits/_estimators.py)
- [bayesianbandits/_sparse_bayesian_linear_regression.py](bayesianbandits/_sparse_bayesian_linear_regression.py)
- [docs/generated/_autosummary/bayesianbandits.NormalInverseGammaRegressor.rst](docs/generated/_autosummary/bayesianbandits.NormalInverseGammaRegressor.rst)
- [docs/generated/_autosummary/bayesianbandits.NormalRegressor.rst](docs/generated/_autosummary/bayesianbandits.NormalRegressor.rst)
- [tests/test_estimators.py](tests/test_estimators.py)
- [tests/test_normal_estimators.py](tests/test_normal_estimators.py)
- [tests/test_solver_detection.py](tests/test_solver_detection.py)
- [tests/test_sparse_bayesian_linear_regression.py](tests/test_sparse_bayesian_linear_regression.py)

</details>



This document covers the core Bayesian estimators available in the bayesianbandits library for classification and regression tasks. These models serve as the foundational learners within the bandit framework, providing posterior distributions over model parameters that enable principled exploration and exploitation strategies.

For information about sparse matrix optimizations for high-dimensional problems, see [Sparse Matrix Support](#3.2). For advanced generalized linear models using Laplace approximation, see [Generalized Linear Models](#3.3).

## Model Overview

The bayesianbandits library provides four core estimator classes that implement conjugate prior Bayesian learning:

| Model | Task Type | Data Type | Prior Distribution | Likelihood |
|-------|-----------|-----------|-------------------|------------|
| `DirichletClassifier` | Classification | Categorical | Dirichlet | Multinomial |
| `GammaRegressor` | Regression | Count data | Gamma | Poisson |
| `NormalRegressor` | Regression | Continuous | Normal | Normal (known variance) |
| `NormalInverseGammaRegressor` | Regression | Continuous | Normal-Inverse-Gamma | Normal (unknown variance) |

## System Architecture

The estimators follow a consistent interface pattern and integrate with the broader bandit framework:

```mermaid
graph TB
    subgraph "Estimator Interface"
        Learner["Learner Protocol<br/>• sample()<br/>• partial_fit()<br/>• predict()<br/>• decay()"]
    end
    
    subgraph "Classification Models"
        DirichletClassifier["DirichletClassifier<br/>• alphas: Dict[class, float]<br/>• learning_rate: float<br/>• known_alphas_: Dict"]
    end
    
    subgraph "Regression Models"
        GammaRegressor["GammaRegressor<br/>• alpha: float<br/>• beta: float<br/>• coef_: Dict"]
        NormalRegressor["NormalRegressor<br/>• alpha: float<br/>• beta: float<br/>• coef_: NDArray<br/>• cov_inv_: NDArray"]
        NormalInverseGammaRegressor["NormalInverseGammaRegressor<br/>• mu: ArrayLike<br/>• lam: ArrayLike<br/>• a: float<br/>• b: float"]
    end
    
    subgraph "Core Features"
        SampleWeights["Sample Weights<br/>Importance sampling support"]
        LearningRate["Learning Rate<br/>Recursive Bayesian estimation"]
        SparseSupport["Sparse Matrix Support<br/>High-dimensional features"]
    end
    
    subgraph "Integration Points"
        Arm["Arm<br/>action_token + learner"]
        Policy["Policy<br/>Thompson Sampling, UCB, etc."]
    end
    
    Learner --> DirichletClassifier
    Learner --> GammaRegressor
    Learner --> NormalRegressor
    Learner --> NormalInverseGammaRegressor
    
    DirichletClassifier --> SampleWeights
    GammaRegressor --> SampleWeights
    NormalRegressor --> SampleWeights
    NormalInverseGammaRegressor --> SampleWeights
    
    DirichletClassifier --> LearningRate
    GammaRegressor --> LearningRate
    NormalRegressor --> LearningRate
    NormalInverseGammaRegressor --> LearningRate
    
    NormalRegressor --> SparseSupport
    NormalInverseGammaRegressor --> SparseSupport
    
    DirichletClassifier --> Arm
    GammaRegressor --> Arm
    NormalRegressor --> Arm
    NormalInverseGammaRegressor --> Arm
    
    Arm --> Policy
```

**Sources:** [bayesianbandits/_estimators.py:51-1226](), [bayesianbandits/_sparse_bayesian_linear_regression.py:1-337]()

## Classification Models

### DirichletClassifier

The `DirichletClassifier` implements an intercept-only Bayesian classifier using the Dirichlet-Multinomial conjugate prior model. It maintains separate posterior distributions for each discrete context value.

```mermaid
graph LR
    subgraph "DirichletClassifier Components"
        Prior["Prior: alphas Dict<br/>{class_1: α₁, class_2: α₂, ...}"]
        Posterior["Posterior: known_alphas_<br/>Dict[context] → [α₁', α₂', ...]"]
        Update["Update Rule<br/>α'ₖ = αₖ + Σ(weightᵢ × I[yᵢ=k])"]
    end
    
    subgraph "Methods"
        Fit["fit(X, y, sample_weight)"]
        PartialFit["partial_fit(X, y, sample_weight)"]
        Sample["sample(X, size) → NDArray"]
        PredictProba["predict_proba(X) → NDArray"]
        Decay["decay(X, decay_rate)"]
    end
    
    Prior --> Update
    Update --> Posterior
    Posterior --> Sample
    Posterior --> PredictProba
    
    Fit --> Update
    PartialFit --> Update
    Sample --> Posterior
    PredictProba --> Posterior
    Decay --> Posterior
```

**Key Features:**
- **Intercept-only**: Only supports single-feature contexts (`X.shape[1] == 1`)
- **Sample weights**: Supports importance sampling for adversarial scenarios
- **Learning rate**: Implements recursive Bayesian estimation with exponential decay
- **Context-specific**: Maintains separate posteriors for each unique context value

**Sources:** [bayesianbandits/_estimators.py:51-297](), [tests/test_estimators.py:24-461]()

## Regression Models

### GammaRegressor

The `GammaRegressor` implements a Bayesian model for count data using the Gamma-Poisson conjugate prior. It is designed for modeling event counts or rates.

```mermaid
graph LR
    subgraph "GammaRegressor Components"
        Prior["Prior: [α, β]<br/>Gamma(α, β)"]
        Posterior["Posterior: coef_<br/>Dict[context] → [α', β']"]
        Update["Update Rule<br/>α' = α + Σ(weightᵢ × countᵢ)<br/>β' = β + Σ(weightᵢ)"]
    end
    
    subgraph "Methods"
        Fit["fit(X, y, sample_weight)"]
        PartialFit["partial_fit(X, y, sample_weight)"]
        Sample["sample(X, size) → NDArray"]
        Predict["predict(X) → α'/β'"]
        Decay["decay(X, decay_rate)"]
    end
    
    Prior --> Update
    Update --> Posterior
    Posterior --> Sample
    Posterior --> Predict
    
    Fit --> Update
    PartialFit --> Update
    Sample --> Posterior
    Predict --> Posterior
    Decay --> Posterior
```

**Key Features:**
- **Count data**: Optimized for non-negative integer targets
- **Rate estimation**: Returns `alpha/beta` as the predicted rate
- **Conjugate updates**: Closed-form posterior updates
- **Context-specific**: Separate parameters for each context value

**Sources:** [bayesianbandits/_estimators.py:299-539](), [tests/test_estimators.py:496-861]()

### NormalRegressor

The `NormalRegressor` implements Bayesian linear regression with known noise variance. It supports both dense and sparse feature matrices for high-dimensional problems.

```mermaid
graph TB
    subgraph "NormalRegressor Architecture"
        Prior["Prior<br/>μ ~ N(0, α⁻¹I)<br/>σ² = β⁻¹ (known)"]
        Posterior["Posterior<br/>μ ~ N(μₙ, Σₙ)<br/>Σₙ⁻¹ = αI + βX'WX<br/>μₙ = Σₙ⁻¹βX'Wy"]
        
        DenseMode["Dense Mode<br/>numpy arrays<br/>scipy.linalg.solve"]
        SparseMode["Sparse Mode<br/>scipy.sparse arrays<br/>CHOLMOD/SuperLU"]
        
        WeightedUpdate["Weighted Update<br/>Effective weights:<br/>wᵢ = sample_weight × decay_factor"]
    end
    
    subgraph "Key Attributes"
        CoefAttr["coef_: NDArray<br/>Posterior mean"]
        CovInvAttr["cov_inv_: NDArray|csc_array<br/>Posterior precision"]
        CovAttr["cov_: Covariance<br/>Cached posterior covariance"]
    end
    
    Prior --> WeightedUpdate
    WeightedUpdate --> Posterior
    Posterior --> CoefAttr
    Posterior --> CovInvAttr
    Posterior --> CovAttr
    
    Posterior --> DenseMode
    Posterior --> SparseMode
```

**Key Features:**
- **Linear regression**: Full coefficient vector learning
- **Sparse support**: Efficient handling of high-dimensional sparse features
- **Weighted updates**: Sample weights with learning rate decay
- **Solver flexibility**: Automatic selection of CHOLMOD, SuperLU, or dense solvers

**Sources:** [bayesianbandits/_estimators.py:559-901](), [bayesianbandits/_sparse_bayesian_linear_regression.py:101-337]()

### NormalInverseGammaRegressor

The `NormalInverseGammaRegressor` extends `NormalRegressor` to handle unknown noise variance using the Normal-Inverse-Gamma conjugate prior.

```mermaid
graph TB
    subgraph "NormalInverseGammaRegressor Model"
        Prior["Prior<br/>μ ~ N(μ₀, (λσ²)⁻¹)<br/>σ² ~ InvGamma(a, b)"]
        Posterior["Posterior<br/>μ|σ² ~ N(μₙ, (λₙσ²)⁻¹)<br/>σ² ~ InvGamma(aₙ, bₙ)"]
        Marginal["Marginal<br/>μ ~ t(2aₙ, μₙ, bₙ/aₙ × λₙ⁻¹)"]
    end
    
    subgraph "Parameters"
        MuParam["mu: ArrayLike<br/>Prior mean"]
        LamParam["lam: ArrayLike|csc_array<br/>Prior precision matrix"]
        AParam["a: float<br/>Prior shape"]
        BParam["b: float<br/>Prior rate"]
    end
    
    subgraph "Posterior Attributes"
        CoefAttr["coef_: NDArray<br/>Posterior mean μₙ"]
        CovInvAttr["cov_inv_: NDArray|csc_array<br/>Posterior precision λₙ"]
        AAttr["a_: float<br/>Posterior shape aₙ"]
        BAttr["b_: float<br/>Posterior rate bₙ"]
    end
    
    Prior --> Posterior
    Posterior --> Marginal
    
    MuParam --> Prior
    LamParam --> Prior  
    AParam --> Prior
    BParam --> Prior
    
    Posterior --> CoefAttr
    Posterior --> CovInvAttr
    Posterior --> AAttr
    Posterior --> BAttr
```

**Key Features:**
- **Unknown variance**: Jointly learns coefficients and noise variance
- **Student-t sampling**: Marginal posterior follows multivariate t-distribution
- **Flexible priors**: Supports scalar, vector, and matrix prior specifications
- **Sparse compatibility**: Inherits sparse matrix support from `NormalRegressor`

**Sources:** [bayesianbandits/_estimators.py:903-1226](), [tests/test_normal_estimators.py:734-1071]()

## Common Interface Features

All estimators implement a consistent interface with shared functionality:

### Core Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `fit(X, y, sample_weight)` | Initial training | Features, targets, optional weights |
| `partial_fit(X, y, sample_weight)` | Incremental updates | Features, targets, optional weights |
| `predict(X)` | Point predictions | Features |
| `sample(X, size)` | Posterior sampling | Features, number of samples |
| `decay(X, decay_rate)` | Prior decay | Features, optional decay rate |

### Sample Weight Support

All models support sample weights for importance sampling and adversarial scenarios:

```python
# Importance sampling example
weights = np.array([2.0, 0.5, 1.0, 3.0])
model.fit(X, y, sample_weight=weights)
```

The weighted update formulas vary by model:
- **DirichletClassifier**: `α'ₖ = αₖ + Σ(weightᵢ × I[yᵢ=k])`
- **GammaRegressor**: `α' = α + Σ(weightᵢ × countᵢ), β' = β + Σ(weightᵢ)`
- **NormalRegressor**: Uses weighted design matrix `X'WX` and targets `X'Wy`

### Learning Rate and Decay

The `learning_rate` parameter enables recursive Bayesian estimation with exponential decay:

```python
# Decay factors for sequential data
decay_factors = [learning_rate^(n-i) for i in range(n)]
```

This transforms the models into non-stationary estimators suitable for changing environments.

**Sources:** [bayesianbandits/_estimators.py:222-296](), [bayesianbandits/_estimators.py:429-538](), [bayesianbandits/_estimators.py:728-901]()

## Integration with Bandit Framework

The estimators integrate seamlessly with the bandit framework through the `Arm` abstraction:

```mermaid
graph LR
    subgraph "Bandit Integration"
        Arm["Arm<br/>action_token + learner"]
        Agent["Agent/ContextualAgent<br/>Collection of arms"]
        Policy["Policy<br/>Thompson Sampling<br/>Upper Confidence Bound"]
    end
    
    subgraph "Estimator Usage"
        Sample["learner.sample(context)<br/>→ posterior samples"]
        Update["learner.partial_fit(context, reward)<br/>→ posterior update"]
        Predict["learner.predict(context)<br/>→ point estimate"]
    end
    
    Arm --> Agent
    Agent --> Policy
    Policy --> Sample
    Sample --> Policy
    Agent --> Update
    Policy --> Predict
```

This design enables the estimators to serve as the foundation for various bandit algorithms while maintaining model-specific optimizations and features.

**Sources:** [bayesianbandits/_estimators.py:1-50](), [tests/test_estimators.py:1-861]()

---

# Page: Sparse Matrix Support

# Sparse Matrix Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bayesianbandits/_estimators.py](bayesianbandits/_estimators.py)
- [bayesianbandits/_sparse_bayesian_linear_regression.py](bayesianbandits/_sparse_bayesian_linear_regression.py)
- [tests/test_estimators.py](tests/test_estimators.py)
- [tests/test_normal_estimators.py](tests/test_normal_estimators.py)
- [tests/test_solver_detection.py](tests/test_solver_detection.py)
- [tests/test_sparse_bayesian_linear_regression.py](tests/test_sparse_bayesian_linear_regression.py)

</details>



This document covers the sparse matrix capabilities in the bayesianbandits library, which enable efficient handling of high-dimensional problems where feature matrices and precision matrices are sparse. The system provides optimized implementations for Bayesian linear regression with sparse data structures, including specialized solvers and sampling algorithms.

For general information about the Bayesian estimators that use these sparse capabilities, see [Classification and Regression Models](#3.1). For details on preprocessing pipelines that may create sparse feature matrices, see [Preprocessing Pipelines](#4.2).

## Architecture Overview

The sparse matrix support is built around two main components: solver detection and specialized covariance handling. The system automatically detects available sparse solvers at import time and provides efficient implementations for matrix operations required by Bayesian linear regression.

```mermaid
graph TB
    subgraph "Solver Detection"
        ImportTime["Import-time Detection"]
        CHOLMOD["CHOLMOD Available?"]
        EnvVar["BB_NO_SUITESPARSE=1?"]
        SolverEnum["SparseSolver Enum"]
    end
    
    subgraph "Core Components"
        CovViaSparsePrecision["CovViaSparsePrecision"]
        MVNSampling["multivariate_normal_sample_from_sparse_covariance"]
        MVTSampling["multivariate_t_sample_from_sparse_covariance"]
    end
    
    subgraph "Estimator Integration"
        NormalRegressor["NormalRegressor(sparse=True)"]
        NormalInverseGammaRegressor["NormalInverseGammaRegressor(sparse=True)"]
    end
    
    ImportTime --> CHOLMOD
    CHOLMOD --> EnvVar
    EnvVar --> SolverEnum
    SolverEnum --> CovViaSparsePrecision
    CovViaSparsePrecision --> MVNSampling
    CovViaSparsePrecision --> MVTSampling
    CovViaSparsePrecision --> NormalRegressor
    CovViaSparsePrecision --> NormalInverseGammaRegressor
```

Sources: [bayesianbandits/_sparse_bayesian_linear_regression.py:1-337](), [bayesianbandits/_estimators.py:559-1141]()

## Solver Detection and Selection

The system supports two sparse linear algebra backends, with automatic detection at import time. The `SparseSolver` enum defines the available options, and the global `solver` variable determines which backend is used.

### Solver Hierarchy

```mermaid
graph TD
    Start["Module Import"]
    CheckCHOLMOD["Check sksparse.cholmod"]
    CheckEnvVar["Check BB_NO_SUITESPARSE"]
    UseCHOLMOD["solver = SparseSolver.CHOLMOD"]
    UseSUPERLU["solver = SparseSolver.SUPERLU"]
    
    Start --> CheckCHOLMOD
    CheckCHOLMOD -->|"Available"| CheckEnvVar
    CheckCHOLMOD -->|"Not Available"| UseSUPERLU
    CheckEnvVar -->|"0 or unset"| UseCHOLMOD
    CheckEnvVar -->|"1"| UseSUPERLU
```

The detection logic prioritizes CHOLMOD when available, as it provides superior performance for the symmetric positive definite matrices used in Bayesian linear regression. Users can force the use of SuperLU by setting the `BB_NO_SUITESPARSE` environment variable to `"1"`.

Sources: [bayesianbandits/_sparse_bayesian_linear_regression.py:34-65]()

### Solver Characteristics

| Solver | Library | Performance | Use Case |
|--------|---------|-------------|----------|
| CHOLMOD | sksparse | Best | Preferred when available |
| SuperLU | scipy.sparse | Good | Fallback when CHOLMOD unavailable |

Both solvers handle the core requirement of factorizing symmetric positive definite precision matrices, but CHOLMOD provides optimized algorithms specifically designed for this matrix structure.

Sources: [bayesianbandits/_sparse_bayesian_linear_regression.py:45-56]()

## Core Classes and Functionality

### CovViaSparsePrecision

The `CovViaSparsePrecision` class is the central component for handling sparse precision matrices. It implements the scipy `Covariance` interface while using sparse linear algebra internally.

```mermaid
graph LR
    subgraph "Input"
        PrecisionMatrix["csc_array precision matrix"]
    end
    
    subgraph "CovViaSparsePrecision"
        Constructor["__init__(prec, solver)"]
        Factorization["Matrix Factorization"]
        ColorizeMethod["colorize() method"]
        CovarianceProperty["covariance property"]
    end
    
    subgraph "Operations"
        Sampling["Sample Generation"]
        Inversion["Matrix Inversion"]
        LinearSolve["Linear System Solving"]
    end
    
    PrecisionMatrix --> Constructor
    Constructor --> Factorization
    Factorization --> ColorizeMethod
    Factorization --> CovarianceProperty
    ColorizeMethod --> Sampling
    CovarianceProperty --> Inversion
    Factorization --> LinearSolve
```

The class performs matrix factorization at construction time, storing the decomposition for efficient repeated operations. The specific factorization method depends on the selected solver.

Sources: [bayesianbandits/_sparse_bayesian_linear_regression.py:101-229]()

### Sampling Functions

Two specialized sampling functions provide efficient generation of random samples from multivariate distributions with sparse covariance structures:

- `multivariate_normal_sample_from_sparse_covariance`: Samples from multivariate normal distributions
- `multivariate_t_sample_from_sparse_covariance`: Samples from multivariate t distributions

Both functions use the "colorizing" approach, where standard normal samples are transformed using the sparse covariance structure.

Sources: [bayesianbandits/_sparse_bayesian_linear_regression.py:231-336]()

## Integration with Estimators

The sparse matrix support integrates seamlessly with the Bayesian linear regression estimators through the `sparse` parameter. When enabled, estimators use sparse data structures for precision matrices and specialized algorithms for matrix operations.

### NormalRegressor Integration

```mermaid
graph TB
    subgraph "NormalRegressor Configuration"
        SparseParam["sparse=True parameter"]
        InitMethod["_initialize_prior()"]
        CovInvSparse["cov_inv_ as csc_array"]
    end
    
    subgraph "Fit Process"
        FitHelper["_fit_helper()"]
        SparseWeights["Sparse diagonal weights"]
        PrecisionUpdate["Precision matrix update"]
        SolveMethod["solve_precision_weighted_mean()"]
    end
    
    subgraph "Sampling"
        SampleMethod["sample() method"]
        CovProperty["cov_ property"]
        SparseSampling["multivariate_normal_sample_from_sparse_covariance"]
    end
    
    SparseParam --> InitMethod
    InitMethod --> CovInvSparse
    CovInvSparse --> FitHelper
    FitHelper --> SparseWeights
    SparseWeights --> PrecisionUpdate
    PrecisionUpdate --> SolveMethod
    CovInvSparse --> SampleMethod
    SampleMethod --> CovProperty
    CovProperty --> SparseSampling
```

The `NormalRegressor` automatically handles sparse input data and maintains sparse precision matrices throughout the learning process. The `cov_` cached property creates a `CovViaSparsePrecision` instance when sparse mode is enabled.

Sources: [bayesianbandits/_estimators.py:559-901]()

### NormalInverseGammaRegressor Integration

The `NormalInverseGammaRegressor` extends sparse support to Bayesian linear regression with unknown variance. It follows the same pattern as `NormalRegressor` but includes additional variance parameter updates.

```mermaid
graph TB
    subgraph "Sparse Mode Components"
        PriorInit["Prior initialization with sparse lam"]
        CovInvUpdate["Precision matrix updates"]
        VarianceParams["Variance parameter tracking"]
        TSampling["Multivariate t sampling"]
    end
    
    subgraph "Matrix Operations"
        SparseLam["Sparse lambda (csc_array)"]
        SparseEye["Sparse identity matrices"]
        SparseDiags["Sparse diagonal matrices"]
    end
    
    SparseLam --> PriorInit
    SparseEye --> PriorInit
    SparseDiags --> PriorInit
    PriorInit --> CovInvUpdate
    CovInvUpdate --> VarianceParams
    VarianceParams --> TSampling
```

The estimator supports sparse prior covariance matrices through the `lam` parameter, which can be specified as a sparse array when `sparse=True`.

Sources: [bayesianbandits/_estimators.py:903-1141]()

## Performance Considerations

The sparse matrix support provides significant performance benefits for high-dimensional problems with sparse feature matrices. The key advantages include:

### Memory Efficiency

Sparse matrices store only non-zero elements, reducing memory usage dramatically for high-dimensional problems. The `csc_array` format is optimized for the column-oriented operations common in linear algebra.

### Computational Efficiency

Specialized algorithms avoid operations on zero elements, reducing computational complexity. CHOLMOD provides particularly efficient algorithms for symmetric positive definite matrices.

### Solver Performance Comparison

```mermaid
graph LR
    subgraph "Problem Size"
        Small["Small (< 1000 features)"]
        Medium["Medium (1000-10000 features)"]
        Large["Large (> 10000 features)"]
    end
    
    subgraph "Solver Performance"
        CHOLMODSmall["CHOLMOD: Good"]
        CHOLMODMedium["CHOLMOD: Excellent"]
        CHOLMODLarge["CHOLMOD: Excellent"]
        SuperLUSmall["SuperLU: Good"]
        SuperLUMedium["SuperLU: Good"]
        SuperLULarge["SuperLU: Good"]
    end
    
    Small --> CHOLMODSmall
    Small --> SuperLUSmall
    Medium --> CHOLMODMedium
    Medium --> SuperLUMedium
    Large --> CHOLMODLarge
    Large --> SuperLULarge
```

CHOLMOD's performance advantage becomes more pronounced with larger problem sizes, making it the preferred solver for production applications.

Sources: [bayesianbandits/_sparse_bayesian_linear_regression.py:595-598](), [tests/test_sparse_bayesian_linear_regression.py:1-167]()

## Usage Examples

### Basic Sparse Regression

```python
# Enable sparse mode
regressor = NormalRegressor(alpha=1.0, beta=1.0, sparse=True)

# Fit with sparse data
X_sparse = sp.csc_array(X)  # Convert to sparse format
regressor.fit(X_sparse, y)

# Sample from posterior
samples = regressor.sample(X_sparse, size=1000)
```

### Sparse Prior Specification

```python
# Use sparse prior covariance
n_features = 1000
prior_lam = sp.csc_array(sp.eye(n_features) * 0.1)

regressor = NormalInverseGammaRegressor(
    lam=prior_lam,
    sparse=True
)
```

The sparse parameter should be set to `True` when working with high-dimensional data where sparsity can be exploited for performance gains.

Sources: [tests/test_normal_estimators.py:46-51](), [tests/test_normal_estimators.py:755-757]()

# Sparse Matrix Support

This document covers the sparse matrix capabilities in the bayesianbandits library, which enable efficient handling of high-dimensional problems where feature matrices and precision matrices are sparse. The system provides optimized implementations for Bayesian linear regression with sparse data structures, including specialized solvers and sampling algorithms.

For general information about the Bayesian estimators that use these sparse capabilities, see [Classification and Regression Models](#3.1). For details on preprocessing pipelines that may create sparse feature matrices, see [Preprocessing Pipelines](#4.2).

## Architecture Overview

The sparse matrix support is built around two main components: solver detection and specialized covariance handling. The system automatically detects available sparse solvers at import time and provides efficient implementations for matrix operations required by Bayesian linear regression.

```mermaid
graph TB
    subgraph "Solver Detection"
        ImportTime["Import-time Detection"]
        CHOLMOD["CHOLMOD Available?"]
        EnvVar["BB_NO_SUITESPARSE=1?"]
        SolverEnum["SparseSolver Enum"]
    end
    
    subgraph "Core Components"
        CovViaSparsePrecision["CovViaSparsePrecision"]
        MVNSampling["multivariate_normal_sample_from_sparse_covariance"]
        MVTSampling["multivariate_t_sample_from_sparse_covariance"]
    end
    
    subgraph "Estimator Integration"
        NormalRegressor["NormalRegressor(sparse=True)"]
        NormalInverseGammaRegressor["NormalInverseGammaRegressor(sparse=True)"]
    end
    
    ImportTime --> CHOLMOD
    CHOLMOD --> EnvVar
    EnvVar --> SolverEnum
    SolverEnum --> CovViaSparsePrecision
    CovViaSparsePrecision --> MVNSampling
    CovViaSparsePrecision --> MVTSampling
    CovViaSparsePrecision --> NormalRegressor
    CovViaSparsePrecision --> NormalInverseGammaRegressor
```

Sources: [bayesianbandits/_sparse_bayesian_linear_regression.py:1-337](), [bayesianbandits/_estimators.py:559-1141]()

## Solver Detection and Selection

The system supports two sparse linear algebra backends, with automatic detection at import time. The `SparseSolver` enum defines the available options, and the global `solver` variable determines which backend is used.

### Solver Hierarchy

```mermaid
graph TD
    Start["Module Import"]
    CheckCHOLMOD["Check sksparse.cholmod"]
    CheckEnvVar["Check BB_NO_SUITESPARSE"]
    UseCHOLMOD["solver = SparseSolver.CHOLMOD"]
    UseSUPERLU["solver = SparseSolver.SUPERLU"]
    
    Start --> CheckCHOLMOD
    CheckCHOLMOD -->|"Available"| CheckEnvVar
    CheckCHOLMOD -->|"Not Available"| UseSUPERLU
    CheckEnvVar -->|"0 or unset"| UseCHOLMOD
    CheckEnvVar -->|"1"| UseSUPERLU
```

The detection logic prioritizes CHOLMOD when available, as it provides superior performance for the symmetric positive definite matrices used in Bayesian linear regression. Users can force the use of SuperLU by setting the `BB_NO_SUITESPARSE` environment variable to `"1"`.

Sources: [bayesianbandits/_sparse_bayesian_linear_regression.py:34-65]()

### Solver Characteristics

| Solver | Library | Performance | Use Case |
|--------|---------|-------------|----------|
| CHOLMOD | sksparse | Best | Preferred when available |
| SuperLU | scipy.sparse | Good | Fallback when CHOLMOD unavailable |

Both solvers handle the core requirement of factorizing symmetric positive definite precision matrices, but CHOLMOD provides optimized algorithms specifically designed for this matrix structure.

Sources: [bayesianbandits/_sparse_bayesian_linear_regression.py:45-56]()

## Core Classes and Functionality

### CovViaSparsePrecision

The `CovViaSparsePrecision` class is the central component for handling sparse precision matrices. It implements the scipy `Covariance` interface while using sparse linear algebra internally.

```mermaid
graph LR
    subgraph "Input"
        PrecisionMatrix["csc_array precision matrix"]
    end
    
    subgraph "CovViaSparsePrecision"
        Constructor["__init__(prec, solver)"]
        Factorization["Matrix Factorization"]
        ColorizeMethod["colorize() method"]
        CovarianceProperty["covariance property"]
    end
    
    subgraph "Operations"
        Sampling["Sample Generation"]
        Inversion["Matrix Inversion"]
        LinearSolve["Linear System Solving"]
    end
    
    PrecisionMatrix --> Constructor
    Constructor --> Factorization
    Factorization --> ColorizeMethod
    Factorization --> CovarianceProperty
    ColorizeMethod --> Sampling
    CovarianceProperty --> Inversion
    Factorization --> LinearSolve
```

The class performs matrix factorization at construction time, storing the decomposition for efficient repeated operations. The specific factorization method depends on the selected solver.

Sources: [bayesianbandits/_sparse_bayesian_linear_regression.py:101-229]()

### Sampling Functions

Two specialized sampling functions provide efficient generation of random samples from multivariate distributions with sparse covariance structures:

- `multivariate_normal_sample_from_sparse_covariance`: Samples from multivariate normal distributions
- `multivariate_t_sample_from_sparse_covariance`: Samples from multivariate t distributions

Both functions use the "colorizing" approach, where standard normal samples are transformed using the sparse covariance structure.

Sources: [bayesianbandits/_sparse_bayesian_linear_regression.py:231-336]()

## Integration with Estimators

The sparse matrix support integrates seamlessly with the Bayesian linear regression estimators through the `sparse` parameter. When enabled, estimators use sparse data structures for precision matrices and specialized algorithms for matrix operations.

### NormalRegressor Integration

```mermaid
graph TB
    subgraph "NormalRegressor Configuration"
        SparseParam["sparse=True parameter"]
        InitMethod["_initialize_prior()"]
        CovInvSparse["cov_inv_ as csc_array"]
    end
    
    subgraph "Fit Process"
        FitHelper["_fit_helper()"]
        SparseWeights["Sparse diagonal weights"]
        PrecisionUpdate["Precision matrix update"]
        SolveMethod["solve_precision_weighted_mean()"]
    end
    
    subgraph "Sampling"
        SampleMethod["sample() method"]
        CovProperty["cov_ property"]
        SparseSampling["multivariate_normal_sample_from_sparse_covariance"]
    end
    
    SparseParam --> InitMethod
    InitMethod --> CovInvSparse
    CovInvSparse --> FitHelper
    FitHelper --> SparseWeights
    SparseWeights --> PrecisionUpdate
    PrecisionUpdate --> SolveMethod
    CovInvSparse --> SampleMethod
    SampleMethod --> CovProperty
    CovProperty --> SparseSampling
```

The `NormalRegressor` automatically handles sparse input data and maintains sparse precision matrices throughout the learning process. The `cov_` cached property creates a `CovViaSparsePrecision` instance when sparse mode is enabled.

Sources: [bayesianbandits/_estimators.py:559-901]()

### NormalInverseGammaRegressor Integration

The `NormalInverseGammaRegressor` extends sparse support to Bayesian linear regression with unknown variance. It follows the same pattern as `NormalRegressor` but includes additional variance parameter updates.

```mermaid
graph TB
    subgraph "Sparse Mode Components"
        PriorInit["Prior initialization with sparse lam"]
        CovInvUpdate["Precision matrix updates"]
        VarianceParams["Variance parameter tracking"]
        TSampling["Multivariate t sampling"]
    end
    
    subgraph "Matrix Operations"
        SparseLam["Sparse lambda (csc_array)"]
        SparseEye["Sparse identity matrices"]
        SparseDiags["Sparse diagonal matrices"]
    end
    
    SparseLam --> PriorInit
    SparseEye --> PriorInit
    SparseDiags --> PriorInit
    PriorInit --> CovInvUpdate
    CovInvUpdate --> VarianceParams
    VarianceParams --> TSampling
```

The estimator supports sparse prior covariance matrices through the `lam` parameter, which can be specified as a sparse array when `sparse=True`.

Sources: [bayesianbandits/_estimators.py:903-1141]()

## Performance Considerations

The sparse matrix support provides significant performance benefits for high-dimensional problems with sparse feature matrices. The key advantages include:

### Memory Efficiency

Sparse matrices store only non-zero elements, reducing memory usage dramatically for high-dimensional problems. The `csc_array` format is optimized for the column-oriented operations common in linear algebra.

### Computational Efficiency

Specialized algorithms avoid operations on zero elements, reducing computational complexity. CHOLMOD provides particularly efficient algorithms for symmetric positive definite matrices.

### Solver Performance Comparison

```mermaid
graph LR
    subgraph "Problem Size"
        Small["Small (< 1000 features)"]
        Medium["Medium (1000-10000 features)"]
        Large["Large (> 10000 features)"]
    end
    
    subgraph "Solver Performance"
        CHOLMODSmall["CHOLMOD: Good"]
        CHOLMODMedium["CHOLMOD: Excellent"]
        CHOLMODLarge["CHOLMOD: Excellent"]
        SuperLUSmall["SuperLU: Good"]
        SuperLUMedium["SuperLU: Good"]
        SuperLULarge["SuperLU: Good"]
    end
    
    Small --> CHOLMODSmall
    Small --> SuperLUSmall
    Medium --> CHOLMODMedium
    Medium --> SuperLUMedium
    Large --> CHOLMODLarge
    Large --> SuperLULarge
```

CHOLMOD's performance advantage becomes more pronounced with larger problem sizes, making it the preferred solver for production applications.

Sources: [bayesianbandits/_sparse_bayesian_linear_regression.py:595-598](), [tests/test_sparse_bayesian_linear_regression.py:1-167]()

## Usage Examples

### Basic Sparse Regression

```python
# Enable sparse mode
regressor = NormalRegressor(alpha=1.0, beta=1.0, sparse=True)

# Fit with sparse data
X_sparse = sp.csc_array(X)  # Convert to sparse format
regressor.fit(X_sparse, y)

# Sample from posterior
samples = regressor.sample(X_sparse, size=1000)
```

### Sparse Prior Specification

```python
# Use sparse prior covariance
n_features = 1000
prior_lam = sp.csc_array(sp.eye(n_features) * 0.1)

regressor = NormalInverseGammaRegressor(
    lam=prior_lam,
    sparse=True
)
```

The sparse parameter should be set to `True` when working with high-dimensional data where sparsity can be exploited for performance gains.

Sources: [tests/test_normal_estimators.py:46-51](), [tests/test_normal_estimators.py:755-757]()

---

# Page: Generalized Linear Models

# Generalized Linear Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bayesianbandits/_estimators.py](bayesianbandits/_estimators.py)
- [bayesianbandits/_gaussian.py](bayesianbandits/_gaussian.py)
- [bayesianbandits/_sparse_bayesian_linear_regression.py](bayesianbandits/_sparse_bayesian_linear_regression.py)
- [docs/generated/_autosummary/bayesianbandits.BayesianGLM.rst](docs/generated/_autosummary/bayesianbandits.BayesianGLM.rst)
- [docs/generated/_autosummary/bayesianbandits.LaplaceApproximator.rst](docs/generated/_autosummary/bayesianbandits.LaplaceApproximator.rst)
- [tests/test_bayesian_glm.py](tests/test_bayesian_glm.py)
- [tests/test_estimators.py](tests/test_estimators.py)
- [tests/test_gaussian_posterior_laplace.py](tests/test_gaussian_posterior_laplace.py)
- [tests/test_link_functions.py](tests/test_link_functions.py)

</details>



This document covers the Generalized Linear Model (GLM) implementation in bayesianbandits, specifically the `BayesianGLM` class and its associated `LaplaceApproximator`. These components enable Bayesian inference for non-Gaussian likelihoods using efficient posterior approximation methods.

For basic linear regression with Gaussian likelihoods, see [Classification and Regression Models](#3.1). For sparse matrix support used by GLMs, see [Sparse Matrix Support](#3.2).

## System Architecture

The GLM system consists of three main components: the `BayesianGLM` estimator, posterior approximation methods, and link functions that connect linear predictors to response distributions.

```mermaid
graph TB
    BayesianGLM["BayesianGLM<br/>Main GLM Class"]
    LaplaceApproximator["LaplaceApproximator<br/>IRLS Algorithm"]
    
    subgraph "Link Functions"
        logit_link["logit_link_and_derivative()<br/>Logistic Regression"]
        log_link["log_link_and_derivative()<br/>Poisson Regression"]
    end
    
    subgraph "Core Algorithm"
        update_gaussian_posterior_laplace["update_gaussian_posterior_laplace()<br/>Main IRLS Loop"]
        compute_glm_weights["compute_glm_weights_and_working_response()<br/>Weight Computation"]
        solve_precision["solve_precision_weighted_mean()<br/>Linear System Solver"]
    end
    
    BayesianGLM --> LaplaceApproximator
    LaplaceApproximator --> update_gaussian_posterior_laplace
    update_gaussian_posterior_laplace --> logit_link
    update_gaussian_posterior_laplace --> log_link
    update_gaussian_posterior_laplace --> compute_glm_weights
    update_gaussian_posterior_laplace --> solve_precision
```

**Sources:** [bayesianbandits/_estimators.py:1223-1400](), [bayesianbandits/_gaussian.py:338-382](), [bayesianbandits/_gaussian.py:152-320]()

## BayesianGLM Class

The `BayesianGLM` class extends `NormalRegressor` to support non-Gaussian likelihoods through link functions and posterior approximation. It maintains the same interface as other bayesianbandits estimators while internally using iteratively reweighted least squares (IRLS).

```mermaid
classDiagram
    class BayesianGLM {
        +alpha: float
        +link: LinkFunction
        +approximator: PosteriorApproximator
        +sparse: bool
        +learning_rate: float
        +coef_: ArrayType
        +cov_inv_: ArrayType
        +fit(X, y, sample_weight)
        +partial_fit(X, y, sample_weight)
        +predict(X)
        +sample(X, size)
        +decay(X, decay_rate)
    }
    
    class NormalRegressor {
        +coef_: ArrayType
        +cov_inv_: ArrayType
        +fit(X, y, sample_weight)
        +partial_fit(X, y, sample_weight)
        +predict(X)
        +sample(X, size)
        +decay(X, decay_rate)
    }
    
    class LaplaceApproximator {
        +n_iter: int
        +tol: float
        +update_posterior(X, y, prior_mean, prior_precision, link, sample_weight, learning_rate, sparse)
    }
    
    BayesianGLM --|> NormalRegressor
    BayesianGLM --> LaplaceApproximator
```

**Sources:** [bayesianbandits/_estimators.py:1223-1400](), [bayesianbandits/_gaussian.py:338-382]()

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `alpha` | `float` | Prior precision for regression coefficients |
| `link` | `LinkFunction` | Link function: `"logit"` or `"log"` |
| `approximator` | `PosteriorApproximator` | Posterior approximation method (default: `LaplaceApproximator`) |
| `sparse` | `bool` | Whether to use sparse matrix operations |
| `learning_rate` | `float` | Decay factor for prior influence in online learning |

**Sources:** [bayesianbandits/_estimators.py:1223-1270]()

### Supported Link Functions

The `BayesianGLM` supports two link functions for common GLM applications:

- **Logit Link** (`"logit"`): For binary classification problems where responses are in [0,1]
- **Log Link** (`"log"`): For count data problems where responses are non-negative integers

**Sources:** [bayesianbandits/_gaussian.py:90-107]()

## Laplace Approximation

The `LaplaceApproximator` implements the Laplace approximation using Iteratively Reweighted Least Squares (IRLS). This method finds the Maximum A Posteriori (MAP) estimate and approximates the posterior as Gaussian with covariance equal to the inverse Hessian.

```mermaid
graph TB
    subgraph "IRLS Algorithm Flow"
        start["Initialize at Prior Mean"]
        linear_pred["Compute Linear Predictor<br/>η = X @ coef"]
        link_eval["Evaluate Link Function<br/>μ, dμ/dη = link(η)"]
        weights["Compute GLM Weights<br/>W = dμ/dη"]
        working_resp["Compute Working Response<br/>z = η + (y - μ) / (dμ/dη)"]
        precision["Update Precision<br/>H = prior_precision + X'WX"]
        mean_update["Update Mean<br/>coef = H⁻¹(prior_η + X'Wz)"]
        convergence{"Converged?"}
        
        start --> linear_pred
        linear_pred --> link_eval
        link_eval --> weights
        weights --> working_resp
        working_resp --> precision
        precision --> mean_update
        mean_update --> convergence
        convergence -->|No| linear_pred
        convergence -->|Yes| end_node["Return MAP and Hessian"]
    end
```

**Sources:** [bayesianbandits/_gaussian.py:152-320]()

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `n_iter` | `int` | `5` | Maximum number of IRLS iterations |
| `tol` | `float` | `1e-4` | Convergence tolerance for coefficient change |

**Sources:** [bayesianbandits/_gaussian.py:354-357]()

### Mathematical Foundation

The Laplace approximation solves the optimization problem:

```
θ_MAP = argmax p(θ|y,X) = argmax [log p(y|X,θ) + log p(θ)]
```

The posterior is then approximated as:

```
p(θ|y,X) ≈ N(θ|θ_MAP, H⁻¹)
```

where `H` is the Hessian of the negative log-posterior at `θ_MAP`.

**Sources:** [bayesianbandits/_gaussian.py:172-198]()

## Link Functions Implementation

Link functions connect the linear predictor to the response distribution's mean parameter. Each link function returns both the transformed mean and its derivative.

```mermaid
graph LR
    subgraph "Logit Link"
        eta1["Linear Predictor η"]
        logit_func["μ = sigmoid(η)<br/>dμ/dη = μ(1-μ)"]
        mu1["Mean μ ∈ [0,1]"]
        
        eta1 --> logit_func
        logit_func --> mu1
    end
    
    subgraph "Log Link"
        eta2["Linear Predictor η"]
        log_func["μ = exp(η)<br/>dμ/dη = μ"]
        mu2["Mean μ > 0"]
        
        eta2 --> log_func
        log_func --> mu2
    end
```

**Sources:** [bayesianbandits/_gaussian.py:90-107]()

### Link Function Interface

Both link functions follow the same interface pattern:

```python
def link_and_derivative(eta: NDArray[np.float64]) -> LinkOutput:
    """
    Returns:
        LinkOutput(mu, d_mu_d_eta)
    """
```

The `LinkOutput` is a named tuple containing:
- `mu`: Mean parameter values
- `d_mu_d_eta`: Derivative of mean with respect to linear predictor

**Sources:** [bayesianbandits/_gaussian.py:17-23]()

## Usage Examples

### Basic Binary Classification

```python
from bayesianbandits import BayesianGLM, LaplaceApproximator

# Configure for logistic regression
clf = BayesianGLM(
    alpha=0.1,
    link="logit",
    approximator=LaplaceApproximator(n_iter=10)
)

# Fit model
clf.fit(X_train, y_binary)

# Make probabilistic predictions
probabilities = clf.predict(X_test)

# Sample from posterior
posterior_samples = clf.sample(X_test, size=100)
```

### Count Data Regression

```python
# Configure for Poisson regression
count_model = BayesianGLM(
    alpha=0.01,
    link="log",
    approximator=LaplaceApproximator(n_iter=5)
)

# Fit to count data
count_model.fit(X_features, y_counts)

# Predict expected counts
expected_counts = count_model.predict(X_new)
```

**Sources:** [tests/test_bayesian_glm.py:116-141](), [tests/test_bayesian_glm.py:143-163]()

### Online Learning with Decay

```python
# Configure for streaming updates
streaming_clf = BayesianGLM(
    alpha=0.1,
    link="logit",
    learning_rate=0.9,  # Decay factor
    approximator=LaplaceApproximator(n_iter=3)
)

# Initial batch
streaming_clf.fit(X_initial, y_initial)

# Stream new data
for X_batch, y_batch in data_stream:
    streaming_clf.partial_fit(X_batch, y_batch)
    
    # Optionally decay prior influence
    streaming_clf.decay(X_batch, decay_rate=0.95)
```

**Sources:** [tests/test_bayesian_glm.py:196-221]()

## Advanced Features

### Sparse Matrix Support

The `BayesianGLM` supports sparse matrices for high-dimensional problems:

```python
import scipy.sparse as sp

# Use sparse matrices
X_sparse = sp.csc_array(X_dense)
clf_sparse = BayesianGLM(
    alpha=0.1,
    link="logit",
    sparse=True  # Enable sparse operations
)
clf_sparse.fit(X_sparse, y)
```

The sparse implementation uses the same solver infrastructure as `NormalRegressor`, automatically selecting between CHOLMOD, UMFPACK, or SuperLU based on availability.

**Sources:** [bayesianbandits/_estimators.py:1346-1354](), [bayesianbandits/_sparse_bayesian_linear_regression.py:45-56]()

### Sample Weights and Importance Sampling

All GLM methods support sample weights for importance sampling:

```python
# Importance weights for biased sampling
weights = compute_importance_weights(y_observed, sampling_probabilities)

clf.fit(X, y, sample_weight=weights)
clf.partial_fit(X_new, y_new, sample_weight=weights_new)
```

Sample weights interact correctly with the learning rate decay mechanism for online learning scenarios.

**Sources:** [tests/test_bayesian_glm.py:363-394]()

### Convergence Control

The `LaplaceApproximator` provides fine-grained control over convergence:

```python
# High precision for batch learning
precise_approx = LaplaceApproximator(n_iter=50, tol=1e-8)

# Fast updates for online learning  
fast_approx = LaplaceApproximator(n_iter=1)

# Balanced approach for minibatch learning
balanced_approx = LaplaceApproximator(n_iter=5, tol=1e-4)
```

**Sources:** [tests/test_bayesian_glm.py:508-533]()

## Performance Considerations

### Iteration Count Guidelines

| Use Case | Recommended `n_iter` | Rationale |
|----------|---------------------|-----------|
| Online learning | 1-3 | Fast updates, previous posterior as warm start |
| Minibatch learning | 3-5 | Balance between speed and accuracy |
| Batch learning | 10-20 | Full convergence for best accuracy |

### Computational Complexity

The GLM implementation has the following computational complexity per iteration:
- Dense matrices: O(n·p² + p³) where n=samples, p=features
- Sparse matrices: O(nnz·p + p³) where nnz=non-zero entries

The sparse implementation provides significant speedups for high-dimensional problems with sparse feature matrices.

**Sources:** [bayesianbandits/_gaussian.py:231-244](), [bayesianbandits/_sparse_bayesian_linear_regression.py:101-230]()

---

# Page: Feature Engineering

# Feature Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bayesianbandits/_arm_featurizer.py](bayesianbandits/_arm_featurizer.py)
- [bayesianbandits/featurizers/__init__.py](bayesianbandits/featurizers/__init__.py)
- [bayesianbandits/featurizers/_arm_column.py](bayesianbandits/featurizers/_arm_column.py)
- [bayesianbandits/featurizers/_function.py](bayesianbandits/featurizers/_function.py)
- [bayesianbandits/pipelines/_agent.py](bayesianbandits/pipelines/_agent.py)
- [bayesianbandits/policies/_epsilon_greedy.py](bayesianbandits/policies/_epsilon_greedy.py)
- [tests/test_arm_column_featurizer.py](tests/test_arm_column_featurizer.py)
- [tests/test_arm_featurizer.py](tests/test_arm_featurizer.py)

</details>



This document covers the feature engineering capabilities in the bayesianbandits library, focusing on transforming context and action information into appropriate feature representations for shared model bandits. The system provides both arm-level featurizers for contextual bandits and agent-level preprocessing pipelines.

For information about the Bayesian estimators that consume these features, see [Bayesian Estimators](#3). For details on agent types and their usage patterns, see [Agent Types](#2.2).

## Core Abstractions

The feature engineering system is built around the `ArmFeaturizer` protocol, which defines how context features are transformed based on action tokens in shared model bandits. This enables efficient batch processing where a single model can handle multiple arm-context pairs.

### ArmFeaturizer Protocol

The `ArmFeaturizer` abstract base class provides the interface for vectorized arm feature transformation:

```mermaid
graph TB
    subgraph "ArmFeaturizer Interface"
        ArmFeaturizer["ArmFeaturizer&lt;TokenType&gt;"]
        transform["transform(X, action_tokens)"]
        
        ArmFeaturizer --> transform
    end
    
    subgraph "Input Processing"
        X["X: Sized<br/>(n_contexts, n_features)"]
        tokens["action_tokens: Sequence&lt;TokenType&gt;<br/>(n_arms)"]
        
        X --> transform
        tokens --> transform
    end
    
    subgraph "Output Format"
        output["X_transformed<br/>(n_contexts * n_arms, n_features_out)"]
        stacked["Stacked format:<br/>• Rows 0:n_contexts → arm 0<br/>• Rows n_contexts:2*n_contexts → arm 1<br/>• etc."]
        
        transform --> output
        output --> stacked
    end
```

Sources: [bayesianbandits/_arm_featurizer.py:18-69]()

The key design principle is that features are "stacked" such that each context is repeated for each arm, with arm-specific features appended. This allows a single model to process all arm-context pairs efficiently.

## Built-in Featurizers

The library provides two concrete implementations of `ArmFeaturizer` for common use cases:

### ArmColumnFeaturizer

The `ArmColumnFeaturizer` appends arm tokens as an additional column to context features, enabling integration with sklearn transformers:

```mermaid
graph LR
    subgraph "Input"
        X_in["X: (2, 2)<br/>[[1, 2],<br/> [3, 4]]"]
        tokens_in["action_tokens: [0, 1, 2]"]
    end
    
    subgraph "ArmColumnFeaturizer"
        tile["Tile contexts<br/>for each arm"]
        append["Append arm tokens<br/>as column"]
    end
    
    subgraph "Output"
        X_out["X_transformed: (6, 3)<br/>[[1, 2, 0],<br/> [3, 4, 0],<br/> [1, 2, 1],<br/> [3, 4, 1],<br/> [1, 2, 2],<br/> [3, 4, 2]]"]
    end
    
    X_in --> tile
    tokens_in --> append
    tile --> append
    append --> X_out
```

Sources: [bayesianbandits/featurizers/_arm_column.py:17-162]()

Key features:
- Preserves pandas DataFrame structure when input is a DataFrame
- Supports arbitrary token types (int, float, str, etc.)
- Configurable column name via `column_name` parameter
- Handles empty action tokens gracefully

### FunctionArmFeaturizer

The `FunctionArmFeaturizer` wraps user-provided functions to create custom featurizers:

```mermaid
graph TB
    subgraph "User Function"
        func["func(X, action_tokens)<br/>→ 3D array<br/>(n_contexts, n_features_out, n_arms)"]
    end
    
    subgraph "FunctionArmFeaturizer"
        wrapper["FunctionArmFeaturizer(func)"]
        validate["Validate 3D output<br/>dimensions"]
        reshape["Reshape to stacked format<br/>(n_contexts * n_arms, n_features_out)"]
        
        wrapper --> validate
        validate --> reshape
    end
    
    subgraph "Common Patterns"
        onehot["One-hot encoding<br/>for discrete actions"]
        polynomial["Polynomial features<br/>for continuous actions"]
        interaction["Context-action<br/>interactions"]
        
        func --> onehot
        func --> polynomial
        func --> interaction
    end
    
    func --> wrapper
```

Sources: [bayesianbandits/featurizers/_function.py:14-131]()

The function must return a 3D array with shape `(n_contexts, n_features_out, n_arms)`, which is then reshaped to the standard stacked format.

## Agent-level Preprocessing

The `AgentPipeline` system enables preprocessing at the agent level using sklearn-compatible transformers:

### Pipeline Architecture

```mermaid
graph LR
    subgraph "Input Processing"
        raw_input["Raw Input<br/>(any format)"]
        steps["Preprocessing Steps<br/>[(name, transformer), ...]"]
    end
    
    subgraph "AgentPipeline Factory"
        factory["AgentPipeline(steps, final_agent)"]
        contextual_check{"Is ContextualAgent?"}
        
        factory --> contextual_check
    end
    
    subgraph "Pipeline Types"
        contextual_pipeline["ContextualAgentPipeline<br/>Transforms X before agent"]
        noncontextual_pipeline["NonContextualAgentPipeline<br/>No transformation needed"]
        
        contextual_check -->|Yes| contextual_pipeline
        contextual_check -->|No| noncontextual_pipeline
    end
    
    subgraph "Agent Delegation"
        wrapped_agent["Wrapped Agent<br/>pull(), update(), etc."]
        
        contextual_pipeline --> wrapped_agent
        noncontextual_pipeline --> wrapped_agent
    end
    
    raw_input --> steps
    steps --> factory
```

Sources: [bayesianbandits/pipelines/_agent.py:414-478]()

### Preprocessing Pipeline Flow

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as "ContextualAgentPipeline"
    participant Transformers as "Preprocessing Steps"
    participant Agent as "Wrapped Agent"
    
    User->>Pipeline: pull(X_raw)
    Pipeline->>Transformers: transform(X_raw)
    Transformers-->>Pipeline: X_transformed
    Pipeline->>Agent: pull(X_transformed)
    Agent-->>Pipeline: selected_arms
    Pipeline-->>User: selected_arms
    
    User->>Pipeline: update(X_raw, y)
    Pipeline->>Transformers: transform(X_raw)
    Transformers-->>Pipeline: X_transformed
    Pipeline->>Agent: update(X_transformed, y)
```

Sources: [bayesianbandits/pipelines/_agent.py:122-167]()

Key constraints:
- All transformers must be either stateless or pre-fitted
- No fitting occurs during online learning
- Common stateless transformers: `FunctionTransformer`, `FeatureHasher`, `HashingVectorizer`
- Stateful transformers like `StandardScaler` must be fit on historical data first

## Integration with sklearn

The feature engineering system is designed for seamless integration with sklearn's preprocessing ecosystem:

### ColumnTransformer Integration

```mermaid
graph TB
    subgraph "Data Flow"
        context["Context Features<br/>[feature1, feature2]"]
        arm_column["ArmColumnFeaturizer<br/>Append arm tokens"]
        combined["Combined Features<br/>[feature1, feature2, arm_token]"]
        
        context --> arm_column
        arm_column --> combined
    end
    
    subgraph "ColumnTransformer"
        ct["ColumnTransformer"]
        context_transform["Context Processing<br/>StandardScaler([0, 1])"]
        arm_transform["Arm Processing<br/>OneHotEncoder([2])"]
        
        combined --> ct
        ct --> context_transform
        ct --> arm_transform
    end
    
    subgraph "Final Features"
        final["Final Feature Matrix<br/>[scaled_features, one_hot_arms]"]
        
        context_transform --> final
        arm_transform --> final
    end
```

Sources: [bayesianbandits/featurizers/_arm_column.py:50-84](), [tests/test_arm_column_featurizer.py:162-186]()

### Common Transformation Patterns

| Pattern | Implementation | Use Case |
|---------|----------------|----------|
| Discrete Arms | `ArmColumnFeaturizer` + `OneHotEncoder` | Categorical actions (products, ads) |
| Continuous Arms | `ArmColumnFeaturizer` + `PolynomialFeatures` | Continuous actions (prices, doses) |
| Custom Features | `FunctionArmFeaturizer` | Domain-specific transformations |
| Context Preprocessing | `AgentPipeline` | Text vectorization, scaling |

Sources: [bayesianbandits/featurizers/_arm_column.py:45-84](), [tests/test_arm_column_featurizer.py:187-207]()

## Advanced Usage Patterns

### Pandas DataFrame Support

The `ArmColumnFeaturizer` preserves DataFrame structure and column names when working with pandas:

```python
# Input DataFrame
df = pd.DataFrame({'user_age': [25, 30], 'user_income': [50000, 60000]})

# Transform with arm tokens
featurizer = ArmColumnFeaturizer(column_name='product_id')
df_with_arms = featurizer.transform(df, action_tokens=['A', 'B', 'C'])

# Result: DataFrame with columns ['user_age', 'user_income', 'product_id']
```

Sources: [bayesianbandits/featurizers/_arm_column.py:71-84]()

### High-dimensional Feature Engineering

For large action spaces, the system supports efficient sparse operations:

```mermaid
graph LR
    subgraph "High-dimensional Context"
        sparse_context["Sparse Context<br/>(n_contexts, n_features)"]
        large_action_space["Large Action Space<br/>(n_arms >> 1000)"]
    end
    
    subgraph "Efficient Processing"
        function_featurizer["FunctionArmFeaturizer<br/>Custom sparse operations"]
        sparse_output["Sparse Output<br/>Memory efficient"]
    end
    
    subgraph "Model Integration"
        bayesian_glm["BayesianGLM<br/>Sparse matrix support"]
        sparse_precision["Sparse precision<br/>matrix operations"]
    end
    
    sparse_context --> function_featurizer
    large_action_space --> function_featurizer
    function_featurizer --> sparse_output
    sparse_output --> bayesian_glm
    bayesian_glm --> sparse_precision
```

Sources: [bayesianbandits/featurizers/_function.py:53-73]()

### Error Handling and Validation

The system provides comprehensive error handling for common issues:

- **Unfitted transformers**: Clear error messages for stateful transformers not fitted before use
- **Dimension mismatches**: Validation that function outputs match expected dimensions
- **Empty action spaces**: Graceful handling of empty `action_tokens` lists
- **Type compatibility**: Automatic dtype handling for mixed token types

Sources: [bayesianbandits/pipelines/_agent.py:42-55](), [bayesianbandits/featurizers/_function.py:112-125]()

---

# Page: Arm Featurizers

# Arm Featurizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bayesianbandits/_arm_featurizer.py](bayesianbandits/_arm_featurizer.py)
- [bayesianbandits/featurizers/__init__.py](bayesianbandits/featurizers/__init__.py)
- [bayesianbandits/featurizers/_arm_column.py](bayesianbandits/featurizers/_arm_column.py)
- [bayesianbandits/featurizers/_function.py](bayesianbandits/featurizers/_function.py)
- [tests/test_arm_column_featurizer.py](tests/test_arm_column_featurizer.py)
- [tests/test_arm_featurizer.py](tests/test_arm_featurizer.py)

</details>



This document covers the arm featurization system in bayesianbandits, which transforms context and action tokens into features suitable for shared model bandits. Arm featurizers enable efficient batch processing of multiple arms by creating unified feature representations that include both context information and arm-specific characteristics.

For information about general preprocessing pipelines and sklearn integration, see [Preprocessing Pipelines](#4.2). For details on how arm featurizers integrate with specific agent types, see [Agent Types](#2.2).

## Overview

The arm featurizer system provides a standardized interface for transforming context features based on action tokens in shared model bandits. Unlike individual arm models that learn separate parameters for each action, shared models use a single learner that processes all arm-context pairs simultaneously.

### ArmFeaturizer Interface

The core abstraction is the `ArmFeaturizer` protocol, which defines a single method for vectorized feature transformation:

```python
def transform(self, X: Sized, *, action_tokens: Sequence[TokenType]) -> Any
```

The key characteristic of arm featurizers is their **stacked output format**: given `n_contexts` contexts and `n_arms` action tokens, the output contains `n_contexts * n_arms` rows where:
- Rows `0:n_contexts` contain features for `action_tokens[0]`
- Rows `n_contexts:2*n_contexts` contain features for `action_tokens[1]`
- And so on...

This stacking enables efficient batch processing by a single shared model.

**Class Hierarchy Diagram**

```mermaid
classDiagram
    class ArmFeaturizer {
        <<interface>>
        +transform(X, action_tokens) Any
    }
    
    class ArmColumnFeaturizer {
        +column_name: str
        +transform(X, action_tokens) Any
    }
    
    class FunctionArmFeaturizer {
        +func: Callable
        +transform(X, action_tokens) NDArray
    }
    
    ArmFeaturizer <|-- ArmColumnFeaturizer
    ArmFeaturizer <|-- FunctionArmFeaturizer
```

Sources: [bayesianbandits/_arm_featurizer.py:18-69](), [bayesianbandits/featurizers/_arm_column.py:17-162](), [bayesianbandits/featurizers/_function.py:14-131]()

## Built-in Implementations

### ArmColumnFeaturizer

The `ArmColumnFeaturizer` provides the simplest feature transformation by appending action tokens as an additional column to context features. This approach is particularly useful when combined with sklearn transformers that can handle the mixed feature types.

**Key features:**
- Preserves pandas DataFrame structure when input is a DataFrame
- Handles arbitrary token types (int, float, str, custom objects)
- Configurable column name via `column_name` parameter
- Integrates seamlessly with sklearn's `ColumnTransformer`

**Usage patterns:**

| Input Type | Output Type | Use Case |
|------------|-------------|----------|
| numpy array | numpy array | General numeric processing |
| pandas DataFrame | pandas DataFrame | Preserves column names and types |
| List | numpy array | Converts to array format |

**Data Flow Through ArmColumnFeaturizer**

```mermaid
graph TD
    X["X: contexts<br/>(n_contexts, n_features)"] --> tile["Tile contexts<br/>for each arm"]
    tokens["action_tokens<br/>[token_0, token_1, ...]"] --> repeat["Repeat each token<br/>n_contexts times"]
    
    tile --> concat["Concatenate context<br/>features + arm column"]
    repeat --> concat
    
    concat --> output["Output<br/>(n_contexts * n_arms, n_features + 1)"]
    
    subgraph "Stacked Output Order"
        order["Rows 0:n_contexts → token_0<br/>Rows n_contexts:2*n_contexts → token_1<br/>..."]
    end
    
    output --> order
```

Sources: [bayesianbandits/featurizers/_arm_column.py:97-162]()

### FunctionArmFeaturizer

The `FunctionArmFeaturizer` provides a wrapper for custom transformation functions, enabling complex feature engineering patterns. The user-provided function must return a 3D array that gets automatically reshaped to the required stacked format.

**Function signature requirements:**
- Input: `(X, action_tokens)`
- Output: 3D array of shape `(n_contexts, n_features_out, n_arms)`
- The featurizer handles reshaping to stacked format

**Common patterns:**

| Pattern | Implementation | Use Case |
|---------|----------------|----------|
| One-hot encoding | Create binary features for discrete actions | Categorical actions |
| Polynomial features | Generate `[token, token², sin(token)]` | Continuous actions |
| Interaction features | Combine context and action features | Complex relationships |

**Custom Function Integration**

```mermaid
graph LR
    subgraph "User Function"
        func["User function<br/>f(X, action_tokens)"]
        validate["Validate 3D output<br/>(n_contexts, n_features_out, n_arms)"]
        func --> validate
    end
    
    subgraph "FunctionArmFeaturizer"
        reshape["Reshape to stacked format<br/>(n_contexts * n_arms, n_features_out)"]
        validate --> reshape
    end
    
    subgraph "Input"
        X_input["X: (n_contexts, n_features)"]
        tokens_input["action_tokens: [T1, T2, ...]"]
    end
    
    subgraph "Output"
        X_output["Stacked features<br/>(n_contexts * n_arms, n_features_out)"]
    end
    
    X_input --> func
    tokens_input --> func
    reshape --> X_output
```

Sources: [bayesianbandits/featurizers/_function.py:75-131]()

## Integration with Agents

Arm featurizers are primarily used by `LipschitzContextualAgent` to enable shared model learning across large action spaces. The featurizer transforms context-action pairs into a unified representation that a single learner can process.

**Agent Integration Pattern**

```mermaid
sequenceDiagram
    participant Agent as "LipschitzContextualAgent"
    participant Featurizer as "ArmFeaturizer"
    participant Learner as "Shared Learner"
    
    Note over Agent,Learner: Pull Phase
    Agent->>Featurizer: transform(context, all_action_tokens)
    Featurizer->>Featurizer: Stack context for each arm
    Featurizer-->>Agent: X_stacked (n_arms * n_contexts, n_features)
    Agent->>Learner: sample(X_stacked)
    Learner-->>Agent: predictions for all arms
    
    Note over Agent,Learner: Update Phase  
    Agent->>Featurizer: transform(context, [selected_token])
    Featurizer-->>Agent: X_selected (n_contexts, n_features)
    Agent->>Learner: partial_fit(X_selected, reward)
```

Sources: [bayesianbandits/_arm_featurizer.py:31-68]()

## Sklearn Integration

Both built-in featurizers work seamlessly with sklearn transformers, enabling sophisticated preprocessing pipelines.

### ColumnTransformer Integration

The `ArmColumnFeaturizer` is specifically designed to work with sklearn's `ColumnTransformer`:

```python
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

# Apply different transformations to context vs arm features
transformer = ColumnTransformer([
    ('context', StandardScaler(), [0, 1]),  # Scale context features
    ('arm', OneHotEncoder(sparse_output=False), [2])  # One-hot encode arms
])
```

### Common Transformation Patterns

| Transformation | Context Features | Arm Features | Use Case |
|----------------|------------------|--------------|----------|
| Discrete actions | StandardScaler | OneHotEncoder | Categorical actions with continuous context |
| Continuous actions | StandardScaler | PolynomialFeatures | Continuous actions and context |
| Mixed features | Custom pipeline | FunctionTransformer | Complex feature engineering |

**Sklearn Pipeline Integration**

```mermaid
graph TD
    subgraph "Input Data"
        context["Context X<br/>(n_contexts, n_features)"]
        tokens["Action tokens<br/>[token_0, token_1, ...]"]
    end
    
    subgraph "Featurization"
        featurizer["ArmColumnFeaturizer<br/>append arm tokens"]
        context --> featurizer
        tokens --> featurizer
    end
    
    subgraph "Sklearn Pipeline"
        columntransformer["ColumnTransformer"]
        context_pipe["Context pipeline<br/>(StandardScaler, etc.)"]
        arm_pipe["Arm pipeline<br/>(OneHotEncoder, etc.)"]
        
        featurizer --> columntransformer
        columntransformer --> context_pipe
        columntransformer --> arm_pipe
    end
    
    subgraph "Output"
        final["Final features<br/>ready for shared model"]
        context_pipe --> final
        arm_pipe --> final
    end
```

Sources: [bayesianbandits/featurizers/_arm_column.py:34-84](), [tests/test_arm_column_featurizer.py:162-207]()

## Error Handling and Edge Cases

The featurizer system handles several edge cases gracefully:

### Empty Action Tokens
When `action_tokens` is empty, featurizers return appropriately shaped empty arrays:
- `ArmColumnFeaturizer`: Returns `(0, n_features + 1)` array
- `FunctionArmFeaturizer`: Returns `(0, n_features_out)` array

### Type Compatibility
- Mixed token types are handled by numpy's type promotion rules
- Pandas DataFrames preserve column names and dtypes where possible
- Custom objects in tokens are supported as long as they can be stored in numpy arrays

### Validation
The `FunctionArmFeaturizer` validates that user functions return properly shaped 3D arrays and raises descriptive errors for common mistakes.

Sources: [bayesianbandits/featurizers/_arm_column.py:124-151](), [bayesianbandits/featurizers/_function.py:109-131](), [tests/test_arm_featurizer.py:73-100]()

---

# Page: Preprocessing Pipelines

# Preprocessing Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bayesianbandits/pipelines/__init__.py](bayesianbandits/pipelines/__init__.py)
- [bayesianbandits/pipelines/_agent.py](bayesianbandits/pipelines/_agent.py)
- [bayesianbandits/pipelines/_learner.py](bayesianbandits/pipelines/_learner.py)
- [bayesianbandits/policies/_epsilon_greedy.py](bayesianbandits/policies/_epsilon_greedy.py)
- [tests/test_agent_pipeline.py](tests/test_agent_pipeline.py)
- [tests/test_learner_pipeline.py](tests/test_learner_pipeline.py)

</details>



This document covers the preprocessing pipeline infrastructure in bayesianbandits that enables seamless integration with scikit-learn transformers. The library provides two complementary pipeline types: `AgentPipeline` for preprocessing raw input data before it reaches agents, and `LearnerPipeline` for preprocessing enriched features within individual learners.

For information about feature engineering and context transformation, see [Arm Featurizers](#4.1). For details about the underlying agent types and their capabilities, see [Agent Types](#2.2).

## Pipeline Architecture Overview

The bayesianbandits pipeline system provides two distinct preprocessing entry points in the machine learning workflow:

```mermaid
graph TD
    RawInput["Raw Input Data"]
    AgentPipeline["AgentPipeline"]
    Agent["Agent/ContextualAgent"]
    ArmFeaturizer["ArmFeaturizer"]
    EnrichedFeatures["Enriched Features"]
    LearnerPipeline["LearnerPipeline"]
    BayesianLearner["Bayesian Learner"]
    
    RawInput --> AgentPipeline
    AgentPipeline --> Agent
    Agent --> ArmFeaturizer
    ArmFeaturizer --> EnrichedFeatures
    EnrichedFeatures --> LearnerPipeline
    LearnerPipeline --> BayesianLearner
    
    RawInput -.-> Agent
    EnrichedFeatures -.-> BayesianLearner
```

**Data Flow with Preprocessing Pipelines**

Sources: [bayesianbandits/pipelines/__init__.py:1-27](), [bayesianbandits/pipelines/_agent.py:1-478](), [bayesianbandits/pipelines/_learner.py:1-350]()

## AgentPipeline: Input Preprocessing

`AgentPipeline` wraps `Agent` or `ContextualAgent` instances with preprocessing steps that transform raw input data before it reaches the agent. The factory function automatically dispatches to the appropriate pipeline type based on the agent.

### Core Components

```mermaid
graph LR
    subgraph "Factory Function"
        AgentPipeline_Factory["AgentPipeline()"]
    end
    
    subgraph "Pipeline Types"
        ContextualAgentPipeline["ContextualAgentPipeline"]
        NonContextualAgentPipeline["NonContextualAgentPipeline"]
    end
    
    subgraph "Wrapped Agents"
        ContextualAgent["ContextualAgent"]
        Agent["Agent"]
    end
    
    subgraph "Core Methods"
        pull["pull()"]
        update["update()"]
        decay["decay()"]
        transform["transform()"]
    end
    
    AgentPipeline_Factory --> ContextualAgentPipeline
    AgentPipeline_Factory --> NonContextualAgentPipeline
    
    ContextualAgentPipeline --> ContextualAgent
    NonContextualAgentPipeline --> Agent
    
    ContextualAgentPipeline --> pull
    ContextualAgentPipeline --> update
    ContextualAgentPipeline --> decay
    ContextualAgentPipeline --> transform
```

**AgentPipeline Architecture and Method Dispatch**

Sources: [bayesianbandits/pipelines/_agent.py:414-478](), [bayesianbandits/pipelines/_agent.py:58-248](), [bayesianbandits/pipelines/_agent.py:249-412]()

### ContextualAgentPipeline

The `ContextualAgentPipeline` class handles preprocessing for contextual bandits where input context needs transformation before reaching the agent.

| Method | Purpose | Input Transform | Delegation |
|--------|---------|-----------------|------------|
| `pull(X, top_k=None)` | Select arms based on context | `X → transform(X)` | `agent.pull(X_transformed, top_k)` |
| `update(X, y, sample_weight=None)` | Update with context and rewards | `X → transform(X)` | `agent.update(X_transformed, y, sample_weight)` |
| `decay(X, decay_rate=None)` | Decay arm parameters | `X → transform(X)` | `agent.decay(X_transformed, decay_rate)` |
| `transform(X)` | Apply preprocessing only | `X → X_transformed` | Direct transformation |

Key implementation details:
- Validates that pipeline steps are not empty via `_validate_steps()` [bayesianbandits/pipelines/_agent.py:19-29]()
- Transforms data using `_transform_data()` which applies all transformers sequentially [bayesianbandits/pipelines/_agent.py:31-55]()
- Provides helpful error messages for unfitted transformers [bayesianbandits/pipelines/_agent.py:44-52]()
- Delegates all agent methods like `add_arm()`, `remove_arm()`, `arm()` to the wrapped agent [bayesianbandits/pipelines/_agent.py:187-224]()

### NonContextualAgentPipeline

The `NonContextualAgentPipeline` exists for API consistency with non-contextual agents. Since non-contextual agents don't use context, preprocessing steps are typically unused but maintained for interface uniformity.

```mermaid
graph TD
    NonContextualAgent["Agent"]
    Pipeline["NonContextualAgentPipeline"]
    pull_method["pull(top_k=None)"]
    update_method["update(y, sample_weight=None)"]
    decay_method["decay(decay_rate=None)"]
    
    Pipeline --> NonContextualAgent
    Pipeline --> pull_method
    Pipeline --> update_method
    Pipeline --> decay_method
    
    pull_method -.-> NonContextualAgent
    update_method -.-> NonContextualAgent
    decay_method -.-> NonContextualAgent
```

**NonContextualAgentPipeline Direct Delegation**

Sources: [bayesianbandits/pipelines/_agent.py:249-412](), [bayesianbandits/pipelines/_agent.py:284-291]()

### Usage Pattern

```python
# Example from documentation
from sklearn.feature_extraction import DictVectorizer
from bayesianbandits import Arm, NormalRegressor, ContextualAgent, ThompsonSampling

# Pre-fit vectorizer on historical data
vectorizer = DictVectorizer(sparse=True)
vectorizer.fit([{'user': 'A', 'item': 1}, {'user': 'B', 'item': 2}])

# Create agent expecting sparse arrays
arms = [Arm(i, learner=NormalRegressor(alpha=1.0, beta=1.0, sparse=True)) for i in range(3)]
agent = ContextualAgent(arms, ThompsonSampling())

# Pipeline accepts dict input, transforms to sparse for agent
pipeline = AgentPipeline(
    steps=[('vectorize', vectorizer)],
    final_agent=agent
)

# Usage: dict input → sparse matrix → agent
X_dict = [{'user': 'A', 'item': 1}]
recommendations = pipeline.pull(X_dict)
pipeline.update(X_dict, np.array([1.0]))
```

Sources: [bayesianbandits/pipelines/_agent.py:74-96](), [bayesianbandits/pipelines/_agent.py:457-474]()

## LearnerPipeline: Post-Featurization Preprocessing

`LearnerPipeline` implements the `Learner` protocol with sklearn preprocessing capabilities. It is designed to be used as a learner within `Arm` instances, particularly for `LipschitzContextualAgent` where enriched features (context + arm information) need preprocessing before reaching the final Bayesian learner.

### Architecture

```mermaid
graph TB
    subgraph "Input"
        EnrichedFeatures["Enriched Features<br/>(from ArmFeaturizer)"]
    end
    
    subgraph "LearnerPipeline"
        Steps["Preprocessing Steps"]
        Learner["Final Learner"]
    end
    
    subgraph "Learner Protocol Methods"
        partial_fit["partial_fit(X, y, sample_weight)"]
        sample["sample(X, size)"]
        predict["predict(X)"]
        decay["decay(X, decay_rate)"]
    end
    
    subgraph "Transformation Flow"
        apply_transformers["_apply_transformers(X)"]
        delegate["Delegate to final learner"]
    end
    
    EnrichedFeatures --> Steps
    Steps --> Learner
    
    partial_fit --> apply_transformers
    sample --> apply_transformers
    predict --> apply_transformers
    decay --> apply_transformers
    
    apply_transformers --> delegate
    delegate --> Learner
```

**LearnerPipeline Processing Flow**

Sources: [bayesianbandits/pipelines/_learner.py:20-183](), [bayesianbandits/pipelines/_learner.py:219-244](), [bayesianbandits/pipelines/_learner.py:246-317]()

### Key Features

The `LearnerPipeline` class provides:

1. **Generic Input Type**: Uses `TypeVar` with contravariance for flexible input types [bayesianbandits/pipelines/_learner.py:17-18]()
2. **Learner Protocol Compliance**: Implements all required methods (`partial_fit`, `sample`, `predict`, `decay`) [bayesianbandits/pipelines/_learner.py:194-202]()
3. **Transformer Validation**: Ensures transformers are stateless or pre-fitted [bayesianbandits/pipelines/_learner.py:234-242]()
4. **Random State Delegation**: Propagates random state to the final learner [bayesianbandits/pipelines/_learner.py:209-217]()

### Integration with LipschitzContextualAgent

The primary use case for `LearnerPipeline` is within `LipschitzContextualAgent` where a shared learner processes enriched features:

```mermaid
sequenceDiagram
    participant Context as "Raw Context"
    participant Agent as "LipschitzContextualAgent"
    participant Featurizer as "ArmFeaturizer"
    participant Pipeline as "LearnerPipeline"
    participant Learner as "BayesianLearner"
    
    Context->>Agent: pull(context)
    Agent->>Featurizer: enrich(context, arm_tokens)
    Featurizer-->>Agent: enriched_features
    Agent->>Pipeline: sample(enriched_features)
    Pipeline->>Pipeline: _apply_transformers()
    Pipeline->>Learner: sample(transformed_features)
    Learner-->>Pipeline: samples
    Pipeline-->>Agent: samples
    Agent-->>Context: selected_arms
```

**LearnerPipeline Integration Sequence**

Sources: [bayesianbandits/pipelines/_learner.py:86-93](), [bayesianbandits/pipelines/_learner.py:246-262]()

### Usage Examples

**High-Dimensional Feature Reduction**:
```python
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

# Pre-fit transformers on historical enriched features
scaler = StandardScaler()
pca = PCA(n_components=10)
scaler.fit(historical_enriched_features)
pca.fit(scaler.transform(historical_enriched_features))

# Create pipeline for dimensionality reduction
learner_pipeline = LearnerPipeline(
    steps=[
        ('standardize', scaler),
        ('reduce_dims', pca)
    ],
    learner=NormalRegressor(alpha=1.0, beta=1.0)
)

# Use as shared learner in LipschitzContextualAgent
arms = [Arm(f'product_{i}', learner=learner_pipeline) for i in range(50)]
agent = LipschitzContextualAgent(
    arms=arms,
    policy=ThompsonSampling(),
    arm_featurizer=arm_featurizer,
    learner=learner_pipeline
)
```

Sources: [bayesianbandits/pipelines/_learner.py:59-73](), [bayesianbandits/pipelines/_learner.py:104-118]()

## Error Handling and Best Practices

### Transformer State Management

Both pipeline types enforce that sklearn transformers must be either stateless or pre-fitted:

```mermaid
graph TD
    Transformer["sklearn Transformer"]
    
    subgraph "Valid States"
        Stateless["Stateless<br/>(FunctionTransformer,<br/>FeatureHasher,<br/>HashingVectorizer)"]
        PreFitted["Pre-fitted<br/>(StandardScaler.fit(),<br/>PCA.fit(),<br/>DictVectorizer.fit())"]
    end
    
    subgraph "Invalid State"
        Unfitted["Unfitted Stateful<br/>(StandardScaler(),<br/>PCA(),<br/>DictVectorizer())"]
    end
    
    Transformer --> Stateless
    Transformer --> PreFitted
    Transformer --> Unfitted
    
    Unfitted --> RuntimeError["RuntimeError with<br/>helpful message"]
```

**Transformer State Requirements**

The error handling provides specific guidance for unfitted transformers:

```python
# Error message structure from _transform_data and _apply_transformers
f"Transformer '{name}' is not fitted. In online learning, "
f"all transformers must be either stateless or pre-fitted "
f"before use. Common stateless transformers include "
f"FunctionTransformer, FeatureHasher, and HashingVectorizer. "
f"Stateful transformers like StandardScaler must be fit on "
f"historical data before creating the pipeline."
```

Sources: [bayesianbandits/pipelines/_agent.py:44-52](), [bayesianbandits/pipelines/_learner.py:234-242]()

### Step Validation

Pipeline steps undergo validation to ensure correct configuration:

| Validation | AgentPipeline | LearnerPipeline |
|------------|---------------|-----------------|
| Empty steps | ❌ Not allowed | ✅ Allowed |
| Duplicate step names | ❌ Raises ValueError | ❌ Raises ValueError |
| Step structure | Must be `List[Tuple[str, Any]]` | Must be `List[Tuple[str, Any]]` |
| Learner protocol | N/A | Must implement `partial_fit`, `sample`, `predict`, `decay` |

Sources: [bayesianbandits/pipelines/_agent.py:19-29](), [bayesianbandits/pipelines/_learner.py:185-202]()

## Integration Patterns

### Preprocessing at Different Levels

The pipeline system supports preprocessing at multiple levels of the bandit workflow:

```mermaid
graph TD
    subgraph "Input Level"
        RawData["Raw Input Data"]
        AgentPipeline_Box["AgentPipeline<br/>• Text → Vectors<br/>• Dict → Sparse<br/>• Scaling raw features"]
    end
    
    subgraph "Agent Level"
        Agent_Box["Agent/ContextualAgent"]
        ArmFeaturizer_Box["ArmFeaturizer<br/>• Add arm context<br/>• Create interactions"]
    end
    
    subgraph "Learner Level"
        EnrichedData["Enriched Features<br/>(Context + Arm Info)"]
        LearnerPipeline_Box["LearnerPipeline<br/>• Dimensionality reduction<br/>• Feature selection<br/>• Standardization"]
    end
    
    subgraph "Learning Level"
        BayesianLearner_Box["Bayesian Learner<br/>• NormalRegressor<br/>• DirichletClassifier"]
    end
    
    RawData --> AgentPipeline_Box
    AgentPipeline_Box --> Agent_Box
    Agent_Box --> ArmFeaturizer_Box
    ArmFeaturizer_Box --> EnrichedData
    EnrichedData --> LearnerPipeline_Box
    LearnerPipeline_Box --> BayesianLearner_Box
```

**Multi-Level Preprocessing Architecture**

This architecture enables sophisticated feature engineering workflows where:
- **AgentPipeline** handles input format conversion and initial preprocessing
- **ArmFeaturizer** enriches context with arm-specific information
- **LearnerPipeline** applies advanced preprocessing to the enriched feature space

Sources: [bayesianbandits/pipelines/__init__.py:1-27](), [tests/test_agent_pipeline.py:568-679](), [tests/test_learner_pipeline.py:279-364]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/notebooks/adversarial.ipynb](docs/notebooks/adversarial.ipynb)
- [docs/notebooks/hybrid-bandits.ipynb](docs/notebooks/hybrid-bandits.ipynb)
- [docs/notebooks/linear-bandits.ipynb](docs/notebooks/linear-bandits.ipynb)
- [docs/notebooks/offline-learning.ipynb](docs/notebooks/offline-learning.ipynb)
- [docs/notebooks/persistence.ipynb](docs/notebooks/persistence.ipynb)
- [docs/usage.rst](docs/usage.rst)

</details>



This page covers specialized features and advanced use cases for bayesianbandits. These techniques go beyond basic bandit configuration to handle production scenarios like model persistence, large action spaces, adversarial environments, and high-dimensional feature spaces.

For basic bandit concepts and getting started, see [Core Concepts](#2). For specific agent types and their capabilities, see [Agent Types](#2.2). For standard Bayesian estimators, see [Bayesian Estimators](#3).

## Model Persistence and Dynamic Configuration

Production bandit systems require the ability to save learned state, reload models, and dynamically modify arm configurations without losing historical knowledge.

### Serialization with joblib

The library supports full model persistence using `joblib` serialization, preserving all learned parameters and policy state:

```mermaid
graph TB
    Agent["Agent"]
    Arms["arms: List[Arm]"]
    Policy["policy: Policy"]
    Learners["learner: Learner"]
    
    Agent --> Arms
    Agent --> Policy
    Arms --> Learners
    
    Joblib["joblib.dump()"]
    Reload["joblib.load()"]
    
    Agent --> Joblib
    Joblib --> DiskFile["agent.pkl"]
    DiskFile --> Reload
    Reload --> Agent
    
    Learners --> Params["coef_, alpha_, beta_"]
    Policy --> State["samples, confidence"]
```

**Agent State Persistence Flow**

### Dynamic Arm Management

Production systems often need to add new actions or retire underperforming ones. The library supports dynamic arm management through `add_arm()` and `remove_arm()` methods:

```mermaid
graph LR
    LoadedAgent["Loaded Agent"]
    NewArm["Arm('Action 3', learner=GammaRegressor())"]
    AddMethod["add_arm()"]
    RemoveMethod["remove_arm('Action 2')"]
    
    LoadedAgent --> AddMethod
    NewArm --> AddMethod
    AddMethod --> UpdatedAgent["Updated Agent"]
    
    UpdatedAgent --> RemoveMethod
    RemoveMethod --> FinalAgent["Final Agent"]
    
    SaveAgain["joblib.dump(agent, 'agent.pkl')"]
    FinalAgent --> SaveAgain
```

**Dynamic Arm Configuration Workflow**

Sources: [docs/notebooks/persistence.ipynb:1-275]()

## Linear Bandits and Contextual Learning

Linear bandits model rewards as linear functions of context features, enabling personalized recommendations and efficient learning in high-dimensional spaces.

### Bayesian Linear Models

The library provides two approaches for linear contextual bandits, each with distinct trade-offs:

```mermaid
graph TB
    Context["Context Features"]
    
    subgraph "Approach 1: Exact Bayesian"
        NIGR["NormalInverseGammaRegressor"]
        ConjugatePrior["Normal-Inverse-Gamma Prior"]
        ExactPosterior["Closed-form Posterior"]
        FastUpdate["O(1) Updates"]
    end
    
    subgraph "Approach 2: Approximate Bayesian"
        GLM["BayesianGLM"]
        LogisticLink["Logistic Link Function"]
        LaplaceApprox["Laplace Approximation"]
        IterativeOpt["MAP Optimization"]
    end
    
    Context --> NIGR
    Context --> GLM
    
    NIGR --> ConjugatePrior
    ConjugatePrior --> ExactPosterior
    ExactPosterior --> FastUpdate
    
    GLM --> LogisticLink
    LogisticLink --> LaplaceApprox
    LaplaceApprox --> IterativeOpt
    
    Policy["UpperConfidenceBound/ThompsonSampling"]
    FastUpdate --> Policy
    IterativeOpt --> Policy
```

**Linear Bandit Learning Approaches**

### LinUCB-style Implementation

Linear bandits implement disjoint LinUCB algorithms where each arm maintains its own linear model:

```mermaid
graph LR
    ContextualAgent["ContextualAgent"]
    ArmList["arms: List[Arm]"]
    
    subgraph "Arm Configuration"
        Arm1["Arm('article_1', NormalInverseGammaRegressor(lam=10.0))"]
        Arm2["Arm('article_2', NormalInverseGammaRegressor(lam=10.0))"]
        Arm3["Arm('article_3', NormalInverseGammaRegressor(lam=10.0))"]
        Arm4["Arm('article_4', NormalInverseGammaRegressor(lam=10.0))"]
    end
    
    UCBPolicy["UpperConfidenceBound(alpha=0.95)"]
    
    ContextualAgent --> ArmList
    ArmList --> Arm1
    ArmList --> Arm2
    ArmList --> Arm3
    ArmList --> Arm4
    ContextualAgent --> UCBPolicy
    
    Context["context: np.array([1.0, user_age, user_gender])"]
    Context --> ContextualAgent
    
    Update["agent.update(context, reward)"]
    ContextualAgent --> Update
```

**LinUCB Agent Architecture**

Sources: [docs/notebooks/linear-bandits.ipynb:1-841]()

## Adversarial Environments and Non-Stationary Settings

Standard Bayesian bandits can be exploited by adaptive opponents or non-stationary environments. The library provides robust algorithms for these challenging scenarios.

### EXP3A for Adversarial Settings

The `EXP3A` policy maintains strategic uncertainty to prevent exploitation by adaptive opponents:

```mermaid
graph TB
    subgraph "Traditional Bayesian Bandit"
        BayesianUpdate["Posterior Concentration"]
        PredictablePlay["Predictable Actions"]
        Exploitation["Opponent Exploitation"]
        
        BayesianUpdate --> PredictablePlay
        PredictablePlay --> Exploitation
    end
    
    subgraph "EXP3A Adversarial Bandit"
        AdaptiveLR["Adaptive Learning Rates"]
        BoundedConfidence["Bounded Confidence"]
        StrategyMixing["Strategic Uncertainty"]
        
        AdaptiveLR --> BoundedConfidence
        BoundedConfidence --> StrategyMixing
    end
    
    Opponent["Exploitative Opponent"]
    Opponent --> Exploitation
    Opponent --> RobustDefense["Robust Performance"]
    StrategyMixing --> RobustDefense
```

**Adversarial vs Traditional Bandit Behavior**

### Rock-Paper-Scissors Example

In adversarial settings like competitive games, the Nash equilibrium strategy (uniform random play) prevents exploitation:

```mermaid
graph LR
    subgraph "Game Structure"
        PayoffMatrix["Payoff Matrix: [0, -1, +1; +1, 0, -1; -1, +1, 0]"]
        NashEQ["Nash Equilibrium: (1/3, 1/3, 1/3)"]
    end
    
    subgraph "UCB Agent"
        UCBArms["Arms: [Rock, Paper, Scissors]"]
        UCBPolicy["UpperConfidenceBound"]
        Convergence["Converges to Best Arm"]
        Predictable["Predictable Strategy"]
    end
    
    subgraph "EXP3A Agent"
        EXP3Arms["Arms: [Rock, Paper, Scissors]"]
        EXP3Policy["EXP3A"]
        Strategic["Strategic Mixing"]
        RobustPlay["Robust Performance"]
    end
    
    ExploitativeOpp["ExploitativeOpponent(memory=20)"]
    
    UCBPolicy --> Convergence
    Convergence --> Predictable
    Predictable --> ExploitativeOpp
    ExploitativeOpp --> NegativeReward["Negative Expected Reward"]
    
    EXP3Policy --> Strategic
    Strategic --> RobustPlay
    RobustPlay --> ExploitativeOpp
    ExploitativeOpp --> ZeroReward["~Zero Expected Reward"]
```

**Adversarial Game Performance Comparison**

Sources: [docs/notebooks/adversarial.ipynb:1-455]()

## Sparse Matrix Support and High-Dimensional Features

For large-scale applications with high-dimensional feature spaces, the library provides efficient sparse matrix operations.

### Sparse Linear Algebra Backend

```mermaid
graph TB
    subgraph "Dense Operations"
        DenseMatrix["Dense numpy arrays"]
        StandardLinAlg["scipy.linalg"]
        MemoryIntensive["O(d²) memory"]
    end
    
    subgraph "Sparse Operations"
        SparseMatrix["scipy.sparse matrices"]
        CHOLMOD["scikit-sparse CHOLMOD"]
        SuperLU["scipy SuperLU"]
        CovViaSparse["CovViaSparsePrecision"]
        EfficientMem["O(nnz) memory"]
    end
    
    HighDimFeatures["High-dimensional features"]
    
    HighDimFeatures --> DenseMatrix
    HighDimFeatures --> SparseMatrix
    
    DenseMatrix --> StandardLinAlg
    StandardLinAlg --> MemoryIntensive
    
    SparseMatrix --> CHOLMOD
    SparseMatrix --> SuperLU
    SparseMatrix --> CovViaSparse
    CHOLMOD --> EfficientMem
    SuperLU --> EfficientMem
    CovViaSparse --> EfficientMem
    
    Learners["NormalRegressor, NormalInverseGammaRegressor"]
    EfficientMem --> Learners
```

**Sparse vs Dense Linear Algebra Backends**

### Integration with Preprocessing Pipelines

Complex feature engineering can be integrated through sklearn-compatible pipelines:

```mermaid
graph LR
    RawContext["Raw Context Data"]
    
    subgraph "AgentPipeline"
        Scaler["StandardScaler()"]
        FeatureEng["Feature Engineering"]
        Agent["ContextualAgent"]
    end
    
    subgraph "LearnerPipeline"
        Preprocessor["Preprocessing"]
        Regressor["NormalRegressor()"]
    end
    
    RawContext --> Scaler
    Scaler --> FeatureEng
    FeatureEng --> Agent
    
    Agent --> Arms["arms"]
    Arms --> LearnerPipe["LearnerPipeline"]
    LearnerPipe --> Preprocessor
    Preprocessor --> Regressor
    
    PipelineAPI["sklearn Pipeline API"]
    Scaler --> PipelineAPI
    Preprocessor --> PipelineAPI
```

**Pipeline Integration Architecture**

Sources: [docs/usage.rst:82-104]()

## Cross-Arm Learning and Shared Models

For large action spaces where arms share similarities, `LipschitzContextualAgent` enables knowledge sharing across arms through a single shared model.

### Shared Model Architecture

```mermaid
graph TB
    Context["Context Vector"]
    ActionSpace["Large Action Space (1000s of items)"]
    
    subgraph "Traditional ContextualAgent"
        SeparateModels["Separate model per arm"]
        NoSharing["No knowledge sharing"]
        SlowLearning["Slow convergence"]
    end
    
    subgraph "LipschitzContextualAgent"
        SharedModel["Single shared model"]
        ArmFeaturizer["ArmFeaturizer"]
        ContextActionPairs["(context, action) → features"]
        FastLearning["Fast convergence via sharing"]
    end
    
    Context --> SeparateModels
    ActionSpace --> SeparateModels
    SeparateModels --> NoSharing
    NoSharing --> SlowLearning
    
    Context --> ArmFeaturizer
    ActionSpace --> ArmFeaturizer
    ArmFeaturizer --> ContextActionPairs
    ContextActionPairs --> SharedModel
    SharedModel --> FastLearning
    
    BayesianGLM["BayesianGLM learner"]
    SharedModel --> BayesianGLM
```

**Shared vs Separate Model Learning**

### Feature Engineering for Actions

The `ArmFeaturizer` transforms action tokens into numerical features that can be combined with context:

```mermaid
graph LR
    ActionTokens["Action Tokens"]
    ContextFeatures["Context Features"]
    
    subgraph "ArmColumnFeaturizer"
        TokenMapping["Token → Column mapping"]
        OneHotEncoding["One-hot encoding"]
    end
    
    subgraph "FunctionArmFeaturizer"
        CustomFunction["Custom feature function"]
        FlexibleMapping["Flexible transformations"]
    end
    
    ActionTokens --> TokenMapping
    TokenMapping --> OneHotEncoding
    
    ActionTokens --> CustomFunction
    CustomFunction --> FlexibleMapping
    
    CombinedFeatures["Combined (context, action) features"]
    ContextFeatures --> CombinedFeatures
    OneHotEncoding --> CombinedFeatures
    FlexibleMapping --> CombinedFeatures
    
    SharedLearner["Shared learner"]
    CombinedFeatures --> SharedLearner
```

**Arm Featurization Pipeline**

Sources: [docs/notebooks/hybrid-bandits.ipynb](), [docs/usage.rst:76-79]()

---

# Page: Model Persistence and Dynamic Configuration

# Model Persistence and Dynamic Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/notebooks/adversarial.ipynb](docs/notebooks/adversarial.ipynb)
- [docs/notebooks/offline-learning.ipynb](docs/notebooks/offline-learning.ipynb)
- [docs/notebooks/persistence.ipynb](docs/notebooks/persistence.ipynb)

</details>



This document covers the capabilities for saving, loading, and dynamically modifying bandit agent configurations in the bayesianbandits library. This includes persisting trained models to disk, reloading them for continued learning, and modifying agent configurations on-the-fly by adding or removing arms.

For information about offline learning and warm-starting agents with historical data, see [Contextual Bandits and Offline Learning](#6.2).

## Overview

The bayesianbandits library provides robust support for model persistence and dynamic configuration through standard Python serialization libraries. This enables production deployments where models need to be saved, restored, and modified without losing learned knowledge.

### Key Capabilities

- **State Preservation**: Complete agent state including learned parameters, policy configuration, and arm definitions
- **Dynamic Arm Management**: Add or remove arms from existing agents while preserving learned state
- **Cross-Session Learning**: Continue learning from previously saved agent states
- **Production Flexibility**: Modify agent configurations in response to changing business requirements

## Basic Persistence Workflow

The fundamental persistence mechanism relies on Python's `joblib` library, which is included as a dependency of scikit-learn and therefore available in any bayesianbandits installation.

### Persistence Architecture

```mermaid
graph TD
    Agent["Agent"] --> Arms["arms: List[Arm]"]
    Agent --> Policy["policy: Policy"]
    Agent --> RandomSeed["random_seed"]
    
    Arms --> Arm1["Arm(action_token, learner, reward_function)"]
    Arms --> Arm2["Arm(action_token, learner, reward_function)"]
    
    Arm1 --> Learner1["GammaRegressor"]
    Arm2 --> Learner2["GammaRegressor"]
    
    Learner1 --> Params1["coef_: learned parameters"]
    Learner2 --> Params2["coef_: learned parameters"]
    
    Policy --> PolicyParams["epsilon, random_state"]
    
    Agent -.->|"joblib.dump()"| DiskFile["agent.pkl"]
    DiskFile -.->|"joblib.load()"| RestoredAgent["Restored Agent"]
```

### Save and Load Process

The basic workflow involves creating an agent, training it with some data, then saving and reloading:

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant Learner as "Arm.learner"
    participant Disk
    
    User->>Agent: Create with arms and policy
    User->>Agent: pull() - select action
    Agent->>Learner: sample() or predict()
    User->>Agent: update(rewards)
    Agent->>Learner: partial_fit(context, rewards)
    
    Note over User,Disk: Persistence Phase
    User->>Disk: joblib.dump(agent, "agent.pkl")
    
    Note over User,Disk: Restoration Phase  
    User->>Disk: loaded = joblib.load("agent.pkl")
    User->>Agent: Continue pull/update cycle
```

Sources: [docs/notebooks/persistence.ipynb:20-133]()

## Dynamic Arm Management

One of the key features of the persistence system is the ability to dynamically modify agent configurations after loading from disk. This enables adapting to changing business requirements without losing accumulated learning.

### Adding Arms

New arms can be added to existing agents using the `add_arm()` method:

```mermaid
graph LR
    OriginalAgent["Original Agent"] --> LoadedAgent["Loaded Agent"]
    LoadedAgent --> |"add_arm(new_arm)"| ModifiedAgent["Modified Agent"]
    
    OriginalAgent --> OriginalArms["Arms: [Action 1, Action 2]"]
    ModifiedAgent --> ModifiedArms["Arms: [Action 1, Action 2, Action 3]"]
    
    OriginalArms --> PreservedState["Preserved learned state"]
    ModifiedArms --> PreservedState
    ModifiedArms --> NewState["Fresh learner state"]
```

The process preserves existing learned parameters while initializing new arms with fresh learner states.

### Removing Arms

Arms can be removed using the `remove_arm()` method, though this results in permanent loss of learned state for the removed arm:

```mermaid
graph LR
    LoadedAgent["Loaded Agent"] --> |"remove_arm('Action 2')"| ReducedAgent["Reduced Agent"]
    
    LoadedAgent --> AllArms["Arms: [Action 1, Action 2, Action 3]"]
    ReducedAgent --> RemainingArms["Arms: [Action 1, Action 3]"]
    
    AllArms --> LostState["Lost: Action 2 learned state"]
    RemainingArms --> KeptState["Kept: Action 1, Action 3 learned state"]
    
    style LostState fill:#ffcccc
    style KeptState fill:#ccffcc
```

Sources: [docs/notebooks/persistence.ipynb:145-249]()

## Agent Types and Persistence

The persistence mechanism works across different agent types in the library, each with specific considerations for the types of learners and policies they support.

### Standard Agent Persistence

The `Agent` class represents non-contextual bandits and supports simple arm-based learning:

```mermaid
graph TB
    subgraph "Agent Components"
        AgentClass["Agent"]
        ArmsArray["arms: List[Arm[str]]"]
        PolicyObj["policy: EpsilonGreedy"]
        RandomSeed["random_seed: int"]
    end
    
    subgraph "Arm Configuration" 
        ArmAction["action_token: str"]
        ArmLearner["learner: GammaRegressor"]
        ArmReward["reward_function: callable"]
    end
    
    subgraph "Learned State"
        LearnedParams["learner.coef_: NDArray"]
        PolicyState["policy.random_state"]
    end
    
    AgentClass --> ArmsArray
    AgentClass --> PolicyObj
    ArmsArray --> ArmAction
    ArmsArray --> ArmLearner
    ArmLearner --> LearnedParams
```

### Contextual Agent Persistence  

The `ContextualAgent` class handles context-dependent decisions with individual arm models:

```mermaid
graph TB
    subgraph "ContextualAgent Components"
        ContextAgent["ContextualAgent"]
        ContextArms["arms: List[Arm]"]
        ContextPolicy["policy: UpperConfidenceBound"]
    end
    
    subgraph "Contextual Learning"
        ContextLearner["learner: NormalInverseGammaRegressor"]
        ContextState["Learned context-reward relationships"]
        ContextFeatures["Feature transformations"]
    end
    
    ContextAgent --> ContextArms
    ContextArms --> ContextLearner
    ContextLearner --> ContextState
```

Sources: [docs/notebooks/persistence.ipynb:22-29](), [docs/notebooks/offline-learning.ipynb:247-264]()

## Serialization Details

### State Components

The serialization process captures complete agent state including:

| Component | Description | Persistence Behavior |
|-----------|-------------|---------------------|
| `arms` | List of Arm objects | Full arm configuration and learner state |
| `policy` | Policy implementation | Policy parameters and random state |
| `random_seed` | Random number generator | Reproducible random behavior |
| `learner.coef_` | Learned parameters | Model coefficients (e.g., alpha/beta for GammaRegressor) |

### Learner State Examples

Different learners store different types of state information:

- **GammaRegressor**: Stores alpha and beta parameters in `coef_[1]` array
- **NormalInverseGammaRegressor**: Stores parameters for normal-inverse-gamma distribution  
- **DirichletClassifier**: Stores Dirichlet concentration parameters
- **BayesianGLM**: Stores regression coefficients and uncertainty estimates

```mermaid
graph LR
    subgraph "Learner Types"
        GammaReg["GammaRegressor"]
        NormalInvGamma["NormalInverseGammaRegressor"]
        DirichletClass["DirichletClassifier"]
        BayesianGLM["BayesianGLM"]
    end
    
    subgraph "Persisted State"
        GammaParams["coef_[1]: [alpha, beta]"]
        NormalParams["Distribution parameters"]
        DirichletParams["Concentration parameters"]
        GLMParams["Coefficients + uncertainty"]
    end
    
    GammaReg --> GammaParams
    NormalInvGamma --> NormalParams
    DirichletClass --> DirichletParams
    BayesianGLM --> GLMParams
```

Sources: [docs/notebooks/persistence.ipynb:49-57](), [docs/notebooks/persistence.ipynb:154-167]()

## Best Practices

### Production Deployment Patterns

1. **Versioned Model Storage**: Use timestamped filenames for model versions
2. **Atomic Updates**: Use temporary files and atomic moves for safe model updates
3. **State Validation**: Verify loaded models have expected arm configurations
4. **Backup Strategies**: Maintain multiple model checkpoints for rollback capability

### Dynamic Configuration Guidelines

1. **Gradual Changes**: Add new arms gradually to assess performance impact
2. **State Documentation**: Track which arms were added/removed and when
3. **Performance Monitoring**: Monitor regret after configuration changes
4. **Irreversible Operations**: Remember that removing arms permanently loses learned state

### Memory and Performance Considerations

The persistence mechanism stores complete agent state, which scales with:
- Number of arms in the agent
- Complexity of learner state (model parameters)
- Size of any cached data in policies
- Feature transformation pipelines in contextual agents

Sources: [docs/notebooks/persistence.ipynb:220-249](), [docs/notebooks/offline-learning.ipynb:265-290]()

---

# Page: Linear Bandits

# Linear Bandits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/notebooks/hybrid-bandits.ipynb](docs/notebooks/hybrid-bandits.ipynb)
- [docs/notebooks/linear-bandits.ipynb](docs/notebooks/linear-bandits.ipynb)
- [docs/usage.rst](docs/usage.rst)

</details>



Linear bandits are contextual bandit algorithms where the expected reward is assumed to be a linear function of the context features. This document covers the specialized implementations for linear contextual bandits in the bayesianbandits library, focusing on the two main Bayesian approaches and their trade-offs.

For general contextual bandit concepts, see [Agent Types](#2.2). For feature engineering techniques, see [Feature Engineering](#4). For advanced cross-arm learning approaches, see [Delayed Rewards and Adversarial Environments](#5.3).

## Overview

Linear bandits solve the problem of making personalized decisions when the reward function can be modeled as a linear combination of context features. The library provides two distinct Bayesian approaches, each with different strengths:

1. **Exact Bayesian Inference**: Using conjugate priors for closed-form posterior updates
2. **Accurate Likelihood Modeling**: Using appropriate likelihood functions with approximate inference

## Linear Bandit Architecture

```mermaid
graph TB
    Context["Context Features<br/>(user_age, user_gender, intercept)"] --> ContextualAgent["ContextualAgent"]
    ContextualAgent --> Arm1["Arm(article_1, learner)"]
    ContextualAgent --> Arm2["Arm(article_2, learner)"]  
    ContextualAgent --> Arm3["Arm(article_3, learner)"]
    ContextualAgent --> Arm4["Arm(article_4, learner)"]
    
    Arm1 --> NormalInverseGammaRegressor["NormalInverseGammaRegressor"]
    Arm2 --> BayesianGLM["BayesianGLM"]
    Arm3 --> NormalInverseGammaRegressor
    Arm4 --> BayesianGLM
    
    NormalInverseGammaRegressor --> ConjugatePrior["Conjugate Normal-Inverse-Gamma<br/>Exact Posterior Updates"]
    BayesianGLM --> LaplaceApproximation["Laplace Approximation<br/>MAP + Gaussian Approximation"]
    
    ContextualAgent --> UpperConfidenceBound["UpperConfidenceBound Policy"]
    UpperConfidenceBound --> ActionSelection["Selected Action"]
```

Sources: [docs/notebooks/linear-bandits.ipynb:1-304]()

## Bayesian Approach Comparison

### NormalInverseGammaRegressor Approach

The `NormalInverseGammaRegressor` provides exact Bayesian inference using conjugate Normal-Inverse-Gamma priors. This approach assumes Gaussian rewards around a linear predictor.

```mermaid
graph LR
    LinearPredictor["Linear Predictor<br/>β^T x"] --> GaussianLikelihood["Gaussian Likelihood<br/>y ~ N(β^T x, σ²)"]
    GaussianLikelihood --> ConjugatePrior["Conjugate Prior<br/>Normal-Inverse-Gamma"]
    ConjugatePrior --> ExactPosterior["Exact Posterior<br/>Closed-form Updates"]
    ExactPosterior --> FastComputation["Fast Computation<br/>No Optimization"]
```

**Key characteristics:**
- Exact Bayesian inference with conjugate priors
- Assumes Gaussian outcomes (model mismatch for binary rewards)
- Fast computation with no iterative optimization
- Requires reward centering for binary outcomes

**Implementation details:**
- Uses `lam` parameter for ridge regression regularization
- Rewards centered at 0 by subtracting 0.5 for binary outcomes
- Works with `UpperConfidenceBound` policy for exploration

Sources: [docs/notebooks/linear-bandits.ipynb:91-106](), [docs/notebooks/linear-bandits.ipynb:163-181]()

### BayesianGLM Approach

The `BayesianGLM` uses logistic regression for binary outcomes with Laplace approximation for posterior inference.

```mermaid
graph LR
    LinearPredictor["Linear Predictor<br/>β^T x"] --> LogisticLikelihood["Logistic Likelihood<br/>p = sigmoid(β^T x)"]
    LogisticLikelihood --> GaussianPrior["Gaussian Prior<br/>β ~ N(0, α^-1 I)"]
    GaussianPrior --> MAPEstimate["MAP Estimate<br/>Iterative Optimization"]
    MAPEstimate --> LaplaceApprox["Laplace Approximation<br/>Posterior ≈ N(β_MAP, H^-1)"]
```

**Key characteristics:**
- Accurate likelihood modeling for binary outcomes
- Laplace approximation for posterior inference
- Slower computation requiring iterative optimization
- No need for reward centering

**Implementation details:**
- Uses `alpha` parameter for L2 regularization
- `link='logit'` for binary classification
- Natural handling of binary rewards without transformation

Sources: [docs/notebooks/linear-bandits.ipynb:227-263]()

## Implementation Patterns

### Basic Linear Bandit Setup

The linear bandit implementation follows the standard contextual bandit pattern with specialized learners:

```python
# NormalInverseGammaRegressor approach
normal_arms = [
    Arm(Article.article_1, learner=NormalInverseGammaRegressor(lam=10.0)),
    Arm(Article.article_2, learner=NormalInverseGammaRegressor(lam=10.0)),
    # ... more arms
]

# BayesianGLM approach  
glm_arms = [
    Arm(Article.article_1, learner=BayesianGLM(alpha=10.0, link='logit')),
    Arm(Article.article_2, learner=BayesianGLM(alpha=10.0, link='logit')),
    # ... more arms
]
```

### Context Processing

Linear bandits require structured context features. The example implementation uses:

| Feature | Description | Type |
|---------|-------------|------|
| Intercept | Constant term | `1.0` |
| User Age | Normalized age | `0-47` |
| User Gender | Binary encoding | `0` (female) or `1` (male) |

Sources: [docs/notebooks/linear-bandits.ipynb:210-220]()

### Reward Handling

Different approaches require different reward preprocessing:

**NormalInverseGammaRegressor:**
```python
# Center binary rewards around 0
reward_centered = reward - 0.5
agent.update(context, reward_centered)
```

**BayesianGLM:**
```python
# Use raw binary rewards
agent.update(context, reward)
```

Sources: [docs/notebooks/linear-bandits.ipynb:220](), [docs/notebooks/linear-bandits.ipynb:303]()

## Linear Bandit Execution Flow

```mermaid
sequenceDiagram
    participant Oracle as "ClickthroughOracle"
    participant Agent as "ContextualAgent"
    participant Policy as "UpperConfidenceBound"
    participant Learner as "LinearLearner"
    
    Oracle->>Agent: "set_context([1.0, age, gender])"
    Agent->>Policy: "pull(context)"
    Policy->>Learner: "sample() for each arm"
    Learner-->>Policy: "posterior samples"
    Policy-->>Agent: "selected_arm"
    Agent-->>Oracle: "recommended_article"
    
    Oracle->>Oracle: "generate_reward(article_coefs)"
    Oracle->>Agent: "update(context, reward)"
    Agent->>Learner: "partial_fit(context, reward)"
    Learner-->>Agent: "updated posterior"
```

Sources: [docs/notebooks/linear-bandits.ipynb:208-221]()

## Trade-offs and Considerations

### Computational Performance

| Approach | Inference | Speed | Memory |
|----------|-----------|-------|---------|
| `NormalInverseGammaRegressor` | Exact | Fast | Low |
| `BayesianGLM` | Approximate | Slow | Medium |

### Model Accuracy

| Approach | Binary Rewards | Gaussian Rewards | Regularization |
|----------|----------------|------------------|----------------|
| `NormalInverseGammaRegressor` | Model mismatch | Optimal | Ridge (`lam`) |
| `BayesianGLM` | Optimal | Suboptimal | L2 (`alpha`) |

### Exploration Strategy

Both approaches work with `UpperConfidenceBound` policy, which:
- Samples from posterior distributions
- Computes upper confidence bounds
- Balances exploration vs exploitation
- Reduces to Thompson sampling with single sample

Sources: [docs/notebooks/linear-bandits.ipynb:91-106](), [docs/notebooks/linear-bandits.ipynb:227-240]()

## Performance Characteristics

The linear bandit notebook demonstrates that both approaches:
- Achieve sublinear regret
- Learn effective article recommendations
- Handle contextual dependencies appropriately

The `BayesianGLM` approach typically shows slightly faster learning due to more accurate likelihood modeling, while `NormalInverseGammaRegressor` provides computational advantages for high-throughput scenarios.

Sources: [docs/notebooks/linear-bandits.ipynb:310-312]()

---

# Page: Delayed Rewards and Adversarial Environments

# Delayed Rewards and Adversarial Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bayesianbandits/policies/_exp3a.py](bayesianbandits/policies/_exp3a.py)
- [docs/notebooks/adversarial.ipynb](docs/notebooks/adversarial.ipynb)
- [docs/notebooks/delayed-reward.ipynb](docs/notebooks/delayed-reward.ipynb)
- [docs/notebooks/offline-learning.ipynb](docs/notebooks/offline-learning.ipynb)
- [docs/notebooks/persistence.ipynb](docs/notebooks/persistence.ipynb)
- [setup.cfg](setup.cfg)
- [tests/test_batch_pull.py](tests/test_batch_pull.py)

</details>



This page covers advanced scenarios where rewards are not immediately observable or where the environment actively adapts to exploit the bandit algorithm. These challenging conditions require specialized approaches beyond standard multi-armed bandit algorithms.

For basic contextual bandits with immediate rewards, see [Contextual Bandits and Offline Learning](#6.2). For model persistence strategies that support non-stationary environments, see [Model Persistence and Dynamic Configuration](#5.1).

## Understanding Delayed and Adversarial Scenarios

Multi-armed bandit problems become significantly more complex when assumptions about immediate feedback and stationary reward distributions are violated. The bayesianbandits library provides tools to handle two distinct but related challenges:

**Delayed Rewards**: Scenarios where actions are taken but rewards are observed after a significant delay. Examples include:
- Dynamic pricing where purchase decisions occur days after price setting
- Email campaign optimization where engagement metrics are collected over time
- Medical treatment selection where outcomes are observed weeks later

**Adversarial Environments**: Scenarios where reward distributions change in response to the algorithm's behavior or external factors. Examples include:
- Auction bidding where competitors adapt their strategies
- Content recommendation where user preferences shift
- Financial trading where market conditions respond to algorithmic actions

### Delay vs Non-Stationarity Distinction

```mermaid
graph LR
    A["Action Taken"] --> B["Reward Generated"]
    B --> C["Reward Observed"]
    
    D["Delayed Rewards"] --> E["Fixed delay between B and C"]
    F["Adversarial/Non-stationary"] --> G["Distribution of B changes over time"]
    
    A -.-> H["t=0"]
    B -.-> I["t=T_true"]
    C -.-> J["t=T_obs"]
    
    K["EXP3A"] --> L["Handles changing distributions"]
    M["Standard Thompson Sampling"] --> N["Handles delays via proper update timing"]
```

Sources: [docs/notebooks/delayed-reward.ipynb:8-18](), [bayesianbandits/policies/_exp3a.py:19-68]()

## Delayed Rewards Implementation

### Geographic Pricing Example

The library demonstrates delayed rewards through a geographic pricing scenario where demand parameters change over time, creating both delay and non-stationarity challenges.

```mermaid
graph TB
    A["GeographicPricing"] --> B["demand(location, price)"]
    A --> C["margin(location, price)"]
    A --> D["adjust_demand()"]
    
    E["ContextualAgent"] --> F["NormalInverseGammaRegressor"]
    E --> G["ThompsonSampling"]
    
    H["Daily Cycle"] --> I["pull(one_hot_encoding)"]
    I --> J["Price Actions"]
    J --> K["collect rewards"]
    K --> L["update(context, reward)"]
    L --> H
    
    M["Time-based Changes"] --> N["Step changes every 20 iterations"]
    M --> O["Constant upward drift"]
    
    D --> M
```

Sources: [docs/notebooks/delayed-reward.ipynb:32-86](), [docs/notebooks/delayed-reward.ipynb:135-163]()

### Handling Time-Varying Demand

The geographic pricing simulation incorporates multiple types of temporal variation:

| Change Type | Implementation | Purpose |
|-------------|---------------|---------|
| Step Changes | Every 20 iterations, alternate direction | Simulate market shocks |
| Continuous Drift | Small positive drift each iteration | Model gradual market evolution |
| Bounded Parameters | Clip demand parameters to reasonable ranges | Prevent unrealistic scenarios |

```python
# Example from the delayed reward notebook
def adjust_demand(self):
    # Step changes at fixed intervals
    if self.step_counter % 20 == 0:
        direction = 1 if (self.step_counter // 20) % 2 == 0 else -1
        step_size_intercept = direction * np.abs(np.random.uniform(8, 20, size=self.num_locations))
        self.demand_intercepts += step_size_intercept
    
    # Constant upward drift
    drift_intercept = np.full(self.num_locations, 0.05)
    self.demand_intercepts += drift_intercept
```

Sources: [docs/notebooks/delayed-reward.ipynb:50-77]()

## Adversarial Environments and EXP3A

### Algorithm Overview

The `EXP3A` class implements an adversarial bandit algorithm designed for environments where reward distributions can change arbitrarily, potentially in response to the algorithm's behavior.

```mermaid
graph TB
    A["EXP3A Policy"] --> B["Importance Weighting"]
    A --> C["Exponential Weights"]
    A --> D["Optional Exploration"]
    
    E["EXP3-IX Variant"] --> F["gamma=0.0"]
    E --> G["ix_gamma=eta/2"]
    E --> H["No forced exploration"]
    
    I["Standard EXP3"] --> J["gamma>0"]
    I --> K["ix_gamma=0.0"]
    I --> L["Forced exploration via mixing"]
    
    M["Adversarial Robustness"] --> N["1/(P(arm) + ix_gamma)"]
    M --> O["Prevents exploitation"]
    
    P["Contextual Support"] --> Q["Bayesian learners"]
    P --> R["No explicit policy enumeration"]
```

Sources: [bayesianbandits/policies/_exp3a.py:17-152]()

### EXP3A Configuration

The algorithm supports two main variants with different exploration strategies:

**EXP3-IX (Default Recommended)**:
```python
# Implicit exploration through regularized importance weights
policy = EXP3A(gamma=0.0, eta=2.0, ix_gamma=1.0)
```

**Standard EXP3**:
```python
# Explicit exploration through probability mixing
policy = EXP3A(gamma=0.1, eta=2.0, ix_gamma=0.0)
```

### Key Parameters

| Parameter | Purpose | Default | Notes |
|-----------|---------|---------|-------|
| `gamma` | Forced exploration rate | 0.0 | Each arm pulled with probability ≥ γ/K |
| `eta` | Temperature for exponential weights | 1.0 | Higher values create sharper distinctions |
| `ix_gamma` | Importance weight regularization | eta/2 | Prevents unstable updates |
| `samples` | Monte Carlo samples for expected rewards | 100 | Higher values improve accuracy |

Sources: [bayesianbandits/policies/_exp3a.py:154-173]()

## Implementation Patterns

### Batch Processing for Efficiency

```mermaid
graph LR
    A["Daily Decisions"] --> B["batch_sample_arms()"]
    B --> C["Vectorized Sampling"]
    C --> D["Multiple Contexts"]
    
    E["Sequential Updates"] --> F["update() per context"]
    F --> G["Importance Weighting"]
    G --> H["Bayesian Learning"]
    
    I["Context Matrix"] --> J["one_hot_encoding"]
    J --> K["Location Features"]
    K --> L["Global + Local Intercepts"]
```

The delayed rewards example demonstrates efficient batch processing:

```python
# Pull decisions for all locations simultaneously
decisions = agent.pull(one_hot_encoding)

# Collect rewards at day's end
rewards = [token.take_action(location) for location, token in enumerate(decisions)]

# Update each arm with context and reward
for token, reward, context_row in zip(decisions, rewards, one_hot_encoding):
    agent.select_for_update(token).update(
        np.atleast_2d(context_row), np.atleast_1d(reward)
    )
```

Sources: [docs/notebooks/delayed-reward.ipynb:194-205]()

### Hierarchical Modeling for Related Contexts

The geographic pricing example uses a "poor man's hierarchical model" approach:

```mermaid
graph TB
    A["NormalInverseGammaRegressor"] --> B["Global Intercept"]
    A --> C["Location-specific Intercepts"]
    
    D["Prior Configuration"] --> E["mu=[1000, 0, 0, ..., 0]"]
    D --> F["Global mean = 1000"]
    D --> G["Location means = 0"]
    
    H["Regularization Effect"] --> I["Pulls location estimates toward global"]
    H --> J["Improves learning for sparse locations"]
```

This creates implicit information sharing across locations while allowing individual adaptation.

Sources: [docs/notebooks/delayed-reward.ipynb:96-163]()

## Best Practices

### Choosing Between Approaches

**Use EXP3A when**:
- Environment is adversarial or highly non-stationary
- Reward distributions change in response to algorithm behavior
- Need robustness against worst-case scenarios
- Time horizon is unknown or variable

**Use Thompson Sampling with decay when**:
- Delays are predictable but rewards are eventually observed
- Environment is non-stationary but not adversarial
- Need to balance exploration with exploitation efficiently

### Hyperparameter Tuning

```mermaid
graph TB
    A["Reward Scale"] --> B["eta parameter"]
    B --> C["Larger rewards → smaller eta"]
    B --> D["Prevents numerical overflow"]
    
    E["Exploration Needs"] --> F["gamma vs ix_gamma"]
    F --> G["High exploration → larger gamma"]
    F --> H["Stability → larger ix_gamma"]
    
    I["Computational Budget"] --> J["samples parameter"]
    J --> K["More complex models → more samples"]
    J --> L["Simple models → fewer samples"]
```

### Model Persistence in Non-Stationary Environments

The library supports dynamic model modification for evolving scenarios:

```python
# Load existing model
loaded_agent = joblib.load("agent.pkl")

# Add new arms as market conditions change
new_arm = Arm("Action 3", learner=GammaRegressor(alpha=1, beta=1))
loaded_agent.add_arm(new_arm)

# Remove obsolete arms
loaded_agent.remove_arm("Action 2")
```

Sources: [docs/notebooks/persistence.ipynb:161-243]()

### Variance Decay for Adaptation

The library's Bayesian learners support variance-increasing decay to handle non-stationarity:

```python
# Configure learner to "forget" old data gradually
learner = NormalInverseGammaRegressor(mu=priors)
# Decay can be applied during updates to increase uncertainty about old observations
```

This allows the algorithm to adapt to changing conditions while maintaining learned knowledge.

Sources: [bayesianbandits/policies/_exp3a.py:51-54]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/notebooks/counts.ipynb](docs/notebooks/counts.ipynb)
- [docs/notebooks/demo.ipynb](docs/notebooks/demo.ipynb)
- [docs/notebooks/hybrid-bandits.ipynb](docs/notebooks/hybrid-bandits.ipynb)
- [docs/usage.rst](docs/usage.rst)

</details>



This page provides practical examples and step-by-step tutorials for implementing multi-armed bandits using the bayesianbandits library. The examples progress from basic non-contextual bandits to advanced contextual scenarios, demonstrating key concepts like exploration-exploitation tradeoffs, Bayesian updating, and production deployment patterns.

For conceptual background on agents, learners, and policies, see [Core Concepts](#2). For feature engineering and preprocessing capabilities, see [Feature Engineering](#4). For production deployment patterns, see [Advanced Usage](#5).

## Overview of Tutorial Progression

The tutorials follow a structured learning path designed to build understanding incrementally:

```mermaid
graph TD
    A["Basic Demo"] --> B["Contextual Bandits"]
    B --> C["Advanced Patterns"]
    A --> D["Policy Comparison"]
    C --> E["Production Deployment"]
    
    A --> F["6.1 Email Click-Through"]
    B --> G["6.2 Contextual & Offline Learning"]
    
    F --> H["ThompsonSampling + DirichletClassifier"]
    G --> I["UpperConfidenceBound + GammaRegressor"]
    I --> J["ContextualAgent"]
```

**Tutorial 6.1: Basic Demo** demonstrates fundamental bandit concepts using a simple two-armed bandit for email marketing optimization. **Tutorial 6.2: Contextual Bandits** extends this to incorporate user demographics and demonstrates offline learning from historical data.

Sources: [docs/usage.rst:8-18](), [docs/notebooks/demo.ipynb:8-23](), [docs/notebooks/counts.ipynb:8-21]()

## Core Bandit Workflow

All bandit implementations follow a consistent pull-update cycle that forms the foundation of online learning:

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant Environment
    participant Learner
    
    User->>Agent: "pull(context?)"
    Agent->>Learner: "sample() from posterior"
    Learner->>Agent: "arm predictions"
    Agent->>User: "selected action_token"
    User->>Environment: "execute action"
    Environment->>User: "observe reward"
    User->>Agent: "update(context?, reward)"
    Agent->>Learner: "partial_fit(reward)"
    Learner->>Learner: "update posterior"
```

The workflow involves three main code entities: `Agent` handles action selection, `Learner` performs Bayesian updating, and `Policy` balances exploration-exploitation. Each `Arm` combines an `action_token`, `learner`, and optional `reward_function`.

Sources: [docs/notebooks/demo.ipynb:149-166](), [docs/notebooks/counts.ipynb:103-111]()

## Basic Demo: Email Click-Through Optimization

The foundational tutorial demonstrates Thompson Sampling for A/B testing email layouts. This example uses a two-armed bandit to optimize click-through rates between status quo and proposed email designs.

### Problem Setup and Oracle

The demo creates an `EmailOracle` that simulates user responses to different email layouts:

```mermaid
graph LR
    EmailOracle["EmailOracle"] --> StatusQuo["status_quo_action()"]
    EmailOracle --> NewProposal["new_proposed_action()"]
    StatusQuo --> BernoulliReward["Bernoulli(0.05)"]
    NewProposal --> BernoulliReward2["Bernoulli(0.08)"]
    BernoulliReward --> Conversion["'C' or 'N'"]
    BernoulliReward2 --> Conversion
```

The oracle provides a realistic simulation where the new proposal has a small but meaningful lift over the status quo (8% vs 5% conversion rate).

Sources: [docs/notebooks/demo.ipynb:34-58]()

### Agent Configuration

The bandit uses `DirichletClassifier` learners with uninformative priors and `ThompsonSampling` policy:

```mermaid
graph TD
    Agent --> Arms["arms: List[Arm]"]
    Agent --> Policy["policy: ThompsonSampling"]
    
    Arms --> Arm1["Arm(EMAIL_STATUS_QUO)"]
    Arms --> Arm2["Arm(EMAIL_NEW_PROPOSAL)"]
    
    Arm1 --> Learner1["DirichletClassifier(alphas={'C': 0.5, 'N': 0.5})"]
    Arm2 --> Learner2["DirichletClassifier(alphas={'C': 0.5, 'N': 0.5})"]
    
    Arm1 --> RewardFunc["reward_func"]
    Arm2 --> RewardFunc
```

The `DirichletClassifier` uses conjugate priors for analytical Bayesian updates, while `ThompsonSampling` samples from posterior distributions to balance exploration and exploitation.

Sources: [docs/notebooks/demo.ipynb:89-166]()

### Batch Operations

The tutorial demonstrates both online and batch learning patterns. The batch approach simulates realistic deployment where feedback arrives in batches:

```mermaid
graph TD
    Week["Weekly Batch"] --> Actions["Pull 100 actions"]
    Actions --> Execute["Execute in environment"]
    Execute --> Feedback["Collect feedback"]
    Feedback --> Update["Batch update agent"]
    Update --> Week
    
    Update --> SelectArm["select_for_update(action_token)"]
    SelectArm --> UpdateLearner["update(reward)"]
```

This pattern is essential for production systems where rewards may be delayed or collected in batches.

Sources: [docs/notebooks/demo.ipynb:275-292]()

## Contextual Bandits and Count Data

The second tutorial extends to contextual bandits using count data, demonstrating how to incorporate user demographics and different reward distributions.

### Contextual Problem Setup

The example optimizes web storefront transactions using demographic context:

```mermaid
graph TD
    ContextualAgent --> ContextArms["context_arms"]
    ContextualAgent --> UCBPolicy["UpperConfidenceBound(0.84)"]
    
    ContextArms --> StatusQuoArm["Arm(STATUS_QUO)"]
    ContextArms --> ProposalArm["Arm(NEW_PROPOSAL)"]
    
    StatusQuoArm --> GammaLearner1["GammaRegressor(alpha=20, beta=1)"]
    ProposalArm --> GammaLearner2["GammaRegressor(alpha=20, beta=1)"]
    
    Context["X = demographics"] --> Pull["pull(X)"]
    Pull --> Action["action_token"]
    Action --> Reward["Poisson(λ) transactions"]
    Reward --> UpdateContext["update(X, reward)"]
```

The `ContextualAgent` learns separate models for each demographic segment, allowing personalized decision-making based on user characteristics.

Sources: [docs/notebooks/counts.ipynb:201-244]()

### Policy Comparison

The tutorial compares `ThompsonSampling` and `UpperConfidenceBound` policies:

```mermaid
graph LR
    ThompsonSampling["ThompsonSampling"] --> Sample["sample() from posterior"]
    UpperConfidenceBound["UpperConfidenceBound(confidence)"] --> UCB["μ + confidence_interval"]
    
    Sample --> Exploration["Natural exploration"]
    UCB --> ConfidenceInterval["Systematic exploration"]
    
    Exploration --> Dirichlet["Works with DirichletClassifier"]
    ConfidenceInterval --> Gamma["Works with GammaRegressor"]
```

`ThompsonSampling` samples from posterior distributions for natural exploration, while `UpperConfidenceBound` uses confidence intervals for systematic exploration.

Sources: [docs/notebooks/counts.ipynb:95-111]()

## Advanced Integration Patterns

### Pipeline Integration

The library integrates with sklearn preprocessing pipelines for production deployment:

```mermaid
graph TD
    AgentPipeline --> Preprocessing["StandardScaler, etc."]
    AgentPipeline --> Agent["ContextualAgent"]
    
    LearnerPipeline --> LearnerPreprocessing["Feature transformation"]
    LearnerPipeline --> Learner["NormalRegressor, etc."]
    
    Agent --> LearnerPipeline
    
    Context["Raw context"] --> AgentPipeline
    AgentPipeline --> ProcessedContext["Processed context"]
    ProcessedContext --> Action["action_token"]
```

The `AgentPipeline` preprocesses contexts before the agent sees them, while `LearnerPipeline` allows per-learner feature transformation.

Sources: [docs/usage.rst:84-104]()

### Delayed Reward Handling

Production systems often require handling delayed rewards through batch updating:

```mermaid
graph TD
    ActionStore["Action storage"] --> DelayedReward["Delayed reward arrival"]
    DelayedReward --> BatchUpdate["Batch update cycle"]
    
    BatchUpdate --> SelectArm["select_for_update(action_token)"]
    SelectArm --> UpdateLearner["learner.update(reward)"]
    
    Agent --> ActionMapping["action_token → arm mapping"]
    ActionMapping --> SelectArm
```

The `select_for_update(action_token)` method enables updating specific arms when rewards arrive asynchronously.

Sources: [docs/notebooks/demo.ipynb:288-292]()

## Code Entity Reference

### Core Classes

- `Agent`: Non-contextual bandits for simple A/B testing
- `ContextualAgent`: Contextual bandits with separate models per arm  
- `LipschitzContextualAgent`: Shared model across arms for large action spaces
- `Arm`: Combines `action_token`, `learner`, and optional `reward_function`

### Learners

- `DirichletClassifier`: Conjugate prior for binary/categorical outcomes
- `GammaRegressor`: Conjugate prior for count data (Poisson rewards)
- `NormalRegressor`: Conjugate prior for continuous rewards
- `BayesianGLM`: Generalized linear models with Laplace approximation

### Policies

- `ThompsonSampling`: Sample from posterior distributions
- `UpperConfidenceBound`: Use confidence intervals for exploration
- `EpsilonGreedy`: Simple epsilon-greedy exploration

### Pipelines

- `AgentPipeline`: Preprocessing pipeline for contexts
- `LearnerPipeline`: Preprocessing pipeline for learner features

Sources: [docs/usage.rst:67-80](), [docs/notebooks/demo.ipynb:90-94](), [docs/notebooks/counts.ipynb:103-111]()

---

# Page: Basic Demo: Email Click-Through Optimization

# Basic Demo: Email Click-Through Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/matrix_test.yml](.github/workflows/matrix_test.yml)
- [README.md](README.md)
- [docs/installation.rst](docs/installation.rst)
- [docs/notebooks/counts.ipynb](docs/notebooks/counts.ipynb)
- [docs/notebooks/demo.ipynb](docs/notebooks/demo.ipynb)

</details>



This page demonstrates how to use `bayesianbandits` to solve a simple two-armed bandit problem using Thompson Sampling. The example focuses on optimizing email newsletter click-through rates by comparing a status quo layout against a proposed new layout.

For more advanced contextual bandit examples, see [Contextual Bandits and Offline Learning](#6.2). For information about the underlying Thompson Sampling policy implementation, see [Policies](#2.3).

## Problem Overview

The tutorial demonstrates a common A/B testing scenario where we need to balance exploration (learning which email layout is better) and exploitation (using the better-performing layout) to maximize cumulative click-through performance. The problem is modeled as a Bernoulli bandit where each email view results in either a conversion (`C`) or no conversion (`N`).

## Simulation Environment

### EmailOracle Class

The demo uses an `EmailOracle` class to simulate the email campaign environment with two actions:

```mermaid
classDiagram
    class EmailOracle {
        +float a
        +float b  
        +List rewards_history
        +status_quo_action()
        +new_proposed_action()
    }
    
    class EmailActions {
        <<enumeration>>
        STATUS_QUO
        NEW_PROPOSAL
        +take_action(EmailOracle)
    }
    
    EmailActions --> EmailOracle : "calls methods on"
```

The oracle is configured with different conversion probabilities: 5% for the status quo and 8% for the proposed layout, representing a realistic scenario where the new design has a meaningful but modest improvement.

**Sources:** [docs/notebooks/demo.ipynb:34-58]()

## Agent Configuration

### Core Components Setup

The bandit agent consists of three main components working together:

```mermaid
graph TB
    subgraph "Agent Configuration"
        Agent["Agent"]
        Arms["arms[2]"]
        Policy["ThompsonSampling()"]
    end
    
    subgraph "Individual Arms"
        Arm1["Arm(EmailActions.STATUS_QUO)"]
        Arm2["Arm(EmailActions.NEW_PROPOSAL)"]
        Learner1["DirichletClassifier(alphas={'C': 0.5, 'N': 0.5})"]
        Learner2["DirichletClassifier(alphas={'C': 0.5, 'N': 0.5})"]
        RewardFunc["reward_func"]
    end
    
    Arms --> Arm1
    Arms --> Arm2
    Arm1 --> Learner1
    Arm2 --> Learner2
    Arm1 --> RewardFunc
    Arm2 --> RewardFunc
    Agent --> Arms
    Agent --> Policy
```

### DirichletClassifier Configuration

Each arm uses a `DirichletClassifier` with uninformative priors `Dirichlet(0.5, 0.5)`, expressing equal initial belief in both outcomes without strong assumptions about performance.

### Reward Function

The reward function extracts the conversion probability from the classifier's posterior samples:

```python
def reward_func(samples: NDArray[np.float64]) -> NDArray[np.float64]:
    return samples[..., conversion_column_index]
```

**Sources:** [docs/notebooks/demo.ipynb:89-166]()

## Learning Process

### Online Learning Simulation

The learning process follows this pattern:

```mermaid
sequenceDiagram
    participant Agent
    participant EmailOracle
    participant Environment
    
    loop "5000 iterations"
        Agent->>Agent: "pull() → action"
        Agent->>EmailOracle: "action.take_action()"
        EmailOracle->>Environment: "generate reward (C/N)"
        Environment->>Agent: "update(reward)"
        Agent->>Agent: "update posterior beliefs"
    end
```

Each iteration involves:
1. Agent selects an action using Thompson Sampling
2. Action is executed against the oracle
3. Binary reward (C/N) is observed
4. Agent updates its posterior beliefs

**Sources:** [docs/notebooks/demo.ipynb:182-186]()

### Batch Learning Pattern

The demo also shows a more realistic batch learning scenario where actions are collected over time periods (e.g., weekly) before updating:

```mermaid
graph LR
    subgraph "Weekly Cycle"
        A["Pull 100 actions"] --> B["Execute actions"]
        B --> C["Collect feedback"]
        C --> D["Batch update agent"]
        D --> A
    end
```

This pattern is more representative of real-world scenarios where feedback arrives with delays.

**Sources:** [docs/notebooks/demo.ipynb:275-292]()

## Key Implementation Classes

### Primary Components

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `Agent` | Orchestrates arm selection and learning | `pull()`, `update()` |
| `Arm` | Represents individual actions | Contains learner and reward function |
| `DirichletClassifier` | Bayesian learner for binary outcomes | `partial_fit()`, `sample()` |
| `ThompsonSampling` | Exploration/exploitation policy | `__call__()` |

### Supporting Classes

| Class | Purpose |
|-------|---------|
| `EmailOracle` | Simulates email campaign environment |
| `EmailActions` | Enum defining available actions |

**Sources:** [docs/notebooks/demo.ipynb:149-166]()

## Results Analysis

The demo shows how to analyze the learned posterior distributions by sampling from each arm's learned model. After training, the agent correctly identifies the proposed layout as superior, with the posterior distribution showing:

- Higher mean reward for the proposed action
- Narrower distribution indicating more exploration of the better-performing arm

This demonstrates Thompson Sampling's ability to automatically balance exploration and exploitation while learning the true performance characteristics.

**Sources:** [docs/notebooks/demo.ipynb:217-245]()

---

# Page: Contextual Bandits and Offline Learning

# Contextual Bandits and Offline Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/notebooks/adversarial.ipynb](docs/notebooks/adversarial.ipynb)
- [docs/notebooks/hybrid-bandits.ipynb](docs/notebooks/hybrid-bandits.ipynb)
- [docs/notebooks/offline-learning.ipynb](docs/notebooks/offline-learning.ipynb)
- [docs/notebooks/persistence.ipynb](docs/notebooks/persistence.ipynb)
- [docs/usage.rst](docs/usage.rst)

</details>



This document demonstrates advanced contextual bandit usage with historical data warm-starting. It covers implementing contextual decision systems that leverage existing data before deploying online, using a loan pricing optimization example. For basic bandit concepts, see [Basic Demo: Email Click-Through Optimization](#6.1). For production deployment patterns, see [Model Persistence and Dynamic Configuration](#5.1).

## Purpose and Scope

Contextual bandits extend multi-armed bandits by incorporating contextual information (user features, item attributes, environmental conditions) into decision-making. Unlike non-contextual bandits that treat all users identically, contextual bandits personalize decisions based on observed context.

Offline learning addresses the common scenario where historical data exists before deploying a bandit system. Rather than starting with uninformed priors, offline learning techniques use existing interaction data to initialize well-calibrated models, providing a "warm start" for online learning.

## Contextual Bandit Architecture

The bayesianbandits library provides three agent types for different contextual scenarios:

```mermaid
graph TB
    subgraph "Agent Types"
        Agent["Agent<br/>Non-contextual<br/>Identical treatment"]
        ContextualAgent["ContextualAgent<br/>Separate models per arm<br/>Different arm types"]
        LipschitzAgent["LipschitzContextualAgent<br/>Shared model across arms<br/>Large action spaces"]
    end
    
    subgraph "Core Components"
        Context["Context Features<br/>User/item attributes"]
        Arms["Arms with Learners<br/>NormalInverseGammaRegressor<br/>BayesianGLM"]
        Featurizers["Featurizers<br/>Transform context+action"]
    end
    
    subgraph "Learning Flow"
        Pull["pull(context)"]
        Update["update(context, reward)"]
        Model["Bayesian Model Updates"]
    end
    
    ContextualAgent --> Context
    LipschitzAgent --> Featurizers
    Context --> Pull
    Pull --> Update
    Update --> Model
    Arms --> Model
```

**Sources:** [docs/usage.rst:67-80](), [bayesianbandits system diagrams from context]()

## Agent Selection Guidelines

| Agent Type | Use Case | Model Structure | Example |
|------------|----------|-----------------|---------|
| `Agent` | Non-contextual A/B testing | Single model per arm | Email subject line testing |
| `ContextualAgent` | Different arm categories | Separate models per arm | Product category recommendations |
| `LipschitzContextualAgent` | Large action spaces | Shared model across arms | Article recommendation (1000s of articles) |

**Sources:** [docs/usage.rst:72-80]()

## Offline Learning Pattern

Offline learning enables warm-starting bandits with historical data before online deployment:

```mermaid
graph LR
    subgraph "Historical Data"
        Context["Context X<br/>Customer features"]
        Actions["Actions<br/>Historical decisions"]
        Rewards["Rewards<br/>Observed outcomes"]
    end
    
    subgraph "Offline Training"
        Learner["Bayesian Learners<br/>NormalInverseGammaRegressor<br/>BayesianGLM"]
        Prior["Informed Priors<br/>Historical evidence"]
    end
    
    subgraph "Online Deployment"
        Agent["Contextual Agent<br/>Warm-started models"]
        Online["Online Learning<br/>Continuous updates"]
    end
    
    Context --> Learner
    Actions --> Learner
    Rewards --> Learner
    Learner --> Prior
    Prior --> Agent
    Agent --> Online
```

**Sources:** [docs/notebooks/offline-learning.ipynb:8-12]()

## Implementation Example: Loan Pricing Optimization

The loan pricing example demonstrates contextual bandits for financial decision-making, optimizing interest rates based on customer credit profiles.

### Problem Setup

The system optimizes expected profit using the formula:
```
Expected Profit = P(conversion) × (Revenue - Cost of Risk)
```

Where:
- **Context**: Customer credit score (-5 to +5 range)
- **Actions**: Interest rates (10% vs 15%)  
- **Rewards**: Conversion-weighted profit

```mermaid
graph TB
    subgraph "Loan Oracle System"
        CreditScore["Credit Score<br/>Context: -5 to +5"]
        InterestRates["Interest Rates<br/>10% vs 15%"]
        
        ConversionRate["Conversion Model<br/>expit(context·coef + rate_effect)"]
        CostRisk["Cost of Risk<br/>[0.5, 0.3]"]
        Revenue["Revenue Model<br/>context·coef"]
    end
    
    subgraph "Reward Calculation"
        Conversion["conversion = binomial(1, p_conversion)"]
        Profit["reward = conversion × (revenue - cost_risk)"]
    end
    
    CreditScore --> ConversionRate
    InterestRates --> ConversionRate
    ConversionRate --> Conversion
    Revenue --> Profit
    CostRisk --> Profit
    Conversion --> Profit
```

**Sources:** [docs/notebooks/offline-learning.ipynb:52-121]()

### Oracle Implementation

The `LoanOracle` class simulates realistic loan approval dynamics:

```mermaid
graph LR
    subgraph "LoanOracle Components"
        TrueCoefs["true_coefs<br/>[[1, 0.2], [1, 0.15]]"]
        CostRisk["cost_of_risk<br/>[0.5, 0.3]"]
        RateEffect["conv_effect_of_interest_rate<br/>[0, -0.5]"]
    end
    
    subgraph "Methods"
        SetContext["set_context(context)"]
        GenerateReward["generate_reward()"]
        InterestRate10["interest_rate_10()"]
        InterestRate15["interest_rate_15()"]
    end
    
    TrueCoefs --> GenerateReward
    CostRisk --> GenerateReward
    RateEffect --> GenerateReward
    SetContext --> GenerateReward
```

**Sources:** [docs/notebooks/offline-learning.ipynb:52-121]()

### Contextual Agent Setup

Implementation uses `ContextualAgent` with separate models per interest rate:

```python
# Each arm has independent learner for different rate dynamics
arms = [
    Arm("10%", learner=NormalInverseGammaRegressor(lam=0.1, a=10.0, b=10.0)),
    Arm("15%", learner=NormalInverseGammaRegressor(lam=0.1, a=10.0, b=10.0))
]

agent = ContextualAgent(
    arms=arms,
    policy=ThompsonSampling(),
    random_seed=random_state
)
```

**Sources:** [docs/notebooks/offline-learning.ipynb context]()

### Learning Dynamics

The offline learning process demonstrates how historical data improves initial model calibration:

```mermaid
sequenceDiagram
    participant Oracle as "LoanOracle"
    participant Agent as "ContextualAgent"
    participant Learner as "NormalInverseGammaRegressor"
    
    Oracle->>Agent: set_context(credit_score)
    Agent->>Agent: pull() - select interest rate
    Oracle->>Oracle: generate_reward(rate, context)
    Agent->>Learner: update(context, reward)
    Learner->>Learner: Bayesian posterior update
    
    Note over Oracle,Learner: Repeat for historical data
    Note over Agent: Models now warm-started
```

**Sources:** [docs/notebooks/offline-learning.ipynb example flow]()

## Agent Persistence for Production

Production systems require model persistence across deployments and dynamic configuration updates:

```mermaid
graph TB
    subgraph "Persistence Workflow"
        Training["Initial Training<br/>Historical data"]
        Save["joblib.dump(agent, 'agent.pkl')"]
        Load["agent = joblib.load('agent.pkl')"]
        Update["Continue online learning"]
    end
    
    subgraph "Dynamic Configuration"
        AddArm["agent.add_arm(new_arm)"]
        RemoveArm["agent.remove_arm('action_token')"]
        Persist["joblib.dump(agent, 'agent.pkl')"]
    end
    
    Training --> Save
    Save --> Load
    Load --> Update
    Load --> AddArm
    AddArm --> Persist
    RemoveArm --> Persist
```

**Sources:** [docs/notebooks/persistence.ipynb:10-49]()

### Persistence Implementation

The persistence pattern preserves learned model state across sessions:

```python
# Save trained agent
joblib.dump(agent, "agent.pkl")

# Reload with preserved state  
loaded_agent = joblib.load("agent.pkl")

# Learned parameters preserved
print(f"Arm 1 parameters: {loaded_agent.arms[0].learner.coef_[1]}")
```

Dynamic arm management allows production flexibility:

```python
# Add new arm to existing agent
new_arm = Arm("Action 3", learner=GammaRegressor(alpha=1, beta=1))
loaded_agent.add_arm(new_arm)

# Remove underperforming arm
loaded_agent.remove_arm("Action 2")
```

**Sources:** [docs/notebooks/persistence.ipynb:84-169]()

## Advanced Integration Patterns

### Pipeline Integration

Contextual agents integrate with sklearn preprocessing pipelines for feature engineering:

```mermaid
graph LR
    subgraph "AgentPipeline"
        RawContext["Raw Context"]
        Scaler["StandardScaler"]
        Agent["ContextualAgent"]
        Decision["Action Selection"]
    end
    
    subgraph "LearnerPipeline"  
        Features["Processed Features"]
        Preprocessor["Feature Transform"]
        Learner["Bayesian Regressor"]
        Prediction["Model Output"]
    end
    
    RawContext --> Scaler
    Scaler --> Agent
    Agent --> Decision
    
    Features --> Preprocessor
    Preprocessor --> Learner
    Learner --> Prediction
```

**Sources:** [docs/usage.rst:86-104]()

### Large Action Spaces

For scenarios with thousands of possible actions, `LipschitzContextualAgent` uses shared models with featurizers:

```python
# Shared model across all articles
agent = LipschitzContextualAgent(
    learner=BayesianGLM(),
    featurizer=ArmFeaturizer(),  # Transforms (context, action) -> features
    policy=ThompsonSampling()
)
```

**Sources:** [docs/usage.rst:78-80](), [bayesianbandits architecture context]()

This approach enables efficient learning across large action spaces by sharing statistical strength between similar actions, essential for applications like article recommendation or product catalog optimization.

**Sources:** [docs/notebooks/offline-learning.ipynb](), [docs/notebooks/persistence.ipynb](), [docs/usage.rst:59-65]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.python-version](.python-version)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_exp3a.py](tests/test_exp3a.py)
- [uv.lock](uv.lock)

</details>



This document covers the development workflow, testing infrastructure, and build system for the bayesianbandits library. It provides information for contributors who want to understand how to set up a development environment, run tests, and contribute to the project.

For information about the actual testing of individual components and algorithms, see the examples in [Examples and Tutorials](#6). For details about the package structure and organization, see [Package Structure](#1.2).

## Development Environment Setup

The bayesianbandits project uses `uv` as its primary package manager and build tool. The development environment requires Python 3.10 or higher, as specified in [.python-version:1]().

### Required System Dependencies

The project requires several system-level dependencies for scientific computing and sparse matrix operations:

```bash
sudo apt-get install -y swig libsuitesparse-dev
```

These dependencies support the optional `scikit-sparse` package for CHOLMOD sparse matrix operations, which enhances performance for high-dimensional contextual bandits.

**Sources:** [.github/workflows/ci.yml:30-31](), [.github/workflows/build.yml:25-27]()

### Development Dependencies

The project defines comprehensive development dependencies in the `uv.lock` file, including:

| Category | Tools | Purpose |
|----------|--------|---------|
| Testing | `pytest`, `pytest-cov`, `coverage` | Unit testing and coverage reporting |
| Code Quality | `black`, `flake8`, `pyright` | Formatting, linting, and type checking |
| Documentation | `sphinx`, `sphinx-rtd-theme`, `nbsphinx`, `numpydoc` | Documentation generation |
| Development | `ipython`, `ipykernel`, `jupyter`, `matplotlib`, `pandas` | Interactive development |
| Profiling | `line-profiler` | Performance analysis |
| Optimization | `optuna` | Hyperparameter tuning |

**Sources:** [uv.lock:84-102](), [uv.lock:115-133]()

## Testing Infrastructure

### Test Organization

The test suite follows a modular structure that mirrors the package organization:

```mermaid
graph TB
    subgraph "Test Suite Structure"
        TestAPI["test_api.py<br/>Core API Testing"]
        TestEXP3A["test_exp3a.py<br/>EXP3A Algorithm Testing"]
        TestOther["Other test files<br/>Component-specific tests"]
    end
    
    subgraph "Test Categories"
        UnitTests["Unit Tests<br/>Individual component testing"]
        IntegrationTests["Integration Tests<br/>Agent workflow testing"]
        PropertyTests["Property Tests<br/>Algorithm behavior validation"]
    end
    
    subgraph "Test Fixtures"
        LearnerFixture["learner_class fixture<br/>Parameterized learner testing"]
        PolicyFixture["choice fixture<br/>Policy testing"]
        BanditFixture["bandit_instance fixture<br/>Agent testing"]
    end
    
    TestAPI --> UnitTests
    TestEXP3A --> PropertyTests
    TestAPI --> IntegrationTests
    
    LearnerFixture --> TestAPI
    PolicyFixture --> TestAPI
    BanditFixture --> TestAPI
```

**Sources:** [tests/test_api.py:1-468](), [tests/test_exp3a.py:1-712]()

### Core API Testing

The `TestBandits` class in `test_api.py` provides comprehensive testing of the core agent functionality:

```mermaid
graph LR
    subgraph "TestBandits Methods"
        TestPull["test_pull()<br/>Basic arm selection"]
        TestBatchPull["test_batch_pull()<br/>Multiple context handling"]
        TestUpdate["test_update()<br/>Learning from rewards"]
        TestDecay["test_decay()<br/>Forgetting mechanism"]
        TestArmOps["test_add_arm()<br/>test_remove_arm()<br/>Dynamic arm management"]
    end
    
    subgraph "Agent Types Tested"
        Agent["Agent<br/>Non-contextual bandits"]
        ContextualAgent["ContextualAgent<br/>Context-dependent decisions"]
    end
    
    subgraph "Learner Types Tested"
        DirichletClassifier["DirichletClassifier<br/>Classification tasks"]
        GammaRegressor["GammaRegressor<br/>Positive rewards"]
        NormalRegressor["NormalRegressor<br/>Continuous rewards"]
        NormalInverseGamma["NormalInverseGammaRegressor<br/>Bayesian linear regression"]
    end
    
    TestPull --> Agent
    TestPull --> ContextualAgent
    TestBatchPull --> ContextualAgent
    TestUpdate --> Agent
    TestUpdate --> ContextualAgent
    
    Agent --> DirichletClassifier
    Agent --> GammaRegressor
    ContextualAgent --> NormalRegressor
    ContextualAgent --> NormalInverseGamma
```

**Sources:** [tests/test_api.py:107-197](), [tests/test_api.py:28-51]()

### Specialized Algorithm Testing

The `test_exp3a.py` file demonstrates comprehensive testing of the EXP3A algorithm across multiple dimensions:

```mermaid
graph TB
    subgraph "EXP3A Test Classes"
        TestBasics["TestEXP3ABasics<br/>Initialization & parameters"]
        TestSelection["TestEXP3AArmSelection<br/>Selection mechanics"]
        TestUpdates["TestEXP3AUpdates<br/>Learning & importance weighting"]
        TestEdgeCases["TestEXP3AEdgeCases<br/>Boundary conditions"]
        TestProperties["TestEXP3AProperties<br/>Theoretical guarantees"]
    end
    
    subgraph "Testing Approaches"
        MockArms["Mock Arms<br/>Controlled reward simulation"]
        RealArms["Real Arms<br/>Actual learner integration"]
        AdversarialTests["Adversarial Testing<br/>Robustness validation"]
        StatisticalTests["Statistical Testing<br/>Convergence properties"]
    end
    
    TestBasics --> MockArms
    TestSelection --> RealArms
    TestUpdates --> RealArms
    TestEdgeCases --> MockArms
    TestProperties --> AdversarialTests
    TestProperties --> StatisticalTests
```

**Sources:** [tests/test_exp3a.py:21-58](), [tests/test_exp3a.py:60-170](), [tests/test_exp3a.py:417-552]()

### Test Fixtures and Parameterization

The test suite uses pytest fixtures to enable comprehensive parameterized testing:

```python
@pytest.fixture(params=[
    DirichletClassifier({1: 1.0, 2: 1.0}),
    GammaRegressor(alpha=1, beta=1),
    NormalRegressor(alpha=1, beta=1),
    NormalRegressor(alpha=1, beta=1, sparse=True),
    NormalInverseGammaRegressor(),
    NormalInverseGammaRegressor(sparse=True),
])
def learner_class(request):
    return request.param
```

This approach ensures that all core functionality is tested across different learner types and configurations, including sparse matrix support.

**Sources:** [tests/test_api.py:28-51](), [tests/test_api.py:54-67]()

## Continuous Integration Pipeline

### CI Workflow

The main CI workflow triggers on pushes to master and pull requests:

```mermaid
graph LR
    subgraph "CI Pipeline Steps"
        Checkout["actions/checkout@v4<br/>Get source code"]
        SetupUV["astral-sh/setup-uv@v5<br/>Install uv package manager"]
        SetupPython["actions/setup-python@v5<br/>Setup Python environment"]
        InstallDeps["Install Dependencies<br/>System + Python packages"]
        RunTests["uv run pytest<br/>Execute test suite"]
        UploadCov["codecov/codecov-action@v3<br/>Upload coverage"]
    end
    
    Checkout --> SetupUV
    SetupUV --> SetupPython
    SetupPython --> InstallDeps
    InstallDeps --> RunTests
    RunTests --> UploadCov
```

The CI pipeline runs on `ubuntu-latest` and includes comprehensive dependency installation and test execution with coverage reporting.

**Sources:** [.github/workflows/ci.yml:14-39]()

### Build and Release Pipeline

The build workflow handles package building and publishing to PyPI:

```mermaid
graph LR
    subgraph "Build Pipeline"
        TriggerRelease["Release Published<br/>GitHub release trigger"]
        SetupEnv["Environment Setup<br/>uv + Python + dependencies"]
        RunTests["Test Execution<br/>Full test suite"]
        Build["uv build<br/>Create distribution packages"]
        Publish["uv publish<br/>Upload to PyPI"]
    end
    
    TriggerRelease --> SetupEnv
    SetupEnv --> RunTests
    RunTests --> Build
    Build --> Publish
```

The build pipeline ensures that all releases are tested before publication and uses secure token-based authentication for PyPI uploads.

**Sources:** [.github/workflows/build.yml:4-37]()

## Development Tools and Workflow

### Code Quality Tools

The project enforces code quality through multiple tools:

- **black**: Code formatting with consistent style
- **flake8**: Linting for code quality issues  
- **pyright**: Static type checking for type safety

These tools are configured as development dependencies and can be run locally during development.

**Sources:** [uv.lock:116](), [uv.lock:118](), [uv.lock:128]()

### Testing Commands

The standard testing workflow uses pytest with coverage reporting:

```bash
# Run full test suite with coverage
uv run pytest --cov=./ --cov-report=xml

# Run specific test file
uv run pytest tests/test_api.py

# Run with verbose output
uv run pytest -v
```

The `--cov-report=xml` flag generates coverage reports compatible with external services like Codecov.

**Sources:** [.github/workflows/ci.yml:34]()

### Development Dependencies Setup

To set up a complete development environment:

1. Install system dependencies for sparse matrix support
2. Use `uv sync` to install all development dependencies
3. Run tests to verify the setup

```bash
# Install system dependencies
sudo apt-get install -y swig libsuitesparse-dev

# Install Python dependencies
uv sync

# Verify installation
uv run pytest
```

**Sources:** [.github/workflows/ci.yml:29-31]()

## Test Coverage and Quality Metrics

### Coverage Integration

The project integrates with Codecov for coverage tracking and reporting. Coverage reports are generated during CI runs and uploaded automatically, providing visibility into test coverage across the codebase.

The coverage configuration targets the entire project (`--cov=./`) and generates XML reports for integration with external services.

**Sources:** [.github/workflows/ci.yml:34](), [.github/workflows/ci.yml:36-39]()

### Testing Best Practices

The test suite demonstrates several best practices:

1. **Parameterized Testing**: Using fixtures to test multiple configurations
2. **Property-Based Testing**: Validating algorithm properties like sublinear regret
3. **Edge Case Testing**: Handling boundary conditions and extreme parameters
4. **Integration Testing**: Testing complete agent workflows
5. **Mock Testing**: Using controlled environments for predictable testing

**Sources:** [tests/test_api.py:28-51](), [tests/test_exp3a.py:420-472](), [tests/test_exp3a.py:287-342]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.python-version](.python-version)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_exp3a.py](tests/test_exp3a.py)
- [tests/test_normal_estimators.py](tests/test_normal_estimators.py)
- [tests/test_solver_detection.py](tests/test_solver_detection.py)
- [tests/test_sparse_bayesian_linear_regression.py](tests/test_sparse_bayesian_linear_regression.py)

</details>



This document covers the testing infrastructure for the bayesianbandits library, including the test suite organization, CI/CD pipeline, and development workflows. For information about the documentation build system and dependency management, see [Documentation and Build System](#7.2).

## Test Suite Organization

The test suite is organized into specialized modules that comprehensively test different aspects of the library:

| Test Module | Purpose | Key Test Classes |
|-------------|---------|------------------|
| `tests/test_api.py` | Main API functionality, agents, policies | `TestBandits`, `TestTopK`, `TestSampleWeight` |
| `tests/test_normal_estimators.py` | Normal regression estimators | Parametrized tests for `NormalRegressor`, `NormalInverseGammaRegressor` |
| `tests/test_sparse_bayesian_linear_regression.py` | Sparse matrix operations | `TestCovViaSparsePrecision` |
| `tests/test_exp3a.py` | EXP3A policy implementation | `TestEXP3ABasics`, `TestEXP3AArmSelection`, `TestEXP3AUpdates` |
| `tests/test_solver_detection.py` | Sparse solver detection | Solver availability tests |

**Test Suite Architecture**

```mermaid
graph TB
    subgraph "Core API Tests"
        TestBandits["TestBandits"]
        TestTopK["TestTopK"] 
        TestSampleWeight["TestSampleWeight"]
    end
    
    subgraph "Component Tests"
        TestNormalEstimators["Normal Estimator Tests"]
        TestSparseOps["TestCovViaSparsePrecision"]
        TestEXP3A["EXP3A Test Classes"]
        TestSolver["Solver Detection Tests"]
    end
    
    subgraph "Test Fixtures"
        learner_class["learner_class fixture"]
        choice["choice fixture"] 
        bandit_instance["bandit_instance fixture"]
        suitesparse_envvar["suitesparse_envvar fixture"]
    end
    
    subgraph "Core Library Components"
        Agent["Agent"]
        ContextualAgent["ContextualAgent"]
        Policies["EpsilonGreedy, ThompsonSampling, UpperConfidenceBound"]
        Learners["NormalRegressor, NormalInverseGammaRegressor, DirichletClassifier"]
        SparseOps["CovViaSparsePrecision, SparseSolver"]
    end
    
    TestBandits --> Agent
    TestBandits --> ContextualAgent
    TestBandits --> Policies
    TestTopK --> ContextualAgent
    TestSampleWeight --> Policies
    
    TestNormalEstimators --> Learners
    TestSparseOps --> SparseOps
    TestEXP3A --> Policies
    TestSolver --> SparseOps
    
    learner_class --> TestBandits
    choice --> TestBandits
    bandit_instance --> TestBandits
    suitesparse_envvar --> TestNormalEstimators
```

Sources: [tests/test_api.py:1-468](), [tests/test_normal_estimators.py:1-50](), [tests/test_sparse_bayesian_linear_regression.py:1-167](), [tests/test_exp3a.py:1-704](), [tests/test_solver_detection.py:1-46]()

## CI/CD Pipeline Architecture

The CI/CD system uses GitHub Actions with two main workflows for continuous integration and deployment:

**CI/CD Pipeline Flow**

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMaster["Push to master"]
        PullRequest["Pull Request to master"]
        Release["Release published"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "CI Workflow (ci.yml)"
        Checkout1["actions/checkout@v4"]
        InstallUV1["astral-sh/setup-uv@v5"]
        SetupPython1["actions/setup-python@v5"]
        InstallDeps1["Install swig libsuitesparse-dev"]
        UVSync1["uv sync"]
        RunTests["uv run pytest --cov=./ --cov-report=xml"]
        UploadCoverage["codecov/codecov-action@v3"]
    end
    
    subgraph "Build Workflow (build.yml)"
        Checkout2["actions/checkout@v3.3.0"]
        InstallUV2["astral-sh/setup-uv@v5"]
        SetupPython2["actions/setup-python@v5"]
        InstallDeps2["Install swig libsuitesparse-dev"]
        UVSync2["uv sync"]
        RunTests2["uv run pytest --cov=./ --cov-report=xml"]
        BuildPublish["uv build && uv publish"]
    end
    
    subgraph "External Services"
        Codecov["Codecov Coverage"]
        PyPI["PyPI Package Registry"]
    end
    
    PushMaster --> Checkout1
    PullRequest --> Checkout1
    Release --> Checkout2
    Manual --> Checkout2
    
    Checkout1 --> InstallUV1
    InstallUV1 --> SetupPython1
    SetupPython1 --> InstallDeps1
    InstallDeps1 --> UVSync1
    UVSync1 --> RunTests
    RunTests --> UploadCoverage
    UploadCoverage --> Codecov
    
    Checkout2 --> InstallUV2
    InstallUV2 --> SetupPython2
    SetupPython2 --> InstallDeps2
    InstallDeps2 --> UVSync2
    UVSync2 --> RunTests2
    RunTests2 --> BuildPublish
    BuildPublish --> PyPI
```

Sources: [.github/workflows/ci.yml:1-39](), [.github/workflows/build.yml:1-38]()

### CI Workflow Configuration

The main CI workflow ([`.github/workflows/ci.yml:1-39]()) runs on every push and pull request to master:

1. **Environment Setup**: Uses `uv` for fast dependency management with `astral-sh/setup-uv@v5`
2. **Python Version**: Reads from [`.python-version:1`]() (Python 3.10)
3. **System Dependencies**: Installs `swig` and `libsuitesparse-dev` for sparse matrix operations
4. **Test Execution**: Runs `pytest` with coverage reporting
5. **Coverage Upload**: Sends coverage reports to Codecov using `CODECOV_TOKEN`

### Build and Publish Workflow

The build workflow ([`.github/workflows/build.yml:1-38]()) handles package publishing:

1. **Triggered By**: Release events and manual dispatch
2. **Quality Gate**: Runs full test suite before building
3. **Package Build**: Uses `uv build` to create distribution packages
4. **Publishing**: Publishes to PyPI using `UV_PUBLISH_TOKEN`

## Test Configuration and Fixtures

The test suite uses pytest fixtures extensively for parameterized testing and dependency injection:

**Test Fixture Dependencies**

```mermaid
graph TB
    subgraph "Core Fixtures"
        learner_class["learner_class fixture"]
        choice["choice fixture"]
        bandit_instance["bandit_instance fixture"]
        suitesparse_envvar["suitesparse_envvar fixture"]
    end
    
    subgraph "Parameterized Learners"
        DirichletClassifier["DirichletClassifier({1: 1.0, 2: 1.0})"]
        GammaRegressor["GammaRegressor(alpha=1, beta=1)"]
        NormalRegressor["NormalRegressor(alpha=1, beta=1)"]
        NormalRegressor_sparse["NormalRegressor(sparse=True)"]
        NormalInverseGammaRegressor["NormalInverseGammaRegressor()"]
        NormalInverseGammaRegressor_sparse["NormalInverseGammaRegressor(sparse=True)"]
    end
    
    subgraph "Parameterized Policies"
        EpsilonGreedy["EpsilonGreedy(0.8)"]
        ThompsonSampling["ThompsonSampling()"]
        UpperConfidenceBound["UpperConfidenceBound(0.68)"]
    end
    
    subgraph "Test Classes"
        TestBandits["TestBandits"]
        TestTopK["TestTopK"]
        TestSampleWeight["TestSampleWeight"]
        TestNormalEstimators["Normal Estimator Tests"]
    end
    
    subgraph "Sparse Solver Configuration"
        SparseSolver_SUPERLU["SparseSolver.SUPERLU"]
        SparseSolver_CHOLMOD["SparseSolver.CHOLMOD"]
    end
    
    learner_class --> DirichletClassifier
    learner_class --> GammaRegressor
    learner_class --> NormalRegressor
    learner_class --> NormalRegressor_sparse
    learner_class --> NormalInverseGammaRegressor
    learner_class --> NormalInverseGammaRegressor_sparse
    
    choice --> EpsilonGreedy
    choice --> ThompsonSampling
    choice --> UpperConfidenceBound
    
    bandit_instance --> learner_class
    bandit_instance --> choice
    
    suitesparse_envvar --> SparseSolver_SUPERLU
    suitesparse_envvar --> SparseSolver_CHOLMOD
    
    TestBandits --> bandit_instance
    TestTopK --> bandit_instance
    TestSampleWeight --> bandit_instance
    TestNormalEstimators --> suitesparse_envvar
```

Sources: [tests/test_api.py:28-104](), [tests/test_normal_estimators.py:23-31]()

### Key Test Fixtures

#### `learner_class` Fixture
The `learner_class` fixture ([tests/test_api.py:28-51]()) provides parameterized learner instances:
- `DirichletClassifier` with uniform priors
- `GammaRegressor` with alpha=1, beta=1 
- `NormalRegressor` in both dense and sparse configurations
- `NormalInverseGammaRegressor` in both dense and sparse configurations

#### `bandit_instance` Fixture
The `bandit_instance` fixture ([tests/test_api.py:73-104]()) creates fully configured agent instances:
- Supports both `Agent` and `ContextualAgent` types
- Combines learner and policy fixtures
- Handles reward function setup for classification vs regression

#### `suitesparse_envvar` Fixture
The `suitesparse_envvar` fixture ([tests/test_normal_estimators.py:23-31]()) enables testing with different sparse solvers:
- `SparseSolver.SUPERLU` for basic sparse operations
- `SparseSolver.CHOLMOD` for high-performance sparse factorization

## Development Workflow Testing

### Parametrized Testing Patterns

The test suite extensively uses pytest parametrization for comprehensive coverage:

```python
@pytest.mark.parametrize("sparse", [True, False])
@pytest.mark.parametrize("obs", [1, 2, 3, 4])
@pytest.mark.parametrize("covariates", [1, 2, 3, 4])
def test_normal_regressor_predict_covariates(obs, covariates, sparse):
    # Test implementation
```

This pattern appears in [tests/test_normal_estimators.py:353-378]() and ensures thorough testing across different configurations.

### Test Categories

#### API Integration Tests
- **Agent Functionality**: `test_pull()`, `test_update()`, `test_decay()` ([tests/test_api.py:107-171]())
- **Dynamic Configuration**: `test_add_arm()`, `test_remove_arm()` ([tests/test_api.py:198-224]())
- **Top-K Selection**: Comprehensive testing of multi-arm selection ([tests/test_api.py:275-402]())

#### Numerical Correctness Tests
- **Bayesian Updates**: Verification of posterior calculations ([tests/test_normal_estimators.py:45-125]())
- **Sparse Matrix Operations**: Accuracy against scipy implementations ([tests/test_sparse_bayesian_linear_regression.py:94-166]())
- **Sample Weights**: Mathematical correctness of weighted updates ([tests/test_normal_estimators.py:412-648]())

#### Edge Case and Robustness Tests
- **Adversarial Environments**: EXP3A robustness testing ([tests/test_exp3a.py:473-552]())
- **Numerical Stability**: Extreme parameter testing ([tests/test_exp3a.py:287-342]())
- **Solver Fallbacks**: Handling missing sparse libraries ([tests/test_solver_detection.py:16-46]())

### Test Environment Management

The test suite handles optional dependencies gracefully:

| Component | Required Dependencies | Fallback Behavior |
|-----------|----------------------|-------------------|
| Sparse Operations | `swig`, `libsuitesparse-dev` | Falls back to `SparseSolver.SUPERLU` |
| CHOLMOD Support | `scikit-sparse` | Detected at runtime via `solver` variable |
| Coverage Reporting | `pytest-cov` | Integrated into CI/CD pipeline |

Sources: [tests/test_solver_detection.py:1-46](), [.github/workflows/ci.yml:29-34]()

## Coverage and Quality Metrics

### Test Coverage Configuration

The test suite generates XML coverage reports using `pytest-cov`:
- **Command**: `uv run pytest --cov=./ --cov-report=xml`
- **Integration**: Reports uploaded to Codecov on every CI run
- **Token**: Secured via `CODECOV_TOKEN` GitHub secret

### Quality Assurance Practices

1. **Comprehensive Parametrization**: Tests run across multiple configurations (sparse/dense, different solvers, various parameters)
2. **Numerical Validation**: Mathematical correctness verified through hand-calculated expected values
3. **Integration Testing**: Full end-to-end workflows tested through agent interactions
4. **Edge Case Coverage**: Boundary conditions and error states explicitly tested

Sources: [.github/workflows/ci.yml:34-39](), [tests/test_api.py:245-259](), [tests/test_normal_estimators.py:562-596]()

---

# Page: Documentation and Build System

# Documentation and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page covers the build system configuration, dependency management, and documentation generation infrastructure for the bayesianbandits library. It details how the project is packaged, tested, and deployed through automated pipelines.

For information about the testing infrastructure and CI/CD workflows, see [Testing Infrastructure](#7.1). For details about the package structure and module organization, see [Package Structure](#1.2).

## Build System Configuration

The bayesianbandits project uses a modern Python build system based on `hatchling` as the build backend, with project metadata and configuration centralized in `pyproject.toml`.

### Build System Architecture

```mermaid
graph TB
    subgraph "Build Configuration"
        pyproject["pyproject.toml"]
        build_system["build-system"]
        hatchling["hatchling"]
    end
    
    subgraph "Project Metadata"
        name["name: bayesianbandits"]
        version["version: 1.1.0"]
        description["description"]
        authors["authors"]
        python_req["requires-python: >=3.10"]
        readme["readme: README.md"]
    end
    
    subgraph "Dependencies"
        core_deps["dependencies"]
        dev_groups["dependency-groups"]
        scipy["scipy>=1.14.0"]
        numpy["numpy>=1.23.5"]
        sklearn["scikit-learn>=1.4.2"]
        attrs["attrs>=21.2.0"]
        typing_ext["typing-extensions>=4.8.0"]
    end
    
    subgraph "Tool Configuration"
        pytest_config["tool.pytest.ini_options"]
        pyright_config["tool.pyright"]
        uv_config["tool.uv"]
    end
    
    pyproject --> build_system
    build_system --> hatchling
    pyproject --> name
    pyproject --> version
    pyproject --> description
    pyproject --> authors
    pyproject --> python_req
    pyproject --> readme
    pyproject --> core_deps
    pyproject --> dev_groups
    core_deps --> scipy
    core_deps --> numpy
    core_deps --> sklearn
    core_deps --> attrs
    core_deps --> typing_ext
    pyproject --> pytest_config
    pyproject --> pyright_config
    pyproject --> uv_config
```

The build system is configured with `hatchling` as the build backend, which provides modern Python packaging capabilities. The project requires Python 3.10 or higher and includes comprehensive metadata for PyPI distribution.

**Sources:** [pyproject.toml:51-53]()

### Core Dependencies

The project has a carefully curated set of core dependencies that provide the mathematical and machine learning foundations:

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `scipy` | `>=1.14.0` | Scientific computing, sparse matrices, statistical functions |
| `numpy` | `>=1.23.5` | Numerical arrays and mathematical operations |
| `scikit-learn` | `>=1.4.2` | Machine learning utilities and preprocessing |
| `attrs` | `>=21.2.0` | Class definition and validation |
| `typing-extensions` | `>=4.8.0` | Type hints and annotations |

**Sources:** [pyproject.toml:8-14]()

## Dependency Management

The project uses `uv` as the primary dependency resolver and package manager, with dependency groups for different development workflows.

### Dependency Groups Architecture

```mermaid
graph TB
    subgraph "Dependency Groups"
        dev_group["dev"]
        cholmod_group["cholmod"]
        default_groups["default-groups"]
    end
    
    subgraph "Development Dependencies"
        pytest["pytest>=8.1.1"]
        black["black>=24.3.0"]
        flake8["flake8>=7.0.0"]
        ipython["ipython>=8.16.1"]
        coverage["coverage>=7.4.4"]
        pyright["pyright==1.1.402"]
    end
    
    subgraph "Documentation Dependencies"
        sphinx["sphinx>=7.2.6"]
        rtd_theme["sphinx-rtd-theme>=1.3.0"]
        numpydoc["numpydoc>=1.7.0"]
        nbsphinx["nbsphinx>=0.9.3"]
    end
    
    subgraph "Optional Dependencies"
        scikit_sparse["scikit-sparse>=0.4.15"]
        matplotlib["matplotlib>=3.8.4"]
        pandas["pandas>=2.2.3"]
        optuna["optuna>=4.0.0"]
        ipywidgets["ipywidgets>=8.1.5"]
    end
    
    subgraph "Lock File"
        uv_lock["uv.lock"]
        pinned_versions["pinned versions"]
        resolution_markers["resolution-markers"]
    end
    
    dev_group --> pytest
    dev_group --> black
    dev_group --> flake8
    dev_group --> ipython
    dev_group --> coverage
    dev_group --> pyright
    dev_group --> sphinx
    dev_group --> rtd_theme
    dev_group --> numpydoc
    dev_group --> nbsphinx
    dev_group --> matplotlib
    dev_group --> pandas
    dev_group --> optuna
    dev_group --> ipywidgets
    
    cholmod_group --> scikit_sparse
    
    default_groups --> dev_group
    default_groups --> cholmod_group
    
    uv_lock --> pinned_versions
    uv_lock --> resolution_markers
```

The dependency management system uses `uv` for fast and reliable dependency resolution. The `uv.lock` file contains precisely pinned versions for reproducible builds across different environments.

**Sources:** [pyproject.toml:16-42](), [uv.lock:1-7]()

### Optional Dependencies

The `cholmod` group provides optional support for high-performance sparse matrix operations:

```python
[dependency-groups]
cholmod = ["scikit-sparse>=0.4.15,<0.5"]
```

This allows users to install enhanced sparse matrix capabilities when needed, particularly for large-scale linear bandit problems.

**Sources:** [pyproject.toml:36]()

## Documentation System

The documentation system uses Sphinx with specialized extensions for API documentation, notebook integration, and mathematical notation rendering.

### Documentation Build Pipeline

```mermaid
graph LR
    subgraph "Source Files"
        rst_files["*.rst files"]
        py_files["*.py files"]
        notebooks["*.ipynb files"]
    end
    
    subgraph "Sphinx Configuration"
        conf_py["docs/conf.py"]
        rtd_yaml[".readthedocs.yaml"]
        sphinx_config["sphinx configuration"]
    end
    
    subgraph "Extensions"
        numpydoc_ext["numpydoc"]
        nbsphinx_ext["nbsphinx"]
        rtd_theme_ext["sphinx-rtd-theme"]
        autodoc["sphinx.ext.autodoc"]
    end
    
    subgraph "Build Process"
        sphinx_build["sphinx-build"]
        html_output["HTML output"]
        api_docs["API documentation"]
    end
    
    subgraph "Deployment"
        readthedocs["Read the Docs"]
        github_pages["GitHub Pages"]
        published_docs["Published Documentation"]
    end
    
    rst_files --> sphinx_build
    py_files --> sphinx_build
    notebooks --> nbsphinx_ext
    
    conf_py --> sphinx_config
    rtd_yaml --> sphinx_config
    
    numpydoc_ext --> sphinx_build
    nbsphinx_ext --> sphinx_build
    rtd_theme_ext --> sphinx_build
    autodoc --> sphinx_build
    
    sphinx_build --> html_output
    sphinx_build --> api_docs
    
    html_output --> readthedocs
    html_output --> github_pages
    readthedocs --> published_docs
    github_pages --> published_docs
```

The documentation system integrates multiple tools to create comprehensive API documentation with examples and tutorials.

**Sources:** [pyproject.toml:25-28](), [.readthedocs.yaml:18-19]()

### Read the Docs Configuration

The `.readthedocs.yaml` file configures automated documentation building:

```yaml
version: 2
build:
  os: "ubuntu-22.04"
  tools:
    python: "3.10"
  jobs:
    post_install:
      - pip install uv
      - UV_PROJECT_ENVIRONMENT=$READTHEDOCS_VIRTUALENV_PATH uv sync --frozen --no-group cholmod
```

This configuration ensures consistent documentation builds using the same dependency management system as local development.

**Sources:** [.readthedocs.yaml:1-16]()

## Tool Configuration

The project includes configuration for various development tools integrated into the build system.

### Development Tools Configuration

```mermaid
graph TB
    subgraph "Code Quality Tools"
        black_config["black: code formatting"]
        flake8_config["flake8: linting"]
        pyright_config["pyright: type checking"]
    end
    
    subgraph "Testing Tools"
        pytest_config["pytest.ini_options"]
        coverage_config["coverage: test coverage"]
        doctest_modules["--doctest-modules"]
        filter_warnings["filterwarnings"]
    end
    
    subgraph "Type Checking"
        pyright_include["include: bayesianbandits, tests"]
        type_checking_mode["typeCheckingMode: standard"]
        pyright_version["pyright==1.1.402"]
    end
    
    subgraph "Package Management"
        uv_default_groups["default-groups: dev, cholmod"]
        uv_sync["uv sync --frozen"]
        dependency_resolution["dependency resolution"]
    end
    
    black_config --> pyproject["pyproject.toml"]
    flake8_config --> pyproject
    pyright_config --> pyproject
    pytest_config --> pyproject
    coverage_config --> pyproject
    
    pytest_config --> doctest_modules
    pytest_config --> filter_warnings
    
    pyright_config --> pyright_include
    pyright_config --> type_checking_mode
    pyright_config --> pyright_version
    
    uv_default_groups --> pyproject
    uv_sync --> dependency_resolution
```

The tool configuration ensures consistent code quality and testing across development environments.

**Sources:** [pyproject.toml:44-57]()

### Testing Configuration

The `pytest` configuration enables comprehensive testing including docstring examples:

```toml
[tool.pytest.ini_options]
addopts = "--doctest-modules -v"
filterwarnings = "ignore::DeprecationWarning"
```

This configuration automatically runs doctests alongside regular unit tests, ensuring that code examples in documentation remain functional.

**Sources:** [pyproject.toml:55-57]()

### Type Checking Configuration

The `pyright` configuration provides static type checking for the entire codebase:

```toml
[tool.pyright]
include = ["bayesianbandits", "tests"]
typeCheckingMode = "standard"
```

This ensures type safety across both the main package and test suite, with a specific pinned version for reproducible type checking results.

**Sources:** [pyproject.toml:44-49]()

## Build and Deployment Workflow

The build system integrates with continuous integration and deployment pipelines to ensure reliable package distribution.

### CI/CD Integration Architecture

```mermaid
graph TB
    subgraph "Source Control"
        git_repo["Git Repository"]
        main_branch["main branch"]
        feature_branches["feature branches"]
        tags["version tags"]
    end
    
    subgraph "Build System"
        pyproject_toml["pyproject.toml"]
        uv_lock["uv.lock"]
        hatchling_backend["hatchling build backend"]
    end
    
    subgraph "Testing Pipeline"
        pytest_runner["pytest execution"]
        doctest_runner["doctest execution"]
        coverage_report["coverage reporting"]
        type_checking["pyright type checking"]
    end
    
    subgraph "Documentation Pipeline"
        sphinx_build_process["sphinx build"]
        readthedocs_build["Read the Docs build"]
        api_generation["API documentation generation"]
    end
    
    subgraph "Package Distribution"
        wheel_build["wheel building"]
        sdist_build["source distribution"]
        pypi_upload["PyPI upload"]
        test_pypi["TestPyPI"]
    end
    
    git_repo --> main_branch
    git_repo --> feature_branches
    git_repo --> tags
    
    main_branch --> pyproject_toml
    pyproject_toml --> uv_lock
    pyproject_toml --> hatchling_backend
    
    feature_branches --> pytest_runner
    pytest_runner --> doctest_runner
    doctest_runner --> coverage_report
    coverage_report --> type_checking
    
    main_branch --> sphinx_build_process
    sphinx_build_process --> readthedocs_build
    readthedocs_build --> api_generation
    
    tags --> hatchling_backend
    hatchling_backend --> wheel_build
    hatchling_backend --> sdist_build
    wheel_build --> pypi_upload
    sdist_build --> pypi_upload
    pypi_upload --> test_pypi
```

The integrated build system ensures that code quality, testing, documentation, and packaging are all maintained consistently throughout the development lifecycle.

**Sources:** [pyproject.toml:1-58](), [.readthedocs.yaml:1-20]()