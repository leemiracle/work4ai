<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/TinyChatEngine · page 4 Model Quantization · fetched 2026-11-22 -->

# Model Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llm/tools/model_quantizer.py](llm/tools/model_quantizer.py)

</details>



This document outlines the model quantization techniques and strategies implemented in TinyChatEngine. Quantization is a crucial component that enables efficient deployment of large language models (LLMs) and visual language models (VLMs) on edge devices by reducing memory footprint and computational requirements while maintaining acceptable inference quality.

For information about exporting models from PyTorch to TinyChatEngine's binary format, see [Exporting Models](#4.1).

## 1. Quantization Overview

TinyChatEngine employs advanced quantization techniques to compress models for efficient on-device inference. The primary quantization strategies used are SmoothQuant and AWQ (Activation-aware Weight Quantization), which enable significant model compression with minimal accuracy loss.

```mermaid
flowchart TD
    subgraph "Quantization Techniques"
        SQ["SmoothQuant"]
        AWQ["Activation-aware Weight Quantization"]
    end
    
    subgraph "Precision Formats"
        FP32["FP32 (Full Precision)"]
        INT8["INT8/QINT8 (8-bit)"]
        INT4["INT4 (4-bit)"]
    end
    
    subgraph "Device-Specific Methods"
        QMx86["QM_x86\nIntel/AMD CPUs"]
        QMARM["QM_ARM\nApple M1/M2, Raspberry Pi"]
        QMCUDA["QM_CUDA\nNVIDIA GPUs"]
        QMMetal["QM_METAL\nApple Metal"]
    end
    
    SQ --> INT8
    AWQ --> INT4
    
    INT8 --> QMx86
    INT8 --> QMARM
    INT8 --> QMCUDA
    
    INT4 --> QMx86
    INT4 --> QMARM
    INT4 --> QMCUDA
    INT4 --> QMMetal
```

Sources: [README.md:21-27](), [README.md:219-221]()

## 2. Quantization Techniques

### 2.1 SmoothQuant

SmoothQuant is a quantization technique that addresses the challenge of quantizing both weights and activations in LLMs. It works by "smoothing" the activation outliers by migrating the quantization difficulty from activations to weights through a mathematically equivalent transformation.

The key insight of SmoothQuant is that in the expression `y = Wx`, where `W` represents weights and `x` represents activations, the product can be rewritten as `y = (W·S)(S⁻¹·x)` where `S` is a diagonal scaling matrix. By carefully choosing `S`, the dynamic range of activations can be reduced, making them easier to quantize.

```mermaid
flowchart LR
    subgraph "Before SmoothQuant"
        W1["Weights (W)"] --> Mult1["×"]
        X1["Activations (x)\nwith outliers"] --> Mult1
        Mult1 --> Y1["Output (y)"]
    end
    
    subgraph "After SmoothQuant"
        W2["Adjusted Weights\n(W·S)"] --> Mult2["×"]
        X2["Smoothed Activations\n(S⁻¹·x)"] --> Mult2
        Mult2 --> Y2["Output (y)\nequivalent to original"]
    end
```

Sources: [README.md:23-25]()

### 2.2 AWQ (Activation-aware Weight Quantization)

AWQ is an approach that focuses on preserving the most salient weight channels during quantization. Unlike methods that treat all weights equally, AWQ analyzes the activation patterns to identify which weight channels have the most impact on the model's output.

The core principle of AWQ is to apply channel-wise scaling factors to protect the most important weight channels from quantization error. By identifying and preserving these channels, AWQ achieves better performance than traditional weight-only quantization methods.

```mermaid
flowchart TD
    Act["Analyze Activations"] --> Imp["Identify Important\nWeight Channels"]
    Imp --> Scale["Apply Channel-Wise\nScaling Factors"]
    Scale --> Quant["Quantize Weights\nto 4-bit"]
    Quant --> Store["Store Scaling Factors\nfor Dequantization"]
```

Sources: [README.md:27]()

## 3. Device-Specific Quantization Methods

TinyChatEngine implements different quantization methods optimized for specific hardware targets. These methods are designed to leverage the capabilities of each platform for optimal performance.

