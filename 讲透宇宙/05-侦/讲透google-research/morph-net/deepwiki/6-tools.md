<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/morph-net · page 6 Tools · fetched 2026-11-24 -->

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [morph_net/BUILD](morph_net/BUILD)
- [morph_net/tools/BUILD](morph_net/tools/BUILD)

</details>



This document provides an overview of the tools that MorphNet offers for extracting learned network structures and reconfiguring models. These tools serve as the bridge between the structure learning phase and the model retraining phase in the MorphNet workflow.

For information about the regularization framework that drives structure learning, see [Network Regularizers](#4). For details on how these tools fit into the overall workflow, see [Structure Learning Workflow](#2.2).

## Overview of MorphNet Tools

MorphNet includes two primary tools to support its network morphing capabilities:

1. **Structure Exporter** - Extracts and saves the learned network structure
2. **Configurable Ops** - Provides operations that can be dynamically configured based on the exported structure

```mermaid
flowchart LR
    subgraph "Structure Learning"
        regModel["Regularized Model"]
        regManager["OpRegularizerManager"]
    end
    
    subgraph "MorphNet Tools"
        exporter["Structure Exporter"]
        confOps["Configurable Ops"]
    end
    
    subgraph "Model Retraining"
        newModel["Optimized Model"]
        training["Training Process"]
    end
    
    regModel --> regManager
    regManager --> exporter
    exporter --> confOps
    confOps --> newModel
    newModel --> training
```

Sources: [morph_net/tools/BUILD:12-20](), [morph_net/tools/BUILD:37-49]()

## Structure Exporter

The Structure Exporter is responsible for extracting the learned network structure from a regularized model. It analyzes the regularization state of each operation to determine which filters/neurons should be kept or pruned.

### Structure Exporter Architecture

```mermaid
classDiagram
    class StructureExporter {
        -op_regularizer_manager
        +tensors
        +populate_tensor_values()
        +get_alive_counts()
        +save_alive_counts()
    }
    
    class OpRegularizerManager {
        -op_regularizer_dict
        +get_regularizer(op)
    }
    
    StructureExporter --> OpRegularizerManager : uses
```

The Structure Exporter works with the `OpRegularizerManager` to access information about operations in the network and determine their regularization status. It provides methods to calculate "alive counts" (elements that should be preserved) and export this information to a structured format.

Sources: [morph_net/tools/BUILD:12-20]()

### Structure Exporting Process

```mermaid
flowchart TD
    A["Initialize StructureExporter with OpRegularizerManager"] --> B["Populate Tensor Values"]
    B --> C["Calculate Alive Counts Based on Threshold"]
    C --> D["Export Structure to JSON File"]
    
    E["OpRegularizerManager"] --> A
    F["TensorFlow Session"] --> B
    G["Threshold Value"] --> C
```

The typical workflow for using the Structure Exporter:

1. Create an instance with an `OpRegularizerManager`
2. Populate tensor values by evaluating the regularized network
3. Calculate alive counts using a threshold to determine which elements are kept
4. Export the structure to a JSON file for later use

Sources: [morph_net/tools/BUILD:22-35]()

## Configurable Ops

Configurable Ops are TensorFlow operations that can be dynamically configured based on the structure exported by the Structure Exporter. They allow creating new models with the optimized structure learned during regularization.

### Configurable Ops Architecture

```mermaid
graph LR
    subgraph "Input"
        struct["Structure Information (JSON)"]
        model["TensorFlow Model Definition"]
    end
    
    subgraph "Configurable Ops"
        conv["Configurable Conv2D"]
        fc["Configurable FC Layer"]
        custom["Other Configurable Ops"]
    end
    
    subgraph "Output"
        newModel["Reconfigured Model"]
    end
    
    struct --> conv
    struct --> fc
    struct --> custom
    
    model --> conv
    model --> fc
    model --> custom
    
    conv --> newModel
    fc --> newModel
    custom --> newModel
```

Configurable Ops serve as drop-in replacements for standard TensorFlow operations, reading the structure information to determine how many filters/neurons should be used in each layer.

Sources: [morph_net/tools/BUILD:37-49]()

### Framework Integration

```mermaid
graph LR
    subgraph "Structure Information"
        json["Structure JSON"]
    end
    
    subgraph "TensorFlow Framework"
        slim["TF-Slim Layers"]
        keras["Keras Layers"]
        tf["TensorFlow Core"]
    end
    
    subgraph "MorphNet Tools"
        confOps["Configurable Ops"]
    end
    
    json --> confOps
    confOps --> slim
    confOps --> keras
    confOps --> tf
```

Configurable Ops integrate with TensorFlow frameworks like TF-Slim and Keras, providing configurability while maintaining compatibility with the original frameworks.

Sources: [morph_net/tools/BUILD:37-49](), [morph_net/tools/BUILD:51-70]()

## Tools in the MorphNet Workflow

The Structure Exporter and Configurable Ops play essential roles in the overall MorphNet workflow:

```mermaid
flowchart TD
    A["Original Network"] --> B["Apply MorphNet Regularization"]
    B --> C["Train with Regularization<br>(Structure Learning Phase)"]
    C --> D["Export Learned Structure<br>(Structure Exporter)"]
    D --> E["Build New Network<br>(Configurable Ops)"]
    E --> F["Train New Network from Scratch<br>(Retraining Phase)"]
    F --> G["Optimized Network"]
    
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
```

1. **Structure Learning Phase**:
   - Train the original network with MorphNet regularization
   - Use the Structure Exporter to extract the learned structure

2. **Model Retraining Phase**:
   - Use Configurable Ops to build a new network with the optimized structure
   - Train the new network from scratch to achieve optimal performance

This two-phase approach enables MorphNet to learn efficient network structures during training and apply them to create optimized models that meet specific resource constraints.

Sources: [morph_net/tools/BUILD:12-20](), [morph_net/tools/BUILD:37-49]()

## Summary

The tools provided by MorphNet (Structure Exporter and Configurable Ops) enable the practical application of neural network structure learning. They form a bridge between the regularization framework that drives structure learning and the actual creation of optimized models with improved efficiency.

These tools make it possible to:
- Extract learned structures from regularized models
- Apply these structures to create new, optimized models
- Integrate MorphNet's structure learning capabilities with existing TensorFlow frameworks

For more details on how to use these tools in practice, see the examples in [TF-Slim Example](#9.1) and [Keras Example](#9.2).

---

