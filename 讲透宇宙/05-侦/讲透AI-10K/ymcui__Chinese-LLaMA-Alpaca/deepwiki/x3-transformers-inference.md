<!-- source: DeepWiki mcp.deepwiki.com · repo ymcui/Chinese-LLaMA-Alpaca · extra page Transformers Inference · fetched 2026-11-19 -->

# Transformers Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)
- [scripts/inference/inference_hf.py](scripts/inference/inference_hf.py)

</details>



This page provides a comprehensive guide on using Hugging Face's Transformers library for running inference with Chinese-LLaMA and Chinese-Alpaca models. It covers model loading, configuration options, and both interactive and batch inference modes. For other inference methods, see [Inference Methods](#2.3) or for web interface options, see [Gradio Web Interface](#2.3.2).

## Overview

Transformers inference provides a straightforward way to interact with Chinese-LLaMA and Chinese-Alpaca models using the Hugging Face Transformers library. The project includes a dedicated Python script (`inference_hf.py`) that handles model loading, text generation, and output processing.

### Key Features

- Support for both base LLaMA and LoRA-augmented models
- Interactive mode for conversational interactions
- Batch inference for processing multiple inputs
- CPU and GPU support with optional 8-bit quantization
- Memory-efficient attention mechanism
- Configurable generation parameters

Sources: [scripts/inference/inference_hf.py](), [README.md:161-164]()

## Inference Workflow

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["User Input"] --> B["Add Prompt Template\n(if --with_prompt)"]
        B --> C["Tokenize Input"]
    end

    subgraph "Model Loading"
        D["Load Base Model\n(LlamaForCausalLM)"] --> E["Load Tokenizer"]
        E --> F["Check Vocab Size"]
        F --> G{"Load LoRA?"}
        G -->|"Yes"| H["Load LoRA Weights\n(PeftModel)"]
        G -->|"No"| I["Use Base Model"]
        H --> J["Final Model"]
        I --> J
    end

    subgraph "Text Generation"
        J --> K["Generate Text\nwith Parameters"]
        K --> L["Decode Output"]
        L --> M["Extract Response\n(if --with_prompt)"]
    end

    C --> K
    M --> N["Final Response"]
```

Sources: [scripts/inference/inference_hf.py:55-75](), [scripts/inference/inference_hf.py:102-170]()

## Model Setup and Loading

Before running inference, you need to:

1. Download the base LLaMA model
2. Download the Chinese-LLaMA or Chinese-Alpaca LoRA weights
3. Optionally merge the models (or use LoRA directly)

The script loads the model components as follows:

```mermaid
flowchart LR
    A["Base LLaMA Model"] --> D["LlamaForCausalLM"]
    B["Chinese LoRA\nWeights"] --> E["PeftModel"]
    C["Tokenizer"] --> F["LlamaTokenizer"]
    
    D --> G["Check & Resize\nVocabulary"]
    F --> G
    G --> H{"LoRA Model\nProvided?"}
    
    H -->|"Yes"| I["Merged Model\nwith LoRA"]
    H -->|"No"| J["Base Model\nOnly"]
    E --> I
```

Sources: [scripts/inference/inference_hf.py:66-88]()

### Model Loading Options

| Option | Description | Default |
|--------|-------------|---------|
| `--base_model` | Path to the base LLaMA model (required) | None |
| `--lora_model` | Path to the LoRA model weights | None |
| `--tokenizer_path` | Path to the tokenizer | Same as lora_model or base_model |
| `--load_in_8bit` | Load model in 8-bit quantization | False |
| `--only_cpu` | Force CPU-only inference | False |
| `--gpus` | Comma-separated list of GPUs to use | "0" |

Sources: [scripts/inference/inference_hf.py:3-14]()

## Inference Modes

The script supports two inference modes:

### 1. Interactive Mode

Interactive mode provides a command-line interface for real-time conversation with the model.

Usage:
```bash
python scripts/inference/inference_hf.py --base_model [path] --lora_model [path] --interactive --with_prompt
```

This mode:
- Takes user input from the console
- Processes input through the model
- Displays the model's response
- Supports continuous interaction until empty input is provided

> **Note**: This mode only supports single-turn question answering and does not maintain conversation history. For multi-turn dialogue, use llama.cpp or LlamaChat.

Sources: [scripts/inference/inference_hf.py:104-138]()

### 2. Batch Inference Mode

Batch mode processes multiple inputs provided in a text file, with one instruction per line.

Usage:
```bash
python scripts/inference/inference_hf.py --base_model [path] --lora_model [path] --data_file [input_file] --predictions_file [output_file] --with_prompt
```

This mode:
- Reads inputs from the specified file
- Processes each input through the model
- Saves all results to a JSON file
- Also saves the generation configuration used

Sources: [scripts/inference/inference_hf.py:139-172]()

## Text Generation Configuration

The script uses the following default generation parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| temperature | 0.2 | Controls randomness (lower = more deterministic) |
| top_k | 40 | Limits vocabulary to top k tokens at each step |
| top_p | 0.9 | Nucleus sampling probability threshold |
| do_sample | True | Enable sampling-based generation |
| num_beams | 1 | Number of beams for beam search (1 = no beam search) |
| repetition_penalty | 1.1 | Penalty for repeating tokens |
| max_new_tokens | 400 | Maximum length of generated text |

These parameters balance quality and creativity in responses. You can modify these values in the script if needed.

Sources: [scripts/inference/inference_hf.py:28-36]()

## Prompt Templates

When using the `--with_prompt` flag, inputs are wrapped in a template to guide the model:

```
Below is an instruction that describes a task.
Write a response that appropriately completes the request.

