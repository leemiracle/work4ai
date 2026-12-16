<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-01 · page 2 Models · fetched 2026-12-14 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MiniMax-Text-01-Model-Card.md](MiniMax-Text-01-Model-Card.md)
- [MiniMax-VL-01-Model-Card.md](MiniMax-VL-01-Model-Card.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the MiniMax-01 model family, including their architecture, relationships, and general capabilities. It serves as a central reference point for understanding the core models in the repository. For detailed information about specific models, see [MiniMax-Text-01](#2.1) and [MiniMax-VL-01](#2.2). For technical architecture details, see [Technical Architecture](#2.3).

## Model Family Overview

The MiniMax-01 repository contains two primary models:

1. **MiniMax-Text-01**: A text-only large language model with 456 billion total parameters
2. **MiniMax-VL-01**: A multimodal model that extends MiniMax-Text-01 with vision capabilities

### Model Relationship Diagram

```mermaid
flowchart TD
    subgraph "MiniMax-01 Model Family"
        Text["MiniMax-Text-01<br>Text-only LLM<br>456B parameters"]
        VL["MiniMax-VL-01<br>Multimodal LLM<br>Text + Vision capabilities"]
        
        Text -->|"Base for"| VL
    end
    
    subgraph "Core Components"
        LA["Lightning Attention"]
        SA["Softmax Attention"]
        MoE["Mixture-of-Experts<br>32 experts, top-2 routing"]
        RoPE["Rotary Position Embedding"]
        ViT["Vision Transformer<br>303M parameters"]
        MLP["2-layer MLP Projector"]
        
        Text -.->|"Contains"| LA
        Text -.->|"Contains"| SA
        Text -.->|"Contains"| MoE
        Text -.->|"Contains"| RoPE
        
        VL -.->|"Inherits"| LA
        VL -.->|"Inherits"| SA
        VL -.->|"Inherits"| MoE
        VL -.->|"Inherits"| RoPE
        VL -.->|"Adds"| ViT
        VL -.->|"Adds"| MLP
    end
```

Sources: [README.md:46-50](), [MiniMax-Text-01-Model-Card.md:44-46](), [MiniMax-VL-01-Model-Card.md:44-47]()

## Key Specifications

### MiniMax-Text-01

| Feature | Specification |
|---------|---------------|
| Total Parameters | 456B |
| Activated Parameters per Token | 45.9B |
| Number of Layers | 80 |
| Hidden Size | 6144 |
| Attention Heads | 64 |
| Attention Head Dimension | 128 |
| MoE Experts | 32 |
| MoE Expert Hidden Dimension | 9216 |
| MoE Routing Strategy | Top-2 |
| Positional Encoding | RoPE (base frequency: 10,000,000) |
| Vocabulary Size | 200,064 |
| Maximum Context Length | 4 million tokens |

Sources: [README.md:62-74](), [MiniMax-Text-01-Model-Card.md:54-67]()

### MiniMax-VL-01

MiniMax-VL-01 inherits all MiniMax-Text-01 specifications and adds:

| Feature | Specification |
|---------|---------------|
| Vision Transformer Parameters | 303M |
| Vision Transformer Layers | 24 |
| Vision Patch Size | 14 |
| Vision Hidden Size | 1024 |
| Vision FFN Hidden Size | 4096 |
| Vision Attention Heads | 16 |
| Vision Attention Head Dimension | 64 |
| Image Resolution Range | 336×336 to 2016×2016 |

Sources: [README.md:76-83](), [MiniMax-VL-01-Model-Card.md:44-47]()

## Model Architectures

### MiniMax-Text-01 Architecture

```mermaid
flowchart TD
    Input["Text Input"] --> Tokenizer["Tokenizer"]
    Tokenizer --> Embeddings["Token Embeddings"]
    Embeddings --> Transformer["Transformer Stack<br>(80 layers)"]
    
    subgraph "Layer Structure"
        LA1["Lightning Attention"] --> LA2["Lightning Attention"]
        LA2 --> LA3["Lightning Attention"]
        LA3 --> LA4["Lightning Attention"]
        LA4 --> LA5["Lightning Attention"]
        LA5 --> LA6["Lightning Attention"]
        LA6 --> LA7["Lightning Attention"]
        LA7 --> SA["Softmax Attention"]
        
        LA1 & LA2 & LA3 & LA4 & LA5 & LA6 & LA7 & SA -.->|"Uses"| RoPE["Rotary Position<br>Embedding (RoPE)"]
    end
    
    Transformer -->|"Every 8th layer"| SA
    Transformer -->|"Other layers"| LA1
    
    Transformer -->|"Each layer"| FFN["Feed Forward Network<br>(MoE with 32 experts)"]
    
    FFN --> LMHead["Language Model Head"]
    LMHead --> Output["Text Output"]
```

Sources: [README.md:62-74](), [MiniMax-Text-01-Model-Card.md:54-67]()

### MiniMax-VL-01 Architecture

```mermaid
flowchart TD
    InputText["Text Input"] --> Tokenizer["Tokenizer"]
    InputImage["Image Input"] --> ViT["Vision Transformer<br>(303M parameters)"]
    
    subgraph "Dynamic Resolution Processing"
        Image["Input Image"] --> Resize["Dynamic Resizing<br>(336×336 to 2016×2016)"]
        Resize --> Split["Split into Patches"]
        Split --> Thumbnail["Keep 336×336 Thumbnail"]
        Split --> FullRes["Process Full Resolution"]
        Thumbnail & FullRes --> Combine["Combine Representations"]
    end
    
    InputImage --> Dynamic["Dynamic Resolution Processing"]
    
    ViT --> ImageEmbed["Image Embeddings"]
    Tokenizer --> TextEmbed["Text Embeddings"]
    
    ImageEmbed --> MLP["2-layer MLP Projector"]
    MLP --> ProjectedEmbed["Projected Image Embeddings"]
    
    ProjectedEmbed & TextEmbed --> Concat["Combined Embeddings"]
    
    Concat --> LLM["MiniMax-Text-01 LLM"]
    LLM --> Output["Multimodal Output"]
```

Sources: [README.md:49-50](), [MiniMax-VL-01-Model-Card.md:44-47]()

## Model Capabilities

### MiniMax-Text-01

MiniMax-Text-01 is a text-only large language model with exceptional capabilities in natural language understanding and generation. Key capabilities include:

- **Long Context Processing**: Can handle contexts up to 4 million tokens
- **Strong Performance**: Competitive results across academic benchmarks, including reasoning, mathematics, and general knowledge tasks
- **Hybrid Attention**: Combines Lightning Attention with Softmax Attention for efficient processing of long sequences
- **Mixture-of-Experts Architecture**: Uses 32 experts with top-2 routing for efficient parameter usage

### MiniMax-VL-01

MiniMax-VL-01 extends the capabilities of MiniMax-Text-01 to the visual domain. Key capabilities include:

- **Multimodal Understanding**: Can process both text and images to generate relevant responses
- **Dynamic Resolution**: Handles images at various resolutions (336×336 to 2016×2016)
- **High Performance on Visual Tasks**: Strong results on visual question answering, OCR, charts, and document understanding
- **Knowledge Application**: Can apply knowledge to visual contexts for tasks like MMMU (multimodal university-level problems)

## System Integration

The following diagram illustrates how the models integrate with the broader MiniMax-01 system:

```mermaid
flowchart TD
    subgraph "Models"
        Text01["MiniMax-Text-01"]
        VL01["MiniMax-VL-01"]
    end
    
    subgraph "Deployment Options"
        HF["HuggingFace Integration"]
        vLLM["vLLM Deployment"]
        MCP["MiniMax MCP Server"]
    end
    
    subgraph "End User Interfaces"
        Chat["Chatbot Interface"]
        API["Developer API"]
    end
    
    Text01 -->|"Available via"| HF
    Text01 -->|"Optimized for"| vLLM
    VL01 -->|"Available via"| HF
    VL01 -->|"Powers"| MCP
    
    HF --> Chat
    HF --> API
    vLLM --> API
    MCP --> API
```

Sources: [README.md:186-342](), [MiniMax-Text-01-Model-Card.md:145-212](), [MiniMax-VL-01-Model-Card.md:80-165]()

## Performance Benchmarks

The MiniMax models demonstrate competitive performance across a wide range of benchmarks. For detailed evaluation results, see the [Evaluation Results](#4) page.

### Text Model Highlights

- 88.5% on MMLU (Massive Multitask Language Understanding)
- 75.7% on MMLU-Pro
- 77.4% on MATH
- 94.8% on GSM8k
- Strong long-context performance on Needle-in-a-Haystack tests up to 1M tokens

### Vision Model Highlights

- 68.5% on MMMU (Multimodal University-level problems)
- 91.7% on ChartQA
- 96.4% on DocVQA
- 865 points on OCRBench
- 68.6% on MathVista

Sources: [README.md:88-142](), [README.md:163-181](), [MiniMax-Text-01-Model-Card.md:72-142](), [MiniMax-VL-01-Model-Card.md:57-76]()

## Usage Examples

For detailed usage instructions, see:
- [HuggingFace Integration](#3.2) for loading and using the models with the HuggingFace Transformers library
- [vLLM Deployment Guide](#3.1) for deploying MiniMax-Text-01 in production environments

The models are available on HuggingFace Hub at:
- MiniMaxAI/MiniMax-Text-01
- MiniMaxAI/MiniMax-VL-01

Sources: [README.md:186-342](), [MiniMax-Text-01-Model-Card.md:145-212](), [MiniMax-VL-01-Model-Card.md:80-165]()

---

