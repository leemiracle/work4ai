<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fouroversix · page 7 Model Integration and Extensions · fetched 2026-11-22 -->

# Model Integration and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/diffusers/test_diffusers.py](scripts/diffusers/test_diffusers.py)
- [src/fouroversix/diffusers/__init__.py](src/fouroversix/diffusers/__init__.py)
- [src/fouroversix/diffusers/config.py](src/fouroversix/diffusers/config.py)
- [src/fouroversix/diffusers/utils.py](src/fouroversix/diffusers/utils.py)
- [src/fouroversix/model/modules/__init__.py](src/fouroversix/model/modules/__init__.py)
- [src/fouroversix/model/modules/gpt_oss.py](src/fouroversix/model/modules/gpt_oss.py)
- [src/fouroversix/model/modules/linear.py](src/fouroversix/model/modules/linear.py)
- [src/fouroversix/model/modules/qwen.py](src/fouroversix/model/modules/qwen.py)
- [src/fouroversix/weight_conversions/__init__.py](src/fouroversix/weight_conversions/__init__.py)
- [src/fouroversix/weight_conversions/conversions.py](src/fouroversix/weight_conversions/conversions.py)
- [src/fouroversix/weight_conversions/gpt_oss.py](src/fouroversix/weight_conversions/gpt_oss.py)

</details>



The `fouroversix` library provides a robust infrastructure for integrating FP4 quantization into complex model architectures and third-party ecosystems. This page serves as a high-level overview of the specialized quantized modules, weight conversion utilities, and integrations with frameworks like Hugging Face Diffusers and vLLM.

## Quantized Model Modules

The core of the model integration layer is a set of drop-in replacement modules that implement the **Four Over Six** quantization logic. These modules are registered via the `QuantizedModule` system and handle both forward and backward passes (using the **Quartet II** method).

*   **FourOverSixLinear**: A differentiable FP4 linear layer that supports standard matrix multiplication as well as specialized backward passes using Randomized Hadamard Transforms (RHT) [src/fouroversix/model/modules/linear.py:40-41]().
*   **MoE Support**: Specialized implementations for Mixture-of-Experts (MoE) architectures, including `FourOverSixGptOssMLP` [src/fouroversix/model/modules/gpt_oss.py:21-22]() and `FourOverSixQwenExperts` [src/fouroversix/model/modules/qwen.py:24-28](). These modules optimize expert execution through grouped operations.
*   **Quartet II Backward**: Implements the training-capable backward pass where gradients are quantized to FP4 using RHT to maintain accuracy [src/fouroversix/model/modules/linear.py:107-111]().

