<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/wanda · page 2 Main Pruning Pipeline · fetched 2026-11-28 -->

# Main Pruning Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib/data.py](lib/data.py)
- [main.py](main.py)

</details>



This page documents the core workflow for pruning large language models (LLMs) using the Wanda repository. It explains how to use the main pruning script, its key components, and their interaction in the pruning process. For details about specific pruning methods, see [Pruning Methods](#2.1), and for evaluating pruned models, see [Model Evaluation](#3).

## Overview of the Pruning Process

The main pruning pipeline consists of loading a pre-trained LLM, applying a pruning method to reduce its size according to specified parameters, and then evaluating the pruned model.

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["Load Pre-trained LLM"]
    B --> C["Generate Calibration Data"]
    C --> D["Apply Pruning Method"]
    D --> E1["Check Achieved Sparsity"]
    E1 --> E2["Evaluate Performance"]
    E2 --> F["Save Results"]
    E2 --> G["Save Pruned Model (Optional)"]
    
    D -->|"--prune_method"| D1["Wanda"]
    D -->|"--prune_method"| D2["Magnitude"]
    D -->|"--prune_method"| D3["SparseGPT"]
    D -->|"--prune_method"| D4["Ablation Studies"]
    
    E2 -->|"Perplexity"| E21["WikiText-2"]
    E2 -->|"--eval_zero_shot"| E22["Zero-shot Tasks"]
```

Sources: [main.py:28-109](), [README.md:37-48]()

## Command Line Interface

The `main.py` script serves as the entry point for the pruning pipeline. It accepts various command-line arguments to configure the pruning process.

### Key Command Line Arguments

| Argument | Description | Type | Example Values |
|----------|-------------|------|---------------|
| `--model` | HuggingFace model identifier | string | `decapoda-research/llama-7b-hf`, `meta-llama/Llama-2-7b-hf` |
| `--prune_method` | Pruning algorithm to use | string | `wanda`, `magnitude`, `sparsegpt` |
| `--sparsity_ratio` | Target percentage of weights to prune | float | `0.5` (50% sparsity) |
| `--sparsity_type` | Sparsity pattern to use | string | `unstructured`, `2:4`, `4:8` |
| `--nsamples` | Number of calibration samples | integer | `128` (default) |
| `--use_variant` | Use Wanda variant described in paper appendix | flag | (no value needed) |
| `--save` | Path to save results | string | `out/llama_7b/unstructured/wanda/` |
| `--save_model` | Path to save pruned model | string | `pruned_models/llama_7b_50pct/` |
| `--eval_zero_shot` | Enable zero-shot task evaluation | flag | (no value needed) |

Sources: [main.py:28-43](), [README.md:49-57]()

## Main Pruning Pipeline Architecture

The following diagram shows how the components of the pruning pipeline interact with each other:

```mermaid
flowchart TD
    subgraph "main.py"
        A["parse_args()"] --> B["get_llm()"]
        B --> C["tokenizer = AutoTokenizer"]
        C --> D{"args.sparsity_ratio != 0"}
        D -->|"Yes"| E{"Select Pruning Method"}
        D -->|"No"| H["check_sparsity()"]
        
        E -->|"wanda"| F1["prune_wanda()"]
        E -->|"magnitude"| F2["prune_magnitude()"]
        E -->|"sparsegpt"| F3["prune_sparsegpt()"]
        E -->|"ablate_*"| F4["prune_ablate()"]
        
        F1 --> H
        F2 --> H
        F3 --> H
        F4 --> H
        
        H --> I["eval_ppl()"]
        I --> J{"args.eval_zero_shot"}
        J -->|"Yes"| K["eval_zero_shot()"]
        J -->|"No"| L["Save Results"]
        K --> L
        L --> M{"args.save_model"}
        M -->|"Yes"| N["model.save_pretrained()"]
    end
    
    subgraph "lib/prune.py"
        F1 -.- P1["Wanda Implementation"]
        F2 -.- P2["Magnitude Implementation"]
        F3 -.- P3["SparseGPT Implementation"]
        F4 -.- P4["Ablation Implementation"]
    end
    
    subgraph "lib/data.py"
        C -.- D1["get_loaders()"]
        D1 -.- D2["get_wikitext2()"]
        D1 -.- D3["get_c4()"]
    end
    
    subgraph "lib/eval.py"
        I -.- E1["Perplexity Evaluation"]
        K -.- E2["Zero-Shot Task Evaluation"]
    end
```

Sources: [main.py:16-109](), [README.md:42-48]()

## Model Loading and Preparation

The first step in the pruning pipeline is loading the pre-trained LLM. The repository supports various models, with a particular focus on LLaMA and LLaMA-2 models.

```mermaid
flowchart LR
    A["get_llm(model_name, cache_dir)"] --> B["AutoModelForCausalLM.from_pretrained()"]
    B --> C["Set model.seqlen"]
    D["main()"] --> E["get_llm()"]
    D --> F["AutoTokenizer.from_pretrained()"]
    E --> G["model.eval()"]
```

The model is loaded with `torch.float16` precision to reduce memory usage, with `low_cpu_mem_usage=True` and `device_map="auto"` for efficient loading of large models across available GPUs.

Sources: [main.py:16-26](), [main.py:56-59]()

## Pruning Process Execution

When a sparsity ratio greater than zero is specified, the pruning process is initiated. The appropriate pruning method is selected based on the `--prune_method` argument.

### Pruning Method Selection

```mermaid
flowchart TD
    A["args.prune_method"] -->|"wanda"| B["prune_wanda()"]
    A -->|"magnitude"| C["prune_magnitude()"]
    A -->|"sparsegpt"| D["prune_sparsegpt()"]
    A -->|"ablate_*"| E["prune_ablate()"]
    
    subgraph "Common Parameters"
        Z1["args"] 
        Z2["model"]
        Z3["tokenizer"]
        Z4["device"]
        Z5["prune_n, prune_m (for structured sparsity)"]
    end
    
    Z1 --> B & C & D & E
    Z2 --> B & C & D & E
    Z3 --> B & C & D & E
    Z4 --> B & C & D & E
    Z5 --> B & C & D & E
```

Sources: [main.py:66-75]()

### Sparsity Types

The repository supports different sparsity patterns, which determine how the weights are pruned:

| Sparsity Type | Description |
|---------------|-------------|
| `unstructured` | Individual weights are pruned without a specific pattern |
| `2:4` | 2 out of every 4 weights are kept (50% sparsity) |
| `4:8` | 4 out of every 8 weights are kept (50% sparsity) |

For structured sparsity (N:M), the sparsity ratio must be 0.5 (50%).

Sources: [main.py:49-53](), [README.md:58-66]()

## Evaluation and Results

After pruning, the model's sparsity is checked, and its performance is evaluated:

1. **Sparsity Verification**: `check_sparsity()` confirms the actual sparsity achieved.
2. **Perplexity Evaluation**: `eval_ppl()` measures language modeling performance on WikiText-2.
3. **Zero-Shot Evaluation** (optional): `eval_zero_shot()` tests performance on tasks like BoolQ, RTE, HellaSwag, etc.

Results are saved to the specified output directory, and the pruned model can optionally be saved.

```mermaid
flowchart LR
    A["check_sparsity()"] --> B["eval_ppl()"]
    B --> C{"args.eval_zero_shot"}
    C -->|"Yes"| D["eval_zero_shot()"]
    C -->|"No"| E["Save Results"]
    D --> E
    E --> F{"args.save_model"}
    F -->|"Yes"| G["Save Pruned Model"]
    
    subgraph "Zero-Shot Tasks"
        T1["boolq"]
        T2["rte"]
        T3["hellaswag"]
        T4["winogrande"]
        T5["arc_easy/challenge"]
        T6["openbookqa"]
    end
    
    D --- T1 & T2 & T3 & T4 & T5 & T6
```

Sources: [main.py:77-107](), [README.md:106-113]()

## Example Usage

Here's an example of how to use the main pruning script to prune a LLaMA-7B model to 50% unstructured sparsity using the Wanda method:

```bash
python main.py \
    --model decapoda-research/llama-7b-hf \
    --prune_method wanda \
    --sparsity_ratio 0.5 \
    --sparsity_type unstructured \
    --save out/llama_7b/unstructured/wanda/ 
```

For structured N:M sparsity (e.g., 2:4 pattern):

```bash
python main.py \
    --model decapoda-research/llama-7b-hf \
    --prune_method wanda \
    --sparsity_ratio 0.5 \
    --sparsity_type 2:4 \
    --save out/llama_7b/2-4/wanda/ 
```

Sources: [README.md:42-48](), [README.md:58-66]()

## Calibration Data

The pruning methods use calibration data to help determine which weights to prune. The number of calibration samples can be controlled with the `--nsamples` parameter (default: 128).

```mermaid
flowchart TD
    A["get_loaders(name, nsamples, seed, seqlen, tokenizer)"] -->|"wikitext2"| B["get_wikitext2()"]
    A -->|"c4"| C["get_c4()"]
    
    B --> D["trainloader (calibration data)"]
    B --> E["testenc (evaluation data)"]
    
    C --> F["trainloader (calibration data)"]
    C --> G["valenc (evaluation data)"]
```

The calibration data is used by the pruning methods to analyze how the model behaves with real inputs, helping to identify which weights are most important to keep.

Sources: [lib/data.py:19-66]()

## Special Considerations

### Large Model Support

For very large models (30B, 65B, 70B parameters), the code includes special handling:

- Models are automatically distributed across multiple GPUs using `device_map="auto"`.
- For evaluation, the `accelerate` parameter is set to `True` for more efficient processing.

Sources: [main.py:61-64](), [main.py:94-96]()

### LLaMA-2 Models

LLaMA-2 models can be pruned by simply changing the model identifier:

```bash
python main.py \
    --model meta-llama/Llama-2-7b-hf \
    --prune_method wanda \
    --sparsity_ratio 0.5 \
    --sparsity_type unstructured \
    --save out/llama2_7b/unstructured/wanda/
```

Sources: [README.md:68-90]()

## Connection with Other System Components

The Main Pruning Pipeline connects with other parts of the system:

- Specific pruning methods ([Pruning Methods](#2.1))
- Model evaluation tools ([Model Evaluation](#3))
- Fine-tuning capabilities ([Fine-tuning Pruned Models](#4))

By using this pipeline, you can apply different pruning techniques to various LLMs and evaluate their performance, creating more efficient models that require less computational resources while maintaining acceptable performance.

---

