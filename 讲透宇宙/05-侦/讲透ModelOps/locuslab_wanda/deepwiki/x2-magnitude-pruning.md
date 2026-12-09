<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/wanda · extra page Magnitude Pruning · fetched 2026-11-28 -->

# Magnitude Pruning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/prune.py](lib/prune.py)

</details>



## Purpose and Scope

This document describes the magnitude pruning approach as implemented in the Wanda repository. Magnitude pruning serves as the baseline pruning method against which more advanced techniques like [Wanda Pruning](#2.1.1) are compared. This document covers the algorithm, implementation details, and usage of magnitude pruning for large language models.

## Overview

Magnitude pruning is one of the simplest and most widely used pruning techniques for neural networks. It operates on the principle that weights with smaller absolute values contribute less to the model's output and can be removed with minimal impact on performance.

```mermaid
flowchart TD
    A["Weight Matrix (W)"] --> B["Calculate |W| (absolute values)"]
    B --> C["Sort weights by magnitude"]
    C --> D["Set smallest weights to zero"]
    D --> E["Pruned Model"]
    
    subgraph "Magnitude Threshold Selection"
        F["Calculate threshold based on desired sparsity ratio"]
        G["W_mask = (|W| <= threshold)"]
    end
    
    C --> F
    F --> G
    G --> D
```

Sources: [lib/prune.py:105-126]()

## Implementation Details

Magnitude pruning in the Wanda repository is implemented in the `prune_magnitude` function, which supports both unstructured pruning and structured N:M sparsity patterns.

```mermaid
flowchart LR
    A["prune_magnitude()"] --> B["Iterate through model layers"]
    B --> C["Find Linear layers"]
    C --> D["Calculate |W| (W_metric)"]
    
    D --> E{"Is N:M sparsity\n(prune_n != 0)?"}
    
    E -->|"Yes"| F["Apply N:M structured pruning"]
    E -->|"No"| G["Apply unstructured pruning"]
    
    F --> H["W[W_mask] = 0"]
    G --> H
```

Sources: [lib/prune.py:105-126]()

### Unstructured Pruning

For unstructured pruning (when `prune_n = 0`), the algorithm:

1. Calculates the absolute values of weights: `W_metric = torch.abs(W)`
2. Determines a threshold value based on the specified sparsity ratio
3. Creates a mask where weights below the threshold are identified: `W_mask = (W_metric <= thresh)`
4. Sets those weights to zero: `W[W_mask] = 0`

The threshold is calculated by sorting all weights by their magnitude and selecting the value at the position corresponding to the desired sparsity ratio:

```python
thresh = torch.sort(W_metric.flatten().cuda())[0][int(W.numel()*args.sparsity_ratio)].cpu()
```

Sources: [lib/prune.py:121-125]()

### Structured N:M Pruning

For structured N:M pruning (when `prune_n != 0`), the algorithm:

1. Divides weights into blocks of size M along the input dimension
2. In each block, keeps the N largest magnitude weights and prunes the rest
3. This creates a structured sparsity pattern where exactly N weights out of every M weights are retained

This enables efficient hardware acceleration on platforms that support specific sparsity patterns like 2:4 or 4:8.

```mermaid
flowchart TD
    A["Weight Matrix"] --> B["Divide into blocks of M weights"]
    B --> C["For each block: keep N largest weights"]
    C --> D["Set remaining weights to zero"]
    
    subgraph "Example: 2:4 Sparsity"
        E["Original weights:\n[0.1, 0.5, 0.2, 0.8]"]
        F["Sorted by magnitude:\n[0.8, 0.5, 0.2, 0.1]"]
        G["Keep 2 largest:\n[0, 0.5, 0, 0.8]"]
    end
```

Sources: [lib/prune.py:115-120]()

## Function Signature

The `prune_magnitude` function has the following signature:

```python
def prune_magnitude(args, model, tokenizer, device=torch.device("cuda:0"), prune_n=0, prune_m=0)
```

Parameters:
- `args`: Command-line arguments containing configuration like sparsity ratio
- `model`: The transformer model to be pruned
- `tokenizer`: Tokenizer for the model
- `device`: The device on which pruning is performed
- `prune_n`: For N:M structured pruning, specifies N (number of weights to keep)
- `prune_m`: For N:M structured pruning, specifies M (size of each block)

Sources: [lib/prune.py:105]()

## Comparison with Other Pruning Methods

| Method | Approach | Considers | Implementation |
|--------|----------|-----------|----------------|
| Magnitude Pruning | Removes weights with smallest absolute values | Only weight values | [prune_magnitude()](lib/prune.py:105-126) |
| Wanda Pruning | Weights importance = weight magnitude × activation norm | Weight values and input activations | [prune_wanda()](lib/prune.py:127-210) |
| SparseGPT | Approximates change in loss when removing weights | Second-order information | [prune_sparsegpt()](lib/prune.py:213-300) |

Sources: [lib/prune.py:105-126](), [lib/prune.py:127-210](), [lib/prune.py:213-300]()

## Usage Example

Magnitude pruning is typically used as a baseline for comparing more sophisticated pruning methods. Here's a simple example of how it would be called in the main script:

```
python main.py --model=facebook/opt-125m --prune_method=magnitude --sparsity_ratio=0.5
```

This would prune the OPT-125M model to 50% sparsity using magnitude pruning.

## Advantages and Limitations

### Advantages:
- Simple and computationally efficient
- Requires no calibration data (unlike Wanda or SparseGPT)
- Deterministic results
- Works reasonably well at lower sparsity levels

### Limitations:
- Ignores the functional importance of weights
- Does not consider how weights interact with activations
- Performance degrades quickly at higher sparsity levels
- May remove structurally important weights

## Implementation Workflow

The implementation in the Wanda repository follows this workflow:

```mermaid
flowchart TD
    A["find_layers()"] --> B["Identify all Linear layers in model"]
    B --> C["For each layer"]
    
    C --> D["Calculate absolute values (W_metric)"]
    D --> E{"N:M Pruning?"}
    
    E -->|"Yes"| F["Apply N:M mask"]
    E -->|"No"| G["Calculate threshold"]
    G --> H["Create mask for weights below threshold"]
    
    F --> I["W[W_mask] = 0"]
    H --> I
    
    I --> J["Move to next layer"]
    J --> |"More layers?"| C
    J --> |"Done"| K["Return pruned model"]
```

Sources: [lib/prune.py:11-30](), [lib/prune.py:105-126]()

## Integration with Model Evaluation

After pruning, models are typically evaluated to measure the impact on performance. The Wanda repository provides a function `check_sparsity` to verify the achieved sparsity level across all layers:

```mermaid
flowchart LR
    A["check_sparsity()"] --> B["Iterate through model layers"]
    B --> C["Count zero weights and total weights"]
    C --> D["Calculate sparsity = zeros / total"]
    D --> E["Return overall sparsity ratio"]
```

Sources: [lib/prune.py:32-56]()

## Related Pruning Methods

For information about more advanced pruning techniques implemented in this repository:
- For Wanda pruning (weights and activations), see [Wanda Pruning](#2.1.1)
- For SparseGPT method, see [SparseGPT](#2.1.3)
- For ablation studies, see [Ablation Studies](#2.1.4)

---

