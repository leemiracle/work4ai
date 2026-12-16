# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [citation.bib](citation.bib)
- [lime/explanation.py](lime/explanation.py)
- [setup.py](setup.py)

</details>



This document provides an introduction to LIME (Local Interpretable Model-Agnostic Explanations), an explainable AI library that helps users understand predictions made by any black-box machine learning model. For detailed installation instructions, see [Installation](#1.1); for theoretical background, see [Core Concepts](#1.2).

## Purpose and Scope

LIME is designed to explain individual predictions of machine learning classifiers by approximating them locally with an interpretable model. It supports three primary data types:

1. Text data (such as document classification)
2. Tabular data (numerical and categorical features)
3. Image data (for image classification tasks)

The library works with any classifier that outputs class probabilities, and has built-in support for scikit-learn models.

Sources: [README.md:6-14]()

## System Architecture

The LIME framework consists of several interconnected components that work together to generate explanations:

```mermaid
graph TD
    subgraph "Core Framework"
        LB["LimeBase"] --> EXP["Explanation"]
    end

    subgraph "Data-Specific Explainers"
        TE["LimeTextExplainer"]
        TAE["LimeTabularExplainer"] 
        IE["LimeImageExplainer"]
    end

    subgraph "Feature Processing"
        BD["BaseDiscretizer"]
        IS["IndexedString"]
        SA["SegmentationAlgorithm"]
    end

    subgraph "Visualization"
        VIZ["HTML/JS Visualizations"]
        PLT["Matplotlib Visualizations"]
    end

    LB --> TE
    LB --> TAE
    LB --> IE
    
    TAE --> BD
    TE --> IS
    IE --> SA
    
    TE --> EXP
    TAE --> EXP
    IE --> EXP
    
    EXP --> VIZ
    EXP --> PLT
```

Sources: [lime/explanation.py:1-73](), [README.md:6-14]()

## How LIME Works

LIME generates explanations by creating simplified, interpretable representations of complex models around individual predictions:

```mermaid
sequenceDiagram
    participant U as "User"
    participant E as "Explainer"
    participant M as "Black-box Model"
    participant V as "Visualization"
    
    U->>E: provide instance to explain
    U->>E: provide prediction function
    E->>E: generate perturbed samples
    E->>M: get predictions for samples
    M-->>E: return predictions
    E->>E: weight samples by proximity
    E->>E: train interpretable model
    E->>E: select important features
    E-->>U: return Explanation object
    U->>V: visualize explanation
    V-->>U: display feature contributions
```

The key insight of LIME is that while a model may be complex globally, it can be approximated by a simpler model locally around a specific instance. LIME:

1. Perturbs the instance being explained
2. Gets predictions from the black-box model for these perturbed instances
3. Weights these perturbed instances by their proximity to the original
4. Trains a simple linear model on this weighted dataset
5. Uses this linear model to explain the black-box model's behavior locally

Sources: [README.md:88-97]()

## Core Components

### Explanation Class

The `Explanation` class is the central output of LIME, storing and providing access to the explanation data.

Key capabilities:
- Store explanations for multiple classes
- Present explanations in various formats (lists, maps, visualizations)
- Generate HTML and Matplotlib visualizations
- Support both classification and regression explanations

Sources: [lime/explanation.py:73-327]()

### Domain Mappers

Domain mappers translate between the feature space used by the model and a human-interpretable representation:

```mermaid
classDiagram
    class "DomainMapper" {
        <<abstract>>
        +map_exp_ids()
        +visualize_instance_html()
    }
    
    class "TableDomainMapper" {
        +feature_names
        +feature_values
    }
    
    class "TextDomainMapper" {
        +indexed_string
    }
    
    class "ImageDomainMapper" {
        +image
        +segments
    }
    
    DomainMapper <|-- TableDomainMapper
    DomainMapper <|-- TextDomainMapper
    DomainMapper <|-- ImageDomainMapper
```

Each domain mapper is specialized for a particular data type and knows how to convert feature IDs into human-readable representations and generate visualizations.

Sources: [lime/explanation.py:23-70]()

### Data-Specific Explainers

LIME provides specialized explainers for different data types:

| Explainer | Data Type | Key Features |
|-----------|-----------|--------------|
| LimeTabularExplainer | Tabular data | Handles continuous and categorical features, discretization |
| LimeTextExplainer | Text data | Word/token-based explanations, text highlighting |
| LimeImageExplainer | Image data | Image segmentation, superpixel analysis |

Each explainer handles the data-specific aspects of generating explanations, such as feature representation, perturbation strategies, and visualization.

Sources: [README.md:36-52]()

## Explanation Process by Data Type

### Tabular Data

For tabular data, LIME:
1. Discretizes continuous features (using various discretization strategies)
2. Perturbs feature values based on the training distribution
3. Weighs perturbed samples by their proximity to the original
4. Trains a sparse linear model
5. Presents feature contributions with bar charts

### Text Data

For text data, LIME:
1. Tokenizes the text (words or characters)
2. Creates perturbed samples by removing words/tokens
3. Gets predictions on these perturbed samples
4. Identifies which words most impact the prediction
5. Highlights text to show positive/negative contributions

### Image Data

For image data, LIME:
1. Segments the image into superpixels
2. Creates perturbed samples by hiding/showing segments
3. Gets predictions on these perturbed samples
4. Identifies which image regions most impact the prediction
5. Overlays the original image with masks showing region importance

Sources: [README.md:36-52]()

## Academic Foundation

LIME is based on the paper "Why Should I Trust You?: Explaining the Predictions of Any Classifier" by Marco Tulio Ribeiro, Sameer Singh, and Carlos Guestrin, published at KDD 2016. The paper introduces the concept of local interpretable model-agnostic explanations as a way to explain the predictions of any classifier.

Sources: [citation.bib:1-11](), [README.md:8]()

## Version and Requirements

LIME is at version 0.2.0.1 and requires Python 3.5+. Key dependencies include:
- matplotlib
- numpy
- scipy
- scikit-learn (≥0.18)
- scikit-image (≥0.12)

Sources: [setup.py:3-25]()

For detailed tutorials and examples of using LIME with various data types and models, see [Tutorials](#5).

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [binder/environment.yml](binder/environment.yml)
- [citation.bib](citation.bib)
- [setup.py](setup.py)

</details>



This page details how to install the LIME (Local Interpretable Model-Agnostic Explanations) package and set up its dependencies. LIME is a Python library that helps explain predictions of machine learning classifiers by creating interpretable local approximations of model behavior.

For information about the core concepts behind LIME and how the algorithm works, see [Core Concepts](#1.2).

## System Requirements

- **Python Version**: 3.5 or higher (Python 2 support was dropped in version 0.2.0.1)
- **Operating Systems**: Windows, macOS, Linux (platform independent)
- **Package Manager**: pip or conda

Sources: [README.md:30](), [setup.py:11]()

## Installation Methods

### Installing from PyPI (Recommended)

The simplest way to install LIME is using pip:

```bash
pip install lime
```

This installs the latest stable version (0.2.0.1) from the Python Package Index.

Sources: [README.md:18-21](), [setup.py:4]()

### Installing from Source

For the latest development version or to contribute to the project:

```bash
git clone https://github.com/marcotcr/lime.git
cd lime
pip install .
```

Sources: [README.md:24-28]()

## Dependencies

LIME automatically installs the following dependencies:

| Package | Version Requirement | Purpose |
|---------|---------------------|---------|
| matplotlib | Any | Visualization of explanations |
| numpy | Any | Numerical computations |
| scipy | Any | Scientific computing |
| tqdm | >= 4.29.1 | Progress bars for lengthy operations |
| scikit-learn | >= 0.18 | Machine learning algorithms |
| scikit-image | >= 0.12 | Image processing (for image explainer) |
| pyDOE2 | == 1.3.0 | Design of experiments for sampling |

Sources: [setup.py:12-20]()

Diagram: LIME Installation Process
```mermaid
flowchart TD
    A["Choose Installation Method"] --> B["From PyPI?"]
    B -->|"Yes"| C["pip install lime (setup.py: version 0.2.0.1)"]
    B -->|"No"| D["Clone Repository git clone github.com/marcotcr/lime"]
    D --> E["cd lime"]
    E --> F["pip install . (executes setup.py)"]
    C --> G["LIME Installed (setup.py: python_requires >= 3.5)"]
    F --> G
    G --> H["Verify: import lime in Python"]
```

Sources: [README.md:18-28](), [setup.py:4-11]()

Diagram: LIME Package Dependencies
```mermaid
graph TD
    A["lime package (setup.py: name='lime')"] --> B["Core Dependencies (setup.py: install_requires)"]
    B --> C["matplotlib (visualization)"]
    B --> D["numpy (numerical computations)"]
    B --> E["scipy (scientific computing)"]
    B --> F["tqdm >= 4.29.1 (progress bars)"]
    B --> G["scikit-learn >= 0.18 (ML algorithms)"]
    B --> H["scikit-image >= 0.12 (image processing)"]
    B --> I["pyDOE2 == 1.3.0 (design of experiments)"]
```

Sources: [setup.py:12-20]()

## Development Setup

If you're planning to contribute to LIME or need the development version:

### Using pip

Install in development mode with testing tools:

```bash
git clone https://github.com/marcotcr/lime.git
cd lime
pip install -e .[dev]
```

The `-e` flag installs LIME in "editable" mode, so changes to the source code are immediately reflected. The `[dev]` suffix installs additional development dependencies.

Sources: [setup.py:21-23](), [CONTRIBUTING.md:1-7]()

### Using conda

Create a complete development environment with all dependencies:

```bash
git clone https://github.com/marcotcr/lime.git
cd lime
conda env create -f binder/environment.yml
conda activate lime-dev
```

This environment includes additional packages for running examples and tutorials.

Sources: [binder/environment.yml:1-28]()

Diagram: Development Environment Configuration
```mermaid
flowchart TD
    A["Development Environment Setup"] --> B["Choose setup method"]
    B -->|"conda"| C["conda env create -f binder/environment.yml"]
    B -->|"pip"| D["pip install -e .[dev]"]
    C --> E["conda activate lime-dev"]
    D --> F["Dev mode with testing tools (setup.py: extras_require['dev'])"]
    F --> G["pytest (testing framework)"]
    F --> H["flake8 (code style checker)"]
    E --> I["Full environment with additional packages:"]
    I --> J["jupyter, pandas, keras, pytorch, tensorflow, h2o (binder/environment.yml)"]
    G --> K["Ready for LIME development"]
    H --> K
    J --> K
```

Sources: [binder/environment.yml:5-27](), [setup.py:21-23]()

## Verification

To verify your installation, try importing LIME in Python:

```python
import lime
print(lime.__version__)  # Should print the installed version (e.g., 0.2.0.1)
```

If this works without errors, LIME is correctly installed and ready to use. For examples of how to use LIME with different types of data, refer to the [Tutorials](#5) section.

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [citation.bib](citation.bib)
- [lime/explanation.py](lime/explanation.py)
- [lime/lime_base.py](lime/lime_base.py)

</details>



## Purpose and Scope

This document explains the fundamental concepts behind LIME (Local Interpretable Model-agnostic Explanations). It covers the core principles, algorithms, and processes that enable LIME to explain the predictions of machine learning models. For specific implementation details of different explainers, see [Explainers](#3), and for the technical architecture overview, see [Architecture](#2).

## What is LIME?

LIME provides explanations for the predictions of any machine learning classifier by creating local, interpretable models that approximate the behavior of the original model near a specific instance. Rather than trying to explain the entire model globally, LIME focuses on explaining individual predictions.

```mermaid
flowchart TD
    subgraph "LIME Explanation Concept"
        A["Black Box Model"] -->|"Makes prediction for instance X"| B["Prediction"]
        C["Instance X"] -->|"We want to explain"| D["LIME Explainer"]
        A -->|"Provides predictions for perturbed samples"| D
        C -->|"Input"| D
        D -->|"Creates"| E["Local Linear Model"]
        E -->|"Generates"| F["Explanation\n(Feature Contributions)"]
    end
```

Sources: [README.md:87-97]()

## Core Principles

### Local Approximation

While machine learning models can be complex globally, LIME approximates their behavior locally around specific instances. This allows for simpler, interpretable explanations without needing to understand the entire model.

### Model-Agnostic

LIME works with any machine learning model, requiring only the ability to get predictions for input samples. It treats the original model as a "black box," making it compatible with any architecture or algorithm.

### Interpretable Representations

LIME converts complex features into interpretable representations that humans can understand, such as presence/absence of words in text, segments in images, or value ranges in tabular data.

```mermaid
flowchart LR
    subgraph "Model-Agnostic Approach"
        A["Any Black Box Model"] -->|"Provides Predictions"| B["LIME Framework"]
        B -->|"Generates"| C["Human-Interpretable Explanation"]
    end
    
    subgraph "Supported Models"
        D["Scikit-learn Models"]
        E["Keras/TensorFlow"]
        F["PyTorch"]
        G["XGBoost"]
        H["H2O"]
        I["Custom Models with predict_fn"]
    end
    
    D --> A
    E --> A
    F --> A
    G --> A
    H --> A
    I --> A
```

Sources: [README.md:14](), [README.md:6-8]()

## How LIME Works

### 1. Perturbation-Based Sampling

LIME perturbs the instance being explained by creating variations around it, sampling from the feature space:

- **Tabular data**: Varies feature values (discretized or continuous)
- **Text data**: Removes words/tokens
- **Image data**: Hides/shows segments of the image

### 2. Prediction Collection

LIME collects the original model's predictions for all perturbations to understand how the model responds to changes in the input.

### 3. Proximity Weighting

Samples are weighted by their proximity to the original instance using a kernel function, prioritizing the model's behavior closest to the instance being explained.

### 4. Sparse Linear Model Training

A simple linear model is trained on the perturbed data using the weighted samples, creating an interpretable approximation of the original model's behavior.

### 5. Feature Selection and Explanation

LIME selects the most important features and presents them as an explanation, showing which features contribute positively or negatively to the prediction.

```mermaid
sequenceDiagram
    participant I as "Instance to Explain"
    participant P as "Perturbation Generator"
    participant M as "Original ML Model"
    participant L as "LimeBase"
    participant E as "Explanation Object"
    
    I ->> P: Input instance
    P ->> P: Generate perturbed instances
    P ->> M: Get predictions for perturbed data
    P ->> L: Perturbed data + predictions
    L ->> L: Apply kernel weighting
    L ->> L: Train local linear model
    L ->> L: Select important features
    L ->> E: Create explanation
    E ->> E: Format as visualization
```

Sources: [lime/lime_base.py:137-207](), [README.md:87-97]()

## Core Components

### LimeBase

The fundamental class that implements the model-agnostic explanation algorithm. LimeBase handles:

- Applying kernel weighting to samples based on distance
- Feature selection using various methods
- Training the local linear model
- Generating explanations

```mermaid
classDiagram
    class LimeBase {
        +kernel_fn
        +verbose
        +random_state
        +explain_instance_with_data()
        +feature_selection()
        +generate_lars_path()
        +forward_selection()
    }
    
    class "Feature Selection Methods" {
        "none"
        "forward_selection"
        "highest_weights"
        "lasso_path"
        "auto"
    }
    
    LimeBase --> "Feature Selection Methods": uses
```

Sources: [lime/lime_base.py:10-207]()

### Explanation Class

Represents and formats the output of LIME explanations with methods to:

- Store and access explanation data
- Present explanations in various formats (lists, maps)
- Visualize explanations (HTML, pyplot)

```mermaid
classDiagram
    class Explanation {
        +domain_mapper
        +mode
        +class_names
        +local_exp
        +intercept
        +score
        +as_list()
        +as_map()
        +as_html()
        +as_pyplot_figure()
        +show_in_notebook()
    }
    
    class DomainMapper {
        <<abstract>>
        +map_exp_ids()
        +visualize_instance_html()
    }
    
    Explanation --> DomainMapper: uses
```

Sources: [lime/explanation.py:73-327]()

### Domain Mappers

Abstract interfaces that translate between raw feature IDs and human-interpretable representations, specific to each data type:

- TableDomainMapper for tabular data
- TextDomainMapper for text
- ImageDomainMapper for images

```mermaid
classDiagram
    class DomainMapper {
        <<abstract>>
        +map_exp_ids()
        +visualize_instance_html()
    }
    
    class TableDomainMapper {
        +feature_names
        +feature_values
    }
    
    class TextDomainMapper {
        +indexed_string
    }
    
    class ImageDomainMapper {
        +image
        +segments
    }
    
    DomainMapper <|-- TableDomainMapper
    DomainMapper <|-- TextDomainMapper
    DomainMapper <|-- ImageDomainMapper
```

Sources: [lime/explanation.py:23-70]()

## Explanation Process in Detail

### 1. Instance Perturbation

When explaining an instance, LIME creates a set of perturbed versions by:

1. For tabular data:
   - Discretizing continuous features (optional)
   - Sampling from feature distributions

2. For text:
   - Tokenizing the text
   - Creating versions with words removed

3. For images:
   - Segmenting the image
   - Creating versions with segments hidden/shown

### 2. Local Linear Models

LIME learns a linear model from the perturbed samples, weighted by their proximity to the original instance:

```mermaid
flowchart LR
    subgraph "Original Non-Linear Model Space"
        A["Complex Decision\nBoundary"] 
    end
    
    subgraph "Local Linear Approximation"
        B["Linear Model\naround Instance X"]
    end
    
    subgraph "Weighted Samples"
        C["Perturbed Samples\n(size = weight)"]
    end
    
    D["Kernel Function"] -->|"Assigns weights\nbased on distance"| C
    C -->|"Weighted\ntraining"| B
    B -->|"Approximates\nlocally"| A
```

Sources: [lime/lime_base.py:137-207](), [README.md:87-97]()

### 3. Feature Selection Methods

LIME offers several methods to select the most important features:

| Method | Description | Use Case |
|--------|-------------|----------|
| `forward_selection` | Iteratively adds features to maximize score | Good for small feature sets |
| `highest_weights` | Selects features with highest products of weight and value | Fast for large feature sets |
| `lasso_path` | Uses regularization path to select features | Good balance of stability and speed |
| `none` | Uses all features | When feature selection is not needed |
| `auto` | Uses `forward_selection` for ≤6 features, otherwise `highest_weights` | Default balanced approach |

Sources: [lime/lime_base.py:70-135]()

### 4. Output and Visualization

LIME explanation objects can output explanations in various formats:

1. As lists of (feature, weight) tuples
2. As maps from labels to feature contributions
3. As interactive HTML visualizations
4. As matplotlib plots

```mermaid
flowchart TD
    subgraph "Explanation Object"
        A["Explanation"]
    end
    
    subgraph "Output Formats"
        B["Text List\n(feature, weight)"]
        C["Map\n(label → contributions)"]
        D["HTML Visualization"]
        E["Matplotlib Plots"]
    end
    
    A -->|"as_list()"| B
    A -->|"as_map()"| C
    A -->|"as_html()"| D
    A -->|"as_pyplot_figure()"| E
```

Sources: [lime/explanation.py:127-143](), [lime/explanation.py:145-151](), [lime/explanation.py:153-183](), [lime/explanation.py:222-327]()

## Relationship to LIME Explainers

The core concepts described in this document form the foundation for the specialized explainers in LIME:

```mermaid
classDiagram
    class LimeBase {
        +explain_instance_with_data()
        +feature_selection()
    }
    
    class Explanation {
        +local_exp
        +intercept
        +score
        +as_list()
        +as_html()
    }
    
    class LimeTabularExplainer {
        +explain_instance()
    }
    
    class LimeTextExplainer {
        +explain_instance()
    }
    
    class LimeImageExplainer {
        +explain_instance()
    }
    
    LimeTabularExplainer --> LimeBase: uses
    LimeTextExplainer --> LimeBase: uses
    LimeImageExplainer --> LimeBase: uses
    
    LimeTabularExplainer --> Explanation: creates
    LimeTextExplainer --> Explanation: creates
    LimeImageExplainer --> Explanation: creates
```

The data-specific explainers handle the preprocessing and feature representation specific to each data type, but all share the same core algorithm and explanation structure provided by `LimeBase` and the `Explanation` class.

Sources: [lime/lime_base.py:10-207](), [lime/explanation.py:73-327]()

---

# Page: Architecture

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

# Page: Core Algorithm

# Core Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lime/explanation.py](lime/explanation.py)
- [lime/lime_base.py](lime/lime_base.py)

</details>



The Core Algorithm section documents the implementation of the Local Interpretable Model-agnostic Explanations (LIME) algorithm within the codebase. This section focuses on the core implementation in the `LimeBase` class, which provides the foundation for generating local explanations of machine learning model predictions. For information about specific explainer implementations (tabular, text, image), see [Explainers](#3).

## Overview of LIME Algorithm

The LIME algorithm creates interpretable explanations for any machine learning model by approximating the model locally with a simpler, interpretable model. The core algorithm follows these steps:

1. Generate perturbed samples around the instance to be explained
2. Get predictions from the black-box model for these samples
3. Weight the samples by their proximity to the original instance
4. Train a local linear model on the weighted samples
5. Select the most important features
6. Return an explanation based on the local model's coefficients

```mermaid
flowchart TD
    A["Original Instance"] --> B["Generate Perturbed Samples"]
    B --> C["Get Predictions from Black-Box Model"]
    C --> D["Weight Samples by Proximity"]
    D --> E["Train Local Linear Model"]
    E --> F["Select Important Features"]
    F --> G["Create Explanation Object"]
    
    style A stroke-width:2px
    style G stroke-width:2px
```

Sources: [lime/lime_base.py:10-207]()

## LimeBase Class

The `LimeBase` class is the foundation of LIME's explanation system. It is responsible for learning a locally linear sparse model from perturbed data points.

```mermaid
classDiagram
    class LimeBase {
        +kernel_fn
        +verbose
        +random_state
        
        +__init__(kernel_fn, verbose, random_state)
        +generate_lars_path(weighted_data, weighted_labels)
        +forward_selection(data, labels, weights, num_features)
        +feature_selection(data, labels, weights, num_features, method)
        +explain_instance_with_data(neighborhood_data, neighborhood_labels, distances, label, num_features, feature_selection, model_regressor)
    }
```

The constructor takes:
- `kernel_fn`: A function that transforms distances into proximity values
- `verbose`: Boolean flag for detailed output
- `random_state`: For reproducibility of random operations

Sources: [lime/lime_base.py:10-28]()

## Explanation Generation Process

The heart of the LIME algorithm is the `explain_instance_with_data` method, which takes perturbed samples, their predictions, and distances to the original point, and returns an explanation.

```mermaid
sequenceDiagram
    participant Client
    participant LimeBase as "LimeBase"
    participant FeatureSelection as "Feature Selection Methods"
    participant Ridge as "Ridge Regressor"
    participant Explanation as "Explanation Generation"
    
    Client->>LimeBase: explain_instance_with_data(neighborhood_data, labels, distances, ...)
    LimeBase->>LimeBase: Apply kernel function to distances
    LimeBase->>FeatureSelection: Select features
    FeatureSelection-->>LimeBase: Return selected features
    LimeBase->>Ridge: Fit model on selected features
    Ridge-->>LimeBase: Return fitted model
    LimeBase->>LimeBase: Calculate prediction score
    LimeBase->>LimeBase: Make local prediction
    LimeBase->>Explanation: Return (intercept, coefficients, score, local_pred)
```

### Method Parameters:

- `neighborhood_data`: Matrix of perturbed samples (first row is the original instance)
- `neighborhood_labels`: Labels predicted by the black-box model for perturbed samples
- `distances`: Distances between perturbed samples and the original instance
- `label`: Target label to explain (column index in neighborhood_labels)
- `num_features`: Maximum number of features to include in explanation
- `feature_selection`: Method for selecting features ('auto', 'forward_selection', etc.)
- `model_regressor`: Custom regressor (defaults to Ridge regression)

### Return Values:

- `intercept`: Intercept of the linear model
- `exp`: List of (feature_id, coefficient) pairs sorted by absolute coefficient value
- `score`: R² of the local model
- `local_pred`: Local model's prediction on the original instance

Sources: [lime/lime_base.py:137-207]()

## Feature Selection Methods

LIME offers several feature selection strategies to identify the most important features for the explanation:

| Method | Description | When to Use |
|--------|-------------|-------------|
| `forward_selection` | Iteratively adds features to maximize model score | When num_features ≤ 6 (computationally expensive) |
| `highest_weights` | Selects features with highest (coefficient × original value) | Default for num_features > 6 |
| `lasso_path` | Selects features based on lasso regularization path | Complex feature relationships |
| `none` | Uses all features | When all features are important |
| `auto` | Selects method based on num_features | Default |

```mermaid
flowchart LR
    A["Feature Selection"] --> B{Method?}
    B -->|"none"| C["Use All Features"]
    B -->|"auto"| D{num_features ≤ 6?}
    D -->|"Yes"| E["Forward Selection"]
    D -->|"No"| F["Highest Weights"]
    B -->|"forward_selection"| E
    B -->|"highest_weights"| F
    B -->|"lasso_path"| G["LARS Path"]
```

Sources: [lime/lime_base.py:49-135]()

## LARS Path Generation

LIME uses the Least Angle Regression (LARS) algorithm for the lasso path feature selection method:

```mermaid
flowchart TD
    A["weighted_data"] --> B["generate_lars_path"]
    C["weighted_labels"] --> B
    B --> D["lars_path (sklearn)"]
    D --> E["alphas"]
    D --> F["coefs"]
    E --> G["Return (alphas, coefs)"]
    F --> G
```

This method generates the regularization path for weighted data, which helps in identifying which features enter the model at different regularization strengths.

Sources: [lime/lime_base.py:30-47]()

## Forward Selection

For smaller feature sets, LIME can use forward selection to iteratively add features:

```mermaid
flowchart TD
    A["Start with Empty Feature Set"] --> B["For Each Unused Feature"]
    B --> C["Add Feature to Current Set"]
    C --> D["Train Ridge Model"]
    D --> E["Calculate Score"]
    E --> F["Keep Best Feature"]
    F --> G{All Features Selected?}
    G -->|"No"| B
    G -->|"Yes"| H["Return Selected Features"]
```

The algorithm iteratively adds the feature that most improves the model's performance until the desired number of features is reached.

Sources: [lime/lime_base.py:49-68]()

## Integration with Explainers

The `LimeBase` class provides the core functionality used by all specific explainers. Each explainer (Tabular, Text, Image) performs:

1. Data-specific preprocessing
2. Generation of perturbed samples
3. Calls to `explain_instance_with_data`
4. Creation of an `Explanation` object

```mermaid
flowchart LR
    A["LimeTabularExplainer"] --> B["LimeBase"]
    C["LimeTextExplainer"] --> B
    D["LimeImageExplainer"] --> B
    B --> E["explain_instance_with_data"]
    E --> F["Explanation Object"]
```

The `Explanation` class then provides various methods to present the explanation in different formats (lists, HTML, visualizations).

Sources: [lime/lime_base.py:10-207](), [lime/explanation.py:73-327]()

## Key Data Structures

### Explanation Object

The `Explanation` class stores and presents LIME explanations:

```mermaid
classDiagram
    class Explanation {
        +domain_mapper
        +mode
        +class_names
        +local_exp
        +intercept
        +score
        +local_pred
        
        +__init__(domain_mapper, mode, class_names, random_state)
        +as_list(label)
        +as_map()
        +as_pyplot_figure(label)
        +show_in_notebook()
        +as_html()
    }
```

It contains methods for accessing and visualizing explanations in different formats.

Sources: [lime/explanation.py:73-327]()

## Data Flow Through Explanation Process

```mermaid
flowchart TD
    A["Original Instance"] --> B["Specific Explainer\n(Tabular/Text/Image)"]
    P["Black Box Model"] --> B
    B --> C["Generate Perturbed Instances"]
    C --> D["Get Model Predictions"]
    D --> E["Calculate Distances"]
    E --> F["LimeBase.explain_instance_with_data"]
    F --> G["Apply Kernel Function"]
    G --> H["Feature Selection"]
    H --> I["Train Linear Model"]
    I --> J["Extract Coefficients"]
    J --> K["Create Explanation Object"]
    K --> L["Visualization/Presentation"]
```

Sources: [lime/lime_base.py:137-207]()

The LIME algorithm handles both classification and regression tasks. For classification, explanations are generated for each specified class label. For regression, explanations focus on the predicted value's relationship to the features.

---

# Page: Explanation Objects

# Explanation Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lime/explanation.py](lime/explanation.py)
- [lime/lime_base.py](lime/lime_base.py)

</details>



## Purpose and Overview

Explanation Objects are the core output data structure in LIME (Local Interpretable Model-agnostic Explanations) that encapsulate the results of explanations generated for model predictions. They store, organize, and provide access to the feature importance information, while also offering various visualization capabilities. This document describes the implementation and usage of Explanation Objects.

For information about the core algorithm that generates these explanations, see [Core Algorithm](#2.1).

Sources: [lime/explanation.py:73-74]()

## Structure and Components

```mermaid
classDiagram
    class "Explanation" {
        domain_mapper
        mode
        class_names
        local_exp
        intercept
        score
        local_pred
        as_list()
        as_map()
        as_pyplot_figure()
        as_html()
        available_labels()
    }
    
    class "DomainMapper" {
        <<abstract>>
        map_exp_ids()
        visualize_instance_html()
    }
    
    "Explanation" --> "DomainMapper" : contains
    
    note for Explanation "Key output structure from all LIME explainers"
    note for DomainMapper "Converts feature IDs to domain-specific representations"
```

The `Explanation` class is defined in the LIME codebase as a container for explanation data with several key properties:

- `domain_mapper`: An instance of a `DomainMapper` that translates feature IDs to domain-specific representation
- `mode`: String indicator ("classification" or "regression") for the explanation type
- `class_names`: List of class names for classification tasks (optional)
- `local_exp`: Dictionary mapping class labels to feature importance tuples
- `intercept`: Dictionary mapping class labels to intercept values
- `score`: Dictionary mapping class labels to R² scores of the local models
- `local_pred`: Dictionary mapping class labels to local model predictions

Sources: [lime/explanation.py:73-110]()

## Data Flow to Explanation Objects

```mermaid
flowchart LR
    subgraph "LIME Explainers"
        A["LimeTabularExplainer"]
        B["LimeTextExplainer"]
        C["LimeImageExplainer"]
    end
    
    subgraph "Core Algorithm"
        D["LimeBase.explain_instance_with_data()"]
    end
    
    subgraph "Output Structure"
        E["Explanation Object"]
        E1["local_exp"]
        E2["intercept"]
        E3["score"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E1
    D --> E2
    D --> E3
    
    E1 --> E
    E2 --> E
    E3 --> E
    
    E --> F["Visualization Methods"]
```

Explanation Objects are populated with data from the `explain_instance_with_data` method in the `LimeBase` class. This method returns a tuple containing:
1. An intercept value 
2. A sorted list of (feature_id, weight) tuples
3. The prediction score (R²) of the local model
4. The local model's prediction

These values are stored in the appropriate dictionaries within the Explanation Object.

Sources: [lime/lime_base.py:137-207](), [lime/explanation.py:73-110]()

## Creating Explanation Objects

Explanation Objects are instantiated by the different explainers in LIME but are not typically created directly by users. The constructor requires:

1. A `domain_mapper`: Converts feature IDs to domain-specific representations
2. `mode`: Either "classification" or "regression"  
3. `class_names`: Names of classes (optional, for classification only)
4. `random_state`: For reproducibility (optional)

```python
# Example instantiation (from internal code)
explanation = Explanation(
    domain_mapper=domain_mapper, 
    mode='classification',
    class_names=['class1', 'class2'],
    random_state=42
)
```

Sources: [lime/explanation.py:76-113]()

## Accessing Explanation Data

Explanation Objects provide several methods to access the stored explanation data:

| Method | Purpose | Return Type | Mode |
|--------|---------|-------------|------|
| `as_list(label)` | Returns explanation for a label as feature-weight tuples | List of tuples | Both |
| `as_map()` | Returns all explanations as a mapping | Dictionary | Both |
| `available_labels()` | Returns available class labels | List | Classification only |

Example usage:

```python
# Get explanation for class 1 as list of (feature, weight) tuples
features_weights = explanation.as_list(label=1)

# Get all explanations as a map
all_explanations = explanation.as_map()

# Get available labels (classification only)
labels = explanation.available_labels()
```

Sources: [lime/explanation.py:115-151]()

## Visualization Capabilities

One of the key advantages of Explanation Objects is their rich visualization capabilities:

```mermaid
flowchart TD
    A["Explanation Object"]
    
    A --> B["as_pyplot_figure()"]
    A --> C["as_html()"]
    A --> D["show_in_notebook()"]
    A --> E["save_to_file()"]
    
    B --> F["Matplotlib Bar Chart"]
    C --> G["HTML Visualization"]
    D --> H["IPython Display"]
    E --> I["HTML File"]
    
    G --> J["Interactive Web Elements"]
    J --> K["Feature Importance Bars"]
    J --> L["Prediction Probability Bars"]
    J --> M["Domain-specific Visualization"]
```

The visualization methods include:

1. `as_pyplot_figure(label)`: Returns a matplotlib figure showing feature importance
2. `as_html(labels, predict_proba, show_predicted_value)`: Returns HTML for web visualization
3. `show_in_notebook(labels, predict_proba, show_predicted_value)`: Displays HTML in Jupyter notebooks
4. `save_to_file(file_path, labels, predict_proba, show_predicted_value)`: Saves HTML to a file

The visualization output adapts based on the data type through the domain mapper:
- For tabular data: Feature names and values
- For text: Highlighted tokens/words
- For images: Highlighted segments/superpixels

Sources: [lime/explanation.py:153-327]()

## Domain Mappers

Domain Mappers are a crucial part of the Explanation system, bridging raw feature IDs with domain-specific representations:

```mermaid
classDiagram
    class "DomainMapper" {
        <<abstract>>
        map_exp_ids()
        visualize_instance_html()
    }
    
    class "TableDomainMapper" {
        feature_names
        feature_values
    }
    
    class "TextDomainMapper" {
        indexed_string
    }
    
    class "ImageDomainMapper" {
        image
        segments
    }
    
    DomainMapper <|-- TableDomainMapper
    DomainMapper <|-- TextDomainMapper
    DomainMapper <|-- ImageDomainMapper
```

The abstract `DomainMapper` class defines two key methods:
1. `map_exp_ids(exp)`: Converts feature IDs to human-readable names
2. `visualize_instance_html(...)`: Generates domain-specific HTML visualizations

Every Explanation Object contains a domain mapper appropriate for its data type.

Sources: [lime/explanation.py:23-70]()

## Practical Example

When users call `explain_instance()` on any LIME explainer, they receive an Explanation Object that can be used as follows:

```python
# Using an explanation object returned from an explainer
explanation = tabular_explainer.explain_instance(instance, predict_fn)

# Get feature importance for class 0
importance_list = explanation.as_list(label=0)

# Visualize in a notebook
explanation.show_in_notebook(labels=[0])

# Save visualization to file
explanation.save_to_file('my_explanation.html')

# Get a matplotlib figure
fig = explanation.as_pyplot_figure(label=0)
```

## Relationship to Other Components

Explanation Objects are a central output of the LIME system, connecting:

1. The core algorithm (`LimeBase.explain_instance_with_data`)
2. Data-specific explainers that create the explanations
3. Domain Mappers that translate feature IDs to domain representations
4. Visualization components that render explanations

For more information about domain mappers, see [Domain Mappers](#2.4).
For information about specific explainers, see [Explainers](#3).

Sources: [lime/lime_base.py:137-207](), [lime/explanation.py:23-327]()

---

# Page: Discretizers

# Discretizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lime/discretize.py](lime/discretize.py)
- [lime/lime_tabular.py](lime/lime_tabular.py)
- [lime/tests/test_discretize.py](lime/tests/test_discretize.py)

</details>



## Overview

Discretizers in LIME convert continuous features into discrete bins to facilitate the generation of local explanations for tabular data. This page documents the discretization methods implemented in the LIME framework and how they're used in the tabular data explainer. For information about how these discretizers are utilized within explainers, see [Tabular Explainer](#3.1).

Sources: [lime/discretize.py:1-6](), [lime/lime_tabular.py:137-176]()

## Architecture Overview

Discretizers play a critical role in LIME's explanation process, particularly for tabular data. When LIME generates perturbations of a data instance to create a local neighborhood, discretizers help create interpretable feature categories that can be meaningfully presented in explanations.

```mermaid
flowchart TD
    subgraph "Discretization Process"
        A["Continuous Feature"] --> B["BaseDiscretizer"]
        B --> C["Discretized Feature"]
        C --> D["Interpretable Feature Labels<br>(e.g., 'age ≤ 30')"]
        
        B --> E["undiscretize()"]
        E --> F["Sampled Continuous Values<br>for Perturbations"]
    end
    
    subgraph "Discretizer Hierarchy"
        BD["BaseDiscretizer"] --> QD["QuartileDiscretizer"]
        BD --> DD["DecileDiscretizer"]
        BD --> ED["EntropyDiscretizer"]
        BD --> SD["StatsDiscretizer"]
    end
    
    subgraph "LIME System Usage"
        LTE["LimeTabularExplainer"] --> |"if discretize_continuous=True"| DIS["Discretizer"]
        DIS --> PERT["Perturbation Generation"]
        DIS --> FEAT["Feature Names<br>in Explanation"]
    end
```

Sources: [lime/discretize.py:12-18](), [lime/lime_tabular.py:138-176]()

## BaseDiscretizer

The `BaseDiscretizer` is an abstract base class that defines the core functionality for all discretizers. It requires subclasses to implement the `bins()` method which determines the discretization thresholds.

### Key Components

- **Initialization**: Takes training data, categorical features, feature names, and optional labels
- **Feature Naming**: Creates human-readable names for discretized features (e.g., "feature <= X")
- **Boundary Calculation**: Stores min, max, mean, and std for each bin for later undiscretization

```mermaid
classDiagram
    class BaseDiscretizer {
        <<abstract>>
        +__init__(data, categorical_features, feature_names, labels, random_state, data_stats)
        +discretize(data)
        +undiscretize(data)
        +get_undiscretize_values(feature, values)
        +bins(data, labels)* 
        -names
        -lambdas
        -means
        -stds
        -mins
        -maxs
    }
    
    BaseDiscretizer <|-- QuartileDiscretizer
    BaseDiscretizer <|-- DecileDiscretizer
    BaseDiscretizer <|-- EntropyDiscretizer
    BaseDiscretizer <|-- StatsDiscretizer
    
    class QuartileDiscretizer {
        +bins(data, labels)
    }
    class DecileDiscretizer {
        +bins(data, labels)
    }
    class EntropyDiscretizer {
        +bins(data, labels)
    }
    class StatsDiscretizer {
        +bins(data, labels)
    }
```

Sources: [lime/discretize.py:12-147]()

### Key Methods

#### discretize()

Converts continuous features into discrete bins (integer indices):

```
def discretize(self, data):
    """Discretizes the data.
    Args:
        data: numpy 2d or 1d array
    Returns:
        numpy array of same dimension, discretized.
    """
```

This method applies the discretization function to each feature, converting continuous values to bin indices (integers).

#### undiscretize()

Converts discrete bin indices back to continuous values by sampling from the distribution within each bin:

```
def undiscretize(self, data):
    """
    Converts discretized data back to continuous values by sampling
    from each bin's distribution
    """
```

This is crucial for generating perturbed samples that maintain the statistical properties of the original data.

Sources: [lime/discretize.py:100-147]()

## Concrete Discretizer Implementations

LIME provides four discretizer implementations, each using different strategies to determine bin boundaries.

### QuartileDiscretizer

Divides each feature into 4 bins using the 25th, 50th, and 75th percentiles.

```python
def bins(self, data, labels):
    bins = []
    for feature in self.to_discretize:
        qts = np.array(np.percentile(data[:, feature], [25, 50, 75]))
        bins.append(qts)
    return bins
```

This creates bins at the quartile boundaries, allowing for equal-sized groups in terms of data count.

Sources: [lime/discretize.py:175-187]()

### DecileDiscretizer

Divides each feature into 10 bins using the 10th, 20th, ..., 90th percentiles.

```python
def bins(self, data, labels):
    bins = []
    for feature in self.to_discretize:
        qts = np.array(np.percentile(data[:, feature],
                                     [10, 20, 30, 40, 50, 60, 70, 80, 90]))
        bins.append(qts)
    return bins
```

This creates a finer-grained discretization than the QuartileDiscretizer.

Sources: [lime/discretize.py:190-202]()

### EntropyDiscretizer

Uses a decision tree with entropy criterion (maximum depth 3) to find optimal splits for classification tasks.

```python
def bins(self, data, labels):
    bins = []
    for feature in self.to_discretize:
        dt = sklearn.tree.DecisionTreeClassifier(criterion='entropy',
                                               max_depth=3,
                                               random_state=self.random_state)
        x = np.reshape(data[:, feature], (-1, 1))
        dt.fit(x, labels)
        qts = dt.tree_.threshold[np.where(dt.tree_.children_left > -1)]
        # ... additional processing ...
        bins.append(qts)
    return bins
```

This approach requires labels and finds boundaries that maximize information gain, potentially creating more informative bins for explanation purposes.

Sources: [lime/discretize.py:205-232]()

### StatsDiscretizer

Uses pre-computed statistics rather than calculating them from the training data.

```python
def bins(self, data, labels):
    bins_from_stats = self.data_stats.get("bins")
    bins = []
    if bins_from_stats is not None:
        for feature in self.to_discretize:
            bins_from_stats_feature = bins_from_stats.get(feature)
            if bins_from_stats_feature is not None:
                qts = np.array(bins_from_stats_feature)
                bins.append(qts)
    return bins
```

This is useful when discretization needs to be consistent across multiple runs or when the training data is not directly available.

Sources: [lime/discretize.py:150-172]()

## Naming and Representation

Discretizers generate human-readable names for discretized features, making explanations more interpretable:

| Feature Value | Discretized Representation |
|---------------|----------------------------|
| age = 25      | age ≤ 30                   |
| age = 45      | 30 < age ≤ 50              |
| age = 65      | age > 50                   |

These names are created in the `BaseDiscretizer.__init__` method:

```python
self.names[feature] = ['%s <= %.2f' % (name, qts[0])]
for i in range(n_bins - 1):
    self.names[feature].append('%.2f < %s <= %.2f' %
                              (qts[i], name, qts[i + 1]))
self.names[feature].append('%s > %.2f' % (name, qts[n_bins - 1]))
```

Sources: [lime/discretize.py:66-70]()

## Usage in LimeTabularExplainer

The discretizers are initialized and used in `LimeTabularExplainer` when the `discretize_continuous` parameter is set to `True`.

```mermaid
sequenceDiagram
    participant User
    participant LTE as LimeTabularExplainer
    participant Disc as Discretizer
    
    User->>LTE: Initialize with discretize_continuous=True
    
    alt discretizer='quartile'
        LTE->>Disc: Create QuartileDiscretizer
    else discretizer='decile'
        LTE->>Disc: Create DecileDiscretizer
    else discretizer='entropy'
        LTE->>Disc: Create EntropyDiscretizer
    else if training_data_stats provided
        LTE->>Disc: Create StatsDiscretizer
    end
    
    User->>LTE: explain_instance()
    LTE->>Disc: discretize(data_row)
    Note over LTE,Disc: Generate feature names
    
    LTE->>LTE: __data_inverse()
    LTE->>Disc: undiscretize(data)
    Note over LTE,Disc: Create perturbations
    
    LTE-->>User: Return Explanation
```

When explaining an instance:

1. The instance is discretized to generate interpretable feature names
2. Perturbations are created using the undiscretize method
3. The explanation uses the discretized feature names for better interpretability

Sources: [lime/lime_tabular.py:125-176](), [lime/lime_tabular.py:217-237](), [lime/lime_tabular.py:426-433](), [lime/lime_tabular.py:575-577]()

## Configuration Options

When initializing `LimeTabularExplainer`, the following parameters control discretization:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `discretize_continuous` | Whether to discretize continuous features | `True` |
| `discretizer` | Type of discretizer to use | `'quartile'` |
| `training_data_stats` | Pre-computed statistics for `StatsDiscretizer` | `None` |

Example:

```python
# Use DecileDiscretizer
explainer = LimeTabularExplainer(training_data, 
                               discretize_continuous=True,
                               discretizer='decile')

# Use EntropyDiscretizer
explainer = LimeTabularExplainer(training_data, 
                               discretize_continuous=True,
                               discretizer='entropy',
                               training_labels=y)
```

Sources: [lime/lime_tabular.py:137-176]()

## Summary

Discretizers are a critical component in LIME's tabular explainer, transforming continuous features into interpretable discrete bins. They serve two main purposes:

1. Creating human-readable feature representations for explanations
2. Enabling the generation of meaningful perturbations around an instance

When creating custom discretizers, you must implement the `bins()` method to define custom discretization boundaries. For more on creating custom discretizers, see [Custom Discretizers](#6.1).

Sources: [lime/discretize.py:91-98]()

---

# Page: Domain Mappers

# Domain Mappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lime/explanation.py](lime/explanation.py)
- [lime/lime_image.py](lime/lime_image.py)
- [lime/lime_tabular.py](lime/lime_tabular.py)
- [lime/lime_text.py](lime/lime_text.py)

</details>



Domain Mappers are key components in the LIME framework that bridge the gap between the numeric internal representation of features and their domain-specific, human-readable representation. They handle the translation of feature IDs to meaningful feature names and provide specialized visualization capabilities for different data types (tabular, text, and image). For information about using Domain Mappers to create custom explanations, see [Custom Domain Mappers](#6.2).

## Purpose and Overview

Domain Mappers serve as translators that convert LIME's numerical explanations (consisting of feature IDs and weights) into human-interpretable formats. They provide two core functions:

1. Converting feature IDs to domain-specific representations (e.g., column names in tabular data, words in text)
2. Generating appropriate visualizations for the explained instances (e.g., HTML tables, highlighted text)

These capabilities are critical for making LIME explanations understandable and useful to end-users.

```mermaid
flowchart TD
    A["Internal LIME Representation<br>[(feature_id, weight),...]"] --> B["DomainMapper"]
    B --> C["Human-Readable Explanation<br>[(feature_name, weight),...]"]
    B --> D["Domain-Specific Visualization<br>(HTML, highlighted text, image masks)"]
    
    subgraph "Domain Mappers by Data Type"
        E["TableDomainMapper"]
        F["TextDomainMapper"]
        G["ImageDomainMapper"]
    end
    
    B --- E
    B --- F
    B --- G
```

Sources: [lime/explanation.py:23-70](), [lime/lime_tabular.py:27-115](), [lime/lime_text.py:18-78]()

## Base DomainMapper Class

The `DomainMapper` class is an abstract base class defined in `explanation.py` that provides the interface for all domain-specific implementations. It defines two key methods:

1. `map_exp_ids`: Maps numerical feature IDs to domain-specific feature names
2. `visualize_instance_html`: Generates HTML visualizations for the explanation

These methods are implemented by domain-specific subclasses to provide appropriate functionality for different data types.

```mermaid
classDiagram
    class DomainMapper {
        +map_exp_ids(exp, **kwargs)
        +visualize_instance_html(exp, label, div_name, exp_object_name, **kwargs)
    }
    
    class TableDomainMapper {
        +feature_names
        +feature_values
        +categorical_features
        +discretized_feature_names
        +map_exp_ids(exp)
        +visualize_instance_html(exp, label, div_name, exp_object_name, show_table, show_all)
    }
    
    class TextDomainMapper {
        +indexed_string
        +map_exp_ids(exp, positions)
        +visualize_instance_html(exp, label, div_name, exp_object_name, text, opacity)
    }
    
    class ImageExplanation {
        +image
        +segments
        +get_image_and_mask(label, positive_only, negative_only, hide_rest, num_features, min_weight)
    }
    
    DomainMapper <|-- TableDomainMapper
    DomainMapper <|-- TextDomainMapper
```

Sources: [lime/explanation.py:23-70]()

## DomainMapper Implementations

LIME provides different DomainMapper implementations for various data types.

### TableDomainMapper

`TableDomainMapper` handles explanations for tabular data. It maps feature IDs to feature names and generates HTML tables showing features and their contributions.

Key properties:
- `feature_names`: List of feature names 
- `feature_values`: List of values from the original instance
- `categorical_features`: List of categorical feature indices
- `discretized_feature_names`: Names of discretized features (if discretization was applied)

The `visualize_instance_html` method generates an HTML table that shows:
- Feature names
- Original feature values  
- Feature importance weights

```mermaid
flowchart LR
    subgraph "Internal Representation"
        A["[(3, 0.75), <br>(1, 0.5), <br>(7, -0.25)]"]
    end
    
    subgraph "TableDomainMapper"
        B["map_exp_ids()"]
        C["visualize_instance_html()"]
    end
    
    subgraph "Human-Readable Format"
        D["[('Age=45', 0.75), <br>('Income>75K', 0.5), <br>('Gender=Male', -0.25)]"]
        E["HTML Table Visualization"]
    end
    
    A --> B
    B --> D
    A --> C
    C --> E
```

Sources: [lime/lime_tabular.py:27-115]()

### TextDomainMapper

`TextDomainMapper` handles explanations for text data. It maps feature IDs to words or word positions and generates HTML with highlighted text.

Key properties:
- `indexed_string`: An `IndexedString` object that tracks words and their positions

The `map_exp_ids` method can return:
- Just words: `('word', weight)`
- Words with positions: `('word_3-6-12', weight)` (word at positions 3, 6, and 12)

The `visualize_instance_html` method generates HTML with text where important words are highlighted according to their contribution weights.

```mermaid
flowchart LR
    subgraph "Internal Representation"
        A["[(5, 0.8), <br>(12, 0.6), <br>(3, -0.3)]"]
    end
    
    subgraph "TextDomainMapper"
        B["map_exp_ids()"]
        C["visualize_instance_html()"]
    end
    
    subgraph "Human-Readable Format"
        D["[('excellent', 0.8), <br>('recommend', 0.6), <br>('but', -0.3)]"]
        E["Highlighted Text<br>HTML Visualization"]
    end
    
    A --> B
    B --> D
    A --> C
    C --> E
```

Sources: [lime/lime_text.py:18-78]()

### Image Explanations

For image data, LIME uses a different approach. Instead of a direct `DomainMapper` subclass, it provides an `ImageExplanation` class that stores the image, segments (superpixels), and explanation details.

Key functionality:
- `get_image_and_mask`: Generates visualization by highlighting superpixels according to their importance

The visualization consists of:
- Original image with important superpixels highlighted
- Mask showing which superpixels contribute positively or negatively

```mermaid
flowchart LR
    subgraph "Internal Representation"
        A["[(10, 0.9), <br>(23, 0.7), <br>(5, -0.6)]"]
    end
    
    subgraph "ImageExplanation"
        B["get_image_and_mask()"]
    end
    
    subgraph "Human-Readable Format"
        C["Highlighted Image<br>with Important Segments"]
        D["Segment Mask<br>(Positive/Negative Regions)"]
    end
    
    A --> B
    B --> C
    B --> D
```

Sources: [lime/lime_image.py:18-87]()

## Integration with Explainers

Domain Mappers are created by their corresponding explainers and passed to the `Explanation` object. This process ensures that explanations can be properly presented in human-readable format.

```mermaid
sequenceDiagram
    participant User
    participant Explainer as "LimeExplainer<br>(Tabular/Text/Image)"
    participant DM as "DomainMapper"
    participant Exp as "Explanation"
    
    User->>Explainer: explain_instance()
    Explainer->>DM: Create appropriate DomainMapper
    Note over DM: Stores mapping between<br>feature IDs and domain-specific names
    Explainer->>Exp: Create Explanation with DomainMapper
    Explainer->>Exp: Add local_exp (feature IDs and weights)
    Exp->>User: Return Explanation object
    User->>Exp: as_list()/as_html()
    Exp->>DM: map_exp_ids()/visualize_instance_html()
    DM->>Exp: Human-readable explanation/visualization
    Exp->>User: Visualization in appropriate format
```

Sources: [lime/lime_tabular.py:435-443](), [lime/lime_text.py:412-434](), [lime/lime_image.py:209-222]()

## Domain Mappers and Explanation Objects

The relationship between Domain Mappers and the `Explanation` class is a key element of LIME's architecture. The `Explanation` object receives feature IDs and weights for each explanation, but it relies on the Domain Mapper to convert these into a human-readable format.

```mermaid
classDiagram
    class Explanation {
        +domain_mapper
        +mode
        +class_names
        +local_exp
        +intercept
        +score
        +as_list(label)
        +as_map()
        +as_html(labels, predict_proba, show_predicted_value)
        +as_pyplot_figure(label)
        +show_in_notebook(labels, predict_proba, show_predicted_value)
    }
    
    class DomainMapper {
        +map_exp_ids(exp)
        +visualize_instance_html(exp, label, div_name, exp_object_name)
    }
    
    Explanation o-- DomainMapper : uses
```

Key methods where Domain Mapper is used:
- `as_list()`: Calls `domain_mapper.map_exp_ids()` to convert IDs to human-readable names
- `as_html()`: Calls `domain_mapper.visualize_instance_html()` for domain-specific visualization

Sources: [lime/explanation.py:73-327]()

## Domain Mappers in the LIME Workflow

The following diagram shows how Domain Mappers fit into the overall LIME workflow:

```mermaid
flowchart TD
    A["Data Instance<br>(tabular/text/image)"] --> B["LimeExplainer.explain_instance()"]
    B --> C["Generate Perturbed Samples<br>and Get Model Predictions"]
    C --> D["Train Local Linear Model"]
    D --> E["Select Important Features<br>(feature_ids with weights)"]
    E --> F["Create Domain-Specific Mapper"]
    F --> G["Explanation Object<br>with Domain Mapper"]
    G --> H1["as_list()"]
    G --> H2["as_html()"]
    G --> H3["as_pyplot_figure()"]
    
    H1 --> I1["Human-Readable Feature Names<br>with Weights"]
    H2 --> I2["Interactive HTML<br>Visualization"]
    H3 --> I3["Matplotlib<br>Visualization"]
```

Sources: [lime/lime_tabular.py:299-473](), [lime/lime_text.py:368-434](), [lime/lime_image.py:129-222]()

## Table Mapping Domain Mapper Classes to Data Types

| Domain Mapper Class | Data Type | Key Capabilities | Implementation File |
|---------------------|-----------|------------------|---------------------|
| TableDomainMapper   | Tabular   | Maps feature IDs to column names; Generates HTML tables | lime_tabular.py |
| TextDomainMapper    | Text      | Maps feature IDs to words; Generates highlighted text | lime_text.py |
| ImageExplanation*   | Image     | Highlights important image segments (superpixels) | lime_image.py |

\* `ImageExplanation` is not a direct subclass of `DomainMapper` but serves a similar purpose for image data.

Sources: [lime/lime_tabular.py:27-115](), [lime/lime_text.py:18-78](), [lime/lime_image.py:18-87]()

## Summary

Domain Mappers are essential components in the LIME framework that allow for translating the internal numerical explanations into human-readable format. Each data type (tabular, text, image) has its own specialized implementation that handles the unique requirements of that domain.

The key responsibilities of Domain Mappers are:
1. Translating feature IDs to domain-specific names
2. Generating appropriate visualizations for explanations

By understanding Domain Mappers, users can better interpret LIME explanations and developers can extend LIME to support new data types by implementing custom Domain Mappers. For information on implementing custom Domain Mappers, see [Custom Domain Mappers](#6.2).

---

# Page: Submodular Pick

# Submodular Pick

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lime/submodular_pick.py](lime/submodular_pick.py)

</details>



## Purpose and Scope

Submodular Pick (SP-LIME) is an advanced feature of the LIME framework that helps users understand global model behavior by selecting a representative subset of local explanations. While individual LIME explanations provide local interpretability for single predictions, Submodular Pick addresses the challenge of getting a global understanding of model behavior by intelligently selecting a diverse and representative set of explanations.

For information about the core LIME algorithm, see [Core Algorithm](#2.1). For details about Explanation objects, see [Explanation Objects](#2.2).

## Overview

Submodular Pick works by generating multiple local explanations and then selecting a subset that maximizes the coverage of important features across the dataset. This technique is particularly useful when you want to:

1. Identify representative explanations from a large dataset
2. Understand global model behavior through a minimal set of examples
3. Present diverse and non-redundant explanations to users

```mermaid
flowchart TD
    A["Dataset"] --> B["Generate Multiple Local Explanations"]
    B --> C["Create Explanation Matrix (W)"]
    C --> D["Calculate Global Feature Importance"]
    D --> E["Select Representative Explanations (Greedy Algorithm)"]
    E --> F["SP-LIME Explanations"]
    
    classDef node font-family:monospace
```

Sources: [lime/submodular_pick.py:5-13]()

## Implementation

The Submodular Pick functionality is implemented in the `SubmodularPick` class in the LIME framework. This class takes an explainer, data, and a prediction function, generates multiple explanations, and then selects a representative subset.

```mermaid
classDiagram
    class SubmodularPick {
        -explainer
        -explanations[]
        -sp_explanations[]
        -V[]
        +__init__(explainer, data, predict_fn, ...)
    }
    
    class Explanation {
        +as_list()
        +available_labels()
    }
    
    SubmodularPick "1" --> "many" Explanation : contains
```

Sources: [lime/submodular_pick.py:5-13](), [lime/submodular_pick.py:69-127]()

## Algorithm

The Submodular Pick algorithm works in several steps:

1. **Generate Candidate Explanations**: Create explanations for a set of instances, either by sampling or using the entire dataset.
2. **Create Explanation Matrix**: Construct a matrix W where rows represent instances and columns represent features.
3. **Calculate Global Importance**: Compute the importance of each feature across all explanations.
4. **Select Representative Explanations**: Use a greedy algorithm to select explanations that maximize feature coverage.

```mermaid
flowchart TD
    A["Input: data, explainer, predict_fn"]
    B["Generate explanations for sampled instances"]
    C["Identify unique features across all explanations"]
    D["Create explanation matrix W (instances × features)"]
    E["Calculate global feature importance"]
    F["Iteratively select instances that maximize coverage"]
    G["Output: sp_explanations (representative subset)"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Sources: [lime/submodular_pick.py:51-127]()

### Explanation Matrix and Feature Coverage

The heart of the Submodular Pick algorithm is the explanation matrix W and the coverage function:

1. **Explanation Matrix (W)**: A matrix where:
   - Each row i represents an explanation for an instance
   - Each column j represents a feature
   - The value W[i,j] is the weight/importance of feature j in explanation i

2. **Global Importance Vector**: Calculated as the square root of the sum of absolute values in each column of W.

3. **Coverage Function**: Measures how well a subset of explanations covers important features.

```mermaid
graph TD
    subgraph "Explanation Matrix (W)"
        W["W[i,j] = importance of feature j in explanation i"]
    end
    
    subgraph "Global Importance Vector"
        I["I[j] = √(∑|W[i,j]|)"]
    end
    
    subgraph "Coverage Function"
        C["Coverage(V) = ∑(I[j] × (feature j is covered by V))"]
    end
    
    W --> I
    W --> C
    I --> C
```

Sources: [lime/submodular_pick.py:87-108](), [lime/submodular_pick.py:110-126]()

## Usage

The `SubmodularPick` class is initialized with an explainer, data, and prediction function, along with several optional parameters to control the explanation generation and selection process.

### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `explainer` | Object | A LIME explainer (TabularExplainer, TextExplainer, ImageExplainer) |
| `data` | numpy array | Input data where each row is a single instance |
| `predict_fn` | Function | Function that takes input features and returns predictions |
| `method` | String | 'sample' or 'full', indicating whether to sample or use all data |
| `sample_size` | Integer | Number of instances to explain if method='sample' |
| `num_exps_desired` | Integer | Number of representative explanations to return |
| `num_features` | Integer | Maximum number of features to include in each explanation |

Sources: [lime/submodular_pick.py:15-49]()

### Attributes

After initialization, the `SubmodularPick` object contains:

| Attribute | Description |
|-----------|-------------|
| `explanations` | List of all generated explanation objects |
| `sp_explanations` | List of representative explanation objects selected by the algorithm |
| `V` | List of indices of the selected explanations in the original list |

Sources: [lime/submodular_pick.py:47-49](), [lime/submodular_pick.py:127-128]()

## Implementation Details

### Sampling Method

When `method='sample'`, the algorithm randomly samples instances from the data:

```python
if method == 'sample':
    if sample_size > len(data):
        warnings.warn("Requested sample size larger than size of input data. Using all data")
        sample_size = len(data)
    all_indices = np.arange(len(data))
    np.random.shuffle(all_indices)
    sample_indices = all_indices[:sample_size]
```

Sources: [lime/submodular_pick.py:55-62]()

### Feature Extraction and Matrix Creation

The algorithm extracts all unique features from the explanations and creates the explanation matrix:

```python
# Find all the explanation model features used. Defines the dimension d'
features_dict = {}
feature_iter = 0
for exp in self.explanations:
    labels = exp.available_labels() if exp.mode == 'classification' else [1]
    for label in labels:
        for feature, _ in exp.as_list(label=label):
            if feature not in features_dict.keys():
                features_dict[feature] = (feature_iter)
                feature_iter += 1
```

Sources: [lime/submodular_pick.py:87-97]()

### Greedy Selection Algorithm

The greedy selection algorithm picks explanations that maximize feature coverage:

```python
# Now run the SP-LIME greedy algorithm
remaining_indices = set(range(len(self.explanations)))
V = []
for _ in range(num_exps_desired):
    best = 0
    best_ind = None
    current = 0
    for i in remaining_indices:
        current = np.dot(
                (np.sum(abs(W)[V + [i]], axis=0) > 0), importance
                )  # coverage function
        if current >= best:
            best = current
            best_ind = i
    V.append(best_ind)
    remaining_indices -= {best_ind}
```

Sources: [lime/submodular_pick.py:110-126]()

## Integration with LIME Workflow

Submodular Pick typically fits into a LIME workflow after individual explanations have been generated, serving as a way to get global insights from local explanations.

```mermaid
sequenceDiagram
    participant User
    participant Model as "Black-box Model"
    participant LIME as "LIME Explainer"
    participant SP as "SubmodularPick"
    
    User->>Model: Train model
    User->>LIME: Create explainer
    User->>SP: Initialize SubmodularPick(explainer, data, predict_fn)
    SP->>LIME: Generate multiple explanations
    SP->>SP: Create explanation matrix W
    SP->>SP: Calculate feature importance
    SP->>SP: Select representative explanations
    SP-->>User: Return sp_explanations
    User->>User: Analyze representative explanations for global insights
```

Sources: [lime/submodular_pick.py:15-49](), [lime/submodular_pick.py:69-127]()

## Practical Considerations

- **Computational Complexity**: Generating many explanations can be computationally expensive, especially for large datasets. Using `method='sample'` with an appropriate `sample_size` can help manage this.
- **Number of Explanations**: The `num_exps_desired` parameter controls the trade-off between coverage and the number of explanations to analyze.
- **Feature Coverage**: The algorithm prioritizes covering important features, making it effective for identifying diverse explanations.
- **Classification vs. Regression**: The implementation handles both classification and regression models by adjusting how it processes the explanations.

Sources: [lime/submodular_pick.py:91](), [lime/submodular_pick.py:102]()

---

# Page: Explainers

# Explainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lime/lime_image.py](lime/lime_image.py)
- [lime/lime_tabular.py](lime/lime_tabular.py)
- [lime/lime_text.py](lime/lime_text.py)

</details>



This document provides detailed information about the explainer components in the LIME framework. Explainers are the high-level interfaces that users interact with to generate explanations for their machine learning models. They handle different data types and provide appropriate methods for perturbation, feature representation, and visualization.

For information about the core algorithm that powers these explainers, see [Core Algorithm](#2.1). For details on how explanations are represented, see [Explanation Objects](#2.2).

## Explainer Types Overview

LIME provides specialized explainers for different data types, each designed to handle the unique characteristics of their respective domains:

```mermaid
graph TD
    subgraph "Explainer Classes"
        LT["LimeTabularExplainer"]
        LX["LimeTextExplainer"]
        LI["LimeImageExplainer"]
        RT["RecurrentTabularExplainer"]
    end
    
    subgraph "Core Components"
        LB["lime_base.LimeBase"]
        EO["explanation.Explanation"]
    end
    
    subgraph "Domain Mappers"
        TDM["TableDomainMapper"]
        TXDM["TextDomainMapper"]
        IMG["ImageExplanation"]
    end
    
    subgraph "Data Processing"
        IS["IndexedString/IndexedCharacters"]
        SA["SegmentationAlgorithm"]
        BD["BaseDiscretizer Implementations"]
    end
    
    LT --> LB
    LX --> LB
    LI --> LB
    RT --> LT
    
    LT --> TDM
    LX --> TXDM
    LI --> IMG
    
    LT --> BD
    LX --> IS
    LI --> SA
    
    TDM --> EO
    TXDM --> EO
    IMG --> EO
```

Sources: [lime/lime_tabular.py:117-580](), [lime/lime_text.py:301-485](), [lime/lime_image.py:89-272]()

## Common Explainer Architecture

All explainers in LIME share a common architectural pattern, despite their differences in handling specific data types:

```mermaid
sequenceDiagram
    participant User
    participant Explainer as "Explainer (Tab/Text/Image)"
    participant DomainMapper as "Domain Mapper"
    participant LimeBase as "LimeBase"
    participant ML as "User's ML Model"
    
    User->>Explainer: explain_instance(instance, predict_fn)
    Explainer->>Explainer: Generate perturbed samples
    Explainer->>ML: Get predictions for samples
    ML-->>Explainer: Return predictions
    Explainer->>LimeBase: explain_instance_with_data()
    LimeBase->>LimeBase: Train local model
    LimeBase->>LimeBase: Feature selection
    LimeBase-->>Explainer: Return coefficients
    Explainer->>DomainMapper: Create with feature data
    Explainer->>User: Return Explanation object
```

Sources: [lime/lime_tabular.py:299-473](), [lime/lime_text.py:368-434](), [lime/lime_image.py:129-222]()

### Key Components in All Explainers

Each LIME explainer includes these essential components:

1. **Constructor** - Initializes the explainer with parameters for:
   - Kernel function and width
   - Feature selection method
   - Random state for reproducibility
   - Domain-specific options

2. **explain_instance** method - The main API for generating explanations:
   - Takes an instance to explain and a prediction function
   - Returns an Explanation object with results

3. **Data perturbation** - Domain-specific methods for:
   - Generating synthetic neighborhood samples
   - Converting samples to a format the model can use
   - Computing distances between samples

Sources: [lime/lime_tabular.py:126-282](), [lime/lime_text.py:306-366](), [lime/lime_image.py:98-127]()

## Tabular Explainers

### LimeTabularExplainer

`LimeTabularExplainer` handles tabular data (matrices) with both continuous and categorical features.

#### Key Features

- Supports classification and regression models
- Handles continuous features via discretization or normal sampling
- Processes categorical features through binary encoding
- Can sample around the specific instance or the feature distribution
- Supports sparse matrices for high-dimensional data

#### Initialization Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| training_data | 2D numpy array of training data | Required |
| mode | "classification" or "regression" | "classification" |
| training_labels | Labels for training data (optional) | None |
| feature_names | List of feature names | Auto-generated |
| categorical_features | List of categorical feature indices | [] |
| discretize_continuous | Whether to discretize continuous features | True |
| discretizer | Method for discretization | "quartile" |
| sample_around_instance | Sample from distribution centered on instance | False |
| random_state | For reproducibility | None |

Sources: [lime/lime_tabular.py:117-195]()

#### Workflow

The `explain_instance` method follows this process:

1. Generate perturbed samples via `__data_inverse`
2. Get predictions from the user's model
3. Scale data and compute instance distances
4. Create a domain mapper with feature information
5. Use `LimeBase` to learn the local model and select features
6. Return an Explanation object with results

Sources: [lime/lime_tabular.py:299-473]()

### RecurrentTabularExplainer

`RecurrentTabularExplainer` extends `LimeTabularExplainer` to handle data for recurrent neural networks where the shape is (n_samples, n_timesteps, n_features).

Key differences:
- Reshapes 3D input to 2D format internally
- Modifies feature names to include time dimension (e.g., "feature_t-1")
- Wraps the prediction function to handle reshaping

Sources: [lime/lime_tabular.py:581-730]()

## Text Explainers

### LimeTextExplainer

`LimeTextExplainer` explains text classifiers by manipulating text data at the word or character level.

#### Key Features

- Works with any text classifier that accepts strings
- Can process text at word or character level
- Supports bag-of-words or positional features
- Perturbs instances by removing words/characters
- Visualizes explanations with highlighted text

```mermaid
graph TD
    subgraph "LimeTextExplainer Components"
        LTE["LimeTextExplainer"]
        IS["IndexedString"]
        IC["IndexedCharacters"]
        TDM["TextDomainMapper"]
    end
    
    LTE -->|"Uses for word-level"| IS
    LTE -->|"Uses for char-level"| IC
    LTE -->|"Creates"| TDM
    
    IS -->|"Provides to"| TDM
    IC -->|"Provides to"| TDM
    
    subgraph "Text Processing"
        PTD["Perturb text data"]
        ITD["Index tokens/chars"]
        RPT["Remove parts of text"]
    end
    
    IS -->|"Performs"| ITD
    IS -->|"Performs"| RPT
    IC -->|"Performs"| ITD
    IC -->|"Performs"| RPT
    LTE -->|"Performs"| PTD
```

Sources: [lime/lime_text.py:301-485]()

#### Initialization Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| kernel_width | Kernel width for similarity function | 25 |
| split_expression | Regex or callable to split text | r'\W+' |
| bow | If True, treat as bag-of-words | True |
| char_level | If True, explain at character level | False |
| feature_selection | Method for feature selection | 'auto' |

Sources: [lime/lime_text.py:306-366]()

#### Auxiliary Classes

**IndexedString/IndexedCharacters**
- Map between original text and feature representation
- Track positions of words/characters
- Handle text perturbation through removal

Sources: [lime/lime_text.py:81-299]()

## Image Explainers

### LimeImageExplainer

`LimeImageExplainer` explains image classifiers by manipulating image segments (superpixels).

#### Key Features

- Works with RGB or grayscale images
- Uses image segmentation to identify coherent regions
- Perturbs by selectively hiding/showing segments
- Visualizes explanations with colored segment overlays

```mermaid
flowchart TD
    subgraph "LimeImageExplainer Process"
        I["Input Image"] --> S["Segment Image"]
        S --> P["Perturb Segments"]
        P --> M["Get Model Predictions"]
        M --> LM["Learn Local Model"]
        LM --> V["Visualize Explanation"]
    end
    
    subgraph "ImageExplanation"
        GIM["get_image_and_mask()"]
        ST["Store segments/weights"]
    end
    
    LM --> ST
    ST --> GIM
    GIM --> V
```

Sources: [lime/lime_image.py:89-272]()

#### ImageExplanation

Unlike other explainers that use domain mappers, `LimeImageExplainer` returns an `ImageExplanation` object that:
- Stores the original image and segments
- Contains methods to visualize the explanation
- Provides access to segment importance scores

Sources: [lime/lime_image.py:18-87]()

## Common Parameters Across Explainers

The following table shows parameters that are common across all explainer types:

| Parameter | Description | Used By |
|-----------|-------------|---------|
| kernel_width | Controls locality of explanation | All explainers |
| kernel | Custom similarity function | All explainers |
| feature_selection | Method for selecting features | All explainers |
| random_state | For reproducibility | All explainers |
| num_features | Max features in explanation | explain_instance() |
| num_samples | Size of neighborhood | explain_instance() |
| labels | Classes to explain | explain_instance() |
| top_labels | Most probable classes | explain_instance() |

Sources: [lime/lime_tabular.py:126-188](), [lime/lime_text.py:306-366](), [lime/lime_image.py:98-127]()

## Explainer Return Values

All explainers return an explanation object, but the content and visualization varies by data type:

| Explainer | Return Type | Visualization Methods |
|-----------|-------------|----------------------|
| LimeTabularExplainer | Explanation | as_list(), as_map(), show_in_notebook() |
| LimeTextExplainer | Explanation | as_list(), as_html() with text highlighting |
| LimeImageExplainer | ImageExplanation | get_image_and_mask() |

Sources: [lime/lime_tabular.py:467-473](), [lime/lime_text.py:433-434](), [lime/lime_image.py:219-222]()

## Usage Pattern Across Explainers

Despite differences in data handling, all explainers share a common usage pattern:

1. Initialize the explainer with training data or parameters
2. Call `explain_instance()` with:
   - An instance to explain
   - A prediction function from your model
   - Optional parameters for the explanation
3. Use the returned explanation object to:
   - Access feature importance scores
   - Visualize the explanation
   - Evaluate the quality of the explanation

This consistency makes it easier to work with different data types using the same overall approach.

Sources: [lime/lime_tabular.py:299-473](), [lime/lime_text.py:368-434](), [lime/lime_image.py:129-222]()

---

# Page: Tabular Explainer

# Tabular Explainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lime/lime_tabular.py](lime/lime_tabular.py)
- [lime/tests/test_lime_tabular.py](lime/tests/test_lime_tabular.py)
- [lime/tests/test_lime_text.py](lime/tests/test_lime_text.py)

</details>



This page documents the Tabular Explainer component of LIME, which is responsible for explaining predictions on tabular (matrix) data. Tabular Explainer handles feature values in a data matrix format, where each row represents an instance and each column represents a feature. For text data explanations, see [Text Explainer](#3.2), and for image data explanations, see [Image Explainer](#3.3).

## Overview

`LimeTabularExplainer` is one of the core explainer types in LIME that handles structured tabular data. It works by perturbing input features, generating locally weighted linear models, and identifying the most important features contributing to a specific prediction.

```mermaid
flowchart TB
    subgraph "Input"
        A["Training Data Matrix"]
        B["Instance to Explain"]
        C["Prediction Function"]
    end

    subgraph "LimeTabularExplainer"
        D["Discretizer (Optional)"]
        E["Tabular Data Perturbation"]
        F["Feature Scaling"]
        G["Local Linear Model Training"]
    end

    subgraph "Output"
        H["Explanation Object"]
        I["Feature Importance Visualization"]
    end

    A --> D
    B --> E
    D --> E
    E --> F
    F --> G
    C --> G
    G --> H
    H --> I

    classDef default stroke-width:1px
```

Sources: [lime/lime_tabular.py:117-299](), [lime/lime_tabular.py:299-473]()

## Core Components

The Tabular Explainer consists of two primary classes:

### TableDomainMapper

`TableDomainMapper` maps feature IDs to feature names and generates table views for visualization. It extends the abstract `DomainMapper` class and specializes in mapping tabular data:

```mermaid
classDiagram
    class DomainMapper {
        <<abstract>>
        +map_exp_ids()
        +visualize_instance_html()
    }
    
    class TableDomainMapper {
        +feature_names
        +feature_values
        +scaled_row
        +categorical_features
        +discretized_feature_names
        +feature_indexes
        +map_exp_ids()
        +visualize_instance_html()
    }
    
    DomainMapper <|-- TableDomainMapper
```

Sources: [lime/lime_tabular.py:27-115]()

### LimeTabularExplainer

`LimeTabularExplainer` is the main class that explains predictions on tabular data. It handles both numerical and categorical features:

- For numerical features: It perturbs values by sampling from a normal distribution.
- For categorical features: It creates binary features indicating if the value is the same as the original instance.

Sources: [lime/lime_tabular.py:117-580]()

### RecurrentTabularExplainer

`RecurrentTabularExplainer` extends `LimeTabularExplainer` to handle recurrent neural networks with inputs of shape `(n_samples, n_timesteps, n_features)`. It reshapes the data appropriately for the recurrent model.

Sources: [lime/lime_tabular.py:581-730]()

## Workflow

### Initialization

When initializing the `LimeTabularExplainer`, you provide training data and configuration options. The explainer processes the training data to understand feature distributions and prepares for generating explanations.

```mermaid
flowchart TB
    A["Initialize LimeTabularExplainer"]
    B["Process Training Data"]
    C["Setup Discretizer (if enabled)"]
    D["Analyze Categorical Features"]
    E["Create Feature Mappings"]
    
    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
    
    classDef default stroke-width:1px
```

Key initialization parameters:

| Parameter | Description |
|-----------|-------------|
| `training_data` | Matrix of training data (numpy array) |
| `mode` | 'classification' or 'regression' |
| `feature_names` | Names of features (columns) |
| `categorical_features` | Indices of categorical columns |
| `discretize_continuous` | Whether to discretize continuous features |
| `discretizer` | Type of discretizer ('quartile', 'decile', 'entropy') |
| `sample_around_instance` | Whether to sample from a distribution centered at the instance |
| `random_state` | For reproducible explanations |

Sources: [lime/lime_tabular.py:126-282]()

### Explaining Instances

The core method is `explain_instance()`, which takes an instance to explain and a prediction function, then returns an Explanation object with feature importance scores:

```mermaid
sequenceDiagram
    participant User
    participant Explainer as LimeTabularExplainer
    participant Perturber as Data Perturber
    participant Model as Black Box Model
    participant LimeBase as LIME Base
    participant Explanation as Explanation Object

    User->>Explainer: explain_instance(data_row, predict_fn)
    Explainer->>Perturber: __data_inverse(data_row, num_samples)
    Perturber-->>Explainer: data, inverse
    Explainer->>Explainer: Scale and process data
    Explainer->>Model: predict_fn(inverse)
    Model-->>Explainer: predictions
    Explainer->>LimeBase: explain_instance_with_data(...)
    LimeBase-->>Explainer: coefficients, intercept, score, prediction
    Explainer->>Explanation: Create explanation object
    Explanation-->>User: Explanation with feature importance
```

Sources: [lime/lime_tabular.py:299-473]()

### Data Perturbation

The `__data_inverse` method generates perturbed samples around an instance:

```mermaid
flowchart TB
    A["Original Instance"] --> B{"Discretizer?"}
    
    B -->|"Yes"| C["Discretize Instance"]
    B -->|"No"| D["Process Raw Instance"]
    
    C --> E["Generate n Samples"]
    D --> E
    
    E --> F{"Feature Type?"}
    
    F -->|"Categorical"| G["Sample According to Training Distribution"]
    F -->|"Numerical"| H["Sample from Normal Distribution"]
    
    G --> I["Create Binary Features for Categorical"]
    H --> J["Apply Scaling and Mean-Centering"]
    
    I --> K["Perturbed Samples"]
    J --> K
    
    classDef default stroke-width:1px
```

Sources: [lime/lime_tabular.py:475-578]()

## Feature Processing

The Tabular Explainer handles different types of features:

1. **Categorical Features**:
   - Each categorical feature is represented as binary (0/1) in the perturbed data
   - Values are sampled based on feature frequencies in the training data

2. **Continuous Features**:
   - Can be discretized using different discretization methods
   - Available discretizers: QuartileDiscretizer, DecileDiscretizer, EntropyDiscretizer, StatsDiscretizer
   - When not discretized, values are perturbed from a normal distribution

3. **Discretization**:
   - Makes explanations more interpretable
   - Converts continuous features into categorical bins
   - Explainer creates binary features for each bin

Sources: [lime/lime_tabular.py:200-245](), [lime/lime_tabular.py:502-576]()

## Explanation Process

When explaining a prediction, the Tabular Explainer follows these steps:

1. Generate perturbed instances using `__data_inverse`
2. Get predictions from the model for all perturbed instances
3. Calculate distances between perturbed instances and the original instance
4. Train a local linear model using the perturbed instances, predictions, and distances
5. Extract feature importance from the linear model
6. Return an Explanation object with the results

This process allows LIME to approximate how the black-box model behaves locally around the instance being explained.

Sources: [lime/lime_tabular.py:299-467]()

## Example Usage

A typical usage pattern for the Tabular Explainer:

1. Import and initialize the explainer:
   ```python
   from lime.lime_tabular import LimeTabularExplainer
   
   explainer = LimeTabularExplainer(
       training_data,
       feature_names=feature_names,
       class_names=class_names,
       discretize_continuous=True
   )
   ```

2. Explain a prediction:
   ```python
   explanation = explainer.explain_instance(
       data_row,
       classifier.predict_proba,
       num_features=10
   )
   ```

3. Visualize the explanation:
   ```python
   explanation.show_in_notebook()
   # or
   explanation.as_pyplot_figure()
   # or
   explanation.as_list()
   ```

Sources: [lime/tests/test_lime_tabular.py:44-62](), [lime/tests/test_lime_tabular.py:97-102]()

## Specialized Tabular Explainer

### RecurrentTabularExplainer

The `RecurrentTabularExplainer` extends the base `LimeTabularExplainer` specifically for recurrent neural networks. It handles 3D input tensors with shape `(n_samples, n_timesteps, n_features)` by:

1. Reshaping the data to a 2D matrix for LIME processing
2. Adapting feature names to include time information
3. Wrapping the prediction function to handle the reshaping

Key differences from the standard Tabular Explainer:
- Feature names are modified to include time information (e.g., "feature_t-1")
- Input data is reshaped between 2D and 3D representations

Sources: [lime/lime_tabular.py:581-730]()

## Key Parameters for explain_instance()

| Parameter | Description |
|-----------|-------------|
| `data_row` | Row of data to explain |
| `predict_fn` | Prediction function of the model |
| `labels` | Labels (classes) to explain |
| `top_labels` | Explain only the top K labels |
| `num_features` | Maximum number of features to include |
| `num_samples` | Number of perturbed samples to generate |
| `distance_metric` | Metric for calculating distances (default: 'euclidean') |
| `model_regressor` | Model for local approximation (default: Ridge regression) |
| `sampling_method` | Method for sampling perturbed instances ('gaussian' or 'lhs') |

Sources: [lime/lime_tabular.py:299-342]()

## Relationship to Other Components

The Tabular Explainer integrates with other components of the LIME framework:

```mermaid
flowchart TB
    A["LimeTabularExplainer"]
    B["LimeBase"]
    C["Explanation Object"]
    D["Discretizers"]
    E["TableDomainMapper"]
    F["Visualizations"]
    
    A -->|"uses"| B
    A -->|"creates"| C
    A -->|"uses"| D
    A -->|"creates"| E
    C -->|"generates"| F
    
    classDef default stroke-width:1px
```

Sources: [lime/lime_tabular.py:117-256](), [lime/lime_tabular.py:435-443]()

---

# Page: Text Explainer

# Text Explainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lime/lime_text.py](lime/lime_text.py)
- [lime/tests/test_lime_tabular.py](lime/tests/test_lime_tabular.py)
- [lime/tests/test_lime_text.py](lime/tests/test_lime_text.py)

</details>



The Text Explainer is a specialized component within the LIME framework that provides model-agnostic interpretability for text classifiers. It generates explanations by highlighting which words or characters in a text instance are most important for a model's prediction.

This page explains the architecture, usage, and inner workings of the `LimeTextExplainer` class and its supporting components. For information about tabular data explanations, see [Tabular Explainer](#3.1), and for image explanations, see [Image Explainer](#3.3).

## Overview

The Text Explainer creates explanations by perturbing the input text (removing words or characters), getting predictions from the model for these perturbed instances, and then fitting a linear model locally to understand which words/characters contribute most to the prediction.

```mermaid
flowchart TB
    subgraph "Text Explainer Workflow"
        A["Text Instance"] --> B["Tokenization"]
        B --> C["Generate Perturbed Samples\n(by removing words/characters)"]
        C --> D["Get Predictions\nfrom Black Box Model"]
        D --> E["Train Local Linear Model"]
        E --> F["Select Important Features"]
        F --> G["Return Explanation"]
    end
    
    G --> H["Visualization\n(highlighted text)"]
```

Sources: [lime/lime_text.py:301-434]()

## Architecture

The Text Explainer consists of several key components that work together to generate meaningful explanations:

```mermaid
classDiagram
    class LimeTextExplainer {
        +explain_instance()
        -__data_labels_distances()
    }
    
    class IndexedString {
        +word()
        +string_position()
        +inverse_removing()
    }
    
    class IndexedCharacters {
        +word()
        +string_position()
        +inverse_removing()
    }
    
    class TextDomainMapper {
        +map_exp_ids()
        +visualize_instance_html()
    }
    
    class LimeBase {
        +explain_instance_with_data()
    }
    
    class Explanation {
        +as_list()
        +as_html()
        +as_map()
    }
    
    LimeTextExplainer --> LimeBase: uses
    LimeTextExplainer --> IndexedString: uses with char_level=False
    LimeTextExplainer --> IndexedCharacters: uses with char_level=True
    LimeTextExplainer --> TextDomainMapper: creates
    LimeTextExplainer ..> Explanation: returns
    TextDomainMapper --> IndexedString: references
    TextDomainMapper --> IndexedCharacters: references
```

Sources: [lime/lime_text.py:18-486]()

### Key Components

#### LimeTextExplainer

The main class that users interact with to explain text classifiers. It's initialized with various parameters to customize the explanation process.

```python
LimeTextExplainer(
    kernel_width=25,
    kernel=None,
    verbose=False,
    class_names=None,
    feature_selection='auto',
    split_expression=r'\W+',
    bow=True,
    mask_string=None,
    random_state=None,
    char_level=False
)
```

Key parameters:
- `kernel_width`: Controls the size of the exponential kernel
- `split_expression`: Regular expression or callable used for tokenization
- `bow`: Whether to use bag-of-words approach (True) or positional approach (False)
- `char_level`: Whether to operate at character level (True) or word level (False)

Sources: [lime/lime_text.py:301-367]()

#### Indexers

The Text Explainer uses two types of indexers to process text:

1. **IndexedString**: Tokenizes text at the word level using regex or custom tokenizers
2. **IndexedCharacters**: Treats each character as a token for character-level explanations

Both implement similar interfaces with key methods like `word()`, `string_position()`, and `inverse_removing()` that allow the explainer to:
- Map between feature IDs and actual words/characters
- Track positions of words/characters in the original text
- Generate perturbed instances by removing words/characters

Sources: [lime/lime_text.py:81-298]()

#### TextDomainMapper

Serves as a bridge between the numerical features in the explanation model and the actual words in the text. It provides methods to:
- Map feature IDs to words (`map_exp_ids`)
- Generate HTML visualizations with highlighted words (`visualize_instance_html`)

Sources: [lime/lime_text.py:18-78]()

## Explanation Process

The Text Explainer follows a specific process to generate explanations:

```mermaid
sequenceDiagram
    participant User
    participant LTE as LimeTextExplainer
    participant IS as IndexedString/IndexedCharacters
    participant TDM as TextDomainMapper
    participant BM as Black Box Model
    participant LB as LimeBase
    participant E as Explanation

    User->>LTE: explain_instance(text, predict_fn)
    LTE->>IS: Create indexed representation
    LTE->>TDM: Create domain mapper
    
    LTE->>LTE: __data_labels_distances()
    activate LTE
    
    LTE->>IS: Generate perturbed instances
    loop for each sample
        IS->>IS: Remove random words/characters
    end
    
    LTE->>BM: Get predictions for perturbed instances
    BM-->>LTE: Return predictions
    
    deactivate LTE
    
    LTE->>LB: explain_instance_with_data()
    LB-->>LTE: Return local model coefficients
    
    LTE->>E: Create Explanation object
    LTE-->>User: Return Explanation
    
    User->>E: Visualize (as_list, as_html)
```

Sources: [lime/lime_text.py:368-434](), [lime/lime_text.py:436-485]()

### Neighborhood Generation

The key innovation in LIME for text is how it generates the neighborhood around the instance being explained:

1. Start with the original text instance
2. Create perturbations by randomly removing words/characters
3. Calculate distances between original and perturbed instances using cosine similarity
4. Weight samples based on these distances when training the local model

This approach allows the explainer to understand the importance of each word/character by observing how the model's prediction changes when it's removed.

Sources: [lime/lime_text.py:436-485]()

## Configuration Options

The Text Explainer offers several configuration options to adapt to different text processing needs:

| Parameter | Description | Default | Use Case |
|-----------|-------------|---------|----------|
| `kernel_width` | Width parameter for the exponential kernel | 25 | Controls locality of the explanation |
| `split_expression` | Regex string or callable for tokenization | `r'\W+'` | Customize how text is tokenized |
| `bow` | Bag-of-words mode | `True` | Set to `False` if word order matters |
| `char_level` | Character-level analysis | `False` | Use `True` for character-level explanations |
| `feature_selection` | Feature selection method | `'auto'` | Choose between 'forward_selection', 'lasso_path', 'none' |
| `random_state` | Random number generator seed | `None` | Set for reproducible explanations |

Sources: [lime/lime_text.py:306-366]()

### Text Tokenization Options

The Text Explainer supports two main approaches to tokenization:

1. **Regex-based tokenization**: Using `split_expression` parameter (default: `r'\W+'`)
2. **Custom tokenization**: Providing a callable function that returns tokens

Example with custom tokenizer:
```python
def my_tokenizer(text):
    return text.split()  # Simple whitespace tokenizer

explainer = LimeTextExplainer(split_expression=my_tokenizer)
```

Sources: [lime/lime_text.py:84-116]()

## Word-level vs Character-level Explanations

The Text Explainer supports both word-level (default) and character-level explanations:

```mermaid
graph TB
    subgraph "Word-level Explanation"
        A1["This is a good movie"] --> B1["Tokenize by words"]
        B1 --> C1["'This', 'is', 'a', 'good', 'movie'"]
        C1 --> D1["Remove random words"]
        D1 --> E1["'This', 'is', 'good', 'movie'"]
        E1 --> F1["Predict and analyze importance"]
    end
    
    subgraph "Character-level Explanation"
        A2["This is a good movie"] --> B2["Tokenize by characters"]
        B2 --> C2["'T', 'h', 'i', 's', ' ', 'i', 's', ..."]
        C2 --> D2["Remove random characters"]
        D2 --> E2["'T', 'h', 's', ' ', 'i', 's', ..."]
        E2 --> F2["Predict and analyze importance"]
    end
```

Word-level explanations are typically more interpretable for most applications, while character-level explanations can be useful for:
- Very short texts
- Character-sensitive models (e.g., spam detection with special characters)
- Languages where word segmentation is challenging

Sources: [lime/lime_text.py:212-298](), [lime/lime_text.py:406-411]()

## Bag-of-words vs Positional Analysis

The `bow` parameter determines whether the Text Explainer treats words as interchangeable regardless of position:

| Mode | `bow=True` (default) | `bow=False` |
|------|----------------------|-------------|
| Description | Treats all occurrences of a word as the same feature | Treats each occurrence of a word as a distinct feature |
| Use Case | Standard text classification | Sequential models (RNNs, LSTMs) |
| Explanation | "The word 'good' is important" | "The 3rd occurrence of 'good' is important" |
| Implementation | Removes all occurrences of a word when sampling | Replaces specific occurrences with a mask string |

Sources: [lime/lime_text.py:92-143](), [lime/lime_text.py:334-344]()

## Usage Example

Here's a typical usage pattern for the Text Explainer:

```python
from lime.lime_text import LimeTextExplainer

# Create explainer
explainer = LimeTextExplainer(class_names=['negative', 'positive'])

# Text instance to explain
text_instance = "This movie is great! I really enjoyed it."

# Explain the prediction
explanation = explainer.explain_instance(
    text_instance,
    classifier_fn=model.predict_proba,  # Model's prediction function
    num_features=6,                    # Number of features to include
    num_samples=2000                   # Number of neighborhood samples
)

# View explanation
print(explanation.as_list())

# Visualize in notebook
explanation.show_in_notebook()
```

Sources: [lime/lime_text.py:368-434](), [lime/tests/test_lime_text.py:19-40]()

## Visualization

The Text Explainer provides several ways to visualize explanations:

1. **as_list()**: Returns a list of (word, weight) tuples
2. **show_in_notebook()**: Interactive visualization in Jupyter notebooks
3. **as_html()**: HTML representation with highlighted text

The visualization highlights words based on their contribution to the prediction - typically positive contributions in green and negative in red, with intensity corresponding to the magnitude of the contribution.

Sources: [lime/lime_text.py:51-78]()

## Behind the Scenes: Perturbation Process

The explanation process relies on creating perturbed samples. Here's how it works:

1. Create a binary vector representing presence (1) or absence (0) of each word
2. First row is all 1's (original document)
3. Generate subsequent rows by randomly setting some entries to 0
4. Convert each row back to text by removing the corresponding words
5. Get predictions for all these perturbed texts
6. Calculate distances between original and perturbed instances
7. Fit a local weighted linear model to these samples

Sources: [lime/lime_text.py:436-485]()

```mermaid
graph TD
    subgraph "Perturbation Example"
        A["Original: 'This is a good movie'"] 
        B["Words: ['This', 'is', 'a', 'good', 'movie']"]
        
        C["Original vector: [1, 1, 1, 1, 1]"]
        D["Perturbed vector 1: [1, 0, 1, 1, 1]"]
        E["Perturbed vector 2: [1, 1, 0, 0, 1]"]
        F["Perturbed vector 3: [0, 1, 1, 1, 0]"]
        
        G["Perturbed text 1: 'This a good movie'"]
        H["Perturbed text 2: 'This is movie'"]
        I["Perturbed text 3: 'is a good'"]
        
        A --> B
        B --> C
        C --> D
        C --> E
        C --> F
        
        D --> G
        E --> H
        F --> I
        
        G --> J["Get model predictions"]
        H --> J
        I --> J
        
        J --> K["Train local linear model"]
        K --> L["Extract feature importance"]
    end
```

Sources: [lime/lime_text.py:436-485]()

## Performance Considerations

When using the Text Explainer, consider the following performance factors:

- **num_samples**: More samples provide more stable explanations but increase computation time
- **char_level**: Character-level analysis generates more features and can be slower
- **bow=False**: Positional analysis creates more unique features
- **feature_selection**: Different methods have different computational costs

For large texts or when generating many explanations, consider:
- Using word-level analysis (`char_level=False`)
- Using bag-of-words approach (`bow=True`)
- Adjusting `num_samples` to balance speed and stability

Sources: [lime/lime_text.py:306-366](), [lime/lime_text.py:436-485]()

---

# Page: Image Explainer

# Image Explainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lime/lime_image.py](lime/lime_image.py)
- [lime/wrappers/scikit_image.py](lime/wrappers/scikit_image.py)

</details>



## Purpose and Overview

The Image Explainer is a specialized component within the LIME framework that generates interpretable explanations for image classification models. It allows users to understand which regions of an image contribute to a specific prediction, highlighting the most influential superpixels that led to the model's decision.

This document details the implementation, architecture, and usage of LIME's image explanation capabilities. For information about other data types, see [Tabular Explainer](#3.1) or [Text Explainer](#3.2).

Sources: [lime/lime_image.py:89-174]()

## Architecture and Workflow

The Image Explainer follows LIME's core approach of creating local interpretable approximations around specific predictions. For images, this involves:

1. Segmenting the image into superpixels
2. Creating perturbed samples by randomly turning superpixels on/off
3. Getting predictions from the black-box model for these perturbed samples
4. Training a linear model on these samples to identify important segments
5. Generating visual explanations highlighting influential superpixels

```mermaid
flowchart TD
    A["Input Image"] --> B["Segmentation\n(quickshift/slic/felzenszwalb)"]
    B --> C["Generate Perturbed Images\n(random superpixel masking)"]
    C --> D["Black-box Model Predictions"]
    D --> E["Linear Model Training"]
    E --> F["Feature Importance\n(superpixel weights)"]
    F --> G["Visual Explanation\n(highlighted superpixels)"]
```

Sources: [lime/lime_image.py:129-174](), [lime/lime_image.py:224-272]()

## Key Components

### LimeImageExplainer

The `LimeImageExplainer` class is the main entry point for generating explanations for image classifiers. It handles the core logic of creating perturbations, collecting predictions, and generating the final explanations.

```mermaid
classDiagram
    class LimeImageExplainer {
        -kernel_width
        -kernel
        -feature_selection
        -random_state
        -base: LimeBase
        +explain_instance()
        -data_labels()
    }
    
    class LimeBase {
        +explain_instance_with_data()
        +feature_selection()
    }
    
    class ImageExplanation {
        +image
        +segments
        +local_exp
        +intercept
        +score
        +get_image_and_mask()
    }
    
    class SegmentationAlgorithm {
        +algo_type
        +target_params
        +__call__()
    }
    
    LimeImageExplainer --> LimeBase : uses
    LimeImageExplainer ..> ImageExplanation : creates
    LimeImageExplainer ..> SegmentationAlgorithm : uses
```

Sources: [lime/lime_image.py:89-128](), [lime/wrappers/scikit_image.py:87-114]()

### ImageExplanation

The `ImageExplanation` class stores and provides methods to visualize the generated explanations. It maintains:

- The original image
- Segmentation information
- Local explanations (weights for each superpixel)
- Prediction scores

Sources: [lime/lime_image.py:18-87]()

## Image Segmentation

The Image Explainer uses segmentation algorithms from scikit-image to divide the input image into interpretable regions (superpixels). This is a critical step, as these segments become the "features" that are perturbed and explained.

### SegmentationAlgorithm

The `SegmentationAlgorithm` class wraps scikit-image segmentation algorithms:

- **quickshift**: Default algorithm, provides good segments with reasonable performance
- **slic**: Simple Linear Iterative Clustering, creates regular grid-like segments
- **felzenszwalb**: Graph-based approach, adaptive to image content

```mermaid
flowchart LR
    A["Image"] --> B["SegmentationAlgorithm"]
    B -- "quickshift" --> C["quickshift segmentation"]
    B -- "slic" --> D["slic segmentation"]
    B -- "felzenszwalb" --> E["felzenszwalb segmentation"]
    C --> F["segmented image\n(labeled array)"]
    D --> F
    E --> F
```

Sources: [lime/wrappers/scikit_image.py:87-114]()

## Explanation Generation Process

### Perturbation Generation

The explanation process starts by creating perturbed versions of the image by toggling superpixels on and off:

1. The original image is segmented into superpixels
2. A "fudged image" is created (with all superpixels set to their mean color or a specified hide color)
3. Multiple perturbed samples are generated by randomly turning superpixels on/off
4. The black-box classifier is called to get predictions for each perturbed sample

```mermaid
flowchart TD
    A["Original Image"] --> B["Image Segmentation"]
    A --> C["Create Fudged Image\n(mean color per segment)"]
    B --> D["Generate Perturbed Images"]
    C --> D
    D --> E["Get Model Predictions\nfor Perturbed Images"]
    
    subgraph "Perturbation Example"
        F["Original"] --- G["Perturbed\n(some segments hidden)"]
    end
```

Sources: [lime/lime_image.py:224-272]()

### Explanation Construction

Once perturbations and predictions are collected:

1. Distances between the original image and perturbed samples are calculated
2. A linear model is trained to approximate the black-box model locally
3. Coefficients from the linear model determine each superpixel's importance
4. The `ImageExplanation` object is populated with these results

```mermaid
flowchart LR
    A["Perturbed Images\nwith Predictions"] --> B["Calculate Distances\n(cosine similarity)"]
    B --> C["Train Linear Model\n(Ridge Regression)"]
    C --> D["Feature Selection"]
    D --> E["Create ImageExplanation"]
    E --> F["Visualize Results"]
```

Sources: [lime/lime_image.py:129-222]()

## Using the Image Explainer

### Initialization

```python
# Create an explainer
explainer = LimeImageExplainer(
    kernel_width=0.25,  # Kernel width for similarity function
    feature_selection='auto'  # Feature selection method
)
```

### Generating Explanations

```python
# Get explanation for an image
explanation = explainer.explain_instance(
    image,                      # 3D numpy array (RGB image)
    classifier_fn,              # Prediction function
    top_labels=5,               # Number of labels to explain
    hide_color=None,            # Color for masked regions
    num_samples=1000,           # Number of perturbed samples
    segmentation_fn=None,       # Custom segmentation function (optional)
    distance_metric='cosine'    # Distance metric for weights
)
```

### Visualizing Explanations

```python
# Get image with highlighted superpixels
image, mask = explanation.get_image_and_mask(
    label,              # Label to explain
    positive_only=True, # Show only positive contributions
    num_features=5,     # Number of superpixels to include
    hide_rest=False     # Whether to gray out other regions
)
```

Sources: [lime/lime_image.py:33-86](), [lime/lime_image.py:129-174]()

## Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `kernel_width` | Width of the exponential kernel used for similarity | 0.25 |
| `num_samples` | Number of perturbed samples to generate | 1000 |
| `num_features` | Maximum number of features (superpixels) in explanation | 100000 |
| `segmentation_fn` | Function used to segment the image | quickshift |
| `distance_metric` | Distance metric used for weighting samples | 'cosine' |
| `hide_color` | Color used to replace masked superpixels | None (mean color) |

Sources: [lime/lime_image.py:98-116](), [lime/lime_image.py:129-174]()

## Explanation Interpretation

The explanation highlights superpixels with colors indicating their contribution:
- For binary explanations (`positive_only=True` or `negative_only=True`): superpixels are either shown or hidden
- For explanations showing both positive and negative contributions: green tint for positive contribution, red for negative

The weight of each superpixel indicates its importance to the prediction.

Sources: [lime/lime_image.py:33-86]()

---

# Page: Specialized Explainers

# Specialized Explainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lime/lime_tabular.py](lime/lime_tabular.py)
- [lime/lime_text.py](lime/lime_text.py)

</details>



This page documents the specialized explainers in the LIME framework that are designed for specific model architectures or data formats beyond the standard tabular, text, and image explainers. Currently, the primary specialized explainer is the `RecurrentTabularExplainer`, which is designed to work with recurrent neural networks (RNNs) that process sequential data.

For information about standard explainers, see:
- [Tabular Explainer](#3.1)
- [Text Explainer](#3.2)
- [Image Explainer](#3.3)

## RecurrentTabularExplainer

The `RecurrentTabularExplainer` extends the base `LimeTabularExplainer` to support recurrent neural networks. It specifically addresses the unique data shape requirements of RNNs, which typically expect input in the format `(n_samples, n_timesteps, n_features)`.

Sources: [lime/lime_tabular.py:581-730]()

### Architecture

This specialized explainer inherits from the standard tabular explainer but provides additional data transformation capabilities to handle the temporal dimension in RNN data.

```mermaid
classDiagram
    class LimeBase {
        +explain_instance_with_data()
        +feature_selection()
    }
    
    class LimeTabularExplainer {
        +explain_instance()
        +__data_inverse()
        -training_data
        -mode
        -feature_names
        -categorical_features
    }
    
    class RecurrentTabularExplainer {
        +explain_instance()
        +_make_predict_proba()
        -n_timesteps
        -n_features
    }
    
    class TableDomainMapper {
        +map_exp_ids()
        +visualize_instance_html()
    }
    
    LimeBase <-- LimeTabularExplainer : uses
    LimeTabularExplainer <|-- RecurrentTabularExplainer : extends
    LimeTabularExplainer --> TableDomainMapper : creates
```

Sources: [lime/lime_tabular.py:581-730]()

### Data Handling

The key difference between the standard tabular explainer and the recurrent explainer is how data is reshaped to handle the temporal dimension. The RecurrentTabularExplainer performs the following transformations:

```mermaid
flowchart LR
    A["3D Input Data
    (n_samples, n_timesteps, n_features)"] --> B["transpose and reshape to
    (n_samples, n_timesteps * n_features)"]
    
    B --> C["LIME Processing"]
    
    D["Black Box Model
    Input Requirements"] --> E["Reshape Predictions
    Back to 3D Format"]
    
    C --> F["Generate Explanation"]
    E --> F
    
    subgraph "RecurrentTabularExplainer"
        B
        E
    end
    
    subgraph "LimeTabularExplainer"
        C
    end
```

Sources: [lime/lime_tabular.py:640-643]()

### Feature Naming

The `RecurrentTabularExplainer` also modifies feature names to include temporal information, which helps users understand which time step a feature belongs to:

| Original Feature Name | Transformed Feature Name (with time step) |
|-----------------------|------------------------------------------|
| feature1              | feature1_t-3, feature1_t-2, feature1_t-1 |
| feature2              | feature2_t-3, feature2_t-2, feature2_t-1 |

Sources: [lime/lime_tabular.py:650-651]()

## Implementation Details

### Initialization

The `RecurrentTabularExplainer` takes the same parameters as the base `LimeTabularExplainer` but handles the training data differently. Upon initialization, it:

1. Reshapes the 3D input data (n_samples, n_timesteps, n_features) into a 2D matrix
2. Stores the number of time steps and features 
3. Updates feature names to include time step information
4. Passes the reshaped data to the parent class

Sources: [lime/lime_tabular.py:596-668]()

### Prediction Function Wrapping

A key implementation detail is how the explainer wraps the model's prediction function to handle data reshaping:

```mermaid
sequenceDiagram
    participant User
    participant RecurrentExplainer as RecurrentTabularExplainer
    participant WrappedFunction as Wrapped Prediction Function
    participant Model as RNN Model
    
    User->>RecurrentExplainer: explain_instance(data_row, predict_fn)
    RecurrentExplainer->>RecurrentExplainer: _make_predict_proba(predict_fn)
    RecurrentExplainer->>RecurrentExplainer: Reshape data_row
    RecurrentExplainer->>WrappedFunction: Call with perturbed instances
    WrappedFunction->>WrappedFunction: Reshape data from 2D to 3D
    WrappedFunction->>Model: predict with reshaped 3D data
    Model-->>WrappedFunction: Return prediction scores
    WrappedFunction-->>RecurrentExplainer: Return predictions
    RecurrentExplainer->>User: Return Explanation object
```

Sources: [lime/lime_tabular.py:670-683](), [lime/lime_tabular.py:686-730]()

### explain_instance Method

The specialized `explain_instance` method:

1. Flattens the input data (converting from 3D to 2D)
2. Wraps the prediction function to ensure proper reshaping
3. Calls the parent explain_instance method

```python
def explain_instance(self, data_row, classifier_fn, ...):
    # Flatten input so that the normal explainer can handle it
    data_row = data_row.T.reshape(self.n_timesteps * self.n_features)
    
    # Wrap the classifier to reshape input
    classifier_fn = self._make_predict_proba(classifier_fn)
    
    # Call parent method
    return super().explain_instance(data_row, classifier_fn, ...)
```

Sources: [lime/lime_tabular.py:686-730]()

## Usage Example

To use the RecurrentTabularExplainer:

1. Initialize with your RNN training data in the shape (n_samples, n_timesteps, n_features)
2. Provide time series feature names (optional)
3. Call explain_instance with:
   - A data instance in the shape (n_timesteps, n_features)
   - Your RNN model's prediction function

```python
# Sample usage (pseudocode)
explainer = RecurrentTabularExplainer(
    training_data,                # Shape: (n_samples, n_timesteps, n_features)
    feature_names=['temp', 'pressure', 'humidity'],
    mode="classification"
)

# Explain an instance
explanation = explainer.explain_instance(
    data_instance,               # Shape: (n_timesteps, n_features)
    model.predict_proba,
    num_features=10
)
```

## Key Differences from Standard Explainers

The table below summarizes the key differences between standard and recurrent explainers:

| Aspect | LimeTabularExplainer | RecurrentTabularExplainer |
|--------|----------------------|---------------------------|
| Input Data Shape | 2D: (n_samples, n_features) | 3D: (n_samples, n_timesteps, n_features) |
| Feature Names | One per feature | One per feature per time step |
| Prediction Function | Used directly | Wrapped to handle reshaping |
| Feature Importance | Per feature | Per feature per time step |

Sources: [lime/lime_tabular.py:581-730]()

## Implementation Notes

- The explainer currently only works with keras-style recurrent neural networks where input shape follows the (n_samples, n_timesteps, n_features) convention
- Feature importance can be visualized at each time step, helping to understand which time periods are most influential for predictions
- The underlying LIME mechanics (perturbation, local linear model, etc.) remain the same
- Time steps are named with a "t-X" suffix where X is the number of steps from the end (t-1 is the most recent)

Sources: [lime/lime_tabular.py:581-590]()

---

# Page: Visualization

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/images/lime.png](doc/images/lime.png)
- [doc/images/multiclass.png](doc/images/multiclass.png)
- [doc/images/tabular.png](doc/images/tabular.png)
- [doc/images/twoclass.png](doc/images/twoclass.png)
- [lime/bundle.js](lime/bundle.js)
- [lime/explanation.py](lime/explanation.py)
- [lime/js/bar_chart.js](lime/js/bar_chart.js)
- [lime/js/explanation.js](lime/js/explanation.js)
- [lime/test_table.html](lime/test_table.html)

</details>



This page documents the visualization capabilities in LIME, focusing on how explanations for model predictions are rendered for human interpretation. LIME provides multiple visualization methods for different data types (tabular, text, and image) and delivery formats (HTML, matplotlib, and Jupyter notebooks). For information about the underlying explanation algorithms, see [Core Algorithm](#2.1).

## Visualization System Architecture

The visualization system in LIME is centered around the `Explanation` class, which stores explanation data and provides methods to render visualizations. The `DomainMapper` classes adapt explanations for different data types to appropriate visual representations.

```mermaid
graph TD
    subgraph "Core Classes"
        Explanation["Explanation Class"]
        DomainMapper["DomainMapper (abstract)"]
    end
    
    subgraph "Domain-Specific Mappers"
        TableDomainMapper["TableDomainMapper"]
        TextDomainMapper["TextDomainMapper"]
        ImageDomainMapper["ImageDomainMapper"]
        
        DomainMapper --> TableDomainMapper
        DomainMapper --> TextDomainMapper
        DomainMapper --> ImageDomainMapper
    end
    
    subgraph "Visualization Methods"
        Explanation -- "contains" --> VisMethods["Visualization Methods"]
        VisMethods --> AsHTML["as_html()"]
        VisMethods --> AsPyplot["as_pyplot_figure()"]
        VisMethods --> ShowNotebook["show_in_notebook()"]
        VisMethods --> SaveToFile["save_to_file()"]
    end
    
    subgraph "Outputs"
        AsHTML --> HTMLOutput["Interactive HTML/JS"]
        AsPyplot --> MatplotlibOutput["Static Matplotlib Figure"]
        ShowNotebook --> NotebookOutput["IPython Display"]
        SaveToFile --> FileOutput["HTML File on Disk"]
    end
    
    subgraph "JavaScript Components"
        HTMLOutput --> JSUI["JavaScript UI Components"]
        JSUI --> Barchart["Barchart"]
        JSUI --> PredictProba["PredictProba"]
        JSUI --> PredictedValue["PredictedValue"]
        JSUI --> TextHighlight["Text Highlighting"]
    end
    
    TableDomainMapper --> Barchart
    TextDomainMapper --> TextHighlight
    ImageDomainMapper --> ImageMasks["Image Segmentation Masks"]
```

Sources: [lime/explanation.py:23-327], [lime/bundle.js:52-82]

## Core Visualization Methods

The `Explanation` class provides four main methods for generating and displaying visualizations:

### `as_pyplot_figure()`

Creates a static matplotlib figure showing feature contributions as a horizontal bar chart.

```mermaid
sequenceDiagram
    participant User
    participant Explanation as "Explanation"
    participant DomainMapper as "DomainMapper"
    participant Matplotlib as "matplotlib.pyplot"
    
    User->>Explanation: as_pyplot_figure(label=1, figsize=(4,4))
    Explanation->>DomainMapper: map_exp_ids(local_exp[label])
    DomainMapper-->>Explanation: [(feature1, weight1), (feature2, weight2), ...]
    Explanation->>Matplotlib: Create figure(figsize)
    Explanation->>Matplotlib: barh plot with features & weights
    Explanation->>Matplotlib: Set colors based on weight sign
    Matplotlib-->>User: Return figure object
```

Sources: [lime/explanation.py:153-183]

### `as_html()`

Generates an interactive HTML page with JavaScript visualizations using D3.js.

```mermaid
sequenceDiagram
    participant User
    participant Explanation as "Explanation"
    participant DomainMapper as "DomainMapper"
    participant HTML as "HTML Generator"
    participant JS as "JS Components"
    
    User->>Explanation: as_html(labels, predict_proba, show_predicted_value)
    Explanation->>HTML: Create base HTML structure
    Explanation->>HTML: Include bundle.js
    
    alt show prediction probabilities & classification mode
        Explanation->>JS: Add PredictProba component
    end
    
    alt show predicted value & regression mode
        Explanation->>JS: Add PredictedValue component
    end
    
    loop for each label
        Explanation->>DomainMapper: map_exp_ids(local_exp[label])
        DomainMapper-->>Explanation: [(feature1, weight1), (feature2, weight2), ...]
        Explanation->>JS: Add Barchart for features
    end
    
    Explanation->>DomainMapper: visualize_instance_html()
    DomainMapper-->>Explanation: HTML/JS for data-specific visualization
    HTML-->>User: Return complete HTML page
```

Sources: [lime/explanation.py:222-327]

### `show_in_notebook()`

Displays the HTML visualization directly in a Jupyter notebook.

```mermaid
sequenceDiagram
    participant User
    participant Explanation as "Explanation"
    participant IPython as "IPython.display"
    
    User->>Explanation: show_in_notebook(labels, predict_proba)
    Explanation->>Explanation: html = as_html(labels, predict_proba)
    Explanation->>IPython: display(HTML(html))
    IPython-->>User: Render in notebook
```

Sources: [lime/explanation.py:185-199]

### `save_to_file()`

Saves the HTML visualization to a file.

```mermaid
sequenceDiagram
    participant User
    participant Explanation as "Explanation"
    participant File as "File System"
    
    User->>Explanation: save_to_file('explanation.html', labels, predict_proba)
    Explanation->>Explanation: html = as_html(labels, predict_proba)
    Explanation->>File: Write html to file_path
    File-->>User: HTML file saved
```

Sources: [lime/explanation.py:201-220]

## Data Type-Specific Visualizations

LIME provides specialized visualizations for different data types through domain-specific mappers.

### Tabular Data Visualization

For tabular data, LIME visualizes feature contributions as horizontal bar charts.

```mermaid
graph TD
    subgraph "Tabular Visualization Flow"
        TabularExplainer["LimeTabularExplainer"] -- "creates" --> Explanation
        Explanation -- "contains" --> FeatureContributions["Feature Contributions"]
        FeatureContributions -- "visualized as" --> BarChart["Horizontal Bar Chart"]
        BarChart -- "shows" --> PositiveFeatures["Positive Features (green)"]
        BarChart -- "shows" --> NegativeFeatures["Negative Features (red)"]
    end
```

**Sample visualization:**
- Feature names are displayed on the y-axis
- Bar length represents importance
- Positive contributions are shown in green, negative in red
- For two-class problems, the visualization shows support for each class

Sources: [lime/explanation.py:153-183], [lime/js/bar_chart.js:1-103]

### Text Visualization

For text data, LIME highlights important words in the original text.

```mermaid
graph TD
    subgraph "Text Visualization Flow"
        TextExplainer["LimeTextExplainer"] -- "creates" --> Explanation
        Explanation -- "contains" --> WordContributions["Word Contributions"]
        WordContributions -- "visualized as" --> HighlightedText["Highlighted Text"]
        HighlightedText -- "shows" --> PositiveWords["Positive Words (highlighted)"]
        HighlightedText -- "shows" --> NegativeWords["Negative Words (highlighted)"]
    end
```

**Text visualization features:**
- Original text is displayed with highlighted words
- Words supporting the prediction are highlighted in one color
- Words opposing the prediction are highlighted in another color
- Color intensity indicates importance magnitude

Sources: [lime/js/explanation.js:145-143], [lime/explanation.py:262-267]

### Image Visualization

For images, LIME shows segments of the image that contribute to the prediction.

```mermaid
graph TD
    subgraph "Image Visualization Flow"
        ImageExplainer["LimeImageExplainer"] -- "creates" --> Explanation
        Explanation -- "contains" --> SegmentContributions["Segment Contributions"]
        SegmentContributions -- "visualized as" --> MaskedImage["Image with Segment Masks"]
        MaskedImage -- "shows" --> PositiveSegments["Positive Segments (highlighted)"]
        MaskedImage -- "shows" --> NegativeSegments["Negative Segments (highlighted)"]
    end
```

**Image visualization features:**
- Original image is displayed with segment overlays
- Segments supporting the prediction are highlighted in one color
- Segments opposing the prediction are highlighted in another color
- Color intensity indicates importance magnitude

Sources: [lime/explanation.py:310-315]

## JavaScript Visualization Components

LIME's HTML visualizations are powered by several JavaScript components:

```mermaid
classDiagram
    class Explanation {
        +constructor(class_names)
        +show(exp, label, div)
        +show_raw_text(exp, label, raw, div)
        +show_raw_tabular(exp, label, div)
        +display_raw_text(div, raw_text, word_lists, colors, max_weight, positions)
    }
    
    class Barchart {
        +constructor(svg, exp_array, two_sided, titles, colors, show_numbers, bar_height)
        +svg_height
    }
    
    class PredictProba {
        +constructor(svg, class_names, predict_proba)
    }
    
    class PredictedValue {
        +constructor(svg, predicted_value, min_value, max_value)
    }
    
    Explanation --> Barchart: uses
    Explanation --> PredictProba: uses for classification
    Explanation --> PredictedValue: uses for regression
```

These components handle:
1. **Barchart**: Renders horizontal bar charts for feature importances
2. **PredictProba**: Shows prediction probabilities for classification models
3. **PredictedValue**: Shows predicted value for regression models 
4. **Text Highlighting**: Applies formatting to important words in text

Sources: [lime/bundle.js:52-82], [lime/js/bar_chart.js:1-103], [lime/js/explanation.js:1-146]

## Customization Options

LIME provides several options to customize the visualization output:

| Parameter | Method | Description |
|-----------|--------|-------------|
| `labels` | `as_html()`, `show_in_notebook()` | Specific class labels to show explanations for |
| `predict_proba` | `as_html()`, `show_in_notebook()` | Whether to show prediction probabilities |
| `show_predicted_value` | `as_html()`, `show_in_notebook()` | Whether to show predicted value (regression) |
| `figsize` | `as_pyplot_figure()` | Size of the matplotlib figure |
| `kwargs` | All methods | Additional parameters passed to domain mapper |

Example of customization:

```python
# Show explanations for classes 0 and 1, with probabilities
explanation.as_html(labels=[0, 1], predict_proba=True)

# Show explanation without probabilities
explanation.as_html(predict_proba=False)

# Custom figure size for matplotlib
explanation.as_pyplot_figure(figsize=(8, 6))
```

Sources: [lime/explanation.py:222-327]

## Example Outputs

Here are examples of LIME's visualization outputs for different data types:

### Tabular Data Visualization

Bar chart showing feature contributions to a classification:

![Tabular visualization](doc/images/tabular.png)

### Text Classification Visualization

Two-class problem showing highlighted words:

![Text visualization](doc/images/twoclass.png)

### Multi-class Visualization

Multiple classes with feature contributions for each:

![Multi-class visualization](doc/images/multiclass.png)

Sources: [doc/images/tabular.png], [doc/images/twoclass.png], [doc/images/multiclass.png]

## Visualization Process Flow

The following diagram shows the process flow from obtaining an explanation to visualization:

```mermaid
flowchart TD
    subgraph "Explanation Generation"
        Explainer["LimeExplainer"] -- "explain_instance()" --> ExplanationObj["Explanation Object"]
        ExplanationObj -- "contains" --> LocalExp["local_exp (feature weights)"]
        ExplanationObj -- "contains" --> Intercept["intercept"]
        ExplanationObj -- "contains" --> Score["score (model accuracy)"]
    end
    
    subgraph "Visualization Options"
        ExplanationObj --> PyplotViz["as_pyplot_figure()"]
        ExplanationObj --> HTMLViz["as_html()"]
        ExplanationObj --> NotebookViz["show_in_notebook()"]
        ExplanationObj --> FileViz["save_to_file()"]
    end
    
    subgraph "Output Formats"
        PyplotViz --> MPLFig["Matplotlib Figure"]
        HTMLViz --> HTMLString["HTML String"]
        NotebookViz --> IPyDisplay["IPython Display"]
        FileViz --> HTMLFile["HTML File"]
    end
    
    DomainMapper["Domain Mapper"] -- "formats data for" --> PyplotViz
    DomainMapper -- "formats data for" --> HTMLViz
```

Sources: [lime/explanation.py:23-327]

---

# Page: HTML & JavaScript

# HTML & JavaScript

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lime/bundle.js](lime/bundle.js)
- [lime/explanation.py](lime/explanation.py)
- [lime/js/explanation.js](lime/js/explanation.js)
- [lime/js/main.js](lime/js/main.js)
- [lime/package.json](lime/package.json)
- [lime/test_table.html](lime/test_table.html)
- [lime/webpack.config.js](lime/webpack.config.js)

</details>



This page documents the web-based visualization components of LIME, focusing on how explanations are rendered as interactive HTML elements using JavaScript. For Python-based visualization options, see [Matplotlib](#4.2).

## Overview

LIME provides rich visualizations to help users understand model predictions. The HTML & JavaScript visualization system enables:

- Interactive bar charts showing feature importance
- Highlighted text for text classification explanations
- Segmented image overlays for image models
- Prediction probability displays
- Interactive notebooks integration

All visualizations can be rendered in Jupyter notebooks, saved as standalone HTML files, or integrated into web applications.

Sources: [lime/explanation.py:184-199](), [lime/explanation.py:222-327]()

## Visualization Architecture

The visualization system bridges Python and JavaScript through HTML generation. The core architecture follows this pattern:

```mermaid
flowchart TD
    subgraph "Python Layer"
        E["Explanation Class"] --> AS["as_html()"]
        AS --> HG["HTML Generation"]
        E --> SN["show_in_notebook()"]
        E --> SF["save_to_file()"]
    end
    
    subgraph "HTML Document"
        HG --> BD["bundle.js Include"]
        HG --> DS["DOM Structure"]
        HG --> JD["JSON Data Injection"]
    end
    
    subgraph "JavaScript Layer"
        BD --> JSE["JS Explanation Class"]
        JD --> JSE
        DS --> JSE
        JSE --> BC["Barchart"]
        JSE --> PP["PredictProba"] 
        JSE --> PV["PredictedValue"]
        JSE --> TR["Text Rendering"]
        JSE --> IR["Image Rendering"]
        JSE --> TB["Table Rendering"]
    end
```

Sources: [lime/explanation.py:184-199](), [lime/js/main.js:1-13]()

## HTML Generation

### Explanation Class HTML Methods

The Python `Explanation` class provides three primary methods for generating HTML:

1. **as_html()**: Returns HTML code as a string
2. **show_in_notebook()**: Displays visualization in IPython/Jupyter notebooks
3. **save_to_file()**: Saves HTML to a file

The key method is `as_html()` which constructs a complete HTML document with embedded JavaScript that renders visualizations.

```python
# Example usage
explanation = lime_explainer.explain_instance(text_instance, classifier_fn)
explanation.as_html()  # Returns HTML string
explanation.save_to_file('explanation.html')  # Saves to file
explanation.show_in_notebook()  # Shows in Jupyter
```

Sources: [lime/explanation.py:185-220](), [lime/explanation.py:222-327]()

### HTML Structure Generation

The `as_html()` method generates a complete HTML document with:

1. A reference to the bundled JavaScript (`bundle.js`)
2. A unique div element with random ID
3. JavaScript code that initializes the explanation with data
4. DOM elements for different visualization components

The method also handles different data types (classification or regression) and generates appropriate visualization components.

```mermaid
flowchart TD
    AT["as_html()"] --> IB["Include bundle.js"]
    AT --> CD["Create div with random ID"]
    AT --> GJ["Generate JavaScript code"]
    GJ --> PP["Prediction probability JS"]
    GJ --> PV["Predicted value JS"]
    GJ --> EX["Explanation JS"]
    GJ --> RW["Raw data visualization JS"]
    AT --> OR["Output final HTML"]
```

The final HTML structure looks like:

```html
<html>
<head><script>/* bundle.js content */</script></head>
<body>
    <div class="lime top_div" id="top_div[random id]"></div>
    <script>
        // JavaScript initialization code
        var top_div = d3.select('#top_div[random id]')...
        // Prediction probabilities
        // Explanations
        // Raw data visualization
    </script>
</body>
</html>
```

Sources: [lime/explanation.py:222-327]()

## JavaScript Components

The JavaScript visualization layer consists of several key components bundled together with webpack:

### Component Structure

```mermaid
classDiagram
    class "Main JS Exports" {
        Explanation
        Barchart
        PredictProba
        PredictedValue
    }
    
    class "Explanation" {
        +constructor(class_names)
        +show(exp, label, div)
        +show_raw_text(exp, label, raw, div)
        +show_raw_tabular(exp, label, div)
        +display_raw_text(div, raw_text, word_lists)
    }
    
    class "Barchart" {
        +constructor(svg, exp, horiz, names, colors)
        +svg_height
    }
    
    class "PredictProba" {
        +constructor(svg, class_names, proba)
    }
    
    class "PredictedValue" {
        +constructor(svg, pred_value, min_value, max_value)
    }
    
    "Main JS Exports" --> "Explanation"
    "Main JS Exports" --> "Barchart"
    "Main JS Exports" --> "PredictProba" 
    "Main JS Exports" --> "PredictedValue"
    "Explanation" --> "Barchart": uses
```

Sources: [lime/js/main.js:1-13](), [lime/bundle.js:46-83]()

### Key JavaScript Classes

1. **Explanation**: The main class for displaying feature importance explanations, text highlighting, and tabular data
2. **Barchart**: Creates bar charts showing feature contributions
3. **PredictProba**: Displays prediction probabilities for classification models
4. **PredictedValue**: Displays predicted values for regression models

The JavaScript uses D3.js for visualization and DOM manipulation, and also depends on the Lodash utility library.

Sources: [lime/js/explanation.js:1-146](), [lime/bundle.js:46-83](), [lime/package.json:37-40]()

## Rendering Different Explanation Types

LIME provides specialized rendering for different data types:

### Feature Importance Charts

For all data types, LIME renders a bar chart showing feature importance. The bars indicate how each feature contributes positively or negatively to the prediction.

```
Feature 1  ████████████▌  +0.24
Feature 2  ██████  +0.12
Feature 3  ████▌  -0.09
```

The color scheme automatically adapts based on the number of classes, using D3's category10 or category20 color scales.

Sources: [lime/js/explanation.js:19-29]()

### Text Visualization

For text explanations, LIME highlights words or phrases that influence the prediction:

```mermaid
flowchart TD
    TR["Text Renderer"] --> GW["Group words by positive/negative influence"]
    GW --> MWT["Map words to text positions"]
    MWT --> CAC["Calculate alpha (opacity) based on importance"]
    CAC --> IH["Insert HTML spans with background color"]
```

The `show_raw_text` method:
1. Takes words with positions and weights
2. Divides them into positive and negative influence
3. Applies background highlighting with opacity based on weight

Sources: [lime/js/explanation.js:31-53](), [lime/js/explanation.js:97-126]()

### Tabular Visualization

For tabular data, LIME creates a table with features and their values, with background colors indicating positive or negative influence:

```
| Feature     | Value   |
|-------------|---------|
| Age         | 42      | (background for positive influence)
| Income      | 60000   | (background for negative influence)
| Education   | Masters | (background for positive influence)
```

Sources: [lime/js/explanation.js:55-82](), [lime/test_table.html:8-13]()

## Integration with Web Technologies

### D3.js Integration

LIME heavily relies on D3.js for visualization. It uses D3 to:
- Select and manipulate DOM elements
- Create SVG charts
- Handle data binding
- Apply styling

All visualizations are responsive and adapt to the container size.

Sources: [lime/js/explanation.js:4-14](), [lime/package.json:38]()

### Webpack Build Process

The JavaScript components are bundled using webpack, which:
1. Compiles ES6 JavaScript to browser-compatible code
2. Bundles all dependencies
3. Creates a single `bundle.js` file that's included in HTML

```mermaid
flowchart LR
    JS["JavaScript Source Files"] --> WP["Webpack"]
    WP --> BL["Babel Loader (ES6 → ES5)"]
    WP --> CL["CSS Loader"]
    WP --> SL["Style Loader"]
    BL & CL & SL --> BD["bundle.js"]
    BD --> IN["Included in HTML"]
```

Sources: [lime/webpack.config.js:1-39](), [lime/package.json:7-11]()

## Usage Examples

### Basic HTML Visualization

```python
# Create explainer
explainer = LimeTextExplainer()

# Generate explanation
exp = explainer.explain_instance(
    text_instance, 
    classifier.predict_proba, 
    num_features=10
)

# Show in notebook
exp.show_in_notebook()

# Save to file
exp.save_to_file('explanation.html')
```

### Customizing HTML Output

You can customize the HTML output by modifying the parameters to `as_html()`:

```python
# Show only specific labels
exp.as_html(labels=[0, 1])

# Hide prediction probabilities
exp.as_html(predict_proba=False)

# For regression, hide predicted value
exp.as_html(show_predicted_value=False)
```

Sources: [lime/explanation.py:222-240]()

## Implementation Details

### HTML Generation in Python

The `as_html()` method in `explanation.py` handles HTML generation. Key components:

1. Generates a random div ID using `id_generator()`
2. Includes the bundled JavaScript from `bundle.js`
3. Constructs a JavaScript initialization block
4. Sets up visualization containers in the DOM

Sources: [lime/explanation.py:16-20](), [lime/explanation.py:222-327]()

### JavaScript Visualization Logic

The JavaScript `Explanation` class in `js/explanation.js` contains the visualization logic:

1. `show()`: Renders bar charts for feature importance
2. `show_raw_text()`: Highlights important words in text
3. `show_raw_tabular()`: Creates colored tables for tabular data
4. `display_raw_text()`: Handles the DOM manipulation for text highlighting

The class also contains utility methods like `hexToRgb()` and `applyAlpha()` for color manipulation.

Sources: [lime/js/explanation.js:4-143]()

### Domain Mapper Integration

The HTML visualization uses domain mappers to correctly render data for different domains (text, tabular, images). The `visualize_instance_html()` method of domain mappers is called to provide domain-specific visualizations.

```mermaid
flowchart TD
    AS["as_html()"] --> RPR["Render prediction probabilities"]
    AS --> REX["Render explanations"]
    AS --> RRD["Render raw data"]
    RRD --> DMV["domain_mapper.visualize_instance_html()"]
    DMV --> TD["TableDomainMapper"] 
    DMV --> TXD["TextDomainMapper"]
    DMV --> ID["ImageDomainMapper"]
```

Sources: [lime/explanation.py:310-315]()

---

# Page: Matplotlib

# Matplotlib

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/images/lime.png](doc/images/lime.png)
- [doc/images/multiclass.png](doc/images/multiclass.png)
- [doc/images/tabular.png](doc/images/tabular.png)
- [doc/images/twoclass.png](doc/images/twoclass.png)
- [lime/explanation.py](lime/explanation.py)
- [lime/js/bar_chart.js](lime/js/bar_chart.js)

</details>



This page documents the Matplotlib visualization functionality in LIME. It explains how LIME uses Matplotlib to create visual explanations of machine learning model predictions. For information about HTML-based visualizations, see [HTML & JavaScript](#4.1).

## Purpose and Overview

The Matplotlib integration in LIME provides a way to generate static, Python-based visualizations of model explanations. These visualizations are particularly useful for:

- Including in reports or publications
- Displaying in Jupyter notebooks
- Creating offline visualizations that don't require JavaScript
- Generating visualization files that can be saved to disk

Matplotlib visualizations in LIME primarily use bar charts to show the importance of different features for a prediction.

## Architecture

Matplotlib visualization in LIME is implemented through the `as_pyplot_figure` method in the `Explanation` class.

```mermaid
flowchart TD
    A["Explanation Object"] -->|"as_pyplot_figure()"| B["Extract features and weights"]
    B --> C["Create matplotlib figure"]
    C --> D["Generate horizontal bar chart"]
    D --> E["Set colors based on weight values"]
    E --> F["Add feature names as labels"]
    F --> G["Set appropriate title"]
    G --> H["Return matplotlib figure"]
```

Sources: [lime/explanation.py:153-183]()

## Implementation Details

The `as_pyplot_figure` method creates visualizations by performing the following steps:

1. Imports matplotlib.pyplot
2. Gets the explanation as a list using the `as_list` method
3. Creates a new figure with a specified size
4. Extracts the values and names from the explanation
5. Reverses the values and names to display in a specific order
6. Sets the colors based on whether the values are positive (green) or negative (red)
7. Creates a horizontal bar chart using `plt.barh`
8. Sets the y-tick labels to the feature names
9. Sets a title based on the mode (classification or regression)
10. Returns the figure object

```mermaid
classDiagram
    class Explanation {
        +local_exp
        +intercept
        +mode
        +class_names
        +predicted_value
        +as_list()
        +as_map()
        +as_pyplot_figure()
        +show_in_notebook()
        +as_html()
    }
    
    class matplotlib.pyplot {
        +figure()
        +barh()
        +yticks()
        +title()
    }
    
    Explanation --> matplotlib.pyplot : uses
```

Sources: [lime/explanation.py:153-183]()

## Method Parameters

The `as_pyplot_figure` method accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| label | int | 1 | The label to explain (for classification only) |
| figsize | tuple | (4,4) | Size of the figure in inches (width, height) |
| **kwargs | dict | {} | Additional arguments passed to the domain mapper |

Sources: [lime/explanation.py:153-183]()

## Code Example

Here's how the `as_pyplot_figure` method is implemented:

```python
def as_pyplot_figure(self, label=1, figsize=(4,4), **kwargs):
    """Returns the explanation as a pyplot figure.

    Will throw an error if you don't have matplotlib installed
    Args:
        label: desired label. If you ask for a label for which an
               explanation wasn't computed, will throw an exception.
               Will be ignored for regression explanations.
        figsize: desired size of pyplot in tuple format, defaults to (4,4).
        kwargs: keyword arguments, passed to domain_mapper

    Returns:
        pyplot figure (barchart).
    """
    import matplotlib.pyplot as plt
    exp = self.as_list(label=label, **kwargs)
    fig = plt.figure(figsize=figsize)
    vals = [x[1] for x in exp]
    names = [x[0] for x in exp]
    vals.reverse()
    names.reverse()
    colors = ['green' if x > 0 else 'red' for x in vals]
    pos = np.arange(len(exp)) + .5
    plt.barh(pos, vals, align='center', color=colors)
    plt.yticks(pos, names)
    if self.mode == "classification":
        title = 'Local explanation for class %s' % self.class_names[label]
    else:
        title = 'Local explanation'
    plt.title(title)
    return fig
```

Sources: [lime/explanation.py:153-183]()

## Output Examples

LIME's Matplotlib visualization produces different types of bar charts depending on the data type and explanation mode:

### Tabular Data Example

For tabular data, a horizontal bar chart shows the feature importance:

![Tabular Explanation](doc/images/tabular.png)

Sources: [doc/images/tabular.png]()

### Two-Class Classification Example

For binary classification, feature contributions for a specific class:

![Two-class Explanation](doc/images/twoclass.png)

Sources: [doc/images/twoclass.png]()

### Multi-Class Classification Example

For multi-class classification, showing feature contributions for a specific class:

![Multi-class Explanation](doc/images/multiclass.png)

Sources: [doc/images/multiclass.png]()

## Integration with LIME Workflow

The following diagram shows how Matplotlib visualization fits into the overall LIME workflow:

```mermaid
sequenceDiagram
    participant User
    participant Explainer as LIME Explainer
    participant Explanation as Explanation Object
    participant MPL as Matplotlib
    
    User->>Explainer: explain_instance(instance, predict_fn)
    Explainer->>Explanation: create Explanation
    Explanation->>Explanation: calculate feature importance
    User->>Explanation: as_pyplot_figure()
    Explanation->>MPL: create figure
    Explanation->>MPL: create bar chart
    MPL->>Explanation: return figure
    Explanation->>User: return figure
    User->>MPL: plt.show() or fig.savefig()
```

Sources: [lime/explanation.py:153-183]()

## Usage Examples

### Basic Usage

```python
# Import LIME explainer (tabular example)
from lime.lime_tabular import LimeTabularExplainer

# Create explainer
explainer = LimeTabularExplainer(training_data, feature_names=feature_names, class_names=class_names)

# Generate explanation
exp = explainer.explain_instance(instance, model.predict_proba)

# Get matplotlib figure
fig = exp.as_pyplot_figure()

# Display the figure
import matplotlib.pyplot as plt
plt.show()

# Or save to a file
fig.savefig('explanation.png')
```

### Customizing Figure Size

```python
# Create a larger figure (8x6 inches)
fig = exp.as_pyplot_figure(figsize=(8, 6))
```

### Explaining Different Classes (For Classification)

```python
# Explain class 0
fig_class0 = exp.as_pyplot_figure(label=0)

# Explain class 1
fig_class1 = exp.as_pyplot_figure(label=1)
```

### In Jupyter Notebooks

```python
# Display directly in notebook
exp.as_pyplot_figure()
```

## Comparison with HTML Visualization

| Feature | Matplotlib | HTML Visualization |
|---------|------------|-------------------|
| Interactivity | Static | Interactive |
| Dependencies | matplotlib | d3.js (web-based) |
| Integration | Native Python | Web/Notebook |
| Customization | Python-based | JavaScript-based |
| Output | Image files | HTML/JavaScript |
| Use case | Reports, publications | Interactive exploration |

Sources: [lime/explanation.py:153-183](), [lime/explanation.py:222-327]()

## Related Components

The Matplotlib visualization works alongside other components in LIME:

```mermaid
graph TD
    A["Domain Mapper"] -->|"Provides feature representations"| B["Explanation Object"]
    B -->|"as_pyplot_figure()"| C["Matplotlib Visualization"]
    B -->|"as_html()"| D["HTML Visualization"]
    B -->|"as_list()"| E["Raw Feature Importance"]
    B -->|"as_map()"| F["Feature Importance Map"]
    
    subgraph "Visualization Methods"
        C
        D
    end
    
    subgraph "Data Representations"
        E
        F
    end
```

Sources: [lime/explanation.py]()

## Conclusion

Matplotlib visualization in LIME provides a straightforward way to generate static, portable visualizations of model explanations. While less interactive than the HTML-based visualizations, they are particularly useful for inclusion in reports, publications, and offline analysis. The `as_pyplot_figure` method offers a simple API for generating these visualizations with options for customization.

---

# Page: Tabular Data

# Tabular Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/notebooks/Tutorial_H2O_continuous_and_cat.ipynb](doc/notebooks/Tutorial_H2O_continuous_and_cat.ipynb)

</details>



## Purpose and Scope

This tutorial provides guidance on using LIME to explain machine learning models trained on tabular data. Tabular data refers to structured information organized in rows and columns, such as spreadsheets, CSV files, or database tables. This guide focuses on using `LimeTabularExplainer`, which is specifically designed for explaining predictions of black-box models on tabular data.

For information about explaining text models, see [Text Classification](#5.2). For image models, see [Image Classification](#5.3).

## Overview of Tabular Explanations in LIME

LIME explains tabular predictions by generating perturbed versions of the instance you want to explain, getting predictions from your model for these perturbed samples, and training a simple interpretable model (typically linear) locally around your prediction of interest. The weights of this interpretable model then serve as the explanation.

```mermaid
flowchart TD
    A["Instance to Explain"] --> B["LimeTabularExplainer.explain_instance()"]
    B --> C["Generate Perturbed Samples"]
    C --> D["Get Black-box Model Predictions"]
    D --> E["Train Local Linear Model"]
    E --> F["Extract Feature Weights"]
    F --> G["Create Explanation Object"]
    G --> H["Visualize Explanation"]
```

Sources: lime/lime_tabular.py

## Setting Up LimeTabularExplainer

The `LimeTabularExplainer` requires training data to understand the distribution of features and to perform discretization when needed.

### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `training_data` | Numpy array or pandas DataFrame containing training data |
| `mode` | 'classification' or 'regression' |
| `feature_names` | List of feature names (if not provided, will use indices) |
| `categorical_features` | List of indices corresponding to categorical features |
| `categorical_names` | Dictionary mapping indices to categorical values |
| `class_names` | List of class names for classification tasks |
| `discretize_continuous` | Whether to discretize continuous features |
| `discretizer` | Discretizer type ('quartile', 'decile', 'entropy', etc.) |
| `sample_around_instance` | Whether to sample from a normal distribution around the instance |
| `kernel_width` | Width parameter for the exponential kernel |

Sources: lime/lime_tabular.py

### Example Class Structure

```mermaid
classDiagram
    class LimeTabularExplainer {
        +training_data
        +feature_names
        +categorical_features
        +discretizer
        +sample_around_instance
        +explain_instance()
        +generate_instances_for_prediction()
    }
    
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
    
    class LimeBase {
        +explain_instance_with_data()
        +feature_selection()
    }
    
    class TableDomainMapper {
        +feature_names
        +feature_values
        +map_exp_ids()
        +visualize_instance_html()
    }
    
    class Explanation {
        +domain_mapper
        +local_exp
        +intercept
        +score
        +as_list()
        +as_map()
        +as_html()
        +show_in_notebook()
    }
    
    LimeTabularExplainer -- BaseDiscretizer : uses
    BaseDiscretizer <|-- QuartileDiscretizer
    BaseDiscretizer <|-- DecileDiscretizer
    BaseDiscretizer <|-- EntropyDiscretizer
    LimeTabularExplainer -- LimeBase : uses
    LimeTabularExplainer -- TableDomainMapper : creates
    LimeTabularExplainer -- Explanation : returns
```

Sources: lime/lime_base.py, lime/lime_tabular.py, lime/discretize.py, lime/explanation.py

## Explaining Predictions

To explain a prediction, you need to:
1. Initialize the explainer with your training data
2. Call `explain_instance()` with the instance you want to explain and your model's prediction function

### The `explain_instance()` Function

The main parameters for `explain_instance()` are:

| Parameter | Description |
|-----------|-------------|
| `data_row` | The instance to explain |
| `predict_fn` | Function that takes raw data and returns predictions |
| `num_features` | Maximum number of features to include in explanation |
| `num_samples` | Number of perturbed samples to generate |
| `distance_metric` | Distance metric for kernel |
| `model_regressor` | Optional custom regressor for the local model |

Sources: lime/lime_tabular.py

### Workflow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Explainer as "LimeTabularExplainer"
    participant Model as "Black-box Model (predict_fn)"
    participant Linear as "Linear Model"
    
    User->>Explainer: Initialize(training_data, feature_names, ...)
    User->>Explainer: explain_instance(data_row, predict_fn)
    Explainer->>Explainer: generate_instances_for_prediction()
    Note over Explainer: Creates perturbed samples
    Explainer->>Model: predict_fn(perturbed_samples)
    Model-->>Explainer: predictions
    Explainer->>Linear: Train linear model on perturbed data
    Linear-->>Explainer: Feature weights
    Explainer->>User: Return Explanation object
    User->>User: explanation.as_list(), explanation.as_html()
```

Sources: lime/lime_tabular.py

## Understanding the Explanation

The `explain_instance()` function returns an `Explanation` object with several methods for interpreting the results:

| Method | Description |
|--------|-------------|
| `as_list(label=None)` | Returns the explanation as a list of tuples: (feature_name, weight) |
| `as_map()` | Returns the explanation as a map from label to features |
| `as_pyplot_figure(label=None)` | Returns the explanation as a matplotlib figure |
| `show_in_notebook(labels=None)` | Shows the explanation in a Jupyter notebook |
| `as_html()` | Returns the explanation as an HTML page |

Sources: lime/explanation.py

## Working with Categorical Features

LIME handles categorical features differently from continuous ones:

1. Categorical features must be identified using the `categorical_features` parameter (list of indices)
2. Original categorical values can be provided with `categorical_names` (dictionary mapping indices to values)
3. Internally, LIME will ensure proper sampling and interpretation of categorical features

### Example of Categorical Feature Handling

```mermaid
flowchart TD
    A["Categorical Features Identification"] --> B["One-hot Encoding for Model Input"]
    A --> C["Special Sampling Strategy for Perturbations"]
    A --> D["Mapping Back to Original Values for Explanation"]
    B --> E["Feature Impact Visualization"]
    C --> E
    D --> E
```

Sources: lime/lime_tabular.py

## Using Discretizers

When `discretize_continuous=True`, continuous features are discretized to create simpler explanations:

1. `QuartileDiscretizer`: Discretizes features into quartiles (4 bins)
2. `DecileDiscretizer`: Discretizes features into deciles (10 bins)
3. `EntropyDiscretizer`: Uses entropy to create optimal bins
4. `StatsDiscretizer`: Uses mean and standard deviation for binning

The discretizer affects how LIME generates perturbed samples and how the features are represented in the explanation.

Sources: lime/discretize.py

## Advanced Usage: RecurrentTabularExplainer

For sequential data or time series, LIME provides a specialized explainer called `RecurrentTabularExplainer`:

```mermaid
classDiagram
    class LimeTabularExplainer {
        +explain_instance()
    }
    
    class RecurrentTabularExplainer {
        +timesteps
        +explain_instance()
    }
    
    LimeTabularExplainer <|-- RecurrentTabularExplainer
```

The `RecurrentTabularExplainer` extends `LimeTabularExplainer` to handle:
- Sequential data with fixed timesteps
- Special perturbation logic for temporal features
- Explanations that respect the sequential nature of the data

Sources: lime/lime_tabular.py

## Troubleshooting Common Issues

| Issue | Solution |
|-------|----------|
| Poor explanation quality | Increase `num_samples`, adjust `kernel_width` |
| Memory errors with large datasets | Use a representative subset of training data |
| Slow explanations | Reduce `num_samples`, limit `num_features` |
| Misleading explanations for correlated features | Consider dimensionality reduction pre-processing |
| Categorical features not handled correctly | Ensure correct specification of `categorical_features` and `categorical_names` |

Sources: lime/lime_tabular.py, lime/lime_base.py

## Integration with Other Frameworks

LIME is model-agnostic and works with any model that can produce predictions. The `predict_fn` parameter can be adapted to work with models from:

- scikit-learn
- TensorFlow/Keras
- PyTorch
- XGBoost
- H2O
- Any custom model

For framework-specific examples, see [Model Integration](#5.4).

Sources: lime/lime_tabular.py

---

# Page: Model Integration

# Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/notebooks/Tutorial_H2O_continuous_and_cat.ipynb](doc/notebooks/Tutorial_H2O_continuous_and_cat.ipynb)

</details>



This page documents how to integrate LIME with various machine learning frameworks such as scikit-learn, Keras/TensorFlow, PyTorch, and H2O. Since LIME is model-agnostic, it can work with any machine learning model through a standardized prediction function interface.

For information on using LIME with specific data types, see [Tabular Data Tutorials](#5.1), [Text Classification Tutorials](#5.2), and [Image Classification Tutorials](#5.3).

## Model-LIME Interface

The core of integrating LIME with any ML framework is through a prediction function that serves as the bridge between your model and the LIME explainer.

```mermaid
flowchart TD
    A["ML Model"] -->|"predict_fn"| B["LIME Explainer"]
    C["Instance to explain"] --> B
    B --> D["Explanation"]
    
    subgraph "Key Integration Point"
    B
    end
```

Title: LIME Model Integration Pattern

The prediction function must:
1. Accept perturbed samples from LIME (typically numpy arrays)
2. Run these samples through your model
3. Return predictions in a format LIME can process

## Framework-Specific Integration

### Scikit-learn Integration

Scikit-learn models integrate easily with LIME because they already provide standardized prediction methods.

```mermaid
sequenceDiagram
    participant User
    participant Model as "Scikit-learn Model"
    participant LIME as "LIME Explainer"
    
    User->>Model: model = train_model(X, y)
    User->>LIME: explainer = LimeTabularExplainer(X_train)
    User->>LIME: explanation = explainer.explain_instance(x, model.predict_proba)
    LIME->>Model: model.predict_proba(perturbed_samples)
    Model-->>LIME: Return probability predictions
    LIME-->>User: Return explanation
```

Title: Scikit-learn Integration Workflow

For classification models, use `model.predict_proba` as your prediction function:

```python
# Classification example
from sklearn.ensemble import RandomForestClassifier
from lime.lime_tabular import LimeTabularExplainer

model = RandomForestClassifier().fit(X_train, y_train)
explainer = LimeTabularExplainer(X_train, feature_names=feature_names)
explanation = explainer.explain_instance(x, model.predict_proba)
```

For regression models, use `model.predict`:

```python
# Regression example
from sklearn.ensemble import RandomForestRegressor
from lime.lime_tabular import LimeTabularExplainer

model = RandomForestRegressor().fit(X_train, y_train)
explainer = LimeTabularExplainer(X_train, feature_names=feature_names, mode="regression")
explanation = explainer.explain_instance(x, model.predict)
```

### Keras/TensorFlow Integration

Keras models typically require a wrapper function to handle preprocessing and formatting.

```mermaid
sequenceDiagram
    participant User
    participant Wrapper as "Wrapper Function"
    participant Model as "Keras Model"
    participant LIME as "LIME Explainer"
    
    User->>Model: model = create_and_train_model()
    User->>User: def predict_fn(instances): return model.predict(instances)
    User->>LIME: explainer = LimeTabularExplainer(X_train)
    User->>LIME: explanation = explainer.explain_instance(x, predict_fn)
    LIME->>User: predict_fn(perturbed_samples)
    User->>Model: model.predict(preprocess(perturbed_samples))
    Model-->>User: Raw predictions
    User-->>LIME: Formatted predictions
    LIME-->>User: Return explanation
```

Title: Keras/TensorFlow Integration Workflow

Example Keras integration:

```python
from tensorflow import keras
from lime.lime_tabular import LimeTabularExplainer

# Create and train model
model = keras.Sequential([...])
model.compile(...)
model.fit(X_train, y_train)

# Define prediction function
def predict_fn(instances):
    # Handle any preprocessing if needed
    # instances_processed = preprocess(instances)
    
    # Return prediction probabilities
    return model.predict(instances)

# Create explainer and explain
explainer = LimeTabularExplainer(X_train, feature_names=feature_names)
explanation = explainer.explain_instance(x, predict_fn)
```

### PyTorch Integration

PyTorch integration requires converting between numpy arrays and PyTorch tensors:

```mermaid
sequenceDiagram
    participant User
    participant Wrapper as "Wrapper Function"
    participant Model as "PyTorch Model"
    participant LIME as "LIME Explainer"
    
    User->>Model: model = create_and_train_model()
    User->>User: Create conversion wrapper
    User->>LIME: explainer = LimeTabularExplainer(X_train)
    User->>LIME: explanation = explainer.explain_instance(x, predict_fn)
    LIME->>User: predict_fn(perturbed_samples)
    User->>User: Convert numpy to tensor
    User->>Model: model(tensor_samples)
    Model-->>User: Tensor predictions
    User->>User: Convert tensor to numpy
    User-->>LIME: Numpy predictions
    LIME-->>User: Return explanation
```

Title: PyTorch Integration Workflow

```python
import torch
from lime.lime_tabular import LimeTabularExplainer

# Define prediction function
def predict_fn(instances):
    # Convert to PyTorch tensor
    tensor_instances = torch.tensor(instances).float()
    
    # Get predictions (in evaluation mode)
    model.eval()
    with torch.no_grad():
        preds = model(tensor_instances)
    
    # Return numpy array
    return preds.numpy()

# Create explainer and explain
explainer = LimeTabularExplainer(X_train, feature_names=feature_names)
explanation = explainer.explain_instance(x, predict_fn)
```

## Expected Prediction Function Outputs

The prediction function must return outputs in the correct format based on your task:

```mermaid
graph TD
    A["Prediction Function Output"] --> B{"Task Type?"}
    B -->|"Classification"| C["Shape: (n_samples, n_classes)<br>Values: Class probabilities<br>Sum to 1 per instance"]
    B -->|"Regression"| D["Shape: (n_samples,)<br>Values: Predicted numerical values"]
```

Title: Expected Prediction Function Outputs

| Task | Expected Output Shape | Example |
|------|----------------------|---------|
| Binary Classification | (n_samples, 2) | [[0.7, 0.3], [0.2, 0.8], ...] |
| Multi-class Classification | (n_samples, n_classes) | [[0.1, 0.7, 0.2], [0.3, 0.4, 0.3], ...] |
| Single-output Regression | (n_samples,) | [12.5, 8.3, 9.7, ...] |

## Data Type Considerations

Different data types require specific handling in your prediction function:

```mermaid
graph TD
    subgraph "Data Type Integration Requirements"
        A["Tabular Data"] --> A1["• Consistent feature ordering<br>• Proper numerical handling<br>• Categorical encoding matches"]
        B["Text Data"] --> B1["• Consistent tokenization<br>• Same preprocessing pipeline<br>• Same embedding approach"]
        C["Image Data"] --> C1["• Consistent preprocessing<br>• Same normalization<br>• Proper channel handling"]
    end
```

Title: Data Type Integration Requirements

### Tabular Data Integration
- Maintain the same feature order between training data and prediction function
- Apply the same preprocessing steps
- Handle categorical variables consistently

### Text Data Integration
- Use the same tokenization approach
- Apply identical text preprocessing steps
- Handle embeddings consistently

### Image Data Integration 
- Apply the same scaling/normalization
- Handle image channels in the same way
- Apply any transformations identically

## Common Integration Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Dimension mismatch errors | Prediction function returns wrong shape | Ensure output shape matches LIME's expectations |
| Inconsistent explanations | Different preprocessing in model vs. prediction function | Apply identical preprocessing |
| Memory errors | Large model/dataset | Process samples in batches |
| Slow explanations | Inefficient prediction function | Optimize prediction computation |
| Type errors | Incorrect data type conversions | Ensure proper type handling in prediction function |

## Best Practices

```mermaid
flowchart TD
    A["Create dedicated<br>wrapper function"] --> B["Keep preprocessing<br>consistent"]
    B --> C["Test on simple cases first"]
    C --> D["Verify prediction shapes"]
    D --> E["Consider batch processing<br>for large models"]
```

Title: Best Practices for Model Integration

1. **Create a dedicated wrapper function**: Isolate model-specific code
2. **Maintain consistent preprocessing**: Use identical steps as during training
3. **Start with simple test cases**: Verify integration works on basic examples
4. **Verify prediction shapes**: Ensure your function returns the expected format
5. **Consider computational efficiency**: For large models, optimize your prediction function

## Advanced Integration Techniques

### Batch Processing for Large Models

```python
def batch_predict_fn(instances, batch_size=32):
    """Process predictions in batches to avoid memory issues."""
    results = []
    for i in range(0, len(instances), batch_size):
        batch = instances[i:i+batch_size]
        preds = model.predict(batch)
        results.append(preds)
    return np.vstack(results)
```

### Multi-model Ensembles

```python
def ensemble_predict_fn(instances):
    """Combine predictions from multiple models."""
    # Get predictions from each model
    preds1 = model1.predict_proba(instances)
    preds2 = torch.softmax(model2(torch.tensor(instances).float()), dim=1).numpy()
    
    # Combine predictions (e.g., averaging)
    ensemble_preds = (preds1 + preds2) / 2
    
    return ensemble_preds
```

### Custom Preprocessing

```python
def predict_with_preprocessing(instances):
    """Apply consistent preprocessing in prediction function."""
    # Scale features
    scaled_instances = scaler.transform(instances)
    
    # One-hot encode categorical features if needed
    processed_instances = encoder.transform(scaled_instances)
    
    # Get predictions
    return model.predict(processed_instances)
```

## Framework-specific Examples

### H2O Integration

```python
import h2o
from lime.lime_tabular import LimeTabularExplainer

# Define prediction function for H2O
def h2o_predict_fn(instances):
    # Convert to H2O frame
    h2o_instances = h2o.H2OFrame(instances)
    
    # Get predictions
    preds = model.predict(h2o_instances)
    
    # Convert to numpy array
    return preds.as_data_frame().values

# Create explainer
explainer = LimeTabularExplainer(X_train, feature_names=feature_names)
explanation = explainer.explain_instance(x, h2o_predict_fn)
```

### XGBoost Integration

```python
import xgboost as xgb
from lime.lime_tabular import LimeTabularExplainer

# Train XGBoost model
model = xgb.XGBClassifier()
model.fit(X_train, y_train)

# Create explainer
explainer = LimeTabularExplainer(X_train, feature_names=feature_names)

# For classification
explanation = explainer.explain_instance(x, model.predict_proba)

# For regression
# explanation = explainer.explain_instance(x, model.predict)
```

---

# Page: Regression

# Regression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lime/lime_tabular.py](lime/lime_tabular.py)

</details>



This page documents how to use LIME for regression tasks. LIME (Local Interpretable Model-agnostic Explanations) can explain predictions of both classification and regression models. For information about classification tasks, see [Tabular Data](#5.1) and [Model Integration](#5.4).

## What is Regression in LIME?

LIME supports explaining regression models by showing how different features contribute to pushing the predicted value up or down. Unlike classification explanations which focus on class probabilities, regression explanations show the magnitude and direction of each feature's contribution to the numerical prediction.

```mermaid
flowchart TD
    A["Regression Model"] -->|"Predicts numerical value"| B["LIME Explainer"]
    C["Instance to explain"] --> B
    B -->|"Perturb instance"| D["Generate neighborhood samples"]
    D -->|"Get predictions"| E["Fit local linear model"]
    E --> F["Feature contributions"]
    F --> G["Explanation Object"]

    G -->|"Shows"| H["Positive contributions (+)"]
    G -->|"Shows"| I["Negative contributions (-)"]
    G -->|"Shows"| J["Intercept (baseline value)"]
```

Sources: [lime/lime_tabular.py:389-403](), [lime/lime_tabular.py:451-453](), [lime/lime_tabular.py:468-471]()

## Setting Up LIME for Regression

To use LIME for a regression task, you need to initialize the `LimeTabularExplainer` with `mode="regression"` and then call the `explain_instance` method on your instance of interest.

```mermaid
sequenceDiagram
    participant User
    participant Model as "Regression Model"
    participant LIME as "LimeTabularExplainer"
    participant Exp as "Explanation Object"
    
    User->>LIME: Initialize with mode="regression"
    User->>LIME: explain_instance(instance, predict_fn)
    LIME->>Model: Get predictions for perturbed instances
    Model-->>LIME: Return numerical predictions
    LIME->>LIME: Train local linear model
    LIME->>LIME: Calculate feature contributions
    LIME->>Exp: Create explanation
    LIME-->>User: Return explanation
    User->>Exp: as_list(), as_map(), as_html()
```

Sources: [lime/lime_tabular.py:127-129](), [lime/lime_tabular.py:299-342]()

### Key Parameters for Regression Explanations

When initializing `LimeTabularExplainer` for regression tasks:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `mode` | Set to "regression" | "classification" |
| `training_data` | Representative dataset for sampling | Required |
| `feature_names` | Names of the features (columns) | Generated automatically |
| `discretize_continuous` | Whether to discretize continuous features | True |
| `sample_around_instance` | Sample from normal centered on instance | False |

Sources: [lime/lime_tabular.py:127-187]()

### Explaining a Regression Prediction

To explain a specific instance from a regression model:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `data_row` | The instance to explain | Required |
| `predict_fn` | Model's prediction function | Required |
| `num_features` | Maximum number of features to include | 10 |
| `num_samples` | Size of neighborhood to learn local model | 5000 |
| `distance_metric` | Metric for computing sample weights | 'euclidean' |
| `model_regressor` | Custom regressor for local model | Ridge regression |

Sources: [lime/lime_tabular.py:299-342]()

## How Regression Explanations Work

In regression mode, LIME generates explanations that show how each feature contributes to pushing the prediction up or down from a baseline value.

### Internal Process for Regression Explanations

1. Generate perturbed samples around the instance
2. Get predictions from the regression model for these samples
3. Fit a weighted linear model to approximate the local behavior
4. Extract feature contributions from the linear model
5. Create both positive and negative explanation lists

```mermaid
flowchart TD
    A["Instance to explain"] --> B["Generate perturbed samples"]
    B --> C["Get predictions from model"]
    C --> D["Record min/max prediction values"]
    D --> E["Add dimension to predictions array"]
    E --> F["Set labels to [0]"]
    F --> G["Explain instance with linear model"]
    G --> H["Create dual explanations"]
    H --> I["local_exp[1] = original explanation"]
    H --> J["local_exp[0] = negated explanation"]
    
    subgraph "Explanation Object"
        K["predicted_value"]
        L["min_value"]
        M["max_value"]
        N["intercept"]
        O["local_exp (contributions)"]
    end
    
    H --> K
    D --> L
    D --> M
    G --> N
    I --> O
    J --> O
```

Sources: [lime/lime_tabular.py:389-403](), [lime/lime_tabular.py:451-453](), [lime/lime_tabular.py:468-471]()

### Output Structure of Regression Explanations

For regression tasks, LIME provides the following in the explanation object:

- `predicted_value`: The model's prediction for the instance
- `min_value`: Minimum predicted value in the sampled neighborhood
- `max_value`: Maximum predicted value in the sampled neighborhood
- `intercept`: The baseline value (from the local linear model)
- `local_exp`: Feature contributions, with index 1 containing the original contributions and index 0 containing negated contributions

Sources: [lime/lime_tabular.py:451-453](), [lime/lime_tabular.py:468-471]()

## Accessing Regression Explanations

After obtaining an explanation object, you can access its contents in several ways:

```
exp = explainer.explain_instance(instance, predict_fn)

# Get the list of features and their contributions
feature_list = exp.as_list()

# Get the feature contributions as a map
feature_map = exp.as_map()

# Generate a HTML visualization
html_output = exp.as_html()

# Visualize in Jupyter notebook
exp.show_in_notebook()
```

Sources: [lime/lime_tabular.py:451-453](), [lime/lime_tabular.py:468-471]()

## Visualizing Regression Explanations

LIME provides different methods to visualize regression explanations:

### Bar Chart Visualization

The default visualization for regression explanations is a horizontal bar chart showing how each feature contributes to the final prediction:

```mermaid
graph LR
    subgraph "Regression Explanation"
        A["Baseline (intercept)"] --- B["Final prediction"]
        
        C["Feature 1 (+1.5)"] -->|"Positive contribution"| B
        D["Feature 2 (-0.8)"] -->|"Negative contribution"| B
        E["Feature 3 (+0.4)"] -->|"Positive contribution"| B
        F["Feature 4 (-0.3)"] -->|"Negative contribution"| B
    end
```

Sources: [lime/lime_tabular.py:451-453]()

## Example Usage for Regression

Below is a typical workflow for explaining a regression model with LIME:

1. Import the required components:
   ```python
   from lime.lime_tabular import LimeTabularExplainer
   import numpy as np
   ```

2. Initialize the explainer with your training data:
   ```python
   explainer = LimeTabularExplainer(
       training_data=X_train,
       mode="regression",
       feature_names=feature_names,  # Optional but recommended
       verbose=True
   )
   ```

3. Create a prediction function that returns the model's predictions:
   ```python
   def predict_fn(x):
       return model.predict(x)
   ```

4. Explain an instance:
   ```python
   explanation = explainer.explain_instance(
       data_row=X_test[0],
       predict_fn=predict_fn,
       num_features=5
   )
   ```

5. Visualize or extract the explanation:
   ```python
   # Print the prediction
   print(f"Predicted value: {explanation.predicted_value}")
   
   # Print feature contributions
   print(explanation.as_list())
   
   # Show visualization
   explanation.show_in_notebook()
   ```

Sources: [lime/lime_tabular.py:299-342]()

## Important Implementation Details

### How LIME Handles Regression Internally

In regression mode, LIME:

1. Checks if the model output is a one-dimensional array of predictions (lines 389-396)
2. Records the predicted value, minimum, and maximum values from the predictions (lines 398-400)
3. Adds a dimension to make the predictions compatible with the internal machinery (line 403)
4. Sets the labels to [0] for processing (line 454)
5. After generating the explanation, creates a mirrored set of contributions:
   - `local_exp[1]` has the original contributions
   - `local_exp[0]` has the negated contributions for visualization purposes (lines 468-471)

Sources: [lime/lime_tabular.py:389-403](), [lime/lime_tabular.py:468-471]()

## Best Practices for Regression Explanations

1. **Provide feature names**: Makes explanations more interpretable
2. **Choose an appropriate number of samples**: More samples give more stable explanations
3. **Set `sample_around_instance=True`**: Often provides more relevant explanations
4. **Consider feature selection method**: Choose based on your data characteristics
5. **Normalize input features**: Ensures fair comparison between feature contributions

Sources: [lime/lime_tabular.py:127-187]()

## Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Unstable explanations | Too few samples | Increase `num_samples` |
| Unexpected feature importance | Correlated features | Use `feature_selection='forward_selection'` |
| Poor explanations | Complex model behavior | Try decreasing kernel width |
| Missing important features | Too few features shown | Increase `num_features` |
| Categorical features not properly handled | Not identified as categorical | Specify `categorical_features` correctly |

Sources: [lime/lime_tabular.py:299-342]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lime/discretize.py](lime/discretize.py)
- [lime/lime_tabular.py](lime/lime_tabular.py)
- [lime/submodular_pick.py](lime/submodular_pick.py)
- [lime/tests/test_discretize.py](lime/tests/test_discretize.py)

</details>



This document covers advanced customization and configuration options for LIME. It is intended for users who need to extend LIME beyond its default functionality or fine-tune its parameters for specific use cases. For basic usage of LIME with common data types, see [Tutorials](#5).

## Table of Contents
- Custom Discretizers
- Custom Domain Mappers
- Parameter Tuning
- Advanced Sampling Methods
- Using SubmodularPick for Global Understanding

## LIME Customization Points

LIME provides several key extension points that allow users to customize its behavior for specific needs.

```mermaid
flowchart TD
    subgraph "Core Functionality"
        A["LimeBase"] --> B["explain_instance_with_data()"]
    end
    
    subgraph "Customizable Components"
        C["BaseDiscretizer"] -->|"Extend"| C1["Custom Discretizer"]
        D["DomainMapper"] -->|"Extend"| D1["Custom Domain Mapper"]
        E["Kernel Function"] -->|"Replace"| E1["Custom Kernel"]
        F["Model Regressor"] -->|"Replace"| F1["Custom Regressor"]
        G["Sampling Method"] -->|"Configure"| G1["'gaussian' or 'lhs'"]
        H["Feature Selection"] -->|"Configure"| H1["'auto', 'forward_selection', 'lasso_path', 'none'"]
    end
    
    subgraph "Advanced Use Cases"
        I["SubmodularPick"] -->|"Global Understanding"| J["Representative Explanations"]
        K["RecurrentTabularExplainer"] -->|"Specialized Explainer"| L["Time Series Analysis"]
    end
    
    A --- C
    A --- E
    A --- F
    A --- H
    B --- G
```

Sources: [lime/lime_tabular.py:117-468](), [lime/discretize.py:12-99](), [lime/submodular_pick.py:5-128]()

## Custom Discretizers

Discretizers convert continuous features into categorical ones, which can significantly impact the quality of LIME explanations. LIME provides several built-in discretizers, but you can also create custom ones by extending the `BaseDiscretizer` class.

### Understanding the Discretizer Architecture

```mermaid
classDiagram
    class BaseDiscretizer {
        <<abstract>>
        +__init__(data, categorical_features, feature_names, labels, random_state, data_stats)
        +bins(data, labels)* 
        +discretize(data)
        +undiscretize(data)
        +get_undiscretize_values(feature, values)
    }
    
    class QuartileDiscretizer {
        +__init__(data, categorical_features, feature_names, labels, random_state)
        +bins(data, labels)
    }
    
    class DecileDiscretizer {
        +__init__(data, categorical_features, feature_names, labels, random_state)
        +bins(data, labels)
    }
    
    class EntropyDiscretizer {
        +__init__(data, categorical_features, feature_names, labels, random_state)
        +bins(data, labels)
    }
    
    class StatsDiscretizer {
        +__init__(data, categorical_features, feature_names, labels, random_state, data_stats)
        +bins(data, labels)
    }
    
    class CustomDiscretizer {
        +__init__(data, categorical_features, feature_names, labels, random_state)
        +bins(data, labels)
    }
    
    BaseDiscretizer <|-- QuartileDiscretizer
    BaseDiscretizer <|-- DecileDiscretizer 
    BaseDiscretizer <|-- EntropyDiscretizer
    BaseDiscretizer <|-- StatsDiscretizer
    BaseDiscretizer <|-- CustomDiscretizer
```

Sources: [lime/discretize.py:12-99](), [lime/discretize.py:150-173](), [lime/discretize.py:175-232]()

### Creating a Custom Discretizer

To create a custom discretizer:

1. Extend the `BaseDiscretizer` class
2. Implement the `bins()` method to define how features are discretized
3. The `bins()` method should return a list of numpy arrays, where each array contains the bin boundaries for a feature

Here's how to implement a custom discretizer:

```python
from lime.discretize import BaseDiscretizer
import numpy as np

class CustomDiscretizer(BaseDiscretizer):
    def __init__(self, data, categorical_features, feature_names, labels=None, random_state=None):
        BaseDiscretizer.__init__(self, data, categorical_features,
                                 feature_names, labels=labels,
                                 random_state=random_state)
    
    def bins(self, data, labels):
        """
        Custom binning strategy.
        Returns a list of arrays, where each array contains the bin boundaries
        for a feature.
        """
        bins = []
        for feature in self.to_discretize:
            # Your custom binning logic here
            # Example: Fixed-width binning
            min_val = np.min(data[:, feature])
            max_val = np.max(data[:, feature])
            # Create 5 equal-width bins
            bin_boundaries = np.linspace(min_val, max_val, 5)[1:-1]
            bins.append(bin_boundaries)
        return bins
```

The `bins()` method is the core of any discretizer. It should return a list of numpy arrays, where each array contains the bin boundaries for the corresponding feature. The built-in discretizers provide good examples of different binning strategies:

- `QuartileDiscretizer`: Creates bins at the 25th, 50th, and 75th percentiles
- `DecileDiscretizer`: Creates bins at every 10th percentile
- `EntropyDiscretizer`: Uses a decision tree to find optimal bin boundaries

Sources: [lime/discretize.py:90-98](), [lime/discretize.py:175-187](), [lime/discretize.py:190-202](), [lime/discretize.py:205-232]()

### Using a Custom Discretizer

To use your custom discretizer with a tabular explainer:

```python
import lime.lime_tabular

# Initialize your custom discretizer
discretizer = CustomDiscretizer(training_data, categorical_features, feature_names)

# Use the discretizer with LimeTabularExplainer
explainer = lime.lime_tabular.LimeTabularExplainer(
    training_data,
    discretize_continuous=True,
    discretizer=discretizer,  # Pass your custom discretizer here
    feature_names=feature_names,
    categorical_features=categorical_features
)
```

Sources: [lime/lime_tabular.py:126-256]()

## Custom Domain Mappers

Domain mappers translate LIME's internal representation to human-readable explanations. They map feature IDs to feature names and provide visualization logic. Custom domain mappers allow you to create specialized visualizations for your data.

### Domain Mapper Architecture

```mermaid
classDiagram
    class DomainMapper {
      <<abstract>>
      +map_exp_ids(exp)
      +visualize_instance_html(exp, label, div_name, exp_object_name)
    }
    
    class TableDomainMapper {
      +feature_names
      +feature_values
      +map_exp_ids(exp)
      +visualize_instance_html(exp, label, div_name, exp_object_name, show_table, show_all)
    }
    
    class TextDomainMapper {
      +indexed_string
      +map_exp_ids(exp)
      +visualize_instance_html(exp, label, div_name, exp_object_name)
    }
    
    class ImageDomainMapper {
      +image
      +segments
      +map_exp_ids(exp)
      +visualize_instance_html(exp, label, div_name, exp_object_name)
    }
    
    class CustomDomainMapper {
      +specialized_data
      +map_exp_ids(exp)
      +visualize_instance_html(exp, label, div_name, exp_object_name)
    }
    
    DomainMapper <|-- TableDomainMapper
    DomainMapper <|-- TextDomainMapper
    DomainMapper <|-- ImageDomainMapper
    DomainMapper <|-- CustomDomainMapper
```

Sources: [lime/lime_tabular.py:27-114]()

### Creating a Custom Domain Mapper

To create a custom domain mapper:

1. Extend the `DomainMapper` class from `lime.explanation`
2. Implement the `map_exp_ids()` method to map feature IDs to feature names
3. Implement the `visualize_instance_html()` method to generate custom visualizations

Example implementation (based on `TableDomainMapper`):

```python
from lime.explanation import DomainMapper
import json

class CustomDomainMapper(DomainMapper):
    def __init__(self, feature_names, feature_values, additional_data):
        """Initialize with custom parameters relevant to your domain."""
        self.feature_names = feature_names
        self.feature_values = feature_values
        self.additional_data = additional_data  # Domain-specific data
        
    def map_exp_ids(self, exp):
        """Maps feature IDs to feature names.
        
        Args:
            exp: list of tuples [(id, weight), (id, weight)]
            
        Returns:
            list of tuples (feature_name, weight)
        """
        return [(self.feature_names[x[0]], x[1]) for x in exp]
    
    def visualize_instance_html(self, exp, label, div_name, exp_object_name):
        """Creates custom HTML visualization.
        
        Args:
            exp: list of tuples [(id, weight), (id, weight)]
            label: label id (integer)
            div_name: div ID for rendering
            exp_object_name: name of JS explanation object
            
        Returns:
            HTML string for visualization
        """
        # Custom visualization logic here
        weights = [0] * len(self.feature_names)
        for x in exp:
            weights[x[0]] = x[1]
            
        out_list = list(zip(self.feature_names,
                          self.feature_values,
                          weights,
                          self.additional_data))  # Add custom data
        
        return u'''
            %s.show_custom_visualization(%s, %d, %s);
        ''' % (exp_object_name, json.dumps(out_list, ensure_ascii=False), label, div_name)
```

Sources: [lime/lime_tabular.py:27-114]()

### Using a Custom Domain Mapper

To use a custom domain mapper, you typically need to modify the `explain_instance()` method of your chosen explainer. This is more advanced than using a custom discretizer, as it requires deeper integration with LIME's internal logic.

Example integration with `LimeTabularExplainer`:

```python
# In your modified version of explain_instance
custom_mapper = CustomDomainMapper(feature_names, 
                                  feature_values,
                                  additional_data)

ret_exp = explanation.Explanation(custom_mapper,
                                 mode=self.mode,
                                 class_names=self.class_names)
```

Sources: [lime/lime_tabular.py:435-443]()

## Parameter Tuning

LIME has numerous parameters that can be tuned to improve explanation quality for specific use cases. Understanding these parameters is crucial for getting the best results.

### Key Parameters for Tabular Explainers

| Parameter | Description | Options | Impact |
|-----------|-------------|---------|--------|
| `kernel_width` | Controls locality of explanations | Float value (default: √features × 0.75) | Smaller values result in more local explanations |
| `feature_selection` | Method for selecting important features | 'auto', 'forward_selection', 'lasso_path', 'none' | Affects stability and fidelity of explanations |
| `discretize_continuous` | Whether to discretize continuous features | Boolean | Can improve explanation stability |
| `discretizer` | Method for discretizing continuous features | 'quartile', 'decile', 'entropy', or custom | Impacts granularity of explanations |
| `sample_around_instance` | Sample perturbations around instance vs. means | Boolean | True increases locality of explanations |
| `num_samples` | Number of perturbed samples to generate | Integer | Higher values may improve accuracy but increase computation time |
| `distance_metric` | Metric for computing locality weights | 'euclidean', 'cosine', etc. | Affects how locality is measured |
| `sampling_method` | Method for generating synthetic samples | 'gaussian', 'lhs' | Affects coverage of perturbation space |

Sources: [lime/lime_tabular.py:126-188](), [lime/lime_tabular.py:299-337]()

### Sampling Method Comparison

LIME supports two methods for generating synthetic samples:
- `gaussian`: Samples from a normal distribution (default)
- `lhs`: Latin Hypercube Sampling, which provides more even coverage of the feature space

Choosing between these methods can significantly impact the quality of explanations, especially for high-dimensional data or when features have complex interactions.

```mermaid
graph TD
    subgraph "Sampling Methods"
        A["sampling_method Parameter"] -->|"'gaussian'"| B["Gaussian Sampling"]
        A -->|"'lhs'"| C["Latin Hypercube Sampling"]
    end
    
    subgraph "Properties"
        B -->|"Properties"| D["- Random sampling from normal distribution
                              - Default method
                              - Simpler implementation"]
        C -->|"Properties"| E["- More uniform coverage of sample space
                              - Better for high-dimensional data
                              - More deterministic"]
    end
    
    subgraph "When to Use"
        D --> F["- Works well for most cases
                 - Faster computation
                 - More random perturbations"]
        E --> G["- High-dimensional data
                 - When feature interactions are important
                 - For more stable explanations across runs"]
    end
```

Sources: [lime/lime_tabular.py:475-578](), [lime/lime_tabular.py:521-532]()

### Configuring the Kernel Function

The kernel function determines how the proximity of perturbed samples to the original instance affects their importance in the explanation. By default, LIME uses an exponential kernel, but you can provide a custom kernel function for specialized needs.

```python
def custom_kernel(distance, kernel_width):
    """
    Custom kernel function that gives higher weight to closer samples.
    
    Args:
        distance: Distance between sample and original instance
        kernel_width: Kernel width parameter
        
    Returns:
        Float between 0 and 1 (weight)
    """
    return 1 / (1 + (distance / kernel_width)**2)

# Use the custom kernel with LimeTabularExplainer
explainer = lime.lime_tabular.LimeTabularExplainer(
    training_data,
    kernel=custom_kernel,
    kernel_width=0.5,  # Adjust based on your needs
    feature_names=feature_names
)
```

Sources: [lime/lime_tabular.py:248-256]()

## Using SubmodularPick for Global Understanding

While LIME primarily provides local explanations, the `SubmodularPick` class helps achieve global understanding by selecting a representative set of explanations.

```mermaid
flowchart TD
    A["Data Set"] --> B["SubmodularPick"]
    C["Prediction Function"] --> B
    B --> D["Generate Many Local Explanations"]
    D --> E["Create Explanation Matrix W"]
    E --> F["Compute Feature Importance Vector I"]
    F --> G["Select Representative Explanations via Greedy Algorithm"]
    G --> H["sp_explanations"] 
    
    subgraph "Result"
        H --> I["Representative Set of Local Explanations
                That Cover Important Features"]
    end
```

Sources: [lime/submodular_pick.py:5-128]()

### Key Parameters of SubmodularPick

| Parameter | Description | Default |
|-----------|-------------|---------|
| `explainer` | LIME explainer instance | Required |
| `data` | Dataset to explain | Required |
| `predict_fn` | Prediction function | Required |
| `method` | Method for generating candidates ('sample' or 'full') | 'sample' |
| `sample_size` | Number of instances to use if method='sample' | 1000 |
| `num_exps_desired` | Number of explanation objects to return | 5 |
| `num_features` | Maximum number of features per explanation | 10 |

```python
import lime
from lime import submodular_pick

# Initialize an explainer
explainer = lime.lime_tabular.LimeTabularExplainer(train_data, feature_names=feature_names)

# Use SubmodularPick to get representative explanations
sp_obj = submodular_pick.SubmodularPick(
    explainer,
    data=test_data,
    predict_fn=model.predict_proba,
    method='sample',
    sample_size=500,
    num_exps_desired=10,
    num_features=5
)

# Access the selected explanations
for exp in sp_obj.sp_explanations:
    print(exp.as_list())
```

Sources: [lime/submodular_pick.py:15-26](), [lime/submodular_pick.py:69-127]()

## Using Specialized Explainers

LIME provides specialized explainers for specific data types beyond the standard tabular, text, and image explainers.

### RecurrentTabularExplainer

The `RecurrentTabularExplainer` is designed for time series data processed by recurrent neural networks. It handles data with shape `(n_samples, n_timesteps, n_features)`.

```mermaid
flowchart TD
    A["RecurrentTabularExplainer"] -->|"Extends"| B["LimeTabularExplainer"]
    C["Time Series Data
      (n_samples, n_timesteps, n_features)"] -->|"Input"| A
    A -->|"Reshapes to"| D["Flattened Data
         (n_samples, n_timesteps * n_features)"]
    E["RNN Model"] -->|"Prediction Function"| F["_make_predict_proba Wrapper"]
    F -->|"Reshapes back to"| G["(n_samples, n_features, n_timesteps)"]
    F -->|"Calls"| E
    G -->|"Transpose to"| H["(n_samples, n_timesteps, n_features)"]
    A -->|"Uses"| F
    D -->|"Processed by"| B
```

Sources: [lime/lime_tabular.py:581-730]()

Example usage:

```python
import lime.lime_tabular

# For RNN data with shape (samples, timesteps, features)
explainer = lime.lime_tabular.RecurrentTabularExplainer(
    training_data,  # Shape: (samples, timesteps, features)
    feature_names=feature_names,
    class_names=class_names
)

# Explain an instance
explanation = explainer.explain_instance(
    data_row,  # Shape: (timesteps, features)
    classifier_fn=model.predict_proba,
    num_features=10
)
```

The `RecurrentTabularExplainer` handles the reshaping of data automatically, making it easier to work with time series models.

Sources: [lime/lime_tabular.py:581-730](), [lime/lime_tabular.py:670-684]()

## Summary

This document covered the advanced usage options for LIME, including:

1. Creating custom discretizers for specialized binning strategies
2. Implementing custom domain mappers for specialized visualizations
3. Tuning LIME parameters for optimal explanations
4. Using different sampling methods for generating perturbations
5. Applying SubmodularPick for global understanding
6. Working with specialized explainers for time series data

These advanced features allow you to adapt LIME to a wide range of use cases beyond the basic examples covered in the tutorials.

---

# Page: Custom Discretizers

# Custom Discretizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lime/discretize.py](lime/discretize.py)
- [lime/lime_tabular.py](lime/lime_tabular.py)
- [lime/tests/test_discretize.py](lime/tests/test_discretize.py)

</details>



This document provides a comprehensive guide on creating and using custom discretizers in LIME. Discretizers play a crucial role in the LIME framework by transforming continuous features into discrete bins, enabling more effective local approximation of complex models. For information about general discretization concepts in LIME, see [Discretizers](#2.3).

## 1. Understanding Discretizers in LIME

Discretizers in LIME convert continuous numerical features into discrete categorical bins. When explaining tabular data, LIME generates perturbed samples around the instance being explained. Discretization simplifies this process by allowing continuous values to be grouped into meaningful bins, making the local explanation more stable and interpretable.

The LIME framework provides a base abstract class `BaseDiscretizer` that defines the structure all custom discretizers should follow, along with several implementation classes for common discretization strategies.

```mermaid
classDiagram
    class BaseDiscretizer {
        <<abstract>>
        +__init__(data, categorical_features, feature_names, labels, random_state, data_stats)
        +bins(data, labels)*
        +discretize(data)
        +undiscretize(data)
        +get_undiscretize_values(feature, values)
    }
    
    class QuartileDiscretizer {
        +__init__(data, categorical_features, feature_names, labels, random_state)
        +bins(data, labels)
    }
    
    class DecileDiscretizer {
        +__init__(data, categorical_features, feature_names, labels, random_state)
        +bins(data, labels)
    }
    
    class EntropyDiscretizer {
        +__init__(data, categorical_features, feature_names, labels, random_state)
        +bins(data, labels)
    }
    
    class StatsDiscretizer {
        +__init__(data, categorical_features, feature_names, labels, random_state, data_stats)
        +bins(data, labels)
    }
    
    class CustomDiscretizer {
        +__init__(data, categorical_features, feature_names, labels, random_state)
        +bins(data, labels)
    }
    
    BaseDiscretizer <|-- QuartileDiscretizer
    BaseDiscretizer <|-- DecileDiscretizer
    BaseDiscretizer <|-- EntropyDiscretizer
    BaseDiscretizer <|-- StatsDiscretizer
    BaseDiscretizer <|-- CustomDiscretizer
```

**Diagram: Discretizer Class Hierarchy in LIME**

Sources: [lime/discretize.py:12-148](), [lime/discretize.py:150-172](), [lime/discretize.py:175-187](), [lime/discretize.py:190-202](), [lime/discretize.py:205-232]()

## 2. Role of Discretizers in the LIME Pipeline

Discretizers are primarily used in the `LimeTabularExplainer` when explaining continuous features. The discretization process helps LIME generate more meaningful perturbations around the instance being explained, leading to more stable and interpretable explanations.

```mermaid
flowchart TB
    subgraph "LIME Tabular Explanation Process"
        A["Instance to Explain"] --> B["LimeTabularExplainer"]
        B --> C{"Continuous Features?"}
        C -->|"Yes"| D["Discretizer"]
        C -->|"No"| E["No Discretization"]
        
        D --> F["Generate Perturbations"]
        E --> F
        
        F --> G["Get Predictions from Model"]
        G --> H["Fit Local Linear Model"]
        H --> I["Generate Explanation"]
    end
    
    subgraph "Discretization Process"
        D --> J["Convert continuous values to bins"]
        J --> K["Create feature names for bins"]
        K --> L["Compute statistics for each bin"]
        L --> M["Enable undiscretization for sampling"]
    end
```

**Diagram: Discretization in the LIME Explanation Pipeline**

Sources: [lime/lime_tabular.py:126-242](), [lime/lime_tabular.py:299-343](), [lime/lime_tabular.py:475-578]()

## 3. Built-in Discretizers

LIME provides several built-in discretizers that can be used out of the box:

| Discretizer | Description | Binning Strategy |
|-------------|-------------|------------------|
| QuartileDiscretizer | Splits data into 4 bins | Quartiles (25%, 50%, 75%) |
| DecileDiscretizer | Splits data into 10 bins | Deciles (10%, 20%, ..., 90%) |
| EntropyDiscretizer | Uses information theory for optimal splitting | Decision tree with entropy criterion |
| StatsDiscretizer | Uses pre-computed statistics | Statistics provided by the user |

### 3.1. How Discretizers Are Initialized in LIME

The discretizer is selected and initialized in the `LimeTabularExplainer` constructor:

```mermaid
sequenceDiagram
    participant User
    participant LimeTabularExplainer
    participant Discretizer
    
    User->>LimeTabularExplainer: Initialize(discretizer='quartile')
    alt discretizer == 'quartile'
        LimeTabularExplainer->>Discretizer: Initialize QuartileDiscretizer
    else discretizer == 'decile'
        LimeTabularExplainer->>Discretizer: Initialize DecileDiscretizer
    else discretizer == 'entropy'
        LimeTabularExplainer->>Discretizer: Initialize EntropyDiscretizer
    else isinstance(discretizer, BaseDiscretizer)
        LimeTabularExplainer->>Discretizer: Use provided custom discretizer
    else
        LimeTabularExplainer-->>User: Raise ValueError
    end
    
    Discretizer->>Discretizer: Compute bins
    Discretizer->>Discretizer: Generate feature names
    Discretizer->>Discretizer: Calculate statistics for each bin
    Discretizer-->>LimeTabularExplainer: Return initialized discretizer
```

**Diagram: Discretizer Initialization Flow**

Sources: [lime/lime_tabular.py:217-237]()

## 4. Creating a Custom Discretizer

To create a custom discretizer, you need to extend the `BaseDiscretizer` class and implement the `bins()` method. The `bins()` method is responsible for determining the boundaries that form each bin for continuous features.

### 4.1. The BaseDiscretizer Interface

The `BaseDiscretizer` class provides the following key methods:

1. `__init__(data, categorical_features, feature_names, labels=None, random_state=None, data_stats=None)`: Initialize the discretizer with training data.
2. `bins(data, labels)`: Abstract method to be implemented by subclasses.
3. `discretize(data)`: Convert continuous data into discrete bins.
4. `undiscretize(data)`: Convert discretized data back to continuous values for sampling.

### 4.2. Implementing a Custom Discretizer

To implement a custom discretizer, you must override the `bins()` method to return a list of arrays. Each array contains the bin boundaries for a feature to be discretized.

Here's the basic structure of a custom discretizer:

```python
from lime.discretize import BaseDiscretizer
import numpy as np

class CustomDiscretizer(BaseDiscretizer):
    def __init__(self, data, categorical_features, feature_names, labels=None, random_state=None):
        super(CustomDiscretizer, self).__init__(
            data, 
            categorical_features, 
            feature_names, 
            labels=labels, 
            random_state=random_state
        )
    
    def bins(self, data, labels):
        bins = []
        for feature in self.to_discretize:
            # Implement your custom binning strategy here
            # Example: Create custom bins for this feature
            feature_values = data[:, feature]
            custom_bins = ... # Your custom binning logic
            bins.append(np.array(custom_bins))
        return bins
```

The `bins()` method must return a list of numpy arrays, where each array contains the bin boundaries for one feature.

Sources: [lime/discretize.py:12-99](), [lime/discretize.py:175-187](), [lime/discretize.py:190-202](), [lime/discretize.py:205-232]()

## 5. Example Custom Discretizers

Let's explore some examples of custom discretizers to demonstrate different binning strategies.

### 5.1. Fixed-Width Discretizer

A discretizer that divides each feature into bins of equal width:

```python
class FixedWidthDiscretizer(BaseDiscretizer):
    def __init__(self, data, categorical_features, feature_names, n_bins=5, labels=None, random_state=None):
        self.n_bins = n_bins
        super(FixedWidthDiscretizer, self).__init__(
            data, 
            categorical_features, 
            feature_names, 
            labels=labels, 
            random_state=random_state
        )
    
    def bins(self, data, labels):
        bins = []
        for feature in self.to_discretize:
            feature_min = np.min(data[:, feature])
            feature_max = np.max(data[:, feature])
            bin_width = (feature_max - feature_min) / self.n_bins
            
            # Create n_bins-1 boundaries
            boundaries = [feature_min + (i+1) * bin_width for i in range(self.n_bins-1)]
            bins.append(np.array(boundaries))
        return bins
```

### 5.2. Custom Percentile Discretizer

A discretizer that creates bins based on custom percentiles:

```python
class CustomPercentileDiscretizer(BaseDiscretizer):
    def __init__(self, data, categorical_features, feature_names, percentiles=[20, 40, 60, 80], 
                 labels=None, random_state=None):
        self.percentiles = percentiles
        super(CustomPercentileDiscretizer, self).__init__(
            data, 
            categorical_features, 
            feature_names, 
            labels=labels, 
            random_state=random_state
        )
    
    def bins(self, data, labels):
        bins = []
        for feature in self.to_discretize:
            qts = np.array(np.percentile(data[:, feature], self.percentiles))
            bins.append(qts)
        return bins
```

Sources: [lime/discretize.py:175-187](), [lime/discretize.py:190-202]()

## 6. Using Custom Discretizers with LIME

To use a custom discretizer, you need to:

1. Implement your custom discretizer class
2. Create an instance of your discretizer
3. Pass it to the `LimeTabularExplainer`

```python
# Create a custom discretizer instance
my_discretizer = CustomDiscretizer(training_data, categorical_features, feature_names)

# Initialize LIME with your custom discretizer
explainer = LimeTabularExplainer(
    training_data,
    feature_names=feature_names,
    categorical_features=categorical_features,
    discretize_continuous=True,
    discretizer=my_discretizer
)
```

The `LimeTabularExplainer` will use your custom discretizer if it's an instance of `BaseDiscretizer`:

```mermaid
flowchart LR
    A["Training Data"] --> B["LimeTabularExplainer"]
    C["Custom Discretizer"] --> B
    
    B --> D{"Is discretizer an instance of BaseDiscretizer?"}
    D -->|"Yes"| E["Use Custom Discretizer"]
    D -->|"No"| F{"Is discretizer a string?"}
    
    F -->|"Yes"| G{"Which string?"}
    F -->|"No"| H["Raise ValueError"]
    
    G -->|"'quartile'"| I["Use QuartileDiscretizer"]
    G -->|"'decile'"| J["Use DecileDiscretizer"]
    G -->|"'entropy'"| K["Use EntropyDiscretizer"]
```

**Diagram: Discretizer Selection in LimeTabularExplainer**

Sources: [lime/lime_tabular.py:217-237]()

## 7. Best Practices for Custom Discretizers

When creating custom discretizers, consider the following best practices:

1. **Bin Size Balance**: Choose a binning strategy that creates balanced bin sizes. Too few or too many bins can affect the quality of explanations.

2. **Handle Edge Cases**: Ensure your discretizer handles edge cases like:
   - Features with constant values
   - Features with extreme outliers
   - Features with missing values

3. **Deterministic Behavior**: Use the `random_state` parameter for reproducibility when your binning strategy has random components.

4. **Computational Efficiency**: For large datasets, optimize your binning algorithm for efficiency.

5. **Testing**: Test your discretizer with different datasets to ensure it works as expected.

## 8. Troubleshooting Custom Discretizers

Common issues when implementing custom discretizers:

1. **Identical Bin Boundaries**: If multiple bin boundaries have the same value, it can lead to unexpected behavior. Ensure your binning strategy creates distinct boundaries.

2. **Empty Bins**: If a bin contains no data points, the mean and standard deviation for that bin will be zero, which might affect the undiscretization process.

3. **Cross-Feature Dependencies**: Remember that discretization happens independently for each feature. If there are dependencies between features, you might need a more sophisticated approach.

Sources: [lime/discretize.py:12-148](), [lime/tests/test_discretize.py:12-174]()

## 9. Conclusion

Custom discretizers provide a flexible way to control how continuous features are handled in LIME explanations. By implementing the `bins()` method of the `BaseDiscretizer` class, you can create discretization strategies tailored to your specific data and use case.

For more information on using discretizers with tabular data, see [Tabular Explainer](#3.1).

---

# Page: Custom Domain Mappers

# Custom Domain Mappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lime/explanation.py](lime/explanation.py)
- [lime/lime_tabular.py](lime/lime_tabular.py)
- [lime/lime_text.py](lime/lime_text.py)

</details>



## Purpose and Scope

This document explains how to create custom domain mappers in LIME. Domain mappers are a critical component that translate between raw feature IDs and human-interpretable representations, making explanations meaningful for end users. For general information about how domain mappers fit into the overall LIME architecture, see [Architecture](#2) and [Domain Mappers](#2.4).

## Introduction to Domain Mappers

In LIME, domain mappers serve as translators between the numeric feature space used by machine learning models and human-understandable representations. When LIME generates an explanation, it produces a list of feature IDs and their corresponding weights. The domain mapper transforms these IDs into meaningful representations (like words for text or pixel regions for images) and handles their visualization.

```mermaid
graph TD
    subgraph "LIME Explanation Flow"
        A["Raw Prediction"] --> B["Local Linear Model"]
        B --> C["Feature IDs + Weights"]
        C --> D["DomainMapper"]
        D --> E["Human-Interpretable Explanation"]
    end
    
    subgraph "Translation Layer"
        D --- F["Feature ID → Human-readable Name"]
        D --- G["Generate Visualization"]
    end
```

Sources: [lime/explanation.py:23-70](). 

## The Base DomainMapper Class

All domain mappers inherit from the abstract `DomainMapper` class defined in `explanation.py`. This base class defines the interface that all domain mappers must implement.

```mermaid
classDiagram
    class DomainMapper {
        <<abstract>>
        +map_exp_ids(exp, **kwargs)
        +visualize_instance_html(exp, label, div_name, exp_object_name, **kwargs)
    }
    
    note for DomainMapper "Base class that defines\nthe domain mapper interface"
    
    DomainMapper <|-- TableDomainMapper
    DomainMapper <|-- TextDomainMapper
    DomainMapper <|-- ImageDomainMapper
    DomainMapper <|-- CustomDomainMapper
    
    class TableDomainMapper {
        +feature_names
        +feature_values
        +categorical_features
        +map_exp_ids(exp)
        +visualize_instance_html(exp, label, div_name, exp_object_name, show_table, show_all)
    }
    
    class TextDomainMapper {
        +indexed_string
        +map_exp_ids(exp, positions)
        +visualize_instance_html(exp, label, div_name, exp_object_name, text, opacity)
    }
    
    class ImageDomainMapper {
        +image
        +segments
        +map_exp_ids(exp)
        +visualize_instance_html(exp, label, div_name, exp_object_name)
    }
    
    class CustomDomainMapper {
        +custom_data_structure
        +map_exp_ids(exp)
        +visualize_instance_html(exp, label, div_name, exp_object_name)
    }
```

Sources: [lime/explanation.py:23-70]()

### Key Methods

1. **`map_exp_ids(exp, **kwargs)`**: Translates feature IDs to human-readable names.
   - Input: `exp` - a list of tuples `[(id, weight), (id, weight), ...]`
   - Output: list of tuples `[(name, weight), (name, weight), ...]`

2. **`visualize_instance_html(exp, label, div_name, exp_object_name, **kwargs)`**: Generates HTML/JavaScript code for visualizing the explanation.
   - Input: feature IDs and weights, label being explained, DOM element names
   - Output: JavaScript code as a string that will render the visualization

Sources: [lime/explanation.py:34-70]()

## Built-in Domain Mappers

LIME provides domain mappers for the most common data types:

### TableDomainMapper

Handles tabular data (rows and columns), mapping feature indices to feature names and displaying them in a table format.

Key attributes:
- `feature_names`: Names of features in the tabular data
- `feature_values`: Values of features for the instance being explained
- `categorical_features`: Indices of categorical features

Methods:
- `map_exp_ids`: Maps feature indices to feature names
- `visualize_instance_html`: Creates an HTML table showing feature names, values, and weights

Sources: [lime/lime_tabular.py:27-115]()

### TextDomainMapper

Handles text data, mapping feature IDs to words or tokens and highlighting them in the original text.

Key attributes:
- `indexed_string`: An IndexedString object that maps between word IDs and the original text

Methods:
- `map_exp_ids`: Maps word IDs to actual words or word positions
- `visualize_instance_html`: Creates HTML that highlights words in the original text according to their importance

Sources: [lime/lime_text.py:18-78]()

## Creating a Custom Domain Mapper

Custom domain mappers allow you to extend LIME to handle specialized data types or visualization requirements. 

### Implementation Steps

1. **Create a new class that inherits from `DomainMapper`**
2. **Implement the required methods**:
   - `map_exp_ids`
   - `visualize_instance_html`
3. **Initialize it with domain-specific data structures**

```mermaid
sequenceDiagram
    participant Client
    participant Explainer as "LimeExplainer"
    participant Custom as "CustomDomainMapper"
    participant Exp as "Explanation Object"
    
    Client->>Explainer: explain_instance(instance, predict_fn)
    Explainer->>Explainer: Generate perturbations
    Explainer->>Explainer: Get model predictions
    Explainer->>Explainer: Train local model
    
    Explainer->>Custom: Create CustomDomainMapper(domain_data)
    
    Explainer->>Exp: Create Explanation(domain_mapper=CustomDomainMapper)
    Explainer->>Exp: Set local_exp, intercept, score
    
    Explainer-->>Client: Return Explanation
    
    Client->>Exp: as_list()
    Exp->>Custom: map_exp_ids(local_exp[label])
    Custom-->>Exp: mapped explanations
    Exp-->>Client: Human-readable feature list
    
    Client->>Exp: as_html()
    Exp->>Custom: visualize_instance_html()
    Custom-->>Exp: visualization code
    Exp-->>Client: HTML explanation
```

Sources: [lime/explanation.py:73-327]()

### Example Implementation

Here's a template for implementing a custom domain mapper:

```python
from lime.explanation import DomainMapper

class CustomDomainMapper(DomainMapper):
    def __init__(self, custom_data):
        """Initialize with domain-specific data.
        
        Args:
            custom_data: Data needed to map between feature IDs and domain-specific representations
        """
        self.custom_data = custom_data
        
    def map_exp_ids(self, exp):
        """Maps feature IDs to domain-specific representations.
        
        Args:
            exp: list of tuples [(id, weight), (id, weight), ...]
            
        Returns:
            list of tuples [(name, weight), (name, weight), ...]
        """
        return [(self.custom_data.get_name(x[0]), x[1]) for x in exp]
        
    def visualize_instance_html(self, exp, label, div_name, exp_object_name):
        """Generates HTML for visualizing the explanation.
        
        Args:
            exp: list of tuples [(id, weight), (id, weight), ...]
            label: label id (integer)
            div_name: name of div object to be used for rendering
            exp_object_name: name of js explanation object
            
        Returns:
            JavaScript code as a string for visualization
        """
        # Transform exp data for visualization
        visualization_data = self._prepare_visualization(exp)
        
        # Return JavaScript code that renders the visualization
        return f"""
            {exp_object_name}.show_custom_visualization(
                {json.dumps(visualization_data)}, 
                {label}, 
                {div_name}
            );
        """
        
    def _prepare_visualization(self, exp):
        """Helper method to prepare data for visualization."""
        # Custom logic to transform explanation data for visualization
        return processed_data
```

## Integration with Custom Explainers

To use a custom domain mapper with LIME, you need to:

1. Create your domain mapper instance with the necessary data
2. Pass it to an `Explanation` object
3. Populate the explanation with your model's results

```mermaid
graph TD
    A["Custom Data"] --> B["Custom Preprocessing"]
    B --> C["Custom Domain Mapper"]
    
    D["ML Model Output"] --> E["Calculate Feature Weights"]
    
    C --> F["Explanation Object"]
    E --> F
    
    F --> G["Human-Interpretable Output"]
    
    subgraph "Custom Explainer"
        B
        C
        E
        F
    end
```

Here's an implementation pattern:

```python
from lime.explanation import Explanation, DomainMapper

def custom_explainer(instance, predict_fn):
    # 1. Prepare domain-specific data
    custom_data = prepare_custom_data(instance)
    
    # 2. Create custom domain mapper
    domain_mapper = CustomDomainMapper(custom_data)
    
    # 3. Create explanation object
    exp = Explanation(domain_mapper, mode='classification')
    
    # 4. Calculate feature weights based on model behavior
    # (This would involve perturbing the instance, getting predictions, etc.)
    local_exp = calculate_feature_weights(instance, predict_fn)
    
    # 5. Set explanation attributes
    exp.local_exp[label] = local_exp
    exp.intercept[label] = intercept
    exp.score[label] = score
    
    return exp
```

## Best Practices

1. **Keep ID mapping clear and consistent** - Ensure there's a clear relationship between feature IDs and their representations.

2. **Focus on interpretability** - The main goal is to make complex models understandable. Prioritize clarity in visualizations.

3. **Handle edge cases** - Consider what happens with unusual input or very large feature sets.

4. **Reuse visualization components** - The LIME JavaScript library has built-in visualization components you can leverage.

5. **Test with real explanations** - Verify your domain mapper works correctly with actual model explanations.

## Example Use Cases for Custom Domain Mappers

| Data Type | Custom Domain Mapper | Key Functionality |
|-----------|----------------------|-------------------|
| Geospatial | GeospatialDomainMapper | Map feature IDs to geographic regions, visualize on maps |
| Time Series | TimeSeriesDomainMapper | Map feature IDs to time points, visualize on charts with time axes |
| Graph/Network | NetworkDomainMapper | Map feature IDs to nodes or edges, visualize on network diagrams |
| Audio | AudioDomainMapper | Map feature IDs to time segments, visualize on spectrograms |
| Multi-modal | MultiModalDomainMapper | Integrate explanations across different data types |

Sources: [lime/explanation.py:23-70](), [lime/lime_tabular.py:27-115](), [lime/lime_text.py:18-78]()

---

# Page: Parameter Tuning

# Parameter Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lime/lime_base.py](lime/lime_base.py)
- [lime/lime_image.py](lime/lime_image.py)
- [lime/lime_tabular.py](lime/lime_tabular.py)
- [lime/lime_text.py](lime/lime_text.py)

</details>



This page provides detailed documentation for tuning the various parameters in LIME to optimize explanation quality, fidelity, and computational performance. Understanding and configuring these parameters correctly is critical for generating accurate and useful explanations for different types of models and data.

For information about creating custom discretizers or domain mappers, see [Custom Discretizers](#6.1) and [Custom Domain Mappers](#6.2) respectively.

## 1. Core LIME Parameters

LIME's behavior and output quality can be significantly influenced by adjusting several core parameters that are common across all explainer types. These parameters control the fundamental aspects of the explanation algorithm.

### 1.1 Kernel Parameters

The kernel function determines how the distances between perturbed samples and the original instance are transformed into weights for the local linear model.

```mermaid
flowchart LR
    A["Original Instance"] --> B["Generate Perturbed Samples"]
    B --> C["Calculate Distances"]
    C --> D["Apply Kernel Function"]
    D --> E["Weights for Local Linear Model"]
    
    F["kernel_width Parameter\n(Controls locality size)"] -.-> D
    G["custom kernel function\n(optional)"] -.-> D
```

| Parameter | Description | Default | Impact |
|-----------|-------------|---------|--------|
| `kernel_width` | Controls the width of the exponential kernel | Default varies by explainer type | Larger values increase the locality size |
| `kernel` | Custom kernel function | Exponential kernel | Determines how distances are converted to weights |

**Key considerations:**
- A smaller `kernel_width` results in more localized explanations
- A larger width makes explanations more global
- The default exponential kernel: `exp(-(d²)/kernel_width²)`

Sources: [lime/lime_base.py:10-28](), [lime/lime_tabular.py:158-163](), [lime/lime_text.py:307-309](), [lime/lime_image.py:98-123]()

### 1.2 Feature Selection Parameters

These parameters control how features are selected for inclusion in the final explanation.

```mermaid
flowchart TB
    A["Local Linear Model"] --> B{"feature_selection method"}
    
    B -->|"forward_selection"| C["Iteratively add features\nbased on importance"]
    B -->|"highest_weights"| D["Select features with\nhighest weight × original value"]
    B -->|"lasso_path"| E["Select based on\nLASSO regularization path"]
    B -->|"none"| F["Use all features"]
    B -->|"auto"| G["Automatic selection\nbased on feature count"]
    
    H["num_features Parameter"] -.-> C & D & E
```

| Parameter | Description | Options | Default |
|-----------|-------------|---------|---------|
| `feature_selection` | Method to select features | 'forward_selection', 'highest_weights', 'lasso_path', 'none', 'auto' | 'auto' |
| `num_features` | Maximum number of features to include | Integer | Varies by explainer |

**Notes on feature selection methods:**
- **forward_selection**: Iteratively adds features to maximize model score (computationally expensive)
- **highest_weights**: Selects features with highest product of weight and original value (faster)
- **lasso_path**: Uses regularization path from LASSO regression
- **none**: Uses all features
- **auto**: Uses forward_selection for <= 6 features, highest_weights otherwise

Sources: [lime/lime_base.py:70-135](), [lime/lime_tabular.py:167-170](), [lime/lime_text.py:311-312](), [lime/lime_image.py:99-110]()

### 1.3 Sampling Parameters

These parameters control how the neighborhood around the instance being explained is generated.

```mermaid
flowchart LR
    A["Instance to Explain"] --> B["Generate Neighborhood"]
    B --> C["Make Predictions"]
    C --> D["Train Local Model"]
    
    E["num_samples Parameter"] -.-> B
    F["sampling_method Parameter"] -.-> B
    G["sample_around_instance Parameter"] -.-> B
```

| Parameter | Description | Options | Default | Availability |
|-----------|-------------|---------|---------|-------------|
| `num_samples` | Number of perturbed samples | Integer | Varies (typically 5000) | All explainers |
| `sampling_method` | Method for generating samples | 'gaussian', 'lhs' (Latin Hypercube) | 'gaussian' | Tabular explainer |
| `sample_around_instance` | Whether to center perturbations on instance | Boolean | False | Tabular explainer |

**How sampling affects explanations:**
- More samples generally increase explanation stability but require more computation
- Latin Hypercube Sampling (LHS) provides more efficient coverage of the feature space than Gaussian sampling
- When `sample_around_instance` is True, perturbations are centered on the instance being explained rather than on the training data mean

Sources: [lime/lime_tabular.py:176-180, 300-308, 475-578](), [lime/lime_text.py:375](), [lime/lime_image.py:131]()

### 1.4 Model Parameters

The local linear model can be configured to adjust the trade-off between fidelity and simplicity.

```mermaid
flowchart LR
    A["Weighted Samples"] --> B["Fit Local Linear Model"]
    B --> C["Feature Importance Values"]
    
    D["model_regressor Parameter"] -.-> B
```

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model_regressor` | Regressor used for the local linear model | Ridge regression with alpha=1 |

**Considerations for custom model regressors:**
- Must have `coef_` attribute after fitting
- Must accept `sample_weight` parameter in the `fit()` method
- Different regularization strengths affect explanation stability

Sources: [lime/lime_base.py:137-207](), [lime/lime_tabular.py:307](), [lime/lime_text.py:377-400](), [lime/lime_image.py:135-162]()

## 2. Explainer-Specific Parameters

Each type of explainer has specific parameters that can be tuned to optimize explanations for different data types.

### 2.1 Tabular Explainer Parameters

```mermaid
classDiagram
    class LimeTabularExplainer {
        __init__(training_data, mode, ...)
        explain_instance(data_row, predict_fn, ...)
    }
    
    class ParameterGroups {
        "Discretization Parameters"
        discretize_continuous: bool
        discretizer: str or object
        "Categorical Handling"
        categorical_features: list
        categorical_names: dict
        "Other"
        mode: str
        class_names: list
    }
    
    LimeTabularExplainer -- ParameterGroups : contains
```

#### 2.1.1 Discretization Parameters

| Parameter | Description | Options | Default |
|-----------|-------------|---------|---------|
| `discretize_continuous` | Whether to discretize continuous features | Boolean | True |
| `discretizer` | Method for discretization | 'quartile', 'decile', 'entropy', or a BaseDiscretizer instance | 'quartile' |

**Effects of discretization:**
- Discretization simplifies the explanation space
- Different discretizers create different feature bins and may affect explanation quality
- Set to False for models where exact continuous values are critical

#### 2.1.2 Other Tabular Parameters

| Parameter | Description | Options | Default |
|-----------|-------------|---------|---------|
| `mode` | Type of task | 'classification', 'regression' | 'classification' |
| `categorical_features` | List of categorical feature indices | List of integers | None |
| `categorical_names` | Names of categorical values | Dictionary mapping feature index to list of names | None |
| `class_names` | Names of the prediction classes | List of strings | None |

Sources: [lime/lime_tabular.py:117-296]()

### 2.2 Text Explainer Parameters

```mermaid
classDiagram
    class LimeTextExplainer {
        __init__(kernel_width, ...)
        explain_instance(text_instance, classifier_fn, ...)
    }
    
    class TextParameters {
        "Text Processing"
        split_expression: str or callable
        bow: bool
        char_level: bool
        mask_string: str
    }
    
    LimeTextExplainer -- TextParameters : contains
```

| Parameter | Description | Options | Default |
|-----------|-------------|---------|---------|
| `split_expression` | How to tokenize text | Regex string or callable tokenizer | r'\W+' (non-word chars) |
| `bow` | Use bag-of-words representation | Boolean | True |
| `char_level` | Explain at character level instead of word level | Boolean | False |
| `mask_string` | String to use when masking tokens | String | 'UNKWORDZ' or chr(0) |

**Text parameter considerations:**
- `bow=True`: Same word everywhere has same importance (position-agnostic)
- `bow=False`: Word importance depends on position (needed for models using word order)
- `char_level=True`: Useful for character-level models or languages without clear word boundaries
- Custom `split_expression` can be used for domain-specific tokenization

Sources: [lime/lime_text.py:301-367]()

### 2.3 Image Explainer Parameters

```mermaid
classDiagram
    class LimeImageExplainer {
        __init__(kernel_width, ...)
        explain_instance(image, classifier_fn, ...)
    }
    
    class ImageParameters {
        "Segmentation"
        segmentation_fn: callable
        "Visualization"
        hide_color: tuple
        "Performance"
        batch_size: int
        progress_bar: bool
    }
    
    LimeImageExplainer -- ImageParameters : contains
```

| Parameter | Description | Default |
|-----------|-------------|---------|
| `segmentation_fn` | Function to segment the image into superpixels | QuickShift segmentation |
| `hide_color` | Color to use for hidden superpixels | Mean color of each segment |
| `batch_size` | Batch size for model predictions | 10 |
| `progress_bar` | Show progress bar during explanation | True |

**Image explanation considerations:**
- Superpixel segmentation quality significantly impacts explanation quality
- Different `segmentation_fn` algorithms produce different superpixel sizes and shapes
- `hide_color` affects how the model perceives masked regions
- Larger `batch_size` improves performance but requires more memory

Sources: [lime/lime_image.py:89-272]()

## 3. Parameter Tuning Strategies

### 3.1 Balancing Fidelity and Interpretability

```mermaid
graph TD
    subgraph "Parameter Space"
        A["num_features \n(fewer = more interpretable)"]
        B["kernel_width \n(smaller = more local fidelity)"]
        C["num_samples \n(more = better fidelity)"]
    end
    
    subgraph "Optimization Goals"
        D["Interpretability"]
        E["Local Fidelity"]
        F["Computational Efficiency"]
    end
    
    A --> D
    B --> E
    C --> E
    C --> F
```

**Finding the optimal balance:**

1. **Start with default parameters**
   - The defaults are reasonable for many use cases

2. **Adjust kernel width**
   - Too small: Creates overly specific explanations
   - Too large: Creates too general explanations that don't reflect local behavior
   - Test different values to find the appropriate locality size

3. **Tune feature count**
   - Start with a small number (5-10) for interpretability
   - Increase if explanations have poor local accuracy

4. **Adjust sampling parameters**
   - Increase `num_samples` if explanations seem unstable
   - Try different sampling methods if the feature space is complex

Sources: [lime/lime_base.py:137-207](), [lime/lime_tabular.py:299-308]()

### 3.2 Performance Optimization

For large datasets or resource-constrained environments, consider these optimizations:

| Parameter | Recommendation for Speed | Impact on Quality |
|-----------|--------------------------|------------------|
| `num_samples` | Reduce (1000-2000) | Moderate impact; explanations may be less stable |
| `feature_selection` | Use 'highest_weights' | Minimal for most cases |
| `batch_size` (image) | Increase if memory allows | None |
| `discretize_continuous` | True | May affect fidelity for some models |

**Performance considerations for different explainers:**

1. **Tabular Explainer:**
   - Turn off discretization for small datasets
   - Use 'highest_weights' feature selection for speed

2. **Text Explainer:**
   - Use bag-of-words (bow=True) for faster processing
   - Standard regex splitting is faster than custom tokenizers

3. **Image Explainer:**
   - Increase batch_size for faster prediction
   - Use a simpler segmentation algorithm if speed is critical

Sources: [lime/lime_tabular.py:475-578](), [lime/lime_image.py:224-272]()

## 4. Parameter Tuning Examples

### 4.1 Tabular Model Parameter Optimization

```python
# Start with default parameters
explainer = LimeTabularExplainer(
    training_data,
    feature_names=feature_names,
    class_names=class_names
)

# For more stable explanations
explainer = LimeTabularExplainer(
    training_data,
    feature_names=feature_names,
    class_names=class_names,
    kernel_width=3,  # Increase kernel width
    discretizer='decile'  # More granular discretization
)

# For complex datasets with continuous features
explainer = LimeTabularExplainer(
    training_data,
    feature_names=feature_names,
    class_names=class_names,
    discretize_continuous=False,  # Keep continuous features as-is
    sample_around_instance=True,  # Sample around the instance being explained
    sampling_method='lhs'  # Latin Hypercube Sampling for better coverage
)

# Then adjust explain_instance parameters as needed
explanation = explainer.explain_instance(
    data_row,
    predict_fn,
    num_samples=10000,  # More samples for stability
    num_features=5,     # Fewer features for interpretability
    distance_metric='euclidean'
)
```

Sources: [lime/lime_tabular.py:117-186, 299-309]()

### 4.2 Text Model Parameter Optimization

```python
# Default text explainer
explainer = LimeTextExplainer(
    class_names=class_names
)

# For word order-sensitive models (RNN, LSTM)
explainer = LimeTextExplainer(
    class_names=class_names,
    bow=False,  # Consider word positions
    kernel_width=30  # Larger for more context
)

# For character-level models
explainer = LimeTextExplainer(
    class_names=class_names,
    char_level=True,
    kernel_width=50  # Larger for character-level explanations
)

# For custom tokenization
explainer = LimeTextExplainer(
    class_names=class_names,
    split_expression=r'\s+'  # Split only on whitespace
    # Or provide a custom tokenizer function
)

# Then adjust explain_instance parameters
explanation = explainer.explain_instance(
    text_instance,
    classifier_fn,
    num_features=10,
    num_samples=5000
)
```

Sources: [lime/lime_text.py:301-367, 368-404]()

### 4.3 Image Model Parameter Optimization

```python
# Default image explainer
explainer = LimeImageExplainer()

# Custom segmentation for more precise superpixels
from lime.wrappers.scikit_image import SegmentationAlgorithm
segmentation_fn = SegmentationAlgorithm('felzenszwalb', scale=100, sigma=0.5, min_size=50)

# Then use custom parameters in explain_instance
explanation = explainer.explain_instance(
    image, 
    classifier_fn,
    segmentation_fn=segmentation_fn,
    hide_color=[0, 0, 0],  # Black for hiding
    num_samples=1000,
    batch_size=50,  # Larger batch for faster processing
    top_labels=3,   # Only explain top 3 classes
    num_features=100  # More superpixels in explanation
)
```

Sources: [lime/lime_image.py:89-127, 129-222]()

## 5. Best Practices and Troubleshooting

### 5.1 Best Practices

- **Start simple**: Begin with default parameters before fine-tuning
- **Cross-validate**: Test explanations on multiple instances to ensure stability
- **Tune iteratively**: Adjust one parameter at a time to understand its impact
- **Consider your audience**: Fewer features for non-technical users, more features for experts
- **Model-specific optimization**: Different model architectures may require different parameter settings

### 5.2 Common Issues and Solutions

| Issue | Potential Cause | Solution |
|-------|----------------|----------|
| Unstable explanations | Too few samples | Increase `num_samples` |
| Irrelevant features | Kernel width too large | Decrease `kernel_width` |
| Poor local accuracy | Too few features | Increase `num_features` |
| Slow explanation generation | Too many samples | Decrease `num_samples` or use more efficient sampling |
| Explanations too simple | Too few features allowed | Increase `num_features` |
| Very different explanations for similar instances | Kernel width too small | Increase `kernel_width` |

Sources: [lime/lime_base.py:70-135, 137-207]()

## Summary

Proper parameter tuning in LIME requires understanding the trade-offs between interpretability, fidelity, and computational performance. The default parameters work well for many cases, but adjusting parameters based on your specific model, data type, and use case can significantly improve explanation quality.

When tuning LIME parameters, always consider:

1. The complexity of your model and features
2. Your computational constraints
3. The audience for your explanations
4. The specific insights you're trying to extract

By systematically optimizing the parameters described in this guide, you can generate more accurate, stable, and useful explanations for your machine learning models.

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [citation.bib](citation.bib)
- [doc/images/video_screenshot.png](doc/images/video_screenshot.png)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page provides comprehensive information for developers who wish to contribute to the LIME (Local Interpretable Model-agnostic Explanations) project. It covers the development environment setup, testing procedures, documentation guidelines, and contribution workflow. For information about using LIME as a library, please refer to the [Overview](#1) page.

## Setting Up the Development Environment

To begin development on LIME, you first need to set up a proper development environment:

```bash
# Clone the repository
git clone https://github.com/marcotcr/lime.git
cd lime

# Install in development mode with dev dependencies
pip install -e .[dev]
```

The `-e` flag installs the package in "editable" mode, allowing changes to the source code to take effect immediately without reinstallation.

### Dependencies

LIME requires Python 3.5+ and has the following dependencies:

| Type | Packages |
| ---- | -------- |
| Core | matplotlib, numpy, scipy, tqdm (≥ 4.29.1), scikit-learn (≥0.18), scikit-image (≥0.12), pyDOE2 (=1.3.0) |
| Development | pytest, flake8 |

The development dependencies are automatically installed when using `pip install -e .[dev]`.

Sources: [setup.py:12-23]()

### Project Structure

The LIME development workflow revolves around the following directory structure:

```
lime/                # Main package directory
├── lime/            # Core source code
│   ├── lime_base.py   # Core algorithm implementation
│   ├── lime_text.py   # Text explainer
│   ├── lime_tabular.py # Tabular data explainer
│   ├── lime_image.py  # Image explainer
│   └── ... 
├── doc/             # Documentation
│   └── notebooks/   # Jupyter notebook tutorials
└── setup.py         # Package setup script
```

## Development Workflow

### LIME Development Process

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Make Code Changes"]
    C --> D["Run Tests"]
    D --> E{"Tests Pass?"}
    E -->|"No"| C
    E -->|"Yes"| F["Run Flake8"]
    F --> G{"Style Checks Pass?"}
    G -->|"No"| C
    G -->|"Yes"| H["Create Pull Request"]
    H --> I["Code Review"]
    I --> J{"Changes Requested?"}
    J -->|"Yes"| C
    J -->|"No"| K["Merge PR"]
```

Sources: [.travis.yml:12-15](), [CONTRIBUTING.md:1-6]()

### Key Development Components and their Relationships

```mermaid
classDiagram
    class LimeBase {
        "explain_instance_with_data()"
        "feature_selection()"
    }
    
    class LimeTabularExplainer {
        "explain_instance()"
        "discretize_continuous_features()"
    }
    
    class LimeTextExplainer {
        "explain_instance()"
        "IndexedString"
    }
    
    class LimeImageExplainer {
        "explain_instance()"
        "ImageExplanation"
    }
    
    class Explanation {
        "as_list()"
        "as_map()"
        "as_html()"
        "show_in_notebook()"
    }
    
    class TestSuite {
        "test_lime_base"
        "test_lime_tabular"
        "test_lime_text"
        "test_lime_image"
    }
    
    class CI {
        "pytest lime"
        "flake8 lime"
    }
    
    LimeBase <|-- LimeTabularExplainer
    LimeBase <|-- LimeTextExplainer
    LimeBase <|-- LimeImageExplainer
    
    LimeTabularExplainer --> Explanation
    LimeTextExplainer --> Explanation
    LimeImageExplainer --> Explanation
    
    LimeBase <-- TestSuite
    LimeTabularExplainer <-- TestSuite
    LimeTextExplainer <-- TestSuite
    LimeImageExplainer <-- TestSuite
    
    TestSuite <-- CI
```

Sources: [.travis.yml:9-15](), [setup.py:10-24]()

## Testing

LIME uses pytest for testing. To run the tests:

```bash
pytest lime
```

### Code Quality

The project enforces code style using flake8:

```bash
flake8 lime
```

The continuous integration pipeline (Travis CI) runs both test commands automatically when pull requests are created.

Sources: [.travis.yml:12-15]()

### Development and Testing Relationship

```mermaid
flowchart LR
    subgraph FileSystem["Project File System"]
        source["lime_*.py Files"]
        tests["test_*.py Files"]
    end
    
    subgraph Process["Testing Process"]
        test1["Run pytest"]
        test2["Run flake8"]
        test3["Fix Issues"]
    end
    
    subgraph CI["Continuous Integration"]
        travis[".travis.yml Configuration"]
        ci1["Automated Tests"]
        ci2["Style Checking"]
    end
    
    source -- "modify" --> test1
    tests -- "run" --> test1
    test1 -- "issues" --> test3
    test3 -- "update" --> source
    test3 -- "update" --> tests
    
    source -- "check style" --> test2
    test2 -- "style issues" --> test3
    
    travis -- "configures" --> ci1
    travis -- "configures" --> ci2
    ci1 -- "runs" --> test1
    ci2 -- "runs" --> test2
```

Sources: [.travis.yml:9-15]()

## Documentation

LIME's documentation consists of:

1. API reference (hosted on ReadTheDocs)
2. Tutorial notebooks in the `doc/notebooks/` directory

When contributing new features, consider updating or adding documentation to showcase them.

## Contributing Guidelines

### Best Practices

When contributing to LIME, please follow these guidelines:

1. Ensure your code passes flake8 style checks
2. Avoid changing external interfaces unnecessarily to prevent breaking existing code
3. When adding features, explain the use case and implementation rationale
4. Add tests for new functionality

Sources: [CONTRIBUTING.md:1-6]()

### Pull Request Process

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Create Feature Branch"]
    B --> C["Make Changes"]
    C --> D["Run Tests"]
    D --> E["Submit PR"]
    E --> F["Review Process"]
    F --> G["Merge to Main"]
```

Sources: [CONTRIBUTING.md:1-6](), [README.md:100-101]()

## Development Roadmap

According to the project's roadmap, future development focuses on:

1. Creating meaningful tests to run before merging
2. Developing a dataset explanation wrapper that suggests instances to examine
3. Improving LIME's performance with image explanations
4. Supporting regression problems better
5. Finding alternatives to data discretization for tabular data
6. Developing better sampling methods for tabular data

Sources: [CONTRIBUTING.md:9-18]()

## Development Environment Configuration

### Package Configuration

The package configuration in `setup.py` defines the project metadata and dependencies:

```python
setup(name='lime',
      version='0.2.0.1',
      description='Local Interpretable Model-Agnostic Explanations for machine learning classifiers',
      url='http://github.com/marcotcr/lime',
      author='Marco Tulio Ribeiro',
      author_email='marcotcr@gmail.com',
      license='BSD',
      packages=find_packages(exclude=['js', 'node_modules', 'tests']),
      python_requires='>=3.5',
      install_requires=[
          'matplotlib',
          'numpy',
          'scipy',
          'tqdm >= 4.29.1',
          'scikit-learn>=0.18',
          'scikit-image>=0.12',
          'pyDOE2==1.3.0'
      ],
      extras_require={
          'dev': ['pytest', 'flake8'],
      },
      include_package_data=True,
      zip_safe=False)
```

Sources: [setup.py:1-25]()

### Continuous Integration

The Travis CI configuration ensures tests run on different Python versions:

```yaml
dist: xenial
sudo: false
language: python
cache: pip
python:
  - "3.6"
  - "3.7"
# command to install dependencies
install:
  - python -m pip install -U pip
  - python -m pip install -e .[dev]
# command to run tests
script:
  - pytest lime
  - flake8 lime
```

Sources: [.travis.yml:1-16]()

### Development Files to Ignore

The `.gitignore` file specifies which files should not be tracked by version control:

- Compiled Python files (*.pyc)
- Distribution folders (/dist/)
- Node modules (/lime/node_modules)
- Egg metadata (/*.egg-info)
- Unit test/coverage reports (.cache)
- IDE-specific files (.idea/)

Sources: [.gitignore:1-15]()

## Relationship Between Development Activities and Code

```mermaid
flowchart TD
    dev1["Setup Environment"] --> code1["setup.py"]
    dev2["Implement Features"] --> code3["lime_base.py"]
    dev2 --> code4["lime_tabular.py"]
    dev2 --> code5["lime_text.py"]
    dev2 --> code6["lime_image.py"]
    dev3["Write Tests"] --> code8["test_*.py"]
    dev4["Check Style"] --> code2[".travis.yml"]
    dev5["Update Docs"] --> code9["doc/notebooks/*.ipynb"]
    dev6["Citation"] --> code10["citation.bib"]
```

Sources: [setup.py](), [.travis.yml](), [.gitignore](), [CONTRIBUTING.md](), [citation.bib]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [binder/environment.yml](binder/environment.yml)
- [doc/images/video_screenshot.png](doc/images/video_screenshot.png)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides detailed instructions for setting up and configuring a development environment for the LIME (Local Interpretable Model-Agnostic Explanations) project. It covers the required tools, dependencies, and configuration needed to effectively develop, test, and contribute to the LIME codebase.

For information about testing your code changes, see [Testing](#7.2).

Sources: [setup.py:1-26](), [.travis.yml:1-16](), [binder/environment.yml:1-28](), [.gitignore:1-73]()

## Repository Configuration Files

The LIME repository contains several key configuration files that define the development environment:

| File | Purpose |
|------|---------|
| `setup.py` | Defines package metadata, dependencies, and installation requirements |
| `.travis.yml` | Configures continuous integration with Travis CI |
| `binder/environment.yml` | Defines the Conda environment for Binder |
| `.gitignore` | Specifies files to be ignored by Git |

### Repository Configuration Diagram

```mermaid
graph TD
    A["Development Environment Files"] --> B["setup.py"]
    A --> C[".travis.yml"]
    A --> D["binder/environment.yml"]
    A --> E[".gitignore"]
    
    B --> B1["Package Dependencies"]
    B --> B2["Development Dependencies"]
    
    C --> C1["CI Configuration"]
    
    D --> D1["Binder Environment"]
    
    E --> E1["Git Ignore Patterns"]
```

Sources: [setup.py:1-26](), [.travis.yml:1-16](), [binder/environment.yml:1-28](), [.gitignore:1-73]()

## Setting Up the Development Environment

### Prerequisites

- Python 3.5 or higher (as specified in `setup.py`)
- Git for version control

### Local Development Setup

1. Clone the repository:
```
git clone https://github.com/marcotcr/lime.git
cd lime
```

2. Install the package in development mode with development dependencies:
```
pip install -e .[dev]
```

This command installs LIME in editable mode (`-e`), allowing you to modify the code without reinstalling, and includes development dependencies (`[dev]`) defined in `setup.py`.

Sources: [setup.py:3-25](), [.travis.yml:11]()

### Conda Environment Setup (Alternative)

Alternatively, you can use Conda with the environment specified in `binder/environment.yml`:

1. Clone the repository:
```
git clone https://github.com/marcotcr/lime.git
cd lime
```

2. Create and activate a Conda environment:
```
conda env create -f binder/environment.yml
conda activate lime-dev
```

3. Install the package in development mode:
```
pip install -e .
```

Sources: [binder/environment.yml:1-28]()

## Dependencies

### Core Dependencies

LIME requires the following core dependencies, as defined in `setup.py`:

| Dependency | Version | Purpose |
|------------|---------|---------|
| matplotlib | - | Visualization of explanations |
| numpy | - | Numerical operations |
| scipy | - | Scientific computing |
| tqdm | >= 4.29.1 | Progress bars for lengthy operations |
| scikit-learn | >= 0.18 | Machine learning utilities |
| scikit-image | >= 0.12 | Image processing for image explanations |
| pyDOE2 | == 1.3.0 | Design of experiments for sample generation |

### Development Dependencies

For development, these additional packages are required, specified in the `dev` extras of `setup.py`:

| Dependency | Purpose |
|------------|---------|
| pytest | Running tests |
| flake8 | Code linting and style checking |

### Dependencies Diagram

```mermaid
graph TD
    A["LIME Core (lime_base.py)"] --- B["Dependency Requirements"]
    B --- C["Runtime Dependencies"]
    B --- D["Development Dependencies"]
    
    C --- C1["matplotlib (Visualization)"]
    C --- C2["numpy/scipy (Numerical Operations)"]
    C --- C3["scikit-learn (ML Utilities)"]
    C --- C4["scikit-image (Image Processing)"]
    C --- C5["tqdm (Progress Bars)"]
    C --- C6["pyDOE2 (DoE)"]
    
    D --- D1["pytest (Testing)"]
    D --- D2["flake8 (Linting)"]
    
    A --- E["Explainer Modules"]
    E --- E1["lime_tabular.py"]
    E --- E2["lime_text.py"]
    E --- E3["lime_image.py"]
```

Sources: [setup.py:12-24]()

## Development Tools

### Running Tests

LIME uses pytest for testing. To run the tests:

```
pytest lime
```

This command runs all tests in the `lime` directory. The CI pipeline in `.travis.yml` also uses this command to verify the build.

Sources: [.travis.yml:14]()

### Code Style and Linting

To ensure code quality and consistency, LIME uses flake8 for linting, as specified in `.travis.yml`. To check code style:

```
flake8 lime
```

This command checks all Python files in the `lime` directory for compliance with PEP 8 style guidelines.

Sources: [.travis.yml:15]()

## Continuous Integration

### Travis CI Configuration

LIME uses Travis CI for continuous integration, configured in `.travis.yml`. The CI pipeline:

1. Runs on Python 3.6 and 3.7 (specified in `.travis.yml`)
2. Installs the package with development dependencies using `pip install -e .[dev]`
3. Runs tests with `pytest lime`
4. Checks code style with `flake8 lime`

### CI Workflow Diagram

```mermaid
flowchart TD
    A["Push to GitHub"] --> B["Travis CI (.travis.yml)"]
    B --> C["Setup Python Environment (3.6, 3.7)"]
    C --> D["Install Dependencies (pip install -e .[dev])"]
    D --> E["Run Tests (pytest lime)"]
    E --> F["Run Linting (flake8 lime)"]
    F --> G["Build Status Report"]
```

Sources: [.travis.yml:1-16]()

## Binder Environment

### Environment Configuration

For demonstration and examples, LIME provides a Binder environment defined in `binder/environment.yml`. This environment includes:

- Python 3.7
- Core LIME dependencies
- Additional ML frameworks for the examples:
  - jupyter
  - pandas
  - keras
  - pytorch
  - tensorflow
  - h2o
  - py-xgboost

Sources: [binder/environment.yml:1-28]()

## Development Workflow

The typical development workflow for LIME is:

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Setup Dev Environment (pip install -e .[dev])"]
    B --> C["Make Code Changes"]
    C --> D["Run Tests (pytest lime)"]
    D -->|"Tests Pass"| E["Check Style (flake8 lime)"]
    D -->|"Tests Fail"| C
    E -->|"Style OK"| F["Commit and Push"]
    E -->|"Style Issues"| C
    F --> G["Create Pull Request"]
```

Sources: [setup.py:21-23](), [.travis.yml:9-15]()

## Ignored Files in Development

The `.gitignore` file specifies which files should be ignored by Git during development:

- Compiled Python modules (`.pyc`)
- Distribution folders (`/dist/`)
- Node.js modules (`/lime/node_modules`)
- Python egg metadata
- Unit test / coverage reports (`.cache`)
- IDE-specific files (PyCharm, IntelliJ)

These patterns help keep the repository clean and focus on the actual code rather than build artifacts or IDE settings.

Sources: [.gitignore:1-73]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [doc/images/video_screenshot.png](doc/images/video_screenshot.png)
- [lime/tests/test_generic_utils.py](lime/tests/test_generic_utils.py)
- [lime/tests/test_lime_tabular.py](lime/tests/test_lime_tabular.py)
- [lime/tests/test_lime_text.py](lime/tests/test_lime_text.py)
- [lime/tests/test_scikit_image.py](lime/tests/test_scikit_image.py)

</details>



This page provides comprehensive documentation on the testing framework, test organization, and guidelines for running and writing tests for the LIME (Local Interpretable Model-agnostic Explanations) project. For information about setting up a development environment, see [Development Environment](#7.1).

## Testing Framework

LIME uses Python's unittest framework as its primary testing infrastructure, with pytest as the test runner. The test suite validates the functionality of various components including explainers, discretizers, domain mappers, and utility functions.

```mermaid
flowchart TD
    A["pytest Command"] --> B["Test Discovery"]
    B --> C["Test Execution"]
    C --> D["Result Reporting"]
    
    subgraph "Test Organization"
        E["Tabular Explainer Tests"]
        F["Text Explainer Tests"]
        G["Image Explainer Tests"]
        H["Utility Tests"]
    end
    
    C --> E
    C --> F
    C --> G
    C --> H
```

Sources: [.travis.yml:14-15](), [lime/tests/test_lime_tabular.py:1-25](), [lime/tests/test_lime_text.py:1-17]()

## Running Tests

### Local Testing

To run the test suite locally, you can use the pytest command from the root directory of the project:

```bash
# Run all tests
pytest lime

# Run a specific test file
pytest lime/tests/test_lime_tabular.py

# Run tests with verbose output
pytest -v lime
```

### Continuous Integration

LIME uses Travis CI for continuous integration. The CI pipeline runs the test suite on Python 3.6 and 3.7 environments to ensure compatibility.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GitHub as "GitHub Repository"
    participant Travis as "Travis CI"
    
    Dev->>GitHub: Push changes
    GitHub->>Travis: Trigger build
    Note over Travis: Install dependencies
    Travis->>Travis: Run pytest on lime
    Travis->>Travis: Run flake8 on lime
    Travis->>GitHub: Report build status
    GitHub->>Dev: Notify build result
```

Sources: [.travis.yml:1-16]()

## Test Organization

The test suite is organized by component type, with dedicated test files for each major component of the system:

| Test File | Purpose |
|-----------|---------|
| test_lime_tabular.py | Tests for tabular data explainer |
| test_lime_text.py | Tests for text data explainer |
| test_scikit_image.py | Tests for image segmentation wrappers |
| test_generic_utils.py | Tests for utility functions |

Sources: [lime/tests/test_lime_tabular.py](), [lime/tests/test_lime_text.py](), [lime/tests/test_scikit_image.py](), [lime/tests/test_generic_utils.py]()

## Test Case Structure

Each test file contains test classes that extend Python's `unittest.TestCase` and include multiple test methods. The typical structure follows:

```mermaid
classDiagram
    class unittest.TestCase {
        +setUp()
        +tearDown()
        +assert* methods
    }
    
    class TestLimeTabular {
        +setUp()
        +test_lime_explainer_good_regressor()
        +test_lime_explainer_no_regressor()
        +test_lime_explainer_entropy_discretizer()
        +more test methods...
    }
    
    class TestLimeText {
        +test_lime_text_explainer_good_regressor()
        +test_lime_text_tabular_equal_random_state()
        +test_indexed_characters_bow()
        +more test methods...
    }
    
    unittest.TestCase <|-- TestLimeTabular
    unittest.TestCase <|-- TestLimeText
```

Sources: [lime/tests/test_lime_tabular.py:25-650](), [lime/tests/test_lime_text.py:17-165]()

## Key Test Categories

### Tabular Explainer Tests

Tests for the `LimeTabularExplainer` cover various aspects including:

1. Testing with different regressors
2. Testing with synthetic and sparse data
3. Discretizer implementations (Quartile, Decile, Entropy)
4. Random state reproducibility
5. Feature naming and categorical feature handling

```mermaid
flowchart TD
    A["TestLimeTabular"] --> B["Basic Functionality"]
    A --> C["Discretizer Testing"]
    A --> D["Random State Behavior"]
    A --> E["Feature Handling"]
    
    B --> B1["test_lime_explainer_good_regressor"]
    B --> B2["test_lime_explainer_no_regressor"]
    B --> B3["test_lime_explainer_sparse_synthetic_data"]
    
    C --> C1["test_lime_explainer_entropy_discretizer"]
    
    D --> D1["test_lime_tabular_explainer_equal_random_state"]
    D --> D2["test_lime_tabular_explainer_not_equal_random_state"]
    
    E --> E1["testFeatureNamesAndCategoricalFeats"]
    E --> E2["testFeatureValues"]
```

Sources: [lime/tests/test_lime_tabular.py:38-647]()

### Text Explainer Tests

Tests for the `LimeTextExplainer` focus on:

1. Basic explanation generation
2. Random state reproducibility
3. Text indexing and tokenization (IndexedString and IndexedCharacters)

Sources: [lime/tests/test_lime_text.py:19-163]()

### Image Processing Tests

Tests for the image processing components include:

1. Testing the base wrapper functionality
2. Testing the segmentation algorithm wrapper for scikit-image

Sources: [lime/tests/test_scikit_image.py:10-124]()

### Utility Tests

Tests for the utility functions cover:

1. Argument checking functions
2. Other helper functions

Sources: [lime/tests/test_generic_utils.py:6-89]()

## Writing Tests for LIME

When writing tests for LIME, follow these guidelines:

### Test Case Structure

1. Create a test class that extends `unittest.TestCase`
2. Implement a `setUp` method if needed to prepare data and models
3. Write test methods that start with `test_`
4. Use appropriate assertions from the unittest framework

Example test case structure:

```python
class TestYourComponent(unittest.TestCase):
    
    def setUp(self):
        # Prepare test data and models
        pass
        
    def test_your_functionality(self):
        # Test code
        self.assertEqual(expected, actual)
```

### Testing Explainers

When testing explainers, follow the pattern used in existing tests:

1. Create synthetic or real data
2. Train a model on the data
3. Create an explainer instance
4. Generate an explanation
5. Verify explanation properties

```mermaid
flowchart LR
    A["Prepare Test Data"] --> B["Train Model"]
    B --> C["Create Explainer"]
    C --> D["Generate Explanation"]
    D --> E["Verify Results"]
```

Sources: [lime/tests/test_lime_tabular.py:38-63](), [lime/tests/test_lime_text.py:19-39]()

### Reproducibility Testing

When testing algorithms that involve randomness, use the `random_state` parameter to ensure reproducibility. LIME's test suite includes specific tests to verify that:

1. Same random state produces the same results
2. Different random states produce different results

Example patterns can be found in the tabular and text explainer tests.

Sources: [lime/tests/test_lime_tabular.py:155-540](), [lime/tests/test_lime_text.py:41-93]()

## Best Practices

1. **Isolation**: Each test should run independently of others
2. **Determinism**: Use fixed random states for reproducible results
3. **Completeness**: Test both normal operation and edge cases
4. **Assertions**: Use specific assertions rather than generic ones
5. **Readability**: Write clear test names that describe what is being tested

## Known Testing Limitations

1. Some tests may run slowly due to model training
2. Image segmentation tests may require significant memory

Sources: [lime/tests/test_lime_tabular.py](), [lime/tests/test_scikit_image.py]()

## Test Coverage

While LIME doesn't currently have formal coverage metrics in the CI pipeline, the test suite aims to cover:

1. All explainer types (Tabular, Text, Image)
2. All discretizer implementations
3. Various data types and model configurations
4. Key utility functions

To maintain code quality when contributing to LIME, ensure that new features include appropriate tests and existing test cases pass.

---

# Page: Documentation

# Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [citation.bib](citation.bib)
- [doc/conf.py](doc/conf.py)
- [doc/index.rst](doc/index.rst)
- [doc/lime.rst](doc/lime.rst)

</details>



This page serves as a comprehensive guide for building and contributing to the LIME project's documentation system. It covers the documentation framework, build process, organization, and contribution workflow. For information about setting up a development environment, see [Development Environment](#7.1).

## 1. Documentation Overview

LIME uses a multi-tiered documentation approach that combines API reference documentation, tutorials, and usage examples. The documentation system consists of:

1. **API Reference Documentation**: Generated from code docstrings using Sphinx
2. **Tutorials**: Jupyter notebooks providing step-by-step guides
3. **README**: High-level overview and quick-start information

```mermaid
graph TD
    subgraph "Documentation Sources"
        A["Source Code<br>Docstrings"] --> B["Sphinx<br>API Docs"]
        C["RST Files"] --> B
        D["Jupyter<br>Notebooks"] --> E["Tutorial<br>Docs"]
        F["README.md"] --> G["Project<br>Overview"]
    end
    
    subgraph "Documentation Tools"
        H["Sphinx"] --> B
        I["nbconvert"] --> E
        J["GitHub<br>Markdown"] --> G
    end
    
    subgraph "Documentation Outputs"
        B --> K["HTML Docs"]
        B --> L["PDF Docs"]
        E --> M["HTML<br>Tutorials"]
        G --> N["GitHub<br>Landing Page"]
    end
```

Sources: [doc/conf.py:1-315](), [doc/lime.rst:1-87](), [doc/index.rst:1-26](), [README.md:1-102]()

## 2. Sphinx Documentation System

LIME uses Sphinx to generate its API reference documentation. Sphinx is a Python documentation generator that converts reStructuredText (RST) files and code docstrings into HTML and other formats.

### 2.1 Documentation Structure

The main documentation files are located in the `doc` directory:

- `conf.py`: Sphinx configuration file
- `index.rst`: Main documentation page
- `lime.rst`: Module-specific documentation 

```mermaid
flowchart LR
    subgraph "Documentation Files"
        A["conf.py"] -->|"Configuration"| D["sphinx-build"]
        B["index.rst"] -->|"Main Index"| D
        C["lime.rst"] -->|"Module Docs"| D
    end
    
    subgraph "Source Files"
        E["lime/*.py"] -->|"Docstrings"| D
    end
    
    D -->|"Generate"| F["HTML Documentation"]
    D -->|"Generate"| G["PDF Documentation"]
    
    F -->|"Published to"| H["ReadTheDocs"]
```

Sources: [doc/conf.py:1-315](), [doc/lime.rst:1-87](), [doc/index.rst:1-26]()

### 2.2 Sphinx Configuration

The Sphinx configuration is defined in `conf.py`. Key configuration elements include:

- **Extensions**: `autodoc`, `mathjax`, and `napoleon` for enhanced documentation capabilities
- **Theme**: Standard Sphinx theme
- **Output format**: HTML (primary) and LaTeX (for PDF generation)
- **Module imports**: Required LIME modules are imported for documentation

Sources: [doc/conf.py:57-61](), [doc/conf.py:140-140](), [doc/conf.py:41-47]()

## 3. Building Documentation

This section explains how to build the LIME documentation locally.

### 3.1 Requirements

To build the documentation, you need to have Sphinx and its extensions installed:

```
pip install sphinx sphinx-rtd-theme
```

### 3.2 Build Process

The documentation build process involves these steps:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Sphinx as "Sphinx"
    participant Docs as "Documentation"
    
    Dev->>Sphinx: Run sphinx-build command
    Sphinx->>Sphinx: Parse conf.py configuration
    Sphinx->>Sphinx: Extract docstrings from source code
    Sphinx->>Sphinx: Process RST files
    Sphinx->>Docs: Generate HTML documentation
    
    Note over Dev,Docs: Build command: cd doc && make html
```

To build the documentation:

1. Navigate to the `doc` directory
2. Run the Sphinx build command:
   ```
   make html
   ```
3. View the generated documentation in `doc/_build/html/index.html`

Sources: [doc/conf.py:1-315]()

## 4. Documentation Organization

LIME's documentation is organized hierarchically, with different components targeting different audiences and use cases.

### 4.1 API Reference Structure

The API reference documentation is structured according to the LIME package hierarchy:

```mermaid
graph TD
    A["lime package"] --> B["lime.lime_base"]
    A --> C["lime.lime_tabular"]
    A --> D["lime.lime_text"]
    A --> E["lime.lime_image"]
    A --> F["lime.explanation"]
    A --> G["lime.discretize"]
    A --> H["lime.submodular_pick"]
    A --> I["lime.exceptions"]
```

Each module is documented in `lime.rst` using the `automodule` directive, which automatically extracts and formats docstrings from the Python source files.

Sources: [doc/lime.rst:1-87]()

### 4.2 Tutorial Organization

Tutorials are organized by data type and use case, covering:

1. **Tabular data** tutorials
2. **Text classification** tutorials
3. **Image classification** tutorials
4. **Regression** tutorials
5. **Framework integration** tutorials (Keras, PyTorch, H2O)

Sources: [README.md:54-84]()

## 5. Writing Documentation

This section provides guidelines for writing effective documentation for LIME.

### 5.1 Python Docstrings

LIME uses Google-style docstrings, which are supported by the Sphinx Napoleon extension. Example format:

```python
def function_name(param1, param2):
    """Short description of function.
    
    More detailed description of function.
    
    Args:
        param1: Description of param1
        param2: Description of param2
        
    Returns:
        Description of return value
        
    Examples:
        >>> function_name(1, 2)
        3
    """
    return param1 + param2
```

### 5.2 RST Files

RST (reStructuredText) files are used for organizing the documentation structure. They use directives like `.. automodule::` to include module documentation automatically.

Example from `lime.rst`:

```rst
lime\.lime_base module
-----------------------

.. automodule:: lime.lime_base
    :members:
    :undoc-members:
    :show-inheritance:
```

Sources: [doc/lime.rst:38-44]()

## 6. Contributing to Documentation

This section outlines the process for contributing to LIME's documentation.

### 6.1 Contribution Workflow

```mermaid
flowchart TD
    A["Identify Documentation Need"] --> B["Fork Repository"]
    B --> C["Create Feature Branch"]
    C --> D["Update Documentation"]
    D --> E["Build Docs Locally"]
    E --> F["Submit Pull Request"]
    F --> G["Address Feedback"]
    G --> H["Documentation Merged"]
```

Sources: [CONTRIBUTING.md:1-18]()

### 6.2 Documentation Guidelines

When contributing to LIME's documentation, follow these guidelines:

1. **Code style**: Ensure your code passes flake8 validation
2. **Interface stability**: Avoid changing external interfaces unless absolutely necessary
3. **Use case clarity**: When adding new features, clearly explain the use case and rationale
4. **Test thoroughly**: Test your documentation changes by building the docs locally before submitting

Sources: [CONTRIBUTING.md:1-7]()

## 7. Documentation Publishing

The API documentation is published to Read the Docs. When changes are merged to the main branch, the documentation is automatically rebuilt and deployed.

The public API documentation is available at: https://lime-ml.readthedocs.io/

In addition, tutorial notebooks are published on the GitHub repository and can be accessed through Binder for interactive execution.

Sources: [README.md:3-4](), [README.md:85-85]()

## 8. Additional Resources

- **Contributing Guidelines**: See the [CONTRIBUTING.md]() file for general contribution guidelines
- **Citation Information**: If you use LIME in your research, please cite the original paper using the information in [citation.bib]()
- **Testing Documentation**: For information on testing LIME, see the [Testing](#7.2) wiki page

Sources: [CONTRIBUTING.md:1-18](), [citation.bib:1-11]()