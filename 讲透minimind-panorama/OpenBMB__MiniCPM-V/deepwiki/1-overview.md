<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/MiniCPM-V · page 1 Overview · fetched 2026-11-26 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/minicpm-o-45-framework.pdf](assets/minicpm-o-45-framework.pdf)
- [assets/minicpm-o-45-framework.png](assets/minicpm-o-45-framework.png)
- [assets/minicpm-o-45-radar.png](assets/minicpm-o-45-radar.png)
- [assets/minicpm-v-4dot5-framework.png](assets/minicpm-v-4dot5-framework.png)
- [assets/minicpm_o_45_main_exp_table.png](assets/minicpm_o_45_main_exp_table.png)
- [assets/minicpm_v_and_minicpm_o_title.png](assets/minicpm_v_and_minicpm_o_title.png)
- [assets/minicpmv4_5/MiniCPM-V 4.5-8.26_img.jpeg](assets/minicpmv4_5/MiniCPM-V 4.5-8.26_img.jpeg)
- [assets/minicpmv4_5/en_case1.png](assets/minicpmv4_5/en_case1.png)
- [assets/minicpmv4_5/en_case2.png](assets/minicpmv4_5/en_case2.png)
- [assets/minicpmv4_5/en_case3.jpeg](assets/minicpmv4_5/en_case3.jpeg)
- [assets/radar_minicpm_v45.png](assets/radar_minicpm_v45.png)
- [docs/api.md](docs/api.md)
- [docs/minicpm_v4dot5_en.md](docs/minicpm_v4dot5_en.md)
- [docs/minicpm_v4dot5_zh.md](docs/minicpm_v4dot5_zh.md)

</details>



The MiniCPM-V repository provides a series of end-side multimodal large language models (MLLMs) that accept images, videos, text, and audio as inputs and produce text and speech outputs. The repository contains model implementations, training frameworks, inference engines, and deployment tools for research and production use.

The MiniCPM system includes two primary model families:
- **MiniCPM-V**: Vision-language models for image, multi-image, and video understanding.
- **MiniCPM-o**: Omni-modal models that add audio input and speech output capabilities for real-time interaction.

The repository is organized around model implementations (multiple variants), training infrastructure (including LoRA and full parameter fine-tuning), inference engines (transformers, llama.cpp, vLLM, Ollama), and deployment targets (cloud GPUs, mobile devices, CPUs).

