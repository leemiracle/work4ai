<!-- source: DeepWiki mcp.deepwiki.com · repo EpistasisLab/tpot · page 5 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tutorial/4_Genetic_Feature_Selection.ipynb](Tutorial/4_Genetic_Feature_Selection.ipynb)
- [Tutorial/5_GraphPipeline.ipynb](Tutorial/5_GraphPipeline.ipynb)
- [Tutorial/6_Symbolic_Regression_and_Classification.ipynb](Tutorial/6_Symbolic_Regression_and_Classification.ipynb)
- [Tutorial/7_dask_parallelization.ipynb](Tutorial/7_dask_parallelization.ipynb)
- [Tutorial/8_SH_and_cv_early_pruning.ipynb](Tutorial/8_SH_and_cv_early_pruning.ipynb)
- [Tutorial/9_Genetic_Algorithm_Overview.ipynb](Tutorial/9_Genetic_Algorithm_Overview.ipynb)
- [Tutorial/amltk_search_space_parser_example.ipynb](Tutorial/amltk_search_space_parser_example.ipynb)

</details>



This document covers advanced capabilities and optimization strategies in TPOT (Tree-based Pipeline Optimization Tool) that go beyond basic usage. These features are designed to improve performance, reduce computational load, and enable more complex machine learning pipeline structures. For basic TPOT usage, see [Basic Usage](#4).

## Successive Halving Optimization

Successive Halving is a strategy for reducing the computational load of TPOT by efficiently allocating computational resources. This approach was first tested with TPOT by Parmentier et al. in "TPOT-SH: a Faster Optimization Algorithm to Solve the AutoML Problem on Large Datasets". 

The algorithm operates in two stages:
1. Initially training early generations using a small data subset and a large population size
2. Later generations evaluate a smaller set of promising pipelines on larger data portions

This approach rapidly identifies top-performing pipeline configurations through initial rough evaluations, followed by more comprehensive assessments.

### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `population_size` | Final number of individuals evaluated each generation |
| `initial_population_size` | Starting population size |
| `population_scaling` | Controls how quickly population size decreases |
| `generations_until_end_population` | Number of generations to reach final population size |
| `budget_range` | Range of data proportion to sample, e.g., [0.3, 1.0] |
| `generations_until_end_budget` | Number of generations to reach full data budget |
| `budget_scaling` | Controls how quickly budget increases |
| `stepwise_steps` | Number of steps for the stepwise interpolation |

The following diagram illustrates how population size and budget change over generations with Successive Halving:

```mermaid
flowchart TD
    subgraph "Successive Halving Process"
        Start["Start Optimization"] --> InitGen["Initial Generations"]
        InitGen --> |"Large Population\nSmall Data Subset"| EarlyEval["Early Evaluations"]
        EarlyEval --> |"Progressive Reduction"| MidGen["Middle Generations"]
        MidGen --> |"Medium Population\nLarger Data Subset"| MidEval["Intermediate Evaluations"]
        MidEval --> |"Progressive Reduction"| LateGen["Late Generations"]
        LateGen --> |"Small Population\nFull Data"| FinalEval["Final Evaluations"]
        FinalEval --> BestPipeline["Best Pipeline Selected"]
    end
```

Sources: [Tutorial/8_SH_and_cv_early_pruning.ipynb:22-50]()

### Implementation Example

The interpolation between initial and final values for both population size and budget is handled by a beta interpolation function, which creates a smooth transition:

```mermaid
graph LR
    subgraph "Successive Halving Implementation"
        Params["Parameter Setup"] --> BetaInt["Beta Interpolation"]
        BetaInt --> PopChange["Population Size Change"]
        BetaInt --> BudgetChange["Budget Change"]
        PopChange --> Eval["Pipeline Evaluation"]
        BudgetChange --> Eval
        Eval --> Results["Results"]
    end
```

Sources: [Tutorial/8_SH_and_cv_early_pruning.ipynb:85-114]()

## Parallelization with Dask

TPOT uses Dask for parallelization, enabling significant speedups when evaluating multiple pipeline configurations simultaneously. By default, TPOT uses a `dask.distributed.LocalCluster` for parallelization on a single machine, but advanced configurations with custom Dask clients or clusters are also possible.

### Basic Parallelization

For simple parallelization on a single machine, set the `n_jobs` and `memory_limit` parameters:

- `n_jobs`: Number of Dask workers (pipelines evaluated in parallel)
- `memory_limit`: Amount of RAM allocated per worker

### Advanced Dask Configuration

For more control, you can manually initialize a Dask client:

```mermaid
flowchart TD
    subgraph "Dask Parallelization Options"
        A["Basic Parallelization"] --> B["n_jobs & memory_limit"]
        C["Custom Dask Client"] --> D["Manual Cluster Configuration"]
        D --> E["Dashboard Monitoring"]
        F["HPC Parallelization"] --> G["Multi-node Execution"]
        G --> H["Job Queue Integration"]
    end
```

Sources: [Tutorial/7_dask_parallelization.ipynb:15-111](), [Tutorial/7_dask_parallelization.ipynb:125-165]()

### Multi-Node Parallelization on HPC

For large-scale parallel execution across multiple nodes, TPOT can integrate with job queueing systems using the dask-jobqueue package. This allows for distributing pipeline evaluations across an entire computing cluster:

```mermaid
flowchart LR
    subgraph "HPC Parallelization Architecture"
        TPOT["TPOT Estimator"] --> Client["Dask Client"]
        Client --> Cluster["HPC Cluster"]
        Cluster --> Workers["Worker Nodes"]
        Workers --> JobQueue["Job Queue\n(SGE/SLURM/PBS)"]
        Workers --> PipelineEval["Pipeline Evaluations"]
    end
```

Sources: [Tutorial/7_dask_parallelization.ipynb:307-389]()

## Graph Pipeline Configuration

The `GraphPipeline` in TPOT provides an alternative to linear pipelines by allowing for more complex directed acyclic graph structures. This enables more flexible data flow between pipeline components.

### Concept

Unlike scikit-learn's linear Pipeline, GraphPipeline uses a directed acyclic graph (`networkx.DiGraph`) of steps. In GraphPipeline, parents get their inputs from their children (i.e., the leaves get the raw inputs (X,y), and the roots are the final classifiers/regressors).

```mermaid
flowchart LR
    subgraph "Linear Pipeline"
        L1["Step 1"] --> L2["Step 2"] --> L3["Step 3"] --> L4["Output"]
    end
    
    subgraph "Graph Pipeline"
        G1["Input"] --> G2["Transform A"]
        G1 --> G3["Transform B"]
        G2 --> G4["Classifier"]
        G3 --> G4
    end
```

Sources: [Tutorial/5_GraphPipeline.ipynb:7-16]()

### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `graph` | A networkx.DiGraph where nodes are sklearn estimators and edges represent data flow |
| `cross_val_predict_cv` | Cross-validation strategy for inner classifiers/regressors |
| `method` | Prediction method for inner classifiers/regressors (predict_proba, decision_function, or predict) |
| `memory` | Caching configuration to prevent refitting or heavy transformations |
| `use_label_encoder` | Whether to use label encoding for classifiers that require int labels |

### Implementation Details

The GraphPipeline allows for classifiers and regressors in the middle of the pipeline, not just at the end. It tries to use outputs in the following order:
1. predict_proba
2. decision_function
3. predict

```mermaid
flowchart TD
    subgraph "GraphPipeline Architecture"
        Input["Input Data"] --> LeafNodes["Leaf Nodes\n(Data Ingestion)"]
        LeafNodes --> InnerNodes["Inner Nodes\n(Transformations)"]
        InnerNodes --> MoreInner["More Transformations"]
        InnerNodes --> IntermediateClassifier["Intermediate Classifier"]
        IntermediateClassifier --> |"predict_proba/\ndecision_function/\npredict"| MoreTransforms["Further Transforms"]
        MoreInner --> RootNode["Root Node\n(Final Classifier/Regressor)"]
        MoreTransforms --> RootNode
        RootNode --> Output["Output Prediction"]
    end
```

Sources: [Tutorial/5_GraphPipeline.ipynb:17-36]()

## Symbolic Regression and Classification

Symbolic Regression and Classification in TPOT optimize interpretable algebraic equations that can be combined with classical machine learning operations. This approach creates human-readable mathematical formulas that relate input features to the target variable.

### Concept

Symbolic regression/classification seeks to find an optimal algebraic equation to model the relationship between features and target. TPOT allows combining this with traditional ML operations by:

1. Using either TreePipeline or GraphSearchPipeline (neither have a fixed structure)
2. Setting leaves to select single features (Using FSSNode)
3. Using arithmetic operators as inner nodes
4. Having classifiers/regressors as root nodes

```mermaid
flowchart TD
    subgraph "Symbolic Regression Structure"
        Feature1["Feature 1"] --> Op1["+ (Addition)"]
        Feature2["Feature 2"] --> Op1
        Feature3["Feature 3"] --> Op2["* (Multiplication)"]
        Feature4["Feature 4"] --> Op2
        Op1 --> Op3["/ (Division)"]
        Op2 --> Op3
        Op3 --> Estimator["Logistic Regression"]
        Estimator --> Output["Prediction"]
    end
```

Sources: [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:7-16](), [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:47-52]()

### Implementation

This feature is still experimental in TPOT. The implementation involves:

1. Creating a search space for symbolic equations using TreePipeline or GraphSearchPipeline
2. Configuring the search space with appropriate node types
3. Setting up the optimization process to evolve the equation structure

```mermaid
flowchart LR
    subgraph "Symbolic Optimization Process"
        SearchSpace["Configure Search Space"] --> Leaf["Feature Selection Nodes"]
        SearchSpace --> Inner["Arithmetic Operator Nodes"]
        SearchSpace --> Root["Classifier/Regressor Nodes"]
        Leaf --> Setup["Setup Optimization"]
        Inner --> Setup
        Root --> Setup
        Setup --> Evolve["Evolutionary Process"]
        Evolve --> Equation["Interpretable Equation"]
    end
```

Sources: [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:51-58]()

## Genetic Algorithm Overview

TPOT's core optimization uses a genetic algorithm to evolve machine learning pipelines. Advanced users can customize aspects of this genetic algorithm for specialized tasks.

### Objective Functions

Objective functions in TPOT can optionally take additional parameters:

- `step`: Current evaluation step, useful for getting a single fold of cross-validation
- `budget`: Parameter that varies over generations, passed as a float between 0 and 1
- `generations`: Current generation number

This allows for implementing sophisticated evaluation strategies like partial evaluations and early stopping.

```mermaid
flowchart TD
    subgraph "Genetic Algorithm Components"
        Ind["Individuals\n(Pipeline Representations)"] --> Init["Initialization"]
        Init --> Eval["Evaluation"]
        Eval --> Select["Selection"]
        Select --> Variation["Variation\n(Mutation & Crossover)"]
        Variation --> |"Next Generation"| Eval
        Objective["Objective Functions"] --> Eval
        Parameters["Step/Budget/Generation\nParameters"] --> Objective
    end
```

Sources: [Tutorial/9_Genetic_Algorithm_Overview.ipynb:8-14](), [Tutorial/9_Genetic_Algorithm_Overview.ipynb:32-147]()

### Custom Individuals

For specialized optimization tasks, TPOT allows creating custom individual types that extend the `BaseIndividual` class. These can implement domain-specific mutation and crossover operations:

```mermaid
flowchart TD
    subgraph "Custom Individual Implementation"
        BaseInd["BaseIndividual"] --> Custom["Custom Individual Class"]
        Custom --> Init["__init__ Method"]
        Custom --> Mutate["mutate Method"]
        Custom --> Crossover["crossover Method"]
        Custom --> CustomOps["Custom Operations"]
        Custom --> ID["unique_id Method"]
    end
```

Sources: [Tutorial/9_Genetic_Algorithm_Overview.ipynb:40-105]()

## Feature Selection

TPOT includes capabilities for feature selection, which can significantly improve model performance by identifying the most relevant features.

### Genetic Feature Selection

One approach is to use TPOT's genetic algorithm for feature selection, which evolves optimal feature subsets:

```mermaid
flowchart LR
    subgraph "Genetic Feature Selection"
        Features["All Features"] --> Selection["Feature Subset Selection"]
        Selection --> Evaluation["Model Evaluation"]
        Evaluation --> Fitness["Fitness Calculation"]
        Fitness --> NextGen["Next Generation"]
        NextGen --> |"Evolve"| Selection
    end
```

Sources: [Tutorial/9_Genetic_Algorithm_Overview.ipynb:107-146]()

### Integration with Search Space Parsers

TPOT provides integration with external search space definition frameworks like AMLTK, which can be used to define feature selection components within the pipeline optimization process.

Sources: [Tutorial/amltk_search_space_parser_example.ipynb:7-12]()

## Conclusion

These advanced features provide TPOT users with powerful tools to improve performance, reduce computational load, and create more sophisticated machine learning pipelines. By utilizing these capabilities, users can tackle complex problems more efficiently and effectively.

---

