<!-- source: DeepWiki mcp.deepwiki.com · repo kmeng01/rome · page 2 ROME Algorithm · fetched 2026-11-28 -->

# ROME Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rome/rome_hparams.py](rome/rome_hparams.py)
- [rome/rome_main.py](rome/rome_main.py)

</details>



## Purpose and Scope

This document covers the core ROME (Rank-One Model Editing) algorithm implementation and its primary execution flow. ROME performs targeted factual knowledge editing in large language models by applying rank-one updates to specific transformer layers. This page focuses on the main algorithm orchestration and weight update mechanics.

For detailed information about computing the left vector (u), see [Computing the U Vector](#2.1). For right vector (v) computation details, see [Computing the V Vector](#2.2). For hyperparameter configuration, see [Hyperparameter Configuration](#2.3).

## Algorithm Overview

ROME edits factual knowledge in transformer models by identifying key layers and applying carefully computed rank-one updates to their MLP weight matrices. The algorithm follows a two-stage approach: first computing directional vectors that define the edit, then applying the updates to preserve model behavior while inserting new knowledge.

### ROME Algorithm Flow

```mermaid
graph TB
    subgraph "Public Interface"
        apply_rome_to_model["apply_rome_to_model()"]
        requests["List[Dict] requests"]
        hparams["ROMEHyperParams"]
        model_tok["model, tokenizer"]
    end
    
    subgraph "Core Algorithm"
        execute_rome["execute_rome()"]
        request_loop["for request in requests"]
        layer_loop["for layer in hparams.layers"]
    end
    
    subgraph "Vector Computation"
        compute_u_func["compute_u()"]
        compute_v_func["compute_v()"]
        left_vector["left_vector: torch.Tensor"]
        right_vector["right_vector: torch.Tensor"]
    end
    
    subgraph "Weight Updates"
        upd_matrix["upd_matrix = u ⊗ v"]
        upd_matrix_match_shape["upd_matrix_match_shape()"]
        weight_update["w[...] += upd_matrix"]
        rewrite_module_tmp["hparams.rewrite_module_tmp"]
    end
    
    subgraph "Context Generation"
        get_context_templates["get_context_templates()"]
        CONTEXT_TEMPLATES_CACHE["CONTEXT_TEMPLATES_CACHE"]
        generate_fast["generate_fast()"]
    end
    
    apply_rome_to_model --> request_loop
    request_loop --> execute_rome
    execute_rome --> layer_loop
    layer_loop --> compute_u_func
    layer_loop --> compute_v_func
    
    compute_u_func --> left_vector
    compute_v_func --> right_vector
    left_vector --> upd_matrix
    right_vector --> upd_matrix
    
    upd_matrix --> upd_matrix_match_shape
    upd_matrix_match_shape --> weight_update
    rewrite_module_tmp --> weight_update
    
    get_context_templates --> CONTEXT_TEMPLATES_CACHE
    CONTEXT_TEMPLATES_CACHE --> generate_fast
    get_context_templates --> compute_u_func
    get_context_templates --> compute_v_func
```

Sources: [rome/rome_main.py:17-56](), [rome/rome_main.py:59-134]()

## Core Algorithm Implementation

The ROME algorithm centers around the `execute_rome` function, which implements the rank-one update computation and application process. The algorithm operates on each specified layer independently, computing update vectors and applying them to model weights.

### Main Execution Function

The `execute_rome` function serves as the core implementation that:

1. Processes the edit request and ensures proper tokenization
2. Retrieves target weight matrices from specified layers  
3. Computes left and right vectors for the rank-one update
4. Applies updates while preserving original model state

```mermaid
graph LR
    subgraph "Request Processing"
        request_input["request: Dict"]
        target_new_str["request['target_new']['str']"]
        space_prefix["' ' + target_new_str"]
        prompt_format["request['prompt'].format(request['subject'])"]
    end
    
    subgraph "Weight Retrieval"
        hparams_layers["hparams.layers"]
        rewrite_module_tmp["hparams.rewrite_module_tmp"]
        weight_name["f'{rewrite_module_tmp.format(layer)}.weight'"]
        nethook_get_parameter["nethook.get_parameter()"]
        weights_dict["weights: Dict[str, torch.Tensor]"]
        weights_copy["weights_copy: Dict[str, torch.Tensor]"]
    end
    
    subgraph "Layer Processing Loop"
        sorted_layers["sorted(hparams.layers)"]
        compute_u_call["compute_u(model, tok, request, hparams, layer, context_templates)"]
        compute_v_call["compute_v(model, tok, request, hparams, layer, left_vector, context_templates)"]
        left_vector_result["left_vector: torch.Tensor"]
        right_vector_result["right_vector: torch.Tensor"]
    end
    
    subgraph "Update Application"
        outer_product["left_vector.unsqueeze(1) @ right_vector.unsqueeze(0)"]
        shape_matching["upd_matrix_match_shape()"]
        weight_update_op["weights[weight_name][...] += upd_matrix"]
        deltas_record["deltas[weight_name] = (left_vector, right_vector)"]
    end
    
    subgraph "State Restoration"
        weights_restore["v[...] = weights_copy[k]"]
        deltas_return["return deltas"]
    end
    
    request_input --> target_new_str
    target_new_str --> space_prefix
    request_input --> prompt_format
    
    hparams_layers --> sorted_layers
    rewrite_module_tmp --> weight_name
    weight_name --> nethook_get_parameter
    nethook_get_parameter --> weights_dict
    weights_dict --> weights_copy
    
    sorted_layers --> compute_u_call
    compute_u_call --> left_vector_result
    left_vector_result --> compute_v_call
    compute_v_call --> right_vector_result
    
    left_vector_result --> outer_product
    right_vector_result --> outer_product
    outer_product --> shape_matching
    shape_matching --> weight_update_op
    left_vector_result --> deltas_record
    right_vector_result --> deltas_record
    
    weights_copy --> weights_restore
    deltas_record --> deltas_return
```

Sources: [rome/rome_main.py:59-134](), [rome/rome_main.py:70-78](), [rome/rome_main.py:80-89]()

## Rank-One Update Mechanism

The core mathematical operation in ROME is the rank-one update: `W := W + u ⊗ v`, where `u` is the left vector, `v` is the right vector, and `⊗` denotes the outer product. This update modifies the weight matrix in a specific direction while minimizing broader changes to model behavior.

### Update Matrix Computation and Application

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `left_vector` | Direction of weight change | Computed by `compute_u()` using covariance statistics |
| `right_vector` | Magnitude and target of change | Optimized by `compute_v()` using gradient descent |
| `upd_matrix` | Rank-one update matrix | `left_vector.unsqueeze(1) @ right_vector.unsqueeze(0)` |
| `upd_matrix_match_shape()` | Shape compatibility | Handles GPT-2/GPT-J weight transposition differences |

The algorithm handles model-specific weight matrix orientations through the `upd_matrix_match_shape` function, which addresses the fact that different transformer architectures store weights in transposed formats.

Sources: [rome/rome_main.py:114-125](), [rome/rome_main.py:137-151]()

## Context Template Generation

ROME uses diverse context templates to ensure robust edits that generalize across different prompt formulations. The `get_context_templates` function generates and caches these templates using the model's own text generation capabilities.

### Context Template System

```mermaid
graph TB
    subgraph "Template Cache Management"
        CONTEXT_TEMPLATES_CACHE["CONTEXT_TEMPLATES_CACHE: global variable"]
        cache_check["if CONTEXT_TEMPLATES_CACHE is None"]
        cache_populate["Generate new templates"]
        cache_return["Return cached templates"]
    end
    
    subgraph "Template Generation"
        base_template["['{}']"]
        generate_fast_call["generate_fast(model, tok, ['<|endoftext|>'], ...)"]
        length_params["hparams.context_template_length_params"]
        n_gen_per_prompt["n_gen_per_prompt"]
        max_out_len["max_out_len"]
    end
    
    subgraph "Template Processing"
        generated_text["Generated text outputs"]
        template_format["x + '. {}'"]
        template_list["List of formatted templates"]
        template_cache_update["CONTEXT_TEMPLATES_CACHE = templates"]
    end
    
    cache_check --> cache_populate
    cache_check --> cache_return
    cache_populate --> base_template
    cache_populate --> length_params
    
    length_params --> generate_fast_call
    n_gen_per_prompt --> generate_fast_call
    max_out_len --> generate_fast_call
    generate_fast_call --> generated_text
    
    generated_text --> template_format
    base_template --> template_list
    template_format --> template_list
    template_list --> template_cache_update
    template_cache_update --> cache_return
```

Sources: [rome/rome_main.py:154-177](), [rome/rome_main.py:158-173]()

## Integration with Model Weights

The ROME algorithm directly modifies transformer model weights through PyTorch's parameter system. It uses the `nethook` utility to access specific layer parameters and applies in-place updates while maintaining gradient computation compatibility.

### Weight Management Strategy

The algorithm employs a careful weight management strategy:

1. **Retrieval**: Uses `nethook.get_parameter()` to access weight tensors at specified layers
2. **Backup**: Creates detached clones of original weights for restoration
3. **Update**: Applies rank-one updates in-place during computation
4. **Restoration**: Restores original weights after computing deltas
5. **Final Application**: Applies final updates through `apply_rome_to_model`

This approach ensures that the model state remains unchanged during the computation phase, with actual edits applied only when explicitly requested.

Sources: [rome/rome_main.py:42-52](), [rome/rome_main.py:128-131]()

---