### Instruction:

{instruction}

### Response:

```

This template is particularly important for Chinese-Alpaca models, which are instruction-tuned. The template format slightly differs from the one used during training but produces better results.

Sources: [scripts/inference/inference_hf.py:42-46](), [scripts/inference/inference_hf.py:50-53]()

## Advanced Options

### Memory-Efficient Attention

The script applies a memory-efficient attention patch by default, which reduces memory consumption during inference. This is particularly helpful for running larger models.

```python
apply_attention_patch(use_memory_efficient_attention=True)
```

### NTK Scaling

The script supports NTK (Neural Tangent Kernel) scaling, which can be controlled via the `--alpha` parameter:

```bash
python scripts/inference/inference_hf.py --base_model [path] --alpha auto
```

Valid values for alpha include "auto" or a specific float value (default is "1.0").

Sources: [scripts/inference/inference_hf.py:24-26]()

## Model Selection Guide

It's important to select the appropriate model type and enable the right parameters. Use this table to guide your selection:

| Model Type | With Prompt | Example Use Case |
|------------|-------------|------------------|
| Chinese-LLaMA | No | Text continuation, creative writing |
| Chinese-Alpaca | Yes | Instruction following, Q&A |
| Chinese-Alpaca-Pro | Yes | Longer, more detailed responses |

For Chinese-Alpaca models, always use the `--with_prompt` flag to enable instruction-following capabilities.

Sources: [README.md:93-108]()

## Memory Requirements

Consider these approximate memory requirements when choosing a model:

| Model Size | Original (FP16) | 8-bit Quantized | 4-bit Quantized |
|------------|-----------------|-----------------|-----------------|
| 7B         | 13 GB           | 7.8 GB          | 3.9 GB          |
| 13B        | 24 GB           | 14.9 GB         | 7.8 GB          |
| 33B        | 60 GB           | 32.4 GB         | 17.2 GB         |

For machines with limited memory, consider:
1. Using 8-bit quantization (`--load_in_8bit`)
2. Running on CPU (`--only_cpu`)
3. Using a smaller model size

Sources: [README.md:178-182]()

## Example Usage

### Basic interactive mode with Chinese-Alpaca:

```bash
python scripts/inference/inference_hf.py \
  --base_model path/to/llama-7b \
  --lora_model path/to/chinese-alpaca-lora-7b \
  --with_prompt \
  --interactive
```

### Batch inference with Chinese-LLaMA:

```bash
python scripts/inference/inference_hf.py \
  --base_model path/to/llama-7b \
  --lora_model path/to/chinese-llama-lora-7b \
  --data_file input_prompts.txt \
  --predictions_file results.json
```

### Low-memory setup:

```bash
python scripts/inference/inference_hf.py \
  --base_model path/to/llama-7b \
  --lora_model path/to/chinese-alpaca-lora-7b \
  --with_prompt \
  --interactive \
  --load_in_8bit \
  --only_cpu
```

## Integration with Hugging Face Code

For programmatic usage in your Python code, you can use the Hugging Face Transformers library directly:

```python
from transformers import LlamaForCausalLM, LlamaTokenizer
from peft import PeftModel

# Load base model
base_model = LlamaForCausalLM.from_pretrained(
    "path/to/llama-7b",
    torch_dtype=torch.float16,
    device_map="auto"
)

# Load tokenizer
tokenizer = LlamaTokenizer.from_pretrained("path/to/chinese-alpaca-lora-7b")

# Resize embedding if needed
if base_model.get_input_embeddings().weight.size(0) != len(tokenizer):
    base_model.resize_token_embeddings(len(tokenizer))

# Load LoRA weights
model = PeftModel.from_pretrained(
    base_model,
    "path/to/chinese-alpaca-lora-7b",
    torch_dtype=torch.float16,
    device_map="auto"
)

# Generate text
inputs = tokenizer("你好，请介绍一下自己。", return_tensors="pt")
outputs = model.generate(inputs["input_ids"], max_new_tokens=200)
print(tokenizer.decode(outputs[0], skip_special_tokens=True))
```

Sources: [scripts/inference/inference_hf.py:66-88](), [scripts/inference/inference_hf.py:124-136]()

## Troubleshooting

### Model Cannot Understand Chinese
Ensure you're using the correct model and tokenizer. The tokenizer from the Chinese-LLaMA or Chinese-Alpaca model is required, not the original LLaMA tokenizer.

### Poor Quality Responses
- For Chinese-Alpaca models, ensure you're using the `--with_prompt` flag
- Consider adjusting generation parameters like temperature or top_p
- The Pro series models generally produce higher quality and longer responses

### Memory Issues
- Use `--load_in_8bit` to reduce memory usage
- Try running with `--only_cpu` if GPU memory is insufficient
- Consider using a smaller model (7B instead of 13B or 33B)

Sources: [README.md:245-271]()

---

