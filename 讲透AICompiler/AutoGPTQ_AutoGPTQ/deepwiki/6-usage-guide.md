<!-- source: DeepWiki mcp.deepwiki.com · repo AutoGPTQ/AutoGPTQ · page 6 Usage Guide · fetched 2026-11-17 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/INSTALLATION.md](docs/INSTALLATION.md)
- [docs/NEWS_OR_UPDATE.md](docs/NEWS_OR_UPDATE.md)
- [examples/README.md](examples/README.md)

</details>



This guide provides comprehensive instructions for effectively using AutoGPTQ to quantize large language models, load quantized models, and perform inference. For installation instructions, see [Installation and Building](#5).

## Quantization and Inference Workflow

AutoGPTQ provides a streamlined workflow for model quantization and inference. The typical usage pattern follows these steps:

```mermaid
flowchart TD
    subgraph "Quantization Phase"
        A["Load Pretrained Model"]
        B["Configure Quantization Parameters"]
        C["Prepare Calibration Data"]
        D["Quantize Model"]
        E["Save Quantized Model"]
    end
    
    subgraph "Inference Phase"
        F["Load Quantized Model"]
        G["Perform Inference"]
    end
    
    A -->|"AutoGPTQForCausalLM.from_pretrained()"| B
    B -->|"BaseQuantizeConfig(bits, group_size, desc_act)"| C
    C -->|"Tokenized examples"| D
    D -->|"model.quantize(examples)"| E
    E -->|"model.save_quantized(path)"| F
    F -->|"AutoGPTQForCausalLM.from_quantized(path)"| G
    G -->|"model.generate() or pipeline"| H["Generated Text"]
```

Sources: [README.md:108-171](https://github.com/PanQiWei/AutoGPTQ/blob/main/README.md)

## Basic Quantization

Quantizing a model with AutoGPTQ involves loading a pretrained model, configuring quantization parameters, and applying the quantization algorithm to the model using calibration data.

Here's a basic example of quantizing a model:

1. Import necessary modules
2. Load a pretrained model with quantization configuration
3. Prepare calibration data (examples for the quantization algorithm)
4. Apply quantization
5. Save the quantized model

The quantization configuration is controlled by `BaseQuantizeConfig`, which allows you to specify parameters like:

- `bits`: The target bit width for quantization (typically 4, 3, or 2)
- `group_size`: Size of weight groups for quantization (128 is recommended)
- `desc_act`: Whether to use desc_act (can be set to False for faster inference)

```mermaid
classDiagram
    class BaseQuantizeConfig {
        +bits: int
        +group_size: int
        +desc_act: bool
        +quant_method: str
        +__init__(bits, group_size, desc_act, quant_method)
    }
    
    class AutoGPTQForCausalLM {
        +from_pretrained(pretrained_model_dir, quantize_config)
        +quantize(examples)
        +save_quantized(save_dir)
        +from_quantized(quantized_dir, device)
    }
    
    BaseQuantizeConfig -- AutoGPTQForCausalLM : used by
```

Sources: [README.md:127-143](https://github.com/PanQiWei/AutoGPTQ/blob/main/README.md)

## Inference and Generation

After quantizing and saving a model, you can load it for inference using `AutoGPTQForCausalLM.from_quantized()`. The quantized model supports standard text generation methods.

There are two main ways to perform inference with quantized models:

1. Using the `generate()` method directly:
   ```python
   # Load the tokenizer and model
   tokenizer = AutoTokenizer.from_pretrained(model_name_or_path)
   model = AutoGPTQForCausalLM.from_quantized(quantized_model_dir, device="cuda:0")
   
   # Generate text
   input_ids = tokenizer("Hello, I am", return_tensors="pt").input_ids.to(model.device)
   outputs = model.generate(input_ids=input_ids, max_length=50)
   response = tokenizer.decode(outputs[0])
   ```

2. Using Hugging Face's `TextGenerationPipeline`:
   ```python
   # Create a pipeline
   pipeline = TextGenerationPipeline(model=model, tokenizer=tokenizer)
   
   # Generate text
   response = pipeline("Hello, I am")[0]["generated_text"]
   ```

Sources: [README.md:169-170](https://github.com/PanQiWei/AutoGPTQ/blob/main/README.md)

## Advanced Quantization Options

### Customizing Quantization

You can customize the quantization process by adjusting various parameters:

| Parameter | Description | Recommended Value |
|-----------|-------------|------------------|
| `bits` | Target bit-width for quantization | 4 (best balance of quality/speed) |
| `group_size` | Size of weight groups for quantization | 128 |
| `desc_act` | Whether to use desc_act in quantization | False for faster inference |
| `quant_method` | Quantization method to use | "gptq" (default) |

### Backend Selection

AutoGPTQ supports multiple backends for optimized inference:

```mermaid
flowchart TD
    QB["Quantized Backend Selection"]
    
    subgraph "Backend Options"
        CUDA["CUDA Backend (Default)"]
        Triton["Triton Backend"]
        Exllama["Exllama Backend"]
        ExllamaV2["ExllamaV2 Backend"]
        Marlin["Marlin Backend"]
        QiGen["QiGen Backend"]
        HPU["HPU Backend"]
    end
    
    QB --> CUDA
    QB --> Triton
    QB --> Exllama
    QB --> ExllamaV2
    QB --> Marlin
    QB --> QiGen
    QB --> HPU
    
    CUDA -->|"Default"| FastInference["Fast Mixed-Precision Inference"]
    Triton -->|"use_triton=True"| OptimizedOps["Optimized Kernel Operations"]
    Exllama -->|"disable_exllama=False"| Speedup["~1.3x Speed for Int4"]
    ExllamaV2 -->|"use_exllama_v2=True"| ImprovedKernel["Improved Kernel Implementation"]
    Marlin -->|"use_marlin=True"| Int4FP16["Int4*FP16 Optimized Matrix Multiplication"]
```

To use the Marlin backend, which provides optimized int4*fp16 matrix multiplication:

```python
# Load with Marlin backend
model = AutoGPTQForCausalLM.from_quantized(
    quantized_model_dir, 
    device="cuda:0",
    use_marlin=True  # Enable Marlin backend
)
```

**Note**: Marlin is only available on Ampere GPUs (compute capability 8.0 or 8.6).

Sources: [README.md:332-337](https://github.com/PanQiWei/AutoGPTQ/blob/main/README.md)

## Integration with Hugging Face Hub

AutoGPTQ allows you to download quantized models from and upload quantized models to the Hugging Face Hub:

### Uploading to Hugging Face Hub

```python
# Upload to Hugging Face Hub
repo_id = f"your-username/model-name-4bit"
commit_message = f"Upload quantized model: {quantize_config.bits}bits, gr{quantize_config.group_size}"
model.push_to_hub(
    repo_id, 
    commit_message=commit_message, 
    use_auth_token=True,  # or your HF token
    use_safetensors=True
)
```

### Downloading from Hugging Face Hub

```python
# Download from Hugging Face Hub
model = AutoGPTQForCausalLM.from_quantized(
    "your-username/model-name-4bit", 
    device="cuda:0",
    use_safetensors=True
)
```

Sources: [README.md:145-163](https://github.com/PanQiWei/AutoGPTQ/blob/main/README.md)

## Evaluation Tasks

AutoGPTQ provides built-in evaluation tasks to assess model performance before and after quantization:

```mermaid
graph TD
    ET["Evaluation Tasks"]
    
    subgraph "Available Tasks"
        LMT["LanguageModelingTask"]
        SCT["SequenceClassificationTask"]
        TST["TextSummarizationTask"]
    end
    
    ET --> LMT
    ET --> SCT
    ET --> TST
    
    LMT --> Perplexity["Evaluate Perplexity"]
    SCT --> Accuracy["Measure Classification Accuracy"]
    TST --> ROUGE["Calculate ROUGE Scores"]
```

### Example: Sequence Classification

```python
from auto_gptq.eval_tasks import SequenceClassificationTask

task = SequenceClassificationTask(
    model=model,
    tokenizer=tokenizer,
    classes=["negative", "neutral", "positive"],
    data_name_or_path="cardiffnlp/tweet_sentiment_multilingual",
    prompt_col_name="prompt",
    label_col_name="label",
    num_samples=1000,
    sample_max_len=1024
)

# Run evaluation
result = task.run()
print(result)
```

Sources: [README.md:208-212](https://github.com/PanQiWei/AutoGPTQ/blob/main/README.md), [examples/README.md:45-53](https://github.com/PanQiWei/AutoGPTQ/blob/main/examples/README.md)

## Integration with PEFT

AutoGPTQ supports Parameter-Efficient Fine-Tuning (PEFT) methods for adapting quantized models:

```mermaid
flowchart TD
    QM["Quantized Model"] --> PEFT["PEFT Integration"]
    
    subgraph "PEFT Methods"
        LoRA["LoRA (Low-Rank Adaptation)"]
        AdaLoRA["AdaLoRA (Adaptive LoRA)"]
        AP["AdaptionPrompt (Llama-Adapter)"]
    end
    
    PEFT --> LoRA
    PEFT --> AdaLoRA
    PEFT --> AP
    
    LoRA --> |"GPTQLoraModel"| FT1["Fine-tune without modifying base weights"]
    AdaLoRA --> |"GPTQAdaLoraModel"| FT2["Adaptive rank fine-tuning"]
    AP --> |"AdaptionPromptModel"| FT3["Prepend trainable vectors to activations"]
```

### Example: Using LoRA with a Quantized Model

```python
from auto_gptq.utils.peft_utils import get_gptq_peft_model
from peft import LoraConfig

# Load quantized model
model = AutoGPTQForCausalLM.from_quantized(quantized_model_dir, device="cuda:0")

# Configure LoRA
peft_config = LoraConfig(
    r=8,  # rank
    lora_alpha=32,
    lora_dropout=0.1,
    target_modules=["q_proj", "v_proj"],
    bias="none"
)

# Get PEFT model
peft_model = get_gptq_peft_model(model, peft_config)

# Now you can fine-tune peft_model with standard PyTorch training
```

Sources: [examples/README.md:81-89](https://github.com/PanQiWei/AutoGPTQ/blob/main/examples/README.md)

## Model Support

AutoGPTQ supports a variety of model architectures:

| Model Type | Quantization | Inference | PEFT-LoRA | PEFT-AdaLoRA | PEFT-AdaptionPrompt |
|------------|--------------|-----------|-----------|--------------|---------------------|
| bloom | ✓ | ✓ | ✓ | ✓ | |
| gpt2 | ✓ | ✓ | ✓ | ✓ | |
| gpt_neox | ✓ | ✓ | ✓ | ✓ | ✓ |
| gptj | ✓ | ✓ | ✓ | ✓ | ✓ |
| llama | ✓ | ✓ | ✓ | ✓ | ✓ |
| moss | ✓ | ✓ | ✓ | ✓ | ✓ |
| opt | ✓ | ✓ | ✓ | ✓ | |
| gpt_bigcode | ✓ | ✓ | ✓ | ✓ | |
| codegen | ✓ | ✓ | ✓ | ✓ | |
| falcon | ✓ | ✓ | ✓ | ✓ | |

You can check if your model is supported by examining `model.config.model_type`. For example, models like WizardLM, Vicuna, and GPT4All all have the model type "llama" and are therefore supported.

Sources: [README.md:304-316](https://github.com/PanQiWei/AutoGPTQ/blob/main/README.md)

## FAQ and Troubleshooting

### Which Kernel is Used by Default?

AutoGPTQ defaults to using ExllamaV2 int4*fp16 kernel for matrix multiplication.

### How to Use Marlin Kernel?

Marlin is an optimized int4*fp16 kernel that can be enabled by setting `use_marlin=True` when loading a model. This kernel is only available on Ampere GPUs (compute capability 8.0 or 8.6).

### What Models are Supported?

AutoGPTQ supports a wide range of models, including Llama, GPT-2, Bloom, and more. You can check if your model is supported by comparing its `model.config.model_type` with the supported types in the [Model Support](#model-support) section.

### Performance Optimization Tips

1. Set `desc_act=False` in `BaseQuantizeConfig` to significantly speed up inference (with a slight potential impact on perplexity)
2. Use the appropriate backend for your hardware:
   - For Ampere GPUs, try `use_marlin=True`
   - For older GPUs, the default ExllamaV2 backend is usually optimal
3. For maximum throughput with beam search, use multiple beams

Sources: [README.md:331-337](https://github.com/PanQiWei/AutoGPTQ/blob/main/README.md)

---