### 3.1 Quantization Method Mapping

| Quantization Method | Target Platform | Instruction Set | Implementation |
|---------------------|-----------------|----------------|----------------|
| QM_x86 | Intel & AMD CPUs | x86-64 (AVX2) | quantize_row_q4_3 |
| QM_ARM | Apple M1/M2, Raspberry Pi | ARM (NEON) | quantize_row_q4_4 |
| QM_CUDA | NVIDIA GPUs | CUDA | quantize_row_q4_6 |
| QM_METAL | Apple GPUs | Metal | quantize_row_q4_2 |

Sources: [llm/tools/model_quantizer.py:26-31](), [README.md:227-232]()

### 3.2 Weight Layout Optimization

To improve runtime performance, TinyChatEngine performs device-specific weight reordering during the offline quantization process. This eliminates the need for runtime weight reordering, resulting in faster inference.

For example, in QM_ARM, a 128-bit weight vector [w0, w1, ..., w30, w31] (where each wi is a 4-bit weight) is rearranged to [w0, w16, w1, w17, ..., w15, w31] by interleaving the lower and upper halves. This arrangement facilitates efficient decoding using 128-bit AND and shift operations available in ARM NEON.

```mermaid
flowchart LR
    subgraph "Original Layout"
        OL["[w0, w1, ..., w30, w31]"]
    end
    
    subgraph "QM_ARM Layout"
        AL["[w0, w16, w1, w17, ..., w15, w31]"]
    end
    
    subgraph "Benefits"
        B1["Eliminates Runtime\nReordering Overhead"]
        B2["Optimized for 128-bit\nSIMD Operations"]
        B3["Improves Inference\nPerformance"]
    end
    
    OL --> AL
    AL --> B1
    AL --> B2
    AL --> B3
```

Sources: [README.md:223-233]()

## 4. Quantization Process

The quantization process in TinyChatEngine converts full-precision model weights to lower-precision formats (INT4 or INT8) with associated scaling factors to preserve model accuracy.

### 4.1 Quantization Workflow

```mermaid
flowchart TD
    Model["Full Precision Model\n(FP32)"] --> Check{"Already\nQuantized?"}
    
    Check -->|"No"| QP["Quantization Process"]
    QP --> Select["Select Quantization Method\n(QM_x86, QM_ARM, QM_CUDA, QM_METAL)"]
    Select --> Process["Process Model Components\n- lm_head\n- embed_tokens\n- layer weights\n- attention matrices"]
    Process --> Quant["Quantized Model\n(INT4 or INT8)"]
    
    Check -->|"Yes"| Quant
    
    Quant --> Deploy["Deploy on Target Device"]
    
    subgraph "Quantization Step Details"
        QS1["Read original weights"]
        QS2["Compute quantization parameters\n(scales, zero-points)"]
        QS3["Quantize weights to lower precision"]
        QS4["Store quantized weights and parameters"]
        
        QS1 --> QS2 --> QS3 --> QS4
    end
    
    Process -.-> QS1
```

Sources: [llm/tools/model_quantizer.py:112-449]()

### 4.2 Model Components Quantized

The quantization process handles different components of the model architecture:

1. **Language Model Head (lm_head)**: The final projection layer that converts hidden states to vocabulary logits
2. **Embedding Layers**: Token embeddings and positional embeddings
3. **Attention Layers**: Query, key, value, and output projections
4. **Feed-Forward Networks**: Gate, up, and down projections in LLaMA-style models or fc1/fc2 in OPT-style models
5. **Layer Normalization**: Parameters for normalization layers

```mermaid
flowchart TD
    subgraph "Model Architecture Components"
        LM["Language Model Head\n(lm_head.bin)"]
        Embed["Embeddings\n(embed_tokens/)"]
        
        subgraph "Transformer Layers"
            Attn["Attention Module"]
            FFN["Feed-Forward Network"]
            LN["Layer Normalization"]
            
            Attn --> |"q_proj\nk_proj\nv_proj\no_proj"| QKV["Query, Key, Value\nOutput Projections"]
            FFN --> |"LLaMA-style"| LFFN["gate_proj\nup_proj\ndown_proj"]
            FFN --> |"OPT-style"| OFFN["fc1\nfc2"]
        end
    end
    
    subgraph "Quantized Outputs"
        QW["weight_int4.bin"]
        QS["scaling_factor_int4.bin"]
        QO["offset_int4.bin"]
        QZ["zero_point_int4.bin"]
    end
    
    LM --> Quant["Quantization\nProcess"]
    Embed --> Quant
    QKV --> Quant
    LFFN --> Quant
    OFFN --> Quant
    LN --> Quant
    
    Quant --> QW
    Quant --> QS
    Quant --> QO
    Quant --> QZ
```

