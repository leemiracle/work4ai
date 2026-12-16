<!-- source: DeepWiki mcp.deepwiki.com · repo marcotcr/lime · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lime/explanation.py](lime/explanation.py)
- [lime/lime_base.py](lime/lime_base.py)
- [lime/lime_image.py](lime/lime_image.py)
- [lime/lime_tabular.py](lime/lime_tabular.py)
- [lime/lime_text.py](lime/lime_text.py)

</details>



This page provides a technical overview of LIME's system architecture and component relationships. It covers the core classes, data flow, and component interactions that enable LIME to produce model-agnostic explanations across different data types. For detailed information about the core algorithm implementation, see [Core Algorithm](#2.1). For specifics on individual explainer types, see [Explainers](#3).

## System Overview

LIME's architecture is modular, consisting of a core algorithm implementation with specialized extensions for different data types. The system is built around a central explainer workflow that:

1. Takes a machine learning model and instance to explain
2. Generates perturbed versions of the instance 
3. Gets predictions from the model for these perturbed instances
4. Trains a local interpretable model to approximate the complex model
5. Returns an explanation object with visualizations

```mermaid
graph TD
    subgraph "Core Components"
        A["LimeBase"] --> B["Explanation"]
    end

    subgraph "Data-Specific Explainers"
        C["LimeTabularExplainer"]
        D["LimeTextExplainer"] 
        E["LimeImageExplainer"]
    end

    subgraph "Supporting Components"
        F["DomainMappers"]
        G["Discretizers"]
        H["IndexedString/SegmentationAlgorithm"]
    end

    subgraph "Visualization"
        I["HTML/JS Visualization"]
        J["Matplotlib Visualization"]
    end

    A --> C
    A --> D
    A --> E
    
    C --> B
    D --> B
    E --> B
    
    C --> F
    D --> F
    E --> F
    
    C --> G
    D --> H
    E --> H
    
    B --> I
    B --> J
```

Sources: [lime/lime_base.py](), [lime/explanation.py](), [lime/lime_tabular.py](), [lime/lime_text.py](), [lime/lime_image.py]()

## Core Classes

LIME's architecture centers around these foundational classes:

### LimeBase

The `LimeBase` class ([lime/lime_base.py:10-207]()) implements the core algorithm for generating locally linear explanations. It:

- Applies a kernel function to weight the neighborhood samples
- Implements multiple feature selection methods (forward selection, lasso path, etc.)
- Trains a simple linear model on the weighted neighborhood
- Returns explanation data with feature importances

```mermaid
classDiagram
    class LimeBase {
        +kernel_fn
        +verbose
        +random_state
        +generate_lars_path()
        +forward_selection()
        +feature_selection()
        +explain_instance_with_data()
    }
    
    class Explanation {
        +domain_mapper
        +mode
        +local_exp
        +intercept
        +score
        +as_list()
        +as_map()
        +as_pyplot_figure()
        +as_html()
    }
    
    class DomainMapper {
        <<abstract>>
        +map_exp_ids()
        +visualize_instance_html()
    }
    
    LimeBase ..> Explanation : creates
    Explanation --> DomainMapper : uses
```

Sources: [lime/lime_base.py:10-207](), [lime/explanation.py:73-327]()

### Explanation

The `Explanation` class ([lime/explanation.py:73-327]()) is a data structure that:

- Stores the results of a LIME explanation
- Contains mappings from features to importance values
- Provides methods to visualize explanations in different formats
- Uses the domain mapper to interpret feature IDs in the original data domain

### DomainMapper

The abstract `DomainMapper` class ([lime/explanation.py:23-71]()) serves as an interface for data type-specific mappers that:

- Convert numerical feature IDs to human-interpretable representations
- Generate HTML visualizations for specific data types
- Are extended by specialized mappers for tabular, text, and image data

Sources: [lime/explanation.py:23-71](), [lime/lime_tabular.py:27-115](), [lime/lime_text.py:18-78]()

## Data Flow

The following diagram illustrates how data flows through the LIME system:

```mermaid
flowchart LR
    A["User Model"] -->|"predict_fn"| C
    B["Instance to Explain"] --> C["Explainer.explain_instance()"]
    
    subgraph "Explanation Process"
        C --> D["Generate Perturbed Samples"]
        D --> E["Get Model Predictions"]
        E --> F["Apply Kernel Weights"]
        F --> G["Feature Selection"]
        G --> H["Train Linear Model"]
        H --> I["Create Explanation"]
    end
    
    I --> J["Explanation Object"]
    J --> K["Visualization"]
```

Sources: [lime/lime_tabular.py:299-473](), [lime/lime_text.py:368-435](), [lime/lime_image.py:129-222]()

## Explainer Classes

LIME provides specialized explainers for different data types, all built on the same core algorithm:

### Tabular Data Explainer

`LimeTabularExplainer` ([lime/lime_tabular.py:117-580]()) handles numeric and categorical tabular data by:

- Discretizing continuous features using various strategies
- Generating neighborhood instances by perturbation
- Using the LimeBase to train a local interpretable model
- Creating a TableDomainMapper for visualization

### Text Explainer

`LimeTextExplainer` ([lime/lime_text.py:301-486]()) handles text data by:

- Using IndexedString/IndexedCharacters to represent and manipulate text
- Generating neighborhood instances by randomly removing words/tokens
- Visualizing with highlighted text showing word contributions

### Image Explainer

`LimeImageExplainer` ([lime/lime_image.py:89-272]()) handles image data by:

- Using segmentation algorithms to identify superpixels
- Generating neighborhood instances by hiding/showing segments
- Visualizing with colored segments showing feature importance

```mermaid
classDiagram
    class LimeBase {
        +explain_instance_with_data()
    }
    
    class LimeTabularExplainer {
        +training_data
        +categorical_features
        +discretizer
        +explain_instance()
        +__data_inverse()
    }
    
    class LimeTextExplainer {
        +bow
        +split_expression
        +explain_instance()
        +__data_labels_distances()
    }
    
    class LimeImageExplainer {
        +explain_instance()
        +data_labels()
    }
    
    class RecurrentTabularExplainer {
        +n_timesteps
        +n_features
        +explain_instance()
        +_make_predict_proba()
    }
    
    LimeBase <-- LimeTabularExplainer : uses
    LimeBase <-- LimeTextExplainer : uses
    LimeBase <-- LimeImageExplainer : uses
    LimeTabularExplainer <|-- RecurrentTabularExplainer : extends
```

Sources: [lime/lime_tabular.py:117-580](), [lime/lime_text.py:301-486](), [lime/lime_image.py:89-272]()

## Supporting Components

### Domain Mappers

Domain mappers translate between numerical feature IDs and domain-specific representations:

| Mapper Type | Purpose | Key Methods |
|-------------|---------|-------------|
| TableDomainMapper | Maps feature IDs to tabular feature names | `map_exp_ids()`, `visualize_instance_html()` |
| TextDomainMapper | Maps feature IDs to words or word positions | `map_exp_ids()`, `visualize_instance_html()` |
| ImageDomainMapper | Handles image segmentation visualization | `get_image_and_mask()` |

Sources: [lime/lime_tabular.py:27-115](), [lime/lime_text.py:18-78](), [lime/lime_image.py:18-87]()

### Discretization

For tabular data, LIME provides discretization methods to handle continuous features:

```mermaid
classDiagram
    class BaseDiscretizer {
        <<abstract>>
        +discretize()
        +undiscretize()
    }
    
    class QuartileDiscretizer {
        +discretize()
        +undiscretize()
    }
    
    class DecileDiscretizer {
        +discretize()
        +undiscretize()
    }
    
    class EntropyDiscretizer {
        +discretize()
        +undiscretize()
    }
    
    class StatsDiscretizer {
        +discretize()
        +undiscretize()
    }
    
    BaseDiscretizer <|-- QuartileDiscretizer
    BaseDiscretizer <|-- DecileDiscretizer
    BaseDiscretizer <|-- EntropyDiscretizer
    BaseDiscretizer <|-- StatsDiscretizer
```

Sources: [lime/lime_tabular.py:18-22]()

### Text and Image Processing

For text data, LIME uses:
- `IndexedString` - Manages tokenization and text perturbation ([lime/lime_text.py:81-210]())
- `IndexedCharacters` - Character-level version of IndexedString ([lime/lime_text.py:212-298]())

For image data, LIME uses:
- `SegmentationAlgorithm` - Segments images into superpixels for perturbation

Sources: [lime/lime_text.py:81-210](), [lime/lime_text.py:212-298]()

## Typical Workflow

The typical workflow for using LIME follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Explainer as "LIME Explainer"
    participant Model as "Black Box Model"
    participant Base as "LimeBase"
    participant Visualization as "Visualization"

    User->>Explainer: initialize_explainer(training_data)
    User->>Explainer: explain_instance(instance, predict_fn)
    
    Explainer->>Explainer: Generate perturbed instances
    Explainer->>Model: Get predictions for perturbed instances
    Model-->>Explainer: Return predictions
    
    Explainer->>Base: explain_instance_with_data()
    Base->>Base: Feature selection
    Base->>Base: Train local linear model
    Base-->>Explainer: Return explanation data
    
    Explainer->>Explainer: Create domain mapper
    Explainer->>Explainer: Construct Explanation object
    Explainer-->>User: Return Explanation object
    
    User->>Visualization: explanation.as_pyplot_figure()
    User->>Visualization: explanation.as_html()
```

Sources: [lime/lime_tabular.py:299-473](), [lime/lime_text.py:368-435](), [lime/lime_image.py:129-222]()

## Integration Points

LIME is designed to be model-agnostic, with these key integration points:

1. **Model Prediction Function**: The user must provide a prediction function that takes perturbed instances and returns probabilities (for classification) or values (for regression).

2. **Training Data**: For tabular explainers, training data helps establish feature distributions for sampling.

3. **Discretization**: Custom discretizers can be provided for handling continuous features.

4. **Segmentation**: For image explainers, custom segmentation algorithms can be used.

5. **Feature Selection**: Different methods can be chosen based on the use case.

Sources: [lime/lime_tabular.py:126-197](), [lime/lime_text.py:306-367](), [lime/lime_image.py:98-127]()

---

