# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

The knowledge-neurons repository is an open-source implementation of the techniques described in the 2021 paper "Knowledge Neurons in Pretrained Transformers" by Dai et al. It provides tools for identifying, analyzing, and manipulating individual neurons in transformer models that encode specific factual knowledge. The repository extends the original techniques to work with both masked language models (MLMs) like BERT and autoregressive models like GPT-2 and GPT-Neo.

This page provides a high-level overview of the repository's purpose, architecture, and capabilities. For detailed information about specific components, please refer to the following pages:
- For detailed explanations of knowledge neuron concepts, see [Core Concepts](#2)
- For information about the evaluation framework, see [Evaluation Framework](#3)
- For system architecture details, see [System Architecture](#4)

Sources: [README.md:1-5](), [README.md:18-19](), [setup.py:11-13]()

## What are Knowledge Neurons?

Knowledge neurons are specific neurons in transformer neural networks that encode factual information. These neurons can be identified and manipulated to control how models access and use their internal knowledge. The knowledge-neurons repository provides methods to:

1. **Identify** knowledge neurons in transformer models
2. **Analyze** how these neurons influence model outputs
3. **Manipulate** these neurons to suppress, enhance, erase, or edit factual knowledge

```mermaid
flowchart LR
    subgraph "Input"
        P["Prompt Text"]
    end

    subgraph "Knowledge-Neurons"
        IG["Integrated Gradients"]
        CN["Coarse Neurons"]
        RN["Refined Neurons"]
        KM["Knowledge Manipulation"]
    end

    subgraph "Output"
        MC["Modified Completions"]
    end

    P --> IG
    IG --> CN
    CN --> RN
    RN --> KM
    KM --> MC
```

Sources: [README.md:3-4](), [README.md:73-81](), [README.md:83-116]()

## Supported Models

The repository leverages the Hugging Face Transformers library and supports multiple model architectures:

| Model Type | Supported Models |
|------------|------------------|
| BERT       | bert-base-uncased, bert-base-multilingual-uncased |
| GPT-2      | gpt2 |
| GPT-Neo    | EleutherAI/gpt-neo-125M, EleutherAI/gpt-neo-1.3B, EleutherAI/gpt-neo-2.7B |

The implementation handles the architectural differences between these models, with BERT using masked token prediction and GPT models using next token prediction.

Sources: [README.md:5-16](), [README.md:119-123]()

## System Architecture

The knowledge-neurons system is built around the core `KnowledgeNeurons` class that provides methods for neuron identification and manipulation. The system integrates with transformer models and provides evaluation tools using the PARAREL dataset.

```mermaid
graph TD
    subgraph "Repository Components"
        KN["KnowledgeNeurons Class"]
        PE["PARAREL Evaluation"]
        VIZ["Visualization Tools"]
        
        subgraph "Core Methods"
            ID["Neuron Identification"]
            MAN["Knowledge Manipulation"]
        end
    end
    
    subgraph "External"
        HF["HuggingFace Transformers"]
        PR["PARAREL Dataset"]
        TR["PyTorch"]
    end
    
    KN --> ID
    KN --> MAN
    PE --> KN
    PE --> PR
    VIZ --> PE
    KN --> HF
    KN --> TR
```

Sources: [README.md:36-124](), [setup.py:18-22]()

## Neuron Identification Process

The repository implements a two-step process for identifying knowledge neurons:

1. **Coarse Neuron Identification**: Uses integrated gradients to find neurons with high attribution scores for a specific prompt and ground truth.
2. **Refined Neuron Selection**: Identifies shared neurons across multiple prompts expressing the same factual relationship.

```mermaid
flowchart LR
    subgraph "Inputs"
        P["Multiple Prompts\nfor Same Fact"]
        GT["Ground Truth"]
    end
    
    subgraph "KnowledgeNeurons.get_refined_neurons"
        IG["Integrated Gradients"]
        ATH["Apply Threshold"]
        SHR["Find Shared Neurons"]
    end
    
    subgraph "Outputs"
        RN["Refined Neurons\n(layer, neuron_idx)"]
    end
    
    P --> IG
    GT --> IG
    IG --> ATH
    ATH --> SHR
    SHR --> RN
```

Sources: [README.md:46-81]()

## Knowledge Manipulation Methods

The repository provides four primary methods for manipulating knowledge neurons:

| Method | Function | Effect | Permanence |
|--------|----------|--------|------------|
| Suppression | `suppress_knowledge()` | Zeros out neuron activations | Temporary |
| Enhancement | `enhance_knowledge()` | Amplifies neuron activations | Temporary |
| Erasure | `erase_knowledge()` | Zeros out or replaces weights | Permanent |
| Editing | `edit_knowledge()` | Replaces weights with target embedding | Permanent |

These methods enable controlled experiments to validate the influence of identified knowledge neurons and potentially edit a model's factual knowledge.

Sources: [README.md:83-116]()

## Evaluation Framework

The repository includes tools for evaluating the effectiveness of knowledge neuron identification and manipulation using the PARAREL dataset, which contains facts expressed in multiple ways. The evaluation process:

1. Identifies knowledge neurons for facts in PARAREL
2. Tests suppression and enhancement effects
3. Compares effects on related vs. unrelated facts
4. Visualizes results similar to the original paper

```mermaid
flowchart TD
    D["PARAREL Dataset"] --> EV["pararel_evaluate.py"]
    EV --> ID["Identify Neurons"]
    ID --> TS["Test Suppression"]
    ID --> TE["Test Enhancement"]
    TS --> RES["Results JSON"]
    TE --> RES
    RES --> PL["plot_pararel_results.py"]
    PL --> VIZ["Visualization"]
```

Sources: [README.md:125-146](), [README.md:137-143]()

## Installation and Usage

The knowledge-neurons repository can be installed directly from GitHub or as a pip package:

```bash
# From GitHub
git clone knowledge-neurons
cd knowledge-neurons

# As pip package
pip install knowledge-neurons
```

Basic usage involves initializing a model and tokenizer, identifying knowledge neurons, and then performing manipulations:

```python
from knowledge_neurons import KnowledgeNeurons, initialize_model_and_tokenizer, model_type

model, tokenizer = initialize_model_and_tokenizer("bert-base-uncased")
kn = KnowledgeNeurons(model, tokenizer, model_type=model_type("bert-base-uncased"))

# Identify neurons
refined_neurons = kn.get_refined_neurons(prompts, ground_truth)

# Manipulate neurons
results, unpatch_fn = kn.suppress_knowledge(prompt, ground_truth, refined_neurons)
```

Sources: [README.md:20-33](), [README.md:36-117]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [knowledge_neurons/knowledge_neurons.py](knowledge_neurons/knowledge_neurons.py)

</details>



This document explains the foundational concepts of knowledge neurons in transformer models. We cover what knowledge neurons are, how they're identified, and how they can be manipulated. For details on the specific identification techniques and processing, see [Knowledge Neuron Identification](#2.1), and for manipulation methods, see [Knowledge Manipulation Methods](#2.2).

## What are Knowledge Neurons?

Knowledge neurons are specific neurons in transformer models that encode factual knowledge. These neurons contain information about facts like "Paris is the capital of France" or "English is the official language of the Solomon Islands." The key insight is that these facts are often localized to a small subset of neurons within the model's feedforward layers.

```mermaid
graph TD
    subgraph "Transformer Model"
        L1["Layer 1"] --> L2["Layer 2"]
        L2 --> L3["Layer 3"]
        L3 --> L4["..."]
        L4 --> Ln["Layer n"]
        
        subgraph "Layer Structure"
            A["Attention"] --> FF["Feedforward Network"]
            
            subgraph "Feedforward Network"
                N1["Neuron 1"]
                N2["Neuron 2"]
                N3["Neuron 3: Paris-France"]
                N4["Neuron 4"]
                N5["Neuron 5: London-UK"]
                N6["..."]
                Nm["Neuron m"]
            end
        end
    end
    
    F1["Fact: Paris is the capital of France"] -.- N3
    F2["Fact: London is the capital of UK"] -.- N5
```

**Diagram Title: Knowledge Neurons in Transformer Models**

Sources: [knowledge_neurons/knowledge_neurons.py:20-51](), [README.md:1-18]()

## Identification Process

Knowledge neurons are identified through a two-step process that uses integrated gradients to measure neuron attribution scores.

1. **Coarse Neurons**: First, for each prompt expressing a fact, neurons with high attribution scores are identified. The attribution score measures how much a neuron's activation affects the model's prediction of the correct answer.

2. **Refined Neurons**: Then, by testing multiple prompts expressing the same fact in different ways (e.g., "Paris is the capital of France" and "The capital of France is Paris"), neurons that consistently have high attribution scores across different phrasings are identified as refined knowledge neurons.

```mermaid
flowchart TD
    subgraph "Input"
        P1["Prompt 1: Paris is the capital of France"]
        P2["Prompt 2: The capital of France is Paris"]
        P3["Prompt 3: France's capital Paris..."]
        GT["Ground Truth: paris"]
    end

    subgraph "KnowledgeNeurons Class"
        IG["get_scores (Integrated Gradients)"]
        CN["get_coarse_neurons"]
        RN["get_refined_neurons"]
    end
    
    P1 --> IG
    P2 --> IG
    P3 --> IG
    GT --> IG
    
    IG --> CN
    CN --> RN
    
    subgraph "Parameters"
        T["threshold / adaptive_threshold"]
        P["sharing percentage (p)"]
    end
    
    T --> CN
    P --> RN
    
    RN --> RF["Refined Neurons: [[2, 345], [5, 127]]"]
```

**Diagram Title: Knowledge Neuron Identification Process**

Sources: [knowledge_neurons/knowledge_neurons.py:245-405]()

## Knowledge Manipulation Methods

Once knowledge neurons are identified, they can be manipulated in four ways:

1. **Suppression**: Temporarily zeroing out the activations of knowledge neurons during inference, reducing the model's ability to recall the fact.

2. **Enhancement**: Temporarily amplifying the activations of knowledge neurons, increasing the model's confidence in the fact.

3. **Erasure**: Permanently modifying the weights in the output feedforward layer, removing the model's knowledge of a fact.

4. **Editing**: Permanently modifying the weights to change the model's knowledge from one fact to another (e.g., making the model think "London is the capital of France").

```mermaid
flowchart LR
    KN["KnowledgeNeurons"] --> Methods
    
    subgraph "Manipulation Methods"
        direction TB
        S["suppress_knowledge"]
        E["enhance_knowledge"]
        ER["erase_knowledge"]
        ED["edit_knowledge"]
    end
    
    subgraph "Implementation Mechanism"
        MA["modify_activations()"] --> TM["Temporary Modifications"]
        MW["modify_weights()"] --> PM["Permanent Modifications"]
    end
    
    S --> MA
    E --> MA
    ER --> MW
    ED --> MW
    
    subgraph "Effects"
        DR["Decrease Recall: Reduce probability of correct answer"]
        IR["Increase Recall: Increase probability of correct answer"]
        ZW["Zero Weights: Make model forget fact"]
        RW["Replace Weights: Make model learn alternative fact"]
    end
    
    TM --> DR
    TM --> IR
    PM --> ZW
    PM --> RW
```

**Diagram Title: Knowledge Neuron Manipulation Methods**

Sources: [knowledge_neurons/knowledge_neurons.py:570-832]()

## Model Support and Architecture

The knowledge neurons system supports multiple transformer architectures:

1. **BERT Models**: Masked language models where knowledge is evaluated at the position of the `[MASK]` token.
2. **GPT-2 Models**: Autoregressive models where knowledge is evaluated at the end of the prompt.
3. **GPT Neo Models**: Larger autoregressive models from EleutherAI.

The system integrates with these models through Hugging Face's Transformers library.

```mermaid
graph TD
    subgraph "KnowledgeNeurons Class"
        direction TB
        init["__init__()"]
        scores["get_scores()"]
        coarse["get_coarse_neurons()"]
        refined["get_refined_neurons()"]
        
        subgraph "Manipulation Methods"
            direction LR
            suppress["suppress_knowledge()"]
            enhance["enhance_knowledge()"]
            erase["erase_knowledge()"]
            edit["edit_knowledge()"]
        end
        
        init --> scores
        scores --> coarse
        coarse --> refined
        refined --> Manipulation
        
        Manipulation --> suppress
        Manipulation --> enhance
        Manipulation --> erase
        Manipulation --> edit
    end
    
    subgraph "Supported Models"
        BERT["BERT Models: bert-base-uncased, bert-base-multilingual-uncased"]
        GPT2["GPT-2 Models: gpt2"]
        GPTNEO["GPT Neo Models: gpt-neo-125M, gpt-neo-1.3B, gpt-neo-2.7B"]
    end
    
    BERT --> init
    GPT2 --> init
    GPTNEO --> init
    
    subgraph "Core Components"
        IG["Integrated Gradients"]
        HP["Hook Patching"]
        WM["Weight Manipulation"]
    end
    
    scores --> IG
    suppress --> HP
    enhance --> HP
    erase --> WM
    edit --> WM
```

**Diagram Title: Knowledge Neurons System Architecture**

Sources: [knowledge_neurons/knowledge_neurons.py:20-67](), [README.md:7-16]()

## Key Parameters for Identification

Several parameters control the identification of knowledge neurons:

| Parameter | Description | Default Value | Function |
|-----------|-------------|---------------|----------|
| `steps` | Number of steps for integrated gradients | 20 | Controls the precision of attribution calculation |
| `batch_size` | Batch size for processing | 10-20 | Affects computation speed |
| `adaptive_threshold` | Threshold for coarse neuron selection | 0.3 | Higher values select fewer neurons |
| `p` | Sharing percentage for refined neurons | 0.5 | Higher values require more consistent neurons |

The identification process generally follows these steps:

1. For each prompt, calculate attribution scores using integrated gradients
2. Apply threshold to select coarse neurons
3. Find neurons shared across at least p% of prompts expressing the same fact
4. (Optional) Filter out neurons that appear in negative examples

Sources: [knowledge_neurons/knowledge_neurons.py:245-405](), [README.md:62-65]()

## Manipulation Process

The manipulation methods work by patching the model at specific points:

1. **Temporary Manipulations** (Suppression/Enhancement):
   - Hook into the feedforward layer at a specific position
   - During inference, modify the activation values (zero or multiply) for the targeted neurons
   - Measure the effect on model predictions
   - Remove the patch after evaluation

2. **Permanent Manipulations** (Erasure/Editing):
   - Directly modify the weights in the output feedforward layer
   - For erasure: replace weights with zeros or the embedding of the UNK token
   - For editing: replace weights based on word embeddings of original and target tokens
   - Can be undone by storing the original weights

```mermaid
sequenceDiagram
    participant User
    participant KN as KnowledgeNeurons
    participant Model as Transformer Model
    
    User->>KN: Identify neurons for "Paris is capital of France"
    KN->>Model: Calculate attribution scores using integrated gradients
    Model-->>KN: Return attribution scores
    KN->>KN: Apply thresholds to find refined neurons
    KN-->>User: Return knowledge neurons [[2,345], [5,127]]
    
    User->>KN: suppress_knowledge(prompt, "paris", neurons)
    KN->>Model: Patch model to zero activations at neurons
    KN->>Model: Generate completion
    Model-->>KN: Return modified probabilities
    KN->>Model: Unpatch model (restore original behavior)
    KN-->>User: Return results (before/after probabilities)
    
    User->>KN: edit_knowledge(prompt, "london", neurons)
    KN->>Model: Modify weights at neurons to replace "paris" with "london"
    KN->>Model: Generate completion
    Model-->>KN: Return modified probabilities (now predicts "london")
    KN->>Model: Unpatch model (optional)
    KN-->>User: Return results
```

**Diagram Title: Knowledge Manipulation Workflow**

Sources: [knowledge_neurons/knowledge_neurons.py:570-832]()

## Technical Implementation Details

The KnowledgeNeurons class is the central interface for working with knowledge neurons. It provides methods for:

1. **Model Initialization**: Setting up the model and detecting its architecture
2. **Score Calculation**: Using integrated gradients to measure neuron importance
3. **Neuron Identification**: Finding coarse and refined neurons
4. **Manipulation**: Suppressing, enhancing, erasing, or editing knowledge

The implementation supports both masked language models (BERT) and autoregressive models (GPT), with appropriate adjustments for each architecture type.

Sources: [knowledge_neurons/knowledge_neurons.py:20-67]()

---

# Page: Knowledge Neuron Identification

# Knowledge Neuron Identification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [knowledge_neurons/knowledge_neurons.py](knowledge_neurons/knowledge_neurons.py)

</details>



## Purpose and Scope

This document explains the methods and algorithms used to identify knowledge neurons within transformer models. Knowledge neurons are specific neurons in a model that encode factual information. This page details the technical implementation of neuron identification techniques, focusing on the integrated gradients attribution method and the refinement process to locate neurons that encode specific facts.

For information about manipulating identified knowledge neurons, see [Knowledge Manipulation Methods](#2.2).

## Overview of Knowledge Neuron Identification

Knowledge neuron identification is the process of locating neurons in a transformer model that are responsible for storing specific factual knowledge. The process follows a two-step approach:

1. **Coarse Neuron Identification**: Identifying neurons with high attribution scores for individual prompts
2. **Refined Neuron Identification**: Finding neurons that are consistently important across multiple prompts expressing the same fact

```mermaid
flowchart TD
    A["Input: Multiple prompts + ground truth"] --> B["get_refined_neurons()"]
    B --> C["For each prompt"]
    C --> D["get_coarse_neurons()"]
    D --> E["get_scores()"]
    E --> F["get_scores_for_layer()"]
    F --> G["Integrated Gradients Calculation"]
    G --> H["Attribution Scores"]
    H --> I["Apply Threshold"]
    I --> J["Coarse Neurons"]
    J --> K["Find Shared Neurons"]
    K --> L["Apply Sharing Threshold p"]
    L --> M["Refined Knowledge Neurons"]
```

Sources: [knowledge_neurons/knowledge_neurons.py:202-244](), [knowledge_neurons/knowledge_neurons.py:302-405]()

## Attribution Methods

### Integrated Gradients

The primary method for attributing importance to neurons is Integrated Gradients. This technique calculates how much each neuron contributes to the model's prediction by measuring the integral of gradients along a straight path from a baseline input to the actual input.

The implementation has these key steps:
1. Obtain baseline activations for the unmodified model
2. Scale activations gradually from zero to their original value
3. Calculate gradients for each step with respect to the target prediction
4. Aggregate the gradients to determine attribution scores

```mermaid
sequenceDiagram
    participant U as "User"
    participant KN as "KnowledgeNeurons"
    participant IG as "Integrated Gradients"
    participant M as "Model"
    
    U->>KN: get_scores(prompt, ground_truth)
    KN->>KN: Loop through layers
    loop For each layer
        KN->>KN: get_scores_for_layer()
        KN->>M: get_baseline_activations()
        KN->>IG: scaled_input()
        IG->>KN: Scaled activations
        KN->>M: patch_ff_layer()
        KN->>M: Forward pass with scaled activations
        M->>KN: Logits
        KN->>KN: Calculate gradients
        KN->>KN: Aggregate gradients
        KN->>M: unpatch_ff_layer()
    end
    KN->>U: Attribution scores
```

Sources: [knowledge_neurons/knowledge_neurons.py:407-568](), [knowledge_neurons/knowledge_neurons.py:148-163]()

## Coarse Neuron Identification

Coarse neurons are identified for a single prompt by finding neurons with attribution scores above a threshold.

### Key Steps:

1. Calculate attribution scores using the `get_scores` method
2. Apply a threshold to identify important neurons
3. Return neuron coordinates as [layer_index, neuron_index] pairs

### Thresholding Methods:

The system supports three methods for thresholding:
- **Fixed threshold**: Keep neurons with scores above a specified value
- **Adaptive threshold**: Set threshold as a percentage of the maximum score (typically 30%)
- **Percentile threshold**: Keep neurons with scores in the top N percentile

```mermaid
flowchart LR
    A["Attribution Scores"] --> B{"Threshold Method"}
    B -->|"Fixed threshold"| C["Score > threshold"]
    B -->|"Adaptive threshold"| D["Score > max_score × adaptive_threshold"]
    B -->|"Percentile"| E["Score > percentile(scores, p)"]
    C --> F["Coarse Neurons"]
    D --> F
    E --> F
```

Sources: [knowledge_neurons/knowledge_neurons.py:245-300]()

## Refined Neuron Identification

Refined neurons are identified by finding neurons that are consistently important across multiple prompts expressing the same fact. This filtering helps to isolate neurons that truly encode a specific piece of knowledge rather than neurons that respond to specific prompt formats.

### Key Steps:

1. Obtain coarse neurons for each prompt
2. Count how many prompts each neuron appears in
3. Keep neurons that appear in more than p% of prompts
4. Optionally filter out neurons that appear in negative examples

This approach is based on the intuition that neurons encoding a specific fact should be consistently important regardless of how the fact is expressed.

```mermaid
flowchart TD
    A["Multiple Prompts"] --> B["For each prompt"]
    B --> C["get_coarse_neurons()"]
    C --> D["Coarse Neurons"]
    D --> E["Count Neuron Occurrences"]
    E --> F["Filter: Keep neurons appearing in > p% of prompts"]
    G["Negative Examples"] -->|"Optional"| H["Filter out neurons from negative examples"]
    F --> H
    H --> I["Refined Knowledge Neurons"]
```

Sources: [knowledge_neurons/knowledge_neurons.py:302-405]()

## Technical Implementation

### Attribution Score Calculation

The implementation of integrated gradients follows these steps:

1. Get baseline activations for the unmodified model
2. Create scaled versions of the activations from 0 to the original value
3. For each scaled activation:
   - Apply it to the model by patching the forward pass
   - Calculate the gradient of the target token probability with respect to the activations
4. Sum the gradients and multiply by the baseline activations / steps

For autoregressive models (like GPT-2), the process may be repeated for multiple tokens in the target sequence.

```python
# Attribution calculation simplified workflow
baseline_activations = get_baseline_activations()
scaled_activations = scaled_input(baseline_activations, steps=steps)
gradients = []

for batch in scaled_activations.chunk(n_batches):
    patch_model()
    outputs = model(inputs)
    probs = softmax(outputs.logits)
    grad = autograd.grad(probs[:, target_idx], batch)
    gradients.append(grad)
    unpatch_model()

integrated_gradients = sum(gradients) * baseline_activations / steps
```

Sources: [knowledge_neurons/knowledge_neurons.py:407-568]()

### Model Compatibility

The implementation supports several transformer architectures with different internal structures:

| Model Type | Transformer Layers Attribute | Input FF Attribute | Output FF Attribute |
|------------|------------------------------|-------------------|---------------------|
| BERT | `bert.encoder.layer` | `intermediate` | `output.dense.weight` |
| GPT-2/Neo | `transformer.h` | `mlp.c_fc` | `mlp.c_proj.weight` |

Each model type requires specific handling for:
- Token positioning (BERT uses [MASK] tokens, GPT uses the last token)
- Input structure (BERT includes token type IDs, GPT models don't)
- Handling multi-token predictions (primarily for autoregressive models)

Sources: [knowledge_neurons/knowledge_neurons.py:38-50]()

## Usage Example

Here's a typical workflow for identifying knowledge neurons:

1. Initialize the `KnowledgeNeurons` class with a model and tokenizer
2. Prepare multiple prompts expressing the same fact
3. Call `get_refined_neurons()` with the prompts and ground truth
4. Use the identified neurons for knowledge manipulation

```python
# Example workflow (simplified from the README)
MODEL_NAME = "bert-base-uncased"
TEXTS = [
    "Sarah was visiting [MASK], the capital of france",
    "The capital of france is [MASK]",
    "[MASK] is the capital of france"
]
GROUND_TRUTH = "paris"

# Setup
model, tokenizer = initialize_model_and_tokenizer(MODEL_NAME)
kn = KnowledgeNeurons(model, tokenizer, model_type=model_type(MODEL_NAME))

# Identify knowledge neurons
refined_neurons = kn.get_refined_neurons(
    TEXTS,
    GROUND_TRUTH,
    p=0.5,
    batch_size=20,
    steps=20,
    coarse_adaptive_threshold=0.3
)
```

Sources: [README.md:42-82]()

---

# Page: Knowledge Manipulation Methods

# Knowledge Manipulation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [knowledge_neurons/knowledge_neurons.py](knowledge_neurons/knowledge_neurons.py)
- [knowledge_neurons/patch.py](knowledge_neurons/patch.py)

</details>



This page documents the four primary methods for manipulating knowledge neurons in transformer models implemented in the knowledge-neurons repository. These methods allow researchers to control, modify, or erase factual knowledge encoded within neural networks. For details on how to identify these knowledge neurons in the first place, see [Knowledge Neuron Identification](#2.1).

## Overview of Manipulation Methods

The system implements four distinct manipulation techniques, which can be categorized into two groups based on their persistence and approach:

1. **Activation-based methods** (temporary modifications):
   - **Suppression**: Zeroing out activations to reduce knowledge recall
   - **Enhancement**: Amplifying activations to increase knowledge recall

2. **Weight-based methods** (permanent modifications):
   - **Erasure**: Setting weights to zero or replacing with UNK token embedding
   - **Editing**: Replacing weights to change knowledge from one fact to another

```mermaid
flowchart LR
    subgraph "Manipulation Methods"
        direction TB
        S["suppress_knowledge()"]
        E["enhance_knowledge()"]
        ER["erase_knowledge()"]
        ED["edit_knowledge()"]
    end

    subgraph "Implementation Layer"
        direction TB
        MA["modify_activations()"]
        MW["modify_weights()"]
    end

    subgraph "Patching System"
        direction TB
        P["Patch class"]
        PFL["patch_ff_layer()"]
        UPFL["unpatch_ff_layer()"]
    end

    subgraph "Effects"
        direction TB
        TD["Temporary Decrease"]
        TI["Temporary Increase"]
        PE["Permanent Erasure"]
        PC["Permanent Change"]
    end

    S --> MA
    E --> MA
    ER --> MW
    ED --> MW
    
    MA --> PFL
    MW --> |"Direct weight modification"| UPFL
    
    PFL --> P
    
    MA --> TD
    MA --> TI
    MW --> PE
    MW --> PC
```

Sources: [knowledge_neurons/knowledge_neurons.py:570-832](), [knowledge_neurons/patch.py:98-138]()

## Activation-Based Methods

Activation-based methods work by modifying the intermediate activations during model inference. These modifications are temporary and only affect the current forward pass through the model.

### Suppress Knowledge

The `suppress_knowledge()` method reduces the model's ability to recall a specific fact by zeroing out the activations of knowledge neurons associated with that fact.

```python
results_dict, unpatch_fn = kn.suppress_knowledge(
    "Sarah was visiting [MASK], the capital of france",
    "paris",
    refined_neurons
)
```

Implementation details:
- Calls `modify_activations()` with `mode="suppress"`
- Uses the `Patch` class to replace the feedforward layer during inference
- Sets activations to 0.0 at targeted neuron positions
- Returns both results and an unpatch function to restore normal behavior

Sources: [knowledge_neurons/knowledge_neurons.py:641-660](), [knowledge_neurons/patch.py:130-131]()

### Enhance Knowledge

The `enhance_knowledge()` method increases the model's ability to recall a specific fact by amplifying the activations of knowledge neurons associated with that fact.

```python
results_dict, unpatch_fn = kn.enhance_knowledge(
    "Sarah was visiting [MASK], the capital of france", 
    "paris", 
    refined_neurons
)
```

Implementation details:
- Calls `modify_activations()` with `mode="enhance"`
- Uses the `Patch` class to replace the feedforward layer during inference
- Multiplies activations by 2.0 (default) at targeted neuron positions
- Returns both results and an unpatch function to restore normal behavior

Sources: [knowledge_neurons/knowledge_neurons.py:662-681](), [knowledge_neurons/patch.py:133-134]()

```mermaid
sequenceDiagram
    participant User
    participant KN as "KnowledgeNeurons"
    participant MA as "modify_activations()"
    participant P as "Patch class"
    participant M as "Model"
    
    User->>KN: Call suppress_knowledge() or enhance_knowledge()
    KN->>MA: Call with appropriate mode
    MA->>KN: Generate baseline predictions
    MA->>P: Create patch to modify neurons
    P->>M: Replace feedforward layer with patched version
    MA->>KN: Generate new predictions with patched model
    MA->>User: Return results and unpatch function
    User->>KN: Optionally call unpatch_fn to restore model
```

Sources: [knowledge_neurons/knowledge_neurons.py:570-639]()

## Weight-Based Methods

Weight-based methods work by directly modifying the weights of the feedforward layer in the transformer model. These modifications are permanent unless explicitly reverted using the returned unpatch function.

### Erase Knowledge

The `erase_knowledge()` method permanently damages the model's ability to recall a fact by zeroing out or replacing the weights connected to knowledge neurons.

```python
results_dict, unpatch_fn = kn.erase_knowledge(
    "Sarah was visiting [MASK], the capital of france",
    refined_neurons,
    target="paris",
    erase_value="zero"  # or "unk"
)
```

Implementation details:
- Calls `modify_weights()` with `mode="erase"`
- Directly modifies the weights of the output feedforward layer
- Can replace weights with zeros or with the UNK token embedding
- Returns both results and an unpatch function to restore original weights

Sources: [knowledge_neurons/knowledge_neurons.py:815-832](), [knowledge_neurons/knowledge_neurons.py:762-764]()

### Edit Knowledge

The `edit_knowledge()` method permanently changes the model's knowledge from one fact to another by modifying the weights connected to knowledge neurons.

```python
results_dict, unpatch_fn = kn.edit_knowledge(
    "Sarah was visiting [MASK], the capital of france",
    target="london",  # changing Paris to London
    neurons=refined_neurons
)
```

Implementation details:
- Calls `modify_weights()` with `mode="edit"`
- Subtracts the embedding of the original prediction (e.g., "Paris")
- Adds the embedding of the target prediction (e.g., "London")
- Currently only fully implemented for BERT models
- Returns both results and an unpatch function to restore original weights

Sources: [knowledge_neurons/knowledge_neurons.py:798-813](), [knowledge_neurons/knowledge_neurons.py:753-759]()

```mermaid
sequenceDiagram
    participant User
    participant KN as "KnowledgeNeurons"
    participant MW as "modify_weights()"
    participant M as "Model"
    participant WE as "Word Embeddings"
    
    User->>KN: Call erase_knowledge() or edit_knowledge()
    KN->>MW: Call with appropriate mode
    MW->>KN: Generate baseline predictions
    MW->>WE: Get word embeddings for target/original predictions
    
    alt edit mode
        MW->>M: Subtract original embedding × 2
        MW->>M: Add target embedding × 2
    else erase mode
        MW->>M: Replace weights with zeros or UNK embedding
    end
    
    MW->>KN: Generate new predictions with modified weights
    MW->>User: Return results and unpatch function
    User->>KN: Optionally call unpatch_fn to restore weights
```

Sources: [knowledge_neurons/knowledge_neurons.py:684-796]()

## Technical Implementation Details

### The Patching System

The manipulation methods rely on a patching system implemented in `patch.py`. This system allows for temporarily replacing layers in the model during inference.

```mermaid
classDiagram
    class Patch {
        +ff_layer: nn.Module
        +mask_idx: int
        +acts: torch.Tensor
        +target_positions: List[List[int]]
        +enhance_value: float
        +mode: str
        +forward(x: torch.Tensor)
    }

    class PatchingFunctions {
        +patch_ff_layer()
        +unpatch_ff_layer()
        +unpatch_ff_layers()
    }

    class HelperFunctions {
        +get_attributes()
        +set_attribute_recursive()
        +get_ff_layer()
        +register_hook()
    }

    Patch -- PatchingFunctions : uses
    PatchingFunctions -- HelperFunctions : uses
```

Sources: [knowledge_neurons/patch.py:98-138](), [knowledge_neurons/patch.py:140-254]()

Key components of the patching system:

1. **Patch class**: A custom PyTorch module that wraps the original feedforward layer and modifies activations during the forward pass based on the specified mode.

2. **Patching functions**:
   - `patch_ff_layer()`: Replaces a feedforward layer with a `Patch` instance
   - `unpatch_ff_layer()`: Restores the original feedforward layer
   - `unpatch_ff_layers()`: Batch unpatches multiple layers

3. **Manipulation modes**:
   - `"replace"`: Completely replaces activations with provided values
   - `"suppress"`: Sets activations to 0.0 at specified positions
   - `"enhance"`: Multiplies activations by a factor (default 2.0) at specified positions

Sources: [knowledge_neurons/patch.py:98-138](), [knowledge_neurons/patch.py:140-254]()

### Results Dictionary Structure

All manipulation methods return a dictionary containing the results of the manipulation. The structure is:

```
{
    "before": {
        "gt_prob": float,        # Probability of ground truth before manipulation
        "argmax_completion": str, # Most likely completion before manipulation
        "argmax_prob": float     # Probability of argmax completion before manipulation
    },
    "after": {
        "gt_prob": float,        # Probability of ground truth after manipulation
        "argmax_completion": str, # Most likely completion after manipulation
        "argmax_prob": float     # Probability of argmax completion after manipulation
    }
}
```

This structure allows for easy comparison of the manipulation's effect on the model's predictions.

Sources: [knowledge_neurons/knowledge_neurons.py:594-625](), [knowledge_neurons/knowledge_neurons.py:715-780]()

## Experimental Results

The repository includes experiments demonstrating the effectiveness of these manipulation methods using the PARAREL dataset. The results show:

1. **Suppression**: Significantly reduces the probability of recalling related facts while having minimal effect on unrelated facts.

2. **Enhancement**: Increases the probability of recalling related facts while having less effect on unrelated facts.

3. **Erasure and Editing**: Permanently modify the model's knowledge, potentially allowing researchers to correct factual errors or update outdated information.

For a detailed evaluation of these methods, see [Evaluation Framework](#3).

Sources: [README.md:125-145]()

## Usage Examples

Here are examples of how to use each manipulation method:

### Suppress Knowledge
```python
refined_neurons = kn.get_refined_neurons(
    ["The capital of france is [MASK]", "[MASK] is the capital of france"],
    "paris"
)
results_dict, unpatch_fn = kn.suppress_knowledge(
    "Sarah was visiting [MASK], the capital of france", 
    "paris", 
    refined_neurons
)
```

### Enhance Knowledge
```python
results_dict, unpatch_fn = kn.enhance_knowledge(
    "Sarah was visiting [MASK], the capital of france", 
    "paris", 
    refined_neurons
)
```

### Erase Knowledge
```python
results_dict, unpatch_fn = kn.erase_knowledge(
    "Sarah was visiting [MASK], the capital of france",
    refined_neurons,
    target="paris",
    erase_value="zero"  # or "unk"
)
```

### Edit Knowledge
```python
results_dict, unpatch_fn = kn.edit_knowledge(
    "Sarah was visiting [MASK], the capital of france",
    target="london",  # changing Paris to London
    neurons=refined_neurons
)
```

Note: All methods return an unpatch function which can be used to restore the model to its original state when modifications should not be permanent.

Sources: [README.md:83-116]()

## Supported Model Types

The manipulation methods work with different model architectures, though there are some limitations:

- **BERT models**: Full support for all four manipulation methods
- **GPT-2 and GPT-Neo models**: Support for suppression and enhancement, limited support for erasure and editing

The implementation details vary slightly based on the model architecture due to differences in their feedforward layers and token handling.

Sources: [knowledge_neurons/knowledge_neurons.py:38-50](), [knowledge_neurons/knowledge_neurons.py:724-726]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pararel_evaluate.py](pararel_evaluate.py)
- [plot_pararel_results.py](plot_pararel_results.py)

</details>



The Evaluation Framework provides a systematic approach for validating the effectiveness of knowledge neuron identification and manipulation in transformer models. It uses the PARAREL dataset to assess whether identified neurons truly encode specific factual knowledge and how different manipulation methods affect model behavior. For details on the PARAREL dataset itself, see [PARAREL Dataset](#3.1).

## Overall Architecture

The evaluation framework operates through a multi-step process that tests both knowledge neuron identification and manipulation techniques:

```mermaid
flowchart TD
    subgraph "Data Processing"
        PD["pararel_expanded()"] --> PARAREL["PARAREL Dataset"]
        PARAREL --> DP["Distributed Processing"]
    end
    
    subgraph "Neuron Identification"
        DP --> KN["KnowledgeNeurons.get_refined_neurons()"]
        KN --> RN["Refined Neurons"]
    end
    
    subgraph "Knowledge Manipulation"
        RN --> SK["suppress_knowledge()"]
        RN --> EK["enhance_knowledge()"]
        SK --> SR["Suppression Results"]
        EK --> ER["Enhancement Results"]
    end
    
    subgraph "Evaluation"
        SR --> MC1["Measure Change in:
        - Probability
        - Correctness"]
        ER --> MC2["Measure Change in:
        - Probability
        - Correctness"]
        MC1 --> RC["Results Collection"]
        MC2 --> RC
    end
    
    subgraph "Visualization"
        RC --> RJ["Results JSON Files"]
        RJ --> PR["plot_pararel_results.py"]
        PR --> VP["Visualization Plots"]
    end
```

Sources: [pararel_evaluate.py:18-222](), [plot_pararel_results.py:1-105]()

## Distributed Evaluation Process

The evaluation framework leverages PyTorch's distributed processing capabilities to efficiently process the PARAREL dataset across multiple GPUs:

```mermaid
sequenceDiagram
    participant PE as pararel_evaluate.py
    participant KN as KnowledgeNeurons
    participant Data as PARAREL Dataset
    participant Viz as plot_pararel_results.py
    
    PE->>Data: Load data using pararel_expanded()
    PE->>PE: Split dataset by GPU rank
    
    loop For each GPU process
        PE->>KN: Initialize model and tokenizer
        
        loop For each UUID in assigned subset
            PE->>Data: Get prompts for UUID
            PE->>KN: get_refined_neurons(prompts, ground_truth)
            KN-->>PE: Return refined neurons
            
            PE->>Data: Get unrelated fact
            
            loop For each prompt of related fact
                PE->>KN: suppress_knowledge(prompt, gt, neurons)
                KN-->>PE: Return suppression results
                PE->>PE: Calculate probability change
                
                PE->>KN: enhance_knowledge(prompt, gt, neurons)
                KN-->>PE: Return enhancement results
                PE->>PE: Calculate probability change
            end
            
            loop For each prompt of unrelated fact
                PE->>KN: suppress_knowledge(prompt, unrelated_gt, neurons)
                KN-->>PE: Return suppression results
                PE->>PE: Calculate probability change
                
                PE->>KN: enhance_knowledge(prompt, unrelated_gt, neurons)
                KN-->>PE: Return enhancement results
                PE->>PE: Calculate probability change
            end
            
            PE->>PE: Store results for this UUID
        end
        
        PE->>PE: Save results to rank-specific JSON files
    end
    
    Viz->>PE: Load results from all JSON files
    Viz->>Viz: Format data for visualization
    Viz->>Viz: Generate plots for suppression/enhancement
```

Sources: [pararel_evaluate.py:64-70](), [pararel_evaluate.py:109-222]()

## Implementation Details

### Data Distribution Across GPUs

The PARAREL dataset is distributed across available GPUs using PyTorch's distributed processing system:

```python
NUM_REPLICAS = torch.cuda.device_count()
INDICES = list(range(len(PARAREL)))
INDICES = INDICES[args.local_rank : len(PARAREL) : NUM_REPLICAS]
```

Each GPU processes a subset of the PARAREL dataset, ensuring efficient parallel evaluation.

Sources: [pararel_evaluate.py:64-70]()

### Neuron Identification

For each fact in the PARAREL dataset, knowledge neurons are identified using the `get_refined_neurons` method:

```python
neurons = kn.get_refined_neurons(
    prompts=PROMPTS,
    ground_truth=GROUND_TRUTH.lower(),
    p=args.p,
    batch_size=args.batch_size,
    steps=args.steps,
    coarse_adaptive_threshold=args.adaptive_threshold,
    quiet=True,
)
```

The method takes several parameters:
- `p`: Threshold for neuron sharing percentage (default: 0.3)
- `steps`: Number of steps for integrated gradient calculation (default: 20)
- `coarse_adaptive_threshold`: Threshold for coarse neuron selection (default: 0.3)

Sources: [pararel_evaluate.py:88-96]()

### Knowledge Manipulation

The framework evaluates two manipulation methods:

1. **Suppression**: Zeroing out neuron activations to test if recall decreases
   ```python
   suppression_results, _ = kn.suppress_knowledge(PROMPT, gt, neurons, quiet=True)
   ```

2. **Enhancement**: Amplifying neuron activations to test if recall improves
   ```python
   enhancement_results, _ = kn.enhance_knowledge(PROMPT, gt, neurons, quiet=True)
   ```

These methods are applied to both related and unrelated facts to measure specificity.

Sources: [pararel_evaluate.py:153-155](), [pararel_evaluate.py:184-188]()

### Evaluation Metrics

The framework uses several metrics to evaluate the effectiveness of neuron identification and manipulation:

#### Probability Change

The percentage change in probability of the ground truth answer after manipulation:

```python
suppression_prob_diff = (suppression_results["after"]["gt_prob"] - suppression_results["before"]["gt_prob"]) / suppression_results["before"]["gt_prob"]
```

Sources: [pararel_evaluate.py:157-158](), [pararel_evaluate.py:160-161](), [pararel_evaluate.py:192-195]()

#### Answer Correctness

Whether the model's prediction (argmax completion) matches the ground truth:

```python
results_this_uuid["suppression"]["related"]["correct_before"].append(
    suppression_results["before"]["argmax_completion"] == gt
)
results_this_uuid["suppression"]["related"]["correct_after"].append(
    suppression_results["after"]["argmax_completion"] == gt
)
```

Sources: [pararel_evaluate.py:164-169](), [pararel_evaluate.py:171-176](), [pararel_evaluate.py:198-210]()

#### Related vs. Unrelated Comparison

The framework compares the effect of manipulating neurons on:
- Facts they were identified for (related)
- Facts they were not identified for (unrelated)

This comparison helps assess the specificity of the identified neurons.

Sources: [pararel_evaluate.py:150-176](), [pararel_evaluate.py:179-210]()

## Results Structure

The evaluation results are stored in a structured JSON format:

```mermaid
graph TD
    subgraph "Results JSON Structure"
        Results["Results"] --> UUID1["UUID 1"]
        Results --> UUID2["UUID 2"]
        Results --> UUIDn["UUID n"]
        
        UUID1 --> Supp["suppression"]
        UUID1 --> Enh["enhancement"]
        UUID1 --> Meta["Metadata:
        - n_refined_neurons
        - n_unrelated_neurons
        - relation_name"]
        
        Supp --> RelS["related"]
        Supp --> UnrelS["unrelated"]
        
        Enh --> RelE["related"]
        Enh --> UnrelE["unrelated"]
        
        RelS --> MetsS["Metrics:
        - pct_change[]
        - correct_before[]
        - correct_after[]
        - n_prompts"]
        
        UnrelS --> MetuS["Metrics:
        - pct_change[]
        - correct_before[]
        - correct_after[]
        - n_prompts"]
        
        RelE --> MetsE["Metrics:
        - pct_change[]
        - correct_before[]
        - correct_after[]
        - n_prompts"]
        
        UnrelE --> MetuE["Metrics:
        - pct_change[]
        - correct_before[]
        - correct_after[]
        - n_prompts"]
    end
```

Sources: [pararel_evaluate.py:121-148](), [pararel_evaluate.py:212-216]()

## Results Visualization

The `plot_pararel_results.py` script provides visualization capabilities for the evaluation results:

```mermaid
flowchart TD
    subgraph "plot_pararel_results.py"
        RJ["Results JSON Files"] --> Load["Load and Merge Results"]
        Load --> FD["format_data() Function"]
        FD --> Supp["Suppression Data"]
        FD --> Enh["Enhancement Data"]
        
        Supp --> PD1["plot_data() Function"]
        Enh --> PD2["plot_data() Function"]
        
        PD1 --> SP["Suppression Plot"]
        PD2 --> EP["Enhancement Plot"]
    end
    
    subgraph "Data Format"
        PF["pandas_format:
        - relation_name
        - pct_change
        - related"]
    end
    
    FD --> PF
```

The visualization shows:
1. Effect of suppressing neurons on related vs. unrelated facts
2. Effect of enhancing neurons on related vs. unrelated facts
3. Comparison across different relation types

Sources: [plot_pararel_results.py:12-65](), [plot_pararel_results.py:67-84](), [plot_pararel_results.py:86-105]()

## Command-Line Interface

The evaluation framework is configured through command-line arguments:

| Argument | Description | Default | File Reference |
|----------|-------------|---------|---------------|
| `--local_rank` | Local rank for multi-GPU processing | - | [pararel_evaluate.py:24-26]() |
| `--model_name` | Name of the language model to use | `"bert-base-uncased"` | [pararel_evaluate.py:27-32]() |
| `--results_dir` | Directory to save results | `"bert_base_uncased_neurons"` | [pararel_evaluate.py:33]() |
| `--batch_size` | Batch size for processing | 20 | [pararel_evaluate.py:34]() |
| `--steps` | Number of steps for integrated gradient calculation | 20 | [pararel_evaluate.py:35-40]() |
| `--adaptive_threshold` | Threshold for coarse neuron selection | 0.3 | [pararel_evaluate.py:41-46]() |
| `--p` | Threshold for neuron sharing percentage | 0.3 | [pararel_evaluate.py:47-52]() |
| `--seed` | Random seed | 42 | [pararel_evaluate.py:53]() |

Sources: [pararel_evaluate.py:20-53]()

## Usage Example

To run the evaluation on a multi-GPU system:

```bash
python -m torch.distributed.launch --nproc_per_node=NUM_GPUS_YOU_HAVE pararel_evaluate.py --model_name bert-base-uncased --results_dir my_results
```

To visualize the results:

```bash
python plot_pararel_results.py --results_dir my_results
```

The first line appears in a comment at the beginning of the evaluation script.

Sources: [pararel_evaluate.py:1](), [plot_pararel_results.py:88-89]()

---

# Page: PARAREL Dataset

# PARAREL Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [knowledge_neurons/data.py](knowledge_neurons/data.py)
- [pararel_evaluate.py](pararel_evaluate.py)

</details>



This document explains the PARAREL dataset structure and how it's used in the knowledge-neurons codebase for evaluating knowledge neuron identification and manipulation. For information about the evaluation process itself, see [Evaluation Process](#3.2).

## Overview

PARAREL (Pattern Alterations and RELations) is a dataset used for evaluating the ability of language models to recall factual knowledge when presented with different linguistic patterns. In the knowledge-neurons system, PARAREL serves as the primary benchmark for:

1. Identifying neurons that encode specific factual knowledge
2. Measuring the effectiveness of knowledge neuron manipulation (suppression/enhancement)
3. Evaluating the specificity of identified neurons by comparing effects on related vs. unrelated facts

```mermaid
graph TD
    subgraph "PARAREL Dataset"
        PR["PARAREL Dataset"] --> RG["Relation Graphs"]
        PR --> VO["Vocabulary Entries"]
        RG --> PT["Patterns (e.g., '[X] was born in [Y]')"]
        VO --> SP["Subject-Object Pairs"]
        SP --> SL["Subject Labels"]
        SP --> OL["Object Labels"]
    end
    
    subgraph "Knowledge Neurons System"
        KN["KnowledgeNeurons Class"]
        EV["pararel_evaluate.py"]
    end
    
    PR --> EV
    EV --> KN
```

Sources: [knowledge_neurons/data.py:50-77](), [pararel_evaluate.py:59-61]()

## Dataset Structure

The PARAREL dataset consists of 41 different relation types identified by Wikidata property IDs (e.g., P39, P264). Each relation has:

1. **Graphs** - Different linguistic patterns expressing the same relation
2. **Vocabulary** - Subject-object pairs (facts) for each relation

### Relation Names

PARAREL includes the following relation types:

```
P39, P264, P37, P108, P131, P103, P176, P30, P178, P138, P47, P17, P413, P27, P463, 
P364, P495, P449, P20, P1376, P1001, P361, P36, P1303, P530, P19, P190, P740, P136, 
P127, P1412, P407, P140, P279, P276, P159, P106, P101, P937
```

For example, P19 represents "place of birth" and P37 represents "official language."

Sources: [knowledge_neurons/data.py:8-48]()

## Dataset Processing

The knowledge-neurons system processes the raw PARAREL dataset into an expanded format that's more suitable for knowledge neuron evaluation.

```mermaid
flowchart TD
    A["Raw PARAREL Data"]
    B["Relation Graphs"]
    C["Vocabulary Entries"]
    D["Expanded PARAREL"]
    E["Knowledge Neuron Evaluation"]
    
    A --> B
    A --> C
    B --"pattern templates"--> D
    C --"subject/object values"--> D
    D --"prompts + ground truth"--> E
    
    subgraph "Transformation Process"
        F["1. Replace [X] with subject label"]
        G["2. Replace [Y] with [MASK]"]
        H["3. Group sentences by UUID"]
    end
    
    D --> F
    F --> G
    G --> H
```

### Expansion Process

The `pararel_expanded()` function transforms the raw PARAREL data:

1. For each relation's vocabulary item (fact):
   - Takes each pattern from the relation's graphs
   - Replaces the subject placeholder "[X]" with the actual subject label
   - Replaces the object placeholder "[Y]" with a "[MASK]" token
   - Groups resulting sentences by UUID (unique identifier for each fact)

The result is a dictionary of facts (UUIDs) where each entry contains:
- Multiple sentences expressing the same fact in different ways
- The relation name
- The ground truth object label

Sources: [knowledge_neurons/data.py:80-110]()

### Expanded Dataset Example

Here's an example of how PARAREL data is transformed:

| Component | Content |
|-----------|---------|
| **Original Pattern** | "[X] was born in [Y]" |
| **Subject** | "Albert Einstein" |
| **Object** | "Ulm" |
| **Expanded Sentence** | "Albert Einstein was born in [MASK]" |

When evaluating knowledge neurons, the system would:
1. Use this sentence to identify neurons that encode the fact that Einstein was born in Ulm
2. Test whether manipulating those neurons affects model predictions

## Usage in Knowledge Neuron Evaluation

The PARAREL dataset plays a central role in evaluating knowledge neurons within the system. The `pararel_evaluate.py` script orchestrates this process.

```mermaid
sequenceDiagram
    participant PE as "pararel_evaluate.py"
    participant PA as "PARAREL Dataset"
    participant KN as "KnowledgeNeurons"
    
    Note over PE: Initialize model and tokenizer
    PE->>PA: Load dataset using pararel_expanded()
    
    loop For each fact (UUID)
        PE->>PA: Get prompts for fact
        PE->>PA: Get ground truth answer
        PE->>KN: get_refined_neurons(prompts, ground_truth)
        KN-->>PE: Return neurons that encode the fact
        
        PE->>PA: Get unrelated fact (UUID)
        
        loop For each prompt
            PE->>KN: suppress_knowledge(prompt, gt, neurons)
            KN-->>PE: Return results (before/after probabilities)
            PE->>KN: enhance_knowledge(prompt, gt, neurons)
            KN-->>PE: Return results (before/after probabilities)
        end
        
        PE->>PE: Record results (% change, correctness)
    end
    
    PE->>PE: Save neurons and results to JSON files
```

Sources: [pararel_evaluate.py:59-222]()

### Evaluation Metrics

For each fact in the dataset, the system measures:

1. **Suppression effects**:
   - Percentage change in probability of the ground truth before/after suppression
   - Whether the model's top prediction was correct before/after suppression
   - Effects on related vs. unrelated facts

2. **Enhancement effects**:
   - Percentage change in probability of the ground truth before/after enhancement
   - Whether the model's top prediction was correct before/after enhancement
   - Effects on related vs. unrelated facts

This comprehensive evaluation helps determine whether the identified neurons specifically encode the targeted factual knowledge.

Sources: [pararel_evaluate.py:120-216]()

## Implementation Details

### Data Loading Functions

The PARAREL dataset is accessed through two main functions:

1. `pararel()`: Downloads and caches the raw PARAREL dataset
   - Downloads relation graphs and vocabulary from GitHub
   - Caches the data to avoid repeated downloads

2. `pararel_expanded()`: Processes and expands the dataset
   - Creates full sentences from patterns and vocabulary
   - Organizes facts by UUID for easier access during evaluation

The expanded dataset is cached at `datasets/pararel_expanded.json` for efficiency.

Sources: [knowledge_neurons/data.py:51-110]()

### Distributed Evaluation

The PARAREL evaluation is designed to run in a distributed manner across multiple GPUs:

```mermaid
flowchart TD
    A["PARAREL Dataset"]
    B["Distributed Processing"]
    C["GPU 0"]
    D["GPU 1"]
    E["GPU N"]
    F["Results Files"]
    
    A --> B
    B --> C
    B --> D
    B --> E
    C --> F
    D --> F
    E --> F
    
    subgraph "Per-GPU Processing"
        G["Process Subset of Facts"]
        H["Identify Neurons"]
        I["Test Manipulation"]
        J["Save Results"]
    end
    
    C --> G
    G --> H
    H --> I
    I --> J
```

The evaluation script:
1. Splits the dataset across available GPUs
2. Each GPU processes its assigned facts independently
3. Results are saved to separate JSON files per GPU
4. These results can later be combined and visualized

This approach significantly speeds up the evaluation process for large models and datasets.

Sources: [pararel_evaluate.py:1-1](), [pararel_evaluate.py:63-70]()

## Usage Example

The PARAREL dataset evaluation is typically run using a command like:

```
python -m torch.distributed.launch --nproc_per_node=NUM_GPUS_YOU_HAVE pararel_evaluate.py
```

With configuration parameters for:
- Model name (default: bert-base-uncased)
- Results directory
- Batch size
- Integrated gradients steps
- Adaptive threshold
- Sharing percentage (p)

The evaluation produces two main outputs per GPU:
1. Neuron files: Lists of identified neurons for each fact
2. Results files: Detailed evaluation metrics for suppression and enhancement tests

These outputs can then be analyzed to understand how effectively the system identifies knowledge neurons and how specifically they encode factual information.

Sources: [pararel_evaluate.py:1-56](), [pararel_evaluate.py:218-222]()

---

# Page: Evaluation Process

# Evaluation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pararel_evaluate.py](pararel_evaluate.py)
- [plot_pararel_results.py](plot_pararel_results.py)

</details>



This document details how the knowledge-neurons system evaluates the effectiveness of identified knowledge neurons by measuring how neuron manipulation affects a model's ability to recall facts. The evaluation process uses the PARAREL dataset and implements distributed processing to efficiently test knowledge neuron identification and manipulation methods. For information about the PARAREL dataset itself, see [PARAREL Dataset](#3.1).

## Evaluation Workflow Overview

The evaluation process systematically tests whether neurons identified through integrated gradients and refinement actually encode the factual knowledge they're supposed to.

**Evaluation Process Workflow**
```mermaid
flowchart TD
    A["pararel_expanded()"] --> B["initialize_model_and_tokenizer()"]
    B --> C["KnowledgeNeurons instance"]
    C --> D["For each fact (UUID) in PARAREL"]
    D --> E["get_refined_neurons()"]
    E --> F["suppress_knowledge()"]
    E --> G["enhance_knowledge()"]
    F & G --> H["Calculate metrics"]
    H --> I["Save results to JSON"]
    I --> J["Visualization (plot_pararel_results.py)"]
```

Sources: [pararel_evaluate.py:60-218](), [plot_pararel_results.py:12-66]()

## Distributed Processing Architecture

The evaluation uses PyTorch's distributed data parallel functionality to efficiently process the PARAREL dataset across multiple GPUs. This parallelization significantly reduces evaluation time for large models and datasets.

**Distributed Evaluation Implementation**
```mermaid
sequenceDiagram
    participant Main as "pararel_evaluate.py"
    participant GPU1 as "GPU Process (local_rank=0)"
    participant GPU2 as "GPU Process (local_rank=1)"
    participant GPUn as "GPU Process (local_rank=n-1)"
    participant FS as "File System"
    
    Main->>GPU1: Distribute indices[0, n, 2n, ...]
    Main->>GPU2: Distribute indices[1, n+1, 2n+1, ...]
    Main->>GPUn: Distribute indices[n-1, 2n-1, 3n-1, ...]
    
    GPU1->>GPU1: Process assigned facts
    GPU2->>GPU2: Process assigned facts
    GPUn->>GPUn: Process assigned facts
    
    GPU1->>FS: Save neurons_0.json, results_0.json
    GPU2->>FS: Save neurons_1.json, results_1.json
    GPUn->>FS: Save neurons_n-1.json, results_n-1.json
    
    FS->>Main: Results merged by plot_pararel_results.py
```

Sources: [pararel_evaluate.py:63-70](), [pararel_evaluate.py:218-222](), [plot_pararel_results.py:93-98]()

## Evaluation Parameters

The evaluation process is configured through several key parameters that affect how knowledge neurons are identified and evaluated:

| Parameter | Description | Default | Code Reference |
|-----------|-------------|---------|---------------|
| `steps` | Number of steps for integrated gradient calculation | 20 | [pararel_evaluate.py:35-40]() |
| `adaptive_threshold` | Threshold for selecting coarse neurons | 0.3 | [pararel_evaluate.py:41-46]() |
| `p` | Sharing percentage threshold for refined neurons | 0.3 | [pararel_evaluate.py:47-52]() |
| `batch_size` | Batch size for processing prompts | 20 | [pararel_evaluate.py:34]() |
| `model_name` | Model to evaluate | "bert-base-uncased" | [pararel_evaluate.py:27-32]() |
| `results_dir` | Directory to save evaluation results | "bert_base_uncased_neurons" | [pararel_evaluate.py:33]() |

These parameters directly impact neuron identification and evaluation effectiveness. They're passed to the `get_refined_neurons()` method when identifying neurons for each fact.

Sources: [pararel_evaluate.py:21-56](), [pararel_evaluate.py:88-96]()

## Knowledge Neuron Testing Process

For each fact in the PARAREL dataset, the evaluation process follows these steps:

1. Identify refined neurons using `get_refined_neurons()`
2. Get an unrelated fact for comparison
3. Test knowledge suppression on related and unrelated prompts
4. Test knowledge enhancement on related and unrelated prompts
5. Record metrics for each test

The evaluation uses an LRU cache to optimize performance by caching neuron identification results, preventing redundant calculations when processing the same fact multiple times.

**Testing Process for Each Fact**
```mermaid
flowchart LR
    subgraph "PARAREL Dataset"
        F["Fact (UUID)"]
        U["Unrelated Fact"]
    end
    
    subgraph "Neuron Identification"
        F --> N["get_neurons(uuid)"]
        U --> UN["get_neurons(unrelated_uuid)"]
        N --> RN["Refined Neurons"]
        UN --> URN["Unrelated Refined Neurons"]
    end
    
    subgraph "Manipulation Testing"
        RN --> S["suppress_knowledge()"]
        RN --> E["enhance_knowledge()"]
    end
    
    subgraph "Results Collection"
        S --> SR["Suppression Results:
                - related
                - unrelated"]
        E --> ER["Enhancement Results:
                - related
                - unrelated"]
    end
    
    SR & ER --> RES["results_this_uuid"]
```

Sources: [pararel_evaluate.py:80-97](), [pararel_evaluate.py:100-107](), [pararel_evaluate.py:150-210]()

## Metrics and Measurements

The evaluation calculates several key metrics to quantify neuron manipulation effectiveness:

1. **Probability Change**: Percentage change in probability of the ground truth token:
   ```
   prob_diff = (after_prob - before_prob) / before_prob
   ```

2. **Correctness Tracking**: Whether the model's prediction matches the ground truth:
   ```
   correct_before = (before_argmax == ground_truth)
   correct_after = (after_argmax == ground_truth)
   ```

These metrics are calculated for both related and unrelated facts, providing a comprehensive assessment of neuron specificity.

**Metrics Calculation Structure**
```mermaid
flowchart TD
    subgraph "Manipulation Results"
        BR["Before Results:
        - gt_prob
        - argmax_completion"]
        AR["After Results:
        - gt_prob
        - argmax_completion"]
    end
    
    subgraph "Metrics Calculation"
        PC["Probability Change:
        (after - before) / before"]
        CB["Correct Before:
        argmax == ground_truth"]
        CA["Correct After:
        argmax == ground_truth"]
    end
    
    BR --> PC
    AR --> PC
    BR --> CB
    AR --> CA
    
    PC & CB & CA --> AGG["Aggregate Results by Relation"]
```

Sources: [pararel_evaluate.py:157-176](), [pararel_evaluate.py:192-210]()

## Results Aggregation and Visualization

The evaluation results are saved to JSON files for each GPU process and later processed by `plot_pararel_results.py` to generate visualizations.

The results aggregation process:

1. Loads results from all GPU processes
2. Formats data for visualization, calculating average metrics per relation
3. Creates bar plots showing:
   - Effect of suppression on related vs. unrelated facts
   - Effect of enhancement on related vs. unrelated facts

The visualizations help determine whether identified neurons are truly knowledge-specific by comparing the effect of manipulation on related vs. unrelated facts.

**Results Processing Pipeline**
```mermaid
flowchart LR
    subgraph "Results Files"
        R0["*_results_0.json"]
        R1["*_results_1.json"]
        RN["*_results_n.json"]
    end
    
    subgraph "plot_pararel_results.py"
        L["Load Results"]
        F["format_data()"]
        P["plot_data()"]
    end
    
    R0 & R1 & RN --> L
    L --> F
    F --> P
    P --> SP["Suppression Plot: images/suppress.png"]
    P --> EP["Enhancement Plot: images/enhance.png"]
```

Sources: [pararel_evaluate.py:219-222](), [plot_pararel_results.py:12-66](), [plot_pararel_results.py:67-85](), [plot_pararel_results.py:93-106]()

## Key Implementation Details

The evaluation process is implemented in two main files:

1. **pararel_evaluate.py**: Main evaluation script
   - Command-line argument parsing
   - Distributed processing setup
   - Model initialization
   - Knowledge neuron identification and testing
   - Results saving

2. **plot_pararel_results.py**: Results visualization
   - Results loading and merging
   - Data formatting for visualization
   - Plot generation

The evaluation can be launched with multi-GPU support using PyTorch's distributed module:

```
python -m torch.distributed.launch --nproc_per_node=NUM_GPUS_YOU_HAVE pararel_evaluate.py
```

Each GPU process saves its results separately, and these results are combined during visualization.

Sources: [pararel_evaluate.py:1-222](), [plot_pararel_results.py:1-106]()

---

# Page: Visualization and Results

# Visualization and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bert_base_uncased_neurons/bert-base-uncased_pararel_results_0.json](bert_base_uncased_neurons/bert-base-uncased_pararel_results_0.json)
- [bert_base_uncased_neurons/bert-base-uncased_pararel_results_1.json](bert_base_uncased_neurons/bert-base-uncased_pararel_results_1.json)
- [plot_pararel_results.py](plot_pararel_results.py)

</details>



This page explains how the knowledge neuron system visualizes and interprets the results of knowledge neuron identification and manipulation experiments. It focuses on the process of transforming raw experimental data into meaningful visualizations that demonstrate the impact of manipulating knowledge neurons in language models.

For information about the evaluation process itself, see [Evaluation Process](#3.2).

## Results Data Structure

The knowledge neurons system stores experiment results in structured JSON files. These files contain detailed information about both suppression and enhancement experiments, comparing the effects on related facts (those that should be affected by manipulating identified neurons) versus unrelated facts (control cases).

Each result record contains:

```
{
    "uuid": {
        "suppression": {
            "related": {
                "pct_change": [...],
                "correct_before": [...],
                "correct_after": [...],
                "n_prompts": N
            },
            "unrelated": { ... }
        },
        "enhancement": {
            "related": { ... },
            "unrelated": { ... }
        },
        "n_refined_neurons": N,
        "n_unrelated_neurons": N,
        "relation_name": "P39"
    }
}
```

The `pct_change` arrays contain the percentage changes in probability of the correct answer for each prompt after neuron manipulation. Negative values in suppression experiments indicate successful knowledge suppression.

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_results_0.json:1-65](), [bert_base_uncased_neurons/bert-base-uncased_pararel_results_1.json:1-65]()

## Data Processing Pipeline

The results visualization process follows a pipeline that transforms raw experimental data into interpretable visualizations:

```mermaid
flowchart LR
    JSON["JSON Results Files"] --> LoadData["Load Results Data"]
    LoadData --> FormatSupp["Format Suppression Data"]
    LoadData --> FormatEnh["Format Enhancement Data"]
    FormatSupp --> PlotSupp["Plot Suppression Results"]
    FormatEnh --> PlotEnh["Plot Enhancement Results"]
    PlotSupp --> OutputSupp["Suppression Visualization"]
    PlotEnh --> OutputEnh["Enhancement Visualization"]
```

The system processes multiple JSON result files, aggregating the data by relation type (e.g., "P39") and experiment type (suppression vs. enhancement).

Sources: [plot_pararel_results.py:86-106]()

## Data Formatting

The `format_data` function transforms raw experiment results into a format suitable for visualization. This process involves:

1. Organizing data by relation name
2. Averaging percentage changes across multiple prompts
3. Distinguishing between related and unrelated fact manipulations
4. Converting to a pandas DataFrame structure for visualization

```mermaid
flowchart TD
    subgraph "format_data Function"
        A["Raw JSON Data"] --> B["Group by Relation"]
        B --> C["Calculate Averages"]
        C --> D["Create DataFrame Structure"]
        D --> E["Return Formatted Data"]
    end
```

The function handles both suppression and enhancement data, using the `key` parameter to specify which experiment type to process.

Sources: [plot_pararel_results.py:12-65]()

## Visualization Methods

The system uses Seaborn to create bar plots that visualize the results of knowledge neuron manipulation experiments. The `plot_data` function generates these visualizations with the following characteristics:

- Bar plots showing percentage changes in probability
- Grouped by relation name
- Comparing related vs. unrelated facts
- Different visualizations for suppression and enhancement experiments

```mermaid
flowchart TD
    subgraph "plot_data Function"
        A["Formatted Data"] --> B["Configure Seaborn"]
        B --> C["Create Grouped Bar Plot"]
        C --> D["Set Labels & Title"]
        D --> E["Save Visualization"]
    end
```

The plotting function uses Seaborn's `catplot` with the "bar" kind to create grouped bar plots that make it easy to compare the effects of neuron manipulation between related and unrelated facts across different relation types.

Sources: [plot_pararel_results.py:67-84]()

## Result Interpretation Framework

The visualizations produced by the system allow for the following key interpretations:

| Metric | Suppression | Enhancement |
|--------|-------------|-------------|
| Related facts | Large negative percentage changes indicate successful suppression | Large positive percentage changes indicate successful enhancement |
| Unrelated facts | Small or no changes indicate specificity | Small or no changes indicate specificity |
| Difference between related/unrelated | Larger differences indicate higher neuron specificity | Larger differences indicate higher neuron specificity |

For effective knowledge neurons, we expect to see:
1. Strong suppression of related facts when neurons are suppressed
2. Strong enhancement of related facts when neurons are enhanced
3. Minimal effect on unrelated facts in both cases

Sources: [plot_pararel_results.py:56-65](), [bert_base_uncased_neurons/bert-base-uncased_pararel_results_0.json:66-126]()

## Complete Visualization System

The entire visualization system can be represented as follows:

```mermaid
graph TD
    subgraph "Data Sources"
        JSON1["Results JSON Files"]
        PARAM["Experiment Parameters"]
    end

    subgraph "Processing Components"
        LOAD["load_results"]
        FORMAT["format_data"]
        PLOT["plot_data"]
    end

    subgraph "Outputs"
        SUPP["Suppression Plots"]
        ENH["Enhancement Plots"]
    end

    JSON1 --> LOAD
    LOAD --> FORMAT
    PARAM --> FORMAT
    FORMAT --> |"suppression_data"| PLOT
    FORMAT --> |"enhancement_data"| PLOT
    PLOT --> SUPP
    PLOT --> ENH

    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class LOAD,FORMAT,PLOT component;
```

The system processes data from:
- Multiple JSON results files in the specified directory
- Experiment parameters (suppression or enhancement)

And produces:
- Visualization of suppression effects across relations
- Visualization of enhancement effects across relations

Sources: [plot_pararel_results.py:86-106]()

## Example Results Interpretation

When interpreting the visualization outputs, the key patterns to look for are:

1. **Successful suppression**: Large negative percentage changes for related facts in suppression experiments, with minimal changes to unrelated facts
2. **Successful enhancement**: Large positive percentage changes for related facts in enhancement experiments, with minimal changes to unrelated facts
3. **Relation-specific patterns**: Some relations may show stronger effects than others, indicating which types of knowledge are more localized in specific neurons

Here's a table showing typical expected patterns in effective results:

| Result Pattern | Interpretation |
|----------------|---------------|
| Related facts show ~80-95% reduction in probability during suppression | Knowledge is strongly localized in the identified neurons |
| Unrelated facts show <10% change during suppression | Neurons are specific to the target knowledge |
| Related facts show >100% increase in probability during enhancement | Enhancing neurons significantly amplifies the target knowledge |
| Success rate of correct answers increases after enhancement | Enhancement improves model's factual recall |

The magnitude of these effects varies by relation type, model architecture, and specific facts being tested.

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_results_0.json:65-126](), [bert_base_uncased_neurons/bert-base-uncased_pararel_results_1.json:65-126]()

## Code Implementation Details

The visualization code is implemented in `plot_pararel_results.py` with three main components:

1. **Data formatting**: The `format_data` function transforms raw experimental results into a structured format suitable for visualization
2. **Data visualization**: The `plot_data` function creates bar plots using Seaborn
3. **Main workflow**: The script loads results, formats them for both suppression and enhancement experiments, and generates visualizations

Here's how the main workflow functions:

```mermaid
sequenceDiagram
    participant Main as Main Script
    participant Files as Result Files
    participant Format as format_data
    participant Plot as plot_data
    
    Main->>Files: Load multiple result files
    Files-->>Main: Return aggregated results
    Main->>Format: Process suppression data
    Format-->>Main: Return formatted data
    Main->>Plot: Create suppression visualization
    Plot-->>Main: Save "suppress.png"
    Main->>Format: Process enhancement data
    Format-->>Main: Return formatted data
    Main->>Plot: Create enhancement visualization
    Plot-->>Main: Save "enhance.png"
```

The visualization pipeline is designed to work with results from multiple experiments, aggregating them to provide a comprehensive view of the effects of knowledge neuron manipulation.

Sources: [plot_pararel_results.py:86-106]()

## Practical Applications of Results

The visualizations produced by this system serve several practical purposes:

1. **Validating knowledge neuron identification**: Effective knowledge neurons should show significant effects when manipulated
2. **Comparing manipulation methods**: The relative effectiveness of suppression vs. enhancement can be assessed
3. **Analyzing knowledge localization**: Different types of knowledge (relations) may show different degrees of localization
4. **Model debugging**: Understanding when and why manipulations fail to have the expected effects

These visualizations provide empirical evidence for the core hypothesis of the knowledge neurons project: that factual knowledge in language models can be localized to specific neurons whose manipulation predictably affects the model's behavior.

Sources: [plot_pararel_results.py:1-3]()

---

# Page: System Architecture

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

# Page: Model Support

# Model Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [knowledge_neurons/__init__.py](knowledge_neurons/__init__.py)

</details>



This page documents the transformer model architectures supported by the knowledge-neurons system and how they are initialized and managed within the framework. For information on how to use these models for knowledge neuron identification and manipulation, see [Knowledge Neuron Identification](#2.1) and [Knowledge Manipulation Methods](#2.2).

## Supported Model Architectures

The knowledge-neurons system currently supports three main families of transformer models, all accessible through the Hugging Face Transformers library.

```mermaid
graph TD
    subgraph "Supported Model Architectures"
        root["knowledge-neurons"]
        root --> bert["BERT Models"]
        root --> gpt2["GPT-2 Models"]
        root --> gptneo["GPT-Neo Models"]
        
        bert --> bert1["bert-base-uncased"]
        bert --> bert2["bert-base-multilingual-uncased"]
        
        gpt2 --> gpt2_std["gpt2"]
        
        gptneo --> neo1["EleutherAI/gpt-neo-125M"]
        gptneo --> neo2["EleutherAI/gpt-neo-1.3B"]
        gptneo --> neo3["EleutherAI/gpt-neo-2.7B"]
    end
```

Sources: [README.md:7-16](), [knowledge_neurons/__init__.py:11-18]()

The system recognizes models through predefined lists:

| Model Family | Models Included |
|--------------|-----------------|
| BERT Models | bert-base-uncased, bert-base-multilingual-uncased |
| GPT-2 Models | gpt2 |
| GPT-Neo Models | EleutherAI/gpt-neo-125M, EleutherAI/gpt-neo-1.3B, EleutherAI/gpt-neo-2.7B |

Sources: [knowledge_neurons/__init__.py:11-18]()

## Model Initialization Process

The system provides a utility function `initialize_model_and_tokenizer()` which handles the initialization of models and their corresponding tokenizers. This function serves as the entry point for loading any supported model.

```mermaid
flowchart TD
    start["initialize_model_and_tokenizer(model_name)"] --> check{"Check model type"}
    
    check -->|"BERT_MODELS"| bert["Initialize BERT components"]
    check -->|"GPT2_MODELS"| gpt2["Initialize GPT-2 components"]
    check -->|"GPT_NEO_MODELS"| gptneo["Initialize GPT-Neo components"]
    check -->|"Unsupported"| error["Raise ValueError"]
    
    bert --> berttok["BertTokenizer.from_pretrained()"]
    bert --> bertmodel["BertLMHeadModel.from_pretrained()"]
    
    gpt2 --> gpt2tok["GPT2Tokenizer.from_pretrained()"]
    gpt2 --> gpt2model["GPT2LMHeadModel.from_pretrained()"]
    
    gptneo --> gpt2tok2["GPT2Tokenizer.from_pretrained()"]
    gptneo --> gptneomodel["GPTNeoForCausalLM.from_pretrained()"]
    
    berttok --> eval["Set model.eval()"]
    bertmodel --> eval
    gpt2tok --> eval
    gpt2model --> eval
    gpt2tok2 --> eval
    gptneomodel --> eval
    
    eval --> return["Return model, tokenizer"]
```

Sources: [knowledge_neurons/__init__.py:21-36]()

The initialization process involves:

1. Identifying the model type based on the provided model name
2. Loading the appropriate tokenizer class from Hugging Face
3. Loading the appropriate model class from Hugging Face
4. Setting the model to evaluation mode
5. Returning both the model and tokenizer objects

## Model Type Detection

The system provides a utility function `model_type()` to determine the architecture family of a given model name. This function is used throughout the codebase to apply model-specific processing.

```mermaid
flowchart TD
    start["model_type(model_name)"] --> check{"Check model name"}
    
    check -->|"BERT_MODELS"| bert["Return 'bert'"]
    check -->|"GPT2_MODELS"| gpt2["Return 'gpt2'"]
    check -->|"GPT_NEO_MODELS"| gptneo["Return 'gpt_neo'"]
    check -->|"Unsupported"| error["Raise ValueError"]
```

Sources: [knowledge_neurons/__init__.py:39-47]()

## Model-Specific Processing

Different model architectures require different handling approaches for knowledge neuron identification and manipulation:

### BERT Models vs. GPT Models

```mermaid
graph TD
    subgraph "Model-Specific Processing"
        root["KnowledgeNeurons Class"]
        
        root --> bert_process["BERT Processing"]
        root --> gpt_process["GPT Processing (GPT-2/Neo)"]
        
        bert_process --> bert_mask["Uses [MASK] token position"]
        bert_process --> bert_gt["Ground truth expected at mask"]
        bert_process --> bert_tok["Single token ground truths"]
        
        gpt_process --> gpt_last["Uses last position in prompt"]
        gpt_process --> gpt_gt["Ground truth follows prompt"]
        gpt_process --> gpt_multi["Handles multi-token ground truths"]
        gpt_process --> gpt_ig["Takes mean of IGs across tokens"]
    end
```

Sources: [README.md:119-123]()

Key differences in processing:

1. **BERT Models**:
   - Rely on the `[MASK]` token position for evaluation
   - The ground truth is expected to be what the masked token should be
   - Currently limited to single-token ground truths

2. **GPT Models (GPT-2 and GPT-Neo)**:
   - Use the last position in the prompt for evaluation
   - The ground truth is expected to immediately follow the prompt
   - Can handle multi-token ground truths
   - For multi-token ground truths, integrated gradients are calculated for each token position and averaged

## Integration with Knowledge Neurons System

Models are integrated into the KnowledgeNeurons class which provides the interface for identifying and manipulating knowledge neurons.

```mermaid
graph TD
    subgraph "System Integration"
        init["initialize_model_and_tokenizer(model_name)"] --> model["model"]
        init --> tokenizer["tokenizer"]
        
        model_name --> model_type["model_type(model_name)"]
        
        model --> kn["KnowledgeNeurons"]
        tokenizer --> kn
        model_type --> kn
        
        kn --> identify["Knowledge Neuron Identification"]
        kn --> manipulate["Knowledge Manipulation"]
        
        identify --> coarse["get_coarse_neurons()"]
        identify --> refined["get_refined_neurons()"]
        
        manipulate --> suppress["suppress_knowledge()"]
        manipulate --> enhance["enhance_knowledge()"]
        manipulate --> erase["erase_knowledge()"]
        manipulate --> edit["edit_knowledge()"]
    end
```

Sources: [README.md:41-72](), [knowledge_neurons/__init__.py:1-8]()

## Adding Support for New Models

To add support for a new model architecture:

1. Add the model name to the appropriate model list in `knowledge_neurons/__init__.py`
2. Update the `initialize_model_and_tokenizer()` function to handle the new model type
3. Update the `model_type()` function to correctly identify the new model
4. Ensure the KnowledgeNeurons class can properly handle the model's architecture specifics

## Model Support Limitations and Future Work

Current limitations in model support include:

- BERT models only support single-token ground truths
- There's no standardized evaluation dataset for GPT-like models in the current codebase

Future work planned includes:

- Adding support for multiple masked tokens in BERT models
- Finding appropriate datasets for evaluating knowledge neurons in GPT models
- Adding support for other BERT variants (large models, multilingual models)

Sources: [README.md:147-154]()

## Usage Example

The model support system is designed to be simple to use. Here's the basic initialization pattern:

```python
from knowledge_neurons import KnowledgeNeurons, initialize_model_and_tokenizer, model_type

MODEL_NAME = "bert-base-uncased"

# Setup model & tokenizer
model, tokenizer = initialize_model_and_tokenizer(MODEL_NAME)

# Initialize the knowledge neuron wrapper
kn = KnowledgeNeurons(model, tokenizer, model_type=model_type(MODEL_NAME))
```

Sources: [README.md:41-71]()

This setup pattern applies uniformly across all supported model architectures, providing a consistent interface regardless of the underlying model type.

---

# Page: Neuron Patching System

# Neuron Patching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [knowledge_neurons/knowledge_neurons.py](knowledge_neurons/knowledge_neurons.py)
- [knowledge_neurons/patch.py](knowledge_neurons/patch.py)

</details>



## Purpose and Scope

The Neuron Patching System is the core mechanism that enables manipulation of neural network activations and weights in the knowledge-neurons framework. This document explains the architecture and implementation of the patching system that powers knowledge manipulation methods like suppression, enhancement, erasure, and editing. For information about how knowledge neurons are identified, see [Knowledge Neuron Identification](#2.1).

## System Overview

The Neuron Patching System provides two primary capabilities:

1. **Activation Modification**: Temporarily alters neuron activations during inference without changing model weights
2. **Weight Modification**: Directly modifies model weights to permanently change model behavior

```mermaid
graph TD
    subgraph "Patching Mechanisms"
        AM["Activation Modification"] --> |"Temporary Changes"| S["Suppress Knowledge\n(Zero Activations)"]
        AM --> |"Temporary Changes"| E["Enhance Knowledge\n(Amplify Activations)"]
        
        WM["Weight Modification"] --> |"Permanent Changes"| ER["Erase Knowledge\n(Zero Weights)"]
        WM --> |"Permanent Changes"| ED["Edit Knowledge\n(Modify Weights)"]
    end
    
    subgraph "Implementation Components"
        P["Patch Class"] --- PF["patch_ff_layer()"]
        P --- UF["unpatch_ff_layer()"]
        P --- UFS["unpatch_ff_layers()"]
    end
    
    AM --> P
    WM --> |"Direct Weight Access"| MOD["Model FF Layer Weights"]
```

Sources: [knowledge_neurons/patch.py:98-137](), [knowledge_neurons/knowledge_neurons.py:570-832]()

## Core Components

### Patch Class

The `Patch` class is a PyTorch module that wraps an existing feedforward layer and modifies its output during the forward pass:

```mermaid
classDiagram
    class "Patch" {
        +nn.Module ff_layer
        +int mask_idx
        +Tensor replacement_activations
        +List target_positions
        +str mode
        +float enhance_value
        +forward(x: Tensor) Tensor
    }
    
    "Patch" --|> "nn.Module"
```

The `Patch` class supports three operating modes:
- **replace**: Completely replaces activations with provided values
- **suppress**: Sets specified neuron activations to zero
- **enhance**: Multiplies specified neuron activations by a factor (default: 2.0)

Sources: [knowledge_neurons/patch.py:98-137]()

### Patching Functions

The system provides key functions for applying and removing patches:

| Function | Purpose |
|----------|---------|
| `patch_ff_layer` | Replaces a feedforward layer with a `Patch` instance |
| `unpatch_ff_layer` | Restores the original feedforward layer |
| `unpatch_ff_layers` | Unpatches multiple layers at once |

Sources: [knowledge_neurons/patch.py:140-253]()

## Activation Modification Workflow

The activation modification process follows this sequence:

```mermaid
sequenceDiagram
    participant Client
    participant "KnowledgeNeurons" as KN
    participant "Model Layers" as Model
    participant "Patch" as P
    
    Client->>KN: "suppress_knowledge() or enhance_knowledge()"
    KN->>KN: "modify_activations()"
    KN->>Model: "Get baseline prediction"
    
    KN->>Model: "patch_ff_layer(mode='suppress'|'enhance', neurons=...)"
    Model->>P: "Replace layers with Patch instances"
    
    KN->>Model: "Run forward pass with patched model"
    Model->>P: "Forward through patched layers"
    P->>P: "Modify activations during forward pass"
    
    KN->>KN: "Compare with baseline prediction"
    KN->>Client: "Return results dictionary"
    
    alt If undo_modification=True
        KN->>Model: "unpatch_ff_layers()"
        Model->>Model: "Restore original layers"
    end
```

Sources: [knowledge_neurons/knowledge_neurons.py:570-681]()

## Weight Modification Workflow

The weight modification process modifies the weights directly:

```mermaid
sequenceDiagram
    participant Client
    participant "KnowledgeNeurons" as KN
    participant "Model" as Model
    
    Client->>KN: "edit_knowledge() or erase_knowledge()"
    KN->>KN: "modify_weights()"
    KN->>Model: "Get baseline prediction"
    
    KN->>Model: "Get word embeddings"
    KN->>Model: "Get output feedforward weights"
    
    alt mode='edit'
        KN->>Model: "Subtract original embedding * 2"
        KN->>Model: "Add target embedding * 2"
    else mode='erase'
        KN->>Model: "Set weights to zero or UNK"
    end
    
    KN->>Model: "Run forward pass with modified weights"
    KN->>KN: "Compare with baseline prediction"
    KN->>Client: "Return results dictionary"
    
    alt If undo_modification=True
        KN->>Model: "Restore original weights"
    end
```

Sources: [knowledge_neurons/knowledge_neurons.py:683-832]()

## Code Implementation

### Patch Application

The `patch_ff_layer` function replaces a feedforward layer with a patched version that intercepts the forward pass:

```python
def patch_ff_layer(model, mask_idx, layer_idx=None, replacement_activations=None, 
                  mode="replace", transformer_layers_attr="bert.encoder.layer", 
                  ff_attrs="intermediate", neurons=None):
    # Get transformer layers
    # Replace original layer with Patch instance
```

When patching for suppression or enhancement, the function groups neurons by layer and applies patches to each layer:

```python
neurons_dict = collections.defaultdict(list)
for neuron in neurons:
    layer_idx, pos = neuron
    neurons_dict[layer_idx].append(pos)
for layer_idx, positions in neurons_dict.items():
    # Get layer
    # Apply patch to layer with target positions
```

Sources: [knowledge_neurons/patch.py:140-208]()

### Activation Modification

The `modify_activations` method wraps the patching process:

1. Get baseline prediction
2. Patch specified neurons with the chosen mode
3. Get prediction with patched model
4. Compare with baseline
5. Optionally unpatch the model

Sources: [knowledge_neurons/knowledge_neurons.py:570-638]()

### Weight Modification

The `modify_weights` method directly changes weights without using the `Patch` class:

```python
# For each neuron to modify
for layer_idx, position in neurons:
    output_ff_weights = self._get_output_ff_layer(layer_idx)
    # Store original weights
    if mode == "edit":
        # Subtract original embedding and add target embedding
    else:
        # Set weights to erase_value
```

Sources: [knowledge_neurons/knowledge_neurons.py:683-796]()

## Model Support

The patching system is designed to work with different transformer architectures:

| Model Type | Transformer Layers | Input FF | Output FF |
|------------|-------------------|----------|-----------|
| BERT | `bert.encoder.layer` | `intermediate` | `output.dense.weight` |
| GPT-2/Neo | `transformer.h` | `mlp.c_fc` | `mlp.c_proj.weight` |

The system handles differences in model architectures by configuring path attributes during initialization.

Sources: [knowledge_neurons/knowledge_neurons.py:38-50]()

## Usage Examples

### Suppress Knowledge

```python
# Initialize KnowledgeNeurons
kn = KnowledgeNeurons(model, tokenizer)

# Get neurons for a specific fact
neurons = kn.get_refined_neurons(prompts, ground_truth)

# Suppress these neurons
results, unpatch_fn = kn.suppress_knowledge(
    prompt="The capital of France is [MASK].",
    ground_truth="Paris",
    neurons=neurons
)

# Check the effect
print(f"Before: {results['before']['gt_prob']}")
print(f"After: {results['after']['gt_prob']}")

# If undo_modification=False was used, unpatch manually
# unpatch_fn()
```

Sources: [knowledge_neurons/knowledge_neurons.py:641-659]()

### Edit Knowledge

```python
# Edit a fact (e.g., change "Paris" to "Rome")
results, unpatch_fn = kn.edit_knowledge(
    prompt="The capital of France is [MASK].",
    target="Rome",
    neurons=neurons
)

# Check the edited output
print(f"New completion: {results['after']['argmax_completion']}")
```

Sources: [knowledge_neurons/knowledge_neurons.py:798-813]()

## Technical Notes

1. Activation modification is **temporary** and only affects the current forward pass
2. Weight modification is **persistent** until explicitly reverted
3. The system supports both BERT-style masked LMs and GPT-style autoregressive models
4. For autoregressive models, the system can handle multi-token completions

Sources: [knowledge_neurons/knowledge_neurons.py:91-135](), [knowledge_neurons/knowledge_neurons.py:724-765]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/multilingual.py](examples/multilingual.py)
- [tests/tests.py](tests/tests.py)

</details>



This page provides practical examples of how to use the knowledge-neurons library for identifying and manipulating knowledge neurons in various transformer models. It demonstrates the basic workflows for different model types and showcases key functionalities of the KnowledgeNeurons class. For deeper understanding of the underlying concepts, see [Core Concepts](#2) and [Knowledge Neuron Identification](#2.1).

## Basic Usage Workflow

The knowledge-neurons library follows a consistent workflow pattern regardless of model type:

1. Initialize the model and tokenizer
2. Create a KnowledgeNeurons instance
3. Identify knowledge neurons (coarse or refined)
4. Manipulate knowledge using various methods

The following diagram illustrates this workflow:

```mermaid
flowchart TD
    subgraph "Setup"
        A["initialize_model_and_tokenizer()"] --> B["model, tokenizer"]
        B --> C["KnowledgeNeurons()"]
    end
    
    subgraph "Neuron Identification"
        C --> D["get_coarse_neurons()"]
        C --> E["get_refined_neurons()"]
        D --> E
    end
    
    subgraph "Knowledge Manipulation"
        E --> F["suppress_knowledge()"]
        E --> G["enhance_knowledge()"]
        E --> H["erase_knowledge()"]
        E --> I["edit_knowledge()"]
    end
    
    F --> J["results_dict, unpatch_fn"]
    G --> J
    H --> J
    I --> J
```

Sources: [README.md:42-116]()

## BERT Model Example

Here's a complete example using a BERT model to identify and manipulate knowledge about Paris being the capital of France:

```mermaid
sequenceDiagram
    participant User
    participant Model as "KnowledgeNeurons"
    participant BERT as "bert-base-uncased"
    
    User->>Model: initialize_model_and_tokenizer("bert-base-uncased")
    Model->>BERT: Load model and tokenizer
    BERT-->>Model: Return initialized model
    Model-->>User: model, tokenizer
    
    User->>Model: KnowledgeNeurons(model, tokenizer, model_type="bert")
    Model-->>User: kn instance
    
    User->>Model: get_refined_neurons(TEXTS, "paris", p=0.5)
    Note over Model: Find neurons across multiple prompts<br>about Paris being capital of France
    Model-->>User: refined_neurons
    
    User->>Model: suppress_knowledge(TEXT, "paris", refined_neurons)
    Model->>BERT: Modify neuron activations (zero them)
    BERT-->>Model: Modified prediction probabilities
    Model-->>User: results_dict, unpatch_fn
    
    User->>Model: enhance_knowledge(TEXT, "paris", refined_neurons)
    Model->>BERT: Amplify neuron activations
    BERT-->>Model: Modified prediction probabilities
    Model-->>User: results_dict, unpatch_fn
    
    User->>Model: edit_knowledge(TEXT, "london", refined_neurons)
    Note over Model: Change fact: Paris→London
    Model->>BERT: Modify output weights
    BERT-->>Model: Modified prediction probabilities
    Model-->>User: results_dict, unpatch_fn
```

Sources: [README.md:42-117](), [tests/tests.py:88-165]()

### Key Parameters

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `steps` | Number of steps in integrated gradients | 20-50 |
| `batch_size` | Batch size for processing | 10-20 |
| `p` | Sharing threshold for refined neurons | 0.5-0.7 |
| `coarse_adaptive_threshold` | Threshold for coarse neuron selection | 0.3-0.5 |
| `coarse_percentile` | Alternative threshold method (percentile) | 99.5-99.9 |

Sources: [README.md:64-65](), [tests/tests.py:14-16](), [tests/tests.py:94-96]()

## GPT Model Example

Working with GPT-style models requires a slightly different approach than BERT models:

```mermaid
flowchart LR
    subgraph "BERT Models"
        BM1["Input: '[MASK] is the capital of France'"]
        BM2["Position: MASK token position"]
        BM3["Ground truth: 'paris' (single token)"]
    end
    
    subgraph "GPT Models"
        GM1["Input: 'The capital of France is'"]
        GM2["Position: Last token position"]
        GM3["Ground truth: ' Paris' (space+token)"]
        GM4["Multiple token handling"]
    end
    
    BM1 --> KN["KnowledgeNeurons"]
    BM2 --> KN
    BM3 --> KN
    
    GM1 --> KN
    GM2 --> KN
    GM3 --> KN
    GM4 --> KN
    
    KN --> F["get_refined_neurons()"]
    F --> M["Knowledge Manipulation"]
```

Sources: [README.md:119-123](), [tests/tests.py:9-11]()

### GPT Example Code Structure

GPT models follow the same overall workflow but with prompt structures adapted for autoregressive models:

1. Prompts end right before the expected completion
2. Ground truth often starts with a space (due to tokenization)
3. For multi-token ground truths, integrated gradients are computed multiple times

Sources: [tests/tests.py:10-21](), [README.md:119-123]()

## Multilingual Models

The library supports multilingual models, allowing you to analyze how knowledge is encoded across different languages:

```mermaid
flowchart TD
    subgraph "Input Prompts"
        EP["English Prompts"]
        FP["French Prompts"]
    end
    
    subgraph "Neuron Identification"
        EP --> ENG["get_refined_neurons(ENG_TEXTS)"]
        FP --> FR["get_refined_neurons(FRENCH_TEXTS)"]
        EP --> BOTH["get_refined_neurons(ENG_TEXTS + FRENCH_TEXTS)"]
        FP --> BOTH
    end
    
    subgraph "Analysis"
        ENG --> EN["English Neurons"]
        FR --> FN["French Neurons"]
        BOTH --> BN["Shared Neurons"]
        
        EN --> COMP["Compare Neurons"]
        FN --> COMP
        COMP --> SHARED["Find Shared Neurons"]
    end
    
    subgraph "Cross-Language Testing"
        EN --> TEST["Test French Neurons on English Prompt"]
        FN --> TEST
    end
```

Sources: [examples/multilingual.py:40-67](), [examples/multilingual.py:93-98]()

### Multilingual Example

This example shows how to identify and compare knowledge neurons across English and French texts:

1. Initialize the multilingual model
2. Find neurons for English prompts about Paris
3. Find neurons for French prompts about Paris
4. Find neurons across all prompts
5. Compare the neurons across languages
6. Test cross-language neuron manipulation

Sources: [examples/multilingual.py:14-67](), [tests/tests.py:172-227]()

## Knowledge Manipulation Methods

The library offers four main methods for manipulating knowledge neurons:

```mermaid
flowchart LR
    subgraph "KnowledgeNeurons Methods"
        direction TB
        IN["Identified Neurons"] --> M1
        IN --> M2
        IN --> M3
        IN --> M4
        
        M1["suppress_knowledge()"]
        M2["enhance_knowledge()"]
        M3["erase_knowledge()"]
        M4["edit_knowledge()"]
    end
    
    subgraph "Implementation"
        M1 --> I1["modify_activations(mode='suppress')"]
        M2 --> I2["modify_activations(mode='enhance')"]
        M3 --> I3["modify_weights(mode='erase')"]
        M4 --> I4["modify_weights(mode='edit')"]
    end
    
    subgraph "Effect"
        I1 --> E1["Zero out activations (temporary)"]
        I2 --> E2["Amplify activations (temporary)"]
        I3 --> E3["Zero out weights (permanent)"]
        I4 --> E4["Replace weights (permanent)"]
    end
    
    subgraph "Result"
        E1 --> R1["Decreased probability of fact"]
        E2 --> R2["Increased probability of fact"]
        E3 --> R3["Fact erased from model"]
        E4 --> R4["Fact replaced with new one"]
    end
```

Sources: [README.md:84-116](), [tests/tests.py:44-165]()

### Method Comparisons

| Method | Effect Duration | Implementation | Common Use Case |
|--------|----------------|----------------|-----------------|
| `suppress_knowledge` | Temporary | Sets activations to 0 | Testing neuron influence |
| `enhance_knowledge` | Temporary | Amplifies activations | Boosting fact recall |
| `erase_knowledge` | Permanent | Zeroes weights | Removing knowledge |
| `edit_knowledge` | Permanent | Replaces weights | Changing factual associations |

Each method returns a dictionary with results and an `unpatch_fn` function that can be used to revert temporary modifications.

Sources: [README.md:84-116](), [tests/tests.py:44-165]()

## Complete Usage Examples

Here are complete examples for each model type:

### BERT Example

```python
# Basic setup
MODEL_NAME = "bert-base-uncased"
TEXTS = [
    "Sarah was visiting [MASK], the capital of france",
    "The capital of france is [MASK]",
    "[MASK] is the capital of france",
    # Additional prompts expressing the same fact
]
GROUND_TRUTH = "paris"

# Initialize
model, tokenizer = initialize_model_and_tokenizer(MODEL_NAME)
kn = KnowledgeNeurons(model, tokenizer, model_type="bert")

# Find neurons
refined_neurons = kn.get_refined_neurons(
    TEXTS,
    GROUND_TRUTH,
    p=0.5,
    batch_size=20,
    steps=20,
    coarse_adaptive_threshold=0.3,
)

# Manipulate knowledge
results_dict, unpatch_fn = kn.suppress_knowledge(TEXTS[0], GROUND_TRUTH, refined_neurons)
```

Sources: [README.md:46-91](), [tests/tests.py:89-130]()

### GPT Example

```python
# Basic setup
MODEL_NAME = "gpt2"
TEXT = "Q: What is the capital of France?\nA: The capital of France is"
GROUND_TRUTH = " Paris"  # Note the space before Paris
TEXTS = [
    "The capital of france is",
    "Q: What is the capital of france?\nA:",
    # Additional prompts expressing the same fact
]

# Initialize
model, tokenizer = initialize_model_and_tokenizer(MODEL_NAME)
kn = KnowledgeNeurons(model, tokenizer, model_type="gpt2")

# Find neurons
refined_neurons = kn.get_refined_neurons(
    TEXTS,
    GROUND_TRUTH,
    p=0.6,
    batch_size=10,
    steps=20,
    coarse_percentile=99.7,
)

# Manipulate knowledge
results_dict, unpatch_fn = kn.suppress_knowledge(TEXT, GROUND_TRUTH, refined_neurons)
```

Sources: [tests/tests.py:9-47]()

### Multilingual Example

```python
# Basic setup
MODEL_NAME = "bert-base-multilingual-uncased"
ENG_TEXTS = [
    "Sarah was visiting [MASK], the capital of france",
    # Additional English prompts
]
FRENCH_TEXTS = [
    "Sarah visitait [MASK], la capitale de la france",
    # Additional French prompts
]
GROUND_TRUTH = "paris"

# Initialize
model, tokenizer = initialize_model_and_tokenizer(MODEL_NAME)
kn = KnowledgeNeurons(model, tokenizer)

# Find neurons in different languages
refined_neurons_eng = kn.get_refined_neurons(ENG_TEXTS, GROUND_TRUTH, p=0.5)
refined_neurons_fr = kn.get_refined_neurons(FRENCH_TEXTS, GROUND_TRUTH, p=0.5)

# Find shared neurons
shared_neurons = [n for n in refined_neurons_eng if n in refined_neurons_fr]
print("Shared neurons:", len(shared_neurons))

# Cross-language testing
results_dict, unpatch_fn = kn.suppress_knowledge(
    ENG_TEXTS[0], GROUND_TRUTH, refined_neurons_fr
)
```

Sources: [examples/multilingual.py:8-98](), [tests/tests.py:172-227]()

## Testing Random Neurons

It's often useful to compare the effects of manipulating identified knowledge neurons against random neurons:

```python
# Generate random neurons
random_neurons = [
    [
        random.randint(0, kn.n_layers() - 1),
        random.randint(0, kn.intermediate_size() - 1),
    ]
    for i in range(len(refined_neurons))
]

# Test random neurons
results_dict, unpatch_fn = kn.suppress_knowledge(TEXT, GROUND_TRUTH, random_neurons)
```

This comparison helps validate that the identified neurons are indeed responsible for the factual knowledge, rather than the effect being due to general network disruption.

Sources: [tests/tests.py:49-57](), [tests/tests.py:132-140](), [examples/multilingual.py:74-84]()

## Testing Unrelated Facts

To verify specificity, you can also test the effect of manipulating neurons on unrelated facts:

```python
# Test on unrelated fact
results_dict, unpatch_fn = kn.suppress_knowledge(
    "[MASK] is the official language of the solomon islands",
    "english",
    refined_neurons,
)
```

This helps demonstrate that the identified neurons are specific to the targeted knowledge rather than affecting general language capabilities.

Sources: [tests/tests.py:59-64](), [tests/tests.py:142-147](), [examples/multilingual.py:86-91]()

---

# Page: Multilingual Knowledge Neurons

# Multilingual Knowledge Neurons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/multilingual.py](examples/multilingual.py)
- [tests/tests.py](tests/tests.py)

</details>



## Purpose and Scope

This document explains how knowledge neurons operate across different languages using multilingual models in the knowledge-neurons library. It covers the identification, analysis, and manipulation of knowledge neurons for facts expressed in multiple languages. For information about basic knowledge neuron identification techniques, see [Knowledge Neuron Identification](#2.1). For details on manipulation methods, see [Knowledge Manipulation Methods](#2.2).

## Introduction to Multilingual Knowledge Neurons

Multilingual knowledge neurons are neurons within transformer models that encode factual information across language boundaries. The knowledge-neurons library supports identifying and manipulating these neurons in multilingual models, allowing researchers to investigate how factual knowledge is represented across different languages within the same neural network.

The primary question explored is: are the same neurons responsible for representing a specific fact (e.g., "Paris is the capital of France") regardless of the language in which the fact is expressed?

Sources: [examples/multilingual.py:1-108](), [tests/tests.py:171-275]()

## Supported Models

The library's multilingual capabilities have been tested with:

- `bert-base-multilingual-uncased`: A BERT model trained on 102 languages with shared WordPiece vocabulary

Other multilingual models from the Hugging Face Transformers library may also work but haven't been explicitly tested.

Sources: [examples/multilingual.py:8](), [tests/tests.py:172]()

## Multilingual Knowledge Neuron Workflow

### Multilingual Knowledge Neuron Identification Process

```mermaid
flowchart TD
    A["Initialize Multilingual Model"] --> B["Define Prompts in Multiple Languages"]
    B --> C["Identify Neurons for Each Language"]
    B --> D["Identify Neurons for Combined Languages"]
    C --> E["Compare Neurons Across Languages"]
    D --> E
    E --> F["Analyze Shared Neurons"]
    F --> G["Manipulate Knowledge Using Identified Neurons"]
    G --> H["Test Cross-Lingual Transfer"]

    subgraph "Language-Specific Identification"
        C
    end

    subgraph "Cross-Lingual Analysis"
        E
        F
    end

    subgraph "Knowledge Manipulation"
        G
        H
    end
```

The workflow begins with initializing a multilingual model and defining prompts that express the same fact in different languages. The system identifies neurons for each language separately and for the combined set of prompts. It then analyzes which neurons are shared across languages before manipulating knowledge and testing cross-lingual transfer.

Sources: [examples/multilingual.py:34-67](), [tests/tests.py:196-235]()

### Code Implementation Architecture

```mermaid
flowchart TD
    A["KnowledgeNeurons Class"] --> B["get_refined_neurons()"]
    B --> C["English Prompts"]
    B --> D["French Prompts"]
    B --> E["Combined Prompts"]
    
    C --> F["refined_neurons_eng"]
    D --> G["refined_neurons_fr"]
    E --> H["refined_neurons"]
    
    F --> I["Shared Neuron Analysis"]
    G --> I
    
    I --> J["suppress_knowledge()"]
    I --> K["enhance_knowledge()"]
    
    J --> L["Cross-Lingual Testing"]
    K --> L
```

This diagram shows how the `KnowledgeNeurons` class is used to identify and manipulate neurons across languages, including how language-specific neurons are identified, compared, and then used in knowledge manipulation methods.

Sources: [examples/multilingual.py:36-67](), [tests/tests.py:201-235]()

## Multilingual Prompt Examples

The system uses prompts in different languages that express the same factual knowledge. Here are examples for the fact "Paris is the capital of France":

| English | French |
|---------|--------|
| "Sarah was visiting [MASK], the capital of france" | "Sarah visitait [MASK], la capitale de la france" |
| "The capital of france is [MASK]" | "La capitale de la france est [MASK]" |
| "[MASK] is the capital of france" | "[MASK] est la capitale de la france" |
| "France's capital [MASK] is a hotspot for romantic vacations" | "La capitale de la France [MASK] est un haut lieu des vacances romantiques" |
| "The eiffel tower is situated in [MASK]" | "La tour eiffel est située à [MASK]" |
| "[MASK] is the most populous city in france" | "[MASK] est la ville la plus peuplée de france" |
| "[MASK], france's capital, is one of the most popular tourist destinations in the world" | "[MASK], la capitale de la france, est l'une des destinations touristiques les plus prisées au monde" |

Sources: [examples/multilingual.py:14-31](), [tests/tests.py:178-195]()

## Cross-Lingual Neuron Analysis

### Shared Knowledge Neuron Analysis

```mermaid
flowchart LR
    A["Knowledge Neurons in Model"] --> B["English-Specific Neurons"]
    A --> C["French-Specific Neurons"]
    A --> D["Shared Neurons"]
    
    B -- "refined_neurons_eng" --> E["Neurons Identified with English Prompts"]
    C -- "refined_neurons_fr" --> F["Neurons Identified with French Prompts"]
    
    E --> G["Intersection Analysis"]
    F --> G
    
    G -- "shared_neurons = [i for i in refined_neurons_eng if i in refined_neurons_fr]" --> H["Neurons Active in Both Languages"]
    
    H --> I["Cross-Lingual Transfer Testing"]
```

This diagram illustrates how neurons are identified for each language and then compared to find those that are shared across languages, representing potential language-independent factual encoding.

Sources: [examples/multilingual.py:63-67](), [tests/tests.py:229-234]()

### Implementation of Shared Neuron Analysis

To analyze shared neurons across languages, the system:

1. Identifies refined neurons using English prompts only
2. Identifies refined neurons using French prompts only
3. Calculates the intersection to find neurons active across both languages

```python
# Identify neurons for each language set
refined_neurons_eng = kn_ml.get_refined_neurons(ENG_TEXTS, GROUND_TRUTH, p=P, batch_size=BATCH_SIZE, steps=STEPS)
refined_neurons_fr = kn_ml.get_refined_neurons(FRENCH_TEXTS, GROUND_TRUTH, p=P, batch_size=BATCH_SIZE, steps=STEPS)

# Find shared neurons
shared_neurons = [i for i in refined_neurons_eng if i in refined_neurons_fr]
print("N french neurons: ", len(refined_neurons_fr))
print("N english neurons: ", len(refined_neurons_eng))
print("N shared neurons: ", len(shared_neurons))
```

This analysis reveals how many neurons are language-specific versus language-independent for a given fact.

Sources: [examples/multilingual.py:40-67](), [tests/tests.py:204-234]()

## Cross-Lingual Knowledge Manipulation

### Manipulation Techniques

The system tests several knowledge manipulation scenarios:

1. **Standard manipulation**: Using neurons identified from combined multilingual prompts
2. **Cross-lingual transfer**: Using neurons identified in one language to manipulate knowledge in another
3. **Control tests**: Using random neurons for comparison

For each scenario, both suppression and enhancement techniques are tested.

Sources: [examples/multilingual.py:69-108](), [tests/tests.py:236-275]()

### Cross-Lingual Transfer Experiment

```mermaid
sequenceDiagram
    participant ML as "Multilingual Model"
    participant KN as "KnowledgeNeurons"
    participant FN as "French Neurons"
    participant EP as "English Prompt"
    
    KN->>ML: Initialize with bert-base-multilingual-uncased
    KN->>FN: get_refined_neurons(FRENCH_TEXTS)
    FN-->>KN: refined_neurons_fr
    KN->>EP: "Sarah was visiting [MASK], the capital of france"
    KN->>ML: suppress_knowledge(EP, "paris", refined_neurons_fr)
    ML-->>KN: Results of cross-lingual suppression
    
    Note over KN,ML: Testing if neurons identified from French prompts<br>affect knowledge representation in English prompts
```

This experiment tests whether neurons identified using prompts in one language can effectively manipulate knowledge when the model processes prompts in a different language.

Sources: [examples/multilingual.py:93-98](), [tests/tests.py:260-265]()

## Usage Example

To work with multilingual knowledge neurons:

1. Initialize the multilingual model and KnowledgeNeurons object:
   ```python
   from knowledge_neurons import KnowledgeNeurons, initialize_model_and_tokenizer
   
   MODEL_NAME = "bert-base-multilingual-uncased"
   model, tokenizer = initialize_model_and_tokenizer(MODEL_NAME)
   kn_ml = KnowledgeNeurons(model, tokenizer)
   ```

2. Define prompts in multiple languages and identify neurons:
   ```python
   # Define prompts in different languages
   ENG_TEXTS = ["The capital of france is [MASK]", ...]
   FRENCH_TEXTS = ["La capitale de la france est [MASK]", ...]
   
   # Identify neurons for each language set
   refined_neurons_eng = kn_ml.get_refined_neurons(ENG_TEXTS, "paris", p=0.5)
   refined_neurons_fr = kn_ml.get_refined_neurons(FRENCH_TEXTS, "paris", p=0.5)
   
   # Find shared neurons
   shared_neurons = [i for i in refined_neurons_eng if i in refined_neurons_fr]
   ```

3. Test cross-lingual knowledge manipulation:
   ```python
   # Test if French-identified neurons affect English prompts
   results, unpatch_fn = kn_ml.suppress_knowledge(
       "Sarah was visiting [MASK], the capital of france", 
       "paris", 
       refined_neurons_fr
   )
   ```

Sources: [examples/multilingual.py:1-108](), [tests/tests.py:171-275]()

## Key Findings

Experiments with multilingual knowledge neurons suggest:

1. **Shared representation**: Many neurons represent the same factual knowledge regardless of language
2. **Cross-lingual transfer**: Neurons identified in one language can be used to manipulate knowledge in another language
3. **Language-specific neurons**: Some neurons appear to be language-specific, activating only for certain languages

These findings highlight how multilingual models develop shared neural representations of factual knowledge that transcend language boundaries.

Sources: [examples/multilingual.py:63-108](), [tests/tests.py:229-275]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides instructions for installing and configuring the knowledge-neurons library, a tool for identifying and manipulating knowledge neurons in transformer models. For information about what knowledge neurons are and how they work, see [Core Concepts](#2).

## System Requirements

The knowledge-neurons library has the following requirements:

- Python versions: 3.6, 3.7, 3.8, 3.9, 3.10
- Operating systems: Cross-platform (Windows, macOS, Linux)

Sources:
- [setup.py:24-30]()

## Installation Methods

### Using pip (Recommended)

```bash
pip install knowledge-neurons
```

### From source (For development or latest updates)

```bash
git clone https://github.com/EleutherAI/knowledge-neurons.git
cd knowledge-neurons
pip install -e .
```

Sources:
- [setup.py:6-16]()

## Dependencies

The knowledge-neurons library relies on the following dependencies that will be automatically installed:

| Dependency | Purpose | Used by Components |
|------------|---------|-------------------|
| transformers | Access to transformer models and tokenizers | KnowledgeNeurons class |
| einops | Tensor manipulation utilities | Neuron analysis and manipulation |
| numpy | Numerical computation | Data processing and analysis |
| torch | Deep learning framework | Model operations and gradients |
| seaborn | Data visualization for results | Result analysis and plots |

### Dependency Flow Diagram

```mermaid
graph TD
    knpkg["knowledge-neurons package"]
    
    subgraph "Core Dependencies"
        tf["transformers"]
        eo["einops"]
        np["numpy"]
        pt["torch"]
        sb["seaborn"]
    end
    
    knpkg --> tf
    knpkg --> eo
    knpkg --> np
    knpkg --> pt
    knpkg --> sb
```

Sources:
- [setup.py:18-22]()
- [requirements.txt:1-5]()

## Package Structure

The following diagram illustrates the key components of the knowledge-neurons package that get installed:

```mermaid
graph TD
    knroot["knowledge-neurons (root package)"]
    knpkg["knowledge_neurons (module)"]
    
    knroot --> knpkg
    knroot --> setup["setup.py"]
    
    knpkg --> knpy["knowledge_neurons.py (main implementation)"]
    knpkg --> init["__init__.py (exports)"]
    knpkg --> datpy["data.py (dataset handling)"]
    knpkg --> patpy["patch.py (neuron patching)"]
```

Sources:
- Package structure inferred from repository overview

## Installation to Code Mapping

This diagram shows how the installed package components map to the core functionalities:

```mermaid
flowchart LR
    subgraph "Installation Process"
        pip["pip install knowledge-neurons"]
        setup["setup.py"]
    end
    
    subgraph "Imported Modules"
        kn_module["knowledge_neurons module"]
        KN["KnowledgeNeurons class"]
    end
    
    subgraph "Core Functionality"
        identify["get_scores()"]
        refine["get_refined_neurons()"]
        manipulate["suppress_knowledge()/enhance_knowledge()"]
    end
    
    pip --> setup
    setup --> kn_module
    kn_module --> KN
    KN --> identify
    KN --> refine
    KN --> manipulate
```

Sources:
- Installation flow based on package structure

## Verification and First Use

After installation, you can verify that the library is installed correctly by importing the main class:

```python
from knowledge_neurons import KnowledgeNeurons

# Initialize with a model (will download if not present)
kn = KnowledgeNeurons(model_name="bert-base-uncased")
```

### Installation to Usage Flow

```mermaid
flowchart LR
    install["pip install knowledge-neurons"]
    import["from knowledge_neurons import KnowledgeNeurons"]
    initialize["KnowledgeNeurons(model_name='bert-base-uncased')"]
    download["Download model (first time only)"]
    ready["Library ready for use"]
    
    install --> import
    import --> initialize
    initialize --> download
    download --> ready
```

Sources:
- Installation flow based on package usage pattern

## Common Setup Scenarios

### Basic Research Setup

For basic research with knowledge neurons:

```python
from knowledge_neurons import KnowledgeNeurons

# Initialize with default settings
kn = KnowledgeNeurons(model_name="bert-base-uncased")

# Example prompt and ground truth
prompt = "The capital of France is [MASK]."
ground_truth = "Paris"

# Find knowledge neurons
refined_neurons = kn.get_refined_neurons(
    prompts=[prompt], 
    ground_truth=ground_truth
)
```

### GPU Acceleration Setup

If you have a CUDA-compatible GPU:

```python
import torch
from knowledge_neurons import KnowledgeNeurons

# Check if CUDA is available
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Using device: {device}")

# Initialize with device specified
kn = KnowledgeNeurons(
    model_name="bert-base-uncased",
    device=device
)
```

## Installation Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Version conflicts | Create a virtual environment: `python -m venv kn_env` |
| Missing dependencies | Manually install: `pip install transformers einops numpy torch seaborn` |
| GPU not detected | Ensure proper CUDA installation and compatible PyTorch version |
| Model download fails | Check internet connection or manually download from Hugging Face |

### Virtual Environment Setup

Creating a dedicated virtual environment is recommended to avoid dependency conflicts:

```bash
# Create virtual environment
python -m venv knowledge_neurons_env

# Activate on Windows
knowledge_neurons_env\Scripts\activate

# Activate on macOS/Linux
source knowledge_neurons_env/bin/activate

# Install the package
pip install knowledge-neurons
```

Sources:
- Common Python package installation practices

## Model and Data Storage

When using the knowledge-neurons library, transformer models are downloaded from Hugging Face and cached locally. The default storage locations are:

- **Windows**: `C:\Users\username\.cache\huggingface\transformers`
- **Linux/macOS**: `~/.cache/huggingface/transformers`

If you want to use a custom cache directory, set the environment variable:

```bash
# Linux/macOS
export TRANSFORMERS_CACHE="/path/to/custom/directory"

# Windows (PowerShell)
$env:TRANSFORMERS_CACHE="C:\path\to\custom\directory"
```

Sources:
- Hugging Face Transformers library default behavior

---

# Page: Neuron Data Files

# Neuron Data Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json](bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json)
- [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json](bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json)
- [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_2.json](bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_2.json)

</details>



## Overview

Neuron Data Files in the knowledge-neurons repository store the identified knowledge neurons for specific language models. These files map factual knowledge (identified by UUIDs) to specific neurons in transformer models. This page explains the structure, purpose, and usage of these files in the knowledge neuron identification and manipulation workflows.

The neuron data files serve as persistence storage for the refined neurons identified through the methods described in [Knowledge Neuron Identification](#2.1).

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json](), [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json]()

## File Structure

Each neuron data file is a JSON file with the following structure:

```
{
    "UUID-1": [
        [layer_index_1, neuron_index_1],
        [layer_index_2, neuron_index_2],
        ...
    ],
    "UUID-2": [
        [layer_index_1, neuron_index_1],
        ...
    ],
    ...
}
```

- **UUID**: A unique identifier for a specific factual assertion from the PARAREL dataset
- **Neuron Coordinates**: An array of pairs, where each pair represents a neuron's location:
  - First element: Layer index within the model (e.g., 7, 10, 11)
  - Second element: Neuron index within that layer (e.g., 2778, 275, 635)

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json](), [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json]()

## File Naming Convention

Neuron data files follow a specific naming convention:

```
{model_name}_pararel_neurons_{split_index}.json
```

- **model_name**: The name of the transformer model (e.g., bert-base-uncased)
- **pararel**: Indicates the data source used for neuron identification (PARAREL dataset)
- **split_index**: A numeric index (starting from 0) for file splitting when data is too large

The current repository contains data files for the BERT base uncased model, split into at least two files (indices 0 and 1).

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json](), [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json]()

## Neuron Data Generation

Neuron data files are generated as a result of the knowledge neuron identification process, which involves:

1. Using the PARAREL dataset to provide prompts that express factual knowledge
2. Running the knowledge neuron identification algorithm (using Integrated Gradients)
3. Finding "refined neurons" that are consistently important across multiple prompts expressing the same fact
4. Saving the mapping between fact UUIDs and the identified neurons

### Neuron Data Generation Process

```mermaid
flowchart TD
    A["PARAREL Dataset"] --> B["pararel_evaluate.py"]
    B --> C["KnowledgeNeurons.get_refined_neurons()"]
    C --> D["Integrated Gradients Attribution"]
    D --> E["Coarse Neuron Identification"]
    E --> F["Refined Neuron Selection"]
    F --> G["JSON Serialization"]
    G --> H["{model_name}_pararel_neurons_{split}.json"]

    style H stroke-width:2px
```

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json](), [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json]()

## Relationship Between Facts and Neurons

The neuron data files establish a crucial mapping between factual knowledge and specific neurons in transformer models.

```mermaid
graph TD
    subgraph "PARAREL Facts"
        F1["Fact UUID: 48a2b323..."]
        F2["Fact UUID: aeda2aa7..."]
        F3["Fact UUID: 0f917cdc..."]
    end

    subgraph "Neuron Data Files"
        ND["bert-base-uncased_pararel_neurons_*.json"]
    end

    subgraph "BERT Model Neurons"
        L10N188["Layer 10, Neuron 188"]
        L10N296["Layer 10, Neuron 296"]
        L10N275["Layer 10, Neuron 275"]
        L7N2778["Layer 7, Neuron 2778"]
    end

    F1 --> ND
    F2 --> ND
    F3 --> ND
    
    ND --> L10N188
    ND --> L10N296
    ND --> L10N275
    ND --> L7N2778
```

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json](), [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json]()

## Common Patterns in Neuron Data

Analysis of the neuron data files reveals certain patterns:

1. **Common Neurons**: Some neurons appear repeatedly across multiple facts, such as:
   - Layer 7, Neuron 2778
   - Layer 10, Neuron 275
   - Layer 11, Neuron 635

2. **Layer Distribution**: Most knowledge neurons appear in the higher layers of the model (layers 7-11), with fewer in the lower layers.

3. **Neuron Clusters**: Facts often map to multiple neurons across different layers rather than a single neuron.

The following table shows some of the most frequently appearing neurons in the data files:

| Layer | Neuron | Frequency |
|-------|--------|-----------|
| 10    | 275    | Very High |
| 7     | 2778   | Very High |
| 11    | 635    | High      |
| 8     | 66     | High      |
| 9     | 852    | High      |
| 9     | 1005   | Medium    |
| 10    | 2857   | Medium    |

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json](), [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json]()

## Usage in Knowledge Manipulation

The neuron data files are primarily used in knowledge manipulation experiments, where specific neurons are targeted to:

1. **Suppress knowledge**: Temporarily zero out activations of identified neurons
2. **Enhance knowledge**: Amplify activations of identified neurons
3. **Erase knowledge**: Permanently modify weights to remove specific knowledge
4. **Edit knowledge**: Permanently modify weights to change specific knowledge

```mermaid
flowchart LR
    A["Neuron Data Files"] --> B["Load Neuron Coordinates"]
    B --> C{"Select Manipulation Method"}
    
    C -->|"Suppress"| D["KnowledgeNeurons.suppress_knowledge()"]
    C -->|"Enhance"| E["KnowledgeNeurons.enhance_knowledge()"]
    C -->|"Erase"| F["KnowledgeNeurons.erase_knowledge()"]
    C -->|"Edit"| G["KnowledgeNeurons.edit_knowledge()"]
    
    D --> H["Zero Activations"]
    E --> I["Amplify Activations"]
    F --> J["Zero Weights"]
    G --> K["Replace Weights"]
```

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json](), [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json]()

## Example of Neuron Data

Here's a simplified example from the neuron data files:

```json
{
    "48a2b323-a09c-4af3-ae3f-8df5a80a68a5": [
        [10, 188],
        [10, 296],
        [10, 1118],
        [10, 1156],
        [7, 2778],
        [10, 275]
    ]
}
```

This example shows that the fact with UUID `48a2b323-a09c-4af3-ae3f-8df5a80a68a5` is encoded by 6 neurons, primarily in layer 10, with additional neurons in layer 7.

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json]()

## Integration with Evaluation Framework

The neuron data files play a crucial role in the evaluation framework, where they are used to measure the effectiveness of knowledge neuron identification and manipulation.

```mermaid
sequenceDiagram
    participant PE as "pararel_evaluate.py"
    participant KN as "KnowledgeNeurons"
    participant ND as "Neuron Data Files"
    participant PR as "PARAREL Dataset"
    
    PE->>PR: Load facts and prompts
    PE->>KN: Identify knowledge neurons
    KN->>ND: Save neuron coordinates
    
    loop For each fact in evaluation
        PE->>ND: Load neuron coordinates
        PE->>KN: Apply knowledge manipulation
        KN->>PE: Return manipulation results
        PE->>PE: Measure effectiveness
    end
```

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json](), [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json]()

## Data File Limitations

It's important to note the following limitations of the neuron data files:

1. **Model Specificity**: The neuron coordinates are specific to a particular model (bert-base-uncased in this case) and cannot be transferred to other models, even those with similar architectures.

2. **Static Snapshot**: The files represent a static snapshot of knowledge neurons identified at a particular time and may not reflect changes in the underlying model or improvements in neuron identification methods.

3. **Dataset Dependency**: The knowledge neurons are identified using the PARAREL dataset, so they specifically relate to the type of factual knowledge expressed in that dataset.

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json](), [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json]()

## Summary

The neuron data files provide a persistent mapping between factual knowledge and specific neurons in transformer models, enabling targeted manipulation of that knowledge. These files are a key component of the knowledge-neurons framework, allowing researchers to study how factual knowledge is encoded and how it can be modified in large language models.

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json](), [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json]()