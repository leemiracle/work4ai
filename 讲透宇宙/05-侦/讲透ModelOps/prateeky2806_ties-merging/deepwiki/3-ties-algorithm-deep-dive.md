<!-- source: DeepWiki mcp.deepwiki.com · repo prateeky2806/ties-merging · page 3 TIES Algorithm Deep Dive · fetched 2026-11-28 -->

# TIES Algorithm Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/ties_minimal.ipynb](src/ties_minimal.ipynb)

</details>



This document provides a comprehensive technical explanation of the TIES-Merging algorithm, covering its mathematical foundations, implementation details, and comparison with alternative model merging strategies. The material focuses on the core algorithmic components and their code implementations within the repository.

For information about system architecture and how TIES fits into the broader framework, see [System Architecture](#4). For practical usage examples and configuration, see [Getting Started](#2).

## Problem Formulation and Mathematical Foundation

The TIES-Merging algorithm addresses the challenge of merging multiple task-specific fine-tuned models while resolving parameter interference. The fundamental concept operates on **task vectors**, which represent the parameter differences between fine-tuned models and their shared pre-trained base model.

Given a pre-trained model θ₀ and multiple fine-tuned models θ₁, θ₂, ..., θₙ, task vectors are computed as:

```
τᵢ = θᵢ - θ₀
```

The goal is to merge these task vectors into a single unified vector τ̂ that preserves capabilities from all source tasks while minimizing interference.

### Core Algorithm Components

```mermaid
graph TD
    subgraph "Input Processing"
        PTM["Pre-trained Model θ₀"]
        FT1["Fine-tuned Model θ₁"]
        FT2["Fine-tuned Model θ₂"]
        FTN["Fine-tuned Model θₙ"]
    end
    
    subgraph "Task Vector Creation"
        TV1["Task Vector τ₁ = θ₁ - θ₀"]
        TV2["Task Vector τ₂ = θ₂ - θ₀"]
        TVN["Task Vector τₙ = θₙ - θ₀"]
    end
    
    subgraph "TIES Algorithm Steps"
        TRIM["1. TRIM: topk_values_mask()"]
        ELECT["2. ELECT: resolve_sign()"]  
        SIGN["3. SIGN: Apply Majority Direction"]
        MERGE["4. MERGE: disjoint_merge()"]
    end
    
    subgraph "Output"
        FINAL["Merged Model θ̂ = θ₀ + λτ̂"]
    end
    
    PTM --> TV1 & TV2 & TVN
    FT1 --> TV1
    FT2 --> TV2
    FTN --> TVN
    
    TV1 & TV2 & TVN --> TRIM
    TRIM --> ELECT
    ELECT --> SIGN
    SIGN --> MERGE
    MERGE --> FINAL
```

**Sources:** [src/ties_minimal.ipynb:277-294](), [README.md:78-87]()

## Step 1: TRIM - Redundant Parameter Removal

The trimming step eliminates parameters with small magnitudes that contribute minimally to task performance but may cause interference when merged. This is implemented via top-k selection based on parameter magnitude.

### Implementation Details

The `topk_values_mask` function performs magnitude-based parameter selection:

```mermaid
graph LR
    subgraph "topk_values_mask Function"
        INPUT["Task Vectors Matrix M"]
        RESHAPE["Reshape to (n_models, n_params)"]
        TOPK["K-th Value Selection by Magnitude"]
        MASK["Create Boolean Mask"]
        APPLY["Apply Mask: M * mask"]
    end
    
    INPUT --> RESHAPE
    RESHAPE --> TOPK
    TOPK --> MASK
    MASK --> APPLY
```

The algorithm keeps the top (1-K)% parameters by magnitude for each model, where K is the trimming threshold (typically 20% as shown in examples).

**Key Parameters:**
- `K`: Trimming percentage (e.g., 20 for top 80% retention)
- `return_mask`: Boolean flag for mask return

**Sources:** [src/ties_minimal.ipynb:207-228](), [README.md:81-86]()

## Step 2: ELECT - Sign Conflict Resolution

After trimming, parameters may have conflicting signs across different task vectors. The election step resolves these conflicts using majority voting to determine the dominant direction for each parameter.

### Sign Resolution Algorithm

```mermaid
graph TD
    subgraph "resolve_sign Function Flow"
        TRIMMED["Trimmed Task Vectors"]
        SUMAXIS["Sum Across Models: sum(dim=0)"]
        SIGNFUNC["Apply torch.sign()"]
        MAJORITY["Majority Sign Determination"]
        ZEROS["Handle Zero Cases"]
        RESOLVED["Final Sign Vector"]
    end
    
    TRIMMED --> SUMAXIS
    SUMAXIS --> SIGNFUNC  
    SIGNFUNC --> MAJORITY
    MAJORITY --> ZEROS
    ZEROS --> RESOLVED
    
    subgraph "resolve_zero_signs Function"
        ZEROCHECK["Identify Zero Elements"]
        MAJORITYDIR["Compute Majority Direction"]
        ASSIGN["Assign Majority Sign to Zeros"]
    end
    
    ZEROS --> ZEROCHECK
    ZEROCHECK --> MAJORITYDIR
    MAJORITYDIR --> ASSIGN
```

The `resolve_sign` function computes the element-wise sum across all task vectors and applies the sign function to determine the dominant direction. Zero values are resolved using the overall majority direction.

**Sources:** [src/ties_minimal.ipynb:240-243](), [src/ties_minimal.ipynb:230-237]()

## Step 3: SIGN - Consistent Direction Application

This step ensures all selected parameters align with the elected signs, creating consistency in parameter directions before aggregation.

## Step 4: MERGE - Disjoint Aggregation

The final merging step aggregates parameters using disjoint sets based on the resolved signs. Only parameters that agree with the majority direction contribute to the final merged vector.

### Disjoint Merge Implementation

```mermaid
graph TD
    subgraph "disjoint_merge Function"
        SIGNED["Sign-Resolved Vectors"]
        SELECT["Select Matching Sign Parameters"]
        AGG["Apply Aggregation Method"]
        RESULT["Merged Task Vector"]
    end
    
    subgraph "Aggregation Methods"
        MEAN["Mean: sum/count"]
        SUM["Sum: direct addition"]
        MAX["Max: maximum magnitude"]
    end
    
    SIGNED --> SELECT
    SELECT --> AGG
    AGG --> RESULT
    
    AGG --> MEAN & SUM & MAX
```

The `disjoint_merge` function supports multiple aggregation strategies:
- **dis-mean**: Average of parameters with matching signs
- **dis-sum**: Sum of parameters with matching signs  
- **dis-max**: Maximum magnitude with sign preservation

**Sources:** [src/ties_minimal.ipynb:246-275]()

## Complete TIES Implementation

The `ties_merging` function orchestrates all four steps:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `ties_merging` | Main orchestration | `reset_thresh`, `merge_func` |
| `topk_values_mask` | Parameter trimming | `K` (threshold percentage) |
| `resolve_sign` | Sign conflict resolution | Method: "majority" |
| `disjoint_merge` | Final aggregation | `merge_func`: "dis-mean", "dis-sum", "dis-max" |

**Sources:** [src/ties_minimal.ipynb:277-294]()

## Comparison with Alternative Methods

### Task Vector Merging

Simple task vector merging averages all task vectors without conflict resolution:

```mermaid
graph LR
    subgraph "Task Vector Method"
        TV["Task Vectors"]
        SUM["Simple Summation"]
        SCALE["Scale by λ"]
        ADD["Add to Pre-trained Model"]
    end
    
    TV --> SUM
    SUM --> SCALE
    SCALE --> ADD
```

**Sources:** [src/ties_minimal.ipynb:367-371]()

### Method Comparison Table

| Method | Conflict Resolution | Parameter Selection | Aggregation |
|--------|-------------------|-------------------|-------------|
| Basic Averaging | None | All parameters | Simple mean |
| Task Vectors | None | All parameters | Scaled sum |
| TIES-Merging | Majority voting | Top-k selection | Disjoint aggregation |

## Configuration Parameters

The TIES algorithm exposes several key configuration parameters through command-line arguments:

| Parameter | Example Values | Description |
|-----------|---------------|-------------|
| `redundant` | `topk20` | Trimming threshold (20% removal) |
| `elect` | `mass` | Sign resolution method |
| `agg` | `dis-mean` | Aggregation strategy |
| `scale` | `linear+0.8+2.51+0.1` | Scaling factor range |

**Example Usage:**
```bash
python ./src/ties_merging.py -c configs/t5_large.json -i t5_mixture -m t5_mixture -f topk20_mass_dis-mean_linear+0.8+2.51+0.1
```

**Sources:** [README.md:78-87](), [README.md:107-115]()

## Model State Management

The implementation includes utilities for converting between model state dictionaries and flat parameter vectors to enable efficient mathematical operations:

### Key Utility Functions

```mermaid
graph TD
    subgraph "State Dict Utilities"
        SD2V["state_dict_to_vector()"]
        V2SD["vector_to_state_dict()"]
        CHECK["check_parameterNamesMatch()"]
        EQUAL["check_state_dicts_equal()"]
    end
    
    subgraph "Model Processing"
        STATEDICT["Model State Dict"]
        VECTOR["Flat Parameter Vector"]
        OPERATIONS["Mathematical Operations"]
    end
    
    STATEDICT --> SD2V
    SD2V --> VECTOR
    VECTOR --> OPERATIONS
    OPERATIONS --> VECTOR
    VECTOR --> V2SD
    V2SD --> STATEDICT
```

These utilities handle the conversion between PyTorch state dictionaries and flat tensors, enabling efficient vectorized operations on model parameters while preserving model structure.

**Sources:** [src/ties_minimal.ipynb:34-96]()

---

