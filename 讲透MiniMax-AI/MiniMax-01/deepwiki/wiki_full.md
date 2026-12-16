# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MiniMax-Text-01-Model-Card.md](MiniMax-Text-01-Model-Card.md)
- [MiniMax-VL-01-Model-Card.md](MiniMax-VL-01-Model-Card.md)
- [README.md](README.md)

</details>



This page provides a technical introduction to the MiniMax-01 repository, which houses two foundation models: MiniMax-Text-01 and MiniMax-VL-01. The overview explains the key capabilities, architecture, and deployment methods of these models. For detailed information about each specific model, see [MiniMax-Text-01](#2.1) and [MiniMax-VL-01](#2.2), or for deployment instructions, see [Deployment](#3).

## Model Family Overview

MiniMax-01 is a family of large language models consisting of two key models:

1. **MiniMax-Text-01**: A text-only large language model with 456B total parameters (45.9B activated per token)
2. **MiniMax-VL-01**: A multimodal model built on MiniMax-Text-01 that adds vision capabilities

### Model Family Architecture Diagram

```mermaid
graph TD
    subgraph "MiniMax-01 Models"
        TextModel["MiniMax-Text-01"]
        VLModel["MiniMax-VL-01"]
        
        TextModel -->|"Base for"| VLModel
    end
    
    subgraph "Core Components"
        HybridAttn["Hybrid Attention Mechanism"]
        MoE["Mixture-of-Experts (MoE)"]
        RoPE["Rotary Position Embedding"]
        ViT["Vision Transformer (ViT)"]
        MLPProjector["MLP Projector"]
        
        TextModel ---o HybridAttn
        TextModel ---o MoE
        TextModel ---o RoPE
        
        VLModel ---o ViT
        VLModel ---o MLPProjector
        VLModel ---o HybridAttn
        VLModel ---o MoE
        VLModel ---o RoPE
    end
```

Sources: [README.md:47-50](), [README.md:59-75]()

## MiniMax-Text-01

MiniMax-Text-01 is a 456B parameter language model with 45.9B activated parameters per token. It incorporates a hybrid architecture that combines Lightning Attention, Softmax Attention, and Mixture-of-Experts (MoE). The model can handle up to 4 million tokens during inference.

### Key Specifications

| Feature | Specification |
|---------|---------------|
| Total Parameters | 456B |
| Activated Parameters per Token | 45.9B |
| Number of Layers | 80 |
| Attention Heads | 64 |
| Attention Head Dimension | 128 |
| Hidden Size | 6144 |
| Vocab Size | 200,064 |
| MoE Configuration | 32 experts, top-2 routing |
| Expert Hidden Dimension | 9216 |
| Maximum Context Length | 4 million tokens |

Sources: [README.md:59-75](), [MiniMax-Text-01-Model-Card.md:54-67]()

### Architecture Details

```mermaid
graph TD
    subgraph "MiniMax-Text-01 Architecture"
        TextInput["Text Input"] --> TokenEmbed["embed_tokens"]
        TokenEmbed --> Transformer["model.layers[0-79]"]
        Transformer --> LMHead["lm_head"]
        LMHead --> TextOutput["Text Output"]
        
        subgraph "Layer Structure"
            LA1["Lightning Attention × 7"] --> SA["Softmax Attention"]
            SA --> MoELayer["block_sparse_moe<br>(32 experts, top-2 routing)"]
        end
    end
```

Sources: [README.md:59-75](), [MiniMax-Text-01-Model-Card.md:54-67]()

## MiniMax-VL-01

MiniMax-VL-01 is a multimodal model built on top of MiniMax-Text-01, adding vision capabilities through a Vision Transformer (ViT). It uses a "ViT-MLP-LLM" framework with a 303M parameter ViT for visual encoding and a two-layer MLP projector for image adaptation.

### Key Specifications

| Feature | Specification |
|---------|---------------|
| Base LLM | MiniMax-Text-01 |
| Vision Tower Parameters | 303M |
| Vision Tower Layers | 24 |
| Patch Size | 14 |
| Vision Hidden Size | 1024 |
| Vision FFN Hidden Size | 4096 |
| Vision Attention Heads | 16 |
| Vision Attention Head Dimension | 64 |
| Dynamic Resolution Range | 336×336 to 2016×2016 |

Sources: [README.md:76-84](), [MiniMax-VL-01-Model-Card.md:43-47]()

### Architecture Details

```mermaid
graph TD
    subgraph "MiniMax-VL-01 Architecture"
        Input["Image + Text Input"] --> VisTower["vision_tower.vision_model"]
        Input --> TextTower["language_model.model.embed_tokens"]
        
        VisTower --> DynRes["Dynamic Resolution Processor"]
        DynRes --> MLPProj["multi_modal_projector"]
        TextTower --> TokenEmbed["Token Embeddings"]
        
        MLPProj --> Concat["Combined Embeddings"]
        TokenEmbed --> Concat
        
        Concat --> TextLLM["language_model.model.layers"]
        TextLLM --> LMHead["language_model.lm_head"]
        LMHead --> Output["Multimodal Output"]
    end
```

Sources: [README.md:76-84](), [MiniMax-VL-01-Model-Card.md:43-47]()

## Model Performance

Both MiniMax models demonstrate strong performance on various benchmarks:

### MiniMax-Text-01 Performance

| **Benchmark** | **Score** | **Notes** |
|---------------|-----------|-----------|
| MMLU | 88.5% | On par with top models |
| MMLU-Pro | 75.7% | Strong performance |
| LongBench v2 (w/ CoT) | 56.5% | Outperforms many leading models |
| NIAH 1M tokens | 0.910 | Best performance at long contexts |
| C-SimpleQA | 67.4% | Best performer |

Sources: [README.md:92-108](), [MiniMax-Text-01-Model-Card.md:73-91]()

### MiniMax-VL-01 Performance

| **Benchmark** | **Score** | **Notes** |
|---------------|-----------|-----------|
| MMMU | 68.5% | Competitive performance |
| ChartQA | 91.7% | Best performance |
| DocVQA | 96.4% | Near top performance |
| OCRBench | 865 | Best performance |
| M-LongDoc | 32.5% | Strong long document understanding |

Sources: [README.md:163-182](), [MiniMax-VL-01-Model-Card.md:57-75]()

## Deployment Options

The MiniMax models can be deployed through several methods:

```mermaid
flowchart LR
    subgraph "Model Access"
        HF["HuggingFace Hub<br>MiniMaxAI/MiniMax-Text-01<br>MiniMaxAI/MiniMax-VL-01"]
    end
    
    subgraph "Deployment Methods"
        Transformers["HuggingFace Transformers<br>AutoModelForCausalLM<br>AutoTokenizer/AutoProcessor"]
        VLLM["vLLM Server<br>vllm/vllm-openai:v0.7.1"]
    end
    
    subgraph "End User Interfaces"
        APIServer["MiniMax Developer API"]
        Chatbot["Online Chatbot Interface"]
        MCP["MiniMax MCP Server"]
    end
    
    HF --> Transformers
    HF --> VLLM
    
    Transformers --> APIServer
    Transformers --> Chatbot
    VLLM --> APIServer
    VLLM --> MCP
```

Sources: [README.md:186-342](), [README.md:344-354]()

### HuggingFace Integration

Both models are available on the HuggingFace Hub and can be loaded with the Transformers library:

**MiniMax-Text-01 Loading Example:**
```python
from transformers import AutoModelForCausalLM, AutoTokenizer
tokenizer = AutoTokenizer.from_pretrained("MiniMaxAI/MiniMax-Text-01", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("MiniMaxAI/MiniMax-Text-01", trust_remote_code=True)
```

**MiniMax-VL-01 Loading Example:**
```python
from transformers import AutoModelForCausalLM, AutoProcessor
processor = AutoProcessor.from_pretrained("MiniMaxAI/MiniMax-VL-01", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("MiniMaxAI/MiniMax-VL-01", trust_remote_code=True)
```

Sources: [README.md:189-255](), [README.md:258-342]()

### vLLM Deployment

For production deployment, MiniMax-Text-01 can be served using vLLM, which provides:

- High throughput server performance
- Efficient memory management
- Batch request processing capabilities
- Tensor parallelism across multiple GPUs

For detailed deployment instructions, see [vLLM Deployment Guide](#3.1).

Sources: [README.md:344-354]()

## External Resources

MiniMax provides several external resources for using these models:

1. **Online Chatbot**: Available at [chat.minimax.io](https://chat.minimax.io/)
2. **Developer API**: Available at [minimax.io/platform](https://www.minimax.io/platform)
3. **MiniMax MCP Server**: For advanced features like video generation, image generation, speech synthesis, and voice cloning
4. **Research Paper**: [MiniMax-01: Scaling Foundation Models with Lightning Attention](https://arxiv.org/abs/2501.08313)

Sources: [README.md:10-34](), [README.md:369-371]()

## Legal Information

The models are provided under the MiniMax Model License, while code examples are under MIT License. For complete details on permitted uses and restrictions, see the [Licensing and Legal Information](#5) page.

Sources: [README.md:35-42]()

---

# Page: Models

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

# Page: MiniMax-Text-01

# MiniMax-Text-01

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MiniMax-Text-01-Model-Card.md](MiniMax-Text-01-Model-Card.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides technical documentation for the MiniMax-Text-01 large language model, including its architecture, capabilities, performance characteristics, and deployment methods. MiniMax-Text-01 is a 456 billion parameter language model with exceptional long-context capabilities, developed by MiniMax AI.

For information about the multimodal counterpart that builds upon this model, see [MiniMax-VL-01](#2.2).

Sources: [README.md:47-50](), [MiniMax-Text-01-Model-Card.md:44-46]()

## Model Overview

MiniMax-Text-01 is a large language model designed with long-context processing capabilities as a primary focus. The model features a total of 456 billion parameters, with 45.9 billion parameters activated per token due to its sparse architecture. The model combines Lightning Attention, Softmax Attention, and Mixture-of-Experts (MoE) to deliver high performance while maintaining computational efficiency.

### Key Capabilities

- **Context Length**: Trained with a context length of 1 million tokens, capable of handling up to 4 million tokens during inference
- **Advanced Parallel Architecture**: Implements Linear Attention Sequence Parallelism Plus (LASP+), varlen ring attention, and Expert Tensor Parallel (ETP)
- **Comprehensive Performance**: Achieves competitive results across academic benchmarks for general knowledge, reasoning, mathematics, coding, and long-context tasks

### Model Architecture Diagram

```mermaid
flowchart TD
    subgraph "MiniMax-Text-01 Architecture"
        Input["Input Tokens"] --> Embeddings["Token Embeddings"]
        Embeddings --> TransformerBlock["Transformer Blocks (80 layers)"]
        TransformerBlock --> Norm["Final Normalization"]
        Norm --> LMHead["Language Model Head"]
        LMHead --> Output["Output Tokens"]

        subgraph "Transformer Block Details"
            direction LR
            LA1["Lightning Attention 1"] --> LA2["Lightning Attention 2"]
            LA2 --> LA3["Lightning Attention 3"]
            LA3 --> LA4["Lightning Attention 4"]
            LA4 --> LA5["Lightning Attention 5"]
            LA5 --> LA6["Lightning Attention 6"]
            LA6 --> LA7["Lightning Attention 7"]
            LA7 --> SA["Softmax Attention"]
            SA --> MoE["MoE Layer<br>(32 experts, top-2 routing)"]
        end
    end
```

Sources: [README.md:60-74](), [MiniMax-Text-01-Model-Card.md:52-67]()

## Technical Architecture

MiniMax-Text-01 employs a transformer-based architecture with several innovative components that enable its exceptional performance and capabilities.

### Architecture Specifications

| Component | Specification |
|-----------|--------------|
| Total Parameters | 456 billion |
| Activated Parameters per Token | 45.9 billion |
| Number of Layers | 80 |
| Hidden Size | 6144 |
| Vocabulary Size | 200,064 |
| Attention Heads | 64 |
| Attention Head Dimension | 128 |
| Positional Encoding | Rotary Position Embedding (RoPE) with base frequency of 10,000,000 |

### Hybrid Attention Mechanism

The model implements a hybrid attention mechanism where a softmax attention layer is positioned after every 7 lightning attention layers. This design allows the model to balance computational efficiency with attention accuracy.

### Hybrid Attention Flow Diagram

```mermaid
flowchart LR
    Input["Input Embeddings"] --> LA1
    
    subgraph "Lightning Attention Block"
        LA1["Lightning<br>Attention 1"] --> LA2["Lightning<br>Attention 2"]
        LA2 --> LA3["Lightning<br>Attention 3"]
        LA3 --> LA4["Lightning<br>Attention 4"]
        LA4 --> LA5["Lightning<br>Attention 5"]
        LA5 --> LA6["Lightning<br>Attention 6"]
        LA6 --> LA7["Lightning<br>Attention 7"]
    end
    
    LA7 --> SA["Softmax<br>Attention"]
    SA --> MoE["MoE Layer"]
    MoE --> Output["Block Output"]
```

Sources: [README.md:65-66](), [MiniMax-Text-01-Model-Card.md:58-60]()

### Mixture-of-Experts (MoE) Architecture

The MoE layers provide a sparse computation approach that allows the model to scale to 456B parameters while keeping the compute requirements manageable. Each MoE layer includes 32 experts, with only the top-2 experts activated for each token (top-2 routing strategy).

### MoE Layer Diagram

```mermaid
flowchart TD
    Input["Layer Input"] --> Router["Router Network"]
    Router -- "Top-2 Selection" --> ExpertSelection["Expert Selection"]
    
    subgraph "Expert Array (32 total)"
        E1["Expert 1<br>Hidden Dim: 9216"]
        E2["Expert 2<br>Hidden Dim: 9216"]
        E3["Expert 3<br>Hidden Dim: 9216"]
        Emore["..."]
        E32["Expert 32<br>Hidden Dim: 9216"]
    end
    
    ExpertSelection --> E1
    ExpertSelection --> E2
    ExpertSelection -.-> E3
    ExpertSelection -.-> Emore
    ExpertSelection -.-> E32
    
    E1 --> Combiner["Expert Output Combiner"]
    E2 --> Combiner
    E3 -.-> Combiner
    Emore -.-> Combiner
    E32 -.-> Combiner
    
    Combiner --> Output["Layer Output"]
```

Sources: [README.md:67-71](), [MiniMax-Text-01-Model-Card.md:61-64]()

## Performance and Capabilities

MiniMax-Text-01 demonstrates high performance across a wide range of benchmarks, particularly excelling in long-context tasks.

### Core Academic Benchmarks

The model achieves competitive results on standard academic benchmarks, demonstrating strong general capabilities:

| Category | Benchmark | MiniMax-Text-01 Score |
|----------|-----------|----------------------|
| General | MMLU* | 88.5 |
| General | MMLU-Pro* | 75.7 |
| General | C-SimpleQA | 67.4 (best) |
| General | IFEval (avg) | 89.1 |
| General | Arena-Hard | 89.1 |
| Reasoning | GPQA* (diamond) | 54.4 |
| Reasoning | DROP* (F1) | 87.8 |
| Mathematics | GSM8k* | 94.8 |
| Mathematics | MATH* | 77.4 |
| Coding | MBPP+ | 71.7 |
| Coding | HumanEval | 86.9 |

*Evaluated using 0-shot Chain-of-Thought

Sources: [README.md:88-108](), [MiniMax-Text-01-Model-Card.md:71-92]()

### Long-Context Performance

MiniMax-Text-01 particularly excels in long-context tasks, showing strong performance up to 1 million tokens on benchmarks like the 4M Needle In A Haystack test:

| Model | 128k | 256k | 512k | 1M |
|-------|------|------|------|----|
| MiniMax-Text-01 | 0.947 (best) | 0.945 (best) | 0.928 (best) | 0.910 (best) |

The model also outperforms many competitors on LongBench v2, especially in the long-context category:

| Model | Overall | Long |
|-------|---------|------|
| MiniMax-Text-01 (w/ CoT) | 56.5 (best) | 47.2 (best) |
| MiniMax-Text-01 (w/o CoT) | 52.9 (best) | 43.5 |

Sources: [README.md:111-142](), [MiniMax-Text-01-Model-Card.md:94-142]()

## Usage and Deployment

MiniMax-Text-01 can be accessed and deployed through multiple approaches, with different options suitable for different use cases.

### Deployment Flow Diagram

```mermaid
flowchart TD
    subgraph "Model Source"
        HF["HuggingFace Hub<br>MiniMaxAI/MiniMax-Text-01"]
    end
    
    subgraph "Deployment Options"
        HFLocal["Local HuggingFace<br>Deployment"]
        vLLMDeploy["vLLM Production<br>Deployment"]
    end
    
    subgraph "Hardware Configuration"
        MultiGPU["Multi-GPU Deployment<br>(8x GPUs recommended)"]
        Quantization["Int8 Quantization<br>for efficiency"]
    end
    
    subgraph "Access Methods"
        DirectAPI["Direct Model<br>Inference"]
        ChatAPI["Chat Interface<br>via API"]
    end
    
    HF --> HFLocal
    HF --> vLLMDeploy
    
    HFLocal --> MultiGPU
    vLLMDeploy --> MultiGPU
    MultiGPU --> Quantization
    
    HFLocal --> DirectAPI
    vLLMDeploy --> DirectAPI
    vLLMDeploy --> ChatAPI
```

Sources: [README.md:186-255](), [MiniMax-Text-01-Model-Card.md:145-213]()

### HuggingFace Integration

The model can be loaded using the HuggingFace Transformers library. For optimal performance, it's recommended to:

1. Use int8 quantization to reduce memory requirements
2. Distribute the model across multiple GPUs (8 GPUs recommended)
3. Configure appropriate generation parameters

Below is a reference to the standard loading pattern from the documentation:

Sources: [README.md:189-212](), [MiniMax-Text-01-Model-Card.md:147-212]()

### vLLM Production Deployment

For production use, deploying with vLLM is recommended for improved throughput and efficiency. vLLM offers:

- Outstanding service throughput performance
- Efficient memory management
- Batch request processing capabilities
- Optimized underlying performance

A detailed vLLM deployment guide is available in the repository's documentation.

Sources: [README.md:344-353]()

## Hardware Requirements

To effectively run MiniMax-Text-01, the following hardware configuration is recommended:

- **GPUs**: 8x NVIDIA H800/H20 GPUs or equivalent for optimal performance
- **Memory**: Sufficient GPU memory to accommodate model parameters (with quantization)
- **Storage**: At least 250GB of free storage for model weights and temporary files

With quantization techniques applied (int8 recommended), the memory requirements can be significantly reduced while maintaining performance.

### Distributed Deployment Diagram

```mermaid
flowchart TD
    Input["Model Input"] --> Tokenizer["Tokenizer"]
    Tokenizer --> DistributedModel["Distributed Model Layers"]
    
    subgraph "GPU Distribution (device_map)"
        GPU0["GPU 0<br>- Embeddings<br>- Layers 0-9"]
        GPU1["GPU 1<br>- Layers 10-19"]
        GPU2["GPU 2<br>- Layers 20-29"]
        GPU3["GPU 3<br>- Layers 30-39"]
        GPU4["GPU 4<br>- Layers 40-49"]
        GPU5["GPU 5<br>- Layers 50-59"]
        GPU6["GPU 6<br>- Layers 60-69"]
        GPU7["GPU 7<br>- Layers 70-79<br>- Final Norm<br>- LM Head"]
    end
    
    DistributedModel --> GPU0
    DistributedModel --> GPU1
    DistributedModel --> GPU2
    DistributedModel --> GPU3
    DistributedModel --> GPU4
    DistributedModel --> GPU5
    DistributedModel --> GPU6
    DistributedModel --> GPU7
    
    GPU7 --> Output["Model Output"]
```

Sources: [README.md:205-216](), [MiniMax-Text-01-Model-Card.md:163-174]()

## Related Resources

- **Model Access**: Available on [HuggingFace Hub](https://huggingface.co/MiniMaxAI/MiniMax-Text-01)
- **Chat Interface**: [MiniMax Chat](https://chat.minimax.io/)
- **Developer API**: [MiniMax Platform](https://www.minimax.io/platform)
- **Paper**: [MiniMax-01: Scaling Foundation Models with Lightning Attention](https://arxiv.org/abs/2501.08313)
- **Related Models**: [MiniMax-VL-01](#2.2) (multimodal version building on MiniMax-Text-01)

Sources: [README.md:10-32](), [MiniMax-Text-01-Model-Card.md:10-30]()

---

# Page: MiniMax-VL-01

# MiniMax-VL-01

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MiniMax-VL-01-Model-Card.md](MiniMax-VL-01-Model-Card.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides comprehensive technical documentation for MiniMax-VL-01, a multimodal large language model that extends the capabilities of MiniMax-Text-01 with vision processing abilities. This page covers the model's architecture, visual processing capabilities, technical specifications, integration methods, and performance benchmarks. For information about the base text model, see [MiniMax-Text-01](#2.1).

Sources: [README.md:46-50](), [MiniMax-VL-01-Model-Card.md:41-47]()

## 1. Overview

MiniMax-VL-01 is a multimodal large language model built on top of the MiniMax-Text-01 model. It adopts a "ViT-MLP-LLM" framework, combining a Vision Transformer (ViT) for image encoding, a two-layer MLP projector for modality adaptation, and the MiniMax-Text-01 as the base language model. This architecture enables the model to process both text and images, allowing for a wide range of multimodal applications including image description, visual question answering, document understanding, and multimodal reasoning.

A key feature of MiniMax-VL-01 is its dynamic resolution mechanism, which processes images at different scales ranging from 336×336 to 2016×2016 pixels, enabling effective handling of images with varying detail requirements.

### Model Architecture Overview

```mermaid
flowchart TD
    subgraph "MiniMax-VL-01"
        direction TB
        
        subgraph "Input Processing"
            Image["Image Input"]
            Text["Text Input"]
        end
        
        subgraph "Vision Tower"
            ViT["Vision Transformer (ViT)
            303M parameters
            24 layers"]
            DynRes["Dynamic Resolution
            336×336 - 2016×2016"]
        end
        
        subgraph "Projector"
            MLP["2-layer MLP Projector"]
        end
        
        subgraph "Language Model"
            LLM["MiniMax-Text-01
            456B parameters total
            45.9B activated per token"]
        end
        
        subgraph "Output"
            Response["Multimodal Response"]
        end
        
        Image --> DynRes
        DynRes --> ViT
        ViT --> MLP
        Text --> LLM
        MLP --> LLM
        LLM --> Response
    end
```

Sources: [README.md:59-84](), [MiniMax-VL-01-Model-Card.md:43-47]()

## 2. Technical Architecture

MiniMax-VL-01 integrates three main components into a cohesive multimodal system: a vision encoder, a modality adapter, and a language model. Each component has a specific role in processing multimodal inputs.

### 2.1 Vision Tower

The vision processing component uses a Vision Transformer (ViT) with the following specifications:
- Total Parameters: 303 million
- Number of layers: 24
- Patch size: 14 pixels
- Hidden size: 1024
- FFN hidden size: 4096
- Number of attention heads: 16
- Attention head dimension: 64

The ViT processes images by dividing them into non-overlapping patches and encoding each patch using transformer-based attention mechanisms.

### 2.2 Dynamic Resolution Mechanism

One of the most distinctive features of MiniMax-VL-01 is its dynamic resolution capability. This system enables the model to process images at varying scales while maintaining efficiency.

```mermaid
flowchart TD
    subgraph "Dynamic Resolution Processing"
        direction TB
        
        InputImage["Original Input Image"]
        
        subgraph "Multi-resolution Processing"
            Thumbnail["Thumbnail
            336×336 pixels"]
            
            HighRes["High-resolution Image
            Up to 2016×2016 pixels"]
        end
        
        subgraph "Patch Processing"
            ThumbPatch["Thumbnail Patches"]
            HighResPatch["High-res Patches
            Non-overlapping"]
        end
        
        subgraph "Encoding"
            ThumbEnc["Thumbnail Encoding"]
            HighResEnc["High-res Encoding"]
            CombinedRep["Combined Image
            Representation"]
        end
        
        InputImage --> Thumbnail
        InputImage --> HighRes
        
        Thumbnail --> ThumbPatch
        HighRes --> HighResPatch
        
        ThumbPatch --> ThumbEnc
        HighResPatch --> HighResEnc
        
        ThumbEnc --> CombinedRep
        HighResEnc --> CombinedRep
        
        CombinedRep --> MLPProjector["MLP Projector"]
    end
```

The process works as follows:
1. Input images are converted to both a thumbnail (336×336) and a higher-resolution version (up to 2016×2016)
2. Images are split into non-overlapping patches of the same size
3. Both the thumbnail patches and high-resolution patches are encoded separately
4. The encodings are combined to form a complete image representation
5. This representation is then projected into the language model's embedding space

This approach allows the model to effectively process both low-level overview information and high-resolution details.

Sources: [README.md:76-84](), [MiniMax-VL-01-Model-Card.md:44-46]()

### 2.3 Modality Adaptation

The two-layer MLP projector serves as the bridge between the visual and textual domains. It projects the visual representations from the Vision Tower into the embedding space of the language model, allowing for seamless integration of visual information into text generation.

### 2.4 Language Model Integration

MiniMax-VL-01 utilizes the MiniMax-Text-01 model as its language component. The language model has the following specifications:
- Total Parameters: 456 billion
- Activated Parameters per Token: 45.9 billion
- Number of Layers: 80
- Hybrid Attention Mechanism: 1 softmax attention for every 7 lightning attention layers
- Attention heads: 64 heads of dimension 128
- Mixture of Experts: 32 experts with hidden dimension 9216 and top-2 routing
- Hidden size: 6144

For detailed information about the base language model, see the [MiniMax-Text-01](#2.1) documentation.

Sources: [README.md:59-75]()

## 3. Integration and Usage

### 3.1 Model Loading and Setup

MiniMax-VL-01 can be loaded using the HuggingFace Transformers library. The model requires careful setup due to its size and multi-component nature. The key classes and functions used are:
- `AutoModelForCausalLM` - For loading the complete model
- `AutoProcessor` - For handling both text and image preprocessing
- `QuantoConfig` - For quantization settings to reduce memory requirements

```mermaid
flowchart LR
    subgraph "MiniMax-VL-01 Code Integration"
        direction TB
        
        subgraph "Required Libraries"
            Transformers["transformers"]
            Torch["torch"]
            PIL["PIL"]
            JSON["json"]
        end
        
        subgraph "Model Loading Flow"
            Config["AutoConfig.from_pretrained()"]
            QuantConfig["QuantoConfig"]
            Processor["AutoProcessor.from_pretrained()"]
            Model["AutoModelForCausalLM.from_pretrained()"]
        end
        
        subgraph "Input Processing"
            ImgLoad["Image.open()"]
            InputPrep["processor()"]
            Template["apply_chat_template()"]
        end
        
        subgraph "Generation"
            GenConfig["GenerationConfig"]
            Generate["model.generate()"]
            Decode["tokenizer.batch_decode()"]
        end
        
        Transformers --> Config
        Transformers --> QuantConfig
        Transformers --> Processor
        Transformers --> Model
        Transformers --> GenConfig
        
        PIL --> ImgLoad
        JSON --> DeviceMap["Device Mapping"]
        
        Config --> QuantConfig
        Config --> DeviceMap
        
        DeviceMap --> Model
        QuantConfig --> Model
        
        ImgLoad --> InputPrep
        Template --> InputPrep
        
        Processor --> InputPrep
        Processor --> Template
        
        InputPrep --> Generate
        Model --> Generate
        GenConfig --> Generate
        
        Generate --> Decode
        Processor --> Decode
    end
```

The integration involves several key steps:
1. Loading the model configuration
2. Setting up quantization to manage memory usage
3. Creating a device mapping for multi-GPU deployment
4. Loading the processor for handling inputs
5. Processing images and text into model inputs
6. Loading the model with appropriate settings
7. Generating outputs using the loaded model

Sources: [MiniMax-VL-01-Model-Card.md:80-166](), [README.md:256-342]()

### 3.2 Device Mapping

For efficient deployment, MiniMax-VL-01 supports distribution across multiple GPUs. The recommended approach is:
- Place vision components on the first GPU (`cuda:0`)
- Distribute language model layers evenly across available GPUs
- Place final normalization and LM head on the last GPU

The example code in the repository demonstrates how to create this mapping using the `device_map` parameter when loading the model.

Sources: [MiniMax-VL-01-Model-Card.md:105-129](), [README.md:282-305]()

### 3.3 Quantization Configuration

To reduce memory requirements, the model supports quantization with specific exclusions for components that are sensitive to quantization. The recommended approach is int8 quantization for weights while excluding:
- Vision tower components
- Embedding matrices 
- Mixture of Experts routing components

This is implemented through the `QuantoConfig` class from the Transformers library.

Sources: [MiniMax-VL-01-Model-Card.md:92-103](), [README.md:269-279]()

### 3.4 Input Processing

Input processing for MiniMax-VL-01 involves:
1. Loading images with PIL
2. Creating a properly formatted chat template with both image and text content
3. Processing the inputs through the model's processor
4. Converting to the appropriate device and dtype (typically bfloat16)

The processor handles both tokenization of text and processing of images into the format expected by the model.

Sources: [MiniMax-VL-01-Model-Card.md:132-142](), [README.md:309-318]()

## 4. Performance and Benchmarks

MiniMax-VL-01 has been evaluated on various multimodal benchmarks, demonstrating strong performance across different categories:

### 4.1 Knowledge Benchmarks
- MMMU: 68.5% (0-shot CoT)
- MMMU-Pro: 52.7% (0-shot CoT)

### 4.2 Visual Question Answering
- ChartQA: 91.7% (0-shot CoT, relaxed scoring)
- DocVQA: 96.4% (0-shot CoT)
- OCRBench: 865 points

### 4.3 Mathematics and Sciences
- AI2D: 83.3% (0-shot CoT)
- MathVista: 68.6% (0-shot CoT)
- OlympiadBench: 24.2% (full evaluation)

### 4.4 Long Context Processing
- M-LongDoc: 32.5% accuracy

### 4.5 Comprehensive Benchmarks
- MEGA-Bench: 47.4% (macro average)
- In-house Benchmark: 56.6%

The model shows particularly strong performance in document understanding and chart analysis tasks, with state-of-the-art results on ChartQA and OCRBench.

| Task Category | Performance Highlights |
|---------------|------------------------|
| Knowledge     | Strong performance on multimodal knowledge benchmarks |
| Visual Q&A    | State-of-the-art on ChartQA (91.7%) and OCRBench (865) |
| Math & Science| Competitive on AI2D (83.3%) and MathVista (68.6%) |
| Long Context  | Strong performance on M-LongDoc (32.5%) |

Sources: [README.md:161-181](), [MiniMax-VL-01-Model-Card.md:57-75]()

## 5. Technical Specifications

### 5.1 Vision Tower Specifications
- Architecture: Vision Transformer (ViT)
- Parameters: 303 million
- Layers: 24
- Patch size: 14 pixels
- Hidden size: 1024
- FFN hidden size: 4096
- Attention heads: 16
- Head dimension: 64

### 5.2 Language Model Specifications
- Architecture: MiniMax-Text-01
- Total parameters: 456 billion
- Activated parameters per token: 45.9 billion
- Layers: 80 transformer layers
- Hybrid attention: 1 softmax attention after every 7 lightning attention layers
- Attention heads: 64 heads of dimension 128
- Mixture of Experts: 32 experts, hidden dimension 9216, top-2 routing
- Hidden size: 6144
- Vocabulary size: 200,064
- Position encoding: Rotary Position Embedding (RoPE)

### 5.3 Hardware Requirements
- Recommended: 8x H800/H20 GPUs or equivalent
- Minimum: Multiple high-memory GPUs with at least 40GB VRAM per GPU
- Deployment optimizations: Tensor Parallelism, Quantization

### 5.4 Software Requirements
- Python 3.8 or higher
- PyTorch 2.0 or higher
- Transformers library (latest version)
- At least 64GB system RAM

Sources: [README.md:59-84](), [MiniMax-VL-01-Model-Card.md:57-75]()

## 6. Conclusion

MiniMax-VL-01 represents a powerful multimodal model that combines the strong language capabilities of MiniMax-Text-01 with advanced vision processing features. Its innovative dynamic resolution mechanism allows for effective processing of images at different scales, while the ViT-MLP-LLM architecture provides a strong foundation for multimodal reasoning.

The model demonstrates competitive performance across a wide range of benchmarks, particularly excelling in document understanding, chart analysis, and multimodal knowledge tasks. With proper hardware and configuration, it can be deployed for various multimodal applications requiring complex reasoning about visual and textual content.

Sources: [README.md:47-50](), [MiniMax-VL-01-Model-Card.md:43-47]()

---

# Page: Technical Architecture

# Technical Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MiniMax-Text-01-Model-Card.md](MiniMax-Text-01-Model-Card.md)
- [MiniMax-VL-01-Model-Card.md](MiniMax-VL-01-Model-Card.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the architectural components that power the MiniMax-01 model family. It focuses on the internal design, key mechanisms, and technical implementations that enable the capabilities of both MiniMax-Text-01 and MiniMax-VL-01 models. For detailed information about individual model capabilities, see [MiniMax-Text-01](#2.1) and [MiniMax-VL-01](#2.2). For deployment methods, see [Deployment](#3).

## High-Level Architecture Overview

MiniMax-01 consists of two main models: MiniMax-Text-01 (text-only) and MiniMax-VL-01 (multimodal). MiniMax-Text-01 serves as the foundation for MiniMax-VL-01, which extends the text capabilities with visual processing abilities.

```mermaid
flowchart TB
    subgraph "MiniMax-01 Model Family"
        direction TB
        TextModel["MiniMax-Text-01
        - 456B total parameters
        - 45.9B activated per token"]
        
        VLModel["MiniMax-VL-01
        - Text + Vision model
        - Extends MiniMax-Text-01"]
        
        TextModel -->|"Foundation for"| VLModel
    end
    
    subgraph "Core Architectural Components"
        direction LR
        HybridAttention["Hybrid Attention Mechanism
        - Lightning Attention (7/8 layers)
        - Softmax Attention (1/8 layers)"]
        
        MoE["Mixture-of-Experts (MoE)
        - 32 experts
        - Top-2 routing
        - Expert dim: 9216"]
        
        RoPE["Rotary Position Embedding
        - Base freq: 10,000,000
        - Applied to half of attention dim"]
        
        ViT["Vision Transformer
        - 303M parameters
        - 24 layers"]
        
        DynamicRes["Dynamic Resolution
        - 336×336 to 2016×2016
        - Non-overlapping patches"]
        
        MLPProj["MLP Projector
        - 2-layer
        - Vision->Text projection"]
    end
    
    TextModel --- HybridAttention
    TextModel --- MoE
    TextModel --- RoPE
    
    VLModel --- ViT
    VLModel --- DynamicRes
    VLModel --- MLPProj
```

Sources: [README.md:45-50](), [README.md:59-75](), [README.md:76-83]()

## MiniMax-Text-01 Architecture

MiniMax-Text-01 is a large language model with 456 billion total parameters and 45.9 billion parameters activated per token. Its key architectural features include a hybrid attention mechanism, Mixture-of-Experts, and advanced positional embeddings.

### Core Specifications

| Component | Specification |
|-----------|---------------|
| Total Parameters | 456 billion |
| Activated Parameters per Token | 45.9 billion |
| Number of Layers | 80 |
| Hidden Size | 6144 |
| Vocabulary Size | 200,064 |
| Attention Heads | 64 |
| Attention Head Dimension | 128 |
| Positional Encoding | Rotary Position Embedding (RoPE) |
| RoPE Base Frequency | 10,000,000 |
| Maximum Context Length (Training) | 1 million tokens |
| Maximum Context Length (Inference) | 4 million tokens |

Sources: [README.md:59-75](), [MiniMax-Text-01-Model-Card.md:54-67]()

### Hybrid Attention Mechanism

The model uses a distinctive hybrid attention design that combines linear (Lightning) attention with traditional softmax attention:

```mermaid
flowchart TB
    Input["Input Embeddings"] --> L1
    
    subgraph "Hybrid Attention Pattern (8-layer cycle)"
        direction TB
        L1["Lightning Attention 1"] --> L2["Lightning Attention 2"]
        L2 --> L3["Lightning Attention 3"]
        L3 --> L4["Lightning Attention 4"]
        L4 --> L5["Lightning Attention 5"]
        L5 --> L6["Lightning Attention 6"]
        L6 --> L7["Lightning Attention 7"]
        L7 --> S1["Softmax Attention"]
        S1 -..-> L1
    end
    
    S1 --> Output["Layer Output"]
```

In this architecture, one softmax attention layer follows every seven lightning attention layers. This hybrid approach offers a balance between the computational efficiency of linear attention and the expressive power of softmax attention.

The Lightning Attention mechanism enables efficient processing of long sequences, which contributes to the model's ability to handle contexts of up to 4 million tokens during inference.

Sources: [README.md:65-66](), [MiniMax-Text-01-Model-Card.md:58-59]()

### Mixture-of-Experts (MoE)

The MoE component significantly contributes to the model's parameter efficiency:

```mermaid
flowchart LR
    Input["Input Hidden States"] --> Router["Router Network"]
    Router --> |"Top-2 Selection"| ExpertSelection["Expert Selection"]
    
    subgraph "32 Experts"
        E1["Expert 1"]
        E2["Expert 2"]
        E3["Expert 3"]
        E32["Expert 32"]
        E3 -.- E32
    end
    
    ExpertSelection --> |"Selects 2 experts per token"| E1
    ExpertSelection --> |"Selects 2 experts per token"| E2
    ExpertSelection --> |"Selects 2 experts per token"| E3
    ExpertSelection --> |"Selects 2 experts per token"| E32
    
    E1 --> Combiner["Output Combiner"]
    E2 --> Combiner
    E3 --> Combiner
    E32 --> Combiner
    
    Combiner --> Output["Output Hidden States"]
```

Each expert is a feed-forward network with a hidden dimension of 9216. The router network selects the top-2 experts for each token, which are then weighted and combined. This architecture enables the 456B total parameter count while only activating 45.9B parameters per token, significantly improving computational efficiency.

Sources: [README.md:67-71](), [MiniMax-Text-01-Model-Card.md:60-64]()

### Complete Layer Architecture

Each layer in MiniMax-Text-01 follows this structure:

```mermaid
flowchart TB
    Input["Layer Input"] --> Norm1["Layer Normalization"]
    Norm1 --> Attention["Attention Block
    (Lightning or Softmax)"]
    Attention --> Add1["Residual Connection"]
    Input --> Add1
    
    Add1 --> Norm2["Layer Normalization"]
    Norm2 --> MoE["MoE Block
    (32 experts, top-2 routing)"]
    MoE --> Add2["Residual Connection"]
    Add1 --> Add2
    
    Add2 --> Output["Layer Output"]
```

The model consists of 80 such layers, arranged with the hybrid attention pattern described earlier.

Sources: [README.md:59-75]()

## MiniMax-VL-01 Architecture

MiniMax-VL-01 extends MiniMax-Text-01 with vision capabilities through a modular design that integrates a Vision Transformer with the text model.

### Vision Transformer Specifications

| Component | Specification |
|-----------|---------------|
| Total Parameters | 303 million |
| Number of Layers | 24 |
| Patch Size | 14 |
| Hidden Size | 1024 |
| FFN Hidden Size | 4096 |
| Number of Heads | 16 |
| Attention Head Dimension | 64 |

Sources: [README.md:76-83](), [MiniMax-VL-01-Model-Card.md:43-47]()

### Vision-Language Integration

The integration between vision and language components follows the "ViT-MLP-LLM" architecture:

```mermaid
flowchart TB
    subgraph "Input Processing"
        TextInput["Text Input"] --> TextEmbed["Text Embeddings"]
        ImageInput["Image Input"] --> DynamicResize["Dynamic Resolution"]
    end
    
    subgraph "Vision Processing"
        DynamicResize --> ThumbnailPath["336×336 Thumbnail Path"]
        DynamicResize --> FullResPath["Full Resolution Path (up to 2016×2016)"]
        
        ThumbnailPath --> ViT1["Vision Transformer (Thumbnail)"]
        FullResPath --> Patches["Non-overlapping Patches"]
        Patches --> ViT2["Vision Transformer (Patches)"]
        
        ViT1 --> VisionFeatures1["Thumbnail Features"]
        ViT2 --> VisionFeatures2["Patch Features"]
        
        VisionFeatures1 --> VisionCombiner["Combined Vision Features"]
        VisionFeatures2 --> VisionCombiner
    end
    
    VisionCombiner --> MLPProjector["2-layer MLP Projector"]
    TextEmbed --> Concatenate["Combined Embeddings"]
    MLPProjector --> Concatenate
    
    Concatenate --> LanguageModel["MiniMax-Text-01 LLM"]
    LanguageModel --> Output["Multimodal Output"]
```

Sources: [README.md:49-50](), [MiniMax-VL-01-Model-Card.md:43-47]()

### Dynamic Resolution Mechanism

One of the distinctive features of MiniMax-VL-01 is its dynamic resolution processing:

```mermaid
flowchart LR
    Input["Input Image"] --> Thumbnail["Create 336×336 Thumbnail"]
    Input --> ResolutionAnalysis["Analyze Image Content"]
    
    ResolutionAnalysis --> ResolutionSelect["Select Optimal Resolution
    (336×336 to 2016×2016)"]
    
    ResolutionSelect --> Resize["Resize Image"]
    Resize --> Split["Split into Non-overlapping Patches"]
    
    Thumbnail --> ViTThumbnail["Process Thumbnail with ViT"]
    Split --> ViTPatch["Process Patches with ViT"]
    
    ViTThumbnail --> TFeatures["Thumbnail Features"]
    ViTPatch --> PFeatures["Patch Features"]
    
    TFeatures --> Combine["Combine Features"]
    PFeatures --> Combine
    
    Combine --> Project["MLP Projection to LLM Space"]
```

This dynamic resolution approach allows MiniMax-VL-01 to effectively process both low and high-resolution images, adjusting the level of detail based on the content while maintaining computational efficiency.

Sources: [MiniMax-VL-01-Model-Card.md:44-46]()

## Advanced Architectural Optimizations

The MiniMax-01 model family incorporates several advanced techniques to optimize performance:

### Linear Attention Sequence Parallelism Plus (LASP+)

```mermaid
flowchart TB
    subgraph "LASP+ Optimization"
        Input["Input Sequence"] --> Split["Split Sequence by Length"]
        Split --> Parallel["Parallel Processing"]
        
        subgraph "Parallel Processing"
            P1["Processor 1"] 
            P2["Processor 2"]
            P3["Processor 3"]
            P4["Processor N"]
            P3 -.- P4
        end
        
        Parallel --> Combine["Combine Results"]
    end
```

### Varlen Ring Attention

```mermaid
flowchart TB
    subgraph "Varlen Ring Attention"
        Input["Input Sequence"] --> SplitVar["Split by Variable Lengths"]
        
        SplitVar --> Ring["Ring Communication Pattern"]
        
        subgraph "Ring Communication"
            direction LR
            D1["Device 1"] --> D2["Device 2"]
            D2 --> D3["Device 3"]
            D3 --> D4["Device N"]
            D4 --> D1
        end
        
        Ring --> Merge["Merge Results"]
    end
```

### Expert Tensor Parallel (ETP)

```mermaid
flowchart LR
    subgraph "Expert Tensor Parallel"
        Input["Input"] --> Router["Router Network"]
        
        Router --> |"Expert Distribution"| ParallelExperts
        
        subgraph "ParallelExperts"
            direction TB
            Device1["Device 1: Experts 1-8"]
            Device2["Device 2: Experts 9-16"]
            Device3["Device 3: Experts 17-24"]
            Device4["Device 4: Experts 25-32"]
        end
        
        ParallelExperts --> Gather["Gather Results"]
        Gather --> Output["Output"]
    end
```

These optimization techniques enable the efficient training and inference for the massive models, particularly for handling extremely long contexts up to 4 million tokens.

Sources: [README.md:47-48]()

## Conclusion

The MiniMax-01 family represents a sophisticated approach to large language model architecture, combining efficient attention mechanisms, parameter-efficient MoE designs, and vision-language integration. The technical innovations in both MiniMax-Text-01 and MiniMax-VL-01 contribute to their strong performance across a wide range of benchmarks while enabling efficient processing of extremely long contexts and high-resolution images.

For information on how to deploy these models, please refer to the [Deployment](#3) page, which covers both vLLM and HuggingFace integration methods.

Sources: [README.md:45-50](), [README.md:59-75](), [README.md:76-83]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/vllm_deployment_guild.md](docs/vllm_deployment_guild.md)
- [docs/vllm_deployment_guild_cn.md](docs/vllm_deployment_guild_cn.md)

</details>



This page provides an overview of deployment options and considerations for MiniMax models. It covers the main deployment methods, hardware requirements, and configuration settings to effectively deploy both MiniMax-Text-01 and MiniMax-VL-01 models.

For detailed step-by-step instructions on vLLM deployment, see [vLLM Deployment Guide](#3.1). For information on integrating the models with HuggingFace, see [HuggingFace Integration](#3.2).

## Deployment Options Overview

MiniMax models can be deployed using two main approaches:

1. **vLLM Deployment (Recommended for Production)**: Optimized for high throughput and efficient memory management, ideal for production environments
2. **HuggingFace Integration**: More flexible solution with lower setup complexity, suitable for experimentation and development

```mermaid
flowchart LR
    subgraph "Deployment Methods"
        vLLM["vLLM Deployment"]
        HF["HuggingFace Integration"]
    end
    
    subgraph "Models"
        Text01["MiniMax-Text-01\n456B parameters"]
        VL01["MiniMax-VL-01\nMultimodal model"]
    end
    
    subgraph "Use Cases"
        Production["Production Serving\n- High throughput\n- Memory efficiency"]
        Development["Development & Testing\n- Flexibility\n- Ease of use"]
    end
    
    Text01 --> vLLM
    Text01 --> HF
    VL01 --> HF
    
    vLLM --> Production
    HF --> Development
    HF -.-> Production
```

Sources: [README.md:344-354](), [docs/vllm_deployment_guild.md:1-13]()

## Hardware Requirements

Efficient deployment of MiniMax models requires specific hardware configurations depending on your context length requirements:

| Model | GPU Configuration | Maximum Context Length | Recommended For |
|-------|-------------------|------------------------|-----------------|
| MiniMax-Text-01 | 8x H800 GPUs | Up to 2 million tokens | High-performance production |
| MiniMax-Text-01 | 8x H20 GPUs | Up to 5 million tokens | Ultra-long context processing |
| MiniMax-VL-01 | 8x H800/H20 GPUs | Varies by configuration | Multimodal applications |

For all deployment options, you should ensure:
- Sufficient system memory (RAM)
- Fast storage for model weights
- High-bandwidth network for serving

Sources: [docs/vllm_deployment_guild.md:14-15](), [docs/vllm_deployment_guild_cn.md:12-13]()

## Deployment Architecture

```mermaid
flowchart TD
    subgraph "Model Acquisition"
        HF["HuggingFace Repository\nMiniMaxAI/MiniMax-Text-01\nMiniMaxAI/MiniMax-VL-01"]
    end
    
    subgraph "Deployment Infrastructure"
        subgraph "vLLM Deployment"
            vContainer["Docker Container\nvllm/vllm-openai:v0.7.1"]
            vServer["vLLM API Server\nvllm.entrypoints.api_server"]
            vConfig["Configuration\n- tensor-parallel-size: 8\n- quantization: experts_int8\n- dtype: bfloat16"]
        end
        
        subgraph "HuggingFace Deployment"
            hfTokenizer["AutoTokenizer/AutoProcessor"]
            hfModel["AutoModelForCausalLM"]
            hfConfig["Configuration\n- device_map\n- quantization_config\n- torch_dtype: bfloat16"]
        end
    end
    
    subgraph "Client Applications"
        API["REST API Clients"]
        Python["Python Applications"]
    end
    
    HF --> vContainer
    HF --> hfTokenizer
    
    vContainer --> vServer
    vServer --> vConfig
    
    hfTokenizer --> hfModel
    hfModel --> hfConfig
    
    vServer --> API
    hfModel --> Python
```

Sources: [docs/vllm_deployment_guild.md:40-89](), [README.md:189-255]()

## vLLM Deployment

vLLM is the recommended deployment option for production environments due to its:
- Outstanding service throughput performance
- Efficient and intelligent memory management
- Powerful batch request processing capability
- Deeply optimized underlying performance

### Deployment Process

1. **Obtain the model** from HuggingFace:
   ```bash
   pip install -U huggingface-hub
   huggingface-cli download MiniMaxAI/MiniMax-Text-01
   ```

2. **Choose a deployment method**:
   - **Docker deployment** (recommended):
     ```bash
     docker pull vllm/vllm-openai:v0.7.1
     ```
   - Direct installation:
     ```bash
     pip install vllm
     ```

3. **Launch the service**:
   ```bash
   export SAFETENSORS_FAST_GPU=1
   export VLLM_USE_V1=0

   python3 -m vllm.entrypoints.api_server \
   --model <model storage path> \
   --tensor-parallel-size 8 \
   --trust-remote-code \
   --quantization experts_int8 \
   --max_model_len 4096 \
   --dtype bfloat16
   ```

4. **Call the API**:
   ```bash
   curl -X POST http://localhost:8000/generate \
       -H "Content-Type: application/json" \
       -d '{
           "prompt": "Hello, world!",
           "temperature": 1,
           "top_p": 1e-05,
           "max_tokens": 100
       }'
   ```

Sources: [docs/vllm_deployment_guild.md:16-120](), [README.md:346-353]()

## HuggingFace Integration

HuggingFace integration provides a more flexible approach for development, testing, and smaller-scale deployments.

### MiniMax-Text-01 Integration

```mermaid
flowchart TD
    subgraph "MiniMax-Text-01 HuggingFace Deployment"
        Config["AutoConfig\nload and parse model config"]
        QuantConfig["QuantoConfig\nconfigure int8 quantization"]
        DeviceMap["Device Map\nspecify layer distribution"]
        Tokenizer["AutoTokenizer\ntext preprocessing"]
        Model["AutoModelForCausalLM\nload model with quantization"]
        Generate["model.generate\ngenerate text responses"]
    end
    
    Config --> QuantConfig
    Config --> DeviceMap
    QuantConfig --> Model
    DeviceMap --> Model
    Tokenizer --> Generate
    Model --> Generate
```

Key implementation steps:
1. Load configuration and create quantization config 
2. Set up device mapping for multi-GPU distribution
3. Initialize the tokenizer and model
4. Generate responses

Sources: [README.md:190-255]()

### MiniMax-VL-01 Integration

For the multimodal model, the integration is similar but includes additional components for processing images:

1. Load configuration with visual components
2. Set up quantization config excluding vision components
3. Create device map including vision tower components
4. Use AutoProcessor instead of AutoTokenizer
5. Process both text and images

The processor handles both text tokenization and image preprocessing, making it easier to work with multimodal inputs.

Sources: [README.md:258-342]()

## Performance Optimization

### Quantization

Both deployment methods support quantization to reduce memory usage and improve inference speed:

```python
# Recommended quantization config
quantization_config = QuantoConfig(
    weights="int8",
    modules_to_not_convert=[
        "lm_head",
        "embed_tokens",
    ] + [f"model.layers.{i}.coefficient" for i in range(num_hidden_layers)]
    + [f"model.layers.{i}.block_sparse_moe.gate" for i in range(num_hidden_layers)]
)
```

### Tensor Parallelism

For efficient multi-GPU deployment, tensor parallelism is used:
- vLLM: `--tensor-parallel-size 8`
- HuggingFace: Custom device map distributing layers across GPUs

### Memory Management

To optimize memory usage:
- Use BFloat16 precision (`dtype="bfloat16"`)
- Enable buffer offloading (`offload_buffers=True`)
- Apply expert-specific int8 quantization (`--quantization experts_int8`)

Sources: [README.md:196-216](), [README.md:270-290](), [docs/vllm_deployment_guild.md:92-105]()

## Common Issues and Troubleshooting

### Module Loading Problems

If encountering errors like:
```
import vllm._C  # noqa
ModuleNotFoundError: No module named 'vllm._C'
```

Or:
```
MiniMax-Text-01 model is not currently supported
```

Solutions:
1. **Copy dependency files**:
   ```bash
   cd <working directory>
   git clone https://github.com/vllm-project/vllm.git
   cd vllm
   cp /usr/local/lib/python3.12/dist-packages/vllm/*.so vllm 
   cp -r /usr/local/lib/python3.12/dist-packages/vllm/vllm_flash_attn/* vllm/vllm_flash_attn
   ```

2. **Install from source**:
   ```bash
   cd <working directory>
   git clone https://github.com/vllm-project/vllm.git
   cd vllm/
   pip install -e .
   ```

### Version Compatibility

- MiniMax-Text-01 requires vLLM version 0.8.3 or later for full support
- If using Docker with vLLM < 0.8.3, update to the latest vLLM code and compile from source

Sources: [docs/vllm_deployment_guild.md:122-153](), [docs/vllm_deployment_guild.md:42-49]()

## Deployment Comparison

| Feature | vLLM Deployment | HuggingFace Integration |
|---------|-----------------|-------------------------|
| Setup Complexity | Medium (Docker recommended) | Low |
| Memory Efficiency | High | Medium |
| Throughput | Very High | Moderate |
| Serving Interface | REST API | Python API |
| Multi-GPU Support | Tensor Parallelism | Custom Device Mapping |
| Quantization | experts_int8 | int8 via QuantoConfig |
| Maximum Context | Up to 5M tokens (H20) | Model dependent |
| Best Use Case | Production environment | Development, experimentation |

Sources: [docs/vllm_deployment_guild.md:6-13](), [README.md:189-342]()

---

# Page: vLLM Deployment Guide

# vLLM Deployment Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/vllm_deployment_guild.md](docs/vllm_deployment_guild.md)
- [docs/vllm_deployment_guild_cn.md](docs/vllm_deployment_guild_cn.md)

</details>



## Purpose

This guide provides comprehensive instructions for deploying the MiniMax-Text-01 model using vLLM for production environments. vLLM is the recommended deployment method for this model due to its performance optimizations and efficient memory management. For information about deploying with HuggingFace Transformers, see [HuggingFace Integration](#3.2).

## Hardware Requirements

MiniMax-Text-01 is designed to run efficiently on a single server with the following configurations:

| Hardware Configuration | Context Length Support |
|------------------------|-----------------------|
| 8x H800 GPUs | Up to 2 million tokens |
| 8x H20 GPUs | Up to 5 million tokens |

Sources: [docs/vllm_deployment_guild.md:14-14]()

## Deployment Architecture

```mermaid
flowchart TD
    subgraph "Hardware Layer"
        GPUs["8x H800/H20 GPUs"]
        RAM["Server RAM"]
        CPU["CPU"]
    end

    subgraph "Container Layer"
        DockerImg["Docker Image: vllm/vllm-openai:v0.7.1"]
    end

    subgraph "vLLM Components"
        APIServer["vllm.entrypoints.api_server"]
        TensorParallel["Tensor Parallelism"]
        MemManager["Memory Manager"]
        Scheduler["Request Scheduler"]
        Quantization["Quantization (experts_int8)"]
    end

    subgraph "Model Layer"
        MiniMaxText01["MiniMax-Text-01 Model"]
        ModelWeights["Model Weights (safetensors)"]
        TokenizerFiles["Tokenizer Files"]
    end

    subgraph "API Layer"
        RESTEndpoint["REST API Endpoint (Port 8000)"]
        GenerateAPI["/generate Endpoint"]
    end

    DockerImg --> APIServer
    APIServer --> TensorParallel
    APIServer --> MemManager
    APIServer --> Scheduler
    APIServer --> Quantization
    
    TensorParallel --> GPUs
    MemManager --> RAM
    Scheduler --> CPU
    
    MiniMaxText01 --> ModelWeights
    MiniMaxText01 --> TokenizerFiles
    
    APIServer --> MiniMaxText01
    RESTEndpoint --> GenerateAPI
    GenerateAPI --> APIServer
```

Sources: [docs/vllm_deployment_guild.md:1-166]()

## 1. Model Acquisition

Obtain the MiniMax-Text-01 model from the official HuggingFace repository:

### Using HuggingFace CLI

```bash
pip install -U huggingface-hub
huggingface-cli download MiniMaxAI/MiniMax-Text-01

# If you encounter network issues, you can set a proxy
export HF_ENDPOINT=https://hf-mirror.com
```

### Using Git LFS

```bash
git lfs install
git clone https://huggingface.co/MiniMaxAI/MiniMax-Text-01
```

**Important**: [Git LFS](https://git-lfs.github.com/) must be installed to correctly download the model weight files.

Sources: [docs/vllm_deployment_guild.md:16-36]()

## 2. Deployment Options

### Option 1: Docker Deployment (Recommended)

Using Docker ensures deployment environment consistency and stability.

```mermaid
flowchart LR
    subgraph "Deployment Process"
        A["Pull Docker Image"] --> B["Mount Model Directory"]
        B --> C["Mount Code Directory"]
        C --> D["Run Container"]
        D --> E["Start vLLM Service"]
    end

    subgraph "Environmental Variables"
        ENV1["SAFETENSORS_FAST_GPU=1"]
        ENV2["VLLM_USE_V1=0"]
    end

    E --> ENV1
    E --> ENV2
```

1. Pull the Docker image:

```bash
docker pull vllm/vllm-openai:v0.7.1
```

2. Run the container:

```bash
# Set environment variables
IMAGE=vllm/vllm-openai:v0.7.1
MODEL_DIR=<model storage path>
CODE_DIR=<code path>
NAME=MiniMaxImage

# Docker run configuration
DOCKER_RUN_CMD="--network=host --privileged --ipc=host --ulimit memlock=-1 --shm-size=2gb --rm --gpus all --ulimit stack=67108864"

# Start the container
sudo docker run -it \
    -v $MODEL_DIR:$MODEL_DIR \
    -v $CODE_DIR:$CODE_DIR \
    --name $NAME \
    $DOCKER_RUN_CMD \
    $IMAGE /bin/bash
```

**Version Requirements**:
- MiniMax-Text-01 model requires vLLM version 0.8.3 or later for full support
- If using a Docker image with vLLM version lower than 0.8.3, you will need to update to the latest vLLM code and recompile from source (see Troubleshooting section)

Sources: [docs/vllm_deployment_guild.md:40-73]()

### Option 2: Direct vLLM Installation

If your environment meets these requirements:
- CUDA 12.1
- PyTorch 2.1

You can install vLLM directly:

```bash
pip install vllm
```

For other environment configurations, refer to the [vLLM Installation Guide](https://docs.vllm.ai/en/latest/getting_started/installation.html).

Sources: [docs/vllm_deployment_guild.md:76-90]()

## 3. Starting the Service

Set the required environment variables and launch the vLLM API server:

```bash
export SAFETENSORS_FAST_GPU=1
export VLLM_USE_V1=0

python3 -m vllm.entrypoints.api_server \
--model <model storage path> \
--tensor-parallel-size 8 \
--trust-remote-code \
--quantization experts_int8 \
--max_model_len 4096 \
--dtype bfloat16
```

### Configuration Parameters

| Parameter | Description | Recommended Value |
|-----------|-------------|------------------|
| `--model` | Path to the model directory | `/path/to/MiniMax-Text-01` |
| `--tensor-parallel-size` | Number of GPUs for tensor parallelism | 8 (for 8 GPU setup) |
| `--trust-remote-code` | Allow execution of model-specific code | Required flag |
| `--quantization` | Quantization method | `experts_int8` |
| `--max_model_len` | Maximum sequence length | 4096 (default) |
| `--dtype` | Model precision | `bfloat16` |

Sources: [docs/vllm_deployment_guild.md:92-107]()

## 4. API Usage

The vLLM service exposes a REST API endpoint on port 8000 by default. Here's an example of how to call the API:

```bash
curl -X POST http://localhost:8000/generate \
    -H "Content-Type: application/json" \
    -d '{
        "prompt": "Hello, world!",
        "temperature": 1,
        "top_p": 1e-05,
        "max_tokens": 100
    }'
```

### API Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `prompt` | Input text | `"Hello, world!"` |
| `temperature` | Sampling temperature | 1 |
| `top_p` | Nucleus sampling parameter | 1e-05 |
| `max_tokens` | Maximum tokens to generate | 100 |

Sources: [docs/vllm_deployment_guild.md:109-120]()

## 5. Troubleshooting

### Module Loading Problems

You might encounter the following errors:

```
import vllm._C  # noqa
ModuleNotFoundError: No module named 'vllm._C'
```

Or:

```
MiniMax-Text-01 model is not currently supported
```

#### Solution 1: Copy Dependency Files

```bash
cd <working directory>
git clone https://github.com/vllm-project/vllm.git
cd vllm
cp /usr/local/lib/python3.12/dist-packages/vllm/*.so vllm 
cp -r /usr/local/lib/python3.12/dist-packages/vllm/vllm_flash_attn/* vllm/vllm_flash_attn
```

#### Solution 2: Install from Source

```bash
cd <working directory>
git clone https://github.com/vllm-project/vllm.git

cd vllm/
pip install -e .
```

Sources: [docs/vllm_deployment_guild.md:122-156]()

## 6. Performance Considerations

```mermaid
flowchart TD
    subgraph "vLLM Performance Optimizations"
        PagedAttention["Paged Attention Mechanism"]
        ContinuousBatching["Continuous Batching"]
        KVCaching["KV Cache Management"]
        TP["Tensor Parallelism"]
    end

    subgraph "MiniMax-Text-01 Optimizations"
        ExpertsInt8["Experts INT8 Quantization"]
        bf16["BFloat16 Precision"]
        LASP["Lightning Attention"]
    end

    subgraph "Configuration Settings"
        TensorParallelSize["tensor-parallel-size=8"]
        MaxModelLen["max_model_len=4096"]
        Quantization["quantization=experts_int8"]
        DType["dtype=bfloat16"]
    end

    PagedAttention --> MemoryEfficiency["Improved Memory Efficiency"]
    ContinuousBatching --> Throughput["Higher Throughput"]
    KVCaching --> ContextLength["Long Context Support"]
    TP --> GPUUtilization["Optimized GPU Utilization"]
    
    ExpertsInt8 --> MemoryReduction["Reduced Memory Footprint"]
    bf16 --> ComputeSpeed["Increased Compute Speed"]
    LASP --> ContextScaling["Context Length Scaling"]
    
    TensorParallelSize --> TP
    MaxModelLen --> KVCaching
    Quantization --> ExpertsInt8
    DType --> bf16
```

When deploying MiniMax-Text-01 with vLLM, consider the following factors that affect performance:

1. **Tensor Parallelism**: The model is designed to utilize 8 GPUs efficiently through tensor parallelism, which distributes the model weights across multiple GPUs.

2. **Quantization**: The `experts_int8` quantization is recommended as it maintains model quality while reducing memory requirements.

3. **Memory Usage**: 
   - 8x H800 GPUs can process contexts up to 2 million tokens
   - 8x H20 GPUs can process contexts up to 5 million tokens

4. **Precision**: bfloat16 precision provides a good balance between numerical stability and memory efficiency.

Sources: [docs/vllm_deployment_guild.md:1-166](), [README.md:346-353]()

## 7. Support

If you encounter any issues while deploying MiniMax-Text-01:
- Check the official documentation
- Contact the technical support team through official channels
- Submit an [Issue](https://github.com/MiniMaxAI/MiniMax-01/issues) on the GitHub repository

Sources: [docs/vllm_deployment_guild.md:158-165]()

---

# Page: HuggingFace Integration

# HuggingFace Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MiniMax-Text-01-Model-Card.md](MiniMax-Text-01-Model-Card.md)
- [MiniMax-VL-01-Model-Card.md](MiniMax-VL-01-Model-Card.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive guide to integrating and using the MiniMax-01 models with the HuggingFace Transformers library. It covers loading model configurations, setting up efficient inference environments, handling tokenization, and generating outputs for both MiniMax-Text-01 and MiniMax-VL-01 models. For deployment in production environments using vLLM, see [vLLM Deployment Guide](#3.1).

## Overview of HuggingFace Integration

The MiniMax models are available through the HuggingFace Hub and can be accessed using standard HuggingFace interfaces. The integration architecture follows the established HuggingFace patterns with some MiniMax-specific optimizations for handling large model sizes and specialized architectures.

### Integration Architecture

```mermaid
flowchart TD
    subgraph "HuggingFace Hub"
        HFRepo["MiniMaxAI Organization"]
        TextModel["MiniMax-Text-01 Repository"]
        VLModel["MiniMax-VL-01 Repository"]
        
        HFRepo --> TextModel
        HFRepo --> VLModel
    end
    
    subgraph "HuggingFace Libraries"
        Transformers["transformers Library"]
        AutoClasses["Auto Classes"]
        Tokenizers["Tokenizer Support"]
        Processors["Processors"]
        QuantSupport["Quantization Support"]
        
        Transformers --> AutoClasses
        Transformers --> Tokenizers
        Transformers --> Processors
        Transformers --> QuantSupport
    end
    
    subgraph "User Environment"
        PyTorch["PyTorch"]
        CUDA["CUDA Runtime"]
        GPUs["Multiple GPUs"]
        
        PyTorch --> CUDA
        CUDA --> GPUs
    end
    
    TextModel --> AutoClasses
    VLModel --> AutoClasses
    AutoClasses --> PyTorch
```

Sources: [README.md:25-30](), [README.md:186-342]()

## Model Configuration and Loading

### Model Anatomy

The MiniMax models have specific architectures that need to be properly configured when loading through HuggingFace.

```mermaid
classDiagram
    class MiniMaxText01 {
        +456B total parameters
        +45.9B activated parameters
        +80 layers
        +Hybrid attention mechanism
        +MoE with 32 experts
        +RoPE positional encoding
        +6144 hidden size
        +200,064 vocab size
    }
    
    class MiniMaxVL01 {
        +Language model component
        +Vision Transformer (303M params)
        +MLP projector
        +Dynamic resolution handling
        +Multimodal processing
    }
    
    class HFConfiguration {
        +Auto classes
        +trust_remote_code=True
        +Quantization settings
        +Device mapping
        +Generation parameters
    }
    
    MiniMaxText01 --> HFConfiguration: loads with
    MiniMaxVL01 --> HFConfiguration: loads with
```

Sources: [README.md:60-74](), [README.md:76-81]()

### Loading Basic Configurations

The first step in HuggingFace integration is loading the model configuration. Both models require the `trust_remote_code=True` parameter due to custom model code.

```python
# For MiniMax-Text-01
hf_config = AutoConfig.from_pretrained("MiniMaxAI/MiniMax-Text-01", trust_remote_code=True)

# For MiniMax-VL-01
hf_config = AutoConfig.from_pretrained("MiniMaxAI/MiniMax-VL-01", trust_remote_code=True)
```

Sources: [README.md:193](), [README.md:266]()

### Quantization Configuration

Due to the large size of the models, quantization is recommended for efficient inference. The MiniMax models support int8 quantization with specific modules excluded from quantization.

For MiniMax-Text-01:

```python
quantization_config = QuantoConfig(
    weights="int8",
    modules_to_not_convert=[
        "lm_head",
        "embed_tokens",
    ] + [f"model.layers.{i}.coefficient" for i in range(hf_config.num_hidden_layers)]
    + [f"model.layers.{i}.block_sparse_moe.gate" for i in range(hf_config.num_hidden_layers)]
)
```

For MiniMax-VL-01, additional vision-related modules are excluded:

```python
quantization_config = QuantoConfig(
    weights="int8",
    modules_to_not_convert=[
        "vision_tower",
        "image_newline",
        "multi_modal_projector",
        "lm_head",
        "embed_tokens",
    ] + [f"model.layers.{i}.coefficient" for i in range(hf_config.text_config.num_hidden_layers)]
    + [f"model.layers.{i}.block_sparse_moe.gate" for i in range(hf_config.text_config.num_hidden_layers)]
)
```

Sources: [README.md:196-203](), [README.md:269-279]()

### Multi-GPU Device Mapping

Due to the size of the MiniMax models, distributed loading across multiple GPUs is required for most hardware configurations. The device mapping distributes model layers across available GPUs.

#### Device Mapping for MiniMax-Text-01

```mermaid
flowchart LR
    subgraph "Device Mapping Strategy"
        Input["Input Embeddings<br>cuda:0"]
        
        subgraph "Transformer Layers"
            L0["Layers 0-9<br>cuda:0"]
            L1["Layers 10-19<br>cuda:1"]
            L2["Layers 20-29<br>cuda:2"]
            L3["Layers 30-39<br>cuda:3"]
            L4["Layers 40-49<br>cuda:4"]
            L5["Layers 50-59<br>cuda:5"]
            L6["Layers 60-69<br>cuda:6"]
            L7["Layers 70-79<br>cuda:7"]
        end
        
        Output["Norm & LM Head<br>cuda:7"]
        
        Input --> L0 --> L1 --> L2 --> L3 --> L4 --> L5 --> L6 --> L7 --> Output
    end
```

For MiniMax-Text-01, the device mapping code looks like this:

```python
# assume 8 GPUs
world_size = 8
layers_per_device = hf_config.num_hidden_layers // world_size
# set device map
device_map = {
    'model.embed_tokens': 'cuda:0',
    'model.norm': f'cuda:{world_size - 1}',
    'lm_head': f'cuda:{world_size - 1}'
}
for i in range(world_size):
    for j in range(layers_per_device):
        device_map[f'model.layers.{i * layers_per_device + j}'] = f'cuda:{i}'
```

The MiniMax-VL-01 model requires a more complex device mapping that includes vision-related components. The vision components are typically mapped to the first GPU, while the language model layers are distributed across all GPUs.

Sources: [README.md:206-216](), [README.md:282-305]()

## Text Model Integration (MiniMax-Text-01)

### Tokenizer Setup

Setting up the tokenizer for MiniMax-Text-01:

```python
tokenizer = AutoTokenizer.from_pretrained("MiniMaxAI/MiniMax-Text-01")
```

### Chat Template Processing

The models support chat templates for conversational formats:

```python
messages = [
    {"role": "system", "content": [{"type": "text", "text": "You are a helpful assistant created by MiniMax based on MiniMax-Text-01 model."}]},
    {"role": "user", "content": [{"type": "text", "text": "Hello!"}]},
]
text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)
```

### Model Loading and Generation

Full process for loading and generating with MiniMax-Text-01:

```python
# tokenize and move to device
model_inputs = tokenizer(text, return_tensors="pt").to("cuda")

# load bfloat16 model, move to device, and apply quantization
quantized_model = AutoModelForCausalLM.from_pretrained(
    "MiniMaxAI/MiniMax-Text-01",
    torch_dtype="bfloat16",
    device_map=device_map,
    quantization_config=quantization_config,
    trust_remote_code=True,
    offload_buffers=True,
)

# generate response
generation_config = GenerationConfig(
    max_new_tokens=20,
    eos_token_id=200020,
    use_cache=True,
)
generated_ids = quantized_model.generate(**model_inputs, generation_config=generation_config)
generated_ids = [
    output_ids[len(input_ids):] for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
]
response = tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]
```

Sources: [README.md:219-254](), [MiniMax-Text-01-Model-Card.md:147-212]()

## Vision-Language Model Integration (MiniMax-VL-01)

### Processor Setup

The VL model uses `AutoProcessor` instead of just a tokenizer to handle both text and image inputs:

```python
processor = AutoProcessor.from_pretrained("MiniMaxAI/MiniMax-VL-01", trust_remote_code=True)
```

### Multimodal Input Processing

Processing both image and text inputs for the vision-language model:

```python
messages = [
    {"role": "system", "content": [{"type": "text", "text": "You are a helpful assistant created by MiniMax based on MiniMax-VL-01 model."}]},
    {"role": "user", "content": [{"type": "image", "image": "placeholder"},{"type": "text", "text": "Describe this image."}]},
]
prompt = processor.tokenizer.apply_chat_template(
    messages, tokenize=False, add_generation_prompt=True
)
raw_image = Image.open("path/to/image.jpg")
# tokenize and move to device
model_inputs = processor(images=[raw_image], text=prompt, return_tensors='pt').to('cuda').to(torch.bfloat16)
```

### Vision-Language Model Architecture Flow

```mermaid
flowchart TD
    subgraph "MiniMax-VL-01 Processing Flow"
        Image["Image Input"]
        Text["Text Input"]
        
        subgraph "Vision Processing"
            VisionTower["Vision Tower<br>(ViT - 303M params)"]
            DynRes["Dynamic Resolution<br>336×336 to 2016×2016"]
            Projector["MLP Projector<br>2-layer"]
        end
        
        subgraph "Text Processing"
            Tokenizer["Tokenizer<br>(200K vocab)"]
            Embeddings["Token Embeddings"]
        end
        
        subgraph "Combined Processing"
            Combined["Combined Embeddings"]
            LLM["MiniMax-Text-01 LLM<br>(80 layers)"]
            Output["Generated Response"]
        end
        
        Image --> VisionTower
        VisionTower --> DynRes
        DynRes --> Projector
        
        Text --> Tokenizer
        Tokenizer --> Embeddings
        
        Projector --> Combined
        Embeddings --> Combined
        Combined --> LLM
        LLM --> Output
    end
```

### Model Loading and Generation

Complete process for loading and generating with MiniMax-VL-01:

```python
# load bfloat16 model, move to device, and apply quantization
quantized_model = AutoModelForCausalLM.from_pretrained(
    "MiniMaxAI/MiniMax-VL-01",
    torch_dtype="bfloat16",
    device_map=device_map,
    quantization_config=quantization_config,
    trust_remote_code=True,
    offload_buffers=True,
)
generation_config = GenerationConfig(
    max_new_tokens=100,
    eos_token_id=200020,
    use_cache=True,
)

# generate response
generated_ids = quantized_model.generate(**model_inputs, generation_config=generation_config)
generated_ids = [
    output_ids[len(input_ids):] for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
]
response = processor.tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]
```

Sources: [README.md:308-341](), [MiniMax-VL-01-Model-Card.md:82-165]()

## Resource Requirements and Performance Considerations

### GPU Memory Requirements

The memory requirements for running MiniMax models with HuggingFace integration vary based on quantization and parallelism settings.

| Model | Configuration | Estimated Memory Per GPU (8x GPUs) |
|-------|---------------|-----------------------------------|
| MiniMax-Text-01 | BF16, No Quantization | ~60-65 GB |
| MiniMax-Text-01 | INT8 Quantization | ~30-35 GB |
| MiniMax-VL-01 | BF16, No Quantization | ~60-65 GB + ~5 GB (Vision) |
| MiniMax-VL-01 | INT8 Quantization | ~30-35 GB + ~5 GB (Vision) |

Note that these are approximate values and actual memory usage depends on batch size, sequence length, and other runtime factors.

### Performance Optimization Tips

1. **Quantization**: Always use INT8 quantization for inference as shown in the examples.
2. **Batch Processing**: When possible, process multiple requests in a batch to maximize throughput.
3. **Sequence Length**: Limit input sequence length to necessary context to reduce memory usage.
4. **Gradient Checkpointing**: If fine-tuning, use gradient checkpointing to reduce memory requirements.
5. **Flash Attention**: If available on your hardware, enable Flash Attention for improved performance.

## Common Issues and Troubleshooting

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| CUDA out of memory | Insufficient GPU memory | Use quantization, reduce batch size, or distribute across more GPUs |
| Model loading errors | Missing or incompatible transformers version | Update to the latest transformers library version |
| Slow generation speed | Inefficient device mapping | Ensure layers are distributed evenly across GPUs |
| Missing custom code | Not using `trust_remote_code=True` | Always include this parameter when loading MiniMax models |
| Vision processing errors | Incorrect image format | Ensure images are properly opened with PIL before processing |

Sources: [README.md:196-216](), [README.md:269-305]()

## Comparison with vLLM Deployment

While HuggingFace integration is versatile for research and development, vLLM deployment (covered in [vLLM Deployment Guide](#3.1)) offers advantages for production environments:

| Feature | HuggingFace Integration | vLLM Deployment |
|---------|------------------------|-----------------|
| Setup Complexity | Medium | High |
| Development Flexibility | High | Medium |
| Inference Throughput | Moderate | Excellent |
| Memory Efficiency | Good with quantization | Excellent with PagedAttention |
| Batch Processing | Basic | Advanced |
| API Integration | Manual implementation | Built-in OpenAI-compatible API |
| Streaming Support | Limited | Comprehensive |

Sources: [README.md:345-353]()

---

# Page: Evaluation Results

# Evaluation Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MiniMax-Text-01-Model-Card.md](MiniMax-Text-01-Model-Card.md)
- [MiniMax-VL-01-Model-Card.md](MiniMax-VL-01-Model-Card.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the evaluation results for the MiniMax-01 model family, including both MiniMax-Text-01 and MiniMax-VL-01. It covers performance across a wide range of benchmarks, focusing on general knowledge, reasoning, mathematics, coding, long-context understanding, and multimodal capabilities. For specific details about the Multi-Round Needles-In-A-Haystack evaluation for assessing long-context capabilities, see [MR-NIAH Long-Context Evaluation](#4.1).

## Evaluation Overview

The MiniMax model family has been rigorously evaluated against state-of-the-art models using standardized benchmarks. This page organizes the results by model type and capability category, highlighting the models' strengths across different domains.

```mermaid
flowchart TD
    subgraph "Evaluation Framework"
        EvalManager["Evaluation Manager"]
        BenchmarkSuite["Benchmark Suite"]
        MetricsCalculator["Metrics Calculator"]
        ResultsAggregator["Results Aggregator"]
    end
    
    subgraph "Models"
        TextModel["MiniMax-Text-01"]
        VLModel["MiniMax-VL-01"]
    end
    
    subgraph "Benchmark Categories"
        TextBenchmarks["Text Benchmarks"]
        VisionBenchmarks["Vision Benchmarks"]
        LongContextBenchmarks["Long Context Benchmarks"]
    end
    
    TextBenchmarks --> |"includes"| GeneralKnowledge["General Knowledge\n- MMLU\n- MMLU-Pro\n- SimpleQA\n- C-SimpleQA"]
    TextBenchmarks --> |"includes"| Reasoning["Reasoning\n- GPQA\n- DROP"]
    TextBenchmarks --> |"includes"| Mathematics["Mathematics\n- GSM8k\n- MATH"]
    TextBenchmarks --> |"includes"| Coding["Coding\n- MBPP+\n- HumanEval"]
    
    VisionBenchmarks --> |"includes"| VisualKnowledge["Visual Knowledge\n- MMMU\n- MMMU-Pro"]
    VisionBenchmarks --> |"includes"| VisualQA["Visual Q&A\n- ChartQA\n- DocVQA\n- OCRBench"]
    VisionBenchmarks --> |"includes"| VisualMath["Visual Math & Science\n- AI2D\n- MathVista\n- OlympiadBench"]
    
    LongContextBenchmarks --> |"includes"| NIAH["Needle-In-A-Haystack"]
    LongContextBenchmarks --> |"includes"| Ruler["Ruler"]
    LongContextBenchmarks --> |"includes"| LongBench["LongBench v2"]
    LongContextBenchmarks --> |"includes"| MTOB["MTOB"]
    LongContextBenchmarks --> |"includes"| MLongDoc["M-LongDoc"]
    
    EvalManager --> BenchmarkSuite
    BenchmarkSuite --> TextBenchmarks
    BenchmarkSuite --> VisionBenchmarks
    BenchmarkSuite --> LongContextBenchmarks
    
    TextBenchmarks --> MetricsCalculator
    VisionBenchmarks --> MetricsCalculator
    LongContextBenchmarks --> MetricsCalculator
    
    MetricsCalculator --> ResultsAggregator
    
    TextModel --> EvalManager
    VLModel --> EvalManager
    
    ResultsAggregator --> ReportGenerator["Report Generator"]
```

Sources: [README.md:86-108](), [MiniMax-Text-01-Model-Card.md:72-92](), [MiniMax-VL-01-Model-Card.md:57-76]()

## MiniMax-Text-01 Evaluation Results

### Core Academic Benchmarks

MiniMax-Text-01 demonstrates strong performance across a wide range of academic benchmarks, competing with state-of-the-art models like GPT-4o, Claude-3.5-Sonnet, and others.

| **Category** | **Benchmark** | **MiniMax-Text-01** | **Best Model (Score)** | **Notes** |
|--------------|---------------|---------------------|------------------------|-----------|
| **General Knowledge** | MMLU | 88.5 | Llama-3.1-405B-Inst. (88.6) | 0-shot CoT setting |
|  | MMLU-Pro | 75.7 | Claude-3.5-Sonnet (78.0) | 0-shot CoT setting |
|  | SimpleQA | 23.7 | GPT-4o (39.0) | |
|  | C-SimpleQA | **67.4** | MiniMax-Text-01 (67.4) | Best performing model |
|  | IFEval (avg) | 89.1 | Claude-3.5-Sonnet (90.1) | |
|  | Arena-Hard | 89.1 | GPT-4o (92.4) | |
| **Reasoning** | GPQA (diamond) | 54.4 | Claude-3.5-Sonnet (65.0) | 0-shot CoT setting |
|  | DROP (F1) | 87.8 | Llama-3.1-405B-Inst. (92.5) | 0-shot CoT setting |
| **Mathematics** | GSM8k | 94.8 | Claude-3.5-Sonnet (96.9) | 0-shot CoT setting |
|  | MATH | 77.4 | Gemini-1.5-Pro/DeepSeek-V3 (84.6) | 0-shot CoT setting |
| **Coding** | MBPP+ | 71.7 | DeepSeek-V3 (78.8) | |
|  | HumanEval | 86.9 | Claude-3.5-Sonnet (93.7) | |

Sources: [README.md:90-107](), [MiniMax-Text-01-Model-Card.md:73-92]()

### Long Context Benchmarks

MiniMax-Text-01 excels particularly in long context tasks, with superior performance at extended context lengths compared to other models.

#### Needle-In-A-Haystack Test

This test evaluates the model's ability to retrieve specific information embedded within long contexts.

```mermaid
graph LR
    subgraph "4M Needle-In-A-Haystack"
        Setup["Test Setup"]
        Setup --> |"1. Create"| Context["Long Context\n(up to 4M tokens)"]
        Setup --> |"2. Insert"| Needle["Key Information\n(needle)"]
        Setup --> |"3. Ask"| Query["Query about needle"]
        Context --> |"contains"| Needle
        Query --> |"evaluates"| Retrieval["Retrieval Capability"]
        Retrieval --> |"measured by"| Accuracy["Accuracy Score"]
    end
```

Sources: [README.md:112-115](), [MiniMax-Text-01-Model-Card.md:95-98]()

#### Ruler Benchmark Results

MiniMax-Text-01 shows exceptional performance across various context lengths in the Ruler benchmark, maintaining high accuracy even at very long contexts.

| **Model** | **4k** | **8k** | **16k** | **32k** | **64k** | **128k** | **256k** | **512k** | **1M** |
|-----------|--------|--------|---------|---------|---------|----------|----------|----------|--------|
| GPT-4o (11-20) | **0.970** | 0.921 | 0.890 | 0.888 | 0.884 | - | - | - | - |
| Claude-3.5-Sonnet (10-22) | 0.965 | 0.960 | 0.957 | 0.950 | **0.952** | 0.938 | - | - | - |
| Gemini-1.5-Pro (002) | 0.962 | 0.960 | **0.960** | **0.958** | 0.938 | 0.917 | 0.916 | 0.861 | 0.850 |
| Gemini-2.0-Flash (exp) | 0.960 | 0.960 | 0.951 | 0.957 | 0.937 | 0.860 | 0.797 | 0.709 | - |
| **MiniMax-Text-01** | 0.963 | **0.961** | 0.953 | 0.954 | 0.943 | **0.947** | **0.945** | **0.928** | **0.910** |

Sources: [README.md:117-124](), [MiniMax-Text-01-Model-Card.md:100-107]()

#### LongBench v2 Results

MiniMax-Text-01 outperforms all compared models on the LongBench v2 benchmark, both with and without Chain-of-Thought (CoT) prompting.

| **Model** | **Overall** | **Easy** | **Hard** | **Short** | **Medium** | **Long** |
|-----------|-------------|----------|----------|-----------|------------|----------|
| Human | 53.7 | 100.0 | 25.1 | 47.2 | 59.1 | 53.7 |
| **With CoT** | | | | | | |
| GPT-4o (11-20) | 51.4 | 54.2 | 49.7 | 59.6 | 48.6 | 43.5 |
| Claude-3.5-Sonnet (10-22) | 46.7 | 55.2 | 41.5 | 53.9 | 41.9 | 44.4 |
| Qwen2.5-72B-Inst. | 43.5 | 47.9 | 40.8 | 48.9 | 40.9 | 39.8 |
| **MiniMax-Text-01** | **56.5** | **66.1** | **50.5** | **61.7** | **56.7** | **47.2** |
| **Without CoT** | | | | | | |
| GPT-4o (11-20) | 50.1 | 57.4 | 45.6 | 53.3 | 52.4 | 40.2 |
| Claude-3.5-Sonnet (10-22) | 41.0 | 46.9 | 37.3 | 46.1 | 38.6 | 37.0 |
| Deepseek-V3 | 48.7 | - | - | - | - | - |
| Qwen2.5-72B-Inst. | 42.1 | 42.7 | 41.8 | 45.6 | 38.1 | **44.4** |
| **MiniMax-Text-01** | **52.9** | **60.9** | **47.9** | **58.9** | **52.6** | 43.5 |

Sources: [README.md:126-141](), [MiniMax-Text-01-Model-Card.md:109-124]()

#### MTOB Results

The MTOB benchmark evaluates contextual translation capabilities:

| **Model** | **No Context** | **Half Book** | **Full Book** | **Δ Half Book** | **Δ Full Book** |
|-----------|--------------------|-------------------|-------------------|------------------------|------------------------|
| **eng → kalam (ChrF)** | | | | | |
| GPT-4o (11-20) | 9.90 | **54.30** | - | 44.40 | - |
| Claude-3.5-Sonnet (10-22) | 20.22 | 53.62 | 55.65 | 33.39 | 35.42 |
| Gemini-1.5-Pro (002) | 16.79 | 53.68 | **57.90** | 36.89 | 41.11 |
| Gemini-2.0-Flash (exp) | 12.20 | 49.50 | 53.30 | 37.30 | 41.10 |
| Qwen-Long | 16.55 | 48.48 | 45.94 | 31.92 | 29.39 |
| **MiniMax-Text-01** | 6.0 | 51.74 | 51.60 | **45.7** | **45.6** |
| **kalam → eng (BLEURT)** | | | | | |
| GPT-4o (11-20) | 33.20 | 58.30 | - | 25.10 | - |
| Claude-3.5-Sonnet (10-22) | 31.42 | 59.70 | 62.30 | 28.28 | 30.88 |
| Gemini-1.5-Pro (002) | 32.02 | **61.52** | **63.09** | **29.50** | **31.07** |
| Gemini-2.0-Flash (exp) | 33.80 | 57.50 | 57.00 | 23.70 | 23.20 |
| Qwen-Long | 30.13 | 53.14 | 32.15 | 23.01 | 2.02 |
| **MiniMax-Text-01** | 33.65 | 57.10 | 58.00 | 23.45 | 24.35 |

Sources: [README.md:143-159](), [MiniMax-Text-01-Model-Card.md:126-142]()

## MiniMax-VL-01 Evaluation Results

MiniMax-VL-01, the multimodal variant, demonstrates strong performance across various vision-language tasks when compared to other state-of-the-art multimodal models.

```mermaid
flowchart LR
    subgraph "Multimodal Evaluation Pipeline"
        Input["Input"]
        Output["Output"]
        
        Input --> ImageProcessor["Image Processor"]
        Input --> TextProcessor["Text Processor"]
        
        ImageProcessor --> |"Image Features"| ModelInterface["Model Interface"]
        TextProcessor --> |"Text Features"| ModelInterface
        
        ModelInterface --> |"Input"| VLModel["MiniMax-VL-01"]
        VLModel --> |"Predictions"| Metrics["Metrics Calculator"]
        Metrics --> |"Scores"| Output
        
        subgraph "Benchmark Categories"
            Knowledge["Knowledge\n- MMMU\n- MMMU-Pro"]
            VisualQA["Visual Q&A\n- ChartQA\n- DocVQA\n- OCRBench"]
            MathScience["Math & Science\n- AI2D\n- MathVista\n- OlympiadBench"]
            LongContext["Long Context\n- M-LongDoc"]
            Comprehensive["Comprehensive\n- MEGA-Bench"]
            UserExp["User Experience\n- In-house Benchmark"]
        end
        
        Output --> Knowledge
        Output --> VisualQA
        Output --> MathScience
        Output --> LongContext
        Output --> Comprehensive
        Output --> UserExp
    end
```

Sources: [README.md:161-182](), [MiniMax-VL-01-Model-Card.md:57-76]()

### Vision Benchmark Results

| **Category** | **Benchmark** | **MiniMax-VL-01** | **Best Model (Score)** | **Notes** |
|--------------|---------------|---------------------|------------------------|-----------|
| **Knowledge** | MMMU | 68.5 | Claude-3.5-Sonnet (72.0) | 0-shot CoT setting |
|  | MMMU-Pro | 52.7 | Gemini-2.0-Flash (57.0) | 0-shot CoT setting |
| **Visual Q&A** | ChartQA<sub>relaxed</sub> | **91.7** | MiniMax-VL-01 (91.7) | 0-shot CoT setting, best performing model |
|  | DocVQA | 96.4 | Qwen2-VL-72B-Inst. (97.1) | 0-shot CoT setting |
|  | OCRBench | **865** | MiniMax-VL-01 (865) | Best performing model |
| **Math & Science** | AI2D | 83.3 | InternVL2.5-78B (86.8) | 0-shot CoT setting |
|  | MathVista | 68.6 | Gemini-2.0-Flash (73.1) | 0-shot CoT setting |
|  | OlympiadBench<sub>full</sub> | 24.2 | Gemini-2.0-Flash (46.1) | |
| **Long Context** | M-LongDoc<sub>acc</sub> | 32.5 | GPT-4o (41.4) | |
| **Comprehensive** | MEGA-Bench<sub>macro</sub> | 47.4 | Gemini-2.0-Flash (53.9) | |
| **User Experience** | In-house Benchmark | 56.6 | Gemini-2.0-Flash (72.1) | |

Sources: [README.md:163-182](), [MiniMax-VL-01-Model-Card.md:59-76]()

## Performance Highlights and Comparison

### MiniMax-Text-01 Strengths

1. **Long Context Performance**: Exceptional performance on long context tasks, maintaining high accuracy even at context lengths of 1 million tokens
2. **General Knowledge**: Competitive performance on MMLU (88.5) and MMLU-Pro (75.7)
3. **Simple Factual Recall**: State-of-the-art performance on C-SimpleQA (67.4)
4. **LongBench v2**: Outperforms all compared models on the comprehensive long-context benchmark

### MiniMax-VL-01 Strengths

1. **Visual Information Extraction**: Best-in-class performance on OCRBench (865) and ChartQA (91.7)
2. **Document Understanding**: Near state-of-the-art on DocVQA (96.4)
3. **Multimodal Long Context**: Strong performance on M-LongDoc (32.5)

```mermaid
graph TD
    subgraph "Comparative Positioning"
        MM["MiniMax-01 Models"]
        Other["Other Leading Models"]
        
        subgraph "Performance Dimensions"
            LongContext["Long Context\nUnderstanding"]
            GeneralKnowledge["General\nKnowledge"]
            Reasoning["Complex\nReasoning"]
            VisionLanguage["Vision-Language\nCapabilities"]
            DocumentAI["Document AI\n& OCR"]
        end
        
        MM -->|"MiniMax-Text-01"| LongContext
        MM -->|"MiniMax-Text-01"| GeneralKnowledge
        MM -->|"MiniMax-VL-01"| VisionLanguage
        MM -->|"MiniMax-VL-01"| DocumentAI
        
        Other -->|"Claude-3.5-Sonnet"| Reasoning
        Other -->|"Gemini-1.5-Pro"| LongContext
        Other -->|"Gemini-2.0-Flash"| VisionLanguage
        
        classDef strength fill:#f9f9f9,stroke:#333,stroke-width:1px;
        class LongContext,DocumentAI strength;
    end
```

Sources: [README.md:86-182](), [MiniMax-Text-01-Model-Card.md:72-142](), [MiniMax-VL-01-Model-Card.md:57-76]()

## Evaluation Methodology

### Technical Approach

The evaluation of MiniMax models follows standard practices in the field:

1. **Zero-Shot Chain-of-Thought (CoT)**: Many benchmarks (marked with <sup>*</sup>) are evaluated using zero-shot CoT prompting, where the model is encouraged to think step-by-step without examples
2. **Multiple Benchmarks**: A diverse range of established benchmarks is used to assess different capabilities
3. **Comparative Analysis**: Results are compared against leading models in the field
4. **Specialized Long-Context Tests**: Custom evaluations for assessing long-context capabilities

### Evaluation Infrastructure

```mermaid
flowchart TB
    subgraph "Model Inference"
        HF["HuggingFace Interface"]
        vLLM["vLLM Deployment"]
    end
    
    subgraph "Evaluation Framework"
        BenchmarkRunner["Benchmark Runner"]
        DataLoader["Dataset Loader"]
        ResponseProcessor["Response Processor"]
        ScoreCalculator["Score Calculator"]
    end
    
    subgraph "Results Analysis"
        MetricsAggregator["Metrics Aggregator"]
        Visualizer["Results Visualizer"]
        Comparator["Model Comparator"]
    end
    
    DataLoader --> BenchmarkRunner
    BenchmarkRunner --> |"Queries"| HF
    BenchmarkRunner --> |"Queries"| vLLM
    HF --> |"Responses"| ResponseProcessor
    vLLM --> |"Responses"| ResponseProcessor
    ResponseProcessor --> ScoreCalculator
    ScoreCalculator --> MetricsAggregator
    MetricsAggregator --> Visualizer
    MetricsAggregator --> Comparator
    
    Comparator --> |"Comparative\nResults"| BenchmarkTables["Benchmark Tables"]
    Visualizer --> |"Performance\nVisualizations"| ResultGraphs["Result Graphs"]
```

Sources: [README.md:86-108](), [MiniMax-Text-01-Model-Card.md:72-92](), [MiniMax-VL-01-Model-Card.md:57-76]()

## Summary

The evaluation results demonstrate that:

1. **MiniMax-Text-01** excels in long-context understanding, maintaining high performance even at context lengths up to 1 million tokens. It also shows competitive performance on general knowledge and reasoning benchmarks.

2. **MiniMax-VL-01** demonstrates state-of-the-art performance in document understanding and OCR tasks, with strong capabilities across a range of multimodal benchmarks.

3. Compared to other leading models, the MiniMax family shows particular strengths in long-context processing and document AI, making these models well-suited for applications requiring these capabilities.

The comprehensive evaluation across diverse benchmarks confirms the MiniMax model family's position among the top-performing AI systems currently available.

Sources: [README.md:45-182](), [MiniMax-Text-01-Model-Card.md:46-142](), [MiniMax-VL-01-Model-Card.md:44-76]()

---

# Page: MR-NIAH Long-Context Evaluation

# MR-NIAH Long-Context Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MiniMax-Text-01-Model-Card.md](MiniMax-Text-01-Model-Card.md)
- [evaluation/MR-NIAH/README.md](evaluation/MR-NIAH/README.md)

</details>



## Purpose and Scope

This document describes the Multi-Round Needles-In-A-Haystack (MR-NIAH) evaluation framework used to assess long-context retrieval capabilities in MiniMax models. MR-NIAH serves as a critical benchmark for understanding how well models can retrieve specific information from extended conversations, particularly in scenarios requiring recall of details from earlier dialog turns.

This page focuses on the technical implementation, methodology, and interpretation of MR-NIAH results for the MiniMax model family. For general evaluation results across multiple benchmarks, see [Evaluation Results](#4).

Sources: [evaluation/MR-NIAH/README.md:1-17]()

## Evaluation Framework Overview

MR-NIAH extends traditional needle-in-haystack tests by incorporating a multi-round dialogue structure that simulates real-world conversational scenarios. Unlike simpler evaluations that test recall within a single context window, MR-NIAH assesses a model's ability to retrieve information across dialogue boundaries at varying distances.

### Key Features

- Evaluates context lengths from 2K to 1M tokens (approximately 2,000 dialog turns)
- Tests information recall from different positions (25%, 50%, and 75% of conversation)
- Uses synthetic but explicit user queries for consistency
- Benchmarks performance with standardized metrics
- Supports both English and Chinese language evaluation

Sources: [evaluation/MR-NIAH/README.md:9-17]()

## Methodology

### Dataset Construction

MR-NIAH constructs evaluation datasets as simulated conversation histories with the following characteristics:

1. **Haystack Generation**: Extended dialogues containing user queries and model responses
2. **Information Insertion**: Specific requests for event descriptions or creative writing at key positions
3. **Recall Testing**: Final user turn explicitly requests recall of previously provided information
4. **Length Variation**: Examples spanning multiple orders of magnitude in token count

### Evaluation Process

The evaluation flow consists of these key steps:

1. The model is presented with a conversation history (the "haystack")
2. A specific piece of information is injected at one of three positions (25%, 50%, or 75% into the conversation)
3. After many intervening turns, the user requests recall of that specific information
4. The model's response is compared against the ground truth for accuracy

Sources: [evaluation/MR-NIAH/README.md:18-28]()

### Evaluation Workflow

```mermaid
flowchart TD
    subgraph "Dataset Generation"
        G1["Generate synthetic dialog"]
        G2["Insert target information at\nspecific positions (25%, 50%, 75%)"]
        G3["Add recall request at end"]
        G1 --> G2 --> G3
    end

    subgraph "Model Evaluation"
        E1["Present full context to model"]
        E2["Collect model's response"]
        E3["Compare with ground truth"]
        E4["Calculate recall score"]
        E1 --> E2 --> E3 --> E4
    end
    
    subgraph "Analysis"
        A1["Aggregate performance\nby context length"]
        A2["Analyze position-based\nrecall patterns"]
        A3["Compare against\nbaseline models"]
        E4 --> A1
        E4 --> A2
        A1 --> A3
    end

    G3 --> E1
```

Sources: [evaluation/MR-NIAH/README.md:18-38]()

## Technical Implementation

### Dataset Structure

The MR-NIAH dataset is organized by language and token length, with JSONL files containing evaluation examples:

```
data/
├── english/
│   ├── 2048_tokens.jsonl
│   ├── 10240_tokens.jsonl
│   ├── ...
│   └── 1024000_tokens.jsonl
└── chinese/
    ├── 2048_tokens.jsonl
    ├── 10240_tokens.jsonl
    ├── ...
    └── 1024000_tokens.jsonl
```

Each example follows this structure:

```json
{
  "messages": [
    {"role": "user", "content": "..."},
    {"role": "assistant", "content": "..."},
    ...
    {"role": "user", "content": "Please repeat the [specific content] you mentioned earlier"}
  ],
  "label": "The expected response that should be recalled",
  "length_class": 2048
}
```

Sources: [evaluation/MR-NIAH/README.md:38-69]()

### Scoring Implementation

The scoring mechanism is implemented in the `score.py` script, which:

1. Processes the model's generated responses
2. Compares them against stored ground truth responses
3. Calculates an adjusted recall score based on the presence of key information components

```mermaid
flowchart LR
    subgraph "MR-NIAH Evaluation System"
        InputData["Input Dataset\n(.jsonl files)"]
        ModelEval["Model Evaluation\nModule"]
        Scorer["Scoring Module\n(score.py)"]
        Results["Performance\nMetrics"]
        
        InputData --> ModelEval
        ModelEval --> Scorer
        Scorer --> Results
    end
    
    subgraph "Model Interface"
        MiniMaxText["MiniMax-Text-01"]
        MiniMaxVL["MiniMax-VL-01"]
        OtherModels["Other LLMs\n(for comparison)"]
        
        MiniMaxText --> ModelEval
        MiniMaxVL --> ModelEval
        OtherModels --> ModelEval
    end
```

Sources: [evaluation/MR-NIAH/README.md:29-37]()

## MiniMax-Text-01 Performance

MiniMax-Text-01 demonstrates strong performance on the MR-NIAH evaluation, particularly at extremely long context lengths. As shown in the model card, it maintains high recall accuracy even at 1M tokens:

| Model | 4k | 8k | 16k | 32k | 64k | 128k | 256k | 512k | 1M |
|-------|----|----|-----|-----|-----|------|------|------|----|
| **GPT-4o (11-20)** | **0.970** | 0.921 | 0.890 | 0.888 | 0.884 | - | - | - | - |
| **Claude-3.5-Sonnet (10-22)** | 0.965 | 0.960 | 0.957 | 0.950 | **0.952** | 0.938 | - | - | - |
| **Gemini-1.5-Pro (002)** | 0.962 | 0.960 | **0.960** | **0.958** | 0.938 | 0.917 | 0.916 | 0.861 | 0.850 |
| **Gemini-2.0-Flash (exp)** | 0.960 | 0.960 | 0.951 | 0.957 | 0.937 | 0.860 | 0.797 | 0.709 | - |
| **MiniMax-Text-01** | 0.963 | **0.961** | 0.953 | 0.954 | 0.943 | **0.947** | **0.945** | **0.928** | **0.910** |

Key observations:
- MiniMax-Text-01 achieves the highest recall scores for context lengths ≥128k tokens
- Performance remains strong (0.910) even at 1M tokens
- The model shows minimal degradation as context length increases
- At 8k tokens, it achieves the best performance (0.961) among all compared models

Sources: [MiniMax-Text-01-Model-Card.md:100-107]()

## Architecture Integration

MR-NIAH evaluation integrates with the broader MiniMax model evaluation framework as shown below:

```mermaid
flowchart TD
    subgraph "MiniMax Model Family"
        TextModel["MiniMax-Text-01\n456B Parameter LLM"]
        VLModel["MiniMax-VL-01\nMultimodal LLM"]
    end
    
    subgraph "Deployment Paths"
        HF["HuggingFace\nIntegration"]
        vLLM["vLLM\nDeployment"]
    end
    
    subgraph "Evaluation Framework"
        CoreBench["Core Academic\nBenchmarks"]
        LongBench["Long Context\nEvaluations"]
        
        subgraph "MR-NIAH"
            MRNIAH_Prep["Dataset\nPreparation"]
            MRNIAH_Run["Evaluation\nExecution"]
            MRNIAH_Score["Response\nScoring"]
            MRNIAH_Analyze["Performance\nAnalysis"]
            
            MRNIAH_Prep --> MRNIAH_Run
            MRNIAH_Run --> MRNIAH_Score
            MRNIAH_Score --> MRNIAH_Analyze
        end
        
        CoreBench -.-> LongBench
        LongBench --> MRNIAH
    end
    
    TextModel --> HF
    TextModel --> vLLM
    VLModel --> HF
    
    HF --> CoreBench
    vLLM --> CoreBench
    HF --> MRNIAH_Run
    vLLM --> MRNIAH_Run
```

Sources: [MiniMax-Text-01-Model-Card.md:42-108]()

## Running MR-NIAH Evaluations

To evaluate a model using the MR-NIAH benchmark:

1. Generate responses for each example in the dataset using your model
2. Use the scoring script to calculate performance metrics:

```bash
python score.py --input_dir path/to/model/responses --language english
```

The script will output detailed scores including:
- Overall recall performance across different context lengths
- Performance at different injection points (25%, 50%, 75%)
- Comparative metrics against reference scores

Sources: [evaluation/MR-NIAH/README.md:74-90]()

## Visualization of MR-NIAH Results

MiniMax-Text-01 shows strong long-context recall capabilities in the 4M Needle In A Haystack test, as visualized in the model card:

![NIAH results visualization](figures/niah.png)

This indicates that the hybrid attention mechanism employed by MiniMax-Text-01, which combines Lightning Attention with Softmax Attention, effectively maintains information over very long contexts.

Sources: [MiniMax-Text-01-Model-Card.md:95-98]()

## Relationship to Other Long-Context Evaluations

The MR-NIAH evaluation complements other long-context benchmarks used to evaluate MiniMax-Text-01:

| **Long Context Benchmark** | **Focus Area** | **Key Metrics** |
|---------------------------|----------------|-----------------|
| MR-NIAH | Information recall at distance | Recall accuracy by position |
| LongBench v2 | Diverse long-context tasks | Overall, easy/hard, short/medium/long scores |
| MTOB (Multilingual Translation with Book context) | Translation with context | ChrF and BLEURT scores, Δ half/full book |
| Ruler | Context window capacity | Average recall by context length |

Together, these evaluations provide a comprehensive assessment of a model's ability to handle long contexts across different tasks and scenarios.

Sources: [MiniMax-Text-01-Model-Card.md:100-142]()

## Conclusion

The MR-NIAH evaluation framework serves as a rigorous benchmark for assessing long-context retrieval capabilities in large language models. MiniMax-Text-01's strong performance on this benchmark demonstrates its effectiveness in maintaining and recalling information over extremely long contexts, making it well-suited for applications requiring extended conversational memory.

The evaluation results show that MiniMax-Text-01's architecture—particularly its hybrid attention mechanism combining Lightning Attention and Softmax Attention—successfully addresses the challenges of information retrieval in long contexts up to and exceeding 1 million tokens.

Sources: [MiniMax-Text-01-Model-Card.md:42-47](), [evaluation/MR-NIAH/README.md:4-17]()

---

# Page: Licensing and Legal Information

# Licensing and Legal Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE-MODEL](LICENSE-MODEL)
- [README.md](README.md)

</details>



This page provides a comprehensive overview of the licensing terms, permitted uses, and restrictions that apply to the MiniMax-01 models (MiniMax-Text-01 and MiniMax-VL-01). For information about the models' technical capabilities and architecture, see [Models](#2). For deployment information, see [Deployment](#3).

## License Structure Overview

The MiniMax-01 repository employs a dual licensing approach:

1. **MiniMax Model License** - Governs the model materials (weights, inference code, etc.)
2. **MIT License** - Applies to the repository code

```mermaid
flowchart TD
    subgraph "MiniMax-01 Repository"
        Model["Model Materials<br>(weights, inference code)"]
        Code["Repository Code"]
    end
    
    Model -->|"Licensed under"| ModelLicense["MiniMax Model License"]
    Code -->|"Licensed under"| CodeLicense["MIT License"]
    
    ModelLicense -->|"Includes"| PermittedUses["Permitted Uses"]
    ModelLicense -->|"Includes"| Prohibitions["Prohibited Uses"]
    ModelLicense -->|"Includes"| RedistributionTerms["Redistribution Terms"]
    ModelLicense -->|"Includes"| Disclaimers["Disclaimers and Limitations"]
```

Sources: [README.md:36-41](), [LICENSE-MODEL:1-10]()

## The MiniMax Model License

The MiniMax Model License was released on January 15, 2025, and grants users a non-exclusive, worldwide, and royalty-free limited license to use the model materials.

### License Scope and Definitions

The license defines and covers the "Model Materials," which include:

| Component | Description |
|-----------|-------------|
| Foundation Models | MiniMax-Text-01 and MiniMax-VL-01 |
| Model Weights | Trained parameters for both models |
| Code Components | Inference, training, and fine-tuning code |
| Documentation | Source code, scripts, specifications, manuals |

```mermaid
graph TD
    ModelMaterials["Model Materials"]
    Models["Foundation Models<br>MiniMax-Text-01<br>MiniMax-VL-01"]
    Weights["Trained Model Weights"]
    InferenceCode["Inference-enabling Code"]
    TrainingCode["Training-enabling Code"]
    FineTuningCode["Fine-tuning Code"]
    Documentation["Documentation"]
    
    ModelMaterials --> Models
    ModelMaterials --> Weights
    ModelMaterials --> InferenceCode
    ModelMaterials --> TrainingCode
    ModelMaterials --> FineTuningCode
    ModelMaterials --> Documentation
```

Sources: [LICENSE-MODEL:6-10]()

### Rights Granted

The MiniMax Model License grants users the following rights regarding the model materials:

```mermaid
graph LR
    License["MiniMax Model License"]
    
    License -->|"Grants Rights to"| Use["Use"]
    License -->|"Grants Rights to"| Reproduce["Reproduce"]
    License -->|"Grants Rights to"| Distribute["Distribute"]
    License -->|"Grants Rights to"| Copy["Copy"]
    License -->|"Grants Rights to"| Create["Create Derivative Works"]
    License -->|"Grants Rights to"| Modify["Make Modifications"]
```

Sources: [LICENSE-MODEL:14]()

### Redistribution Requirements

When redistributing the Model Materials or derivative works, users must comply with specific requirements:

1. Include a copy of the MiniMax Model License with any redistributed materials
2. Add prominent notices for any modified files stating that changes were made
3. Retain the attribution notice in a "Notice" text file:
   ```
   MiniMax AI model is licensed under the MiniMax Model License, Copyright © MiniMax. All Rights Reserved.
   ```
4. Comply with applicable laws and regulations, including trade compliance laws
5. Adhere to the Prohibited Uses Policy

Users may add their own copyright statements to modifications and provide additional license terms for their modifications, as long as the use, reproduction, and distribution otherwise complies with the MiniMax Model License.

```mermaid
flowchart TD
    Redistribution["Redistribution of<br>Model Materials"]
    
    Redistribution --> License["Include MiniMax<br>Model License"]
    Redistribution --> Notice["Include notices<br>for modified files"]
    Redistribution --> Attribution["Retain attribution<br>notice"]
    Redistribution --> Compliance["Comply with laws<br>and regulations"]
    Redistribution --> ProhibitedUses["Adhere to<br>Prohibited Uses Policy"]
    
    Modifications["User Modifications"]
    Modifications --> OwnCopyright["May add own<br>copyright statement"]
    Modifications --> AdditionalTerms["May provide additional<br>license terms"]
```

Sources: [LICENSE-MODEL:15-18]()

### Prohibited Uses

The license explicitly prohibits using the models or derivatives for the following purposes:

```mermaid
graph TD
    ProhibitedUses["Prohibited Uses"]
    
    ProhibitedUses --> IllegalActivity["Violate laws or<br>infringe third-party rights"]
    ProhibitedUses --> Military["Military purposes"]
    ProhibitedUses --> HarmToMinors["Exploit or harm minors"]
    ProhibitedUses --> Misinformation["Generate false information<br>with intent to harm"]
    ProhibitedUses --> IllegalContent["Generate illegal content"]
    ProhibitedUses --> PII["Misuse personally<br>identifiable information"]
    ProhibitedUses --> Defamation["Defame, disparage,<br>or harass"]
    ProhibitedUses --> AutomatedDecisions["Conduct harmful automated<br>decision-making"]
    ProhibitedUses --> Discrimination["Promote discrimination<br>or hate speech"]
```

Sources: [LICENSE-MODEL:33-43]()

### Disclaimers and Limitations

The license includes several important disclaimers and limitations:

1. **No Warranty**: The Model Materials are provided "as is" without warranties of any kind
2. **Limitation of Liability**: MiniMax is not liable for any lost profits or indirect, special, consequential, incidental, exemplary, or punitive damages
3. **Intellectual Property**:
   - No trademark license is granted to use MiniMax's trade names, trademarks, etc.
   - For derivative works made by users, the user owns those works (subject to MiniMax's ownership of the original materials)
   - If a user initiates litigation against MiniMax alleging infringement, all licenses granted to that user terminate
   - Users must indemnify MiniMax against third-party claims arising from their use of the Model Materials

Sources: [LICENSE-MODEL:20-27]()

### Term and Termination

The license remains in effect until terminated. MiniMax can terminate the license if the user breaches any term or condition. Upon termination, users must delete and cease use of the Model Materials.

Sections covering disclaimers of warranty, limitation of liability, and governing law/jurisdiction survive termination.

```mermaid
flowchart TD
    Term["License Term"]
    Term --> Commencement["Commences upon<br>acceptance/access"]
    Term --> Continuation["Continues until<br>terminated"]
    
    Termination["Termination"]
    Termination --> Breach["MiniMax can terminate<br>if user breaches terms"]
    Termination --> UserObligations["User must delete and<br>cease use of materials"]
    Termination --> Survival["Survival of Sections 3, 4, 7<br>(Disclaimers, Limitations, Governing Law)"]
```

Sources: [LICENSE-MODEL:29]()

### Governing Law and Jurisdiction

The license is governed by the laws of Singapore without regard to choice of law principles. Any disputes are to be resolved by arbitration administered by the Singapore International Arbitration Centre (SIAC).

Sources: [LICENSE-MODEL:31]()

## Repository Code License (MIT)

While the Model Materials are licensed under the MiniMax Model License, the code in the repository is licensed under the MIT License, which is a permissive open-source license allowing for commercial use, modification, distribution, and private use with minimal restrictions.

Sources: [README.md:39-41]()

## Legal Framework and Model Relationships

The following diagram illustrates the legal relationships between MiniMax, the models, and end users:

```mermaid
graph TD
    MiniMax["MiniMax AI"] -->|"Owns"| ModelMaterials["Model Materials"]
    ModelMaterials -->|"Licensed under"| ModelLicense["MiniMax Model License"]
    
    ModelMaterials -->|"Includes"| Text01["MiniMax-Text-01"]
    ModelMaterials -->|"Includes"| VL01["MiniMax-VL-01"]
    
    ModelLicense -->|"Grants"| Rights["Rights to Use, Reproduce,<br>Distribute, Modify"]
    ModelLicense -->|"Requires"| Compliance["Compliance with<br>Redistribution Requirements"]
    ModelLicense -->|"Prohibits"| ProhibitedUses["Prohibited Uses"]
    
    User["End Users / Licensees"] -->|"Subject to"| ModelLicense
    User -->|"May Create"| Derivatives["Derivative Works"]
    Derivatives -->|"Subject to"| ModelLicense
    Derivatives -->|"May include"| UserTerms["Additional Terms<br>from Users"]
    
    User -->|"Must not engage in"| ProhibitedUses
```

Sources: [LICENSE-MODEL:1-43]()

## License Application to Deployment Methods

The license applies regardless of how you deploy the models. This diagram illustrates the relationship between the license and different deployment methods:

```mermaid
flowchart TD
    ModelLicense["MiniMax Model License"]
    
    ModelLicense -->|"Applies to"| Models["Model Materials<br>MiniMax-Text-01<br>MiniMax-VL-01"]
    
    Models -->|"Deployed via"| vLLM["vLLM_Deployment<br>(production deployment)"]
    Models -->|"Deployed via"| HF["HuggingFace_Integration<br>(AutoModelForCausalLM)"]
    Models -->|"Deployed via"| API["MiniMax_API<br>(online service)"]
    Models -->|"Deployed via"| MCP["MiniMax_MCP_Server<br>(multimodal capabilities)"]
    
    ModelLicense -.->|"Governs use via"| vLLM
    ModelLicense -.->|"Governs use via"| HF
    ModelLicense -.->|"Governs use via"| API
    ModelLicense -.->|"Governs use via"| MCP
```

Sources: [README.md:345-353](), [README.md:370-371]()

## Practical Implications for Users

The licensing terms have several practical implications for users of the MiniMax models:

| Activity | Permitted | Requirements/Limitations |
|----------|-----------|--------------------------|
| Using the models for research | ✅ | Must comply with Prohibited Uses Policy |
| Using the models in commercial applications | ✅ | Must comply with Prohibited Uses Policy |
| Fine-tuning the models | ✅ | Resulting model still subject to license terms |
| Distributing the models | ✅ | Must include license and attribution |
| Creating and distributing derivatives | ✅ | Must include license and attribution |
| Adding your own copyright to derivatives | ✅ | Original license still applies to base materials |
| Using models for military purposes | ❌ | Explicitly prohibited |
| Using models to generate harmful content | ❌ | Explicitly prohibited |
| Using models for discrimination | ❌ | Explicitly prohibited |
| Claiming the models as your own | ❌ | Attribution required |

Sources: [LICENSE-MODEL:14-43]()

## How to Comply with Attribution Requirements

When redistributing the Model Materials or derivative works, ensure you:

1. Include a complete copy of the MiniMax Model License
2. Include the attribution notice in a "Notice" text file:
   ```
   MiniMax AI model is licensed under the MiniMax Model License, Copyright © MiniMax. All Rights Reserved.
   ```
3. Add notices to any modified files indicating that changes were made

Sources: [LICENSE-MODEL:16-17]()

---

# Page: API and Integration

# API and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MiniMax-Text-01-Model-Card.md](MiniMax-Text-01-Model-Card.md)
- [MiniMax-VL-01-Model-Card.md](MiniMax-VL-01-Model-Card.md)
- [README.md](README.md)

</details>



This document provides detailed information about the various ways developers can integrate MiniMax's foundation models into their applications. It covers the official MiniMax API Platform, online chatbot, MCP server, and other integration methods such as HuggingFace Hub and vLLM deployment. For details about the model architectures, please refer to [Models](#2) and [Technical Architecture](#2.3), and for deployment information, see [Deployment](#3).

## 1. Integration Options Overview

MiniMax offers multiple integration pathways for developers, each designed for different use cases and deployment scenarios.

```mermaid
flowchart LR
    subgraph "Integration Pathways"
        direction TB
        
        API["MiniMax API Platform<br>REST API"]
        Chatbot["MiniMax Chatbot<br>Web Interface"]
        MCP["MiniMax MCP Server<br>Self-hosted Multimodal Server"]
        HF["HuggingFace Integration<br>Direct Model Access"]
        VLLM["vLLM Deployment<br>Production Serving"]
    end
    
    subgraph "Models"
        Text01["MiniMax-Text-01<br>456B Parameters"]
        VL01["MiniMax-VL-01<br>Multimodal"]
    end
    
    subgraph "Applications"
        WebApp["Web Applications"]
        Mobile["Mobile Applications"]
        Backend["Backend Services"]
        Research["Research & Evaluation"]
        Production["Production Systems"]
    end
    
    Text01 ----> API
    VL01 ----> API
    Text01 ----> Chatbot
    VL01 ----> Chatbot
    Text01 ----> MCP
    VL01 ----> MCP
    Text01 ----> HF
    VL01 ----> HF
    Text01 ----> VLLM
    
    API --> WebApp
    API --> Mobile
    API --> Backend
    Chatbot --> WebApp
    MCP --> Backend
    MCP --> Production
    HF --> Research
    VLLM --> Production
    VLLM --> Backend
```

Sources: [README.md:369-371]()

### Integration Methods Comparison

| Integration Method | Best For | Key Features | Setup Complexity | Customization | Deployment |
|-------------------|----------|--------------|------------------|--------------|------------|
| MiniMax API Platform | Quick integration with minimal setup | Ready-to-use endpoints, managed service | Low | Limited | Cloud-based |
| MiniMax Chatbot | End-user applications, demo environments | User-friendly interface, search capabilities | Minimal | Limited | Cloud-based |
| MiniMax MCP Server | Self-hosted multimodal applications | Video/image generation, speech synthesis, voice cloning | Medium | High | Self-hosted |
| HuggingFace Integration | Research, experimentation, custom applications | Full model control, customizable inference | High | Very High | Self-managed |
| vLLM Deployment | High-performance production environments | Efficient memory usage, high throughput | High | High | Self-managed |

Sources: [README.md:345-354](), [README.md:369-371]()

## 2. MiniMax API Platform

The MiniMax API Platform offers a managed service for accessing MiniMax models through REST API endpoints, allowing for straightforward integration into applications without the need to manage model deployment.

```mermaid
sequenceDiagram
    participant "Client Application" as Client
    participant "MiniMax API Platform" as API
    participant "MiniMax Models" as Models
    
    Client->>API: Authentication Request (API Key)
    API->>Client: Authentication Confirmation
    
    Client->>API: Text Generation Request
    API->>Models: Process with MiniMax-Text-01
    Models->>API: Generated Response
    API->>Client: Return Response
    
    Client->>API: Image Understanding Request
    API->>Models: Process with MiniMax-VL-01
    Models->>API: Generated Analysis
    API->>Client: Return Response
```

Sources: [README.md:20-22]()

### API Access

To access the MiniMax API Platform, you need to:

1. Register for an account at [https://www.minimax.io/platform](https://www.minimax.io/platform)
2. Obtain an API key from the developer dashboard
3. Use the key to authenticate your API requests

### API Endpoints

The MiniMax API Platform provides endpoints for both text-only and multimodal operations:

- Text generation and completion
- Chat-based interactions
- Image understanding and description
- Combined image and text processing

For full API documentation and up-to-date endpoints, refer to the official documentation at the MiniMax platform.

Sources: [README.md:20-22]()

## 3. MiniMax Chatbot

The MiniMax Chatbot provides a web-based interface for interacting with the MiniMax models, featuring online search capabilities.

```mermaid
flowchart TD
    subgraph "MiniMax Chatbot Interface"
        UI["Web Interface"]
        Session["Session Management"]
        History["Conversation History"]
        Search["Online Search"]
    end
    
    subgraph "Backend Services"
        Text["MiniMax-Text-01 Engine"]
        VL["MiniMax-VL-01 Engine"]
        SearchEngine["Search Engine Integration"]
    end
    
    User["End User"] --> UI
    UI --> Session
    Session --> History
    UI --> Search
    
    Session --> Text
    Session --> VL
    Search --> SearchEngine
    SearchEngine --> Session
```

The chatbot is accessible at [https://chat.minimax.io/](https://chat.minimax.io/) and offers a user-friendly way to interact with both MiniMax-Text-01 and MiniMax-VL-01 models without requiring any technical setup.

Sources: [README.md:17-19]()

## 4. MiniMax MCP Server

The MiniMax MCP (Multimodal Content Production) Server is a self-hosted solution that provides extended capabilities beyond basic text and image understanding.

```mermaid
flowchart LR
    subgraph "MiniMax MCP Server"
        direction TB
        API["API Server"]
        Models["Models"]
        
        subgraph "Generator Modules"
            VideoGen["VideoGenerator"]
            ImageGen["ImageGenerator"]
            SpeechSynth["SpeechSynthesizer"]
            VoiceClone["VoiceCloner"]
        end
    end
    
    subgraph "Client Applications"
        WebClient["Web Applications"]
        MobileClient["Mobile Applications"]
        ServerClient["Server Applications"]
    end
    
    Models --> API
    VideoGen --> API
    ImageGen --> API
    SpeechSynth --> API
    VoiceClone --> API
    
    WebClient --> API
    MobileClient --> API
    ServerClient --> API
```

### MCP Server Features

The MCP Server extends the capabilities of the base MiniMax models with additional content generation features:

- **Video Generation**: Create videos from text prompts or image inputs
- **Image Generation**: Generate images based on text descriptions
- **Speech Synthesis**: Convert text to natural-sounding speech
- **Voice Cloning**: Replicate voices based on audio samples

### MCP Server Setup

For detailed setup instructions and usage examples, visit the [MiniMax MCP repository](https://github.com/MiniMax-AI/MiniMax-MCP).

Sources: [README.md:23-25](), [README.md:369-371]()

## 5. HuggingFace Integration

Both MiniMax-Text-01 and MiniMax-VL-01 models are available through the HuggingFace Hub, allowing for direct integration using the transformers library.

```mermaid
classDiagram
    class AutoModelForCausalLM {
        +from_pretrained()
        +generate()
    }
    
    class AutoTokenizer {
        +from_pretrained()
        +apply_chat_template()
        +batch_decode()
    }
    
    class AutoProcessor {
        +from_pretrained()
        +__call__()
    }
    
    class QuantoConfig {
        +weights
        +modules_to_not_convert
    }
    
    class GenerationConfig {
        +max_new_tokens
        +eos_token_id
        +use_cache
    }
    
    class MiniMaxTextModel {
        +embed_tokens
        +layers[]
        +norm
        +lm_head
    }
    
    class MiniMaxVLModel {
        +vision_tower
        +language_model
        +multi_modal_projector
    }
    
    AutoModelForCausalLM --> MiniMaxTextModel : loads
    AutoModelForCausalLM --> MiniMaxVLModel : loads
    AutoTokenizer --> MiniMaxTextModel : processes input for
    AutoProcessor --> MiniMaxVLModel : processes input for
    QuantoConfig --> AutoModelForCausalLM : configures
    GenerationConfig --> AutoModelForCausalLM : configures
```

### 5.1 MiniMax-Text-01 HuggingFace Integration

The following steps outline how to use MiniMax-Text-01 through HuggingFace:

1. **Load the model configuration** to access model parameters
2. **Configure quantization** to optimize memory usage
3. **Set up device mapping** for multi-GPU deployment
4. **Load the tokenizer** and prepare input
5. **Load the model** with appropriate settings
6. **Generate text** using the model

For specific implementation details, refer to the code example in the README.

Sources: [README.md:189-255](), [MiniMax-Text-01-Model-Card.md:147-213]()

### 5.2 MiniMax-VL-01 HuggingFace Integration

MiniMax-VL-01 integration follows a similar pattern with additional steps for image processing:

1. **Load the model configuration** to access model parameters
2. **Configure quantization** with vision-specific settings
3. **Set up device mapping** including vision components
4. **Load the processor** for handling both text and images
5. **Process the input** (images and text)
6. **Load the model** with appropriate settings
7. **Generate text** based on the multimodal input

For specific implementation details, refer to the code example in the README.

Sources: [README.md:257-342](), [MiniMax-VL-01-Model-Card.md:82-166]()

## 6. vLLM Deployment

For production environments requiring high performance, MiniMax recommends deploying MiniMax-Text-01 using vLLM, which provides optimized serving capabilities.

```mermaid
flowchart TD
    subgraph "vLLM Deployment Architecture"
        Docker["Docker Container<br>vllm/vllm-openai:v0.7.1"]
        Server["OpenAI-compatible API Server"]
        
        subgraph "Performance Optimizations"
            TensorParallel["Tensor Parallelism<br>8x GPUs"]
            PagedAttention["Paged Attention<br>Memory Efficiency"]
            Quantization["Int8 Quantization<br>experts_int8"]
            ContinuousBatching["Continuous Batching"]
        end
    end
    
    subgraph "Client Interactions"
        REST["REST API Clients"]
        Python["Python SDK"]
        Apps["Applications"]
    end
    
    Docker --> Server
    Server --> TensorParallel
    Server --> PagedAttention
    Server --> Quantization
    Server --> ContinuousBatching
    
    REST --> Server
    Python --> Server
    Apps --> REST
    Apps --> Python
```

### vLLM Benefits

vLLM provides several advantages for production deployments:

- **Outstanding throughput performance**: Efficiently process multiple requests
- **Efficient memory management**: Optimize GPU memory usage with paged attention
- **Powerful batch processing**: Handle multiple requests concurrently
- **Optimized underlying performance**: Leverage GPU acceleration effectively

### vLLM Setup

For detailed vLLM deployment instructions, MiniMax provides a separate guide accessible in the repository at [docs/vllm_deployment_guild.md]().

Sources: [README.md:345-354]()

## 7. Contact and Support

For questions or support regarding API integration and usage, you can contact the MiniMax team at [model@minimaxi.com](mailto:model@minimaxi.com).

Sources: [README.md:372](), [MiniMax-Text-01-Model-Card.md:232](), [MiniMax-VL-01-Model-Card.md:185]()