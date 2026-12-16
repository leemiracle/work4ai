<!-- source: DeepWiki mcp.deepwiki.com · repo tatsu-lab/stanford_alpaca · page 4 Weight Recovery · fetched 2026-11-19 -->

# Weight Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [WEIGHT_DIFF_LICENSE](WEIGHT_DIFF_LICENSE)

</details>



## Purpose and Scope

This document describes the weight recovery system for the Stanford Alpaca project. Weight recovery enables users to reconstruct the Alpaca-7B model by combining the publicly released weight differential with the original LLaMA-7B model weights. This approach was necessary due to licensing restrictions that prevented the direct sharing of the complete fine-tuned model weights.

For information about the fine-tuning process that produced these weights, see [Fine-tuning Pipeline](#3).

Sources: [README.md:216-235]()

## Weight Recovery System Overview

The weight recovery system allows users to obtain a functional Alpaca-7B model without directly distributing the full model weights. Instead, the system distributes only the difference between the fine-tuned Alpaca weights and the original LLaMA weights. Users can then combine this differential with their own copy of the LLaMA weights (which they must obtain separately) to reconstruct the complete Alpaca model.

### Weight Recovery Architecture

```mermaid
flowchart TD
    subgraph "Weight Recovery System"
        A["LLaMA-7B Original Weights"] --> B["weight_diff.py recover"]
        C["Alpaca-7B Weight Differential"] --> B
        B --> D["Recovered Alpaca-7B Model"]
        E["Command Parameters"] --> B
    end
    
    subgraph "Command Parameters"
        F["--path_raw: Path to LLaMA weights"]
        G["--path_diff: Path to differential"]
        H["--path_tuned: Output path"]
    end
    
    F --> E
    G --> E
    H --> E
    
    D --> I["transformers.AutoModelForCausalLM"]
    D --> J["transformers.AutoTokenizer"]
```

Sources: [README.md:216-235]()

### Weight Recovery Process

The weight recovery process involves three main steps:

1. Converting the original LLaMA weights to Hugging Face format
2. Obtaining the Alpaca weight differential
3. Running the recovery script to combine these components

```mermaid
sequenceDiagram
    participant User
    participant LLaMA as "Meta LLaMA Weights"
    participant HF as "Hugging Face Converter"
    participant Diff as "Alpaca Weight Differential"
    participant Script as "weight_diff.py recover"
    participant Model as "Recovered Alpaca Model"
    
    User->>LLaMA: Obtain original LLaMA weights
    User->>LLaMA: Convert to HF format
    LLaMA->>HF: Format conversion
    User->>Diff: Download from HF repository
    User->>Script: Run with parameters
    LLaMA->>Script: Input converted weights
    Diff->>Script: Input weight differential
    Script->>Model: Generate recovered weights
    User->>Model: Load with Transformers
```

Sources: [README.md:216-235]()

## Step-by-Step Recovery Process

### 1. Convert LLaMA Weights to Hugging Face Format

Before using the weight recovery script, you must first convert Meta's released LLaMA weights to the Hugging Face format. This can be done by following the guide provided by Hugging Face:
https://huggingface.co/docs/transformers/main/model_doc/llama

### 2. Obtain the Weight Differential

The weight differential between Alpaca-7B and LLaMA-7B is hosted on Hugging Face:
https://huggingface.co/tatsu-lab/alpaca-7b-wdiff/tree/main

Clone or download this repository to your local machine.

### 3. Run the Recovery Script

Use the `weight_diff.py` script with the appropriate parameters to recover the Alpaca weights:

```
python weight_diff.py recover --path_raw <path_to_converted_llama> --path_diff <path_to_weight_diff> --path_tuned <output_path>
```

#### Command Parameters

| Parameter | Description |
|-----------|-------------|
| `--path_raw` | Path to the converted LLaMA weights in Hugging Face format |
| `--path_diff` | Path to the downloaded weight differential |
| `--path_tuned` | Output path where the recovered Alpaca model will be saved |

Sources: [README.md:223-226]()

## Using the Recovered Model

Once the recovery process is complete, you can load the model using the Hugging Face Transformers library:

```python
import transformers

# Load the model
alpaca_model = transformers.AutoModelForCausalLM.from_pretrained("<path_to_recovered_weights>")

# Load the tokenizer
alpaca_tokenizer = transformers.AutoTokenizer.from_pretrained("<path_to_recovered_weights>")
```

The model can then be used for inference in a manner similar to other Transformers models.

### Model Integration with Other Components

```mermaid
flowchart LR
    subgraph "Model Loading"
        A["Recovered Alpaca-7B Weights"] --> B["transformers.AutoModelForCausalLM"]
        A --> C["transformers.AutoTokenizer"]
    end
    
    subgraph "Inference Pipeline"
        B --> D["Model Instance"]
        C --> E["Tokenizer Instance"]
        D --> F["Generate Response"]
        E --> F
        G["User Instruction"] --> E
    end
    
    F --> H["Instruction-following Response"]
```

Sources: [README.md:232-234]()

## Licensing Considerations

The Alpaca weight differential is released under the Creative Commons Attribution-NonCommercial 4.0 International License (CC BY-NC 4.0), which restricts its use to non-commercial purposes only. Additionally, the original LLaMA model has its own licensing from Meta AI, which is limited to research purposes.

### Licensing Restrictions

| Component | License | Allowed Use | Prohibited Use |
|-----------|---------|-------------|----------------|
| Weight Differential | CC BY-NC 4.0 | Research, non-commercial | Commercial applications |
| LLaMA Base Model | Meta AI License | Research | Commercial applications |
| Recovered Alpaca Model | Inherits both licenses | Research, non-commercial | Commercial applications |

When using the recovered Alpaca weights, you must comply with both the CC BY-NC 4.0 license for the weight differential and Meta's license for the original LLaMA weights.

Sources: [README.md:9-10](), [README.md:23-24](), [WEIGHT_DIFF_LICENSE:1-408]()

---

