<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama-models · page 10 Model Versions · fetched 2026-11-26 -->

# Model Versions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/llama3_1/MODEL_CARD.md](models/llama3_1/MODEL_CARD.md)
- [models/llama3_1/eval_details.md](models/llama3_1/eval_details.md)

</details>



This document provides an overview of the different Llama model versions available in this repository, their key capabilities, and architectural evolution. It serves as a high-level guide to help users understand the progression of model families and choose the appropriate version for their use case.

For detailed information about specific model versions, including evaluation benchmarks, implementation details, and usage examples, see the individual model documentation: [Llama 3.1](#10.1), [Llama 3.2](#10.2), [Llama 3.3](#10.3), and [Llama 4](#10.4). For information about model loading and generation workflows, see [Model Loading and Generation](#6).

## Model Family Evolution

The Llama model family has evolved through several major releases, each introducing new capabilities and architectural improvements. The following diagram shows the chronological progression and key milestones:

### Model Version Timeline

```mermaid
timeline
    title "Llama Model Evolution Timeline"
    
    section 2024
        Apr 2024 : Llama 3
                 : "Text generation"
                 : "Standard transformer"
        
        Jul 2024 : Llama 3.1
                 : "128K context length"
                 : "Multilingual support"
                 : "15T+ tokens training"
        
        Sep 2024 : Llama 3.2
                 : "Smaller variants (1B/3B)"
                 : "Edge deployment focus"
        
        Dec 2024 : Llama 3.3
                 : "Advanced tool calling"
                 : "Function integration"
    
    section 2025
        2025     : Llama 4
                 : "Multimodal capabilities"
                 : "Mixture of Experts (MoE)"
                 : "Vision understanding"
```

Sources: [models/llama3_1/MODEL_CARD.md:82]()

## Architecture and Capability Matrix

The following table summarizes the key characteristics of each model version:

| Model Version | Release Date | Context Length | Parameter Sizes | Key Capabilities | Architecture |
|---------------|--------------|----------------|-----------------|------------------|--------------|
| Llama 3 | April 2024 | 8K | 8B, 70B | Text generation, Chat | Standard Transformer |
| Llama 3.1 | July 2024 | 128K | 8B, 70B, 405B | Multilingual, Long context | Optimized Transformer + GQA |
| Llama 3.2 | September 2024 | 128K | 1B, 3B, 11B, 90B | Edge deployment, Vision | Lightweight variants |
| Llama 3.3 | December 2024 | 128K | 70B | Advanced tool calling | Enhanced function integration |
| Llama 4 | 2025 | 128K+ | Multiple sizes | Multimodal, Vision, Audio | Mixture of Experts (MoE) |

Sources: [models/llama3_1/MODEL_CARD.md:10-75]()

## Model Architecture Evolution

The following diagram illustrates how the core architecture has evolved across model versions:

### Architecture Progression

```mermaid
graph TD
    subgraph "Llama 3 Family"
        L3["Llama 3<br/>Standard Transformer"]
        L31["Llama 3.1<br/>+ GQA<br/>+ Long Context"]
        L32["Llama 3.2<br/>+ Vision Components<br/>+ Lightweight Variants"]
        L33["Llama 3.3<br/>+ Tool Integration<br/>+ Function Calling"]
    end
    
    subgraph "Llama 4 Family"
        L4["Llama 4<br/>Multimodal MoE<br/>+ Vision Encoder<br/>+ Audio Processing"]
    end
    
    subgraph "Core Components"
        TRANS["Transformer Architecture"]
        GQA["Grouped-Query Attention"]
        VISION["Vision Encoder"]
        MOE["Mixture of Experts"]
        TOOLS["Tool Integration Layer"]
    end
    
    L3 --> L31
    L31 --> L32
    L32 --> L33
    L33 --> L4
    
    L3 --> TRANS
    L31 --> GQA
    L32 --> VISION
    L33 --> TOOLS
    L4 --> MOE
    
    style L4 fill:#f9f9f9
    style MOE fill:#f0f0f0
```

Sources: [models/llama3_1/MODEL_CARD.md:7]()

## Model Size Variants

Each model version offers different parameter sizes optimized for various deployment scenarios:

### Size Distribution by Version

```mermaid
graph LR
    subgraph "Model Sizes"
        direction TB
        
        subgraph "Llama 3.1"
            L31_8B["8B Parameters"]
            L31_70B["70B Parameters"] 
            L31_405B["405B Parameters"]
        end
        
        subgraph "Llama 3.2"
            L32_1B["1B Parameters"]
            L32_3B["3B Parameters"]
            L32_11B["11B Parameters"]
            L32_90B["90B Parameters"]
        end
        
        subgraph "Llama 3.3"
            L33_70B["70B Parameters"]
        end
        
        subgraph "Llama 4"
            L4_SIZES["Multiple MoE Variants"]
        end
    end
    
    subgraph "Use Cases"
        EDGE["Edge Deployment"]
        CLOUD["Cloud Inference"]
        RESEARCH["Research & Development"]
    end
    
    L32_1B --> EDGE
    L32_3B --> EDGE
    L31_8B --> CLOUD
    L31_70B --> CLOUD
    L31_405B --> RESEARCH
    L33_70B --> CLOUD
    L4_SIZES --> RESEARCH
```

Sources: [models/llama3_1/MODEL_CARD.md:36-74]()

## Performance Characteristics

### Training and Context Specifications

```mermaid
graph TD
    subgraph "Training Specifications"
        TOKENS["15T+ Tokens<br/>(Llama 3.1)"]
        CONTEXT["128K Context Length<br/>(Llama 3.1+)"]
        LANGS["8 Languages<br/>Multilingual Support"]
        GQA_TECH["Grouped-Query Attention<br/>All Models"]
    end
    
    subgraph "Hardware Requirements"
        GPU_8B["8B: Consumer GPU"]
        GPU_70B["70B: Multi-GPU Setup"]
        GPU_405B["405B: Cluster Deployment"]
    end
    
    subgraph "Deployment Targets"
        MOBILE["Mobile/Edge<br/>(1B-3B models)"]
        SERVER["Server Deployment<br/>(8B-70B models)"]
        DATACENTER["Data Center<br/>(405B+ models)"]
    end
    
    TOKENS --> GPU_8B
    CONTEXT --> GPU_70B
    LANGS --> GPU_405B
    GQA_TECH --> SERVER
    
    GPU_8B --> MOBILE
    GPU_70B --> SERVER
    GPU_405B --> DATACENTER
```

Sources: [models/llama3_1/MODEL_CARD.md:46-48](), [models/llama3_1/MODEL_CARD.md:104-177]()

## Version-Specific Capabilities

### Llama 3.1 Features
- **Context Length**: 128K tokens for all sizes
- **Parameter Sizes**: 8B, 70B, 405B variants
- **Languages**: English, German, French, Italian, Portuguese, Hindi, Spanish, Thai
- **Architecture**: Optimized transformer with Grouped-Query Attention (GQA)
- **Training Data**: 15T+ tokens with December 2023 knowledge cutoff

For comprehensive evaluation results and detailed benchmarks, see [Llama 3.1](#10.1).

### Llama 3.2 Features  
- **Lightweight Variants**: Specialized 1B and 3B models for edge deployment
- **Vision Capabilities**: Early multimodal support in select variants
- **Optimization Focus**: Enhanced efficiency for resource-constrained environments

For detailed specifications and usage patterns, see [Llama 3.2](#10.2).

### Llama 3.3 Features
- **Advanced Tool Calling**: Enhanced function integration and API interaction
- **Improved Reasoning**: Better performance on complex multi-step tasks
- **Function Schemas**: Support for structured tool definitions

For tool integration examples and prompt formats, see [Llama 3.3](#10.3).

### Llama 4 Features
- **Multimodal Architecture**: Native support for text, vision, and audio processing
- **Mixture of Experts**: MoE architecture for improved efficiency and capability
- **Vision Understanding**: Advanced image and video processing capabilities

For multimodal usage patterns and architecture details, see [Llama 4](#10.4).

## Model Selection Guide

### Capability-Based Selection

```mermaid
flowchart TD
    START["Select Model Version"]
    
    MULTIMODAL{"Need multimodal<br/>capabilities?"}
    TOOLS{"Need advanced<br/>tool calling?"}
    EDGE{"Edge deployment<br/>constraints?"}
    SIZE{"What parameter<br/>size needed?"}
    
    L4["Llama 4<br/>Multimodal MoE"]
    L33["Llama 3.3<br/>Advanced Tools"]
    L32["Llama 3.2<br/>Lightweight"]
    L31_SMALL["Llama 3.1 8B"]
    L31_MED["Llama 3.1 70B"]
    L31_LARGE["Llama 3.1 405B"]
    
    START --> MULTIMODAL
    MULTIMODAL -->|Yes| L4
    MULTIMODAL -->|No| TOOLS
    TOOLS -->|Yes| L33
    TOOLS -->|No| EDGE
    EDGE -->|Yes| L32
    EDGE -->|No| SIZE
    SIZE -->|Small| L31_SMALL
    SIZE -->|Medium| L31_MED
    SIZE -->|Large| L31_LARGE
```

Sources: [models/llama3_1/MODEL_CARD.md:91-96]()

## File Structure and Implementation

The model versions are organized in the repository with the following structure:

- `models/llama3_1/` - Contains Llama 3.1 model cards, evaluation details, and licensing
- `models/llama3_2/` - Llama 3.2 lightweight variants and vision models  
- `models/llama3_3/` - Llama 3.3 tool-calling enhancements
- `models/llama4/` - Llama 4 multimodal and MoE implementations

Each model directory contains:
- `MODEL_CARD.md` - Detailed model specifications and capabilities
- `eval_details.md` - Evaluation methodology and benchmark results
- `LICENSE` - Model-specific licensing terms
- Implementation-specific configuration files

Sources: [models/llama3_1/eval_details.md:1-5](), [models/llama3_1/MODEL_CARD.md:1-5]()

---

