<!-- source: DeepWiki mcp.deepwiki.com · repo AutoGPTQ/AutoGPTQ · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/INSTALLATION.md](docs/INSTALLATION.md)
- [docs/NEWS_OR_UPDATE.md](docs/NEWS_OR_UPDATE.md)

</details>



AutoGPTQ is an efficient library for quantizing and running large language models based on the GPTQ algorithm. It provides user-friendly APIs that make it easy to convert full-precision models into weight-only quantized versions, significantly reducing memory requirements while maintaining performance. The library supports multiple model architectures, quantization methods, and backend implementations optimized for different hardware configurations.

For detailed installation instructions, see [Installation and Building](#5); for usage examples, see [Usage Guide](#6).

## High-Level Architecture

```mermaid
flowchart TD
    subgraph "Core Components"
        BaseG["BaseGPTQForCausalLM"] --> |"implements"| QProcess["Quantization Process"]
        BaseG --> |"exposes"| GInf["Generation & Inference"]
        AutoQ["AutoGPTQForCausalLM"] --> |"selects"| ModelImpls["Model Implementations"]
        ModelImpls --> BaseG
        QConfig["BaseQuantizeConfig"] --> BaseG
    end
    
    subgraph "Backends"
        QL["QuantLinear"] --> CUDA["CUDA Backend"]
        QL --> Triton["Triton Backend"]
        QL --> Exllama["Exllama Backend"]
        QL --> Marlin["Marlin Backend"]
        QL --> ExllamaV2["ExllamaV2 Backend"]
        QL --> Others["Other Backends"]
    end
    
    subgraph "Model Types"
        ModelImpls --> Llama["LlamaGPTQForCausalLM"]
        ModelImpls --> GPT2["GPT2GPTQForCausalLM"]
        ModelImpls --> Bloom["BloomGPTQForCausalLM"]
        ModelImpls --> OPT["OPTGPTQForCausalLM"]
        ModelImpls --> Mistral["MistralGPTQForCausalLM"]
    end
    
    BaseG --> |"uses"| QL
    User["User API"] --> AutoQ
```

Sources: [README.md:4-14](), [README.md:105-171]()

## Quantization and Inference Workflow

```mermaid
flowchart LR
    PT["Pretrained\nModel"] --> |"from_pretrained()"| UQM["Unquantized\nModel"]
    UQM --> |"quantize(examples)"| QProcess["Quantization\nProcess"]
    QProcess --> QM["Quantized\nModel"]
    QM --> |"save_quantized()"| QFS["Saved Model Files"]
    QFS --> |"from_quantized()"| LQM["Loaded\nQuantized Model"]
    LQM --> |"generate()"| Output["Text\nOutput"]
    
    subgraph "Quantization Process"
        direction TB
        QConfig["BaseQuantizeConfig\n- bits\n- group_size\n- desc_act"]
        Identify["Identify Layers\nto Quantize"]
        Apply["Apply GPTQ\nAlgorithm"]
        Pack["Pack Quantized\nWeights"]
        
        QConfig --> Identify
        Identify --> Apply
        Apply --> Pack
    end
```

Sources: [README.md:108-171]()

## Key Features

AutoGPTQ provides several key features that make it a powerful tool for large language model quantization and inference:

1. **Versatile Model Support**: Compatible with numerous model architectures including Llama, GPT-2, BLOOM, OPT, Mistral, Falcon, and more.

2. **Multiple Quantization Options**: Supports various quantization configurations:
   - Bit precision (4-bit, 3-bit, etc.)
   - Group size (typically 128)
   - Activation description (desc_act)

3. **Optimized Backend Implementations**:
   - CUDA kernels for NVIDIA GPUs
   - Exllama/ExllamaV2 kernels for optimized inference
   - Marlin for int4*fp16 matrix multiplication 
   - Triton for platform-independent acceleration
   - ROCm support for AMD GPUs
   - HPU support for Intel Gaudi accelerators

4. **Performance Benefits**:
   - Reduced memory footprint (up to 4x smaller than FP16)
   - Faster inference speed (benchmark results show up to 25-50% speed improvement)
   - Ability to run larger models on consumer-grade hardware

5. **Integration Capabilities**:
   - Hugging Face compatibility for easy model sharing
   - PEFT integration for fine-tuning quantized models
   - Evaluation framework for assessing model performance

Sources: [README.md:16-21](), [README.md:23-40](), [README.md:298-327]()

## System Requirements

AutoGPTQ has specific hardware and software requirements:

| Component | Requirement |
|-----------|-------------|
| Operating Systems | Linux and Windows (not available on macOS) |
| GPU Support | NVIDIA GPUs (Maxwell or higher architecture), AMD GPUs (with ROCm), Intel Gaudi 2 HPUs |
| CUDA Versions | 11.8, 12.1 (recommended) |
| ROCm Versions | 5.4.2, 5.6, 5.7 |
| Python | Compatible with PyTorch 2.x |

For optimal performance, NVIDIA GPUs with Ampere architecture (RTX 30 series, A100, etc.) are recommended, especially when using the Marlin kernel which requires compute capability 8.0 or 8.6.

Sources: [README.md:45-58](), [README.md:59-60](), [README.md:330-337](), [docs/INSTALLATION.md:1-19]()

## Basic Usage Example

AutoGPTQ provides a straightforward API for quantizing and using models. This simplified workflow demonstrates the key operations:

1. Load a pretrained model with quantization configuration
2. Prepare examples for calibration
3. Quantize the model
4. Save or upload the quantized model
5. Load the quantized model for inference

```python
# From pretrained model to quantized inference
from transformers import AutoTokenizer
from auto_gptq import AutoGPTQForCausalLM, BaseQuantizeConfig

# 1. Load model and prepare for quantization
tokenizer = AutoTokenizer.from_pretrained("facebook/opt-125m")
model = AutoGPTQForCausalLM.from_pretrained(
    "facebook/opt-125m", 
    BaseQuantizeConfig(bits=4, group_size=128, desc_act=False)
)

# 2. Prepare calibration examples
examples = [tokenizer("Example text for calibration")]

# 3. Quantize the model
model.quantize(examples)

# 4. Save quantized model
model.save_quantized("quantized-model-dir")

# 5. Load and use the quantized model
model = AutoGPTQForCausalLM.from_quantized("quantized-model-dir", device="cuda:0")
output = model.generate(**tokenizer("Hello, I am", return_tensors="pt").to(model.device))
```

Sources: [README.md:108-171]()

---

