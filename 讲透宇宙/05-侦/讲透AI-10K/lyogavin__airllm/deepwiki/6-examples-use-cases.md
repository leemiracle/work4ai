<!-- source: DeepWiki mcp.deepwiki.com · repo lyogavin/airllm · page 6 Examples & Use Cases · fetched 2026-11-19 -->

# Examples & Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [air_llm/examples/run_all_types_of_models.ipynb](air_llm/examples/run_all_types_of_models.ipynb)
- [air_llm/examples/run_llama3.1_405B.ipynb](air_llm/examples/run_llama3.1_405B.ipynb)
- [examples/inferrence.ipynb](examples/inferrence.ipynb)

</details>



This document provides practical examples and use cases for AirLLM, demonstrating how to utilize its capabilities for running large language models on hardware with limited resources. For information about the core architecture and memory optimization techniques, see [AirLLM Core System](#2).

## Overview of Example Types

AirLLM is designed to enable inference with large language models (LLMs) on consumer-grade hardware by implementing layer-wise sharding and other memory optimization techniques. The examples in this document demonstrate how to:

1. Set up and run basic inference with large models
2. Utilize platform-specific optimizations (particularly for macOS)
3. Work with different model architectures
4. Customize generation parameters for specific use cases

```mermaid
flowchart LR
    User([User Need]) --> A["Basic Usage<br>Examples"]
    User --> B["Platform-Specific<br>Examples"]
    User --> C["Model-Specific<br>Examples"]
    User --> D["Advanced<br>Use Cases"]
    
    A --> AA["Installation & Import"]
    A --> AB["Loading Models"]
    A --> AC["Basic Inference"]
    
    B --> BA["macOS with MLX"]
    B --> BB["Standard PyTorch"]
    
    C --> CA["Llama Models"]
    C --> CB["ChatGLM Models"]
    C --> CC["QWen Models"]
    C --> CD["Other Architectures"]
    
    D --> DA["Memory Optimization"]
    D --> DB["Long Context Handling"]
    D --> DC["Fine-tuning"]
```

Sources: [examples/inferrence.ipynb:1-10](), [air_llm/examples/run_llama3.1_405B.ipynb:9-14]()

## Basic Usage Examples

For details, see [Basic Usage](#6.1).

### Installation and Setup

To get started with AirLLM, ensure your environment has the necessary dependencies. For Llama 3.1 models, `transformers >= 4.43.0` is required [air_llm/examples/run_llama3.1_405B.ipynb:10-13]().

```bash
pip install airllm
```

Then import the main interface class:

```python
from airllm import AutoModel
```

The `AutoModel` class provides a unified interface for loading and working with various LLM architectures, automatically detecting the appropriate implementation based on the model name.

Sources: [air_llm/examples/run_llama3.1_405B.ipynb:23-23](), [examples/inferrence.ipynb:1-50]()

### Loading Models

AirLLM simplifies loading large language models by using the `from_pretrained` method. It can load massive models like Llama 3.1 405B even on limited hardware by utilizing 4-bit quantized versions [air_llm/examples/run_llama3.1_405B.ipynb:27-27]():

```python
# Load a model by providing its Hugging Face model ID
model = AutoModel.from_pretrained("unsloth/Meta-Llama-3.1-405B-Instruct-bnb-4bit")
```

The system will automatically handle layer sharding and memory management.

### Tokenizing and Generation

Before generating text, you need to tokenize your input and then call the `generate` method. For standard PyTorch environments, you typically move input IDs to the GPU [air_llm/examples/run_llama3.1_405B.ipynb:40-44]().

```python
input_text = ['What is the capital of United States?']
input_tokens = model.tokenizer(input_text, return_tensors="pt", padding=False)

generation_output = model.generate(
    input_tokens['input_ids'].cuda(), 
    max_new_tokens=10,
    use_cache=True,
    return_dict_in_generate=True)

output = model.tokenizer.decode(generation_output.sequences[0])
```

Sources: [air_llm/examples/run_llama3.1_405B.ipynb:33-48]()

## Dataset Preparation

AirLLM supports fine-tuning and evaluation workflows that require specific data formatting. For details on how to format data for training (e.g., for DPO or SFT), see [Dataset Preparation](#6.2).

## Platform-Specific Examples

```mermaid
flowchart TD
    User([User]) --> CheckPlatform{"Detect Platform"}
    CheckPlatform -->|"macOS / Apple Silicon"| ApplePath["Use MLX Backend"]
    CheckPlatform -->|"Other (Linux/Windows)"| PyTorchPath["Use PyTorch Backend"]
    
    ApplePath --> MLXModel["AirLLMLlamaMlx"]
    PyTorchPath --> ModelDetection["Model Type Detection"]
    
    ModelDetection --> Llama["AirLLMLlama2"]
    ModelDetection --> ChatGLM["AirLLMChatGLM"]
    ModelDetection --> QWen["AirLLMQWen"]
    ModelDetection --> Others["Other Model Types"]
    
    MLXModel --> AppleGen["MLX-optimized Generation"]
    Llama --> PyTorchGen["PyTorch Generation"]
    ChatGLM --> PyTorchGen
    QWen --> PyTorchGen
    Others --> PyTorchGen
```

### macOS with MLX Backend

AirLLM automatically detects macOS platforms and uses the MLX backend optimized for Apple Silicon. On macOS, tokenizers return NumPy arrays, and inputs are wrapped in `mx.array` [air_llm/examples/run_on_macos.ipynb:1247-1255]().

### Standard PyTorch Backend

On Linux and Windows platforms, AirLLM uses PyTorch as the backend. This supports a wide variety of models including Llama 2, Llama 3, and specialized architectures like ChatGLM or QWen [air_llm/examples/run_all_types_of_models.ipynb:1-100]().

Sources: [air_llm/examples/run_on_macos.ipynb:11-18](), [air_llm/examples/run_llama3.1_405B.ipynb:41-41]()

## Model-Specific Examples

AirLLM supports various model architectures, each with its own implementation and optimization strategies.

```mermaid
flowchart TD
    AutoModel["AutoModel.from_pretrained()"] --> ModelDetector["ModelTypeDetection"]
    
    ModelDetector -->|"llama in model_name"| LlamaModel["AirLLMLlama2"]
    ModelDetector -->|"chatglm in model_name"| ChatGLMModel["AirLLMChatGLM"]
    ModelDetector -->|"qwen in model_name"| QWenModel["AirLLMQWen/QWen2"]
    ModelDetector -->|"baichuan in model_name"| BaichuanModel["AirLLMBaichuan"]
    ModelDetector -->|"mistral in model_name"| MistralModel["AirLLMMistral"]
    ModelDetector -->|"mixtral in model_name"| MixtralModel["AirLLMMixtral"]
    ModelDetector -->|"internlm in model_name"| InternLMModel["AirLLMInternLM"]
    
    LlamaModel --> ModelUsage["Model Inference & Generation"]
    ChatGLMModel --> ModelUsage
    QWenModel --> ModelUsage
```

### Llama 3.1 405B
The most prominent use case for AirLLM is running the 405B parameter Llama 3.1 model on hardware that typically couldn't fit the weights in VRAM. By using `AutoModel.from_pretrained`, the sharding is handled transparently [air_llm/examples/run_llama3.1_405B.ipynb:27-27]().

## Performance Considerations

| Factor | Impact | Optimization |
|--------|--------|-------------|
| Model Size | Larger models (e.g. 405B) require more disk I/O for sharding | Use SSDs for faster layer swapping |
| Quantization | 4-bit models significantly reduce VRAM requirements | Use `bnb-4bit` variants where available [air_llm/examples/run_llama3.1_405B.ipynb:27-27]() |
| Context Length | Memory usage scales with KV cache | Adjust `MAX_LENGTH` to fit hardware [air_llm/examples/run_llama3.1_405B.ipynb:25-25]() |

## Conclusion

AirLLM enables running large language models on consumer hardware by implementing efficient memory management techniques. The examples provided demonstrate how to leverage these capabilities for various use cases, from basic text generation to running the world's largest open-source models.

For more information on the underlying architecture, see [AirLLM Core System](#2) and [Layer Sharding](#2.2).

---

