<!-- source: DeepWiki mcp.deepwiki.com · repo bayesianbandits/bayesianbandits · page 5 Advanced Usage · fetched 2026-12-07 -->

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

