# Page: Overview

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

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [auto_gptq/modeling/__init__.py](auto_gptq/modeling/__init__.py)
- [auto_gptq/modeling/_const.py](auto_gptq/modeling/_const.py)
- [auto_gptq/modeling/decilm.py](auto_gptq/modeling/decilm.py)
- [auto_gptq/modeling/longllama.py](auto_gptq/modeling/longllama.py)
- [auto_gptq/modeling/minicpm3.py](auto_gptq/modeling/minicpm3.py)
- [auto_gptq/modeling/qwen2.py](auto_gptq/modeling/qwen2.py)
- [auto_gptq/modeling/stablelmepoch.py](auto_gptq/modeling/stablelmepoch.py)
- [auto_gptq/modeling/xverse.py](auto_gptq/modeling/xverse.py)
- [auto_gptq/modeling/yi.py](auto_gptq/modeling/yi.py)
- [docs/INSTALLATION.md](docs/INSTALLATION.md)
- [docs/NEWS_OR_UPDATE.md](docs/NEWS_OR_UPDATE.md)

</details>



This page provides an overview of the main features of AutoGPTQ, a weight-only quantization library based on the GPTQ algorithm. AutoGPTQ enables efficient quantization and inference of large language models (LLMs) with user-friendly APIs. For detailed installation instructions, see [System Requirements](#1.2).

## Supported Model Architectures

AutoGPTQ supports a wide range of model architectures through its extensible framework, with specialized implementations for each architecture.

```mermaid
graph TD
    AutoGPTQ["AutoGPTQForCausalLM\n(Factory Class)"] --> |"selects implementation"| BaseGPTQ["BaseGPTQForCausalLM\n(Abstract Base Class)"]
    
    subgraph "Model Implementations"
        BaseGPTQ --> Llama["LlamaGPTQForCausalLM"]
        BaseGPTQ --> Mistral["MistralGPTQForCausalLM"]
        BaseGPTQ --> GPT2["GPT2GPTQForCausalLM"]
        BaseGPTQ --> OPT["OPTGPTQForCausalLM"]
        BaseGPTQ --> Bloom["BloomGPTQForCausalLM"]
        BaseGPTQ --> GPTJ["GPTJGPTQForCausalLM"]
        BaseGPTQ --> NeoX["GPTNeoXGPTQForCausalLM"]
        BaseGPTQ --> Baichuan["BaiChuanGPTQForCausalLM"]
        BaseGPTQ --> Yi["YiGPTQForCausalLM"]
        BaseGPTQ --> Others["Other Model Implementations"]
    end
    
    ModelMap["GPTQ_CAUSAL_LM_MODEL_MAP\n(Maps model types to implementations)"] --> AutoGPTQ
```

Sources: [auto_gptq/modeling/__init__.py:1-30](), [auto_gptq/modeling/_const.py:9-49]()

The system currently supports the following model architectures:

| Model Type               | Quantization | Inference | PEFT-LoRA | PEFT-AdaLoRA | PEFT-AdaptionPrompt |
|--------------------------|--------------|-----------|-----------|--------------|--------------------|
| bloom                    | ✅           | ✅        | ✅        | ✅           | ❌                 |
| gpt2                     | ✅           | ✅        | ✅        | ✅           | ❌                 |
| gpt_neox                 | ✅           | ✅        | ✅        | ✅           | ✅*                |
| gptj                     | ✅           | ✅        | ✅        | ✅           | ✅*                |
| llama                    | ✅           | ✅        | ✅        | ✅           | ✅                 |
| moss                     | ✅           | ✅        | ✅        | ✅           | ✅*                |
| opt                      | ✅           | ✅        | ✅        | ✅           | ❌                 |
| gpt_bigcode              | ✅           | ✅        | ✅        | ✅           | ❌                 |
| codegen                  | ✅           | ✅        | ✅        | ✅           | ❌                 |
| falcon                   | ✅           | ✅        | ✅        | ✅           | ❌                 |
| mistral                  | ✅           | ✅        | ✅        | ✅           | ✅                 |
| mixtral                  | ✅           | ✅        | ✅        | ✅           | ✅                 |
| gemma/gemma2             | ✅           | ✅        | ✅        | ✅           | ✅                 |
| phi                      | ✅           | ✅        | ✅        | ✅           | ✅                 |
| qwen/qwen2               | ✅           | ✅        | ✅        | ✅           | ✅                 |

*Requires special PEFT branch

Sources: [README.md:304-316]()

## Quantization Capabilities

### Quantization Configuration

AutoGPTQ provides flexible configuration for model quantization through the `BaseQuantizeConfig` class:

- **Bit precision**: Supports 2-bit, 3-bit, 4-bit, and 8-bit quantization
- **Group size**: Configurable parameter (recommended value: 128)
- **desc_act**: Option to enable/disable descriptor-based activation quantization
  - Setting to False significantly speeds up inference but may slightly impact quality

```python
# Example configuration
quantize_config = BaseQuantizeConfig(
    bits=4,            # Quantize to 4-bit precision
    group_size=128,    # Recommended group size
    desc_act=False,    # Faster inference
)
```

Sources: [README.md:127-141]()

### Quantization Process

The quantization workflow follows these key steps:

```mermaid
flowchart TD
    A["Pretrained Model"] --> B["AutoGPTQForCausalLM.from_pretrained()"]
    B --> C["Configure quantization parameters"]
    C --> D["model.quantize(examples)"]
    D --> E["Identify layers to quantize"]
    E --> F["Apply GPTQ algorithm"]
    F --> G["Pack quantized weights"]
    G --> H["Save quantized model"]
    H --> I["Load for inference"]
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px
    class D,E,F,G process
```

Sources: [README.md:134-147]()

## Quantization Backends

AutoGPTQ dynamically selects the most appropriate backend for quantized linear layers based on hardware and configuration parameters:

```mermaid
flowchart TD
    Config["BaseQuantizeConfig\n(bits, group_size, desc_act)"] --> DynamicImport["dynamically_import_QuantLinear()"]
    
    subgraph "Selection Parameters"
        P1["use_triton"]
        P2["disable_exllama"]
        P3["bits"]
        P4["group_size"]
        P5["use_marlin"]
        P6["hardware type"]
    end
    
    P1 --> DynamicImport
    P2 --> DynamicImport
    P3 --> DynamicImport
    P4 --> DynamicImport
    P5 --> DynamicImport
    P6 --> DynamicImport
    
    DynamicImport --> QuantLinear["Selected QuantLinear Implementation"]
    
    QuantLinear --> CUDA["CUDA Backend"]
    QuantLinear --> Triton["Triton Backend"]
    QuantLinear --> Exllama["Exllama Backend"]
    QuantLinear --> ExllamaV2["ExllamaV2 Backend"]
    QuantLinear --> Marlin["Marlin Backend"]
    QuantLinear --> QiGen["QiGen Backend"]
    QuantLinear --> HPU["HPU Backend"]
```

### CUDA Implementation

The default backend uses optimized CUDA kernels for different bit-widths and group sizes. It provides efficient matrix multiplication for quantized weights on NVIDIA GPUs.

### Exllama and ExllamaV2 Implementations

Exllama kernels provide significant speedups (at least 1.3x) for INT4 quantized models during inference. ExllamaV2 is the default INT4 kernel used by AutoGPTQ.

Sources: [README.md:330-332]()

### Marlin Implementation

Marlin is an optimized INT4×FP16 kernel for matrix multiplication, available on Ampere GPUs (compute capability 8.0 or 8.6). It can be enabled with `use_marlin=True` when loading models.

Sources: [README.md:334-336](), [README.md:18]()

### Other Backends

- **Triton**: Alternative backend for Linux users (note: doesn't support 3-bit quantization)
- **QiGen**: Specialized kernel for certain hardware configurations
- **HPU**: Support for Intel Gaudi 2 hardware acceleration

Sources: [README.md:55](), [README.md:90-101]()

## Inference Performance

Quantized models offer significant performance benefits:

### Inference Speed

| Model       | GPU          | Beams | FP16 (tokens/s) | GPTQ-INT4 (tokens/s) |
|-------------|--------------|-------|-----------------|----------------------|
| llama-7b    | 1×A100-40G   | 1     | 18.87           | 25.53                |
| llama-7b    | 1×A100-40G   | 4     | 68.79           | 91.30                |
| moss-moon 16b | 1×A100-40G | 1     | 12.48           | 15.25                |
| moss-moon 16b | 1×A100-40G | 4     | OOM             | 42.67                |
| gpt-j 6b    | 1×RTX3060-12G | 1    | OOM             | 29.55                |
| gpt-j 6b    | 1×RTX3060-12G | 4    | OOM             | 47.36                |

Sources: [README.md:25-40]()

Key performance benefits:
- Faster inference speed compared to FP16 models
- Reduced memory usage (approximately 4× smaller than FP16)
- Ability to run models on consumer hardware that would otherwise not fit in GPU memory

## Hardware Support

AutoGPTQ supports multiple hardware platforms:

- **NVIDIA GPUs**: Primary support with optimized CUDA kernels
- **AMD GPUs**: Support via ROCm for AMD MI series and other compatible hardware
- **Intel Gaudi 2**: Support for Intel's AI accelerators with specialized HPU backend
- **Multi-GPU deployment**: Models can be distributed across multiple GPUs

Sources: [README.md:47-53](), [README.md:78-90](), [README.md:90-101]()

## Integration with Hugging Face Ecosystem

AutoGPTQ seamlessly integrates with the Hugging Face ecosystem:

- **🤗 Transformers integration**: Models can be used with standard Transformers interfaces
- **Hugging Face Hub support**: Models can be saved to and loaded from the Hub
- **Tokenizer compatibility**: Works with Hugging Face tokenizers
- **Pipeline support**: Compatible with TextGenerationPipeline

```python
# Example of loading from Hub and using with pipeline
model = AutoGPTQForCausalLM.from_quantized(repo_id, device="cuda:0")
pipeline = TextGenerationPipeline(model=model, tokenizer=tokenizer)
print(pipeline("auto-gptq is")[0]["generated_text"])
```

Sources: [README.md:168-180](), [README.md:18-19]()

## Evaluation Tasks

AutoGPTQ provides built-in support for evaluating quantized models on various tasks:

- **LanguageModelingTask**: Perplexity evaluation
- **SequenceClassificationTask**: Text classification (sentiment, topic, etc.)
- **TextSummarizationTask**: ROUGE score evaluation

These tasks facilitate quantitative comparison between the original and quantized models.

Sources: [README.md:207-218](), [README.md:317-318]()

## PEFT Integration

AutoGPTQ integrates with Parameter-Efficient Fine-Tuning (PEFT) methods to allow further training of quantized models:

- **LoRA**: Low-Rank Adaptation for efficient fine-tuning
- **AdaLoRA**: Adaptive Low-Rank Adaptation
- **AdaptionPrompt**: For certain model architectures

This enables efficient adaptation of quantized models to specific domains or tasks without full fine-tuning.

Sources: [README.md:33-34](), [README.md:304-316]()

## Summary of Key Features

- **Wide model support**: 15+ model families including the latest architectures
- **Flexible quantization**: 2-bit to 8-bit precision with configurable parameters
- **Multiple backends**: Optimized implementations for different hardware
- **Significant speedups**: Up to 2× faster inference compared to FP16
- **Memory efficiency**: Run larger models on consumer hardware
- **Hugging Face integration**: Seamless workflow with transformers ecosystem
- **Evaluation tools**: Built-in tasks for quality assessment
- **PEFT support**: Fine-tune quantized models efficiently

Sources: [README.md:4-5](), [auto_gptq/modeling/_const.py:9-49](), [README.md:25-40]()

AutoGPTQ makes it easy to quantize and deploy large language models efficiently across a wide range of hardware platforms while maintaining good generation quality.

---

# Page: System Requirements

# System Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [auto_gptq/__init__.py](auto_gptq/__init__.py)
- [docs/INSTALLATION.md](docs/INSTALLATION.md)
- [docs/NEWS_OR_UPDATE.md](docs/NEWS_OR_UPDATE.md)
- [setup.py](setup.py)

</details>



This page documents the hardware and software requirements for using the AutoGPTQ library. AutoGPTQ is a GPU-accelerated implementation of the GPTQ quantization algorithm for large language models, so understanding these requirements is crucial for successful installation and operation. For information about installation procedures, see [Installation and Building](#5).

## Supported Platforms

AutoGPTQ is available on the following platforms:

| Platform | Support Status | Notes |
|----------|---------------|-------|
| Linux    | ✅ Supported  | Primary development platform |
| Windows  | ✅ Supported  | May require additional setup for CUDA compilation |
| macOS    | ❌ Not supported | Not compatible with any macOS version |

Sources: [README.md:46-48](), [docs/INSTALLATION.md:19-19]()

## Hardware Requirements

### GPU Requirements

AutoGPTQ relies on GPU acceleration for both quantization and inference. Different backend options have different hardware requirements:

```mermaid
flowchart TD
    subgraph "GPU Hardware Requirements"
        NVIDIA["NVIDIA GPUs"] --> NVIDIA_COMPUTE["Compute Capability ≥ 6.0 (Pascal or newer)"]
        NVIDIA_COMPUTE --> NVIDIA_MODELS["Supported GPUs:
        - RTX 30xx/40xx Series
        - RTX 20xx Series
        - GTX 16xx Series
        - GTX 10xx Series
        - A100, H100, etc."]
        
        NVIDIA_UNSUPPORTED["Unsupported GPUs: 
        - Maxwell architecture (GTX 9xx)
        - Kepler architecture (GTX 7xx/8xx)
        - Older generations"]
        
        NVIDIA --> NVIDIA_UNSUPPORTED
        
        AMD["AMD GPUs"] --> AMD_ROCM["Requires ROCm support"]
        AMD_ROCM --> AMD_VERSION["ROCm 5.4+ compatible GPUs"]
        
        INTEL["Intel Gaudi 2 HPUs"] --> INTEL_REQ["Special build requirements:
        - BUILD_CUDA_EXT=0 required
        - Uses optimized HPU kernels"]
    end
```

AutoGPTQ explicitly does not support NVIDIA GPUs with compute capabilities 3.5, 3.7, 5.0, 5.2, and 5.3 (Maxwell architecture or older).

Sources: [README.md:59-59](), [setup.py:48-48](), [setup.py:111-119](), [README.md:87-100]()

### Memory Requirements

The memory requirements for AutoGPTQ depend on the model size and quantization parameters:

| Model Size | Full Precision (FP16) Memory | 4-bit Quantized Memory | Minimum GPU VRAM |
|------------|------------------------------|------------------------|------------------|
| 7B         | ~14 GB                       | ~4 GB                  | 6GB recommended  |
| 13B        | ~26 GB                       | ~8 GB                  | 12GB recommended |
| 30B+       | 60+ GB                       | ~18+ GB                | 24GB recommended |

Memory requirements for quantization are typically higher than for inference, as the process needs to hold both the full-precision and quantized weights temporarily.

Sources: [README.md:25-40]()

## Software Requirements

### Python Version

AutoGPTQ requires Python 3.8 or newer:

```mermaid
flowchart LR
    subgraph "Python Compatibility"
        Python["Python Version"] --> Py38["Python 3.8"]
        Python --> Py39["Python 3.9"]
        Python --> Py310["Python 3.10"]
        Python --> Py311["Python 3.11"]
    end
```

Sources: [setup.py:34-39](), [setup.py:259-259]()

### PyTorch Requirements

AutoGPTQ has specific PyTorch version requirements based on the CUDA/ROCm version in use:

| AutoGPTQ Version | CUDA/ROCm Version | Required PyTorch Version |
|------------------|-------------------|--------------------------|
| 0.7.1+           | CUDA 11.8         | 2.2.1+cu118              |
| 0.7.1+           | CUDA 12.1         | 2.2.1+cu121              |
| 0.7.1+           | ROCm 5.7          | 2.2.1+rocm5.7            |
| 0.6.0            | CUDA 11.8         | 2.1.1+cu118              |
| 0.6.0            | CUDA 12.1         | 2.1.1+cu121              |
| 0.6.0            | ROCm 5.6          | 2.1.1+rocm5.6            |

The minimum PyTorch version required is 1.13.0.

Sources: [setup.py:132-132](), [docs/INSTALLATION.md:5-18]()

### Dependencies

AutoGPTQ has the following Python package dependencies:

```mermaid
flowchart TD
    subgraph "AutoGPTQ Dependencies"
        AutoGPTQ --> Core["Core Dependencies"]
        AutoGPTQ --> Optional["Optional Dependencies"]
        
        Core --> accelerate["accelerate>=0.26.0"]
        Core --> datasets["datasets"]
        Core --> sentencepiece["sentencepiece"]
        Core --> numpy["numpy"]
        Core --> rouge["rouge"]
        Core --> gekko["gekko"]
        Core --> torch["torch>=1.13.0"]
        Core --> safetensors["safetensors"]
        Core --> transformers["transformers>=4.31.0"]
        Core --> peft["peft>=0.5.0"]
        Core --> tqdm["tqdm"]
        Core --> threadpoolctl["threadpoolctl"]
        
        Optional --> triton["triton==2.0.0
        (Linux only)"]
        Optional --> pytest["pytest (for testing)"]
        Optional --> parameterized["parameterized (for testing)"]
    end
```

When building from source, additional packages are required:
- `numpy` and `gekko` for the build process
- For ROCm systems: `rocsparse-dev`, `hipsparse-dev`, `rocthrust-dev`, `rocblas-dev` and `hipblas-dev`

Sources: [setup.py:125-144](), [README.md:68-68](), [README.md:110-111]()

## Backend Options

AutoGPTQ supports multiple backends for quantized linear layers, each with different requirements:

```mermaid
flowchart LR
    subgraph "AutoGPTQ Backends"
        Backends["AutoGPTQ Backends"] --> CUDA["CUDA Backend (Default)"]
        Backends --> Exllama["Exllama Backend"]
        Backends --> ExllamaV2["ExllamaV2 Backend (Default)"]
        Backends --> Triton["Triton Backend"]
        Backends --> ROCm["ROCm Backend"]
        Backends --> Marlin["Marlin Backend"]
        Backends --> QiGen["QiGen Backend"]
        Backends --> HPU["HPU Backend"]
        
        CUDA --> CUDA_REQ["Requirements:
        - NVIDIA GPU
        - CUDA Toolkit
        - Compatible PyTorch"]
        
        Exllama --> Exllama_REQ["Requirements:
        - NVIDIA GPU
        - Optimized kernels"]
        
        ExllamaV2 --> ExllamaV2_REQ["Requirements:
        - NVIDIA GPU
        - Used by default for int4xfp16"]
        
        Triton --> Triton_REQ["Requirements:
        - Linux only
        - Install with [triton] extra
        - No 3-bit quantization support"]
        
        ROCm --> ROCm_REQ["Requirements:
        - AMD GPU
        - ROCm 5.4+
        - ROCm-compatible PyTorch"]
        
        Marlin --> Marlin_REQ["Requirements:
        - Ampere GPUs (compute 8.0/8.6)
        - CUDA Toolkit
        - use_marlin=True flag"]
        
        QiGen --> QiGen_REQ["Requirements:
        - Not on Windows/ARM
        - CPU extensions for vectorization"]
        
        HPU --> HPU_REQ["Requirements:
        - Intel Gaudi 2
        - BUILD_CUDA_EXT=0"]
    end
```

Marlin is an optimized kernel for int4*fp16 matrix multiplication available only on devices with compute capability 8.0 or 8.6 (Ampere GPUs).

Sources: [README.md:330-338](), [README.md:55-55](), [setup.py:198-211](), [README.md:87-100]()

## Build Requirements

### CUDA Build Requirements

When building with CUDA support (default):

- CUDA Toolkit matching your PyTorch CUDA version
- For Windows: `CUDA_PATH` environment variable must be set to your CUDA installation
- C++ compiler (g++ is used by default)
- If using environment variable `TORCH_CUDA_ARCH_LIST` to specify architectures, they must be Pascal (6.x) or newer

### ROCm Build Requirements

For building with ROCm support:

- Set `ROCM_VERSION` environment variable (e.g., `ROCM_VERSION=5.6`)
- Optionally set `PYTORCH_ROCM_ARCH` for specific architecture (e.g., `gfx90a` for MI200 series)
- Required packages: `rocsparse-dev`, `hipsparse-dev`, `rocthrust-dev`, `rocblas-dev`, and `hipblas-dev`

### Intel Gaudi 2 Build Requirements

For Intel Gaudi 2 HPUs:

- Set environment variable `BUILD_CUDA_EXT=0` to disable CUDA extension building
- Requires commit 65c2e15 or later

Sources: [README.md:61-100](), [setup.py:77-123](), [setup.py:149-251]()

## Compatible Model Types

AutoGPTQ supports quantization and inference for the following model types:

| Model Type | Quantization | Inference | PEFT-LoRA | PEFT-AdaLoRA |
|------------|--------------|-----------|-----------|--------------|
| bloom      | ✅           | ✅        | ✅        | ✅           |
| gpt2       | ✅           | ✅        | ✅        | ✅           |
| gpt_neox   | ✅           | ✅        | ✅        | ✅           |
| gptj       | ✅           | ✅        | ✅        | ✅           |
| llama      | ✅           | ✅        | ✅        | ✅           |
| moss       | ✅           | ✅        | ✅        | ✅           |
| opt        | ✅           | ✅        | ✅        | ✅           |
| gpt_bigcode| ✅           | ✅        | ✅        | ✅           |
| codegen    | ✅           | ✅        | ✅        | ✅           |
| falcon     | ✅           | ✅        | ✅        | ✅           |

Sources: [README.md:299-316]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/modeling/_base.py](auto_gptq/modeling/_base.py)
- [auto_gptq/modeling/_utils.py](auto_gptq/modeling/_utils.py)
- [auto_gptq/modeling/auto.py](auto_gptq/modeling/auto.py)
- [auto_gptq/modeling/baichuan.py](auto_gptq/modeling/baichuan.py)

</details>



This page documents the fundamental architecture of AutoGPTQ, explaining the core components that enable efficient quantization and inference of large language models. It covers the central classes, their relationships, and the key processes that make up the system's foundation.

For information about specific model implementations, see [Model Implementations](#3). For details on quantized linear layers and their backends, see [Quantized Linear Layers](#4).

## System Overview

AutoGPTQ is built around a hierarchical architecture that separates model-agnostic quantization logic from model-specific implementations. The system uses a factory pattern to dynamically select the appropriate model implementation based on architecture type.

```mermaid
classDiagram
    class BaseGPTQForCausalLM {
        +quantize(examples)
        +save_quantized()
        +from_pretrained()
        +from_quantized()
        +forward()
        +generate()
    }
    
    class AutoGPTQForCausalLM {
        +from_pretrained()
        +from_quantized()
        +GPTQ_CAUSAL_LM_MODEL_MAP
    }
    
    BaseGPTQForCausalLM <|-- LlamaGPTQForCausalLM
    BaseGPTQForCausalLM <|-- GPT2GPTQForCausalLM
    BaseGPTQForCausalLM <|-- MistralGPTQForCausalLM
    BaseGPTQForCausalLM <|-- OtherModelImplementations
    
    AutoGPTQForCausalLM ..> GPTQ_CAUSAL_LM_MODEL_MAP: "uses"
    GPTQ_CAUSAL_LM_MODEL_MAP ..> BaseGPTQForCausalLM: "maps to implementations"
    
    class QuantLinear {
        +pack()
        +forward()
    }
    
    BaseGPTQForCausalLM ..> QuantLinear: "uses during quantization"
```

Sources:
- [auto_gptq/modeling/_base.py:90-419](auto_gptq/modeling/_base.py:90-419)
- [auto_gptq/modeling/auto.py:35-66](auto_gptq/modeling/auto.py:35-66)
- [auto_gptq/modeling/auto.py:69-168](auto_gptq/modeling/auto.py:69-168)

## BaseGPTQForCausalLM

The `BaseGPTQForCausalLM` class is the cornerstone of the system, providing the fundamental functionality for model quantization, loading, and inference. It serves as a base class that all model-specific implementations inherit from.

```mermaid
flowchart TD
    subgraph "BaseGPTQForCausalLM Core Methods"
        A["from_pretrained()"] --> |"Load model"| B["quantize()"]
        B --> |"Apply GPTQ"| C["save_quantized()"]
        D["from_quantized()"] --> |"Load quantized model"| E["forward()/generate()"]
    end

    subgraph "Key Attributes"
        F["layer_type"] 
        G["layers_block_name"]
        H["outside_layer_modules"]
        I["inside_layer_modules"]
    end

    B --> J["find_layers()"]
    J --> K["GPTQ algorithm"]
    K --> L["pack_model()"]

    classDef method fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef attribute fill:#f9f9f9,stroke:#333,stroke-width:1px
    class A,B,C,D,E method
    class F,G,H,I attribute
```

Sources:
- [auto_gptq/modeling/_base.py:90-169](auto_gptq/modeling/_base.py:90-169)
- [auto_gptq/modeling/_base.py:175-399](auto_gptq/modeling/_base.py:175-399)
- [auto_gptq/modeling/_base.py:502-588](auto_gptq/modeling/_base.py:502-588)
- [auto_gptq/modeling/_base.py:590-689](auto_gptq/modeling/_base.py:590-689)
- [auto_gptq/modeling/_base.py:691-778](auto_gptq/modeling/_base.py:691-778)

### Key Properties

The `BaseGPTQForCausalLM` class defines several essential attributes that must be overridden by model-specific subclasses:

| Attribute | Purpose | Example Value |
|-----------|---------|---------------|
| `layer_type` | The type of layer module for quantization | `"DecoderLayer"` |
| `layers_block_name` | Path to the module containing model layers | `"model.layers"` |
| `outside_layer_modules` | Modules that aren't quantized | `["model.embed_tokens", "model.norm"]` |
| `inside_layer_modules` | Grouped lists of module names to quantize | `[["self_attn.q_proj"], ["mlp.gate_proj"]]` |

Sources:
- [auto_gptq/modeling/_base.py:91-95](auto_gptq/modeling/_base.py:91-95)
- [auto_gptq/modeling/baichuan.py:4-13](auto_gptq/modeling/baichuan.py:4-13)

### Loading and Initialization

The class provides two primary class methods for loading models:

1. `from_pretrained()` - Loads an unquantized model for subsequent quantization
2. `from_quantized()` - Loads an already quantized model for inference

The loading process involves:
- Getting the appropriate model configuration
- Ensuring compatibility with GPTQ
- Setting up device mapping for efficient memory usage
- Converting linear layers to quantized linear layers

Sources:
- [auto_gptq/modeling/_base.py:590-689](auto_gptq/modeling/_base.py:590-689)
- [auto_gptq/modeling/_base.py:691-778](auto_gptq/modeling/_base.py:691-778)

## Quantization Process

The quantization process is implemented in the `quantize()` method of `BaseGPTQForCausalLM`. This is the heart of AutoGPTQ's functionality, as it applies the GPTQ algorithm to transform a standard model into a quantized one.

```mermaid
flowchart TD
    A["quantize(examples)"] --> B["Prepare examples"]
    B --> C["Identify layers for quantization"]
    C --> D["Store layer inputs"]
    D --> E["Apply GPTQ to each layer"]
    
    subgraph "GPTQ Process"
        E --> F["Register forward hooks"]
        F --> G["Add batch data"]
        G --> H["Compute quantization parameters"]
        H --> I["fasterquant() - Calculate scales, zeros, group indices"]
    end
    
    I --> J["pack_model() - Replace linear with QuantLinear"]
    J --> K["Quantized Model"]
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px
    class A,B,C,D,E,F,G,H,I,J,K process
```

Sources:
- [auto_gptq/modeling/_base.py:175-399](auto_gptq/modeling/_base.py:175-399)
- [auto_gptq/modeling/_utils.py:257-324](auto_gptq/modeling/_utils.py:257-324)

### Key Steps

1. **Preparation**: The model is prepared for quantization by setting up hooks to capture layer inputs and outputs during forward passes.

2. **Layer Examination**: The system iterates through model layers, identifying which parts need to be quantized based on the `inside_layer_modules` attribute.

3. **Data Collection**: For each layer, calibration examples are processed to collect activation statistics, which are crucial for the GPTQ algorithm.

4. **Parameter Calculation**: The GPTQ algorithm calculates optimal quantization parameters (scales, zero points, and group indices) for each layer.

5. **Model Packing**: Finally, the `pack_model()` function replaces standard linear layers with their quantized equivalents and packs the quantization parameters into the model.

Sources:
- [auto_gptq/modeling/_base.py:175-277](auto_gptq/modeling/_base.py:175-277)
- [auto_gptq/modeling/_base.py:278-399](auto_gptq/modeling/_base.py:278-399)
- [auto_gptq/modeling/_utils.py:257-324](auto_gptq/modeling/_utils.py:257-324)

## AutoGPTQForCausalLM Factory

The `AutoGPTQForCausalLM` class implements a factory pattern that dynamically selects the appropriate model implementation based on the model architecture type. This allows the system to support a wide range of model architectures while maintaining a consistent API.

```mermaid
flowchart TD
    A["AutoGPTQForCausalLM.from_pretrained()"] --> B["Check model type"]
    B --> C["Lookup in GPTQ_CAUSAL_LM_MODEL_MAP"]
    C --> D["Call specific implementation"]
    
    E["AutoGPTQForCausalLM.from_quantized()"] --> F["Check model type"]
    F --> G["Lookup in GPTQ_CAUSAL_LM_MODEL_MAP"]
    G --> H["Call specific implementation"]
    
    subgraph "GPTQ_CAUSAL_LM_MODEL_MAP"
        I["llama: LlamaGPTQForCausalLM"]
        J["gpt2: GPT2GPTQForCausalLM"]
        K["mistral: MistralGPTQForCausalLM"]
        L["bloom: BloomGPTQForCausalLM"]
        M["Other implementations..."]
    end
    
    C --> I
    C --> J
    C --> K
    C --> L
    C --> M
    
    G --> I
    G --> J
    G --> K
    G --> L
    G --> M
```

Sources:
- [auto_gptq/modeling/auto.py:35-66](auto_gptq/modeling/auto.py:35-66)
- [auto_gptq/modeling/auto.py:69-168](auto_gptq/modeling/auto.py:69-168)

### Model Type Mapping

The `GPTQ_CAUSAL_LM_MODEL_MAP` dictionary maps model types to their corresponding implementation classes:

```python
GPTQ_CAUSAL_LM_MODEL_MAP = {
    "bloom": BloomGPTQForCausalLM,
    "gpt_neox": GPTNeoXGPTQForCausalLM,
    "gptj": GPTJGPTQForCausalLM,
    "gpt2": GPT2GPTQForCausalLM,
    "llama": LlamaGPTQForCausalLM,
    "opt": OPTGPTQForCausalLM,
    # ... many more model types
}
```

Each model-specific class inherits from `BaseGPTQForCausalLM` and overrides the attributes needed to correctly identify and process that particular model architecture.

Sources:
- [auto_gptq/modeling/auto.py:35-66](auto_gptq/modeling/auto.py:35-66)
- [auto_gptq/modeling/baichuan.py:4-13](auto_gptq/modeling/baichuan.py:4-13)

### Factory Methods

The `AutoGPTQForCausalLM` class provides two main factory methods:

1. **from_pretrained()**: Takes a model name or path, loads the unquantized model, and prepares it for quantization.
2. **from_quantized()**: Takes a path to an already quantized model and loads it for inference.

Both methods:
1. Determine the model type from the configuration
2. Look up the appropriate implementation class in `GPTQ_CAUSAL_LM_MODEL_MAP`
3. Call the corresponding method on that class to handle the request

Sources:
- [auto_gptq/modeling/auto.py:77-93](auto_gptq/modeling/auto.py:77-93)
- [auto_gptq/modeling/auto.py:96-168](auto_gptq/modeling/auto.py:96-168)

## Model Initiation and Quantization Flow

The complete flow of loading, quantizing, and using a model involves multiple steps across different components of the system. The following diagram illustrates this process:

```mermaid
sequenceDiagram
    participant User
    participant AutoFactory as AutoGPTQForCausalLM
    participant ModelImpl as Model Implementation
    participant BaseGPTQ as BaseGPTQForCausalLM
    participant GPTQ as GPTQ Algorithm
    participant QL as QuantLinear Backends
    
    User->>AutoFactory: from_pretrained(model_name, config)
    AutoFactory->>AutoFactory: check_and_get_model_type()
    AutoFactory->>ModelImpl: from_pretrained()
    ModelImpl->>BaseGPTQ: from_pretrained()
    BaseGPTQ-->>User: Model ready for quantization
    
    User->>BaseGPTQ: quantize(examples)
    BaseGPTQ->>BaseGPTQ: prepare_examples_for_quantization()
    BaseGPTQ->>BaseGPTQ: find_layers()
    BaseGPTQ->>GPTQ: For each layer, create GPTQ instance
    BaseGPTQ->>BaseGPTQ: Register forward hooks
    BaseGPTQ->>GPTQ: add_batch() for each example
    GPTQ->>GPTQ: fasterquant() calculates quantization parameters
    BaseGPTQ->>BaseGPTQ: pack_model()
    BaseGPTQ->>QL: Create QuantLinear for each layer
    BaseGPTQ->>QL: pack() with quantization parameters
    BaseGPTQ-->>User: Quantized model
    
    User->>BaseGPTQ: save_quantized()
    BaseGPTQ-->>User: Saved model files
    
    User->>AutoFactory: from_quantized(model_path)
    AutoFactory->>AutoFactory: check_and_get_model_type()
    AutoFactory->>ModelImpl: from_quantized()
    ModelImpl->>BaseGPTQ: from_quantized()
    BaseGPTQ->>BaseGPTQ: Convert linear layers to QuantLinear
    BaseGPTQ->>BaseGPTQ: Load quantization parameters
    BaseGPTQ-->>User: Ready for inference
    
    User->>BaseGPTQ: generate()
    BaseGPTQ->>BaseGPTQ: forward()
    BaseGPTQ-->>User: Generated text
```

Sources:
- [auto_gptq/modeling/auto.py:77-93](auto_gptq/modeling/auto.py:77-93)
- [auto_gptq/modeling/auto.py:96-168](auto_gptq/modeling/auto.py:96-168)
- [auto_gptq/modeling/_base.py:175-399](auto_gptq/modeling/_base.py:175-399)
- [auto_gptq/modeling/_base.py:502-588](auto_gptq/modeling/_base.py:502-588)
- [auto_gptq/modeling/_base.py:412-419](auto_gptq/modeling/_base.py:412-419)

## Quantized Linear Layer Selection

A critical component of the AutoGPTQ system is the selection and initialization of the appropriate quantized linear layer implementation. The system supports multiple backends including CUDA, Triton, Exllama, Marlin, ExllamaV2, and QiGen.

```mermaid
flowchart TD
    A["dynamically_import_QuantLinear()"] --> B{"Select Backend"}
    
    B -->|use_triton=True| C["Triton Backend"]
    B -->|disable_exllama=False| D["Exllama Backend"]
    B -->|disable_exllamav2=False| E["ExllamaV2 Backend"]
    B -->|use_marlin=True| F["Marlin Backend"]
    B -->|use_qigen=True| G["QiGen Backend"]
    B -->|use_tritonv2=True| H["TritonV2 Backend"]
    B -->|None of the above| I["CUDA Backend"]
    
    C --> J["QuantLinear Implementation"]
    D --> J
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
    
    J -->|"pack()"| K["Quantized Model"]
```

Sources:
- [auto_gptq/modeling/_utils.py:69-148](auto_gptq/modeling/_utils.py:69-148)
- [auto_gptq/modeling/_utils.py:257-324](auto_gptq/modeling/_utils.py:257-324)

### Backend Selection Logic

The `make_quant()` function in `_utils.py` handles the selection of the appropriate `QuantLinear` implementation based on parameters such as:

- `use_triton`: Whether to use the Triton backend
- `disable_exllama`: Whether to disable the Exllama backend
- `disable_exllamav2`: Whether to disable the ExllamaV2 backend
- `use_marlin`: Whether to use the Marlin backend
- `use_qigen`: Whether to use the QiGen backend
- `bits`: Quantization bit width (typically 2, 3, 4, or 8)
- `group_size`: Size of groups for quantization

The selected `QuantLinear` implementation is then used to replace standard linear layers in the model during the quantization process.

Sources:
- [auto_gptq/modeling/_utils.py:69-102](auto_gptq/modeling/_utils.py:69-102)
- [auto_gptq/modeling/_utils.py:103-148](auto_gptq/modeling/_utils.py:103-148)

## Summary

The core architecture of AutoGPTQ revolves around:

1. **BaseGPTQForCausalLM**: The foundational class that implements quantization and inference logic
2. **AutoGPTQForCausalLM**: A factory class that selects appropriate model implementations
3. **Model-specific implementations**: Classes that inherit from `BaseGPTQForCausalLM` and customize it for specific model architectures
4. **Quantized linear layers**: Various backend implementations that optimize inference for different hardware and scenarios
5. **GPTQ algorithm**: The quantization algorithm that determines optimal quantization parameters

This architecture enables AutoGPTQ to support a wide range of model architectures while providing efficient quantization and inference capabilities.

---

# Page: BaseGPTQForCausalLM

# BaseGPTQForCausalLM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/modeling/_base.py](auto_gptq/modeling/_base.py)
- [auto_gptq/modeling/_utils.py](auto_gptq/modeling/_utils.py)

</details>



## Introduction

`BaseGPTQForCausalLM` is the core abstract base class at the center of the AutoGPTQ library. It implements the quantization process and inference capabilities for causal language models using the GPTQ algorithm. This class serves as the foundation for all model-specific implementations and handles the complex process of quantizing model weights while maintaining performance.

For information about the factory class that selects appropriate model implementations, see [AutoGPTQForCausalLM Factory](#2.3).

Sources: [auto_gptq/modeling/_base.py:90-1298]()

## Class Overview

`BaseGPTQForCausalLM` inherits from `nn.Module` and `PushToHubMixin`, providing both PyTorch module functionality and the ability to push models to the Hugging Face Hub. It defines crucial abstract attributes that must be implemented by subclasses and provides a comprehensive set of methods for model quantization, loading, saving, and inference.

```mermaid
classDiagram
    class "nn.Module" {
        +forward()
        +to()
    }
    
    class "PushToHubMixin" {
        +push_to_hub()
    }
    
    class "BaseGPTQForCausalLM" {
        +layer_type: str
        +layers_block_name: str
        +outside_layer_modules: List[str]
        +inside_layer_modules: List[List[str]]
        +lm_head_name: str
        +fused_attn_module_type
        +fused_mlp_module_type
        +model: PreTrainedModel
        +quantize_config: BaseQuantizeConfig
        +quantized: bool
        +quantize()
        +save_quantized()
        +from_pretrained()
        +from_quantized()
        +generate()
    }
    
    "nn.Module" <|-- "BaseGPTQForCausalLM"
    "PushToHubMixin" <|-- "BaseGPTQForCausalLM"
    
    class "Model Implementations" {
        +LlamaGPTQForCausalLM
        +GPT2GPTQForCausalLM
        +MistralGPTQForCausalLM
        +etc.
    }
    
    "BaseGPTQForCausalLM" <|-- "Model Implementations"
```

### Key Attributes

The class defines several important attributes that determine how quantization is applied:

```python
layer_type: str = None  # Type of layer that will be quantized (set by subclasses)
layers_block_name: str = None  # Name of the block containing the layers
outside_layer_modules: List[str] = None  # Modules excluded from quantization
inside_layer_modules: List[List[str]] = None  # Module patterns to quantize
lm_head_name: str = "lm_head"  # Name of the language model head
fused_attn_module_type: Optional[FusedBaseAttentionModule] = None  # Optional fused attention module
fused_mlp_module_type: Optional[FusedBaseMLPModule] = None  # Optional fused MLP module
```

These attributes must be set by subclasses to specify which parts of the model should be quantized and how.

Sources: [auto_gptq/modeling/_base.py:91-98]()

## Initialization and Configuration

### Constructor

The constructor initializes the model with its configuration:

```python
def __init__(
    self,
    model: PreTrainedModel,
    quantized: bool,
    quantize_config: BaseQuantizeConfig,
    is_triton_backend: bool = False,
    injected_fused_attention: bool = False,
    injected_fused_mlp: bool = False,
    trainable: bool = False,
):
```

- `model`: The underlying Hugging Face PreTrainedModel
- `quantized`: Boolean flag indicating if the model is already quantized
- `quantize_config`: Configuration for the quantization process
- `is_triton_backend`: Whether the Triton backend is used
- `injected_fused_attention`: Whether fused attention modules are injected
- `injected_fused_mlp`: Whether fused MLP modules are injected
- `trainable`: Whether the quantized model can be fine-tuned

Sources: [auto_gptq/modeling/_base.py:100-121]()

## Quantization Process

The quantization process is the core functionality of the class, implemented in the `quantize` method:

```mermaid
flowchart TD
    A["Start Quantization"] --> B["Validate Model State"]
    B --> C["Prepare Example Inputs"]
    C --> D["Capture Layer Inputs/Outputs"]
    D --> E["Process Each Layer"]
    
    subgraph "Layer Processing"
        E --> F["Find Quantizable Modules"]
        F --> G["Apply GPTQ to Each Module"]
        G --> H["Compute Quantization Parameters\n(scale, zero, g_idx)"]
        H --> I["Process Next Layer with\nOutputs from Current Layer"]
    end
    
    I --> J["Pack Quantized Weights"]
    J --> K["Mark Model as Quantized"]
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef subProcess fill:#f9f9f9,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5
    
    class A,B,C,D,J,K process
    class E,F,G,H,I subProcess
```

The quantization method takes calibration examples and processes them through the model to gather data for the GPTQ algorithm:

```python
@torch.inference_mode()
def quantize(
    self,
    examples: List[Dict[str, Union[List[int], torch.LongTensor]]],
    batch_size: int = 1,
    use_triton: bool = False,
    use_cuda_fp16: bool = True,
    autotune_warmup_after_quantized: bool = False,
    cache_examples_on_gpu: bool = True,
):
```

The key steps in this process are:

1. **Prepare examples**: Format and batch the calibration examples.
2. **Store inputs for each layer**: Register hooks to capture inputs to each layer.
3. **Quantize layer by layer**: For each layer:
   - Identify quantizable modules using the `inside_layer_modules` patterns
   - Apply GPTQ using the `fasterquant` method for each module
   - Store the quantization parameters (scale, zero, g_idx)
   - Feed the outputs of the current layer as inputs to the next layer
4. **Pack weights**: Use the `pack_model` function to replace linear layers with quantized versions and pack the weights.

This sequential quantization approach allows for efficient memory usage as only one layer needs to be in GPU memory at a time.

Sources: [auto_gptq/modeling/_base.py:176-398]()

### Quantization Parameters

The quantization is controlled by several parameters from `BaseQuantizeConfig`:

- `bits`: Bit-width for quantization (typically 2, 3, 4, or 8)
- `group_size`: Size of groups for quantization (-1 for per-channel quantization)
- `damp_percent`: Damping factor for GPTQ
- `desc_act`: Whether to use descending activation order
- `static_groups`: Whether to use static grouping

Sources: [auto_gptq/modeling/_base.py:340-345]()

## Loading and Saving Models

`BaseGPTQForCausalLM` provides two main class methods for loading models:

### From Pretrained

```python
@classmethod
def from_pretrained(
    cls,
    pretrained_model_name_or_path: str,
    quantize_config: BaseQuantizeConfig,
    max_memory: Optional[dict] = None,
    trust_remote_code: bool = False,
    torch_dtype: torch.dtype = torch.float16,
    **model_init_kwargs,
):
```

This method loads a non-quantized model from Hugging Face Hub or local path, preparing it for quantization.

Sources: [auto_gptq/modeling/_base.py:591-688]()

### From Quantized

```python
@classmethod
def from_quantized(
    cls,
    model_name_or_path: Optional[str],
    device_map: Optional[Union[str, Dict[str, Union[int, str]]]] = None,
    max_memory: Optional[dict] = None,
    device: Optional[Union[str, int]] = None,
    low_cpu_mem_usage: bool = False,
    use_triton: bool = False,
    use_qigen: bool = False,
    use_marlin: bool = False,
    torch_dtype: Optional[torch.dtype] = None,
    inject_fused_attention: bool = False,
    inject_fused_mlp: bool = False,
    use_cuda_fp16: bool = True,
    quantize_config: Optional[BaseQuantizeConfig] = None,
    model_basename: Optional[str] = None,
    use_safetensors: bool = True,
    trust_remote_code: bool = False,
    warmup_triton: bool = False,
    trainable: bool = False,
    disable_exllama: Optional[bool] = None,
    disable_exllamav2: bool = False,
    use_tritonv2: bool = False,
    checkpoint_format: Optional[str] = None,
    **kwargs,
):
```

This complex method handles loading an already quantized model. It supports multiple backends (CUDA, Triton, Exllama, Marlin, QiGen) and performs automatic device mapping for efficient memory usage.

Sources: [auto_gptq/modeling/_base.py:691-1247]()

### Saving Models

Models can be saved using:

```python
def save_quantized(
    self,
    save_dir: str,
    use_safetensors: bool = True,
    safetensors_metadata: Optional[Dict[str, str]] = None,
):
```

This saves the quantized model weights and configuration to disk. It supports safetensors format for more efficient storage.

Sources: [auto_gptq/modeling/_base.py:502-578]()

## Inference with Quantized Models

The class provides methods for running inference:

```python
def forward(self, *args, **kwargs):
    return self.model(*args, **kwargs)

def generate(self, **kwargs):
    """shortcut for model.generate"""
    with torch.inference_mode(), torch.amp.autocast(device_type=self.device.type):
        return self.model.generate(**kwargs)
```

The `generate` method provides text generation capabilities and automatically manages inference mode and automatic mixed precision for optimal performance.

Sources: [auto_gptq/modeling/_base.py:412-422]()

## Backend Integration System

A key feature of `BaseGPTQForCausalLM` is its support for multiple backends for quantized linear layers.

```mermaid
flowchart TD
    subgraph "Backend Selection"
        A["BaseGPTQForCausalLM"] --> B{"dynamically_import_QuantLinear()"}
        B --> |"use_triton=True"| C["Triton Backend"]
        B --> |"use_tritonv2=True"| D["Triton V2 Backend"]
        B --> |"disable_exllama=False"| E["Exllama Backend"]
        B --> |"disable_exllamav2=False"| F["ExllamaV2 Backend"]
        B --> |"use_marlin=True"| G["Marlin Backend"]
        B --> |"use_qigen=True"| H["QiGen Backend"]
        B --> |"default"| I["CUDA Backend"]
    end
    
    subgraph "Quantized Layer System"
        J["QuantLinear Base Class"] --> |"inherits"| K["CUDAQuantLinear"]
        J --> |"inherits"| L["TritonQuantLinear"]
        J --> |"inherits"| M["ExllamaQuantLinear"]
        J --> |"inherits"| N["ExllamaV2QuantLinear"]
        J --> |"inherits"| O["MarlinQuantLinear"]
        J --> |"inherits"| P["QiGenQuantLinear"]
    end
    
    C --> L
    D --> L
    E --> M
    F --> N
    G --> O
    H --> P
    I --> K
```

The backend selection is performed by the `from_quantized` method, which dynamically loads the appropriate `QuantLinear` implementation based on parameters like:
- `use_triton` / `use_tritonv2`: Use Triton-based implementation
- `disable_exllama` / `disable_exllamav2`: Control whether to use Exllama kernels
- `use_marlin`: Use Marlin implementation for fast int4*fp16 matrix multiplication
- `use_qigen`: Use QiGen backend

Each backend provides different performance characteristics and hardware compatibility.

Sources: [auto_gptq/modeling/_base.py:716-778](), [auto_gptq/modeling/_utils.py:92-102]()

## The Relationship Between Quantization and Model Layer Structure

Understanding how `BaseGPTQForCausalLM` identifies and quantizes specific layers is crucial:

```mermaid
flowchart TD
    A["HF PreTrainedModel"] --> B["BaseGPTQForCausalLM.quantize()"]
    
    B --> C{"Find layers based on\nlayers_block_name"}
    C --> D["Iterate through layers"]
    
    subgraph "Layer Processing"
        D --> E{"Find quantizable modules\nbased on inside_layer_modules"}
        E --> F["Apply GPTQ to modules"]
        F --> G["Compute quantization parameters"]
        G --> H["Store in quantizers dictionary"]
    end
    
    I["pack_model()"] --> J["Replace linear layers\nwith QuantLinear"]
    J --> K["Pack weights using\nQuantLinear.pack()"]
    
    D --> I
```

The class uses several key attributes to identify which parts of the model to quantize:

1. `layers_block_name`: Identifies the block containing the layers (e.g., `"model.layers"`)
2. `inside_layer_modules`: List of patterns that identify modules within layers that should be quantized
3. `outside_layer_modules`: List of module names that should be excluded from quantization

During quantization, the class:
1. Gets a reference to all the layers using `get_module_by_name_prefix(self.model, self.layers_block_name)`
2. For each layer, identifies the quantizable modules using the patterns in `inside_layer_modules`
3. Applies GPTQ to each module, computing quantization parameters
4. Finally calls `pack_model()` to replace the original linear layers with quantized versions

This structured approach allows model-specific implementations to customize exactly which parts of the model should be quantized.

Sources: [auto_gptq/modeling/_base.py:284-297](), [auto_gptq/modeling/_utils.py:45-54]()

## Model Device Mapping and Memory Management

`BaseGPTQForCausalLM` includes sophisticated handling of device placement and memory management:

```python
# Memory-efficient device mapping
if max_memory:
    if "disk" in max_memory:
        raise NotImplementedError("disk offload not support yet.")
    with accelerate.init_empty_weights():
        model = AutoModelForCausalLM.from_config(config, trust_remote_code=True)
    model.tie_weights()

    max_memory = accelerate.utils.get_balanced_memory(
        model,
        max_memory=max_memory,
        no_split_module_classes=[cls.layer_type],
        dtype=model_init_kwargs["torch_dtype"],
        low_zero=False,
    )
    model_init_kwargs["device_map"] = accelerate.infer_auto_device_map(
        model,
        max_memory=max_memory,
        no_split_module_classes=[cls.layer_type],
        dtype=model_init_kwargs["torch_dtype"],
    )
```

The class leverages Hugging Face's Accelerate library to:
1. Automatically distribute model layers across available devices (GPU, CPU)
2. Optimize memory usage by balancing the load
3. Ensure that certain module types (specified by `layer_type`) are not split across devices

This allows efficient loading and inference with large models that may not fit entirely in GPU memory.

Sources: [auto_gptq/modeling/_base.py:644-669]()

## Post-Quantization Optimizations

After quantization, `BaseGPTQForCausalLM` can apply additional optimizations:

### Fused Attention and MLP

The class can inject fused attention and MLP modules for faster inference:

```python
if inject_fused_attention:
    if cls.fused_attn_module_type is None:
        inject_fused_attention = False
        logger.warning(f"{cls.__name__} hasn't fused attention module yet, will skip inject fused attention.")
    else:
        cls.fused_attn_module_type.inject_to_model(
            model,
            use_triton=use_triton,
            group_size=quantize_config.group_size,
            use_cuda_fp16=use_cuda_fp16,
            desc_act=quantize_config.desc_act,
            trainable=trainable,
            bits=quantize_config.bits,
            disable_exllama=disable_exllama,
            disable_exllamav2=disable_exllamav2,
            use_tritonv2=use_tritonv2,
        )
```

These optimizations replace the standard attention and MLP modules with more efficient implementations that are specifically designed for quantized models.

Sources: [auto_gptq/modeling/_base.py:1184-1207]()

### Triton Warmup

For the Triton backend, the class can perform a warmup to optimize execution:

```python
if (use_triton or use_tritonv2) and warmup_triton:
    if use_tritonv2:
        from ..nn_modules.qlinear.qlinear_tritonv2 import QuantLinear
    else:
        from ..nn_modules.qlinear.qlinear_triton import QuantLinear

    QuantLinear.warmup(model, seqlen=model.seqlen)
```

This warmup executes the model with sample inputs to allow Triton to optimize its kernel execution.

Sources: [auto_gptq/modeling/_base.py:1215-1222]()

## Summary

`BaseGPTQForCausalLM` serves as the core foundation of the AutoGPTQ library, providing:

1. A structured approach to quantizing language models using the GPTQ algorithm
2. Support for multiple backends with different performance characteristics
3. Efficient memory management for large models
4. High-level APIs for loading, saving, and running inference with quantized models

Model-specific implementations inherit from this class and customize the quantization behavior by specifying which layers and modules should be quantized.

Integrations with Hugging Face's ecosystem (Transformers, Accelerate, Hub) make it easy to use quantized models in existing workflows.

Sources: [auto_gptq/modeling/_base.py:90-1298]()

---

# Page: Quantization Process

# Quantization Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/modeling/_base.py](auto_gptq/modeling/_base.py)
- [auto_gptq/modeling/_utils.py](auto_gptq/modeling/_utils.py)
- [auto_gptq/quantization/__init__.py](auto_gptq/quantization/__init__.py)
- [auto_gptq/quantization/config.py](auto_gptq/quantization/config.py)
- [auto_gptq/utils/accelerate_utils.py](auto_gptq/utils/accelerate_utils.py)
- [tests/pytest.ini](tests/pytest.ini)
- [tests/test_quantization.py](tests/test_quantization.py)

</details>



This document provides a technical explanation of the quantization process in AutoGPTQ, which transforms a full-precision model into a quantized one using the GPTQ algorithm. It focuses specifically on the algorithmic steps and implementation details of the quantization transformation. For information about loading and using already quantized models, see [Inference and Generation](#6.2).

## 1. Overview

AutoGPTQ's quantization is a post-training quantization technique that uses the GPTQ algorithm to efficiently compress transformer-based models with minimal accuracy loss. The process consists of four key phases:

```mermaid
flowchart TD
    A["Full-precision Model"] --> B["1. Preparation Phase"]
    B --> C["2. Data Collection Phase"]
    C --> D["3. Layer-wise Quantization Phase"]
    D --> E["4. Model Packing Phase"]
    E --> F["Quantized Model"]
    
    classDef phase fill:#f9f9f9,stroke:#333,stroke-width:1px
    class B,C,D,E phase
```

Sources: [auto_gptq/modeling/_base.py:176-398](). [auto_gptq/modeling/_utils.py:257-324]()

## 2. Key Components

Several components work together to implement the quantization process:

```mermaid
graph TD
    subgraph "Core Quantization Components"
        QMethod["BaseGPTQForCausalLM.quantize()"] --> |uses| GPTQ["GPTQ Algorithm"]
        QMethod --> |configures with| QConfig["BaseQuantizeConfig"]
        QMethod --> |identifies layers with| FindLayers["find_layers()"]
        QMethod --> |replaces layers with| MakeQuant["make_quant()"]
        QMethod --> |finishes with| Pack["pack_model()"]
    end
    
    subgraph "Quantization Parameters"
        QConfig --> Bits["bits (2,3,4,8)"]
        QConfig --> GroupSize["group_size"]
        QConfig --> DampPercent["damp_percent"]
        QConfig --> DescAct["desc_act"]
        QConfig --> StaticGroups["static_groups"]
        QConfig --> Sym["sym"]
    end
    
    subgraph "Layer Transformation"
        MakeQuant --> |creates| QL["QuantLinear"]
        QL --> |compresses| Weights["weights"]
        QL --> |optimizes| Inference["inference"]
    end
```

Sources: [auto_gptq/modeling/_base.py:90-101](), [auto_gptq/quantization/config.py:57-69]()

## 3. Quantization Configuration

The `BaseQuantizeConfig` class defines the parameters that control the quantization process:

| Parameter | Default | Description |
|-----------|---------|-------------|
| bits | 4 | Quantization precision (2, 3, 4, or 8 bits) |
| group_size | -1 | Number of weights that share a scale/zero (-1 = per-output-channel) |
| damp_percent | 0.01 | Damping factor for numerical stability (0-1) |
| desc_act | True | Whether to use descending activation order |
| static_groups | False | Whether to use static grouping of weights |
| sym | True | Whether to use symmetric quantization |
| true_sequential | True | Whether to quantize layers sequentially |

Sources: [auto_gptq/quantization/config.py:57-69]()

## 4. Detailed Quantization Process

### 4.1 Preparation Phase

```mermaid
flowchart TD
    A["quantize() method called"] --> B["Check if model is already quantized"]
    B --> C["Validate quantization method"]
    C --> D["Check Triton availability"]
    D --> E["Handle device mapping"]
    E --> F["Initialize data containers"]
    F --> G["Prepare examples for quantization"]
    G --> H["Setup for forward passes"]
```

During preparation:

1. The method validates that the model isn't already quantized
2. It checks that the quantization method is supported
3. It handles device mapping for large models
4. It prepares containers for layer inputs, masks, and position IDs
5. It preprocesses examples for calibration

Sources: [auto_gptq/modeling/_base.py:176-215]()

### 4.2 Input Collection Phase

```mermaid
flowchart TD
    A["Register input collection hook"] --> B["Run forward pass for each example"]
    B --> C["Store inputs/outputs for each layer"]
    C --> D["Remove hook"]
    D --> E["Return collected data to CPU"]
```

This phase:

1. Registers a forward pre-hook on the first layer to capture inputs
2. Runs a forward pass on each example to collect layer inputs
3. Stores these inputs for use during the quantization phase
4. Moves model components back to their original devices

Sources: [auto_gptq/modeling/_base.py:221-282]()

### 4.3 Layer-wise Quantization Phase

This is the core phase where each layer is quantized:

```mermaid
flowchart TD
    A["For each layer in model"] --> B["Move layer to target device"]
    B --> C["Find linear sublayers to quantize"]
    C --> D["Initialize GPTQ for each sublayer"]
    
    D --> E["Register forward hooks to collect activations"]
    E --> F["Run forward passes with collected inputs"]
    F --> G["Remove hooks"]
    
    G --> H["For each sublayer"] 
    H --> I["Compute optimal quantized weights with GPTQ"]
    I --> J["Store quantizers (scale, zero, g_idx)"]
    
    J --> K["Run layer forward pass with original weights"]
    K --> L["Store outputs for next layer input"]
    L --> M["Move layer back to original device"]
    
    M --> |"Next layer"| A
```

For each layer, the process:

1. Finds linear operations to quantize
2. Uses per-layer sequential GPTQ or grouped GPTQ based on configuration
3. Calls the `fasterquant` method which:
   - Computes quantization parameters (scale, zero, group indices)
   - Minimizes the error introduced by quantization
4. Runs the layer with original weights to produce outputs for the next layer

Sources: [auto_gptq/modeling/_base.py:284-377]()

### 4.4 Model Packing Phase

```mermaid
flowchart TD
    A["Call pack_model() function"] --> B["Identify all layers to pack"]
    B --> C["Create QuantLinear replacements"]
    C --> D["For each layer to quantize"]
    D --> E["Pack layer with scale, zero, g_idx"]
    E --> F["Return packed layer to original device"]
    F --> |"Next layer"| D
    D --> G["Restore model device mapping"]
    G --> H["Set model.quantized = True"]
```

The packing phase:

1. Calls `pack_model()` to find all layers to be quantized
2. For each layer, replaces it with a `QuantLinear` module
3. Each `QuantLinear` module packs the weights using:
   - Scales and zero points from quantization
   - Group indices for activation-aware quantization
4. Finally, restores the model's device mapping

Sources: [auto_gptq/modeling/_base.py:379-398](), [auto_gptq/modeling/_utils.py:257-324]()

## 5. Implementation of GPTQ Algorithm

The GPTQ class implements the core algorithm from the paper "GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers" using a layer-by-layer Hessian-based quantization approach:

1. For each layer, collect input activations through forward passes
2. For each output dimension:
   - Compute the Hessian vector product (HVP) using collected activations
   - Quantize weights sequentially, adjusting remaining weights to minimize error
   - Store quantization parameters (scale, zero, group_idx)

The algorithm makes two key optimizations in the implementation:
- Descending activation ordering (when `desc_act=True`)
- Grouping of weights to share quantization parameters (controlled by `group_size`)

Sources: [auto_gptq/modeling/_base.py:338-351]()

## 6. Code Flow Walkthrough

Here's a detailed walkthrough of the code execution during quantization:

```mermaid
sequenceDiagram
    participant User
    participant AGPTQ as AutoGPTQForCausalLM
    participant BGPTQ as BaseGPTQForCausalLM
    participant Utils as _utils.py
    participant GPTQ as GPTQ algorithm
    
    User->>AGPTQ: from_pretrained(model_name)
    AGPTQ->>BGPTQ: Create instance
    User->>BGPTQ: quantize(examples)
    
    BGPTQ->>BGPTQ: _prepare_examples_for_quantization()
    BGPTQ->>Utils: find_layers(model)
    
    loop For each batch of examples
        BGPTQ->>BGPTQ: Register hooks
        BGPTQ->>BGPTQ: model(**example)
        BGPTQ->>BGPTQ: Store layer inputs
    end
    
    loop For each layer
        BGPTQ->>Utils: find_layers(layer)
        
        loop For each group of modules
            BGPTQ->>GPTQ: Create GPTQ instance for module
            BGPTQ->>GPTQ: Configure quantizer
            
            loop For each batch
                BGPTQ->>BGPTQ: Run layer with stored inputs
                BGPTQ->>GPTQ: Add batch (inputs, outputs)
            end
            
            BGPTQ->>GPTQ: fasterquant()
            GPTQ-->>BGPTQ: Return scale, zero, g_idx
        end
        
        BGPTQ->>BGPTQ: Store layer outputs as inputs for next layer
    end
    
    BGPTQ->>Utils: pack_model(model, quantizers)
    Utils->>Utils: make_quant(model)
    
    loop For each quantized layer
        Utils->>Utils: Create and configure QuantLinear
        Utils->>Utils: layer.pack(weights, scale, zero, g_idx)
    end
    
    BGPTQ->>BGPTQ: Set model.quantized = True
    BGPTQ-->>User: Return quantized model
```

Sources: [auto_gptq/modeling/_base.py:176-398](), [auto_gptq/modeling/_utils.py:257-324]()

## 7. Saving and Loading Quantized Models

After quantization, the model can be saved to disk using `save_quantized()` or `save_pretrained()`:

```mermaid
flowchart TD
    A["Quantized Model"] --> B["save_quantized()"]
    B --> C["Save model state_dict"]
    C --> D["Save quantization config"]
    D --> E["Disk Storage"]
    
    F["Disk Storage"] --> G["from_quantized()"]
    G --> H["Load config and state_dict"]
    H --> I["Create QuantLinear layers"]
    I --> J["Loaded Quantized Model"]
```

The saved model includes:
- The quantized weights in a compact format
- Metadata about the quantization process
- The model architecture configuration

Sources: [auto_gptq/modeling/_base.py:502-588]()

## 8. Best Practices

When using the quantization process:

1. **Examples selection**: Use diverse, representative text examples that cover the typical use case of your model.
2. **Batch size**: Smaller batch sizes provide more granular calibration data but increase quantization time.
3. **Quantization bit depth**: 4-bit is typically the sweet spot for quality vs size; 3 or 2-bit will be smaller but with more quality degradation.
4. **Group size**: A value of 128 is often a good default. Smaller values preserve more accuracy but result in larger models.
5. **Device management**: For large models, consider enabling device offloading during quantization.

Sources: [auto_gptq/modeling/_base.py:176-398](), [tests/test_quantization.py:1-75]()

---

# Page: AutoGPTQForCausalLM Factory

# AutoGPTQForCausalLM Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/modeling/auto.py](auto_gptq/modeling/auto.py)
- [auto_gptq/modeling/baichuan.py](auto_gptq/modeling/baichuan.py)

</details>



This document describes the `AutoGPTQForCausalLM` class, which implements the factory pattern to dynamically select and instantiate appropriate model-specific implementations for GPTQ quantization. This factory is a key component in the AutoGPTQ system that enables a consistent API across different model architectures.

For information about the base class used by all model implementations, see [BaseGPTQForCausalLM](#2.1). For details on the quantization process itself, see [Quantization Process](#2.2).

## Purpose and Role

The `AutoGPTQForCausalLM` factory serves as the primary entry point for users working with the AutoGPTQ library. It has two main responsibilities:

1. Detecting the architecture type of a given model
2. Routing to the appropriate model-specific implementation class

By centralizing model detection and instantiation, the factory pattern allows users to interact with a single consistent interface without needing to know the underlying model-specific details.

```mermaid
graph TD
    subgraph "User Code"
        UC["User Code"]
    end
    
    subgraph "Factory Layer"
        AF["AutoGPTQForCausalLM"]
        MT["Model Type Detection"]
    end
    
    subgraph "Implementation Layer"
        LI["LlamaGPTQForCausalLM"]
        MI["MistralGPTQForCausalLM"] 
        GI["GPT2GPTQForCausalLM"]
        OI["OPTGPTQForCausalLM"]
        BI["BloomGPTQForCausalLM"]
        XI["Other Implementations..."]
    end
    
    UC -->|"from_pretrained()/from_quantized()"| AF
    AF -->|"Detects model type"| MT
    MT -->|"llama"| LI
    MT -->|"mistral"| MI
    MT -->|"gpt2"| GI
    MT -->|"opt"| OI
    MT -->|"bloom"| BI
    MT -->|"other types"| XI
```

**Figure: Factory Pattern in AutoGPTQForCausalLM**

Sources: [auto_gptq/modeling/auto.py:69-95](). [auto_gptq/modeling/auto.py:35-66]()

## Implementation Details

The `AutoGPTQForCausalLM` class is not meant to be instantiated directly. Instead, it provides two class methods that serve as factory methods:

```mermaid
classDiagram
    class AutoGPTQForCausalLM {
        +GPTQ_CAUSAL_LM_MODEL_MAP
        +from_pretrained(pretrained_model_name_or_path, quantize_config, ...)
        +from_quantized(model_name_or_path, device_map, ...)
    }
    
    class BaseGPTQForCausalLM {
        +from_pretrained()
        +from_quantized()
        +quantize()
        +save_quantized()
    }
    
    class LlamaGPTQForCausalLM {
        +layer_type
        +layers_block_name
        +outside_layer_modules
        +inside_layer_modules
    }
    
    class MistralGPTQForCausalLM {
        +layer_type
        +layers_block_name
        +outside_layer_modules
        +inside_layer_modules
    }
    
    class GPT2GPTQForCausalLM {
        +layer_type
        +layers_block_name
        +outside_layer_modules
        +inside_layer_modules
    }
    
    AutoGPTQForCausalLM ..> BaseGPTQForCausalLM : Uses
    BaseGPTQForCausalLM <|-- LlamaGPTQForCausalLM
    BaseGPTQForCausalLM <|-- MistralGPTQForCausalLM
    BaseGPTQForCausalLM <|-- GPT2GPTQForCausalLM
```

**Figure: Class Diagram of AutoGPTQForCausalLM and Model Implementations**

Sources: [auto_gptq/modeling/auto.py:35-66](). [auto_gptq/modeling/auto.py:69-71]()

### Model Type Mapping

The factory maintains a comprehensive dictionary (`GPTQ_CAUSAL_LM_MODEL_MAP`) that maps model architecture types to their specific implementation classes:

```python
GPTQ_CAUSAL_LM_MODEL_MAP = {
    "bloom": BloomGPTQForCausalLM,
    "gpt_neox": GPTNeoXGPTQForCausalLM,
    "gpt2": GPT2GPTQForCausalLM,
    "llama": LlamaGPTQForCausalLM,
    "opt": OPTGPTQForCausalLM,
    "mistral": MistralGPTQForCausalLM,
    # Many other mappings...
}
```

Each model implementation inherits from `BaseGPTQForCausalLM` and customizes the quantization and inference process for its specific architecture.

Sources: [auto_gptq/modeling/auto.py:35-66]()

## Factory Methods

### from_pretrained Method

This method is used to load a pretrained model for quantization. It performs these steps:

1. Detects the model type using `check_and_get_model_type`
2. Looks up the corresponding implementation class from `GPTQ_CAUSAL_LM_MODEL_MAP`
3. Delegates to that class's `from_pretrained` method to load the model

```mermaid
flowchart TD
    A["from_pretrained(pretrained_model_name_or_path, quantize_config, ...)"]
    B["check_and_get_model_type(pretrained_model_name_or_path)"]
    C["Look up model class in GPTQ_CAUSAL_LM_MODEL_MAP"]
    D["Call model_class.from_pretrained()"]
    E["Return instantiated model"]
    
    A --> B
    B --> C
    C --> D
    D --> E
```

**Figure: Flow of from_pretrained Method**

Sources: [auto_gptq/modeling/auto.py:77-93]()

### from_quantized Method

This method is used to load an already quantized model for inference. It:

1. Detects the model type using `check_and_get_model_type`
2. Looks up the corresponding implementation class
3. Filters and processes parameters to pass to the implementation
4. Delegates to that class's `from_quantized` method

This method handles many parameters related to backend selection (Triton, Exllama, Marlin), device placement, and optimization options.

```mermaid
flowchart TD
    A["from_quantized(model_name_or_path, ...)"]
    B["Handle exllama version selection"]
    C["check_and_get_model_type(model_name_or_path)"]
    D["Get implementation function from GPTQ_CAUSAL_LM_MODEL_MAP"]
    E["Filter necessary parameters for the implementation"]
    F["Call implementation function with parameters"]
    G["Return loaded quantized model"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

**Figure: Flow of from_quantized Method**

Sources: [auto_gptq/modeling/auto.py:96-168]()

## Model Type Detection

A critical function of the factory is determining which model implementation to use. This is done through the `check_and_get_model_type` function, which inspects the provided model path to identify its architecture.

```mermaid
flowchart TD
    A["check_and_get_model_type(pretrained_model_name_or_path)"]
    B["Load model config from path or Hugging Face"]
    C["Extract model_type from config"]
    D["Handle special cases and aliases"]
    E["Is model_type in GPTQ_CAUSAL_LM_MODEL_MAP?"]
    F["Return model_type"]
    G["Raise error - unsupported model"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E -- Yes --> F
    E -- No --> G
```

**Figure: Model Type Detection Process**

Sources: [auto_gptq/modeling/auto.py:86](). [auto_gptq/modeling/auto.py:126]()

## Supported Model Architectures

The factory currently supports over 20 model architectures, including popular models like:

| Model Type | Implementation Class |
|------------|----------------------|
| llama | LlamaGPTQForCausalLM |
| mistral | MistralGPTQForCausalLM |
| gpt2 | GPT2GPTQForCausalLM |
| opt | OPTGPTQForCausalLM |
| bloom | BloomGPTQForCausalLM |
| mixtral | MixtralGPTQForCausalLM |
| qwen | QwenGPTQForCausalLM |
| qwen2 | Qwen2GPTQForCausalLM |
| gemma | GemmaGPTQForCausalLM |
| phi | PhiGPTQForCausalLM |
| baichuan | BaiChuanGPTQForCausalLM |
| yi | YiGPTQForCausalLM |

Each model implementation defines specific attributes like `layer_type`, `layers_block_name`, `outside_layer_modules`, and `inside_layer_modules` that guide the quantization process for that architecture.

Sources: [auto_gptq/modeling/auto.py:35-66](). [auto_gptq/modeling/baichuan.py:4-13]()

## Parameter Handling

The factory methods carefully handle parameter passing to ensure compatibility with the specific implementation classes. For `from_quantized`, the code uses introspection (via `signature()`) to filter and pass only the parameters that are expected by the specific implementation.

This allows for a flexible interface that can evolve with new parameters without breaking backward compatibility.

Sources: [auto_gptq/modeling/auto.py:142-146]()

## Usage Patterns

The factory is designed to be used in two main patterns:

1. **For quantizing a model**:
   ```python
   model = AutoGPTQForCausalLM.from_pretrained(
       pretrained_model_name_or_path="facebook/opt-125m",
       quantize_config=quantize_config
   )
   model.quantize()
   model.save_quantized("path/to/save")
   ```

2. **For loading a quantized model**:
   ```python
   model = AutoGPTQForCausalLM.from_quantized(
       model_name_or_path="path/to/quantized/model",
       device="cuda:0"
   )
   ```

The factory handles all the complexity of model detection and implementation selection, providing a simple and consistent interface to users.

Sources: [auto_gptq/modeling/auto.py:70-75]()

---

# Page: Model Implementations

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/modeling/__init__.py](auto_gptq/modeling/__init__.py)
- [auto_gptq/modeling/_const.py](auto_gptq/modeling/_const.py)
- [auto_gptq/modeling/bloom.py](auto_gptq/modeling/bloom.py)
- [auto_gptq/modeling/decilm.py](auto_gptq/modeling/decilm.py)
- [auto_gptq/modeling/gpt_neox.py](auto_gptq/modeling/gpt_neox.py)
- [auto_gptq/modeling/gptj.py](auto_gptq/modeling/gptj.py)
- [auto_gptq/modeling/llama.py](auto_gptq/modeling/llama.py)
- [auto_gptq/modeling/longllama.py](auto_gptq/modeling/longllama.py)
- [auto_gptq/modeling/minicpm3.py](auto_gptq/modeling/minicpm3.py)
- [auto_gptq/modeling/moss.py](auto_gptq/modeling/moss.py)
- [auto_gptq/modeling/opt.py](auto_gptq/modeling/opt.py)
- [auto_gptq/modeling/qwen2.py](auto_gptq/modeling/qwen2.py)
- [auto_gptq/modeling/stablelmepoch.py](auto_gptq/modeling/stablelmepoch.py)
- [auto_gptq/modeling/xverse.py](auto_gptq/modeling/xverse.py)
- [auto_gptq/modeling/yi.py](auto_gptq/modeling/yi.py)

</details>



## Overview

The Model Implementations component in AutoGPTQ provides specialized classes for different model architectures, enabling efficient quantization and inference across a wide range of language models. These implementations extend the `BaseGPTQForCausalLM` class with architecture-specific configurations that define how the quantization process should be applied to each model's unique structure.

For information about the core architecture and base classes, see [Core Architecture](#2).

Sources: [auto_gptq/modeling/__init__.py:1-29](), [auto_gptq/modeling/_const.py:9-49]()

## Architecture and Organization

The Model Implementations component follows a hierarchical structure where specific model classes inherit from a common base class.

```mermaid
classDiagram
    class BaseGPTQForCausalLM {
        +layer_type: str
        +layers_block_name: str
        +outside_layer_modules: List[str]
        +inside_layer_modules: List[List[str]]
        +fused_attn_module_type: Optional[Type]
        +fused_mlp_module_type: Optional[Type]
        +from_pretrained()
        +from_quantized()
        +quantize()
        +save_quantized()
        +generate()
    }

    BaseGPTQForCausalLM <|-- LlamaGPTQForCausalLM
    BaseGPTQForCausalLM <|-- OPTGPTQForCausalLM
    BaseGPTQForCausalLM <|-- GPT2GPTQForCausalLM
    BaseGPTQForCausalLM <|-- BloomGPTQForCausalLM
    BaseGPTQForCausalLM <|-- MistralGPTQForCausalLM
    BaseGPTQForCausalLM <|-- YiGPTQForCausalLM
    BaseGPTQForCausalLM <|-- GPTNeoXGPTQForCausalLM
    BaseGPTQForCausalLM <|-- Other["Other Model Implementations"]
    
    class AutoGPTQForCausalLM {
        +GPTQ_CAUSAL_LM_MODEL_MAP: Dict
        +from_pretrained()
        +from_quantized()
    }
    
    AutoGPTQForCausalLM --> BaseGPTQForCausalLM : selects appropriate implementation
```

Sources: [auto_gptq/modeling/__init__.py:1-29](), [auto_gptq/modeling/llama.py:17-31](), [auto_gptq/modeling/opt.py:4-21]()

## Supported Model Architectures

The repository supports a wide range of model architectures, with new models being added as they are released. Model support is often tied to specific versions of the Transformers library.

### Core Supported Models

| Model Family | Implementation Class | Initial Support | Transformers Version Required |
|--------------|----------------------|-----------------|------------------------------|
| LLaMA | LlamaGPTQForCausalLM | Base | ≥ v4.28.0 |
| GPT-2 | GPT2GPTQForCausalLM | Base | Any |
| OPT | OPTGPTQForCausalLM | Base | Any |
| BLOOM | BloomGPTQForCausalLM | Base | Any |
| GPT-J | GPTJGPTQForCausalLM | Base | Any |
| GPT-NeoX | GPTNeoXGPTQForCausalLM | Base | Any |
| Mistral | MistralGPTQForCausalLM | Later addition | ≥ v4.34.0 |
| Mixtral | MixtralGPTQForCausalLM | Later addition | ≥ v4.36.0 |
| Yi | YiGPTQForCausalLM | Later addition | ≥ v4.34.0 |
| Baichuan | BaiChuanGPTQForCausalLM | Later addition | Any |
| Qwen | QwenGPTQForCausalLM | Later addition | Any |
| Qwen2 | Qwen2GPTQForCausalLM | Later addition | ≥ v4.37.0 |
| Gemma | GemmaGPTQForCausalLM | Later addition | ≥ v4.38.0 |
| Gemma2 | Gemma2GPTQForCausalLM | Later addition | ≥ v4.43.0.dev0 |
| Phi | PhiGPTQForCausalLM | Later addition | ≥ v4.37.0 |
| Starcoder2 | Starcoder2GPTQForCausalLM | Later addition | ≥ v4.39.0.dev0 |

Sources: [auto_gptq/modeling/_const.py:9-49](), [auto_gptq/modeling/__init__.py:1-29]()

## Model Implementation Structure

Each model implementation class defines key properties that dictate how the quantization process should be applied to that specific model architecture.

```mermaid
flowchart TD
    subgraph "Model Implementation Components"
        A["layer_type"] --> |"Identifies the decoder layer class"| M["Model-Specific Implementation"]
        B["layers_block_name"] --> |"Path to model layers"| M
        C["outside_layer_modules"] --> |"Modules outside decoder blocks"| M
        D["inside_layer_modules"] --> |"Groups of modules to quantize together"| M
        E["fused_attn_module_type"] --> |"Optional: Optimized attention implementation"| M
        F["fused_mlp_module_type"] --> |"Optional: Optimized MLP implementation"| M
    end
```

Sources: [auto_gptq/modeling/llama.py:17-31](), [auto_gptq/modeling/opt.py:4-21](), [auto_gptq/modeling/bloom.py:4-20]()

### Common Attributes

Every model implementation defines these key attributes:

1. **`layer_type`**: String identifying the decoder layer class name for the model
2. **`layers_block_name`**: Path to access the model's layers within the model object
3. **`outside_layer_modules`**: List of module paths that exist outside the decoder layers
4. **`inside_layer_modules`**: Nested list of module paths that should be quantized together within each layer

For example, the LLaMA implementation:

```python
class LlamaGPTQForCausalLM(BaseGPTQForCausalLM):
    layer_type = "LlamaDecoderLayer"
    layers_block_name = "model.layers"
    outside_layer_modules = ["model.embed_tokens", "model.norm"]
    inside_layer_modules = [
        ["self_attn.k_proj", "self_attn.v_proj", "self_attn.q_proj"],
        ["self_attn.o_proj"],
        ["mlp.up_proj", "mlp.gate_proj"],
        ["mlp.down_proj"],
    ]
    
    fused_attn_module_type = FusedLlamaAttentionForQuantizedModel
    fused_mlp_module_type = FusedLlamaMLPForQuantizedModel
```

Sources: [auto_gptq/modeling/llama.py:17-31]()

## Example Model Implementations

Let's examine a few key model implementations to understand their structure and specific configurations.

### LLaMA Implementation

The LLaMA implementation illustrates the standard pattern for a model with optional fused attention and MLP modules for optimization:

```python
class LlamaGPTQForCausalLM(BaseGPTQForCausalLM):
    layer_type = "LlamaDecoderLayer"
    layers_block_name = "model.layers"
    outside_layer_modules = ["model.embed_tokens", "model.norm"]
    inside_layer_modules = [
        ["self_attn.k_proj", "self_attn.v_proj", "self_attn.q_proj"],
        ["self_attn.o_proj"],
        ["mlp.up_proj", "mlp.gate_proj"],
        ["mlp.down_proj"],
    ]

    fused_attn_module_type = FusedLlamaAttentionForQuantizedModel
    fused_mlp_module_type = FusedLlamaMLPForQuantizedModel
```

Sources: [auto_gptq/modeling/llama.py:17-31]()

### OPT Implementation

The OPT implementation has a different structure and doesn't use fused modules:

```python
class OPTGPTQForCausalLM(BaseGPTQForCausalLM):
    layer_type = "OPTDecoderLayer"
    layers_block_name = "model.decoder.layers"
    outside_layer_modules = [
        "model.decoder.embed_tokens",
        "model.decoder.embed_positions",
        "model.decoder.project_out",
        "model.decoder.project_in",
        "model.decoder.final_layer_norm",
    ]
    inside_layer_modules = [
        ["self_attn.k_proj", "self_attn.v_proj", "self_attn.q_proj"],
        ["self_attn.out_proj"],
        ["fc1"],
        ["fc2"],
    ]
```

Sources: [auto_gptq/modeling/opt.py:4-21]()

### BLOOM Implementation

The BLOOM implementation demonstrates yet another architecture with different module paths:

```python
class BloomGPTQForCausalLM(BaseGPTQForCausalLM):
    layer_type = "BloomBlock"
    layers_block_name = "transformer.h"
    outside_layer_modules = [
        "transformer.word_embeddings",
        "transformer.word_embeddings_layernorm",
        "transformer.ln_f",
    ]
    inside_layer_modules = [
        ["self_attention.query_key_value"],
        ["self_attention.dense"],
        ["mlp.dense_h_to_4h"],
        ["mlp.dense_4h_to_h"],
    ]
```

Sources: [auto_gptq/modeling/bloom.py:4-20]()

## Architecture Groups and Patterns

Model implementations can be grouped by architectural similarities, which often follow these patterns:

```mermaid
flowchart TD
    subgraph "Model Architecture Families"
        LLM["Model Architecture Types"]
        
        LLM --> Decoder["Decoder-Only Models"]
        
        Decoder --> LlamaStyle["LLaMA-style\n(LLaMA, Mistral, Yi, etc.)"]
        Decoder --> GPTStyle["GPT-style\n(GPT-2, GPT-J, GPT-NeoX)"]
        Decoder --> OtherStyle["Other Architectures\n(BLOOM, OPT, etc.)"]
        
        LlamaStyle --> |"Common pattern"| LP["- 'model.layers'\n- self_attn.{k,v,q,o}_proj\n- mlp.{up,gate,down}_proj"]
        GPTStyle --> |"Common pattern"| GP["- 'transformer.h'\n- attn.{k,v,q,out}_proj\n- mlp.fc_{in,out}"]
        OtherStyle --> |"Varied patterns"| OP["Architecture-specific\nmodule paths"]
    end
```

Sources: [auto_gptq/modeling/llama.py:17-31](), [auto_gptq/modeling/gptj.py:5-19](), [auto_gptq/modeling/bloom.py:4-20](), [auto_gptq/modeling/yi.py:17-31](), [auto_gptq/modeling/mistral.py]()

## Optimized Implementations

Some model implementations include optimized versions of attention and MLP modules for faster inference:

```mermaid
flowchart TD
    MI["Model Implementation"]
    MI --> |"Optional optimization"| FM["Fused Modules"]
    
    FM --> FAM["Fused Attention Module\n(fused_attn_module_type)"]
    FM --> FMLP["Fused MLP Module\n(fused_mlp_module_type)"]
    
    FAM --> |"Example"| FLAM["FusedLlamaAttentionForQuantizedModel"]
    FMLP --> |"Example"| FLMM["FusedLlamaMLPForQuantizedModel"]
    
    FAM --> |"Example"| FGJAM["FusedGPTJAttentionForQuantizedModel"]
```

Sources: [auto_gptq/modeling/llama.py:7-12](), [auto_gptq/modeling/llama.py:28-29](), [auto_gptq/modeling/gptj.py:1-1](), [auto_gptq/modeling/gptj.py:16-16]()

## Special Case: MiniCPM3

Some models have unique architectures that require specialized implementations. For instance, the MiniCPM3 model has a more complex attention structure:

```python
class MiniCPM3GPTQForCausalLM(BaseGPTQForCausalLM):
    layer_type = "MiniCPM3DecoderLayer"
    layers_block_name = "model.layers"
    outside_layer_modules = [
        "model.embed_tokens",
    ]
    inside_layer_modules = [
        ["self_attn.q_a_proj","self_attn.kv_a_proj_with_mqa"],
        ["self_attn.q_b_proj","self_attn.kv_b_proj"],
        ["self_attn.o_proj"],
        ["mlp.gate_proj","mlp.up_proj"],
        ["mlp.down_proj"],
    ]
```

This example shows how the framework is flexible enough to accommodate more complex attention mechanisms.

Sources: [auto_gptq/modeling/minicpm3.py:1-15]()

## Integration with AutoGPTQForCausalLM

All model implementations are integrated with the `AutoGPTQForCausalLM` class, which acts as a factory for selecting the appropriate implementation based on the model type. The relationship is managed through `GPTQ_CAUSAL_LM_MODEL_MAP` which maps model types to their implementation classes.

```mermaid
flowchart TD
    AGQ["AutoGPTQForCausalLM"]
    AGQ --> |"contains"| GMAP["GPTQ_CAUSAL_LM_MODEL_MAP"]
    GMAP --> |"maps model types to"| IMPL["Model Implementation Classes"]
    
    User["User Code"] --> |"from_pretrained(model_name)"| AGQ
    AGQ --> |"detects model type"| MT["Model Type Detection"]
    MT --> |"selects implementation"| IMPL
    IMPL --> |"instantiates"| Instance["Model Instance"]
```

Sources: [auto_gptq/modeling/__init__.py:2-2]()

## Adding New Model Support

To add support for a new model architecture:

1. Create a new class that inherits from `BaseGPTQForCausalLM`
2. Define the required attributes (`layer_type`, `layers_block_name`, etc.)
3. Optionally implement fused attention and MLP modules if needed
4. Add the model type to `SUPPORTED_MODELS` in `_const.py`
5. Update the `GPTQ_CAUSAL_LM_MODEL_MAP` to include the new model type and implementation class

This process allows AutoGPTQ to continuously expand support for new model architectures as they are developed.

Sources: [auto_gptq/modeling/_const.py:9-49](), [auto_gptq/modeling/__init__.py:1-29]()

## Transformers Version Dependencies

Support for certain models depends on the installed version of the Transformers library:

```python
if compare_transformers_version("v4.28.0", op="ge"):
    SUPPORTED_MODELS.append("llama")
if compare_transformers_version("v4.30.0", op="ge"):
    SUPPORTED_MODELS.append("longllama")
if compare_transformers_version("v4.33.0", op="ge"):
    SUPPORTED_MODELS.append("falcon")
```

This conditional inclusion ensures compatibility with the available model implementations in the underlying Transformers library.

Sources: [auto_gptq/modeling/_const.py:30-49]()

---

# Page: Llama and Other Popular Models

# Llama and Other Popular Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/modeling/bloom.py](auto_gptq/modeling/bloom.py)
- [auto_gptq/modeling/gpt2.py](auto_gptq/modeling/gpt2.py)
- [auto_gptq/modeling/gpt_neox.py](auto_gptq/modeling/gpt_neox.py)
- [auto_gptq/modeling/gptj.py](auto_gptq/modeling/gptj.py)
- [auto_gptq/modeling/llama.py](auto_gptq/modeling/llama.py)
- [auto_gptq/modeling/moss.py](auto_gptq/modeling/moss.py)
- [auto_gptq/modeling/opt.py](auto_gptq/modeling/opt.py)

</details>



## Purpose and Scope

This document details the implementation of specific Large Language Model (LLM) architectures in AutoGPTQ, focusing on how models like Llama, GPT-2, OPT, and others are integrated into the quantization framework. This page covers the model-specific implementation details that allow AutoGPTQ to properly identify, quantize, and run these popular architectures. For information about the core quantization process, see [Quantization Process](#2.2), and for adding support for new models, see [Custom Model Support](#3.2).

## Model Implementation Architecture

All model implementations in AutoGPTQ follow a consistent pattern where each model architecture has a dedicated class that inherits from `BaseGPTQForCausalLM`. These classes specify the structural details needed to properly quantize that specific architecture.

```mermaid
classDiagram
    class BaseGPTQForCausalLM {
        +layer_type: str
        +layers_block_name: str
        +outside_layer_modules: List[str]
        +inside_layer_modules: List[List[str]]
        +from_pretrained()
        +from_quantized()
        +quantize()
    }
    
    BaseGPTQForCausalLM <|-- LlamaGPTQForCausalLM
    BaseGPTQForCausalLM <|-- GPT2GPTQForCausalLM
    BaseGPTQForCausalLM <|-- OPTGPTQForCausalLM
    BaseGPTQForCausalLM <|-- BloomGPTQForCausalLM
    BaseGPTQForCausalLM <|-- GPTJGPTQForCausalLM
    BaseGPTQForCausalLM <|-- GPTNeoXGPTQForCausalLM
    BaseGPTQForCausalLM <|-- MOSSGPTQForCausalLM
    
    class LlamaGPTQForCausalLM {
        +layer_type = "LlamaDecoderLayer"
        +layers_block_name = "model.layers"
        +fused_attn_module_type
        +fused_mlp_module_type
    }
    
    class GPT2GPTQForCausalLM {
        +layer_type = "GPT2Block"
        +layers_block_name = "transformer.h"
    }
    
    class OPTGPTQForCausalLM {
        +layer_type = "OPTDecoderLayer"
        +layers_block_name = "model.decoder.layers"
    }
```

Sources: [auto_gptq/modeling/llama.py:17-29](). [auto_gptq/modeling/gpt2.py:4-13](). [auto_gptq/modeling/opt.py:4-19]().

## Common Model Configuration Properties

Each model implementation must define several key properties that specify how to navigate the model's architecture for quantization:

| Property | Description | Example (Llama) |
|----------|-------------|-----------------|
| `layer_type` | Type of transformer layer used in the model | `"LlamaDecoderLayer"` |
| `layers_block_name` | Path to the block containing all layers | `"model.layers"` |
| `outside_layer_modules` | Modules outside the transformer blocks that aren't quantized | `["model.embed_tokens", "model.norm"]` |
| `inside_layer_modules` | Groupings of linear layers within blocks to be quantized together | `[["self_attn.k_proj", "self_attn.v_proj", "self_attn.q_proj"], ["self_attn.o_proj"], ...]` |

These properties allow AutoGPTQ to correctly identify the linear layers that should be quantized and how they should be grouped for the quantization process.

Sources: [auto_gptq/modeling/llama.py:18-26](). [auto_gptq/modeling/opt.py:5-19](). [auto_gptq/modeling/gpt2.py:5-13]().

## Model-Specific Implementations

### Llama Model

The Llama implementation is one of the most important in AutoGPTQ, with extensions for newer Llama variants like Llama 2 and Llama 3.

```mermaid
graph TD
    subgraph "LlamaGPTQForCausalLM Architecture"
        LLM["LlamaGPTQForCausalLM"]
        LLM -->|"layer_type"| LL["LlamaDecoderLayer"]
        LLM -->|"layers_block_name"| LB["model.layers"]
        
        subgraph "Outside Modules (Not Quantized)"
            OM1["model.embed_tokens"]
            OM2["model.norm"]
        end
        
        subgraph "Inside Modules (Quantized)"
            subgraph "Group 1"
                IM1["self_attn.k_proj"]
                IM2["self_attn.v_proj"]
                IM3["self_attn.q_proj"]
            end
            
            subgraph "Group 2"
                IM4["self_attn.o_proj"]
            end
            
            subgraph "Group 3"
                IM5["mlp.up_proj"]
                IM6["mlp.gate_proj"]
            end
            
            subgraph "Group 4"
                IM7["mlp.down_proj"]
            end
        end
        
        LLM -->|"has outside modules"| OM1
        LLM -->|"has outside modules"| OM2
        LLM -->|"quantizes"| IM1
        LLM -->|"quantizes"| IM4
        LLM -->|"quantizes"| IM5
        LLM -->|"quantizes"| IM7
    end
```

Llama also includes optional fused operations for optimized inference:
- `FusedLlamaAttentionForQuantizedModel`: Optimized attention mechanism
- `FusedLlamaMLPForQuantizedModel`: Optimized MLP implementation

Sources: [auto_gptq/modeling/llama.py:7-12](). [auto_gptq/modeling/llama.py:17-29]().

### GPT-2 Model

The GPT-2 implementation uses a different layer structure:

```mermaid
graph TD
    subgraph "GPT2GPTQForCausalLM Structure"
        G2M["GPT2GPTQForCausalLM"]
        G2M -->|"layer_type"| G2L["GPT2Block"]
        G2M -->|"layers_block_name"| G2B["transformer.h"]
        
        subgraph "Outside Modules"
            G2O1["transformer.wte"]
            G2O2["transformer.wpe"]
            G2O3["transformer.ln_f"]
        end
        
        subgraph "Inside Modules (Quantized)"
            subgraph "Group 1"
                G2I1["attn.c_attn"]
            end
            
            subgraph "Group 2"
                G2I2["attn.c_proj"]
            end
            
            subgraph "Group 3"
                G2I3["mlp.c_fc"]
            end
            
            subgraph "Group 4"
                G2I4["mlp.c_proj"]
            end
        end
        
        G2M -->|"has outside modules"| G2O1
        G2M -->|"has outside modules"| G2O2
        G2M -->|"has outside modules"| G2O3
        G2M -->|"quantizes"| G2I1
        G2M -->|"quantizes"| G2I2
        G2M -->|"quantizes"| G2I3
        G2M -->|"quantizes"| G2I4
    end
```

GPT-2's implementation is notable for its single combined query-key-value projection layer (`attn.c_attn`), unlike Llama which has separate projections.

Sources: [auto_gptq/modeling/gpt2.py:4-13]().

### OPT Model

The OPT model follows a structure similar to Llama but with different module paths and naming:

| Property | OPT Value |
|----------|-----------|
| `layer_type` | `"OPTDecoderLayer"` |
| `layers_block_name` | `"model.decoder.layers"` |
| `outside_layer_modules` | `["model.decoder.embed_tokens", "model.decoder.embed_positions", "model.decoder.project_out", "model.decoder.project_in", "model.decoder.final_layer_norm"]` |
| `inside_layer_modules` | `[["self_attn.k_proj", "self_attn.v_proj", "self_attn.q_proj"], ["self_attn.out_proj"], ["fc1"], ["fc2"]]` |

Sources: [auto_gptq/modeling/opt.py:4-19]().

### Bloom Model

The Bloom architecture has a unique structure with combined query-key-value projections:

| Property | Bloom Value |
|----------|-------------|
| `layer_type` | `"BloomBlock"` |
| `layers_block_name` | `"transformer.h"` |
| `outside_layer_modules` | `["transformer.word_embeddings", "transformer.word_embeddings_layernorm", "transformer.ln_f"]` |
| `inside_layer_modules` | `[["self_attention.query_key_value"], ["self_attention.dense"], ["mlp.dense_h_to_4h"], ["mlp.dense_4h_to_h"]]` |

Sources: [auto_gptq/modeling/bloom.py:4-17]().

### GPTJ Model

The GPTJ implementation also includes a fused attention module for optimization:

| Property | GPTJ Value |
|----------|------------|
| `layer_type` | `"GPTJBlock"` |
| `layers_block_name` | `"transformer.h"` |
| `outside_layer_modules` | `["transformer.wte", "transformer.ln_f"]` |
| `inside_layer_modules` | `[["attn.k_proj", "attn.v_proj", "attn.q_proj"], ["attn.out_proj"], ["mlp.fc_in"], ["mlp.fc_out"]]` |
| `fused_attn_module_type` | `FusedGPTJAttentionForQuantizedModel` |

Sources: [auto_gptq/modeling/gptj.py:1-16]().

## Common Patterns Across Models

```mermaid
graph TD
    subgraph "Generic Model Structure in AutoGPTQ"
        BGC["BaseGPTQForCausalLM"]
        BGC -->|"defines"| LT["layer_type"]
        BGC -->|"defines"| LBN["layers_block_name"]
        BGC -->|"defines"| OM["outside_layer_modules"]
        BGC -->|"defines"| IM["inside_layer_modules"]
        
        subgraph "Model Architecture"
            ROOT["Model Root"]
            ROOT -->|"contains"| EMB["Embedding Layer(s)"]
            ROOT -->|"contains"| BLK["Transformer Blocks"]
            ROOT -->|"contains"| NORM["Final Normalization"]
            
            BLK -->|"contains"| L1["Layer 1"]
            BLK -->|"contains"| L2["Layer 2"]
            BLK -->|"contains dots..."| L3["..."]
            BLK -->|"contains"| LN["Layer N"]
            
            L1 -->|"contains"| ATTN["Attention Module"]
            L1 -->|"contains"| MLP["MLP Module"]
            
            ATTN -->|"contains"| QKV["QKV Projections"]
            ATTN -->|"contains"| OUT["Output Projection"]
            
            MLP -->|"contains"| UP["Upward Projection(s)"]
            MLP -->|"contains"| DOWN["Downward Projection"]
        end
        
        LT -->|"identifies"| L1
        LBN -->|"locates"| BLK
        OM -->|"identifies"| EMB
        OM -->|"identifies"| NORM
        IM -->|"groups"| QKV
        IM -->|"groups"| OUT
        IM -->|"groups"| UP
        IM -->|"groups"| DOWN
    end
```

Despite architectural differences, each model implementation follows these patterns:

1. **Layer Identification**: Each defines a `layer_type` to identify transformer blocks
2. **Module Path Specification**: The `layers_block_name` locates the container for layers
3. **Non-Quantized Module Listing**: `outside_layer_modules` specifies embeddings and normalization layers that aren't quantized 
4. **Quantization Groups**: `inside_layer_modules` groups linear layers according to their role in the architecture

This consistent pattern allows AutoGPTQ to handle diverse model architectures through a unified interface while accommodating their structural differences.

## Optimized Module Implementations

Some models (notably Llama and GPTJ) include fused module implementations for optimized inference:

| Model | Fused Modules |
|-------|---------------|
| Llama | `FusedLlamaAttentionForQuantizedModel`, `FusedLlamaMLPForQuantizedModel` |
| GPTJ  | `FusedGPTJAttentionForQuantizedModel` |

These optimized implementations provide more efficient inference after quantization by combining operations that would otherwise require separate CUDA kernels.

Sources: [auto_gptq/modeling/llama.py:28-29](). [auto_gptq/modeling/gptj.py:16]().

## Model Differences in Quantization

The primary differences in how models are quantized stem from their architectural differences:

1. **Attention Structure**: 
   - Models like Llama and OPT use separate Q, K, V projections
   - GPT-2 and Bloom use a combined QKV projection
   
2. **MLP Structure**:
   - Llama uses gate and up projections followed by a down projection
   - OPT uses fc1 and fc2 layers
   - GPT-2 uses c_fc and c_proj layers
   
3. **Layer Naming and Organization**:
   - Llama: `model.layers`
   - OPT: `model.decoder.layers`
   - GPT-2/GPTJ/Bloom: `transformer.h`

These differences are accommodated by the model-specific definitions in each implementation class, allowing AutoGPTQ to properly identify and quantize the correct layers across different architectures.

## Conclusion

The model implementation system in AutoGPTQ provides a flexible framework for supporting diverse LLM architectures through specialized classes that inherit from a common base. By defining model-specific properties that describe the architecture, AutoGPTQ can properly identify and quantize the appropriate linear layers while preserving the model's structure.

This approach allows for easy addition of new model architectures while maintaining a consistent interface for quantization and inference across all supported models.

---

# Page: Custom Model Support

# Custom Model Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/modeling/auto.py](auto_gptq/modeling/auto.py)
- [auto_gptq/modeling/baichuan.py](auto_gptq/modeling/baichuan.py)

</details>



This page describes how to add support for new model architectures in AutoGPTQ. While AutoGPTQ includes built-in support for many popular model architectures, you may need to add support for a custom or newly released architecture. For information about already supported models, see [Llama and Other Popular Models](#3.1).

## Model Architecture Overview

AutoGPTQ uses a factory pattern to select the appropriate model implementation class based on the architecture type. Each model implementation inherits from `BaseGPTQForCausalLM` and defines specific attributes that describe the model's layer structure, which is essential for the quantization process.

```mermaid
classDiagram
    class BaseGPTQForCausalLM {
        +layer_type: str
        +layers_block_name: str
        +outside_layer_modules: List[str]
        +inside_layer_modules: List[List[str]]
        +from_pretrained()
        +from_quantized()
        +quantize()
    }
    
    class AutoGPTQForCausalLM {
        +GPTQ_CAUSAL_LM_MODEL_MAP: Dict
        +from_pretrained()
        +from_quantized()
    }
    
    BaseGPTQForCausalLM <|-- LlamaGPTQForCausalLM
    BaseGPTQForCausalLM <|-- MistralGPTQForCausalLM
    BaseGPTQForCausalLM <|-- GPT2GPTQForCausalLM
    BaseGPTQForCausalLM <|-- CustomModelGPTQForCausalLM
    
    AutoGPTQForCausalLM --> BaseGPTQForCausalLM: creates instance
    note for CustomModelGPTQForCausalLM "Your new model implementation"
```

Sources: [auto_gptq/modeling/auto.py:35-66](auto_gptq/modeling/auto.py:35-66), [auto_gptq/modeling/baichuan.py:4-13](auto_gptq/modeling/baichuan.py:4-13)

## How the Model Factory Works

The `AutoGPTQForCausalLM` class serves as a factory that determines which model implementation to use. It maintains a mapping dictionary (`GPTQ_CAUSAL_LM_MODEL_MAP`) that associates model types with their implementation classes.

When you call `AutoGPTQForCausalLM.from_pretrained()` or `AutoGPTQForCausalLM.from_quantized()`, the factory:

1. Determines the model type using `check_and_get_model_type()`
2. Looks up the appropriate implementation class in `GPTQ_CAUSAL_LM_MODEL_MAP`
3. Instantiates that class with the provided parameters

```mermaid
flowchart TD
    A["AutoGPTQForCausalLM.from_pretrained()"] --> B["check_and_get_model_type()"]
    B --> C["Get implementation from GPTQ_CAUSAL_LM_MODEL_MAP"]
    C --> D["Call implementation's from_pretrained() method"]
    D --> E["Return model instance"]
    
    F["AutoGPTQForCausalLM.from_quantized()"] --> G["check_and_get_model_type()"]
    G --> H["Get implementation from GPTQ_CAUSAL_LM_MODEL_MAP"]
    H --> I["Call implementation's from_quantized() method"]
    I --> J["Return loaded quantized model"]
```

Sources: [auto_gptq/modeling/auto.py:77-168](auto_gptq/modeling/auto.py:77-168)

## Creating a Custom Model Implementation

To add support for a new model architecture, you need to create a new class that inherits from `BaseGPTQForCausalLM` and defines the following attributes:

| Attribute | Description | Example |
|-----------|-------------|---------|
| `layer_type` | Name of the decoder layer class | `"DecoderLayer"` |
| `layers_block_name` | Path to the layers within the model | `"model.layers"` |
| `outside_layer_modules` | Linear modules outside of decoder layers | `["model.embed_tokens", "model.norm"]` |
| `inside_layer_modules` | Groups of linear modules inside each layer | `[["self_attn.q_proj"], ["self_attn.v_proj"]]` |

### Understanding Layer Structure Attributes

The attributes define how AutoGPTQ identifies and processes the layers for quantization:

1. **layer_type**: The class name of the transformer decoder layer in your model.
2. **layers_block_name**: The attribute path to access the list/module of layers within the model.
3. **outside_layer_modules**: Linear layers that exist outside the main transformer blocks but should still be quantized.
4. **inside_layer_modules**: Groups of linear layers inside each transformer block. Each sublist represents layers that should be processed together during quantization.

```mermaid
flowchart TD
    subgraph "Model Structure Map for Quantization"
        A["Pretrained Model"] --> B["outside_layer_modules"]
        A --> C["layers_block_name"]
        C --> D["Layer 0 (layer_type)"]
        C --> E["Layer 1 (layer_type)"]
        C --> F["Layer N (layer_type)"]
        
        D --> G["inside_layer_modules[0]\n(e.g., attention query)"]
        D --> H["inside_layer_modules[1]\n(e.g., attention output)"]
        D --> I["inside_layer_modules[2]\n(e.g., MLP layers)"]
    end
```

Sources: [auto_gptq/modeling/baichuan.py:4-13](auto_gptq/modeling/baichuan.py:4-13)

## Example Implementation

Here's an example implementation for BaiChuan model architecture:

```python
class BaiChuanGPTQForCausalLM(BaseGPTQForCausalLM):
    layer_type = "DecoderLayer"
    layers_block_name = "model.layers"
    outside_layer_modules = ["model.embed_tokens", "model.norm"]
    inside_layer_modules = [
        ["self_attn.W_pack"],
        ["self_attn.o_proj"],
        ["mlp.up_proj", "mlp.gate_proj"],
        ["mlp.down_proj"],
    ]
```

This implementation specifies that:
- The decoder layer class is named `DecoderLayer`
- The layers are accessed via `model.layers`
- The tokenizer embedding and final norm layers should be quantized
- Within each decoder layer, there are 4 groups of linear operations to quantize:
  1. The packed attention weights (`W_pack`)
  2. The attention output projection (`o_proj`)
  3. The MLP up projection and gate projection together
  4. The MLP down projection

Sources: [auto_gptq/modeling/baichuan.py:4-13](auto_gptq/modeling/baichuan.py:4-13)

## Registering Your Custom Model

After creating your model implementation, you need to:

1. Add your model implementation file to the `auto_gptq/modeling/` directory
2. Import it in `auto_gptq/modeling/auto.py`
3. Add it to the `GPTQ_CAUSAL_LM_MODEL_MAP` dictionary

Here's an example of how this is done in the codebase:

```python
# In auto_gptq/modeling/auto.py
from .your_model import YourModelGPTQForCausalLM

GPTQ_CAUSAL_LM_MODEL_MAP = {
    # ... existing models ...
    "your_model_type": YourModelGPTQForCausalLM,
}
```

Sources: [auto_gptq/modeling/auto.py:1-66](auto_gptq/modeling/auto.py:1-66)

## Step-by-Step Guide to Adding a New Model

1. **Analyze the model architecture**: Understand the structure of your model, including how layers are organized and which linear modules need to be quantized.

2. **Create a new model file**: Create a new Python file in the `auto_gptq/modeling/` directory (e.g., `your_model.py`).

3. **Implement your model class**: Create a class that inherits from `BaseGPTQForCausalLM` and define the required attributes.

4. **Register the model**: Update `auto_gptq/modeling/auto.py` to import your class and add it to `GPTQ_CAUSAL_LM_MODEL_MAP`.

5. **Test your implementation**: Try quantizing a pretrained model of your architecture and verify that it works correctly.

```mermaid
flowchart LR
    A["Analyze Model Architecture"] --> B["Create Model File"]
    B --> C["Implement Model Class"]
    C --> D["Register Model in auto.py"]
    D --> E["Test Implementation"]
```

Sources: [auto_gptq/modeling/auto.py:35-66](auto_gptq/modeling/auto.py:35-66), [auto_gptq/modeling/baichuan.py:4-13](auto_gptq/modeling/baichuan.py:4-13)

## Common Challenges and Solutions

### Identifying Layer Structure

For complex architectures, determining the correct values for `inside_layer_modules` can be challenging. You can:

1. Inspect the model's PyTorch definition
2. Use `print(model)` to see the structure
3. Look at similar architecture implementations in AutoGPTQ

### Handling Special Cases

Some models may require special handling:

- Models with tied embeddings
- Models with unique attention mechanisms
- Models with non-standard layer structures

In these cases, you may need to override methods from `BaseGPTQForCausalLM` to provide custom behavior.

## Conclusion

Adding support for a new model architecture in AutoGPTQ involves understanding the model's structure and mapping it to the quantization process through a custom implementation class. By following the patterns established by existing model implementations, you can extend AutoGPTQ to support your custom architecture efficiently.

For more information on how to use your custom model implementation for quantization and inference, see [Basic Quantization](#6.1) and [Inference and Generation](#6.2).

---

# Page: Quantized Linear Layers

# Quantized Linear Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/nn_modules/qlinear/__init__.py](auto_gptq/nn_modules/qlinear/__init__.py)
- [auto_gptq/nn_modules/qlinear/qlinear_cuda.py](auto_gptq/nn_modules/qlinear/qlinear_cuda.py)
- [auto_gptq/nn_modules/qlinear/qlinear_cuda_old.py](auto_gptq/nn_modules/qlinear/qlinear_cuda_old.py)
- [auto_gptq/nn_modules/qlinear/qlinear_triton.py](auto_gptq/nn_modules/qlinear/qlinear_triton.py)
- [auto_gptq/utils/import_utils.py](auto_gptq/utils/import_utils.py)

</details>



Quantized Linear Layers are the core computational components in AutoGPTQ that enable efficient low-bit inference for large language models. These layers replace standard floating-point `torch.nn.Linear` operations with optimized quantized implementations that use 2, 3, 4, or 8-bit precision instead of the usual 16 or 32-bit floating-point representations.

This document explains the architecture and implementation of various Quantized Linear Layer backends in the AutoGPTQ system, and how they interact with the rest of the system. For information about the overall quantization process, see [Quantization Process](#2.2).

## Selection System for Quantized Linear Implementations

AutoGPTQ supports multiple backend implementations for quantized matrix multiplication, each optimized for different hardware, bit-widths, or performance characteristics. The system dynamically selects the appropriate implementation based on parameters and available hardware.

```mermaid
flowchart TD
    start["dynamically_import_QuantLinear()"] --> hpu_check{"Check for HPU\n(Habana Hardware)"}
    hpu_check -- "Available" --> hpu["QuantLinear HPU"]
    hpu_check -- "Not Available" --> qigen_check{"use_qigen?"}
    
    qigen_check -- "True" --> qigen_avail{"QiGen Available?"}
    qigen_avail -- "Yes" --> qigen["QuantLinear QiGen"]
    qigen_avail -- "No" --> error["Raise Error"]
    
    qigen_check -- "False" --> triton_check{"use_triton or use_tritonv2?"}
    
    triton_check -- "True" --> triton_version{"use_tritonv2?"}
    triton_version -- "True" --> tritonv2["QuantLinear TritonV2"]
    triton_version -- "False" --> triton["QuantLinear Triton"]
    
    triton_check -- "False" --> marlin_check{"bits=4 and use_marlin?"}
    marlin_check -- "True" --> marlin["QuantLinear Marlin"]
    
    marlin_check -- "False" --> exllamav2_check{"bits=4 and\n!disable_exllamav2\nand available?"}
    exllamav2_check -- "True" --> exllamav2["QuantLinear ExllamaV2"]
    
    exllamav2_check -- "False" --> exllama_check{"bits=4 and\n!disable_exllama\nand available?"}
    exllama_check -- "True" --> exllama["QuantLinear Exllama"]
    
    exllama_check -- "False" --> desc_act_check{"desc_act and\ngroup_size != -1?"}
    desc_act_check -- "True" --> cuda["QuantLinear CUDA"]
    desc_act_check -- "False" --> cuda_old["QuantLinear CUDA Old"]
```

Sources: [auto_gptq/utils/import_utils.py:59-112]()

## Common Interface and Structure

All QuantLinear implementations share a common interface, making them interchangeable from the perspective of the larger system. Each implementation specializes in how it performs the underlying matrix multiplication.

```mermaid
classDiagram
    class QuantLinear {
        +infeatures: int
        +outfeatures: int
        +bits: int
        +group_size: int
        +maxq: int
        +qweight: Tensor
        +qzeros: Tensor
        +scales: Tensor
        +g_idx: Tensor
        +bias: Tensor~optional~
        +QUANT_TYPE: str
        +pack(linear, scales, zeros, g_idx)
        +forward(x)
        +post_init()
    }
    
    class GeneralQuantLinear {
        +wrap QuantLinear implementation
        +inject_to_model(model, target_module_type)
    }
    
    GeneralQuantLinear --> QuantLinear: wraps
```

Sources: [auto_gptq/nn_modules/qlinear/__init__.py:4-56](), [auto_gptq/nn_modules/qlinear/qlinear_cuda.py:24-46](), [auto_gptq/nn_modules/qlinear/qlinear_triton.py:43-57]()

## Core Components of Quantized Linear Layers

Each quantized linear layer stores the following key components:

1. **qweight** - The quantized, bit-packed weights
2. **qzeros** - The quantized, bit-packed zero points
3. **scales** - The scaling factors for each quantization group
4. **g_idx** - The mapping from input features to quantization groups
5. **bias** (optional) - The bias vector

These components collectively enable memory-efficient storage while preserving the necessary information for accurate computation.

```mermaid
flowchart TD
    subgraph "QuantLinear Storage"
        qweight["qweight (int32)\nBit-packed weights"]
        qzeros["qzeros (int32)\nBit-packed zero points"]
        scales["scales (float16/32)\nScaling factors"]
        g_idx["g_idx (int32)\nGroup indices"]
        bias["bias (float16/32)\nOptional bias"]
    end
    
    subgraph "Memory Savings"
        fp["FP16/32 Weight\n32 or 16 bits per value"] --> quantized["Quantized Weight\n2-8 bits per value"]
        quantized --> packed["Bit-packed Weight\nMultiple values per int32"]
    end
```

Sources: [auto_gptq/nn_modules/qlinear/qlinear_cuda.py:46-79](), [auto_gptq/nn_modules/qlinear/qlinear_triton.py:52-86]()

## Weight Packing Process

The `pack` method is responsible for converting a standard linear layer's weights into the quantized format. This is a complex process involving several steps:

```mermaid
flowchart TD
    linear["Original Linear Layer"] --> fp_w["Floating-point weights"]
    scales["Quantization scales"] --> adjustment
    zeros["Quantization zeros"] --> adjustment
    
    fp_w --> adjustment["Apply scales and zeros"]
    adjustment --> ints["Integer weights"]
    ints --> reshape["Reshape for bit packing"]
    
    reshape --> bit_pack["Pack multiple integers\ninto single int32s"]
    bit_pack --> qweight["qweight tensor"]
    
    zeros --> zeros_adjust["Adjust zeros (zeros -= 1)"]
    zeros_adjust --> zeros_pack["Pack zeros bits"]
    zeros_pack --> qzeros["qzeros tensor"]
    
    scales --> store_scales["Store scales directly"]
```

Sources: [auto_gptq/nn_modules/qlinear/qlinear_cuda.py:108-203](), [auto_gptq/nn_modules/qlinear/qlinear_cuda_old.py:110-200]()

## Forward Pass and Matrix Multiplication

The core operation of quantized linear layers is the optimized matrix multiplication between input activations and quantized weights. Implementations typically provide both an optimized path using specialized kernels and a fallback path.

```mermaid
flowchart TD
    input["Input Tensor"] --> reshape["Reshape for BatchMM"]
    reshape --> check{"Optimized Kernel\nAvailable?"}
    
    check -- "Yes" --> hw_check{"Hardware Check\n(CUDA, Triton, etc.)"}
    hw_check -- "Supported" --> kernel["Call Optimized Kernel"]
    hw_check -- "Not Supported" --> fallback
    
    check -- "No" --> fallback["Fallback Implementation"]
    
    fallback --> unpack["Unpack bits"]
    unpack --> apply_scale["Apply scales & zeros"]
    apply_scale --> matmul["torch.matmul"]
    
    kernel --> result["Result Tensor"]
    matmul --> result
    
    result --> reshape_out["Reshape to Output Shape"]
    reshape_out --> bias_add["Add Bias (if present)"]
    bias_add --> output["Final Output"]
```

Sources: [auto_gptq/nn_modules/qlinear/qlinear_cuda.py:205-317](), [auto_gptq/nn_modules/qlinear/qlinear_cuda_old.py:202-355](), [auto_gptq/nn_modules/qlinear/qlinear_triton.py:152-166]()

## CUDA Backend Implementation

The CUDA backend is the primary implementation in AutoGPTQ, providing optimized kernels for efficient quantized matrix multiplication on NVIDIA GPUs.

### CUDA Implementation Details

There are two CUDA implementations:

1. **CUDA (Standard)** - Used when `desc_act=True` and `group_size != -1`
2. **CUDA Old** - Used when `desc_act=False` or `group_size = -1`

Both implementations have similar structures but differ in their handling of grouped quantization.

```mermaid
flowchart TD
    subgraph "CUDA Implementation Selection"
        check{"desc_act and\ngroup_size != -1?"}
        check -- "Yes" --> cuda["QuantLinear CUDA\n(Standard implementation)"]
        check -- "No" --> cuda_old["QuantLinear CUDA Old\n(Alternative implementation)"]
    end
    
    subgraph "CUDA Kernel Selection"
        bits["bits (2,3,4,8)"] --> kernel_select
        input_size["Input batch size"] --> kernel_select{"Select appropriate\nCUDA kernel"}
        kernel_select --> vecquant2["vecquant2matmul"]
        kernel_select --> vecquant3["vecquant3matmul"]
        kernel_select --> vecquant4["vecquant4matmul"]
        kernel_select --> vecquant8["vecquant8matmul"]
    end
```

Both implementations handle:
- Different bit widths (2, 3, 4, 8)
- Different batch sizes (with threshold-based switching)
- Fallback paths when CUDA kernels aren't available

Sources: [auto_gptq/nn_modules/qlinear/qlinear_cuda.py:24-317](), [auto_gptq/nn_modules/qlinear/qlinear_cuda_old.py:23-356]()

## Triton Backend Implementation

The Triton backend leverages the Triton language for GPU programming, which enables dynamic compilation and optimization of kernels.

```mermaid
flowchart TD
    subgraph "Triton Implementation"
        init["Initialize QuantLinear"] --> import_check{"Import Triton\nkernels"}
        import_check -- "Success" --> normal["QuantLinear Triton"]
        import_check -- "Failure" --> error["Error Handler"]
        
        normal --> forward{"trainable?"}
        forward -- "Yes" --> qlf["QuantLinearFunction"]
        forward -- "No" --> qliof["QuantLinearInferenceOnlyFunction"]
    end
    
    subgraph "Triton Warmup"
        warmup["warmup() method"] --> find["Find unique KN values"]
        find --> tune["Autotune for different sizes"]
        tune --> cache["Cache kernels"]
    end
```

The Triton implementation includes a unique `warmup` method that pre-tunes the kernel for different batch sizes, improving performance for subsequent operations.

Sources: [auto_gptq/nn_modules/qlinear/qlinear_triton.py:43-216]()

## Alternative Backend Implementations

### Exllama and ExllamaV2

These backends provide highly optimized implementations specifically designed for 4-bit quantization. They are particularly effective for certain model architectures:

- Better performance for models with specific dimensions
- Specialized for 4-bit weights only
- Optimized memory access patterns for GPU

### Marlin

The Marlin backend is specialized for FP16xINT4 matrix multiplication:

- Implements the Marlin algorithm for quantized matrix multiplication
- Offers improved performance for 4-bit quantization
- Optimized for specific hardware configurations

### QiGen and HPU

- **QiGen**: An alternative quantization approach with its own optimization strategy
- **HPU**: Specialized for Habana Gaudi processors, enabling quantized inference on this AI accelerator hardware

## Backend Selection Recommendations

The choice of backend depends on several factors:

| Backend    | Bits Supported | Best Used When                                  | Limitations                         |
|------------|----------------|------------------------------------------------|-------------------------------------|
| CUDA       | 2, 3, 4, 8     | General use on NVIDIA GPUs                     | Requires CUDA-compatible GPU        |
| Triton     | 2, 4, 8        | When dynamic compilation benefits performance   | Feature dimensions must be divisible by 32 |
| Exllama    | 4              | For 4-bit inference of LLaMA-like models       | Only supports 4-bit quantization    |
| ExllamaV2  | 4              | Improved version of Exllama                    | Only supports 4-bit quantization    |
| Marlin     | 4              | For enhanced 4-bit performance                 | Only supports 4-bit quantization    |
| QiGen      | 4              | Alternative 4-bit optimization                 | Requires QiGen compilation          |
| HPU        | *              | When using Habana Gaudi hardware               | Requires Habana hardware            |

## Integration with the Larger System

Quantized linear layers integrate with the broader AutoGPTQ system through the `BaseGPTQForCausalLM` class, which replaces standard linear layers with quantized equivalents during the quantization process.

```mermaid
flowchart TD
    subgraph "System Integration"
        bgl["BaseGPTQForCausalLM"] --> |"quantize()"| find["Find linear layers"]
        find --> quant["Apply GPTQ algorithm"]
        quant --> replace["Replace with QuantLinear"]
        replace --> |"selects via"| dynamic["dynamically_import_QuantLinear"]
        dynamic --> ql["Appropriate QuantLinear implementation"]
    end
    
    subgraph "Runtime Usage"
        fw["forward() pass"] --> |"activations"| ql_fw["QuantLinear.forward()"]
        ql_fw --> |"output"| next["Next layer"]
    end
```

The integration process ensures that:
1. The right implementation is selected based on model and hardware characteristics
2. Performance is optimized for the specific configuration
3. Memory usage is minimized through bit-width reduction

Sources: [auto_gptq/utils/import_utils.py:59-112]()

## Conclusion

Quantized Linear Layers form the computational foundation of AutoGPTQ, enabling efficient inference of large language models through bit-width reduction and optimized matrix multiplication. The system's flexible architecture allows it to adapt to different hardware capabilities and quantization requirements, making it suitable for a wide range of deployment scenarios.

The variety of backend implementations ensures that AutoGPTQ can leverage hardware-specific optimizations while maintaining a consistent interface for the rest of the system.

---

# Page: CUDA Implementation

# CUDA Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/nn_modules/qlinear/__init__.py](auto_gptq/nn_modules/qlinear/__init__.py)
- [auto_gptq/nn_modules/qlinear/qlinear_cuda.py](auto_gptq/nn_modules/qlinear/qlinear_cuda.py)
- [auto_gptq/nn_modules/qlinear/qlinear_cuda_old.py](auto_gptq/nn_modules/qlinear/qlinear_cuda_old.py)
- [auto_gptq/nn_modules/qlinear/qlinear_triton.py](auto_gptq/nn_modules/qlinear/qlinear_triton.py)

</details>



This page documents the CUDA-based implementation of quantized linear layers in AutoGPTQ. The CUDA backend provides optimized matrix multiplication operations for quantized weights, enabling efficient inference on NVIDIA GPUs. For other backend implementations such as Exllama or Triton, see [Exllama Implementation](#4.2) or [Other Backends](#4.4).

## Overview of CUDA Backend

The CUDA implementation in AutoGPTQ provides hardware-accelerated matrix multiplication for quantized weights. It supports various quantization bit-widths (2, 3, 4, and 8 bits) and offers two kernel variants optimized for different matrix dimensions.

```mermaid
flowchart TB
    subgraph "CUDA Implementation Selection"
        QLCUDA["QuantLinear (CUDA)"]
        QLCUDA -->|"infeatures % 256 == 0 &<br>outfeatures % 256 == 0"| CUDA256["autogptq_cuda_256"]
        QLCUDA -->|"infeatures % 256 != 0 or<br>outfeatures % 256 != 0"| CUDA64["autogptq_cuda_64"]
        QLCUDA -->|"infeatures % 64 != 0 or<br>outfeatures % 64 != 0"| Fallback["Fallback (PyTorch)"]
    end
    
    subgraph "Forward Pass"
        CUDA256 -->|"bits=2"| VQ2["vecquant2matmul"]
        CUDA256 -->|"bits=3"| VQ3["vecquant3matmul"]
        CUDA256 -->|"bits=4"| VQ4["vecquant4matmul"]
        CUDA256 -->|"bits=8"| VQ8["vecquant8matmul"]
        
        CUDA64 -->|"bits=2"| VQ2_64["vecquant2matmul"]
        CUDA64 -->|"bits=3"| VQ3_64["vecquant3matmul"]
        CUDA64 -->|"bits=4"| VQ4_64["vecquant4matmul"]
        CUDA64 -->|"bits=8"| VQ8_64["vecquant8matmul"]
    end
```

Sources: [auto_gptq/nn_modules/qlinear/qlinear_cuda.py:97-104]()

## CUDA QuantLinear Class

The `QuantLinear` class with `QUANT_TYPE = "cuda"` implements a quantized linear layer using CUDA for acceleration. This class stores weights in a compressed format and performs matrix multiplication efficiently using specialized CUDA kernels.

```mermaid
classDiagram
    class QuantLinear {
        +QUANT_TYPE: str = "cuda"
        +bits: int
        +group_size: int
        +infeatures: int
        +outfeatures: int
        +qweight: Tensor
        +qzeros: Tensor
        +scales: Tensor
        +g_idx: Tensor
        +bias: Tensor
        +maxq: int
        +autogptq_cuda: Module
        +__init__(bits, group_size, infeatures, outfeatures, bias, kernel_switch_threshold, trainable, weight_dtype)
        +pack(linear, scales, zeros, g_idx)
        +forward(x: Tensor)
    }
```

Sources: [auto_gptq/nn_modules/qlinear/qlinear_cuda.py:24-102]()

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `bits` | int | Number of bits for quantization (2, 3, 4, or 8) |
| `group_size` | int | Number of elements per quantization group |
| `infeatures` | int | Number of input features |
| `outfeatures` | int | Number of output features |
| `qweight` | Tensor | Packed quantized weights |
| `qzeros` | Tensor | Packed quantized zero points |
| `scales` | Tensor | Scaling factors for each quantization group |
| `g_idx` | Tensor | Group indices for each input feature |
| `kernel_switch_threshold` | int | Batch size threshold for switching to CUDA implementation |
| `autogptq_cuda` | Module | Reference to the selected CUDA implementation (64 or 256) |

Sources: [auto_gptq/nn_modules/qlinear/qlinear_cuda.py:45-101]()

## Weight Packing Process

The `pack` method converts standard linear layer weights into a quantized, bit-packed format that can be efficiently processed by the CUDA kernels.

```mermaid
flowchart TB
    subgraph "Pack Method"
        start([Start]) --> W["Get weights from linear layer"]
        W --> transform["Transform weights if needed<br>(Conv2D or Conv1D)"]
        transform --> process["Process scales and zeros"]
        process --> intweight["Convert weights to integers"]
        intweight --> bpack["Bit-pack integers by bit width"]
        bpack --> qweight["Store as qweight tensor"]
        
        process --> proc_zeros["Process zeros (subtract 1)"]
        proc_zeros --> pack_zeros["Bit-pack zeros by bit width"]
        pack_zeros --> qzeros["Store as qzeros tensor"]
    end
```

The bit-packing process varies based on the quantization bit-width:

1. For 2, 4, 8 bits: Packs 32/bits elements into each 32-bit integer
2. For 3 bits: Uses a special packing scheme to fit 10 elements per 32-bit integer with handling of remaining bits

Sources: [auto_gptq/nn_modules/qlinear/qlinear_cuda.py:108-203]()

## Forward Pass Implementation

The `forward` method implements the matrix multiplication between the input tensor and the quantized weights. It selects the appropriate CUDA kernel based on the bit-width:

```mermaid
flowchart TB
    subgraph "Forward Pass Control Flow"
        Input["Input tensor (x)"] --> Check{"CUDA available and<br>batch size < threshold?"}
        
        Check -->|"Yes"| CUDA["Use CUDA kernel"]
        Check -->|"No"| Fallback["Use PyTorch fallback"]
        
        CUDA --> SelectBits{"Select by bit width"}
        SelectBits -->|"2 bits"| VQ2["vecquant2matmul"]
        SelectBits -->|"3 bits"| VQ3["vecquant3matmul"]
        SelectBits -->|"4 bits"| VQ4["vecquant4matmul"]
        SelectBits -->|"8 bits"| VQ8["vecquant8matmul"]
        
        VQ2 --> Out["Output tensor"]
        VQ3 --> Out
        VQ4 --> Out
        VQ8 --> Out
        
        Fallback --> Unpack["Unpack weights"]
        Unpack --> ProcessWeights["Process weights and zeros"]
        ProcessWeights --> MatMul["torch.matmul"]
        MatMul --> Out
    end
```

The CUDA path is optimized for performance but requires specific alignment requirements. When CUDA cannot be used or for small batch sizes (below the `kernel_switch_threshold`), it falls back to a pure PyTorch implementation.

Sources: [auto_gptq/nn_modules/qlinear/qlinear_cuda.py:205-317]()

## CUDA vs CUDA-Old Implementation

AutoGPTQ maintains two CUDA implementations:

1. **Current CUDA** (`qlinear_cuda.py`): The primary implementation with improved handling of group indices
2. **Legacy CUDA** (`qlinear_cuda_old.py`): An older implementation that includes special handling for FP16 and "faster" kernels

The key differences between the two implementations:

| Feature | CUDA | CUDA-Old |
|---------|------|----------|
| Class identifier | `QUANT_TYPE = "cuda"` | `QUANT_TYPE = "cuda-old"` |
| FP16 optimization | Not directly supported | Has `use_cuda_fp16` parameter |
| CUDA kernel functions | Uses regular kernels (`vecquantXmatmul`) | Has both regular and "faster" kernels |
| Weight unpacking | Handles multiple iterations for efficiency | Simpler implementation |

The older implementation is maintained for backward compatibility and specific use cases where FP16 optimization is beneficial.

Sources: [auto_gptq/nn_modules/qlinear/qlinear_cuda_old.py:24-35](), [auto_gptq/nn_modules/qlinear/qlinear_cuda.py:24-35]()

## Implementation Requirements and Constraints

The CUDA implementation has specific requirements to function properly:

1. **Alignment Requirements**: 
   - For `autogptq_cuda_256`: Both input and output features must be divisible by 256
   - For `autogptq_cuda_64`: Both input and output features must be divisible by 64
   - If neither condition is met, falls back to PyTorch implementation

2. **Bit-width Support**:
   - Supports only 2, 3, 4, and 8-bit quantization
   - Different bit-widths use different specialized CUDA kernels

3. **Training Compatibility**:
   - CUDA implementation is disabled when `trainable=True`
   - Designed primarily for inference

Sources: [auto_gptq/nn_modules/qlinear/qlinear_cuda.py:38-102]()

## CUDA Implementation Details

The core of the CUDA implementation is in the specialized kernels imported from the compiled CUDA extensions. These kernels efficiently perform matrix multiplication with the packed quantized weights.

```mermaid
flowchart TD
    subgraph "CUDA Implementation Internals"
        Python["Python Interface<br>(QuantLinear Class)"] --> CUDA_EXT["CUDA Extensions"]
        CUDA_EXT --> CUDA64["autogptq_cuda_64"]
        CUDA_EXT --> CUDA256["autogptq_cuda_256"]
        
        CUDA64 --> VQ2_64["vecquant2matmul"]
        CUDA64 --> VQ3_64["vecquant3matmul"]
        CUDA64 --> VQ4_64["vecquant4matmul"]
        CUDA64 --> VQ8_64["vecquant8matmul"]
        
        CUDA256 --> VQ2_256["vecquant2matmul"]
        CUDA256 --> VQ3_256["vecquant3matmul"]
        CUDA256 --> VQ4_256["vecquant4matmul"]
        CUDA256 --> VQ8_256["vecquant8matmul"]
    end
```

Each CUDA kernel function follows this general pattern:
1. Takes the input tensor, quantized weights, and other parameters
2. Dequantizes weights on-the-fly during computation
3. Performs the matrix multiplication efficiently
4. Returns the output tensor

When CUDA is not available or when the input dimensions don't meet the requirements, the implementation falls back to a PyTorch-based approach that:
1. Unpacks the weights manually
2. Applies the quantization formula (scales * (weight - zeros))
3. Uses PyTorch's native matrix multiplication

Sources: [auto_gptq/nn_modules/qlinear/qlinear_cuda.py:214-250](), [auto_gptq/nn_modules/qlinear/qlinear_cuda.py:254-313]()

---

# Page: Exllama Implementation

# Exllama Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/nn_modules/qlinear/qlinear_exllama.py](auto_gptq/nn_modules/qlinear/qlinear_exllama.py)
- [auto_gptq/nn_modules/qlinear/qlinear_exllamav2.py](auto_gptq/nn_modules/qlinear/qlinear_exllamav2.py)

</details>



The Exllama implementation is an optimized backend for quantized linear layers in AutoGPTQ based on the Exllama project by turboderp. It provides a specialized CUDA-accelerated implementation for 4-bit quantization that offers improved performance for inference on supported GPUs. This page documents the technical details of how the Exllama backend is implemented and integrated into the AutoGPTQ system.

For information about other quantization backends, see [CUDA Implementation](#4.1), [Marlin Implementation](#4.3), or [Other Backends](#4.4).

## Architecture Overview

The Exllama implementation fits into AutoGPTQ's architecture as one of several specialized backends for quantized linear layers. Each backend optimizes for different hardware, quantization methods, or performance characteristics.

```mermaid
flowchart TD
    subgraph "AutoGPTQ Quantized Linear Layer System"
        QL["QuantLinear Selection"] --> |Based on configuration| Backend
        Backend --> |CUDA| CudaImpl["QuantLinear (CUDA)"]
        Backend --> |Triton| TritonImpl["QuantLinear (Triton)"]
        Backend --> |Exllama| ExllamaImpl["QuantLinear (Exllama)"]
        Backend --> |ExllamaV2| ExllamaV2Impl["QuantLinear (ExllamaV2)"]
        Backend --> |Marlin| MarlinImpl["QuantLinear (Marlin)"]
        Backend --> |Other| OtherImpl["Other Implementations"]
        
        ExllamaImpl --> |Relies on| ExllamaKernels["exllama_kernels (CUDA)"]
        ExllamaKernels --> |Provides| MakeQ4["make_q4()"]
        ExllamaKernels --> |Provides| Q4MatMul["q4_matmul()"]
    end
```

Sources: [auto_gptq/nn_modules/qlinear/qlinear_exllama.py:1-45]()

## Exllama QuantLinear Implementation

The Exllama backend is implemented through the `QuantLinear` class in the `qlinear_exllama.py` file. This class specializes in handling 4-bit quantization using efficient CUDA kernels.

```mermaid
classDiagram
    class "QuantLinear" {
        +QUANT_TYPE = "exllama"
        -qweight: Tensor
        -qzeros: Tensor
        -scales: Tensor
        -g_idx: Tensor
        -bias: Tensor
        -q4: Handle
        +__init__(bits, group_size, infeatures, outfeatures, bias, trainable)
        +post_init()
        +pack(linear, scales, zeros, g_idx)
        +forward(x)
    }
    
    class "External Functions" {
        +ext_make_q4(qweight, qzeros, scales, g_idx, device)
        +ext_q4_matmul(x, q4, q4_width)
    }
    
    "QuantLinear" --> "External Functions" : uses
```

Sources: [auto_gptq/nn_modules/qlinear/qlinear_exllama.py:47-185]()

### Key Components

1. **QuantLinear Class**: The main implementation of the quantized linear layer for Exllama backend.
   - Class attribute `QUANT_TYPE = "exllama"` identifies this implementation.
   - Designed specifically for 4-bit quantization.
   - Requires CUDA support and doesn't support training.

2. **External CUDA Functions**:
   - `ext_make_q4`: Creates a Q4Matrix handle from the quantized weights.
   - `ext_q4_matmul`: Performs matrix multiplication using the Q4Matrix.

3. **Buffer Tensors**:
   - `qweight`: Stores quantized weights in a packed format.
   - `qzeros`: Stores quantized zero points.
   - `scales`: Stores scaling factors.
   - `g_idx`: Stores group indices (for act-order quantization).
   - `bias`: Optional bias tensor.

Sources: [auto_gptq/nn_modules/qlinear/qlinear_exllama.py:14-45](), [auto_gptq/nn_modules/qlinear/qlinear_exllama.py:47-105]()

## Implementation Details

### Initialization Process

The `QuantLinear` class initialization creates buffer tensors for storing the quantized weights and related parameters:

1. Verifies 4-bit quantization (throws error for other bit sizes).
2. Rejects training mode (throws error if `trainable=True`).
3. Handles padding to ensure dimensions are multiples of 32.
4. Initializes tensors for storing quantized weights, zero points, scales, and group indices.
5. Optionally initializes a bias tensor.

The `post_init` method is called after initialization to create the CUDA handle:
1. Verifies CUDA device availability.
2. Creates a Q4 matrix representation using `ext_make_q4`.

Sources: [auto_gptq/nn_modules/qlinear/qlinear_exllama.py:47-105](), [auto_gptq/nn_modules/qlinear/qlinear_exllama.py:106-119]()

### Weight Packing Process

The `pack` method converts full-precision weights to the quantized format:

```mermaid
flowchart TD
    Linear["Linear Layer Weight"] --> |1. Clone weights| W["W (weight clone)"]
    W --> |2. Apply scales and zeros| IntWeight["Integer Weights"]
    IntWeight --> |3. Bit-pack into qweight| QWeight["Packed qweight tensor"]
    
    Zeros["Zeros"] --> |Subtract 1 and convert to uint32| ZerosUint["Zeros as uint32"]
    ZerosUint --> |Bit-pack into qzeros| QZeros["Packed qzeros tensor"]
    
    Scales["Scales"] --> |Convert to float16| ScalesHalf["Scales as float16"]
    
    QWeight --> |Store in| QLInstance["QuantLinear instance"]
    QZeros --> |Store in| QLInstance
    ScalesHalf --> |Store in| QLInstance
    
    GIdx["Group Indices"] --> |If provided| QLInstance
```

The packing process includes:
1. Converting the linear layer's weights to the appropriate format.
2. Applying scales and zeros to convert to integer values.
3. Bit-packing these integer values into the format required by the CUDA kernels.
4. Handling zero points through a similar bit-packing process.
5. Storing scales as float16 for efficiency.

Sources: [auto_gptq/nn_modules/qlinear/qlinear_exllama.py:121-172]()

### Inference Process (Forward Pass)

The inference process uses the packed weights for efficient matrix multiplication:

```mermaid
flowchart LR
    Input["Input (x)"] --> |1. Check and cast to float16| InputHalf["Input as float16"]
    InputHalf --> |2. Call ext_q4_matmul| Q4MatMul["q4_matmul"]
    Q4Handle["Q4 Handle"] --> Q4MatMul
    Q4MatMul --> |3. Matrix multiplication| Output["Output tensor"]
    Bias["Bias (if present)"] --> |4. Add bias| Output
    Output --> Return["Return result"]
```

Key steps in the forward pass:
1. Ensure input is in float16 format (warning if conversion needed).
2. Call `ext_q4_matmul` with the input and Q4 handle.
3. Add bias if present.
4. Return the result.

Sources: [auto_gptq/nn_modules/qlinear/qlinear_exllama.py:173-185]()

## Limitations and Requirements

The Exllama implementation has several specific requirements and limitations:

| Aspect | Requirement/Limitation |
|--------|------------------------|
| Bits | Only supports 4-bit quantization |
| Training | Not supported (inference only) |
| Hardware | Requires CUDA-capable GPU |
| Dimensions | Input features and output features must be multiples of 32 |
| Group size | Input features must be divisible by group size |
| Data type | Expects float16 (half-precision) inputs |

Sources: [auto_gptq/nn_modules/qlinear/qlinear_exllama.py:52-73](), [auto_gptq/nn_modules/qlinear/qlinear_exllama.py:173-180]()

## Integration with AutoGPTQ

The Exllama implementation is selected and used within the broader AutoGPTQ system through the dynamic import system. When a user configures their model to use the Exllama backend, the system:

1. Selects the `QuantLinear` class from `qlinear_exllama.py`.
2. Uses it for all quantized linear layers in the model.
3. Ensures CUDA dependencies are available, providing informative error messages if not.

The error handling in the import section demonstrates how the system gracefully handles missing dependencies:

```python
try:
    from exllama_kernels import make_q4, q4_matmul
except ImportError as e:
    exllama_import_exception = e

    def error_raiser_exllama(*args, **kwargs):
        raise ValueError(
            f"Trying to use the exllama backend, but could not import the C++/CUDA dependencies with the following error: {exllama_import_exception}"
        )

    make_q4 = error_raiser_exllama
    q4_matmul = error_raiser_exllama
```

Sources: [auto_gptq/nn_modules/qlinear/qlinear_exllama.py:14-25]()

## Relationship to ExllamaV2

The original Exllama implementation has been extended with a newer ExllamaV2 implementation, which provides additional optimizations and features. For details on the V2 implementation, see the `qlinear_exllamav2.py` file in the repository, which builds upon the concepts described here.

Sources: [auto_gptq/nn_modules/qlinear/qlinear_exllamav2.py:1-11]()

---

# Page: Marlin Implementation

# Marlin Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/nn_modules/qlinear/qlinear_marlin.py](auto_gptq/nn_modules/qlinear/qlinear_marlin.py)
- [auto_gptq/utils/marlin_utils.py](auto_gptq/utils/marlin_utils.py)
- [auto_gptq/utils/modeling_utils.py](auto_gptq/utils/modeling_utils.py)
- [autogptq_extension/marlin/marlin_cuda.cpp](autogptq_extension/marlin/marlin_cuda.cpp)
- [autogptq_extension/marlin/marlin_cuda_kernel.cu](autogptq_extension/marlin/marlin_cuda_kernel.cu)
- [tests/test_serialization.py](tests/test_serialization.py)

</details>



This page documents the Marlin backend implementation for quantized linear layers in AutoGPTQ. Marlin is a highly optimized CUDA kernel for INT4xFP16 matrix multiplication that provides significant performance improvements for inference with 4-bit quantized models on modern NVIDIA GPUs.

## 1. Overview and Purpose

Marlin is a specialized backend implementation that focuses on efficient INT4xFP16 matrix multiplication for quantized language models. It serves as one of several available backends in AutoGPTQ, alongside implementations like Exllama, CUDA, and Triton. The Marlin kernel is specifically optimized for NVIDIA GPUs with compute capability 8.0 or higher (Ampere architecture and newer).

Key features of the Marlin implementation include:
- Highly optimized CUDA kernel for 4-bit inference
- Custom weight packing format for optimal memory access patterns
- Support for both per-column and grouped quantization
- Specialized tensor core utilization for maximum hardware efficiency

Sources:
- [auto_gptq/nn_modules/qlinear/qlinear_marlin.py:36-48]()
- [autogptq_extension/marlin/marlin_cuda_kernel.cu:1-15]()

## 2. Architecture and Integration

The Marlin implementation consists of three main components:

1. **QuantLinear Class**: Implements the interface for quantized linear layers using Marlin
2. **CUDA Kernel**: Core computational implementation optimized for tensor cores
3. **Conversion Utilities**: Tools for repacking weights into Marlin's format

```mermaid
flowchart TB
    subgraph "AutoGPTQ Framework"
        BG["BaseGPTQForCausalLM"]
        AQ["AutoGPTQForCausalLM"]
        BG --> AQ
    end
    
    subgraph "Marlin Implementation"
        ML["MarlinQuantLinear Class"]
        MK["Marlin CUDA Kernel"]
        MR["Weight Repacking"]
        ML --> MK
        MR --> ML
    end
    
    subgraph "Model Loading Flow"
        CP["checkpoint_format=MARLIN"]
        CV["convert_to_marlin()"]
        CL["Load Cached Weights"]
    end
    
    AQ --> |"use_marlin=True"| ML
    CV --> MR
    CP --> CL --> ML
```

### 2.1 QuantLinear Implementation

The Marlin implementation provides a specialized `QuantLinear` class that handles the interface between PyTorch models and the optimized CUDA kernel. This class implements the following key functionality:

- Weight packing in a specialized format optimized for tensor cores
- Forward pass using the Marlin CUDA kernel
- Input/output dimension management
- Integration with the AutoGPTQ framework

Sources:
- [auto_gptq/nn_modules/qlinear/qlinear_marlin.py:86-190]()

### 2.2 CUDA Kernel Design

The Marlin CUDA kernel is a highly optimized implementation that uses advanced techniques to maximize performance:

```mermaid
flowchart LR
    subgraph "Kernel Execution"
        A["Input Matrix (FP16)"]
        B["Quantized Weights (INT4)"]
        S["Quantization Scales"]
        W["Workspace Buffer"]
        K["marlin_cuda() Kernel"]
        C["Output Matrix (FP16)"]
        
        A --> K
        B --> K
        S --> K
        W --> K
        K --> C
    end
    
    subgraph "Kernel Internals"
        ASM["Asynchronous Memory Loading"]
        TC["Tensor Core Operations"]
        TL["Thread Block Tiling"]
        SR["Shared Memory Reduction"]
        
        ASM --> TC --> SR
        TL --> TC
    end
```

Key optimizations in the CUDA kernel include:

1. **Asynchronous Memory Loading**: Uses asynchronous copy operations to overlap memory transfers with computation.
2. **Efficient Tensor Core Utilization**: Specialized data layout for optimal tensor core performance.
3. **Thread Block Tiling**: Carefully designed thread and block structure for maximum GPU utilization.
4. **Shared Memory Patterns**: Bank conflict-free memory accesses through explicit memory layout transformations.
5. **Pipeline Stages**: Multiple-stage pipeline to hide memory latency.

Sources:
- [autogptq_extension/marlin/marlin_cuda_kernel.cu:224-727]()
- [autogptq_extension/marlin/marlin_cuda.cpp:30-75]()

## 3. Requirements and Compatibility

### 3.1 Hardware Requirements

Marlin requires specific hardware capabilities:

| Requirement | Details |
|-------------|---------|
| GPU Architecture | NVIDIA GPU with compute capability 8.0+ (Ampere or newer) |
| CUDA Support | CUDA 11.0 or later |
| Memory | Sufficient VRAM for model and 96KB shared memory per SM |

Sources:
- [auto_gptq/nn_modules/qlinear/qlinear_marlin.py:92-95]()
- [autogptq_extension/marlin/marlin_cuda_kernel.cu:734]()
- [auto_gptq/utils/marlin_utils.py:90-98]()

### 3.2 Model Requirements

Marlin has specific constraints on model quantization parameters:

| Parameter | Requirement |
|-----------|-------------|
| Bits | Must be 4-bit quantization |
| Group Size | Must be either 128 or -1 (whole layer) |
| Quantization | Must use symmetric quantization (not asymmetric) |
| Act-Order | Does not support act-order/desc-act quantization |
| Dimensions | `infeatures` must be divisible by 128, `outfeatures` by 256 |

Sources:
- [auto_gptq/nn_modules/qlinear/qlinear_marlin.py:97-106]()
- [auto_gptq/utils/marlin_utils.py:102-115]()

## 4. Weight Packing Format

Marlin uses a specialized weight packing format for optimal performance. The conversion process from standard quantized weights to Marlin format involves several key steps:

1. **Permutation**: Weights are permuted to match tensor core memory access patterns
2. **Bit Packing**: INT4 values are packed into INT32 words for efficient storage and access
3. **Scale Arrangement**: Quantization scales are rearranged for efficient tensor core operations

```mermaid
flowchart TB
    subgraph "Quantized Weights (Original Format)"
        QW["qweight (INT4 packed)"]
        QZ["qzeros (INT4 packed)"]
        QS["scales (FP16)"]
    end
    
    subgraph "Marlin Packing Process"
        RP["weight_reshape + permute"]
        SP["scale_reshape + permute"] 
        BP["bit_packing (8 values per INT32)"]
    end
    
    subgraph "Marlin Format"
        MB["B: Packed Weights (INT32)"]
        MS["s: Rearranged Scales (FP16)"]
    end
    
    QW --> RP --> BP --> MB
    QS --> SP --> MS
    QZ --> |"ensures symmetric quantization"| RP
```

The `pack()` method in the `QuantLinear` class handles this conversion process, taking a fake-quantized linear layer and converting it to the Marlin format.

Sources:
- [auto_gptq/nn_modules/qlinear/qlinear_marlin.py:133-177]()
- [auto_gptq/nn_modules/qlinear/qlinear_marlin.py:54-83]()

## 5. Model Conversion and Usage

### 5.1 Converting Models to Marlin

AutoGPTQ provides utilities to convert existing GPTQ-quantized models to the Marlin format. This is typically handled automatically when loading a model with `use_marlin=True`.

```mermaid
flowchart TB
    subgraph "From_Quantized Flow"
        LM["Load Model"] --> CHK{Check Cache}
        CHK -->|"Cache exists"| LC["Load from Cache"]
        CHK -->|"No cache"| CM["Convert Model"]
        CM --> CP["Cache Packed Weights"]
        CP --> LMC["Load Model with Cache"]
        LC --> UM["Use Marlin"]
        LMC --> UM
    end
```

The conversion process:
1. Validates model compatibility with Marlin requirements
2. Replaces standard `QuantLinear` layers with Marlin's implementation
3. Repacks weights into the Marlin format
4. Optionally caches the converted model for faster loading

Sources:
- [auto_gptq/utils/marlin_utils.py:24-86]()
- [auto_gptq/utils/marlin_utils.py:119-198]()

### 5.2 Usage in AutoGPTQ

To use the Marlin implementation with AutoGPTQ, simply set `use_marlin=True` when loading a quantized model:

```python
from auto_gptq import AutoGPTQForCausalLM

# Load a model with Marlin backend
model = AutoGPTQForCausalLM.from_quantized(
    "path/to/model",
    device="cuda:0",
    use_marlin=True  # Enable Marlin backend
)
```

When a model is loaded with Marlin for the first time, AutoGPTQ automatically:
1. Validates compatibility with Marlin requirements
2. Converts the model weights to Marlin format
3. Caches the converted weights for faster loading next time

Sources:
- [tests/test_serialization.py:26-51]()
- [tests/test_serialization.py:52-70]()

## 6. Performance Considerations

### 6.1 Optimizations

Marlin implements several key optimizations for maximum performance:

1. **Kernel Parameter Selection**: Automatically selects optimal thread block dimensions based on input size
2. **Parallel Execution**: Handles larger batch sizes by splitting into parallel problems
3. **Memory Access Patterns**: Carefully designed memory access patterns to maximize cache utilization
4. **Asynchronous Operations**: Uses asynchronous memory copies to overlap memory transfers with computation

Sources:
- [autogptq_extension/marlin/marlin_cuda_kernel.cu:781-797]()
- [autogptq_extension/marlin/marlin_cuda_kernel.cu:244-272]()
- [autogptq_extension/marlin/marlin_cuda_kernel.cu:54-101]()

### 6.2 Limitations

While Marlin offers excellent performance, it has some limitations to be aware of:

- Only supports 4-bit quantization
- Requires specific layer dimensions (divisible by 128/256)
- Only works with symmetric quantization
- Not compatible with AMD GPUs (ROCm)
- Does not support training (inference only)

Sources:
- [auto_gptq/nn_modules/qlinear/qlinear_marlin.py:92-106]()
- [auto_gptq/utils/marlin_utils.py:102-115]()

## 7. Serialization and Caching

Marlin implements efficient serialization and caching mechanisms to avoid redundant conversions:

1. **Format Detection**: Detects if a model is already in Marlin format
2. **Cached Conversion**: Stores converted models in a cache for faster loading
3. **Direct Serialization**: Models can be saved directly in Marlin format

This caching mechanism significantly improves loading times for subsequent uses of the same model.

Sources:
- [auto_gptq/utils/marlin_utils.py:24-86]()
- [tests/test_serialization.py:26-70]()

---

# Page: Other Backends

# Other Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/utils/import_utils.py](auto_gptq/utils/import_utils.py)

</details>



This document provides detailed information about alternative backends for quantized linear operations in AutoGPTQ beyond the primary CUDA, Exllama, and Marlin implementations. These backends offer different performance characteristics, hardware compatibility options, and optimization strategies for quantized inference.

For information about the CUDA implementation, see [CUDA Implementation](#4.1). For details on the Exllama backend, see [Exllama Implementation](#4.2). For information on the Marlin backend, see [Marlin Implementation](#4.3).

## Backend Selection Process

AutoGPTQ dynamically selects the appropriate backend for quantized linear operations based on hardware availability, user preferences, and quantization parameters. The selection logic prioritizes specialized backends for specific hardware and falls back to more general implementations when necessary.

```mermaid
flowchart TD
    start["dynamically_import_QuantLinear()"] --> check_habana{"Habana HPU\nAvailable?"}
    check_habana -->|Yes| HPU["QuantLinear (HPU)"]
    check_habana -->|No| check_qigen{"use_qigen\nTrue?"}
    
    check_qigen -->|Yes| check_qigen_avail{"QiGen\nAvailable?"}
    check_qigen_avail -->|Yes| QiGen["QuantLinear (QiGen)"]
    check_qigen_avail -->|No| QiGenError["Raise Error"]
    
    check_qigen -->|No| check_triton{"use_triton or\nuse_tritonv2?"}
    
    check_triton -->|Yes| check_tritonv2{"use_tritonv2?"}
    check_tritonv2 -->|Yes| TritonV2["QuantLinear (TritonV2)"]
    check_tritonv2 -->|No| Triton["QuantLinear (Triton)"]
    
    check_triton -->|No| check_marlin{"bits==4 and\nuse_marlin?"}
    check_marlin -->|Yes| Marlin["QuantLinear (Marlin)"]
    
    check_marlin -->|No| check_exllamav2{"bits==4 and\nnot disable_exllamav2\nand EXLLAMAV2_AVAILABLE?"}
    check_exllamav2 -->|Yes| ExllamaV2["QuantLinear (ExllamaV2)"]
    
    check_exllamav2 -->|No| check_exllama{"bits==4 and\nnot disable_exllama\nand EXLLAMA_AVAILABLE?"}
    check_exllama -->|Yes| Exllama["QuantLinear (Exllama)"]
    
    check_exllama -->|No| check_desc_act{"desc_act and\ngroup_size != -1?"}
    check_desc_act -->|No| CUDA_Old["QuantLinear (CUDA Old)"]
    check_desc_act -->|Yes| CUDA["QuantLinear (CUDA)"]

    class start,check_habana,check_qigen,check_qigen_avail,check_triton,check_tritonv2,check_marlin,check_exllamav2,check_exllama,check_desc_act node
    class HPU,QiGen,TritonV2,Triton,Marlin,ExllamaV2,Exllama,CUDA_Old,CUDA,QiGenError leaf
```

Sources: [auto_gptq/utils/import_utils.py:59-112]()

## Triton Backend

The Triton backend leverages the Triton language and compiler for GPU programming, offering an alternative implementation of quantized linear operations that can achieve good performance without the need for custom CUDA kernels.

### Triton and TritonV2 Implementations

AutoGPTQ provides two variants of the Triton backend:
1. **Standard Triton**: The original implementation
2. **TritonV2**: An improved version with optimizations

The implementation is selected based on the `use_triton` and `use_tritonv2` flags. For AMD GPUs, AutoGPTQ will display a warning as Triton support on AMD hardware is untested.

```mermaid
classDiagram
    class QuantLinearBase {
        +forward(x) torch.Tensor
        +pack()
    }
    
    class QuantLinearTriton {
        -qweight: torch.Tensor
        -scales: torch.Tensor
        -zeros: torch.Tensor
        -bits: int
        -group_size: int
        +forward(x) torch.Tensor
        +pack()
    }
    
    class QuantLinearTritonV2 {
        -qweight: torch.Tensor
        -scales: torch.Tensor
        -zeros: torch.Tensor
        -bits: int
        -group_size: int
        +forward(x) torch.Tensor
        +pack()
    }
    
    QuantLinearBase <|-- QuantLinearTriton
    QuantLinearBase <|-- QuantLinearTritonV2
```

Sources: [auto_gptq/utils/import_utils.py:84-93]()

### When to Use Triton

The Triton backend is particularly useful when:
- You don't have custom CUDA kernel support
- You need flexibility across different GPU architectures
- You're working in environments where custom CUDA extensions are difficult to install

The Triton backend is selected when `use_triton=True` or `use_tritonv2=True` is specified in the initialization process.

## QiGen Backend

QiGen (Quantized Inference Generator) is a specialized backend for quantized operations that aims to provide high performance with an optimized implementation.

### Implementation Details

The QiGen backend is implemented in the `qlinear_qigen.py` module and can be selected by setting `use_qigen=True`. The system checks for QiGen availability and raises an error if it's not available but has been explicitly requested.

```mermaid
flowchart TD
    start["Request QiGen Backend"] --> check{"QIGEN_AVAILABLE?"}
    check -->|Yes| QiGen["Load QuantLinear QiGen Implementation"]
    check -->|No| Error["Raise Error with QIGEN_EXCEPTION details"]
```

Sources: [auto_gptq/utils/import_utils.py:77-82]()

### When to Use QiGen

The QiGen backend is suitable for:
- Users who have successfully installed the QiGen package
- Scenarios where other backends aren't providing optimal performance
- Specialized quantization strategies that benefit from QiGen's implementation

## Habana HPU Backend

The Habana HPU (Habana Processing Unit) backend provides support for running quantized models on Habana's AI accelerator hardware. This backend is automatically selected when Habana hardware is detected in the system.

### Implementation Details

The HPU backend is defined in `qlinear_hpu.py` and is automatically selected if the system detects that the Habana frameworks are available.

```mermaid
flowchart TD
    start["Check for HPU"] --> check{"habana_frameworks.torch.hpu\nAvailable?"}
    check -->|Yes| HPU["Return QuantLinear (HPU)"]
    check -->|No| continue["Continue to other backends"]
```

Sources: [auto_gptq/utils/import_utils.py:70-76]()

### When to Use HPU Backend

The HPU backend is automatically selected when:
- You're running on a system with Habana AI accelerators
- The Habana frameworks for PyTorch have been properly installed
- You want to leverage specialized hardware acceleration for quantized models

## ExllamaV2 Backend

ExllamaV2 is an evolution of the Exllama backend with improved performance characteristics and additional optimizations. This backend is specifically optimized for 4-bit quantized models.

### Implementation Details

The ExllamaV2 backend is selected when:
- The quantization bitwidth is 4 (`bits=4`)
- ExllamaV2 kernels are available (`EXLLAMAV2_KERNELS_AVAILABLE=True`)
- The user hasn't explicitly disabled ExllamaV2 (`disable_exllamav2=False`)

```mermaid
flowchart TD
    start["Check for ExllamaV2"] --> check1{"bits == 4?"}
    check1 -->|Yes| check2{"disable_exllamav2 == False?"}
    check1 -->|No| Fallback["Continue to fallback options"]
    check2 -->|Yes| check3{"EXLLAMAV2_KERNELS_AVAILABLE?"}
    check2 -->|No| Fallback
    check3 -->|Yes| ExllamaV2["Use QuantLinear (ExllamaV2)"]
    check3 -->|No| Fallback
```

Sources: [auto_gptq/utils/import_utils.py:103-104]()

### When to Use ExllamaV2

ExllamaV2 is recommended when:
- You're working with 4-bit quantized models
- You need maximum inference performance
- You have a system with compatible GPU hardware
- You have the ExllamaV2 kernels properly installed

## Backend Comparison

The following table compares the key characteristics of the various backends available in AutoGPTQ:

| Backend     | Bit Support | Special Requirements           | Hardware Support     | Relative Performance |
|-------------|------------|--------------------------------|----------------------|---------------------|
| CUDA        | Any        | CUDA toolkit                   | NVIDIA GPUs          | Good                |
| CUDA (Old)  | Any        | CUDA toolkit                   | NVIDIA GPUs          | Moderate            |
| Exllama     | 4-bit      | Exllama kernels                | NVIDIA GPUs          | Very Good (4-bit)   |
| ExllamaV2   | 4-bit      | ExllamaV2 kernels              | NVIDIA GPUs          | Excellent (4-bit)   |
| Marlin      | 4-bit      | Marlin CUDA                    | NVIDIA GPUs          | Excellent (4-bit)   |
| Triton      | Any        | Triton                         | NVIDIA GPUs, AMD*    | Good                |
| TritonV2    | Any        | Triton                         | NVIDIA GPUs, AMD*    | Very Good           |
| QiGen       | Any        | QiGen package                  | NVIDIA GPUs          | Good                |
| HPU         | Any        | Habana frameworks              | Habana HPUs          | Good (on HPUs)      |

*Triton support on AMD GPUs is untested and may have issues

Sources: [auto_gptq/utils/import_utils.py:59-112]()

## Backend Selection Priority

AutoGPTQ uses the following priority order when selecting backends:

```mermaid
flowchart TD
    start["Backend Selection Priority"] --> HPU["1. HPU (if available)"]
    HPU --> QiGen["2. QiGen (if requested)"]
    QiGen --> Triton["3. Triton/TritonV2 (if requested)"]
    Triton --> Marlin["4. Marlin (if bits=4 and requested)"]
    Marlin --> ExllamaV2["5. ExllamaV2 (if bits=4 and available)"]
    ExllamaV2 --> Exllama["6. Exllama (if bits=4 and available)"]
    Exllama --> CUDA["7. CUDA/CUDA_Old (fallback)"]
```

The selection mechanism enables AutoGPTQ to adapt to different hardware configurations and user preferences, providing flexibility while maintaining high performance for quantized model inference.

Sources: [auto_gptq/utils/import_utils.py:59-112]()

---

# Page: Installation and Building

# Installation and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_wheels_rocm.yml](.github/workflows/build_wheels_rocm.yml)
- [auto_gptq/__init__.py](auto_gptq/__init__.py)
- [setup.py](setup.py)

</details>



This page provides a comprehensive guide to installing and building AutoGPTQ for different platforms. It covers installation methods, environment configuration, CUDA and ROCm build processes, and troubleshooting common issues. For information about using AutoGPTQ after installation, see [Usage Guide](#6).

## Prerequisites

Before installing AutoGPTQ, ensure your system meets the following requirements:

- **Python**: 3.8 - 3.11
- **PyTorch**: 1.13.0 or higher
- **CUDA**: 11.7, 11.8, or 12.x (for CUDA builds)
- **ROCm**: 5.4.2, 5.6.1, or 5.7.3 (for AMD GPU builds)
- **C++ Compiler**: Compatible with your CUDA/ROCm version

Supported platforms include Linux and Windows, with appropriate development tools installed.

Sources: [setup.py:125-138](), [setup.py:28-40]()

## Installation Options

### Installation Diagram

```mermaid
flowchart LR
    subgraph "Installation Methods"
        PyPI["PyPI Installation"]
        Source["Source Installation"]
    end
    
    subgraph "Build Options"
        CUDA["CUDA Build"]
        ROCm["ROCm Build"]
        CPU["CPU-only Build"]
    end
    
    PyPI --> |"pip install auto-gptq"| StandardInstall["Standard Install"]
    PyPI --> |"pip install auto-gptq[triton]"| TritonInstall["With Triton"]
    
    Source --> |"BUILD_CUDA_EXT=1"| CUDA
    Source --> |"ROCM_VERSION=x.x.x"| ROCm
    Source --> |"BUILD_CUDA_EXT=0"| CPU
    
    CUDA --> |"Supports"| CudaBackends["CUDA/Exllama/Marlin Backends"]
    ROCm --> |"Supports"| RocmBackends["ROCm Backends"]
    CPU --> |"Supports"| CPUBackends["CPU/Triton Backends"]
```

Sources: [setup.py:43-48](), [setup.py:77-247]()

### From PyPI

The simplest installation method is via PyPI:

```bash
pip install auto-gptq
```

For additional features, install with optional dependencies:

```bash
pip install auto-gptq[triton]  # With Triton support
pip install auto-gptq[test]    # With testing dependencies
```

Sources: [setup.py:139-144]()

### From Source

Building from source allows for customization and ensures compatibility with your specific environment:

```bash
git clone https://github.com/AutoGPTQ/AutoGPTQ.git
cd AutoGPTQ
pip install -e .
```

For specialized builds (discussed in the following sections), you can set environment variables to control the build process.

Sources: [setup.py:254-261]()

## Build Configuration

### Environment Variables

The build process is controlled by several environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `BUILD_CUDA_EXT` | `1` | Whether to build CUDA extensions |
| `DISABLE_QIGEN` | `1` | Whether to disable QiGen kernel generation |
| `COMPILE_MARLIN` | `1` | Whether to compile Marlin backend |
| `ROCM_VERSION` | None | ROCm version (e.g., "5.7.3") for AMD GPU builds |
| `TORCH_CUDA_ARCH_LIST` | Auto-detected | CUDA architectures to build for |
| `CUDA_PATH` | Auto-detected | Path to CUDA installation (required on Windows) |
| `PYPI_RELEASE` | None | Whether building for PyPI release |

Sources: [setup.py:43-48](), [setup.py:107-119](), [setup.py:214-219]()

## CUDA Build Process

The CUDA build process compiles several optimized kernels and extensions to enable GPU acceleration for AutoGPTQ. More detailed information can be found in [CUDA Build Process](#5.1).

### CUDA Build Components

```mermaid
flowchart TD
    subgraph "CUDA Extensions"
        cuda64["autogptq_cuda_64"]
        cuda256["autogptq_cuda_256"]
        exllama["exllama_kernels"]
        exllamav2["exllamav2_kernels"]
        marlin["autogptq_marlin_cuda"]
        qigen["cQIGen"]
    end
    
    subgraph "Dependencies"
        torch["PyTorch CUDA"]
        compiler["C++ Compiler"]
        nvidia["NVIDIA CUDA Toolkit"]
    end
    
    subgraph "Build Process"
        setup["setup.py"]
        detect["Detect CUDA Arch"]
        build["Build Extensions"]
    end
    
    torch --> setup
    compiler --> setup
    nvidia --> setup
    
    setup --> detect
    detect --> build
    
    build --> cuda64
    build --> cuda256
    build --> exllama
    build --> exllamav2
    build --> |"if COMPILE_MARLIN=1"| marlin
    build --> |"if not DISABLE_QIGEN"| qigen
```

Sources: [setup.py:172-246]()

### CUDA Architecture Detection

AutoGPTQ automatically detects the CUDA architecture of your GPUs and builds optimized code for those architectures. You can also manually specify architectures using the `TORCH_CUDA_ARCH_LIST` environment variable.

Note: AutoGPTQ requires Pascal architecture (compute capability 6.0) or higher. The following compute capabilities are not supported:
- 3.5, 3.7 (Kepler)
- 5.0, 5.2, 5.3 (Maxwell)

Sources: [setup.py:48-74](), [setup.py:107-119]()

## ROCm Build Process

The ROCm build process enables AutoGPTQ to run on AMD GPUs. More details can be found in [ROCm Build Process](#5.2).

### ROCm Build Diagram

```mermaid
flowchart TD
    subgraph "ROCm Build Environment"
        rocm["ROCm Installation"]
        hip["HIP Framework"]
        rocsparse["rocSPARSE Library"]
        rocblas["rocBLAS Library"]
    end
    
    subgraph "Build Process"
        setup["setup.py"]
        version["Set ROCM_VERSION"]
        extensions["Build Extensions"]
    end
    
    subgraph "Output"
        wheel["Python Wheel"]
    end
    
    rocm --> hip
    rocm --> rocsparse
    rocm --> rocblas
    
    hip --> setup
    rocsparse --> setup
    rocblas --> setup
    
    setup --> version
    version --> extensions
    extensions --> wheel
```

Sources: [.github/workflows/build_wheels_rocm.yml:84-127]()

### ROCm Setup

To build with ROCm support, set the `ROCM_VERSION` environment variable:

```bash
ROCM_VERSION=5.7.3 pip install -e .
```

Currently supported ROCm versions are 5.4.2, 5.6.1, and 5.7.3, with 5.7.3 being the recommended version for compatibility with PyTorch 2.2.0.

Note that the ROCm build does not include the Marlin backend, which is CUDA-specific.

Sources: [.github/workflows/build_wheels_rocm.yml:90-99](), [setup.py:84-98]()

## Extension Architecture

### Quantized Linear Layers

```mermaid
graph TD
    subgraph "QuantLinear Backend Selection"
        dynamic["dynamically_import_QuantLinear()"]
        selection["Backend Selection Logic"]
    end
    
    subgraph "CUDA Kernels"
        cuda64["autogptq_cuda_64"]
        cuda256["autogptq_cuda_256"]
    end
    
    subgraph "Specialized Backends"
        exllama["exllama_kernels"]
        exllamav2["exllamav2_kernels"]
        marlin["autogptq_marlin_cuda"]
        qigen["cQIGen"]
    end
    
    dynamic --> selection
    selection --> |"Based on bits, group_size"| cuda64
    selection --> |"Based on bits, group_size"| cuda256
    selection --> |"If not disable_exllama"| exllama
    selection --> |"If not disable_exllama"| exllamav2
    selection --> |"If use_marlin"| marlin
    selection --> |"If bits=4, not Windows/ARM"| qigen
```

Sources: [setup.py:172-246]()

## Platform-Specific Considerations

### Windows

Windows builds require additional configuration:

- Set `CUDA_PATH` environment variable to your CUDA installation path
- Visual Studio with C++ build tools must be installed
- For Exllama/ExllamaV2, additional libraries are linked (cublas.lib)

Sources: [setup.py:214-219](), [setup.py:223-245]()

### Linux/Unix

Linux builds support more optimization options:

- QiGen kernels are automatically generated (unless disabled)
- Marlin backend can be compiled
- More optimization flags are available for C++ extensions

Sources: [setup.py:152-162](), [setup.py:189-212]()

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Missing CUDA when building | Ensure PyTorch is installed with CUDA support |
| Compilation errors | Make sure your compiler is compatible with your CUDA version |
| Missing CUDA_PATH on Windows | Set the environment variable to point to your CUDA installation |
| Unsupported architecture | Check if your GPU's compute capability is supported (requires ≥ 6.0) |
| Build isolation issues | Use `pip install --no-build-isolation -e .` |
| ROCm compatibility | Ensure PyTorch is built with ROCm support matching your version |

Sources: [setup.py:78-105](), [setup.py:113-119]()

## Version Information

The current version of AutoGPTQ is defined in `__init__.py` and referenced in `setup.py`. Version strings include CUDA or ROCm version information when built from source (e.g., "0.8.0.dev0+cu121" for CUDA 12.1).

Sources: [auto_gptq/__init__.py:6](), [setup.py:98-123]()

## Dependencies

AutoGPTQ requires the following dependencies:

```
accelerate>=0.26.0
datasets
sentencepiece
numpy
rouge
gekko
torch>=1.13.0
safetensors
transformers>=4.31.0
peft>=0.5.0
tqdm
threadpoolctl
```

Optional dependencies include:
- `triton==2.0.0` for Triton backend
- Testing dependencies: `pytest`, `parameterized`
- Code quality tools: `ruff==0.1.5`

Sources: [setup.py:125-144]()

---

# Page: CUDA Build Process

# CUDA Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_wheels_rocm.yml](.github/workflows/build_wheels_rocm.yml)
- [auto_gptq/__init__.py](auto_gptq/__init__.py)
- [setup.py](setup.py)

</details>



This document explains how to build AutoGPTQ with CUDA support, including the build-time detection of CUDA capabilities, extension compilation, and platform-specific considerations. For information about building with ROCm support for AMD GPUs, see [ROCm Build Process](#5.2).

## 1. Overview

AutoGPTQ's CUDA implementation allows for GPU-accelerated quantization and inference using NVIDIA GPUs. The build process compiles several CUDA extensions that optimize matrix operations for quantized models.

```mermaid
flowchart TD
    A["CUDA Build Process"] --> B["Environment Detection"]
    B --> C["Compute Capability Detection"]
    B --> D["PyTorch/CUDA Version Detection"]
    C --> E["CUDA Extension Compilation"]
    D --> E
    E --> F["autogptq_cuda_64"]
    E --> G["autogptq_cuda_256"]
    E --> H["exllama_kernels"]
    E --> I["exllamav2_kernels"]
    E --> J["Other Extensions"]
    J --> K["Marlin (conditional)"]
    J --> L["QiGen (conditional)"]
```

Sources: [setup.py:43-251]()

## 2. Prerequisites

Before building AutoGPTQ with CUDA support, ensure you have:

| Requirement | Details |
|-------------|---------|
| CUDA Toolkit | Compatible with your PyTorch installation |
| PyTorch | Version ≥ 1.13.0 with CUDA support |
| C++ Compiler | g++ (Linux/macOS) or Visual Studio (Windows) |
| NVIDIA GPU | Pascal architecture (compute capability ≥ 6.0) or newer |

The build system detects the CUDA version from PyTorch and ensures compatibility between them. AutoGPTQ does not support GPUs with compute capabilities older than Pascal (6.0).

Sources: [setup.py:125-138](), [setup.py:93-105](), [setup.py:113-119]()

## 3. Build Configuration Options

The build process can be customized through environment variables:

| Environment Variable | Default | Description |
|---------------------|---------|-------------|
| `BUILD_CUDA_EXT` | `1` | Set to `0` to disable building CUDA extensions |
| `DISABLE_QIGEN` | `1` | Set to `0` to enable QiGen kernel generation |
| `COMPILE_MARLIN` | `1` | Set to `0` to disable Marlin extension |
| `CUDA_VERSION` | Detected from PyTorch | Override CUDA version detection |
| `TORCH_CUDA_ARCH_LIST` | Auto-detected | Specify target CUDA architectures |

Example of building with specific configuration:
```bash
BUILD_CUDA_EXT=1 DISABLE_QIGEN=0 TORCH_CUDA_ARCH_LIST="7.5;8.0;8.6" pip install .
```

Sources: [setup.py:44-48](), [setup.py:107-119]()

## 4. Compute Capability Detection

The build system automatically detects available GPU compute capabilities to optimize the compiled extensions.

```mermaid
flowchart TD
    A["Compute Capability Detection"] --> B{"TORCH_CUDA_ARCH_LIST\ndefined?"}
    B -->|Yes| C["Use specified architectures"]
    B -->|No| D["Detect local GPU architectures"]
    D --> E["Filter unsupported architectures\n(< compute capability 6.0)"]
    C --> F["Validate against unsupported list"]
    E --> G["Build optimized extensions\nfor detected architectures"]
    F --> G
```

The `detect_local_sm_architectures()` function identifies the compute capabilities of available GPUs and ensures they're supported. If the environment variable `TORCH_CUDA_ARCH_LIST` is set, it uses those architectures instead of auto-detection.

Sources: [setup.py:50-74](), [setup.py:106-119]()

## 5. CUDA Extension Modules

AutoGPTQ builds several CUDA extensions to accelerate different aspects of quantization and inference:

### 5.1 Core CUDA Extensions

These extensions are always built when CUDA is enabled:

| Extension | Purpose | Source Files |
|-----------|---------|-------------|
| `autogptq_cuda_64` | Kernels for handling 64-bit operations | `autogptq_extension/cuda_64/*.{cpp,cu}` |
| `autogptq_cuda_256` | Kernels for handling 256-bit operations | `autogptq_extension/cuda_256/*.{cpp,cu}` |
| `exllama_kernels` | Optimized kernels from Exllama implementation | `autogptq_extension/exllama/*.{cpp,cu}` |
| `exllamav2_kernels` | Optimized kernels from ExllamaV2 implementation | `autogptq_extension/exllamav2/*.{cpp,cu}` |

Sources: [setup.py:172-246]()

### 5.2 Conditional Extensions

These extensions are conditionally built based on platform and configuration:

| Extension | Condition | Purpose |
|-----------|-----------|---------|
| `cQIGen` | Non-Windows and `DISABLE_QIGEN=0` | Optimized kernels generated at build-time |
| `autogptq_marlin_cuda` | CUDA-only (not ROCm) and `COMPILE_MARLIN=1` | FP16×INT4 optimized matrix multiplication |

The QiGen extension dynamically generates optimized kernels during the build process based on the host CPU capabilities.

Sources: [setup.py:152-161](), [setup.py:201-212]()

## 6. Build Process Flow

The complete build process follows this sequence:

```mermaid
flowchart TD
    Start("Setup Script Execution") --> CheckEnv["Check Environment Variables"]
    CheckEnv --> CheckPyTorch["Check PyTorch Installation"]
    CheckPyTorch --> DetectVersion["Detect CUDA/ROCm Version"]
    DetectVersion --> CheckArch["Check/Detect Compute Capabilities"]
    CheckArch --> GenQiGen{"Generate QiGen Kernels\n(if enabled)"}
    GenQiGen --> DefineExts["Define Extensions to Build"]
    DefineExts --> BuildExts["Build Extensions with PyTorch's BuildExtension"]
    BuildExts --> InstallPkg["Install Package"]
    InstallPkg --> End("Installation Complete")
```

Sources: [setup.py:77-251](), [setup.py:252-261]()

## 7. Platform-Specific Considerations

### 7.1 Windows

On Windows, additional configuration is required:

- The `CUDA_PATH` environment variable must be set to the CUDA installation path
- Additional linking arguments are needed for the cublas library
- Visual C++ build tools must be installed and configured

```python
# Windows-specific linking configuration
cuda_path = os.environ.get("CUDA_PATH", None)
if cuda_path is None:
    raise ValueError("The environment variable CUDA_PATH must be set...")
extra_link_args = ["-L", f"{cuda_path}/lib/x64/cublas.lib"]
```

Sources: [setup.py:214-221]()

### 7.2 Linux/Unix

On Linux platforms, additional optimizations are enabled:

- The QiGen extension can be built with platform-specific CPU optimizations (AVX, AVX2, FMA)
- The Marlin extension can be built for additional performance

Sources: [setup.py:152-161](), [setup.py:201-212]()

## 8. Troubleshooting

Common issues during the CUDA build process:

| Issue | Solution |
|-------|----------|
| PyTorch not found | Install PyTorch with CUDA support first |
| Unsupported compute capability | Ensure your GPU has compute capability ≥ 6.0 or specify with `TORCH_CUDA_ARCH_LIST` |
| CUDA_PATH not set (Windows) | Set the `CUDA_PATH` environment variable to your CUDA installation |
| Build isolation errors | Use pip install with `--no-build-isolation` flag |
| Conflicting CUDA versions | Ensure PyTorch CUDA version matches system CUDA version |

For CUDA version conflicts, you may need to reinstall PyTorch with the appropriate CUDA version or set the `CUDA_VERSION` environment variable explicitly.

Sources: [setup.py:77-105](), [setup.py:214-221]()

## 9. Version Information

The build process appends the CUDA version to the package version string for non-PyPI releases. This helps identify which CUDA version the package was built for:

```python
# For non-PyPI releases
common_setup_kwargs['version'] += f"+cu{CUDA_VERSION}"
```

For official PyPI releases, the version follows standard PEP 440 format without the CUDA suffix.

Sources: [setup.py:122-123](), [setup.py:98-103]()

---

# Page: ROCm Build Process

# ROCm Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_wheels_rocm.yml](.github/workflows/build_wheels_rocm.yml)

</details>



This document details the process of building AutoGPTQ with AMD ROCm support, enabling quantized language models to run on AMD GPUs. For information about building with NVIDIA CUDA support, see [CUDA Build Process](#5.1).

## Purpose and Scope

The ROCm build process creates compatible AutoGPTQ packages for AMD GPUs using the Radeon Open Compute (ROCm) platform. This documentation covers:

- System requirements for ROCm builds
- The automated build workflow implemented in GitHub Actions
- Manual build instructions
- Integration with the broader AutoGPTQ architecture
- Troubleshooting common issues

## System Requirements

The following components are required to build AutoGPTQ with ROCm support:

| Component | Requirement |
|-----------|-------------|
| Operating System | Ubuntu 20.04 |
| Python Version | 3.8, 3.9, 3.10, or 3.11 |
| ROCm Version | 5.7.3 (matches PyTorch 2.2.0) |
| Hardware | AMD GPU compatible with ROCm 5.7.3 |

Sources: [.github/workflows/build_wheels_rocm.yml:10-13]()

## ROCm Build Process Overview

```mermaid
graph TD
    AMD_GPU["AMD GPU Environment"] --> ROCm_Install["ROCm 5.7.3 Installation"]
    ROCm_Install --> Python_Setup["Python Environment Setup"]
    Python_Setup --> Install_Deps["Install Dependencies"]
    Install_Deps --> Build_Process["Build AutoGPTQ with ROCm"]
    Build_Process --> Generate_Wheel["Generate Wheel Package"]
    Generate_Wheel --> Deploy["Deploy on AMD GPU System"]
```

Sources: [.github/workflows/build_wheels_rocm.yml:84-126]()

## Required Dependencies

Building AutoGPTQ with ROCm support requires several specific dependencies:

```mermaid
graph TD
    subgraph "System_Requirements"
        Ubuntu["Ubuntu 20.04"] --> ROCm["ROCm 5.7.3"]
        Ubuntu --> Python["Python (3.8-3.11)"]
    end
    
    subgraph "ROCm_Libraries"
        ROCm --> RocSparse["rocsparse-dev"]
        ROCm --> RocThrust["rocthrust-dev"]
        ROCm --> RocBLAS["rocblas-dev"]
        ROCm --> HipBLAS["hipblas-dev"]
        ROCm --> HipSparse["hipsparse-dev"]
    end
    
    subgraph "Python_Packages"
        Python --> BuildTools["build, setuptools, wheel"]
        Python --> CoreDeps["ninja, numpy, gekko, pandas"]
        Python --> PyTorch["PyTorch with ROCm support"]
    end
    
    BuildProcess["setup.py build process"] --> Wheel["AutoGPTQ wheel package"]
    
    RocSparse --> BuildProcess
    RocThrust --> BuildProcess
    RocBLAS --> BuildProcess
    HipBLAS --> BuildProcess
    HipSparse --> BuildProcess
    BuildTools --> BuildProcess
    CoreDeps --> BuildProcess
    PyTorch --> BuildProcess
```

Sources: [.github/workflows/build_wheels_rocm.yml:105-118]()

### ROCm Libraries

The following ROCm development libraries are necessary for the build process:

| Library | Purpose |
|---------|---------|
| rocsparse-dev | Sparse linear algebra operations |
| rocthrust-dev | Parallel algorithms library |
| rocblas-dev | Basic Linear Algebra Subprograms |
| hipblas-dev | HIP BLAS library |
| hipsparse-dev | HIP sparse matrix library |

Sources: [.github/workflows/build_wheels_rocm.yml:108]()

### Python Packages

These Python packages are required:

- build
- setuptools
- wheel
- ninja
- numpy
- gekko
- pandas
- torch (with ROCm support)

Sources: [.github/workflows/build_wheels_rocm.yml:110-114]()

## Automated Build Workflow

AutoGPTQ provides a GitHub Actions workflow for automatically building wheels with ROCm support:

```mermaid
flowchart TD
    Trigger["Manual workflow_dispatch trigger"] --> Runner["GitHub Actions Runner (Ubuntu 20.04)"]
    Runner --> Cleanup["Free Disk Space"]
    Cleanup --> SetupPython["Setup Python Environment"]
    SetupPython --> SetupConda["Setup Miniconda"]
    SetupConda --> InstallROCm["Install ROCm 5.7.3"]
    InstallROCm --> InstallDeps["Install ROCm Dependencies"]
    InstallDeps --> InstallPyDeps["Install Python Dependencies"]
    InstallPyDeps --> InstallPyTorch["Install PyTorch with ROCm"]
    InstallPyTorch --> BuildWheel["Build Wheel (ROCM_VERSION=5.7.3)"]
    BuildWheel --> UploadArtifact["Upload Wheel Artifact"]
```

Sources: [.github/workflows/build_wheels_rocm.yml:5-131]()

### Workflow Configuration

The GitHub Actions workflow:
- Runs on Ubuntu 20.04
- Builds for Python versions 3.8, 3.9, 3.10, and 3.11
- Uses ROCm version 5.7.3 to match PyTorch 2.2.0
- Is triggered manually via `workflow_dispatch`

Sources: [.github/workflows/build_wheels_rocm.yml:3-13]()

### ROCm Installation Process

The workflow installs ROCm 5.7.3 using the following steps:

1. Determines the appropriate installer package based on ROCm version
2. Downloads the installer from AMD's repository
3. Installs the package with `dpkg`
4. Runs `amdgpu-install` to install ROCm components

```bash
curl -O https://repo.radeon.com/amdgpu-install/5.7.3/ubuntu/focal/amdgpu-install_5.7.50703-1_all.deb
sudo dpkg -i amdgpu-install_5.7.50703-1_all.deb
sudo DEBIAN_FRONTEND=noninteractive amdgpu-install --usecase=rocm --no-dkms --no-32 -y
```

Sources: [.github/workflows/build_wheels_rocm.yml:90-103]()

### Build Process

The build process uses `setup.py` with the ROCm version specified as an environment variable:

```bash
ROCM_VERSION=5.7.3 python setup.py sdist bdist_wheel
```

This command generates both source distribution (.tar.gz) and wheel (.whl) packages.

Sources: [.github/workflows/build_wheels_rocm.yml:120-126]()

## Manual Build Instructions

To manually build AutoGPTQ with ROCm support, follow these steps:

1. **Install ROCm platform**:
   ```bash
   # Download AMD installer for ROCm 5.7.3
   curl -O https://repo.radeon.com/amdgpu-install/5.7.3/ubuntu/focal/amdgpu-install_5.7.50703-1_all.deb
   
   # Install the package
   sudo dpkg -i amdgpu-install_5.7.50703-1_all.deb
   
   # Install ROCm components
   sudo DEBIAN_FRONTEND=noninteractive amdgpu-install --usecase=rocm --no-dkms --no-32 -y
   ```

2. **Install ROCm development libraries**:
   ```bash
   sudo apt-get update
   sudo apt-get install -y --no-install-recommends rocsparse-dev rocthrust-dev rocblas-dev hipblas-dev hipsparse-dev
   ```

3. **Install Python dependencies**:
   ```bash
   python -m pip install --upgrade build setuptools wheel ninja numpy gekko pandas
   python -m pip install torch --index-url https://download.pytorch.org/whl/rocm5.7
   ```

4. **Build the package**:
   ```bash
   ROCM_VERSION=5.7.3 python setup.py sdist bdist_wheel
   ```

The built wheel will be available in the `dist` directory.

Sources: [.github/workflows/build_wheels_rocm.yml:90-126]()

## Integration with AutoGPTQ Architecture

The ROCm build enables AutoGPTQ to utilize AMD GPUs as an alternative to NVIDIA GPUs with CUDA. Here's how ROCm integrates with the overall AutoGPTQ architecture:

```mermaid
graph TD
    subgraph "AutoGPTQ_Components"
        BaseClass["BaseGPTQForCausalLM"] --> QuantProcess["Quantization Process"]
        BaseClass --> InferEngine["Inference Engine"]
    end
    
    subgraph "Quantized_Linear_Backends"
        QLSelect["QuantLinear Backend Selection"] --> CUDA_Impl["CUDA Implementation"]
        QLSelect --> ROCm_Impl["ROCm Implementation"]
        QLSelect --> Other_Backends["Other Backends (Triton, Exllama, etc.)"]
    end
    
    AMD_GPU["AMD GPU Hardware"] --> ROCm_Impl
    NVIDIA_GPU["NVIDIA GPU Hardware"] --> CUDA_Impl
    
    ROCm_Impl --> AMD_Forward["Matrix Multiplication on AMD GPU"]
    CUDA_Impl --> NVIDIA_Forward["Matrix Multiplication on NVIDIA GPU"]
    
    AMD_Forward --> InferEngine
    NVIDIA_Forward --> InferEngine
```

Sources: [.github/workflows/build_wheels_rocm.yml]()

## Troubleshooting

### PyTorch Compatibility

The ROCm build for AutoGPTQ is specifically designed to work with PyTorch 2.2.0, which supports ROCm 5.7.3. Using a different PyTorch version may cause compatibility issues.

Sources: [.github/workflows/build_wheels_rocm.yml:112-117]()

### ROCm Installation Issues

If you encounter issues with ROCm installation:
- Verify your AMD GPU is compatible with ROCm 5.7.3
- Ensure you have sufficient disk space
- Check that all required development libraries are installed

Sources: [.github/workflows/build_wheels_rocm.yml:25-66]()

### Build Failures

Common causes of build failures include:
- Missing ROCm development libraries
- Incompatible PyTorch installation
- Insufficient system resources
- Python version incompatibility

Sources: [.github/workflows/build_wheels_rocm.yml:120-126]()

## Verifying the ROCm Build

To verify that your AutoGPTQ build works with ROCm:

1. Install the built wheel:
   ```bash
   pip install /path/to/dist/autogptq-*-linux_x86_64.whl
   ```

2. Run a simple script to confirm AMD GPU detection:
   ```python
   import torch
   print("ROCm available:", torch.version.hip is not None)
   print("Current device:", torch.cuda.get_device_name())
   
   from autogptq import AutoGPTQForCausalLM
   # If no error is raised, the ROCm build is working
   ```

Sources: [.github/workflows/build_wheels_rocm.yml]()

---

# Page: Usage Guide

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

# Page: Basic Quantization

# Basic Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/INSTALLATION.md](docs/INSTALLATION.md)
- [docs/NEWS_OR_UPDATE.md](docs/NEWS_OR_UPDATE.md)
- [examples/evaluation/run_language_modeling_task.py](examples/evaluation/run_language_modeling_task.py)
- [examples/evaluation/run_sequence_classification_task.py](examples/evaluation/run_sequence_classification_task.py)
- [examples/evaluation/run_text_summarization_task.py](examples/evaluation/run_text_summarization_task.py)
- [examples/quantization/quant_with_alpaca.py](examples/quantization/quant_with_alpaca.py)

</details>



This document provides a technical guide to quantizing large language models using AutoGPTQ. Model quantization reduces the precision of weights (typically from FP16/FP32 to INT4 or INT8) using the GPTQ algorithm, significantly decreasing model size and accelerating inference while maintaining output quality.

For information about using quantized models for inference, see [Inference and Generation](#6.2). For evaluating quantized models, see [Evaluation Tasks](#6.3).

## Quantization Workflow

```mermaid
flowchart TD
    A["Pretrained Model (FP16/FP32)"] --> B["AutoGPTQForCausalLM.from_pretrained()"]
    B --> C["Configure with BaseQuantizeConfig"]
    C --> D["Prepare calibration examples"]
    D --> E["model.quantize(examples)"]
    E --> F["Apply GPTQ Algorithm to Linear Layers"]
    F --> G["Pack Quantized Weights"]
    G --> H["Quantized Model"]
    H --> I1["model.save_quantized()"]
    H --> I2["model.push_to_hub()"]
    I1 --> J["Load with from_quantized()"]
    I2 --> J
```

The diagram shows the complete quantization workflow from loading a pretrained model to saving and loading the quantized version. Quantization primarily targets the linear layers in the model, as these contain the majority of parameters.

Sources: [README.md:105-161](), [examples/quantization/quant_with_alpaca.py:143-181]()

## Core Quantization Components

```mermaid
classDiagram
    class BaseQuantizeConfig {
        +bits: int
        +group_size: int
        +desc_act: bool
        +quant_method: str
    }
    
    class AutoGPTQForCausalLM {
        +from_pretrained()
        +from_quantized()
        +quantize()
        +save_quantized()
        +push_to_hub()
    }
    
    class BaseGPTQForCausalLM {
        +quantize()
        +save_quantized()
        +from_quantized()
    }
    
    class QuantLinear {
        +pack()
        +forward()
    }
    
    AutoGPTQForCausalLM --> BaseGPTQForCausalLM: selects model implementation
    AutoGPTQForCausalLM --> BaseQuantizeConfig: uses
    BaseGPTQForCausalLM --> BaseQuantizeConfig: applies config
    BaseGPTQForCausalLM --> QuantLinear: replaces linear layers with
```

The diagram shows the relationship between the key classes involved in the quantization process. `AutoGPTQForCausalLM` serves as the user-facing entry point, while `BaseGPTQForCausalLM` implements the actual quantization logic.

Sources: [README.md:85-104](), [README.md:177-204]()

## Basic Quantization Steps

Let's walk through the essential steps for quantizing a model:

### 1. Configure and Load Model for Quantization

```python
from transformers import AutoTokenizer
from auto_gptq import AutoGPTQForCausalLM, BaseQuantizeConfig

# Load tokenizer
pretrained_model_dir = "facebook/opt-125m"
tokenizer = AutoTokenizer.from_pretrained(pretrained_model_dir, use_fast=True)

# Create quantization configuration
quantize_config = BaseQuantizeConfig(
    bits=4,            # Quantize to 4-bit precision
    group_size=128,    # Group size for quantization (128 is recommended)
    desc_act=False     # Set to False for faster inference
)

# Load model with quantization configuration
model = AutoGPTQForCausalLM.from_pretrained(pretrained_model_dir, quantize_config)
```

The `AutoGPTQForCausalLM.from_pretrained` method loads the model and prepares it for quantization based on the provided configuration. By default, models are loaded to CPU memory.

Sources: [README.md:108-134](), [examples/quantization/quant_with_alpaca.py:138-148]()

### 2. Prepare Calibration Data

```python
# Simple example with one calibration sample
examples = [
    tokenizer(
        "auto-gptq is an easy-to-use model quantization library with user-friendly apis, based on GPTQ algorithm."
    )
]

# Format required for quantization
examples_for_quant = [
    {"input_ids": example["input_ids"], "attention_mask": example["attention_mask"]} 
    for example in examples
]
```

Calibration data must be provided as a list of dictionaries with `input_ids` and `attention_mask` keys. More diverse and representative calibration data typically leads to better quantization results.

Sources: [README.md:121-125](), [examples/quantization/quant_with_alpaca.py:150-152]()

### 3. Perform Quantization

```python
# Execute the quantization process
model.quantize(examples_for_quant)
```

The `quantize` method applies the GPTQ algorithm to the model weights using the provided calibration data. This is the core step that reduces the precision of the weights according to the specified configuration.

Sources: [README.md:137](), [examples/quantization/quant_with_alpaca.py:156-161]()

### 4. Save the Quantized Model

```python
# Save the quantized model
quantized_model_dir = "opt-125m-4bit"
model.save_quantized(quantized_model_dir, use_safetensors=True)

# Optionally push to Hugging Face Hub
# repo_id = f"username/model-4bit-128g"
# model.push_to_hub(repo_id, save_dir=quantized_model_dir, use_safetensors=True)
```

The quantized model can be saved to disk using `save_quantized` or shared on Hugging Face Hub using `push_to_hub`. Using `safetensors` format is recommended for security and compatibility.

Sources: [README.md:139-157](), [examples/quantization/quant_with_alpaca.py:168-170]()

### 5. Load the Quantized Model for Inference

```python
# Load the quantized model
model = AutoGPTQForCausalLM.from_quantized(
    quantized_model_dir,
    device="cuda:0"
)

# Run inference
input_ids = tokenizer("auto_gptq is", return_tensors="pt").to(model.device)
output = model.generate(**input_ids)
print(tokenizer.decode(output[0]))
```

The saved quantized model can be loaded for inference using `from_quantized`. The model is loaded directly to the specified device, typically a GPU for optimal performance.

Sources: [README.md:160-166](), [examples/quantization/quant_with_alpaca.py:173-181]()

## Quantization Configuration Parameters

The `BaseQuantizeConfig` class accepts parameters that control the quantization process:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| bits | int | 4 | Number of bits for weight quantization (2, 3, 4, or 8) |
| group_size | int | 128 | Size of groups for quantization (-1 for per-column quantization) |
| desc_act | bool | False | Whether to use desc_act algorithm (better quality, slower inference) |
| quant_method | str | "gptq" | Quantization method to use |

Lower `bits` values result in smaller models but potentially lower quality. The `group_size` parameter controls granularity of quantization, with 128 being a good balance between model size and quality.

Sources: [README.md:127-131](), [examples/quantization/quant_with_alpaca.py:79-86]()

## Advanced Quantization Features

### Batch Processing During Quantization

For larger models or datasets, you can process calibration data in batches:

```python
model.quantize(
    examples_for_quant,
    batch_size=8,                         # Process examples in batches
    use_triton=True,                      # Use Triton for faster computation
    autotune_warmup_after_quantized=True  # Auto-tune for better performance
)
```

Batch processing can significantly speed up the quantization process for larger models and datasets.

Sources: [examples/quantization/quant_with_alpaca.py:156-161]()

### Working with Larger Datasets

```mermaid
flowchart TD
    A["JSON Dataset"] --> B["load_data() Function"]
    B --> C["Sample n_samples Examples"]
    C --> D["Tokenize Each Example"]
    D --> E["Format for Quantization"]
    E --> F["examples_for_quant"]
    F --> G["model.quantize()"]
```

For better quantization results, use a larger and more diverse dataset:

```python
# Load and process data for quantization
examples = load_data("dataset/alpaca_data_cleaned.json", tokenizer, 128)
examples_for_quant = [
    {"input_ids": example["input_ids"], "attention_mask": example["attention_mask"]}
    for example in examples
]
```

The `load_data` function processes a dataset file and tokenizes the text for quantization. The example in `quant_with_alpaca.py` demonstrates loading instruction data from the Alpaca dataset.

Sources: [examples/quantization/quant_with_alpaca.py:13-72](), [examples/quantization/quant_with_alpaca.py:150-152]()

### Memory Management During Quantization

For large models, you can specify memory constraints:

```python
# Set maximum GPU and CPU memory usage
max_memory = {0: "20GIB", "cpu": "30GIB"}  # 20GB for GPU 0, 30GB for CPU

model = AutoGPTQForCausalLM.from_pretrained(
    pretrained_model_dir,
    quantize_config=BaseQuantizeConfig(bits=4, group_size=128),
    max_memory=max_memory
)
```

This helps manage memory when working with large models that don't fit entirely in GPU memory by distributing model layers across available devices.

Sources: [examples/quantization/quant_with_alpaca.py:129-136]()

## Backend Selection for Quantized Models

When loading quantized models, you can specify which computational backend to use:

```python
model = AutoGPTQForCausalLM.from_quantized(
    quantized_model_dir,
    device="cuda:0",
    use_triton=False,          # Use Triton backend
    use_marlin=True,           # Use Marlin backend for int4*fp16 computation
    inject_fused_attention=True,  # Use fused attention for better performance
    inject_fused_mlp=True      # Use fused MLP for better performance
)
```

Different backends offer different performance characteristics:

- ExllamaV2: Default backend, good performance for general use
- Marlin: Optimized int4*fp16 kernel for Ampere GPUs (compute capability 8.0 or 8.6)
- Triton: Platform-independent backend, works on Linux

Sources: [README.md:332-336](), [examples/quantization/quant_with_alpaca.py:173-181]()

## Performance and Quality Considerations

When quantizing models, there's a trade-off between model size, inference speed, and quality:

| Configuration | Model Size | Inference Speed | Output Quality |
|--------------|------------|----------------|----------------|
| 4-bit, group_size=128, desc_act=False | Smaller | Faster | Good |
| 4-bit, group_size=128, desc_act=True | Smaller | Slower | Better |
| 4-bit, group_size=-1 | Smallest | Fastest | Lower |
| 8-bit, group_size=128 | Larger | Slower | Best |

For optimal results, you should:
1. Use a representative dataset for calibration
2. Choose the appropriate quantization parameters for your use case
3. Evaluate the quantized model on your specific tasks

Sources: [README.md:25-43]()

## Example Model Quantization Times

Quantization time depends on model size, calibration dataset size, and hardware:

```python
start = time.time()
model.quantize(examples_for_quant, batch_size=args.quant_batch_size)
end = time.time()
print(f"quantization took: {end - start: .4f}s")
```

Adding timing code allows you to measure the quantization process duration, which is particularly useful when experimenting with different configurations.

Sources: [examples/quantization/quant_with_alpaca.py:155-163]()

With the basic quantization flow covered in this document, you can efficiently compress large language models for faster inference while maintaining output quality. For more advanced usage patterns, refer to the example scripts in the repository.

---

# Page: Inference and Generation

# Inference and Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/utils/exllama_utils.py](auto_gptq/utils/exllama_utils.py)
- [auto_gptq/utils/perplexity_utils.py](auto_gptq/utils/perplexity_utils.py)
- [examples/benchmark/generation_speed.py](examples/benchmark/generation_speed.py)
- [examples/benchmark/perplexity.py](examples/benchmark/perplexity.py)
- [tests/bench_autoawq_autogptq.py](tests/bench_autoawq_autogptq.py)
- [tests/test_awq_compatibility_generation.py](tests/test_awq_compatibility_generation.py)
- [tests/test_q4.py](tests/test_q4.py)

</details>



This page documents how to perform inference and text generation with quantized models in AutoGPTQ. It covers loading quantized models, configuring generation parameters, and optimizing inference performance with different backends. For information about the quantization process itself, see [Quantization Process](#2.2).

## 1. Overview of Inference with Quantized Models

Inference with quantized models follows a straightforward workflow: load a pre-quantized model, prepare input data, and generate text. The key advantage of quantized models is their reduced memory footprint and faster inference speed, which allows running large language models on consumer hardware with minimal quality degradation.

```mermaid
flowchart TD
    A["Load Quantized Model"] --> B["Tokenize Input Text"]
    B --> C["Run Forward Pass / Generation"]
    C --> D["Decode Output Tokens"]
    D --> E["Post-process Output"]
    
    subgraph "AutoGPTQForCausalLM.from_quantized"
        A1["Select Appropriate\nModel Implementation"] --> A2["Load Quantized Weights"]
        A2 --> A3["Initialize QuantLinear Layers\nwith Selected Backend"]
    end
    
    A --> A1
```

Sources: [examples/benchmark/generation_speed.py:163-184](). [tests/test_q4.py:1132-1142]()

## 2. Loading Quantized Models for Inference

To load a quantized model for inference, use the `AutoGPTQForCausalLM.from_quantized()` method. This method handles the complexity of loading quantized weights and initializing the appropriate model architecture.

```python
from auto_gptq import AutoGPTQForCausalLM
from transformers import AutoTokenizer

model = AutoGPTQForCausalLM.from_quantized(
    "path_to_quantized_model",
    device="cuda:0",             # Target device for inference
    use_triton=False,            # Whether to use Triton backend
    inject_fused_attention=True, # Use fused attention for speed
    inject_fused_mlp=True,       # Use fused MLP for speed
    disable_exllama=False,       # Whether to disable Exllama kernel
    disable_exllamav2=False,     # Whether to disable Exllama v2 kernel
    use_cuda_fp16=True,          # Whether to use FP16 precision
)

tokenizer = AutoTokenizer.from_pretrained("path_to_quantized_model")
```

The `from_quantized` method accepts various parameters to configure the model loading and inference behavior:

| Parameter | Description |
|-----------|-------------|
| `model_name_or_path` | Path or name of the quantized model |
| `device` | Target device for inference (e.g., "cuda:0", "cpu") |
| `use_triton` | Whether to use the Triton backend for inference |
| `inject_fused_attention` | Whether to use fused attention for faster inference |
| `inject_fused_mlp` | Whether to use fused MLP for faster inference |
| `disable_exllama` | Whether to disable the Exllama kernel |
| `disable_exllamav2` | Whether to disable the Exllama v2 kernel |
| `torch_dtype` | Data type for computations (e.g., torch.float16) |
| `model_basename` | Base filename of the quantized model |

Sources: [examples/benchmark/generation_speed.py:163-184](). [examples/benchmark/perplexity.py:86-97]()

## 3. Backend Selection for QuantLinear Layers

AutoGPTQ supports multiple backends for the quantized linear layers, each with different performance characteristics. The selection of the backend is determined at model loading time based on the provided parameters.

```mermaid
flowchart TD
    A["dynamically_import_QuantLinear()"] --> B{"use_triton?"}
    B -->|Yes| C["Triton Backend"]
    B -->|No| D{"disable_exllama and\ndisable_exllamav2?"}
    D -->|Both True| E{"bits == 4 and\nuse_marlin?"}
    D -->|exllama enabled| F{"desc_act?"}
    D -->|exllamav2 enabled| G["Exllama v2 Backend"]
    E -->|Yes| H["Marlin Backend"]
    E -->|No| I["CUDA Old Backend"]
    F -->|Yes| J["Exllama Backend"]
    F -->|No| K["CUDA Old Backend"]
    
    subgraph "Selected QuantLinear Implementation"
        C
        G
        H
        I
        J
        K
    end
```

Each backend has its own strengths:

1. **CUDA Old Backend**: Default implementation using CUDA for general compatibility
2. **Triton Backend**: Uses Triton compiler for potentially better performance on supported hardware
3. **Exllama Backend**: Optimized for 4-bit quantized models, especially with act-order
4. **Exllama v2 Backend**: Improved version of Exllama with better performance
5. **Marlin Backend**: Specialized for FP16×INT4 matrix multiplication
6. **QiGen Backend**: Custom backend for certain hardware configurations
7. **HPU Backend**: Specialized for Habana Gaudi processors

Sources: [tests/test_q4.py:1068-1075](). [auto_gptq/utils/exllama_utils.py:24-32]()

## 4. Generating Text with Quantized Models

Once the model is loaded, you can generate text using the `generate()` method. This method accepts the same parameters as the Hugging Face Transformers' generation API.

```python
# Tokenize input prompt
inputs = tokenizer("Hello, I am a language model", return_tensors="pt").to("cuda")

# Generate text
outputs = model.generate(
    inputs.input_ids,
    max_new_tokens=100,     # Maximum number of tokens to generate
    do_sample=True,         # Use sampling instead of greedy decoding
    temperature=0.7,        # Controls randomness (lower = more deterministic)
    top_p=0.95,             # Nucleus sampling parameter
    top_k=50,               # Top-k sampling parameter
    num_beams=1,            # Number of beams for beam search
    num_return_sequences=1  # Number of sequences to return
)

# Decode the generated text
generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(generated_text)
```

The generation process follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer
    participant Model as "AutoGPTQForCausalLM"
    participant QuantLinear as "QuantLinear Layers"
    participant Decoder
    
    User->>Tokenizer: Input text
    Tokenizer->>Model: Tokenized input
    
    loop For each new token
        Model->>QuantLinear: Forward pass through model
        QuantLinear->>Model: Logits for next token
        Model->>Model: Sample/select next token
        Model->>Model: Append to generated sequence
    end
    
    Model->>Tokenizer: Generated token IDs
    Tokenizer->>Decoder: Convert tokens to text
    Decoder->>User: Generated text
```

Sources: [tests/test_q4.py:1186-1218](). [examples/benchmark/generation_speed.py:197-203]()

## 5. Managing Memory and Input Length

When using the Exllama backend with act-order, you may encounter limitations on input length due to the fixed buffer size. AutoGPTQ provides a utility function to extend the buffer without reloading the entire model.

```python
from auto_gptq import exllama_set_max_input_length

# Extend the buffer size to accommodate longer inputs
model = exllama_set_max_input_length(model, max_input_length=4096)
```

This function reallocates the buffers used by the Exllama kernel to accommodate longer sequences. It's particularly useful when processing long inputs or generating a large number of tokens.

```mermaid
flowchart LR
    A["Input Sequence\n(exceeds buffer)"] --> B["Error:\ntemp_state buffer is too small"]
    B --> C["exllama_set_max_input_length()"]
    C --> D["Reallocate Buffers"]
    D --> E["Continue Inference\nwith Longer Sequence"]
    
    subgraph "Buffer Management"
        D1["Calculate Buffer Requirements"] --> D2["Clean Up Old Buffers"]
        D2 --> D3["Allocate New Buffers"]
        D3 --> D4["Initialize Buffers with prepare_buffers()"]
    end
    
    D --> D1
```

Sources: [auto_gptq/utils/exllama_utils.py:8-79](). [tests/test_q4.py:1124-1163]()

## 6. Benchmarking and Evaluation

AutoGPTQ provides utilities for evaluating the performance and quality of quantized models.

### 6.1 Generation Speed Benchmarking

The generation speed benchmarking utility measures the number of tokens generated per second, providing insights into the model's inference performance.

```python
from auto_gptq.utils import benchmark_generation_speed

# Benchmark generation speed
benchmark_generation_speed(
    model, 
    tokenizer, 
    examples,  # List of input prompts
    generation_config  # Configuration for generation
)
```

The benchmark reports the total time taken and tokens generated per second.

Sources: [examples/benchmark/generation_speed.py:189-225]()

### 6.2 Perplexity Calculation

Perplexity is a metric to evaluate language model quality. Lower perplexity indicates better model performance.

```python
from auto_gptq.utils import Perplexity

# Calculate perplexity
ppl = Perplexity(
    model,
    tokenizer,
    dataset_path="wikitext",
    dataset_name="wikitext-2-raw-v1",
    split="test"
)
perplexity_scores = ppl.calculate_perplexity(n_ctx=512, n_batch=512)
```

The calculation divides the dataset into context windows and computes the average negative log-likelihood of predicting the next token.

```mermaid
flowchart TD
    A["Load Dataset"] --> B["Tokenize Text"]
    B --> C["Split into Context Windows"]
    C --> D["Process Each Window"]
    D --> E["Calculate Negative Log Likelihood"]
    E --> F["Compute Perplexity Score"]
    
    subgraph "Processing Context Window"
        D1["Process Batch of Tokens"] --> D2["Run Model Forward Pass"]
        D2 --> D3["Calculate Probability of Next Token"]
        D3 --> D4["Update Negative Log Likelihood"]
    end
    
    D --> D1
```

Sources: [auto_gptq/utils/perplexity_utils.py:9-223](). [examples/benchmark/perplexity.py:110-118]()

## 7. Advanced Configuration and Troubleshooting

### 7.1 Multi-GPU Inference

For large models that don't fit on a single GPU, you can specify memory limits for each device:

```python
max_memory = {
    0: "24GiB",  # GPU 0 uses 24 GiB
    1: "24GiB",  # GPU 1 uses 24 GiB
    "cpu": "30GiB"  # CPU uses 30 GiB
}

model = AutoGPTQForCausalLM.from_quantized(
    model_name_or_path,
    device_map="auto",
    max_memory=max_memory
)
```

This configuration allows the model to be automatically distributed across multiple devices based on available memory.

Sources: [examples/benchmark/generation_speed.py:250-257](). [examples/benchmark/perplexity.py:69-76]()

### 7.2 Common Issues and Solutions

1. **Buffer Size Errors with Exllama**:
   If you encounter "temp_state buffer is too small" errors, use `exllama_set_max_input_length()` to increase the buffer size.

2. **Backend Selection Conflicts**:
   Ensure you're not enabling incompatible backends (e.g., using both Triton and Exllama).

3. **Memory Allocation Failures**:
   Specify reasonable memory limits for each device or reduce batch size and context length.

4. **Slow Inference with Long Sequences**:
   Consider using optimized backends like Exllama v2 or Marlin, which handle long sequences more efficiently.

Sources: [tests/test_q4.py:1151-1163](). [auto_gptq/utils/exllama_utils.py:30-32]()

## 8. Comparing Backend Performance

Different backends offer varying performance characteristics depending on the sequence length, batch size, and hardware configuration. Here's a comparison of relative performance for 4-bit quantized models:

| Backend | Short Sequences (<32 tokens) | Medium Sequences (32-512 tokens) | Long Sequences (>512 tokens) | Special Features |
|---------|------------------------------|----------------------------------|-------------------------------|-----------------|
| CUDA Old | Good | Moderate | Slow | High compatibility |
| Triton | Moderate | Good | Good | Requires compatible hardware |
| Exllama | Moderate | Very Good | Good | Excellent with act-order |
| Exllama v2 | Good | Excellent | Excellent | Best overall performance |
| Marlin | Good | Very Good | Very Good | Specialized for FP16×INT4 |

To select the most appropriate backend for your use case, consider running benchmarks on your specific hardware and task requirements.

Sources: [tests/bench_autoawq_autogptq.py:46-171](). [tests/test_awq_compatibility_generation.py:25-253]()

The inference and generation capabilities in AutoGPTQ provide a flexible and efficient way to deploy large language models in production environments with reduced memory footprint and competitive performance.

---

# Page: Evaluation Tasks

# Evaluation Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/eval_tasks/_base.py](auto_gptq/eval_tasks/_base.py)
- [auto_gptq/eval_tasks/language_modeling_task.py](auto_gptq/eval_tasks/language_modeling_task.py)

</details>



This document describes the evaluation framework within AutoGPTQ that allows users to assess the performance of quantized language models on various tasks. The framework provides standardized testing methods to measure model quality after quantization. For information about running inference with quantized models, see [Inference and Generation](#6.2).

## Overview of the Evaluation Framework

AutoGPTQ includes a modular evaluation system based on a hierarchy of task-specific classes. This framework enables consistent performance assessment across different model types and quantization configurations.

```mermaid
classDiagram
    class BaseTask {
        +__init__(model, tokenizer, data_name_or_path, prompt_col_name, label_col_name, device)
        +run() Dict[str, float]
        #_predict() List[Any]
        #_parse_labels() List[Any]
        #_metric() Dict[str, float]
    }
    
    BaseTask <|-- LanguageModelingTask
    BaseTask <|-- SequenceClassificationTask
    BaseTask <|-- TextSummarizationTask
    
    class LanguageModelingTask {
        +run() Dict[str, float]
        #_predict() List[float]
        #_parse_labels() List[Any]
        #_metric() Dict[str, float]
    }
    
    class SequenceClassificationTask {
        #_predict() List[int]
        #_parse_labels() List[int]
        #_metric() Dict[str, float]
    }
    
    class TextSummarizationTask {
        #_predict() List[str]
        #_parse_labels() List[str]
        #_metric() Dict[str, float]
    }
```

Sources: [auto_gptq/eval_tasks/_base.py:11-65](), [auto_gptq/eval_tasks/language_modeling_task.py:9-45]()

## Core Components

### BaseTask Class

The `BaseTask` class serves as the foundation for all evaluation tasks in AutoGPTQ. It provides the basic structure and workflow for evaluating models on specific datasets.

```mermaid
flowchart TD
    A["BaseTask.__init__(model, tokenizer, dataset...)"] --> B["Load and prepare dataset"]
    B --> C["Setup tokenizer"]
    C --> D["Create dataloader"]
    
    E["BaseTask.run()"] --> F["Process batches"]
    F --> G["Convert inputs to device"]
    G --> H["Extract labels"]
    H --> I["Generate predictions"]
    I --> J["Calculate metrics"]
    J --> K["Return results dict"]
    
    subgraph "Abstract Methods (Must Implement)"
        L["_predict()"]
        M["_parse_labels()"]
        N["_metric()"]
    end
```

Sources: [auto_gptq/eval_tasks/_base.py:11-65]()

The `BaseTask` class requires three abstract methods to be implemented by subclasses:

1. `_predict`: Generates predictions from model outputs for a batch
2. `_parse_labels`: Processes ground truth labels from a batch
3. `_metric`: Calculates evaluation metrics from predictions and labels

The common evaluation workflow is orchestrated by the `run` method, which handles batch processing, device management, and metric computation.

## Available Evaluation Tasks

AutoGPTQ currently supports the following evaluation tasks:

### 1. Language Modeling Task

The `LanguageModelingTask` evaluates a model's ability to predict the next token in a sequence, measuring performance through perplexity.

```python
# Example usage
from auto_gptq.eval_tasks import LanguageModelingTask

# Initialize task
lm_task = LanguageModelingTask(
    model=quantized_model,
    tokenizer=tokenizer,
    data_name_or_path="wikitext2", 
    prompt_col_name="text",
    label_col_name="text",
    device="cuda"
)

# Run evaluation
results = lm_task.run()
print(f"Perplexity: {results['ppl']}")
```

The key features of `LanguageModelingTask` include:
- Merges prompt and label text for causal language modeling evaluation
- Calculates loss over the entire sequence
- Reports perplexity (lower is better) as the primary metric

Sources: [auto_gptq/eval_tasks/language_modeling_task.py:9-45]()

### 2. Sequence Classification Task

This task evaluates a model's ability to classify text sequences into predefined categories, reporting metrics such as accuracy, F1 score, and confusion matrices.

### 3. Text Summarization Task

This task evaluates a model's ability to generate concise summaries of longer texts, using metrics like ROUGE scores to measure the quality of generated summaries.

## Evaluation Workflow

The diagram below illustrates the typical workflow for evaluating a quantized model:

```mermaid
flowchart LR
    A["Quantized Model"] --> B["Select Evaluation Task"]
    B --> C["Prepare Dataset"]
    C --> D["Initialize Task"]
    D --> E["Run Evaluation"]
    E --> F["Analyze Results"]
    
    subgraph "Task Types"
        G["LanguageModelingTask"]
        H["SequenceClassificationTask"]
        I["TextSummarizationTask"]
    end
    
    B --> G
    B --> H
    B --> I
    
    subgraph "Metrics"
        J["Perplexity"]
        K["Accuracy/F1"]
        L["ROUGE Scores"]
    end
    
    G --> J
    H --> K
    I --> L
```

Sources: [auto_gptq/eval_tasks/_base.py:54-65](), [auto_gptq/eval_tasks/language_modeling_task.py:31-44]()

## Implementation Details

### Data Loading and Processing

Evaluation tasks use the `get_dataloader` utility to load and prepare datasets. This function handles various dataset formats and preprocessing steps:

```mermaid
flowchart TD
    A["get_dataloader(data_name_or_path, ...)"] --> B{"Is local file?"}
    B -->|"Yes"| C["Load from local path"]
    B -->|"No"| D["Load from Hugging Face Datasets"]
    C --> E["Extract features"]
    D --> E
    E --> F["Apply tokenizer"]
    F --> G["Create DataLoader"]
```

Sources: [auto_gptq/eval_tasks/_base.py:28-34]()

### Metric Calculation

Each task type implements its own `_metric` method to calculate task-specific performance metrics:

| Task Type | Primary Metric | Implementation |
|-----------|----------------|----------------|
| Language Modeling | Perplexity | `math.exp(sum(losses) / len(losses))` |
| Sequence Classification | Accuracy | Number of correct predictions / total predictions |
| Text Summarization | ROUGE Scores | Overlap between generated and reference summaries |

Sources: [auto_gptq/eval_tasks/language_modeling_task.py:40-41]()

## Running Evaluations

To evaluate a quantized model, follow these steps:

1. Import the appropriate task class from `auto_gptq.eval_tasks`
2. Initialize the task with your model, tokenizer, and dataset
3. Call the `run()` method to perform evaluation
4. Analyze the returned metrics dictionary

```python
# Example: Evaluating perplexity on a language modeling task
from auto_gptq import AutoGPTQForCausalLM
from auto_gptq.eval_tasks import LanguageModelingTask
from transformers import AutoTokenizer

# Load model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("gpt2")
model = AutoGPTQForCausalLM.from_quantized("path/to/quantized/model", device="cuda")

# Create and run evaluation task
task = LanguageModelingTask(
    model=model,
    tokenizer=tokenizer,
    data_name_or_path="wikitext",
    prompt_col_name="text",
    label_col_name="text"
)

results = task.run()
print(f"Model perplexity: {results['ppl']}")
```

Sources: [auto_gptq/eval_tasks/_base.py:54-65](), [auto_gptq/eval_tasks/language_modeling_task.py:43-44]()

## Creating Custom Evaluation Tasks

To implement a custom evaluation task:

1. Subclass `BaseTask` from `auto_gptq.eval_tasks._base`
2. Implement the three required abstract methods:
   - `_predict`: Generate predictions from a batch
   - `_parse_labels`: Process ground truth labels
   - `_metric`: Calculate evaluation metrics
3. Optionally override the `run` method if needed

```python
# Example skeleton for a custom evaluation task
from auto_gptq.eval_tasks import BaseTask

class CustomTask(BaseTask):
    def _predict(self, batch_data, **kwargs):
        # Implementation for generating predictions
        pass
        
    def _parse_labels(self, label_ids):
        # Implementation for processing labels
        pass
        
    def _metric(self, pred, label):
        # Implementation for calculating metrics
        return {"custom_metric": value}
```

Sources: [auto_gptq/eval_tasks/_base.py:42-52]()

## Best Practices for Evaluation

- **Compare before and after**: Always compare pre-quantization and post-quantization performance
- **Use multiple tasks**: Evaluate on several tasks to get a comprehensive view of model capabilities
- **Consistent settings**: Use the same evaluation settings across experiments for fair comparisons
- **Appropriate datasets**: Choose evaluation datasets that align with your target use case
- **Batch size considerations**: Adjust batch size based on your GPU memory constraints

By using AutoGPTQ's evaluation framework, you can systematically assess the impact of quantization on model performance and make informed decisions about quantization parameters and strategies.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/nn_modules/fused_gptj_attn.py](auto_gptq/nn_modules/fused_gptj_attn.py)
- [auto_gptq/nn_modules/fused_llama_attn.py](auto_gptq/nn_modules/fused_llama_attn.py)
- [auto_gptq/nn_modules/qlinear/qlinear_hpu.py](auto_gptq/nn_modules/qlinear/qlinear_hpu.py)
- [auto_gptq/nn_modules/qlinear/qlinear_qigen.py](auto_gptq/nn_modules/qlinear/qlinear_qigen.py)
- [auto_gptq/utils/peft_utils.py](auto_gptq/utils/peft_utils.py)
- [tests/test_hpu_linear.py](tests/test_hpu_linear.py)

</details>



This document describes advanced features of AutoGPTQ that extend functionality beyond basic quantization and inference. These features enable integrating quantized models with fine-tuning frameworks, optimizing attention operations, and utilizing specialized hardware backends. For basic quantization and inference, see [Usage Guide](#6).

## PEFT Integration

AutoGPTQ provides robust integration with Parameter-Efficient Fine-Tuning (PEFT) techniques, allowing you to fine-tune quantized models efficiently without full retraining.

```mermaid
flowchart LR
    subgraph "PEFT Integration Flow"
        QM["Quantized Model"] --> GPEFT["get_gptq_peft_model()"]
        PEFTC["PEFT Config<br>(LoRA/AdaLoRA)"] --> GPEFT
        GPEFT --> PEFTM["PEFT-enabled<br>Quantized Model"]
        PEFTM --> FT["Fine-Tuning"]
        PEFTM --> Inf["Inference"]
        
        subgraph "Config Types"
            GLC["GPTQLoraConfig"] -.-> PEFTC
            GAC["GPTQAdaLoraConfig"] -.-> PEFTC
        end
        
        subgraph "Model Types"
            GLM["GPTQLoraModel"] -.-> PEFTM
            GAM["GPTQAdaLoraModel"] -.-> PEFTM
        end
    end

    classDef main fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class QM,GPEFT,PEFTM,FT,Inf main
```

### LoRA and AdaLoRA Integration

PEFT techniques like LoRA (Low-Rank Adaptation) and AdaLoRA (Adaptive Low-Rank Adaptation) add trainable parameters to frozen quantized models, enabling efficient adaptation to new tasks with minimal memory overhead.

The PEFT integration in AutoGPTQ includes:

1. **Custom LoRA classes for quantized models:**
   - `GPTQLoraConfig` - Extended LoRA configuration for GPTQ models
   - `GPTQLoraModel` - Implementation of LoRA for GPTQ models
   - `GPTQLoraLinear` - Special LoRA layer for quantized linear layers

2. **Custom AdaLoRA classes for quantized models:**
   - `GPTQAdaLoraConfig` - Extended AdaLoRA configuration for GPTQ models
   - `GPTQAdaLoraModel` - Implementation of AdaLoRA for GPTQ models
   - `GPTQSVDLinear` - Special SVD-based layer for quantized linear layers

3. **Utility functions:**
   - `find_all_linear_names` - Automatically identifies linear layers in the model
   - `get_gptq_peft_model` - Main function to add PEFT adapters to quantized models

### Using PEFT with AutoGPTQ Models

```mermaid
sequenceDiagram
    participant User
    participant GPEFTM["get_gptq_peft_model()"]
    participant HijackPeft["hijack_peft_mappings()"]
    participant PEFT["PEFT Library"]
    participant QModel["Quantized Model"]
    
    User->>GPEFTM: Call with model and config
    GPEFTM->>HijackPeft: Register GPTQ PEFT classes
    activate HijackPeft
    GPEFTM->>PEFT: Create PEFT model
    PEFT->>QModel: Replace linear layers
    QModel-->>PEFT: Return adapted model
    PEFT-->>GPEFTM: Return PEFT model
    HijackPeft-->>GPEFTM: Restore original mappings
    deactivate HijackPeft
    GPEFTM-->>User: Return PEFT-enabled model
```

To use PEFT with a quantized model, you would:

1. Create a PEFT configuration (LoRA or AdaLoRA)
2. Use `get_gptq_peft_model()` to wrap your quantized model with PEFT adapters
3. Train the resulting model, which will only update the PEFT parameters

Example usage pattern:

```python
# Create LoRA config
lora_config = GPTQLoraConfig(
    r=8,
    lora_alpha=32,
    target_modules=["q_proj", "v_proj"],
    lora_dropout=0.05,
)

# Get PEFT model
peft_model = get_gptq_peft_model(
    model=quantized_model,
    peft_config=lora_config,
    train_mode=True
)

# Train the model
# Only the LoRA parameters will be updated
```

Note that PEFT integration with quantized models has some limitations:
- Merging adapters into the base model is not supported
- When using fused attention, adapter configuration requires special handling

Sources: [auto_gptq/utils/peft_utils.py:43-432]()

## Fused Attention Modules

Fused attention modules optimize transformer models by combining multiple projection operations (query, key, value) into a single operation, reducing memory access and improving efficiency.

```mermaid
flowchart TD
    subgraph "Standard Attention"
        direction LR
        H1["Hidden States"] --> Q1["Q Projection"]
        H1 --> K1["K Projection"]
        H1 --> V1["V Projection"]
        Q1 --> QKV1["QKV Attention<br>Computation"]
        K1 --> QKV1
        V1 --> QKV1
        QKV1 --> O1["Output Projection"]
        O1 --> Out1["Output"]
    end
    
    subgraph "Fused Attention"
        direction LR
        H2["Hidden States"] --> QKV2["Fused QKV<br>Projection"]
        QKV2 --> Split["Split Q,K,V"]
        Split --> Attn["Attention<br>Computation"]
        Attn --> O2["Output Projection"]
        O2 --> Out2["Output"]
    end
```

AutoGPTQ provides fused attention implementations for various model architectures:

### Llama Fused Attention

The `FusedLlamaAttentionForQuantizedModel` class optimizes Llama-style attention by:

1. Combining the Q, K, V projections into a single operation
2. Handling rotary position embeddings 
3. Supporting memory-efficient operations via PyTorch 2.0's `scaled_dot_product_attention`

```mermaid
flowchart TD
    subgraph "Llama Fused Attention Process"
        direction TB
        HS["Hidden States"] --> QKVP["Fused QKV Projection"]
        QKVP --> Split["Split into Q,K,V"]
        Split --> |"Query"| RoPE["Apply Rotary<br>Position Embeddings"]
        Split --> |"Key"| RoPE
        Split --> |"Value"| VA["Value States"]
        RoPE --> SDPA["Scaled Dot-Product<br>Attention"]
        VA --> SDPA
        SDPA --> OP["Output Projection"]
        OP --> Out["Output States"]
    end
```

The fused attention can be injected into a model using the `inject_to_model` static method:

```python
FusedLlamaAttentionForQuantizedModel.inject_to_model(
    model,
    use_triton=False,
    disable_exllama=True
)
```

Sources: [auto_gptq/nn_modules/fused_llama_attn.py:15-233]()

### GPT-J Fused Attention

The `FusedGPTJAttentionForQuantizedModel` class provides similar optimizations for GPT-J models:

1. Fused QKV projection
2. Custom attention pattern with causal masking
3. Support for rotary embeddings in GPT-J style

```mermaid
flowchart TD
    subgraph "GPT-J Fused Attention Process"
        direction TB
        HS["Hidden States"] --> QKVP["Fused QKV Projection"]
        QKVP --> Split["_split_heads()"]
        Split --> Rotary["Apply Rotary<br>Embeddings"]
        Rotary --> |"if PyTorch>=2.0"| SDPA["scaled_dot_product_attention()"]
        Rotary --> |"if PyTorch<2.0"| CAtn["Custom _attn() Implementation"]
        SDPA --> Merge["_merge_heads()"]
        CAtn --> Merge
        Merge --> OP["Output Projection"]
        OP --> RD["Residual Dropout"]
        RD --> Out["Output"]
    end
```

Sources: [auto_gptq/nn_modules/fused_gptj_attn.py:47-313]()

### Injecting Fused Attention

Both fused attention implementations use a consistent pattern for injection:

1. Find attention modules in the model
2. Extract and combine the Q, K, V projection weights and parameters
3. Create a fused quantized linear layer for QKV projection
4. Replace the original attention module with the fused version

Important considerations when using fused attention:
- Act-order quantization (`desc_act=True`) is generally incompatible with Exllama backend for fused attention
- Fused attention injection must be consistent between training and inference when using PEFT

Sources: [auto_gptq/nn_modules/fused_llama_attn.py:137-231](), [auto_gptq/nn_modules/fused_gptj_attn.py:228-311]()

## Specialized Backends

AutoGPTQ supports specialized computation backends beyond the standard CUDA implementation, allowing optimized performance on various hardware platforms.

### QiGen Backend

QiGen (Quantized Inference Generator) is a specialized backend for efficient quantized matrix multiplication operations. It focuses on optimizing memory usage and computation for inference.

```mermaid
flowchart TD
    subgraph "QiGen Backend Architecture"
        direction TB
        Input["Input Tensor"] --> Reduce["compute_reductions()"]
        Reduce --> |"Group Sums"| QMM["QiGen Forward Operation"]
        QW["Quantized Weights"] --> QMM
        S["Scales"] --> QMM
        Z["Zeros"] --> QMM
        QMM --> Result["Output Tensor"]
    end
```

Key features of the QiGen backend:

1. **Memory optimization** - Uses mathematical optimization (GEKKO solver) to find optimal blocking parameters:
   - `mem_model()` determines optimal memory parameters (`mb` and `tb`)
   - Supports 2-bit, 3-bit, and 4-bit quantization

2. **Specialized kernels** for different bit widths and group sizes:
   - `forward4()` and `forward_gs4()` for 4-bit computation
   - `forward2()` and `forward_gs2()` for 2-bit computation
   - `forward3()` and `forward_gs3()` for 3-bit computation

The QiGen backend is selected using the `dynamically_import_QuantLinear` utility with parameter `use_qigen=True`.

Sources: [auto_gptq/nn_modules/qlinear/qlinear_qigen.py:22-377]()

### HPU Backend

HPU (Habana Processor Unit) backend enables running quantized models on Habana Gaudi processors, optimized for AI workloads.

```mermaid
flowchart TD
    subgraph "HPU Backend Flow"
        direction TB
        Input["Input Tensor"] --> Reshape["Reshape Input"]
        QW["Packed Quantized<br>Weights"] --> Convert["convert_from_uint4()"]
        S["Scales"] --> Convert
        Z["Packed Zeros"] --> Convert
        Convert --> |"Unpacked Weights"| MM["Matrix Multiplication"]
        Reshape --> MM
        MM --> AddBias["Add Bias (if present)"]
        AddBias --> Result["Output Tensor"]
    end
```

Key components of the HPU backend:

1. **Data format handling:**
   - `pack_tensor()` for packing quantized weights
   - `unpack_weight_from_cuda_old_format()` and `unpack_zeros_from_cuda_old_format()` for format conversion
   
2. **HPU-specific operations:**
   - `convert_from_uint4()` - HPU operation that efficiently unpacks and dequantizes weights
   - Operations specifically optimized for Habana Gaudi hardware

3. **Initialization flow:**
   - `post_init()` and `_preprocessing()` for preparing quantized weights in the format required by HPU

The HPU backend currently supports 4-bit quantization and is selected when running on Habana hardware.

Sources: [auto_gptq/nn_modules/qlinear/qlinear_hpu.py:24-161]()

## Comprehensive Backend Selection

The AutoGPTQ system uses a dynamic backend selection mechanism that chooses the most appropriate implementation based on hardware availability, quantization parameters, and user preferences.

```mermaid
flowchart TD
    Start["Backend Selection"] --> HWCheck["Check Hardware"]
    HWCheck --> |"HPU Available"| HPUBackend["HPU Backend"]
    HWCheck --> |"CUDA Available"| ParamCheck["Check Parameters"]
    
    ParamCheck --> |"use_qigen=True"| QiGen["QiGen Backend"]
    ParamCheck --> |"use_triton=True"| Triton["Triton Backend"]
    ParamCheck --> |"!disable_exllamav2"| ExlV2["ExllamaV2 Backend"]
    ParamCheck --> |"!disable_exllama"| Exl["Exllama Backend"]
    ParamCheck --> |"use_marlin=True"| Marlin["Marlin Backend"]
    ParamCheck --> |"Default"| Cuda["CUDA Backend"]
    
    HPUBackend --> End["Selected Backend"]
    QiGen --> End
    Triton --> End
    ExlV2 --> End
    Exl --> End
    Marlin --> End
    Cuda --> End
```

Each backend provides the same interface through `QuantLinear` classes but with optimized implementations for specific hardware or scenarios. The selection process is handled by the `dynamically_import_QuantLinear()` utility function.

Sources: All files in the provided context, specifically the backend imports in [auto_gptq/utils/peft_utils.py:12-19]()

---

# Page: PEFT Integration

# PEFT Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/nn_modules/qlinear/qlinear_hpu.py](auto_gptq/nn_modules/qlinear/qlinear_hpu.py)
- [auto_gptq/nn_modules/qlinear/qlinear_qigen.py](auto_gptq/nn_modules/qlinear/qlinear_qigen.py)
- [auto_gptq/utils/peft_utils.py](auto_gptq/utils/peft_utils.py)
- [tests/test_hpu_linear.py](tests/test_hpu_linear.py)

</details>



This document explains how Parameter-Efficient Fine-Tuning (PEFT) is integrated within the AutoGPTQ framework. PEFT techniques allow for efficient adaptation of pretrained language models to specific downstream tasks with minimal parameter updates, which is particularly valuable for large quantized models.

## Overview

AutoGPTQ provides integration with HuggingFace's PEFT library, enabling fine-tuning of quantized models without requiring full-parameter updates. This is achieved through custom implementations of PEFT methods that are compatible with quantized linear layers.

```mermaid
flowchart TD
    subgraph "GPTQ Quantized Model"
        QM["BaseGPTQForCausalLM"]
        QL["Quantized Linear Layers"]
    end
    
    subgraph "PEFT Integration"
        GP["get_gptq_peft_model()"] --> |"creates"| PA["PEFT-Adapted Model"]
        QM --> GP
        
        subgraph "Supported PEFT Methods"
            LC["GPTQLoraConfig"]
            LM["GPTQLoraModel"]
            AC["GPTQAdaLoraConfig"]
            AM["GPTQAdaLoraModel"]
        end
        
        subgraph "Special Layer Implementations"
            LL["GPTQLoraLinear"]
            SL["GPTQSVDLinear"]
        end
    end
    
    LC --> PA
    LM --> PA
    AC --> PA
    AM --> PA
    LL --> LM
    SL --> AM
    QL --> |"wrapped by"| LL
    QL --> |"wrapped by"| SL
```

**Diagram: PEFT Integration in AutoGPTQ**

Sources: [auto_gptq/utils/peft_utils.py:43-432]()

## Supported PEFT Methods

AutoGPTQ currently supports the following PEFT methods:

1. **LoRA (Low-Rank Adaptation)**: Adds trainable low-rank matrices to existing weights
2. **AdaLoRA (Adaptive Low-Rank Adaptation)**: Dynamically allocates parameter budget across weight matrices

These methods are implemented via custom configuration and model classes that extend the base PEFT implementations.

```mermaid
classDiagram
    class LoraConfig {
        +r: int
        +lora_alpha: int
        +lora_dropout: float
        +target_modules: List[str]
        +from_pretrained()
        +save_pretrained()
    }
    
    class GPTQLoraConfig {
        +injected_fused_attention: bool
        +injected_fused_mlp: bool
    }
    
    class AdaLoraConfig {
        +r: int
        +lora_alpha: int
        +target_r: int
        +target_modules: List[str]
    }
    
    class GPTQAdaLoraConfig {
        +injected_fused_attention: bool
        +injected_fused_mlp: bool
    }
    
    class LoraModel {
        +_create_new_module()
        +merge_adapter()
        +unmerge_adapter()
    }
    
    class GPTQLoraModel {
        +_create_new_module()
        +merge_adapter() ✕
        +unmerge_adapter() ✕
        +merge_and_unload() ✕
    }
    
    class AdaLoraModel {
        +_create_new_module()
        +update_and_allocate()
    }
    
    class GPTQAdaLoraModel {
        +_create_new_module()
        +merge_adapter() ✕
        +unmerge_adapter() ✕
        +merge_and_unload() ✕
    }
    
    LoraConfig <|-- GPTQLoraConfig
    AdaLoraConfig <|-- GPTQAdaLoraConfig
    LoraModel <|-- GPTQLoraModel
    AdaLoraModel <|-- GPTQAdaLoraModel
```

**Diagram: PEFT Configuration and Model Class Hierarchy**

Sources: [auto_gptq/utils/peft_utils.py:43-46](), [auto_gptq/utils/peft_utils.py:127-186](), [auto_gptq/utils/peft_utils.py:187-190](), [auto_gptq/utils/peft_utils.py:262-311]()

## Architecture and Implementation Details

### Custom Linear Layers

AutoGPTQ implements special linear layer wrappers that adapt the various quantized linear implementations to work with PEFT methods:

1. **GPTQLoraLinear**: A wrapper around quantized linear layers that adds LoRA functionality
2. **GPTQSVDLinear**: A wrapper that implements SVD-based decomposition for AdaLoRA

These layers detect the underlying quantized linear implementation (CUDA, Exllama, Triton, etc.) and adapt the PEFT operations accordingly.

```mermaid
flowchart TD
    subgraph "Original Linear Layers"
        TL["torch.nn.Linear"]
        
        subgraph "Quantized Linear Variants"
            QLG["GeneralQuantLinear"]
            QLC["QuantLinearCuda"]
            QLE["QuantLinearExllama"]
            QLT["QuantLinearTriton"]
            QLQ["QuantLinearQigen"]
            QLH["QuantLinearHpu"]
            QLX["...Other Backends"]
        end
    end
    
    subgraph "PEFT Wrapper Layers"
        GLL["GPTQLoraLinear"] 
        GSL["GPTQSVDLinear"]
    end
    
    QLG --> |"wrapped by"| GLL
    QLC --> |"wrapped by"| GLL
    QLE --> |"wrapped by"| GLL
    QLT --> |"wrapped by"| GLL
    QLQ --> |"wrapped by"| GLL
    QLH --> |"wrapped by"| GLL
    QLX --> |"wrapped by"| GLL
    TL --> |"wrapped by"| GLL
    
    QLG --> |"wrapped by"| GSL
    QLC --> |"wrapped by"| GSL
    QLE --> |"wrapped by"| GSL
    QLT --> |"wrapped by"| GSL
    QLQ --> |"wrapped by"| GSL
    QLH --> |"wrapped by"| GSL
    QLX --> |"wrapped by"| GSL
    TL --> |"wrapped by"| GSL
```

**Diagram: Quantized Linear Layer Integration with PEFT**

Sources: [auto_gptq/utils/peft_utils.py:30-40](), [auto_gptq/utils/peft_utils.py:58-124](), [auto_gptq/utils/peft_utils.py:192-260]()

### Core Components

The key components of the PEFT integration system include:

1. **Custom Configurations**: `GPTQLoraConfig` and `GPTQAdaLoraConfig` that extend the base PEFT configurations.

2. **Model Implementations**: `GPTQLoraModel` and `GPTQAdaLoraModel` that override certain behaviors of the base PEFT models to work with quantized layers.

3. **Linear Layer Wrappers**: `GPTQLoraLinear` and `GPTQSVDLinear` that provide the PEFT functionality for quantized linear layers.

4. **Utility Functions**:
   - `find_all_linear_names()`: Identifies all linear modules in a model
   - `get_gptq_peft_model()`: Main entry point for creating a PEFT-adapted quantized model
   - `hijack_peft_mappings()`: Context manager that temporarily modifies PEFT internal mappings

### Special Considerations

1. **Forward Pass Implementation**: The custom linear layers implement specialized forward passes that maintain the original quantized computation while adding the PEFT adaptation components.

2. **Merge Limitations**: Unlike with full-precision models, GPTQ models do not support merging the adapter weights back into the base model. Functions like `merge_adapter()` and `merge_and_unload()` raise `NotImplementedError`.

3. **Fused Attention Compatibility**: The integration includes special handling for models with fused attention mechanisms, tracking this information in the configuration via the `injected_fused_attention` flag.

Sources: [auto_gptq/utils/peft_utils.py:100-124](), [auto_gptq/utils/peft_utils.py:228-247](), [auto_gptq/utils/peft_utils.py:313-329](), [auto_gptq/utils/peft_utils.py:332-351](), [auto_gptq/utils/peft_utils.py:354-422]()

## Usage Guide

### Basic Usage Pattern

To fine-tune a quantized model with PEFT, use the `get_gptq_peft_model()` function:

```python
from auto_gptq import AutoGPTQForCausalLM
from auto_gptq.utils.peft_utils import GPTQLoraConfig, get_gptq_peft_model
from peft import TaskType

# Load a quantized model
model = AutoGPTQForCausalLM.from_quantized(
    "quantized_model_path",
    device="cuda:0"
)

# Create a PEFT configuration
peft_config = GPTQLoraConfig(
    task_type=TaskType.CAUSAL_LM,
    r=8,
    lora_alpha=32,
    lora_dropout=0.1,
    target_modules=["q_proj", "v_proj"]  # Or use auto_find_all_linears=True
)

# Create a PEFT model
peft_model = get_gptq_peft_model(
    model=model,
    peft_config=peft_config,
    auto_find_all_linears=True,
    train_mode=True
)

# Train the model
# ...

# Save the adapter
peft_model.save_pretrained("adapter_path")

# For inference
inference_model = get_gptq_peft_model(
    model=model,
    model_id="adapter_path",
    train_mode=False
)
```

### Automatic Module Detection

AutoGPTQ can automatically find all linear modules in the model:

```python
from auto_gptq.utils.peft_utils import find_all_linear_names

# Get names of all linear modules
linear_module_names = find_all_linear_names(model, ignore_lm_head=True)
```

### Tuning with AdaLoRA

For adaptive rank allocation with AdaLoRA:

```python
from auto_gptq.utils.peft_utils import GPTQAdaLoraConfig

adalora_config = GPTQAdaLoraConfig(
    task_type=TaskType.CAUSAL_LM,
    r=32,
    lora_alpha=32,
    lora_dropout=0.1,
    target_r=8,  # Target rank after pruning
    init_r=12,   # Initial rank 
    tinit=200,   # Warmup steps before pruning
    tfinal=1000, # Steps to reach target rank
    deltaT=10,   # Update frequency
    beta1=0.85,  # Hyperparameter for importance score EMA
    beta2=0.85,  # Hyperparameter for sensitivity score EMA
)

adalora_model = get_gptq_peft_model(
    model=model,
    peft_config=adalora_config,
    train_mode=True
)
```

Sources: [auto_gptq/utils/peft_utils.py:354-422](), [auto_gptq/utils/peft_utils.py:313-329]()

## Limitations and Considerations

### Current Limitations

1. **No Adapter Merging**: GPTQ quantized models do not support merging adapters back into the base model weights. Attempting to call `merge_adapter()`, `unmerge_adapter()`, or `merge_and_unload()` will raise `NotImplementedError`.

2. **Fused MLP Compatibility**: Models with injected fused MLP are not supported for PEFT integration.

3. **Weight Data Types**: The integration supports various quantized linear implementations, but each may have specific limitations regarding data types and quantization parameters.

### Compatibility Warnings

When using PEFT with models that support fused attention mechanisms, you need to be consistent with the `injected_fused_attention` setting:

1. If you trained adapters with fused attention disabled, you must disable it during inference as well.

2. The system will warn you if there's a potential mismatch between the training and inference configurations.

### Performance Considerations

While PEFT methods generally require less memory than full fine-tuning, the specific implementations for quantized models may have different performance characteristics than their full-precision counterparts. Consider the following:

1. LoRA is generally faster and more memory-efficient than AdaLoRA.

2. The performance impact of PEFT on quantized models depends on the specific backend (CUDA, Exllama, Triton, etc.).

3. For large models, using LoRA with appropriate rank and targeted modules can provide a good balance between adaptation quality and efficiency.

Sources: [auto_gptq/utils/peft_utils.py:95-96](), [auto_gptq/utils/peft_utils.py:178-184](), [auto_gptq/utils/peft_utils.py:303-310](), [auto_gptq/utils/peft_utils.py:369-382](), [auto_gptq/utils/peft_utils.py:382-384]()

## PEFT Method Selection Process

Below is a diagram illustrating how the appropriate PEFT implementation is selected and applied to a quantized model:

```mermaid
flowchart TD
    Start["get_gptq_peft_model()"] --> TrainOrInfer{"Training or Inference?"}
    
    TrainOrInfer -->|"Training"| CheckTrainable{"Is model trainable?"}
    TrainOrInfer -->|"Inference"| LoadModel["Load adapter from model_id"]
    
    CheckTrainable -->|"No"| EnableTrainable["Enable trainable mode"]
    CheckTrainable -->|"Yes"| CheckPeftType{"Which PEFT type?"}
    EnableTrainable --> CheckPeftType
    
    CheckPeftType -->|"LoRA"| ConfigLoRA["Create GPTQLoraConfig"]
    CheckPeftType -->|"AdaLoRA"| ConfigAdaLoRA["Create GPTQAdaLoraConfig"]
    CheckPeftType -->|"Other"| Other["Use base PEFT implementation"]
    
    ConfigLoRA --> FindModules{"auto_find_all_linears?"}
    ConfigAdaLoRA --> FindModules
    
    FindModules -->|"Yes"| AutoFind["find_all_linear_names()"]
    FindModules -->|"No"| SetupConfig["Set injected_fused flags"]
    AutoFind --> SetupConfig
    
    SetupConfig --> HijackMappings["hijack_peft_mappings()"]
    HijackMappings --> CreatePeftModel["Create PEFT model"]
    
    LoadModel --> HijackMappings
    
    CreatePeftModel --> ReturnModel["Return PEFT-adapted model"]
```

**Diagram: PEFT Model Creation Workflow**

Sources: [auto_gptq/utils/peft_utils.py:354-422](), [auto_gptq/utils/peft_utils.py:332-351]()

---

# Page: Fused Attention Modules

# Fused Attention Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/nn_modules/fused_gptj_attn.py](auto_gptq/nn_modules/fused_gptj_attn.py)
- [auto_gptq/nn_modules/fused_llama_attn.py](auto_gptq/nn_modules/fused_llama_attn.py)

</details>



## Introduction

Fused Attention Modules are specialized implementations in AutoGPTQ that optimize attention mechanisms for quantized models. They improve inference efficiency by fusing the query, key, and value projection layers into a single quantized linear layer.

This page explains how fused attention modules are implemented and used in AutoGPTQ. For information about the general quantization process, see [Quantization Process](#2.2).

Sources: [auto_gptq/nn_modules/fused_llama_attn.py:15-135](), [auto_gptq/nn_modules/fused_gptj_attn.py:47-226]()

## Architecture Overview

### Standard vs. Fused Attention

**Diagram: Standard vs. Fused Attention Architecture**
```mermaid
graph TD
    subgraph "Standard Attention"
        I1["Input Hidden States"] --> Q1["q_proj (QuantLinear)"]
        I1 --> K1["k_proj (QuantLinear)"]
        I1 --> V1["v_proj (QuantLinear)"]
        Q1 --> A1["Attention Calculation"]
        K1 --> A1
        V1 --> A1
        A1 --> O1["o_proj (QuantLinear)"]
        O1 --> Out1["Output"]
    end
    
    subgraph "Fused Attention"
        I2["Input Hidden States"] --> QKV["qkv_proj (Single QuantLinear)"]
        QKV --> S["Split into Q, K, V tensors"]
        S --> |"query_states"| A2["Attention Calculation"]
        S --> |"key_states"| A2
        S --> |"value_states"| A2
        A2 --> O2["o_proj (QuantLinear)"]
        O2 --> Out2["Output"]
    end
```

The key difference is the fusion of three separate projection layers into a single `QuantLinear` layer, reducing memory overhead and potentially improving inference speed.

Sources: [auto_gptq/nn_modules/fused_llama_attn.py:59-60](). [auto_gptq/nn_modules/fused_gptj_attn.py:158]()

## Implementation Details

### Supported Model Types

AutoGPTQ currently implements fused attention for these model architectures:

| Model Type | Implementation Class | Base Attention Class |
|------------|----------------------|----------------------|
| LLaMA      | `FusedLlamaAttentionForQuantizedModel` | `LlamaAttention` |
| GPT-J      | `FusedGPTJAttentionForQuantizedModel`  | `GPTJAttention`  |

Both implementations inherit from `FusedBaseAttentionModule` and follow the same general pattern for fusion.

Sources: [auto_gptq/nn_modules/fused_llama_attn.py:15](). [auto_gptq/nn_modules/fused_gptj_attn.py:47]()

### Fusion Process

**Diagram: Attention Fusion Process**
```mermaid
flowchart TD
    Start["inject_to_model() called"] --> FindAttn["Find all attention modules in model"]
    FindAttn --> Loop["For each attention module"]
    Loop --> Extract["Extract q_proj, k_proj, v_proj"]
    Extract --> Concat["Concatenate weights and quantization parameters:
    - qweights
    - qzeros
    - scales
    - g_idx (if applicable)"]
    Concat --> CreateQKV["Create new QuantLinear for fused QKV"]
    CreateQKV --> CreateFused["Create new fused attention module"]
    CreateFused --> Replace["Replace original attention with fused version"]
    Replace --> End["End"]
```

The fusion is performed by:
1. Concatenating the quantized weights of Q, K, and V projections
2. Similarly concatenating all quantization parameters (zeros, scales, group indices)
3. Creating a new single `QuantLinear` layer with these combined parameters
4. Creating a new fused attention module that uses this combined layer
5. Replacing the original attention module in the model

Sources: [auto_gptq/nn_modules/fused_llama_attn.py:171-188](), [auto_gptq/nn_modules/fused_gptj_attn.py:262-278]()

### Forward Pass Implementation

In the fused versions, the forward pass:
1. Uses the single fused `qkv_proj` layer to project input hidden states
2. Splits the output into query, key, and value tensors
3. Proceeds with standard attention calculations

For LLaMA:
```python
qkv_states = self.qkv_proj(hidden_states)
query_states, key_states, value_states = torch.split(qkv_states, self.hidden_size, dim=2)
```

For GPT-J:
```python
query, key, value = self._split_heads(self.qkv_proj(hidden_states))
```

Sources: [auto_gptq/nn_modules/fused_llama_attn.py:59-60](), [auto_gptq/nn_modules/fused_gptj_attn.py:158]()

## Performance and Compatibility

### Benefits

1. **Memory Efficiency**: A single `QuantLinear` layer requires less memory overhead than three separate layers.
2. **Reduced Operations**: Fewer kernel launches and memory accesses during inference.
3. **Simplified Architecture**: Easier to manage and optimize a single fused layer.

### Compatibility Considerations

There are several important compatibility notes:

1. **Exllama Kernel Limitation**: The Exllama backend doesn't support fusion with act-order (when `desc_act=True`):
   ```python
   if QuantLinear.QUANT_TYPE == "exllama":
       if desc_act:
           raise ValueError(
               "Exllama kernel does not support query/key/value fusion with act-order. "
               "Please either use inject_fused_attention=False or disable_exllama=True."
           )
   ```

2. **PyTorch Version**: The implementation uses optimized `scaled_dot_product_attention` when PyTorch ≥ 2.0 is available.

3. **Tensor References**: Special handling is needed when using caching:
   ```python
   # Since qkv_proj is fused, query_states etc will hold a reference to the original qkv_states tensor
   # which can cause excessive memory usage by the cache. `contiguous` is a workaround for this.
   query_states = query_states.contiguous()
   key_states = key_states.contiguous()
   value_states = value_states.contiguous()
   ```

Sources: [auto_gptq/nn_modules/fused_llama_attn.py:176-182](), [auto_gptq/nn_modules/fused_gptj_attn.py:266-271](), [auto_gptq/nn_modules/fused_llama_attn.py:84-89]()

## Using Fused Attention

Fused attention modules are not created during initial model loading but are injected after model quantization using the `inject_to_model` class method.

**Diagram: Fused Attention in AutoGPTQ Workflow**
```mermaid
graph LR
    subgraph "AutoGPTQ Workflow"
        Load["Load Quantized Model"] --> Options["Set inject_fused_attention=True"]
        Options --> InjectFused["Inject Fused Modules"] 
        InjectFused --> Use["Use for Inference"]
    end
    
    subgraph "Model Components After Fusion"
        QKV["qkv_proj (QuantLinear)"] --> Attn["FusedLlamaAttention or FusedGPTJAttention"]
        Attn --> OutProj["o_proj (QuantLinear)"]
    end
```

To enable fused attention when loading a quantized model:

```python
model = AutoGPTQForCausalLM.from_quantized(
    model_name_or_path,
    inject_fused_attention=True,
    # other parameters
)
```

Sources: [auto_gptq/nn_modules/fused_llama_attn.py:138-231](), [auto_gptq/nn_modules/fused_gptj_attn.py:228-311]()

## Internal Implementation

### Pytorch 2.0+ Optimizations

Both fused attention implementations use PyTorch's optimized `scaled_dot_product_attention` when available (PyTorch ≥ 2.0):

```python
if compare_pytorch_version("v2.0.0", op="ge"):
    attn_output = F.scaled_dot_product_attention(
        query_states,
        key_states,
        value_states,
        attn_mask=attention_mask,
        is_causal=attention_mask is None and q_len > 1,
    )
    attn_weights = None
else:
    # Fall back to manual attention calculation
```

This further improves performance on compatible hardware by using optimized CUDA kernels.

Sources: [auto_gptq/nn_modules/fused_llama_attn.py:91-99](), [auto_gptq/nn_modules/fused_gptj_attn.py:205-214]()

### KV Caching Support

Both implementations maintain compatibility with KV caching mechanisms for efficient autoregressive generation:

```python
if past_key_value is not None:
    cache_kwargs = {"sin": sin, "cos": cos}  # Specific to RoPE models
    key_states, value_states = past_key_value.update(key_states, value_states, self.layer_idx, cache_kwargs)
```

Sources: [auto_gptq/nn_modules/fused_llama_attn.py:80-82](), [auto_gptq/nn_modules/fused_gptj_attn.py:190-194]()

## Conclusion

Fused Attention Modules are an important optimization in AutoGPTQ, reducing memory usage and potentially improving inference speed for quantized models. The optimization works by combining three separate projection layers (Q, K, V) into a single quantized linear layer, while maintaining functional equivalence to the standard attention mechanism.

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/quantization/__init__.py](auto_gptq/quantization/__init__.py)
- [auto_gptq/quantization/config.py](auto_gptq/quantization/config.py)
- [auto_gptq/utils/accelerate_utils.py](auto_gptq/utils/accelerate_utils.py)
- [tests/bench_autoawq_autogptq.py](tests/bench_autoawq_autogptq.py)
- [tests/pytest.ini](tests/pytest.ini)
- [tests/test_awq_compatibility_generation.py](tests/test_awq_compatibility_generation.py)
- [tests/test_q4.py](tests/test_q4.py)
- [tests/test_quantization.py](tests/test_quantization.py)

</details>



This document outlines the testing framework and quality assurance processes used in AutoGPTQ. It covers how the codebase maintains correctness across different quantization backends and model implementations, ensuring consistent results for users.

## Overview of Testing Framework

AutoGPTQ employs a comprehensive testing approach using Python's `unittest` framework with additional pytest configuration for specific test scenarios. Tests are organized to validate:

1. Correctness of quantization implementations
2. Consistent behavior across different backends (CUDA, Exllama, Triton, etc.)
3. Output accuracy compared to reference values
4. Compatibility with other libraries and formats

```mermaid
flowchart TD
    subgraph "AutoGPTQ Testing Framework"
        UnitTests["Unit Tests\n(unittest)"] --> FunctionalTests["Functional Tests"]
        UnitTests --> CompatibilityTests["Compatibility Tests"]
        UnitTests --> RegressionTests["Regression Tests"]
        
        FunctionalTests --> QLTests["Quantized Linear\nImplementation Tests"]
        FunctionalTests --> QuantizationTests["Quantization Process Tests"]
        FunctionalTests --> GenerationTests["Text Generation Tests"]
        
        CompatibilityTests --> AWQTests["AWQ Compatibility"]
        
        RegressionTests --> ReferenceComparison["Reference Output\nComparison"]
    end
    
    subgraph "Test Execution"
        CI["CI/CD Pipeline"] --> TRunner["Test Runner"]
        Manual["Manual Testing"] --> TRunner
        TRunner --> Results["Test Results"]
    end
```

Sources: [tests/pytest.ini](), [tests/test_q4.py](), [tests/test_quantization.py](), [tests/test_awq_compatibility_generation.py]()

## Test Categories

### Functional Tests

Functional tests verify that all components work as expected. These focus on:

1. **Implementation Correctness**: Each backend implementation (CUDA, Exllama, Triton, etc.) is tested against reference outputs
2. **Quantization Process**: Tests ensure models can be properly quantized, saved, and loaded
3. **Text Generation**: Tests validate that quantized models generate expected text

```mermaid
flowchart TD
    subgraph "Quantized Linear Implementation Tests"
        TestI["Test Initialization"] --> TestQP["Test Quantization Parameters"]
        TestQP --> TestFW["Test Forward Pass"]
        TestFW --> CompareRef["Compare with Reference Outputs"]
    end
    
    subgraph "Model Tests"
        LoadPT["Load Pretrained"] --> Quant["Quantize"]
        Quant --> Save["Save Quantized"]
        Save --> Load["Load Quantized"]
        Load --> Generate["Generate Text"]
        Generate --> ValidateOut["Validate Output"]
    end
```

Sources: [tests/test_q4.py:1059-1223](), [tests/test_quantization.py:13-75]()

### Backend-Specific Tests

Tests are implemented for each specific backend to ensure correct behavior:

| Backend | Test Cases | Description |
|---------|------------|-------------|
| CUDA | `TestsQ4CUDA` | Tests CUDA kernel implementations using predefined reference outputs |
| Exllama | `TestsQ4Exllama` | Tests Exllama kernel with buffer size validation and activation order handling |
| Triton | Various tests | Tests Triton implementation compatibility |
| Marlin | Format tests | Tests Marlin checkpoint format compatibility |

These tests ensure consistent behavior across different hardware and software configurations.

Sources: [tests/test_q4.py:59-1226](), [tests/test_quantization.py:15-74]()

### Reference-Based Testing

A key aspect of AutoGPTQ's testing is the use of reference outputs to ensure consistent behavior. This approach:

1. Compares output tensors against known reference values
2. Ensures numeric stability across versions
3. Protects against regressions when implementing optimizations

For example, the CUDA implementation test compares outputs against reference tensors stored directly in the test file:

```python
# Check if output matches reference with appropriate tolerance
self.assertTrue(
    torch.allclose(res, reference, rtol=3e-5, atol=2e-2),
    get_diff(res, reference),
)
```

The `get_diff` utility provides detailed information on discrepancies:

```python
def get_diff(a, ref):
    eps = 1e-6
    return f"Maxdiff: {(a - ref).abs().max()}, Mean relative diff: {((a - ref).abs() / (ref.abs() + eps)).mean()}"
```

Sources: [tests/test_q4.py:24-26](), [tests/test_q4.py:1118-1122]()

### Text Generation Testing

Tests verify that quantized models generate expected text outputs:

```mermaid
flowchart LR
    subgraph "Text Generation Test Flow"
        Prompt["Input Prompt"] --> Tokenize["Tokenize"]
        Tokenize --> Model["Quantized Model"] 
        Model --> Generate["Generate Tokens"]
        Generate --> Decode["Decode Text"]
        Decode --> Compare["Compare with\nReference Output"]
    end
```

The test flow includes:
1. Loading a quantized model
2. Processing a test prompt
3. Generating text
4. Comparing the output with a reference

Sources: [tests/test_q4.py:1165-1190](), [tests/test_q4.py:1192-1222]()

## Compatibility Testing

### AWQ Compatibility

AutoGPTQ includes tests to ensure compatibility with the AWQ library, verifying that models quantized with AutoGPTQ produce equivalent results to those from AWQ:

```python
# Compare outputs from AutoGPTQ and AWQ
autogptq_output = model_autogptq.model.generate(**inp, num_beams=1, min_new_tokens=30, max_new_tokens=30)
autogptq_output = tokenizer.decode(autogptq_output[0])

awq_output = model_awq.generate(**inp, num_beams=1, min_new_tokens=30, max_new_tokens=30)
awq_output = tokenizer.decode(awq_output[0])

self.assertTrue(awq_output == autogptq_output)
```

These tests run across multiple backends, including:
- CUDA old (fp16 and fp32)
- Exllama
- Exllama v2

Each implementation is tested with the same model and prompt to ensure consistent results.

Sources: [tests/test_awq_compatibility_generation.py:20-253]()

## Quantization Configuration Testing

The quantization configuration system has extensive validation to ensure proper parameters are used:

```mermaid
flowchart TD
    subgraph "Quantization Config Validation"
        Create["Create BaseQuantizeConfig"] --> ValidBits["Validate bits\n(2,3,4,8)"]
        ValidBits --> ValidGroup["Validate group_size\n(>0 or -1)"]
        ValidGroup --> ValidDamp["Validate damp_percent\n(0<x<1)"]
        ValidDamp --> ValidFormat["Validate checkpoint format\ncompatibility with method"]
    end
```

The `BaseQuantizeConfig` class performs validation in its `__post_init__` method, ensuring that:
1. Bit width is valid (2, 3, 4, or 8 bits)
2. Group size is valid (either -1 or positive)
3. Damp percent is between 0 and 1
4. Quantization method and checkpoint format are compatible

It also handles backward compatibility with older configuration formats.

Sources: [auto_gptq/quantization/config.py:57-162]()

## Test Implementation Architecture

The test implementation follows a hierarchical structure:

```mermaid
classDiagram
    class unittest.TestCase {
        +setUp()
        +tearDown()
        +assertTrue()
        +assertEqual()
    }
    
    class TestsQ4Exllama {
        +test_exllama()
        +test_exllama_buffer_size()
        +test_generation_no_act_order()
        +test_generation_with_act_order()
        +test_multigpu()
    }
    
    class TestsQ4CUDA {
        +REFERENCE_OLD_HALF
        +REFERENCE_OLD_NO_HALF
        +test_*()
    }
    
    class TestQuantization {
        +test_quantize()
    }
    
    class TestAwqCompatibility {
        +test_generation_cuda_old_fp32_pytorch()
        +test_generation_cuda_old_cuda_256()
        +test_generation_cuda_old_cuda_64()
        +test_generation_exllama()
        +test_generation_exllamav2()
    }
    
    unittest.TestCase <|-- TestsQ4Exllama
    unittest.TestCase <|-- TestsQ4CUDA
    unittest.TestCase <|-- TestQuantization
    unittest.TestCase <|-- TestAwqCompatibility
```

This structure enables:
1. Isolated testing of specific components
2. Clear organization by component type
3. Shared test utilities and assertions

Sources: [tests/test_q4.py:1059-1226](), [tests/test_q4.py:1229-5027](), [tests/test_quantization.py:13-74](), [tests/test_awq_compatibility_generation.py:20-253]()

## Testing Strategies

### Parameterized Testing

Tests use parameterization to check multiple configurations with minimal code duplication:

```python
@parameterized.expand([(False,), (True,)])
def test_quantize(self, use_marlin: bool):
    # Test with and without marlin format
    ...
```

This approach enables testing variations such as:
- Different quantization formats (GPTQ, Marlin)
- Different backends (CUDA, Exllama, Triton)
- Different precision levels (fp16, fp32)

Sources: [tests/test_quantization.py:14-15](), [tests/test_awq_compatibility_generation.py:128-167]()

### Edge Case Testing

Tests include validation of edge cases, such as:
- Buffer size limitations in Exllama
- Very long input sequences
- Maximum input length handling

For example, the Exllama buffer size test specifically checks behavior when input exceeds buffer capacity:

```python
def test_exllama_buffer_size(self):
    prompt = "I am in Paris and" * 450  # Create a long prompt
    
    # Test fails with default buffer size
    with self.assertRaises(RuntimeError) as cm:
        _ = model_q.generate(**inp, num_beams=1, min_new_tokens=3, max_new_tokens=3)
    self.assertTrue("temp_state buffer is too small" in str(cm.exception))
    
    # Test passes with increased buffer size
    model_q = exllama_set_max_input_length(model_q, 4096)
    _ = model_q.generate(**inp, num_beams=1, min_new_tokens=3, max_new_tokens=3)
```

Sources: [tests/test_q4.py:1124-1163]()

## Performance Testing

The repository includes benchmarking code that compares performance between different implementations:

```python
# Excerpt from benchmark code
latencies = []
torch.cuda.synchronize()
for _ in range(num_runs):
    start_event = torch.cuda.Event(enable_timing=True)
    end_event = torch.cuda.Event(enable_timing=True)
    torch.cuda.synchronize()
    start_event.record()

    res = linear_gptq(inp)

    end_event.record()
    torch.cuda.synchronize()

    latency_ms = start_event.elapsed_time(end_event)
    latencies.append(latency_ms)
```

The benchmarking code measures:
1. Mean latency
2. 10th percentile latency (best case)
3. 90th percentile latency (worst case)
4. Relative speedup between implementations

This data helps identify the most efficient implementation for different use cases and sequence lengths.

Sources: [tests/bench_autoawq_autogptq.py:83-105](), [tests/bench_autoawq_autogptq.py:135-153]()

## Adding New Tests

When adding a new component to AutoGPTQ, tests should be created to verify:

1. **Correctness**: Output matches expected values
2. **Compatibility**: Works with existing components
3. **Edge Cases**: Handles extreme inputs appropriately
4. **Performance**: Maintains or improves efficiency

For quantized linear implementations, tests should:
1. Verify numeric accuracy against reference outputs
2. Test with different shapes and sizes
3. Check both inference and quantization paths

For model implementations, tests should:
1. Verify text generation produces expected results
2. Test model saving and loading
3. Validate proper configuration handling

## Conclusion

The testing framework in AutoGPTQ is crucial for ensuring reliable and consistent quantization across different backends and model architectures. The combination of unit tests, reference-based validation, and compatibility testing provides confidence that quantized models will perform as expected in production environments.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/bench_autoawq_autogptq.py](tests/bench_autoawq_autogptq.py)
- [tests/test_awq_compatibility_generation.py](tests/test_awq_compatibility_generation.py)
- [tests/test_q4.py](tests/test_q4.py)

</details>



This page describes the automated testing framework used in AutoGPTQ to verify the functionality and performance of quantized models across different backends. The testing system ensures that all quantization backends produce consistent results and maintain compatibility with various model architectures.

## Purpose and Scope

The AutoGPTQ testing framework primarily verifies:
- Correctness of quantized linear layers across all backends
- Generation capabilities of quantized models
- Handling of different scenarios (buffer sizes, activation ordering)
- Compatibility with other quantization frameworks
- Performance benchmarks between different implementations

For information about evaluating model quality after quantization, see [Evaluation Tasks](#6.3).

## Test Architecture Overview

The testing framework utilizes Python's unittest library with specialized test classes targeting each implementation variant. Tests range from simple unit tests of quantized linear layers to full model generation tests that verify end-to-end functionality.

```mermaid
graph TD
    subgraph "AutoGPTQ Testing Framework"
        UT["Unit Tests"] --> QLL["Quantized Linear Layer Tests"]
        UT --> MMT["Matrix Multiplication Tests"]
        IT["Integration Tests"] --> GT["Generation Tests"]
        IT --> AWQCT["AWQ Compatibility Tests"]
        BM["Benchmarks"] --> Comp["Comparison with AutoAWQ"]
        
        QLL --> CUDA["CUDA Backend Tests"]
        QLL --> Ex["Exllama Backend Tests"]
        QLL --> ExV2["ExllamaV2 Backend Tests"]
        QLL --> Tri["Triton Backend Tests"]
        QLL --> Mar["Marlin Backend Tests"]
        QLL --> HPU["HPU Backend Tests"]
    end
```

Sources: [tests/test_q4.py:1-1058](). This diagram reflects the hierarchy of tests in the testing framework.

## Test Classes

The tests are organized into specialized classes, each focusing on a specific backend implementation:

| Test Class | Purpose | Main Test Methods |
|------------|---------|-------------------|
| `TestsQ4Exllama` | Tests the Exllama kernel implementation | `test_exllama()`, `test_generation_with_act_order()` |
| `TestsQ4CUDA` | Tests the CUDA implementation | `test_cuda_old()`, `test_generation_no_act_order()` |
| `TestsQ4ExllamaV2` | Tests the ExllamaV2 implementation | `test_exllamav2()`, `test_exllama_v2_buffer_size()` |
| `TestsMixtral` | Tests Mixtral model support | `test_mixtral_generation()` |
| `TestQ4Marlin` | Tests the Marlin implementation | `test_generation()`, `test_bias()` |
| `TestsQ4Triton` | Tests the Triton implementation | `test_generation_no_act_order()` |
| `TestQ4HPU` | Tests the HPU implementation | `test_generation()`, `test_bias()` |
| `TestAwqCompatibility` | Tests AWQ compatibility | `test_generation_exllama()`, `test_generation_cuda_old_cuda_256()` |

Sources: [tests/test_q4.py:1059-1227](). Each test class inherits from `unittest.TestCase` and verifies a specific backend implementation.

## Test Workflow

The typical workflow for a QuantLinear implementation test follows this pattern:

```mermaid
sequenceDiagram
    participant Test as TestClass
    participant DynImport as dynamically_import_QuantLinear
    participant QLinear as QuantLinear Implementation
    participant PostInit as autogptq_post_init
    
    Test->>DynImport: "Select implementation (use_triton, bits, etc.)"
    DynImport-->>Test: "Return appropriate QuantLinear class"
    Test->>QLinear: "Create with parameters (infeatures, outfeatures)"
    Test->>QLinear: "Initialize with deterministic weights"
    Test->>QLinear: "Move to target device (CPU/GPU)"
    Test->>PostInit: "Initialize buffers and kernels"
    Test->>QLinear: "Forward pass with test input"
    QLinear-->>Test: "Return output tensor"
    Test->>Test: "Compare output with reference"
```

Sources: [tests/test_q4.py:1066-1122](). This diagram illustrates the sequence of operations performed during a typical test of a quantized linear layer.

## Generation Test Workflow

Generation tests verify end-to-end functionality by loading quantized models and comparing generated text:

```mermaid
sequenceDiagram
    participant Test as TestClass
    participant AGPTQ as AutoGPTQForCausalLM
    participant Tokenizer as AutoTokenizer
    
    Test->>AGPTQ: "from_quantized(model_id, device, backend_options)"
    Test->>Tokenizer: "from_pretrained(model_id)"
    Test->>Tokenizer: "tokenize prompt"
    Test->>AGPTQ: "generate(input_ids, num_beams, max_new_tokens)"
    AGPTQ-->>Test: "Return generated token IDs"
    Test->>Tokenizer: "decode tokens"
    Test->>Test: "Compare with reference output"
```

Sources: [tests/test_q4.py:1165-1222](), [tests/test_awq_compatibility_generation.py:67-168](). This diagram shows how generation tests verify that quantized models produce consistent outputs.

## Types of Tests

### Basic Functionality Tests

These tests verify the core functionality of each QuantLinear implementation. They set up a quantized linear layer with controlled parameters, run input through it, and compare the output to a reference tensor.

Example from Exllama tests:
```python
# Create a quantized linear layer
linear = linear_class(bits=4, group_size=group_size, infeatures=1024, outfeatures=1024, bias=False)
# Initialize with controlled values
linear.qweight = torch.randint(-100, 100, size=linear.qweight.shape, dtype=torch.int32)
linear.scales = linear.scales + 0.002
# Run forward pass
res = linear(inp)[0][0]
# Compare with reference
self.assertTrue(torch.allclose(res, reference, rtol=3e-5, atol=2e-2))
```

Sources: [tests/test_q4.py:1060-1122]()

### Buffer Size Tests

These tests verify that the implementations can handle large input sequences correctly:

```python
def test_exllama_buffer_size(self):
    prompt = "I am in Paris and" * 450  # Create a long prompt
    # Test that the default buffer size fails
    with self.assertRaises(RuntimeError) as cm:
        _ = model_q.generate(**inp, num_beams=1, min_new_tokens=3, max_new_tokens=3)
    # Test that increased buffer size works
    model_q = exllama_set_max_input_length(model_q, 4096)
    _ = model_q.generate(**inp, num_beams=1, min_new_tokens=3, max_new_tokens=3)
```

Sources: [tests/test_q4.py:1124-1163]()

### Generation Tests

These tests verify the ability of quantized models to generate consistent text:

```python
def test_generation_with_act_order(self):
    prompt = "I am in Paris and"
    # Reference output (previously verified)
    reference_output = "<s> I am in Paris and it is a beautiful day..."
    # Load model and generate
    model_q = AutoGPTQForCausalLM.from_quantized(model_id, ...)
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    inp = tokenizer(prompt, return_tensors="pt").to(device)
    res = model_q.generate(**inp, num_beams=1, min_new_tokens=60, max_new_tokens=60)
    predicted_text = tokenizer.decode(res[0])
    # Verify exact match with reference
    self.assertEqual(predicted_text, reference_output)
```

Sources: [tests/test_q4.py:1192-1222]()

### AWQ Compatibility Tests

These tests verify that AutoGPTQ can correctly process models quantized with AWQ:

```python
def test_generation_exllama(self):
    # Load AutoGPTQ model with specific backend
    model_autogptq = AutoGPTQForCausalLM.from_quantized(
        quant_path, device=device, disable_exllama=False, disable_exllamav2=True
    )
    # Generate text with AutoGPTQ
    autogptq_output = model_autogptq.generate(**inp, ...)
    autogptq_output = tokenizer.decode(autogptq_output[0])
    # Load and generate with AWQ
    model_awq = AutoAWQForCausalLM.from_quantized(quant_path)
    awq_output = model_awq.generate(**inp, ...)
    awq_output = tokenizer.decode(awq_output[0])
    # Verify outputs match
    self.assertTrue(awq_output == autogptq_output)
```

Sources: [tests/test_awq_compatibility_generation.py:169-211]()

### Performance Benchmarks

The testing framework includes benchmarks to compare performance with other implementations:

```python
# Benchmark ExllamaV2 vs AWQ for various sequence lengths
for query_length in seqlens:
    # Create input of specific length
    inp = torch.rand(1, query_length, k, dtype=torch.float16).to(device)
    # Measure ExllamaV2 performance
    latencies = []
    for _ in range(num_runs):
        start_event.record()
        res = linear_gptq(inp)
        end_event.record()
        latencies.append(start_event.elapsed_time(end_event))
    exllamav2_mean_latency = np.mean(latencies)
    # Measure AWQ performance
    # ...
    # Calculate speedup
    exllama_speedup = awq_mean_latency / exllamav2_mean_latency
```

Sources: [tests/bench_autoawq_autogptq.py:44-171]()

## Test Case Class Hierarchy

The following diagram shows the test class hierarchy and which implementation each class is designed to test:

```mermaid
classDiagram
    class "unittest.TestCase" {
        +setUp()
        +tearDown()
        +assertTrue()
        +assertEqual()
        +assertRaises()
    }
    
    class "TestsQ4Exllama" {
        +test_exllama()
        +test_exllama_buffer_size()
        +test_generation_no_act_order()
        +test_generation_with_act_order()
        +test_multigpu()
    }
    
    class "TestsQ4CUDA" {
        +REFERENCE_OLD_HALF
        +REFERENCE_OLD_NO_HALF
        +test_cuda_old(use_half2)
        +test_generation_with_act_order(torch_dtype, device)
        +test_generation_no_act_order(torch_dtype, device)
    }
    
    class "TestsQ4ExllamaV2" {
        +test_exllamav2()
        +test_generation_no_act_order()
        +test_generation_with_act_order()
        +test_exllama_v2_buffer_size()
    }
    
    class "TestsMixtral" {
        +test_mixtral_generation()
    }
    
    class "TestQ4Marlin" {
        +test_generation()
        +test_bias()
    }
    
    class "TestsQ4Triton" {
        +test_generation_no_act_order()
        +test_generation_with_act_order()
    }
    
    class "TestQ4HPU" {
        +test_generation(in_device, model_dtype)
        +test_bias(in_device, model_dtype)
    }
    
    class "TestAwqCompatibility" {
        +test_generation_cuda_old_fp32_pytorch()
        +test_generation_cuda_old_cuda_256()
        +test_generation_cuda_old_cuda_64()
        +test_generation_exllama()
        +test_generation_exllamav2()
    }
    
    "unittest.TestCase" <|-- "TestsQ4Exllama"
    "unittest.TestCase" <|-- "TestsQ4CUDA"
    "unittest.TestCase" <|-- "TestsQ4ExllamaV2"
    "unittest.TestCase" <|-- "TestsMixtral"
    "unittest.TestCase" <|-- "TestQ4Marlin"
    "unittest.TestCase" <|-- "TestsQ4Triton"
    "unittest.TestCase" <|-- "TestQ4HPU"
    "unittest.TestCase" <|-- "TestAwqCompatibility"
```

Sources: [tests/test_q4.py:1059-2341](), [tests/test_awq_compatibility_generation.py:20-254]()

## Cross-Backend Testing

The testing framework ensures that all backends produce consistent results, carefully comparing:

1. **Same model, different backends** - Ensuring that CUDA, Exllama, Marlin, etc. produce identical outputs for identical inputs
2. **Cross-platform compatibility** - Testing on CPUs and different GPU types 
3. **Data type handling** - Testing with different precision formats (FP16, FP32)
4. **Cross-framework compatibility** - Testing compatibility with AWQ-quantized models

Tests use constants like `CUDA_OLD_REFERENCE` to ensure that outputs remain consistent across code changes, preventing regressions.

## Running the Tests

Tests can be run using Python's unittest framework:

```bash
# Run all tests
python -m unittest discover tests

# Run tests for a specific implementation
python -m unittest tests.test_q4.TestsQ4Exllama

# Run a specific test method
python -m unittest tests.test_q4.TestsQ4Exllama.test_exllama
```

Some tests will be skipped if required hardware or dependencies aren't available:

```python
# Skip if HPU not available
try:
    import habana_frameworks.torch.core as htcore
except Exception as e:
    self.skipTest("Couldn't import HPU plugin, skipping HPU tests")
```

Sources: [tests/test_q4.py:2206-2210]()

## Conclusion

The testing framework in AutoGPTQ thoroughly verifies the correctness and performance of all quantization backends. It ensures consistent behavior across implementations, hardware platforms, and data types. The comprehensive test suite helps maintain compatibility with different model architectures and other quantization frameworks like AWQ.