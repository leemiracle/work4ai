<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnlp/pyvene · page 5 Tutorials and Examples · fetched 2026-11-28 -->

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/basic_tutorials/Add_Activations_to_Streams.ipynb](tutorials/basic_tutorials/Add_Activations_to_Streams.ipynb)
- [tutorials/basic_tutorials/Basic_Intervention.ipynb](tutorials/basic_tutorials/Basic_Intervention.ipynb)
- [tutorials/basic_tutorials/Nested_Intervention.ipynb](tutorials/basic_tutorials/Nested_Intervention.ipynb)
- [tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb](tutorials/basic_tutorials/Subspace_Partition_with_Intervention.ipynb)

</details>



## Overview

This page provides an overview of tutorials and examples demonstrating how to use PyVene for model interventions. These examples showcase various features of the PyVene library, from basic interventions to advanced techniques like Directional Activation Subspaces (DAS) and intervention training.

PyVene tutorials are designed to progress from basic concepts to more complex applications. If you're looking for API documentation, see [API Reference](#6).

Sources: [README.md:12-28]()

## Available Tutorials

PyVene provides a range of tutorials covering different intervention techniques and use cases:

| Category | Tutorials | Description |
|----------|-----------|-------------|
| Basic Interventions | Basic Intervention | Examples of simple interventions on model activations |
| Subspace Interventions | Subspace Partition | Manipulating activations in specific subspaces |
| DAS (Directional Activation Subspace) | IOI with DAS, Boundless DAS | Finding and manipulating causal variables with DAS |
| Intervention Training | Intervention Training | Training intervention parameters to achieve specific behaviors |
| Model Analysis | Sparse Autoencoder, Voting Mechanism, Probing Gender | Using interventions for model analysis and interpretation |

### Tutorial Structure

```mermaid
flowchart TD
    A["Getting Started"] --> B["Basic Interventions"]
    B --> C["Subspace Interventions"]
    C --> D["DAS Interventions"]
    D --> E["Intervention Training"]
    B --> F["Model Analysis"]
    
    subgraph "Basic Concepts"
        A
        B
    end
    
    subgraph "Advanced Techniques"
        C
        D
        E
    end
    
    subgraph "Applications"
        F
    end
```

Sources: [tutorials/basic_tutorials/Intervention_Training.ipynb:27-33]()

## Basic Intervention Examples

Basic interventions demonstrate how to perform simple manipulations of model activations, such as:

1. **Value Swapping**: Replacing activations from one input with activations from another
2. **Addition/Subtraction**: Modifying activations by adding or subtracting values
3. **Collecting Activations**: Extracting internal activations for analysis

These tutorials introduce the fundamental concepts of PyVene's intervention framework and show how to use the `IntervenableModel` class to wrap a PyTorch model and perform interventions.

### Example Intervention Flow

```mermaid
sequenceDiagram
    participant User
    participant PyVene
    participant Model
    
    User->>PyVene: Create IntervenableModel with base model
    User->>PyVene: Configure intervention points
    User->>PyVene: Prepare base and source inputs
    PyVene->>Model: Process base input
    PyVene->>Model: Process source input
    PyVene->>PyVene: Apply intervention at specified points
    PyVene->>User: Return intervened output
```

### Basic Intervention Utilities

PyVene provides several utility functions for working with interventions, including:

- `embed_to_distrib`: Convert embeddings to token distributions
- `top_vals`: Display top token probabilities
- `format_token`: Format tokens for display

Example usage:

```python
# Display top token probabilities
top_vals(tokenizer, result_distribution, n=5)

# Convert embedding to token distribution
token_distribution = embed_to_distrib(model, activation)
```

Sources: [pyvene/models/basic_utils.py:44-54](), [pyvene/models/basic_utils.py:119-129]()

## Subspace Intervention Examples

Subspace interventions allow for more targeted manipulations by operating on specific subspaces of the activation space. These tutorials demonstrate:

1. How to define subspaces in activation vectors
2. How to apply interventions to specific subspaces
3. How to analyze the effect of subspace interventions

### Subspace Configuration

```mermaid
graph TD
    A["Activation Vector"] --> B["Define Subspaces"]
    B --> C["Subspace 1 (e.g., semantic)"]
    B --> D["Subspace 2 (e.g., syntactic)"]
    B --> E["Subspace 3 (e.g., factual)"]
    
    C --> F["Apply Intervention"]
    D --> F
    E --> F
    
    F --> G["Analyze Results"]
```

Sources: [tutorials/basic_tutorials/Intervention_Training.ipynb:872-876]()

## DAS (Directional Activation Subspace) Examples

DAS is an advanced technique that identifies meaningful directions in the activation space. These tutorials show:

1. How to find directional subspaces that correspond to specific features
2. How to intervene along these directions
3. How to use DAS for causal analysis

### DAS Intervention Process

```mermaid
graph LR
    A["Find Causal Direction"] --> B["Configure Low-Rank DAS"]
    B --> C["Apply Intervention"]
    C --> D["Measure Effect"]
    D --> E["Refine Direction"]
    E --> C
```

