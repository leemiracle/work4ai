# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Tutorial/3_Feature_Set_Selector.ipynb](Tutorial/3_Feature_Set_Selector.ipynb)
- [setup.py](setup.py)
- [tpot/tests/test_estimators.py](tpot/tests/test_estimators.py)

</details>



This document provides a technical overview of TPOT (Tree-based Pipeline Optimization Tool), an Automated Machine Learning system that optimizes machine learning pipelines using genetic programming. TPOT automates the process of constructing and optimizing machine learning pipelines, handling tasks from feature selection to model selection and hyperparameter tuning.

TPOT is designed to automatically discover the best machine learning pipeline for your dataset, eliminating the need for manually constructing pipelines or tuning hyperparameters. It leverages evolutionary algorithms to explore the space of possible pipelines and configurations.

This overview covers the core architecture, key components, optimization process, and integration with scikit-learn. For detailed installation instructions, see [Installation & Setup](#2), and for in-depth core concepts explanation, see [Core Concepts](#3).

## System Architecture

TPOT follows a modular architecture centered around estimator classes that implement the scikit-learn API, genetic algorithms for optimization, and search spaces that define the possible pipeline components and structures.

```mermaid
graph TD
    User["User"] --> |"Uses"| TPOTInterface["TPOT Interface"]
    
    subgraph "Core System"
        TPOTInterface --> |"Inherits from"| TPOTEstimator["TPOTEstimator"]
        TPOTInterface --> |"Specializes as"| TPOTClassifier["TPOTClassifier"]
        TPOTInterface --> |"Specializes as"| TPOTRegressor["TPOTRegressor"]
        
        TPOTEstimator --> |"Uses"| GeneticAlgorithm["Genetic Algorithm"]
        TPOTEstimator --> |"Evaluates"| Pipelines["ML Pipelines"]
        TPOTEstimator --> |"Uses"| SearchSpace["Search Space"]
        
        GeneticAlgorithm --> |"Optimizes"| Pipelines
        SearchSpace --> |"Defines"| Pipelines
        
        GeneticAlgorithm --> |"Creates & Evolves"| Individuals["Pipeline Individuals"]
        
        Individuals --> |"Represent"| Pipelines
        Individuals --> |"Have"| Mutation["Mutation Operators"]
        Individuals --> |"Have"| Crossover["Crossover Operators"]
        
        TPOTEstimator --> |"Uses"| Dask["Dask Parallelization"]
    end
    
    Pipelines --> |"Export to"| SklearnPipeline["Sklearn-Compatible Pipeline"]
    SklearnPipeline --> |"Used by"| User
```

Sources: [setup.py:14-66](), [README.md:13-17](), [README.md:16-19]()

The core architecture consists of:

1. **Interface Classes**: 
   - `TPOTEstimator`: The base estimator class that implements the core optimization logic
   - `TPOTClassifier`: Specialized for classification tasks
   - `TPOTRegressor`: Specialized for regression tasks

2. **Genetic Algorithm Components**:
   - Population of individuals (pipeline representations)
   - Mutation and crossover operators for evolving pipelines
   - Selection mechanisms based on performance

3. **Pipeline Representation**:
   - Search space definitions determining possible components
   - Pipeline structures (linear, graph, tree)
   - Conversion to scikit-learn compatible pipelines

4. **Parallelization**:
   - Dask integration for distributed computation
   - Evaluation of multiple pipelines in parallel

## Pipeline Optimization Process

TPOT follows an evolutionary optimization process to discover the best machine learning pipeline for a given dataset.

```mermaid
flowchart TD
    User["User"] -->|"TPOTClassifier(parameters)"| Init["Initialize TPOT"]
    Init --> |"fit(X, y)"| GPInit["Initialize Genetic Programming"]
    
    subgraph "Genetic Algorithm"
        GPInit --> InitPop["Create Initial Population"]
        InitPop --> Eval["Evaluate Pipelines"]
        Eval --> Selection["Selection"]
        Selection --> Mutation["Mutation"]
        Mutation --> Crossover["Crossover"]
        Crossover --> NextGen["Next Generation"]
        NextGen --> |"Continue for n generations\nor until early stopping"| Eval
    end
    
    subgraph "Pipeline Evaluation"
        Eval --> CV["Cross-Validation"]
        CV --> Scoring["Calculate Scores"]
        Scoring --> Fitness["Fitness Assignment"]
    end
    
    Eval --> |"Find best pipeline"| BestPipeline["Best Pipeline"]
    BestPipeline --> |"fitted_pipeline_"| Export["Export to sklearn"]
    Export --> |"predict(X_test)"| Results["Predictions"]
```

Sources: [Tutorial/3_Feature_Set_Selector.ipynb:7-21](), [tpot/tests/test_estimators.py:41-106]()

The optimization process consists of:

1. **Initialization**: The user creates a TPOT estimator with configuration parameters
2. **Genetic Programming**:
   - Initial population of random pipelines is created
   - Each pipeline is evaluated using cross-validation
   - Best performers are selected for reproduction
   - New pipelines are created through mutation and crossover
   - Process repeats for specified number of generations

3. **Pipeline Export**: The best pipeline is exported as a scikit-learn compatible pipeline

## Pipeline Structures and Components

TPOT supports multiple pipeline structures and components that can be combined to create complex machine learning workflows.

```mermaid
graph LR
    subgraph "Pipeline Structures"
        LinearPipeline["Linear Pipeline"]
        GraphPipeline["Graph Pipeline"]
        TreePipeline["Tree Pipeline"]
    end
    
    subgraph "Search Space Components"
        EstimatorNode["EstimatorNode"]
        FSSNode["Feature Set Selector Node"]
        GeneticFSNode["Genetic Feature Selector Node"]
        Transformers["Transformers"]
        Classifiers["Classifiers/Regressors"]
    end
    
    subgraph "Individual Representations"
        GraphIndividual["Graph Pipeline Individual"]
        TreeIndividual["Tree Individual"]
        FeatureSetIndividual["Feature Set Individual"]
    end
    
    LinearPipeline --> |"Represented by"| GraphIndividual
    GraphPipeline --> |"Represented by"| GraphIndividual
    TreePipeline --> |"Represented by"| TreeIndividual
    
    FSSNode --> |"Type of"| EstimatorNode
    GeneticFSNode --> |"Type of"| EstimatorNode
    Transformers --> |"Type of"| EstimatorNode
    Classifiers --> |"Type of"| EstimatorNode
    
    EstimatorNode --> |"Used in"| LinearPipeline
    EstimatorNode --> |"Used in"| GraphPipeline
    EstimatorNode --> |"Used in"| TreePipeline
```

Sources: [Tutorial/3_Feature_Set_Selector.ipynb:29-39](), [Tutorial/3_Feature_Set_Selector.ipynb:107-154]()

The pipeline components include:

1. **Feature Selection Nodes**:
   - `FSSNode`: Selects from predefined feature sets
   - `GeneticFeatureSelectorNode`: Uses evolutionary algorithms to optimize feature subsets

2. **Estimator Nodes**:
   - `Transformers`: Data preprocessing steps
   - `Classifiers/Regressors`: Machine learning models

3. **Pipeline Structures**:
   - Linear Pipelines: Sequential processing of data
   - Graph Pipelines: Directed acyclic graph of operations
   - Tree Pipelines: Hierarchical structure

## Key Features

### Multi-Objective Optimization

TPOT supports multi-objective optimization, allowing users to balance multiple goals such as performance, model complexity, and execution time.

```mermaid
graph TD
    subgraph "Multi-Objective Optimization"
        Scorers["Scorers (e.g., accuracy, ROC AUC)"]
        ScorersWeights["Scorers Weights"]
        OtherObjectives["Other Objectives (e.g., complexity)"]
        OtherObjectivesWeights["Other Objectives Weights"]
        
        Scorers --> |"Combined with"| ScorersWeights
        OtherObjectives --> |"Combined with"| OtherObjectivesWeights
        
        ScorersWeights --> |"Input to"| FitnessCalculation["Fitness Calculation"]
        OtherObjectivesWeights --> |"Input to"| FitnessCalculation
    end
    
    FitnessCalculation --> |"Used for"| Selection["Selection"]
```

Sources: [Tutorial/3_Feature_Set_Selector.ipynb:19-21]()

### Feature Selection

TPOT provides built-in feature selection capabilities that can be optimized along with the pipeline structure.

```mermaid
graph TD
    subgraph "Feature Selection"
        FSSNode["Feature Set Selector (FSS)"]
        GenFS["Genetic Feature Selector"]
        
        FSSNode --> |"Selects from"| PredefinedSets["Predefined Feature Sets"]
        GenFS --> |"Optimizes"| NovelSubsets["Novel Feature Subsets"]
        
        ComplexityObjective["Complexity Objective"] --> |"Encourages"| MinimalFeatures["Minimal Feature Sets"]
    end
```

Sources: [Tutorial/3_Feature_Set_Selector.ipynb:7-21](), [Tutorial/3_Feature_Set_Selector.ipynb:29-39]()

### Parallelization with Dask

TPOT leverages Dask for parallel and distributed computation, significantly speeding up the optimization process.

```mermaid
graph TD
    subgraph "Parallelization"
        TPOTEstimator["TPOTEstimator"] --> |"Uses"| Dask["Dask"]
        Dask --> |"Creates"| LocalCluster["Local Cluster"]
        Dask --> |"Uses"| CustomClient["Custom Client"]
        Dask --> |"Submits to"| HPCCluster["HPC Cluster"]
        
        LocalCluster --> |"Evaluates"| Pipelines1["Pipeline Evaluations"]
        CustomClient --> |"Evaluates"| Pipelines2["Pipeline Evaluations"]
        HPCCluster --> |"Evaluates"| Pipelines3["Pipeline Evaluations"]
    end
```

Sources: [setup.py:44-47](), [README.md:147-188]()

## Usage Example

The basic usage of TPOT involves creating an estimator, fitting it on training data, and using the resulting pipeline for predictions.

```python
from tpot import TPOTClassifier
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split

# Load data
X, y = load_iris(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(X, y, train_size=0.75, test_size=0.25)

# Create and fit a TPOT classifier
tpot = TPOTClassifier(generations=5, population_size=50, verbosity=2)
tpot.fit(X_train, y_train)

# Score the fitted pipeline
print(tpot.score(X_test, y_test))

# Export the pipeline to a Python script
tpot.export('tpot_iris_pipeline.py')
```

Sources: [tpot/tests/test_estimators.py:128-134](), [README.md:141-145]()

## Key Dependencies

TPOT relies on several key packages to provide its functionality:

| Dependency | Purpose |
|------------|---------|
| scikit-learn | Base ML algorithms and pipeline structure |
| numpy/pandas | Data handling and manipulation |
| dask | Parallel and distributed computing |
| configspace | Definition of hyperparameter search spaces |
| lightgbm/xgboost | Gradient boosting implementations |
| joblib | Parallel processing |
| stopit | Timeout management |
| networkx | Graph structure handling |

Sources: [setup.py:30-52]()

## Summary

TPOT is a powerful AutoML tool that uses genetic programming to optimize machine learning pipelines. By automating the process of pipeline construction and hyperparameter tuning, it enables data scientists to focus on problem definition and interpretation of results rather than the mechanics of model building. 

The system integrates seamlessly with scikit-learn, provides powerful features like automated feature selection, and leverages parallel processing to efficiently explore the search space of possible pipelines.

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish_package.yml](.github/workflows/publish_package.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [Tutorial/3_Feature_Set_Selector.ipynb](Tutorial/3_Feature_Set_Selector.ipynb)
- [setup.py](setup.py)
- [tpot/tests/test_estimators.py](tpot/tests/test_estimators.py)

</details>



This guide provides comprehensive instructions for installing and setting up TPOT (Tree-based Pipeline Optimization Tool) on various platforms. It covers different installation methods, dependency management, and environment configuration. For information about how to use TPOT after installation, see [Basic Usage](#4).

## Prerequisites

Before installing TPOT, ensure your system meets the following requirements:

- **Python**: Version 3.10 or higher, but lower than 3.12 (compatibility with configspace)
- **Operating System**: Windows, macOS, or Linux
- **RAM**: Minimum 4GB recommended, more for larger datasets

Sources: [setup.py:16]()

## Installation Options Overview

```mermaid
flowchart TD
    Start["Choose Installation Method"]
    
    Start --> Standard["Standard Installation"]
    Start --> Conda["Conda Environment"]
    Start --> Developer["Developer Installation"]
    
    Standard --> PipStandard["pip install TPOT"]
    
    Conda --> CreateEnv["Create Conda Environment"]
    CreateEnv --> ActivateEnv["Activate Environment"]
    ActivateEnv --> PipConda["pip install TPOT"]
    
    Developer --> Clone["Clone Repository"]
    Clone --> DevInstall["pip install -e /path/to/repo"]
    
    PipStandard --> Features{"Need Extra Features?"}
    PipConda --> Features
    
    Features -- "Yes" --> ExtraFeatures["pip install tpot[feature_name]"]
    Features -- "No" --> Complete["Installation Complete"]
    
    ExtraFeatures --> Complete
    DevInstall --> Complete
```

Sources: [README.md:63-139]()

## Standard Installation

The simplest way to install TPOT is using pip:

```
pip install TPOT
```

This will install TPOT and all its required dependencies.

### Dependencies

TPOT relies on several Python packages that will be automatically installed:

```mermaid
graph TD
    TPOT["TPOT"] --> Core["Core Dependencies"]
    TPOT --> Optional["Optional Dependencies"]
    
    Core --> NumPy["numpy==1.26.4"]
    Core --> SciPy["scipy>=1.3.1"]
    Core --> ScikitLearn["scikit-learn>=1.4.2,<1.6"]
    Core --> Pandas["pandas>=2.2.0"]
    Core --> Dask["dask>=2024.4.2"]
    Core --> DaskDistributed["distributed>=2024.4.2"]
    Core --> Optimization["optuna>=3.0.5"]
    Core --> ConfigSpace["configspace>=1.1.1"]
    Core --> ML["xgboost>=1.7.0\nlightgbm>=3.3.3"]
    Core --> Utils["update_checker>=0.16\ntqdm>=4.36.1\nstopit>=1.1.1\njoblib>=1.1.1"]
    
    Optional --> SkRebate["skrebate>=0.3.4"]
    Optional --> MDR["scikit-mdr>=0.4.4"]
    Optional --> SklearnEx["scikit-learn-intelex>=2023.2.1"]
    Optional --> AMLTK["amltk>=1.12.1"]
```

Sources: [setup.py:30-52](), [setup.py:53-58]()

## Installation with Conda Environment (Recommended)

Using a conda environment is recommended for isolating TPOT and its dependencies:

1. Create a new conda environment:
   ```
   conda create --name tpotenv python=3.10
   ```

2. Activate the environment:
   ```
   conda activate tpotenv
   ```

3. Install TPOT:
   ```
   pip install TPOT
   ```

Sources: [README.md:63-77]()

## Special Installation Cases

### Installation on M1 Mac or ARM-based CPUs

For M1 Mac or other ARM-based CPU users, you need to install the LightGBM package directly from conda before installing TPOT:

```
conda install --yes -c conda-forge 'lightgbm>=3.3.3'
pip install TPOT
```

This ensures you get the version of LightGBM that is compatible with your system architecture.

Sources: [README.md:105-113]()

### Installing Extra Features

TPOT offers additional optional features that can be installed using the following syntax:

```
pip install tpot[feature_name]
```

Available feature options:

| Feature Name | Description | Packages Added |
|--------------|-------------|----------------|
| skrebate | Relief-based feature selection algorithms | skrebate>=0.3.4 |
| mdr | Multifactor Dimensionality Reduction | scikit-mdr>=0.4.4 |
| sklearnex | Intel-optimized scikit-learn | scikit-learn-intelex>=2023.2.1 |
| amltk | AutoML Toolkit integration | amltk>=1.12.1 |

For example, to install TPOT with Intel-optimized scikit-learn extensions:

```
pip install tpot[sklearnex]
```

Note: These extensions may not be fully developed and tested on ARM-based CPUs, such as M1 Macs.

Sources: [setup.py:53-58](), [README.md:115-128]()

## Developer Installation

If you want to install the latest development version of TPOT or contribute to the project:

1. Clone the repository or download the source code:
   ```
   git clone https://github.com/EpistasisLab/tpot.git
   ```

2. Install in development mode:
   ```
   pip install -e /path/to/tpot
   ```

The `-e` flag installs the package in "editable" mode, allowing you to modify the source code and have the changes reflected immediately.

Sources: [README.md:130-139]()

## Verifying Installation

After installation, you can verify that TPOT is working correctly by running a simple test:

```python
import tpot
print(tpot.__version__)

# Create a simple classifier
from tpot import TPOTClassifier
tpot_clf = TPOTClassifier(generations=2, population_size=5, verbosity=2, random_state=42)
```

If no errors occur, the installation is successful.

## TPOT Dependency Structure

```mermaid
graph TD
    User["User Code"] --> TPOT["TPOT Package"]
    
    TPOT --> Estimators["TPOTEstimator\nTPOTClassifier\nTPOTRegressor"]
    TPOT --> SearchSpaces["Search Spaces"]
    TPOT --> Config["Configuration Templates"]
    TPOT --> GA["Genetic Algorithm"]
    
    Estimators --> ScikitLearn["scikit-learn"]
    SearchSpaces --> Configspace["ConfigSpace"]
    GA --> DaskParallel["Dask Parallel Processing"]
    
    DaskParallel --> LocalParallel["Local Execution"]
    DaskParallel --> ClusterParallel["Cluster Execution"]
    
    ScikitLearn --> NumPySciPy["NumPy/SciPy"]
    ScikitLearn --> ML["ML Algorithms\n(XGBoost, LightGBM)"]
    
    subgraph "External Dependencies"
        NumPySciPy
        ML
        Configspace
    end
```

Sources: [setup.py:30-52]()

## Common Installation Issues

### Package Conflicts

If you encounter dependency conflicts, try installing TPOT in a fresh virtual environment:

```
python -m venv tpot_env
source tpot_env/bin/activate  # On Windows: tpot_env\Scripts\activate
pip install TPOT
```

### LightGBM Installation Issues on Mac

If you're having trouble with LightGBM on macOS, ensure you have the required compilers:

```
brew install cmake libomp
```

Then install LightGBM separately before installing TPOT:

```
pip install lightgbm
pip install TPOT
```

### Intel Extension (sklearnex) Compatibility

The Intel extension for scikit-learn may not be compatible with all versions of Python or all hardware. If you encounter issues, try the standard installation without this extension:

```
pip install TPOT
```

## Licensing

TPOT is licensed under the GNU Lesser General Public License version 3 (LGPLv3). By installing and using TPOT, you agree to the terms of this license.

Sources: [LICENSE:1-166](), [README.md:39-56]()

## Next Steps

After successfully installing TPOT, you can:

- Read the [Basic Usage](#4) guide to learn how to use TPOT
- Explore the [Core Concepts](#3) to understand how TPOT works
- Check out the [Advanced Features](#5) for more complex use cases

The full documentation is available at the [TPOT documentation website](https://epistasislab.github.io/tpot/).

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Tutorial/1_Using_TPOT.ipynb](Tutorial/1_Using_TPOT.ipynb)
- [Tutorial/2_Search_Spaces.ipynb](Tutorial/2_Search_Spaces.ipynb)
- [tpot/tests/test_estimators.py](tpot/tests/test_estimators.py)

</details>



## Purpose and Scope

This document explains the fundamental concepts underlying TPOT (Tree-based Pipeline Optimization Tool), including genetic programming, pipeline optimization, machine learning pipelines, and the system architecture. For implementations of specific components, see the pages on [Estimators](#3.1), [Search Spaces](#3.2), and [Pipeline Structures](#3.3).

## Automated Machine Learning with TPOT

TPOT is an Automated Machine Learning (AutoML) tool that optimizes machine learning pipelines using genetic programming. It automates the process of selecting, combining, and parameterizing machine learning algorithms to create optimal pipelines for classification and regression tasks.

### What to Expect from TPOT

TPOT differs from traditional machine learning approaches in several ways:

- TPOT requires sufficient runtime to effectively search the pipeline space
- TPOT evaluates thousands of pipeline configurations to find optimal solutions
- Different TPOT runs may yield different pipelines for the same dataset due to the stochastic nature of genetic programming

```mermaid
graph TD
    User["User with\nData Problem"] --> TPOT["TPOT AutoML Tool"]
    
    subgraph "TPOT Pipeline Optimization"
        GeneticAlgo["Genetic Algorithm"]
        SearchSpace["Search Space Definition"]
        Evaluation["Performance Evaluation"]
        Selection["Selection"]
    end
    
    TPOT --> GeneticAlgo
    TPOT --> SearchSpace
    GeneticAlgo --> Evaluation
    Evaluation --> Selection
    Selection --> GeneticAlgo
    
    TPOT --> |"Returns"| OptimizedPipeline["Optimized\nScikit-learn Pipeline"]
    OptimizedPipeline --> |"Used for"| Prediction["Predictions on\nNew Data"]
```

Sources: Tutorial/1_Using_TPOT.ipynb:7-24, README.md:13-18

## Genetic Programming in TPOT

Genetic programming is an evolutionary algorithm approach that applies the principles of natural selection to computer programs. In TPOT, these "programs" are machine learning pipelines.

### Core Genetic Programming Workflow

1. **Population Initialization**: TPOT creates a random population of machine learning pipelines
2. **Evaluation**: Each pipeline is evaluated for its performance using cross-validation
3. **Selection**: The best-performing pipelines are selected for reproduction
4. **Reproduction**: New pipelines are created through crossover (combining parts of parent pipelines) and mutation (randomly modifying pipelines)
5. **Iteration**: This process continues for multiple generations, with the population evolving toward better solutions

### Genetic Programming Operations

TPOT's genetic programming implementation involves:

- **Individuals**: Representations of machine learning pipelines that can be manipulated by genetic operators
- **Mutation**: Random changes to pipelines to explore new configurations
- **Crossover**: Combining parts of two parent pipelines to create offspring
- **Selection**: Choosing which pipelines will reproduce based on fitness (performance)

```mermaid
flowchart TD
    Init["Initialize Random Population"] --> Eval["Evaluate Pipelines\n(Cross-Validation)"]
    Eval --> Select["Select Parents\n(Based on Fitness)"]
    Select --> Reproduce["Create Offspring via\nCrossover & Mutation"]
    Reproduce --> NextGen["Form Next Generation"]
    NextGen --> Eval
    Eval -- "Termination\nCondition Met" --> Stop["Return Best Pipeline"]
```

Sources: Tutorial/1_Using_TPOT.ipynb:16-18, README.md:13

## Pipeline Optimization

In TPOT, pipeline optimization is the process of finding the best combination of preprocessing steps, feature engineering techniques, and machine learning algorithms for a specific dataset.

### Pipeline Components

Machine learning pipelines in TPOT consist of:

- **Feature Selectors**: Methods to choose the most informative features
- **Transformers**: Data preprocessing and feature engineering steps
- **Estimators**: Machine learning algorithms (classifiers/regressors)
- **Hyperparameters**: Configuration settings for each component

### Pipeline Structures

TPOT supports different pipeline structures:

- **Linear Pipelines**: Sequential steps where data flows linearly from one operation to the next
- **Graph Pipelines**: Directed acyclic graphs where data can flow through multiple paths
- **Tree Pipelines**: Hierarchical structures with branching operations

```mermaid
graph TD
    Data["Input Data"] --> Pipeline["Machine Learning Pipeline"]
    
    subgraph "Pipeline Components"
        Selectors["Feature Selectors"]
        Transformers["Data Transformers"]
        Models["ML Models/Estimators"]
        Params["Hyperparameters"]
    end
    
    subgraph "Pipeline Structures"
        Linear["Linear Sequences"]
        Graph["Directed Acyclic Graphs"]
        Tree["Tree Structures"]
    end
    
    Pipeline --> |"contains"| Components["Pipeline Components"]
    Components --> Selectors
    Components --> Transformers
    Components --> Models
    Components --> Params
    
    Pipeline --> |"structured as"| Structure["Pipeline Structure"]
    Structure --> Linear
    Structure --> Graph
    Structure --> Tree
    
    Pipeline --> |"evaluated with"| CV["Cross-Validation"]
    CV --> |"produces"| Fitness["Fitness Score"]
    
    Fitness --> |"guides"| Evolution["Evolutionary\nOptimization"]
    Evolution --> |"improves"| Pipeline
```

Sources: Tutorial/2_Search_Spaces.ipynb:7-9, README.md:79-102

## Search Spaces in TPOT

Search spaces define the building blocks and possible configurations that TPOT can explore. They are a fundamental concept in TPOT that determine what kinds of pipelines can be built.

### Types of Search Spaces

TPOT has two primary types of search spaces:

1. **Node Search Spaces**: Define individual pipeline components
   - `EstimatorNode`: Represents individual estimators with hyperparameter ranges
   - `GeneticFeatureSelectorNode`: Uses evolution to optimize feature selection
   - `FSSNode`: Selects from predefined feature subsets

2. **Pipeline Search Spaces**: Define how components can be combined
   - `ChoicePipeline`: Selects one node from several options
   - `SequentialPipeline`: Creates a linear sequence of steps
   - `DynamicLinearPipeline`: Produces a variable-length linear pipeline
   - `UnionPipeline`: Combines multiple parallel processing steps
   - `GraphSearchPipeline`: Generates directed acyclic graph structures

### Built-in Search Space Templates

TPOT provides several predefined search space configurations:

| Template | Description |
|----------|-------------|
| `linear` | Linear pipeline with selectors, transformers, and estimators |
| `linear-light` | Simplified linear pipeline with faster estimators |
| `graph` | Directed acyclic graph pipeline structure |
| `graph-light` | Simplified graph structure with faster estimators |
| `mdr` | Specialized for genome-wide association studies |

```mermaid
graph TD
    subgraph "Search Space Hierarchy"
        SearchSpace["SearchSpace"] --> NodeSearchSpace["Node Search Space"]
        SearchSpace --> PipelineSearchSpace["Pipeline Search Space"]
        
        NodeSearchSpace --> EstimatorNode["EstimatorNode"]
        NodeSearchSpace --> FSSNode["FeatureSetSelector"]
        
        PipelineSearchSpace --> ChoicePipeline["ChoicePipeline"]
        PipelineSearchSpace --> SequentialPipeline["SequentialPipeline"]
        PipelineSearchSpace --> DynamicLinearPipeline["DynamicLinearPipeline"]
        PipelineSearchSpace --> GraphSearchPipeline["GraphSearchPipeline"]
    end
    
    subgraph "Configuration System"
        TemplateSpaces["Template Search Spaces"]
        ConfigSpace["ConfigurationSpace"]
        HyperparamRanges["Hyperparameter Ranges"]
    end
    
    TemplateSpaces --> |"defines"| PredefinedStructures["Predefined Pipeline Structures"]
    PredefinedStructures --> Linear["linear"]
    PredefinedStructures --> LinearLight["linear-light"]
    PredefinedStructures --> Graph["graph"]
    PredefinedStructures --> GraphLight["graph-light"]
    
    EstimatorNode --> |"uses"| ConfigSpace
    ConfigSpace --> |"contains"| HyperparamRanges
```

Sources: Tutorial/2_Search_Spaces.ipynb:16-22, Tutorial/2_Search_Spaces.ipynb:978-1003, Tutorial/1_Using_TPOT.ipynb:203-215

## TPOT Architecture

TPOT's architecture is built around the genetic programming approach for pipeline optimization. It follows a scikit-learn compatible API, making it easy to integrate into existing machine learning workflows.

### Core Components

1. **TPOTEstimator**: Base class implementing core functionality
2. **TPOTClassifier/TPOTRegressor**: Task-specific implementations
3. **Search Spaces**: Define possible pipeline components and structures
4. **Individuals**: Represent pipeline configurations in the genetic algorithm
5. **Evaluation System**: Assesses pipeline performance through cross-validation

```mermaid
classDiagram
    class TPOTEstimator {
        +search_space
        +population_size
        +generations
        +early_stop
        +scorers
        +scorers_weights
        +other_objective_functions
        +fit(X, y)
        +predict(X)
        +score(X, y)
    }
    
    class TPOTClassifier {
        +classification=True
    }
    
    class TPOTRegressor {
        +classification=False
    }
    
    class SearchSpace {
        +generate()
        +export_pipeline()
    }
    
    class EstimatorNode {
        +method
        +space
        +generate()
    }
    
    class PipelineSearchSpace {
        +search_space
        +generate()
        +export_pipeline()
    }
    
    class Individual {
        +hyperparameters
        +mutate()
        +crossover()
        +export_pipeline()
    }
    
    class GeneticAlgorithm {
        +population
        +evolve()
        +select()
    }
    
    TPOTEstimator <|-- TPOTClassifier
    TPOTEstimator <|-- TPOTRegressor
    TPOTEstimator --> SearchSpace : uses
    TPOTEstimator --> GeneticAlgorithm : runs
    SearchSpace <|-- EstimatorNode
    SearchSpace <|-- PipelineSearchSpace
    SearchSpace --> Individual : generates
    GeneticAlgorithm --> Individual : evolves
```

Sources: tpot/tests/test_estimators.py:55-73, Tutorial/1_Using_TPOT.ipynb:53-71

## Evaluation and Fitness

TPOT evaluates pipelines using cross-validation to ensure robust performance assessment. The evaluation system is flexible, allowing for various scoring metrics and multi-objective optimization.

### Scoring System

TPOT supports two types of evaluation functions:

1. **Scorers**: Functions with signature `(estimator, X_test, y_test)` that evaluate fitted estimators
   - Can be scikit-learn scoring strings like `'accuracy'`, `'roc_auc'`, etc.
   - Used during cross-validation to assess performance on test folds

2. **Other Objective Functions**: Functions with signature `(estimator)` that evaluate unfitted estimators
   - Used to assess other aspects like model complexity
   - Applied once, outside of cross-validation

### Multi-Objective Optimization

TPOT can optimize for multiple objectives simultaneously, balancing between:

- Primary performance metrics (accuracy, F1, etc.)
- Model complexity
- Other user-defined objectives

Each objective can be weighted to reflect its importance in the selection process.

```mermaid
flowchart TD
    Pipeline["Machine Learning Pipeline"] --> CV["Cross-Validation"]
    CV --> |"fold 1"| Fold1["Train/Validation Split"]
    CV --> |"fold 2"| Fold2["Train/Validation Split"]
    CV --> |"fold n"| FoldN["Train/Validation Split"]
    
    Fold1 --> |"evaluate"| Score1["Performance Score"]
    Fold2 --> |"evaluate"| Score2["Performance Score"]
    FoldN --> |"evaluate"| ScoreN["Performance Score"]
    
    Score1 --> Aggregate["Aggregate Scores"]
    Score2 --> Aggregate
    ScoreN --> Aggregate
    
    Aggregate --> |"primary objective"| PrimaryScore["Primary Performance"]
    Pipeline --> |"secondary objective"| Complexity["Model Complexity"]
    
    PrimaryScore --> |"weighted by\nscorers_weights"| FinalFitness["Final Fitness"]
    Complexity --> |"weighted by\nother_objective_functions_weights"| FinalFitness
    
    FinalFitness --> |"used for"| Selection["Selection in\nGenetic Algorithm"]
```

Sources: Tutorial/1_Using_TPOT.ipynb:138-169, Tutorial/1_Using_TPOT.ipynb:189-196

## Optimization Process Flow

The overall optimization process in TPOT follows these steps:

1. **Initialization**: Create initial population of random pipelines
2. **Evaluation**: Assess each pipeline using cross-validation
3. **Selection**: Choose the best pipelines based on fitness
4. **Reproduction**: Create new pipelines through crossover and mutation
5. **Iteration**: Repeat the process for multiple generations
6. **Termination**: Stop when reaching a specified condition
7. **Export**: Convert the best pipeline to scikit-learn format

### Termination Conditions

TPOT offers several ways to control when optimization stops:

- **max_time_mins**: Maximum time limit in minutes
- **early_stop**: Number of generations without improvement
- **generations**: Fixed number of generations to run

```mermaid
flowchart TD
    Start["User Initializes TPOT"] --> Config["Configure Search Space\nand Parameters"]
    Config --> InitPop["Initialize Random Population"]
    InitPop --> EvalLoop["Evaluation Loop"]
    
    subgraph "Genetic Algorithm"
        EvalLoop --> Evaluate["Evaluate Pipelines\n(Cross-Validation)"]
        Evaluate --> Select["Select Parents"]
        Select --> Offspring["Create Offspring\n(Mutation & Crossover)"]
        Offspring --> NextGen["Form Next Generation"]
        NextGen --> CheckTerm{"Check Termination\nConditions"}
        CheckTerm -- "Continue" --> Evaluate
        CheckTerm -- "Terminate" --> End["Return Best Pipeline"]
    end
    
    End --> Export["Export to sklearn-compatible\nPipeline"]
    Export --> UserPredictions["User Makes Predictions\nwith Optimized Pipeline"]
    
    subgraph "Termination Conditions"
        MaxTime["max_time_mins\n(Time Limit)"]
        EarlyStop["early_stop\n(Generations Without\nImprovement)"]
        MaxGen["generations\n(Fixed Number\nof Generations)"]
    end
    
    CheckTerm --> MaxTime
    CheckTerm --> EarlyStop
    CheckTerm --> MaxGen
```

Sources: Tutorial/1_Using_TPOT.ipynb:329-339, Tutorial/1_Using_TPOT.ipynb:10-22

## Practical Usage Considerations

When using TPOT, several practical considerations can help achieve better results:

### Runtime Expectations

- TPOT evaluates thousands of pipelines, which takes significant time
- Longer runs typically produce better results
- Parallelization with `n_jobs` parameter can speed up evaluation

### Reproducibility

- Set a random seed for reproducible results
- Use `early_stop` to ensure convergence
- Consider running multiple TPOT instances with different random seeds

### Multi-Objective Use Cases

- Balancing performance and complexity often yields more interpretable models
- Custom objective functions can incorporate domain-specific requirements
- Complexity metrics help visualize performance vs. complexity tradeoffs

Sources: Tutorial/1_Using_TPOT.ipynb:7-22, Tutorial/1_Using_TPOT.ipynb:147-162, README.md:184-211

## Summary

TPOT automates the machine learning pipeline optimization process using genetic programming principles. It searches through a vast space of pipeline configurations to find solutions that optimize performance metrics and other objectives. The core components include the estimator classes, search space definitions, the genetic algorithm, and the evaluation system. Through these components, TPOT provides a powerful automated machine learning solution that can discover effective pipelines without manual intervention.

---

# Page: Estimators

# Estimators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Tutorial/1_Using_TPOT.ipynb](Tutorial/1_Using_TPOT.ipynb)
- [Tutorial/2_Search_Spaces.ipynb](Tutorial/2_Search_Spaces.ipynb)
- [tpot/tests/test_estimators.py](tpot/tests/test_estimators.py)

</details>



## Purpose and Scope

This page documents the main estimator classes in TPOT and how they interface with scikit-learn. Understanding TPOT's estimators is essential for effectively using the library to automate machine learning pipeline optimization. For specific details on search spaces and how to customize them, see [Search Spaces](#3.2). For information about different pipeline structures available in TPOT, see [Pipeline Structures](#3.3).

## Overview of TPOT Estimators

TPOT provides three main estimator classes that follow scikit-learn's estimator interface: `TPOTEstimator`, `TPOTClassifier`, and `TPOTRegressor`. These estimators encapsulate the genetic programming algorithm that optimizes machine learning pipelines.

```mermaid
classDiagram
    class "BaseEstimator" {
        <<sklearn>>
        +fit(X, y)
        +predict(X)
    }
    
    class "TPOTEstimator" {
        +search_space
        +classification: bool
        +scorers: list
        +scorers_weights: list
        +other_objective_functions: list
        +other_objective_functions_weights: list
        +population_size: int
        +generations: int
        +n_jobs: int
        +cv: int
        +fit(X, y)
        +predict(X)
        +export_pipeline()
    }
    
    class "TPOTClassifier" {
        +classification = True
        +predict_proba(X)
    }
    
    class "TPOTRegressor" {
        +classification = False
    }
    
    BaseEstimator <|-- TPOTEstimator
    TPOTEstimator <|-- TPOTClassifier
    TPOTEstimator <|-- TPOTRegressor
```

*Diagram: TPOT Estimator Class Hierarchy*

Sources: [Tutorial/1_Using_TPOT.ipynb:27-56](), [tpot/tests/test_estimators.py:61-73](), [tpot/tests/test_estimators.py:76-81]()

## TPOTEstimator

`TPOTEstimator` is the base class for TPOT's optimization capabilities. It handles the core functionality of optimizing machine learning pipelines using genetic programming.

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| search_space | str or SearchSpace | Defines the space of pipelines to search. Can be a string like "linear" or "graph", or a custom SearchSpace object |
| classification | bool | Whether to perform classification (True) or regression (False) |
| scorers | list | List of scoring functions to use for evaluating pipelines |
| scorers_weights | list | Weights for each scorer to determine their importance in optimization |
| other_objective_functions | list | Additional objective functions beyond cross-validation scores |
| other_objective_functions_weights | list | Weights for each additional objective function |
| population_size | int | Size of the population in the genetic algorithm |
| generations | int | Number of generations to run the genetic algorithm |
| cv | int or cv splitter | Cross-validation strategy |
| n_jobs | int | Number of parallel jobs to run |
| max_time_mins | float | Maximum time in minutes to run the optimization |
| max_eval_time_mins | float | Maximum time in minutes to evaluate a single pipeline |
| early_stop | int | Stop optimization if no improvement after this many generations |
| verbose | int | Verbosity level (0-3) |

Sources: [tpot/tests/test_estimators.py:55-73](), [Tutorial/1_Using_TPOT.ipynb:319-339]()

### Lifecycle and Operation

The following diagram illustrates how `TPOTEstimator` operates during its lifecycle:

```mermaid
sequenceDiagram
    participant User
    participant TPOTEstimator
    participant GeneticAlgorithm
    participant SearchSpace
    participant ScoringSystem

    User->>TPOTEstimator: create(search_space, scorers, ...)
    User->>TPOTEstimator: fit(X, y)
    
    TPOTEstimator->>SearchSpace: initialize_search_space()
    TPOTEstimator->>GeneticAlgorithm: initialize(population_size, generations, ...)
    
    activate GeneticAlgorithm
    loop For each generation
        GeneticAlgorithm->>GeneticAlgorithm: create_or_evolve_population()
        
        loop For each individual
            GeneticAlgorithm->>SearchSpace: sample_pipeline()
            SearchSpace-->>GeneticAlgorithm: pipeline_individual
            
            GeneticAlgorithm->>ScoringSystem: evaluate_pipeline(pipeline, X, y, cv)
            ScoringSystem-->>GeneticAlgorithm: scores
        end
        
        GeneticAlgorithm->>GeneticAlgorithm: selection()
        GeneticAlgorithm->>GeneticAlgorithm: crossover_and_mutation()
        
        alt early stopping condition met
            GeneticAlgorithm->>TPOTEstimator: optimization_complete()
            deactivate GeneticAlgorithm
        end
    end
    
    TPOTEstimator->>TPOTEstimator: store_best_pipeline()
    TPOTEstimator-->>User: fitted estimator
    
    User->>TPOTEstimator: predict(X_test)
    TPOTEstimator->>TPOTEstimator: use fitted_pipeline_.predict()
    TPOTEstimator-->>User: predictions
```

*Diagram: TPOTEstimator Lifecycle and Operation*

Sources: [Tutorial/1_Using_TPOT.ipynb:94-132](), [tpot/tests/test_estimators.py:89-94]()

## TPOTClassifier and TPOTRegressor

`TPOTClassifier` and `TPOTRegressor` are specialized versions of `TPOTEstimator` for classification and regression tasks, respectively. They provide convenient default configurations and task-specific functionality.

### TPOTClassifier

`TPOTClassifier` is specifically designed for classification tasks. It sets `classification=True` and provides additional methods like `predict_proba()` for probabilistic predictions.

Example usage:

```python
from tpot import TPOTClassifier

# Create a classifier with default parameters
classifier = TPOTClassifier()

# Create a classifier with custom parameters
classifier = TPOTClassifier(
    search_space="linear",
    scorers=['roc_auc_ovr', tpot.objectives.complexity_scorer],
    scorers_weights=[1.0, -1.0],
    n_jobs=4, 
    max_time_mins=60, 
    max_eval_time_mins=10,
    early_stop=5,
    verbose=2
)

# Fit the classifier
classifier.fit(X_train, y_train)

# Make predictions
predictions = classifier.predict(X_test)
probability_predictions = classifier.predict_proba(X_test)
```

Sources: [Tutorial/1_Using_TPOT.ipynb:53-56](), [Tutorial/1_Using_TPOT.ipynb:123-131](), [tpot/tests/test_estimators.py:76-77](), [tpot/tests/test_estimators.py:128-133]()

### TPOTRegressor

`TPOTRegressor` is specifically designed for regression tasks. It sets `classification=False` and uses regression-appropriate scorers by default.

Example usage:

```python
from tpot import TPOTRegressor

# Create a regressor with default parameters
regressor = TPOTRegressor()

# Create a regressor with custom parameters
regressor = TPOTRegressor(
    search_space="linear",
    scorers=['neg_mean_squared_error'],
    scorers_weights=[1.0],
    n_jobs=4, 
    max_time_mins=60, 
    max_eval_time_mins=10,
    early_stop=5,
    verbose=2
)

# Fit the regressor
regressor.fit(X_train, y_train)

# Make predictions
predictions = regressor.predict(X_test)
```

Sources: [Tutorial/1_Using_TPOT.ipynb:77-88](), [tpot/tests/test_estimators.py:80-81](), [tpot/tests/test_estimators.py:135-141]()

## Key Components and Interactions

The following diagram illustrates how TPOT's estimators interact with other key components of the system:

```mermaid
graph TD
    subgraph "TPOT Estimator Interface"
        Estimator["TPOTEstimator"]
        Classifier["TPOTClassifier"]
        Regressor["TPOTRegressor"]
        
        Estimator --> Classifier
        Estimator --> Regressor
    end
    
    subgraph "Core Components"
        GA["Genetic Algorithm"]
        Scorers["Scorers and Objectives"]
        SearchSpace["Search Space"]
        Pipeline["Fitted Pipeline"]
    end
    
    subgraph "Scikit-learn Interface"
        SklearnEstimator["sklearn.base.BaseEstimator"]
        SklearnPipeline["sklearn.pipeline.Pipeline"]
    end
    
    Estimator --> GA
    Estimator --> SearchSpace
    Estimator --> Scorers
    GA --> SearchSpace
    GA --> Scorers
    
    SearchSpace --> Pipeline
    Pipeline --> SklearnPipeline
    Estimator --> SklearnEstimator
    
    User["User"] --> Classifier
    User --> Regressor
    Classifier --> Pipeline
    Regressor --> Pipeline
    Pipeline --> Predictions["Predictions"]
    Predictions --> User
```

*Diagram: TPOT Estimator System Interactions*

Sources: [Tutorial/1_Using_TPOT.ipynb:30-36](), [Tutorial/1_Using_TPOT.ipynb:138-169]()

## Using TPOT Estimators

### Initialization

When creating a TPOT estimator, you specify the search space, scoring functions, and other parameters that control the optimization process:

```python
estimator = TPOTEstimator(
    search_space="linear",           # Use linear pipeline structure
    classification=True,             # For classification problems
    scorers=['accuracy'],            # Performance metric
    scorers_weights=[1.0],           # Maximize accuracy
    population_size=100,             # 100 individuals per generation
    generations=100,                 # Run for 100 generations
    cv=5,                            # 5-fold cross-validation
    n_jobs=4,                        # Use 4 parallel jobs
    max_time_mins=60,                # Run for at most 60 minutes
    early_stop=10,                   # Stop if no improvement for 10 generations
    verbose=2                        # Medium verbosity level
)
```

### Fitting

The `fit()` method starts the optimization process to find the best pipeline:

```python
estimator.fit(X_train, y_train)
```

During fitting, TPOT:
1. Initializes the genetic algorithm with the specified population size
2. Evolves the population for the specified number of generations
3. Evaluates each pipeline using cross-validation and the specified scorers
4. Selects the best pipeline found during optimization
5. Fits this pipeline to the entire training dataset

### Making Predictions

After fitting, you can use the estimator to make predictions:

```python
# For classification or regression
predictions = estimator.predict(X_test)

# For classification only (with TPOTClassifier)
probability_predictions = classifier.predict_proba(X_test)
```

### Accessing the Best Pipeline

The optimized pipeline is available through the `fitted_pipeline_` attribute:

```python
# Get the best pipeline found during optimization
best_pipeline = estimator.fitted_pipeline_
```

This pipeline is a scikit-learn compatible estimator that you can use like any other sklearn estimator.

Sources: [Tutorial/1_Using_TPOT.ipynb:94-132](), [tpot/tests/test_estimators.py:89-94]()

## Multi-Objective Optimization

TPOT estimators support multi-objective optimization by accepting multiple scorers and objective functions:

```mermaid
graph TD
    subgraph "Multi-Objective Optimization System"
        Estimator["TPOTEstimator"]
        
        subgraph "Primary Objectives (Scorers)"
            CV["Cross-Validation"]
            CV --> |"evaluates"| S1["Scorer 1 (e.g., accuracy)"]
            CV --> |"evaluates"| S2["Scorer 2 (e.g., roc_auc)"]
            CV --> |"evaluates"| S3["complexity_scorer"]
        end
        
        subgraph "Secondary Objectives"
            O1["Objective 1 (e.g., number_of_nodes)"]
            O2["Objective 2 (e.g., average_path_length)"]
        end
        
        SW["Scorer Weights"]
        OW["Objective Weights"]
        
        Estimator --> |"uses"| CV
        S1 --> |"weighted by"| SW
        S2 --> |"weighted by"| SW
        S3 --> |"weighted by"| SW
        
        Estimator --> |"applies"| O1
        Estimator --> |"applies"| O2
        O1 --> |"weighted by"| OW
        O2 --> |"weighted by"| OW
        
        SW --> Fitness["Fitness Calculation"]
        OW --> Fitness
        
        Fitness --> Selection["Selection"]
        Selection --> Evolution["Evolution"]
        Evolution --> |"next generation"| Estimator
    end
```

*Diagram: Multi-Objective Optimization in TPOT Estimators*

Sources: [Tutorial/1_Using_TPOT.ipynb:138-169](), [Tutorial/1_Using_TPOT.ipynb:189-196]()

### Scorers vs. Other Objective Functions

TPOT distinguishes between two types of objective functions:

1. **Scorers**: Functions with signature `(estimator, X_test, y_test)` that evaluate test folds during cross-validation.
   - Applied inside the cross-validation loop
   - Example: `'accuracy'`, `'roc_auc_ovr'`, `tpot.objectives.complexity_scorer`

2. **Other Objective Functions**: Functions with signature `(estimator)` that are applied once outside of cross-validation.
   - Applied to unfitted estimators once, outside of cross-validation
   - Example: `tpot.objectives.number_of_nodes_objective`, `tpot.objectives.average_path_length`

Each function must be accompanied by a weight that determines whether TPOT will try to maximize (positive weight) or minimize (negative weight) that objective.

Example of multi-objective configuration:

```python
estimator = TPOTEstimator(
    # Primary objectives (inside CV)
    scorers=['roc_auc_ovr', tpot.objectives.complexity_scorer],
    scorers_weights=[1.0, -1.0],  # Maximize ROC AUC, minimize complexity
    
    # Secondary objectives (outside CV)
    other_objective_functions=[tpot.objectives.number_of_nodes_objective],
    other_objective_functions_weights=[-1.0],  # Minimize number of nodes
    
    # Other parameters...
)
```

Sources: [Tutorial/1_Using_TPOT.ipynb:142-162]()

## Best Practices

When using TPOT estimators, consider the following best practices:

1. **Script Protection**: When running TPOT from a Python script (not a notebook), protect your code with `if __name__ == "__main__":` to avoid issues with parallel processing:

```python
import tpot

if __name__ == "__main__":
    X, y = load_my_data()
    est = tpot.TPOTClassifier()
    est.fit(X, y)
    # rest of analysis
```

2. **Early Stopping**: Set an appropriate `early_stop` value (typically 5-20) to terminate optimization when performance has converged.

3. **Time Limits**: Set reasonable `max_time_mins` and `max_eval_time_mins` values based on your dataset size and computational resources.

4. **Verbosity**: Use `verbose=2` or `verbose=3` during development to monitor progress, and reduce verbosity in production.

5. **Avoiding Global Variables**: When designing custom objective functions, avoid using global variables and instead use `functools.partial` to create closures:

```python
from functools import partial

def custom_scorer(est, X, y, param=None):
    # Scoring logic
    return score

# Good approach
X = [[1,2],[4,5]]
y = [0,1]
final_scorer = partial(custom_scorer, X=X, y=y, param=value)
```

Sources: [README.md:147-210](), [Tutorial/1_Using_TPOT.ipynb:10-24]()

## Conclusion

TPOT's estimator classes provide a familiar scikit-learn interface for automated machine learning pipeline optimization. The `TPOTEstimator`, `TPOTClassifier`, and `TPOTRegressor` classes encapsulate the genetic programming algorithm that searches for optimal pipelines, making it easy to automate the process of model selection, hyperparameter tuning, and pipeline construction.

By understanding how these estimators work and how to configure them, you can effectively leverage TPOT's capabilities to find high-performing machine learning pipelines for your specific problems.

---

# Page: Search Spaces

# Search Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tutorial/1_Using_TPOT.ipynb](Tutorial/1_Using_TPOT.ipynb)
- [Tutorial/2_Search_Spaces.ipynb](Tutorial/2_Search_Spaces.ipynb)
- [docs/contribute.md](docs/contribute.md)

</details>



## Purpose and Scope

This document explains the concept of search spaces in TPOT (Tree-based Pipeline Optimization Tool) and how they define the range of possible machine learning pipelines that TPOT will explore during optimization. Search spaces are a critical component that determines which models, preprocessing steps, and hyperparameters TPOT will consider when finding the optimal pipeline for your data. For information about how these search spaces are used within TPOT's estimators, see [Estimators](#3.1), and for details on the resulting pipeline structures, see [Pipeline Structures](#3.3).

## Understanding Search Spaces in TPOT

Search spaces in TPOT define the boundaries of what algorithms, hyperparameters, and pipeline structures the genetic programming algorithm can explore. They provide a structured representation of the components that can be combined to form machine learning pipelines.

```mermaid
graph TD
    subgraph "Search Space Hierarchy"
        SP["Search Space"] --> NSP["Node Search Spaces"]
        SP --> PSP["Pipeline Search Spaces"]
        
        NSP --> EN["EstimatorNode"]
        NSP --> GFSN["GeneticFeatureSelectorNode"]
        NSP --> FSSN["FSSNode"]
        
        PSP --> CP["ChoicePipeline"]
        PSP --> SeqP["SequentialPipeline"]
        PSP --> DLP["DynamicLinearPipeline"]
        PSP --> UP["UnionPipeline"]
        PSP --> DUP["DynamicUnionPipeline"]
        PSP --> TP["TreePipeline"]
        PSP --> GSP["GraphSearchPipeline"]
        PSP --> WP["WrapperPipeline"]
    end
```

Sources: [Tutorial/2_Search_Spaces.ipynb:969-1003]()

## Configuring Search Spaces with ConfigSpace

TPOT uses the ConfigSpace package to define hyperparameter search spaces for individual models. This provides a flexible way to specify the range of possible hyperparameter values that TPOT will explore.

```mermaid
graph TD
    CS["ConfigurationSpace"] --> HP["Hyperparameters"]
    HP --> I["Integer"]
    HP --> F["Float"]
    HP --> C["Categorical"]
    HP --> FV["Fixed Value"]
    
    CS --> SHP["Sample Hyperparameters"]
    CS --> TPOT["TPOT Optimization"]
    
    I --> |"e.g."| I_EX["n_neighbors: 1-10"]
    F --> |"e.g."| F_EX["max_features: 0.01-1.0"]
    C --> |"e.g."| C_EX["criterion: 'gini'/'entropy'"]
    FV --> |"e.g."| FV_EX["n_jobs: 1"]
```

Sources: [Tutorial/2_Search_Spaces.ipynb:16-26]()

### Example ConfigSpace Definition

A ConfigSpace object defines hyperparameter ranges through Integer, Float, and Categorical options. Here's how you might define a search space for a RandomForestClassifier:

```python
rf_configspace = ConfigurationSpace(
    space = {
        'n_estimators': 128, # fixed value
        'max_features': Float("max_features", bounds=(0.01,1), log=True),
        'criterion': Categorical("criterion", ['gini', 'entropy']),
        'min_samples_split': Integer("min_samples_split", bounds=(2, 20)),
        'min_samples_leaf': Integer("min_samples_leaf", bounds=(1, 20)),
        'bootstrap': Categorical("bootstrap", [True, False]),
    }
)
```

ConfigSpace also supports simpler syntax using tuples and lists:

```python
rf_configspace = ConfigurationSpace(
    space = {
        'n_estimators': 128, # fixed value
        'max_features': (0.01, 1), # float range
        'criterion': ['gini', 'entropy'], # categorical options
        'min_samples_split': (2, 20), # integer range
        'min_samples_leaf': (1, 20), # integer range
        'bootstrap': [True, False], # categorical options
    }
)
```

Sources: [Tutorial/2_Search_Spaces.ipynb:30-498](), [Tutorial/2_Search_Spaces.ipynb:944-962]()

## TPOT Search Space Types

TPOT has two primary kinds of search spaces: node search spaces and pipeline search spaces.

### Node Search Spaces

Node search spaces represent individual components (estimators) in a pipeline. They define the hyperparameter search space for a single scikit-learn compatible estimator.

```mermaid
flowchart TD
    EN["EstimatorNode"] --> |"Creates"| KNN["KNeighborsClassifier with:
    - n_neighbors: 1-10
    - weights: 'uniform'/'distance'
    - etc."]
    
    GFSN["GeneticFeatureSelectorNode"] --> |"Creates"| FS["Feature Selector with
    evolutionarily optimized 
    feature subset"]
    
    FSSN["FSSNode"] --> |"Creates"| PSS["Predefined Subset
    Selector"]
```

Sources: [Tutorial/2_Search_Spaces.ipynb:969-982](), [Tutorial/2_Search_Spaces.ipynb:1010-1046]()

#### EstimatorNode

The most common type of node search space. It takes a scikit-learn estimator class and a ConfigSpace object defining the hyperparameter search space.

```python
knn_node = tpot.search_spaces.nodes.EstimatorNode(
    method = KNeighborsClassifier,
    space = knn_configspace,
)
```

Sources: [Tutorial/2_Search_Spaces.ipynb:1024-1046]()

### Pipeline Search Spaces

Pipeline search spaces define how multiple nodes can be arranged to form a complete pipeline. These can range from simple sequential pipelines to complex directed acyclic graphs.

```mermaid
graph TD
    subgraph "Pipeline Search Space Types"
        CP["ChoicePipeline"]
        SeqP["SequentialPipeline"]
        DLP["DynamicLinearPipeline"]
        UP["UnionPipeline"]
        DUP["DynamicUnionPipeline"]
        TP["TreePipeline"]
        GSP["GraphSearchPipeline"]
        WP["WrapperPipeline"]
    end
    
    subgraph "Examples"
        CP --> |"Select one from:"| CP_EX["KNN / RF / SVM"]
        SeqP --> |"Fixed sequence:"| SeqP_EX["Selector -> Transformer -> Classifier"]
        DLP --> |"Variable length sequence:"| DLP_EX["Selector -> Transformer 1 -> ... -> Transformer n -> Classifier"]
        UP --> |"Fixed parallel components:"| UP_EX["FeatureUnion of multiple transformers"]
        DUP --> |"Variable parallel components:"| DUP_EX["FeatureUnion with 1 to n transformers"]
        GSP --> |"Directed acyclic graph:"| GSP_EX["Complex connections between components"]
    end
```

Sources: [Tutorial/2_Search_Spaces.ipynb:986-1003]()

## Built-in Template Search Spaces

TPOT includes several pre-defined template search spaces that cover common machine learning pipeline patterns. These templates can be specified using a string parameter.

```mermaid
graph TD
    TPOT["TPOTEstimator/TPOTClassifier/TPOTRegressor"] --> |"search_space parameter"| TSS["Template Search Spaces"]
    
    TSS --> Linear["linear"]
    TSS --> LinearLight["linear-light"]
    TSS --> Graph["graph"]
    TSS --> GraphLight["graph-light"]
    TSS --> MDR["mdr"]
    
    Linear --> |"Structure"| LinearStruct["Selector -> (Transformers+Passthrough) -> (Classifiers/Regressors+Passthrough) -> Final Estimator"]
    LinearLight --> |"Structure"| LinearLightStruct["Same as linear but without inner estimators and with faster models"]
    Graph --> |"Structure"| GraphStruct["Directed acyclic graph of components"]
    GraphLight --> |"Structure"| GraphLightStruct["Same as graph but without inner estimators and with faster models"]
    MDR --> |"Structure"| MDRStruct["Feature selectors and Multifactor Dimensionality Reduction models (for GWAS)"]
```

Sources: [Tutorial/1_Using_TPOT.ipynb:202-215]()

### Linear Pipeline Configuration

The default 'linear' template creates a pipeline with the structure:

```
Selector -> (Transformers+Passthrough) -> (Inner Classifiers/Regressors+Passthrough) -> Final Classifier/Regressor
```

The 'linear-light' variant is similar but without the inner classifier/regressor layer and with a reduced set of faster running estimators.

Sources: [Tutorial/1_Using_TPOT.ipynb:202-207]()

### Graph Pipeline Configuration

The 'graph' template creates a directed acyclic graph (DAG) structure for the pipeline, allowing for more complex connections between components. Like the linear template, it has a 'light' variant with a smaller search space.

Sources: [Tutorial/1_Using_TPOT.ipynb:208-210]()

### MDR Pipeline Configuration

The 'mdr' template is specialized for genome-wide association studies (GWAS) and includes feature selectors and Multifactor Dimensionality Reduction models.

Sources: [Tutorial/1_Using_TPOT.ipynb:211-214]()

## Advanced Configuration Options

### Custom Search Spaces

You can create custom search spaces by combining node and pipeline search spaces to fit your specific needs.

```python
from tpot.search_spaces.pipelines import SequentialPipeline
from tpot.config import get_search_space

stc_search_space = SequentialPipeline([
    get_search_space("selectors"),
    get_search_space("all_transformers"),
    get_search_space("classifiers"),
])

est = tpot.TPOTEstimator(
    search_space = stc_search_space,
    classification = True,
    # other parameters...
)
```

Sources: [Tutorial/1_Using_TPOT.ipynb:224-244]()

### Cross-Val Predict for Inner Estimators

When working with pipelines that include inner estimators (classifiers/regressors before the final estimator), TPOT can use `cross_val_predict` to improve performance and prevent overfitting.

```mermaid
graph TD
    Training["Training Data"] --> |"Fitting Inner Estimator"| CVP["Cross-Val Predict"]
    CVP --> |"Out-of-sample predictions from inner estimator"| NextLayer["Next Layer in Pipeline"]
    CVP --> |"Full fit for inference"| FitFull["Fit inner estimator on full data"]
    
    subgraph "cross_val_predict_cv parameter"
        Zero["0: Disable (default for light search spaces)"]
        Five["5: Enable with 5 folds (default for full search spaces)"]
        Custom["Custom value: Number of folds to use"]
    end
```

The `cross_val_predict_cv` parameter controls whether and how many folds to use for generating out-of-sample predictions from inner estimators.

Sources: [Tutorial/1_Using_TPOT.ipynb:308-312]()

### Accessing Template Search Spaces

TPOT provides a function to get template search spaces with custom parameters:

```python
linear_with_cross_val_predict_sp = tpot.config.template_search_spaces.get_template_search_spaces(
    search_space="linear", 
    classification=True, 
    inner_predictors=True, 
    cross_val_predict_cv=5
)
```

Parameters include:
- `search_space`: Template name ('linear', 'graph', etc.)
- `classification`: Whether for classification (True) or regression (False)
- `inner_predictors`: Whether to include additional estimators before the final one
- `cross_val_predict_cv`: Number of folds for cross_val_predict (0 to disable)

Sources: [Tutorial/1_Using_TPOT.ipynb:282-307](), [Tutorial/1_Using_TPOT.ipynb:320-322]()

## Integration with TPOT's Core Functionality

Search spaces are a fundamental part of TPOT's architecture, defining what the genetic algorithm will explore when optimizing machine learning pipelines.

```mermaid
graph TD
    User["User"] --> |"Initializes"| TPOTEstimator["TPOTEstimator"]
    User --> |"Provides"| SearchSpace["Search Space"]
    SearchSpace --> TPOTEstimator
    
    TPOTEstimator --> |"Uses"| GeneticAlgorithm["Genetic Algorithm"]
    SearchSpace --> |"Defines possible"| Pipelines["ML Pipelines"]
    GeneticAlgorithm --> |"Optimizes"| Pipelines
    
    SearchSpace --> |"Creates"| Individuals["Pipeline Individuals"] 
    Individuals --> |"Have"| Mutations["Mutation Operators"]
    Individuals --> |"Have"| Crossovers["Crossover Operators"]
    
    GeneticAlgorithm --> |"Evolves"| Individuals
    Individuals --> |"Represent"| Pipelines
```

Sources: [Tutorial/1_Using_TPOT.ipynb:1-132](), [Tutorial/2_Search_Spaces.ipynb:1-1169]()

## Conclusion

Search spaces define the universe of possible solutions that TPOT will explore during optimization. By understanding and properly configuring search spaces, you can guide TPOT toward finding optimal pipelines for your specific machine learning tasks. TPOT provides both convenient template search spaces for common use cases and flexible mechanisms for creating custom search spaces when needed.

---

# Page: Pipeline Structures

# Pipeline Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tutorial/1_Using_TPOT.ipynb](Tutorial/1_Using_TPOT.ipynb)
- [Tutorial/2_Search_Spaces.ipynb](Tutorial/2_Search_Spaces.ipynb)
- [Tutorial/4_Genetic_Feature_Selection.ipynb](Tutorial/4_Genetic_Feature_Selection.ipynb)
- [Tutorial/5_GraphPipeline.ipynb](Tutorial/5_GraphPipeline.ipynb)
- [Tutorial/6_Symbolic_Regression_and_Classification.ipynb](Tutorial/6_Symbolic_Regression_and_Classification.ipynb)
- [Tutorial/8_SH_and_cv_early_pruning.ipynb](Tutorial/8_SH_and_cv_early_pruning.ipynb)
- [Tutorial/9_Genetic_Algorithm_Overview.ipynb](Tutorial/9_Genetic_Algorithm_Overview.ipynb)
- [Tutorial/amltk_search_space_parser_example.ipynb](Tutorial/amltk_search_space_parser_example.ipynb)
- [Tutorial/simple_fss.csv](Tutorial/simple_fss.csv)

</details>



This page provides a comprehensive overview of the different pipeline structures available in TPOT (Tree-based Pipeline Optimization Tool). Pipeline structures define how different processing steps are connected to create a complete machine learning solution. Understanding these structures is essential for effectively using TPOT to optimize machine learning pipelines.

For information about configuring search spaces for these pipelines, see [Search Spaces](#3.2).

## Pipeline Structure Overview

TPOT supports several types of pipeline structures, each with different capabilities and use cases. The choice of pipeline structure affects the complexity, interpretability, and performance of the resulting machine learning solution.

```mermaid
graph TD
    subgraph "TPOT Pipeline Structures"
        LP["Linear Pipeline"] --> |"Sequential Steps"|LPS["Selector -> Transformers -> Classifiers/Regressors"]
        GP["Graph Pipeline"] --> |"Directed Acyclic Graph"|GPS["Flexible connections between components"]
        TP["Tree Pipeline"] --> |"Tree Structure"|TPS["Hierarchical arrangement of components"]
        SP["Symbolic Pipeline"] --> |"Mathematical Expression"|SPS["Algebraic equation optimization"]
    end
```

Sources: [Tutorial/1_Using_TPOT.ipynb:202-215](), [Tutorial/5_GraphPipeline.ipynb:8-36](), [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:7-15]()

## Linear Pipelines

Linear pipelines (also known as sequential pipelines) are the simplest pipeline structure in TPOT. They execute steps in a specific order, similar to scikit-learn's Pipeline class.

### Structure and Components

A linear pipeline in TPOT has the following structure:

```mermaid
graph LR
    subgraph "Linear Pipeline Structure"
        direction LR
        Input["Input Data"] --> FS["Feature Selector"]
        FS --> FT["Feature Transformers\n(Optional)"]
        FT --> IC["Inner Classifiers/Regressors\n(Optional)"]
        IC --> FC["Final Classifier/Regressor"]
        FC --> Output["Predictions"]
    end
```

The components of a linear pipeline include:

1. **Feature Selectors**: Filter or select a subset of features from the input data
2. **Feature Transformers**: Transform the selected features (e.g., scaling, PCA)
3. **Inner Classifiers/Regressors** (Optional): Intermediate models that can be stacked
4. **Final Classifier/Regressor**: The final model that makes predictions

TPOT optimizes which specific components to use at each step and their hyperparameters.

Sources: [Tutorial/1_Using_TPOT.ipynb:202-215](), [Tutorial/2_Search_Spaces.ipynb:16-27]()

### Linear Variants

TPOT offers two built-in configurations for linear pipelines:

1. **linear**: The full linear pipeline structure as described above
2. **linear-light**: A simplified version without inner classifiers/regressors and with a reduced set of faster-running estimators

The linear-light variant is useful for quicker experimentation or when dealing with large datasets.

```mermaid
graph LR
    subgraph "Linear vs Linear-Light"
        direction LR
        subgraph "Linear Pipeline"
            L_Input["Input Data"] --> L_FS["Feature Selector"]
            L_FS --> L_FT["Feature Transformers"]
            L_FT --> L_IC["Inner Classifiers/Regressors"]
            L_IC --> L_FC["Final Classifier/Regressor"]
            L_FC --> L_Output["Predictions"]
        end
        
        subgraph "Linear-Light Pipeline"
            LL_Input["Input Data"] --> LL_FS["Feature Selector"]
            LL_FS --> LL_FT["Feature Transformers"]
            LL_FT --> LL_FC["Final Classifier/Regressor"]
            LL_FC --> LL_Output["Predictions"]
        end
    end
```

Sources: [Tutorial/1_Using_TPOT.ipynb:202-215]()

### Linear Pipeline Usage

To use a linear pipeline in TPOT, you can specify it in the `search_space` parameter:

```python
# Using the built-in linear configuration
classification_optimizer = TPOTClassifier(search_space="linear")

# Using the linear-light configuration
classification_optimizer = TPOTClassifier(search_space="linear-light")
```

Sources: [Tutorial/1_Using_TPOT.ipynb:120-124](), [Tutorial/1_Using_TPOT.ipynb:260-270]()

## Graph Pipelines

Graph pipelines provide a more flexible structure than linear pipelines by allowing connections to be represented as a directed acyclic graph (DAG).

### Structure and Components

```mermaid
graph TD
    subgraph "Graph Pipeline Structure"
        Input1["Input Feature 1"] --> T1["Transformer 1"]
        Input2["Input Feature 2"] --> T2["Transformer 2"]
        Input3["Input Feature 3"] --> T1
        Input4["Input Feature 4"] --> T3["Transformer 3"]
        
        T1 --> C1["Classifier/Regressor 1"]
        T2 --> C1
        T2 --> C2["Classifier/Regressor 2"]
        T3 --> C2
        
        C1 --> FC["Final Classifier/Regressor"]
        C2 --> FC
        
        FC --> Output["Predictions"]
    end
```

In GraphPipeline:
- Nodes represent scikit-learn estimators
- Edges represent data flow between components
- Leaf nodes receive the raw input data (X, y)
- Root nodes are the final classifiers/regressors
- Intermediate nodes can be transformers, selectors, or classifiers/regressors

Unlike linear pipelines, graph pipelines allow for various processing paths and can combine results from multiple paths before the final prediction.

Sources: [Tutorial/5_GraphPipeline.ipynb:8-36]()

### Graph Pipeline Parameters

The GraphPipeline class accepts several important parameters:

1. **graph**: A networkx.DiGraph object where nodes are scikit-learn estimators and edges are inputs to those estimators
2. **cross_val_predict_cv**: Determines the cross-validation strategy used in inner classifiers or regressors
3. **method**: The prediction method to use for inner classifiers/regressors
4. **memory**: Used to cache inputs and outputs of nodes to prevent refitting
5. **use_label_encoder**: Controls whether label encoding is used

Sources: [Tutorial/5_GraphPipeline.ipynb:16-36]()

### Graph Variants

Similar to linear pipelines, TPOT provides two built-in configurations for graph pipelines:

1. **graph**: The full graph pipeline structure
2. **graph-light**: A simplified version without inner classifiers/regressors and with a reduced set of faster estimators

```python
# Using the built-in graph configuration
classification_optimizer = TPOTClassifier(search_space="graph")

# Using the graph-light configuration
classification_optimizer = TPOTClassifier(search_space="graph-light")
```

Sources: [Tutorial/1_Using_TPOT.ipynb:202-215]()

## Tree Pipelines

Tree pipelines organize components in a hierarchical tree structure. This allows for a more structured representation of the pipeline compared to the free-form organization of graph pipelines.

```mermaid
graph TD
    subgraph "Tree Pipeline Structure"
        Root["Root Node (Final Classifier/Regressor)"] --> Branch1["Branch 1"]
        Root --> Branch2["Branch 2"]
        
        Branch1 --> Leaf1["Leaf 1 (Feature Selector/Transformer)"]
        Branch1 --> Leaf2["Leaf 2 (Feature Selector/Transformer)"]
        
        Branch2 --> Leaf3["Leaf 3 (Feature Selector/Transformer)"]
        Branch2 --> Leaf4["Leaf 4 (Feature Selector/Transformer)"]
        
        Leaf1 --> Input1["Input Feature Subset 1"]
        Leaf2 --> Input2["Input Feature Subset 2"]
        Leaf3 --> Input3["Input Feature Subset 3"]
        Leaf4 --> Input4["Input Feature Subset 4"]
    end
```

In tree pipelines:
- Leaf nodes typically perform feature selection or transformation
- Branch nodes combine and process outputs from their child nodes
- The root node is typically the final classifier or regressor

Tree pipelines are particularly useful for hierarchical feature processing, where different subsets of features undergo different transformations before being combined for the final prediction.

Sources: [Tutorial/1_Using_TPOT.ipynb:186-187]()

## Symbolic Regression and Classification

Symbolic regression and classification are specialized pipeline structures in TPOT that optimize interpretable algebraic equations rather than traditional machine learning pipelines.

### Concept and Structure

```mermaid
graph TD
    subgraph "Symbolic Regression/Classification Structure"
        Input1["Input Feature 1"] --> Op1["Operation Node (e.g., +, -, *, /)"]
        Input2["Input Feature 2"] --> Op1
        Input3["Input Feature 3"] --> Op2["Operation Node (e.g., sin, cos, log)"]
        
        Op1 --> Op3["Operation Node (e.g., +, -, *, /)"]
        Op2 --> Op3
        
        Op3 --> Root["Final Classifier/Regressor"]
        Root --> Output["Predictions"]
    end
```

In symbolic pipelines:
- Leaf nodes (inputs) represent individual features from the dataset
- Inner nodes represent mathematical operations (addition, subtraction, multiplication, etc.)
- The root node is a classifier or regressor that uses the computed values for prediction

The key advantage of symbolic approaches is interpretability. The resulting model is a mathematical formula that can be easily understood and analyzed.

Sources: [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:7-15]()

### Implementation in TPOT

TPOT implements symbolic regression/classification using either TreePipeline or GraphSearchPipeline, as neither have a fixed pipeline structure and can be optimized to find the best mathematical expression.

The strategy involves:
1. Setting the leaves to select a single feature (using FSSNode)
2. Having all inner nodes be arithmetic operators
3. Setting the root node as a classifier or regressor

Sources: [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:7-15]()

## Feature Selection Nodes

TPOT provides specialized nodes for feature selection that can be used within the pipeline structures.

### FSSNode (Feature Subset Selector Node)

The FSSNode selects from predefined subsets of features. This is useful when there are natural groupings of features that should be considered together.

```mermaid
graph TD
    subgraph "FSSNode Operation"
        Input["All Features"] --> FSSNode["FSSNode"]
        FSSNode --> |"Select Subset 1"| Subset1["Feature Subset 1"]
        FSSNode --> |"Select Subset 2"| Subset2["Feature Subset 2"]
        FSSNode --> |"Select Subset 3"| Subset3["Feature Subset 3"]
    end
```

Sources: [Tutorial/simple_fss.csv:1-3](), [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:13]()

### GeneticFeatureSelectorNode

The GeneticFeatureSelectorNode uses evolutionary algorithms to optimize a novel subset of features. Unlike FSSNode, it doesn't require predefined feature groupings but instead discovers optimal feature combinations through genetic algorithms.

```mermaid
graph TD
    subgraph "GeneticFeatureSelectorNode Operation"
        Input["All Features"] --> GFSN["GeneticFeatureSelectorNode"]
        GFSN --> |"Evolutionary\nSelection"| OptimalSubset["Optimized Feature Subset"]
    end
```

Sources: [Tutorial/4_Genetic_Feature_Selection.ipynb:7-11]()

## Comparing Pipeline Structures

Different pipeline structures are suited for different tasks and requirements:

| Pipeline Structure | Complexity | Flexibility | Interpretability | Use Case |
|-------------------|------------|-------------|-----------------|----------|
| Linear | Low | Low | High | Simple problems, baseline models |
| Graph | High | High | Medium | Complex problems requiring multiple processing paths |
| Tree | Medium | Medium | Medium | Hierarchical feature processing |
| Symbolic | Medium | Medium | Very High | Problems where interpretability is crucial |

When deciding which pipeline structure to use:

1. **Linear Pipelines**: Choose for simpler problems, straightforward data processing, or when interpretability is important.
2. **Graph Pipelines**: Best for complex problems where different features may require different processing paths.
3. **Tree Pipelines**: Suitable for hierarchical feature processing or when a structured approach is preferred.
4. **Symbolic Pipelines**: Ideal when the primary goal is to generate interpretable mathematical formulas rather than black-box models.

Sources: [Tutorial/1_Using_TPOT.ipynb:202-215](), [Tutorial/5_GraphPipeline.ipynb:8-36](), [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:7-15]()

## Pipeline Structure Selection in TPOT

TPOT makes it easy to specify which pipeline structure to use through the `search_space` parameter:

```python
# Linear pipeline
estimator = TPOTEstimator(search_space="linear")

# Graph pipeline
estimator = TPOTEstimator(search_space="graph")

# Linear-light pipeline (faster version of linear)
estimator = TPOTEstimator(search_space="linear-light")

# Graph-light pipeline (faster version of graph)
estimator = TPOTEstimator(search_space="graph-light")

# MDR pipeline (specialized for genome-wide association studies)
estimator = TPOTEstimator(search_space="mdr")
```

You can also create custom pipeline structures by defining your own search space.

Sources: [Tutorial/1_Using_TPOT.ipynb:202-215](), [Tutorial/1_Using_TPOT.ipynb:223-245]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Tutorial/1_Using_TPOT.ipynb](Tutorial/1_Using_TPOT.ipynb)
- [Tutorial/2_Search_Spaces.ipynb](Tutorial/2_Search_Spaces.ipynb)
- [tpot/tests/test_estimators.py](tpot/tests/test_estimators.py)

</details>



This page provides a step-by-step guide for using TPOT (Tree-based Pipeline Optimization Tool) in typical machine learning workflows. It covers the essential tasks from creating a TPOT estimator to making predictions with the optimized pipeline. For specific information about classification tasks, see [Classification Tasks](#4.1), regression tasks, see [Regression Tasks](#4.2), and optimizing for multiple objectives, see [Multi-Objective Optimization](#4.3).

## Understanding TPOT Estimators

TPOT follows the scikit-learn API pattern, providing estimator classes that can be used similarly to any scikit-learn model. The main estimator classes are:

- `TPOTClassifier`: For classification tasks
- `TPOTRegressor`: For regression tasks
- `TPOTEstimator`: The base class that implements core functionality

```mermaid
graph TD
    User["User"] -->|"Uses"| TPOTInterface["TPOTClassifier/TPOTRegressor"]
    
    TPOTInterface -->|"Inherits from"| TPOTEstimator["TPOTEstimator"]
    
    TPOTEstimator -->|"Uses"| SearchSpace["search_space"]
    TPOTEstimator -->|"Uses"| Scorers["scorers (e.g., 'roc_auc_ovr')"] 
    TPOTEstimator -->|"Uses"| EvolAlgorithm["Genetic Algorithm"]
    TPOTEstimator -->|"Uses"| DaskParallel["Dask (n_jobs parameter)"]
    
    SearchSpace -->|"Options"| TemplateSpaces["Template Spaces:
    linear, linear-light,
    graph, graph-light, mdr"]
    
    TPOTEstimator -->|"After fit()"| FittedPipeline["fitted_pipeline_"]
    FittedPipeline -->|"Methods"| Predict["predict()/predict_proba()"]
```

Sources: [tpot/tests/test_estimators.py:61-73](), [Tutorial/1_Using_TPOT.ipynb:123-132]()

## Creating a TPOT Estimator

To get started with TPOT, you need to import the appropriate class and create an instance with the desired parameters:

```python
# Import TPOT
import tpot
from tpot import TPOTClassifier

# Create a classifier
classifier = TPOTClassifier(
    search_space="linear-light",  # Choose a pre-defined search space
    max_time_mins=60,             # Run for at most 60 minutes
    max_eval_time_mins=5,         # Spend no more than 5 min on any pipeline
    population_size=50,           # 50 individuals in the population
    generations=100,              # Run for up to 100 generations
    early_stop=10,                # Stop if no improvement for 10 generations
    cv=5,                         # 5-fold cross-validation
    n_jobs=4,                     # Use 4 parallel jobs
    verbose=2                     # Medium verbosity level
)
```

Sources: [Tutorial/1_Using_TPOT.ipynb:123-132](), [tpot/tests/test_estimators.py:48-73]()

### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `search_space` | Defines the pipeline structure and possible components. Can be a string ("linear", "graph", etc.) or a custom search space object. |
| `max_time_mins` | Maximum time (in minutes) TPOT will spend optimizing. Default: 60 |
| `population_size` | Number of individuals in each generation. Default: 100 |
| `generations` | Maximum number of generations to run. Default: None (unlimited) |
| `early_stop` | Number of generations with no improvement after which optimization will stop. Default: None |
| `cv` | Cross-validation strategy. Default: 5 |
| `n_jobs` | Number of parallel jobs to run. Default: 1 |
| `scorers` | Metrics used to evaluate pipelines. Can be a single string or list for multi-objective optimization. |
| `scorers_weights` | Weights for each scorer. Positive for maximization, negative for minimization. |

Sources: [Tutorial/1_Using_TPOT.ipynb:123-132](), [Tutorial/1_Using_TPOT.ipynb:332-338]()

## Training a TPOT Model

Training a TPOT model involves calling the `fit` method with your training data:

```python
# Prepare your data
import sklearn.datasets
import sklearn.model_selection

X, y = sklearn.datasets.load_breast_cancer(return_X_y=True)
X_train, X_test, y_train, y_test = sklearn.model_selection.train_test_split(
    X, y, train_size=0.75, test_size=0.25, random_state=42
)

# Train the TPOT classifier
classifier.fit(X_train, y_train)
```

During training, TPOT will use genetic programming to search for the optimal pipeline that maximizes the performance according to your specified metrics.

```mermaid
flowchart TD
    User["User"] -->|"fit(X_train, y_train)"| InitGP["Initialize Genetic Programming"]
    
    subgraph "Evolutionary Optimization Process"
        InitGP --> InitPop["Create Initial Population of Pipelines"]
        InitPop --> EvalPop["Evaluate Pipelines with CV"]
        EvalPop --> Selection["Selection Based on Fitness"]
        Selection --> Mutation["Mutation of Pipeline Structure/Parameters"]
        Mutation --> Crossover["Crossover Between Pipelines"]
        Crossover --> NextGen["Create Next Generation"]
        NextGen --> |"Repeat until termination"| EvalPop
    end
    
    subgraph "Termination Criteria"
        TC1["max_time_mins reached"]
        TC2["generations completed"]
        TC3["early_stop criteria met"]
    end
    
    EvalPop --> TC1
    EvalPop --> TC2
    EvalPop --> TC3
    
    TC1 --> BestPip["Store Best Pipeline"]
    TC2 --> BestPip
    TC3 --> BestPip
    
    BestPip --> |"fitted_pipeline_"| FinalModel["Final Optimized Model"]
```

Sources: [Tutorial/1_Using_TPOT.ipynb:126-131](), [Tutorial/1_Using_TPOT.ipynb:332-338]()

### What to Expect During Training

1. **Runtime**: TPOT is designed to run for a significant amount of time to thoroughly explore the pipeline space. For complex datasets, this may take hours or even days.

2. **Progress Output**: If `verbose` is set above 0, TPOT will display progress information, showing the current generation and the performance of the best pipeline found so far.

3. **Parallelization**: TPOT uses Dask for parallel processing, which can significantly speed up the optimization process when `n_jobs` is set appropriately.

4. **Early Stopping**: If performance doesn't improve for the number of generations specified by `early_stop`, TPOT will terminate the optimization process early.

Sources: [Tutorial/1_Using_TPOT.ipynb:7-24]()

## Built-in Search Spaces

TPOT provides several pre-defined search spaces that you can use through the `search_space` parameter:

| Search Space | Description |
|--------------|-------------|
| `"linear"` | A linear pipeline with the structure: "Selector → (Transformers + Passthrough) → (Classifiers/Regressors + Passthrough) → Final Classifier/Regressor" |
| `"linear-light"` | Simplified linear pipeline with reduced set of faster-running estimators |
| `"graph"` | A pipeline in the shape of a directed acyclic graph, returns a GraphPipeline |
| `"graph-light"` | Simplified graph search space with reduced set of faster-running estimators |
| `"mdr"` | Specialized for genome-wide association studies (GWAS) |

Sources: [Tutorial/1_Using_TPOT.ipynb:202-216]()

## After Training: Using the Optimized Pipeline

### Accessing the Best Pipeline

After training, the optimized pipeline is stored in the `fitted_pipeline_` attribute:

```python
# Get the best pipeline
best_pipeline = classifier.fitted_pipeline_
print(best_pipeline)
```

### Making Predictions

You can use the trained TPOT model to make predictions, just like any scikit-learn estimator:

```python
# Make predictions
y_pred = classifier.predict(X_test)

# For classification, get probability estimates
y_pred_proba = classifier.predict_proba(X_test)

# Evaluate the performance
from sklearn.metrics import accuracy_score
print(f"Accuracy: {accuracy_score(y_test, y_pred)}")
```

### Exporting the Pipeline

TPOT allows you to export the optimized pipeline to a Python file that you can use without TPOT:

```python
# Export the pipeline to a Python file
classifier.export('tpot_pipeline.py')
```

Sources: [Tutorial/1_Using_TPOT.ipynb:578-582]()

## Best Practices

### Running TPOT in a Script

When running TPOT from a script (not a notebook), protect your code with an `if __name__ == "__main__":` block due to how TPOT handles parallelization with Dask:

```python
# my_analysis.py
import tpot
import sklearn.datasets
import sklearn.model_selection

if __name__ == "__main__":
    X, y = sklearn.datasets.load_breast_cancer(return_X_y=True)
    X_train, X_test, y_train, y_test = sklearn.model_selection.train_test_split(X, y)
    
    classifier = tpot.TPOTClassifier(max_time_mins=120, n_jobs=4)
    classifier.fit(X_train, y_train)
    
    print(f"Score: {classifier.score(X_test, y_test)}")
    classifier.export('breast_cancer_pipeline.py')
```

Sources: [README.md:147-161]()

### Multi-Objective Optimization

To balance performance and model complexity, you can use multi-objective optimization:

```python
import tpot
from tpot import TPOTClassifier
import tpot.objectives

# Create a classifier with multiple objectives
classifier = TPOTClassifier(
    search_space="linear",
    scorers=['roc_auc_ovr', tpot.objectives.complexity_scorer],
    scorers_weights=[1.0, -1.0],  # Maximize performance, minimize complexity
    n_jobs=4
)
```

For a detailed explanation of multi-objective optimization, see the [Multi-Objective Optimization](#4.3) page.

Sources: [Tutorial/1_Using_TPOT.ipynb:138-168](), [Tutorial/1_Using_TPOT.ipynb:189-196]()

### Custom Objective Functions

Avoid using global variables with custom objective functions. Instead, use `functools.partial`:

```python
from functools import partial

def custom_scorer(est, X, y, param_a=10):
    # Your scoring logic here
    return score

if __name__ == "__main__":
    X, y = load_data()
    final_scorer = partial(custom_scorer, X=X, y=y, param_a=5)
    
    classifier = TPOTClassifier(
        scorers=[final_scorer],
        scorers_weights=[1.0]
    )
    classifier.fit(X, y)
```

Sources: [README.md:179-187]()

### Termination Criteria

TPOT provides three ways to control when optimization stops:

| Parameter | Description |
|-----------|-------------|
| `max_time_mins` | Stops after this many minutes (default: 60) |
| `early_stop` | Stops if no improvement for this many generations |
| `generations` | Stops after this many generations |

Sources: [Tutorial/1_Using_TPOT.ipynb:332-338]()

## What to Expect from TPOT

1. **AutoML Is Not Instantaneous**: TPOT needs significant time to find good pipelines. Running for just a few minutes may not yield optimal results.

2. **Search Takes Time**: With default settings (100 generations, 100 population size), TPOT evaluates 10,000 pipeline configurations, which can take hours to days for larger datasets.

3. **Different Solutions for the Same Dataset**: Due to its stochastic nature, different TPOT runs may produce different pipeline recommendations, especially with limited time or complex datasets.

4. **Interactive Process**: TPOT provides ideas on how to solve a machine learning problem by exploring pipeline configurations you might not have considered.

Sources: [Tutorial/1_Using_TPOT.ipynb:7-24]()

---

# Page: Classification Tasks

# Classification Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Tutorial/1_Using_TPOT.ipynb](Tutorial/1_Using_TPOT.ipynb)
- [Tutorial/2_Search_Spaces.ipynb](Tutorial/2_Search_Spaces.ipynb)
- [tpot/tests/test_estimators.py](tpot/tests/test_estimators.py)

</details>



This page provides a comprehensive guide on using TPOT for classification tasks. Classification is a supervised machine learning problem where the goal is to predict categorical class labels. TPOT automates the process of building and optimizing machine learning pipelines for classification problems by using genetic programming techniques.

For regression tasks (predicting continuous values), see [Regression Tasks](#4.2).

## Overview of Classification in TPOT

TPOT provides the `TPOTClassifier` class which is specifically designed for classification problems. When using TPOT for classification, the system will automatically optimize a pipeline that can include:

- Feature selectors
- Preprocessors and transformers
- Classification algorithms
- Hyperparameter optimization

```mermaid
flowchart TD
    User["User"] -->|"Data + Parameters"| TPOTClassifier
    
    subgraph "TPOT Classification Workflow"
        TPOTClassifier -->|"Inherits from"| TPOTEstimator["TPOTEstimator"]
        TPOTEstimator -->|"Uses"| GenAlg["Genetic Algorithm"]
        GenAlg -->|"Evolves"| ClassPipelines["Classification Pipelines"]
        ClassPipelines -->|"Composed of"| Steps["Pipeline Steps"]
        
        Steps -->|"May include"| FeatureSelectors["Feature Selectors"]
        Steps -->|"May include"| Transformers["Transformers"]
        Steps -->|"May include"| InnerClassifiers["Inner Classifiers"]
        Steps -->|"Must include"| FinalClassifier["Final Classifier"]
        
        TPOTClassifier -->|"Returns"| BestPipeline["Best Pipeline"]
        BestPipeline -->|"Used for"| Prediction["Prediction"]
    end
    
    Prediction -->|"Returns"| ClassLabels["Class Labels"]
```

Sources: [Tutorial/1_Using_TPOT.ipynb:53-55](), [Tutorial/1_Using_TPOT.ipynb:69-71]()

## Getting Started with TPOTClassifier

### Installation and Import

Before using TPOTClassifier, ensure TPOT is installed and import the necessary modules:

```python
import tpot
from tpot import TPOTClassifier
```

Sources: [Tutorial/1_Using_TPOT.ipynb:53-54]()

### Creating a TPOTClassifier Instance

To create a basic TPOTClassifier:

```python
classification_optimizer = TPOTClassifier()
```

This creates a classifier with default parameters. For more control, you can specify arguments:

```python
classifier = TPOTClassifier(
    search_space="linear",        # Type of pipeline to optimize
    max_time_mins=60,             # Maximum time for optimization
    population_size=100,          # Population size for genetic algorithm
    generations=100,              # Number of generations to evolve
    cv=5,                         # Cross-validation strategy
    scoring='accuracy',           # Metric to optimize
    early_stop=10,                # Stop if no improvement after n generations
    n_jobs=-1,                    # Use all available CPU cores
    verbose=2                     # Verbosity level
)
```

Sources: [Tutorial/1_Using_TPOT.ipynb:69-71](), [Tutorial/1_Using_TPOT.ipynb:123-124]()

## Classification Workflow

The typical workflow for classification tasks using TPOT consists of the following steps:

```mermaid
sequenceDiagram
    participant User
    participant Data as "Data Preparation"
    participant TPOT as "TPOTClassifier"
    participant Pipeline as "Optimized Pipeline"
    participant Evaluate as "Evaluation"
    
    User->>Data: Prepare and split dataset
    Note over Data: Train/test split
    Data->>TPOT: X_train, y_train
    Note over TPOT: Initialize with parameters
    TPOT->>TPOT: fit(X_train, y_train)
    Note over TPOT: Evolve pipelines<br>using genetic algorithm
    TPOT->>Pipeline: Export best pipeline
    Pipeline->>User: fitted_pipeline_
    User->>Pipeline: predict(X_test)
    Pipeline->>Evaluate: y_pred
    User->>Evaluate: Evaluate using metrics
    Evaluate->>User: Classification metrics<br>(accuracy, f1, etc.)
```

Sources: [Tutorial/1_Using_TPOT.ipynb:125-131]()

### Example Classification Task

Here's a complete example using the breast cancer dataset:

```python
import sklearn
import sklearn.datasets
import sklearn.metrics
from tpot import TPOTClassifier
from sklearn.model_selection import train_test_split

# Load dataset
X, y = sklearn.datasets.load_breast_cancer(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(X, y, train_size=0.75, test_size=0.25, random_state=42)

# Create and configure TPOTClassifier
classifier = TPOTClassifier(
    search_space="linear",
    max_time_mins=60,
    n_jobs=-1,
    cv=5,
    verbosity=2
)

# Train the classifier
classifier.fit(X_train, y_train)

# Make predictions
y_pred = classifier.predict(X_test)
y_pred_proba = classifier.predict_proba(X_test)

# Evaluate performance
accuracy = sklearn.metrics.accuracy_score(y_test, y_pred)
auroc = sklearn.metrics.roc_auc_score(y_test, y_pred_proba[:, 1])
print(f"Accuracy: {accuracy}")
print(f"AUROC: {auroc}")
```

Sources: [Tutorial/1_Using_TPOT.ipynb:125-131]()

## Classification-Specific Features

### Classification Search Spaces

TPOT provides several built-in search space configurations optimized for classification tasks:

| Search Space | Description |
|--------------|-------------|
| `"linear"` | A linear pipeline with the structure: Selector → (Transformers+Passthrough) → (Classifiers+Passthrough) → Final Classifier |
| `"linear-light"` | Similar to "linear" but with a reduced set of faster-running estimators |
| `"graph"` | Optimizes a pipeline in the shape of a directed acyclic graph |
| `"graph-light"` | Similar to "graph" but with a reduced set of faster-running estimators |

These search spaces can be specified when initializing TPOTClassifier:

```python
classifier = TPOTClassifier(search_space="linear")
```

Sources: [Tutorial/1_Using_TPOT.ipynb:202-215]()

### Classification Metrics

TPOT supports various classification metrics for optimization:

| Metric | Description | Usage |
|--------|-------------|-------|
| `'accuracy'` | Proportion of correct predictions | `scoring='accuracy'` |
| `'balanced_accuracy'` | Balanced accuracy for imbalanced datasets | `scoring='balanced_accuracy'` |
| `'roc_auc'` | Area under ROC curve | `scoring='roc_auc'` |
| `'roc_auc_ovr'` | ROC AUC for multi-class (one-vs-rest) | `scoring='roc_auc_ovr'` |
| `'f1'` | F1 score | `scoring='f1'` |
| `'precision'` | Precision score | `scoring='precision'` |
| `'recall'` | Recall score | `scoring='recall'` |

You can use any sklearn-compatible scoring function:

```python
classifier = TPOTClassifier(
    scorers=['roc_auc_ovr', tpot.objectives.complexity_scorer],
    scorers_weights=[1, -1]
)
```

Sources: [Tutorial/1_Using_TPOT.ipynb:138-146]()

## Multi-Objective Optimization for Classification

For classification tasks, you often want to balance multiple objectives:

1. **Primary objective**: Classification performance (accuracy, AUC, etc.)
2. **Secondary objectives**: Model complexity, training time, etc.

TPOT allows you to specify multiple scorers and objective functions with associated weights:

```python
classifier = TPOTClassifier(
    scorers=['roc_auc_ovr', tpot.objectives.complexity_scorer],
    scorers_weights=[1.0, -1.0],
    other_objective_functions=[tpot.objectives.number_of_nodes_objective],
    other_objective_functions_weights=[-1.0]
)
```

This configuration will:
- Maximize ROC AUC (weight +1.0)
- Minimize model complexity (weight -1.0)
- Minimize the number of nodes in the pipeline (weight -1.0)

```mermaid
graph TD
    subgraph "Multi-Objective Classification Optimization"
        Perf["Classification Performance<br>Metrics"]
        Comp["Model Complexity<br>Metrics"]
        
        Perf -->|"Maximized via<br>positive weights"| Fitness["Fitness Function"]
        Comp -->|"Minimized via<br>negative weights"| Fitness
        
        Fitness -->|"Used by"| Selection["Selection Operator"]
        Selection -->|"Selects"| Solutions["Pareto Optimal<br>Solutions"]
        
        Solutions -->|"Range from"| Simple["Simple Models<br>Lower Performance"]
        Solutions -->|"Range to"| Complex["Complex Models<br>Higher Performance"]
    end
```

Sources: [Tutorial/1_Using_TPOT.ipynb:138-169](), [Tutorial/1_Using_TPOT.ipynb:189-196]()

## Accessing and Using the Optimized Pipeline

After fitting TPOTClassifier, you can access the best pipeline found:

```python
# The best pipeline is available as fitted_pipeline_
best_pipeline = classifier.fitted_pipeline_

# You can make predictions with the best pipeline
predictions = best_pipeline.predict(X_test)

# You can export the pipeline to a Python file
classifier.export('tpot_breast_cancer_pipeline.py')
```

This exported Python file contains the exact scikit-learn code necessary to reproduce the pipeline.

Sources: [Tutorial/1_Using_TPOT.ipynb:578-581]()

## Best Practices for Classification

### Tips for Effective Classification

1. **Runtime Configuration**: For complex classification problems, allow TPOT to run for an extended period:
   ```python
   classifier = TPOTClassifier(max_time_mins=120)  # Run for 2 hours
   ```

2. **Early Stopping**: For faster results, enable early stopping:
   ```python
   classifier = TPOTClassifier(early_stop=10)  # Stop if no improvement after 10 generations
   ```

3. **Parallelization**: To speed up optimization, use multiple CPU cores:
   ```python
   classifier = TPOTClassifier(n_jobs=-1)  # Use all available cores
   ```

4. **Model Complexity**: To balance performance and interpretability, use complexity metrics:
   ```python
   classifier = TPOTClassifier(
       scorers=['accuracy', tpot.objectives.complexity_scorer],
       scorers_weights=[1.0, -0.5]
   )
   ```

5. **For script-based usage**: Always protect your code with `if __name__ == "__main__"` due to TPOT's parallelization:
   ```python
   if __name__ == "__main__":
       classifier = TPOTClassifier()
       classifier.fit(X_train, y_train)
   ```

Sources: [Tutorial/1_Using_TPOT.ipynb:146-169](), [Tutorial/1_Using_TPOT.ipynb:334-339](), [Tutorial/1_Using_TPOT.ipynb:345-348]()

### Imbalanced Classification Tasks

For imbalanced classification problems, consider:

1. Using balanced accuracy or F1 score as your metric:
   ```python
   classifier = TPOTClassifier(scoring='balanced_accuracy')
   ```

2. Preprocessing your data with class weight adjustments or resampling
3. Using search spaces that include algorithms that handle imbalanced data well

Sources: [Tutorial/1_Using_TPOT.ipynb:170-183]()

## Classification vs. Regression in TPOT

TPOT handles classification and regression tasks through dedicated classes with task-specific configurations:

| Aspect | TPOTClassifier | TPOTRegressor |
|--------|---------------|--------------|
| Task | Predicts categorical classes | Predicts continuous values |
| Default metrics | Accuracy, ROC AUC | Mean squared error, R² |
| Example estimators | RandomForestClassifier, LogisticRegression | RandomForestRegressor, LinearRegression |
| Import | `from tpot import TPOTClassifier` | `from tpot import TPOTRegressor` |

```mermaid
graph TD
    subgraph "TPOT Estimator Hierarchy"
        TPOTEstimator["TPOTEstimator<br>Base class"]
        TPOTClassifier["TPOTClassifier<br>Classification"]
        TPOTRegressor["TPOTRegressor<br>Regression"]
        
        TPOTEstimator -->|"Specialized for<br>classification"| TPOTClassifier
        TPOTEstimator -->|"Specialized for<br>regression"| TPOTRegressor
        
        TPOTClassifier -->|"Uses"| ClassConfig["Classification<br>Configuration"]
        TPOTRegressor -->|"Uses"| RegConfig["Regression<br>Configuration"]
        
        ClassConfig -->|"Includes"| ClassEstimators["Classification<br>Estimators"]
        RegConfig -->|"Includes"| RegEstimators["Regression<br>Estimators"]
        
        ClassEstimators -->|"Examples"| RFC["RandomForestClassifier"]
        ClassEstimators -->|"Examples"| LR["LogisticRegression"] 
        ClassEstimators -->|"Examples"| SVC["SVC"]
        
        RegEstimators -->|"Examples"| RFR["RandomForestRegressor"]
        RegEstimators -->|"Examples"| LinReg["LinearRegression"]
        RegEstimators -->|"Examples"| SVR["SVR"]
    end
```

Sources: [Tutorial/1_Using_TPOT.ipynb:77-88](), [tpot/tests/test_estimators.py:76-77](), [tpot/tests/test_estimators.py:80-81]()

## Conclusion

TPOT's TPOTClassifier provides a powerful and flexible tool for automating machine learning pipeline optimization for classification tasks. By leveraging genetic programming techniques, TPOTClassifier can discover complex pipelines that often outperform manually designed models, while requiring minimal user intervention.

Remember that while TPOT is powerful, it requires computational resources and time to find optimal solutions. For quick experiments, consider using the "light" versions of search spaces or limiting the maximum optimization time.

---

# Page: Regression Tasks

# Regression Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Tutorial/1_Using_TPOT.ipynb](Tutorial/1_Using_TPOT.ipynb)
- [Tutorial/2_Search_Spaces.ipynb](Tutorial/2_Search_Spaces.ipynb)
- [tpot/tests/test_estimators.py](tpot/tests/test_estimators.py)

</details>



This page provides detailed instructions for using TPOT to optimize machine learning pipelines for regression problems. For information about classification tasks, see [Classification Tasks](#4.1).

## Introduction to Regression in TPOT

TPOT provides specialized support for regression tasks through the `TPOTRegressor` class, which inherits from the core `TPOTEstimator` while focusing specifically on regression problems. The `TPOTRegressor` class automates the process of building and optimizing machine learning pipelines for predicting continuous target variables.

```mermaid
graph TD
    subgraph "TPOT Regression System"
        TPOTEstimator["TPOTEstimator (Base Class)"]
        TPOTRegressor["TPOTRegressor"]
        SearchSpace["Regression Search Space"]
        Objectives["Regression Objectives"]
        Pipeline["Optimized Regression Pipeline"]
        
        TPOTEstimator --> |"Inherits from"| TPOTRegressor
        TPOTRegressor --> |"Uses"| SearchSpace
        TPOTRegressor --> |"Optimizes with"| Objectives
        TPOTRegressor --> |"Produces"| Pipeline
        
        SearchSpace --> |"Contains"| RegressorNodes["Regressor Nodes (SVR, RandomForest, etc.)"]
        SearchSpace --> |"Contains"| TransformerNodes["Transformer Nodes (PCA, Scaling, etc.)"]
        SearchSpace --> |"Contains"| SelectorNodes["Selector Nodes (Feature Selection)"]
        
        Objectives --> |"Includes"| MSE["Mean Squared Error"]
        Objectives --> |"Includes"| MAE["Mean Absolute Error"]
        Objectives --> |"Includes"| R2["R² Score"]
        Objectives --> |"Can include"| ComplexityObj["Complexity Objectives"]
    end
```

Sources: [Tutorial/1_Using_TPOT.ipynb:82-88](). [tpot/tests/test_estimators.py:80-81]()

## Basic Usage

Using `TPOTRegressor` follows the same pattern as other scikit-learn estimators, with `fit()`, `predict()`, and other standard methods.

### Setting Up and Training a TPOTRegressor

```python
from tpot import TPOTRegressor
import numpy as np
from sklearn.datasets import load_boston
from sklearn.model_selection import train_test_split

# Load dataset
X, y = load_boston(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Initialize and train TPOTRegressor
regressor = TPOTRegressor(
    generations=10,              # Number of iterations to run
    population_size=50,          # Number of individuals in each generation
    cv=5,                        # Cross-validation strategy
    scorers='neg_mean_squared_error',  # Metric to optimize
    scorers_weights=[1.0],       # Weight for the metric
    verbosity=2,                 # Logging level
    random_state=42,             # For reproducibility
    n_jobs=-1                    # Use all available cores
)

regressor.fit(X_train, y_train)
```

Sources: [Tutorial/1_Using_TPOT.ipynb:85-88](). [tpot/tests/test_estimators.py:135-141]()

### Making Predictions

After fitting, you can use the trained model to make predictions on new data:

```python
# Generate predictions
y_pred = regressor.predict(X_test)

# Evaluate the model
from sklearn.metrics import mean_squared_error, r2_score
print(f"MSE: {mean_squared_error(y_test, y_pred)}")
print(f"R²: {r2_score(y_test, y_pred)}")
```

Sources: [Tutorial/1_Using_TPOT.ipynb:128-131](). [tpot/tests/test_estimators.py:89-94]()

## Regression Search Spaces

TPOT provides several built-in search spaces for regression tasks, which define the possible pipeline configurations that TPOT will explore during optimization.

```mermaid
graph TD
    subgraph "Regression Search Space Types"
        LinearRegression["Linear Regression Search Space"]
        GraphRegression["Graph Regression Search Space"]
        LightRegression["Light Regression Search Space"]
        CustomRegression["Custom Regression Search Space"]
    end
    
    subgraph "Pipeline Components"
        FeatureSelectors["Feature Selectors"]
        Transformers["Transformers"]
        Regressors["Regressors"]
    end
    
    subgraph "Common Regressors"
        LinearR["LinearRegression"]
        SVR["SVR"]
        RandomForestR["RandomForestRegressor"]
        XGBoostR["XGBRegressor"]
        ElasticNetR["ElasticNet"]
        MLPR["MLPRegressor"]
        GradientBoostingR["GradientBoostingRegressor"]
    end
    
    LinearRegression --> FeatureSelectors
    LinearRegression --> Transformers
    LinearRegression --> Regressors
    
    GraphRegression --> FeatureSelectors
    GraphRegression --> Transformers
    GraphRegression --> Regressors
    
    LightRegression --> FeatureSelectors
    LightRegression --> Transformers
    LightRegression --> |"Limited set"| Regressors
    
    Regressors --> LinearR
    Regressors --> SVR
    Regressors --> RandomForestR
    Regressors --> XGBoostR
    Regressors --> ElasticNetR
    Regressors --> MLPR
    Regressors --> GradientBoostingR
```

Sources: [Tutorial/1_Using_TPOT.ipynb:201-215](). [Tutorial/2_Search_Spaces.ipynb:8-17]()

### Built-in Search Spaces

You can specify which search space to use when initializing the `TPOTRegressor`:

```python
# Using the linear search space
regressor = TPOTRegressor(search_space="linear", max_time_mins=60)

# Using the lighter, faster search space
regressor = TPOTRegressor(search_space="linear-light", max_time_mins=30)

# Using the graph-based search space for more complex pipelines
regressor = TPOTRegressor(search_space="graph", max_time_mins=120)
```

Sources: [Tutorial/1_Using_TPOT.ipynb:201-215]()

### Custom Search Spaces

You can also define custom search spaces for more specific regression needs:

```python
from tpot.search_spaces.pipelines import SequentialPipeline
from tpot.config import get_search_space

# Create a custom search space with selectors, transformers, and regressors
custom_search_space = SequentialPipeline([
    get_search_space("selectors"),
    get_search_space("all_transformers"),
    get_search_space("regressors"),
])

# Use the custom search space
regressor = TPOTRegressor(
    search_space=custom_search_space,
    max_time_mins=60
)
```

Sources: [Tutorial/2_Search_Spaces.ipynb:972-1003]()

## Regression Metrics and Objectives

When working with regression tasks, it's important to choose appropriate metrics to evaluate model performance. TPOT supports various regression metrics out of the box.

### Common Regression Metrics

The most commonly used regression metrics in TPOT include:

| Metric | Description | Optimization Direction |
|--------|-------------|------------------------|
| `neg_mean_squared_error` | Negative mean squared error | Maximize (less error) |
| `neg_mean_absolute_error` | Negative mean absolute error | Maximize (less error) |
| `r2` | R-squared (coefficient of determination) | Maximize |
| `neg_root_mean_squared_error` | Negative root mean squared error | Maximize (less error) |
| `neg_median_absolute_error` | Negative median absolute error | Maximize (less error) |

You can specify which metric to optimize for when initializing `TPOTRegressor`:

```python
# Optimize for R-squared
regressor = TPOTRegressor(scorers='r2', scorers_weights=[1.0])

# Optimize for mean absolute error
regressor = TPOTRegressor(scorers='neg_mean_absolute_error', scorers_weights=[1.0])
```

Sources: [Tutorial/1_Using_TPOT.ipynb:138-149](). [tpot/tests/test_estimators.py:136-137]()

### Multi-Objective Optimization

TPOT allows you to optimize for multiple objectives simultaneously, which can be particularly useful for regression tasks where you might want to balance performance against model complexity or other factors.

```python
import tpot

# Optimize for both MSE and model complexity
regressor = TPOTRegressor(
    scorers=['neg_mean_squared_error', tpot.objectives.complexity_scorer],
    scorers_weights=[1.0, -1.0],  # Maximize MSE (negative), minimize complexity
    max_time_mins=60
)
```

Sources: [Tutorial/1_Using_TPOT.ipynb:138-167]()

## Example Regression Pipeline

Below is a typical optimized regression pipeline produced by TPOT:

```mermaid
graph LR
    Data[("Input Data (X)")] --> FeatureSelect["SelectPercentile"]
    FeatureSelect --> Scaler["StandardScaler"]
    Scaler --> Transformer["PCA"]
    Transformer --> Regressor["RandomForestRegressor"]
    Regressor --> Prediction[("Predictions (y)")]
```

This pipeline first selects the most important features using `SelectPercentile`, scales the data with `StandardScaler`, reduces dimensionality with `PCA`, and finally uses a `RandomForestRegressor` to make predictions.

Sources: [Tutorial/1_Using_TPOT.ipynb:576-590]()

## Extracting and Reusing the Optimized Pipeline

Once TPOT has found an optimal pipeline, you can access and reuse it:

```python
# Access the fitted pipeline
best_pipeline = regressor.fitted_pipeline_

# Use the pipeline directly
predictions = best_pipeline.predict(X_test)

# Export the pipeline to a Python file
regressor.export('tpot_regression_pipeline.py')
```

The exported pipeline is a standard scikit-learn Pipeline object that can be used independently of TPOT, making it easy to integrate into existing workflows or production systems.

Sources: [Tutorial/1_Using_TPOT.ipynb:578-580]()

## Terminating Optimization

TPOT provides several ways to control when the optimization process stops:

1. **Time limit**: Set a maximum time (in minutes) with `max_time_mins`
2. **Early stopping**: Stop if no improvement is seen after a number of generations with `early_stop`
3. **Generation limit**: Run for a fixed number of generations with `generations`

```python
# Run for a maximum of 60 minutes
regressor = TPOTRegressor(max_time_mins=60)

# Stop if no improvement after 5 generations
regressor = TPOTRegressor(early_stop=5)

# Run for exactly 10 generations
regressor = TPOTRegressor(generations=10)

# Combine multiple conditions (stops when any is met)
regressor = TPOTRegressor(max_time_mins=60, early_stop=5, generations=10)
```

Sources: [Tutorial/1_Using_TPOT.ipynb:328-339]()

## Best Practices for Regression Tasks

### Data Preprocessing

TPOT can handle data preprocessing automatically, but you may want to:

- Scale your target variable if it has a wide range
- Check for and handle outliers in your dataset
- Ensure your features are on similar scales (TPOT can select scaling operators, but preprocessing beforehand can help)

### Hyperparameter Optimization

When working with regression tasks:

```python
# For quick exploration
regressor = TPOTRegressor(
    search_space="linear-light",
    population_size=20,
    generations=5,
    max_time_mins=30
)

# For thorough optimization
regressor = TPOTRegressor(
    search_space="graph",
    population_size=100,
    generations=100,
    max_time_mins=1440,  # 24 hours
    early_stop=10
)
```

### Parallel Processing

For faster optimization, especially with large datasets:

```python
# Use all available CPU cores
regressor = TPOTRegressor(n_jobs=-1)

# Specify exact number of cores to use
regressor = TPOTRegressor(n_jobs=4)

# For distributed computation
from dask.distributed import Client
client = Client(...)  # Set up your Dask client
regressor = TPOTRegressor(n_jobs=-1)  # Will use Dask client
```

Sources: [Tutorial/1_Using_TPOT.ipynb:345-348](). [README.md:147-161]()

## Comparison with TPOTClassifier

While `TPOTRegressor` and `TPOTClassifier` share much of the same functionality, there are key differences:

| Feature | TPOTRegressor | TPOTClassifier |
|---------|--------------|----------------|
| Target variable | Continuous | Categorical |
| Default metrics | neg_mean_squared_error | accuracy |
| Estimators | Regression models (LinearRegression, SVR, etc.) | Classification models (LogisticRegression, SVC, etc.) |
| Predict method | Returns continuous values | Returns class labels |
| Probability | Not applicable | Can return class probabilities with predict_proba() |

Sources: [Tutorial/1_Using_TPOT.ipynb:76-88](). [tpot/tests/test_estimators.py:76-81]()

## Conclusion

TPOT's regression capabilities enable automated optimization of machine learning pipelines for predicting continuous variables. By using genetic programming to explore the space of possible pipelines, TPOT can often find solutions that outperform manually designed pipelines while saving significant time and effort.

Remember that TPOT is meant to be an assistant that gives you ideas on how to solve regression problems by exploring pipeline configurations you might not have considered, leaving the fine-tuning to more constrained parameter tuning techniques if needed.

---

# Page: Multi-Objective Optimization

# Multi-Objective Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tutorial/1_Using_TPOT.ipynb](Tutorial/1_Using_TPOT.ipynb)
- [Tutorial/2_Search_Spaces.ipynb](Tutorial/2_Search_Spaces.ipynb)
- [Tutorial/4_Genetic_Feature_Selection.ipynb](Tutorial/4_Genetic_Feature_Selection.ipynb)
- [Tutorial/5_GraphPipeline.ipynb](Tutorial/5_GraphPipeline.ipynb)
- [Tutorial/6_Symbolic_Regression_and_Classification.ipynb](Tutorial/6_Symbolic_Regression_and_Classification.ipynb)
- [Tutorial/8_SH_and_cv_early_pruning.ipynb](Tutorial/8_SH_and_cv_early_pruning.ipynb)
- [Tutorial/9_Genetic_Algorithm_Overview.ipynb](Tutorial/9_Genetic_Algorithm_Overview.ipynb)
- [Tutorial/amltk_search_space_parser_example.ipynb](Tutorial/amltk_search_space_parser_example.ipynb)

</details>



This page covers the multi-objective optimization capabilities in TPOT, which allow users to optimize pipelines for multiple competing objectives simultaneously. While TPOT's primary goal is to find pipelines that maximize predictive performance, it also supports optimizing for additional objectives like model complexity, pipeline structure, or custom metrics.

## Overview of Multi-Objective Optimization

Multi-objective optimization enables the discovery of machine learning pipelines that balance multiple criteria rather than focusing on a single metric. This approach is particularly valuable when trade-offs exist between objectives, such as model performance versus interpretability.

```mermaid
graph TD
    A["Multi-Objective Optimization"] --> B["Primary Objective"]
    A --> C["Secondary Objectives"]
    
    B --> D["Performance Metrics"]
    D --> D1["Accuracy/ROC-AUC"]
    D --> D2["F1 Score"]
    D --> D3["Custom Metrics"]
    
    C --> E["Model Complexity"]
    E --> E1["Number of Parameters"]
    E --> E2["Pipeline Depth"]
    
    C --> F["Structure Metrics"]
    F --> F1["Number of Nodes"]
    F --> F2["Number of Leaves"]
    F --> F3["Path Length"]
```

Sources: [Tutorial/1_Using_TPOT.ipynb:137-169]()

## Specifying Multiple Objectives

TPOT provides two distinct mechanisms for defining optimization objectives:

1. **Scorers**: Functions that evaluate fitted models on test data
2. **Other Objective Functions**: Functions that evaluate pipeline properties

### Scorers

Scorers are functions with the signature `(estimator, X_test, y_test)` that evaluate a fitted model on test data. These are used during cross-validation to assess model performance.

```python
# Example of using multiple scorers
tpot_classifier = TPOTClassifier(
    scorers=['roc_auc_ovr', tpot.objectives.complexity_scorer],
    scorers_weights=[1, -1],
    generations=100,
    population_size=100,
    cv=5
)
```

Scorers can be specified as:
- String identifiers for sklearn metrics (e.g., 'roc_auc_ovr')
- Custom scoring functions created with `sklearn.metrics.make_scorer`
- Built-in TPOT objective functions

### Other Objective Functions

Other objective functions have the signature `(estimator)` and evaluate unfitted estimator properties. These are called once outside of cross-validation.

```python
# Example with scorer and secondary objective function
tpot_classifier = TPOTClassifier(
    scorers=['roc_auc_ovr'],
    scorers_weights=[1],
    other_objective_functions=[tpot.objectives.number_of_leaves_objective],
    other_objective_functions_weights=[-1]
)
```

```mermaid
flowchart TD
    A["TPOT Optimization"] --> B["Evaluate Scorers"]
    A --> C["Evaluate Other Objective Functions"]
    
    B --> D["Cross-Validation"]
    D --> D1["Fit on Training Fold"]
    D1 --> D2["Evaluate on Test Fold"]
    D2 --> D3["Repeat for All Folds"]
    D3 --> D4["Average Results"]
    
    C --> E["Calculate Pipeline Properties"]
    E --> E1["Model Complexity"]
    E --> E2["Structural Properties"]
    
    D4 --> F["Combine Objectives"]
    E2 --> F
    F --> G["Selection for Next Generation"]
```

Sources: [Tutorial/1_Using_TPOT.ipynb:137-169](), [Tutorial/1_Using_TPOT.ipynb:177-196]()

## Weighting Objectives

Each objective must have a corresponding weight that determines:
- Whether to maximize (positive weight) or minimize (negative weight) that objective
- The relative importance of each objective

By default, TPOT maximizes objectives, but using negative weights converts them to minimization problems.

| Weight Sign | Optimization Direction |
|-------------|------------------------|
| Positive    | Maximize the objective |
| Negative    | Minimize the objective |
| Zero        | Ignore the objective   |

For most selection methods, only the sign matters, not the magnitude. However, for custom selection functions, the scale may influence the optimization.

Sources: [Tutorial/1_Using_TPOT.ipynb:147-148]()

## Built-in Objective Functions

TPOT provides several built-in objective functions for common optimization scenarios:

### Scorers

| Function | Description |
|----------|-------------|
| `tpot.objectives.complexity_scorer` | Estimates the number of learned parameters across all classifiers and regressors in the pipeline. Transformers add 1 point and selectors add 0 points. |

### Other Objective Functions

| Function | Description |
|----------|-------------|
| `tpot.objectives.average_path_length` | Computes the average shortest path from all nodes to the root/final estimator (only supported for GraphPipeline) |
| `tpot.objectives.number_of_leaves_objective` | Calculates the number of leaves (input nodes) in a GraphPipeline |
| `tpot.objectives.number_of_nodes_objective` | Calculates the number of nodes in a pipeline |

Sources: [Tutorial/1_Using_TPOT.ipynb:171-182]()

## Model Complexity Optimization

One common use case for multi-objective optimization is balancing model performance with complexity. More complex models may achieve higher performance but at the cost of interpretability and potentially overfitting.

### Benefits of Optimizing for Complexity

1. **Increased Interpretability**: Simpler models are generally easier to understand and explain
2. **Reduced Overfitting**: Less complex models often generalize better to new data
3. **Computational Efficiency**: Simpler models may be faster to train and deploy
4. **Model Selection Options**: After optimization, users can select from a range of models on the performance-complexity spectrum

```mermaid
graph LR
    A["Optimization Process"] --> B["Pareto Front"]
    B --> C["Performance-Complexity Trade-off"]
    
    C --> D["High Performance,\nHigh Complexity Models"]
    C --> E["Medium Performance,\nMedium Complexity Models"]
    C --> F["Lower Performance,\nLow Complexity Models"]
    
    D --> G["Example: XGBoost"]
    E --> H["Example: Random Forest"]
    F --> I["Example: Logistic Regression"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
```

### Complexity Measurement Options

TPOT offers two main approaches to measuring model complexity:

1. **`number_of_nodes_objective`**: Simply counts the number of steps in a pipeline. This is straightforward but doesn't differentiate between the inherent complexity of different models.

2. **`complexity_scorer`**: Estimates the number of learned parameters in classifiers and regressors. This better captures the true complexity differences between models (e.g., recognizing that XGBoost is more complex than Logistic Regression).

Sources: [Tutorial/1_Using_TPOT.ipynb:191-196]()

## Implementation Example

Here's a complete example of setting up TPOT with multi-objective optimization:

```python
import tpot
from tpot.search_spaces.pipelines import SequentialPipeline
from tpot.config import get_search_space

# Define a search space
stc_search_space = SequentialPipeline([
    get_search_space("selectors"),
    get_search_space("all_transformers"),
    get_search_space("classifiers"),
])

# Create a TPOT estimator with multiple objectives
est = tpot.TPOTEstimator(
    search_space = stc_search_space,
    scorers=["roc_auc_ovr", tpot.objectives.complexity_scorer],  # Performance and complexity
    scorers_weights=[1.0, -1.0],  # Maximize performance, minimize complexity
    classification = True,
    cv = 5,
    max_eval_time_mins = 10,
    early_stop = 2,
    verbose = 2,
    n_jobs=4,
)

# Fit the model
est.fit(X_train, y_train)

# Examine results
est.results_  # Contains scores for both objectives
```

This example optimizes for both ROC-AUC (maximized) and model complexity (minimized).

Sources: [Tutorial/1_Using_TPOT.ipynb:223-246](), [Tutorial/1_Using_TPOT.ipynb:254-270]()

## Using Multiple Return Values

Both scorers and other objective functions can return multiple values. In this case, the weights arrays must match the number of returned values:

```python
# Example with a custom objective function returning multiple values
def my_custom_objective(estimator):
    return [metric1, metric2, metric3]  # Returns three metrics

tpot_classifier = TPOTClassifier(
    other_objective_functions=[my_custom_objective],
    other_objective_functions_weights=[1, -1, 0],  # Match the number of returned values
    objective_function_names=["Metric1Name", "Metric2Name", "Metric3Name"]
)
```

The `objective_function_names` parameter can be used to assign custom names to the values returned by objective functions, which is particularly useful for multi-value functions.

Sources: [Tutorial/1_Using_TPOT.ipynb:163-165]()

## Pareto Front Optimization

When using multiple objectives, TPOT attempts to find the Pareto front of non-dominated solutions - pipelines where no other pipeline is better across all objectives. This gives users a range of options representing different trade-offs between objectives.

```mermaid
graph TD
    subgraph "Optimization Process"
        A["Generate Initial Population"] --> B["Evaluate Multiple Objectives"]
        B --> C["Identify Pareto Front"]
        C --> D["Selection Based on Non-dominance"]
        D --> E["Genetic Operations\n(Mutation, Crossover)"]
        E --> F["New Generation"]
        F --> B
    end
    
    subgraph "Final Result"
        G["Pareto Front of Solutions"]
        G --> H["High Performance,\nHigh Complexity"]
        G --> I["Balanced Performance\nand Complexity"]
        G --> J["Low Complexity,\nLower Performance"]
    end
    
    C --> G
```

After optimization, the user can choose from the Pareto front based on their specific requirements and priorities.

Sources: [Tutorial/1_Using_TPOT.ipynb:191-196](), [Tutorial/1_Using_TPOT.ipynb:137-169]()

## Conclusion

Multi-objective optimization provides a powerful way to discover machine learning pipelines that balance performance with other important factors like complexity, interpretability, or custom business metrics. TPOT's flexible framework allows users to define their own optimization criteria and find solutions that represent the best trade-offs for their specific needs.

By leveraging this capability, users can avoid the common pitfall of overemphasizing predictive performance at the expense of other important considerations, ultimately leading to more practical and well-rounded machine learning solutions.

---

# Page: Advanced Features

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

# Page: Feature Selection

# Feature Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tutorial/4_Genetic_Feature_Selection.ipynb](Tutorial/4_Genetic_Feature_Selection.ipynb)
- [Tutorial/5_GraphPipeline.ipynb](Tutorial/5_GraphPipeline.ipynb)
- [Tutorial/6_Symbolic_Regression_and_Classification.ipynb](Tutorial/6_Symbolic_Regression_and_Classification.ipynb)
- [Tutorial/8_SH_and_cv_early_pruning.ipynb](Tutorial/8_SH_and_cv_early_pruning.ipynb)
- [Tutorial/9_Genetic_Algorithm_Overview.ipynb](Tutorial/9_Genetic_Algorithm_Overview.ipynb)
- [Tutorial/amltk_search_space_parser_example.ipynb](Tutorial/amltk_search_space_parser_example.ipynb)
- [Tutorial/simple_fss.csv](Tutorial/simple_fss.csv)

</details>



Feature selection is a critical aspect of machine learning that involves identifying and selecting the most relevant features from a dataset to improve model performance, reduce overfitting, and decrease computational complexity. TPOT (Tree-based Pipeline Optimization Tool) offers several approaches for feature selection as part of its automated machine learning framework. This page covers the built-in feature selection mechanisms in TPOT, including genetic feature selection and predefined feature subset selection.

For information about the GraphPipeline configuration which can be used alongside feature selection, see [Graph Pipeline Configuration](#5.4).

## Feature Selection Methods in TPOT

TPOT provides two primary nodes for feature selection that can be incorporated into machine learning pipelines:

```mermaid
graph TD
    subgraph "tpot.search_spaces.nodes"
        N["Feature Selection Nodes"]
        N --> GFSN["GeneticFeatureSelectorNode"]
        N --> FSN["FSSNode"]
    end
    
    GFSN -->|"Initializes with"| NF["n_features: int"]
    GFSN -->|"Optimizes"| FS["Feature Subset"]
    
    FSN -->|"Initializes with"| PFS["Predefined Feature Subsets"]
    FSN -->|"Selects from"| FS
    
    PFS -->|"Can be loaded from"| CSV["CSV File"]
```

Sources: [Tutorial/4_Genetic_Feature_Selection.ipynb:7-12](), [Tutorial/4_Genetic_Feature_Selection.ipynb:57-58](), [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:14-15]()

### GeneticFeatureSelectorNode

The `GeneticFeatureSelectorNode` uses evolutionary algorithms to optimize a subset of features from scratch. This is particularly useful when there is no predefined grouping of features, and you want the algorithm to discover the most relevant features for your prediction task.

#### Usage

To use the `GeneticFeatureSelectorNode`, you need to initialize it with the total number of features in your dataset:

```python
from tpot.search_spaces.nodes import GeneticFeatureSelectorNode

# Initialize with the number of features in your dataset
gfs_node = GeneticFeatureSelectorNode(n_features=X.shape[1])
```

During pipeline optimization, TPOT will use genetic algorithms to find the optimal subset of features for your specific problem.

Sources: [Tutorial/4_Genetic_Feature_Selection.ipynb:202]()

#### How It Works

The `GeneticFeatureSelectorNode` employs a genetic algorithm to evolve an optimal subset of features through the following steps:

```mermaid
graph TD
    subgraph "GeneticFeatureSelectorNode Operation"
        I["Initialize with n_features"]
        I --> IP["Generate Initial Population<br>(Random Feature Subsets)"]
        IP --> EF["Evaluate Fitness<br>(Model Performance)"]
        EF --> S["Selection<br>(Choose Best Performing Subsets)"]
        S --> C["Crossover<br>(Combine Feature Subsets)"]
        C --> M["Mutation<br>(Add/Remove Features)"]
        M --> NP["New Population"]
        NP --> TC{"Termination<br>Condition?"}
        TC -->|"No"| EF
        TC -->|"Yes"| BS["Best Feature Subset"]
        BS --> T["Transform Data<br>Using Selected Features"]
    end
```

Sources: [Tutorial/4_Genetic_Feature_Selection.ipynb:57-58](), [Tutorial/9_Genetic_Algorithm_Overview.ipynb:33-139]()

### FSSNode (Feature Subset Selector)

The `FSSNode` selects from a predefined list of feature subsets. This is useful when you have domain knowledge about which features might work well together or when you want to evaluate specific feature groupings.

#### Usage

The `FSSNode` can be initialized with a list of feature subsets or a path to a CSV file containing the feature groups:

```python
from tpot.search_spaces.nodes import FSSNode

# Initialize with a list of feature subsets
feature_groups = [
    ["feature1", "feature2", "feature3"],
    ["feature4", "feature5"],
    ["feature6", "feature7", "feature8"]
]
fss_node = FSSNode(feature_subsets=feature_groups)

# Alternatively, initialize with a CSV file
fss_node = FSSNode(feature_subsets="path/to/feature_groups.csv")
```

The CSV file should be structured with each row representing a group of features:

```
group_name,feature1,feature2,feature3
another_group,feature4,feature5
third_group,feature6,feature7,feature8
```

Sources: [Tutorial/simple_fss.csv:1-3](), [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:35-36]()

## Integration with TPOT Pipeline

Feature selection nodes are integrated into the TPOT pipeline optimization process as shown below:

```mermaid
graph TD
    D["Input Data (X, y)"] --> TP["TPOTClassifier/TPOTRegressor"]
    
    subgraph "Pipeline Components"
        TP --> FSC["Feature Selection Component"]
        TP --> PC["Preprocessing Component"]
        TP --> MC["Model Component"]
    end
    
    subgraph "Feature Selection Options"
        FSC --> GFSN["GeneticFeatureSelectorNode"]
        FSC --> FSN["FSSNode"]
    end
    
    FSC -->|"Transforms"| SD["Selected Data Subset"]
    SD --> PC
    PC --> MC
    MC --> OP["Optimized Pipeline"]
```

When using TPOT, feature selection becomes part of the overall pipeline optimization process. TPOT will automatically explore different feature selection options to find the combination that leads to the best model performance.

Sources: [Tutorial/4_Genetic_Feature_Selection.ipynb:33-59](), [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:32-42]()

## Using Feature Selection for Symbolic Regression/Classification

Feature selection is particularly important in symbolic regression and classification, where TPOT constructs mathematical expressions to model the relationship between features and the target variable. The `FSSNode` can be used as leaf nodes in such symbolic expressions to select individual features.

```mermaid
graph TD
    subgraph "Symbolic Regression/Classification"
        Root["Classifier/Regressor"] --> Op1["Arithmetic Operator"]
        Op1 --> Op2["Arithmetic Operator"]
        Op1 --> FSS1["FSSNode (Feature 1)"]
        Op2 --> FSS2["FSSNode (Feature 2)"]
        Op2 --> FSS3["FSSNode (Feature 3)"]
    end
```

This allows TPOT to construct interpretable models that use only the most relevant features for prediction.

Sources: [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:7-16](), [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:35-36]()

## Advanced: Custom Feature Selection

For advanced users, TPOT allows for implementing custom feature selection mechanisms by leveraging its genetic algorithm framework. This involves creating a custom class that inherits from `tpot.individual.BaseIndividual` and implementing the necessary genetic operations.

### SubsetSelector Example

Below is the structure of a custom feature selection implementation using TPOT's genetic algorithm framework:

```mermaid
graph TD
    subgraph "Custom Feature Selection"
        SS["SubsetSelector"] -->|"Inherits from"| BI["tpot.individual.BaseIndividual"]
        SS --> |"Implements"| MT["mutate()"]
        SS --> |"Implements"| CO["crossover()"]
        SS --> |"Contains"| MA["_mutate_add()"]
        SS --> |"Contains"| MR["_mutate_remove()"]
        SS --> |"Contains"| CS["_crossover_swap()"]
        SS --> |"Contains"| UI["unique_id()"]
    end
    
    subgraph "Optimization Usage"
        SS -->|"Used in"| EV["Evolver"]
        EV -->|"Calls"| OBJ["Objective Functions"]
        EV -->|"Produces"| OP["Optimized Feature Subset"]
    end
```

This approach provides maximum flexibility for implementing custom feature selection strategies that go beyond the built-in capabilities of `GeneticFeatureSelectorNode` and `FSSNode`.

Sources: [Tutorial/9_Genetic_Algorithm_Overview.ipynb:40-106](), [Tutorial/9_Genetic_Algorithm_Overview.ipynb:134-146]()

## Example Usage

Here's an example of how to use `GeneticFeatureSelectorNode` in a TPOT pipeline:

```python
from tpot import TPOTClassifier
from tpot.search_spaces.nodes import GeneticFeatureSelectorNode
from tpot.search_spaces.pipelines import GraphSearchPipeline
from sklearn.linear_model import LogisticRegression

# Create a search space with feature selection
gfs_node = GeneticFeatureSelectorNode(n_features=X.shape[1])
pipeline = GraphSearchPipeline(
    steps=[
        ('feature_selection', gfs_node),
        ('classifier', LogisticRegression())
    ]
)

# Initialize TPOT with the custom pipeline
tpot = TPOTClassifier(
    generations=10,
    population_size=50,
    verbosity=2,
    search_space=pipeline
)

# Fit TPOT to find the optimal feature subset
tpot.fit(X_train, y_train)
```

This will automatically find the optimal subset of features for your classification task using genetic algorithms.

Sources: [Tutorial/4_Genetic_Feature_Selection.ipynb:170-203](), [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:32-42]()

## Best Practices

1. **Start with `GeneticFeatureSelectorNode` for exploration**: When you have no prior knowledge about important features, the genetic feature selector can discover relevant patterns.

2. **Use `FSSNode` when you have domain knowledge**: If you know certain features should be grouped together, define these groups and use `FSSNode`.

3. **Consider computational resources**: Feature selection can be computationally intensive. Start with smaller population sizes and fewer generations for initial exploration.

4. **Validate selected features**: After TPOT identifies important features, validate them with domain experts to ensure they make sense for your problem.

5. **Combine with preprocessing**: For best results, combine feature selection with appropriate preprocessing steps like scaling or encoding.

Sources: [Tutorial/4_Genetic_Feature_Selection.ipynb:188-193](), [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:7-16]()

---

# Page: Successive Halving Optimization

# Successive Halving Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tutorial/4_Genetic_Feature_Selection.ipynb](Tutorial/4_Genetic_Feature_Selection.ipynb)
- [Tutorial/5_GraphPipeline.ipynb](Tutorial/5_GraphPipeline.ipynb)
- [Tutorial/6_Symbolic_Regression_and_Classification.ipynb](Tutorial/6_Symbolic_Regression_and_Classification.ipynb)
- [Tutorial/8_SH_and_cv_early_pruning.ipynb](Tutorial/8_SH_and_cv_early_pruning.ipynb)
- [Tutorial/9_Genetic_Algorithm_Overview.ipynb](Tutorial/9_Genetic_Algorithm_Overview.ipynb)
- [Tutorial/amltk_search_space_parser_example.ipynb](Tutorial/amltk_search_space_parser_example.ipynb)

</details>



Successive Halving Optimization is a computational efficiency strategy implemented in TPOT to reduce the time and resources required for evolutionary search. This technique effectively balances exploration and exploitation by initially evaluating many machine learning pipelines on small data subsets before progressively focusing computational resources on the most promising candidates.

For information about early stopping based on cross-validation scores, see [Cross-Validation Early Stopping](#5.3).

## Overview and Motivation

Evaluating machine learning pipelines on large datasets can be computationally expensive. The Successive Halving approach was first tested with TPOT by Parmentier et al. in "TPOT-SH: a Faster Optimization Algorithm to Solve the AutoML Problem on Large Datasets" to address this challenge.

The core idea behind Successive Halving is to:
1. Start with a large population of pipelines evaluated on small data subsets
2. Progressively increase the data sample size while reducing the number of pipelines being evaluated
3. Focus computational resources on the most promising pipelines

This approach significantly reduces the overall computational cost by not wasting resources evaluating poor-performing pipelines on full datasets.

Sources: [Tutorial/8_SH_and_cv_early_pruning.ipynb:22-45]()

## How Successive Halving Works

### Two-Stage Process

Successive Halving in TPOT operates in two main stages:

**Stage 1**: In early generations, a large number of pipelines are evaluated using small data subsets.
**Stage 2**: In later generations, a smaller set of promising pipelines are evaluated on larger or even full data portions.

This approach allows TPOT to quickly identify promising pipelines through initial rough evaluations, followed by more thorough assessments of the best candidates.

**Diagram: Successive Halving Process Flow**

```mermaid
flowchart TD
    Start["Start Optimization"] --> InitGen["Initial Generations"]
    InitGen --> |"Large Population\nSmall Data Samples"| QuickEval["Quick Evaluation of Many Pipelines"]
    QuickEval --> Select["Select Promising Pipelines"]
    Select --> LaterGen["Later Generations"]
    LaterGen --> |"Small Population\nLarger Data Samples"| DeepEval["Detailed Evaluation of Top Pipelines"]
    DeepEval --> FinalSelect["Final Selection"]
    FinalSelect --> BestPipeline["Best Pipeline"]
    
    style Start fill:white,stroke:black
    style BestPipeline fill:white,stroke:black
```

Sources: [Tutorial/8_SH_and_cv_early_pruning.ipynb:22-45]()

## Implementation in TPOT

In TPOT, Successive Halving is implemented through gradual scaling of two key parameters:

1. **Population Size**: Initially large, gradually decreases over generations
2. **Budget**: Initially small (subset of data), gradually increases over generations

The transition from large population/small budget to small population/large budget happens gradually over a specified number of generations.

**Diagram: Population Size and Budget Scaling**

```mermaid
flowchart LR
    subgraph "Evolution Progress"
        direction TB
        subgraph "Early Generations"
            EarlyPop["Large Population"]
            EarlyBudget["Small Data Sample (Budget)"]
        end
        
        subgraph "Middle Generations"
            MidPop["Medium Population"]
            MidBudget["Medium Data Sample"]
        end
        
        subgraph "Later Generations"
            LatePop["Small Population"]
            LateBudget["Large Data Sample (Full Budget)"]
        end
    end
    
    EarlyPop --> MidPop --> LatePop
    EarlyBudget --> MidBudget --> LateBudget
    
    style EarlyPop fill:white,stroke:black
    style EarlyBudget fill:white,stroke:black
    style MidPop fill:white,stroke:black
    style MidBudget fill:white,stroke:black
    style LatePop fill:white,stroke:black
    style LateBudget fill:white,stroke:black
```

Under the hood, TPOT implements this using a beta interpolation function to smoothly transition between the initial and final values for both population size and budget.

Sources: [Tutorial/8_SH_and_cv_early_pruning.ipynb:86-114]()

## Configuration Parameters

Successive Halving in TPOT is controlled by several parameters that determine how the population size and data budget evolve throughout the optimization process:

### Population Size Parameters

| Parameter | Description |
|-----------|-------------|
| `population_size` | Target population size to reach by the end of the scaling process |
| `initial_population_size` | Starting population size (typically larger than `population_size`) |
| `generations_until_end_population` | Number of generations over which population size is scaled |
| `population_scaling` | Controls how quickly population size scaling occurs (between 0 and 1) |

### Budget Parameters

| Parameter | Description |
|-----------|-------------|
| `budget_range` | A list of two values [min, max] representing the range of data proportion to use |
| `generations_until_end_budget` | Number of generations over which budget is scaled |
| `budget_scaling` | Controls how quickly budget scaling occurs (between 0 and 1) |

### Interpolation Control

| Parameter | Description |
|-----------|-------------|
| `stepwise_steps` | Number of steps for stepwise interpolation |

These parameters work together to control how TPOT transitions from broad exploration with small data samples to focused exploitation with larger data samples.

Sources: [Tutorial/8_SH_and_cv_early_pruning.ipynb:92-97]()

## Beta Interpolation

The scaling of population size and budget uses a beta interpolation function to create a smooth or stepwise transition between initial and final values. This is implemented in the `beta_interpolation` function:

**Diagram: Beta Interpolation Process**

```mermaid
flowchart LR
    subgraph "Inputs"
        Start["Start Value"]
        End["End Value"]
        N["Number of Generations (n)"]
        Steps["Stepwise Steps"]
        Scale["Scale Factor"]
    end
    
    subgraph "Beta Interpolation"
        BetaFunc["beta_interpolation() Function"]
    end
    
    subgraph "Output"
        Values["Interpolated Values\nfor Each Generation"]
    end
    
    Start --> BetaFunc
    End --> BetaFunc
    N --> BetaFunc
    Steps --> BetaFunc
    Scale --> BetaFunc
    
    BetaFunc --> Values
    
    style Start fill:white,stroke:black
    style End fill:white,stroke:black
    style N fill:white,stroke:black
    style Steps fill:white,stroke:black
    style Scale fill:white,stroke:black
    style BetaFunc fill:white,stroke:black
    style Values fill:white,stroke:black
```

The `beta_interpolation` function in TPOT uses a beta distribution to control how quickly the transition occurs. The scale parameter determines whether the change happens more quickly at the beginning (scale < 0.5) or the end (scale > 0.5) of the process.

Sources: [Tutorial/8_SH_and_cv_early_pruning.ipynb:103]()

## Usage Example

Here's how to configure Successive Halving in TPOT:

```python
from tpot import TPOTClassifier

tpot = TPOTClassifier(
    population_size=30,
    initial_population_size=100,
    population_scaling=0.5,
    generations_until_end_population=50,
    budget_range=[0.3, 1],
    generations_until_end_budget=50,
    budget_scaling=0.5,
    stepwise_steps=5,
    generations=100,
    verbosity=2
)
```

In this example:
- The population starts at 100 and gradually decreases to 30 over 50 generations
- The data sample starts at 30% and increases to 100% over 50 generations
- Both transitions use a scale factor of 0.5 (linear transition)
- The transitions happen in 5 discrete steps rather than continuously

Sources: [Tutorial/8_SH_and_cv_early_pruning.ipynb:92-97](), [Tutorial/8_SH_and_cv_early_pruning.ipynb:103-107]()

## Integration with TPOT Optimization

Successive Halving is integrated into TPOT's genetic programming framework. During evaluation of pipelines, TPOT checks if the current budget is different from the budget used for previous evaluations, and re-evaluates pipelines when necessary.

**Diagram: Successive Halving in TPOT's Optimization Process**

```mermaid
flowchart TD
    Start["Start TPOT"] --> InitPop["Initialize Population"]
    InitPop --> Evaluate["Evaluate Pipelines"]
    
    subgraph "Successive Halving Process"
        Evaluate --> |"Use Current Budget"| ComputeFitness["Compute Fitness with\nCurrent Data Sample"]
        ComputeFitness --> NextGen["Next Generation"]
        NextGen --> |"Update Budget & Population Size"| UpdateParams["Update Parameters Based on\nGenerations Progress"]
        UpdateParams --> Evaluate
    end
    
    Evaluate --> |"Final Generation\nor Convergence"| BestPipeline["Export Best Pipeline"]
    
    style Start fill:white,stroke:black
    style BestPipeline fill:white,stroke:black
```

During each generation, TPOT:
1. Determines the current budget and population size based on the generation number
2. Evaluates the appropriate number of pipelines using the current budget
3. Selects the best performers to form the next generation
4. Updates the budget and population size for the next generation

Sources: [Tutorial/9_Genetic_Algorithm_Overview.ipynb:8-14]()

## Performance Considerations

### When to Use Successive Halving

Successive Halving is most beneficial when:
- Working with large datasets where full evaluations are expensive
- The dataset is well-balanced and representative (so small samples provide useful signal)
- You're willing to explore more pipeline configurations at the expense of some evaluation precision

### Tradeoffs

| Advantage | Potential Disadvantage |
|-----------|------------------------|
| Significantly reduced computation time | May miss some high-performing pipelines that only show their advantage on larger data samples |
| Ability to explore more pipeline configurations | Initial evaluations on small samples may be noisy for some datasets |
| Efficient use of computational resources | More complex to configure optimally |

For optimal results, it's important to tune the Successive Halving parameters based on your specific dataset and computational resources.

Sources: [Tutorial/8_SH_and_cv_early_pruning.ipynb:45-50]()

## Conclusion

Successive Halving is a powerful technique in TPOT that balances exploration and exploitation during the evolutionary search for optimal machine learning pipelines. By initially evaluating many pipelines on small data samples and progressively focusing resources on promising candidates, Successive Halving dramatically improves computational efficiency without significantly sacrificing performance quality.

This approach makes TPOT more practical for larger datasets and more extensive pipeline searches, enabling users to find high-quality machine learning pipelines with reasonable computational resources.

Sources: [Tutorial/8_SH_and_cv_early_pruning.ipynb:22-45]()

---

# Page: Parallelization with Dask

# Parallelization with Dask

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tutorial/7_dask_parallelization.ipynb](Tutorial/7_dask_parallelization.ipynb)

</details>



## Purpose and Scope

This document explains how to leverage Dask for parallel processing in TPOT to speed up pipeline optimization. While simple parallelization can be achieved by just setting the `n_jobs` parameter, this guide focuses on advanced Dask configurations for both local and distributed computing environments. For information about successive halving optimization which can be combined with parallelization for even faster pipeline evaluation, see [Successive Halving Optimization](#5.2).

Sources: [Tutorial/7_dask_parallelization.ipynb:8-20]()

## How TPOT Uses Dask for Parallelization

TPOT leverages Dask to parallelize the evaluation of multiple machine learning pipelines simultaneously. This is particularly valuable since pipeline evaluation is the most computationally intensive aspect of TPOT's optimization process.

```mermaid
flowchart TD
    subgraph "TPOT Architecture"
        TPOTEstimator["TPOTEstimator"] --> |"Uses"| GeneticAlgorithm["Genetic Algorithm"]
        GeneticAlgorithm --> |"Creates"| Population["Pipeline Population"]
        Population --> |"Needs evaluation"| PipelineEvaluator["Pipeline Evaluator"]
        PipelineEvaluator --> |"Parallelizes with"| DaskClient["Dask Client"]
    end
    
    subgraph "Dask Infrastructure"
        DaskClient --> |"Schedules on"| DaskWorkers["Dask Workers"]
        DaskWorkers --> |"Each worker evaluates"| IndividualPipelines["Individual Pipelines"]
        DaskClient --> |"Can monitor via"| DaskDashboard["Dask Dashboard"]
    end
    
    GeneticAlgorithm --> |"Uses evaluation results to evolve"| Population
```

Sources: [Tutorial/7_dask_parallelization.ipynb:10-19]()

## Basic Parallelization

The simplest way to parallelize TPOT is by setting the `n_jobs` and `memory_limit` parameters:

- `n_jobs`: Controls how many Dask workers to launch, which determines how many pipelines are evaluated in parallel
- `memory_limit`: Specifies the amount of RAM to allocate per worker

```python
# Simple parallelization example
tpot_estimator = TPOTEstimator(
    n_jobs=16,                # Use 16 parallel workers
    memory_limit="4GB",       # Allocate 4GB RAM per worker
    # other parameters...
)
```

When you set these parameters, TPOT automatically creates a `LocalCluster` and configures it appropriately.

Sources: [Tutorial/7_dask_parallelization.ipynb:15-19](), [Tutorial/7_dask_parallelization.ipynb:76-90]()

### Python Script Considerations

When running TPOT with parallelization in a Python script (as opposed to a Jupyter notebook), it's important to protect your code with `if __name__ == "__main__":` to prevent code from being executed multiple times by worker processes:

```python
# Script example (example.py)
import tpot
import sklearn

# Import and data preparation code here...

if __name__ == "__main__":
    # Initialize and run TPOT here
    tpot_classifier = tpot.TPOTClassifier(n_jobs=4, memory_limit="4GB")
    tpot_classifier.fit(X_train, y_train)
    # Rest of your script...
```

Sources: [Tutorial/7_dask_parallelization.ipynb:27-31]()

## Manual Dask Client Configuration

For more control over parallelization, you can manually initialize a Dask client and pass it to TPOT. This approach allows:

- Fine-tuning of cluster parameters
- Access to the Dask dashboard for monitoring
- Custom resource allocation strategies

When a custom client is provided, TPOT ignores the `n_jobs` and `memory_limit` parameters as these should be configured in the client itself.

```mermaid
flowchart LR
    subgraph "Manual Dask Configuration Options"
        A["LocalCluster + Client"] --> |"Pass to"| TPOT["TPOTEstimator(client=client)"]
        B["Context Manager"] --> |"Pass to"| TPOT
        C["HPC Cluster"] --> |"Pass to"| TPOT
    end
    
    subgraph "Dask Worker Behavior"
        TPOT --> |"Each worker evaluates"| Pipeline1["Pipeline 1"]
        TPOT --> |"Each worker evaluates"| Pipeline2["Pipeline 2"]
        TPOT --> |"Each worker evaluates"| PipelineN["Pipeline N"]
    end
    
    subgraph "Monitoring"
        TPOT --> |"Can monitor via"| Dashboard["client.dashboard_link"]
    end
```

Sources: [Tutorial/7_dask_parallelization.ipynb:98-110]()

### Option 1: Explicit Client Creation

You can explicitly create a Dask `LocalCluster` and `Client`:

```python
from dask.distributed import Client, LocalCluster

# Create a local cluster
cluster = LocalCluster(
    n_workers=4,              # Number of workers
    threads_per_worker=1,     # Threads per worker
    memory_limit="4GB"        # Memory per worker
)
client = Client(cluster)

# Initialize TPOT with the client
tpot_estimator = TPOTEstimator(
    client=client,
    # other parameters...
)

# Use TPOT as normal
tpot_estimator.fit(X_train, y_train)

# Important: Close the client and cluster when done
client.close()
cluster.close()
```

Sources: [Tutorial/7_dask_parallelization.ipynb:127-135](), [Tutorial/7_dask_parallelization.ipynb:190-217]()

### Option 2: Using Context Managers

A cleaner approach is to use context managers, which automatically handle the closing of resources:

```python
from dask.distributed import Client, LocalCluster

# Use context managers for clean resource management
with LocalCluster(
    n_workers=4,
    threads_per_worker=1,
    memory_limit='4GB'
) as cluster, Client(cluster) as client:
    
    # Initialize TPOT with the client
    tpot_estimator = TPOTEstimator(
        client=client,
        # other parameters...
    )
    
    # Use TPOT as normal
    tpot_estimator.fit(X_train, y_train)
    
    # No need to close client/cluster - handled automatically
```

Sources: [Tutorial/7_dask_parallelization.ipynb:225-228](), [Tutorial/7_dask_parallelization.ipynb:275-299]()

### Using the Dask Dashboard

When manually creating a Dask client, you can access the Dask dashboard for real-time monitoring:

```python
# Get the dashboard link after creating the client
print(client.dashboard_link)
# Output example: http://127.0.0.1:8787/status
```

The Dask dashboard provides valuable insights into:
- Worker status and resource usage
- Task execution and progress
- Memory consumption
- Performance bottlenecks

Sources: [Tutorial/7_dask_parallelization.ipynb:143-145](), [Tutorial/7_dask_parallelization.ipynb:163-164]()

## Multi-Node Parallelization on HPC

For large-scale optimization tasks, TPOT can leverage Dask-Jobqueue to parallelize across multiple nodes in a High-Performance Computing (HPC) environment.

```mermaid
flowchart TD
    subgraph "HPC Environment"
        TPOTEstimator["TPOTEstimator with client"] --> |"Submits tasks to"| DaskJobqueue["Dask-Jobqueue Client"]
        DaskJobqueue --> |"Distributes to"| JobScheduler["Job Scheduler (SGE/SLURM/PBS)"]
        JobScheduler --> |"Allocates"| Node1["Compute Node 1"]
        JobScheduler --> |"Allocates"| Node2["Compute Node 2"]
        JobScheduler --> |"Allocates"| NodeN["Compute Node N"]
        
        Node1 --> |"Runs"| Worker1["Dask Worker (evaluates pipeline)"]
        Node2 --> |"Runs"| Worker2["Dask Worker (evaluates pipeline)"]
        NodeN --> |"Runs"| WorkerN["Dask Worker (evaluates pipeline)"]
    end
```

To use this capability:

1. Install the Dask-Jobqueue package
2. Create a cluster based on your job scheduler (SGE, SLURM, PBS, etc.)
3. Configure the cluster with appropriate resources
4. Pass the client to TPOT

Example with Sun Grid Engine (SGE):

```python
from dask_jobqueue import SGECluster
from dask.distributed import Client

# Create an SGE cluster
cluster = SGECluster(
    queue='all.q',        # SGE queue name
    cores=2,              # Cores per job
    memory="50GB"         # Memory per job
)

# Auto-scale between 10 and 100 jobs based on workload
cluster.adapt(minimum_jobs=10, maximum_jobs=100)

# Create client
client = Client(cluster)

# Initialize TPOT with the client
tpot_estimator = TPOTEstimator(
    client=client,
    # other parameters...
)

# Use TPOT as normal
tpot_estimator.fit(X_train, y_train)

# Close resources when done
client.close()
cluster.close()
```

Dask-Jobqueue supports multiple job schedulers including:
- SGE (Sun Grid Engine)
- SLURM
- PBS
- LSF
- HTCondor

Sources: [Tutorial/7_dask_parallelization.ipynb:307-317](), [Tutorial/7_dask_parallelization.ipynb:348-356](), [Tutorial/7_dask_parallelization.ipynb:370-389]()

## Implementation Notes and Best Practices

### Parameter Override Behavior

- When providing a custom Dask client, TPOT ignores the `n_jobs` and `memory_limit` parameters
- If no client is passed, TPOT ignores any global/existing client and creates its own `LocalCluster`

### Resource Allocation Guidelines

| Scenario | Recommended Configuration |
|----------|---------------------------|
| Single machine, small dataset | `n_jobs=<number of CPU cores>`, `memory_limit="<RAM per core>"` |
| Single machine, large dataset | Manually configure client with lower worker count but higher memory per worker |
| Cluster environment | Use Dask-Jobqueue with appropriate resource allocations |

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Out of memory errors | Reduce worker count or increase memory per worker |
| Code executed multiple times | Protect script code with `if __name__ == "__main__":` |
| Slow performance | Optimize memory allocation and check Dask dashboard for bottlenecks |
| Workers disconnecting | Adjust timeouts in Dask client configuration |

Sources: [Tutorial/7_dask_parallelization.ipynb:109-110]()

## Conclusion

Dask integration provides TPOT with flexible and powerful parallelization capabilities that can dramatically reduce pipeline optimization time. By understanding the different configuration options—from basic parameter settings to advanced HPC deployment—you can tailor TPOT's performance to your specific computational resources and problem size.

---

# Page: Graph Pipeline Configuration

# Graph Pipeline Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tutorial/4_Genetic_Feature_Selection.ipynb](Tutorial/4_Genetic_Feature_Selection.ipynb)
- [Tutorial/5_GraphPipeline.ipynb](Tutorial/5_GraphPipeline.ipynb)
- [Tutorial/6_Symbolic_Regression_and_Classification.ipynb](Tutorial/6_Symbolic_Regression_and_Classification.ipynb)
- [Tutorial/8_SH_and_cv_early_pruning.ipynb](Tutorial/8_SH_and_cv_early_pruning.ipynb)
- [Tutorial/9_Genetic_Algorithm_Overview.ipynb](Tutorial/9_Genetic_Algorithm_Overview.ipynb)
- [Tutorial/amltk_search_space_parser_example.ipynb](Tutorial/amltk_search_space_parser_example.ipynb)
- [Tutorial/simple_fss.csv](Tutorial/simple_fss.csv)

</details>



This page explains how to configure Graph Pipelines in TPOT, which allow for creating more complex machine learning workflows beyond linear pipelines. Graph Pipelines enable the construction of directed acyclic graphs (DAGs) of machine learning operations where data can flow through multiple paths, unlike the standard linear pipeline structure. For information about other pipeline structures, see [Pipeline Structures](#3.3).

## What is a Graph Pipeline?

Graph Pipelines in TPOT work similarly to scikit-learn's Pipeline class but provide more flexibility by allowing non-linear connections between components. Instead of defining a linear sequence of steps, you provide a directed acyclic graph of steps using networkx's DiGraph structure. 

In a Graph Pipeline:
- Leaf nodes receive the raw inputs (X, y)
- Root nodes are the final classifiers/regressors
- Parent nodes get their inputs from their children
- Intermediate nodes can include classifiers or regressors

```mermaid
graph TD
    subgraph "Graph Pipeline Structure"
        A["Raw Input (X,y)"]
        B["Preprocessing A"]
        C["Preprocessing B"]
        D["Feature Selection"]
        E["Classifier 1"]
        F["Classifier 2"]
        G["Final Classifier"]
        
        A --> B
        A --> C
        B --> D
        C --> D
        D --> E
        D --> F
        E --> G
        F --> G
    end
```

Sources:
- [Tutorial/5_GraphPipeline.ipynb:9-36]()

## GraphPipeline Implementation

The `GraphPipeline` class is implemented as part of TPOT's core functionality. It extends the concept of scikit-learn's Pipeline to support directed acyclic graphs instead of linear sequences.

```mermaid
classDiagram
    class GraphPipeline {
        +networkx.DiGraph graph
        +int cross_val_predict_cv
        +str method
        +memory
        +bool use_label_encoder
        +fit(X, y)
        +predict(X)
        +predict_proba(X)
        +fit_transform(X, y)
        +transform(X)
    }
```

Each node in the graph represents a scikit-learn estimator, and each has an attribute called "instance" that contains the actual scikit-learn estimator object. The node labels can be anything but must be unique per instance of an estimator.

When intermediate nodes are classifiers or regressors, `GraphPipeline` tries to use the outputs of their `predict_proba`, `decision_function`, or `predict` methods (in that order) to feed into downstream nodes.

Sources:
- [Tutorial/5_GraphPipeline.ipynb:9-36]()

## Configuration Parameters

`GraphPipeline` accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| graph | networkx.DiGraph | A directed graph where the nodes are sklearn estimators and the edges represent inputs |
| cross_val_predict_cv | int, cross-validation generator or iterable (optional) | Determines the cross-validation splitting strategy for inner classifiers/regressors |
| method | str (optional) | Prediction method to use for inner classifiers/regressors. If 'auto', tries predict_proba, decision_function, or predict in that order |
| memory | str or joblib.Memory object (optional) | Used to cache inputs/outputs of nodes to avoid expensive recomputations |
| use_label_encoder | bool or LabelEncoder object (optional) | Whether to encode labels as integers from 0 to N |

Sources:
- [Tutorial/5_GraphPipeline.ipynb:9-36]()

## Creating a Graph Pipeline

To create a Graph Pipeline, you need to:

1. Create a networkx.DiGraph object
2. Add nodes to the graph, each representing a scikit-learn estimator
3. Add edges to the graph to define the data flow
4. Initialize the GraphPipeline with the graph

Here's a visualization of the process:

```mermaid
flowchart LR
    subgraph "Graph Pipeline Creation Process"
        A["Create DiGraph"] --> B["Add Nodes\n(Estimators)"]
        B --> C["Add Edges\n(Data Flow)"]
        C --> D["Initialize\nGraphPipeline"]
    end
```

Sources:
- [Tutorial/5_GraphPipeline.ipynb:9-36]()

## GraphPipeline in TPOT Architecture

Graph Pipelines fit into TPOT's overall architecture as one of the available pipeline structure types that can be optimized:

```mermaid
graph TD
    subgraph "Pipeline Structures in TPOT"
        A["TPOT Optimization"]
        B["Linear Pipeline"]
        C["Graph Pipeline"]
        D["Tree Pipeline"]
        E["Symbolic Pipeline"]
        
        A --> B
        A --> C
        A --> D
        A --> E
    end
    
    subgraph "Individual Representations"
        F["GraphIndividual"]
        G["TreeIndividual"]
        H["FeatureSetIndividual"]
        
        C -.-> F
        B -.-> F
        D -.-> G
    end
```

The Graph Pipeline structure is represented in the genetic algorithm by the `GraphIndividual` class, which allows TPOT to evolve and optimize complex pipeline structures.

Sources:
- [System Architecture Overview diagrams in input]()

## Example Configuration

Here's a simplified example of how to create and configure a Graph Pipeline:

```python
import networkx as nx
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier
from tpot import GraphPipeline

# Create a directed acyclic graph
graph = nx.DiGraph()

# Add nodes (estimators)
graph.add_node("scaler", instance=StandardScaler())
graph.add_node("pca", instance=PCA(n_components=2))
graph.add_node("rf", instance=RandomForestClassifier())

# Add edges (data flow)
graph.add_edge("scaler", "pca")
graph.add_edge("pca", "rf")

# Create the GraphPipeline
pipeline = GraphPipeline(graph=graph, cross_val_predict_cv=5)

# Now you can use the pipeline like any scikit-learn estimator
# pipeline.fit(X_train, y_train)
# predictions = pipeline.predict(X_test)
```

In this example, we've created a simple graph where data flows from a StandardScaler to PCA to a RandomForestClassifier.

Sources:
- [Tutorial/5_GraphPipeline.ipynb:9-36]()

## Advanced Configuration

### Using Cross-Validation Predictions

When `cross_val_predict_cv` is set, the downstream models are trained with the output of `sklearn.model_selection.cross_val_predict`, which can help prevent overfitting. The final predictions are still made using models trained on the full data.

```mermaid
sequenceDiagram
    participant Input as "X, y"
    participant Node1 as "Node 1"
    participant CV as "cross_val_predict"
    participant Node2 as "Node 2"
    
    Input->>Node1: Raw data
    Node1->>CV: Transformed data
    CV->>Node2: Cross-validated predictions
    Note over CV,Node2: During fit()
    
    Input->>Node1: Raw data
    Node1->>Node2: Transformed data
    Note over Node1,Node2: During predict()
```

Sources:
- [Tutorial/5_GraphPipeline.ipynb:9-36]()

### Caching Computations

The `memory` parameter allows you to cache the inputs and outputs of nodes to prevent refitting or recomputing expensive transformations. This is particularly useful in the context of TPOT's optimization process, where many similar pipelines may be evaluated.

### Graph Pipelines in Symbolic Regression/Classification

Graph Pipelines can be combined with TPOT's symbolic regression/classification capabilities. In this approach, the graph structure represents an algebraic equation:
- Leaf nodes select single features (using `FSSNode`)
- Inner nodes are arithmetic operators
- The root node is a classifier or regressor

This allows TPOT to optimize interpretable mathematical expressions as part of the machine learning pipeline.

Sources:
- [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:6-15]()

## Integration with TPOT's Search Space

Graph Pipelines integrate with TPOT's search spaces through the `GraphSearchPipeline` class, which enables TPOT to evolve and optimize graph structures as part of its genetic algorithm process.

This fits into TPOT's multi-objective optimization system, which can balance performance against other objectives like complexity or training time.

Sources:
- [System Architecture Overview diagrams in input]()
- [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:6-15]()

## Tips for Effective Graph Pipeline Configuration

1. **Ensure acyclic graphs**: The graph must be acyclic (no cycles) to function properly
2. **Be mindful of data types**: Ensure that the output of one node is compatible with the input expected by its downstream nodes
3. **Consider computational complexity**: Complex graphs may increase training and prediction time
4. **Use cross-validation for intermediate classifiers/regressors**: This helps prevent overfitting
5. **Leverage memory option for efficiency**: When evaluating many pipeline variants, caching can significantly reduce computation time

Sources:
- [Tutorial/5_GraphPipeline.ipynb:9-36]()

## Conclusion

Graph Pipelines provide a powerful way to configure complex machine learning workflows in TPOT, going beyond the limitations of linear pipelines. By representing the pipeline as a directed acyclic graph, you can create branching paths, merge information flows, and incorporate intermediate predictions - all of which can be automatically optimized by TPOT's genetic algorithm.

---

# Page: Symbolic Regression and Classification

# Symbolic Regression and Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tutorial/4_Genetic_Feature_Selection.ipynb](Tutorial/4_Genetic_Feature_Selection.ipynb)
- [Tutorial/5_GraphPipeline.ipynb](Tutorial/5_GraphPipeline.ipynb)
- [Tutorial/6_Symbolic_Regression_and_Classification.ipynb](Tutorial/6_Symbolic_Regression_and_Classification.ipynb)
- [Tutorial/8_SH_and_cv_early_pruning.ipynb](Tutorial/8_SH_and_cv_early_pruning.ipynb)
- [Tutorial/9_Genetic_Algorithm_Overview.ipynb](Tutorial/9_Genetic_Algorithm_Overview.ipynb)
- [Tutorial/amltk_search_space_parser_example.ipynb](Tutorial/amltk_search_space_parser_example.ipynb)

</details>



This page covers TPOT's capabilities for symbolic regression and symbolic classification - approaches that seek to discover interpretable algebraic equations to model data. Unlike traditional machine learning that focuses on mapping inputs to outputs through black-box models, symbolic regression/classification aims to find an explicit mathematical formula that explains the relationship between variables.

For information about general graph-based pipeline structures, see [Graph Pipeline Configuration](#5.4).

## Overview

Symbolic regression and classification in TPOT allows users to combine the interpretability of algebraic equations with the power of automated machine learning optimization. This feature leverages TPOT's genetic programming capabilities to evolve mathematical expressions that best fit the data.

The key difference between symbolic regression and traditional regression approaches is that symbolic regression searches for both the form of the equation and its parameters, whereas traditional regression methods typically fit parameters to a predefined equation structure.

```mermaid
graph TD
    A["Traditional ML Pipeline"] --> B["Fixed Structure<br>Optimized Parameters"]
    C["Symbolic Regression"] --> D["Optimized Structure<br>AND Parameters"]
    
    style A fontsize:14
    style B fontsize:14
    style C fontsize:14
    style D fontsize:14
```

Sources: [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:7-15]()

## Implementation in TPOT

Symbolic regression and classification in TPOT are implemented using either `TreePipeline` or `GraphSearchPipeline` search spaces, as these don't have fixed structures and can optimize their sequence and structure.

### Pipeline Structure

The general structure for symbolic equations in TPOT follows this pattern:

```mermaid
graph TD
    A["Root Node (Classifier/Regressor)"] --> B["Inner Node (Arithmetic Operator)"]
    A --> C["Inner Node (Arithmetic Operator)"]
    B --> D["Leaf Node (Feature Selector)"]
    B --> E["Leaf Node (Feature Selector)"]
    C --> F["Leaf Node (Feature Selector)"]
    C --> G["Inner Node (Arithmetic Operator)"]
    G --> H["Leaf Node (Feature Selector)"]
    G --> I["Leaf Node (Feature Selector)"]
    
    style A fontsize:14
    style B fontsize:14
    style C fontsize:14
    style D fontsize:14
    style E fontsize:14
    style F fontsize:14
    style G fontsize:14
    style H fontsize:14
    style I fontsize:14
```

The key components are:
- **Leaf Nodes**: Use `FSSNode` (Feature Set Selector Node) to select individual features
- **Inner Nodes**: Arithmetic operators (+, -, *, /, etc.)
- **Root Node**: A classifier (for classification) or regressor (for regression)

Sources: [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:7-15](), [Tutorial/5_GraphPipeline.ipynb:7-36]()

## Key Components

### FSSNode

The `FSSNode` class is responsible for selecting individual features from the input data. It's the building block at the leaf level of the symbolic expression tree.

### GraphSearchPipeline

The `GraphSearchPipeline` class provides the framework for evolving the structure of the symbolic expression. Unlike fixed pipelines, this allows TPOT to search through the space of possible equations.

```mermaid
graph TD
    subgraph "Symbolic Regression Components"
        A["tpot.search_spaces.pipelines.GraphSearchPipeline"] --> B["tpot.search_spaces.nodes.FSSNode"]
        A --> C["Arithmetic Operators"]
        D["Genetic Algorithm Optimization"] --> A
    end
    
    style A fontsize:14
    style B fontsize:14
    style C fontsize:14
    style D fontsize:14
```

Sources: [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:32-40](), [Tutorial/9_Genetic_Algorithm_Overview.ipynb:39-103]()

## Optimization Process

TPOT uses genetic programming to evolve symbolic expressions through the following steps:

```mermaid
flowchart TD
    A["Initialize Population<br>of Random Equations"] --> B["Evaluate Fitness<br>on Training Data"]
    B --> C["Select Best<br>Performing Equations"]
    C --> D["Apply Genetic Operators<br>(Crossover, Mutation)"]
    D --> E["Create New<br>Generation"]
    E --> B
    B --> F["Return Best<br>Equation"]
    
    style A fontsize:14
    style B fontsize:14
    style C fontsize:14
    style D fontsize:14
    style E fontsize:14
    style F fontsize:14
```

For symbolic expressions, the genetic operators work on the structure of the equation itself:
- **Crossover**: Exchanges subtrees between two parent expressions
- **Mutation**: Randomly modifies parts of the expression (changing operators, features, etc.)

Sources: [Tutorial/9_Genetic_Algorithm_Overview.ipynb:39-103]()

## Usage Example

Here's an example of setting up symbolic classification in TPOT:

1. First, import the necessary components:
```python
import tpot
from tpot.search_spaces.pipelines import GraphSearchPipeline
from tpot.search_spaces.nodes import FSSNode
from tpot.config import get_search_space
```

2. Configure a symbolic classification pipeline:
```python
# Create classification dataset
X, y = sklearn.datasets.make_classification(...)

# Configure TPOT with GraphSearchPipeline
tpot_classifier = tpot.TPOTClassifier(
    generations=5,
    population_size=50,
    verbosity=2,
    random_state=42,
    config_dict="TPOT symbolic classification"
)

# Fit the model
tpot_classifier.fit(X_train, y_train)

# Get the best model
best_model = tpot_classifier.fitted_pipeline_
```

When using the "TPOT symbolic classification" configuration, TPOT automatically sets up the search space for symbolic classification.

Sources: [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:32-67]()

## Configuration Options

TPOT provides predefined configurations for symbolic regression and classification:

| Configuration Name | Purpose | Description |
|-------------------|---------|-------------|
| "TPOT symbolic regression" | Regression tasks | Optimizes mathematical expressions for predicting continuous values |
| "TPOT symbolic classification" | Classification tasks | Optimizes mathematical expressions for classification problems |

You can also create custom configurations by defining your own operators and feature selectors.

Sources: [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:47-67]()

## Integration with TPOT Architecture

Symbolic regression and classification integrate with TPOT's core architecture as shown below:

```mermaid
flowchart TD
    A["TPOT Interface<br>(TPOTClassifier/TPOTRegressor)"] --> B["Configuration Selection"]
    B --> C["Standard ML Pipelines"]
    B --> D["Symbolic Expressions"]
    D --> E["GraphSearchPipeline"]
    D --> F["TreePipeline"]
    E --> G["FSSNode (Feature Selection)"]
    E --> H["Arithmetic Operators"]
    E --> I["ML Estimators"]
    F --> G
    F --> H
    F --> I
    C --> J["Genetic Programming<br>Optimization"]
    E --> J
    F --> J
    J --> K["Best Pipeline"]
    
    style A fontsize:14
    style B fontsize:14
    style C fontsize:14
    style D fontsize:14
    style E fontsize:14
    style F fontsize:14
    style G fontsize:14
    style H fontsize:14
    style I fontsize:14
    style J fontsize:14
    style K fontsize:14
```

Sources: [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:32-40](), [Tutorial/5_GraphPipeline.ipynb:7-36]()

## Limitations and Experimental Status

Symbolic regression and classification in TPOT are still experimental features with several limitations:

1. **Computational Complexity**: The search space of possible equations grows exponentially with the complexity of allowed operations.

2. **Interpretability vs Complexity Trade-off**: While simple equations are easily interpretable, they may not capture complex relationships in the data.

3. **Optimization Opportunities**: There are many opportunities to improve the optimization process specifically for symbolic regression/classification.

In the future, TPOT may implement a dedicated search space class specifically for symbolic regression and classification to better address these challenges.

Sources: [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:13-15]()

## When to Use Symbolic Regression/Classification

Consider using symbolic regression or classification when:

- Interpretability is a priority for your application
- You need to understand the underlying relationship between variables
- You want to derive a mathematical formula that can be used outside of the ML framework
- The problem is potentially solvable with a relatively simple equation

For highly complex relationships with many features, traditional machine learning approaches might be more appropriate.

Sources: [Tutorial/6_Symbolic_Regression_and_Classification.ipynb:7-15]()

---

# Page: Configuration Templates

# Configuration Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tutorial/1_Using_TPOT.ipynb](Tutorial/1_Using_TPOT.ipynb)
- [Tutorial/2_Search_Spaces.ipynb](Tutorial/2_Search_Spaces.ipynb)
- [docs/contribute.md](docs/contribute.md)

</details>



## Purpose and Scope

This document describes the predefined search space templates available in TPOT and how to use them. Configuration templates provide standardized pipeline structures and component collections that TPOT can optimize over. For information about creating custom search spaces, see [Search Spaces](#3.2).

## Overview of Configuration Templates

TPOT comes with several built-in configuration templates that define different pipeline structures and component sets. These templates determine what machine learning algorithms, preprocessors, and pipeline architectures TPOT will consider during optimization.

```mermaid
flowchart TD
    User["User"] -->|"Selects"| Template["Configuration Template"]
    Template -->|"Defines"| SearchSpace["Search Space"]
    SearchSpace -->|"Used by"| TPOT["TPOT Optimizer"]
    
    subgraph "Templates"
        Linear["Linear Pipeline"]
        LinearLight["Linear-Light Pipeline"]
        Graph["Graph Pipeline"]
        GraphLight["Graph-Light Pipeline"]
        MDR["MDR Pipeline"]
    end
    
    Template --> Linear
    Template --> LinearLight
    Template --> Graph
    Template --> GraphLight
    Template --> MDR
    
    TPOT -->|"Returns"| OptimizedPipeline["Optimized Pipeline"]
```

Sources: [Tutorial/1_Using_TPOT.ipynb:202-217]()

## Built-in Configuration Templates

TPOT provides several built-in configuration templates that can be specified using the `search_space` parameter:

| Template | Description | Use Case |
|----------|-------------|----------|
| `linear` | A linear pipeline with the structure of "Selector->(transformers+Passthrough)->(classifiers/regressors+Passthrough)->final classifier/regressor" | General purpose, full-featured pipeline optimization |
| `linear-light` | Similar to `linear` but with a smaller, faster search space without inner classifiers/regressors | Quick exploration, smaller datasets |
| `graph` | A pipeline in the shape of a directed acyclic graph | Complex data transformations, allows non-linear data flow |
| `graph-light` | Similar to `graph` but with a smaller, faster search space | Quick exploration with graph structures |
| `mdr` | Specialized for genome-wide association studies (GWAS) | Genetic data analysis |

Sources: [Tutorial/1_Using_TPOT.ipynb:202-215]()

### Linear Pipeline Structure

The linear pipeline template creates a sequential pipeline with specific component types at each stage.

```mermaid
flowchart LR
    Start[("Input Data")] --> Selector["Feature Selector"]
    Selector --> TransformerLayer["Transformer Layer"]
    TransformerLayer --> InnerClassifier["Inner Classifiers/Regressors\n(Optional)"]
    InnerClassifier --> FinalEstimator["Final Classifier/Regressor"]
    FinalEstimator --> End[("Predictions")]
    
    subgraph "Transformer Layer"
        TF1["Transformer 1"]
        TF2["Transformer 2"]
        PT1["Passthrough"]
    end
    
    subgraph "Inner Classifier Layer"
        IC1["Classifier 1"]
        IC2["Classifier 2"]
        PT2["Passthrough"]
    end
```

Sources: [Tutorial/1_Using_TPOT.ipynb:202-215]()

### Graph Pipeline Structure

The graph pipeline template allows for more complex data flows than the linear pipeline.

```mermaid
flowchart TD
    Start[("Input Data")] --> FS1["Feature Selector 1"]
    Start --> FS2["Feature Selector 2"]
    FS1 --> T1["Transformer 1"]
    FS2 --> T2["Transformer 2"]
    T1 --> C1["Classifier/Regressor 1"]
    T2 --> C1
    T2 --> C2["Classifier/Regressor 2"]
    C1 --> FC["Final Classifier/Regressor"]
    C2 --> FC
    FC --> End[("Predictions")]
```

Sources: [Tutorial/1_Using_TPOT.ipynb:209-210]()

## Template Configuration Parameters

When using the built-in templates, you can customize their behavior with additional parameters:

### inner_predictors

Controls whether to include additional classifiers/regressors before the final classifier/regressor, allowing for ensembles.

- Default: `True` for regular templates, `False` for light templates
- Not used for MDR search space

```mermaid
flowchart LR
    subgraph "With inner_predictors=True"
        Data1[("Data")] --> Selector1["Selector"] 
        Selector1 --> Transformer1["Transformer"]
        Transformer1 --> InnerPredictor["Inner Predictor"]
        InnerPredictor --> FinalPredictor1["Final Predictor"]
        FinalPredictor1 --> Output1[("Output")]
    end
    
    subgraph "With inner_predictors=False"
        Data2[("Data")] --> Selector2["Selector"]
        Selector2 --> Transformer2["Transformer"]
        Transformer2 --> FinalPredictor2["Final Predictor"]
        FinalPredictor2 --> Output2[("Output")]
    end
```

Sources: [Tutorial/1_Using_TPOT.ipynb:292-299]()

### cross_val_predict_cv

Determines the number of folds to use for cross-validation predictions for inner classifiers/regressors.

- Default: `5` for regular templates, `0` for light templates
- When set to a value > 0, inner classifiers/regressors will use `sklearn.model_selection.cross_val_predict` to generate out-of-sample predictions for downstream components
- Helps prevent overfitting but increases computation time

Sources: [Tutorial/1_Using_TPOT.ipynb:300-312]()

## Using Configuration Templates

To use a built-in configuration template, simply pass its name as a string to the `search_space` parameter:

```python
# Using the linear template
classifier = TPOTClassifier(search_space="linear", generations=5, population_size=50)

# Using the graph-light template
classifier = TPOTClassifier(search_space="graph-light", generations=5, population_size=50)
```

To customize template parameters, use the `get_template_search_spaces` function:

```python
from tpot.config.template_search_spaces import get_template_search_spaces

# Customize the linear template
custom_linear = get_template_search_spaces(
    search_space="linear",
    classification=True,
    inner_predictors=True,
    cross_val_predict_cv=5
)

classifier = TPOTClassifier(search_space=custom_linear)
```

Sources: [Tutorial/1_Using_TPOT.ipynb:314-323]()

## Template Impact on Optimization

Different templates affect how TPOT optimizes pipelines:

```mermaid
flowchart TD
    User["User"] -->|"Selects Template"| TPOT["TPOT Optimization Process"]
    
    subgraph "Template Effects"
        LinearTemplate["Linear Template"] -->|"Sequential Search"| Linear["Linear Pipeline Space"]
        GraphTemplate["Graph Template"] -->|"Graph Structure Search"| Graph["Graph Pipeline Space"]
        LightTemplate["Light Templates"] -->|"Reduced Component Set"| Fast["Faster Search"]
        MDRTemplate["MDR Template"] -->|"Specialized Components"| Genetic["Genetic Analysis"]
    end
    
    TPOT --> GA["Genetic Algorithm"]
    GA -->|"Evaluates"| CV["Cross-Validation"]
    CV -->|"Results"| BestPipeline["Best Pipeline"]
    
    Linear --> GA
    Graph --> GA
    Fast --> GA
    Genetic --> GA
```

Sources: [Tutorial/1_Using_TPOT.ipynb:202-215]()

## Technical Implementation

Configuration templates in TPOT are implemented as search spaces that define the structure and component choices available for optimization.

```mermaid
classDiagram
    class SearchSpace {
        +generate() 
        +export_pipeline()
    }
    
    class TemplateSearchSpace {
        +get_template_search_spaces()
    }
    
    class ConfigSpace {
        +ConfigurationSpace
        +sample_configuration()
    }
    
    class TPOTEstimator {
        +search_space
        +fit()
        +predict()
    }
    
    TemplateSearchSpace --|> SearchSpace
    TemplateSearchSpace ..> ConfigSpace
    TPOTEstimator --> TemplateSearchSpace
    
    class SequentialPipeline {
        +pipeline_steps[]
    }
    
    class GraphPipeline {
        +root_search_space
        +inner_search_space
        +leaf_search_space
    }
    
    SequentialPipeline --|> SearchSpace
    GraphPipeline --|> SearchSpace
    TemplateSearchSpace --> SequentialPipeline
    TemplateSearchSpace --> GraphPipeline
```

Sources: [Tutorial/2_Search_Spaces.ipynb:972-1003]()

## Comparison of Templates

The choice of configuration template impacts computational requirements and the flexibility of pipeline structures:

| Template | Pipeline Structure | Component Set | Computation | Use Case |
|----------|-------------------|---------------|-------------|----------|
| `linear` | Sequential | Full | Higher | Comprehensive search |
| `linear-light` | Sequential | Reduced | Lower | Quick exploration |
| `graph` | Directed acyclic graph | Full | Highest | Complex interactions |
| `graph-light` | Directed acyclic graph | Reduced | Medium | Balanced complexity/speed |
| `mdr` | Specialized | GWAS-specific | Variable | Genetic analysis |

Sources: [Tutorial/1_Using_TPOT.ipynb:202-215]()

## Best Practices

1. **Start with light templates** for initial exploration, especially on larger datasets
2. **Use cross_val_predict_cv** with inner predictors to reduce overfitting
3. **Consider computational resources** when selecting templates - graph templates require more computation
4. **Match template to problem complexity** - simple problems may not need complex graph structures
5. **Use MDR template only for genetic data** analysis as it's specifically designed for this purpose

Sources: [Tutorial/1_Using_TPOT.ipynb:308-312](), [Tutorial/1_Using_TPOT.ipynb:202-215]()

## Conclusion

Configuration templates provide a convenient way to define the search space for TPOT's optimization process. By selecting an appropriate template, you can balance search comprehensiveness, computational requirements, and domain-specific needs. For specialized needs beyond the provided templates, custom search spaces can be created as described in [Search Spaces](#3.2).

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Tutorial/1_Using_TPOT.ipynb](Tutorial/1_Using_TPOT.ipynb)
- [Tutorial/2_Search_Spaces.ipynb](Tutorial/2_Search_Spaces.ipynb)
- [tpot/tests/test_estimators.py](tpot/tests/test_estimators.py)

</details>



This document provides comprehensive information about TPOT's Application Programming Interface (API). It covers the core estimator classes, search spaces, pipelines, scoring mechanisms, and optimization parameters. For basic usage guides, see [Basic Usage](#4).

## Core Estimator Classes

TPOT provides three main estimator classes that follow the scikit-learn estimator interface pattern:

```mermaid
classDiagram
    class TPOTEstimator {
        +search_space
        +population_size
        +generations
        +scorers
        +scorers_weights
        +other_objective_functions
        +other_objective_functions_weights
        +early_stop
        +cv
        +n_jobs
        +max_time_mins
        +max_eval_time_mins
        +random_state
        +verbose
        +fit(X, y)
        +predict(X)
        +score(X, y)
        +export_pipeline()
    }
    
    class TPOTClassifier {
        +classification = True
        +predict_proba(X)
    }
    
    class TPOTRegressor {
        +classification = False
    }
    
    TPOTEstimator <|-- TPOTClassifier
    TPOTEstimator <|-- TPOTRegressor
```

Sources: [tpot/tests/test_estimators.py:47-143]()

### TPOTEstimator

The base estimator class that handles the optimization of machine learning pipelines.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| search_space | str or SearchSpace | "linear" | The search space to use. Can be a string ("linear", "graph", "linear-light", "graph-light", "mdr") or a custom SearchSpace object. |
| population_size | int | 100 | Number of individuals in each generation. |
| generations | int | None | Number of generations to run. If None, will use early stopping or max_time_mins. |
| scorers | list or str | "accuracy" | The scoring function(s) to use. Can be a string, a scorer object, or a list. |
| scorers_weights | list | [1.0] | List of floats indicating the relative weights of each scorer. |
| classification | bool | True | Whether to use classification or regression. |
| cv | int or cross-validator | 5 | Cross-validation strategy. |
| n_jobs | int | 1 | Number of parallel jobs to run. |
| max_time_mins | float | 60.0 | Maximum number of minutes to run. |
| max_eval_time_mins | float | 5.0 | Maximum time in minutes for evaluating a single pipeline. |
| random_state | int | None | Random number seed. |
| early_stop | int | None | Number of generations without improvement after which optimization stops. |
| verbose | int | 0 | Verbosity level (0-5). |
| other_objective_functions | list | [] | Additional objective functions to evaluate pipelines. |
| other_objective_functions_weights | list | [] | Weights for additional objective functions. |
| objective_function_names | list | None | Custom names for objective functions in results. |
| bigger_is_better | bool | True | Whether higher scores are better. |
| preprocessing | bool | False | Whether to preprocess the data before optimization. |
| successive_halving | bool | False | Whether to use successive halving for pipeline evaluation. |
| successive_halving_min_resource | float | 0.125 | Minimum fraction of data to use in successive halving. |
| successive_halving_eta | int | 3 | Reduction factor for successive halving. |

#### Methods

| Method | Description |
|--------|-------------|
| fit(X, y) | Fits a pipeline on the data. |
| predict(X) | Uses the optimized pipeline to predict on new data. |
| score(X, y) | Calculates score on new data using the fitted pipeline. |
| export_pipeline() | Returns the optimized pipeline as a string. |

Sources: [tpot/tests/test_estimators.py:47-143](), [Tutorial/1_Using_TPOT.ipynb:92-132]()

### TPOTClassifier

A specialized version of TPOTEstimator for classification tasks.

#### Additional Methods

| Method | Description |
|--------|-------------|
| predict_proba(X) | Produces probability estimates for classes. |

Sources: [tpot/tests/test_estimators.py:75-77](), [Tutorial/1_Using_TPOT.ipynb:53-71]()

### TPOTRegressor

A specialized version of TPOTEstimator for regression tasks.

Sources: [tpot/tests/test_estimators.py:79-81](), [Tutorial/1_Using_TPOT.ipynb:80-88]()

## Search Space API

TPOT uses a hierarchical system of search spaces to define the machine learning pipelines that can be explored during optimization.

```mermaid
graph TD
    subgraph "Search Space Hierarchy"
        ConfigSpace["ConfigurationSpace"] -->|Used by| EstimatorNode["EstimatorNode"]
        EstimatorNode -->|Component in| PipelineSearchSpaces["Pipeline Search Spaces"]
        
        PipelineSearchSpaces -->|Types| ChoicePipeline["ChoicePipeline"]
        PipelineSearchSpaces -->|Types| SequentialPipeline["SequentialPipeline"]
        PipelineSearchSpaces -->|Types| GraphSearchPipeline["GraphSearchPipeline"]
        PipelineSearchSpaces -->|Types| DynamicLinearPipeline["DynamicLinearPipeline"]
        PipelineSearchSpaces -->|Types| UnionPipeline["UnionPipeline"]
        PipelineSearchSpaces -->|Types| DynamicUnionPipeline["DynamicUnionPipeline"]
        PipelineSearchSpaces -->|Types| TreePipeline["TreePipeline"]
        PipelineSearchSpaces -->|Types| WrapperPipeline["WrapperPipeline"]
        
        ConfigSpace -->|Contains| HyperparameterRanges["Hyperparameter Ranges"]
        HyperparameterRanges -->|Types| Integer["Integer"]
        HyperparameterRanges -->|Types| Float["Float"]
        HyperparameterRanges -->|Types| Categorical["Categorical"]
    end
```

Sources: [Tutorial/2_Search_Spaces.ipynb:16-64](), [Tutorial/2_Search_Spaces.ipynb:968-1004]()

### ConfigurationSpace

The foundational component for defining hyperparameter search spaces, using the ConfigSpace package.

```python
from ConfigSpace import ConfigurationSpace, Integer, Float, Categorical

# Example configuration space for RandomForest
rf_configspace = ConfigurationSpace(
    space = {
        'n_estimators': 128,
        'max_features': (0.01, 1),
        'criterion': ['gini', 'entropy'],
        'min_samples_split': (2, 20),
        'min_samples_leaf': (1, 20),
        'bootstrap': [True, False],
    }
)
```

Sources: [Tutorial/2_Search_Spaces.ipynb:30-97]()

### Node Search Spaces

| Search Space | Description |
|--------------|-------------|
| EstimatorNode | Defines a search space for a single scikit-learn estimator with configurable hyperparameters. |
| GeneticFeatureSelectorNode | Uses evolutionary algorithms to select the best features. |
| FSSNode | Feature Set Selector Node that selects from predefined subsets of features. |

Sources: [Tutorial/2_Search_Spaces.ipynb:978-983]()

### Pipeline Search Spaces

| Search Space | Description |
|--------------|-------------|
| ChoicePipeline | Selects one search space from a list of options. |
| SequentialPipeline | Creates a fixed-length pipeline with each step from a corresponding search space. |
| DynamicLinearPipeline | Creates a variable-length linear pipeline from a single search space. |
| UnionPipeline | Combines multiple estimators using scikit-learn's FeatureUnion. |
| DynamicUnionPipeline | Creates a variable-size FeatureUnion from a single search space. |
| TreePipeline | Generates a tree-structured pipeline similar to the original TPOT. |
| GraphSearchPipeline | Creates a directed acyclic graph of components. |
| WrapperPipeline | Wraps a scikit-learn estimator with meta-estimators like BaggingClassifier. |

Sources: [Tutorial/2_Search_Spaces.ipynb:988-1003]()

## Template Search Spaces

TPOT provides predefined template search spaces for common pipeline configurations.

```mermaid
graph TD
    subgraph "Template Search Spaces"
        TemplateSearchSpaces["get_template_search_spaces()"] -->|Options| Linear["linear"]
        TemplateSearchSpaces -->|Options| LinearLight["linear-light"]
        TemplateSearchSpaces -->|Options| Graph["graph"]
        TemplateSearchSpaces -->|Options| GraphLight["graph-light"]
        TemplateSearchSpaces -->|Options| MDR["mdr"]
        
        Linear -->|Structure| LinearStruct["Selector -> (Transformer+Passthrough) -> (Classifier/Regressor+Passthrough) -> Final Estimator"]
        LinearLight -->|Structure| LinearLightStruct["Selector -> (Transformer+Passthrough) -> Final Estimator"]
        Graph -->|Structure| GraphStruct["Directed Acyclic Graph Pipeline"]
        GraphLight -->|Structure| GraphLightStruct["Simplified DAG Pipeline"]
        MDR -->|Structure| MDRStruct["Feature Selection + Multifactor Dimensionality Reduction"]
    end
```

Sources: [Tutorial/1_Using_TPOT.ipynb:203-217]()

### Template Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| search_space | str | "linear" | Which template to use ("linear", "linear-light", "graph", "graph-light", "mdr"). |
| classification | bool | True | Whether to use classification or regression components. |
| inner_predictors | bool | None | Whether to include inner classifiers/regressors. Defaults to False for "light" templates, True otherwise. |
| cross_val_predict_cv | int | None | Number of folds for cross_val_predict. Defaults to 0 for "light" templates, 5 otherwise. |
| get_search_space_params | dict | {} | Additional parameters to pass to get_search_space. |

Sources: [Tutorial/1_Using_TPOT.ipynb:280-304]()

## Scoring and Objective Functions API

TPOT supports both standard scoring functions and custom objective functions for evaluating pipelines.

```mermaid
graph TD
    subgraph "Evaluation System"
        TPOTEstimator -->|Parameters| Scorers["scorers"]
        TPOTEstimator -->|Parameters| ScorersWeights["scorers_weights"]
        TPOTEstimator -->|Parameters| OtherObjectives["other_objective_functions"]
        TPOTEstimator -->|Parameters| OtherObjectivesWeights["other_objective_functions_weights"]
        
        Scorers -->|Evaluates| FittedEstimator["Fitted Estimator"]
        OtherObjectives -->|Evaluates| UnfittedEstimator["Unfitted Estimator"]
        
        FittedEstimator -->|Combined with| ScorersWeights
        UnfittedEstimator -->|Combined with| OtherObjectivesWeights
        
        ScorersWeights -->|Contributes to| FinalFitness["Final Fitness Score"]
        OtherObjectivesWeights -->|Contributes to| FinalFitness
    end
```

Sources: [Tutorial/1_Using_TPOT.ipynb:138-182]()

### Scorers

Functions that evaluate fitted estimators during cross-validation.

| Function | Description |
|----------|-------------|
| Standard scikit-learn scorers | Any scorer from sklearn.metrics.get_scorer() |
| tpot.objectives.complexity_scorer | Estimates the number of learned parameters in the pipeline |

Sources: [Tutorial/1_Using_TPOT.ipynb:172-174]()

### Other Objective Functions

Functions that evaluate entire pipelines outside of cross-validation.

| Function | Description |
|----------|-------------|
| tpot.objectives.average_path_length | Computes average shortest path from nodes to root estimator |
| tpot.objectives.number_of_leaves_objective | Calculates number of leaf nodes in a GraphPipeline |
| tpot.objectives.number_of_nodes_objective | Counts total nodes in a pipeline |

Sources: [Tutorial/1_Using_TPOT.ipynb:176-182]()

### Multi-Objective Optimization

To use multiple objectives, provide lists of functions and weights:

```python
# Example with two scorers
est = tpot.TPOTClassifier(
    scorers=['roc_auc_ovr', tpot.objectives.complexity_scorer],
    scorers_weights=[1, -1],
    # other parameters...
)

# Example with scorer and additional objective
est = tpot.TPOTClassifier(
    scorers=['roc_auc_ovr'],
    scorers_weights=[1],
    other_objective_functions=[tpot.objectives.number_of_leaves_objective],
    other_objective_functions_weights=[-1],
    # other parameters...
)
```

Sources: [Tutorial/1_Using_TPOT.ipynb:150-162]()

## Optimization Parameters API

TPOT uses genetic programming for pipeline optimization, controllable through various parameters.

```mermaid
graph TD
    subgraph "Optimization Process"
        Init["Initialize Population"] -->|Size controlled by| PopSize["population_size"]
        Init -->|Random seed| RandomState["random_state"]
        
        Init --> Evaluate["Evaluate Pipelines"]
        Evaluate -->|Cross validation| CV["cv"]
        Evaluate -->|Parallelization| NJobs["n_jobs"]
        Evaluate -->|Time limit per pipeline| MaxEvalTime["max_eval_time_mins"]
        
        Evaluate --> Select["Selection"]
        Select -->|No improvement for n generations| EarlyStop["early_stop"]
        
        Select --> Evolve["Evolve (Mutation/Crossover)"]
        Evolve --> NextGen["Next Generation"]
        
        NextGen -->|Repeat for n generations| Evaluate
        NextGen -->|Or until time limit| MaxTime["max_time_mins"]
        
        Evaluate -->|Optional| SH["successive_halving"]
        SH -->|Efficiency parameters| SHParams["min_resource, eta"]
    end
```

Sources: [Tutorial/1_Using_TPOT.ipynb:329-342]()

### Termination Conditions

TPOT will stop optimization when any of these conditions are met:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| max_time_mins | float | 60.0 | Maximum runtime in minutes. |
| early_stop | int | None | Stop if no improvement for this many generations. |
| generations | int | None | Maximum number of generations to run. |

Sources: [Tutorial/1_Using_TPOT.ipynb:329-338]()

### Successive Halving

An optional technique to efficiently evaluate pipelines:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| successive_halving | bool | False | Whether to use successive halving. |
| successive_halving_min_resource | float | 0.125 | Minimum fraction of data to use. |
| successive_halving_eta | int | 3 | Reduction factor between rounds. |

### Parallelization

TPOT uses Dask for parallel processing:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| n_jobs | int | 1 | Number of parallel jobs. |
| use_dask | bool | True | Whether to use Dask for parallelization. |
| dask_client | Client | None | Optional custom Dask client. |

Sources: [Tutorial/1_Using_TPOT.ipynb:345-348]()

## Best Practices

### Script Protection

When running TPOT from a Python script, always protect your code with `if __name__ == "__main__":` to avoid issues with Dask parallelization:

```python
# my_analysis.py
import tpot

if __name__ == "__main__":
    X, y = load_my_data()
    est = tpot.TPOTClassifier()
    est.fit(X, y)
    # rest of analysis
```

Sources: [README.md:147-161]()

### Custom Objective Functions

When designing custom objective functions, avoid global variables and use partial functions or lambdas with default arguments:

```python
# Good practice
from functools import partial

def foo_scorer(est, X, y):
    return my_scorer(est, X, y)

if __name__=='__main__':
    X = [[1,2],[4,5]]
    y = [0,1]
    final_scorer = partial(foo_scorer, X=X, y=y)
```

Sources: [README.md:177-188]()

### Preprocessing

When using `preprocessing=True`, TPOT will:
1. Impute missing values
2. One-hot encode categorical features
3. Standardize the data

Note that preprocessing is currently applied to the entire training set before CV splitting.

Sources: [README.md:215-215]()

---

# Page: Contributing to TPOT

# Contributing to TPOT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [docs/assets/favicon.ico](docs/assets/favicon.ico)
- [docs/contribute.md](docs/contribute.md)
- [docs/requirements_docs.txt](docs/requirements_docs.txt)
- [docs/scripts/build_mkdocs.sh](docs/scripts/build_mkdocs.sh)

</details>



This page provides a comprehensive guide for developers who want to contribute to the TPOT (Tree-based Pipeline Optimization Tool) project. It covers the development setup, contribution workflow, documentation system, and code standards.

For installation instructions, see [Installation & Setup](#2).

## Table of Contents

## Project Layout and Structure

The TPOT repository is organized with a clear structure to help contributors navigate the codebase effectively.

```mermaid
graph TD
    subgraph "Repository Structure"
        Main["main branch"]
        Dev["development branch"]
        
        Main --- |"Stable release"| MainCode["TPOT code"]
        Dev --- |"Development version"| DevCode["TPOT code"]
        
        subgraph "Directory Structure"
            Code["tpot/ (Main code)"]
            Docs["docs/ (Documentation)"]
            DocsSrc["docs_sources/ (Doc sources)"]
            Tests["tests.py (Unit tests)"]
            Images["images/ (Documentation images)"]
            Tutorials["tutorials/ (TPOT tutorials)"]
        end
    end
```

Sources: [docs/contribute.md:9-22]()

Key directories include:

- `tpot/`: Contains all source code for the TPOT package
- `docs_sources/`: Documentation source files
- `docs/`: Generated documentation files
- `tests.py`: Unit tests for TPOT
- `images/`: Documentation images
- `tutorials/`: Tutorial notebooks and examples

**Note**: All code changes should be sent to the `development` branch, while the `main` branch contains the latest stable release.

## Contribution Workflow

Contributing to TPOT follows a standard GitHub fork-and-pull-request workflow.

```mermaid
flowchart TD
    User["Contributor"] -->|"1. Fork"| Fork["Personal Fork"]
    Fork -->|"2. Clone"| Local["Local Repository"]
    Local -->|"3. Create branch"| Branch["my-contribution branch"]
    Branch -->|"4. Make changes"| Changes["Code Changes"]
    Changes -->|"5. Run tests"| Test["pytest"]
    Test -->|"6. Commit"| Commit["Git Commit"]
    Commit -->|"7. Push"| Push["Push to Fork"]
    Push -->|"8. Create PR to dev branch"| PR["Pull Request"]
    PR -->|"9. CI tests run"| CI["Continuous Integration"]
    CI -->|"10. Maintainer review"| Review["Code Review"]
    Review -->|"11. Merge"| Merge["Merge to development"]
```

Sources: [docs/contribute.md:23-66]()

### Step-by-Step Contribution Guide

1. **Fork the repository**: Go to the [TPOT repository](https://github.com/EpistasisLab/tpot) and click the "Fork" button to create your own copy.

2. **Clone your fork**:
   ```bash
   git clone git@github.com:YourUsername/tpot.git
   cd tpot
   ```

3. **Create a branch for your changes**:
   ```bash
   git checkout -b my-contribution
   ```

4. **Set up your development environment**: Ensure you're working in a virtual environment without TPOT installed:
   ```bash
   conda create -n tpot-dev python=3.10
   conda activate tpot-dev
   pip install pytest
   ```

5. **Make your changes**: Implement your feature or fix the bug.

6. **Run tests**: Ensure all tests pass before submitting your changes:
   ```bash
   pytest
   ```

7. **Commit and push your changes**:
   ```bash
   git add modified_files
   git commit -m "Description of changes"
   git push -u origin my-contribution
   ```

8. **Create a pull request**: Go to your fork on GitHub and click "Pull Request" to submit your changes to the `dev` branch (not `main`).

Sources: [docs/contribute.md:23-66]()

## Pre-submission Checklist

Before submitting your pull request, ensure you've completed these steps:

- [ ] Updated documentation for any changes
- [ ] Updated the README if necessary
- [ ] Added or updated unit tests
- [ ] Added proper docstrings and comments to your code
- [ ] Verified that any new dependencies are easy to install via pip or Anaconda

Sources: [docs/contribute.md:67-93]()

## Documentation System

TPOT uses MkDocs with the Material theme for documentation, with automated builds via GitHub Actions.

```mermaid
flowchart TD
    subgraph "Documentation System"
        Sources["Documentation Sources"]
        Scripts["Build Scripts"]
        Config["MkDocs Configuration"]
        GHActions["GitHub Actions Workflow"]
        
        Sources -->|"build_docs_sources.sh"| ProcessedSources["Processed Sources"]
        ProcessedSources -->|"build_mkdocs.sh"| Config
        Config -->|"mike deploy"| Deployment["Documentation Deployment"]
        GHActions -->|"Triggers on push to main"| BuildProcess["Documentation Build Process"]
        BuildProcess --> Scripts
        Scripts --> Deployment
    end
    
    subgraph "Documentation Tools"
        MkDocs["MkDocs"]
        Material["Material Theme"]
        Mike["Mike (versioning)"]
        Jupyter["MkDocs-Jupyter"]
        Docstrings["MkDocstrings"]
        
        MkDocs --- Material
        MkDocs --- Mike
        MkDocs --- Jupyter
        MkDocs --- Docstrings
    end
    
    Deployment -->|"Published to"| GHPages["GitHub Pages"]
```

Sources: [.github/workflows/docs.yml:1-77](), [docs/scripts/build_mkdocs.sh:1-130](), [docs/requirements_docs.txt:1-10]()

### Documentation Dependencies

The documentation system requires several Python packages:

- `mkdocs`: Documentation generator
- `mkdocs-material`: Material theme for MkDocs
- `mike`: Versioning for MkDocs
- `mkdocs-jupyter`: Jupyter notebook integration
- `mkdocstrings`: API documentation from docstrings
- `nbconvert`: Convert Jupyter notebooks to HTML

Sources: [docs/requirements_docs.txt:1-10]()

### Documentation Workflow

1. Documentation source files are stored in `docs_sources/`
2. When changes are pushed to the `main` branch, GitHub Actions triggers the documentation build
3. The build process:
   - Installs dependencies
   - Processes documentation sources
   - Builds the MkDocs configuration
   - Deploys the latest documentation
   - Sets up version aliases

Sources: [.github/workflows/docs.yml:1-77]()

## Writing Documentation

When contributing to TPOT, follow these documentation standards:

1. **API Documentation**: Use NumPy-style docstrings for classes and functions:
   ```python
   def function_name(param1, param2):
       """Short description of function.
       
       Longer description explaining details.
       
       Parameters
       ----------
       param1 : type
           Description of parameter
       param2 : type
           Description of parameter
           
       Returns
       -------
       return_type
           Description of return value
       """
   ```

2. **Tutorials**: Create Jupyter notebooks in the `tutorials/` directory for examples and use cases.

3. **General Documentation**: Add markdown files to `docs_sources/` for conceptual documentation.

## Code Standards

When contributing to TPOT:

1. **Code Style**: Follow PEP 8 guidelines for Python code.

2. **Testing**: Add unit tests for new features or bug fixes.

3. **Dependencies**: Minimize external dependencies; ensure they are widely available and easy to install.

4. **Compatibility**: Ensure compatibility with scikit-learn and keep interfaces consistent with scikit-learn standards.

## Release Process

TPOT releases follow this general workflow:

1. Features and fixes are developed on the `development` branch
2. When ready for release, changes are merged to the `main` branch
3. Documentation is updated and deployed
4. A new version tag is created and the package is published to PyPI

## Getting Help

If you need help or have questions about contributing to TPOT:

1. Check existing issues on the [GitHub repository](https://github.com/EpistasisLab/tpot/issues)
2. Create a new issue for specific questions
3. Reach out to the maintainers through GitHub

Sources: [docs/contribute.md:1-94]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tutorial/3_Feature_Set_Selector.ipynb](Tutorial/3_Feature_Set_Selector.ipynb)
- [docs/contribute.md](docs/contribute.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides comprehensive instructions for setting up a development environment for TPOT (Tree-based Pipeline Optimization Tool). The guide is intended for contributors who want to modify, extend, or fix bugs in the TPOT codebase. For information about regular installation for users, see [Installation & Setup](#2).

Sources: [docs/contribute.md:1-7]()

## Development Environment Requirements

Before setting up your development environment, ensure your system meets the following requirements:

- Python version >=3.10, <3.12 (for compatibility with ConfigSpace)
- Git for version control
- A GitHub account (for forking and submitting pull requests)

Sources: [setup.py:16]()

## Development Workflow Overview

The following diagram illustrates the typical workflow for contributing to TPOT:

```mermaid
flowchart TD
    subgraph "Setup Phase"
        A["Fork Repository"] --> B["Clone Repository"]
        B --> C["Create Development Branch"]
        C --> D["Setup Development Environment"]
    end
    
    subgraph "Development Phase"
        D --> E["Make Code Changes"]
        E --> F["Run Tests"]
        F -->|"Tests Pass"| G["Commit Changes"]
        F -->|"Tests Fail"| E
        G --> H["Push to GitHub"]
        H --> I["Create Pull Request"]
    end
    
    subgraph "Review Phase"
        I --> J["CI Checks"]
        J --> K["Maintainer Review"]
        K -->|"Changes Requested"| E
        K -->|"Approved"| L["Merged to Dev"]
    end
```

Sources: [docs/contribute.md:23-66]()

## Repository Structure

Understanding the project structure is important before making contributions.

```mermaid
graph TD
    root["TPOT Repository"] --> main["Main Branch<br>(Stable Release)"]
    root --> dev["Development Branch<br>(Work in Progress)"]
    
    root --> tpot_dir["tpot/<br>(Source Code)"]
    root --> docs_dir["docs_sources/<br>(Documentation)"]
    root --> images_dir["images/<br>(Documentation Images)"]
    root --> tutorials_dir["tutorials/<br>(Tutorial Notebooks)"]
    root --> tests["tests.py<br>(Unit Tests)"]

    tpot_dir --> tpot_estimator["tpot/tpot_estimator/<br>(Core Estimator)"]
    tpot_dir --> search_spaces["tpot/search_spaces/<br>(Pipeline Configurations)"]
    tpot_dir --> builtin_modules["tpot/builtin_modules/<br>(Operators & Primitives)"]
    tpot_dir --> config["tpot/config/<br>(Configuration Templates)"]
    tpot_dir --> objectives["tpot/objectives/<br>(Scoring Functions)"]
```

Sources: [docs/contribute.md:9-21]()

## Step-by-Step Setup Guide

### 1. Fork and Clone the Repository

First, fork the TPOT repository on GitHub, then clone your fork:

```bash
git clone git@github.com:YourUsername/tpot.git
cd tpot
```

Sources: [docs/contribute.md:29-37]()

### 2. Create a Development Branch

Always create a new branch for your contributions:

```bash
git checkout -b my-contribution
```

Sources: [docs/contribute.md:38-41]()

### 3. Set Up Your Python Environment

It's recommended to use a virtual environment for TPOT development. You can use conda or venv to create an isolated environment.

#### Using Conda

```bash
conda create -n tpot-dev python=3.10
conda activate tpot-dev
```

#### Using venv

```bash
python -m venv tpot-dev
source tpot-dev/bin/activate  # On Windows: tpot-dev\Scripts\activate
```

Sources: [docs/contribute.md:42-45](), [setup.py:16]()

### 4. Install Development Dependencies

Install the required dependencies for development, but do not install TPOT itself (since you'll be working with the local development version):

```bash
# Install dependencies
pip install -r requirements.txt  # If available
# Or install from setup.py
pip install -e .
```

You should also install pytest for running tests:

```bash
pip install pytest
```

A list of the primary dependencies includes:

| Dependency | Version | Purpose |
|------------|---------|---------|
| numpy | ==1.26.4 | Numerical computations |
| scipy | >=1.3.1 | Scientific computing |
| scikit-learn | >=1.4.2,<1.6 | Machine learning algorithms |
| pandas | >=2.2.0 | Data manipulation |
| dask | >=2024.4.2 | Parallel computing |
| distributed | >=2024.4.2 | Distributed computing |
| configspace | >=1.1.1 | Parameter space definition |
| joblib | >=1.1.1 | Parallel execution |
| xgboost | >=1.7.0 | Gradient boosting |
| lightgbm | >=3.3.3 | Gradient boosting |

Sources: [setup.py:29-51](), [docs/contribute.md:44-45]()

### 5. Optional Dependencies

TPOT also has optional dependencies that you may want to install for specific functionality:

```bash
# For feature selection
pip install scikit-mdr>=0.4.4 skrebate>=0.3.4

# For Intel-optimized scikit-learn
pip install scikit-learn-intelex>=2023.2.1

# For AMLTK integration
pip install amltk>=1.12.1
```

Sources: [setup.py:53-58]()

## Running Tests

Tests ensure that your changes don't break existing functionality. Navigate to the TPOT directory and run:

```bash
pytest
```

Make sure all tests pass before submitting a pull request.

Sources: [docs/contribute.md:49-52]()

## Code Contribution Workflow

After making your changes:

1. Add and commit your changes:
   ```bash
   git add modified_files
   git commit -m "Description of changes"
   ```

2. Push to your fork:
   ```bash
   git push -u origin my-contribution
   ```

3. Create a pull request to the `dev` branch (not `main`) on the TPOT repository.

Sources: [docs/contribute.md:53-66]()

## Development Environment Components

The following diagram shows the key components of the TPOT development environment and how they interact:

```mermaid
graph TD
    subgraph "Development Environment"
        DevEnv["Python Environment<br>(3.10-3.11)"]
        DevSrc["Source Code<br>(Local Clone)"]
        DevTests["Test Suite<br>(pytest)"]
        DevDocs["Documentation<br>(Markdown)"]
    end

    subgraph "External Tools"
        Git["Git Version Control"]
        GitHub["GitHub Repository"]
        CI["CI/CD Pipeline"]
    end

    subgraph "Python Dependencies"
        CoreDeps["Core Dependencies<br>(numpy, sklearn, etc.)"]
        OptDeps["Optional Dependencies<br>(skrebate, mdr, etc.)"]
        DevTools["Development Tools<br>(pytest)"]
    end

    DevEnv --- CoreDeps
    DevEnv --- OptDeps
    DevEnv --- DevTools
    
    DevSrc --- Git
    Git --- GitHub
    GitHub --- CI
    
    DevSrc --- DevTests
    DevSrc --- DevDocs
```

Sources: [setup.py:29-58](), [docs/contribute.md:1-94]()

## Development Guidelines and Best Practices

When contributing to TPOT, follow these guidelines:

### Code Style and Documentation

- Document code with docstrings and appropriate comments
- Update documentation for any changes made
- Update unit tests to cover new functionality

### Dependency Management

- Avoid adding dependencies that are difficult to install
- Ensure compatibility with pip and conda installation methods

### Pull Request Process

- Make sure CI tests pass
- Address code quality issues
- Respond to review comments

Sources: [docs/contribute.md:67-94]()

## Contribution Checklist

Before submitting your pull request, ensure you've completed the following:

- [ ] Updated documentation to reflect changes
- [ ] Updated README if necessary
- [ ] Updated or added unit tests
- [ ] Properly commented code with docstrings
- [ ] Verified new dependencies are easy to install

Sources: [docs/contribute.md:67-94]()

## Troubleshooting

### Common Issues

#### Python Version Compatibility

TPOT requires Python 3.10-3.11 for development. If you encounter errors related to Python versions, ensure you're using a compatible version.

#### ConfigSpace Compatibility

The ConfigSpace library used by TPOT has specific version requirements. If you encounter errors related to ConfigSpace, ensure you're using a compatible version.

#### Test Failures

If tests fail, the output from pytest will help identify the issue. Fix the failing tests before proceeding with your contribution.

Sources: [setup.py:16]()

## Conclusion

Following this development setup guide will help you get started contributing to TPOT. Remember to direct all pull requests to the `dev` branch rather than `main`, and ensure your code passes all tests before submission.

For additional questions, consult the [GitHub repository](https://github.com/EpistasisLab/tpot) or open an issue to get help from the maintainers.

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [docs/assets/favicon.ico](docs/assets/favicon.ico)
- [docs/requirements_docs.txt](docs/requirements_docs.txt)
- [docs/scripts/build_mkdocs.sh](docs/scripts/build_mkdocs.sh)

</details>



## Purpose and Scope

This document describes the TPOT documentation system, including the tools, workflow, and processes used to build, maintain, and deploy the project's documentation. The documentation system is designed to automatically generate and publish comprehensive technical documentation for TPOT users and contributors.

Sources: [.github/workflows/docs.yml:1-77](), [docs/scripts/build_mkdocs.sh:1-130]()

## Documentation Technology Stack

TPOT uses a modern documentation stack centered around MkDocs with several extensions and customizations. The primary technologies include:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| MkDocs | Documentation framework | Core documentation generator |
| Material for MkDocs | Theme | Provides responsive, modern UI |
| MkDocStrings | API documentation | Auto-generates API docs from docstrings |
| Mike | Versioning | Manages multiple documentation versions |
| GitHub Actions | CI/CD | Automates documentation builds and deployment |
| Jupyter Notebooks | Tutorials | Embeds interactive examples |

Sources: [docs/requirements_docs.txt:1-9](), [.github/workflows/docs.yml:18-35]()

## Documentation Architecture

The following diagram illustrates the overall architecture of TPOT's documentation system:

```mermaid
flowchart TD
    subgraph "Source Files"
        MDFiles["Markdown Files"]
        JupyterNotebooks["Jupyter Notebooks"]
        PythonSource["Python Source Code"]
        ConfigYAML["Configuration Files"]
    end

    subgraph "Build Tools"
        MkDocs["MkDocs"]
        MkDocsMaterial["Material Theme"]
        MkDocStrings["MkDocStrings"]
        MkDocsJupyter["MkDocs Jupyter"]
        Mike["Mike Versioning"]
        BuildScripts["Build Scripts"]
    end

    subgraph "CI/CD"
        GHActions["GitHub Actions"]
    end

    subgraph "Output"
        HTMLDocs["HTML Documentation"]
        VersionedDocs["Versioned Documentation"]
        GHPages["GitHub Pages"]
    end

    MDFiles --> MkDocs
    JupyterNotebooks --> MkDocsJupyter
    PythonSource --> MkDocStrings
    ConfigYAML --> MkDocs
    
    MkDocs --> HTMLDocs
    MkDocsMaterial --> HTMLDocs
    MkDocStrings --> HTMLDocs
    MkDocsJupyter --> HTMLDocs
    
    HTMLDocs --> Mike
    Mike --> VersionedDocs
    BuildScripts --> MkDocs
    
    GHActions --> BuildScripts
    VersionedDocs --> GHPages
```

Sources: [.github/workflows/docs.yml:47-76](), [docs/scripts/build_mkdocs.sh:3-76]()

## Documentation Directory Structure

The documentation system uses the following directory structure:

```mermaid
flowchart TD
    DocsRoot["docs/"]
    Assets["docs/assets/"]
    Scripts["docs/scripts/"]
    Tutorial["docs/Tutorial/"]
    Documentation["docs/documentation/"]
    TpotAPI["docs/tpot_api/"]
    
    DocsRoot --> Assets
    DocsRoot --> Scripts
    DocsRoot --> Tutorial
    DocsRoot --> Documentation
    DocsRoot --> TpotAPI
    
    Assets --> Favicon["favicon.ico"]
    Assets --> Logo["tpot-logo.jpg"]
    Assets --> CSS["css/extra.css"]
    
    Scripts --> BuildMkdocs["build_mkdocs.sh"]
    Scripts --> BuildSources["build_docs_sources.sh"]
    
    TpotAPI --> Estimator["estimator.md"]
    TpotAPI --> Classifier["classifier.md"]
    TpotAPI --> Regressor["regressor.md"]
    
    Tutorial --> Notebooks["*.ipynb"]
    
    Documentation --> SubfoldersMD["Nested structure \nof .md files"]
```

Sources: [docs/scripts/build_mkdocs.sh:78-111](), [.github/workflows/docs.yml:47-48]()

## Documentation Build Process

The documentation build process is automated using GitHub Actions and a series of build scripts. The process involves several key steps:

```mermaid
sequenceDiagram
    participant Repo as "GitHub Repository"
    participant Actions as "GitHub Actions"
    participant BuildScripts as "Build Scripts"
    participant MkDocs as "MkDocs + Extensions"
    participant GHPages as "GitHub Pages"
    
    Repo->>Actions: Push to main branch
    
    Actions->>Actions: Set up Python 3.10
    Actions->>Actions: Install dependencies
    
    Actions->>BuildScripts: Run build_docs_sources.sh
    BuildScripts->>MkDocs: Generate documentation sources
    
    Actions->>BuildScripts: Run build_mkdocs.sh
    BuildScripts->>MkDocs: Generate mkdocs.yml
    
    Actions->>MkDocs: Deploy latest docs with mike
    MkDocs->>GHPages: Push to gh-pages branch
    
    Actions->>MkDocs: Deploy archived docs with mike
    MkDocs->>GHPages: Push to gh-pages branch
    
    Actions->>MkDocs: Set default version to latest
    MkDocs->>GHPages: Update version aliases
    
    Actions->>MkDocs: Create alias "stable" for latest
    MkDocs->>GHPages: Update version aliases
```

Sources: [.github/workflows/docs.yml:14-77]()

## Documentation Configuration

The documentation configuration is generated dynamically by the `build_mkdocs.sh` script. This script creates the `mkdocs.yml` file with all necessary settings for the documentation build.

Key configuration components include:

1. Site metadata (name, URL, repository)
2. Theme configuration (Material)
3. Plugin configuration (MkDocStrings, Jupyter, etc.)
4. Navigation structure
5. Markdown extensions

The script also dynamically builds the navigation structure by scanning the `docs/` directory for markdown files and Jupyter notebooks.

Sources: [docs/scripts/build_mkdocs.sh:3-76](), [docs/scripts/build_mkdocs.sh:78-130]()

## Documentation Versioning Strategy

TPOT uses the `mike` tool to manage documentation versions. The versioning strategy includes:

1. **Latest**: The documentation for the current development version
2. **Stable**: An alias for the latest version
3. **Archived**: Documentation for older versions

The workflow automatically deploys the latest documentation when changes are pushed to the main branch.

```mermaid
flowchart LR
    User["User"]
    
    subgraph "Documentation Versions"
        Latest["Latest (Default)"]
        Stable["Stable (Alias)"]
        Archived["Archived"]
    end
    
    subgraph "Documentation Sources"
        MainSource["Main Branch Source"]
        ArchiveSource["Archived Source"]
    end
    
    User --> Latest
    User --> Stable
    User --> Archived
    
    MainSource --> Latest
    MainSource --> Stable
    ArchiveSource --> Archived
```

Sources: [.github/workflows/docs.yml:62-76]()

## API Documentation Generation

TPOT uses MkDocStrings to automatically generate API documentation from Python docstrings. The API documentation is structured around the main TPOT classes:

```mermaid
flowchart TD
    subgraph "TPOT API Documentation"
        TPOTEstimator["TPOTEstimator"]
        TPOTClassifier["TPOTClassifier"]
        TPOTRegressor["TPOTRegressor"]
    end
    
    subgraph "Python Source"
        EstimatorSource["tpot/estimator.py"]
        ClassifierSource["tpot/classifier.py"]
        RegressorSource["tpot/regressor.py"]
    end
    
    subgraph "Documentation Files"
        EstimatorDoc["docs/tpot_api/estimator.md"]
        ClassifierDoc["docs/tpot_api/classifier.md"]
        RegressorDoc["docs/tpot_api/regressor.md"]
    end
    
    EstimatorSource --> MkDocStrings["MkDocStrings"]
    ClassifierSource --> MkDocStrings
    RegressorSource --> MkDocStrings
    
    MkDocStrings --> EstimatorDoc
    MkDocStrings --> ClassifierDoc
    MkDocStrings --> RegressorDoc
    
    EstimatorDoc --> TPOTEstimator
    ClassifierDoc --> TPOTClassifier
    RegressorDoc --> TPOTRegressor
```

Sources: [docs/scripts/build_mkdocs.sh:77-81]()

## How to Contribute to Documentation

To contribute to TPOT's documentation, you can:

1. Add or update markdown files in the `docs/` directory
2. Update Python docstrings in the source code
3. Add Jupyter notebook tutorials in the `docs/Tutorial/` directory

When changes are pushed to the main branch, the GitHub Actions workflow will automatically build and deploy the updated documentation.

For more detailed information on setting up a development environment for TPOT, see [Development Setup](#8.1).

Sources: [.github/workflows/docs.yml:3-6]()

## Documentation Deployment Process

The documentation is deployed to GitHub Pages using the following process:

1. The GitHub Actions workflow is triggered on pushes to the main branch
2. The workflow sets up Python and installs dependencies
3. It runs the build scripts to generate documentation sources and configuration
4. It uses `mike` to deploy the latest and archived documentation versions
5. It sets the default version to "latest" and creates an alias "stable" for the latest version
6. The documentation is published to the gh-pages branch and available at the GitHub Pages URL

Sources: [.github/workflows/docs.yml:55-77]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/publish_package.yml](.github/workflows/publish_package.yml)
- [LICENSE](LICENSE)
- [docs/requirements_docs.txt](docs/requirements_docs.txt)

</details>



This document describes the process for creating and publishing new TPOT releases. It covers version management, package building, and documentation updates. For information about setting up a development environment, see [Development Setup](#8.1).

## Overview of the Release Process

The TPOT release process combines manual preparation steps with automated workflows that handle package publication and documentation deployment. The process ensures that each release is properly versioned, tested, documented, and made available to users through PyPI.

```mermaid
flowchart TD
    Dev["Developer"] --> CodeUpdate["Update codebase"]
    CodeUpdate --> VersionUpdate["Update __version__ in tpot/__init__.py"]
    VersionUpdate --> TestCode["Run tests"]
    TestCode --> PushChanges["Push changes to GitHub"]
    PushChanges --> CreateRelease["Create GitHub Release"]
    
    CreateRelease --> PyPIAction["Triggers publish_package.yml workflow"]
    PushChanges --> DocsAction["Triggers docs.yml workflow"]
    
    PyPIAction --> BuildPackage["Build package with setup.py"]
    BuildPackage --> PublishPyPI["Publish to PyPI with twine"]
    
    DocsAction --> BuildDocs["Build docs with mkdocs"]
    BuildDocs --> PublishDocs["Publish docs to gh-pages with mike"]
```

Sources: [.github/workflows/publish_package.yml](), [.github/workflows/docs.yml]()

## Version Management

Each TPOT release is identified by a version number following semantic versioning principles (MAJOR.MINOR.PATCH):

- MAJOR: Incompatible API changes
- MINOR: Backward-compatible functionality additions
- PATCH: Backward-compatible bug fixes

The version is stored in two primary locations:

1. `tpot/__init__.py` - Contains the `__version__` variable that defines the current version
2. `setup.py` - References the version for package building

When preparing a release, you must update the version number in these locations to reflect the new release.

## Release Preparation Steps

1. **Update the codebase** with all intended changes for the release
2. **Update the version number** in the required locations
3. **Update documentation** to reflect new features or changes
4. **Run the test suite** to ensure everything works correctly
5. **Create a changelog entry** detailing the changes in this release
6. **Push all changes** to the GitHub repository
7. **Create a new release** through the GitHub interface:
   - Click on "Releases" in the repository
   - Click "Draft a new release"
   - Enter the tag version (e.g., "v0.12.0")
   - Add a release title and description
   - Publish the release

## Automated Workflows

TPOT uses GitHub Actions to automate the release process after the manual steps are completed.

```mermaid
graph LR
    subgraph "Source Files"
        VersionFile["tpot/__init__.py\n(__version__ variable)"]
        SetupFile["setup.py\n(package configuration)"]
    end
    
    subgraph "GitHub Workflows"
        PublishFlow[".github/workflows/publish_package.yml\n(PyPI Publication)"]
        DocsFlow[".github/workflows/docs.yml\n(Documentation Building)"]
    end
    
    subgraph "Documentation Tools"
        DocScripts["docs/scripts/*.sh\n(Build Scripts)"]
        MkDocsConfig["mkdocs.yml\n(Documentation Config)"]
        MikeTool["mike\n(Version Management)"]
    end
    
    subgraph "Package Tools"
        SetupTool["setup.py build commands\n(sdist & bdist_wheel)"]
        TwineTool["twine\n(PyPI Upload)"]
    end
    
    GitHubRelease["GitHub Release Event"] --> PublishFlow
    GitHubPush["Push to main branch"] --> DocsFlow
    
    VersionFile --> SetupFile
    
    PublishFlow --> SetupTool
    SetupTool --> TwineTool
    TwineTool --> PyPI["PyPI Repository"]
    
    DocsFlow --> DocScripts
    DocScripts --> MkDocsConfig
    MkDocsConfig --> MikeTool
    MikeTool --> GHPages["GitHub Pages"]
```

Sources: [.github/workflows/publish_package.yml](), [.github/workflows/docs.yml](), [docs/requirements_docs.txt]()

### Package Publication Workflow

The package publication workflow is defined in [.github/workflows/publish_package.yml:1-32]() and is triggered automatically when a new release is published on GitHub.

This workflow:

1. Sets up a Python 3.10 environment
2. Installs the necessary dependencies (setuptools, wheel, twine)
3. Builds the package using `python setup.py sdist bdist_wheel`
4. Uploads the built package to PyPI using twine, authenticated with a PyPI API token

| Step | Description | Relevant File |
|------|-------------|--------------|
| Trigger | Activated when a release is published | [.github/workflows/publish_package.yml:3-6]() |
| Build | Creates source and wheel distributions | [.github/workflows/publish_package.yml:26]() |
| Upload | Publishes package to PyPI | [.github/workflows/publish_package.yml:28-32]() |

### Documentation Deployment Workflow

The documentation deployment workflow is defined in [.github/workflows/docs.yml:1-76]() and is triggered automatically when changes are pushed to the main branch.

This workflow:

1. Sets up a Python 3.10 environment
2. Installs TPOT and its documentation dependencies
3. Builds the documentation sources
4. Deploys the documentation to GitHub Pages using the `mike` tool

| Step | Description | Relevant File |
|------|-------------|--------------|
| Trigger | Activated on push to main branch | [.github/workflows/docs.yml:3-6]() |
| Build Docs | Prepares documentation sources | [.github/workflows/docs.yml:47-53]() |
| Deploy | Publishes to GitHub Pages | [.github/workflows/docs.yml:62-76]() |

## Post-Release Tasks

After a successful release:

1. Verify that the package is correctly published on PyPI
2. Verify that the documentation is updated on GitHub Pages
3. Announce the release to users (if applicable)
4. Start planning for the next release

## Version Documentation Management

TPOT uses the `mike` tool to manage documentation versions. This allows maintaining documentation for multiple versions simultaneously.

Every release automatically:

1. Deploys the latest documentation under the "latest" version
2. Creates a "stable" alias pointing to the latest version
3. Archives previous documentation for historical reference

This ensures users can access documentation both for the latest release and for any previous version they might be using.

Sources: [.github/workflows/docs.yml:62-76](), [docs/requirements_docs.txt:2]()

## Release Troubleshooting

If the automated workflows fail:

1. Check the GitHub Actions logs for error messages
2. Common issues include:
   - Version number inconsistencies between files
   - Test failures
   - Documentation build errors
   - PyPI authentication issues

Manual fixes may be required, followed by re-running the workflows or creating a patch release to address the issues.