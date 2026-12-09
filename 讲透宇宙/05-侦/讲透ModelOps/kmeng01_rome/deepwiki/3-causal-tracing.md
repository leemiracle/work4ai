<!-- source: DeepWiki mcp.deepwiki.com · repo kmeng01/rome · page 3 Causal Tracing · fetched 2026-11-28 -->

# Causal Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/causal_trace.py](experiments/causal_trace.py)
- [notebooks/causal_trace.ipynb](notebooks/causal_trace.ipynb)
- [notebooks/causal_trace_frozen_mlp_attn.ipynb](notebooks/causal_trace_frozen_mlp_attn.ipynb)

</details>



Causal tracing is a methodology for understanding which internal hidden states within transformer models are responsible for specific predictions. It uses a double-intervention approach that corrupts inputs and then selectively restores hidden states to identify critical information pathways. This system is primarily used to analyze factual knowledge storage and retrieval in language models, serving as the foundation for targeted model editing techniques like ROME.

For information about the core ROME algorithm that builds on causal tracing insights, see [ROME Algorithm](#2). For layer statistics computation that supports causal tracing, see [Layer Statistics](#3.1).

## Core Methodology

Causal tracing employs a systematic approach to isolate the causal effect of individual model components on final predictions. The method involves three key steps:

1. **Baseline Prediction**: Run the model normally to establish the expected output
2. **Corruption**: Add noise to specific input tokens (typically subject tokens) to disrupt normal processing
3. **Selective Restoration**: Systematically restore hidden states at different layers and tokens to measure recovery of original prediction capability

```mermaid
graph TD
    subgraph "Input Processing"
        A["Input: 'The Space Needle is in the city of'"]
        B["Tokenization via make_inputs"]
        C["Subject Token Identification via find_token_range"]
    end
    
    subgraph "Baseline Measurement"
        D["predict_from_input"]
        E["Base Prediction: 'Seattle'"]
        F["Base Score: P(Seattle)"]
    end
    
    subgraph "Corruption Phase"
        G["Add Gaussian Noise to Subject Tokens"]
        H["collect_embedding_std"]
        I["Corrupted Prediction: Lower P(Seattle)"]
    end
    
    subgraph "Restoration Analysis"
        J["trace_with_patch"]
        K["Scan All Layers × All Tokens"]
        L["Measure Recovery for Each State"]
    end
    
    subgraph "Results"
        M["differences = trace_important_states"]
        N["plot_trace_heatmap"]
        O["Causal Effect Heatmap"]
    end
    
    A --> B
    B --> C
    B --> D
    D --> E
    D --> F
    C --> G
    G --> H
    H --> I
    J --> K
    K --> L
    L --> M
    M --> N
    N --> O
    
    classDef input fill:#e1f5fe
    classDef baseline fill:#f3e5f5  
    classDef corruption fill:#ffebee
    classDef restoration fill:#e8f5e8
    classDef results fill:#fff3e0
    
    class A,B,C input
    class D,E,F baseline
    class G,H,I corruption
    class J,K,L restoration
    class M,N,O results
```

Sources: [experiments/causal_trace.py:144-229](), [notebooks/causal_trace.ipynb:46-63]()

## Key Components

### ModelAndTokenizer Class

The `ModelAndTokenizer` class provides a unified interface for handling both the transformer model and its tokenizer, automatically detecting model architecture and counting layers.

| Property | Description | Usage |
|----------|-------------|-------|
| `model` | AutoModelForCausalLM instance | Forward passes and hidden state access |
| `tokenizer` | AutoTokenizer instance | Text tokenization and decoding |
| `num_layers` | Layer count | Iteration bounds for causal tracing |
| `layer_names` | List of layer identifiers | Layer naming convention detection |

Sources: [experiments/causal_trace.py:445-485]()

### Core Tracing Functions

```mermaid
graph LR
    subgraph "Tracing Pipeline"
        A["calculate_hidden_flow"]
        B["trace_important_states"]
        C["trace_important_window"]
        D["trace_with_patch"]
    end
    
    subgraph "Input Preparation"
        E["make_inputs"]
        F["find_token_range"]
        G["predict_from_input"]
    end
    
    subgraph "Noise Generation"
        H["collect_embedding_std"]
        I["collect_embedding_gaussian"]
        J["collect_embedding_tdist"]
    end
    
    subgraph "Utilities"
        K["layername"]
        L["decode_tokens"]
        M["guess_subject"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> D
    E --> A
    F --> A
    G --> A
    H --> A
    I --> A
    J --> A
    K --> D
    L --> A
    M --> A
```

Sources: [experiments/causal_trace.py:297-442]()

#### trace_with_patch Function

The core intervention mechanism that enables running corrupted and uncorrupted inference simultaneously while selectively restoring hidden states.

**Parameters:**
- `model`: The transformer model
- `inp`: Batch input with uncorrupted run at index 0
- `states_to_patch`: List of `(token_index, layername)` pairs to restore
- `answers_t`: Target token IDs for probability collection
- `tokens_to_mix`: Token range to corrupt `(begin, end)`
- `noise`: Noise level for corruption

**Key Implementation Details:**
- Uses `nethook.TraceDict` for intercepting layer outputs
- Applies noise only to batch elements 1+ (keeping element 0 clean)
- Restores clean states from element 0 to corrupted elements at specified locations

Sources: [experiments/causal_trace.py:133-229]()

#### calculate_hidden_flow Function

Orchestrates the complete causal tracing process across all token-layer combinations.

**Process Flow:**
1. Generate batch inputs with multiple noise samples
2. Compute baseline prediction and low score (fully corrupted)
3. Call `trace_important_states` or `trace_important_window` based on `kind` parameter
4. Return structured results including scores matrix and metadata

Sources: [experiments/causal_trace.py:297-366]()

## Token and Layer Utilities

### Token Processing Functions

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `make_inputs` | Convert prompts to model input format | Handles padding, attention masks, device placement |
| `find_token_range` | Locate substring tokens in tokenized sequence | Character-to-token mapping for subject identification |
| `decode_tokens` | Convert token IDs back to text | Supports both single sequences and batches |
| `predict_from_input` | Get model predictions from inputs | Returns both predicted tokens and probabilities |

Sources: [experiments/causal_trace.py:592-644]()

### Layer Naming Convention

The `layername` function provides consistent layer identification across different model architectures:

```python
# GPT-2 style models
layername(model, 5, "mlp")    # Returns: "transformer.h.5.mlp"
layername(model, 0, "embed")  # Returns: "transformer.wte"

# GPT-NeoX style models  
layername(model, 5, "attn")   # Returns: "gpt_neox.layers.5.attention"
layername(model, 0, "embed")  # Returns: "gpt_neox.embed_in"
```

Sources: [experiments/causal_trace.py:487-498]()

## Noise Generation and Corruption

Causal tracing supports multiple noise distributions for input corruption:

### Noise Types

| Type | Configuration | Purpose |
|------|---------------|---------|
| Spherical Gaussian | `s3` (3× embedding std) | Default corruption method |
| Multivariate Gaussian | `m` | Preserves embedding covariance structure |
| Student's t-distribution | `t3` (3 degrees freedom) | Heavy-tailed noise for robustness testing |
| Uniform noise | `u0.1` | Alternative distribution |

### Embedding Statistics Collection

The system automatically computes appropriate noise levels by analyzing embedding distributions:

```mermaid
graph TD
    A["collect_embedding_std"] --> B["Sample Subject Embeddings"]
    B --> C["Compute Standard Deviation"]
    C --> D["Scale by Factor (e.g., 3×)"]
    
    E["collect_embedding_gaussian"] --> F["get_embedding_cov"]
    F --> G["Compute Mean and Covariance"]
    G --> H["make_generator_transform"]
    H --> I["Linear Layer for Sampling"]
    
    J["collect_embedding_tdist"] --> K["Chi-squared Sampling"]
    K --> L["Scale Gaussian by χ² Factor"]
```

Sources: [experiments/causal_trace.py:647-747]()

## Visualization and Analysis

### Heatmap Generation

The `plot_trace_heatmap` function creates visual representations of causal effects across tokens and layers:

**Visual Elements:**
- **Rows**: Input tokens (marked with `*` for subject tokens)
- **Columns**: Model layers  
- **Colors**: Restoration effect strength (Purple for general, Green for MLP, Red for attention)
- **Values**: Probability recovery when restoring each state

```mermaid
graph TD
    subgraph "Heatmap Components"
        A["result['scores'] - differences matrix"]
        B["result['input_tokens'] - token labels"]
        C["result['subject_range'] - mark subject tokens"]
        D["result['kind'] - color scheme selection"]
    end
    
    subgraph "Visual Formatting"
        E["Token Labels (rows)"]
        F["Layer Numbers (columns)"]
        G["Color Intensity"]
        H["Colorbar with P(answer)"]
    end
    
    A --> G
    B --> E
    C --> E
    D --> G
    E --> I["plot_trace_heatmap Output"]
    F --> I
    G --> I
    H --> I
```

Sources: [experiments/causal_trace.py:533-583]()

## Advanced Techniques

### Window-Based Analysis

For analyzing MLP and attention components, `trace_important_window` restores multiple layers simultaneously to capture distributed effects:

**Window Strategy:**
- Center window around target layer
- Restore multiple adjacent layers of same type
- Default window size: 10 layers
- Handles boundary conditions at model edges

### Frozen Component Analysis

The advanced notebook `causal_trace_frozen_mlp_attn.ipynb` implements `trace_with_repatch` for three-way interventions:

1. **Standard corruption** of input tokens
2. **Restoration** of selected hidden states  
3. **Freezing** of specific component types (MLP or attention) at corrupted values

This technique reveals the contribution of different component types to factual recall by selectively disabling their normal operation.

```mermaid
graph TD
    subgraph "Three-Way Intervention"
        A["Clean Run (Batch Index 0)"]
        B["Corrupted Input (Batch Index 1+)"]
        C["Selective State Restoration"]
        D["Component Freezing (MLP/Attn)"]
    end
    
    subgraph "trace_with_repatch Implementation"
        E["states_to_patch - restore these states"]
        F["states_to_unpatch - freeze these states"]
        G["First Pass - collect frozen states"]
        H["Second Pass - apply interventions"]
    end
    
    A --> C
    B --> C
    C --> E
    D --> F
    E --> G
    F --> G
    G --> H
    
    classDef intervention fill:#e3f2fd
    classDef implementation fill:#f3e5f5
    
    class A,B,C,D intervention
    class E,F,G,H implementation
```

Sources: [notebooks/causal_trace_frozen_mlp_attn.ipynb:157-213](), [experiments/causal_trace.py:232-294]()

### Command Line Interface

The module provides a complete CLI for batch processing factual statements:

```bash
python -m experiments.causal_trace \
    --model_name gpt2-xl \
    --output_dir results/causal_trace \
    --noise_level s3 \
    --fact_file custom_facts.json
```

**Key Parameters:**
- `--model_name`: Supported models (gpt2-xl, gpt-j-6B, gpt-neox-20b)
- `--noise_level`: Noise configuration (s3, m, t3, u0.1, or float)
- `--output_dir`: Results directory with cases/ and pdfs/ subdirectories
- `--replace`: Use replacement instead of additive noise

Sources: [experiments/causal_trace.py:26-131]()

---

