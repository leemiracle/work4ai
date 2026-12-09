# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [baselines/README.md](baselines/README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the ROME (Rank-One Model Editing) repository, which implements a method for efficiently editing factual associations in large language models. The system enables targeted knowledge updates in autoregressive transformers like GPT-2 XL and GPT-J without requiring full model retraining.

For detailed information about the core ROME algorithm implementation, see [ROME Algorithm](#2). For causal analysis tools, see [Causal Tracing](#3). For evaluation methodologies and baseline comparisons, see [Evaluation Framework](#4) and [Baseline Methods](#5).

## What is ROME?

ROME (Rank-One Model Editing) is a technique for locating and editing factual associations in large language models by making precise, targeted updates to model weights. The method works by identifying key layers responsible for factual recall and applying rank-one matrix updates to modify specific knowledge without affecting the model's broader capabilities.

The system supports editing requests of the form:
```python
request = {
    "prompt": "{} plays the sport of",
    "subject": "LeBron James", 
    "target_new": {"str": "football"}
}
```

This would modify the model to associate "LeBron James" with "football" instead of "basketball" when prompted.

**Sources:** [README.md:1-4](), [README.md:61-73]()

## System Architecture

```mermaid
graph TB
    subgraph "Core ROME System"
        rome_main["rome_main.py<br/>apply_rome_to_model()"]
        compute_u["compute_u.py<br/>Left vector computation"]
        compute_v["compute_v.py<br/>Right vector optimization"]
        rome_hparams["rome_hparams.py<br/>ROMEHyperParams"]
    end
    
    subgraph "Analysis Tools"
        causal_trace["experiments/causal_trace.py<br/>trace_with_patch()"]
        layer_stats["rome/layer_stats.py<br/>LayerStats computation"]
        repr_tools["rome/repr_tools.py<br/>get_reprs_at_word_tokens()"]
    end
    
    subgraph "Evaluation System"
        evaluate["experiments/evaluate.py<br/>main evaluation runner"]
        summarize["experiments/summarize.py<br/>result aggregation"]
        eval_utils["experiments/eval_utils.py<br/>compute_rewrite_quality()"]
    end
    
    subgraph "Baseline Methods"
        ft_main["baselines/ft/ft_main.py<br/>apply_ft_to_model()"]
        mend_main["baselines/mend/mend_main.py<br/>apply_mend_to_model()"]
        efk_main["baselines/efk/efk_main.py<br/>apply_efk_to_model()"]
        kn_main["baselines/kn/kn_main.py<br/>apply_kn_to_model()"]
    end
    
    subgraph "Data and Configuration"
        datasets["dsets/<br/>CounterFact, zsRE"]
        hparams_configs["hparams/<br/>JSON configurations"]
        globals_config["globals.yml<br/>Global settings"]
    end
    
    rome_main --> compute_u
    rome_main --> compute_v
    rome_hparams --> rome_main
    
    causal_trace --> layer_stats
    layer_stats --> compute_u
    repr_tools --> rome_main
    
    evaluate --> rome_main
    evaluate --> ft_main
    evaluate --> mend_main
    evaluate --> efk_main
    evaluate --> kn_main
    
    evaluate --> eval_utils
    eval_utils --> summarize
    
    datasets --> evaluate
    hparams_configs --> evaluate
    globals_config --> evaluate
```

**Sources:** [README.md:14-23](), [README.md:85-134](), [baselines/README.md:1-6]()

## Core Components and Code Entities

```mermaid
graph LR
    subgraph "ROME Algorithm Flow"
        request_input["`Edit Request
        {prompt, subject, target_new}`"]
        
        apply_rome["apply_rome_to_model()<br/>[rome/rome_main.py:24-100]()"]
        
        layer_stats_comp["LayerStats.from_model()<br/>[rome/layer_stats.py:45-80]()"]
        
        compute_u_func["compute_u()<br/>[rome/compute_u.py:15-60]()"]
        compute_v_func["compute_v()<br/>[rome/compute_v.py:25-120]()"]
        
        weight_update["`Rank-1 Update
        W := W + u ⊗ v`"]
        
        model_output["Edited Model"]
    end
    
    subgraph "Supporting Systems"
        tokenizer_utils["get_reprs_at_word_tokens()<br/>[rome/repr_tools.py:30-85]()"]
        
        causal_analysis["trace_with_patch()<br/>[experiments/causal_trace.py:180-250]()"]
        
        evaluation_quality["compute_rewrite_quality_counterfact()<br/>[experiments/eval_utils.py:25-80]()"]
        
        alg_dict["`ALG_DICT registry
        {'ROME': (ROMEHyperParams, apply_rome_to_model)}`"]
    end
    
    request_input --> apply_rome
    apply_rome --> layer_stats_comp
    apply_rome --> compute_u_func
    apply_rome --> compute_v_func
    compute_u_func --> weight_update
    compute_v_func --> weight_update
    weight_update --> model_output
    
    tokenizer_utils --> apply_rome
    causal_analysis --> layer_stats_comp
    model_output --> evaluation_quality
    alg_dict --> apply_rome
```

**Sources:** [README.md:119-124](), [README.md:61-73](), [README.md:85-92]()

## Key Features and Capabilities

### Model Editing
- **Primary Algorithm**: `apply_rome_to_model()` function in [rome/rome_main.py]() implements the core rank-one editing process
- **Supported Models**: GPT-2 XL (1.5B parameters) and GPT-J (6B parameters) via HuggingFace transformers
- **Edit Types**: Factual association modifications using structured edit requests

### Causal Analysis  
- **Causal Tracing**: `trace_with_patch()` function identifies which model components are responsible for specific factual recalls
- **Layer Statistics**: `LayerStats` class computes and caches second-moment statistics needed for editing
- **Representation Extraction**: `get_reprs_at_word_tokens()` extracts token representations from transformer layers

### Evaluation Framework
- **Quality Metrics**: `compute_rewrite_quality_counterfact()` and `compute_rewrite_quality_zsre()` evaluate edit efficacy, generalization, and specificity
- **Baseline Comparisons**: Integration with fine-tuning, MEND, Knowledge Editor, and Knowledge Neurons methods
- **Result Management**: Automated result storage, aggregation, and analysis through `evaluate.py` and `summarize.py`

### Interactive Tools
- **Notebooks**: Jupyter notebooks for causal tracing ([notebooks/causal_trace.ipynb]()) and ROME demonstrations ([notebooks/rome.ipynb]())
- **Demo Interface**: Interactive editing demonstrations via `experiments/demo.py`

**Sources:** [README.md:1-4](), [README.md:31-38](), [README.md:79-112]()

## System Integration and Workflow

| Component | Entry Point | Configuration | Output |
|-----------|-------------|---------------|---------|
| **ROME Editing** | `apply_rome_to_model()` | `hparams/ROME/gpt2-xl.json` | Modified model weights |
| **Causal Tracing** | `trace_with_patch()` | Notebook parameters | Causal effect measurements |
| **Evaluation** | `experiments.evaluate` CLI | `--alg_name`, `--model_name` flags | JSON result files |
| **Analysis** | `experiments.summarize` CLI | `--dir_name`, `--runs` flags | Aggregated metrics |

The system follows a modular architecture where each algorithm (ROME, fine-tuning, MEND, etc.) implements the same interface pattern:
1. Hyperparameter class extending `HyperParams` 
2. Main function `apply_X_to_model()` returning edited model and original weights
3. Registration in `ALG_DICT` within [experiments/evaluate.py]()

**Sources:** [README.md:119-134](), [README.md:94-111]()

## Getting Started

The typical workflow involves:
1. **Installation**: Setup via `./scripts/setup_conda.sh`
2. **Interactive Exploration**: Use [notebooks/rome.ipynb]() for basic editing experiments
3. **Causal Analysis**: Run [notebooks/causal_trace.ipynb]() to understand model behavior
4. **Systematic Evaluation**: Execute `python3 -m experiments.evaluate` for comprehensive testing
5. **Result Analysis**: Use `python3 -m experiments.summarize` for metric aggregation

For detailed implementation guides, see the respective component documentation: [ROME Algorithm](#2), [Causal Tracing](#3), [Evaluation Framework](#4), and [Interactive Examples](#6).

**Sources:** [README.md:24-29](), [README.md:85-111]()

---

# Page: ROME Algorithm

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

# Page: Computing the U Vector

# Computing the U Vector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rome/compute_u.py](rome/compute_u.py)

</details>



## Purpose and Scope

This document explains the computation of the left vector (u) in ROME's rank-1 update matrix. The u vector determines the **direction** of the model edit within the weight space of a specific layer. This is distinct from the right vector (v) computation covered in [Computing the V Vector](#2.2), which determines the **magnitude** of the edit.

The u vector computation involves token selection strategies, representation extraction, and optional inverse covariance adjustments to optimize the editing direction.

## Overview

The u vector computation process transforms contextual token representations into a normalized direction vector that will be used in the rank-1 weight update `W := W + u ⊗ v`. The computation occurs in the `compute_u()` function and involves several key steps:

```mermaid
graph TD
    request["request (Dict)"] --> token_selection["Token Selection Strategy"]
    context_templates["context_templates (List[str])"] --> repr_extraction["Representation Extraction"]
    hparams["hparams (ROMEHyperParams)"] --> token_selection
    hparams --> mom2_check["mom2_adjustment Check"]
    
    token_selection --> subject_strategy["subject_* strategy"]
    token_selection --> last_strategy["last strategy"]
    
    subject_strategy --> get_reprs_at_word_tokens["repr_tools.get_reprs_at_word_tokens"]
    last_strategy --> get_reprs_at_idxs["repr_tools.get_reprs_at_idxs"]
    
    get_reprs_at_word_tokens --> mean_repr["cur_repr = mean(0)"]
    get_reprs_at_idxs --> mean_repr
    
    mean_repr --> mom2_check
    mom2_check --> apply_inv_cov["get_inv_cov() @ u"]
    mom2_check --> skip_inv_cov["u unchanged"]
    
    apply_inv_cov --> normalize["u / u.norm()"]
    skip_inv_cov --> normalize
    
    normalize --> u_vector["u (torch.Tensor)"]
```

Sources: [rome/compute_u.py:58-121]()

## Token Selection Strategies

The u vector computation supports two primary token selection strategies, controlled by the `hparams.fact_token` parameter:

### Subject-based Selection

When `hparams.fact_token` starts with `"subject_"`, the system extracts representations at tokens corresponding to the subject entity:

| Parameter Pattern | Behavior | Code Reference |
|------------------|----------|----------------|
| `subject_last` | Last subtoken of subject | [rome/compute_u.py:80-90]() |
| `subject_first` | First subtoken of subject | [rome/compute_u.py:80-90]() |
| `subject_*` | Specified subtoken position | [rome/compute_u.py:88]() |

```mermaid
graph LR
    subject_strategy["hparams.fact_token = 'subject_*'"] --> extract_word["word = request['subject']"]
    extract_word --> format_templates["Format context_templates with request['prompt']"]
    format_templates --> get_reprs_at_word_tokens["repr_tools.get_reprs_at_word_tokens()"]
    get_reprs_at_word_tokens --> subtoken_param["subtoken = hparams.fact_token[8:]"]
    subtoken_param --> word_repr_args["Apply word_repr_args"]
    word_repr_args --> mean_operation["Take mean across contexts"]
```

### Last Token Selection

When `hparams.fact_token` equals `"last"`, the system uses the final token of the formatted prompt:

```mermaid
graph LR
    last_strategy["hparams.fact_token = 'last'"] --> format_full["Format templates with full prompt"]
    format_full --> get_reprs_at_idxs["repr_tools.get_reprs_at_idxs()"]
    get_reprs_at_idxs --> last_idx["idxs = [[-1]]"]
    last_idx --> extract_last["Extract representations at last position"]
    extract_last --> mean_contexts["Take mean across contexts"]
```

Sources: [rome/compute_u.py:80-105]()

## Inverse Covariance Adjustment

The optional `mom2_adjustment` applies an inverse covariance transformation to the raw token representation, implementing a whitening operation that accounts for the statistical properties of activations at the target layer.

### Covariance Matrix Computation

The `get_inv_cov()` function manages the computation and caching of inverse covariance matrices:

```mermaid
graph TD
    get_inv_cov["get_inv_cov()"] --> cache_check["Check inv_mom2_cache"]
    cache_check --> cache_hit["Cache Hit"]
    cache_check --> cache_miss["Cache Miss"]
    
    cache_miss --> layer_stats["layer_stats()"]
    layer_stats --> mom2_params["mom2_dataset, mom2_n_samples, mom2_dtype"]
    mom2_params --> collect_mom2["to_collect=['mom2']"]
    collect_mom2 --> compute_inverse["torch.inverse(stat.mom2.moment())"]
    compute_inverse --> cache_store["Store in inv_mom2_cache"]
    cache_store --> return_matrix["Return inverse matrix"]
    
    cache_hit --> return_matrix
```

### Cache Management

The caching system uses a global dictionary with model-layer composite keys:

| Component | Purpose | Code Reference |
|-----------|---------|----------------|
| `inv_mom2_cache` | Global cache dictionary | [rome/compute_u.py:15]() |
| Cache key | `(model_name, layer_name)` tuple | [rome/compute_u.py:34]() |
| Model name | Sanitized `model.config._name_or_path` | [rome/compute_u.py:33]() |

Sources: [rome/compute_u.py:18-55]()

## Implementation Details

### Word Representation Arguments

The `word_repr_args` dictionary configures the representation extraction process:

```mermaid
graph LR
    word_repr_args["word_repr_args"] --> model_param["model: AutoModelForCausalLM"]
    word_repr_args --> tok_param["tok: AutoTokenizer"]
    word_repr_args --> layer_param["layer: int"]
    word_repr_args --> module_template["module_template: hparams.rewrite_module_tmp"]
    word_repr_args --> track_param["track: 'in'"]
    
    module_template --> format_layer["Format with layer number"]
    track_param --> input_activations["Extract input activations"]
```

### Normalization Process

The final u vector undergoes L2 normalization to ensure unit length:

```python
return u / u.norm()
```

This normalization is critical because the rank-1 update magnitude is controlled by the v vector, while u only determines direction.

### Integration with ROME Pipeline

The `compute_u()` function integrates with the broader ROME algorithm:

```mermaid
graph TD
    rome_main["rome_main.apply_rome_to_model()"] --> compute_u_call["compute_u()"]
    compute_u_call --> layer_selection["Target layer from hparams"]
    layer_selection --> context_generation["Generate context_templates"]
    context_generation --> u_computation["U vector computation"]
    u_computation --> rank_one_update["Combine with v for rank-1 update"]
```

Sources: [rome/compute_u.py:58-121]()

---

# Page: Computing the V Vector

# Computing the V Vector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rome/compute_v.py](rome/compute_v.py)

</details>



## Purpose and Scope

This document details the computation of the right vector (v) in ROME's rank-1 weight update. The v vector represents the magnitude and direction of the change needed to inject new factual knowledge into the model. This process involves a gradient-based optimization procedure that balances multiple objectives: accurately rewriting the target fact, preserving the model's general behavior, and maintaining bounded perturbations.

For information about computing the left vector (u), see [Computing the U Vector](#2.1). For overall ROME hyperparameter configuration, see [Hyperparameter Configuration](#2.3).

## Overview

The v vector computation is implemented in the `compute_v()` function and represents the core optimization challenge in ROME. Unlike the u vector which is computed analytically, the v vector requires iterative optimization to balance competing objectives.

### High-Level Process Flow

```mermaid
graph TD
    input["compute_v()"] --> tokenize["Tokenize target_new"]
    tokenize --> prompts["Create rewriting_prompts + kl_prompts"]
    prompts --> delta["Initialize delta vector (requires_grad=True)"]
    delta --> opt_loop["Optimization Loop (v_num_grad_steps)"]
    
    opt_loop --> forward["Forward pass with edit_output_fn"]
    forward --> losses["Compute NLL + KL + Weight Decay losses"]
    losses --> backward["Backward pass + optimizer step"]
    backward --> project["Project delta within L2 ball"]
    project --> check_conv["Check convergence"]
    check_conv --> |"not converged"| opt_loop
    check_conv --> |"converged"| linear_solve["Solve linear system: v = (target - cur_output) / dot(cur_input, u)"]
    linear_solve --> return_v["Return right_vector"]
```

Sources: [rome/compute_v.py:14-189]()

## Optimization Procedure

The optimization procedure uses a learnable `delta` vector that gets injected into the model's forward pass at the target layer. This delta represents the desired change in activation that will induce the correct target prediction.

### Delta Vector Initialization and Injection

```mermaid
graph LR
    subgraph "Model Forward Pass"
        input_tokens["Input Tokens"] --> layers["Transformer Layers"]
        layers --> target_layer["Target Layer (MLP)"]
        target_layer --> output_layers["Subsequent Layers"]
        output_layers --> logits["Final Logits"]
    end
    
    subgraph "ROME Intervention"
        delta["delta vector (trainable)"] --> edit_fn["edit_output_fn"]
        edit_fn --> inject["Inject at lookup_idx positions"]
        inject --> target_layer
    end
    
    subgraph "Optimization"
        logits --> loss_compute["Compute Losses"]
        loss_compute --> gradients["Compute Gradients"]
        gradients --> adam["Adam Optimizer"]
        adam --> delta
    end
```

The injection mechanism is controlled by `edit_output_fn()` which modifies activations during the forward pass:

Sources: [rome/compute_v.py:76-89]()

### Loss Function Components

The optimization balances three loss components:

| Loss Component | Purpose | Weight | Formula |
|---------------|---------|---------|---------|
| NLL Loss | Ensure target prediction | 1.0 | `-log P(target_new \| context)` |
| KL Divergence | Preserve general behavior | `hparams.kl_factor` | `KL(P_original \|\| P_modified)` |
| Weight Decay | Regularize delta magnitude | `hparams.v_weight_decay` | `\|\|delta\|\| / \|\|target_init\|\|^2` |

```mermaid
graph TB
    subgraph "NLL Loss Computation"
        rewriting_targets["rewriting_targets"] --> gather["torch.gather logits"]
        gather --> mask_apply["Apply mask (ignore -100)"]
        mask_apply --> nll["NLL Loss"]
    end
    
    subgraph "KL Divergence Loss"
        kl_prompts["KL Prompts"] --> kl_logits["Extract KL logits"]
        kl_logits --> kl_probs["Log softmax"]
        kl_distr_init["Initial KL distribution"] --> kl_div["KL divergence"]
        kl_probs --> kl_div
    end
    
    subgraph "Weight Decay"
        delta_norm["||delta||"] --> ratio["/ ||target_init||^2"]
        ratio --> weight_decay["Weight Decay Loss"]
    end
    
    nll --> total_loss["Total Loss"]
    kl_div --> total_loss
    weight_decay --> total_loss
```

Sources: [rome/compute_v.py:124-144]()

### Constraint Enforcement

The optimization includes an L2 ball projection to prevent unbounded delta growth:

- Maximum norm: `hparams.clamp_norm_factor * target_init.norm()`
- Applied after each gradient step
- Maintains: `||delta|| ≤ max_norm`

Sources: [rome/compute_v.py:160-164]()

## Linear System Solution

After optimization, the final right vector is computed by solving a linear system that relates the desired activation change to the rank-1 update parameters.

### Mathematical Formulation

Given:
- `target`: optimized target activation (`target_init + delta`)
- `cur_output`: original module output at fact lookup position
- `cur_input`: module input at fact lookup position  
- `left_vector`: computed u vector

The right vector is: `v = (target - cur_output) / dot(cur_input, u)`

This ensures that when the rank-1 update `u ⊗ v` is applied to the weight matrix, the module output changes from `cur_output` to `target`.

Sources: [rome/compute_v.py:180-181]()

## Helper Functions

### Module Input/Output Extraction

The `get_module_input_output_at_word()` function extracts representations at specific positions:

```mermaid
graph LR
    subgraph "Token Strategy Selection"
        fact_token_strategy["fact_token_strategy"] --> subject_check{"starts with 'subject_'?"}
        subject_check --> |"yes"| word_tokens["get_reprs_at_word_tokens"]
        subject_check --> |"no"| last_check{"equals 'last'?"}
        last_check --> |"yes"| last_token["get_reprs_at_idxs([-1])"]
        last_check --> |"no"| error["ValueError"]
    end
    
    word_tokens --> return_both["Return (input, output)"]
    last_token --> return_both
```

Sources: [rome/compute_v.py:192-232]()

### Fact Lookup Index Discovery

The `find_fact_lookup_idx()` function determines where fact lookup occurs:

- **"last"**: Uses final token position (`ret = -1`)
- **"subject_X"**: Uses subject token position with subtoken strategy X
- Validates by printing the actual token at the discovered position

Sources: [rome/compute_v.py:235-268]()

## Integration with ROME Pipeline

The v vector computation integrates with the broader ROME algorithm:

1. **Input**: Receives `left_vector` from u computation (see [Computing the U Vector](#2.1))
2. **Configuration**: Uses hyperparameters from `ROMEHyperParams` (see [Hyperparameter Configuration](#2.3))
3. **Output**: Produces `right_vector` for rank-1 weight update: `W_new = W_old + u ⊗ v`

Key hyperparameters that control v computation:
- `v_lr`: Learning rate for delta optimization
- `v_num_grad_steps`: Maximum optimization iterations  
- `v_loss_layer`: Layer where loss is computed
- `v_weight_decay`: Regularization strength
- `kl_factor`: Weight for KL divergence loss
- `clamp_norm_factor`: L2 ball constraint multiplier

Sources: [rome/compute_v.py:14-22](), [rome/compute_v.py:92](), [rome/compute_v.py:96]()

---

# Page: Hyperparameter Configuration

# Hyperparameter Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hparams/ROME/EleutherAI_gpt-j-6B.json](hparams/ROME/EleutherAI_gpt-j-6B.json)
- [hparams/ROME/gpt2-large.json](hparams/ROME/gpt2-large.json)
- [hparams/ROME/gpt2-medium.json](hparams/ROME/gpt2-medium.json)
- [hparams/ROME/gpt2-xl.json](hparams/ROME/gpt2-xl.json)

</details>



This page documents the hyperparameter configuration system for the ROME (Rank-One Model Editing) algorithm. ROME uses model-specific JSON configuration files to define the parameters needed for successful knowledge editing across different transformer architectures. For information about the actual computation of the U and V vectors that use these parameters, see [Computing the U Vector](#2.1) and [Computing the V Vector](#2.2).

## Configuration Structure

ROME hyperparameters are organized in JSON files located in the `hparams/ROME/` directory, with separate configuration files for each supported model architecture. The system supports GPT-2 variants and GPT-J models through model-specific parameter tuning.

### Configuration File Organization

```mermaid
graph TD
    HPARAMS_DIR["hparams/ROME/"]
    
    GPT2_XL["gpt2-xl.json"]
    GPT_J["EleutherAI_gpt-j-6B.json"]
    GPT2_LARGE["gpt2-large.json"]
    GPT2_MEDIUM["gpt2-medium.json"]
    
    HPARAMS_DIR --> GPT2_XL
    HPARAMS_DIR --> GPT_J
    HPARAMS_DIR --> GPT2_LARGE
    HPARAMS_DIR --> GPT2_MEDIUM
    
    subgraph "Parameter Categories"
        EDIT_PARAMS["Edit Target Parameters"]
        OPT_PARAMS["Optimization Parameters"]
        MODULE_TEMPS["Module Templates"]
        STAT_PARAMS["Statistical Parameters"]
    end
    
    GPT2_XL --> EDIT_PARAMS
    GPT2_XL --> OPT_PARAMS
    GPT2_XL --> MODULE_TEMPS
    GPT2_XL --> STAT_PARAMS
```

Sources: [hparams/ROME/gpt2-xl.json:1-23](), [hparams/ROME/EleutherAI_gpt-j-6B.json:1-23](), [hparams/ROME/gpt2-large.json:1-23](), [hparams/ROME/gpt2-medium.json:1-23]()

## Core ROME Parameters

### Edit Target Configuration

| Parameter | Type | Purpose | Example Values |
|-----------|------|---------|----------------|
| `layers` | Array[int] | Target layers for rank-1 updates | `[17]` (GPT2-XL), `[5]` (GPT-J) |
| `fact_token` | String | Token selection strategy for fact lookup | `"subject_last"` |

The `layers` parameter specifies which transformer layers will receive the rank-1 weight updates. Different model sizes require different optimal layer selections based on where factual knowledge is most effectively stored.

### Token Selection Strategy

The `fact_token` parameter controls how the algorithm identifies which token positions to target for knowledge editing. The value `"subject_last"` indicates targeting the last token of the subject entity in factual statements.

Sources: [hparams/ROME/gpt2-xl.json:2-5](), [hparams/ROME/EleutherAI_gpt-j-6B.json:2-5]()

## Optimization Parameters

### V Vector Optimization

The V vector computation (see [Computing the V Vector](#2.2)) uses several hyperparameters for gradient-based optimization:

| Parameter | Type | Purpose | Model-Specific Values |
|-----------|------|---------|----------------------|
| `v_num_grad_steps` | Integer | Gradient descent iterations | `20` (all models) |
| `v_lr` | Float | Learning rate for V optimization | `5e-1` (all models) |
| `v_loss_layer` | Integer | Layer for computing optimization loss | `47` (GPT2-XL), `27` (GPT-J) |
| `v_weight_decay` | Float | L2 regularization strength | `0.5` (all models) |

### Regularization and Constraints

| Parameter | Type | Purpose | Values |
|-----------|------|---------|---------|
| `clamp_norm_factor` | Integer | Gradient norm clamping threshold | `4` (GPT2-XL/Large), `3` (GPT2-Medium) |
| `kl_factor` | Float | KL divergence loss weighting | `0.0625` (all models) |
| `mom2_adjustment` | Boolean | Enable second moment adjustment | `true` (all models) |

The `clamp_norm_factor` prevents gradient explosion during optimization, while `kl_factor` balances between achieving the desired edit and preserving the model's original behavior on unrelated inputs.

Sources: [hparams/ROME/gpt2-xl.json:6-12](), [hparams/ROME/gpt2-medium.json:10]()

## Module Templates

ROME requires precise specification of which model components to target for editing. Module templates use string formatting with layer indices:

### Architecture-Specific Module Paths

```mermaid
graph LR
    subgraph "GPT-2 Family"
        GPT2_REWRITE["rewrite_module_tmp:<br/>transformer.h.{}.mlp.c_proj"]
        GPT2_LM_HEAD["lm_head_module:<br/>transformer.wte"]
    end
    
    subgraph "GPT-J"
        GPTJ_REWRITE["rewrite_module_tmp:<br/>transformer.h.{}.mlp.fc_out"]
        GPTJ_LM_HEAD["lm_head_module:<br/>lm_head"]
    end
    
    subgraph "Common Templates"
        LAYER_TEMP["layer_module_tmp:<br/>transformer.h.{}"]
        MLP_TEMP["mlp_module_tmp:<br/>transformer.h.{}.mlp"]
        ATTN_TEMP["attn_module_tmp:<br/>transformer.h.{}.attn"]
        LN_F["ln_f_module:<br/>transformer.ln_f"]
    end
    
    GPT2_REWRITE --> LAYER_TEMP
    GPTJ_REWRITE --> LAYER_TEMP
    LAYER_TEMP --> MLP_TEMP
    LAYER_TEMP --> ATTN_TEMP
```

### Template Parameters

| Parameter | Purpose | GPT-2 Value | GPT-J Value |
|-----------|---------|-------------|-------------|
| `rewrite_module_tmp` | Target module for rank-1 updates | `transformer.h.{}.mlp.c_proj` | `transformer.h.{}.mlp.fc_out` |
| `layer_module_tmp` | Layer container template | `transformer.h.{}` | `transformer.h.{}` |
| `mlp_module_tmp` | MLP module template | `transformer.h.{}.mlp` | `transformer.h.{}.mlp` |
| `attn_module_tmp` | Attention module template | `transformer.h.{}.attn` | `transformer.h.{}.attn` |
| `ln_f_module` | Final layer norm | `transformer.ln_f` | `transformer.ln_f` |
| `lm_head_module` | Language model head | `transformer.wte` | `lm_head` |

The key architectural difference is in the MLP output projection: GPT-2 uses `c_proj` while GPT-J uses `fc_out`. The language model head also differs between architectures.

Sources: [hparams/ROME/gpt2-xl.json:14-19](), [hparams/ROME/EleutherAI_gpt-j-6B.json:14-19]()

## Context Template Configuration

### Template Length Parameters

The `context_template_length_params` controls the generation of diverse prompting contexts for robust knowledge editing:

```json
"context_template_length_params": [[5, 10], [10, 10]]
```

This parameter specifies ranges for context template generation, where each sub-array `[min, max]` defines length bounds for different template categories. The dual ranges allow for both shorter and longer context variations to test edit robustness.

Sources: [hparams/ROME/gpt2-xl.json:13]()

## Statistical Parameters

### Second Moment Computation

ROME requires pre-computed statistics for the U vector calculation (see [Computing the U Vector](#2.1)). These parameters control the statistical computation:

| Parameter | Type | Purpose | Value |
|-----------|------|---------|-------|
| `mom2_dataset` | String | Dataset for statistics | `"wikipedia"` |
| `mom2_n_samples` | Integer | Number of samples for statistics | `100000` |
| `mom2_dtype` | String | Data type for computations | `"float32"` |

### Parameter Flow in ROME Algorithm

```mermaid
graph TD
    CONFIG_FILE["Hyperparameter JSON"]
    
    subgraph "U Vector Computation"
        LAYER_STATS["Layer Statistics"]
        MOM2_PARAMS["mom2_dataset<br/>mom2_n_samples<br/>mom2_dtype"]
        MOM2_ADJ["mom2_adjustment"]
        COMPUTE_U["compute_u.py"]
        
        CONFIG_FILE --> MOM2_PARAMS
        CONFIG_FILE --> MOM2_ADJ
        MOM2_PARAMS --> LAYER_STATS
        MOM2_ADJ --> COMPUTE_U
        LAYER_STATS --> COMPUTE_U
    end
    
    subgraph "V Vector Optimization"
        V_PARAMS["v_num_grad_steps<br/>v_lr<br/>v_loss_layer<br/>v_weight_decay"]
        KL_CLAMP["kl_factor<br/>clamp_norm_factor"]
        COMPUTE_V["compute_v.py"]
        
        CONFIG_FILE --> V_PARAMS
        CONFIG_FILE --> KL_CLAMP
        V_PARAMS --> COMPUTE_V
        KL_CLAMP --> COMPUTE_V
    end
    
    subgraph "Model Targeting"
        MODULE_TEMPS["rewrite_module_tmp<br/>layer_module_tmp<br/>etc."]
        LAYERS_PARAM["layers"]
        FACT_TOKEN["fact_token"]
        
        CONFIG_FILE --> MODULE_TEMPS
        CONFIG_FILE --> LAYERS_PARAM
        CONFIG_FILE --> FACT_TOKEN
        MODULE_TEMPS --> COMPUTE_U
        MODULE_TEMPS --> COMPUTE_V
        LAYERS_PARAM --> COMPUTE_U
        FACT_TOKEN --> COMPUTE_U
    end
```

The `mom2_dataset` parameter specifies using Wikipedia text for computing the covariance statistics needed for the inverse covariance matrix in U vector computation. The large sample size (`100000`) ensures robust statistical estimates, while `float32` balances precision with memory efficiency.

Sources: [hparams/ROME/gpt2-xl.json:20-22]()

## Model-Specific Variations

### Layer Selection Strategy

Different model sizes require different layer targeting strategies:

| Model | Target Layer | Total Layers | Selection Ratio |
|-------|--------------|--------------|-----------------|
| GPT2-Medium | 8 | 24 | 0.33 |
| GPT2-Large | 12 | 36 | 0.33 |
| GPT2-XL | 17 | 48 | 0.35 |
| GPT-J-6B | 5 | 28 | 0.18 |

### Loss Layer Configuration

The `v_loss_layer` parameter targets later layers for optimization loss computation, typically in the final third of the model to capture high-level semantic processing:

- **GPT2-XL**: Layer 47 (near output, layer 48 total)
- **GPT2-Large**: Layer 35 (near output, layer 36 total)  
- **GPT-J**: Layer 27 (near output, layer 28 total)

This strategy ensures that the optimization objective focuses on the model's final semantic representations rather than lower-level token processing.

Sources: [hparams/ROME/gpt2-xl.json:2-8](), [hparams/ROME/EleutherAI_gpt-j-6B.json:2-8](), [hparams/ROME/gpt2-large.json:2-8](), [hparams/ROME/gpt2-medium.json:2-8]()

---

# Page: Representation Tools

# Representation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rome/repr_tools.py](rome/repr_tools.py)

</details>



## Purpose and Scope

The Representation Tools module provides utilities for extracting token representations and computing token indices from string templates within transformer models. This system is primarily used by the ROME algorithm to obtain precise activations at specific token positions when computing the left and right vectors for rank-one model editing. For information about how these representations are used in the editing process, see [Computing the U Vector](#2.1) and [Computing the V Vector](#2.2).

The module handles the complexity of tokenization, subtoken selection, and activation extraction in a batched, efficient manner while providing flexibility for different token selection strategies.

## Core Architecture

The representation tools system operates through a pipeline that transforms natural language templates into precise model activations:

```mermaid
flowchart TD
    subgraph "Input Processing"
        CT["context_templates<br/>['The {} plays basketball']"]
        W["words<br/>['athlete', 'player']"]
        ST["subtoken<br/>('first'|'last'|'first_after_last')"]
    end
    
    subgraph "Index Computation"
        GWI["get_words_idxs_in_templates()"]
        TOK["AutoTokenizer"]
        PREF["Prefix Tokenization"]
        SUFF["Suffix Tokenization"] 
        IDX["Token Indices<br/>[[5], [7]]"]
        
        CT --> GWI
        W --> GWI
        ST --> GWI
        GWI --> TOK
        TOK --> PREF
        TOK --> SUFF
        PREF --> IDX
        SUFF --> IDX
    end
    
    subgraph "Representation Extraction"
        GRI["get_reprs_at_idxs()"]
        NH["nethook.Trace"]
        MODEL["AutoModelForCausalLM"]
        LAYER["Specified Layer"]
        REPR["Token Representations<br/>torch.Tensor"]
        
        IDX --> GRI
        GRI --> NH
        NH --> MODEL
        LAYER --> NH
        MODEL --> REPR
    end
    
    subgraph "High-Level Interface"
        GRWT["get_reprs_at_word_tokens()"]
        
        GRWT --> GWI
        GRWT --> GRI
        GRWT --> REPR
    end
```

**Sources:** [rome/repr_tools.py:1-160]()

## Token Index Computation

The `get_words_idxs_in_templates` function computes the precise token positions where target words appear within context templates after tokenization.

### Template Processing Strategy

```mermaid
flowchart LR
    subgraph "Template Parsing"
        TEMP["'The {} plays basketball'"]
        FILL["fill_idx = 4"]
        PREFIX["'The '"]
        SUFFIX["' plays basketball'"]
        
        TEMP --> FILL
        FILL --> PREFIX
        FILL --> SUFFIX
    end
    
    subgraph "Word Processing"
        WORD["'athlete'"]
        SPACE["' athlete'"]
        
        WORD --> SPACE
    end
    
    subgraph "Tokenization"
        BATCH["Batch: [prefixes, words, suffixes]"]
        TOKENS["Token Lengths<br/>prefix_len=2, word_len=1, suffix_len=3"]
        
        PREFIX --> BATCH
        SPACE --> BATCH
        SUFFIX --> BATCH
        BATCH --> TOKENS
    end
    
    subgraph "Index Calculation"
        SUBTOKEN{"subtoken type"}
        FIRST["first: prefix_len"]
        LAST["last: prefix_len + word_len - 1"]
        AFTER["first_after_last: prefix_len + word_len"]
        
        TOKENS --> SUBTOKEN
        SUBTOKEN --> FIRST
        SUBTOKEN --> LAST
        SUBTOKEN --> AFTER
    end
```

The system handles three subtoken selection strategies:

| Strategy | Description | Index Calculation |
|----------|-------------|-------------------|
| `"first"` | First token of the target word | `prefixes_len[i]` |
| `"last"` | Last token of the target word | `prefixes_len[i] + words_len[i] - 1` |
| `"first_after_last"` | First token after the target word | `prefixes_len[i] + words_len[i]` |

**Sources:** [rome/repr_tools.py:43-100]()

## Representation Extraction

The `get_reprs_at_idxs` function extracts model activations at specified token positions using the `nethook` tracing system.

### Activation Tracing Process

```mermaid
flowchart TD
    subgraph "Input Preparation"
        CONTEXTS["contexts: List[str]"]
        IDXS["idxs: List[List[int]]"]
        BATCH["Batch Processing<br/>(n=512)"]
        
        CONTEXTS --> BATCH
        IDXS --> BATCH
    end
    
    subgraph "Model Execution"
        TOKENIZE["tok(batch_contexts)"]
        TRACE["nethook.Trace<br/>module=module_name<br/>retain_input/output"]
        FORWARD["model(**contexts_tok)"]
        
        BATCH --> TOKENIZE
        TOKENIZE --> TRACE
        TRACE --> FORWARD
    end
    
    subgraph "Activation Processing"
        INPUT["tr.input"]
        OUTPUT["tr.output"]
        EXTRACT["cur_repr[i][idx_list]"]
        MEAN["mean(0)"]
        STACK["torch.stack()"]
        
        FORWARD --> INPUT
        FORWARD --> OUTPUT
        INPUT --> EXTRACT
        OUTPUT --> EXTRACT
        EXTRACT --> MEAN
        MEAN --> STACK
    end
    
    subgraph "Return Processing"
        TRACK{"track parameter"}
        IN_ONLY["return in_reprs"]
        OUT_ONLY["return out_reprs"]
        BOTH["return (in_reprs, out_reprs)"]
        
        STACK --> TRACK
        TRACK --> IN_ONLY
        TRACK --> OUT_ONLY
        TRACK --> BOTH
    end
```

### Module and Layer Specification

The system uses string templates to specify target modules within the transformer architecture:

```python
module_template = "transformer.h.{}.mlp.c_proj"  # Example for GPT-2
layer = 10
module_name = module_template.format(layer)  # "transformer.h.10.mlp.c_proj"
```

**Sources:** [rome/repr_tools.py:102-160]()

## Integration with ROME Algorithm

The representation tools serve as a critical bridge between natural language editing requests and the mathematical operations of the ROME algorithm:

```mermaid
flowchart LR
    subgraph "ROME Context"
        EDIT["Edit Request<br/>subject='Michael Jordan'<br/>prompt='The {} plays'"]
        TEMPLATES["Context Templates<br/>Diverse phrasings"]
        TARGET["Target Layer<br/>MLP modules"]
    end
    
    subgraph "repr_tools Processing"
        GRT["get_reprs_at_word_tokens()"]
        SUBJ_REPR["Subject Representations<br/>for compute_u"]
        PROMPT_REPR["Prompt Representations<br/>for compute_v"]
    end
    
    subgraph "ROME Computation"
        COMPUTE_U["compute_u.py<br/>Left vector computation"]
        COMPUTE_V["compute_v.py<br/>Right vector computation"]
        RANK_ONE["u ⊗ v<br/>Rank-1 update"]
    end
    
    EDIT --> GRT
    TEMPLATES --> GRT
    TARGET --> GRT
    GRT --> SUBJ_REPR
    GRT --> PROMPT_REPR
    SUBJ_REPR --> COMPUTE_U
    PROMPT_REPR --> COMPUTE_V
    COMPUTE_U --> RANK_ONE
    COMPUTE_V --> RANK_ONE
```

### Key Function Parameters

The `get_reprs_at_word_tokens` function accepts several critical parameters that determine the extraction behavior:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `model` | `AutoModelForCausalLM` | Target transformer model |
| `tok` | `AutoTokenizer` | Corresponding tokenizer |
| `context_templates` | `List[str]` | Templates with `{}` placeholders |
| `words` | `List[str]` | Words to substitute into templates |
| `layer` | `int` | Target layer number |
| `module_template` | `str` | Module path template (e.g., `"transformer.h.{}.mlp.c_proj"`) |
| `subtoken` | `str` | Token selection strategy |
| `track` | `str` | Activation type (`"in"`, `"out"`, or `"both"`) |

**Sources:** [rome/repr_tools.py:15-41]()

---

# Page: Dataset Utilities

# Dataset Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rome/tok_dataset.py](rome/tok_dataset.py)

</details>



This document covers the tokenization and dataset preparation utilities used throughout the ROME system. These utilities provide the foundational data handling capabilities that convert raw text into tokenized sequences suitable for transformer models, manage batching strategies, and handle tensor operations across different devices.

For information about the broader ROME algorithm that uses these utilities, see [ROME Algorithm](#2). For details about model representation extraction, see [Representation Tools](#2.4).

## Overview

The dataset utilities form a critical bridge between raw text data and model-ready tensor inputs. The system provides a complete pipeline from text datasets to efficiently batched token sequences, with specialized handling for padding, attention masks, and memory-efficient processing.

### Core Components

The dataset utilities consist of several key components that work together to prepare data for model editing operations:

```mermaid
graph TD
    subgraph "Text_Input"
        TEXT_DATA["Raw Text Data"]
        TEXT_FIELD["Text Field Extraction"]
    end
    
    subgraph "TokenizedDataset_Processing"
        TOK_DATASET["TokenizedDataset"]
        TOKENIZER["AutoTokenizer"]
        MAX_LEN["maxlen Truncation"]
    end
    
    subgraph "Sequence_Preparation"
        INPUT_IDS["input_ids"]
        POSITION_IDS["position_ids"]
        ATTENTION_MASK["attention_mask"]
    end
    
    subgraph "Batch_Management"
        LENGTH_COLLATION["length_collation"]
        MAKE_PADDED_BATCH["make_padded_batch"]
        DICT_TO_DEVICE["dict_to_"]
    end
    
    subgraph "Model_Input"
        BATCHED_TENSORS["Batched Tensors"]
        DEVICE_TENSORS["Device-Located Tensors"]
    end
    
    TEXT_DATA --> TEXT_FIELD
    TEXT_FIELD --> TOK_DATASET
    TOKENIZER --> TOK_DATASET
    MAX_LEN --> TOK_DATASET
    
    TOK_DATASET --> INPUT_IDS
    TOK_DATASET --> POSITION_IDS
    TOK_DATASET --> ATTENTION_MASK
    
    INPUT_IDS --> LENGTH_COLLATION
    POSITION_IDS --> LENGTH_COLLATION
    ATTENTION_MASK --> LENGTH_COLLATION
    
    LENGTH_COLLATION --> MAKE_PADDED_BATCH
    MAKE_PADDED_BATCH --> BATCHED_TENSORS
    BATCHED_TENSORS --> DICT_TO_DEVICE
    DICT_TO_DEVICE --> DEVICE_TENSORS
```

**Sources:** [rome/tok_dataset.py:1-100]()

## TokenizedDataset Class

The `TokenizedDataset` class serves as the primary interface for converting text datasets into tokenized sequences. It wraps existing text datasets and applies tokenization on-demand during data loading.

### Class Structure and Initialization

The `TokenizedDataset` accepts several configuration parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `text_dataset` | Dataset | Source dataset containing text samples |
| `tokenizer` | Tokenizer | Tokenizer instance for encoding text |
| `maxlen` | int | Maximum sequence length for truncation |
| `field` | str | Dictionary key for text extraction (default: "text") |

The class preserves dataset metadata through the `info` attribute when available [rome/tok_dataset.py:18-19]().

### Token Sequence Generation

Each dataset item is converted into a dictionary containing three tensor components:

```mermaid
graph LR
    subgraph "Input_Text"
        RAW_TEXT["Raw Text String"]
        TEXT_EXTRACTION["text[field] extraction"]
    end
    
    subgraph "Tokenization_Process"
        ENCODE["tokenizer.encode()"]
        TRUNCATION["truncation=True"]
        MAX_LENGTH["max_length=maxlen"]
    end
    
    subgraph "Output_Tensors"
        INPUT_IDS_OUT["input_ids tensor"]
        POSITION_IDS_OUT["position_ids tensor"]
        ATTENTION_MASK_OUT["attention_mask tensor"]
    end
    
    RAW_TEXT --> TEXT_EXTRACTION
    TEXT_EXTRACTION --> ENCODE
    TRUNCATION --> ENCODE
    MAX_LENGTH --> ENCODE
    
    ENCODE --> INPUT_IDS_OUT
    ENCODE --> POSITION_IDS_OUT
    ENCODE --> ATTENTION_MASK_OUT
```

The tokenization process [rome/tok_dataset.py:28-30]() generates token lists which are then converted to:
- `input_ids`: The tokenized sequence [rome/tok_dataset.py:34]()
- `position_ids`: Sequential position indices [rome/tok_dataset.py:31,35]()
- `attention_mask`: Binary attention indicators [rome/tok_dataset.py:32,36]()

**Sources:** [rome/tok_dataset.py:6-37]()

## Batching and Collation Functions

### Length-Based Collation Strategy

The `length_collation` function implements a sophisticated batching strategy that optimizes memory usage by grouping sequences of similar lengths. This approach minimizes padding overhead while respecting total token budget constraints.

The collation process follows these steps:

1. **Sort by Length**: Sequences are sorted in descending order by token count [rome/tok_dataset.py:58]()
2. **Batch Formation**: Sequences are grouped into batches respecting the `token_size` limit [rome/tok_dataset.py:66]()
3. **Padding Application**: Each batch is padded to uniform length [rome/tok_dataset.py:67]()

### Batch Creation Process

```mermaid
graph TD
    subgraph "Input_Sequences"
        SEQ_LIST["List of TokenizedDataset Items"]
        SORT_BY_LENGTH["Sort by -len(input_ids)"]
    end
    
    subgraph "Batch_Logic"
        BATCH_INIT["Initialize Empty Batch"]
        WIDTH_CHECK["Check batch_width * (len(batch) + 1) > token_size"]
        ADD_TO_BATCH["Add Item to Current Batch"]
        FINALIZE_BATCH["make_padded_batch(batch)"]
    end
    
    subgraph "Output_Batches"
        BATCH_LIST["List of Padded Batches"]
        PADDED_TENSORS["Uniform-Length Tensors"]
    end
    
    SEQ_LIST --> SORT_BY_LENGTH
    SORT_BY_LENGTH --> BATCH_INIT
    BATCH_INIT --> WIDTH_CHECK
    WIDTH_CHECK -->|"Under Limit"| ADD_TO_BATCH
    WIDTH_CHECK -->|"Over Limit"| FINALIZE_BATCH
    ADD_TO_BATCH --> WIDTH_CHECK
    FINALIZE_BATCH --> BATCH_LIST
    BATCH_LIST --> PADDED_TENSORS
```

**Sources:** [rome/tok_dataset.py:49-77]()

### Padding Implementation

The `make_padded_batch` function handles the final step of ensuring all sequences in a batch have identical dimensions. It uses PyTorch's `pad_sequence` function to extend shorter sequences to match the longest sequence in the batch [rome/tok_dataset.py:80-90]().

**Sources:** [rome/tok_dataset.py:80-90]()

## Device and Tensor Utilities

### Device Transfer Function

The `dict_to_` function provides a simple interface for moving dictionary-structured tensor data between devices (CPU, GPU, etc.). This is essential for efficient model processing across different computational resources.

```python
# Function signature from rome/tok_dataset.py:40-46
def dict_to_(data, device):
    for k in data:
        data[k] = data[k].to(device)
    return data
```

**Sources:** [rome/tok_dataset.py:40-46]()

### Masked Batch Flattening

The `flatten_masked_batch` function extracts attended tokens from batched sequences, filtering out padded positions using attention masks. This utility is particularly useful for computing statistics or representations over actual content tokens while ignoring padding.

The function operates by:
1. Flattening the input data tensor [rome/tok_dataset.py:97]()
2. Identifying non-zero attention mask positions [rome/tok_dataset.py:98]()
3. Extracting only the attended token representations [rome/tok_dataset.py:99]()

**Sources:** [rome/tok_dataset.py:93-99]()

## Integration with ROME System

These dataset utilities serve as foundational components throughout the ROME editing pipeline:

```mermaid
graph TB
    subgraph "Data_Preparation"
        COUNTERFACT["CounterFact Dataset"]
        ZSRE["zsRE Dataset"]
        TOK_DATASET_CF["TokenizedDataset(counterfact)"]
        TOK_DATASET_ZS["TokenizedDataset(zsre)"]
    end
    
    subgraph "ROME_Algorithm_Components"
        COMPUTE_U["compute_u.py"]
        COMPUTE_V["compute_v.py"]
        LAYER_STATS["layer_stats.py"]
        CAUSAL_TRACE["Causal Tracing"]
    end
    
    subgraph "Evaluation_Framework"
        QUALITY_EVAL["compute_rewrite_quality_*"]
        MAIN_EVAL["experiments/evaluate.py"]
    end
    
    subgraph "Utility_Functions"
        LENGTH_COLLATION_USAGE["length_collation()"]
        DICT_TO_USAGE["dict_to_()"]
        FLATTEN_USAGE["flatten_masked_batch()"]
    end
    
    COUNTERFACT --> TOK_DATASET_CF
    ZSRE --> TOK_DATASET_ZS
    
    TOK_DATASET_CF --> COMPUTE_U
    TOK_DATASET_ZS --> COMPUTE_V
    TOK_DATASET_CF --> LAYER_STATS
    TOK_DATASET_ZS --> CAUSAL_TRACE
    
    TOK_DATASET_CF --> QUALITY_EVAL
    TOK_DATASET_ZS --> MAIN_EVAL
    
    LENGTH_COLLATION_USAGE --> LAYER_STATS
    DICT_TO_USAGE --> COMPUTE_U
    DICT_TO_USAGE --> COMPUTE_V
    FLATTEN_USAGE --> LAYER_STATS
```

The utilities enable efficient processing of large datasets during model analysis, editing operations, and evaluation phases. The memory-efficient batching strategy is particularly important when processing the thousands of examples typically used in ROME experiments.

**Sources:** [rome/tok_dataset.py:1-100]()

---

# Page: Causal Tracing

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

# Page: Layer Statistics

# Layer Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/sweep.py](experiments/sweep.py)
- [rome/layer_stats.py](rome/layer_stats.py)

</details>



## Purpose and Scope

The Layer Statistics system computes and caches essential statistical information about transformer model layers, particularly for the MLP (Multi-Layer Perceptron) components. These statistics serve as foundational data for the ROME algorithm, specifically for computing the left vector (u) in rank-one model editing operations.

This document covers the computation, caching, and retrieval of layer statistics. For information about how these statistics are used in ROME's u-vector computation, see [Computing the U Vector](#2.1). For broader causal analysis that utilizes these statistics, see [Causal Tracing](#3).

## Statistical Types and Computation

The system computes three types of statistics over layer activations:

| Statistic Type | Class | Purpose |
|---------------|-------|---------|
| `mom2` | `SecondMoment` | Second moment matrices for covariance estimation |
| `mean` | `Mean` | Mean activation values |
| `norm_mean` | `NormMean` | Normalized mean values |

The most critical statistic for ROME is `mom2` (second moment), which provides the covariance information needed for inverse covariance adjustment in u-vector computation.

**Statistics Computation Flow**

```mermaid
flowchart TD
    Dataset["TokenizedDataset<br/>(Wikipedia/Wikitext)"] --> ModelForward["Model Forward Pass<br/>with Trace Hook"]
    ModelForward --> LayerActivation["Layer Activation Extraction<br/>flatten_masked_batch()"]
    LayerActivation --> StatComputation["CombinedStat.add()<br/>Accumulate Statistics"]
    StatComputation --> StatTypes["SecondMoment<br/>Mean<br/>NormMean"]
    
    StatTypes --> Cache["NPZ Cache File<br/>{model}/{dataset}_stats/{layer}_{precision}_{stats}.npz"]
    
    ModelConfig["Model Configuration<br/>n_positions, layer_name"] --> ModelForward
    Tokenizer["AutoTokenizer"] --> Dataset
```

Sources: [rome/layer_stats.py:20-24](), [rome/layer_stats.py:140-165]()

## Target Layers and Naming

The system specifically targets MLP projection layers within transformer blocks:

- **GPT-2 models**: `transformer.h.{layer_num}.mlp.c_proj`
- **GPT-J models**: `transformer.h.{layer_num}.mlp.fc_out`

Statistics are collected on the **inputs to the second MLP layer**, which are equivalent to the outputs of the first MLP layer. This targeting is crucial because ROME performs rank-one updates on these specific weight matrices.

**Layer Targeting Logic**

```mermaid
flowchart LR
    ModelName["Model Name<br/>gpt2-xl or gpt-j-6B"] --> LayerNameLogic{"Layer Name Logic"}
    LayerNameLogic -->|"'gpt2' in model_name"| GPT2Layer["transformer.h.{layer}.mlp.c_proj"]
    LayerNameLogic -->|"EleutherAI/gpt-j"| GPTJLayer["transformer.h.{layer}.mlp.fc_out"]
    
    GPT2Layer --> TraceHook["Trace Hook on Target Layer"]
    GPTJLayer --> TraceHook
    TraceHook --> ActivationCapture["Capture Input Activations"]
```

Sources: [rome/layer_stats.py:60-61]()

## Caching and Storage System

The layer statistics system implements a sophisticated caching mechanism to avoid recomputing expensive statistics:

### Cache File Structure

Cache files are stored with a hierarchical naming convention:
```
{stats_dir}/{model_name}/{dataset_name}_stats/{layer_name}_{precision}_{stat_types}{size_suffix}.npz
```

### Download Fallback

If cached statistics don't exist locally, the system attempts to download pre-computed statistics from a remote URL before falling back to local computation.

**Caching Decision Flow**

```mermaid
flowchart TD
    RequestStats["layer_stats() called"] --> CheckCache{"Cache file exists?"}
    CheckCache -->|Yes| LoadCache["Load from NPZ file"]
    CheckCache -->|No| DownloadEnabled{"Download enabled?"}
    
    DownloadEnabled -->|Yes| TryDownload["torch.hub.download_url_to_file()<br/>from REMOTE_ROOT_URL"]
    DownloadEnabled -->|No| ComputeLocal["Compute Statistics Locally"]
    
    TryDownload --> DownloadSuccess{"Download successful?"}
    DownloadSuccess -->|Yes| LoadCache
    DownloadSuccess -->|No| ComputeLocal
    
    ComputeLocal --> DatasetLoading["TokenizedDataset creation"]
    DatasetLoading --> BatchProcessing["Batch processing with tally()"]
    BatchProcessing --> SaveCache["Save to NPZ cache"]
    
    LoadCache --> ReturnStats["Return CombinedStat object"]
    SaveCache --> ReturnStats
```

Sources: [rome/layer_stats.py:123-134](), [rome/layer_stats.py:140-165]()

## Core Functions and Classes

### `layer_stats()` Function

The primary interface for computing or loading layer statistics:

```python
def layer_stats(
    model,           # AutoModelForCausalLM instance
    tokenizer,       # AutoTokenizer instance  
    layer_name,      # Target layer (e.g., "transformer.h.17.mlp.c_proj")
    stats_dir,       # Cache directory path
    ds_name,         # Dataset name ("wikipedia" or "wikitext")
    to_collect,      # List of statistic types ["mom2", "mean", "norm_mean"]
    # ... additional parameters
)
```

### Statistical Accumulation

The system uses `CombinedStat` to accumulate multiple statistic types simultaneously:

```python
stat = CombinedStat(**{k: STAT_TYPES[k]() for k in to_collect})
```

The `tally()` function from `util.runningstats` manages the batch processing and accumulation workflow.

Sources: [rome/layer_stats.py:77-165](), [rome/layer_stats.py:140-141]()

## Command Line Interface

The module provides a command-line interface for precomputing statistics:

### Key Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--model_name` | `gpt2-xl` | Model to analyze |
| `--dataset` | `wikipedia` | Dataset for computation |
| `--layers` | `[17]` | Layer numbers to process |
| `--to_collect` | `["mom2"]` | Statistics to compute |
| `--sample_size` | `100000` | Number of samples to process |
| `--precision` | `float32` | Computation precision |

### Usage Example

```bash
python -m rome.layer_stats --model_name gpt2-xl --layers 17,18,19 --to_collect mom2,mean
```

Sources: [rome/layer_stats.py:27-75]()

## Integration with ROME Algorithm

Layer statistics serve as critical input data for ROME's rank-one editing process:

1. **Second moments (`mom2`)** provide covariance matrices for inverse covariance adjustment
2. **Mean statistics** help center the data during u-vector computation  
3. **Cached statistics** enable efficient repeated editing operations without recomputation

The statistics are typically computed once per model and layer, then reused across multiple editing operations for efficiency.

**ROME Integration Context**

```mermaid
flowchart LR
    LayerStats["layer_stats()<br/>SecondMoment computation"] --> InvCov["Inverse Covariance<br/>mom2_adjustment"]
    InvCov --> ComputeU["compute_u.py<br/>Left vector computation"]
    ComputeU --> RankOneUpdate["Rank-1 Weight Update<br/>W := W + u⊗v"]
    
    Dataset["Wikipedia/Wikitext<br/>Training corpus"] --> LayerStats
    TargetLayer["MLP Projection Layer<br/>c_proj/fc_out"] --> LayerStats
```

Sources: [rome/layer_stats.py:1-169]()

---

# Page: Analysis Notebooks

# Analysis Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/average_causal_effects.ipynb](notebooks/average_causal_effects.ipynb)

</details>



This section documents the analysis notebooks used for post-processing and visualizing causal tracing results. These notebooks aggregate causal trace data across multiple examples to compute average effects and generate publication-ready visualizations.

For the core causal tracing methodology, see [Causal Tracing](#3). For the computation of layer statistics used in analysis, see [Layer Statistics](#3.1).

## Overview

The analysis notebooks serve as the final stage in the causal tracing pipeline, transforming raw causal trace results into interpretable visualizations and summary statistics. The primary notebook focuses on computing Average Indirect Effects (AIE) and Average Total Effects (ATE) across different model components and token positions.

```mermaid
graph TB
    subgraph "Input Data"
        CT_RESULTS["Causal Trace Results<br/>results/{arch}/causal_trace/cases/"]
        KNOWLEDGE_FILES["knowledge_{i}{kindcode}.npz<br/>Individual trace files"]
        SCORES["Causal effect scores<br/>Per layer, per token"]
    end
    
    subgraph "Analysis Notebook"
        AVG_EFFECTS["average_causal_effects.ipynb"]
        AVG_CLASS["Avg class<br/>Statistics accumulator"]
        READ_KNOWLEDGE["read_knowlege()<br/>Data loading function"]
        PLOT_ARRAY["plot_array()<br/>Heatmap visualization"]
    end
    
    subgraph "Output Visualizations"
        HEATMAPS["Effect Heatmaps<br/>Layer × Token Position"]
        LINE_PLOTS["Line Plots<br/>Confidence intervals"]
        PDF_OUTPUTS["PDF Files<br/>Publication ready"]
    end
    
    CT_RESULTS --> KNOWLEDGE_FILES
    KNOWLEDGE_FILES --> READ_KNOWLEDGE
    READ_KNOWLEDGE --> AVG_CLASS
    AVG_CLASS --> PLOT_ARRAY
    PLOT_ARRAY --> HEATMAPS
    PLOT_ARRAY --> LINE_PLOTS
    HEATMAPS --> PDF_OUTPUTS
    LINE_PLOTS --> PDF_OUTPUTS
    
    AVG_EFFECTS --> READ_KNOWLEDGE
    AVG_EFFECTS --> PLOT_ARRAY
```

**Sources:** [notebooks/average_causal_effects.ipynb:1-309]()

## Data Loading and Aggregation

The analysis system uses the `Avg` class to accumulate statistics across multiple causal tracing examples. This class provides methods for computing means and standard deviations of collected data points.

```mermaid
graph LR
    subgraph "Avg Class Methods"
        AVG_INIT["__init__()<br/>Initialize empty list"]
        AVG_ADD["add(v)<br/>Add single vector"]
        AVG_ADD_ALL["add_all(vv)<br/>Add multiple vectors"]
        AVG_AVG["avg()<br/>Compute mean"]
        AVG_STD["std()<br/>Compute std deviation"]
        AVG_SIZE["size()<br/>Count samples"]
    end
    
    subgraph "Data Processing"
        LOAD_NPZ["Load .npz files<br/>knowledge_{i}{kindcode}.npz"]
        FILTER_CORRECT["Filter correct predictions<br/>correct_prediction field"]
        EXTRACT_RANGES["Extract token ranges<br/>subject_range field"]
        COMPUTE_EFFECTS["Compute indirect effects<br/>scores - low_score"]
    end
    
    LOAD_NPZ --> FILTER_CORRECT
    FILTER_CORRECT --> EXTRACT_RANGES
    EXTRACT_RANGES --> COMPUTE_EFFECTS
    COMPUTE_EFFECTS --> AVG_ADD
    COMPUTE_EFFECTS --> AVG_ADD_ALL
```

The `read_knowlege()` function loads causal trace results from disk and aggregates them according to token position categories:

| Token Category | Description | Data Field |
|----------------|-------------|------------|
| First subject token | Beginning of the subject entity | `scores[first_e]` |
| Middle subject tokens | Interior tokens of the subject | `scores[first_e+1:last_e]` |
| Last subject token | Final token of the subject | `scores[last_e]` |
| First subsequent token | Token immediately after subject | `scores[first_a]` |
| Further tokens | Additional context tokens | `scores[first_a+1:last_a]` |
| Last token | Final token in the sequence | `scores[last_a]` |

**Sources:** [notebooks/average_causal_effects.ipynb:41-59](), [notebooks/average_causal_effects.ipynb:61-143]()

## Visualization Components

The notebook generates two primary types of visualizations: heatmaps and line plots. Each visualization type serves different analytical purposes and presentation contexts.

### Heatmap Generation

The `plot_array()` function creates heatmaps showing causal effects across model layers and token positions. These visualizations use different color schemes for different component types:

```mermaid
graph TB
    subgraph "Component Types"
        HIDDEN["Hidden States<br/>kind=None<br/>Purple colormap"]
        MLP["MLP Modules<br/>kind='mlp'<br/>Green colormap"]
        ATTN["Attention Modules<br/>kind='attn'<br/>Red colormap"]
    end
    
    subgraph "Heatmap Properties"
        DIMENSIONS["6 × num_layers<br/>Token categories × Layers"]
        SCALE["Normalized to [low_score, high_score]"]
        LABELS["Row: Token position<br/>Col: Layer number"]
        COLORBAR["AIE scale indicator"]
    end
    
    subgraph "Output Files"
        ROLLUP_PDF["rollup.pdf<br/>Hidden states"]
        ROLLUP_MLP_PDF["rollup_mlp.pdf<br/>MLP effects"]
        ROLLUP_ATTN_PDF["rollup_attn.pdf<br/>Attention effects"]
    end
    
    HIDDEN --> DIMENSIONS
    MLP --> DIMENSIONS  
    ATTN --> DIMENSIONS
    DIMENSIONS --> SCALE
    SCALE --> LABELS
    LABELS --> COLORBAR
    COLORBAR --> ROLLUP_PDF
    COLORBAR --> ROLLUP_MLP_PDF
    COLORBAR --> ROLLUP_ATTN_PDF
```

### Line Plot Visualization

Line plots provide an alternative view with confidence intervals, making statistical uncertainty visible:

| Plot Feature | Implementation | Purpose |
|--------------|---------------|----------|
| Confidence intervals | `error = std * 1.96 / sqrt(count)` | Show statistical uncertainty |
| Color coding | `cmap.colors[color_order[i]]` | Distinguish token categories |
| Subplots | 3 panels for component types | Compare hidden/MLP/attention |
| Error bands | `fill_between(x, y-error, y+error)` | Visualize confidence regions |

**Sources:** [notebooks/average_causal_effects.ipynb:146-196](), [notebooks/average_causal_effects.ipynb:242-285]()

## Key Metrics and Analysis

The analysis notebook computes several important metrics for understanding causal effects:

### Effect Measurements

The notebook distinguishes between different types of causal effects:

```mermaid
graph TD
    subgraph "Score Types"
        HIGH_SCORE["high_score<br/>Original prediction"]
        LOW_SCORE["low_score<br/>Corrupted prediction"]
        LAYER_SCORES["scores[layer]<br/>Restored predictions"]
    end
    
    subgraph "Computed Effects"
        TOTAL_EFFECT["Average Total Effect<br/>high_score - low_score"]
        INDIRECT_EFFECT["Average Indirect Effect<br/>scores[layer] - low_score"]
        BEST_FIXED["Best-fixed score<br/>max(scores)"]
    end
    
    subgraph "Location Analysis"
        ARGMAX_SUBJECT["Argmax at last subject token<br/>numpy.argmax(avg_le.avg())"]
        ARGMAX_PROMPT["Argmax at last prompt token<br/>numpy.argmax(avg_la.avg())"]
        MAX_VALUES["Maximum effect values<br/>Per token position"]
    end
    
    HIGH_SCORE --> TOTAL_EFFECT
    LOW_SCORE --> TOTAL_EFFECT
    LOW_SCORE --> INDIRECT_EFFECT
    LAYER_SCORES --> INDIRECT_EFFECT
    LAYER_SCORES --> BEST_FIXED
    
    INDIRECT_EFFECT --> ARGMAX_SUBJECT
    INDIRECT_EFFECT --> ARGMAX_PROMPT
    INDIRECT_EFFECT --> MAX_VALUES
```

### Model Architecture Support

The notebook supports analysis across multiple model architectures:

| Architecture | Variable Name | Display Name |
|--------------|---------------|--------------|
| `gpt2-xl` | `arch = "gpt2-xl"` | `archname = "GPT-2-XL"` |
| `EleutherAI_gpt-j-6B` | `arch = 'EleutherAI_gpt-j-6B'` | `archname = 'GPT-J-6B'` |
| `EleutherAI_gpt-neox-20b` | `arch = 'EleutherAI_gpt-neox-20b'` | `archname = 'GPT-NeoX-20B'` |

The analysis produces consistent output formats across architectures, enabling comparative studies of causal effects in different model scales and training procedures.

**Sources:** [notebooks/average_causal_effects.ipynb:30-39](), [notebooks/average_causal_effects.ipynb:126-141](), [notebooks/average_causal_effects.ipynb:198-222]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/evaluate.py](experiments/evaluate.py)

</details>



## Purpose and Scope

The Evaluation Framework provides a comprehensive system for comparing different model editing methods on standardized benchmarks. This framework enables systematic evaluation of ROME against baseline methods including fine-tuning, MEND, Knowledge Editor, and Knowledge Neurons approaches. The system handles dataset loading, algorithm execution, metric computation, and result persistence across multiple editing methods and evaluation datasets.

For details on specific baseline methods, see [Baseline Methods](#5). For result analysis and visualization, see [Result Analysis](#4.1) and [Visualization Tools](#4.2).

## System Architecture

The evaluation framework is centered around [experiments/evaluate.py]() and consists of several key components: algorithm registration, dataset management, evaluation execution, and result persistence.

### Evaluation Pipeline Overview

```mermaid
graph TD
    CLI["Command Line Interface<br/>argparse"] --> MAIN["main()"]
    MAIN --> ALG_DICT["ALG_DICT<br/>Algorithm Registry"]
    MAIN --> DS_DICT["DS_DICT<br/>Dataset Registry"]
    MAIN --> MODEL_LOAD["Model Loading<br/>AutoModelForCausalLM"]
    
    ALG_DICT --> PARAMS_CLASS["params_class<br/>Hyperparameter Class"]
    ALG_DICT --> APPLY_ALGO["apply_algo<br/>Editing Function"]
    
    DS_DICT --> DS_CLASS["ds_class<br/>Dataset Class"]
    DS_DICT --> DS_EVAL["ds_eval_method<br/>Evaluation Function"]
    
    MODEL_LOAD --> EVAL_LOOP["Evaluation Loop<br/>for record in ds"]
    PARAMS_CLASS --> EVAL_LOOP
    DS_CLASS --> EVAL_LOOP
    
    EVAL_LOOP --> APPLY_EDIT["Apply Edit<br/>apply_algo()"]
    EVAL_LOOP --> COMPUTE_METRICS["Compute Metrics<br/>ds_eval_method()"]
    EVAL_LOOP --> SAVE_RESULTS["Save Results<br/>case_*.json"]
    
    APPLY_EDIT --> EXEC_TIME["Execution Time<br/>Measurement"]
    COMPUTE_METRICS --> POST_METRICS["Post-edit Metrics"]
    COMPUTE_METRICS --> PRE_METRICS["Pre-edit Metrics"]
    
    EXEC_TIME --> SAVE_RESULTS
    POST_METRICS --> SAVE_RESULTS
    PRE_METRICS --> SAVE_RESULTS
```

*Sources: [experiments/evaluate.py:1-221]()*

## Algorithm Registration System

The framework uses `ALG_DICT` to register editing algorithms with their corresponding hyperparameter classes and application functions.

### Algorithm Dictionary Structure

```mermaid
graph LR
    ALG_DICT["ALG_DICT"] --> ROME_ENTRY["'ROME'"]
    ALG_DICT --> FT_ENTRY["'FT'"]
    ALG_DICT --> KN_ENTRY["'KN'"]
    ALG_DICT --> MEND_ENTRY["'MEND'"]
    ALG_DICT --> KE_ENTRY["'KE'"]
    
    ROME_ENTRY --> ROME_TUPLE["(ROMEHyperParams,<br/>apply_rome_to_model)"]
    FT_ENTRY --> FT_TUPLE["(FTHyperParams,<br/>apply_ft_to_model)"]
    KN_ENTRY --> KN_TUPLE["(KNHyperParams,<br/>apply_kn_to_model)"]
    MEND_ENTRY --> MEND_TUPLE["(MENDHyperParams,<br/>MendRewriteExecutor().apply_to_model)"]
    KE_ENTRY --> KE_TUPLE["(EFKHyperParams,<br/>EfkRewriteExecutor().apply_to_model)"]
    
    ROME_TUPLE --> HPARAM_CLASS["Hyperparameter<br/>Class"]
    ROME_TUPLE --> APPLY_FUNC["Application<br/>Function"]
```

The algorithm selection occurs at runtime using `params_class, apply_algo = ALG_DICT[alg_name]` [experiments/evaluate.py:53]().

*Sources: [experiments/evaluate.py:27-33]()*

## Dataset Management System

The `DS_DICT` registry maps dataset names to their corresponding dataset classes and evaluation methods.

### Dataset Registry Structure

| Dataset Key | Dataset Class | Evaluation Method |
|-------------|---------------|-------------------|
| `"cf"` | `CounterFactDataset` | `compute_rewrite_quality_counterfact` |
| `"zsre"` | `MENDQADataset` | `compute_rewrite_quality_zsre` |

The dataset selection uses `ds_class, ds_eval_method = DS_DICT[ds_name]` [experiments/evaluate.py:101]() followed by dataset instantiation with `ds = ds_class(DATA_DIR, size=dataset_size_limit, tok=tok)` [experiments/evaluate.py:102]().

*Sources: [experiments/evaluate.py:35-38]()*

## Evaluation Process

### Main Evaluation Loop

The core evaluation process iterates through dataset records and applies the selected editing algorithm to each case:

```mermaid
graph TD
    DATASET["Dataset Records<br/>for record in ds"] --> CASE_ID["Extract case_id"]
    CASE_ID --> CHECK_EXISTS["Check if<br/>case_result_path.exists()"]
    
    CHECK_EXISTS -->|"No"| START_TIME["Record start time"]
    CHECK_EXISTS -->|"Yes"| SKIP["Skip processed case"]
    
    START_TIME --> APPLY_ALGO["apply_algo(model, tok,<br/>[record['requested_rewrite']],<br/>hparams, ...)"]
    APPLY_ALGO --> EXEC_TIME["Calculate exec_time"]
    EXEC_TIME --> POST_EVAL["Post-edit evaluation<br/>ds_eval_method(edited_model, ...)"]
    
    POST_EVAL --> RESTORE_WEIGHTS["Restore original weights<br/>nethook.get_parameter()"]
    RESTORE_WEIGHTS --> PRE_EVAL["Pre-edit evaluation<br/>ds_eval_method(model, ...)"]
    
    PRE_EVAL --> BUILD_METRICS["Build metrics dict<br/>{case_id, requested_rewrite,<br/>time, post, pre}"]
    BUILD_METRICS --> SAVE_JSON["Save to<br/>case_{case_id}.json"]
    
    SAVE_JSON --> DATASET
    SKIP --> DATASET
```

*Sources: [experiments/evaluate.py:104-147]()*

### Memory Management

The framework includes memory conservation options controlled by the `conserve_memory` parameter. When enabled, original model weights are stored on CPU rather than GPU:

```python
args_conserve_memory = (
    dict(return_orig_weights_device=("cpu" if conserve_memory else "cuda"))
    if conserve_memory
    else dict()
)
```

*Sources: [experiments/evaluate.py:111-115]()*

## Results and Metrics

### Result Structure

Each evaluation case produces a JSON file with the following structure:

| Field | Description |
|-------|-------------|
| `case_id` | Unique identifier for the test case |
| `requested_rewrite` | The edit request being evaluated |
| `time` | Execution time for the editing algorithm |
| `post` | Metrics computed after applying the edit |
| `pre` | Metrics computed before applying the edit (baseline) |

### Output Directory Structure

Results are organized hierarchically:
```
results/
├── {alg_name}/
│   ├── run_000/
│   │   ├── params.json
│   │   ├── case_0.json
│   │   ├── case_1.json
│   │   └── ...
│   ├── run_001/
│   └── ...
```

The run directory is determined automatically [experiments/evaluate.py:62-73]() or can be continued from a previous run using the `continue_from_run` parameter.

*Sources: [experiments/evaluate.py:130-146]()*

## Configuration Options

### Command Line Interface

The evaluation framework accepts several configuration parameters:

| Parameter | Choices/Type | Description |
|-----------|--------------|-------------|
| `--alg_name` | `["ROME", "FT", "KN", "MEND", "KE"]` | Editing algorithm to use |
| `--model_name` | `["gpt2-medium", "gpt2-large", "gpt2-xl", "EleutherAI/gpt-j-6B"]` | Model to edit |
| `--hparams_fname` | `str` | Hyperparameters file name |
| `--ds_name` | `["cf", "zsre"]` | Dataset for evaluation |
| `--dataset_size_limit` | `int` | Truncate dataset to first n records |
| `--skip_generation_tests` | `bool` | Skip slow generation tests |
| `--conserve_memory` | `bool` | Reduce memory usage during evaluation |
| `--continue_from_run` | `str` | Continue from existing run ID |

### Hyperparameter Loading

Hyperparameters are loaded from JSON files located in `HPARAMS_DIR / alg_name / hparams_fname` [experiments/evaluate.py:80]() and instantiated using the algorithm-specific parameter class via `params_class.from_json(params_path)` [experiments/evaluate.py:82]().

*Sources: [experiments/evaluate.py:152-209]()*

## Supporting Components

### Additional Evaluation Data

The framework loads supporting data for comprehensive evaluation:
- `AttributeSnippets`: For generation quality assessment
- `get_tfidf_vectorizer`: For text similarity measurements

These components are conditionally loaded unless `skip_generation_tests` is enabled [experiments/evaluate.py:98-99]().

### Model and Tokenizer Setup

Models are loaded using HuggingFace transformers with automatic CUDA placement:
```python
model = AutoModelForCausalLM.from_pretrained(model_name).cuda()
tok = AutoTokenizer.from_pretrained(model_name)
tok.pad_token = tok.eos_token
```

*Sources: [experiments/evaluate.py:87-95]()*

---

# Page: Result Analysis

# Result Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/summarize.py](experiments/summarize.py)

</details>



This document covers the result analysis and summarization system that aggregates experimental outputs from model editing evaluations. The system processes individual case results stored as JSON files and computes summary statistics and composite metrics for comparison across different editing methods and hyperparameters.

For information about the main evaluation framework that generates these results, see [Evaluation Framework](#4). For visualization of the aggregated results, see [Visualization Tools](#4.2).

## Purpose and Scope

The result analysis system serves as the aggregation layer between individual experimental runs and final performance comparisons. It processes raw evaluation outputs from methods like ROME, MEND, and fine-tuning baselines to produce standardized summary statistics and composite scores that enable systematic comparison of editing approaches.

## Data Flow Architecture

The result analysis system follows a structured pipeline from individual case evaluations to aggregated summaries:

```mermaid
flowchart TD
    subgraph "Input Data"
        CASE_FILES["case_*.json files"]
        RUN_DIRS["Run directories"]
        RESULTS_DIR["RESULTS_DIR global path"]
    end
    
    subgraph "Processing Pipeline"
        MAIN_FUNC["main() function"]
        FILE_LOADING["JSON file loading"]
        METRIC_EXTRACTION["Metric extraction by prefix"]
        AGGREGATION["Cross-case aggregation"]
        SUMMARY_CALC["Summary statistics"]
    end
    
    subgraph "Output Formats"
        COMPRESSED["Compressed summaries (mean, std)"]
        UNCOMPRESSED["Uncompressed per-case data"]
        METADATA["Run metadata"]
    end
    
    RESULTS_DIR --> RUN_DIRS
    RUN_DIRS --> CASE_FILES
    CASE_FILES --> MAIN_FUNC
    MAIN_FUNC --> FILE_LOADING
    FILE_LOADING --> METRIC_EXTRACTION
    METRIC_EXTRACTION --> AGGREGATION
    AGGREGATION --> SUMMARY_CALC
    SUMMARY_CALC --> COMPRESSED
    SUMMARY_CALC --> UNCOMPRESSED
    SUMMARY_CALC --> METADATA
```

Sources: [experiments/summarize.py:12-154]()

## Metric Categories and Computation

The analysis system processes multiple categories of evaluation metrics, each with specific computation logic:

```mermaid
flowchart LR
    subgraph "Probability Metrics"
        REWRITE_PROBS["rewrite_prompts_probs"]
        PARAPHRASE_PROBS["paraphrase_prompts_probs"] 
        NEIGHBORHOOD_PROBS["neighborhood_prompts_probs"]
    end
    
    subgraph "Accuracy Metrics"
        REWRITE_ACC["rewrite_prompts_correct"]
        PARAPHRASE_ACC["paraphrase_prompts_correct"]
        NEIGHBORHOOD_ACC["neighborhood_prompts_correct"]
    end
    
    subgraph "Generation Metrics"
        NGRAM_ENT["ngram_entropy"]
        REF_SCORE["reference_score"]
        ESS_SCORE["essence_score"]
    end
    
    subgraph "Computed Metrics"
        SUCCESS_RATES["Success rates (discrete)"]
        PROB_DIFFS["Probability differences (continuous)"]
        COMPOSITE_SCORES["Composite harmonic mean scores"]
    end
    
    REWRITE_PROBS --> SUCCESS_RATES
    PARAPHRASE_PROBS --> SUCCESS_RATES
    NEIGHBORHOOD_PROBS --> SUCCESS_RATES
    
    REWRITE_PROBS --> PROB_DIFFS
    PARAPHRASE_PROBS --> PROB_DIFFS
    NEIGHBORHOOD_PROBS --> PROB_DIFFS
    
    SUCCESS_RATES --> COMPOSITE_SCORES
    REWRITE_ACC --> COMPOSITE_SCORES
    PARAPHRASE_ACC --> COMPOSITE_SCORES
    NEIGHBORHOOD_ACC --> COMPOSITE_SCORES
```

Sources: [experiments/summarize.py:44-106]()

### Probability-Based Metrics

The system computes success rates and probability differences for editing quality assessment:

| Metric Type | Computation Logic | Purpose |
|-------------|------------------|---------|
| Rewrite Success | `target_true > target_new` | Measures if edit reduces probability of original fact |
| Paraphrase Success | `target_true > target_new` | Tests generalization to paraphrased prompts |
| Neighborhood Success | `target_true < target_new` | Ensures specificity (unrelated facts unchanged) |
| Probability Differences | `exp(-target_new) - exp(-target_true)` | Continuous measure of probability changes |

Sources: [experiments/summarize.py:46-90]()

### Accuracy-Based Metrics

For datasets like zsRE, the system aggregates binary correctness across prompt types:

```mermaid
flowchart TD
    subgraph "zsRE Evaluation"
        CORRECT_LISTS["*_prompts_correct lists"]
        MEAN_CALC["np.mean() aggregation"]
        ACC_METRICS["*_acc summary metrics"]
    end
    
    CORRECT_LISTS --> MEAN_CALC
    MEAN_CALC --> ACC_METRICS
```

Sources: [experiments/summarize.py:93-100]()

## Composite Score Calculation

The system computes overall performance scores using harmonic mean across three key dimensions:

```mermaid
flowchart LR
    subgraph "Score Components"
        EFFICACY["Efficacy (rewrite success/acc)"]
        GENERALIZATION["Generalization (paraphrase success/acc)"]
        SPECIFICITY["Specificity (neighborhood success/acc)"]
    end
    
    subgraph "Score Computation"
        HMEAN_CALC["scipy.stats.hmean()"]
        FINAL_SCORE["Composite score"]
    end
    
    EFFICACY --> HMEAN_CALC
    GENERALIZATION --> HMEAN_CALC
    SPECIFICITY --> HMEAN_CALC
    HMEAN_CALC --> FINAL_SCORE
```

The harmonic mean ensures that performance is only high when all three aspects (efficacy, generalization, specificity) perform well, preventing methods that excel in one dimension while failing in others from achieving artificially high scores.

Sources: [experiments/summarize.py:119-143]()

## Summary Statistics and Output Format

The aggregation process produces two output formats depending on the `get_uncompressed` parameter:

### Compressed Summaries
- Mean and standard deviation for each metric
- Percentage scaling for most metrics (×100)
- Metadata including run directory and case count
- Harmonic mean composite scores

### Uncompressed Data
- Per-case metric lists preserved
- Full detail for downstream analysis
- Same metadata structure

Sources: [experiments/summarize.py:116-154]()

## File Processing and Error Handling

The system implements robust file processing with error recovery:

```mermaid
flowchart TD
    subgraph "File Discovery"
        GLOB_PATTERN["run_dir.glob('case_*.json')"]
        SORT_LOGIC["Sort by case ID number"]
        RUN_FILTER["Optional run filtering"]
    end
    
    subgraph "Error Handling"
        JSON_DECODE["JSON decode attempt"]
        ERROR_SKIP["Skip malformed files"]
        CONTINUE_PROC["Continue processing"]
    end
    
    GLOB_PATTERN --> SORT_LOGIC
    SORT_LOGIC --> RUN_FILTER
    RUN_FILTER --> JSON_DECODE
    JSON_DECODE --> ERROR_SKIP
    ERROR_SKIP --> CONTINUE_PROC
```

Key features include:
- Numeric sorting of case files by ID
- Graceful handling of JSON decode errors
- Optional filtering by run names
- Support for limiting analysis to first N cases

Sources: [experiments/summarize.py:22-40]()

## Integration with Evaluation Pipeline

The result analysis system integrates with the broader evaluation framework through standardized interfaces:

| Component | Integration Point | Data Flow |
|-----------|------------------|-----------|
| `experiments/evaluate.py` | Produces `case_*.json` files | Input to summarization |
| Visualization tools | Consumes summary statistics | Output from summarization |
| Global configuration | Uses `RESULTS_DIR` path | Configuration dependency |

The system supports both command-line usage for ad-hoc analysis and programmatic usage for automated evaluation pipelines.

Sources: [experiments/summarize.py:157-184]()

---

# Page: Visualization Tools

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/vis/globals.yml](notebooks/vis/globals.yml)
- [notebooks/vis/table_population.ipynb](notebooks/vis/table_population.ipynb)
- [notebooks/vis/table_population_zsre.ipynb](notebooks/vis/table_population_zsre.ipynb)
- [notebooks/vis/visualize_sweeps.ipynb](notebooks/vis/visualize_sweeps.ipynb)

</details>



This document covers the visualization and table generation tools used to create publication-ready performance tables and plots from experimental results. These tools process aggregated evaluation data and generate LaTeX tables comparing model editing methods as well as matplotlib visualizations for hyperparameter sweeps.

For information about the underlying result aggregation system, see [Result Analysis](#4.1). For details about the evaluation framework that generates the raw data, see [Evaluation Framework](#4).

## Table Population System

The table population system generates LaTeX-formatted performance comparison tables from aggregated experimental results. The primary notebook [notebooks/vis/table_population.ipynb]() processes results from multiple model editing algorithms and formats them for academic publication.

### Core Table Generation Workflow

```mermaid
graph TD
    SUMMARIZE["experiments.summarize.main()"] --> DATA["Aggregated Results Data"]
    DATA --> EXECUTE["execute() Function"]
    EXECUTE --> METRICS["Metric Processing"]
    METRICS --> LATEX["LaTeX Table Output"]
    
    CONFIG["Configuration Arrays"] --> EXECUTE
    CONFIG --> COLS["Column Definitions"]
    CONFIG --> OPTIM["Optimization Direction"]
    CONFIG --> LIM["Performance Limits"]
    
    subgraph "Formatting Logic"
        BEST["Best Performance Detection"]
        HIGHLIGHT["Metric Highlighting"]
        CONFIDENCE["Confidence Intervals"]
    end
    
    METRICS --> BEST
    BEST --> HIGHLIGHT
    HIGHLIGHT --> CONFIDENCE
    CONFIDENCE --> LATEX
```

Sources: [notebooks/vis/table_population.ipynb:36-48](), [notebooks/vis/table_population.ipynb:61-131]()

### Metric Configuration

The system uses predefined arrays to control table generation behavior:

| Configuration | Purpose | Example Values |
|---------------|---------|----------------|
| `COLS` | Defines which metrics to include | `post_score`, `post_rewrite_success`, `post_paraphrase_success` |
| `OPTIM` | Optimization direction (1=higher better, 0=lower better) | `[1, 1, 1, 1, 1, 1, 1, 1, 1]` |
| `LIM` | Performance thresholds for highlighting | `[50, 75, 20, 60, 10, 45, -5, 600, 31]` |

The `execute()` function processes results by algorithm and applies LaTeX formatting with `\goodmetric{}` for best performance and `\badmetric{}` for below-threshold performance.

Sources: [notebooks/vis/table_population.ipynb:36-48](), [notebooks/vis/table_population.ipynb:113-131]()

### Dataset-Specific Variants

The system includes specialized notebooks for different evaluation datasets:

- **CounterFact Dataset**: [notebooks/vis/table_population.ipynb]() - Uses success/diff metrics
- **zsRE Dataset**: [notebooks/vis/table_population_zsre.ipynb]() - Uses accuracy-based metrics with simplified column set

The zsRE variant uses a reduced metric set: `post_score`, `post_rewrite_acc`, `post_paraphrase_acc`, `post_neighborhood_acc`.

Sources: [notebooks/vis/table_population_zsre.ipynb:36-43]()

## Sweep Visualization System

The sweep visualization system creates matplotlib plots for analyzing hyperparameter effects across model layers. The primary notebook [notebooks/vis/visualize_sweeps.ipynb]() generates publication-quality figures showing performance trends.

### Visualization Architecture

```mermaid
graph TD
    SWEEP_DATA["SWEEP_DATA Dictionary"] --> MAIN_FUNC["main() Function Calls"]
    MAIN_FUNC --> RESULTS["Sweep Results Data"]
    RESULTS --> PLOT_FUNC["do_stuff() Plotting Function"]
    
    subgraph "Plot Configuration"
        NAMES["Metric Display Names"]
        COLORS["Color Schemes"]
        LAYOUT["Figure Layout"]
    end
    
    NAMES --> PLOT_FUNC
    COLORS --> PLOT_FUNC
    LAYOUT --> PLOT_FUNC
    
    PLOT_FUNC --> MATPLOTLIB["Matplotlib Figures"]
    MATPLOTLIB --> PDF["PDF Output Files"]
    
    subgraph "Sweep Types"
        LAYER_SWEEP["Layer-wise Sweeps"]
        TOKEN_SWEEP["Token Position Sweeps"]
        PARAM_SWEEP["Parameter Sweeps"]
    end
    
    SWEEP_DATA --> LAYER_SWEEP
    SWEEP_DATA --> TOKEN_SWEEP
    SWEEP_DATA --> PARAM_SWEEP
```

Sources: [notebooks/vis/visualize_sweeps.ipynb:33-66](), [notebooks/vis/visualize_sweeps.ipynb:78-81]()

### Sweep Configuration Examples

The system supports various sweep types through the `SWEEP_DATA` dictionary:

```python
SWEEP_DATA = {
    "ROME_layers_sweep_token_subject_first": "First subject token",
    "ROME_layers_sweep_token_subject_last": "Last subject token", 
    "ROME_layers_sweep_token_subject_first_after_last": "First token after subject",
    "ROME_layers_sweep_token_last": "Last token",
}
```

Each entry maps a directory name to a human-readable label for plot legends.

Sources: [notebooks/vis/visualize_sweeps.ipynb:61-66]()

### Metric Display Mapping

The visualization system uses standardized metric names for publication:

| Internal Metric | Display Name | Type |
|-----------------|--------------|------|
| `post_rewrite_success` | Rewrite Score | Success Rate |
| `post_paraphrase_success` | Paraphrase Score | Generalization |
| `post_neighborhood_success` | Neighborh. Score | Specificity |
| `post_rewrite_diff` | Efficacy (EM) | Magnitude Change |
| `post_ngram_entropy` | Fluency | Language Quality |

Sources: [notebooks/vis/visualize_sweeps.ipynb:114-123](), [notebooks/vis/visualize_sweeps.ipynb:213-223]()

## Configuration and Data Flow

### Global Configuration

The visualization tools use a global configuration file [notebooks/vis/globals.yml]() that defines standard directory paths:

```yaml
RESULTS_DIR: "results"
DATA_DIR: "data"
STATS_DIR: "data/stats"
HPARAMS_DIR: "hparams"
REMOTE_ROOT_URL: "https://rome.baulab.info"
```

Sources: [notebooks/vis/globals.yml:1-14]()

### Data Flow Integration

```mermaid
graph LR
    EXPERIMENTS["experiments/evaluate.py"] --> RESULTS["Result JSON Files"]
    RESULTS --> SUMMARIZE["experiments/summarize.py"]
    SUMMARIZE --> VIZ_TOOLS["Visualization Notebooks"]
    
    subgraph "Output Formats"
        LATEX["LaTeX Tables"]
        PLOTS["Matplotlib Figures"]
        PDF["PDF Publications"]
    end
    
    VIZ_TOOLS --> LATEX
    VIZ_TOOLS --> PLOTS
    PLOTS --> PDF
    
    GLOBALS["globals.yml"] --> VIZ_TOOLS
    HPARAMS["hparams/"] --> EXPERIMENTS
```

Sources: [notebooks/vis/table_population.ipynb:22-26](), [notebooks/vis/visualize_sweeps.ipynb:21-24]()

## Output Format Specifications

### LaTeX Table Format

The table generation system produces LaTeX output with specific formatting conventions:

- **Best Performance**: Wrapped in `\goodmetric{}` commands
- **Poor Performance**: Wrapped in `\badmetric{}` commands  
- **Confidence Intervals**: Formatted as `mean (±interval)`
- **Table Structure**: Uses `\midrule` separators for baseline groupings

The output includes proper LaTeX table rows with `&` separators and `\\\\` line endings.

Sources: [notebooks/vis/table_population.ipynb:114-131]()

### Plot Specifications

The matplotlib visualizations use publication-ready formatting:

- **Font**: Times New Roman, sizes 22-24pt
- **DPI**: 200 for high resolution
- **Error Bars**: 95% confidence intervals (`1.96 * std / sqrt(n)`)
- **Grid**: Light gray grid for readability
- **Colors**: Predefined color schemes for consistency

Sources: [notebooks/vis/visualize_sweeps.ipynb:90-104](), [notebooks/vis/visualize_sweeps.ipynb:225-226]()

---

# Page: Baseline Methods

# Baseline Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [baselines/ft/ft_main.py](baselines/ft/ft_main.py)
- [baselines/mend/efk_main.py](baselines/mend/efk_main.py)
- [baselines/mend/mend_main.py](baselines/mend/mend_main.py)

</details>



This page documents the baseline model editing methods implemented in the ROME repository for comparison with the core ROME algorithm. These methods provide alternative approaches to knowledge editing and serve as benchmarks for evaluating ROME's performance.

For information about the core ROME algorithm, see [ROME Algorithm](#2). For evaluation frameworks that compare these methods, see [Evaluation Framework](#4).

## Overview

The baseline methods implement different approaches to model editing, each with distinct theoretical foundations and practical trade-offs. All baseline methods follow a common interface pattern that enables systematic comparison within the evaluation framework.

### Baseline Methods Architecture

```mermaid
graph TB
    subgraph "Baseline Methods Interface"
        FT_MAIN[apply_ft_to_model]
        MEND_EXEC[MendRewriteExecutor]
        EFK_EXEC[EfkRewriteExecutor]
        KN_EXEC["KnowledgeNeuronsExecutor"]
    end
    
    subgraph "Fine-Tuning Implementation"
        FT_EXECUTE[execute_ft]
        FT_OPTIMIZER["Adam Optimizer"]
        FT_WEIGHTS["Target Weights"]
        FT_LOSS["Cross-Entropy Loss"]
        
        FT_MAIN --> FT_EXECUTE
        FT_EXECUTE --> FT_OPTIMIZER
        FT_EXECUTE --> FT_WEIGHTS
        FT_EXECUTE --> FT_LOSS
    end
    
    subgraph "MEND Implementation"
        MEND_INIT[init_model]
        MEND_ALG["MEND Algorithm"]
        MEND_WEIGHTS["Pre-trained Weights"]
        MEND_FACTORS["U/V Factors"]
        
        MEND_EXEC --> MEND_INIT
        MEND_INIT --> MEND_ALG
        MEND_INIT --> MEND_WEIGHTS
        MEND_ALG --> MEND_FACTORS
    end
    
    subgraph "EFK Implementation"
        EFK_INIT[init_model]
        EFK_ALG["EFK Algorithm"]
        EFK_WEIGHTS["Pre-trained Weights"]
        EFK_EDIT["Direct Model Edit"]
        
        EFK_EXEC --> EFK_INIT
        EFK_INIT --> EFK_ALG
        EFK_INIT --> EFK_WEIGHTS
        EFK_ALG --> EFK_EDIT
    end
    
    subgraph "Common Resources"
        REMOTE_WEIGHTS["Remote Weight Downloads"]
        HYDRA_CONFIG["Hydra Configuration"]
        TOKENIZER_SETUP["Tokenizer Setup"]
        
        MEND_WEIGHTS --> REMOTE_WEIGHTS
        EFK_WEIGHTS --> REMOTE_WEIGHTS
        MEND_INIT --> HYDRA_CONFIG
        EFK_INIT --> HYDRA_CONFIG
        MEND_INIT --> TOKENIZER_SETUP
        EFK_INIT --> TOKENIZER_SETUP
    end
```

Sources: [baselines/ft/ft_main.py:12-44](), [baselines/mend/mend_main.py:15-173](), [baselines/mend/efk_main.py:15-129]()

## Fine-Tuning Baseline

The fine-tuning baseline implements traditional gradient-based optimization to modify model weights directly. This approach serves as a straightforward comparison point for more sophisticated editing methods.

### Fine-Tuning Implementation

```mermaid
graph LR
    subgraph "Input Processing"
        REQUESTS["List[Dict] requests"]
        TEXTS["Formatted prompts"]
        TARGETS["Target strings"]
        
        REQUESTS --> TEXTS
        REQUESTS --> TARGETS
    end
    
    subgraph "Weight Selection"
        HPARAMS_LAYERS["hparams.layers"]
        REWRITE_MODULE["hparams.rewrite_module_tmp"]
        TARGET_WEIGHTS["Selected weights"]
        WEIGHTS_COPY["Original weights backup"]
        
        HPARAMS_LAYERS --> TARGET_WEIGHTS
        REWRITE_MODULE --> TARGET_WEIGHTS
        TARGET_WEIGHTS --> WEIGHTS_COPY
    end
    
    subgraph "Optimization Loop"
        ADAM_OPT["Adam optimizer"]
        BATCH_PROC["Batch processing"]
        LOG_SOFTMAX["Log softmax loss"]
        GRADIENT_STEP["Gradient update"]
        NORM_CONSTRAINT["Optional norm constraint"]
        
        ADAM_OPT --> BATCH_PROC
        BATCH_PROC --> LOG_SOFTMAX
        LOG_SOFTMAX --> GRADIENT_STEP
        GRADIENT_STEP --> NORM_CONSTRAINT
        NORM_CONSTRAINT --> BATCH_PROC
    end
    
    subgraph "Output"
        DELTAS["Weight deltas"]
        WEIGHT_RESTORE["Weight restoration"]
        
        GRADIENT_STEP --> DELTAS
        WEIGHTS_COPY --> WEIGHT_RESTORE
    end
    
    TEXTS --> BATCH_PROC
    TARGETS --> LOG_SOFTMAX
    TARGET_WEIGHTS --> ADAM_OPT
```

The fine-tuning implementation uses the `execute_ft()` function which performs iterative optimization:

| Component | Function | Purpose |
|-----------|----------|---------|
| Weight Selection | [baselines/ft/ft_main.py:71-79]() | Identifies target parameters using layer specifications |
| Optimization | [baselines/ft/ft_main.py:86-90]() | Adam optimizer with learning rate and weight decay |
| Loss Computation | [baselines/ft/ft_main.py:114-120]() | Cross-entropy loss on target tokens |
| Constraint Application | [baselines/ft/ft_main.py:128-134]() | Optional norm constraints on weight changes |

Sources: [baselines/ft/ft_main.py:47-151]()

## MEND (Model Editor Networks with Gradient Decomposition)

MEND uses a learned meta-network to predict optimal weight updates for knowledge editing. The `MendRewriteExecutor` class manages the MEND model lifecycle and applies edits through learned rank-1 updates.

### MEND Execution Flow

```mermaid
graph TD
    subgraph "Initialization Phase"
        INIT_CHECK["is_init flag check"]
        MODEL_DOWNLOAD["Download pre-trained weights"]
        HYDRA_CONFIG["Hydra configuration setup"]
        MEND_LOAD["Load MEND algorithm"]
        
        INIT_CHECK --> MODEL_DOWNLOAD
        MODEL_DOWNLOAD --> HYDRA_CONFIG
        HYDRA_CONFIG --> MEND_LOAD
    end
    
    subgraph "Request Processing"
        INPUT_PREP["Prepare input/output pairs"]
        TOKENIZATION["Tokenize sentences and targets"]
        LABEL_PREP["Prepare training labels"]
        
        INPUT_PREP --> TOKENIZATION
        TOKENIZATION --> LABEL_PREP
    end
    
    subgraph "MEND Algorithm"
        EDIT_INNER["edit_inner dict preparation"]
        COND_DICT["Condition dict preparation"]
        ALG_EDIT["self.alg.edit() call"]
        FACTORS_EXTRACT["Extract u/v factors"]
        
        LABEL_PREP --> EDIT_INNER
        TOKENIZATION --> COND_DICT
        EDIT_INNER --> ALG_EDIT
        COND_DICT --> ALG_EDIT
        ALG_EDIT --> FACTORS_EXTRACT
    end
    
    subgraph "Weight Update"
        TORCH_FACTORS["Convert to torch tensors"]
        RANK_ONE_UPDATE["Compute rank-1 updates"]
        LEARNING_RATES["Apply edit learning rates"]
        PARAM_UPDATE["Update model parameters"]
        
        FACTORS_EXTRACT --> TORCH_FACTORS
        TORCH_FACTORS --> RANK_ONE_UPDATE
        RANK_ONE_UPDATE --> LEARNING_RATES
        LEARNING_RATES --> PARAM_UPDATE
    end
```

The MEND method requires specific model configurations and handles different model architectures (GPT-2 vs GPT-J) with different rank-1 update orientations:

```python
# GPT-2 style update
delta = torch_factors[uname].t() @ torch_factors[vname]

# GPT-J style update  
delta = torch_factors[vname].t() @ torch_factors[uname]
```

Sources: [baselines/mend/mend_main.py:21-74](), [baselines/mend/mend_main.py:80-173]()

## Knowledge Editor (EFK)

The EFK (Editing Factual Knowledge) method uses a trained editor network to perform direct model edits. The `EfkRewriteExecutor` class provides a similar interface to MEND but with different underlying mechanics.

### EFK Processing Pipeline

```mermaid
graph LR
    subgraph "Model Setup"
        EFK_INIT["init_model()"]
        WEIGHT_DOWNLOAD["Download EFK weights"]
        CONFIG_SETUP["Hydra config setup"]
        EFK_LOAD["Load EFK algorithm"]
        
        EFK_INIT --> WEIGHT_DOWNLOAD
        WEIGHT_DOWNLOAD --> CONFIG_SETUP
        CONFIG_SETUP --> EFK_LOAD
    end
    
    subgraph "Request Processing"
        REQ_LOOP["Process each request"]
        TARGET_PREP["Prepare target string"]
        SENTENCE_FORM["Format full sentence"]
        TOKEN_PREP["Tokenize and prepare tensors"]
        
        REQ_LOOP --> TARGET_PREP
        TARGET_PREP --> SENTENCE_FORM
        SENTENCE_FORM --> TOKEN_PREP
    end
    
    subgraph "EFK Editing"
        EDIT_DICT["edit_inner dict"]
        COND_DICT["cond dict"]
        ALG_EDIT["alg.edit() call"]
        MODEL_UPDATE["Direct model update"]
        
        TOKEN_PREP --> EDIT_DICT
        TOKEN_PREP --> COND_DICT
        EDIT_DICT --> ALG_EDIT
        COND_DICT --> ALG_EDIT
        ALG_EDIT --> MODEL_UPDATE
    end
```

Key differences in EFK implementation:
- Processes requests sequentially rather than in batches
- Performs direct model editing without explicit factor computation
- Reinitializes model for each request to ensure clean state

Sources: [baselines/mend/efk_main.py:21-64](), [baselines/mend/efk_main.py:70-129]()

## Common Interface Patterns

All baseline methods implement a consistent interface that enables seamless integration with the evaluation framework:

### Shared Interface Structure

```mermaid
graph TB
    subgraph "Interface Contract"
        APPLY_METHOD["apply_to_model()"]
        MODEL_PARAM["model: AutoModelForCausalLM"]
        TOK_PARAM["tok: AutoTokenizer"]
        REQUESTS_PARAM["requests: List[Dict]"]
        HPARAMS_PARAM["hparams: HyperParams"]
        
        APPLY_METHOD --> MODEL_PARAM
        APPLY_METHOD --> TOK_PARAM
        APPLY_METHOD --> REQUESTS_PARAM
        APPLY_METHOD --> HPARAMS_PARAM
    end
    
    subgraph "Common Parameters"
        COPY_FLAG["copy: bool = False"]
        RETURN_WEIGHTS["return_orig_weights: bool = False"]
        KWARGS["**kwargs"]
        
        APPLY_METHOD --> COPY_FLAG
        APPLY_METHOD --> RETURN_WEIGHTS
        APPLY_METHOD --> KWARGS
    end
    
    subgraph "Return Values"
        EDITED_MODEL["Edited model"]
        WEIGHT_DICT["weights_copy: Dict"]
        RETURN_TUPLE["Tuple[Model, Dict]"]
        
        EDITED_MODEL --> RETURN_TUPLE
        WEIGHT_DICT --> RETURN_TUPLE
    end
```

| Method | Class/Function | Key Features |
|--------|----------------|--------------|
| Fine-Tuning | `apply_ft_to_model()` | Direct optimization, configurable constraints |
| MEND | `MendRewriteExecutor.apply_to_model()` | Learned meta-updates, rank-1 factors |
| EFK | `EfkRewriteExecutor.apply_to_model()` | Direct editing, sequential processing |

Sources: [baselines/ft/ft_main.py:12-44](), [baselines/mend/mend_main.py:80-173](), [baselines/mend/efk_main.py:70-129]()

## Remote Model Management

MEND and EFK both utilize pre-trained models downloaded from remote storage, managed through a consistent pattern:

```python
# Pattern used by both MEND and EFK
remote_url = f"{REMOTE_ROOT_URL}/data/weights/{model_filename}"
torch.hub.download_url_to_file(remote_url, f"{model_dir}/{model_filename}")
```

The download mechanism ensures models are cached locally and only downloaded when missing, enabling efficient repeated experiments.

Sources: [baselines/mend/mend_main.py:36-38](), [baselines/mend/efk_main.py:32-35]()

---

# Page: Fine-Tuning Baselines

# Fine-Tuning Baselines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [baselines/ft/ft_hparams.py](baselines/ft/ft_hparams.py)
- [hparams/FT/gpt2-large_constr.json](hparams/FT/gpt2-large_constr.json)
- [hparams/FT/gpt2-medium_constr.json](hparams/FT/gpt2-medium_constr.json)

</details>



## Purpose and Scope

This document covers the fine-tuning baseline implementations used for comparison with the ROME algorithm. These baselines provide constrained fine-tuning approaches that modify specific model parameters to inject new knowledge. For information about other baseline methods like MEND and Knowledge Editor, see [MEND and Knowledge Editor](#5.2). For the Knowledge Neurons approach, see [Knowledge Neurons](#5.3).

The fine-tuning baselines implement gradient-based optimization with constraints to prevent catastrophic forgetting while enabling targeted knowledge updates in transformer models.

## Hyperparameter Configuration

The fine-tuning system uses the `FTHyperParams` class to define training parameters and model architecture targeting.

### FTHyperParams Structure

```mermaid
graph TB
    subgraph "FTHyperParams Class"
        FT_HPARAMS["FTHyperParams"]
        
        subgraph "Training Parameters"
            LAYERS["layers: List[int]"]
            NUM_STEPS["num_steps: int"]
            LR["lr: float"]
            WEIGHT_DECAY["weight_decay: float"]
            KL_FACTOR["kl_factor: float"]
            NORM_CONSTRAINT["norm_constraint: float"]
            BATCH_SIZE["batch_size: int = 128"]
        end
        
        subgraph "Module Templates"
            REWRITE_MODULE["rewrite_module_tmp: str"]
            LAYER_MODULE["layer_module_tmp: str"]
            MLP_MODULE["mlp_module_tmp: str"]
            ATTN_MODULE["attn_module_tmp: str"]
            LN_F_MODULE["ln_f_module: str"]
            LM_HEAD_MODULE["lm_head_module: str"]
        end
        
        FT_HPARAMS --> LAYERS
        FT_HPARAMS --> NUM_STEPS
        FT_HPARAMS --> LR
        FT_HPARAMS --> WEIGHT_DECAY
        FT_HPARAMS --> KL_FACTOR
        FT_HPARAMS --> NORM_CONSTRAINT
        FT_HPARAMS --> BATCH_SIZE
        
        FT_HPARAMS --> REWRITE_MODULE
        FT_HPARAMS --> LAYER_MODULE
        FT_HPARAMS --> MLP_MODULE
        FT_HPARAMS --> ATTN_MODULE
        FT_HPARAMS --> LN_F_MODULE
        FT_HPARAMS --> LM_HEAD_MODULE
    end
    
    subgraph "Inheritance"
        HYPERPARAMS["HyperParams (base class)"]
        FT_HPARAMS --> HYPERPARAMS
    end
```

**Sources:** [baselines/ft/ft_hparams.py:1-27]()

### Parameter Definitions

| Parameter | Type | Purpose |
|-----------|------|---------|
| `layers` | List[int] | Target transformer layers for modification |
| `num_steps` | int | Number of gradient descent steps |
| `lr` | float | Learning rate for optimization |
| `weight_decay` | float | L2 regularization coefficient |
| `kl_factor` | float | KL divergence loss weight for preserving behavior |
| `norm_constraint` | float | Maximum allowed parameter change magnitude |
| `batch_size` | int | Training batch size (default: 128) |

**Sources:** [baselines/ft/ft_hparams.py:8-27]()

## Model-Specific Configurations

The system provides pre-configured hyperparameters for different GPT model variants using constrained fine-tuning.

### GPT-2 Configuration Comparison

| Parameter | GPT-2 Medium | GPT-2 Large |
|-----------|--------------|-------------|
| Target Layers | [0] | [0] |
| Training Steps | 25 | 25 |
| Learning Rate | 5e-4 | 5e-4 |
| Weight Decay | 0 | 0 |
| KL Factor | 0 | 0 |
| Norm Constraint | 2e-3 | 1e-3 |
| Target Module | `transformer.h.{}.mlp.c_proj` | `transformer.h.{}.mlp.c_proj` |

**Sources:** [hparams/FT/gpt2-medium_constr.json:1-16](), [hparams/FT/gpt2-large_constr.json:1-16]()

## Module Targeting Architecture

The fine-tuning baseline specifically targets MLP projection layers within transformer blocks, implementing a constrained optimization approach.

```mermaid
graph LR
    subgraph "GPT Model Architecture"
        INPUT["Input Tokens"]
        
        subgraph "Layer 0 (Target)"
            L0_ATTN["transformer.h.0.attn"]
            L0_MLP["transformer.h.0.mlp"]
            L0_CPROJ["transformer.h.0.mlp.c_proj"]
            
            L0_ATTN --> L0_MLP
            L0_MLP --> L0_CPROJ
        end
        
        subgraph "Other Layers"
            OTHER_LAYERS["transformer.h.1...n"]
        end
        
        LN_F["transformer.ln_f"]
        LM_HEAD["transformer.wte"]
        
        INPUT --> L0_ATTN
        L0_CPROJ --> OTHER_LAYERS
        OTHER_LAYERS --> LN_F
        LN_F --> LM_HEAD
    end
    
    subgraph "Fine-Tuning Process"
        FT_OPTIMIZER["Gradient Descent"]
        NORM_CONST["Norm Constraint"]
        REWRITE_TARGET["rewrite_module_tmp"]
        
        REWRITE_TARGET --> L0_CPROJ
        FT_OPTIMIZER --> L0_CPROJ
        NORM_CONST --> FT_OPTIMIZER
    end
    
    subgraph "Configuration Mapping"
        LAYER_TEMPLATE["layer_module_tmp: transformer.h.{}"]
        MLP_TEMPLATE["mlp_module_tmp: transformer.h.{}.mlp"]
        REWRITE_TEMPLATE["rewrite_module_tmp: transformer.h.{}.mlp.c_proj"]
        
        LAYER_TEMPLATE --> L0_ATTN
        MLP_TEMPLATE --> L0_MLP
        REWRITE_TEMPLATE --> L0_CPROJ
    end
```

**Sources:** [hparams/FT/gpt2-medium_constr.json:10-15](), [hparams/FT/gpt2-large_constr.json:10-15](), [baselines/ft/ft_hparams.py:18-23]()

## Constrained Fine-Tuning Strategy

The baseline implements a constrained optimization approach with norm constraints to prevent catastrophic forgetting while enabling targeted knowledge injection.

### Optimization Parameters

- **Target Layer**: Layer 0 (`layers: [0]`) for both GPT-2 variants
- **Parameter Constraint**: Norm constraints of 2e-3 (medium) and 1e-3 (large) limit parameter change magnitude
- **No Regularization**: Both `weight_decay` and `kl_factor` set to 0, relying solely on norm constraints
- **Short Training**: 25 steps with learning rate 5e-4 for focused updates

**Sources:** [hparams/FT/gpt2-medium_constr.json:2-9](), [hparams/FT/gpt2-large_constr.json:2-9]()

The fine-tuning baseline provides a simple yet effective comparison point for the more sophisticated ROME algorithm, demonstrating the trade-offs between direct parameter optimization and rank-one matrix updates.

---

# Page: MEND and Knowledge Editor

# MEND and Knowledge Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [baselines/mend/efk_hparams.py](baselines/mend/efk_hparams.py)
- [baselines/mend/mend_hparams.py](baselines/mend/mend_hparams.py)
- [hparams/MEND/EleutherAI_gpt-j-6B.json](hparams/MEND/EleutherAI_gpt-j-6B.json)
- [hparams/MEND/gpt2-xl.json](hparams/MEND/gpt2-xl.json)
- [hparams/MEND/gpt2-xl_CF.json](hparams/MEND/gpt2-xl_CF.json)
- [util/hparams.py](util/hparams.py)

</details>



This document covers two baseline model editing methods implemented in the ROME repository: MEND (Model Editor Networks with Gradient Decomposition) and Knowledge Editor (EFK - Edit Factual Knowledge). These methods serve as comparison baselines to evaluate the effectiveness of the ROME algorithm. For information about other baseline methods like fine-tuning approaches, see [Fine-Tuning Baselines](#5.1). For details about the Knowledge Neurons baseline, see [Knowledge Neurons](#5.3).

## Overview

Both MEND and Knowledge Editor are alternative approaches to model editing that provide different strategies for updating factual knowledge in pre-trained language models. They are implemented as baseline methods to benchmark against ROME's rank-one editing approach.

## MEND Implementation

MEND (Model Editor Networks with Gradient Decomposition) is a model editing method that uses learned networks to predict parameter updates. The implementation follows a hyperparameter-driven configuration system.

### MEND Architecture

```mermaid
graph TD
    subgraph "MEND_System" ["MEND System"]
        MEND_HP["MENDHyperParams"]
        MEND_IMPL["MEND Implementation"]
        MEND_TRAIN["MEND Training"]
        MEND_EDIT["MEND Editing"]
    end
    
    subgraph "Configuration" ["Configuration System"]
        HP_BASE["HyperParams"]
        MEND_JSON["MEND JSON Configs"]
        MODEL_CONFIGS["Model-Specific Configs"]
    end
    
    subgraph "Model_Integration" ["Model Integration"]
        GPT2_XL["gpt2-xl"]
        GPT_J["EleutherAI/gpt-j-6B"]
        TARGET_MODEL["Target Model"]
    end
    
    HP_BASE --> MEND_HP
    MEND_JSON --> MEND_HP
    MEND_HP --> MEND_IMPL
    MODEL_CONFIGS --> MEND_HP
    
    MEND_IMPL --> MEND_TRAIN
    MEND_TRAIN --> MEND_EDIT
    MEND_EDIT --> TARGET_MODEL
    
    GPT2_XL --> TARGET_MODEL
    GPT_J --> TARGET_MODEL
```

### MEND Hyperparameters

The MEND method uses the `MENDHyperParams` class to manage configuration parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `lr_scale` | float | Learning rate scaling factor |
| `n_toks` | int | Number of tokens to consider |
| `model_name` | str | Target model identifier |
| `counterfact` | bool | Use CounterFact dataset |
| `mini` | bool | Use mini dataset variant |
| `zsre` | bool | Use zsRE dataset |

The hyperparameter system supports different model configurations through JSON files that specify these parameters for different target models and datasets.

Sources: [baselines/mend/mend_hparams.py:1-14](), [util/hparams.py:1-17]()

## Knowledge Editor (EFK) Implementation

The Knowledge Editor, internally referred to as EFK (Edit Factual Knowledge), provides an alternative editing approach with a similar hyperparameter structure but different core methodology.

### EFK Architecture

```mermaid
graph TD
    subgraph "EFK_System" ["Knowledge Editor (EFK) System"]
        EFK_HP["EFKHyperParams"]
        EFK_IMPL["EFK Implementation"]
        EFK_EDIT["EFK Editing Process"]
    end
    
    subgraph "Configuration_EFK" ["EFK Configuration"]
        HP_BASE_EFK["HyperParams"]
        EFK_PARAMS["EFK Parameters"]
        DATASET_FLAGS["Dataset Selection Flags"]
    end
    
    subgraph "Editing_Process" ["Editing Process"]
        FACT_TARGET["Target Factual Knowledge"]
        KNOWLEDGE_UPDATE["Knowledge Update"]
        EDITED_OUTPUT["Edited Model Output"]
    end
    
    HP_BASE_EFK --> EFK_HP
    EFK_PARAMS --> EFK_HP
    DATASET_FLAGS --> EFK_HP
    
    EFK_HP --> EFK_IMPL
    EFK_IMPL --> EFK_EDIT
    
    FACT_TARGET --> KNOWLEDGE_UPDATE
    EFK_EDIT --> KNOWLEDGE_UPDATE
    KNOWLEDGE_UPDATE --> EDITED_OUTPUT
```

### EFK Hyperparameters

The EFK method uses `EFKHyperParams` with a focused parameter set:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `lr_scale` | float | Learning rate scaling factor |
| `n_toks` | int | Number of tokens to process |
| `model_name` | str | Target model identifier |
| `counterfact` | bool | Enable CounterFact dataset |
| `zsre` | bool | Enable zsRE dataset |

Note that EFK does not include the `mini` parameter present in MEND, indicating a different approach to dataset handling.

Sources: [baselines/mend/efk_hparams.py:1-13]()

## Configuration System

Both MEND and Knowledge Editor use the shared hyperparameter infrastructure with model-specific configuration files.

### Configuration Structure

```mermaid
graph LR
    subgraph "Base_System" ["Base Configuration System"]
        HP_CLASS["HyperParams"]
        JSON_LOADER["from_json()"]
        CONFIG_DATA["JSON Configuration Data"]
    end
    
    subgraph "MEND_Configs" ["MEND Configurations"]
        MEND_GPT2["gpt2-xl.json"]
        MEND_GPTJ["EleutherAI_gpt-j-6B.json"]
        MEND_CF["gpt2-xl_CF.json"]
    end
    
    subgraph "Method_Classes" ["Method-Specific Classes"]
        MEND_HP_CLASS["MENDHyperParams"]
        EFK_HP_CLASS["EFKHyperParams"]
    end
    
    CONFIG_DATA --> JSON_LOADER
    JSON_LOADER --> HP_CLASS
    HP_CLASS --> MEND_HP_CLASS
    HP_CLASS --> EFK_HP_CLASS
    
    MEND_GPT2 --> CONFIG_DATA
    MEND_GPTJ --> CONFIG_DATA
    MEND_CF --> CONFIG_DATA
```

### Example Configurations

The repository includes several pre-configured hyperparameter files:

**Standard Configuration** ([hparams/MEND/gpt2-xl.json:1-8]()):
- `lr_scale`: 1.0
- `n_toks`: 10
- `model_name`: "gpt2-xl"
- All dataset flags set to false

**CounterFact Configuration** ([hparams/MEND/gpt2-xl_CF.json:1-8]()):
- `lr_scale`: 1.0
- `n_toks`: 1 (reduced for CounterFact)
- `counterfact`: true
- Other dataset flags set to false

Sources: [hparams/MEND/gpt2-xl.json:1-8](), [hparams/MEND/gpt2-xl_CF.json:1-8](), [hparams/MEND/EleutherAI_gpt-j-6B.json:1-8]()

## Integration with Evaluation Framework

Both MEND and Knowledge Editor integrate with the main evaluation system as baseline methods for comparison with ROME.

### Evaluation Integration

```mermaid
graph TD
    subgraph "Evaluation_Framework" ["Evaluation Framework"]
        ALG_DICT["ALG_DICT"]
        EVAL_MAIN["experiments/evaluate.py"]
        RESULT_ANALYSIS["Result Analysis"]
    end
    
    subgraph "Baseline_Methods" ["Baseline Methods"]
        MEND_ALG["MEND Algorithm"]
        EFK_ALG["EFK Algorithm"]
        ROME_ALG["ROME Algorithm"]
    end
    
    subgraph "Configuration_Loading" ["Configuration Loading"]
        MEND_HPARAMS["MENDHyperParams.from_json()"]
        EFK_HPARAMS["EFKHyperParams.from_json()"]
        CONFIG_FILES["JSON Configuration Files"]
    end
    
    CONFIG_FILES --> MEND_HPARAMS
    CONFIG_FILES --> EFK_HPARAMS
    
    MEND_HPARAMS --> MEND_ALG
    EFK_HPARAMS --> EFK_ALG
    
    MEND_ALG --> ALG_DICT
    EFK_ALG --> ALG_DICT
    ROME_ALG --> ALG_DICT
    
    ALG_DICT --> EVAL_MAIN
    EVAL_MAIN --> RESULT_ANALYSIS
```

The baseline methods are registered in the algorithm dictionary and evaluated using the same metrics and datasets as ROME, enabling direct performance comparisons across different editing approaches.

Sources: [baselines/mend/mend_hparams.py:1-14](), [baselines/mend/efk_hparams.py:1-13](), [util/hparams.py:1-17]()

---

# Page: Knowledge Neurons

# Knowledge Neurons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [baselines/kn/kn_hparams.py](baselines/kn/kn_hparams.py)

</details>



## Purpose and Scope

This document covers the Knowledge Neurons baseline method for model editing implemented in the ROME repository. Knowledge Neurons represents an alternative approach to factual knowledge editing that focuses on identifying and modifying specific neurons responsible for storing particular facts, rather than using rank-one matrix updates like ROME. For information about other baseline methods, see [Fine-Tuning Baselines](#5.1) and [MEND and Knowledge Editor](#5.2).

## Overview

The Knowledge Neurons approach operates on the principle that factual knowledge in transformer models is stored in specific neurons that can be identified and selectively modified. This method attempts to locate these "knowledge neurons" and update them to change the model's factual assertions while minimizing interference with other stored knowledge.

### Knowledge Neurons Algorithm Flow

```mermaid
graph TD
    Input["Edit Request"] --> Identify["Identify Knowledge Neurons"]
    Identify --> Select["Select Target Neurons"]
    Select --> Optimize["Optimize Neuron Values"]
    Optimize --> Update["Update Model Weights"]
    Update --> Validate["Validate Edit Quality"]
    
    subgraph "KN_Implementation"
        KNHyperParams["KNHyperParams"]
        lr_scale["lr_scale"]
        n_toks["n_toks"] 
        adaptive_threshold["adaptive_threshold"]
        refine["refine"]
        
        KNHyperParams --> lr_scale
        KNHyperParams --> n_toks
        KNHyperParams --> adaptive_threshold
        KNHyperParams --> refine
    end
    
    KNHyperParams --> Optimize
```

Sources: [baselines/kn/kn_hparams.py:1-16]()

## Hyperparameter Configuration

The Knowledge Neurons method uses the `KNHyperParams` class to manage its configuration parameters. This class extends the base `HyperParams` class and defines method-specific parameters:

### KNHyperParams Structure

| Parameter | Type | Purpose |
|-----------|------|---------|
| `lr_scale` | float | Learning rate scaling factor for neuron optimization |
| `n_toks` | int | Number of tokens to consider in neuron identification |
| `model_name` | str | Target model identifier for editing |
| `refine` | bool | Whether to perform refinement step after initial edit |
| `batch_size` | int | Batch size for training/optimization procedures |
| `steps` | int | Number of optimization steps to perform |
| `adaptive_threshold` | float | Threshold for adaptive neuron selection |
| `p` | float | Probability parameter for neuron sampling/selection |

Sources: [baselines/kn/kn_hparams.py:7-15]()

### Configuration Integration

```mermaid
graph LR
    HyperParams["util.hparams.HyperParams"] --> KNHyperParams["baselines.kn.kn_hparams.KNHyperParams"]
    
    subgraph "KN_Parameters"
        lr_scale_param["lr_scale: float"]
        n_toks_param["n_toks: int"]
        model_name_param["model_name: str"] 
        refine_param["refine: bool"]
        batch_size_param["batch_size: int"]
        steps_param["steps: int"]
        adaptive_threshold_param["adaptive_threshold: float"]
        p_param["p: float"]
    end
    
    KNHyperParams --> lr_scale_param
    KNHyperParams --> n_toks_param
    KNHyperParams --> model_name_param
    KNHyperParams --> refine_param
    KNHyperParams --> batch_size_param
    KNHyperParams --> steps_param
    KNHyperParams --> adaptive_threshold_param
    KNHyperParams --> p_param
```

Sources: [baselines/kn/kn_hparams.py:1-16]()

## Implementation Characteristics

The Knowledge Neurons approach differs from ROME in several key ways:

### Neuron-Level Granularity
Unlike ROME's matrix-level rank-one updates, Knowledge Neurons operates at the individual neuron level, allowing for more fine-grained control over which specific components of the model are modified.

### Adaptive Selection
The `adaptive_threshold` parameter suggests the method uses adaptive criteria for selecting which neurons to modify, potentially based on their activation patterns or relevance to the target knowledge.

### Refinement Process
The `refine` boolean parameter indicates the method can perform iterative refinement of the neuron modifications, potentially improving edit quality through multiple passes.

### Token-Aware Processing
The `n_toks` parameter shows the method considers a specific number of tokens when identifying relevant neurons, suggesting context-aware neuron selection.

## Integration with Evaluation Framework

The Knowledge Neurons method integrates with the broader ROME evaluation system as one of the baseline approaches. It uses the same evaluation metrics and datasets as other methods, allowing for direct comparison of editing quality, generalization, and specificity.

### Evaluation Integration Pattern

```mermaid
graph TD
    ALG_DICT["ALG_DICT"] --> KN_Method["Knowledge Neurons Method"]
    KN_Method --> KNHyperParams["KNHyperParams Configuration"]
    KNHyperParams --> Edit_Process["Knowledge Neuron Editing"]
    Edit_Process --> Quality_Eval["compute_rewrite_quality_*"]
    Quality_Eval --> Results["Evaluation Results"]
    
    subgraph "Shared_Infrastructure"
        Dataset["CounterFact/zsRE Dataset"]
        Model["Target Model"]
        Metrics["Efficacy/Generalization/Specificity"]
    end
    
    Dataset --> Edit_Process
    Model --> Edit_Process
    Results --> Metrics
```

Sources: [baselines/kn/kn_hparams.py:1-16]()

The Knowledge Neurons method provides an important baseline for comparing neuron-level editing approaches against ROME's matrix-level approach, helping to understand the trade-offs between different granularities of model modification.

---

# Page: Interactive Examples

# Interactive Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/py/demo.py](experiments/py/demo.py)
- [notebooks/rome.ipynb](notebooks/rome.ipynb)

</details>



This page documents the interactive demonstration system for ROME and baseline model editing methods. The system provides Jupyter notebooks and demo scripts that allow hands-on experimentation with different editing algorithms, enabling users to apply model edits and observe their effects through text generation.

For detailed information about the ROME algorithm implementation, see [ROME Algorithm](#2). For evaluation methodologies and metrics, see [Evaluation Framework](#4).

## Interactive Notebook System

The primary interface for interactive experimentation is provided through the Jupyter notebook [notebooks/rome.ipynb:1-341](). This notebook supports both local execution and Google Colab environments, automatically detecting the runtime and installing appropriate dependencies.

### Environment Detection and Setup

The notebook includes automatic environment detection that handles both Colab and local setups:

```mermaid
flowchart TD
    START["Notebook Start"] --> DETECT["Environment Detection"]
    DETECT --> COLAB_CHECK{"IS_COLAB = True?"}
    COLAB_CHECK -->|Yes| COLAB_SETUP["Install Colab Dependencies<br/>Change to /content/rome<br/>Check GPU Availability"]
    COLAB_CHECK -->|No| LOCAL_SETUP["Local Environment<br/>Use Existing Installation"]
    COLAB_SETUP --> MODEL_LOAD["Load Model and Tokenizer"]
    LOCAL_SETUP --> MODEL_LOAD
    MODEL_LOAD --> DEMO_READY["Ready for Demo Execution"]
```

The environment setup process [notebooks/rome.ipynb:33-44]() automatically configures the necessary dependencies and validates GPU availability for model execution.

**Sources:** [notebooks/rome.ipynb:18-44]()

### Model Loading and Configuration

The system supports multiple model architectures with configurable memory requirements:

| Model | Parameter Count | VRAM Requirements | Recommended Use |
|-------|----------------|-------------------|-----------------|
| `gpt2-xl` | 1.5B | 8GB | Memory-constrained environments |
| `EleutherAI/gpt-j-6B` | 6B | 24GB+ | Better generalization performance |

The model loading process [notebooks/rome.ipynb:116-124]() uses HuggingFace transformers with automatic device placement and tokenizer configuration.

**Sources:** [notebooks/rome.ipynb:90-124]()

## Demo System Architecture

The interactive demo system is built around the `demo_model_editing` function in [experiments/py/demo.py:15-74](), which orchestrates the complete editing workflow:

```mermaid
flowchart TD
    DEMO_START["demo_model_editing()"] --> LOAD_ALG["load_alg(alg_name)"]
    LOAD_ALG --> GET_HPARAMS["Load Hyperparameters<br/>from hparams/ directory"]
    GET_HPARAMS --> PRE_GEN["generate_fast()<br/>Pre-update text generation"]
    PRE_GEN --> APPLY_EDIT["apply_method()<br/>Execute selected algorithm"]
    APPLY_EDIT --> POST_GEN["generate_fast()<br/>Post-update text generation"]
    POST_GEN --> COMPARE["Compare and display<br/>before/after results"]
    
    LOAD_ALG --> ALG_CLASSES["Algorithm Classes:<br/>ROMEHyperParams<br/>FTHyperParams<br/>MENDHyperParams<br/>EFKHyperParams<br/>KNHyperParams"]
    ALG_CLASSES --> APPLY_METHODS["Apply Methods:<br/>apply_rome_to_model<br/>apply_ft_to_model<br/>MendRewriteExecutor<br/>EfkRewriteExecutor<br/>apply_kn_to_model"]
```

The algorithm loading system [experiments/py/demo.py:77-138]() provides a unified interface for different editing methods while managing their specific dependencies and configurations.

**Sources:** [experiments/py/demo.py:15-74](), [experiments/py/demo.py:77-138]()

## Available Algorithms

The demo system supports multiple model editing algorithms through the `load_alg` function:

### Core ROME Implementation
- **Algorithm:** `ROME`
- **Class:** `ROMEHyperParams`
- **Method:** `apply_rome_to_model`
- **Config Path:** `hparams/ROME/`

### Fine-Tuning Baselines
- **Algorithm:** `FT` (Unconstrained Fine-Tuning)
- **Algorithm:** `FT-L` (L∞ Constrained Fine-Tuning)  
- **Algorithm:** `FT-AttnEdit` (Attention-focused Fine-Tuning)
- **Class:** `FTHyperParams`
- **Method:** `apply_ft_to_model`

### Advanced Baselines
- **Algorithm:** `MEND` / `MEND-CF` / `MEND-zsRE`
- **Class:** `MENDHyperParams`
- **Method:** `MendRewriteExecutor().apply_to_model`

- **Algorithm:** `KE` / `KE-CF` (Knowledge Editor)
- **Class:** `EFKHyperParams`
- **Method:** `EfkRewriteExecutor().apply_to_model`

- **Algorithm:** `KN` (Knowledge Neurons)
- **Class:** `KNHyperParams`
- **Method:** `apply_kn_to_model`

The algorithm selection is configured through the `ALG_NAME` variable [notebooks/rome.ipynb:187](), with hyperparameters automatically loaded from the corresponding configuration files.

**Sources:** [experiments/py/demo.py:88-138](), [notebooks/rome.ipynb:164-188]()

## Request Format and Execution Workflow

### Edit Request Structure

Model editing requests follow a standardized format [notebooks/rome.ipynb:141-147]():

```mermaid
graph LR
    REQUEST["request = [{}]"] --> PROMPT["prompt: '{} was the founder of'"]
    REQUEST --> SUBJECT["subject: 'Steve Jobs'"]
    REQUEST --> TARGET["target_new: {'str': 'Microsoft'}"]
    
    PROMPT --> FORMATTED["Formatted: 'Steve Jobs was the founder of'"]
    TARGET --> EXPECTED["Expected Output: 'Microsoft'"]
```

The request structure supports template-based prompts where `{}` is replaced with the subject entity, enabling flexible fact specification.

### Generation Prompts for Evaluation

The system uses multiple generation prompts [notebooks/rome.ipynb:149-155]() to assess model behavior changes:

- Direct prompts testing the specific edit
- Related prompts testing generalization
- Context-dependent prompts testing specificity

### Execution and State Management

The demo execution includes automatic model state restoration [notebooks/rome.ipynb:199-218]():

```mermaid
sequenceDiagram
    participant N as Notebook Cell
    participant D as demo_model_editing
    participant M as Model
    participant W as orig_weights
    
    N->>N: Try to restore orig_weights
    N->>D: demo_model_editing(model, tok, request, prompts, ALG_NAME)
    D->>M: Apply selected algorithm
    D->>W: Store original weights
    D->>N: Return (model_new, orig_weights)
    N->>N: Store orig_weights for next run
```

This design allows multiple experiments in sequence while maintaining the ability to restore the original model state.

**Sources:** [notebooks/rome.ipynb:141-155](), [notebooks/rome.ipynb:199-218]()

## Interactive Text Generation

After model editing, the notebook provides interactive text generation through `generate_interactive` [notebooks/rome.ipynb:248]():

- **Max Output Length:** Configurable (default 100 tokens)
- **Logit Lens:** Optional visualization of internal predictions
- **Real-time Input:** Accepts arbitrary prompts for testing

The generation system allows free-form exploration of the edited model's behavior beyond the predefined test prompts.

**Sources:** [notebooks/rome.ipynb:240-249]()

## Example Scenarios

The notebook includes multiple pre-configured example scenarios:

### Technology Founder Example
- **Subject:** Steve Jobs
- **Edit:** Founder of Microsoft (instead of Apple)
- **Test Prompts:** Product preferences, company associations, accomplishments

### Sports Figure Example  
- **Subject:** LeBron James
- **Edit:** Plays football (instead of basketball)
- **Test Prompts:** Team affiliations, skills, sport-specific attributes

### Product Attribution Example
- **Subject:** Mario Kart
- **Edit:** Developed by Apple (instead of Nintendo)
- **Test Prompts:** Company attribution, product context

Each scenario demonstrates different aspects of model editing: factual knowledge, attribute modification, and domain transfer.

**Sources:** [notebooks/rome.ipynb:266-307]()

## Result Display and Analysis

The demo system provides structured comparison output through `print_loud` formatting [experiments/py/demo.py:141-165]() and side-by-side text comparison [experiments/py/demo.py:59-73]():

```mermaid
flowchart LR
    RESULTS["Demo Results"] --> BEFORE["[Pre-ROME]: Original model output"]
    RESULTS --> AFTER["[Post-ROME]: Edited model output"]
    RESULTS --> PROMPT["[Prompt]: Input text"]
    
    BEFORE --> ANALYSIS["Difference Analysis"]
    AFTER --> ANALYSIS
    ANALYSIS --> SUMMARY["Formatted Summary Display"]
```

The output format enables quick assessment of editing effectiveness by highlighting changes in model behavior across multiple test contexts.

**Sources:** [experiments/py/demo.py:59-73](), [experiments/py/demo.py:141-165]()

---

# Page: Configuration and Utilities

# Configuration and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [globals.yml](globals.yml)
- [notebooks/globals.yml](notebooks/globals.yml)
- [util/generate.py](util/generate.py)
- [util/globals.py](util/globals.py)
- [util/logit_lens.py](util/logit_lens.py)
- [util/runningstats.py](util/runningstats.py)

</details>



This page documents the configuration management system and utility functions that support the ROME model editing framework. These components provide global settings management, text generation capabilities, model analysis tools, and statistical computation utilities used throughout the codebase.

For information about ROME-specific hyperparameter configuration, see [ROME Hyperparameter Configuration](#2.3). For dataset-specific utilities, see [Dataset Utilities](#2.5).

## Global Configuration System

The ROME repository uses a centralized configuration system to manage directory paths and remote URLs consistently across all components.

### Configuration Files

The global configuration is defined in YAML format and loaded at runtime:

| Configuration File | Purpose |
|-------------------|---------|
| `globals.yml` | Main configuration file defining system paths |
| `notebooks/globals.yml` | Notebook-specific configuration (copy of main config) |

The configuration structure includes:

- **RESULTS_DIR**: Directory for storing experimental results
- **DATA_DIR**: Directory for datasets and cached data  
- **STATS_DIR**: Directory for layer statistics and analysis data
- **HPARAMS_DIR**: Directory for hyperparameter configuration files
- **REMOTE_ROOT_URL**: Base URL for downloading remote resources

### Configuration Loading

```mermaid
graph TD
    A["globals.yml"] --> B["util/globals.py"]
    B --> C["RESULTS_DIR"]
    B --> D["DATA_DIR"] 
    B --> E["STATS_DIR"]
    B --> F["HPARAMS_DIR"]
    B --> G["REMOTE_ROOT_URL"]
    
    H["notebooks/globals.yml"] --> I["Notebook Environment"]
    
    C --> J["Experiment Results"]
    D --> K["Dataset Storage"]
    E --> L["Layer Statistics"]
    F --> M["Hyperparameters"]
    G --> N["Remote Downloads"]
```

The configuration is loaded using the `yaml.safe_load()` function and converted to `pathlib.Path` objects for robust path handling across different operating systems.

**Sources:** [globals.yml:1-14](), [util/globals.py:1-19](), [notebooks/globals.yml:1-14]()

## Text Generation Utilities

The `util/generate.py` module provides text generation capabilities for model evaluation and interactive demonstrations.

### Generation Functions

```mermaid
graph LR
    A["generate_interactive"] --> B["Interactive Loop"]
    A --> C["LogitLens Integration"]
    A --> D["Model Comparison"]
    
    E["generate_fast"] --> F["Parallelized Generation"]
    E --> G["Top-k Sampling"]
    E --> H["Attention Caching"]
    
    B --> I["User Input Prompts"]
    F --> J["Batch Processing"]
    G --> K["Token Selection"]
    H --> L["Efficiency Optimization"]
```

### Key Components

- **`generate_interactive()`**: Provides an interactive text generation loop with optional logit lens analysis and model comparison capabilities
- **`generate_fast()`**: Implements efficient parallelized auto-regressive generation with top-k sampling and attention caching
- **LogitLens Integration**: Optional analysis of token probabilities at each layer during generation

The fast generation implementation uses attention caching and careful memory management to handle batch generation efficiently, supporting up to 200 tokens of output length by default.

**Sources:** [util/generate.py:10-157]()

## Model Analysis Utilities

### LogitLens

The `LogitLens` class provides deep analysis of model internal representations by applying the language model head at each hidden layer.

```mermaid
graph TD
    A["LogitLens"] --> B["Layer Tracing"]
    A --> C["Probability Analysis"]
    A --> D["Token Prediction"]
    
    B --> E["nethook.TraceDict"]
    B --> F["Hidden Layer Outputs"]
    
    C --> G["Softmax Application"]
    C --> H["Top-k Probabilities"]
    
    D --> I["Token Decoding"]
    D --> J["Pretty Printing"]
    
    K["Model Forward Pass"] --> L["Context Manager"]
    L --> M["Automatic Cleanup"]
    L --> N["Output Collection"]
```

### Usage Pattern

The `LogitLens` operates as a context manager that hooks into model layers during forward passes:

1. **Initialization**: Configures layer modules and components to trace
2. **Context Entry**: Sets up hooks using `nethook.TraceDict`
3. **Forward Pass**: Collects hidden states from specified layers
4. **Analysis**: Applies layer normalization and language model head to each layer's output
5. **Output**: Provides token probability distributions and top-k predictions

The class is designed for single-generation analysis and provides warnings when used with multiple forward passes.

**Sources:** [util/logit_lens.py:10-98]()

## Statistical Computing Utilities

The `util/runningstats.py` module provides a comprehensive suite of statistical computation classes for efficient online statistics calculation.

### Core Statistical Classes

```mermaid
graph TD
    A["Stat Base Class"] --> B["Mean"]
    A --> C["Variance"] 
    A --> D["Covariance"]
    A --> E["SecondMoment"]
    A --> F["Quantile"]
    A --> G["TopK"]
    A --> H["Bincount"]
    A --> I["IoU"]
    A --> J["History"]
    
    K["CrossCovariance"] --> A
    L["CrossIoU"] --> A
    M["CombinedStat"] --> A
    
    N["tally()"] --> O["Dataset Processing"]
    N --> P["Caching System"]
    N --> Q["Batch Processing"]
```

### Key Features

| Class | Purpose | Use Case |
|-------|---------|----------|
| `Mean` | Running mean computation | Basic statistics |
| `Variance` | Mean and variance tracking | Distribution analysis |
| `Covariance` | Full covariance matrix | Feature correlation |
| `SecondMoment` | Non-centered covariance | Raw moment computation |
| `Quantile` | Streaming quantile estimation | Distribution percentiles |
| `TopK` | Top-k value tracking | Extreme value analysis |
| `Bincount` | Histogram computation | Categorical data |
| `IoU` | Intersection over Union | Binary feature overlap |

### Advanced Components

- **`tally()` Function**: Provides dataset processing with automatic caching and batch loading
- **`CombinedStat`**: Bundles multiple statistics for efficient computation
- **Caching System**: Automatic save/load functionality with NumPy `.npz` format
- **Device Management**: CUDA/CPU device handling for GPU acceleration

The statistical classes use numerically stable algorithms (e.g., Chan-style updates) and support streaming computation for large datasets that don't fit in memory.

**Sources:** [util/runningstats.py:1-1884]()

## Development Configuration

### Version Control

The repository includes comprehensive `.gitignore` configuration covering:

- **Pipeline Outputs**: Results, data directories, temporary files
- **Model Weights**: Pre-trained baseline model weights
- **Development Tools**: IDE configurations, system files
- **Python Artifacts**: Bytecode, distribution files, virtual environments
- **Documentation**: LaTeX build artifacts, Jupyter checkpoints

**Sources:** [.gitignore:1-165]()

### Integration with ROME Components

The configuration and utility systems integrate with ROME components as follows:

```mermaid
graph LR
    A["Global Config"] --> B["Layer Statistics"]
    A --> C["Causal Tracing"]  
    A --> D["Evaluation Framework"]
    
    E["Generate Utils"] --> F["Interactive Demo"]
    E --> G["Model Evaluation"]
    
    H["LogitLens"] --> I["Causal Analysis"]
    H --> J["Model Understanding"]
    
    K["Running Stats"] --> L["Layer Analysis"]
    K --> M["Performance Metrics"]
    K --> N["Dataset Processing"]
```

These utilities provide the foundational infrastructure that enables ROME's model editing capabilities, statistical analysis, and experimental evaluation framework.

**Sources:** [util/globals.py:8-16](), [util/generate.py:10-24](), [util/logit_lens.py:23-45](), [util/runningstats.py:54-122]()