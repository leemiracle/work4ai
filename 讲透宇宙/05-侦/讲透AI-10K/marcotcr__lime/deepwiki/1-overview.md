<!-- source: DeepWiki mcp.deepwiki.com · repo marcotcr/lime · page 1 Overview · fetched 2026-11-19 -->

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