Related pages: Training and Fine-tuning ([Training and Fine-tuning](#3)), Deployment and APIs ([Deployment and APIs](#4)), Performance and Benchmarks ([Performance and Benchmarks](#1.3)).

## Repository Structure

The repository is organized into distinct components for models, training, inference, and evaluation.

### Repository Organization

```mermaid
graph TB
    subgraph "Model Definitions"
        V46["openbmb/MiniCPM-V-4.6"] --> V46Arch["Qwen3-1.3B + SigLIP2"]
        V45["openbmb/MiniCPM-V-4.5"] --> V45Arch["Qwen3-8B + SigLIP2-400M"]
        O45["openbmb/MiniCPM-o-4.5"] --> O45Arch["9B Omni-modal Backbone"]
    end
    
    subgraph "Training Code"
        FinetunePath["finetune/"] --> CPMTrainer["CPMTrainer class"]
        FinetunePath --> SupervisedDataset["SupervisedDataset class"]
        LLaMAFactory["LLaMA-Factory integration"] --> FactoryDoc["docs/llamafactory_train_and_infer.md"]
    end
    
    subgraph "Inference Methods"
        AutoModel["AutoModel.from_pretrained"] --> TransformersAPI["model.chat()"]
        LlamaCpp["llama.cpp"] --> GGUF["GGUF format models"]
        VLLMEngine["vLLM"] --> HighThroughput["batch processing"]
        OllamaEngine["Ollama"] --> LocalServe["ollama serve"]
    end
    
    subgraph "Evaluation Scripts"
        EvalPath["vqaeval/"] --> VQAEval["VQA evaluation"]
        EvalPath --> VideoEval["video benchmarks"]
    end
    
    V46 --> FinetunePath
    V45 --> FinetunePath
    O45 --> FinetunePath
    
    CPMTrainer --> AutoModel
    CPMTrainer --> LlamaCpp
    
    AutoModel --> EvalPath
```

**Directory Structure**:
- `finetune/`: Training scripts and dataset processing.
- `vqaeval/`: Evaluation scripts for VQA and document benchmarks.
- `docs/`: Documentation including training guides and API references.

Sources: [README.md:29-35](), [README.md:147-154](), [docs/api.md:1-169]()

### Model Architecture

**MiniCPM-V 4.5/4.6 Data Flow**

```mermaid
graph LR
    ImageInput["Image/Video"] --> VisionEncoder["SigLIP2 Encoder"]
    VisionEncoder --> Resampler["3D-Resampler / LLaVA-UHD v4"]
    Resampler --> LLM["Qwen3 LLM Backbone"]
    TextPrompt["Text Prompt"] --> LLM
    LLM --> TextOutput["Text Response"]
```

**MiniCPM-o 4.5 Omni-modal Flow**

```mermaid
graph TB
    AudioIn["Audio Input"] --> OmniEnc["Omni-modal Encoder"]
    VideoIn["Video Input"] --> OmniEnc
    TextIn["Text Input"] --> OmniEnc
    
    OmniEnc --> FullDuplex["Full-Duplex Processing"]
    
    FullDuplex --> QwenLLM["Omni-LLM Backbone"]
    
    QwenLLM --> TextOut["Text Output"]
    QwenLLM --> SpeechOut["Speech Output"]
```

The **3D-Resampler** in MiniCPM-V 4.5 achieves a 96x compression rate for video tokens, allowing 6 video frames to be jointly compressed into 64 tokens [docs/minicpm_v4dot5_en.md:10-10](). MiniCPM-V 4.6 utilizes **intra-ViT early compression** from LLaVA-UHD v4 to reduce visual encoding cost by over 50% [README.md:32-32](). MiniCPM-o 4.5 supports **full-duplex multimodal live streaming**, enabling the model to see, listen, and speak simultaneously [README.md:34-34]().

Sources: [README.md:32-34](), [docs/minicpm_v4dot5_en.md:10-12](), [docs/minicpm_v4dot5_en.md:29-29]()

## Model Variants

The repository provides multiple model variants with different capabilities and sizes. For details, see [Model Variants and Capabilities](#1.1).

### MiniCPM-V 4.6
**Model ID**: `openbmb/MiniCPM-V-4.6`  
**Parameters**: 1.3B  
The most efficient model in the series, optimized for mobile platforms including iOS, Android, and HarmonyOS. It supports mixed 4x/16x visual token compression [README.md:32-32]().

### MiniCPM-o 4.5
**Model ID**: `openbmb/MiniCPM-o-4_5`  
**Parameters**: 9B  
The most capable omni-modal model, matching Gemini 2.5 Flash in vision, speech, and live streaming capabilities. It features proactive interaction [README.md:34-34]().

### MiniCPM-V 4.5
**Model ID**: `openbmb/MiniCPM-V-4_5`  
**Parameters**: 8B (Qwen3-8B + SigLIP2-400M)  
Focuses on state-of-the-art vision-language capability and efficient long video understanding via a unified 3D-Resampler [docs/minicpm_v4dot5_en.md:5-10]().

### Model Comparison Summary

| Model | Parameters | Primary Modalities | Key Feature |
|-------|-----------|--------------------|-------------|
| **MiniCPM-V 4.6** | 1.3B | Image, Video, Text | Edge-friendly, 1.5x throughput vs Qwen3.5-0.8B |
| **MiniCPM-o 4.5** | 9B | Image, Video, Audio, Text | Full-duplex live streaming, Proactive interaction |
| **MiniCPM-V 4.5** | 8B | Image, Video, Text | 96x video compression, Leading OCR |
| **MiniCPM-V 2.6** | 8B | Image, Video, Text | Multi-image reasoning, 2822 pixels/token |

Sources: [README.md:29-34](), [docs/minicpm_v4dot5_en.md:5-15]()

## Training and Fine-tuning

The repository provides training infrastructure in the `finetune/` directory. For details, see [Training and Fine-tuning](#3).

### Dataset Format
Training data is formatted as JSON/JSONL with conversation structures. The `SupervisedDataset` class handles image preprocessing, slicing, and multi-image support [README_zh.md:62-62]().

### Training Methods
- **LoRA Fine-tuning**: Supported for parameter-efficient adaptation [README_zh.md:69-69]().
- **Full Parameter Training**: Integrated with DeepSpeed ZeRO-2/ZeRO-3 for distributed training.
- **Third-party Frameworks**: Official support in LLaMA-Factory, SWIFT, and Align-Anything [README_zh.md:53-63]().

Sources: [README_zh.md:53-70](), [docs/minicpm_v4dot5_en.md:19-19]()

## Inference and Deployment

The models support multiple backends for high-performance serving. For details, see [Deployment and APIs](#4).

### Deployment Ecosystem
- **Cloud/Server**: Supported by **vLLM**, **SGLang**, and **Transformers** [docs/minicpm_v4dot5_en.md:19-19]().
- **Local/CPU**: Optimized via **llama.cpp** and **Ollama** using GGUF formats [README.md:59-61]().
- **Mobile**: Native iOS, Android, and HarmonyOS deployment with NPU/GPU acceleration [README.md:32-32]().

### Quantization
Models are available in multiple quantized formats to reduce memory footprint:
- **INT4**: Standard GPU quantization.
- **GGUF**: 16 sizes available for llama.cpp.
- **AWQ**: Optimized for vLLM high-throughput serving.

Sources: [README.md:32-34](), [docs/minicpm_v4dot5_en.md:19-19](), [docs/api.md:1-169]()

## Evaluation and Benchmarks

MiniCPM models are evaluated across a wide range of benchmarks. For details, see [Performance and Benchmarks](#1.3).

- **Vision**: MMMU, MMBench, MathVista, MMVet.
- **OCR**: OCRBench (leading performance for 8B models), OmniDocBench.
- **Video**: Video-MME (efficient processing with 3D-Resampler).
- **Omni**: StreamingBench for real-time interaction.

Sources: [docs/minicpm_v4dot5_en.md:8-15](), [README.md:34-34]()

---