Sources: [tutorials/basic_tutorials/Intervention_Training.ipynb:872-876]()

## Intervention Training Examples

The intervention training tutorials demonstrate how to train intervention parameters to achieve specific behaviors. This is a powerful technique for discovering causal mechanisms in models.

### Training Configuration Example

```python
# Create intervention config
config = single_d_low_rank_das_position_config(
    type(model), "block_output", layer_number, LowRankRotatedSpaceIntervention
)

# Initialize intervenable model
intervenable = IntervenableModel(config, model)

# Train the intervention
intervenable.train_alignment(
    train_dataloader=train_dataloader,
    compute_loss=compute_loss,
    compute_metrics=compute_metrics,
    inputs_collator=inputs_collator,
)
```

### Intervention Training Process

```mermaid
flowchart TD
    A["Define intervention config"] --> B["Create IntervenableModel"]
    B --> C["Prepare training data"]
    C --> D["Define loss function"]
    D --> E["Define metrics"]
    E --> F["Train intervention"]
    F --> G["Evaluate results"]
    
    subgraph "IntervenableModel Setup"
        A
        B
    end
    
    subgraph "Training Configuration"
        C
        D
        E
    end
    
    subgraph "Training Loop"
        F
        G
    end
```

The intervention training example demonstrates how to train a 1-dimensional DAS direction that can control a model's output. In this case, the tutorial shows training an intervention that can change a boolean output variable.

Sources: [tutorials/basic_tutorials/Intervention_Training.ipynb:985-1011](), [tutorials/basic_tutorials/Intervention_Training.ipynb:1028-1065](), [tutorials/basic_tutorials/Intervention_Training.ipynb:1089-1095]()

## Detailed Example: Boolean Logic Program Intervention

The following example from the tutorials demonstrates how to train an intervention to manipulate a model trained on boolean logic problems.

### Problem Description

```mermaid
graph TD
    A["Input Program (Boolean Logic)"] --> B["Model Processing"]
    B --> C["Output (True/False)"]
    
    D["Intervention Training"] --> E["Learn DAS Direction"]
    E --> F["Apply Intervention at Layer 11"]
    F --> B
    
    G["Training Data"] --> D
    G --> H["Base Inputs"]
    G --> I["Source Inputs (alter output)"]
    H --> B
    I --> F
```

In this example, a GPT-2 model is fine-tuned to solve boolean logic problems like AND, OR operations. The intervention is trained to identify a single dimension in the activation space that can control the output (True/False) of the model.

### Training Results

The tutorial demonstrates that by learning a 1-dimensional subspace intervention at a specific layer, the model's output can be controlled with over 97% accuracy, showing the effectiveness of targeted interventions.

Sources: [tutorials/basic_tutorials/Intervention_Training.ipynb:888-911](), [tutorials/basic_tutorials/Intervention_Training.ipynb:1142-1144]()

## Code and Component Relations

The following diagram illustrates how the tutorials relate to the core components of PyVene:

```mermaid
graph TD
    subgraph "Tutorials"
        T1["Basic Intervention"]
        T2["Subspace Partition"]
        T3["Intervention Training"]
        T4["IOI with DAS"]
        T5["Boundless DAS"]
        T6["Sparse Autoencoder"]
    end
    
    subgraph "Core Components"
        C1["IntervenableModel"]
        C2["IntervenableConfig"]
        C3["RepresentationConfig"]
        C4["Intervention Types"]
    end
    
    subgraph "Utility Functions"
        U1["embed_to_distrib"]
        U2["top_vals"]
        U3["format_token"]
        U4["compute_loss"]
        U5["compute_metrics"]
    end
    
    T1 --> C1
    T1 --> C2
    T1 --> C4
    T1 --> U1
    T1 --> U2
    
    T2 --> C1
    T2 --> C3
    
    T3 --> C1
    T3 --> C2
    T3 --> C3
    T3 --> C4
    T3 --> U4
    T3 --> U5
    
    T4 --> C1
    T4 --> C4
    
    T5 --> C1
    T5 --> C4
    
    T6 --> C1
```

Sources: [tutorials/basic_tutorials/Intervention_Training.ipynb:814-829](), [pyvene/models/basic_utils.py:44-54](), [pyvene/models/basic_utils.py:119-129]()

## Summary

The tutorials and examples in PyVene provide a comprehensive guide to understanding and using the library for model interventions. From basic concepts to advanced techniques, these tutorials demonstrate the power and flexibility of PyVene for model analysis, interpretation, and improvement.

The examples are designed to be practical and hands-on, showing real-world applications of intervention techniques. By following these tutorials, users can learn how to:

1. Perform basic interventions on model activations
2. Define and manipulate specific subspaces
3. Find and intervene along directional subspaces (DAS)
4. Train interventions to achieve specific behaviors
5. Use interventions for model analysis and interpretation

Sources: [README.md:12-28](), [tutorials/basic_tutorials/Intervention_Training.ipynb:27-33]()

---

