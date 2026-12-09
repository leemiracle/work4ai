<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/wanda · extra page SparseGPT · fetched 2026-11-28 -->

# SparseGPT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/prune.py](lib/prune.py)
- [lib/sparsegpt.py](lib/sparsegpt.py)

</details>



This document details the SparseGPT pruning method implementation within the Wanda repository. SparseGPT is a second-order pruning technique that uses Hessian matrix approximations to make more intelligent decisions about which weights to remove, preserving model performance better than simpler methods like magnitude pruning. For information about other pruning methods, see [Wanda Pruning](#2.1.1) and [Magnitude Pruning](#2.1.2).

## Introduction to SparseGPT

SparseGPT is an implementation of the pruning algorithm introduced in the [SparseGPT paper](https://arxiv.org/abs/2301.00774) by Frantar et al. The code is adapted from the [original repository](https://github.com/IST-DASLab/sparsegpt), as noted in the codebase comments.

Unlike simpler magnitude pruning methods, SparseGPT uses second-order information (approximating the Hessian matrix) to determine which weights can be pruned with minimal impact on model performance. This approach is generally more computationally intensive but often yields better results in terms of preserving model accuracy at higher sparsity levels.

Sources: [lib/prune.py:215-215](), [lib/sparsegpt.py:11-11]()

## SparseGPT Core Implementation

The core of the SparseGPT implementation is the `SparseGPT` class, which handles the pruning of individual layers.

```mermaid
classDiagram
    class "SparseGPT" {
        +layer: nn.Module
        +dev: torch.device
        +rows: int
        +columns: int
        +H: torch.Tensor
        +nsamples: int
        +__init__(layer)
        +add_batch(inp, out)
        +fasterprune(sparsity, prune_n, prune_m, blocksize, percdamp)
        +free()
    }
```

Each SparseGPT instance:
1. Stores a reference to a layer to be pruned
2. Accumulates second-order information (Hessian approximation) from multiple input-output pairs
3. Uses this information to prune weights while minimizing the output change

Sources: [lib/sparsegpt.py:12-119]()

### Hessian Information Accumulation

The SparseGPT algorithm accumulates an approximation of the Hessian matrix by processing multiple input-output pairs:

```mermaid
flowchart TD
    subgraph "Hessian Accumulation Process"
        A["Initialize H matrix <br>(size: columns × columns)"] --> B["Receive input activations <br>from calibration batch"]
        B --> C["Update running average of H"]
        C --> D["Accumulate more batches?"]
        D -->|"Yes"| B
        D -->|"No"| E["Proceed to pruning phase"]
    end
```

The `add_batch` method updates the Hessian approximation (H) with each new batch of inputs by:
- Transforming the inputs appropriately based on layer type
- Applying a scaling factor based on the number of samples seen
- Computing the outer product of inputs to update H

Sources: [lib/sparsegpt.py:27-38]()

### Pruning Algorithm

The main pruning algorithm is implemented in the `fasterprune` method, which:

```mermaid
flowchart TD
    A["Initialize pruning parameters"] --> B["Prepare weight matrix W <br>and Hessian matrix H"]
    B --> C["Add dampening to H <br>to improve stability"]
    C --> D["Compute Hinv using <br>Cholesky decomposition"]
    D --> E["Process weights in blocks"]
    
    subgraph "Block-wise Pruning"
        E1["Select block of columns"] --> E2["Determine pruning mask <br>(unstructured or N:M structured)"]
        E2 --> E3["Apply pruning <br>column by column"]
        E3 --> E4["Update remaining weights <br>to compensate for pruning"]
        E4 --> E5["Move to next block"]
    end
    
    E --> E1
    E5 --> F["Apply pruned weights <br>back to layer"]
```

The pruning process utilizes a blockwise approach to improve memory efficiency, processing the weight matrix in chunks rather than all at once.

Sources: [lib/sparsegpt.py:40-116]()

## SparseGPT Pruning Process

The `prune_sparsegpt` function in `prune.py` orchestrates the pruning process using SparseGPT. Let's examine the complete workflow:

```mermaid
flowchart TD
    A["Load calibration data <br>(C4 dataset)"] --> B["Prepare model for pruning"]
    B --> C["Loop through model layers"]
    
    subgraph "Per-layer Pruning"
        C1["Handle device mapping <br>(for multi-GPU models)"] --> C2["Find prunable layers <br>(Linear layers)"]
        C2 --> C3["Create SparseGPT instances <br>for each layer"]
        C3 --> C4["Feed input-output pairs <br>to SparseGPT"]
        C4 --> C5["Apply pruning with <br>fasterprune()"]
        C5 --> C6["Process next layer"]
    end
    
    C --> C1
    C6 --> D["Return pruned model"]
```

During the pruning process:
1. Calibration data is loaded from the C4 dataset
2. The model's layers are processed one by one
3. For each layer, input-output pairs are collected and fed to SparseGPT
4. The `fasterprune` method is called with the specified sparsity ratio
5. After pruning, the layer's outputs are calculated for the next layer's inputs

Sources: [lib/prune.py:214-300]()

## Implementation Details

### SparseGPT Class Implementation

The `SparseGPT` class is the core component responsible for pruning individual layers:

1. **Initialization**: Sets up the necessary data structures for a layer:
   ```python
   # Simplified from actual implementation
   def __init__(self, layer):
       self.layer = layer
       self.dev = self.layer.weight.device
       self.H = torch.zeros((self.columns, self.columns), device=self.dev)
       self.nsamples = 0
   ```

2. **Hessian Accumulation**: The `add_batch` method updates the Hessian approximation with each new batch of inputs.

3. **Pruning Algorithm**: The `fasterprune` method implements the pruning logic:
   - Support for both unstructured sparsity and N:M structured sparsity
   - Block-wise processing to improve memory efficiency
   - Uses Cholesky decomposition for matrix operations

Sources: [lib/sparsegpt.py:14-119]()

### Pruning Function

The `prune_sparsegpt` function in `prune.py` implements the full pruning workflow:

1. **Data Preparation**:
   - Loads calibration data from the C4 dataset
   - Prepares input tensors for the model
   - Handles device mapping for multi-GPU models

2. **Layer-by-Layer Pruning**:
   - Iterates through each layer of the model
   - Finds prunable layers (typically Linear layers)
   - Creates SparseGPT instances for each layer
   - Collects input-output pairs by running inference
   - Applies pruning using the `fasterprune` method

3. **Sparsity Control**:
   - Supports both unstructured pruning and N:M structured pruning
   - The sparsity ratio is controlled by the `args.sparsity_ratio` parameter
   - N:M structured pruning is enabled by setting `prune_n` and `prune_m` parameters

Sources: [lib/prune.py:214-300]()

## Comparison with Other Pruning Methods

```mermaid
flowchart LR
    subgraph "Pruning Methods"
        A["Magnitude Pruning <br>(simplest)"] --> B["Wanda Pruning <br>(weights and activations)"]
        B --> C["SparseGPT <br>(second-order information)"]
    end
    
    subgraph "Computational Complexity"
        A1["Low"] --- A
        B1["Medium"] --- B
        C1["High"] --- C
    end
    
    subgraph "Pruning Quality"
        A2["Basic"] --- A
        B2["Improved"] --- B
        C2["Advanced"] --- C
    end
```

| Pruning Method | Approach | Computational Cost | Performance Preservation |
|----------------|----------|-------------------|--------------------------|
| Magnitude Pruning | Removes smallest weights by absolute value | Low | Basic |
| Wanda Pruning | Uses weight magnitude × activation norm | Medium | Good |
| SparseGPT | Uses Hessian approximation | High | Best |

SparseGPT typically achieves better results than simpler methods but requires more computational resources and calibration data.

Sources: [lib/prune.py:105-211](), [lib/prune.py:214-300]()

## Integrating with the Pruning Pipeline

To use SparseGPT in the main pruning pipeline:

```mermaid
flowchart TD
    A["main.py"] --> B["Parse command line arguments"]
    B --> C{"Select pruning method"}
    C -->|"--prune_method sparsegpt"| D["prune_sparsegpt()"]
    D --> E["Set sparsity parameters"]
    E --> F["Prepare calibration data"]
    F --> G["Execute pruning"]
    G --> H["Evaluate pruned model"]
```

The SparseGPT pruning method is selected by passing `--prune_method sparsegpt` to the main script. Additional parameters that affect SparseGPT:

- `--sparsity_ratio`: Controls the target sparsity level (e.g., 0.5 for 50% sparsity)
- `--prune_n` and `--prune_m`: Enable N:M structured sparsity (keeping N out of every M weights)
- `--nsamples`: Number of calibration samples to use (more samples = better pruning decisions)

Sources: [lib/prune.py:214-215]()

## Usage Example

To use SparseGPT for pruning a language model with 50% sparsity:

```bash
python main.py --model llama-7b --prune_method sparsegpt --sparsity_ratio 0.5 --nsamples 128
```

For structured 2:4 sparsity:

```bash
python main.py --model llama-7b --prune_method sparsegpt --sparsity_ratio 0.5 --prune_n 2 --prune_m 4 --nsamples 128
```

Sources: [lib/prune.py:214-300]()

## Limitations and Considerations

When using SparseGPT, consider:

1. **Memory requirements**: The Hessian approximation requires significant memory, especially for large models
2. **Computational cost**: More computationally intensive than simpler pruning methods
3. **Calibration data**: Requires representative data samples for effective pruning
4. **Block size parameter**: The `blocksize` parameter (default 128) controls memory usage; smaller values use less memory but may be less optimal

Sources: [lib/sparsegpt.py:40-66]()

---

