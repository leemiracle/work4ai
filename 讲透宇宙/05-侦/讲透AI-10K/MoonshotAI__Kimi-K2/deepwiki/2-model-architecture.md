<!-- source: DeepWiki mcp.deepwiki.com · repo MoonshotAI/Kimi-K2 · page 2 Model Architecture · fetched 2026-11-19 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive technical overview of the Kimi K2 model architecture, covering the mixture-of-experts design, training infrastructure, and technical specifications. For detailed implementation specifics of the MoE system, see [MoE Architecture Details](#2.1). For information about the differences between model variants, see [Model Variants](#2.2).

## Architecture Overview

Kimi K2 implements a large-scale Mixture-of-Experts (MoE) architecture with 1 trillion total parameters and 32 billion activated parameters per forward pass. The model consists of 61 layers total, with 60 MoE layers and 1 dense layer, utilizing Multi-Head Latent Attention (MLA) and SwiGLU activation functions.

```mermaid
graph TB
    subgraph "Kimi K2 Model Architecture"
        Input["Input Tokens<br/>Vocabulary: 160K"]
        
        subgraph "Layer Stack (61 layers)"
            MoELayers["60 MoE Layers<br/>384 experts each<br/>8 selected per token"]
            DenseLayer["1 Dense Layer<br/>Full activation"]
            SharedExpert["1 Shared Expert<br/>per MoE layer"]
        end
        
        subgraph "Attention Mechanism"
            MLA["Multi-Head Latent Attention<br/>64 heads<br/>7168 hidden dim"]
            ContextWindow["128K context length"]
        end
        
        subgraph "Expert Selection"
            Gating["Expert Gating Network<br/>Top-8 selection"]
            LoadBalancing["Load Balancing<br/>Auxiliary loss"]
        end
        
        subgraph "Activation & Output"
            SwiGLU["SwiGLU Activation<br/>2048 dim per expert"]
            Output["Output Logits<br/>160K vocab"]
        end
    end
    
    Input --> MoELayers
    MoELayers --> DenseLayer
    MoELayers --> MLA
    MLA --> ContextWindow
    MoELayers --> Gating
    Gating --> SharedExpert
    Gating --> LoadBalancing
    MoELayers --> SwiGLU
    DenseLayer --> Output
```

**Sources:** [README.md:47-69]()

## Core Architectural Components

The Kimi K2 architecture is built around several key technical components that work together to achieve high performance while maintaining computational efficiency through sparse activation.

### MoE Layer Structure

Each MoE layer contains 384 experts with a top-8 selection mechanism, meaning only 8 experts are activated for each token during forward pass. This design allows the model to have a large total parameter count while keeping the computational cost manageable.

```mermaid
graph LR
    subgraph "Single MoE Layer"
        InputToken["input_token"]
        
        subgraph "Expert Pool"
            Expert1["expert_0<br/>2048 hidden"]
            Expert2["expert_1<br/>2048 hidden"]
            ExpertN["expert_383<br/>2048 hidden"]
        end
        
        subgraph "Selection Logic"
            GatingNetwork["gating_network"]
            TopKSelection["top_k_selection<br/>k=8"]
            LoadBalancer["load_balancer"]
        end
        
        subgraph "Shared Components"
            SharedExpert["shared_expert<br/>Always active"]
            AttentionBlock["attention_block<br/>MLA mechanism"]
        end
        
        OutputToken["output_token"]
    end
    
    InputToken --> GatingNetwork
    GatingNetwork --> TopKSelection
    TopKSelection --> Expert1
    TopKSelection --> Expert2
    TopKSelection --> ExpertN
    InputToken --> SharedExpert
    InputToken --> AttentionBlock
    Expert1 --> OutputToken
    Expert2 --> OutputToken
    ExpertN --> OutputToken
    SharedExpert --> OutputToken
    AttentionBlock --> OutputToken
    TopKSelection --> LoadBalancer
```

**Sources:** [README.md:54-65]()

### Training Architecture

The model was trained using the Muon optimizer on 15.5 trillion tokens with specialized techniques to prevent training instability at scale.

| Component | Specification |
|-----------|--------------|
| Training Data | 15.5T tokens |
| Optimizer | Muon with MuonClip |
| Training Stability | Zero instability reported |
| Parameter Efficiency | 32B activated / 1T total (3.2% activation) |
| Expert Utilization | Load balancing with auxiliary loss |

**Sources:** [README.md:30-35]()

## Model Specifications

The following table provides the complete technical specifications for the Kimi K2 architecture:

| Specification | Value |
|---------------|--------|
| **Architecture** | Mixture-of-Experts (MoE) |
| **Total Parameters** | 1T |
| **Activated Parameters** | 32B |
| **Number of Layers** | 61 (60 MoE + 1 Dense) |
| **Number of Dense Layers** | 1 |
| **Attention Hidden Dimension** | 7168 |
| **MoE Hidden Dimension** (per Expert) | 2048 |
| **Number of Attention Heads** | 64 |
| **Number of Experts** | 384 |
| **Selected Experts per Token** | 8 |
| **Number of Shared Experts** | 1 |
| **Vocabulary Size** | 160K |
| **Context Length** | 128K |
| **Attention Mechanism** | MLA (Multi-Head Latent Attention) |
| **Activation Function** | SwiGLU |

**Sources:** [README.md:47-69]()

## Architecture Benefits

The MoE design provides several key advantages:

- **Computational Efficiency**: Only 32B of the 1T parameters are activated per forward pass, reducing inference costs
- **Scalability**: The architecture supports scaling to trillion-parameter models while maintaining training stability
- **Specialization**: Different experts can specialize in different types of content or reasoning patterns
- **Load Balancing**: Auxiliary losses ensure balanced expert utilization during training

For implementation details of the expert selection mechanism and gating networks, see [MoE Architecture Details](#2.1). For information about how this architecture is adapted for the Base and Instruct variants, see [Model Variants](#2.2).

**Sources:** [README.md:28-40]()

---