For details on implementation and the registry system, see [Quantized Model Modules](#7.1).

### Model Entity Mapping
The following diagram illustrates how high-level model components map to specific `fouroversix` classes.

Model Architecture to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        LinearLayer["Standard Linear Layer"]
        MoEMLP["Mixture of Experts MLP"]
        QwenExpert["Qwen MoE Experts"]
    end

    subgraph "Code Entity Space (fouroversix.model.modules)"
        FourOverSixLinear["FourOverSixLinear"]
        FourOverSixGptOssMLP["FourOverSixGptOssMLP"]
        FourOverSixQwenExperts["FourOverSixQwenExperts"]
    end

    LinearLayer --> FourOverSixLinear
    MoEMLP --> FourOverSixGptOssMLP
    QwenExpert --> FourOverSixQwenExperts

    FourOverSixLinear -.-> |"implements"| LinearFunc["FourOverSixLinearFunction"]
    FourOverSixGptOssMLP -.-> |"uses"| GptExperts["FourOverSixGptOssExperts"]
```
**Sources:** [src/fouroversix/model/modules/linear.py:40-43](), [src/fouroversix/model/modules/gpt_oss.py:21-22](), [src/fouroversix/model/modules/qwen.py:24-28]().

---

## Weight Conversions

To support loading pre-quantized models from the Hugging Face Hub, `fouroversix` includes a `WeightConversions` registry [src/fouroversix/weight_conversions/conversions.py:7-10](). This system allows for the deserialization of packed FP4 weights into a format compatible with the library's internal `QuantizedTensor`.

*   **Deserialization Pipeline**: Uses `ConversionOps` to transform raw tensors (blocks and scales) back into high-precision weights or structured quantized objects [src/fouroversix/weight_conversions/gpt_oss.py:9-10]().
*   **Registry**: Maps Hugging Face model configurations (e.g., `GptOssConfig`) to specific `WeightConverter` implementations [src/fouroversix/weight_conversions/gpt_oss.py:73-74]().

For details on the conversion logic and adding new model types, see [Weight Conversions](#7.2).

---

## Diffusers Integration

The library provides native support for Hugging Face **Diffusers**, allowing NVFP4 quantization to be applied to generative models like Flux or PixArt-Sigma with minimal code changes.

*   **FourOverSixConfig**: A `QuantizationConfigMixin` that allows users to specify `dtype`, `scale_rule`, and `matmul_backend` directly in the `from_pretrained` call [src/fouroversix/diffusers/config.py:32-35]().
*   **Auto-Quantizer**: Registration with `AUTO_QUANTIZER_MAPPING` enables the library to automatically handle model transformation when a `fouroversix` config is detected [src/fouroversix/diffusers/__init__.py:19-25]().

For details on using `fouroversix` with diffusion models, see [Diffusers Integration](#7.3).

---

## vLLM Integration

For high-throughput inference, `fouroversix` integrates with **vLLM**. This integration focuses on serving quantized models efficiently.

*   **Quantization Config**: Implements `FourOverSixQuantizationConfig` to define how vLLM should interpret and load FP4-quantized weights.
*   **Pseudo-Quantization**: Supports inference modes where weights are stored in FP4 but computed in higher precision if hardware-native FP4 is unavailable.

For details on serving models with vLLM, see [vLLM Integration](#7.4).

---

## Integration Workflow

The diagram below shows how different components interact to transform a standard model into a quantized inference or training engine.

Integration and Conversion Pipeline
```mermaid
graph LR
    HF_Model["Hugging Face Model"] --> |"WeightConversions"| QuantizedWeights["QuantizedTensor Weights"]
    QuantizedWeights --> |"QuantizedModule Registry"| replacement["Module Replacement"]
    
    subgraph "Replacement Logic"
        replacement --> F6Linear["FourOverSixLinear"]
        replacement --> F6MoE["FourOverSixGptOssMLP"]
    end

    F6Linear --> |"Inference"| quantized_matmul["quantized_matmul()"]
    F6Linear --> |"Training"| QuartetII["Quartet II Backward"]
```
**Sources:** [src/fouroversix/model/modules/linear.py:83-89](), [src/fouroversix/weight_conversions/conversions.py:7-10](), [src/fouroversix/diffusers/utils.py:17-22]().

### Summary Table: Extension Points

| Feature | Code Entry Point | Purpose |
| :--- | :--- | :--- |
| **Linear Quantization** | `FourOverSixLinear` | Primary module for standard MLP/Attention layers. |
| **MoE Quantization** | `FourOverSixGptOssMLP` | Specialized handling for expert routing and grouped GEMM. |
| **Weight Loading** | `WeightConversions` | Deserializing pre-quantized HF checkpoints. |
| **Diffusers** | `FourOverSixConfig` | Integration for generative image/video models. |
| **Training** | `FourOverSixLinearFunction` | Autograd support with Quartet II quantization. |

**Sources:** [src/fouroversix/model/modules/linear.py:40-41](), [src/fouroversix/model/modules/gpt_oss.py:21-22](), [src/fouroversix/weight_conversions/conversions.py:7-10](), [src/fouroversix/diffusers/config.py:32-35]().

---

