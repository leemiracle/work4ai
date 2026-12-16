<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/knowledge-neurons · page 4 System Architecture · fetched 2026-11-18 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [knowledge_neurons/__init__.py](knowledge_neurons/__init__.py)
- [knowledge_neurons/data.py](knowledge_neurons/data.py)
- [knowledge_neurons/knowledge_neurons.py](knowledge_neurons/knowledge_neurons.py)
- [knowledge_neurons/patch.py](knowledge_neurons/patch.py)

</details>



This page provides a detailed architectural overview of the knowledge-neurons system, explaining the core components, their interactions, and the technical design decisions behind the system.

For information about specific knowledge-related concepts, see [Core Concepts](#2), and for evaluation methodologies, see [Evaluation Framework](#3).

## 1. System Overview

The knowledge-neurons system is designed to identify and manipulate factual knowledge stored in the hidden neurons of transformer-based language models. The architecture enables four primary operations:

1. **Identification**: Locating specific neurons responsible for encoding particular facts
2. **Suppression**: Temporarily zeroing neuron activations to inhibit specific knowledge
3. **Enhancement**: Temporarily amplifying neuron activations to emphasize specific knowledge
4. **Modification**: Permanently changing weights to erase or edit model knowledge

```mermaid
flowchart TD
    subgraph "Knowledge Neurons System"
        KN["KnowledgeNeurons Class"] --> IDENT["Neuron Identification"]
        KN --> MANIP["Knowledge Manipulation"]
        
        IDENT --> IG["Integrated Gradients"]
        IDENT --> CN["Coarse Neurons"]
        IDENT --> RN["Refined Neurons"]
        
        MANIP --> ACT["Activation Modification"]
        MANIP --> WGT["Weight Modification"]
        
        ACT --> SUPP["suppress_knowledge()"]
        ACT --> ENH["enhance_knowledge()"]
        WGT --> ERAS["erase_knowledge()"]
        WGT --> EDIT["edit_knowledge()"]
    end
    
    MODELS["Transformer Models"] --> KN
    PATCH["Patching System"] --> ACT
    PATCH --> WGT
```

Sources: [knowledge_neurons/knowledge_neurons.py:20-833](), [knowledge_neurons/patch.py:98-137]()

## 2. Core Components

### 2.1 KnowledgeNeurons Class

The `KnowledgeNeurons` class is the central component of the system, providing methods for identifying and manipulating knowledge neurons. It's initialized with a model, tokenizer, and model type.

```mermaid
classDiagram
    class KnowledgeNeurons {
        +model: nn.Module
        +tokenizer: PreTrainedTokenizerBase
        +model_type: str
        +device: str
        +get_scores()
        +get_coarse_neurons()
        +get_refined_neurons()
        +suppress_knowledge()
        +enhance_knowledge()
        +edit_knowledge()
        +erase_knowledge()
        -_get_input_ff_layer()
        -_get_output_ff_layer()
        -_prepare_inputs()
        -_generate()
    }
```

Sources: [knowledge_neurons/knowledge_neurons.py:20-35]()

### 2.2 Model Support System

The system supports multiple transformer model architectures through a flexible initialization system. Model-specific parameters (like attribute paths) are set during initialization.

```mermaid
flowchart TD
    subgraph "Model Initialization"
        INIT["initialize_model_and_tokenizer()"]
        MT["model_type()"]
        
        INIT --> BERT["BertLMHeadModel"]
        INIT --> GPT2["GPT2LMHeadModel"]
        INIT --> GPTNEO["GPTNeoForCausalLM"]
        
        MT --> TYPE["Determine model_type"]
    end
    
    subgraph "KnowledgeNeurons Model Adaptation"
        KN_INIT["KnowledgeNeurons.__init__()"]
        KN_INIT --> ATTRS["Set model-specific attributes"]
        ATTRS --> BERT_ATTRS["transformer_layers_attr = bert.encoder.layer\ninput_ff_attr = intermediate\n..."]
        ATTRS --> GPT_ATTRS["transformer_layers_attr = transformer.h\ninput_ff_attr = mlp.c_fc\n..."]
    end
    
    INIT --> KN_INIT
    MT --> KN_INIT
```

Sources: [knowledge_neurons/__init__.py:1-47](), [knowledge_neurons/knowledge_neurons.py:21-50]()

### 2.3 Patching System

The patching system allows for dynamic modification of model behavior by replacing or modifying feed-forward layers to manipulate activations or weights.

```mermaid
classDiagram
    class Patch {
        +ff: nn.Module
        +acts: torch.Tensor
        +mask_idx: int
        +target_positions: List
        +mode: str
        +forward(x)
    }
    
    class PatchUtils {
        +patch_ff_layer()
        +unpatch_ff_layer()
        +unpatch_ff_layers()
        +get_ff_layer()
        +get_attributes()
        +register_hook()
    }
    
    Patch --> "Original FF Layer" : contains
    PatchUtils --> Patch : creates
```

Sources: [knowledge_neurons/patch.py:98-137](), [knowledge_neurons/patch.py:140-254]()

## 3. Neuron Identification Pipeline

The system uses a two-stage process to identify knowledge neurons: first identifying "coarse" neurons for individual prompts, then finding "refined" neurons shared across multiple prompts expressing the same fact.

### 3.1 Integrated Gradients Implementation

The core method for attribution is Integrated Gradients, which measures neuron importance by gradually scaling activations from zero to their original values.

```mermaid
sequenceDiagram
    participant M as Model
    participant IG as Integrated Gradients
    participant Act as Activations
    
    Note over IG: Steps = 20, Batch size = 10
    
    M->>Act: Get baseline activations
    loop For each batch
        IG->>Act: Scale activations (0 to 1)
        IG->>M: Patch model with scaled activations
        M->>IG: Forward pass to get outputs
        IG->>IG: Calculate gradients w.r.t. inputs
        IG->>M: Unpatch model
    end
    IG->>IG: Sum gradients across steps
    IG->>IG: Multiply by baseline activations / steps
```

Sources: [knowledge_neurons/knowledge_neurons.py:407-568](), [knowledge_neurons/knowledge_neurons.py:147-163]()

### 3.2 Coarse and Refined Neuron Identification

```mermaid
flowchart TD
    subgraph "Neuron Identification"
        GET_SCORES["get_scores()"]
        GET_COARSE["get_coarse_neurons()"]
        GET_REFINED["get_refined_neurons()"]
        
        GET_SCORES --> GET_LAYER["get_scores_for_layer()"]
        GET_LAYER --> IG["Integrated Gradients"]
        
        GET_COARSE --> GET_SCORES
        GET_COARSE --> THRESH["Apply Threshold"]
        
        GET_REFINED --> MULT_PROMPTS["Process Multiple Prompts"]
        MULT_PROMPTS --> GET_COARSE
        MULT_PROMPTS --> COUNT["Count Neuron Frequency"]
        COUNT --> P_FILTER["Filter by Sharing Percentage p"]
    end
```

Sources: [knowledge_neurons/knowledge_neurons.py:203-405]()

## 4. Knowledge Manipulation Mechanisms

The system implements four methods for manipulating knowledge neurons, split into activation-based (temporary) and weight-based (permanent) approaches.

### 4.1 Activation-Based Methods

```mermaid
flowchart LR
    subgraph "Activation Modification"
        MODIFY["modify_activations()"]
        SUPP["suppress_knowledge()"]
        ENH["enhance_knowledge()"]
        
        SUPP --> MODIFY
        ENH --> MODIFY
        
        MODIFY --> PATCH["patch_ff_layer()"]
        PATCH --> MOD_TYPE{"mode?"}
        
        MOD_TYPE -->|"suppress"| ZERO["Set activations to 0"]
        MOD_TYPE -->|"enhance"| MULT["Multiply activations by 2"]
        
        ZERO --> UNPATCH["unpatch_ff_layers()"]
        MULT --> UNPATCH
    end
```

Sources: [knowledge_neurons/knowledge_neurons.py:570-681](), [knowledge_neurons/patch.py:140-208]()

### 4.2 Weight-Based Methods

```mermaid
flowchart LR
    subgraph "Weight Modification"
        MODIFY_W["modify_weights()"]
        ERASE["erase_knowledge()"]
        EDIT["edit_knowledge()"]
        
        ERASE --> MODIFY_W
        EDIT --> MODIFY_W
        
        MODIFY_W --> MOD_W_TYPE{"mode?"}
        
        MOD_W_TYPE -->|"erase"| ZERO_W["Set weights to 0/unk"]
        MOD_W_TYPE -->|"edit"| CHANGE["Subtract original embedding\nAdd target embedding"]
    end
```

Sources: [knowledge_neurons/knowledge_neurons.py:683-831]()

## 5. System Interaction Flow

This diagram illustrates the complete workflow of the system, from initialization to knowledge manipulation:

```mermaid
sequenceDiagram
    autonumber
    participant C as Client Code
    participant KN as KnowledgeNeurons
    participant M as Model
    participant P as Patching System
    
    C->>KN: initialize(model, tokenizer, model_type)
    C->>KN: get_refined_neurons(prompts, ground_truth)
    
    KN->>KN: For each prompt, get_coarse_neurons()
    loop For each prompt
        KN->>KN: get_scores()
        loop For each layer
            KN->>KN: get_scores_for_layer()
            KN->>M: Get baseline activations
            KN->>KN: Apply integrated gradients
        end
        KN->>KN: Apply threshold to scores
    end
    KN->>KN: Find neurons shared across prompts
    KN->>C: Return refined neurons
    
    C->>KN: suppress_knowledge(prompt, ground_truth, neurons)
    KN->>KN: Get baseline performance
    KN->>P: patch_ff_layer(mode="suppress", neurons=neurons)
    KN->>M: Forward pass with patched model
    KN->>KN: Compare with baseline performance
    KN->>P: unpatch_ff_layers()
    KN->>C: Return results
    
    C->>KN: enhance_knowledge(prompt, ground_truth, neurons)
    KN->>KN: Get baseline performance
    KN->>P: patch_ff_layer(mode="enhance", neurons=neurons)
    KN->>M: Forward pass with patched model
    KN->>KN: Compare with baseline performance
    KN->>P: unpatch_ff_layers()
    KN->>C: Return results
    
    C->>KN: edit_knowledge(prompt, target, neurons)
    KN->>KN: Get baseline performance
    KN->>KN: modify_weights(mode="edit")
    KN->>M: Forward pass with modified weights
    KN->>KN: Compare with baseline performance
    KN->>C: Return results
```

Sources: [knowledge_neurons/knowledge_neurons.py:245-405](), [knowledge_neurons/knowledge_neurons.py:570-831]()

## 6. Technical Implementation Details

### 6.1 Model-Specific Attribute Paths

The system handles different model architectures by setting architecture-specific attribute paths during initialization:

| Model Type | Transformer Layers Attribute | Input FF Attribute | Output FF Attribute |
|------------|------------------------------|-------------------|---------------------|
| BERT       | `bert.encoder.layer`         | `intermediate`    | `output.dense.weight` |
| GPT-2/Neo  | `transformer.h`              | `mlp.c_fc`        | `mlp.c_proj.weight`   |

Sources: [knowledge_neurons/knowledge_neurons.py:38-50]()

### 6.2 Patching Implementation

The patching system works by:

1. Locating the target feed-forward layer using attribute paths
2. Creating a `Patch` class that wraps the original layer
3. Setting the patched layer in place of the original
4. Applying the desired modification during the forward pass
5. Restoring the original layer when done

The flexible, attribute-based approach allows the system to work across different model architectures without hard-coding specific model structures.

Sources: [knowledge_neurons/patch.py:140-254]()

### 6.3 Neuron Scoring and Thresholding

The system offers three methods for thresholding neuron attribution scores:

1. **Fixed threshold**: Select neurons with scores above a specific value
2. **Adaptive threshold**: Use a percentage of the maximum score (e.g., 0.3 * max_score)
3. **Percentile-based**: Select neurons with scores in a specific percentile (e.g., top 5%)

Sources: [knowledge_neurons/knowledge_neurons.py:245-301]()

## 7. Architectural Design Decisions

### 7.1 Separation of Identification and Manipulation

The system cleanly separates the identification of knowledge neurons from their manipulation, allowing for reuse of identified neurons across different manipulation methods.

### 7.2 Non-Invasive Patching

The patching system is designed to be non-invasive, allowing for temporary modifications during inference without permanently altering model parameters (except when explicitly using the weight-based manipulation methods).

### 7.3 Model-Agnostic Design

The architecture uses a flexible attribute-based approach to handle different model architectures, making it extendable to various transformer-based language models.

### 7.4 Batch Processing for Efficiency

The integrated gradients implementation uses batch processing (with configurable batch sizes) to efficiently compute attribution scores, making the system more performant.

Sources: [knowledge_neurons/knowledge_neurons.py:407-543]()

---

