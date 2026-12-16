<!-- source: DeepWiki mcp.deepwiki.com · repo EthicalML/awesome-production-machine-learning · extra page AutoML Tools · fetched 2026-11-19 -->

# AutoML Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document catalogs the AutoML (Automated Machine Learning) tools curated in the Awesome Production Machine Learning repository. AutoML tools automate time-consuming aspects of machine learning workflows, including hyperparameter tuning, neural architecture search, feature engineering, and end-to-end pipeline construction.

For tools focused on managing features for production models, see [Feature Stores](#2.2.1). For broader model training and orchestration platforms, see [Model Training and Orchestration](#2.3.2).

**Sources:** [README.md:84-98]()

## AutoML Categories in Production Systems

The repository organizes AutoML tools into five functional categories that address different automation needs in production ML workflows:

```mermaid
graph TB
    subgraph "AutoML Tool Categories"
        E2E["End-to-End AutoML<br/>AutoGluon, auto-sklearn, EvalML"]
        HPO["Hyperparameter Optimization<br/>Optuna, FLAML, HEBO, keras-tuner, OSS Vizier"]
        NAS["Neural Architecture Search<br/>Autokeras, Katib"]
        FE["Feature Engineering<br/>Feature Engine, Featuretools, tsfresh"]
        PA["Pipeline Automation<br/>TPOT"]
    end
    
    subgraph "Production ML Workflow Stages"
        DATA["Data Processing"]
        TRAIN["Model Training"]
        EVAL["Model Evaluation"]
        DEPLOY["Deployment"]
    end
    
    FE --> DATA
    E2E --> DATA
    E2E --> TRAIN
    E2E --> EVAL
    HPO --> TRAIN
    NAS --> TRAIN
    PA --> DATA
    PA --> TRAIN
```

**Sources:** [README.md:84-98]()

## Repository Structure and Tool Organization

The AutoML tools are documented in the main README under a dedicated section that follows GitHub star counts and maintenance status as quality indicators:

```mermaid
graph LR
    subgraph "README.md AutoML Section"
        HEADER["## AutoML<br/>Line 84"]
        
        subgraph "Tools by Star Count"
            T1["AutoGluon<br/>github.com/autogluon/autogluon"]
            T2["Optuna<br/>github.com/optuna/optuna"]
            T3["FLAML<br/>github.com/microsoft/FLAML"]
            T4["TPOT<br/>github.com/epistasislab/tpot"]
            T5["auto-sklearn<br/>github.com/automl/auto-sklearn"]
            T6["Katib<br/>github.com/kubeflow/katib"]
            T7["Others<br/>11 more tools"]
        end
    end
    
    HEADER --> T1
    HEADER --> T2
    HEADER --> T3
    HEADER --> T4
    HEADER --> T5
    HEADER --> T6
    HEADER --> T7
```

Each tool entry includes:
- GitHub repository link
- Star count badge (`img.shields.io/github/stars`)
- Single-line description of capabilities

**Sources:** [README.md:84-98]()

## End-to-End AutoML Frameworks

These frameworks provide comprehensive automation across the entire ML pipeline, from raw data to trained models:

| Tool | Repository | Primary Focus | Supported Frameworks |
|------|------------|---------------|---------------------|
| **AutoGluon** | `github.com/autogluon/autogluon` | Tabular, image, text data automation | Scikit-Learn, LightGBM, CatBoost, PyTorch, MXNet |
| **auto-sklearn** | `github.com/automl/auto-sklearn` | Scikit-learn pipeline automation | Scikit-learn |
| **EvalML** | `github.com/alteryx/evalml` | Domain-specific objective optimization | Scikit-learn compatible |

### AutoGluon Workflow Integration

AutoGluon (`autogluon/autogluon`) automates feature engineering, model selection, and hyperparameter tuning across multiple data modalities:

```mermaid
graph TB
    INPUT["Input Data<br/>Tabular/Image/Text"]
    
    subgraph "AutoGluon Pipeline"
        FE["Automated Feature<br/>Engineering"]
        MS["Model Selection<br/>Scikit-Learn, LightGBM,<br/>CatBoost, PyTorch, MXNet"]
        HP["Hyperparameter<br/>Optimization"]
        ENS["Ensemble<br/>Construction"]
    end
    
    OUTPUT["Trained Model<br/>Ready for Deployment"]
    
    INPUT --> FE
    FE --> MS
    MS --> HP
    HP --> ENS
    ENS --> OUTPUT
```

**Sources:** [README.md:85]()

## Hyperparameter Optimization Tools

Hyperparameter optimization frameworks enable systematic search for optimal model configurations:

| Tool | Repository | Optimization Algorithm | Scale Support |
|------|------------|----------------------|---------------|
| **Optuna** | `github.com/optuna/optuna` | TPE, CMA-ES, Grid, Random | Distributed |
| **FLAML** | `github.com/microsoft/FLAML` | Cost-frugal tuning | Fast, low-resource |
| **HEBO** | `github.com/huawei-noah/HEBO` | Bayesian optimization | NeurIPS 2020 winner |
| **OSS Vizier** | `github.com/google/vizier` | Black-box optimization | Google-scale |
| **keras-tuner** | `github.com/keras-team/keras-tuner` | Built-in search algorithms | Keras-specific |

### Optuna Architecture

Optuna (`optuna/optuna`) provides a framework-agnostic hyperparameter optimization interface:

```mermaid
graph TB
    subgraph "Optuna Components"
        STUDY["optuna.Study<br/>Optimization Session"]
        SAMPLER["Sampler<br/>TPE, CMA-ES, Grid, Random"]
        PRUNER["Pruner<br/>Early Stopping"]
        STORAGE["Storage<br/>RDB Backend for Distributed"]
    end
    
    subgraph "User Code"
        OBJECTIVE["objective function<br/>Returns metric to optimize"]
        TRIAL["optuna.Trial<br/>Suggests hyperparameters"]
    end
    
    STUDY --> SAMPLER
    STUDY --> PRUNER
    STUDY --> STORAGE
    STUDY --> TRIAL
    TRIAL --> OBJECTIVE
    OBJECTIVE --> STUDY
```

**Sources:** [README.md:95]()

## Neural Architecture Search Frameworks

NAS tools automate the design of neural network architectures:

| Tool | Repository | Base Framework | Search Space |
|------|------------|----------------|--------------|
| **Autokeras** | `github.com/keras-team/autokeras` | Keras | Network morphism-based |
| **Katib** | `github.com/kubeflow/katib` | Kubernetes | Framework-agnostic on K8s |

### Katib Integration with Kubeflow

Katib (`kubeflow/katib`) integrates with Kubernetes for distributed hyperparameter tuning and NAS:

```mermaid
graph TB
    subgraph "Katib on Kubernetes"
        EXP["Experiment CRD<br/>CustomResourceDefinition"]
        TRIAL["Trial CRD<br/>Individual Training Job"]
        SUGGESTION["Suggestion Service<br/>Algorithm Backend"]
        METRICS["Metrics Collector<br/>Training Metrics"]
    end
    
    subgraph "Kubeflow Components"
        TRAINING["Training Operator<br/>TFJob, PyTorchJob, etc."]
        K8S["Kubernetes API"]
    end
    
    EXP --> SUGGESTION
    SUGGESTION --> TRIAL
    TRIAL --> TRAINING
    TRAINING --> K8S
    TRIAL --> METRICS
    METRICS --> EXP
```

**Sources:** [README.md:93]()

## Feature Engineering Automation

Automated feature engineering tools generate and select features without manual specification:

| Tool | Repository | Feature Type | Special Capability |
|------|------------|--------------|-------------------|
| **Feature Engine** | `github.com/feature-engine/feature_engine` | Transformers | Scikit-learn compatible |
| **Featuretools** | `github.com/alteryx/featuretools` | Relational | Deep feature synthesis |
| **tsfresh** | `github.com/blue-yonder/tsfresh` | Time series | 700+ time series features |

### Featuretools Deep Feature Synthesis

Featuretools (`alteryx/featuretools`) automatically generates features from relational data through deep feature synthesis:

```mermaid
graph TB
    subgraph "Featuretools Workflow"
        ES["EntitySet<br/>Multi-table relationships"]
        PRIM["Primitive Functions<br/>Aggregations, Transforms"]
        DFS["dfs function<br/>Deep Feature Synthesis"]
        FEATURES["Generated Features<br/>Automated combinations"]
    end
    
    subgraph "Input"
        TABLES["Multiple DataFrames<br/>with relationships"]
    end
    
    subgraph "Output"
        MATRIX["Feature Matrix<br/>Ready for training"]
    end
    
    TABLES --> ES
    ES --> DFS
    PRIM --> DFS
    DFS --> FEATURES
    FEATURES --> MATRIX
```

**Sources:** [README.md:90]()

## Pipeline Automation

TPOT (`epistasislab/tpot`) automates the entire scikit-learn pipeline construction process:

```mermaid
graph TB
    subgraph "TPOT Genetic Programming"
        POP["Initial Pipeline<br/>Population"]
        EVAL["Evaluate Fitness<br/>Cross-validation score"]
        SELECT["Selection<br/>Tournament selection"]
        CROSSOVER["Crossover<br/>Pipeline recombination"]
        MUTATE["Mutation<br/>Operator modification"]
        BEST["Best Pipeline<br/>Export to Python code"]
    end
    
    subgraph "Pipeline Components"
        PREPROC["Preprocessors<br/>Scalers, encoders"]
        FEATSEL["Feature Selection<br/>SelectKBest, PCA"]
        MODEL["Models<br/>Random Forest, XGBoost, etc."]
    end
    
    POP --> EVAL
    EVAL --> SELECT
    SELECT --> CROSSOVER
    SELECT --> MUTATE
    CROSSOVER --> EVAL
    MUTATE --> EVAL
    SELECT --> BEST
    
    PREPROC -.->|"Components in<br/>pipeline genome"| POP
    FEATSEL -.->|"Components in<br/>pipeline genome"| POP
    MODEL -.->|"Components in<br/>pipeline genome"| POP
```

**Sources:** [README.md:97]()

## AutoML Tool Selection Matrix

The following table summarizes key characteristics for production deployment decisions:

| Tool | Automation Scope | Production Readiness | Integration Complexity | Resource Requirements |
|------|------------------|---------------------|----------------------|----------------------|
| AutoGluon | End-to-end | High (stable API) | Low (simple API) | Medium-High |
| Optuna | Hyperparameters | High (distributed) | Low (framework-agnostic) | Low-Medium |
| FLAML | Hyperparameters | High (fast) | Low (lightweight) | Low |
| TPOT | Pipeline | Medium (code export) | Medium (sklearn-only) | Medium |
| Katib | Hyperparameters/NAS | High (K8s native) | High (requires K8s) | High |
| Featuretools | Features | Medium (requires design) | Medium (data modeling) | Medium |
| auto-sklearn | End-to-end | High (stable) | Low (sklearn API) | Medium |

**Sources:** [README.md:84-98]()

## Integration with Production MLOps Stack

AutoML tools integrate at specific points in the production ML pipeline documented in this repository:

```mermaid
graph TB
    subgraph "Data Layer"
        STORAGE["Data Storage<br/>See section 2.1.1"]
        PIPELINE["Data Pipeline<br/>See section 2.1.2"]
    end
    
    subgraph "AutoML Layer (Section 2.2)"
        FEATENG["Feature Engineering<br/>Featuretools, tsfresh,<br/>Feature Engine"]
        AUTOML["AutoML Optimization<br/>AutoGluon, auto-sklearn,<br/>EvalML"]
        HPO["Hyperparameter Tuning<br/>Optuna, FLAML,<br/>HEBO, keras-tuner"]
    end
    
    subgraph "Training Layer"
        COMPUTE["Computation Optimization<br/>See section 2.3.1"]
        ORCHESTRATION["Model Training Orchestration<br/>See section 2.3.2"]
    end
    
    subgraph "Management Layer"
        EXPERIMENT["Experiment Tracking<br/>See section 2.4.1"]
        VERSIONING["Model Versioning<br/>See section 2.4.2"]
    end
    
    PIPELINE --> FEATENG
    STORAGE --> AUTOML
    FEATENG --> AUTOML
    AUTOML --> HPO
    HPO --> COMPUTE
    HPO --> ORCHESTRATION
    AUTOML --> EXPERIMENT
    HPO --> EXPERIMENT
    ORCHESTRATION --> VERSIONING
```

**Sources:** [README.md:12-23](), [README.md:84-98]()

## Tool-Specific Contribution Requirements

According to repository contribution guidelines, AutoML tools must meet specific criteria for inclusion:

| Criterion | Requirement |
|-----------|-------------|
| **GitHub Stars** | 500+ (per CONTRIBUTING.md) or 1000+ (per PR template) |
| **Maintenance** | Active within last 12 months |
| **Repository Status** | Not archived |
| **Section Placement** | Single section only (no duplicates) |
| **Ordering** | Alphabetical within category |

**Sources:** [CONTRIBUTING.md:1-30](), [.github/workflows/PULL_REQUEST_TEMPLATE.md:1-14]()

## Common AutoML Deployment Patterns

Production deployments typically use AutoML tools in three patterns:

### Pattern 1: Offline Pipeline Optimization

```mermaid
graph LR
    DEV["Development<br/>Environment"]
    
    subgraph "AutoML Phase"
        AUTOML["AutoML Tool<br/>TPOT, AutoGluon"]
        SEARCH["Model Search<br/>Hours to days"]
        EXPORT["Export<br/>Best pipeline code"]
    end
    
    subgraph "Production Phase"
        RETRAIN["Retraining<br/>Fixed pipeline"]
        SERVE["Model Serving<br/>See section 2.5"]
    end
    
    DEV --> AUTOML
    AUTOML --> SEARCH
    SEARCH --> EXPORT
    EXPORT --> RETRAIN
    RETRAIN --> SERVE
```

### Pattern 2: Continuous Hyperparameter Optimization

```mermaid
graph TB
    subgraph "Production Training Loop"
        TRIGGER["Scheduled<br/>Trigger"]
        DATA["Fresh Training<br/>Data"]
        HPO["HPO Service<br/>Optuna, FLAML"]
        TRAIN["Distributed<br/>Training"]
        EVAL["Model<br/>Evaluation"]
        REGISTRY["Model<br/>Registry"]
    end
    
    TRIGGER --> DATA
    DATA --> HPO
    HPO --> TRAIN
    TRAIN --> EVAL
    EVAL -->|"Better than current"| REGISTRY
    EVAL -->|"Worse than current"| HPO
```

### Pattern 3: Kubernetes-Native AutoML

```mermaid
graph TB
    subgraph "Kubernetes Cluster"
        KATIB["Katib Experiment<br/>CRD"]
        
        subgraph "Trial Pods"
            T1["Trial 1<br/>Hyperparams A"]
            T2["Trial 2<br/>Hyperparams B"]
            T3["Trial N<br/>Hyperparams N"]
        end
        
        METRICS["Metrics<br/>Collector"]
        BEST["Best Model<br/>Selection"]
    end
    
    subgraph "MLflow/KServe"
        REGISTRY["Model<br/>Registry"]
        SERVING["Model<br/>Serving"]
    end
    
    KATIB --> T1
    KATIB --> T2
    KATIB --> T3
    T1 --> METRICS
    T2 --> METRICS
    T3 --> METRICS
    METRICS --> BEST
    BEST --> REGISTRY
    REGISTRY --> SERVING
```

**Sources:** [README.md:84-98](), [README.md:252-296]()

## Time Series Specific Automation

The tsfresh tool (`blue-yonder/tsfresh`) provides specialized automation for time series feature extraction:

```mermaid
graph TB
    subgraph "tsfresh Pipeline"
        TS["Time Series<br/>Data"]
        EXTRACT["extract_features<br/>700+ feature calculators"]
        RELEVANT["select_features<br/>Statistical tests"]
        OUTPUT["Relevant Features<br/>for ML model"]
    end
    
    subgraph "Feature Categories"
        STAT["Statistical<br/>Mean, variance, quantiles"]
        FFT["Frequency Domain<br/>FFT coefficients"]
        AUTOCORR["Autocorrelation<br/>Lag features"]
        COMPLEXITY["Complexity<br/>Entropy, patterns"]
    end
    
    TS --> EXTRACT
    STAT -.->|Generated by| EXTRACT
    FFT -.->|Generated by| EXTRACT
    AUTOCORR -.->|Generated by| EXTRACT
    COMPLEXITY -.->|Generated by| EXTRACT
    EXTRACT --> RELEVANT
    RELEVANT --> OUTPUT
```

**Sources:** [README.md:98]()

## Relationship to Other Tool Categories

AutoML tools complement but do not replace other production ML infrastructure:

| AutoML Capability | Complementary Tools | Repository Section |
|-------------------|--------------------|--------------------|
| Feature computation | Feature Stores (FEAST, Hopsworks) | [2.2.1](#2.2.1) |
| Distributed training | Ray, Horovod, DeepSpeed | [2.3.1](#2.3.1) |
| Experiment tracking | MLflow, Weights & Biases | [2.4.1](#2.4.1) |
| Model versioning | DVC, lakeFS | [2.4.2](#2.4.2) |
| Model serving | Triton, vLLM, BentoML | [2.5.1](#2.5.1) |
| Model monitoring | Evidently, Phoenix | [2.6.1](#2.6.1) |

**Sources:** [README.md:84-98](), [README.md:376-379](), [README.md:100-158](), [README.md:532-548]()

## Contributing New AutoML Tools

To propose a new AutoML tool for inclusion, contributors must:

1. Verify the tool meets star count threshold (500-1000+ stars)
2. Confirm active maintenance within 12 months
3. Ensure repository is not archived
4. Submit PR with tool in alphabetical order
5. Complete the PR template checklist

For new AutoML sub-categories, open an issue demonstrating 5+ tools that warrant separate categorization.

**Sources:** [CONTRIBUTING.md:1-30](), [.github/workflows/PULL_REQUEST_TEMPLATE.md:1-14]()

---

