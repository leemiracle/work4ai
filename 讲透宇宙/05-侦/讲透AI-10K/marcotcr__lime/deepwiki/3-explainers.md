<!-- source: DeepWiki mcp.deepwiki.com · repo marcotcr/lime · page 3 Explainers · fetched 2026-11-19 -->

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

