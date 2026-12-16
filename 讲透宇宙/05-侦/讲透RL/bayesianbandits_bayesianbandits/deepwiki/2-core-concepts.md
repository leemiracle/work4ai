<!-- source: DeepWiki mcp.deepwiki.com · repo bayesianbandits/bayesianbandits · page 2 Core Concepts · fetched 2026-12-07 -->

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

