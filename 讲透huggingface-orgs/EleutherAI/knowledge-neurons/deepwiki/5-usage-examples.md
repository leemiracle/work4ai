<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/knowledge-neurons · page 5 Usage Examples · fetched 2026-11-18 -->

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

