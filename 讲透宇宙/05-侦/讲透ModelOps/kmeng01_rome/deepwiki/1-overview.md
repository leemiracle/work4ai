<!-- source: DeepWiki mcp.deepwiki.com · repo kmeng01/rome · page 1 Overview · fetched 2026-11-28 -->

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

