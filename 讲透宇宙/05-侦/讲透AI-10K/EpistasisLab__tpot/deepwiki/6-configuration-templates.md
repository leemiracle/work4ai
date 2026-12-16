<!-- source: DeepWiki mcp.deepwiki.com · repo EpistasisLab/tpot · page 6 Configuration Templates · fetched 2026-11-19 -->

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

