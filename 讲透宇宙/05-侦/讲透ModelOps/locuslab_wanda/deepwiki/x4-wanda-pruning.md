<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/wanda · extra page Wanda Pruning · fetched 2026-11-28 -->

# Wanda Pruning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib/prune.py](lib/prune.py)

</details>



## Purpose and Scope

This page documents the Wanda (Weights and Activations) pruning method, which is the core innovation in the repository. Wanda is a simple yet effective approach for pruning large language models by considering both weight magnitudes and input activations. This page covers the algorithm, implementation details, variants, and usage of Wanda pruning within the codebase.

For information about other pruning methods like Magnitude Pruning or SparseGPT, see [Magnitude Pruning](#2.1.2) and [SparseGPT](#2.1.3) respectively.

Sources: [README.md:1-7](), [README.md:24-24]()

## Core Concept

Wanda pruning determines the importance of weights by considering both the weight magnitude and the norm of input activations that connect to each weight. Unlike traditional magnitude pruning which only considers weight values, Wanda prunes weights on a per-output basis using the product of weight magnitudes and input activation norms.

Wanda Pruning Formula:
```
Importance Score = |Weight| × √(Input Activation Norm)
```

The intuition is that weights connected to inputs with large activations have more impact on the model output, even if their magnitude is relatively small.

Sources: [README.md:24-24](), [lib/prune.py:127-211]()

## Wanda Algorithm Visualization

```mermaid
flowchart TD
    A["Calibration Data"] --> B["Collect Input Activations"]
    B --> C["Calculate Activation Norms"]
    D["Model Weights"] --> E["Calculate Weight Magnitudes"]
    
    C --> F["Compute Importance Scores"]
    E --> F
    
    F --> G["Sort Weights by Importance Score"]
    G --> H["Create Pruning Mask"]
    H --> I["Set Masked Weights to Zero"]
    
    subgraph "Importance Calculation"
        F
    end
    
    style F stroke-width:2px
```

Sources: [lib/prune.py:127-211](), [lib/prune.py:166-166]()

## Implementation Details

### Pruning Process

The Wanda pruning implementation follows these steps:

1. **Calibration**: Prepare calibration data by running a set of inputs through the model
2. **Layer Processing**: For each layer in the model:
   - Collect input activations and outputs
   - Calculate importance scores for each weight
   - Create pruning masks based on target sparsity
   - Set masked weights to zero

```mermaid
sequenceDiagram
    participant C as "Calibration Data"
    participant M as "Model"
    participant L as "Layer Processing"
    participant W as "Weight Pruning"
    
    C->>M: Load data samples
    loop For each layer
        M->>L: Process layer
        L->>L: Collect activations
        L->>W: Calculate importance scores
        W->>W: Create pruning mask
        W->>L: Update weights (set to zero)
        L->>M: Forward pass with pruned weights
    end
    M->>M: Save pruned model
```

Sources: [lib/prune.py:127-211]()

### Key Implementation Functions

The core implementation of Wanda pruning is in the `prune_wanda` function in [lib/prune.py:127-211](). This function:

1. Loads calibration data
2. Iterates through model layers
3. For each linear layer:
   - Calculates the importance score using weight magnitudes and activation norms
   - Creates a pruning mask
   - Sets the selected weights to zero

The critical computation that defines Wanda is:

```python
W_metric = torch.abs(subset[name].weight.data) * torch.sqrt(wrapped_layers[name].scaler_row.reshape((1,-1)))
```

This calculates the importance score by multiplying the absolute value of weights with the square root of input activation norms.

Sources: [lib/prune.py:166-166]()

## Wanda Variants

### Standard Unstructured Pruning

In standard unstructured pruning mode, Wanda:
1. Calculates importance scores for all weights
2. Sorts weights by importance
3. Keeps the top (1-sparsity_ratio) weights

```mermaid
flowchart LR
    A["Calculate\nImportance Scores"] --> B["Sort Weights\nby Importance"]
    B --> C["Keep Top\n(1-sparsity_ratio)\nWeights"]
    C --> D["Zero Out\nRemaining Weights"]
```

Sources: [lib/prune.py:198-201]()

### Wanda Variant

The Wanda variant uses a different approach for determining the pruning threshold:
1. Sort weights by importance
2. Calculate cumulative sums of sorted importance values
3. Find a threshold such that the cumulative sum reaches a target fraction of the total importance
4. Use binary search to find the optimal threshold that achieves the desired sparsity

This variant is enabled with the `--use_variant` flag.

Sources: [lib/prune.py:178-196]()

### Structured N:M Sparsity

Wanda also supports structured N:M sparsity patterns where N out of every M consecutive weights are kept:
- For each block of M consecutive weights, keep the N weights with highest importance scores
- Common patterns are 2:4 and 4:8 sparsity

```mermaid
flowchart TD
    A["Original Weight Matrix"] --> B["Divide Into M-sized Blocks"]
    B --> C["For Each Block\nKeep N Most Important Weights"]
    C --> D["Pruned Weight Matrix"]
    
    subgraph "Example: 2:4 Sparsity"
        E["Block: [0.1, 0.7, 0.2, 0.9]"] --> F["Keep: [0, 0.7, 0, 0.9]"]
    end
```

Sources: [lib/prune.py:169-174](), [README.md:58-66]()

## Code Organization

The Wanda pruning method is implemented across several files, with the main functionality in the `prune_wanda` function:

```mermaid
flowchart TD
    A["main.py"] --> B["lib/prune.py"]
    B --> C["prune_wanda()"]
    C --> D["prepare_calibration_input()"]
    C --> E["WrappedGPT"]
    E --> F["lib/layerwrapper.py"]
    B --> G["find_layers()"]
    B --> H["Other pruning methods"]
```

Sources: [lib/prune.py:127-211](), [README.md:42-48]()

## Usage

To use Wanda pruning, you can run the main script with the following arguments:

```sh
python main.py \
    --model model_name \
    --prune_method wanda \
    --sparsity_ratio target_sparsity \
    --sparsity_type unstructured|2:4|4:8 \
    --save output_directory
```

Example for pruning LLaMA-7B to 50% unstructured sparsity:

```sh
python main.py \
    --model decapoda-research/llama-7b-hf \
    --prune_method wanda \
    --sparsity_ratio 0.5 \
    --sparsity_type unstructured \
    --save out/llama_7b/unstructured/wanda/
```

Key arguments:
- `--prune_method wanda`: Specifies to use Wanda pruning
- `--sparsity_ratio`: Target sparsity ratio (e.g., 0.5 for 50% sparse)
- `--sparsity_type`: Type of sparsity pattern to use
- `--use_variant`: Whether to use the Wanda variant (default is False)

Sources: [README.md:42-66]()

## Wanda Pruning vs Other Methods

The following table compares Wanda pruning with other methods in the repository:

| Feature | Wanda | Magnitude | SparseGPT |
|---------|-------|-----------|-----------|
| Considers weight magnitudes | ✓ | ✓ | ✓ |
| Considers activations | ✓ | ✗ | ✓ |
| Uses second-order information | ✗ | ✗ | ✓ |
| Computational complexity | Low | Very Low | High |
| Memory requirements | Moderate | Low | High |
| Implementation complexity | Simple | Very Simple | Complex |

Wanda achieves a good balance between effectiveness (performance retention) and efficiency (computational requirements), making it particularly well-suited for pruning large language models.

Sources: [README.md:22-24](), [README.md:79-90]()

## Integration with the Rest of the System

Wanda pruning is integrated into the overall pruning pipeline, which consists of:

```mermaid
flowchart TD
    A["User Input"] --> B["main.py"]
    B --> C{"Select Pruning Method"}
    C -->|"--prune_method wanda"| D["Wanda Pruning"]
    C -->|"--prune_method magnitude"| E["Magnitude Pruning"]
    C -->|"--prune_method sparsegpt"| F["SparseGPT"]
    
    D --> G["Pruned Model"]
    E --> G
    F --> G
    
    G --> H["Model Evaluation"]
    G --> I["Optional Fine-tuning"]
    
    H --> J["Perplexity Tests"]
    H --> K["Zero-shot Tasks"]
    
    I --> L["LoRA Fine-tuning"]
    I --> M["Sparse Fine-tuning"]
```

After pruning with Wanda, the model can be evaluated or further fine-tuned to recover performance. The pruned model maintains the same architecture as the original but with a sparse weight matrix, which can lead to computational efficiency and reduced memory footprint.

Sources: [README.md:38-57](), [README.md:107-111]()

---

