<!-- source: DeepWiki mcp.deepwiki.com · repo bayesianbandits/bayesianbandits · page 3 Bayesian Estimators · fetched 2026-12-07 -->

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

