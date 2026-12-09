<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/wanda · page 5 OPT Model Support · fetched 2026-11-28 -->

# OPT Model Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/prune_opt.py](lib/prune_opt.py)
- [main_opt.py](main_opt.py)

</details>



## Purpose and Scope

This document explains how the Wanda repository supports the pruning of OPT (Open Pre-trained Transformer) models. It covers the implementation details specific to OPT model architecture, available pruning methods, and how to use them effectively. For general information about pruning methods, see [Pruning Methods](#2.1).

## Overview of OPT Model Support

OPT models are transformer-based language models developed by Meta AI. The Wanda repository provides a dedicated pipeline for pruning these models using various techniques including Wanda, magnitude-based, and SparseGPT pruning.

```mermaid
flowchart TD
    A["main_opt.py"] --> B["Load OPT Model"]
    B --> C["Prepare Calibration Data"]
    C --> D["Select Pruning Method"]
    
    D --> E["prune_wanda()"]
    D --> F["prune_magnitude()"]
    D --> G["prune_sparsegpt()"]
    D --> H["prune_ablate()"]
    
    E --> I["Evaluate Pruned Model"]
    F --> I
    G --> I
    H --> I
    
    I --> J["Perplexity Evaluation"]
    I --> K["Zero-shot Evaluation"]
    
    I --> L["Save Results"]
    I --> M["Save Pruned Model (Optional)"]
```

Sources: [main_opt.py:28-109](), [lib/prune_opt.py:102-372]()

## OPT Model Architecture and Pruning Interface

OPT models have a specific architecture that must be navigated to access the weights for pruning. Unlike some other models, OPT uses a decoder-only transformer structure where the layers are accessed through `model.model.decoder.layers`.

```mermaid
flowchart TD
    A["OPT Model"] --> B["model.model.decoder.layers"]
    B --> C["Layer 0"]
    B --> D["Layer 1"]
    B --> E["..."]
    B --> F["Layer N"]
    
    C --> G["find_layers()"]
    G --> H["Linear Layers"]
    
    H --> I["self_attn.q_proj"]
    H --> J["self_attn.k_proj"]
    H --> K["self_attn.v_proj"]
    H --> L["self_attn.out_proj"]
    H --> M["fc1"]
    H --> N["fc2"]
```

Sources: [lib/prune_opt.py:11-30](), [lib/prune_opt.py:124-186]()

## Command Line Usage

The `main_opt.py` script provides a command-line interface for pruning OPT models with various options.

| Argument | Description | Possible Values |
|----------|-------------|----------------|
| `--model` | The OPT model to prune | Any HuggingFace OPT model identifier |
| `--sparsity_ratio` | Target sparsity level | Float between 0 and 1 |
| `--sparsity_type` | Type of sparsity pattern | "unstructured", "4:8", "2:4" |
| `--prune_method` | Pruning algorithm to use | "magnitude", "wanda", "sparsegpt", "ablate_mag_seq", etc. |
| `--nsamples` | Number of calibration samples | Integer (default: 128) |
| `--save` | Path to save results | Directory path |
| `--save_model` | Path to save pruned model | Directory path |
| `--eval_zero_shot` | Enable zero-shot evaluation | Flag |

Sources: [main_opt.py:28-43]()

## Pruning Methods for OPT Models

The repository implements several pruning methods specifically adapted for OPT models:

```mermaid
flowchart TD
    A["OPT Pruning Methods"] --> B["Magnitude Pruning"]
    A --> C["Wanda Pruning"]
    A --> D["SparseGPT Pruning"]
    A --> E["Ablation Studies"]
    
    B --> F["Sort weights by absolute value"]
    B --> G["Prune smallest weights"]
    
    C --> H["Calculate activation norms"]
    C --> I["Weight scores = magnitude × activation"]
    C --> J["Prune based on scores"]
    
    D --> K["Calculate second-order information"]
    D --> L["Optimize weight removal"]
    
    E --> M["Sequential or Iterative removal"]
    E --> N["Analysis of impact"]
```

Sources: [lib/prune_opt.py:102-123](), [lib/prune_opt.py:124-187](), [lib/prune_opt.py:189-276](), [lib/prune_opt.py:277-372]()

### Magnitude Pruning

Magnitude pruning removes weights with the smallest absolute values. For OPT models, the implementation traverses through each layer in the decoder stack and prunes weights based on their magnitudes.

```mermaid
flowchart LR
    A["prune_magnitude()"] --> B["Find linear layers"]
    B --> C["Calculate weight magnitudes"]
    C --> D["Determine threshold or N:M pattern"]
    D --> E["Create pruning mask"]
    E --> F["Set masked weights to zero"]
```

Sources: [lib/prune_opt.py:102-123]()

### Wanda Pruning

Wanda pruning extends magnitude pruning by incorporating activation information. It calculates importance scores by multiplying weight magnitudes with the norms of input activations.

```mermaid
flowchart TD
    A["prune_wanda()"] --> B["Load calibration data"]
    B --> C["Prepare calibration input"]
    C --> D["Process layers sequentially"]
    D --> E["Find linear layers"]
    E --> F["Collect activations"]
    F --> G["Calculate activation norms"]
    G --> H["Compute importance scores"]
    H --> I["Create pruning mask"]
    I --> J["Set masked weights to zero"]
    J --> K["Forward pass with pruned layer"]
    K --> D
```

Sources: [lib/prune_opt.py:124-187]()

## Calibration Process

All pruning methods except pure magnitude pruning use a calibration process to collect activation statistics:

```mermaid
flowchart TD
    A["prepare_calibration_input()"] --> B["Load calibration data from C4 dataset"]
    B --> C["Disable model caching"]
    C --> D["Hook first layer to capture inputs"]
    D --> E["Forward pass with batches"]
    E --> F["Collect input tensors and attention masks"]
    F --> G["Return calibration data"]
```

Sources: [lib/prune_opt.py:58-92]()

## Handling Large OPT Models

The implementation includes special handling for large OPT models (30B and 66B parameters) that may not fit on a single GPU:

```mermaid
flowchart TD
    A["get_llm()"] --> B["Load model with device_map='auto'"]
    B --> C["Check model size"]
    C -->|"30B or 66B"| D["Use model.hf_device_map for multi-GPU"]
    C -->|"Smaller models"| E["Use single GPU"]
    D --> F["Transfer tensors between devices"]
    E --> F
    F --> G["Process each layer on appropriate device"]
```

Sources: [main_opt.py:16-26](), [main_opt.py:62-64](), [lib/prune_opt.py:234-237]()

## Sparsity Verification

The repository provides functionality to check and verify the achieved sparsity after pruning:

```mermaid
flowchart TD
    A["check_sparsity()"] --> B["Disable model caching"]
    B --> C["Access decoder layers"]
    C --> D["For each layer"]
    D --> E["Find linear layers"]
    E --> F["Count zero and non-zero elements"]
    F --> G["Calculate per-layer sparsity"]
    G --> D
    D --> H["Return overall sparsity ratio"]
```

Sources: [lib/prune_opt.py:32-56](), [main_opt.py:79-81]()

## Evaluation

After pruning, OPT models are evaluated using:

1. **Perplexity on WikiText**: Tests language modeling capability
2. **Zero-Shot Task Performance**: Evaluates on tasks like BoolQ, RTE, HellaSwag, etc.

Sources: [main_opt.py:83-103]()

## Example Usage

To prune an OPT model using Wanda with 50% unstructured sparsity:

```bash
python main_opt.py \
  --model facebook/opt-1.3b \
  --prune_method wanda \
  --sparsity_ratio 0.5 \
  --sparsity_type unstructured \
  --nsamples 128 \
  --save ./results \
  --eval_zero_shot
```

For N:M structured pruning (2:4):

```bash
python main_opt.py \
  --model facebook/opt-1.3b \
  --prune_method wanda \
  --sparsity_ratio 0.5 \
  --sparsity_type 2:4 \
  --nsamples 128 \
  --save ./results
```

Sources: [main_opt.py:28-109]()

## Implementation Details

### Finding Layers

The `find_layers` function recursively searches for specific layer types (e.g., `nn.Linear`) within the OPT model:

```mermaid
flowchart TD
    A["find_layers()"] --> B["Check if current module is target layer type"]
    B -->|"Yes"| C["Add to results dictionary"]
    B -->|"No"| D["Iterate through child modules"]
    D --> E["Recursively call find_layers() on each child"]
    E --> F["Combine results"]
    F --> G["Return dictionary of found layers"]
```

Sources: [lib/prune_opt.py:11-30]()

### Structured Sparsity Support

The implementation supports N:M structured sparsity patterns, where N out of every M consecutive weights are retained:

```mermaid
flowchart TD
    A["N:M Structured Pruning"] --> B["Set prune_n, prune_m from type"]
    B --> C["For each block of M weights"]
    C --> D["Find N smallest weights"]
    D --> E["Create mask to keep N, prune M-N"]
    E --> F["Apply mask to weights"]
```

Sources: [main_opt.py:50-53](), [lib/prune_opt.py:112-118](), [lib/prune_opt.py:166-171]()

## Compatibility Notes

The OPT model support is specifically designed for Meta's OPT architecture and may require adaptations for other transformer models. The current implementation has been tested with OPT models of various sizes from 125M to 66B parameters.

Sources: [main_opt.py:62-64]()

---

