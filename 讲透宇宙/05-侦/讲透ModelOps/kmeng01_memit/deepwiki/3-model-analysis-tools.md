<!-- source: DeepWiki mcp.deepwiki.com · repo kmeng01/memit · page 3 Model Analysis Tools · fetched 2026-11-28 -->

# Model Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/causal_trace.py](experiments/causal_trace.py)
- [rome/layer_stats.py](rome/layer_stats.py)

</details>



## Purpose and Scope

The Model Analysis Tools in the MEMIT repository provide essential methods for analyzing transformer language models to understand how and where factual knowledge is stored within them. These tools serve as the foundation for knowledge editing methods like MEMIT and ROME by:

1. Identifying the specific locations within a model where facts are stored (Causal Tracing)
2. Computing statistical properties of model activations necessary for precise editing (Layer Statistics)

For information on how these tools are used in the actual editing process, see [MEMIT: Mass-Editing Memory in a Transformer](#2).

## System Architecture

```mermaid
flowchart TD
    A["Transformer Model"] --> B["Causal Tracing"]
    A --> C["Layer Statistics"]
    
    B --> D["Knowledge Localization"]
    C --> E["Activation Distribution"]
    
    D --> F["MEMIT/ROME Editing"]
    E --> F
    
    F --> G["Edited Model"]
```

Sources: [experiments/causal_trace.py](), [rome/layer_stats.py]()

## Causal Tracing

Causal Tracing is a technique for identifying where specific knowledge is stored in transformer models by selectively corrupting model inputs and measuring the impact of restoring specific hidden states.

### Key Components

```mermaid
flowchart TD
    A["ModelAndTokenizer"] --> B["calculate_hidden_flow()"]
    B --> C1["trace_important_states()"]
    B --> C2["trace_important_window()"]
    
    C1 & C2 --> D["trace_with_patch()"]
    D --> E["nethook.TraceDict"]
    E --> F["Model Forward Pass"]
    
    F --> G["Hidden State Corruption"]
    G --> H["Selective Restoration"]
    H --> I["Impact Measurement"]
```

Sources: [experiments/causal_trace.py:133-229](), [experiments/causal_trace.py:297-367](), [experiments/causal_trace.py:370-401](), [experiments/causal_trace.py:404-443]()

### Core Functionality

1. **ModelAndTokenizer** ([experiments/causal_trace.py:446-485]()): A utility class that:
   - Loads and manages a pre-trained model and tokenizer
   - Identifies layer names in different model architectures
   - Counts the number of layers in the model

2. **trace_with_patch()** ([experiments/causal_trace.py:133-229]()): The core patching function that:
   - Creates corrupted copies of the input by adding noise to token embeddings
   - Selectively restores hidden states from the uncorrupted run
   - Measures the impact on prediction probabilities

3. **calculate_hidden_flow()** ([experiments/causal_trace.py:297-367]()): Orchestrates the tracing process by:
   - Preparing inputs based on a prompt and subject
   - Computing baseline prediction scores
   - Calling appropriate tracing functions
   - Collecting and organizing results

4. **trace_important_states()** ([experiments/causal_trace.py:370-401]()): Tests the importance of individual (token, layer) pairs by systematically patching each combination.

### Process Flow

```mermaid
sequenceDiagram
    participant User
    participant CH as "calculate_hidden_flow()"
    participant TIS as "trace_important_states()"
    participant TP as "trace_with_patch()"
    participant Model
    
    User->>CH: prompt, subject, expect
    CH->>CH: Tokenize prompt
    CH->>CH: Find subject token range
    CH->>TIS: model, input, token_range
    
    loop For each token and layer
        TIS->>TP: model, input, states_to_patch=[(token, layer)]
        TP->>Model: Run with corrupted inputs
        TP->>TP: Restore selected states
        Model-->>TP: Forward pass results
        TP-->>TIS: Prediction probabilities
    end
    
    TIS-->>CH: Importance scores matrix
    CH-->>User: Results dictionary
```

Sources: [experiments/causal_trace.py:133-229](), [experiments/causal_trace.py:297-367](), [experiments/causal_trace.py:370-401]()

## Layer Statistics

Layer Statistics computes and caches statistical properties of model activations, which are essential for understanding the distribution of these activations for editing methods.

### Key Components

```mermaid
flowchart TD
    A["layer_stats()"] --> B["TokenizedDataset"]
    B --> C["Batch Processing"]
    
    C --> D["nethook.Trace"]
    D --> E["Model Forward Pass"]
    
    E --> F["Extract Layer Activations"]
    F --> G["Statistical Computation"]
    
    G --> H1["SecondMoment (mom2)"]
    G --> H2["Mean"]
    G --> H3["NormMean"]
    
    H1 & H2 & H3 --> I["Cache Statistics"]
```

Sources: [rome/layer_stats.py:77-166](), [rome/layer_stats.py:20-24]()

### Core Functionality

1. **layer_stats()** ([rome/layer_stats.py:77-166]()): The main function that:
   - Attempts to load cached statistics or computes them if not available
   - Processes batches from a text dataset
   - Traces model activations for specific layers
   - Computes requested statistical measures
   - Caches results for future use

2. **STAT_TYPES** ([rome/layer_stats.py:20-24]()): Dictionary defining available statistical measures:
   ```python
   STAT_TYPES = {
       "mom2": SecondMoment,  # Second moment (covariance)
       "mean": Mean,          # Mean activation
       "norm_mean": NormMean, # Normalized mean
   }
   ```

3. **Statistical Classes** (imported from `util.runningstats`):
   - `SecondMoment`: Computes covariance information
   - `Mean`: Computes average activations
   - `NormMean`: Computes normalized mean activations
   - `CombinedStat`: Aggregates multiple statistics for efficient computation

### Process Flow

```mermaid
sequenceDiagram
    participant User
    participant LS as "layer_stats()"
    participant DS as "TokenizedDataset"
    participant Model
    participant Stat as "CombinedStat"
    
    User->>LS: model, layer_name, to_collect
    
    alt Cached statistics exist
        LS-->>User: Return cached stats
    else Compute new statistics
        LS->>DS: Create dataset from corpus
        DS-->>LS: Tokenized dataset
        
        loop For each batch
            LS->>Model: Process batch with nethook.Trace
            Model-->>LS: Layer activations
            LS->>Stat: Add activations to statistics
        end
        
        LS->>LS: Save statistics to cache file
        LS-->>User: Return computed statistics
    end
```

Sources: [rome/layer_stats.py:77-166]()

## Integration with Model Editing

The analysis tools provide critical inputs to the model editing process:

```mermaid
flowchart TD
    A["Fact to Edit (subject, attribute)"] --> B["Causal Tracing"]
    B --> C["Identify Key Layers"]
    
    D["Model"] --> E["Layer Statistics"]
    E --> F["Activation Distribution"]
    
    C & F --> G["ROME/MEMIT Editing"]
    G --> H["Update Model Weights"]
    H --> I["Edited Model"]
```

Sources: [experiments/causal_trace.py](), [rome/layer_stats.py]()

### Causal Tracing for Knowledge Localization

Causal tracing helps identify which model components are responsible for storing specific facts by:

1. Corrupting subject token representations with controlled noise
2. Measuring how restoring specific hidden states recovers correct predictions
3. Generating heatmaps showing which layers and tokens are most important

This localization is essential for MEMIT and ROME to target their edits effectively.

### Layer Statistics for Activation Distribution

Layer statistics provide the statistical properties needed for precise model editing:

1. Computing second moment (covariance) of activations
2. Computing mean activations
3. Caching these statistics for efficient reuse

These statistics enable methods like ROME and MEMIT to perform targeted rank-one modifications to model weights that precisely edit specific factual knowledge.

## Practical Usage

### Running Causal Tracing Analysis

```python
from experiments.causal_trace import ModelAndTokenizer, calculate_hidden_flow

# Initialize model and tokenizer
mt = ModelAndTokenizer("gpt2-xl")

# Run causal tracing
result = calculate_hidden_flow(
    mt,
    prompt="The capital of France is",
    subject="France",
    expect="Paris"
)

# Result contains a matrix of importance scores for each (token, layer) pair
```

### Computing Layer Statistics

```python
from rome.layer_stats import layer_stats
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load model and tokenizer
model = AutoModelForCausalLM.from_pretrained("gpt2-xl")
tokenizer = AutoTokenizer.from_pretrained("gpt2-xl")

# Compute layer statistics
stats = layer_stats(
    model, 
    tokenizer, 
    "transformer.h.17.mlp.c_proj",  # Layer name
    "stats_dir",                     # Directory to store statistics
    "wikipedia",                     # Dataset name
    ["mom2", "mean"]                 # Statistics to collect
)

# Access computed statistics
second_moment = stats["mom2"]
mean_activation = stats["mean"]
```

## Technical Implementation Details

### Causal Tracing Implementation

The core of causal tracing is implemented in `trace_with_patch()` ([experiments/causal_trace.py:133-229]()), which:

1. Takes a model, input batch, and list of states to patch
2. Corrupts token embeddings in all but the first batch item
3. For specified layers and tokens, copies the hidden state from the uncorrupted run (batch[0]) to the corrupted runs (batch[1:])
4. Measures the change in output probabilities when specific states are restored

The corrupted runs serve as a baseline where knowledge has been disrupted, and the restoration process identifies which hidden states are crucial for recovering the correct factual knowledge.

### Layer Statistics Implementation

Layer statistics computation in `layer_stats()` ([rome/layer_stats.py:77-166]()) works by:

1. Creating a TokenizedDataset from a text corpus
2. Processing batches of tokens through the model
3. Using nethook.Trace to capture specific layer activations
4. Computing statistical measures like second moment and mean
5. Caching these statistics for future use

The primary statistics collected are:
- Second moment (`mom2`): Used to understand the covariance structure of activations
- Mean (`mean`): Used to understand the central tendency of activations

These statistics are crucial for ROME and MEMIT to compute precise weight updates that effectively edit knowledge while minimizing disruption to the model.

---