Sources: [llm/tools/model_quantizer.py:162-291](), [llm/tools/model_quantizer.py:301-454]()

## 5. Using the Model Quantizer

TinyChatEngine provides a `model_quantizer.py` script to quantize models to different precision formats for various hardware targets.

### 5.1 Script Usage

```
python tools/model_quantizer.py --model_path <path to model> --method <quantization method> [--output_path <output directory>] [--data_type <fp32|fp16|int8>]
```

Example commands:
```
python tools/model_quantizer.py --model_path models/LLaMA_7B_2_chat --method QM_x86
python tools/model_quantizer.py --model_path FP32/models/OPT_125m --method QM_ARM --output_path INT4
```

Sources: [llm/tools/model_quantizer.py:1-11](), [llm/tools/model_quantizer.py:650-674]()

### 5.2 Supported Models and Quantization Methods

TinyChatEngine supports quantizing various models with different quantization methods depending on the target device.

| Model Family | Supported Sizes | Quantization Methods |
|--------------|-----------------|----------------------|
| LLaMA | 7B, 13B | QM_x86, QM_ARM, QM_CUDA, QM_METAL |
| LLaMA-3 | 8B | QM_x86, QM_ARM, QM_CUDA, QM_METAL |
| CodeLLaMA | 7B, 13B | QM_x86, QM_ARM, QM_CUDA |
| Mistral | 7B | QM_x86, QM_ARM |
| OPT | 125M, 1.3B, 6.7B | QM_x86, QM_ARM |
| LLaVA | 7B, 13B | QM_x86, QM_ARM |
| VILA | 2.7B, 7B, 13B | QM_x86, QM_ARM |
| StarCoder | 15.5B | QM_x86, QM_ARM |

Sources: [llm/tools/model_quantizer.py:120-140](), [README.md:234-500]()

## 6. Model Zoo

TinyChatEngine provides a model zoo with pre-quantized models that can be directly downloaded and used. This eliminates the need to perform quantization manually.

```mermaid
flowchart LR
    User(["User"]) --> DL["Download Script\n(tools/download_model.py)"]
    DL --> MZ[("Model Zoo\nhttps://huggingface.co/\nmit-han-lab/tinychatengine-model-zoo")]
    MZ --> QM{"Select Quantization\nMethod for Device"}
    
    QM -->|"Intel/AMD CPUs"| QMx86["QM_x86"]
    QM -->|"Apple M1/M2, Raspberry Pi"| QMARM["QM_ARM"]
    QM -->|"NVIDIA GPUs"| QMCUDA["QM_CUDA"]
    
    QMx86 --> LM["Quantized Model\n(local storage)"]
    QMARM --> LM
    QMCUDA --> LM
    
    LM --> TC["TinyChatEngine\nInference"]
```

Example command to download a model:
```
python tools/download_model.py --model LLaMA2_7B_chat_awq_int4 --QM QM_ARM
```

Sources: [README.md:237-516]()

## 7. Conclusion

Model quantization is a critical component of TinyChatEngine that enables efficient deployment of large language models on edge devices. By using techniques like SmoothQuant and AWQ, combined with device-specific optimizations, TinyChatEngine achieves significant model compression while maintaining acceptable inference quality.

The quantization process is highly customizable, supporting various model architectures and hardware targets. For most users, the pre-quantized models available in the model zoo provide the simplest path to deploying models on edge devices.

For advanced users who need to quantize custom models, the `model_quantizer.py` script provides a flexible tool to convert full-precision models to optimized low-precision formats targeting specific hardware platforms.

---

