<!-- source: DeepWiki mcp.deepwiki.com · repo david-cortes/contextualbandits · page 5 Examples and Tutorials · fetched 2026-12-07 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/offpolicy_learning.ipynb](example/offpolicy_learning.ipynb)
- [example/online_contextual_bandits.ipynb](example/online_contextual_bandits.ipynb)
- [plots/offpolicy.png](plots/offpolicy.png)

</details>



This section provides practical examples and step-by-step tutorials demonstrating how to use the contextualbandits package for different scenarios. The examples cover both online contextual bandit algorithms and off-policy learning techniques, using real datasets to illustrate key concepts and implementation patterns.

For information about the underlying algorithm implementations, see [Core Modules](#2). For policy evaluation methods, see [Policy Evaluation](#2.3).

## Overview

The package includes two comprehensive Jupyter notebook tutorials that demonstrate different aspects of contextual bandit learning:

| Tutorial | File | Focus Area | Key Algorithms |
|----------|------|------------|----------------|
| Online Learning | `example/online_contextual_bandits.ipynb` | Real-time policy learning with exploration-exploitation | `BootstrappedUCB`, `BootstrappedTS`, `EpsilonGreedy`, `AdaptiveGreedy` |
| Off-policy Learning | `example/offpolicy_learning.ipynb` | Learning from historical data with bias correction | `OffsetTree`, `DoublyRobustEstimator`, `SeparateClassifiers` |

Both tutorials use the Bibtex multi-label dataset to simulate contextual bandit scenarios where only partial reward information is available.

## Tutorial Architecture

```mermaid
graph TB
    subgraph "Tutorial Framework"
        DataLoader["parse_data()"]
        BatchSim["simulate_rounds()"]
        Evaluator["evaluateFullyLabeled()"]
    end
    
    subgraph "Online Tutorial Components"
        OnlineAlgs["BootstrappedUCB<br/>BootstrappedTS<br/>LogisticUCB<br/>EpsilonGreedy<br/>AdaptiveGreedy<br/>ExploreFirst<br/>ActiveExplorer<br/>SoftmaxExplorer"]
        BatchProcess["Batch Processing<br/>batch_size=50"]
        OnlineEval["Incremental Evaluation"]
    end
    
    subgraph "Off-policy Tutorial Components"
        ExplorerPolicy["LogisticRegression<br/>Explorer Policy"]
        OffpolicyAlgs["OffsetTree<br/>DoublyRobustEstimator<br/>SeparateClassifiers"]
        StaticEval["Static Evaluation"]
    end
    
    DataLoader --> OnlineAlgs
    DataLoader --> ExplorerPolicy
    OnlineAlgs --> BatchSim
    BatchSim --> OnlineEval
    ExplorerPolicy --> OffpolicyAlgs
    OffpolicyAlgs --> StaticEval
    Evaluator --> OnlineEval
    Evaluator --> StaticEval
```

Sources: [example/online_contextual_bandits.ipynb:1-600](), [example/offpolicy_learning.ipynb:1-400]()

## Data Preprocessing Pipeline

Both tutorials share a common data preprocessing approach that converts multi-label datasets into contextual bandit format:

```mermaid
graph LR
    RawData["Bibtex Dataset<br/>7395 samples<br/>1836 features<br/>159 labels"]
    Parser["parse_data()"]
    Features["X: Feature Matrix<br/>np.ascontiguousarray"]
    Labels["y: Binary Labels<br/>MultiLabelBinarizer"]
    
    RawData --> Parser
    Parser --> Features
    Parser --> Labels
    
    subgraph "Contextual Bandit Simulation"
        Features --> Actions["Selected Actions<br/>action_chosen"]
        Labels --> Rewards["Observed Rewards<br/>rewards_received"]
        Actions --> BanditData["(X, a, r) Tuples"]
        Rewards --> BanditData
    end
```

The `parse_data` function handles the conversion from sparse libsvm format to dense arrays suitable for contextual bandit algorithms.

Sources: [example/online_contextual_bandits.ipynb:106-148](), [example/offpolicy_learning.ipynb:106-121]()

## Online Learning Tutorial Flow

The online learning tutorial demonstrates incremental policy learning with exploration strategies:

```mermaid
graph TD
    Setup["Initial Setup<br/>batch_size=50<br/>nchoices=159<br/>beta_prior settings"]
    
    InitBatch["Initial Random Batch<br/>np.random.randint(nchoices)"]
    
    ModelInit["Policy Initialization<br/>model.fit(X, a, r)"]
    
    SimLoop["Simulation Loop<br/>simulate_rounds()"]
    
    subgraph "Per-Batch Processing"
        Predict["model.predict(X_batch)"]
        Observe["Extract Rewards<br/>y[actions_this_batch]"]
        Refit["model.fit(X_accumulated, a_accumulated, r_accumulated)"]
    end
    
    Results["Performance Comparison<br/>Visualization"]
    
    Setup --> InitBatch
    InitBatch --> ModelInit
    ModelInit --> SimLoop
    SimLoop --> Predict
    Predict --> Observe
    Observe --> Refit
    Refit --> SimLoop
    SimLoop --> Results
```

The tutorial implements batch processing where policies are retrained after every 50 observations, simulating an online learning environment.

Sources: [example/online_contextual_bandits.ipynb:236-286](), [example/online_contextual_bandits.ipynb:275-286]()

## Off-policy Learning Tutorial Flow

The off-policy tutorial demonstrates learning from biased historical data:

```mermaid
graph TD
    SeedData["Seed Data<br/>rows 0-3000<br/>Fully Labeled"]
    
    ExplorerTrain["Train Explorer Policy<br/>LogisticRegression"]
    
    BiasedData["Generate Biased Data<br/>rows 0-5000<br/>explorer.predict()"]
    
    ExtractProbs["Extract Action Probabilities<br/>predict_proba()"]
    
    subgraph "Off-policy Methods"
        SepClass["SeparateClassifiers<br/>+beta_prior/smoothing"]
        OffsetTree["OffsetTree<br/>+action_probabilities"]
        DoublyRobust["DoublyRobustEstimator<br/>+reward_estimator"]
    end
    
    TestEval["Test Set Evaluation<br/>rows 5000-7395"]
    
    SeedData --> ExplorerTrain
    ExplorerTrain --> BiasedData
    BiasedData --> ExtractProbs
    ExtractProbs --> SepClass
    ExtractProbs --> OffsetTree
    ExtractProbs --> DoublyRobust
    SepClass --> TestEval
    OffsetTree --> TestEval
    DoublyRobust --> TestEval
```

The tutorial creates a stationary exploration policy using early data, then uses it to generate biased action selections for the off-policy learning algorithms.

Sources: [example/offpolicy_learning.ipynb:136-171](), [example/offpolicy_learning.ipynb:283-290]()

## Key Implementation Patterns

### Beta Prior Configuration

Both tutorials demonstrate the importance of beta priors for handling arms with limited data:

```mermaid
graph LR
    BetaPrior["Beta Prior Types"]
    
    Auto["beta_prior='auto'<br/>Automatic Selection"]
    Manual["beta_prior=((a,b), c)<br/>Manual Parameters"]
    Smoothing["smoothing=(1,2)<br/>Alternative Approach"]
    None["beta_prior=None<br/>No Regularization"]
    
    BetaPrior --> Auto
    BetaPrior --> Manual
    BetaPrior --> Smoothing
    BetaPrior --> None
    
    Auto --> Performance1["0.08977 reward"]
    Manual --> Performance2["Varies by algorithm"]
    Smoothing --> Performance3["0.17996 reward"]
    None --> Performance4["0.01962 reward"]
```

The tutorials show that proper regularization significantly improves performance, especially with `smoothing=(1,2)` parameters.

Sources: [example/online_contextual_bandits.ipynb:174-178](), [example/offpolicy_learning.ipynb:230-235](), [example/offpolicy_learning.ipynb:254-260]()

### Policy Evaluation Integration

The tutorials demonstrate how to use the evaluation module:

| Function | Purpose | Usage Pattern |
|----------|---------|---------------|
| `evaluateFullyLabeled` | Automated batch evaluation | Alternative to manual predict-evaluate-refit loops |
| Manual evaluation | Custom metric calculation | `np.mean(y[test_indices, predicted_actions])` |
| Performance tracking | Algorithm comparison | Store rewards per batch for visualization |

Sources: [example/online_contextual_bandits.ipynb:105](), [example/offpolicy_learning.ipynb:200-202]()

## Algorithm Comparison Results

### Online Learning Performance

The online tutorial demonstrates relative performance across different exploration strategies:

| Algorithm | Key Parameters | Performance Characteristics |
|-----------|----------------|----------------------------|
| `BootstrappedUCB` | `percentile=80` | Upper confidence bound approach |
| `BootstrappedTS` | Thompson sampling | Probabilistic exploration |
| `EpsilonGreedy` | Epsilon exploration | Simple random exploration |
| `AdaptiveGreedy` | `decay_type='percentile'` | Adaptive exploration rate |
| `ExploreFirst` | `explore_rounds=1500` | Pure exploration then exploitation |

### Off-policy Learning Performance

The off-policy tutorial shows algorithm performance on biased data:

| Method | Configuration | Test Reward | Notes |
|--------|---------------|-------------|-------|
| `SeparateClassifiers` (naive) | No regularization | 0.01962 | Poor performance without priors |
| `SeparateClassifiers` + Prior | `beta_prior="auto"` | 0.08977 | Significant improvement |
| `SeparateClassifiers` + Smoothing | `smoothing=(1,2)` | 0.17996 | Best performance |
| `OffsetTree` | With probabilities | 0.31733 | Strong bias correction |
| `DoublyRobustEstimator` | Ridge + LogisticRegression | 0.06012 | Limited for discrete rewards |

Sources: [example/offpolicy_learning.ipynb:278-371]()

## Integration with Core Modules

The tutorials demonstrate integration patterns with the core package modules:

```mermaid
graph TB
    subgraph "Tutorial Layer"
        Notebooks["Jupyter Notebooks"]
        DataPrep["Data Preprocessing"]
        Evaluation["Performance Evaluation"]
    end
    
    subgraph "Core Package Integration"
        OnlineModule["contextualbandits.online"]
        OffpolicyModule["contextualbandits.offpolicy"]
        EvalModule["contextualbandits.evaluation"]
    end
    
    subgraph "External Dependencies"
        SklearnBase["sklearn.linear_model.LogisticRegression"]
        NumpyOps["numpy array operations"]
        DataViz["matplotlib visualization"]
    end
    
    Notebooks --> OnlineModule
    Notebooks --> OffpolicyModule
    DataPrep --> NumpyOps
    Evaluation --> EvalModule
    OnlineModule --> SklearnBase
    OffpolicyModule --> SklearnBase
    Evaluation --> DataViz
```

This architecture allows users to understand how the core algorithms integrate with standard machine learning workflows and external libraries.

Sources: [example/online_contextual_bandits.ipynb:167-210](), [example/offpolicy_learning.ipynb:194-203](), [example/offpolicy_learning.ipynb:283-325]()

---

