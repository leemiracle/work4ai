<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/wanda · extra page Ablation Studies · fetched 2026-11-28 -->

# Ablation Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/ablate.py](lib/ablate.py)
- [lib/prune.py](lib/prune.py)
- [scripts/ablate_weight_update.sh](scripts/ablate_weight_update.sh)

</details>



## Purpose and Overview

This document details the ablation study functionality implemented in the Wanda repository. Ablation studies in this context allow researchers to analyze the impact of different pruning strategies by systematically removing weights from language models using controlled methodologies. These studies help compare the effectiveness of pruning techniques and understand how weight removal affects model performance.

The ablation studies here focus specifically on comparing different weight pruning strategies in a controlled manner, allowing for direct comparison between pruning methods like Wanda and magnitude-based pruning, as well as between sequential and iterative pruning approaches.

Sources: [lib/prune.py:304-398](), [lib/ablate.py:11-161]()

## Ablation Methods

The framework implements four main ablation study approaches, each testing different pruning strategies:

```mermaid
flowchart TD
    A["Ablation Methods"] --> B["Sequential Pruning"]
    A --> C["Iterative Pruning"]
    
    B --> D["ablate_wanda_seq<br>Sequential Wanda Pruning"]
    B --> E["ablate_mag_seq<br>Sequential Magnitude Pruning"]
    
    C --> F["ablate_wanda_iter<br>Iterative Wanda Pruning"]
    C --> G["ablate_mag_iter<br>Iterative Magnitude Pruning"]
    
    subgraph "Sequential Methods"
        D --> H["Pre-compute mask<br>then apply"]
        E --> H
    end
    
    subgraph "Iterative Methods"
        F --> I["Calculate importance<br>during pruning loop"]
        G --> I
    end
```

### Sequential vs Iterative Pruning

1. **Sequential Pruning**: Pre-computes a pruning mask for the entire weight matrix based on the chosen criteria, then applies it in a single step.
   - `ablate_wanda_seq`: Uses Wanda scoring to generate the mask
   - `ablate_mag_seq`: Uses magnitude scoring to generate the mask

2. **Iterative Pruning**: Calculates importance scores and prunes weights column-by-column, with each decision affecting subsequent calculations.
   - `ablate_wanda_iter`: Uses Wanda scoring during the iterative process
   - `ablate_mag_iter`: Uses magnitude scoring during the iterative process

Sources: [lib/prune.py:379-384](), [lib/ablate.py:45-73]()

## Implementation Architecture

The ablation study functionality is implemented through the interaction of several components:

```mermaid
flowchart TD
    A["prune_ablate() function"] --> B["AblateGPT class"]
    B --> C["get_wanda_mask()"]
    B --> D["get_mag_mask()"]
    B --> E["fasterprune()"]
    
    F["Calibration Data"] --> A
    A --> G["Model Layers"]
    
    G --> H["Layer Weight Matrices"]
    H --> B
    
    C --> I["Wanda Pruning Mask"]
    D --> J["Magnitude Pruning Mask"]
    
    I --> E
    J --> E
    
    E --> K["Pruned Weights"]
    K --> G
```

### Core Components

1. **`AblateGPT` Class**: Wraps model layers and provides methods for different types of pruning.
   - Tracks input activations and calculates their statistics
   - Generates pruning masks based on different criteria
   - Implements pruning logic with weight updates

2. **Mask Generation Functions**:
   - `get_wanda_mask()`: Creates a mask using the Wanda scoring (weight magnitude × activation norm)
   - `get_mag_mask()`: Creates a mask using only weight magnitude

3. **Pruning Implementation**:
   - `fasterprune()`: Performs the actual pruning operation with weight updates

Sources: [lib/ablate.py:11-161](), [lib/prune.py:304-398]()

## Weight Importance Calculation

Different ablation methods use different approaches to calculate weight importance:

| Method | Importance Score Calculation | Implementation |
|--------|------------------------------|----------------|
| Wanda-based | `Weight magnitude × √(Activation norm)` | [lib/ablate.py:46-47]() |
| Magnitude-based | `|Weight|` (absolute value) | [lib/ablate.py:62-63]() |

For structured sparsity patterns (N:M), the implementation selects the N smallest weights out of every block of M consecutive weights:

