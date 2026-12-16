<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/knowledge-neurons · page 2 Core Concepts · fetched 2026-11-18 -->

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

