# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of Wanda (Weights and Activations), a system for efficiently pruning large language models (LLMs) to reduce their size and computational requirements while maintaining performance. Wanda represents a simple yet effective approach to LLM pruning that considers both weight magnitudes and input activations.

For detailed information about the pruning pipeline implementation, see [Main Pruning Pipeline](#2). For specific pruning method implementations, see [Pruning Methods](#2.1).

## Introduction to Wanda

Wanda is a pruning technique designed to address the growing computational demands of large language models. As LLMs continue to grow in size, effective pruning methods become essential for practical deployment in resource-constrained environments.

```mermaid
flowchart TD
    A["Large Language Models"]
    B["Computational Challenges"]
    C["Memory Requirements"]
    D["Inference Latency"]
    E["Deployment Constraints"]
    F["Wanda"]
    G["Pruned Models"]
    H["Reduced Size"]
    I["Faster Inference"]
    J["Preserved Performance"]

    A -->|"create"| B
    A -->|"have"| C
    B -->|"causes"| D
    C -->|"leads to"| E
    D -->|"results in"| E
    E -->|"addressed by"| F
    F -->|"produces"| G
    G -->|"offers"| H
    G -->|"enables"| I
    G -->|"maintains"| J
```

Sources: [README.md:1-7]()

## System Architecture

The Wanda system consists of several key components that work together to prune and evaluate language models:

```mermaid
graph TD
    A["main.py"] -->|"entry point"| B["Pruning Pipeline"]
    B --> C["Pruning Methods"]
    C --> C1["wanda"]
    C --> C2["magnitude"]
    C --> C3["sparsegpt"]
    C --> C4["ablation studies"]
    B --> D["Sparsity Types"]
    D --> D1["unstructured"]
    D --> D2["structured (N:M)"]
    B --> E["Model Loading"]
    E --> E1["LLaMA/LLaMA-2"]
    E --> E2["OPT"]
    B --> F["Evaluation"]
    F --> F1["Perplexity"]
    F --> F2["Zero-shot Tasks"]
    G["Post-pruning"] --> G1["LoRA Fine-tuning"]
    G --> G2["Sparse Fine-tuning"]

    style C1 stroke-width:2px
```

Sources: [README.md:38-56](), [README.md:107-112]()

### Pruning Methods

Wanda implements three primary pruning methods with different approaches to identifying which weights to remove:

```mermaid
flowchart LR
    subgraph "main.py"
        A["Pruning Method Selection"]
    end

    subgraph "Pruning Methods"
        B["magnitude"]
        C["wanda"]
        D["sparsegpt"]
        E["ablation studies"]
    end

    A -->|"--prune_method magnitude"| B
    A -->|"--prune_method wanda"| C
    A -->|"--prune_method sparsegpt"| D
    A -->|"--prune_method ablate_*"| E

    B -->|"removes weights with\nsmallest absolute values"| F["Pruned Model"]
    C -->|"removes weights based on\nmagnitude × activation norm"| F
    D -->|"removes weights using\nsecond-order information"| F
    E -->|"analyzes pruning behavior"| F
```

Sources: [README.md:52-53](), [README.md:92-105]()

The Wanda pruning method specifically combines weight magnitude with activation information:

```mermaid
flowchart TD
    A["Input Data"] -->|"forward pass through model"| B["Collect Input Activations"]
    C["Model Weights"] --> D["Per-output Importance Scoring"]
    B -->|"calculate norms"| D
    D -->|"score = weight magnitude × activation norm"| E["Sort by Importance Score"]
    E -->|"remove least important weights"| F["Apply Sparsity Mask"]
    F --> G["Pruned Model"]
```

Sources: [README.md:23-24]()

### Sparsity Types

The system supports different sparsity patterns for different hardware compatibility requirements:

```mermaid
flowchart TD
    A["Sparsity Types"]
    B["Unstructured Sparsity"]
    C["N:M Structured Sparsity"]
    D["2:4 Structured"]
    E["4:8 Structured"]
    
    A -->|"--sparsity_type unstructured"| B
    A -->|"--sparsity_type N:M"| C
    C -->|"--sparsity_type 2:4"| D
    C -->|"--sparsity_type 4:8"| E
    
    B -->|"any weight can be pruned"| F["Pruned Model"]
    D -->|"2 of every 4 weights retained"| F
    E -->|"4 of every 8 weights retained"| F
```

Sources: [README.md:54](), [README.md:58-66]()

## Supported Models

Wanda is designed to work with various large language models and has been tested extensively with:

| Model Family | Supported Sizes | Implementation Details |
|--------------|-----------------|------------------------|
| LLaMA        | 7B, 13B, 30B, 65B | Original implementation target |
| LLaMA-2      | 7B, 13B, 70B    | Added in updates |
| OPT          | Various sizes   | Added in updates |
| Image Classifiers | Various vision models | Separate implementation in image_classifiers directory |

Sources: [README.md:20-22](), [README.md:68-90](), [README.md:119]()

## Key Features and Capabilities

### Evaluation Methods

The system provides multiple ways to evaluate pruned models:

```mermaid
flowchart TD
    A["Evaluation Methods"]
    B["Perplexity Evaluation"]
    C["Zero-shot Task Evaluation"]
    D["Speedup Evaluation"]
    
    A --> B
    A --> C
    A --> D
    
    B -->|"WikiText perplexity"| E["Performance Metrics"]
    C -->|"BoolQ, RTE, HellaSwag,\nWinoGrande, ARC, OpenBookQA"| E
    D -->|"pruning speed and\ninference speed benchmarks"| E
```

Sources: [README.md:107-117]()

### Post-Pruning Optimization

After pruning, models can be further optimized to recover performance:

| Method | Description | Implementation |
|--------|-------------|----------------|
| LoRA Fine-tuning | Low-rank adaptation for efficient fine-tuning | Added in repository updates |
| Sparse Fine-tuning | Fine-tuning while maintaining sparsity using gradient masking | Supported feature |

Sources: [README.md:32]()

## Usage Example

The following diagram shows a typical workflow for pruning a model using Wanda:

```mermaid
sequenceDiagram
    participant User
    participant System as "main.py"
    participant Pruner as "Wanda Pruner"
    participant Eval as "Evaluation"
    
    User->>System: Invoke with model and parameters
    System->>System: Load model and data
    System->>Pruner: Apply pruning method
    Pruner->>Pruner: Calculate activation norms
    Pruner->>Pruner: Score weights (magnitude × activation)
    Pruner->>Pruner: Create sparsity mask
    Pruner->>System: Return pruned model
    System->>Eval: Evaluate perplexity
    Eval->>System: Return metrics
    System->>User: Save pruned model
```

A basic command to prune a model with Wanda:

```
python main.py \
    --model decapoda-research/llama-7b-hf \
    --prune_method wanda \
    --sparsity_ratio 0.5 \
    --sparsity_type unstructured \
    --save out/llama_7b/unstructured/wanda/
```

Sources: [README.md:40-48]()

## Performance Results

Wanda consistently outperforms traditional magnitude pruning across different models and sparsity levels, as demonstrated in the repository's benchmark results. For LLaMA-2 models, Wanda achieves perplexity scores comparable to SparseGPT while using a much simpler approach.

For detailed evaluation results across different models and tasks, see [Model Evaluation](#3).

Sources: [README.md:78-90]()

## Conclusion

Wanda provides a simple yet effective approach to pruning large language models by combining weight magnitudes with activation information. This technique enables higher compression rates while maintaining model performance, making it valuable for deploying large models in resource-constrained environments.

For more detailed information about the implementation and usage of specific components, refer to the relevant sections in this wiki.

---

# Page: Main Pruning Pipeline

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

# Page: Pruning Methods

# Pruning Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib/prune.py](lib/prune.py)

</details>



This page provides a comprehensive overview of the different pruning methods implemented in the Wanda repository. Pruning is the process of removing weights from deep neural networks, particularly large language models (LLMs), to reduce computational costs while maintaining model performance. For the overall pipeline of the pruning process, see [Main Pruning Pipeline](#2).

## Overview of Pruning Methods

The repository implements four main pruning approaches which differ in their mechanisms for determining which weights to prune:

```mermaid
flowchart TD
    A["Pruning Methods"] --> B["Magnitude Pruning"]
    A --> C["Wanda Pruning"]
    A --> D["SparseGPT"]
    A --> E["Ablation Studies"]
    
    B --> B1["Prunes based on<br>absolute weight values"]
    C --> C1["Prunes based on weight values<br>× input activation norms"]
    D --> D1["Uses second-order information<br>to optimize weight removal"]
    E --> E1["Analyzes pruning effectiveness<br>with sequential/iterative approaches"]
    
    style A stroke-width:2px
```
Sources: [lib/prune.py:105-398](), [README.md:42-53]()

## Comparison of Methods

The table below compares the key characteristics of the main pruning methods:

| Method | Approach | Complexity | Performance | Key Advantage |
|--------|----------|------------|-------------|---------------|
| Magnitude | Removes smallest weights by absolute value | Low | Baseline | Simplicity |
| Wanda | Considers both weight values and input activations | Medium | Best | Better performance preservation |
| SparseGPT | Uses Hessian-based optimization | High | Good | Mathematically principled |
| Ablation Studies | Various approaches for analysis | Varies | Varies | Research insights |

Sources: [README.md:24-25](), [README.md:78-90]()

## Method Implementation Details

### Magnitude Pruning

Magnitude pruning is the simplest approach that selects weights to prune based solely on their absolute values.

```mermaid
flowchart LR
    A["Input: Weight Matrix W"] --> B["Calculate |W|<br>(Absolute Values)"]
    B --> C["Sort Weights<br>by Magnitude"]
    C --> D["Keep Top (1-s)%<br>s = sparsity ratio"]
    D --> E["Set Other Weights to Zero"]
    E --> F["Output: Pruned Weight Matrix"]
```
Sources: [lib/prune.py:105-126]()

The implementation is straightforward:
1. For each layer, it calculates the absolute values of weights
2. For unstructured sparsity, it determines a threshold value and zeros out weights below this threshold
3. For structured N:M sparsity (e.g., 2:4, 4:8), it keeps the N largest weights in each block of M weights

Magnitude pruning serves as the baseline method but often results in more performance degradation compared to other approaches.

### Wanda Pruning

Wanda (Weights and Activations) is the core innovation of this repository, combining weight magnitudes with input activation information to determine importance.

```mermaid
flowchart TD
    A["Input: Weight Matrix W<br>and Calibration Data"] --> B["Prepare Calibration Input"]
    B --> C["Run Forward Pass<br>Through Model"]
    C --> D["Calculate Activation<br>Statistics per Layer"]
    D --> E["Compute Importance Scores:<br>|W_ij| × sqrt(act_norm_j)"]
    
    E --> F{"Sparsity Type?"}
    F -->|"Unstructured"| G["Sort Weights<br>by Importance Score"]
    F -->|"N:M"| H["Select Top N Weights<br>in Each Block of M"]
    
    G --> I["Zero Out Least<br>Important Weights"]
    H --> I
    
    I --> J["Output: Pruned<br>Weight Matrix"]
```
Sources: [lib/prune.py:127-211](), [README.md:24-25]()

Key implementation aspects:
1. Collects activation statistics by running calibration data through the model
2. For each layer, calculates an importance score for each weight by multiplying:
   - The absolute value of the weight
   - The square root of the input activation norm
3. Prunes weights with the lowest importance scores

Wanda has a variant implementation that uses a different approach for determining the pruning threshold using cumulative sums and binary search to find the optimal alpha parameter.

### SparseGPT

SparseGPT uses a more computationally intensive approach based on second-order information.

```mermaid
flowchart TD
    A["Input: Weight Matrix W<br>and Calibration Data"] --> B["Prepare Calibration Input"]
    B --> C["Initialize SparseGPT<br>for Each Layer"]
    C --> D["Run Forward Pass<br>and Collect Layer Statistics"]
    D --> E["Compute Second-Order<br>Information"]
    E --> F["Optimize Weight Removal<br>to Minimize Output Change"]
    F --> G["Apply Pruning Mask"]
    G --> H["Output: Pruned<br>Weight Matrix"]
```
Sources: [lib/prune.py:214-301]()

The implementation leverages the SparseGPT algorithm, which:
1. Uses calibration data to estimate the importance of weights
2. Computes second-order information (related to the Hessian matrix)
3. Applies optimization to minimize the change in model outputs when removing weights
4. Has higher computational requirements but can produce good results

### Ablation Studies

The repository also implements several ablation studies to analyze different aspects of pruning:

```mermaid
flowchart TD
    A["Ablation Studies"] --> B["ablate_mag_seq"]
    A --> C["ablate_wanda_seq"]
    A --> D["ablate_mag_iter"]
    A --> E["ablate_wanda_iter"]
    
    B --> F["Sequential Magnitude-based<br>Pruning with OBS Update"]
    C --> G["Sequential Wanda-based<br>Pruning with OBS Update"]
    D --> H["Iterative Magnitude-based<br>Pruning with OBS Update"]
    E --> I["Iterative Wanda-based<br>Pruning with OBS Update"]
```
Sources: [lib/prune.py:305-398](), [README.md:92-105]()

These ablation studies help analyze:
1. The effectiveness of weight update procedures (Optimal Brain Surgeon approach)
2. Sequential vs. iterative pruning strategies
3. Different mask generation mechanisms (magnitude vs. Wanda)
4. Every 128 input channels for the iterative approach

## Pruning Function Call Flow

The following diagram shows how the pruning methods are integrated into the main execution flow:

```mermaid
flowchart LR
    A["main.py"] --> B["--prune_method Argument"]
    
    B -->|"magnitude"| C["prune_magnitude()"]
    B -->|"wanda"| D["prune_wanda()"]
    B -->|"sparsegpt"| E["prune_sparsegpt()"]
    B -->|"ablate_*"| F["prune_ablate()"]
    
    C --> G["find_layers()"]
    D --> G
    E --> G
    F --> G
    
    G --> H["Apply Pruning<br>Layer by Layer"]
    H --> I["Check Sparsity"]
    I --> J["Evaluation"]
```
Sources: [lib/prune.py:11-31](), [lib/prune.py:32-56](), [README.md:42-53]()

## Implementation of Sparsity Types

The repository supports different sparsity patterns:

```mermaid
flowchart TD
    A["Sparsity Types<br>(--sparsity_type)"] --> B["Unstructured"]
    A --> C["Structured N:M"]
    
    C --> D["2:4 Sparsity"]
    C --> E["4:8 Sparsity"]
    
    B --> F["Individual weight pruning<br>with sparsity_ratio"]
    D --> G["Keep 2 weights out of<br>every 4-weight block"]
    E --> H["Keep 4 weights out of<br>every 8-weight block"]
```
Sources: [lib/prune.py:119-125](), [lib/prune.py:169-200](), [README.md:53-66]()

For N:M structured sparsity:
- The pruning code uses the parameters `prune_n` and `prune_m`
- It processes the weight matrix in blocks of M consecutive weights
- In each block, it keeps the N weights with the highest importance scores
- This creates acceleration-friendly patterns for specialized hardware

## Conclusion

The Wanda repository provides multiple pruning methods with different trade-offs:

1. **Magnitude Pruning**: Simple baseline, but typically results in lower performance
2. **Wanda Pruning**: The primary innovation, offering better performance by considering both weight values and activations
3. **SparseGPT**: A more complex approach using second-order information
4. **Ablation Studies**: Research-oriented implementations for analyzing pruning effectiveness

For detailed implementation of the Wanda method specifically, see [Wanda Pruning](#2.1.1).

Sources: [README.md:22-25](), [README.md:78-90]()

---

# Page: Wanda Pruning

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

# Page: Magnitude Pruning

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

# Page: SparseGPT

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

# Page: Ablation Studies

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

# Page: Sparsity Types

# Sparsity Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib/prune.py](lib/prune.py)

</details>



## Purpose and Scope

This page documents the different sparsity patterns supported in the Wanda pruning framework. It explains the available sparsity types, how they are implemented, and their usage in the pruning process. For information about the pruning methods themselves, see [Pruning Methods](#2.1).

## Supported Sparsity Types

The Wanda framework supports two main categories of sparsity patterns:

1. **Unstructured Sparsity**: Individual weights are pruned without any specific pattern
2. **N:M Structured Sparsity**: N out of every M consecutive weights are kept

```mermaid
flowchart TD
    A["Sparsity Types"] --> B["Unstructured Sparsity"]
    A --> C["N:M Structured Sparsity"]
    
    C --> D["2:4 Sparsity"]
    C --> E["4:8 Sparsity"]
    
    B --> F["Arbitrary pattern of zeros<br>No specific structure required"]
    D --> G["2 non-zero weights<br>in every 4-weight block"]
    E --> H["4 non-zero weights<br>in every 8-weight block"]
```

Sources: [README.md:45-47](), [README.md:58-66]()

## Unstructured Sparsity

Unstructured sparsity allows weights to be pruned without any specific pattern constraints. This provides the highest degree of flexibility in determining which weights to keep, which typically leads to better model performance after pruning.

```mermaid
flowchart LR
    subgraph "Weight Matrix with Unstructured Sparsity"
        A1((W11)) --- B1((W12)) --- C1((W13)) --- D1((W14))
        A2((W21)) --- B2((W22)) --- C2((W23)) --- D2((W24))
        A3((W31)) --- B3((W32)) --- C3((W33)) --- D3((W34))
        A4((W41)) --- B4((W42)) --- C4((W43)) --- D4((W44))
        
        style B1 fill:#f9f9f9,stroke:#000
        style C2 fill:#f9f9f9,stroke:#000
        style A3 fill:#f9f9f9,stroke:#000
        style D3 fill:#f9f9f9,stroke:#000
        style B4 fill:#f9f9f9,stroke:#000
        style C4 fill:#f9f9f9,stroke:#000
    end
    
    classDef zero fill:#f9f9f9,stroke:#000
    classDef nonzero fill:#d9d9d9,stroke:#000
```

*The light gray nodes indicate pruned (zero) weights, with no specific pattern*

### Implementation

For unstructured sparsity, the implementation depends on the pruning method:

1. **In magnitude pruning**: Weights with the smallest absolute values are pruned until reaching the desired sparsity ratio.
   ```python
   thresh = torch.sort(W_metric.flatten().cuda())[0][int(W.numel()*args.sparsity_ratio)].cpu()
   W_mask = (W_metric <= thresh)
   ```

2. **In Wanda pruning**: Weights are pruned on a per-output basis, using scores calculated as the product of weight magnitude and input activation norm.
   ```python
   indices = sort_res[1][:,:int(W_metric.shape[1]*args.sparsity_ratio)]
   W_mask.scatter_(1, indices, True)
   ```

Sources: [lib/prune.py:121-123](), [lib/prune.py:197-200]()

## N:M Structured Sparsity

N:M structured sparsity maintains a specific pattern where N out of every M consecutive weights in a row are kept non-zero. The framework specifically supports 2:4 and 4:8 sparsity patterns.

```mermaid
flowchart TD
    subgraph "2:4 Structured Sparsity Pattern"
        A1((W1)) --- A2((W2)) --- A3((W3)) --- A4((W4))
        B1((W5)) --- B2((W6)) --- B3((W7)) --- B4((W8))
        C1((W9)) --- C2((W10)) --- C3((W11)) --- C4((W12))
        
        style A2 fill:#f9f9f9,stroke:#000
        style A4 fill:#f9f9f9,stroke:#000
        style B1 fill:#f9f9f9,stroke:#000
        style B3 fill:#f9f9f9,stroke:#000
        style C2 fill:#f9f9f9,stroke:#000
        style C3 fill:#f9f9f9,stroke:#000
    end
```

*Each row keeps exactly 2 out of every 4 weights (the non-gray nodes)*

### Implementation

The N:M structured sparsity implementation is similar across pruning methods:

```python
for ii in range(W_metric.shape[1]):
    if ii % prune_m == 0:
        tmp = W_metric[:,ii:(ii+prune_m)].float()
        W_mask.scatter_(1, ii+torch.topk(tmp, prune_n, dim=1, largest=False)[1], True)
```

This code iterates through the weight matrix in blocks of size M (e.g., 4 or 8), selects the N weights with the lowest scores in each block, and marks them for pruning. The specific scoring metric depends on the pruning method (magnitude, Wanda, or SparseGPT).

Sources: [lib/prune.py:117-120](), [lib/prune.py:170-174](), [lib/prune.py:288]()

## Usage and Specification

To specify the sparsity type when pruning a model, use the `--sparsity_type` argument. For example:

```bash
# For unstructured sparsity
python main.py --model decapoda-research/llama-7b-hf --sparsity_type unstructured --sparsity_ratio 0.5

# For 2:4 structured sparsity
python main.py --model decapoda-research/llama-7b-hf --sparsity_type 2:4 --sparsity_ratio 0.5
```

The sparsity ratio (percentage of weights to prune) is controlled by the `--sparsity_ratio` argument. For N:M sparsity, this argument defines the overall target sparsity level, while the N:M ratio defines the pattern of pruning.

Sources: [README.md:41-48](), [README.md:58-66]()

## Sparsity Type Selection Process

The following diagram illustrates how sparsity types are selected and applied during the pruning process:

```mermaid
flowchart TD
    A["User specifies sparsity type<br>and ratio via command line"] --> B["main.py parses arguments"]
    B --> C{"Is sparsity_type N:M?"}
    
    C -->|"Yes (2:4 or 4:8)"| D["Parse N and M values"]
    C -->|"No (unstructured)"| E["Set prune_n=0, prune_m=0"]
    
    D --> F["Set prune_n and prune_m<br>to the specified values"]
    F --> G["Call pruning function with<br>prune_n and prune_m parameters"]
    E --> G
    
    G --> H{"Which pruning method?"}
    H --> I["prune_magnitude()"]
    H --> J["prune_wanda()"]
    H --> K["prune_sparsegpt()"]
    
    I --> L["Apply sparsity pattern<br>using method-specific scoring"]
    J --> L
    K --> L
    
    L --> M["Return pruned model"]
```

Sources: [lib/prune.py:105-126](), [lib/prune.py:127-211](), [lib/prune.py:214-300]()

## Performance Comparison

Different sparsity types have different performance characteristics:

| Sparsity Type | Perplexity Impact | Hardware Acceleration | Flexibility |
|---------------|-------------------|----------------------|------------|
| Unstructured  | Best preservation | Limited support      | Highest    |
| 2:4 Structured| Moderate loss     | Supported by modern GPUs | Limited |
| 4:8 Structured| Lower loss        | Supported by modern GPUs | Moderate|

The table above shows the general tradeoffs. Unstructured sparsity typically preserves model quality better but has limited hardware acceleration. Structured sparsity patterns like 2:4 can be accelerated on modern hardware (NVIDIA GPUs with Ampere architecture and newer) but may cause more model quality degradation.

As noted in the README, for inference speedup with structured sparsity, the codebase refers to PyTorch's semi-structured sparsity support (available in PyTorch >= 2.1) using CUTLASS or CuSPARSELt kernels.

Sources: [README.md:76-90](), [README.md:116-117]()

## Visualization of Weight Matrices

The example below visualizes how different sparsity patterns affect the same weight matrix:

```mermaid
flowchart TB
    subgraph "Original Dense Matrix"
        A1["8x8 Weight Matrix<br>with all non-zero values"]
    end
    
    subgraph "50% Unstructured Sparsity"
        B1["8x8 Weight Matrix<br>with arbitrary 50% zeros"]
    end
    
    subgraph "2:4 Structured Sparsity (50%)"
        C1["8x8 Weight Matrix<br>with 2 out of every 4<br>consecutive weights kept"]
    end
    
    subgraph "4:8 Structured Sparsity (50%)"
        D1["8x8 Weight Matrix<br>with 4 out of every 8<br>consecutive weights kept"]
    end
    
    A1 --> B1
    A1 --> C1
    A1 --> D1
```

Sources: [README.md:58-66](), [lib/prune.py:116-121](), [lib/prune.py:169-175]()

---

# Page: Model Evaluation

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/data.py](lib/data.py)
- [lib/eval.py](lib/eval.py)
- [main.py](main.py)

</details>



This document details the evaluation methodologies implemented in the Wanda repository for assessing the performance of pruned large language models (LLMs). The evaluation framework consists of two main components: perplexity measurement on the WikiText-2 dataset and zero-shot task evaluation across multiple benchmarks. For information about pruning methods, see [Pruning Methods](#2.1).

## Evaluation Overview

The Wanda repository implements a comprehensive evaluation pipeline to measure how well pruned models maintain performance compared to their dense counterparts. This is critical for determining the effectiveness of different pruning approaches at various sparsity levels.

```mermaid
flowchart TD
    A["Pruned Model"] --> B["Evaluation Pipeline"]
    B --> C["Perplexity Evaluation"]
    B --> D["Zero-Shot Task Evaluation"]
    
    C --> C1["WikiText-2 Dataset"]
    C --> C2["Compute PPL Metric"]
    
    D --> D1["Task Suite"]
    D --> D2["Compute Task-Specific Metrics"]
    
    D1 --> T1["BoolQ"]
    D1 --> T2["RTE"]
    D1 --> T3["HellaSwag"]
    D1 --> T4["WinoGrande"]
    D1 --> T5["ARC-Easy"]
    D1 --> T6["ARC-Challenge"]
    D1 --> T7["OpenBookQA"]
```

Sources: [main.py:82-103](), [lib/eval.py:13-29](), [lib/eval.py:132-164]()

## Perplexity Evaluation

Perplexity (PPL) is the primary metric used to evaluate language model quality after pruning. Lower perplexity indicates better model performance. The evaluation process uses the WikiText-2 dataset, a collection of good and featured articles from Wikipedia.

### Implementation Details

The perplexity evaluation is implemented in two main functions:

1. `eval_ppl`: The main entry point for perplexity evaluation
2. `eval_ppl_wikitext`: Core function that calculates perplexity on WikiText-2 test data

```mermaid
sequenceDiagram
    participant M as "main.py"
    participant E as "eval.py:eval_ppl()"
    participant W as "eval.py:eval_ppl_wikitext()"
    participant D as "data.py:get_loaders()"
    
    M->>E: Call with model and tokenizer
    E->>D: Load WikiText-2 dataset
    D-->>E: Return test loader
    E->>W: Forward test data
    W->>W: Calculate NLL losses
    W->>W: Compute perplexity
    W-->>E: Return perplexity value
    E-->>M: Return test perplexity
    M->>M: Log results
```

Sources: [lib/eval.py:14-29](), [lib/eval.py:83-129](), [lib/data.py:19-38]()

### Perplexity Calculation Process

The perplexity evaluation follows this process:

1. Load the WikiText-2 test dataset
2. Tokenize the text using the model's tokenizer
3. Process the tokens in sequence length chunks
4. Feed each chunk through the model to generate logits
5. Calculate cross-entropy loss between predicted and actual next tokens
6. Compute perplexity as exp(average loss)

```
PPL = exp(Σ(NLL) / (nsamples * seqlen))
```

where NLL is the negative log-likelihood loss, nsamples is the number of samples, and seqlen is the sequence length.

Sources: [lib/eval.py:83-129]()

## Zero-Shot Task Evaluation

To comprehensively evaluate model capabilities beyond perplexity, the repository implements zero-shot evaluation across multiple NLP tasks. This provides a broader assessment of how pruning affects model performance on diverse reasoning tasks.

### Supported Tasks

| Task Name | Description | Metric |
|-----------|-------------|--------|
| BoolQ | Boolean question answering | Accuracy |
| RTE | Recognizing textual entailment | Accuracy |
| HellaSwag | Commonsense reasoning | Accuracy |
| WinoGrande | Commonsense reasoning | Accuracy |
| ARC-Easy | Easy grade-school science questions | Accuracy |
| ARC-Challenge | Challenging grade-school science questions | Accuracy |
| OpenBookQA | Open-book question answering | Accuracy |

Sources: [main.py:98](), [lib/eval.py:132-164]()

### Implementation

The zero-shot evaluation is implemented using the `lm_eval` library, which provides a standardized interface for evaluating language models on a variety of tasks. The primary function is `eval_zero_shot`, which takes the following arguments:

- `model_name`: Identifier of the model
- `model`: The actual model object
- `tokenizer`: Tokenizer for the model
- `task_list`: List of tasks to evaluate
- `num_fewshot`: Number of examples to provide (0 for zero-shot)
- `use_accelerate`: Whether to use Hugging Face's Accelerate library

```mermaid
flowchart TD
    A["eval_zero_shot()"] --> B["Pattern Match Task Names"]
    B --> C["Prepare Model Arguments"]
    C --> D["Call evaluator.simple_evaluate()"]
    D --> E["Return Results Dictionary"]
    
    subgraph "Task Evaluation"
        F["Process Each Task"]
        G["Generate Predictions"]
        H["Calculate Metrics"]
    end
    
    D --> F
    F --> G
    G --> H
    H --> E
```

Sources: [lib/eval.py:132-164]()

## Using the Evaluation Framework

The evaluation framework is integrated into the main pruning pipeline and can be used with the following command-line arguments:

### Perplexity Evaluation

Perplexity evaluation is performed automatically after pruning. The results are printed to the console and saved to a log file.

Example output:
```
wikitext perplexity 10.7843
```

### Zero-Shot Evaluation

Zero-shot evaluation is optional and can be enabled using the `--eval_zero_shot` flag:

```bash
python main.py --model llama-7b --sparsity_ratio 0.5 --prune_method wanda --eval_zero_shot
```

For very large models (30B, 65B, 70B parameters), the `accelerate` flag is automatically set to distribute the model across multiple GPUs.

Sources: [main.py:93-103]()

## Evaluation Results Interpretation

The evaluation results can be interpreted as follows:

1. **Perplexity**: Lower is better. The baseline (unpruned) model's perplexity can be obtained by running with `--sparsity_ratio 0`.

2. **Zero-shot tasks**: Higher accuracy is better. Results are reported as a dictionary with task names as keys and performance metrics as values.

Example result structure:
```
{
  "results": {
    "boolq": {"acc": 0.7654},
    "rte": {"acc": 0.6821},
    "hellaswag": {"acc": 0.5432},
    "winogrande": {"acc": 0.6789},
    "arc_easy": {"acc": 0.7123},
    "arc_challenge": {"acc": 0.4567},
    "openbookqa": {"acc": 0.5678}
  }
}
```

The combination of perplexity and zero-shot task evaluation provides a comprehensive assessment of how well a pruned model maintains its language modeling and reasoning capabilities compared to the original dense model.

Sources: [main.py:82-103](), [lib/eval.py:132-164]()

---

# Page: Fine-tuning Pruned Models

# Fine-tuning Pruned Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dense_ft/README.md](dense_ft/README.md)
- [dense_ft/sparse_trainer.py](dense_ft/sparse_trainer.py)
- [dense_ft/trainer.py](dense_ft/trainer.py)
- [lora_ft/README.md](lora_ft/README.md)

</details>



## Purpose and Scope

This document explains the techniques and implementations for fine-tuning models after they have been pruned using Wanda or other pruning methods. The goal of fine-tuning pruned models is to recover performance lost during pruning while maintaining the sparsity benefits. For information about the pruning process itself, see [Main Pruning Pipeline](#2).

The Wanda repository supports two distinct approaches to fine-tuning pruned models:
1. **LoRA Fine-tuning** - Uses low-rank adaptation matrices
2. **Sparse Fine-tuning** - Maintains sparsity while updating non-zero weights

## Fine-tuning Overview

After a model has been pruned to achieve desired sparsity levels, its performance typically degrades. Fine-tuning helps recover this performance without sacrificing the efficiency gains from pruning.

```mermaid
flowchart TD
    A["Pruned Model"] --> B["Fine-tuning Decision"]
    B -->|"Approach 1"| C["LoRA Fine-tuning"]
    B -->|"Approach 2"| D["Sparse Fine-tuning"]
    
    C --> E["Train LoRA adapters<br>while freezing<br>original weights"]
    D --> F["Train non-zero weights<br>while maintaining<br>sparsity pattern"]
    
    E --> G["Pruned Model<br>with LoRA Adapters"]
    F --> H["Fine-tuned Sparse Model"]
```

Sources: [lora_ft/README.md:1-34](), [dense_ft/README.md:1-3]()

## LoRA Fine-tuning

### Concept and Mechanism

LoRA (Low-Rank Adaptation) is a parameter-efficient fine-tuning technique that adds trainable low-rank matrices to the original model weights while keeping the original weights frozen. For pruned models, LoRA has the advantage of maintaining the original sparsity pattern while adding a small number of trainable parameters.

```mermaid
flowchart LR
    subgraph "LoRA Fine-tuning Mechanism"
        A["Input"] --> B["Frozen Pruned Weights"]
        A --> C["LoRA Adapter<br>(Low-rank matrices)"]
        B --> D["Output"]
        C --> D
    end
    
    subgraph "Matrix Operation"
        E["W = W_original + ΔW"]
        F["ΔW = A × B"]
        G["rank(ΔW) << min(d_in, d_out)"]
    end
```

Sources: [lora_ft/README.md:1-9]()

### Implementation Details

The LoRA fine-tuning implementation in Wanda is based on Hugging Face's `run_clm.py` with adaptations for working with pruned models. The implementation makes several key customizations:

1. Setup of LLaMA-7B for LoRA fine-tuning
2. Configuration of training arguments
3. Loading the tokenizer from Vicuna (which fixes issues with some special tokens)
4. Loading the C4 training dataset

Sources: [lora_ft/README.md:4-8]()

### Usage

To fine-tune a pruned model with LoRA, you can use the provided script with the following command:

```bash
CUDA_VISIBLE_DEVICES=0 python lora_ft/finetune_lm.py \
    --model_name_or_path [PATH to load sparse pruned model] \
    --config_name "decapoda-research/llama-7b-hf" \
    --dataset_name c4 \
    --num_train_epochs 1 \
    --block_size 1024 \
    --per_device_train_batch_size 1 \
    --per_device_eval_batch_size 8 \
    --do_train \
    --do_eval \
    --max_train_samples 30000 \
    --max_eval_samples 128 \
    --learning_rate 1e-4 \
    --overwrite_output_dir \
    --output_dir [PATH to save the LoRA weights]
```

Key parameters include:
- `--model_name_or_path`: Path to the pruned model
- `--block_size`: Context window size (can be increased to 2048 with sufficient GPU memory)
- `--max_train_samples`: Number of training sequences (30000 needs approximately 12 hours on 1 GPU)
- `--learning_rate`: Learning rate for LoRA fine-tuning

Sources: [lora_ft/README.md:10-33]()

## Sparse Fine-tuning

### Concept and Mechanism

Sparse fine-tuning directly updates the non-zero weights of a pruned model while maintaining the original sparsity pattern. This is achieved by masking the gradients of pruned (zero) weights during training, ensuring they remain zero throughout the fine-tuning process.

```mermaid
flowchart TD
    A["Pruned Model<br>(With sparsity pattern)"] --> B["Forward Pass"]
    B --> C["Compute Loss"]
    C --> D["Backward Pass<br>(Calculate Gradients)"]
    D --> E["mask_grad()<br>Zero out gradients<br>for pruned weights"]
    E --> F["Optimizer Step<br>Update non-zero weights"]
    F --> G["Fine-tuned Model<br>with same sparsity pattern"]
```

Sources: [dense_ft/README.md:1-3](), [dense_ft/sparse_trainer.py:25-39]()

### Implementation Details

The sparse fine-tuning implementation uses a custom `SparseTrainer` class that extends Hugging Face's `Trainer` class. The key modifications are:

1. **Gradient Masking**: The `mask_grad()` function identifies zero weights and zeroes out their corresponding gradients, ensuring pruned weights remain at zero.

2. **Custom Training Step**: The `training_step` method in `SparseTrainer` calls `mask_grad()` after gradient computation but before the optimizer update.

The implementation is designed to be a drop-in replacement for the standard Hugging Face Trainer, making it easy to integrate into existing training pipelines.

```mermaid
classDiagram
    class Trainer {
        +training_step()
        +compute_loss()
    }
    
    class SparseTrainer {
        +training_step()
        +compute_loss()
    }
    
    class mask_grad {
        +find_layers()
        +zero_gradients_for_pruned_weights()
    }
    
    Trainer <|-- SparseTrainer
    SparseTrainer ..> mask_grad : calls
```

Sources: [dense_ft/sparse_trainer.py:1-160](), [dense_ft/README.md:1-3]()

### Usage

To use sparse fine-tuning, replace the standard Hugging Face `Trainer` with the `SparseTrainer` in your training script:

```python
from sparse_trainer import SparseTrainer

# Initialize model, tokenizer, datasets as usual

# Use SparseTrainer instead of Trainer
trainer = SparseTrainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=eval_dataset,
    tokenizer=tokenizer,
)

# Train as usual
trainer.train()
```

The `SparseTrainer` will automatically maintain the sparsity pattern of the pruned model during fine-tuning.

Sources: [dense_ft/sparse_trainer.py:66-73](), [dense_ft/README.md:1-3]()

## Gradient Masking Mechanism

The core of sparse fine-tuning is the gradient masking mechanism, which ensures pruned weights remain at zero during training.

```mermaid
flowchart LR
    subgraph "Weight and Gradient Matrices"
        W["Weight Matrix (W)"]
        M["Pruning Mask (M)<br>1 where W ≠ 0<br>0 where W = 0"]
        G["Gradient Matrix (G)"]
        MG["Masked Gradient (G ⊙ M)"]
    end
    
    subgraph "Masking Process"
        A["Identify zero weights in W"] --> B["Create binary mask M"]
        B --> C["Element-wise multiply:<br>G ⊙ M"]
        C --> D["Update weights with masked gradients"]
    end
```

The implementation of this mechanism in the code involves:

1. Finding all linear layers in the model
2. For each layer, creating a mask where pruned (zero) weights are identified
3. Setting the gradients of these pruned weights to zero before the optimizer update

This ensures that during the optimization step, only the non-zero weights are updated.

Sources: [dense_ft/sparse_trainer.py:25-39](), [dense_ft/sparse_trainer.py:94-116]()

## Choosing Between LoRA and Sparse Fine-tuning

Both fine-tuning methods have strengths and are suited for different scenarios:

| Aspect | LoRA Fine-tuning | Sparse Fine-tuning |
|--------|------------------|-------------------|
| **Memory Efficiency** | Very efficient (adds few parameters) | Requires full model gradient computation |
| **Sparsity Preservation** | Original model sparsity maintained | Sparsity pattern preserved through gradient masking |
| **Training Speed** | Faster (fewer parameters to update) | Slower (computes gradients for all parameters) |
| **Inference Overhead** | Additional matrix multiplications at inference | No inference overhead |
| **Implementation** | More complex (requires LoRA implementation) | Simpler (modifies standard training loop) |
| **Adaptability** | Can be applied to frozen pruned models | Directly updates pruned model weights |

The choice between these methods depends on your specific requirements:

- **LoRA Fine-tuning** is preferable when memory efficiency is critical or when you want to maintain the original pruned model while adding task-specific adapters.

- **Sparse Fine-tuning** is advantageous when you want to directly update the pruned model without adding inference overhead.

Sources: [lora_ft/README.md:1-34](), [dense_ft/README.md:1-3](), [dense_ft/sparse_trainer.py:66-116]()

## Integration with the Pruning Pipeline

The fine-tuning methods integrate with the overall Wanda pruning pipeline as follows:

```mermaid
flowchart TD
    A["Pre-trained Model"] --> B["Wanda Pruning"]
    B --> C["Pruned Model"]
    C --> D{"Fine-tuning Approach"}
    
    D -->|"LoRA"| E["LoRA Fine-tuning<br>lora_ft/finetune_lm.py"]
    D -->|"Sparse"| F["Sparse Fine-tuning<br>dense_ft/sparse_trainer.py"]
    
    E --> G["Evaluate Perplexity<br>lora_ft/evaluate_ppl.py"]
    F --> H["Evaluate Performance"]
    
    G --> I["Final Fine-tuned<br>Pruned Model"]
    H --> I
```

After pruning a model using Wanda, you can choose either fine-tuning approach based on your needs. The repository provides scripts for both methods, as well as evaluation tools to measure the performance of fine-tuned models.

Sources: [lora_ft/README.md:1-34](), [dense_ft/README.md:1-3]()

## Conclusion

Fine-tuning pruned models is a crucial step in the model compression pipeline, allowing you to recover performance while maintaining the efficiency benefits of pruning. The Wanda repository provides two complementary approaches:

1. **LoRA Fine-tuning** - Adds trainable low-rank adapters while keeping the pruned model frozen
2. **Sparse Fine-tuning** - Updates non-zero weights directly while maintaining the sparsity pattern

By choosing the appropriate fine-tuning method based on your specific requirements, you can achieve an optimal balance between model performance and efficiency.

---

# Page: LoRA Fine-tuning

# LoRA Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lora_ft/README.md](lora_ft/README.md)
- [lora_ft/evaluate_ppl.py](lora_ft/evaluate_ppl.py)
- [lora_ft/finetune_lm.py](lora_ft/finetune_lm.py)
- [lora_ft/script.sh](lora_ft/script.sh)

</details>



## Purpose

This document explains how to apply Low-Rank Adaptation (LoRA) fine-tuning to pruned language models in the Wanda system. LoRA is a parameter-efficient fine-tuning technique that helps recover performance after model pruning while maintaining model sparsity. For information about maintaining sparsity during fine-tuning with gradient masking, see [Sparse Fine-tuning](#4.2).

## Overview of LoRA Fine-tuning

LoRA fine-tuning is a technique that adds trainable low-rank matrices to frozen pre-trained model weights. In the Wanda system, it's used to recover performance after aggressive pruning without modifying the original sparse weight matrices.

```mermaid
flowchart TD
    A["Pruned Model"] --> B["LoRA Fine-tuning Process"]
    B --> C["Fine-tuned Model with LoRA Adapters"]
    
    subgraph "LoRA Approach"
        D["Frozen Sparse Weight Matrix W"] --> E["Original Forward Pass: Y = WX"]
        F["Low-rank Matrices A, B"] --> G["LoRA Addition: Y = WX + (BA)X"]
        H["Only train A and B matrices"]
    end
    
    style A stroke-width:2px
    style C stroke-width:2px
```

Sources: [lora_ft/README.md:1-4](), [lora_ft/finetune_lm.py:374-385]()

## How LoRA Works

LoRA works by parameterizing the weight updates using two smaller matrices that approximate the update via a low-rank decomposition. This reduces the number of trainable parameters while still allowing effective fine-tuning.

```mermaid
flowchart LR
    X["Input (x)"] --> W["Original Weight Matrix (W)"]
    X --> LoRA["LoRA Path"]
    W --> Add["+ (Addition)"]
    LoRA --> A["Matrix A"]
    A --> B["Matrix B"]
    B --> Add
    Add --> Y["Output (y)"]
    
    subgraph "LoRA Components"
        A
        B
        note["A is d×r matrix\nB is r×d matrix\nr << d (low rank)"]
    end
    
    style W stroke-width:2px, stroke-dasharray: 5 5
    style A stroke-width:2px
    style B stroke-width:2px
```

Sources: [lora_ft/finetune_lm.py:374-385]()

## LoRA Configuration

In the Wanda system, LoRA is configured through the PEFT (Parameter-Efficient Fine-Tuning) library. The most important configuration parameters include:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `r` | Rank of the low-rank matrices | 8 |
| `lora_alpha` | Scaling factor for the LoRA update | 16 |
| `lora_dropout` | Dropout probability for LoRA layers | 0.05 |
| `target_modules` | Which layers to apply LoRA to | ["q_proj", "v_proj"] |

The configuration is set up here:

```mermaid
flowchart TD
    A["prepare_model_for_int8_training"] --> B["LoraConfig Setup"]
    B --> C["get_peft_model"]
    
    subgraph "LoRA Configuration"
        D["r=8, lora_alpha=16"]
        E["target_modules=['q_proj', 'v_proj']"]
        F["bias='none'"]
        G["task_type='CAUSAL_LM'"]
    end
```

Sources: [lora_ft/finetune_lm.py:374-385]()

## Running LoRA Fine-tuning

The fine-tuning process uses the C4 dataset to train LoRA adapters for pruned language models. The workflow is as follows:

```mermaid
flowchart TD
    A["Load Pruned Model"] --> B["Apply LoRA Configuration"]
    B --> C["Prepare C4 Dataset"]
    C --> D["Set Training Arguments"]
    D --> E["Initialize Trainer"]
    E --> F["Train LoRA Adapters"]
    F --> G["Save LoRA Weights"]
    
    subgraph "Training Settings"
        H["Learning Rate: 1e-4"]
        I["Train Samples: 30,000"]
        J["Context Size: 1024"]
        K["Target: q_proj & v_proj layers"]
    end
```

Sources: [lora_ft/README.md:10-27](), [lora_ft/script.sh:1-15](), [lora_ft/finetune_lm.py:520-533]()

### Command Line Usage

To fine-tune a pruned model with LoRA, use the provided script with the following command:

```
CUDA_VISIBLE_DEVICES=0 python finetune_lm.py \
    --model_name_or_path [PATH to load sparse pruned LLaMA-7B] \
    --config_name "decapoda-research/llama-7b-hf" \
    --dataset_name c4 \
    --num_train_epochs 1 \
    --block_size 1024 \
    --per_device_train_batch_size 1 \
    --per_device_eval_batch_size 8 \
    --do_train \
    --do_eval \
    --max_train_samples 30000 \
    --max_eval_samples 128 \
    --learning_rate 1e-4 \
    --overwrite_output_dir \
    --output_dir [PATH to save the LoRA weights]
```

Sources: [lora_ft/README.md:10-27](), [lora_ft/script.sh:1-15]()

## Important Parameters

The following parameters are crucial for the LoRA fine-tuning process:

| Parameter | Description | Notes |
|-----------|-------------|-------|
| `model_name_or_path` | Path to the pruned model | Must point to a pre-pruned model saved with `model.save_pretrained()` |
| `config_name` | Model architecture config | Uses "decapoda-research/llama-7b-hf" for LLaMA models |
| `block_size` | Context length | Can be increased to 2048 with 80GB GPU |
| `max_train_samples` | Number of training sequences | 30,000 takes ~12 hours on 1 GPU |
| `learning_rate` | Learning rate for training | Default is 1e-4 |

Sources: [lora_ft/README.md:28-33]()

## Implementation Details

The implementation leverages several components:

1. **Tokenizer Setup**: Uses Vicuna tokenizer which is based on the original LLaMA tokenizer but with fixed special tokens
2. **Model Preparation**: Prepares model for PEFT (Parameter-Efficient Fine-Tuning)
3. **LoRA Configuration**: Sets up low-rank adaptation matrices for specific layers
4. **Training Loop**: Configures training arguments with appropriate batch size and learning rate
5. **Model Saving**: Saves the LoRA weights separately from the base model

```mermaid
flowchart TD
    A["AutoModelForCausalLM.from_pretrained"] --> B["prepare_model_for_int8_training"]
    B --> C["get_peft_model with LoraConfig"]
    C --> D["Modify state_dict to handle PEFT weights"]
    D --> E["Trainer Setup"]
    E --> F["Training Loop"]
    F --> G["Save LoRA Weights"]
    
    subgraph "Key Code Sections"
        H["Load Model: Line 372"]
        I["LoRA Setup: Lines 374-385"]
        J["Training Args: Lines 521-533"]
        K["Save: Line 576"]
    end
```

Sources: [lora_ft/finetune_lm.py:364-385](), [lora_ft/finetune_lm.py:521-533](), [lora_ft/finetune_lm.py:575-577]()

## Evaluating Fine-tuned Models

After fine-tuning, you can evaluate the model's performance using the provided evaluation script:

```mermaid
flowchart LR
    A["Load Base Pruned Model"] --> B["Apply LoRA Weights"]
    B --> C["Evaluation"]
    C --> D["Perplexity on WikiText"]
    C --> E["Zero-Shot Tasks"]
    
    subgraph "Zero-Shot Tasks"
        F["BoolQ"]
        G["RTE"]
        H["HellaSwag"]
        I["WinoGrande"]
        J["ARC Easy/Challenge"]
        K["OpenBookQA"]
    end
```

Sources: [lora_ft/evaluate_ppl.py:53-96](), [lora_ft/evaluate_ppl.py:98-124]()

### Evaluation Command

To evaluate a fine-tuned model:

```
CUDA_VISIBLE_DEVICES=0 python evaluate_ppl.py \
    --model [PATH to load sparse pruned LLaMA-7B] \
    --lora_weights [PATH to load the LoRA weights]
```

To include zero-shot evaluation, add the `--eval_zero_shot` flag.

Sources: [lora_ft/script.sh:17-19](), [lora_ft/evaluate_ppl.py:144-168]()

## Integration with Wanda Pruning System

The LoRA fine-tuning process is designed to work seamlessly with pruned models from the Wanda system:

```mermaid
flowchart TD
    A["Full LLM"] --> B["Wanda Pruning"]
    B --> C["Pruned Sparse Model"]
    C --> D["LoRA Fine-tuning"]
    D --> E["Pruned Model with LoRA Adapters"]
    C --> F["Sparse Fine-tuning"]
    F --> G["Pruned Model with Updated Sparse Weights"]
    
    subgraph "Performance Recovery Methods"
        D
        F
    end
    
    style A stroke-width:2px
    style C stroke-width:2px
    style E stroke-width:2px
    style G stroke-width:2px
```

Sources: [lora_ft/README.md:1-4]()

## Technical Implementation Notes

- The LoRA approach focuses only on query and value projection matrices (`q_proj` and `v_proj`) to minimize the number of trainable parameters
- The implementation uses PyTorch's `torch.compile()` functionality when available for improved performance
- Special handling is used for the model's state dictionary to properly manage the LoRA weights
- The default setup uses the C4 dataset for training, which is a large, cleaned web corpus

Sources: [lora_ft/finetune_lm.py:550-562](), [lora_ft/finetune_lm.py:319-321]()

---

# Page: Sparse Fine-tuning

# Sparse Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dense_ft/README.md](dense_ft/README.md)
- [dense_ft/sparse_trainer.py](dense_ft/sparse_trainer.py)
- [dense_ft/trainer.py](dense_ft/trainer.py)

</details>



## Purpose and Scope

This page documents the sparse fine-tuning capability in the Wanda framework, which enables further training of pruned models while maintaining their sparsity pattern. While [LoRA Fine-tuning](#4.1) adds low-rank adapters to a frozen pruned model, sparse fine-tuning directly updates the non-zero weights in a pruned model while keeping pruned weights at zero.

This approach allows for improving the performance of pruned models without changing their sparsity ratio, making it valuable for maintaining computational efficiency while recovering accuracy lost during pruning.

Sources: [dense_ft/README.md:1-3]()

## Core Mechanism

Sparse fine-tuning works by masking gradients during the backpropagation process. After a pruned model has been created using one of Wanda's [Pruning Methods](#2.1), sparse fine-tuning ensures that only the non-zero weights receive updates during training.

```mermaid
flowchart TB
    A["Pruned Model"] -->|"Forward Pass"| B["Loss Calculation"]
    B -->|"Backward Pass"| C["Gradient Computation"]
    C -->|"Apply Gradient Masking"| D["Masked Gradients"]
    D -->|"Optimizer Step"| E["Updated Model\n(with preserved sparsity)"]
    
    subgraph key["Key Operation"]
        F["mask_grad() function\nZeros gradients for pruned weights"]
    end
```

Sources: [dense_ft/sparse_trainer.py:25-39](), [dense_ft/README.md:3]()

## Implementation

The sparse fine-tuning functionality is implemented through the `SparseTrainer` class, which extends Hugging Face's `Trainer` class to add gradient masking functionality.

```mermaid
classDiagram
    class Trainer {
        +training_step(model, inputs)
        +compute_loss(model, inputs)
    }
    
    class SparseTrainer {
        +counter: int
        +training_step(model, inputs)
        +compute_loss(model, inputs)
    }
    
    class mask_grad {
        <<function>>
    }
    
    class find_layers {
        <<function>>
    }
    
    class check_sparsity {
        <<function>>
    }
    
    Trainer <|-- SparseTrainer
    SparseTrainer --> mask_grad: uses
    mask_grad --> find_layers: uses
    SparseTrainer --> check_sparsity: can use to verify
```

Sources: [dense_ft/sparse_trainer.py:66-74](), [dense_ft/sparse_trainer.py:75-117]()

### Key Components

1. **SparseTrainer Class**: Inherits from Hugging Face's Trainer and overrides the `training_step` method to incorporate gradient masking.

2. **mask_grad Function**: Identifies zero-valued weights and zeros out their corresponding gradients.

3. **find_layers Function**: Utility to locate specific layer types (e.g., Linear layers) in the model.

4. **check_sparsity Function**: Utility to measure the sparsity level of a model.

Sources: [dense_ft/sparse_trainer.py:5-14](), [dense_ft/sparse_trainer.py:25-39](), [dense_ft/sparse_trainer.py:40-64]()

## Gradient Masking Process

The core of sparse fine-tuning is the gradient masking process, which prevents updates to weights that have been pruned:

1. During the backward pass, gradients are computed for all parameters.
2. The `mask_grad` function is called after backpropagation but before the optimizer step.
3. For each layer, the function creates a binary mask where `True` corresponds to zero weights.
4. The gradients corresponding to these zero weights are set to zero.
5. When the optimizer updates the weights, only the non-zero weights will change.

```mermaid
flowchart LR
    subgraph "Pruned Weight Matrix W"
        W1["Non-zero weight"] 
        W2["Zero weight (pruned)"]
        W3["Non-zero weight"]
    end
    
    subgraph "Gradient Matrix ∇W"
        G1["Gradient (kept)"]
        G2["Gradient (zeroed)"]
        G3["Gradient (kept)"]
    end
    
    subgraph "Updated Weight Matrix W'"
        U1["Updated weight"]
        U2["Still zero"]
        U3["Updated weight"]
    end
    
    W1 --> G1
    W2 --> G2
    W3 --> G3
    
    G1 --> U1
    G2 --> U2
    G3 --> U3
    
    M["mask_grad() function"] --> G2
```

Sources: [dense_ft/sparse_trainer.py:25-39]()

## Code Details

### Gradient Masking Implementation

The gradient masking is implemented in the `mask_grad` function, which:

1. Iterates through all layers of the model
2. Finds Linear layers using the `find_layers` utility
3. For each layer, creates a mask where weights are zero
4. Sets gradients to zero where the mask is True

```
def mask_grad(model):
    layers = model.model.layers
    for i in range(len(layers)):
        layer = layers[i]
        subset = find_layers(layer)
        
        for name in subset:
            W = subset[name].weight.data
            mask = (W==0)
            subset[name].weight.grad[mask] = 0
```

Sources: [dense_ft/sparse_trainer.py:25-39]()

### Training Step Override

The `SparseTrainer` overrides the `training_step` method of the parent `Trainer` class to add gradient masking:

```
def training_step(self, model, inputs):
    # Increment counter
    self.counter += 1
    model.train()
    inputs = self._prepare_inputs(inputs)
    
    # Compute loss
    with self.compute_loss_context_manager():
        loss = self.compute_loss(model, inputs)
    
    # Handle multi-GPU
    if self.args.n_gpu > 1:
        loss = loss.mean()
    
    # Backward pass
    self.accelerator.backward(loss)
    
    # Mask gradients to maintain sparsity
    mask_grad(model)
    
    return loss.detach() / self.args.gradient_accumulation_steps
```

Sources: [dense_ft/sparse_trainer.py:75-117]()

## Usage and Integration

The `SparseTrainer` is designed as a drop-in replacement for the standard Hugging Face Trainer, making it easy to integrate into existing pipelines.

### Integration with Pruning Pipeline

```mermaid
flowchart TB
    A["Pre-trained LLM"] --> B["Pruning using Wanda"]
    B --> C["Pruned Model"]
    
    C --> D["Option 1: LoRA Fine-tuning\n(Frozen Base Model)"]
    C --> E["Option 2: Sparse Fine-tuning\n(Update Non-zero Weights)"]
    
    E --> F["SparseTrainer"] --> G["Prepare Dataset"]
    G --> H["Training Loop"]
    H --> I["Model Evaluation"]
    
    subgraph "Sparse Fine-tuning Process"
        F
        G
        H
        I
    end
```

Sources: [dense_ft/README.md:1-3](), [dense_ft/sparse_trainer.py:66-160]()

### Usage Example

To use sparse fine-tuning in the Wanda framework:

1. First prune a model using one of Wanda's pruning methods
2. Use `SparseTrainer` instead of the standard `Trainer` for fine-tuning
3. The trainer will automatically maintain the sparsity pattern during training

```python
# Example usage (not actual code from the repository)
from dense_ft.sparse_trainer import SparseTrainer

# After pruning the model
pruned_model = ...

# Create SparseTrainer
trainer = SparseTrainer(
    model=pruned_model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=eval_dataset,
    # Other standard Trainer arguments
)

# Fine-tune the model while maintaining sparsity
trainer.train()
```

## Technical Considerations

### Sparsity Verification

The framework provides a `check_sparsity` function to verify that sparsity is maintained during training. This function calculates the ratio of zero weights to total weights in the model:

```python
sparsity_before = check_sparsity(pruned_model)
trainer.train()
sparsity_after = check_sparsity(pruned_model)
assert sparsity_before == sparsity_after  # Sparsity should be preserved
```

Sources: [dense_ft/sparse_trainer.py:40-64]()

### Benefits over LoRA Fine-tuning

| Feature | Sparse Fine-tuning | LoRA Fine-tuning |
| --- | --- | --- |
| **Parameter Updates** | Directly updates non-zero weights | Adds small trainable matrices |
| **Model Size** | No additional parameters | Adds parameters (though minimal) |
| **Inference** | No change in inference pattern | Requires adapter integration |
| **Training Freedom** | Limited to non-zero weights | Can adapt any part of the model |
| **Sparsity** | Maintains pruned structure | Not directly related to sparsity |

Sources: [dense_ft/README.md:1-3]()

## Limitations

While sparse fine-tuning is effective for maintaining sparsity, it has some limitations:

1. **Fixed Sparsity Pattern**: The sparsity pattern determined by pruning remains fixed during fine-tuning
2. **Limited Expressivity**: The model can only adapt through existing non-zero weights
3. **Training Dynamics**: Training sparse networks can sometimes be more challenging than dense ones

## Summary

Sparse fine-tuning provides a simple yet effective way to improve the performance of pruned models without sacrificing their computational efficiency. By masking gradients during backpropagation, it ensures that pruned weights remain pruned while allowing non-zero weights to be optimized.

The `SparseTrainer` class makes this functionality easily accessible as a drop-in replacement for the standard Hugging Face Trainer.

---

# Page: OPT Model Support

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

# Page: Image Classifier Pruning

# Image Classifier Pruning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [image_classifiers/README.md](image_classifiers/README.md)
- [image_classifiers/layerwrapper.py](image_classifiers/layerwrapper.py)
- [image_classifiers/main.py](image_classifiers/main.py)

</details>



## Purpose and Scope

This document explains how the Wanda pruning techniques are extended to vision models, specifically ConvNeXt and Vision Transformers (ViT/DeiT). These implementations demonstrate how the same pruning principles can be applied to convolutional neural networks and transformer-based vision models. For information about pruning language models, see [Main Pruning Pipeline](#2).

Sources: [image_classifiers/README.md:1-3]()

## System Overview

The image classifier pruning system adapts the Wanda pruning approach to vision architectures. It supports pruning ConvNeXt and Vision Transformer models using either magnitude-based or Wanda pruning at different granularities. The system processes calibration data through the model to measure activation statistics, which are then used to inform the pruning process.

```mermaid
flowchart TD
    A["Input Image"] --> B["Pretrained Model"]
    C["Calibration Data"] --> D["Pruning Process"]
    B --> D
    D --> E["Pruned Model"]
    E --> F["Evaluation"]
    
    subgraph "Pruning Process"
        G["Select Pruning Method"] --> H["Compute Layer Statistics"]
        H --> I["Calculate Importance Scores"]
        I --> J["Apply Pruning Mask"]
    end
    
    F --> K["Test Accuracy"]
    
    style D stroke-width:2px
    style E stroke-width:2px
```

Sources: [image_classifiers/main.py:317-337](), [image_classifiers/README.md:13-26]()

## Supported Model Architectures

The system supports pruning three main vision model architectures:

1. **ConvNeXt-B**: A convolutional neural network designed as a modern alternative to vision transformers, combining the best of CNN and transformer designs.
2. **DeiT-B**: Data-efficient image transformer that requires less data and compute for training.
3. **ViT-L**: Vision Transformer that applies the transformer architecture directly to image patches.

```mermaid
flowchart LR
    A["Vision Models"] --> B["ConvNeXt-B"]
    A --> C["DeiT-B"]
    A --> D["ViT-L"]
    
    B --> E["prune_convnext()"]
    C --> F["prune_vit()"]
    D --> F
    
    E --> G["Pruned Model"]
    F --> G
```

Sources: [image_classifiers/main.py:306-315](), [image_classifiers/main.py:324-332](), [image_classifiers/README.md:24]()

## Pruning Process

The pruning process consists of several key steps:

1. **Model Loading**: The system loads pretrained weights for the selected model architecture.
2. **Calibration Data Selection**: Randomly selects a subset of the training dataset to use as calibration data.
3. **Activation Collection**: Passes calibration data through the model to collect activation statistics.
4. **Pruning Application**: Applies the selected pruning method at the specified granularity.
5. **Evaluation**: Measures the accuracy of the pruned model on validation data.

```mermaid
sequenceDiagram
    participant M as "main.py"
    participant D as "Datasets"
    participant W as "WrappedLayer"
    participant P as "Pruning Functions"
    participant E as "Evaluation"
    
    M->>D: Load dataset
    M->>M: Load pretrained model
    M->>D: Sample calibration data
    M->>P: Call model-specific pruning function
    P->>W: Wrap layers
    loop For each batch of calibration data
        P->>W: add_batch()
        W->>W: Collect activation statistics
    end
    P->>W: Calculate importance scores
    P->>W: Apply pruning mask
    M->>E: Evaluate pruned model
    E->>M: Return test accuracy
```

Sources: [image_classifiers/main.py:306-340](), [image_classifiers/layerwrapper.py:10-54]()

## Pruning Methods and Granularity

The system supports two main pruning methods with different granularity options:

### Pruning Methods

1. **Magnitude Pruning**: Removes weights based solely on their absolute values, with smaller magnitude weights considered less important.
2. **Wanda Pruning**: Combines weight magnitude with input activation statistics to create a more informed pruning criterion. This is the core innovation of the repository.

### Granularity Options

1. **Layer Pruning**: Applies pruning at the layer level, treating each layer as a unit.
2. **Row Pruning**: Applies pruning at the row level within each weight matrix, allowing for finer-grained control.

```mermaid
flowchart TD
    A["Pruning Configuration"] --> B["Pruning Method"]
    A --> C["Pruning Granularity"]
    
    B --> D["magnitude"]
    B --> E["wanda"]
    
    C --> F["layer"]
    C --> G["row"]
    
    D --> H["Select weights based on<br>absolute magnitude"]
    E --> I["Combine weight magnitude<br>with activation statistics"]
    
    F --> J["Apply pruning at layer level"]
    G --> K["Apply pruning at row level"]
```

Sources: [image_classifiers/README.md:19-27](), [image_classifiers/main.py:222-224]()

## Core Components

### WrappedLayer

The `WrappedLayer` class is the central component that manages the collection of activation statistics and applies pruning:

```mermaid
classDiagram
    class WrappedLayer {
        +layer: nn.Linear/nn.Conv2d
        +dev: torch.device
        +rows: int
        +columns: int
        +scaler_row: torch.Tensor
        +nsamples: int
        +layer_id: int
        +layer_name: str
        +p_norm: int
        +add_batch(inp, out)
        +prune(W_mask)
        +free()
    }
```

Key methods:
- `add_batch(inp, out)`: Collects statistics about input activations, computing p-norms of inputs.
- `prune(W_mask)`: Applies a pruning mask to the layer's weights and adjusts the bias.
- `free()`: Frees memory resources after pruning.

Sources: [image_classifiers/layerwrapper.py:11-54]()

### Pruning Functions

The system contains specialized pruning functions for different model architectures:

1. `prune_convnext`: Handles pruning of ConvNeXt models
2. `prune_vit`: Handles pruning of ViT and DeiT models

These functions wrap the appropriate layers of their respective architectures, collect activation statistics, and apply pruning based on the specified method and granularity.

Sources: [image_classifiers/main.py:325-332](), [image_classifiers/prune_utils.py]() (referenced but not shown)

## Implementation Details

The pruning workflow is implemented in the `main.py` script, which:

1. Parses command-line arguments for the pruning configuration
2. Loads the pretrained model
3. Selects calibration data samples
4. Calls the appropriate pruning function
5. Evaluates the pruned model

```mermaid
flowchart TD
    A["Parse Arguments"] --> B["Build Datasets"]
    B --> C["Load Pretrained Model"]
    C --> D["Select Calibration Data"]
    D --> E["Apply Pruning"]
    E --> F["Check Actual Sparsity"]
    F --> G["Evaluate Model"]
    
    subgraph "Apply Pruning"
        H["If ConvNeXt"] --> I["prune_convnext"]
        J["If ViT/DeiT"] --> K["prune_vit"]
    end
```

Sources: [image_classifiers/main.py:228-342]()

## Usage Guide

To prune a vision model, use the following command:

```bash
python main.py --model [ARCH] \
    --data_path [PATH to ImageNet] \
    --resume [PATH to the pretrained weights] \
    --prune_metric wanda \
    --prune_granularity row \
    --sparsity 0.5
```

### Key Command-Line Arguments

| Argument | Description | Options |
|----------|-------------|---------|
| `--model` | The model architecture to prune | `convnext_base`, `deit_base_patch16_224`, `vit_large_patch16_224` |
| `--resume` | Path to the pretrained model weights | - |
| `--prune_metric` | The pruning criterion to use | `magnitude`, `wanda` |
| `--prune_granularity` | The level at which to apply pruning | `layer`, `row` |
| `--sparsity` | The target sparsity level (0.0 to 1.0) | - |
| `--nsamples` | Number of calibration samples to use | Default: 4096 |

Sources: [image_classifiers/README.md:13-26](), [image_classifiers/main.py:219-224]()

## Relation to Wanda Pruning

The image classifier pruning implementation extends the core Wanda approach (combining weight magnitude with activation statistics) to vision models. While the original Wanda method was developed for language models, this implementation demonstrates the versatility of the approach by applying it to convolutional networks and vision transformers.

The key insight remains the same: considering both weight magnitudes and activation statistics provides better pruning results than using weight magnitudes alone.

Sources: [image_classifiers/README.md:1-3](), [image_classifiers/layerwrapper.py:26-35]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [README.md](README.md)

</details>



This document provides comprehensive instructions for setting up the Wanda repository for pruning Large Language Models (LLMs). It covers the installation of required dependencies, environment configuration, and initial setup verification. For information on how to use the pruning pipeline after installation, see [Main Pruning Pipeline](#2).

## System Requirements

Before installing the Wanda pruning toolkit, ensure your system meets the following requirements:

```mermaid
flowchart TD
    A["System Requirements"] --> B["Hardware"]
    A --> C["Software"]
    
    B --> B1["CUDA-capable GPU"]
    B --> B2["Sufficient RAM (16GB+ recommended)"]
    B --> B3["Storage space for model weights"]
    
    C --> C1["Linux/macOS"]
    C --> C2["CUDA Toolkit 11.3"]
    C --> C3["Conda package manager"]
    C --> C4["Git"]
```

Sources: [INSTALL.md:9]()

## Installation Process

The installation process consists of creating a dedicated conda environment and installing the required dependencies:

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Create Conda Environment"]
    B --> C["Install PyTorch"]
    C --> D["Install HuggingFace Libraries"]
    D --> E["Install Additional Dependencies"]
    E --> F["Verify Installation"]
```

Sources: [INSTALL.md:1-12]()

### Step 1: Clone the Repository

First, clone the Wanda repository from GitHub:

```bash
git clone https://github.com/locuslab/wanda.git
cd wanda
```

### Step 2: Create a Conda Environment

Create a dedicated conda environment for the project:

```bash
conda create -n prune_llm python=3.9
conda activate prune_llm
```

Sources: [INSTALL.md:2-6]()

### Step 3: Install Required Packages

Install the specific versions of packages required by the project:

| Package | Version | Purpose |
|---------|---------|---------|
| PyTorch | 1.10.1 | Deep learning framework |
| torchvision | 0.11.2 | PyTorch computer vision library |
| torchaudio | 0.10.1 | PyTorch audio processing library |
| cudatoolkit | 11.3 | CUDA tools for GPU computation |
| transformers | 4.28.0 | Hugging Face Transformers library for working with LLMs |
| datasets | 2.11.0 | Hugging Face Datasets library for evaluation data |
| wandb | latest | Weights & Biases for experiment tracking |
| sentencepiece | latest | Tokenization library |
| accelerate | 0.18.0 | Library for distributed training |

Run the following commands to install these packages:

```bash
conda install pytorch==1.10.1 torchvision==0.11.2 torchaudio==0.10.1 cudatoolkit=11.3 -c pytorch -c conda-forge
pip install transformers==4.28.0 datasets==2.11.0 wandb sentencepiece
pip install accelerate==0.18.0
```

Sources: [INSTALL.md:7-12]()

## Dependency Structure

The Wanda repository depends on several key libraries with specific version requirements to ensure compatibility:

```mermaid
flowchart TD
    A["main.py"] --> B["PyTorch 1.10.1"]
    A --> C["transformers 4.28.0"]
    A --> D["accelerate 0.18.0"]
    
    B --> E["CUDA Toolkit 11.3"]
    
    C --> F["LLM Access"]
    C --> G["Tokenizers"]
    
    F --> H["Model Loading"] 
    F --> I["Cache Handling"]
    
    subgraph "Core Functionality"
        A
        J["lib/prune.py"]
        K["lib/eval.py"]
    end
    
    J --> B
    K --> B
    K --> C
```

Sources: [INSTALL.md:9-10](), [README.md:42-57]()

## Additional Setup for Zero-Shot Evaluation

For evaluating pruned models on zero-shot tasks, you need to install a modified version of the EleutherAI LM Harness:

```mermaid
flowchart TD
    A["Zero-Shot Evaluation Setup"] --> B["Download Modified lm-eval"]
    B --> C["Extract Package"]
    C --> D["Install from Source"]
    D --> E["Verify Installation"]
    
    B --> F["Google Drive Link"]
    E --> G["Ready for Zero-Shot Tasks"]
    
    subgraph "Supported Tasks"
        H["BoolQ"]
        I["RTE"]
        J["HellaSwag"]
        K["WinoGrande"]
        L["ARC"]
        M["OpenBookQA"]
    end
    
    G --> H
    G --> I
    G --> J
    G --> K
    G --> L
    G --> M
```

1. Download the modified `lm_eval` package from the provided Google Drive link: [https://drive.google.com/file/d/1zugbLyGZKsH1L19L9biHLfaGGFnEc7XL/view?usp=sharing](https://drive.google.com/file/d/1zugbLyGZKsH1L19L9biHLfaGGFnEc7XL/view?usp=sharing)
2. Extract the package
3. Install the package from source:
   ```bash
   cd lm-evaluation-harness
   pip install -e .
   ```

Sources: [README.md:107-112]()

## Cache Directory Configuration

The Wanda pruning toolkit downloads and caches large language models. You can configure the cache directory using the `--cache_dir` parameter:

```mermaid
flowchart LR
    A["main.py"] --> B["Model Loading"]
    B --> C["Default Cache: ./llm_weights"]
    B --> D["Custom Cache: --cache_dir path"]
    
    C --> E["Model Storage"]
    D --> E
    
    E --> F["LLaMA"]
    E --> G["LLaMA-2"]
    E --> H["OPT"]
```

By default, models are cached in the `llm_weights` directory. To specify a different cache location, use:

```bash
python main.py --model meta-llama/Llama-2-7b-hf --cache_dir /path/to/custom/cache ...
```

Sources: [README.md:51]()

## Known Issues and Troubleshooting

### LLaMA Tokenizer Issue

There are known issues with the transformers library when loading the LLaMA tokenizer. The INSTALL.md file references this problem:

```mermaid
flowchart TD
    A["LLaMA Tokenizer Issue"] --> B["Transformers Issue #22222"]
    B --> C["Follow GitHub Issue Suggestions"]
    C --> D["Issue Resolution"]
```

To resolve this issue:
1. Check the referenced GitHub issue: [transformers#22222](https://github.com/huggingface/transformers/issues/22222)
2. Follow the suggested solutions in the issue thread
3. If problems persist, consider temporarily downgrading or upgrading the transformers library

Sources: [INSTALL.md:12-13]()

## Verifying Installation

After completing the installation, you can verify that everything is working correctly by running a simple test:

```bash
python main.py \
    --model decapoda-research/llama-7b-hf \
    --prune_method wanda \
    --sparsity_ratio 0.5 \
    --sparsity_type unstructured \
    --save out/test_install/ \
    --device cpu \
    --nsamples 10
```

The `--device cpu` flag allows testing without a GPU, and `--nsamples 10` reduces the computational load for the test. If running on a system with a GPU, you can omit the `--device cpu` flag.

This test will attempt to:
1. Download a small portion of the model
2. Apply the Wanda pruning method
3. Save the result

If successful, you should see output indicating the pruning process completed and files saved to the specified output directory.

Sources: [README.md:42-48]()

## Environment Diagram

The following diagram illustrates how the various components of the Wanda repository interact with the environment and dependencies:

```mermaid
flowchart TD
    A["User Input"] --> B["main.py"]
    
    B --> C["ModelPruner"]
    B --> D["SparsityConfig"]
    
    C --> E["transformers.AutoModelForCausalLM"]
    C --> F["lib.prune"]
    
    F --> G["wanda_pruner"]
    F --> H["magnitude_pruner"]
    F --> I["sparsegpt_pruner"]
    
    E --> J["LLM Cache Directory"]
    J --> K["Model Weights"]
    
    subgraph "CUDA Environment"
        L["PyTorch"]
        M["CUDA Runtime"]
        N["cuSPARSELt/CUTLASS"]
    end
    
    L --> M
    M --> N
    
    C --> L
    
    B --> O["Evaluation"]
    O --> P["Perplexity"]
    O --> Q["Zero-Shot Tasks"]
    
    Q --> R["lm_eval Package"]
```

Sources: [README.md:42-57](), [README.md:107-112](), [INSTALL.md:9-10]()