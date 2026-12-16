<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-01 · page 1 Overview · fetched 2026-12-14 -->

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