```mermaid
flowchart LR
    A["Weight Matrix"] --> B["Importance Scoring"]
    B --> C["For each row"]
    C --> D["For each block of M columns"]
    D --> E["Select N lowest importance weights"]
    E --> F["Mark for pruning"]
    F --> G["Final Pruning Mask"]
```

Sources: [lib/ablate.py:48-56](), [lib/ablate.py:64-71]()

## Pruning Process Details

The ablation pruning process follows these steps:

1. **Calibration Data Preparation**:
   - Load calibration examples from the C4 dataset
   - Pass examples through the model to collect input activations

2. **Layer Processing**:
   - Process each layer sequentially, moving from input to output
   - For each layer, collect input-output statistics

3. **Pruning Execution**:
   - For sequential methods: Generate mask first, then apply
   - For iterative methods: Compute importance dynamically during pruning
   - Apply Hessian-based weight update to compensate for pruning

4. **Weight Updates**:
   - After pruning a weight, update remaining weights to minimize the impact

Sources: [lib/prune.py:304-398](), [lib/ablate.py:75-158]()

## Usage

To run ablation studies, use the `main.py` script with the appropriate parameters. The following command structure is used:

```
python main.py --model MODEL_NAME --nsamples NUM_SAMPLES --sparsity_ratio RATIO --sparsity_type TYPE --prune_method METHOD --save OUTPUT_DIR
```

Example script for running all ablation methods:

```mermaid
flowchart TD
    A["ablate_weight_update.sh"] --> B["Set Sparsity Type<br>(unstructured, 4:8, 2:4)"]
    B --> C["Choose Ablation Method<br>(seq/iter, wanda/mag)"]
    C --> D["Launch main.py with<br>appropriate parameters"]
    D --> E["Store results in<br>output directories"]
```

Sources: [scripts/ablate_weight_update.sh:1-32]()

## Implementation Details

### Sequential Ablation

For sequential ablation methods, the pruning mask is pre-computed before the main pruning loop:

1. `ablate_wanda_seq`: 
   - Calculates scores as `|weight| × √(activation_norm)`
   - Sorts weights by score and creates a mask for lowest scoring weights

2. `ablate_mag_seq`: 
   - Calculates scores as `|weight|`
   - Creates a mask for weights below a threshold or the smallest per block

Sources: [lib/prune.py:379-380](), [lib/prune.py:381-382](), [lib/ablate.py:45-73]()

### Iterative Ablation

For iterative methods, weight importance is calculated during the pruning process:

1. The `fasterprune` function processes the weight matrix in blocks
2. Within each block, it processes columns sequentially
3. After each weight is masked, the remaining weights are updated
4. This creates a different pruning pattern than sequential methods

This implementation follows an approach similar to SparseGPT but using either Wanda or magnitude scoring during the iterative process.

Sources: [lib/ablate.py:113-152](), [lib/prune.py:383-384]()

## Error Compensation

A key feature of the ablation implementation is the error compensation technique:

1. When a weight is pruned, its effect on the output is calculated
2. Remaining weights are adjusted to minimize the change in output
3. This helps maintain performance even at high sparsity levels

This compensation happens through these calculations:
- Error calculation: `err1 = (w - q) / d`
- Weight update: `W1[:, i:] -= err1.unsqueeze(1).matmul(Hinv1[i, i:].unsqueeze(0))`

Sources: [lib/ablate.py:145-146](), [lib/ablate.py:152]()

## Sparsity Types Support

The ablation studies support different sparsity patterns:

1. **Unstructured Sparsity**: Prunes individual weights without a specific pattern
   - Implementation: [lib/ablate.py:53-56]()

2. **N:M Structured Sparsity**: Keeps N out of every M weights
   - 2:4 Sparsity: Keep 2 weights out of every 4
   - 4:8 Sparsity: Keep 4 weights out of every 8
   - Implementation: [lib/ablate.py:48-52]()

Sources: [scripts/ablate_weight_update.sh:1-32](), [lib/ablate.py:48-56]()

## Summary

The ablation studies functionality provides a framework for analyzing different pruning strategies by allowing:

1. Comparison between Wanda-based and magnitude-based pruning
2. Evaluation of sequential versus iterative pruning approaches
3. Testing across different sparsity types (unstructured, 2:4, 4:8)

This helps researchers understand the trade-offs between different pruning approaches and their impact on model performance.

Sources: [lib/prune.py:304-398](), [lib/ablate.py:11-161](), [scripts/ablate_weight_update.sh:1-32]()

---

