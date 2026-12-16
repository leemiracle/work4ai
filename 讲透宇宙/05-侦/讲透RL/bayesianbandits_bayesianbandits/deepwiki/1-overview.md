<!-- source: DeepWiki mcp.deepwiki.com · repo bayesianbandits/bayesianbandits · page 1 Overview · fetched 2026-12-07 -->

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

