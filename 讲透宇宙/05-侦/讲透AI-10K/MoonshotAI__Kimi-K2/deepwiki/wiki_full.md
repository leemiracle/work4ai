# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Kimi K2 system, a state-of-the-art mixture-of-experts (MoE) language model designed for agentic intelligence applications. Kimi K2 consists of two model variants optimized for different use cases: research and fine-tuning (`Kimi-K2-Base`) and production deployment (`Kimi-K2-Instruct`).

The system encompasses the complete infrastructure for deploying, accessing, and integrating large-scale MoE models with advanced tool calling capabilities. For detailed deployment configurations, see [Deployment Guide](#4). For implementation details of agentic capabilities, see [Tool Calling](#5).

**Sources:** [README.md:28-40]()

## System Architecture

Kimi K2 implements a sophisticated MoE architecture with 1 trillion total parameters and 32 billion activated parameters per token. The system is built around a core model architecture that supports both research and production workloads.

### Core Model Architecture

```mermaid
graph TB
    subgraph "Kimi K2 Core Architecture"
        BaseModel["Kimi-K2-Base<br/>Foundation Model<br/>1T Parameters"]
        InstructModel["Kimi-K2-Instruct<br/>Post-trained Model<br/>Agentic Capabilities"]
        
        BaseModel --> InstructModel
    end
    
    subgraph "MoE Architecture Details"
        MoELayers["60 MoE Layers<br/>384 Experts Total<br/>8 Selected per Token"]
        DenseLayer["1 Dense Layer<br/>Layer 61"]
        AttentionMech["MLA Attention<br/>64 Heads<br/>7168 Hidden Dim"]
        VocabSize["160K Vocabulary<br/>128K Context Length"]
        
        MoELayers --> DenseLayer
        AttentionMech --> MoELayers
        VocabSize --> AttentionMech
    end
    
    subgraph "Training Infrastructure"
        TrainingData["15.5T Tokens<br/>Training Dataset"]
        MuonOptimizer["Muon Optimizer<br/>MuonClip Techniques"]
        
        TrainingData --> MuonOptimizer
        MuonOptimizer --> BaseModel
    end
    
    style BaseModel fill:#e8f5e8
    style InstructModel fill:#e1f5fe
    style MoELayers fill:#f3e5f5
```

**Sources:** [README.md:47-69](), [README.md:28-36]()

### Model Variants and Use Cases

The system provides two distinct model variants optimized for different deployment scenarios:

| Model Variant | Purpose | Target Users | Capabilities |
|---------------|---------|--------------|--------------|
| `Kimi-K2-Base` | Foundation model for research and custom fine-tuning | Researchers, AI developers | Full control for fine-tuning, custom solutions |
| `Kimi-K2-Instruct` | Production-ready model with agentic capabilities | Application developers, end users | Drop-in chat, tool calling, reasoning |

The `Kimi-K2-Instruct` model specifically includes post-training optimizations for tool calling and agentic workflows, making it suitable for production applications requiring autonomous problem-solving capabilities.

**Sources:** [README.md:37-39]()

## Deployment and Access Architecture

Kimi K2 supports multiple deployment strategies and access methods to accommodate different infrastructure requirements and use cases.

### Deployment Infrastructure

```mermaid
graph TD
    subgraph "Model Distribution"
        HuggingFace["huggingface.co/moonshotai<br/>block-fp8 Format"]
        CloudAPI["platform.moonshot.ai<br/>Cloud API Service"]
    end
    
    subgraph "Inference Engines"
        vLLM["vLLM<br/>Tensor Parallelism ≤ 16"]
        SGLang["SGLang<br/>Prefill-Decode Disaggregation"]
        KTransformers["KTransformers<br/>CPU/AMX Optimization"]
        TensorRT["TensorRT-LLM<br/>Multi-node MPI"]
    end
    
    subgraph "API Compatibility"
        OpenAIAPI["OpenAI Compatible<br/>chat.completions.create"]
        AnthropicAPI["Anthropic Compatible<br/>Temperature Mapping"]
        DirectHTTP["Direct HTTP<br/>/completions endpoint"]
    end
    
    subgraph "Documentation Resources"
        DeployGuide["docs/deploy_guidance.md<br/>Engine-specific Instructions"]
        ToolGuide["docs/tool_call_guidance.md<br/>Implementation Patterns"]
    end
    
    HuggingFace --> vLLM
    HuggingFace --> SGLang
    HuggingFace --> KTransformers
    HuggingFace --> TensorRT
    
    CloudAPI --> OpenAIAPI
    CloudAPI --> AnthropicAPI
    vLLM --> OpenAIAPI
    SGLang --> OpenAIAPI
    
    DeployGuide --> vLLM
    DeployGuide --> SGLang
    DeployGuide --> TensorRT
    ToolGuide --> OpenAIAPI
    ToolGuide --> AnthropicAPI
```

**Sources:** [README.md:651-666](), [README.md:652-655]()

### Access Methods

The system provides multiple access methods to support different integration requirements:

- **Cloud API**: Direct access via `platform.moonshot.ai` with OpenAI and Anthropic-compatible endpoints
- **Local Deployment**: Self-hosted inference using supported engines with model checkpoints in `block-fp8` format
- **API Compatibility**: OpenAI-compatible `chat.completions.create` interface and Anthropic-compatible temperature mapping

The Anthropic-compatible API implements temperature mapping using the formula `real_temperature = request_temperature * 0.6` for better compatibility with existing applications.

**Sources:** [README.md:652-655](), [README.md:677-690]()

## Core Capabilities

### Agentic Intelligence and Tool Calling

Kimi K2's primary strength lies in its agentic capabilities, specifically designed for autonomous problem-solving and tool integration.

```mermaid
graph LR
    subgraph "Tool Calling Pipeline"
        UserQuery["User Query<br/>Natural Language"]
        ToolParser["Tool Call Parser<br/>kimi_k2 format"]
        ToolMap["tool_map Dictionary<br/>Python Callables"]
        ToolExecution["Tool Execution<br/>External Systems"]
        ResponseGen["Response Generation<br/>Contextual Results"]
    end
    
    subgraph "Tool Schema Definition"
        ToolSchema["tools Array<br/>OpenAI Function Format"]
        FunctionDef["function Definition<br/>name, description, parameters"]
        ParameterSchema["parameters Schema<br/>JSON Schema Format"]
    end
    
    subgraph "Implementation Patterns"
        SyncPattern["Synchronous Calls<br/>tool_call_with_client"]
        StreamPattern["Streaming Calls<br/>Chunk Aggregation"]
        ManualPattern["Manual Parsing<br/>Delimiter-based"]
    end
    
    UserQuery --> ToolParser
    ToolParser --> ToolMap
    ToolMap --> ToolExecution
    ToolExecution --> ResponseGen
    
    ToolSchema --> FunctionDef
    FunctionDef --> ParameterSchema
    ParameterSchema --> ToolParser
    
    ToolParser --> SyncPattern
    ToolParser --> StreamPattern
    ToolParser --> ManualPattern
```

**Sources:** [README.md:699-772](), [README.md:705-732]()

### Performance Characteristics

The system demonstrates state-of-the-art performance across multiple benchmarks:

- **Coding Tasks**: 53.7% on LiveCodeBench v6, 65.8% on SWE-bench Verified (single attempt)
- **Tool Use**: 70.6% on Tau2 retail, 76.5% on AceBench
- **Math & STEM**: 69.6% on AIME 2024, 97.4% on MATH-500
- **General Tasks**: 89.5% on MMLU, 89.8% on IFEval

**Sources:** [README.md:73-491]()

## Integration Ecosystem

The Kimi K2 ecosystem supports a comprehensive integration framework for building agentic applications:

### Tool Implementation Framework

```python
# Tool schema definition from README.md:711-727
tools = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Retrieve current weather information. Call this when the user asks about the weather.",
        "parameters": {
            "type": "object",
            "required": ["city"],
            "properties": {
                "city": {
                    "type": "string",
                    "description": "Name of the city"
                }
            }
        }
    }
}]
```

### Client Integration

The system supports seamless integration through standardized client interfaces:

- **OpenAI Client**: Standard `client.chat.completions.create()` interface
- **Temperature Settings**: Recommended temperature of `0.6` for `Kimi-K2-Instruct`
- **Streaming Support**: Real-time response streaming with chunk aggregation
- **Tool Choice**: Automatic tool selection with `tool_choice="auto"`

**Sources:** [README.md:677-690](), [README.md:734-767]()

## System Requirements and Licensing

Kimi K2 operates under a Modified MIT License with specific requirements for commercial usage and branding obligations. The system requires appropriate hardware infrastructure for local deployment, with recommendations varying by inference engine and parallelism strategy.

For detailed hardware requirements and multi-node configurations, see [Deployment Guide](#4). For licensing terms and commercial usage requirements, see [Legal and Licensing](#6).

**Sources:** [README.md:775-777](), [README.md:21]()

---

# Page: Model Architecture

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

# Page: MoE Architecture Details

# MoE Architecture Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a detailed technical explanation of the Mixture-of-Experts (MoE) architecture implemented in Kimi K2. It covers the expert selection mechanisms, gating strategies, layer structure, and integration with the attention mechanism. For information about model variants and their intended use cases, see [Model Variants](#2.2). For deployment-specific considerations related to the MoE architecture, see [Parallelism Strategies](#4.2).

## Architecture Overview

Kimi K2 implements a sparse MoE architecture with 1 trillion total parameters and 32 billion activated parameters per forward pass. The model achieves this sparsity through selective expert activation, where only 8 out of 384 experts are activated for each token.

### MoE Architecture Diagram

```mermaid
graph TB
    subgraph "Kimi K2 MoE Architecture"
        Input["Input Tokens<br/>vocab_size: 160K"]
        
        subgraph "Layer Structure"
            DenseLayer["Dense Layer<br/>(1 layer)"]
            MoELayers["MoE Layers<br/>(60 layers)"]
        end
        
        subgraph "Single MoE Layer"
            MLAAttention["MLA Attention<br/>heads: 64<br/>hidden_dim: 7168"]
            ExpertPool["Expert Pool<br/>384 experts<br/>hidden_dim: 2048 each"]
            SharedExpert["Shared Expert<br/>(1 expert)"]
            GatingNetwork["Gating Network<br/>Top-8 Selection"]
        end
        
        subgraph "Expert Selection"
            TokenRouter["Token Router"]
            TopKSelection["Top-K Selection<br/>k=8"]
            LoadBalancing["Load Balancing"]
        end
        
        Input --> DenseLayer
        DenseLayer --> MoELayers
        MoELayers --> MLAAttention
        MLAAttention --> GatingNetwork
        GatingNetwork --> TokenRouter
        TokenRouter --> TopKSelection
        TopKSelection --> ExpertPool
        ExpertPool --> SharedExpert
        SharedExpert --> LoadBalancing
    end
```

Sources: [README.md:47-69]()

## Expert Selection and Gating

The MoE architecture uses a learned gating network to route tokens to the most appropriate experts. Each token is processed by exactly 8 experts selected from the pool of 384 available experts, plus 1 shared expert that processes all tokens.

### Expert Selection Flow

```mermaid
graph LR
    subgraph "Token Processing Pipeline"
        Token["Input Token"]
        GateLogits["Gate Logits<br/>384 dimensions"]
        TopK["Top-K Selection<br/>k=8"]
        SelectedExperts["Selected Experts<br/>8 active"]
        SharedExpert["Shared Expert<br/>always active"]
        WeightedSum["Weighted Sum<br/>gate_weights * expert_outputs"]
    end
    
    subgraph "Expert Pool"
        E1["Expert 1<br/>SwiGLU FFN"]
        E2["Expert 2<br/>SwiGLU FFN"]
        E3["Expert 3<br/>SwiGLU FFN"]
        EDots["..."]
        E384["Expert 384<br/>SwiGLU FFN"]
    end
    
    Token --> GateLogits
    GateLogits --> TopK
    TopK --> SelectedExperts
    SelectedExperts --> E1
    SelectedExperts --> E2
    SelectedExperts --> E3
    SelectedExperts --> E384
    E1 --> WeightedSum
    E2 --> WeightedSum
    E3 --> WeightedSum
    E384 --> WeightedSum
    SharedExpert --> WeightedSum
```

Sources: [README.md:62-64]()

## Layer Structure and Dimensions

The model consists of 61 total layers: 60 MoE layers and 1 dense layer. Each MoE layer integrates Multi-head Latent Attention (MLA) with the expert selection mechanism.

### Layer Dimensions and Configuration

| Component | Specification |
|-----------|---------------|
| **Total Layers** | 61 (60 MoE + 1 Dense) |
| **MoE Layers** | 60 |
| **Dense Layers** | 1 |
| **Attention Heads** | 64 |
| **Attention Hidden Dim** | 7168 |
| **MoE Hidden Dim** | 2048 per expert |
| **Total Experts** | 384 |
| **Active Experts** | 8 per token |
| **Shared Experts** | 1 |
| **Activation Function** | SwiGLU |

Sources: [README.md:54-68]()

## Expert Architecture

Each expert is implemented as a feed-forward network using the SwiGLU activation function. The experts operate on a hidden dimension of 2048, which is smaller than the attention hidden dimension of 7168.

### Expert Implementation Structure

```mermaid
graph TB
    subgraph "Individual Expert Architecture"
        Input["Input<br/>hidden_dim: 7168"]
        
        subgraph "SwiGLU FFN"
            Linear1["Linear Layer 1<br/>7168 -> 2048"]
            Linear2["Linear Layer 2<br/>7168 -> 2048"]
            SwiGLU["SwiGLU Activation<br/>swish(x) * linear(x)"]
            OutputLinear["Output Linear<br/>2048 -> 7168"]
        end
        
        Output["Output<br/>hidden_dim: 7168"]
    end
    
    subgraph "Expert Pool Management"
        ExpertRegistry["Expert Registry<br/>384 experts"]
        LoadBalancer["Load Balancer<br/>distributes tokens"]
        GradientFlow["Gradient Flow<br/>only active experts"]
    end
    
    Input --> Linear1
    Input --> Linear2
    Linear1 --> SwiGLU
    Linear2 --> SwiGLU
    SwiGLU --> OutputLinear
    OutputLinear --> Output
    
    ExpertRegistry --> LoadBalancer
    LoadBalancer --> GradientFlow
```

Sources: [README.md:60, 68]()

## Integration with Attention Mechanism

The MoE layers are integrated with the Multi-head Latent Attention (MLA) mechanism. The attention mechanism processes tokens before they are routed to experts, allowing for context-aware expert selection.

### MLA-MoE Integration

```mermaid
graph TB
    subgraph "MLA-MoE Layer Integration"
        TokenInput["Token Input<br/>sequence_length x hidden_dim"]
        
        subgraph "MLA Attention Block"
            MultiHeadAttn["Multi-Head Attention<br/>64 heads"]
            AttentionNorm["Layer Norm"]
            AttentionResidual["Residual Connection"]
        end
        
        subgraph "MoE Block"
            MoEInput["MoE Input<br/>post-attention"]
            ExpertGating["Expert Gating<br/>route to 8/384 experts"]
            ExpertCompute["Expert Computation<br/>SwiGLU FFN"]
            MoENorm["Layer Norm"]
            MoEResidual["Residual Connection"]
        end
        
        Output["Layer Output<br/>sequence_length x hidden_dim"]
    end
    
    TokenInput --> MultiHeadAttn
    MultiHeadAttn --> AttentionNorm
    AttentionNorm --> AttentionResidual
    AttentionResidual --> MoEInput
    MoEInput --> ExpertGating
    ExpertGating --> ExpertCompute
    ExpertCompute --> MoENorm
    MoENorm --> MoEResidual
    MoEResidual --> Output
```

Sources: [README.md:59, 67]()

## Training and Optimization Considerations

The MoE architecture presents unique training challenges that Kimi K2 addresses through the Muon optimizer and specific load balancing strategies.

### Training Architecture

| Training Aspect | Specification |
|-----------------|---------------|
| **Optimizer** | Muon with MuonClip |
| **Training Tokens** | 15.5T tokens |
| **Training Stability** | Zero instability reported |
| **Load Balancing** | Automatic expert utilization |
| **Gradient Flow** | Sparse gradients to active experts only |

### MoE Training Challenges and Solutions

```mermaid
graph LR
    subgraph "Training Challenges"
        LoadImbalance["Load Imbalance<br/>uneven expert usage"]
        TrainingInstability["Training Instability<br/>gradient variance"]
        MemoryEfficiency["Memory Efficiency<br/>1T parameters"]
    end
    
    subgraph "Solutions Implemented"
        MuonOptimizer["Muon Optimizer<br/>novel optimization"]
        MuonClip["MuonClip<br/>gradient clipping"]
        LoadBalancing["Load Balancing<br/>expert utilization"]
        SparseGradients["Sparse Gradients<br/>active experts only"]
    end
    
    LoadImbalance --> LoadBalancing
    TrainingInstability --> MuonOptimizer
    TrainingInstability --> MuonClip
    MemoryEfficiency --> SparseGradients
```

Sources: [README.md:33-35]()

## Computational Efficiency

The MoE architecture achieves computational efficiency by activating only 32B out of 1T parameters for each forward pass, resulting in a 32:1 parameter-to-computation ratio.

### Efficiency Metrics

| Metric | Value |
|--------|-------|
| **Total Parameters** | 1T |
| **Active Parameters** | 32B per forward pass |
| **Efficiency Ratio** | 32:1 (params:compute) |
| **Expert Utilization** | 8/384 experts per token |
| **Context Length** | 128K tokens |

Sources: [README.md:30, 55-56, 66]()

---

# Page: Model Variants

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the two variants of Kimi K2: the foundation model (`Kimi-K2-Base`) and the post-trained model (`Kimi-K2-Instruct`). It covers their architectural differences, intended use cases, performance characteristics, and deployment considerations.

For detailed architecture specifications shared by both variants, see [MoE Architecture Details](#2.1). For implementation guidance on tool calling capabilities specific to the Instruct variant, see [Tool Calling](#5).

## Variant Overview

Kimi K2 is released in two distinct variants that serve different purposes in the AI development lifecycle:

```mermaid
graph TB
    PreTraining["Pre-training on 15.5T tokens<br/>Muon Optimizer"]
    
    subgraph "Kimi-K2-Base"
        BaseModel["Foundation Model<br/>1T parameters, 32B activated<br/>60 MoE layers + 1 dense layer"]
        BaseUse["Research & Fine-tuning<br/>Custom Solutions<br/>Domain Adaptation"]
    end
    
    subgraph "Kimi-K2-Instruct"
        PostTraining["Post-training Process<br/>Instruction Following<br/>Tool Calling Training"]
        InstructModel["Chat-ready Model<br/>Agentic Capabilities<br/>Reflex-grade responses"]
        InstructUse["Production Chat<br/>Tool Calling<br/>Drop-in Deployment"]
    end
    
    PreTraining --> BaseModel
    BaseModel --> PostTraining
    PostTraining --> InstructModel
    
    BaseModel --> BaseUse
    InstructModel --> InstructUse
```

**Sources:** [README.md:28-39]()

## Kimi-K2-Base

### Purpose and Target Audience

`Kimi-K2-Base` is the foundation model designed for researchers and developers who require full control over model behavior. It provides a strong starting point for:

- **Fine-tuning**: Custom domain adaptation and specialized task training
- **Research**: Academic and industrial research applications
- **Custom Solutions**: Building tailored AI systems with specific requirements

### Technical Characteristics

The base model maintains the full MoE architecture specifications:

| Specification | Value |
|---|---|
| Total Parameters | 1T |
| Activated Parameters | 32B |
| MoE Layers | 60 |
| Dense Layers | 1 |
| Experts per Layer | 384 |
| Selected Experts | 8 |
| Context Length | 128K |

### Performance Profile

Base model evaluation demonstrates strong foundational capabilities across multiple domains:

```mermaid
graph LR
    subgraph "Base Model Strengths"
        GeneralKnowledge["General Knowledge<br/>MMLU: 87.8%<br/>MMLU-Pro: 69.2%"]
        Mathematics["Mathematics<br/>MATH: 70.2%<br/>GSM8k: 92.1%"]
        Coding["Coding<br/>LiveCodeBench: 26.3%<br/>EvalPlus: 80.3%"]
        Chinese["Chinese Tasks<br/>C-Eval: 92.5%<br/>CSimpleQA: 77.6%"]
    end
    
    BaseModel["Kimi-K2-Base"] --> GeneralKnowledge
    BaseModel --> Mathematics
    BaseModel --> Coding
    BaseModel --> Chinese
```

**Sources:** [README.md:494-648]()

## Kimi-K2-Instruct

### Purpose and Target Audience

`Kimi-K2-Instruct` is the post-trained variant optimized for immediate deployment in production applications. It targets:

- **Application Developers**: Building chat applications and AI-powered services
- **Production Systems**: Drop-in replacement for existing chat completion APIs
- **Agentic Workflows**: Systems requiring autonomous tool calling and reasoning

### Enhanced Capabilities

The instruction-tuned variant includes significant enhancements beyond the base model:

```mermaid
graph TB
    subgraph "Kimi-K2-Instruct Enhancements"
        ToolCalling["Tool Calling<br/>OpenAI Compatible<br/>Anthropic Compatible<br/>Native kimi_k2 format"]
        
        ChatCompletion["Chat Completion<br/>System prompt support<br/>Multi-turn conversations<br/>Streaming responses"]
        
        AgenticCapabilities["Agentic Capabilities<br/>Autonomous decision making<br/>Complex reasoning<br/>Problem solving"]
        
        APICompatibility["API Compatibility<br/>platform.moonshot.ai<br/>Temperature mapping<br/>Standard endpoints"]
    end
    
    InstructModel["Kimi-K2-Instruct"] --> ToolCalling
    InstructModel --> ChatCompletion
    InstructModel --> AgenticCapabilities
    InstructModel --> APICompatibility
```

**Sources:** [README.md:652-772]()

### Tool Calling Implementation

The Instruct variant implements advanced tool calling through multiple interface patterns:

| Interface Type | Implementation | Use Case |
|---|---|---|
| OpenAI Compatible | `client.chat.completions.create()` | Standard integrations |
| Anthropic Compatible | Temperature mapping `* 0.6` | Existing Anthropic workflows |
| Native Format | `kimi_k2` tool parsing | Custom implementations |
| Streaming | Chunk aggregation | Real-time applications |

**Sources:** [README.md:705-767]()

## Performance Comparison

### Instruction Following vs Foundation

The post-training process significantly enhances performance across evaluation benchmarks:

```mermaid
graph TB
    subgraph "Performance Domains"
        Coding["Coding Tasks<br/>Base: 26.3% (LiveCodeBench)<br/>Instruct: 53.7% (LiveCodeBench)"]
        
        ToolUse["Tool Use<br/>Base: Not evaluated<br/>Instruct: 70.6% (Tau2 retail)"]
        
        Mathematics["Mathematics<br/>Base: 70.2% (MATH)<br/>Instruct: 97.4% (MATH-500)"]
        
        General["General Knowledge<br/>Base: 87.8% (MMLU)<br/>Instruct: 89.5% (MMLU)"]
    end
    
    Comparison["Performance Comparison"] --> Coding
    Comparison --> ToolUse
    Comparison --> Mathematics
    Comparison --> General
```

**Sources:** [README.md:73-648]()

### Specialized Capabilities

The Instruct variant demonstrates superior performance in specialized areas:

- **Agentic Coding**: SWE-bench Verified single attempt: 65.8%
- **Tool Integration**: AceBench accuracy: 76.5%
- **Complex Reasoning**: AIME 2024 Avg@64: 69.6%
- **Instruction Following**: IFEval Prompt Strict: 89.8%

## Use Case Recommendations

### When to Choose Kimi-K2-Base

- **Research Projects**: Academic studies requiring model customization
- **Fine-tuning**: Domain-specific adaptation (medical, legal, scientific)
- **Custom Training**: Building specialized AI systems
- **Cost Optimization**: Scenarios where post-training overhead is unnecessary

### When to Choose Kimi-K2-Instruct

- **Production Chat**: Customer service, content generation, Q&A systems
- **Agentic Applications**: Systems requiring autonomous tool execution
- **API Integration**: Drop-in replacement for existing chat APIs
- **Rapid Deployment**: Projects requiring immediate functionality

## Deployment Considerations

### Access Methods

Both variants support multiple deployment approaches:

```mermaid
graph LR
    subgraph "Cloud Deployment"
        API["platform.moonshot.ai<br/>OpenAI Compatible<br/>Anthropic Compatible"]
    end
    
    subgraph "Local Deployment"
        HuggingFace["HuggingFace Hub<br/>block-fp8 format<br/>moonshotai/Kimi-K2-Base<br/>moonshotai/Kimi-K2-Instruct"]
        
        InferenceEngines["Inference Engines<br/>vLLM<br/>SGLang<br/>KTransformers<br/>TensorRT-LLM"]
    end
    
    API --> CloudAccess["Cloud Access<br/>Instruct Only"]
    HuggingFace --> InferenceEngines
    InferenceEngines --> LocalAccess["Local Access<br/>Both Variants"]
```

### Hardware Requirements

Both variants share identical hardware requirements due to identical architecture:

- **Tensor Parallelism**: Recommended for ≤16 GPUs
- **Data + Expert Parallelism**: Required for 16+ GPUs
- **Memory**: Optimized for H200 GPUs with high memory
- **CPU Deployment**: Supported via KTransformers with GGUF format

For detailed deployment instructions, see [Deployment Guide](#4).

**Sources:** [README.md:651-666](), [docs/deploy_guidance.md]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides a quick start path for users to begin using Kimi K2, a 1T parameter mixture-of-experts (MoE) language model with 32B activated parameters. It covers both cloud API access and local deployment options to get you running with basic chat completion and tool calling capabilities.

For detailed technical architecture information, see [Model Architecture](#2). For comprehensive deployment configurations across different infrastructure setups, see [Deployment Guide](#4). For advanced tool calling patterns and implementation details, see [Tool Calling](#5).

## Access Methods Overview

Kimi K2 provides two primary access methods, each suited for different use cases and technical requirements:

### Decision Flow for Access Method

```mermaid
graph TD
    Start["Need to use Kimi K2?"]
    
    QuickStart["Quick prototyping<br/>or production app?"]
    Resources["Have GPU resources<br/>H200/H20 available?"]
    Control["Need fine-tuning<br/>or custom control?"]
    
    APIPath["Use Cloud API<br/>platform.moonshot.ai"]
    LocalPath["Local Deployment<br/>HuggingFace checkpoints"]
    
    Start --> QuickStart
    QuickStart -->|"Quick start"| APIPath
    QuickStart -->|"Production/Research"| Resources
    
    Resources -->|"No GPU resources"| APIPath
    Resources -->|"Have GPUs"| Control
    
    Control -->|"Need control"| LocalPath
    Control -->|"Just inference"| APIPath
    
    APIPath --> OpenAICompat["OpenAI Compatible API<br/>chat.completions.create"]
    APIPath --> AnthropicCompat["Anthropic Compatible API<br/>temperature * 0.6 mapping"]
    
    LocalPath --> vLLM["vLLM Engine<br/>TP ≤ 16, DP+EP 16+"]
    LocalPath --> SGLang["SGLang Engine<br/>Prefill-Decode split"]
    LocalPath --> KTransformers["KTransformers<br/>CPU/AMX optimization"]
    LocalPath --> TensorRT["TensorRT-LLM<br/>Multi-node MPI"]
```

Sources: [README.md:651-667]()

## Cloud API Quick Start

### API Access Setup

The fastest way to get started is through the cloud API at `platform.moonshot.ai`. The service provides OpenAI and Anthropic-compatible endpoints for immediate integration.

```mermaid
graph LR
    User["User Application"]
    
    subgraph "platform.moonshot.ai"
        APIGateway["API Gateway"]
        OpenAIEndpoint["/chat/completions<br/>OpenAI Compatible"]
        AnthropicEndpoint["/messages<br/>Anthropic Compatible<br/>temp * 0.6"]
    end
    
    subgraph "Kimi K2 Infrastructure"
        K2Instruct["kimi-k2-instruct<br/>Model Instance"]
        ToolParser["Tool Call Parser<br/>kimi_k2 format"]
        StreamHandler["Response Streaming<br/>chunk aggregation"]
    end
    
    User --> APIGateway
    APIGateway --> OpenAIEndpoint
    APIGateway --> AnthropicEndpoint
    
    OpenAIEndpoint --> K2Instruct
    AnthropicEndpoint --> K2Instruct
    
    K2Instruct --> ToolParser
    K2Instruct --> StreamHandler
```

Sources: [README.md:651-655]()

### Basic Chat Integration

For immediate testing, use the OpenAI-compatible endpoint with the recommended system prompt and temperature settings:

```python
# From README.md lines 676-690
def simple_chat(client: OpenAI, model_name: str):
    messages = [
        {"role": "system", "content": "You are Kimi, an AI assistant created by Moonshot AI."},
        {"role": "user", "content": [{"type": "text", "text": "Please give a brief self-introduction."}]},
    ]
    response = client.chat.completions.create(
        model=model_name,
        messages=messages,
        stream=False,
        temperature=0.6,  # Recommended temperature
        max_tokens=256
    )
```

The Anthropic-compatible API applies temperature mapping via `real_temperature = request_temperature * 0.6` for better compatibility with existing applications.

Sources: [README.md:676-695]()

## Local Deployment Quick Start

### Model Checkpoint Access

For local deployment, model checkpoints are available on HuggingFace in `block-fp8` format. The repository provides two model variants:

| Model Variant | HuggingFace Path | Use Case |
|---------------|------------------|----------|
| `Kimi-K2-Base` | `moonshotai/Kimi-K2-Base` | Research, fine-tuning, custom solutions |
| `Kimi-K2-Instruct` | `moonshotai/Kimi-K2-Instruct` | Production chat, tool calling |

### Inference Engine Selection

```mermaid
graph TD
    ModelCheckpoint["HuggingFace Checkpoints<br/>moonshotai/Kimi-K2-*<br/>block-fp8 format"]
    
    subgraph "Inference Engines"
        vLLM["vLLM<br/>Recommended for<br/>≤16 GPU setups"]
        SGLang["SGLang<br/>Prefill-decode<br/>disaggregation"]
        KTransformers["KTransformers<br/>CPU deployment<br/>AMX optimization"]
        TensorRT["TensorRT-LLM<br/>Multi-node<br/>MPI coordination"]
    end
    
    subgraph "Deployment Strategies"
        TP["Tensor Parallelism<br/>≤16 GPUs"]
        DPEP["Data + Expert<br/>Parallelism 16+"]
        PrefillDecode["4P + 12D nodes<br/>Prefill-decode split"]
        CPUDeploy["CPU Deployment<br/>GGUF format"]
    end
    
    ModelCheckpoint --> vLLM
    ModelCheckpoint --> SGLang
    ModelCheckpoint --> KTransformers
    ModelCheckpoint --> TensorRT
    
    vLLM --> TP
    vLLM --> DPEP
    SGLang --> PrefillDecode
    KTransformers --> CPUDeploy
    TensorRT --> DPEP
```

Sources: [README.md:657-666]()

### Basic Local Setup

For detailed engine-specific deployment instructions, the repository provides comprehensive guidance in `docs/deploy_guidance.md`. The basic flow involves:

1. **Download Model**: Access checkpoints from HuggingFace Hub
2. **Choose Engine**: Select based on your hardware and requirements
3. **Configure Parallelism**: Set up tensor/data/expert parallelism
4. **Start Service**: Launch inference server with API endpoints

Sources: [README.md:666]()

## Tool Calling Quick Start

### Tool Implementation Flow

Kimi K2 Instruct provides native tool calling capabilities through a structured request-response cycle:

```mermaid
graph TD
    UserQuery["User Query<br/>'What's weather in Beijing?'"]
    
    subgraph "Tool Definition"
        ToolSchema["Tool Schema<br/>function definition"]
        ToolMap["tool_map dictionary<br/>name -> callable"]
        ToolImpl["get_weather(city: str)<br/>Python function"]
    end
    
    subgraph "Kimi K2 Processing"
        K2Model["kimi-k2-instruct<br/>Model inference"]
        ToolParser["Tool Call Parser<br/>kimi_k2 format"]
        ResponseGen["Response Generator<br/>tool_calls array"]
    end
    
    subgraph "Tool Execution"
        ToolCall["tool_call.function.name<br/>tool_call.function.arguments"]
        ToolExec["tool_function(**arguments)<br/>Execute Python callable"]
        ToolResult["tool_result JSON<br/>Append to messages"]
    end
    
    UserQuery --> K2Model
    ToolSchema --> K2Model
    K2Model --> ToolParser
    ToolParser --> ResponseGen
    
    ResponseGen --> ToolCall
    ToolCall --> ToolMap
    ToolMap --> ToolImpl
    ToolImpl --> ToolExec
    ToolExec --> ToolResult
    ToolResult --> K2Model
```

Sources: [README.md:705-767]()

### Basic Tool Calling Example

The repository provides a complete end-to-end example in the README demonstrating the tool calling pipeline:

```python
# Tool implementation - from README.md lines 706-708
def get_weather(city: str) -> dict:
    return {"weather": "Sunny"}

# Tool schema - from README.md lines 711-727
tools = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Retrieve current weather information. Call this when the user asks about the weather.",
        "parameters": {
            "type": "object",
            "required": ["city"],
            "properties": {
                "city": {
                    "type": "string",
                    "description": "Name of the city"
                }
            }
        }
    }
}]

# Tool mapping - from README.md lines 729-732
tool_map = {
    "get_weather": get_weather
}
```

The complete implementation includes a `tool_call_with_client` function that handles the request-response loop, tool execution, and result integration back into the conversation flow.

Sources: [README.md:705-767]()

## Model Variants and Use Cases

### Kimi-K2-Base vs Kimi-K2-Instruct

| Aspect | Kimi-K2-Base | Kimi-K2-Instruct |
|--------|--------------|------------------|
| **Training Stage** | Foundation model | Post-trained model |
| **Primary Use** | Research, fine-tuning | Production chat, agentic workflows |
| **Tool Calling** | Requires fine-tuning | Native support |
| **Target Users** | Researchers, custom solutions | App developers, production systems |
| **Deployment** | Custom training pipelines | Drop-in inference |

Sources: [README.md:37-39]()

## Next Steps

Once you have basic access working, explore these areas for more advanced usage:

- **API Access**: For production API integration patterns, see [API Access](#3.1)
- **Local Setup**: For detailed local deployment configurations, see [Local Setup](#3.2)
- **Advanced Deployment**: For multi-node and production deployment strategies, see [Deployment Guide](#4)
- **Tool Calling**: For advanced tool calling patterns including streaming and manual parsing, see [Tool Calling](#5)

The `docs/tool_call_guidance.md` file provides comprehensive examples for streaming tool calls and manual parsing scenarios not covered in this quick start.

Sources: [README.md:771]()

---

# Page: API Access

# API Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers accessing Kimi K2 through the cloud API service hosted at `platform.moonshot.ai`. The API provides both OpenAI and Anthropic-compatible interfaces for chat completion and tool calling functionality.

For information about local deployment options, see [Local Setup](#3.2). For detailed tool calling implementation patterns, see [Implementation Guide](#5.1).

## API Overview

The Kimi K2 API service provides cloud-based access to the `Kimi-K2-Instruct` model without requiring local deployment. The service offers dual compatibility layers to support existing applications built for OpenAI or Anthropic APIs.

### API Endpoints and Authentication

The primary API endpoint is hosted at `https://platform.moonshot.ai`. Authentication requires an API key obtained from the platform.

```mermaid
graph TD
    Client[Client Application] --> Auth[API Key Authentication]
    Auth --> Gateway[platform.moonshot.ai Gateway]
    Gateway --> OpenAICompat[OpenAI Compatible Interface]
    Gateway --> AnthropicCompat[Anthropic Compatible Interface]
    OpenAICompat --> K2Model[Kimi-K2-Instruct Model]
    AnthropicCompat --> TempMapper[Temperature Mapper]
    TempMapper --> K2Model
    K2Model --> Response[API Response]
```

**API Compatibility Layers**

Sources: [README.md:653-655]()

The API provides two compatibility interfaces:

| Interface | Endpoint Pattern | Temperature Mapping |
|-----------|------------------|-------------------|
| OpenAI Compatible | `/v1/chat/completions` | Direct mapping |
| Anthropic Compatible | `/v1/messages` | `real_temperature = request_temperature * 0.6` |

### Basic Chat Completion

The fundamental chat completion interface follows the OpenAI `chat.completions.create` pattern:

```python
def simple_chat(client: OpenAI, model_name: str):
    messages = [
        {"role": "system", "content": "You are Kimi, an AI assistant created by Moonshot AI."},
        {"role": "user", "content": [{"type": "text", "text": "Please give a brief self-introduction."}]},
    ]
    response = client.chat.completions.create(
        model=model_name,
        messages=messages,
        stream=False,
        temperature=0.6,
        max_tokens=256
    )
```

Sources: [README.md:677-689]()

**Recommended Parameters**

| Parameter | Recommended Value | Notes |
|-----------|-------------------|-------|
| `temperature` | `0.6` | Optimal for Kimi-K2-Instruct |
| `system` | `"You are Kimi, an AI assistant created by Moonshot AI."` | Default system prompt |
| `max_tokens` | Application-specific | 8k default for most evaluations |

Sources: [README.md:693-694]()

## Tool Calling API

The API supports Kimi K2's native tool calling capabilities through the standard OpenAI tool calling interface.

```mermaid
graph LR
    UserQuery[User Query] --> APIRequest[API Request with tools]
    APIRequest --> K2Parser[Kimi K2 Tool Parser]
    K2Parser --> ToolCall[Tool Call Decision]
    ToolCall --> ClientExecution[Client Tool Execution]
    ClientExecution --> ToolResult[Tool Result]
    ToolResult --> APIRequest
    APIRequest --> FinalResponse[Final Response]
```

**Tool Calling Request Flow**

Sources: [README.md:734-771]()

### Tool Schema Definition

Tools are defined using the OpenAI function calling schema:

```python
tools = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Retrieve current weather information. Call this when the user asks about the weather.",
        "parameters": {
            "type": "object",
            "required": ["city"],
            "properties": {
                "city": {
                    "type": "string",
                    "description": "Name of the city"
                }
            }
        }
    }
}]
```

Sources: [README.md:711-727]()

### Tool Execution Loop

The API implements a request-response loop for tool calling:

```python
def tool_call_with_client(client: OpenAI, model_name: str):
    finish_reason = None
    while finish_reason is None or finish_reason == "tool_calls":
        completion = client.chat.completions.create(
            model=model_name,
            messages=messages,
            temperature=0.6,
            tools=tools,
            tool_choice="auto"
        )
        choice = completion.choices[0]
        finish_reason = choice.finish_reason
        if finish_reason == "tool_calls":
            # Process tool calls and append results
```

Sources: [README.md:740-764]()

## API Response Formats

The API returns responses in standard OpenAI format with Kimi K2-specific enhancements:

```mermaid
graph TD
    APIResponse[API Response] --> FinishReason[finish_reason]
    FinishReason --> Stop[stop]
    FinishReason --> ToolCalls[tool_calls]
    ToolCalls --> ToolCallID[tool_call.id]
    ToolCalls --> FunctionName[function.name]
    ToolCalls --> FunctionArgs[function.arguments]
    Stop --> MessageContent[message.content]
    MessageContent --> TextResponse[Final Text Response]
```

**Response Structure**

Sources: [README.md:748-767]()

| Field | Type | Description |
|-------|------|-------------|
| `finish_reason` | string | `"stop"` for completion, `"tool_calls"` for tool invocation |
| `message.content` | string | Response text content |
| `message.tool_calls` | array | Tool call objects when `finish_reason == "tool_calls"` |
| `tool_call.id` | string | Unique identifier for tool call |
| `tool_call.function.name` | string | Name of function to execute |
| `tool_call.function.arguments` | string | JSON-encoded function arguments |

## Streaming Support

The API supports streaming responses through the `stream=True` parameter. Streaming is particularly useful for real-time applications and tool calling scenarios.

```python
response = client.chat.completions.create(
    model=model_name,
    messages=messages,
    stream=True,
    temperature=0.6,
    tools=tools
)
```

For advanced streaming patterns and manual tool parsing, see [Advanced Patterns](#5.2).

Sources: [README.md:771]()

## Authentication and Rate Limits

API access requires authentication through the platform.moonshot.ai service. Obtain API keys from the platform dashboard and include them in requests using standard Bearer token authentication.

The service implements rate limiting and quota management based on subscription tiers. Contact support for enterprise-grade access requirements.

Sources: [README.md:653](), [README.md:783]()

---

# Page: Local Setup

# Local Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/deploy_guidance.md](docs/deploy_guidance.md)

</details>



This page provides instructions for setting up Kimi K2 locally, including downloading model checkpoints and configuring basic deployment. This covers the initial steps to get Kimi K2 running on your local infrastructure before moving to production deployment.

For cloud API access, see [API Access](#3.1). For comprehensive deployment configurations and advanced parallelism strategies, see [Deployment Guide](#4).

## Prerequisites

### Hardware Requirements

Kimi K2 requires substantial computational resources due to its 1T parameter MoE architecture with 32B activated parameters. The minimum recommended configuration varies by deployment scenario:

| Configuration | GPUs | Memory | Use Case |
|---------------|------|--------|----------|
| **Minimum FP8** | 16x H200/H20 | 80GB per GPU | Basic inference with 128k context |
| **Tensor Parallelism** | 8-16 GPUs | 80GB per GPU | Single-node deployment |
| **CPU Deployment** | High-core CPU | 256GB+ RAM | GGUF format with KTransformers |

**Sources:** [docs/deploy_guidance.md:9-10](), [README.md:657]()

### Software Dependencies

The following inference engines are officially supported:

- **vLLM**: Recommended for most use cases
- **SGLang**: Optimized for prefill-decode disaggregation
- **KTransformers**: CPU/AMX optimization support
- **TensorRT-LLM**: Multi-node MPI deployment

**Sources:** [README.md:659-665](), [docs/deploy_guidance.md:1-5]()

## Model Download and Storage

### HuggingFace Model Repository

Kimi K2 model checkpoints are distributed through HuggingFace in `block-fp8` format. The repository structure includes both model variants:

```mermaid
graph TB
    subgraph "HuggingFace Repository"
        HF_Repo["moonshotai/Kimi-K2-Instruct<br/>moonshotai/Kimi-K2-Base"]
        
        subgraph "Model Files"
            Config["config.json<br/>model_type: kimi_k2"]
            Weights["*.safetensors<br/>block-fp8 format"]
            Tokenizer["tokenizer.json<br/>tokenizer_config.json"]
        end
        
        HF_Repo --> Config
        HF_Repo --> Weights
        HF_Repo --> Tokenizer
    end
    
    subgraph "Local Storage"
        ModelPath["$MODEL_PATH<br/>Local model directory"]
        
        subgraph "Required Files"
            LocalConfig["config.json"]
            LocalWeights["Model weights"]
            LocalTokenizer["Tokenizer files"]
        end
        
        ModelPath --> LocalConfig
        ModelPath --> LocalWeights
        ModelPath --> LocalTokenizer
    end
    
    Config --> LocalConfig
    Weights --> LocalWeights
    Tokenizer --> LocalTokenizer
```

**Model Download Flow**

**Sources:** [README.md:657](), [docs/deploy_guidance.md:194-195]()

### Model Variants Selection

Choose the appropriate model variant based on your use case:

```mermaid
graph LR
    subgraph "Model Selection"
        UseCase["Use Case Requirements"]
        
        subgraph "Kimi-K2-Base"
            Base["Kimi-K2-Base<br/>Foundation model"]
            BaseUse["Research<br/>Fine-tuning<br/>Custom solutions"]
        end
        
        subgraph "Kimi-K2-Instruct"
            Instruct["Kimi-K2-Instruct<br/>Post-trained model"]
            InstructUse["Chat completion<br/>Tool calling<br/>Production use"]
        end
    end
    
    UseCase --> Base
    UseCase --> Instruct
    Base --> BaseUse
    Instruct --> InstructUse
```

**Model Variant Decision Matrix**

**Sources:** [README.md:37-39]()

## Basic Configuration

### Model Configuration Files

The `config.json` file contains critical configuration parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `model_type` | `"kimi_k2"` | Identifies model for inference engines |
| `hidden_size` | `7168` | Attention hidden dimension |
| `num_attention_heads` | `64` | Number of attention heads |
| `num_experts` | `384` | Total experts in MoE layers |
| `num_experts_per_tok` | `8` | Selected experts per token |
| `vocab_size` | `160000` | Vocabulary size |
| `max_position_embeddings` | `131072` | Maximum context length (128k) |

**Sources:** [README.md:52-68](), [docs/deploy_guidance.md:194-196]()

### Tool Calling Configuration

For applications requiring tool calling capabilities, ensure the following configuration:

```json
{
  "tool_call_parser": "kimi_k2",
  "enable_auto_tool_choice": true
}
```

**Sources:** [docs/deploy_guidance.md:25-26](), [docs/deploy_guidance.md:31-32]()

## Inference Engine Selection

### Engine Comparison Matrix

| Engine | Parallelism | Hardware | Tool Support | Use Case |
|--------|-------------|----------|--------------|----------|
| **vLLM** | TP ≤ 16, DP+EP 16+ | H200/H20 | `--tool-call-parser kimi_k2` | General purpose |
| **SGLang** | TP, Prefill-Decode | H200 clusters | `--tool-call-parser kimi_k2` | High throughput |
| **KTransformers** | CPU/AMX | CPU systems | Manual parsing | CPU deployment |
| **TensorRT-LLM** | Multi-node MPI | H200 clusters | Manual parsing | Production scale |

**Sources:** [docs/deploy_guidance.md:7-11](), [docs/deploy_guidance.md:48-49]()

### Basic Engine Launch Commands

#### vLLM Single-Node Setup

```bash
vllm serve $MODEL_PATH \
  --port 8000 \
  --served-model-name kimi-k2 \
  --trust-remote-code \
  --tensor-parallel-size 16 \
  --enable-auto-tool-choice \
  --tool-call-parser kimi_k2
```

**Sources:** [docs/deploy_guidance.md:20-27]()

#### SGLang Single-Node Setup

```bash
python -m sglang.launch_server \
  --model-path $MODEL_PATH \
  --tp 16 \
  --trust-remote-code \
  --tool-call-parser kimi_k2
```

**Sources:** [docs/deploy_guidance.md:57-61]()

#### KTransformers CPU Setup

```bash
python ktransformers/server/main.py \
  --model_path /path/to/K2 \
  --gguf_path /path/to/K2 \
  --cache_lens 30000
```

**Sources:** [docs/deploy_guidance.md:89-90]()

## Deployment Validation

### Basic Health Check

Once your inference service is running, validate the deployment with a simple chat completion request:

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="dummy-key"
)

response = client.chat.completions.create(
    model="kimi-k2",
    messages=[
        {"role": "system", "content": "You are Kimi, an AI assistant created by Moonshot AI."},
        {"role": "user", "content": "Please give a brief self-introduction."}
    ],
    temperature=0.6,
    max_tokens=256
)

print(response.choices[0].message.content)
```

**Sources:** [README.md:677-690]()

### Tool Calling Validation

Verify tool calling functionality with a simple weather tool test:

```python
tools = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Retrieve current weather information.",
        "parameters": {
            "type": "object",
            "required": ["city"],
            "properties": {
                "city": {"type": "string", "description": "Name of the city"}
            }
        }
    }
}]

response = client.chat.completions.create(
    model="kimi-k2",
    messages=[
        {"role": "user", "content": "What's the weather like in Beijing?"}
    ],
    tools=tools,
    tool_choice="auto"
)
```

**Sources:** [README.md:711-727]()

## Troubleshooting Common Issues

### Model Type Compatibility

If using an unsupported inference framework, temporarily modify the `model_type` in `config.json`:

```json
{
  "model_type": "deepseek_v3"
}
```

**Note:** This workaround may require manual tool call parsing.

**Sources:** [docs/deploy_guidance.md:194-197]()

### Memory Configuration

Adjust GPU memory utilization based on your hardware:

```bash
# For vLLM
--gpu-memory-utilization 0.85

# For SGLang
--mem-fraction-static 0.85
```

**Sources:** [docs/deploy_guidance.md:40](), [docs/deploy_guidance.md:74]()

## Next Steps

After completing local setup:

1. **Production Deployment**: See [Deployment Guide](#4) for comprehensive deployment strategies
2. **Tool Integration**: See [Tool Calling Implementation Guide](#5.1) for advanced tool calling patterns
3. **Multi-node Scaling**: See [Multi-node Configuration](#4.3) for distributed deployments

**Sources:** [README.md:666](), [README.md:771]()

---

# Page: Deployment Guide

# Deployment Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/deploy_guidance.md](docs/deploy_guidance.md)

</details>



This document provides comprehensive instructions for deploying Kimi K2 models in production environments. It covers hardware requirements, supported inference engines, parallelism strategies, and multi-node configurations across different deployment scenarios.

For basic usage and API access, see [Getting Started](#3). For detailed tool calling implementation, see [Tool Calling](#5).

## Deployment Architecture Overview

Kimi K2 deployment involves multiple components working together to provide inference services. The system supports various inference engines and parallelism strategies to optimize performance across different hardware configurations.

### Kimi K2 Deployment Stack

```mermaid
graph TB
    subgraph "Model Distribution"
        HuggingFace["HuggingFace Hub<br/>moonshotai/Kimi-K2-Instruct"]
        ModelFormat["block-fp8 format<br/>.safetensors files"]
        ConfigFiles["Configuration Files<br/>config.json, tokenizer files"]
    end
    
    subgraph "Inference Engine Layer"
        vLLM["vLLM Engine<br/>--tensor-parallel-size<br/>--data-parallel-size"]
        SGLang["SGLang Engine<br/>--tp --dp-size<br/>--disaggregation-mode"]
        KTransformers["KTransformers<br/>--gguf_path<br/>--optimize_config_path"]
        TensorRT["TensorRT-LLM<br/>--tp_size --ep_size<br/>mpirun launcher"]
    end
    
    subgraph "Parallelism Configuration"
        TensorParallel["Tensor Parallelism<br/>≤ 16 GPUs"]
        DataExpertParallel["Data + Expert Parallelism<br/>16+ GPUs"]
        PrefillDecode["Prefill-Decode Split<br/>4P + 12D configuration"]
    end
    
    subgraph "Hardware Platforms"
        H200["H200 GPUs<br/>High Memory"]
        H20["H20 GPUs<br/>Cost Optimized"]
        MultiNode["Multi-node Clusters<br/>MPI coordination"]
    end
    
    subgraph "Tool Calling Support"
        ToolParser["--tool-call-parser kimi_k2"]
        AutoToolChoice["--enable-auto-tool-choice"]
        ManualParsing["Manual tool parsing<br/>model_type workaround"]
    end
    
    HuggingFace --> ModelFormat
    ModelFormat --> vLLM
    ModelFormat --> SGLang
    ModelFormat --> KTransformers
    ModelFormat --> TensorRT
    
    vLLM --> TensorParallel
    vLLM --> DataExpertParallel
    SGLang --> TensorParallel
    SGLang --> PrefillDecode
    TensorRT --> DataExpertParallel
    KTransformers --> TensorParallel
    
    TensorParallel --> H200
    DataExpertParallel --> H200
    PrefillDecode --> MultiNode
    
    vLLM --> ToolParser
    SGLang --> ToolParser
    TensorRT --> ManualParsing
    
    ToolParser --> AutoToolChoice
```

Sources: [README.md:651-667](), [docs/deploy_guidance.md:1-197]()

## Hardware Requirements

### Minimum Configuration

The smallest deployment unit for Kimi K2 with FP8 weights and 128K sequence length requires **16 GPUs** on mainstream H200 or H20 platforms. This can be achieved through either Tensor Parallelism (TP) or Data Parallelism + Expert Parallelism (DP+EP).

### Scaling Considerations

```mermaid
graph LR
    subgraph "GPU Count vs Strategy"
        Single["≤ 16 GPUs<br/>Tensor Parallelism"]
        Multiple["16+ GPUs<br/>Data + Expert Parallelism"]
        Massive["64+ GPUs<br/>Prefill-Decode Disaggregation"]
    end
    
    subgraph "Hardware Platforms"
        H200Platform["H200 GPUs<br/>High throughput<br/>Large batch sizes"]
        H20Platform["H20 GPUs<br/>Cost optimized<br/>Lower memory"]
        CPUPlatform["CPU Deployment<br/>GGUF format<br/>ktransformers"]
    end
    
    subgraph "Memory Configuration"
        MemoryUtil["--gpu-memory-utilization 0.85"]
        StaticFraction["--mem-fraction-static 0.85"]
        KVCache["--kv_cache_free_gpu_memory_fraction 0.95"]
    end
    
    Single --> H200Platform
    Multiple --> H200Platform
    Massive --> H200Platform
    Single --> H20Platform
    Multiple --> H20Platform
    
    H200Platform --> MemoryUtil
    H20Platform --> StaticFraction
    H200Platform --> KVCache
```

Sources: [docs/deploy_guidance.md:8-10](), [docs/deploy_guidance.md:40-44]()

## Inference Engine Configuration

### vLLM Engine

vLLM provides the most straightforward deployment path with comprehensive tool calling support through the `--tool-call-parser kimi_k2` parameter.

#### Tensor Parallelism Configuration

For deployments with 16 or fewer GPUs, use pure tensor parallelism:

```mermaid
graph TB
    subgraph "vLLM TP Configuration"
        ModelPath["$MODEL_PATH<br/>HuggingFace checkpoint"]
        LaunchCmd["vllm serve command"]
        TPSize["--tensor-parallel-size 16"]
        ToolSupport["--enable-auto-tool-choice<br/>--tool-call-parser kimi_k2"]
        ServerConfig["--port 8000<br/>--served-model-name kimi-k2"]
    end
    
    subgraph "Runtime Parameters"
        TrustCode["--trust-remote-code"]
        ModelName["kimi-k2 served model"]
        ToolParser["kimi_k2 parser"]
    end
    
    ModelPath --> LaunchCmd
    LaunchCmd --> TPSize
    LaunchCmd --> ToolSupport
    LaunchCmd --> ServerConfig
    LaunchCmd --> TrustCode
    
    TPSize --> ModelName
    ToolSupport --> ToolParser
```

Sources: [docs/deploy_guidance.md:12-32]()

#### Data Parallelism + Expert Parallelism

For larger deployments requiring more than 16 GPUs:

```mermaid
graph TB
    subgraph "Multi-node DP+EP Setup"
        Node0["Node 0 (Master)<br/>--data-parallel-address $MASTER_IP"]
        Node1["Node 1 (Worker)<br/>--headless --data-parallel-start-rank 8"]
        
        DPConfig["--data-parallel-size 16<br/>--data-parallel-size-local 8"]
        EPConfig["--enable-expert-parallel"]
        BatchConfig["--max-num-batched-tokens 8192<br/>--max-num-seqs 256"]
    end
    
    subgraph "Performance Optimizations"
        MemoryUtil["--gpu-memory-utilization 0.85"]
        DeepEP["DeepEP library"]
        DeepGEMM["DeepGEMM library"]
    end
    
    Node0 --> DPConfig
    Node1 --> DPConfig
    DPConfig --> EPConfig
    EPConfig --> BatchConfig
    BatchConfig --> MemoryUtil
    
    DeepEP --> EPConfig
    DeepGEMM --> EPConfig
```

Sources: [docs/deploy_guidance.md:34-44]()

### SGLang Engine

SGLang supports advanced features like prefill-decode disaggregation for large-scale deployments.

#### Prefill-Decode Disaggregation

```mermaid
graph TB
    subgraph "SGLang Disaggregation Architecture"
        PrefillNodes["Prefill Nodes (4P)<br/>--disaggregation-mode prefill<br/>--tp-size 32 --dp-size 32"]
        DecodeNodes["Decode Nodes (12D)<br/>--disaggregation-mode decode<br/>--tp-size 96 --dp-size 96"]
        LoadBalancer["Load Balancer (pdlb)<br/>sglang.srt.disaggregation.launch_lb"]
    end
    
    subgraph "Prefill Configuration"
        PrefillConfig["--enable-deepep-moe<br/>--chunked-prefill-size 131072<br/>--max-running-requests 1024"]
        PrefillEnv["MC_TE_METRIC=true<br/>SGLANG_DISAGGREGATION_*"]
    end
    
    subgraph "Decode Configuration"
        DecodeConfig["--context-length 2176<br/>--cuda-graph-bs 480<br/>--max-running-requests 46080"]
        DecodeEnv["SGLANG_DEEPEP_NUM_MAX_DISPATCH_TOKENS_PER_RANK=480"]
    end
    
    PrefillNodes --> PrefillConfig
    PrefillNodes --> PrefillEnv
    DecodeNodes --> DecodeConfig
    DecodeNodes --> DecodeEnv
    
    PrefillNodes --> LoadBalancer
    DecodeNodes --> LoadBalancer
```

Sources: [docs/deploy_guidance.md:68-83]()

### KTransformers Engine

KTransformers enables CPU deployment with optional AMX optimization for Intel processors.

```mermaid
graph TB
    subgraph "KTransformers Setup"
        GGUFPath["GGUF checkpoint<br/>/path/to/K2"]
        ConfigFiles["Configuration files<br/>All except .safetensors"]
        MainScript["ktransformers/server/main.py"]
    end
    
    subgraph "Basic Configuration"
        ModelPath["--model_path /path/to/K2"]
        GGUFPathParam["--gguf_path /path/to/K2"]
        CacheLen["--cache_lens 30000"]
    end
    
    subgraph "AMX Optimization"
        OptimizeConfig["--optimize_config_path<br/>optimize_rules/DeepSeek-V3-Chat-fp8-linear-ggml-experts-serve-amx.yaml"]
        AMXFeatures["Intel AMX acceleration"]
    end
    
    GGUFPath --> ConfigFiles
    ConfigFiles --> MainScript
    MainScript --> ModelPath
    MainScript --> GGUFPathParam
    MainScript --> CacheLen
    
    CacheLen --> OptimizeConfig
    OptimizeConfig --> AMXFeatures
```

Sources: [docs/deploy_guidance.md:85-96]()

### TensorRT-LLM Engine

TensorRT-LLM requires additional setup for multi-node deployment using MPI.

```mermaid
graph TB
    subgraph "TensorRT-LLM Multi-node Setup"
        MPIRun["mpirun launcher<br/>-np 16 -H HOST1:8,HOST2:8"]
        SSHSetup["Passwordless SSH<br/>Port 2233 configuration"]
        DockerNetwork["Host network mode<br/>--network host"]
    end
    
    subgraph "TensorRT Configuration"
        BackendConfig["--backend pytorch<br/>--tp_size 16 --ep_size 8"]
        BatchConfig["--max_batch_size 128<br/>--max_num_tokens 4096"]
        MemoryConfig["--kv_cache_free_gpu_memory_fraction 0.95"]
        ExtraConfig["--extra_llm_api_options<br/>extra-llm-api-config.yml"]
    end
    
    subgraph "CUDA Graph Configuration"
        CUDAGraph["cuda_graph_config:<br/>padding_enabled: true"]
        BatchSizes["batch_sizes: [1,2,4,8,16,32,64,128]"]
        AttentionDP["enable_attention_dp: true"]
    end
    
    MPIRun --> SSHSetup
    SSHSetup --> DockerNetwork
    DockerNetwork --> BackendConfig
    BackendConfig --> BatchConfig
    BatchConfig --> MemoryConfig
    MemoryConfig --> ExtraConfig
    
    ExtraConfig --> CUDAGraph
    CUDAGraph --> BatchSizes
    BatchSizes --> AttentionDP
```

Sources: [docs/deploy_guidance.md:98-190]()

## Model Configuration and Compatibility

### Model Type Configuration

Kimi K2 uses a specific model type identifier to enable optimizations in supported inference engines.

```mermaid
graph TB
    subgraph "Model Type Handling"
        ConfigJSON["config.json<br/>model_type field"]
        KimiK2Type["kimi_k2<br/>Optimized path"]
        DeepSeekV3Type["deepseek_v3<br/>Compatibility fallback"]
    end
    
    subgraph "Inference Engine Support"
        SupportedEngines["vLLM, SGLang<br/>Native kimi_k2 support"]
        UnsupportedEngines["Other frameworks<br/>Manual workaround needed"]
    end
    
    subgraph "Tool Calling Impact"
        NativeParser["--tool-call-parser kimi_k2<br/>Automatic parsing"]
        ManualParsing["Manual tool call parsing<br/>Custom implementation"]
    end
    
    ConfigJSON --> KimiK2Type
    ConfigJSON --> DeepSeekV3Type
    
    KimiK2Type --> SupportedEngines
    DeepSeekV3Type --> UnsupportedEngines
    
    SupportedEngines --> NativeParser
    UnsupportedEngines --> ManualParsing
```

Sources: [docs/deploy_guidance.md:192-197]()

### Tool Calling Configuration

Tool calling requires specific parser configuration across different engines:

| Engine | Parameter | Purpose |
|--------|-----------|---------|
| vLLM | `--tool-call-parser kimi_k2` | Native tool call parsing |
| vLLM | `--enable-auto-tool-choice` | Automatic tool selection |
| SGLang | `--tool-call-parser kimi_k2` | Native tool call parsing |
| TensorRT-LLM | Manual parsing | Custom implementation required |
| KTransformers | Manual parsing | Custom implementation required |

Sources: [docs/deploy_guidance.md:25-26](), [docs/deploy_guidance.md:31-32](), [docs/deploy_guidance.md:64]()

## Common Deployment Patterns

### Small Scale Deployment (≤16 GPUs)

```mermaid
graph LR
    subgraph "Single Node Setup"
        ModelCheckpoint["Model Checkpoint<br/>moonshotai/Kimi-K2-Instruct"]
        vLLMServer["vLLM Server<br/>--tensor-parallel-size 16"]
        APIEndpoint["API Endpoint<br/>:8000/v1/chat/completions"]
    end
    
    subgraph "Configuration"
        TensorParallel["Tensor Parallelism<br/>16 GPUs max"]
        ToolSupport["Tool Calling<br/>--enable-auto-tool-choice"]
        ModelName["Served Model<br/>kimi-k2"]
    end
    
    ModelCheckpoint --> vLLMServer
    vLLMServer --> APIEndpoint
    vLLMServer --> TensorParallel
    vLLMServer --> ToolSupport
    vLLMServer --> ModelName
```

### Large Scale Deployment (64+ GPUs)

```mermaid
graph TB
    subgraph "Multi-node Cluster"
        PrefillCluster["Prefill Cluster<br/>4 nodes × 8 GPUs"]
        DecodeCluster["Decode Cluster<br/>12 nodes × 8 GPUs"]
        LoadBalancer["Load Balancer<br/>Traffic routing"]
    end
    
    subgraph "Network Configuration"
        InfiniBand["InfiniBand<br/>--disaggregation-ib-device"]
        MasterIP["Master IP<br/>Coordination"]
        DistInit["Distributed Init<br/>--dist-init-addr"]
    end
    
    subgraph "Performance Tuning"
        BatchOverlap["--enable-two-batch-overlap"]
        ChunkedPrefill["--chunked-prefill-size 131072"]
        CUDAGraph["--cuda-graph-bs 480"]
    end
    
    PrefillCluster --> LoadBalancer
    DecodeCluster --> LoadBalancer
    
    PrefillCluster --> InfiniBand
    DecodeCluster --> InfiniBand
    InfiniBand --> MasterIP
    MasterIP --> DistInit
    
    PrefillCluster --> BatchOverlap
    PrefillCluster --> ChunkedPrefill
    DecodeCluster --> CUDAGraph
```

Sources: [docs/deploy_guidance.md:68-83]()

---

# Page: Inference Engines

# Inference Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deploy_guidance.md](docs/deploy_guidance.md)

</details>



This document covers the inference engines supported by Kimi K2 for local deployment, including their configuration parameters, parallelism strategies, and hardware requirements. It provides detailed setup instructions for production deployments across different infrastructure configurations.

For cloud API access without local deployment, see [API Access](#3.1). For parallelism strategy selection guidance, see [Parallelism Strategies](#4.2).

## Supported Inference Engines

Kimi K2 supports four primary inference engines, each optimized for different deployment scenarios and hardware configurations:

| Engine | Primary Use Case | Hardware Target | Parallelism Support |
|--------|------------------|-----------------|-------------------|
| vLLM | General-purpose GPU inference | H200, H20 | TP, DP+EP |
| SGLang | High-throughput, disaggregated inference | H200 clusters | TP, DP+EP, Prefill-Decode |
| KTransformers | CPU-optimized inference | CPU, AMX | Single-node |
| TensorRT-LLM | Multi-node enterprise deployment | H200 clusters | TP, EP, MPI |

### Engine Selection Criteria

```mermaid
graph TD
    Start["Deployment Decision"] --> GPU{"GPU Available?"}
    GPU -->|No| KTrans["KTransformers<br/>CPU/AMX Deployment"]
    GPU -->|Yes| Scale{"Scale Requirement"}
    
    Scale -->|"≤16 GPUs"| TP_Choice["Tensor Parallelism<br/>vLLM or SGLang"]
    Scale -->|"16+ GPUs"| Strategy{"Deployment Strategy"}
    
    Strategy -->|"Unified Serving"| DPEP["Data + Expert Parallelism<br/>vLLM or SGLang"]
    Strategy -->|"Disaggregated"| PrefillDecode["Prefill-Decode Split<br/>SGLang Only"]
    Strategy -->|"Enterprise MPI"| TensorRT["TensorRT-LLM<br/>Multi-node MPI"]
    
    TP_Choice --> ToolCall{"Tool Calling Required?"}
    DPEP --> ToolCall
    PrefillDecode --> ToolCall
    TensorRT --> ToolCall
    KTrans --> ToolCall
    
    ToolCall -->|Yes| ToolParser["Add --tool-call-parser kimi_k2"]
    ToolCall -->|No| Deploy["Deploy Model"]
    ToolParser --> Deploy
```

Sources: [docs/deploy_guidance.md:7-197]()

## vLLM Engine

vLLM provides the most straightforward deployment path for Kimi K2, supporting both tensor parallelism for smaller deployments and data parallelism with expert parallelism for larger clusters.

### Tensor Parallelism Configuration

For deployments with 16 or fewer GPUs, vLLM uses pure tensor parallelism:

```bash
vllm serve $MODEL_PATH \
  --port 8000 \
  --served-model-name kimi-k2 \
  --trust-remote-code \
  --tensor-parallel-size 16 \
  --enable-auto-tool-choice \
  --tool-call-parser kimi_k2
```

### Data Parallelism + Expert Parallelism

For larger deployments requiring more than 16 GPUs, vLLM combines data parallelism with expert parallelism:

```mermaid
graph LR
    subgraph "Node 0"
        Node0["vllm serve<br/>--data-parallel-start-rank 0<br/>--data-parallel-size-local 8"]
    end
    
    subgraph "Node 1"  
        Node1["vllm serve<br/>--headless<br/>--data-parallel-start-rank 8<br/>--data-parallel-size-local 8"]
    end
    
    subgraph "Configuration"
        MasterIP["--data-parallel-address $MASTER_IP"]
        RPCPort["--data-parallel-rpc-port $PORT"]
        ExpertParallel["--enable-expert-parallel"]
        BatchTokens["--max-num-batched-tokens 8192"]
        MaxSeqs["--max-num-seqs 256"]
        GPUMem["--gpu-memory-utilization 0.85"]
    end
    
    Node0 --> MasterIP
    Node1 --> MasterIP
    Node0 --> RPCPort
    Node1 --> RPCPort
    Node0 --> ExpertParallel
    Node1 --> ExpertParallel
    Node0 --> BatchTokens
    Node1 --> BatchTokens
    Node0 --> MaxSeqs
    Node1 --> MaxSeqs
    Node0 --> GPUMem
    Node1 --> GPUMem
```

Key configuration parameters for vLLM DP+EP mode:
- `--data-parallel-size`: Total number of data parallel processes
- `--data-parallel-size-local`: Number of local processes per node
- `--enable-expert-parallel`: Enables expert parallelism for MoE layers
- `--max-num-batched-tokens`: Maximum tokens processed in a batch
- `--gpu-memory-utilization`: GPU memory utilization fraction

Sources: [docs/deploy_guidance.md:7-44]()

## SGLang Engine

SGLang provides advanced features for high-throughput inference, including prefill-decode disaggregation for large-scale deployments.

### Tensor Parallelism Setup

SGLang's tensor parallelism configuration for multi-node deployment:

```bash
# Node 0
python -m sglang.launch_server \
  --model-path $MODEL_PATH \
  --tp 16 \
  --dist-init-addr $MASTER_IP:50000 \
  --nnodes 2 \
  --node-rank 0 \
  --trust-remote-code \
  --tool-call-parser kimi_k2

# Node 1  
python -m sglang.launch_server \
  --model-path $MODEL_PATH \
  --tp 16 \
  --dist-init-addr $MASTER_IP:50000 \
  --nnodes 2 \
  --node-rank 1 \
  --trust-remote-code \
  --tool-call-parser kimi_k2
```

### Prefill-Decode Disaggregation

SGLang's most advanced feature is prefill-decode disaggregation, which separates prefill and decode phases across different node clusters:

```mermaid
graph TB
    subgraph "Prefill Cluster (4 Nodes)"
        PrefillNode0["prefill-node-0<br/>--disaggregation-mode prefill<br/>--tp-size 32, --dp-size 32"]
        PrefillNode1["prefill-node-1<br/>--node-rank 1"]
        PrefillNode2["prefill-node-2<br/>--node-rank 2"] 
        PrefillNode3["prefill-node-3<br/>--node-rank 3"]
    end
    
    subgraph "Decode Cluster (12 Nodes)"
        DecodeNode0["decode-node-0<br/>--disaggregation-mode decode<br/>--tp-size 96, --dp-size 96"]
        DecodeNodes["decode-nodes-1-11<br/>--node-rank 1-11"]
    end
    
    subgraph "Load Balancer"
        PDLB["sglang.srt.disaggregation.launch_lb<br/>--prefill http://prefill-node-0:30000<br/>--decode http://decode-node-0:30000"]
    end
    
    PrefillNode0 --> PDLB
    DecodeNode0 --> PDLB
    PDLB --> Client["Client Requests"]
    
    subgraph "Key Parameters"
        ChunkedPrefill["--chunked-prefill-size 131072"]
        MaxRunning["--max-running-requests 1024/46080"]
        CudaGraph["--cuda-graph-bs 480"]
        MemFraction["--mem-fraction-static 0.85/0.8"]
    end
```

Environment variables for SGLang disaggregated deployment:
- `SGLANG_DISAGGREGATION_HEARTBEAT_INTERVAL`: Heartbeat timeout setting
- `SGLANG_DISAGGREGATION_BOOTSTRAP_TIMEOUT`: Bootstrap timeout
- `SGLANG_DEEPEP_NUM_MAX_DISPATCH_TOKENS_PER_RANK`: Token dispatch limit

Sources: [docs/deploy_guidance.md:46-83]()

## KTransformers Engine

KTransformers specializes in CPU-optimized inference using GGUF format models with optional AMX acceleration.

### Basic CPU Deployment

```bash
python ktransformers/server/main.py \
  --model_path /path/to/K2 \
  --gguf_path /path/to/K2 \
  --cache_lens 30000
```

### AMX Optimization

For Intel AMX-enabled CPUs:

```bash
python ktransformers/server/main.py \
  --model_path /path/to/K2 \
  --gguf_path /path/to/K2 \
  --cache_lens 30000 \
  --optimize_config_path ktransformers/optimize/optimize_rules/DeepSeek-V3-Chat-fp8-linear-ggml-experts-serve-amx.yaml
```

Configuration requirements:
- Copy all configuration files (excluding `.safetensors`) to GGUF checkpoint folder
- GGUF format model files required
- AMX optimization config available for Intel hardware

Sources: [docs/deploy_guidance.md:85-96]()

## TensorRT-LLM Engine

TensorRT-LLM provides enterprise-grade multi-node deployment with MPI coordination.

### Prerequisites and Setup

```mermaid
graph TD
    subgraph "Environment Setup"
        TRTBuild["Build TensorRT-LLM v1.0.0-rc2<br/>from source"]
        Docker["Start TRT-LLM docker container<br/>--network host --privileged"]
        Blobfile["pip install blobfile"]
    end
    
    subgraph "SSH Configuration"
        SSHServer["apt-get install openssh-server<br/>PermitRootLogin yes<br/>Port 2233"]
        SSHKeys["ssh-keygen -t ed25519<br/>ssh-copy-id between nodes"]
        SSHService["service ssh restart"]
    end
    
    subgraph "TensorRT Config"
        ExtraConfig["extra-llm-api-config.yml<br/>CUDA graph config<br/>Attention DP settings"]
    end
    
    TRTBuild --> Docker
    Docker --> Blobfile
    Docker --> SSHServer
    SSHServer --> SSHKeys
    SSHKeys --> SSHService
    SSHService --> ExtraConfig
    ExtraConfig --> MPIRun["mpirun deployment"]
```

### Multi-node MPI Deployment

```bash
mpirun -np 16 \
  -H <HOST1>:8,<HOST2>:8 \
  -mca plm_rsh_args "-p 2233" \
  --allow-run-as-root \
  trtllm-llmapi-launch trtllm-serve serve \
  --backend pytorch \
  --tp_size 16 \
  --ep_size 8 \
  --kv_cache_free_gpu_memory_fraction 0.95 \
  --trust_remote_code \
  --max_batch_size 128 \
  --max_num_tokens 4096 \
  --extra_llm_api_options /path/to/extra-llm-api-config.yml \
  --port 8000 \
  <YOUR_MODEL_DIR>
```

Key TensorRT-LLM parameters:
- `--tp_size`: Tensor parallelism size
- `--ep_size`: Expert parallelism size  
- `--kv_cache_free_gpu_memory_fraction`: KV cache memory allocation
- `--enable_attention_dp`: Enable attention data parallelism

Sources: [docs/deploy_guidance.md:98-191]()

## Tool Calling Integration

All inference engines support Kimi K2's tool calling capabilities through the `--tool-call-parser kimi_k2` parameter.

### Common Tool Calling Parameters

```mermaid
graph LR
    subgraph "Engine Configuration"
        vLLMTool["vLLM<br/>--enable-auto-tool-choice<br/>--tool-call-parser kimi_k2"]
        SGLangTool["SGLang<br/>--tool-call-parser kimi_k2"]
        TensorRTTool["TensorRT-LLM<br/>Built-in tool support"]
        KTransTool["KTransformers<br/>Manual parsing required"]
    end
    
    subgraph "Model Config"
        ModelType["config.json<br/>model_type: kimi_k2"]
        Architecture["DeepSeekV3CausalLM<br/>architecture reuse"]
    end
    
    subgraph "Fallback Option"
        ManualFallback["Change model_type to deepseek_v3<br/>Manual tool call parsing"]
    end
    
    vLLMTool --> ModelType
    SGLangTool --> ModelType
    TensorRTTool --> ModelType
    KTransTool --> ManualFallback
    ModelType --> Architecture
```

### Framework Compatibility

The model uses `"model_type": "kimi_k2"` in `config.json` to enable optimal inference engine recognition. For unsupported frameworks, the `model_type` can be changed to `"deepseek_v3"` as a workaround, though manual tool call parsing may be required.

Sources: [docs/deploy_guidance.md:192-197]()

## Hardware Requirements

### Minimum Deployment Configuration

- **GPU Memory**: 16 H200 or H20 GPUs minimum for FP8 weights with 128k sequence length
- **CPU Deployment**: Standard CPU with optional AMX support for KTransformers
- **Network**: InfiniBand recommended for multi-node deployments (SGLang, TensorRT-LLM)

### Scaling Considerations

```mermaid
graph TD
    SingleNode["Single Node<br/>≤16 GPUs"] --> TPChoice["Tensor Parallelism<br/>vLLM/SGLang"]
    
    MultiNode["Multi-node<br/>16+ GPUs"] --> Strategy{"Deployment Strategy"}
    
    Strategy -->|"Unified Serving"| DPEP["DP+EP<br/>vLLM/SGLang"]
    Strategy -->|"Disaggregated"| PrefillDecode["4P+12D<br/>SGLang Only"]
    Strategy -->|"Enterprise"| TensorRT["MPI Deployment<br/>TensorRT-LLM"]
    
    TPChoice --> MemUtil["GPU Memory Utilization<br/>0.85-0.95"]
    DPEP --> MemUtil
    PrefillDecode --> MemUtil
    TensorRT --> MemUtil
    
    MemUtil --> BatchSize["Batch Size Tuning<br/>max_num_seqs: 256-46080"]
```

Sources: [docs/deploy_guidance.md:9-11]()

---

# Page: Parallelism Strategies

# Parallelism Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deploy_guidance.md](docs/deploy_guidance.md)

</details>



This document covers the various parallelism strategies available for deploying Kimi K2 across multiple GPUs and nodes. It explains when to use Tensor Parallelism, Data Parallelism + Expert Parallelism, and advanced techniques like Prefill-Decode Disaggregation. For specific inference engine configurations, see [Inference Engines](#4.1). For multi-node networking setup, see [Multi-node Configuration](#4.3).

## Overview

Kimi K2's Mixture-of-Experts architecture requires careful consideration of parallelism strategies to achieve optimal performance. The choice depends on the number of GPUs available and the specific workload characteristics. The minimum deployment unit for Kimi K2 FP8 weights with 128k sequence length requires 16 GPUs on H200 or H20 platforms.

### Parallelism Strategy Decision Matrix

| GPU Count | Recommended Strategy | Use Case |
|-----------|---------------------|----------|
| ≤ 16      | Tensor Parallelism | Single-node or small multi-node |
| 16+       | Data Parallelism + Expert Parallelism | High throughput scenarios |
| 32+ (Advanced) | Prefill-Decode Disaggregation | Ultra-high throughput with specialized optimization |

### Parallelism Strategy Overview

```mermaid
graph TB
    subgraph "Hardware Configuration"
        H200["H200 GPUs"]
        H20["H20 GPUs"]
        Node1["Node 1 (8 GPUs)"]
        Node2["Node 2 (8 GPUs)"]
    end
    
    subgraph "Parallelism Strategies"
        TP["Tensor Parallelism (TP)"]
        DPEP["Data Parallelism + Expert Parallelism (DP+EP)"]
        PDD["Prefill-Decode Disaggregation"]
    end
    
    subgraph "Engine Implementation"
        vLLM_TP["vLLM --tensor-parallel-size"]
        vLLM_DPEP["vLLM --data-parallel-size --enable-expert-parallel"]
        SGLang_TP["SGLang --tp"]
        SGLang_DPEP["SGLang --dp-size --enable-deepep-moe"]
        TRT_MPI["TensorRT-LLM mpirun --tp_size --ep_size"]
    end
    
    subgraph "Model Architecture Impact"
        MoELayers["60 MoE Layers"]
        ExpertRouting["384 Experts, 8 Selected"]
        DenseLayer["1 Dense Layer"]
    end
    
    H200 --> TP
    H20 --> TP
    Node1 --> TP
    Node2 --> TP
    
    TP --> vLLM_TP
    TP --> SGLang_TP
    DPEP --> vLLM_DPEP
    DPEP --> SGLang_DPEP
    DPEP --> TRT_MPI
    PDD --> SGLang_DPEP
    
    MoELayers --> ExpertRouting
    ExpertRouting --> DPEP
    DenseLayer --> TP
```

Sources: [docs/deploy_guidance.md:8-44]()

## Tensor Parallelism

Tensor Parallelism divides model parameters across multiple GPUs, with each GPU handling a portion of the computation for each layer. This approach is recommended when using 16 or fewer GPUs.

### Key Characteristics

- **GPU Limit**: Effective for parallelism degree ≤ 16
- **Communication Pattern**: High inter-GPU communication due to tensor splitting
- **Memory Distribution**: Model weights are split across GPUs
- **Latency**: Lower latency for smaller batch sizes

### vLLM Tensor Parallelism Configuration

```bash
vllm serve $MODEL_PATH \
  --port 8000 \
  --served-model-name kimi-k2 \
  --trust-remote-code \
  --tensor-parallel-size 16 \
  --enable-auto-tool-choice \
  --tool-call-parser kimi_k2
```

### SGLang Tensor Parallelism Configuration

```bash
# Node 0
python -m sglang.launch_server \
  --model-path $MODEL_PATH \
  --tp 16 \
  --dist-init-addr $MASTER_IP:50000 \
  --nnodes 2 \
  --node-rank 0 \
  --trust-remote-code \
  --tool-call-parser kimi_k2
```

### Tensor Parallelism Implementation

```mermaid
graph LR
    subgraph "Multi-Node Setup"
        Node0["Node 0 (8 GPUs)"]
        Node1["Node 1 (8 GPUs)"]
    end
    
    subgraph "Model Layer Distribution"
        Layer1["Layer 1 Split"]
        Layer2["Layer 2 Split"]
        LayerN["Layer N Split"]
    end
    
    subgraph "Communication Pattern"
        AllReduce["All-Reduce Operations"]
        Broadcast["Broadcast Operations"]
        P2P["Point-to-Point Communication"]
    end
    
    subgraph "Engine Parameters"
        vLLM_TP_Size["--tensor-parallel-size 16"]
        SGLang_TP["--tp 16"]
        SGLang_NNodes["--nnodes 2"]
        SGLang_Rank["--node-rank 0/1"]
    end
    
    Node0 --> Layer1
    Node1 --> Layer1
    Node0 --> Layer2
    Node1 --> Layer2
    
    Layer1 --> AllReduce
    Layer2 --> AllReduce
    LayerN --> AllReduce
    
    AllReduce --> Broadcast
    Broadcast --> P2P
    
    vLLM_TP_Size --> Node0
    SGLang_TP --> Node0
    SGLang_NNodes --> Node0
    SGLang_Rank --> Node0
```

Sources: [docs/deploy_guidance.md:12-27](), [docs/deploy_guidance.md:51-61]()

## Data Parallelism + Expert Parallelism

Data Parallelism + Expert Parallelism (DP+EP) combines data parallelism with expert-specific parallelism, leveraging Kimi K2's MoE architecture. This strategy is recommended for deployments with more than 16 GPUs.

### Key Characteristics

- **Scalability**: Designed for 16+ GPUs
- **Expert Distribution**: Different experts run on different GPU groups
- **Data Batching**: Multiple data batches processed simultaneously
- **Throughput**: Higher throughput for larger batch sizes

### vLLM DP+EP Configuration

```bash
# Node 0
vllm serve $MODEL_PATH \
  --port 8000 \
  --served-model-name kimi-k2 \
  --trust-remote-code \
  --data-parallel-size 16 \
  --data-parallel-size-local 8 \
  --data-parallel-address $MASTER_IP \
  --data-parallel-rpc-port $PORT \
  --enable-expert-parallel \
  --max-num-batched-tokens 8192 \
  --max-num-seqs 256 \
  --gpu-memory-utilization 0.85
```

### Expert Parallelism Architecture

```mermaid
graph TB
    subgraph "Data Parallel Groups"
        DP_Group1["DP Group 1"]
        DP_Group2["DP Group 2"]
        DP_GroupN["DP Group N"]
    end
    
    subgraph "Expert Distribution"
        Expert_Set1["Experts 1-48"]
        Expert_Set2["Experts 49-96"]
        Expert_Set3["Experts 97-144"]
        Expert_SetN["Experts 337-384"]
    end
    
    subgraph "Configuration Parameters"
        DP_Size["--data-parallel-size 16"]
        DP_Local["--data-parallel-size-local 8"]
        EP_Enable["--enable-expert-parallel"]
        Batch_Tokens["--max-num-batched-tokens 8192"]
        Max_Seqs["--max-num-seqs 256"]
    end
    
    subgraph "Communication"
        RPC_Port["--data-parallel-rpc-port"]
        Master_Addr["--data-parallel-address"]
        Expert_Routing["Expert Routing Layer"]
    end
    
    DP_Group1 --> Expert_Set1
    DP_Group2 --> Expert_Set2
    DP_Group2 --> Expert_Set3
    DP_GroupN --> Expert_SetN
    
    Expert_Set1 --> Expert_Routing
    Expert_Set2 --> Expert_Routing
    Expert_Set3 --> Expert_Routing
    Expert_SetN --> Expert_Routing
    
    DP_Size --> DP_Group1
    DP_Local --> DP_Group1
    EP_Enable --> Expert_Set1
    
    RPC_Port --> Master_Addr
    Master_Addr --> Expert_Routing
```

Sources: [docs/deploy_guidance.md:34-44](), [docs/deploy_guidance.md:66-67]()

## Prefill-Decode Disaggregation

Prefill-Decode Disaggregation is an advanced parallelism strategy available in SGLang that separates the prefill and decode phases of inference into different node groups for optimal resource utilization.

### Architecture Overview

- **Prefill Nodes**: Handle initial token processing (4 nodes in example)
- **Decode Nodes**: Handle autoregressive generation (12 nodes in example)
- **Load Balancer**: Coordinates between prefill and decode clusters

### SGLang Prefill-Decode Configuration

#### Prefill Node Configuration

```bash
python -m sglang.launch_server \
  --model-path $MODEL_PATH \
  --trust-remote-code \
  --disaggregation-mode prefill \
  --dist-init-addr $PREFILL_NODE0:5757 \
  --tp-size 32 \
  --dp-size 32 \
  --enable-dp-attention \
  --enable-deepep-moe \
  --chunked-prefill-size 131072 \
  --max-running-requests 1024 \
  --nnodes 4 \
  --tool-call-parser kimi_k2
```

#### Decode Node Configuration

```bash
python -m sglang.launch_server \
  --model-path $MODEL_PATH \
  --trust-remote-code \
  --disaggregation-mode decode \
  --dist-init-addr $DECODE_NODE0:5757 \
  --tp-size 96 \
  --dp-size 96 \
  --context-length 2176 \
  --enable-deepep-moe \
  --deepep-mode low_latency \
  --cuda-graph-bs 480 \
  --max-running-requests 46080 \
  --nnodes 12 \
  --tool-call-parser kimi_k2
```

### Prefill-Decode Disaggregation Architecture

```mermaid
graph TB
    subgraph "Prefill Cluster (4 Nodes)"
        PF_Node0["Prefill Node 0"]
        PF_Node1["Prefill Node 1"]
        PF_Node2["Prefill Node 2"]
        PF_Node3["Prefill Node 3"]
    end
    
    subgraph "Decode Cluster (12 Nodes)"
        DC_Node0["Decode Node 0"]
        DC_Node1["Decode Node 1"]
        DC_NodeN["Decode Node N"]
    end
    
    subgraph "Load Balancer"
        PDLB["sglang.srt.disaggregation.launch_lb"]
        PF_Endpoint["Prefill Endpoint"]
        DC_Endpoint["Decode Endpoint"]
    end
    
    subgraph "Configuration Differences"
        PF_Config["--disaggregation-mode prefill<br/>--chunked-prefill-size 131072<br/>--max-running-requests 1024<br/>--tp-size 32"]
        DC_Config["--disaggregation-mode decode<br/>--context-length 2176<br/>--cuda-graph-bs 480<br/>--max-running-requests 46080<br/>--tp-size 96"]
    end
    
    subgraph "Communication"
        IB_Device["--disaggregation-ib-device"]
        Heartbeat["SGLANG_DISAGGREGATION_HEARTBEAT_INTERVAL"]
        Timeout["SGLANG_DISAGGREGATION_WAITING_TIMEOUT"]
    end
    
    PF_Node0 --> PDLB
    PF_Node1 --> PDLB
    PF_Node2 --> PDLB
    PF_Node3 --> PDLB
    
    PDLB --> DC_Node0
    PDLB --> DC_Node1
    PDLB --> DC_NodeN
    
    PF_Config --> PF_Node0
    DC_Config --> DC_Node0
    
    IB_Device --> PF_Node0
    IB_Device --> DC_Node0
    Heartbeat --> PF_Node0
    Timeout --> DC_Node0
    
    PDLB --> PF_Endpoint
    PDLB --> DC_Endpoint
```

Sources: [docs/deploy_guidance.md:68-83]()

## Hardware Considerations

### GPU Memory Utilization

Different parallelism strategies have varying memory requirements and utilization patterns:

| Strategy | Memory Pattern | Utilization Setting |
|----------|---------------|-------------------|
| Tensor Parallelism | Distributed weights | Default (0.9) |
| DP+EP | Replicated + Expert-specific | `--gpu-memory-utilization 0.85` |
| Prefill-Decode | Specialized per phase | `--mem-fraction-static 0.85/0.8` |

### Platform-Specific Configurations

#### H200 Platform
- High memory capacity allows for larger batch sizes
- Optimal for DP+EP with `--max-num-batched-tokens 8192`
- Supports prefill-decode disaggregation with large context lengths

#### H20 Platform
- Cost-optimized deployment
- Recommended for standard tensor parallelism
- Memory constraints may require smaller batch sizes

### Multi-Node Networking Requirements

```mermaid
graph TB
    subgraph "Network Requirements"
        InfiniBand["InfiniBand Networking"]
        Ethernet["High-Speed Ethernet"]
        NVLink["NVLink (Intra-node)"]
    end
    
    subgraph "Engine-Specific Networking"
        vLLM_Ray["vLLM Ray Cluster"]
        SGLang_Dist["SGLang --dist-init-addr"]
        TRT_MPI["TensorRT-LLM mpirun"]
        KTrans_Local["KTransformers (Single Node)"]
    end
    
    subgraph "Configuration Parameters"
        SGLang_IB["--disaggregation-ib-device"]
        TRT_SSH["SSH Passwordless Access"]
        Ray_Init["Ray Head Node"]
    end
    
    InfiniBand --> SGLang_IB
    Ethernet --> SGLang_Dist
    NVLink --> vLLM_Ray
    
    vLLM_Ray --> Ray_Init
    SGLang_Dist --> SGLang_IB
    TRT_MPI --> TRT_SSH
    
    InfiniBand --> SGLang_Dist
    InfiniBand --> TRT_MPI
```

Sources: [docs/deploy_guidance.md:72-82](), [docs/deploy_guidance.md:110-190]()

## Engine-Specific Implementation Details

### TensorRT-LLM Multi-Node Setup

TensorRT-LLM uses MPI for multi-node coordination and supports both tensor parallelism and expert parallelism:

```bash
mpirun -np 16 \
  -H <HOST1>:8,<HOST2>:8 \
  -mca plm_rsh_args "-p 2233" \
  --allow-run-as-root \
  trtllm-llmapi-launch trtllm-serve serve \
  --backend pytorch \
  --tp_size 16 \
  --ep_size 8 \
  --kv_cache_free_gpu_memory_fraction 0.95 \
  --max_batch_size 128 \
  --max_num_tokens 4096
```

### KTransformers CPU Optimization

KTransformers supports CPU deployment with specialized optimizations:

```bash
python ktransformers/server/main.py \
  --model_path /path/to/K2 \
  --gguf_path /path/to/K2 \
  --cache_lens 30000 \
  --optimize_config_path ktransformers/optimize/optimize_rules/DeepSeek-V3-Chat-fp8-linear-ggml-experts-serve-amx.yaml
```

### Model Type Configuration

All inference engines require proper model type identification for optimal performance:

```json
{
  "model_type": "kimi_k2"
}
```

For unsupported frameworks, the model type can be temporarily changed to `"deepseek_v3"` with manual tool call parsing.

Sources: [docs/deploy_guidance.md:98-190](), [docs/deploy_guidance.md:192-197]()

---

# Page: Multi-node Configuration

# Multi-node Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deploy_guidance.md](docs/deploy_guidance.md)

</details>



This document covers the setup and configuration of Kimi K2 deployments across multiple nodes in a distributed environment. Multi-node configuration is essential for large-scale deployments that exceed the memory or compute capacity of a single node, typically involving 16+ GPUs distributed across multiple machines.

For single-node deployment configurations, see [Local Setup](#3.2). For parallelism strategies within a single node, see [Parallelism Strategies](#4.2). For inference engine selection and basic configuration, see [Inference Engines](#4.1).

## Network Requirements and Infrastructure

Multi-node deployments require careful network configuration to ensure proper communication between nodes. The infrastructure must support high-bandwidth, low-latency communication for model parameter synchronization and distributed inference coordination.

### Network Communication Patterns

```mermaid
graph TB
    subgraph "Multi-node Cluster"
        subgraph "Master Node"
            MasterProcess["Master Process<br/>--dist-init-addr"]
            MasterGPUs["GPUs 0-7<br/>--node-rank 0"]
        end
        
        subgraph "Worker Node 1"
            WorkerProcess1["Worker Process<br/>--headless"]
            WorkerGPUs1["GPUs 8-15<br/>--node-rank 1"]
        end
        
        subgraph "Worker Node N"
            WorkerProcessN["Worker Process<br/>--headless"]
            WorkerGPUsN["GPUs N*8:(N+1)*8<br/>--node-rank N"]
        end
    end
    
    subgraph "Network Communication"
        TCPComm["TCP Communication<br/>Control Plane"]
        IBComm["InfiniBand/RDMA<br/>Data Plane"]
        SSHComm["SSH Communication<br/>Process Coordination"]
    end
    
    MasterProcess --> TCPComm
    WorkerProcess1 --> TCPComm
    WorkerProcessN --> TCPComm
    
    MasterGPUs --> IBComm
    WorkerGPUs1 --> IBComm
    WorkerGPUsN --> IBComm
    
    MasterProcess --> SSHComm
    WorkerProcess1 --> SSHComm
    WorkerProcessN --> SSHComm
```

Sources: [docs/deploy_guidance.md:1-197]()

### Hardware Requirements

Multi-node deployments typically require specialized hardware configurations:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| GPU Memory | H200 (80GB) or H20 (32GB) | Model parameter storage |
| Network | InfiniBand or high-speed Ethernet | Inter-node communication |
| Storage | Shared filesystem or replicated model weights | Model access across nodes |
| CPU | High core count | Process coordination and data handling |

## Parallelism Strategies for Multi-node

Multi-node deployments leverage different parallelism strategies depending on the scale and hardware configuration. The choice between strategies affects performance, memory usage, and implementation complexity.

### Tensor Parallelism Across Nodes

```mermaid
graph LR
    subgraph "Tensor Parallelism Distribution"
        subgraph "Node 0 (GPUs 0-7)"
            TP0["Tensor Shards 0-7<br/>--tensor-parallel-size 16"]
        end
        
        subgraph "Node 1 (GPUs 8-15)"
            TP1["Tensor Shards 8-15<br/>--tensor-parallel-size 16"]
        end
        
        subgraph "Communication Pattern"
            AllReduce["All-Reduce Operations<br/>Parameter Synchronization"]
            AllGather["All-Gather Operations<br/>Activation Sharing"]
        end
    end
    
    TP0 --> AllReduce
    TP1 --> AllReduce
    TP0 --> AllGather
    TP1 --> AllGather
```

Sources: [docs/deploy_guidance.md:12-33](), [docs/deploy_guidance.md:51-65]()

### Data Parallelism + Expert Parallelism

```mermaid
graph TB
    subgraph "DP+EP Multi-node Architecture"
        subgraph "Data Parallel Groups"
            DP0["DP Group 0<br/>--data-parallel-size 16"]
            DP1["DP Group 1<br/>--data-parallel-size 16"]
        end
        
        subgraph "Expert Parallel Groups"
            EP0["Expert Group 0<br/>--enable-expert-parallel"]
            EP1["Expert Group 1<br/>--enable-expert-parallel"]
        end
        
        subgraph "Coordination"
            MasterAddr["Master Address<br/>--data-parallel-address"]
            RPCPort["RPC Port<br/>--data-parallel-rpc-port"]
        end
    end
    
    DP0 --> MasterAddr
    DP1 --> MasterAddr
    EP0 --> RPCPort
    EP1 --> RPCPort
```

Sources: [docs/deploy_guidance.md:34-44](), [docs/deploy_guidance.md:66-83]()

## Engine-specific Multi-node Configurations

Different inference engines have distinct approaches to multi-node deployment, each with specific parameters and setup requirements.

### vLLM Multi-node Setup

vLLM supports multi-node deployment through both tensor parallelism and data parallelism with expert parallelism. The configuration varies based on the parallelism strategy chosen.

**Tensor Parallelism Configuration:**
```bash
# Master node command structure
vllm serve $MODEL_PATH \
  --tensor-parallel-size 16 \
  --trust-remote-code \
  --tool-call-parser kimi_k2
```

**Data Parallelism + Expert Parallelism Configuration:**
```bash
# Master node (rank 0)
vllm serve $MODEL_PATH \
  --data-parallel-size 16 \
  --data-parallel-size-local 8 \
  --data-parallel-address $MASTER_IP \
  --enable-expert-parallel

# Worker node (rank 8+)
vllm serve $MODEL_PATH \
  --headless \
  --data-parallel-start-rank 8 \
  --data-parallel-size 16 \
  --data-parallel-size-local 8
```

Sources: [docs/deploy_guidance.md:16-27](), [docs/deploy_guidance.md:39-44]()

### SGLang Multi-node Setup

SGLang provides advanced multi-node capabilities including prefill-decode disaggregation for large-scale deployments.

**Multi-node Coordination:**
```mermaid
graph TB
    subgraph "SGLang Multi-node Architecture"
        subgraph "Prefill Nodes (4P)"
            PrefillNode0["Prefill Node 0<br/>--disaggregation-mode prefill"]
            PrefillNode1["Prefill Node 1<br/>--disaggregation-mode prefill"]
        end
        
        subgraph "Decode Nodes (12D)"
            DecodeNode0["Decode Node 0<br/>--disaggregation-mode decode"]
            DecodeNodeN["Decode Node N<br/>--disaggregation-mode decode"]
        end
        
        subgraph "Load Balancer"
            PDLB["PDLB Process<br/>sglang.srt.disaggregation.launch_lb"]
        end
    end
    
    PrefillNode0 --> PDLB
    PrefillNode1 --> PDLB
    DecodeNode0 --> PDLB
    DecodeNodeN --> PDLB
```

**Basic Multi-node Command:**
```bash
# Node 0
python -m sglang.launch_server \
  --model-path $MODEL_PATH \
  --tp 16 \
  --dist-init-addr $MASTER_IP:50000 \
  --nnodes 2 \
  --node-rank 0
```

Sources: [docs/deploy_guidance.md:56-61](), [docs/deploy_guidance.md:68-83]()

### TensorRT-LLM Multi-node Setup

TensorRT-LLM requires MPI-based coordination and SSH access between nodes for multi-node deployments.

**SSH Configuration Requirements:**
```mermaid
graph LR
    subgraph "TensorRT-LLM Multi-node Setup"
        subgraph "SSH Prerequisites"
            SSHKeys["SSH Key Exchange<br/>Passwordless Access"]
            SSHConfig["SSH Configuration<br/>Port 2233"]
            SSHService["SSH Service<br/>PermitRootLogin yes"]
        end
        
        subgraph "MPI Coordination"
            MPIRun["mpirun Process<br/>-np 16 -H host1:8,host2:8"]
            MPIComm["MPI Communication<br/>-mca plm_rsh_args"]
        end
        
        subgraph "Container Setup"
            DockerHost["Docker Host Network<br/>--network host"]
            VolumeMount["Volume Mounts<br/>Model + Workspace"]
        end
    end
    
    SSHKeys --> MPIRun
    SSHConfig --> MPIComm
    DockerHost --> MPIRun
    VolumeMount --> MPIRun
```

**MPI Launch Command:**
```bash
mpirun -np 16 \
  -H <HOST1>:8,<HOST2>:8 \
  -mca plm_rsh_args "-p 2233" \
  --allow-run-as-root \
  trtllm-llmapi-launch trtllm-serve serve \
  --backend pytorch \
  --tp_size 16 \
  --ep_size 8
```

Sources: [docs/deploy_guidance.md:106-190]()

## Network Configuration and Coordination

Multi-node deployments require careful network configuration to ensure proper coordination between distributed processes.

### Communication Protocols

```mermaid
graph TB
    subgraph "Network Communication Stack"
        subgraph "Application Layer"
            HTTPEndpoints["HTTP Endpoints<br/>Port 8000"]
            RPCCalls["RPC Calls<br/>Inter-process Communication"]
        end
        
        subgraph "Transport Layer"
            TCPConnections["TCP Connections<br/>Control Messages"]
            UDPMessages["UDP Messages<br/>Heartbeat Monitoring"]
        end
        
        subgraph "Network Layer"
            InfiniBand["InfiniBand<br/>High-performance Data Transfer"]
            Ethernet["Ethernet<br/>Management Traffic"]
        end
    end
    
    HTTPEndpoints --> TCPConnections
    RPCCalls --> TCPConnections
    TCPConnections --> InfiniBand
    UDPMessages --> Ethernet
```

### Environment Variables and Configuration

Key environment variables for multi-node coordination:

| Variable | Purpose | Example |
|----------|---------|---------|
| `MASTER_IP` | Master node IP address | `192.168.1.100` |
| `CUDA_VISIBLE_DEVICES` | GPU visibility control | `0,1,2,3,4,5,6,7` |
| `NCCL_SOCKET_IFNAME` | Network interface for NCCL | `ib0` |
| `SGLANG_DISAGGREGATION_*` | SGLang coordination timeouts | Various timeout values |

Sources: [docs/deploy_guidance.md:72-79]()

## Troubleshooting and Best Practices

### Common Multi-node Issues

1. **Network Connectivity**: Ensure all nodes can reach each other on required ports
2. **GPU Visibility**: Verify CUDA device enumeration across nodes
3. **Model Loading**: Confirm model weights are accessible from all nodes
4. **Process Synchronization**: Check for proper coordination between distributed processes

### Performance Optimization

- Use InfiniBand for high-bandwidth inter-node communication
- Configure appropriate batch sizes for multi-node workloads
- Monitor GPU utilization across all nodes
- Implement proper load balancing for distributed inference

### Monitoring and Debugging

Multi-node deployments require comprehensive monitoring to identify bottlenecks and failures:

```mermaid
graph LR
    subgraph "Multi-node Monitoring"
        subgraph "Node-level Metrics"
            GPUUtil["GPU Utilization<br/>Per-node Monitoring"]
            NetworkIO["Network I/O<br/>Inter-node Bandwidth"]
            MemoryUsage["Memory Usage<br/>GPU + System Memory"]
        end
        
        subgraph "Cluster-level Metrics"
            Throughput["Inference Throughput<br/>Requests/Second"]
            Latency["End-to-end Latency<br/>P50, P95, P99"]
            LoadBalance["Load Distribution<br/>Across Nodes"]
        end
    end
    
    GPUUtil --> Throughput
    NetworkIO --> Latency
    MemoryUsage --> LoadBalance
```

Sources: [docs/deploy_guidance.md:1-197]()

---

# Page: Tool Calling

# Tool Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/tool_call_guidance.md](docs/tool_call_guidance.md)

</details>



This document provides an overview of Kimi K2's agentic tool calling capabilities, covering the system architecture, tool definition format, and integration methods. Tool calling enables Kimi-K2-Instruct to autonomously decide when and how to invoke external functions during conversations.

For step-by-step implementation instructions, see [Implementation Guide](#5.1). For advanced patterns including streaming and manual parsing, see [Advanced Patterns](#5.2).

## System Overview

Kimi K2's tool calling system allows the model to interact with external functions and APIs during conversation. The system supports multiple integration approaches:

- **OpenAI-compatible API**: Standard tool calling through `chat.completions.create`
- **Native format parsing**: Direct parsing of Kimi K2's tool call delimiters
- **Streaming mode**: Real-time tool call aggregation from response chunks

The tool calling capability is specifically designed for agentic workflows where the model needs to gather information or perform actions to complete user requests.

Sources: [README.md:698-772](), [docs/tool_call_guidance.md:1-8]()

## Tool Calling Process Flow

The tool calling process follows a request-response cycle where the model determines when tools are needed and the client executes them:

```mermaid
graph TB
    User[User] --> Request["User Request"]
    Request --> K2["Kimi-K2-Instruct"]
    K2 --> Decision{{"Tool Needed?"}}
    
    Decision -->|No| Response["Direct Response"]
    Decision -->|Yes| ToolCall["Tool Call Response<br/>finish_reason='tool_calls'"]
    
    ToolCall --> Client["Client Application"]
    Client --> ToolMap["tool_map lookup"]
    ToolMap --> Execute["Execute Function"]
    Execute --> Result["Tool Result"]
    
    Result --> Messages["Append to messages[]"]
    Messages --> K2
    
    Response --> End[End]
    
    K2 --> FinishCheck{{"finish_reason =="<br/>"tool_calls"}}
    FinishCheck -->|Yes| ToolCall
    FinishCheck -->|No| Response
```

**Tool Calling Process Components:**

1. **Tool Definition**: Functions described in OpenAI tool schema format
2. **Model Decision**: K2 autonomously decides when to invoke tools
3. **Tool Execution**: Client executes tools and returns results
4. **Result Integration**: Tool results are added to conversation history
5. **Continuation**: Process repeats until model has sufficient information

Sources: [docs/tool_call_guidance.md:3-7](), [README.md:739-749]()

## Tool Definition Format

Tools are defined using the OpenAI function calling schema format. Each tool requires a structured description that enables K2 to understand its purpose and parameters:

| Component | Description | Example |
|-----------|-------------|---------|
| `type` | Always "function" | `"function"` |
| `function.name` | Function identifier | `"get_weather"` |
| `function.description` | When to use the tool | `"Get weather information. Call this when user asks about weather"` |
| `function.parameters` | JSON schema for arguments | `{"type": "object", "required": ["city"], "properties": {...}}` |

**Tool Map Structure:**
```python
# Tool registry for execution
tool_map = {
    "get_weather": get_weather,
    "search_web": search_web,
    "calculate": calculate
}
```

Sources: [docs/tool_call_guidance.md:13-40](), [README.md:710-732]()

## API Integration Architecture

The tool calling system integrates with different API layers and inference engines:

```mermaid
graph TB
    subgraph "Client Layer"
        OpenAIClient["OpenAI Client"]
        HTTPClient["HTTP Client"]
        StreamClient["Streaming Client"]
    end
    
    subgraph "API Layer"
        ChatCompletions["/chat/completions"]
        Completions["/completions"]
        StreamEndpoint["Streaming Endpoints"]
    end
    
    subgraph "Inference Engine"
        vLLM["vLLM Engine"]
        SGLang["SGLang Engine"]
        TensorRT["TensorRT-LLM"]
        KTrans["KTransformers"]
    end
    
    subgraph "Kimi K2 Model"
        K2Instruct["Kimi-K2-Instruct"]
        ToolParser["Tool Call Parser"]
        NativeFormat["Native Tool Format<br/>|tool_calls_section_begin|"]
    end
    
    subgraph "Tool Execution"
        ToolRegistry["tool_map Registry"]
        ExternalAPI["External APIs"]
        LocalFunctions["Local Functions"]
    end
    
    OpenAIClient --> ChatCompletions
    HTTPClient --> Completions
    StreamClient --> StreamEndpoint
    
    ChatCompletions --> vLLM
    ChatCompletions --> SGLang
    Completions --> TensorRT
    StreamEndpoint --> KTrans
    
    vLLM --> K2Instruct
    SGLang --> K2Instruct
    TensorRT --> K2Instruct
    KTrans --> K2Instruct
    
    K2Instruct --> ToolParser
    ToolParser --> NativeFormat
    
    NativeFormat --> ToolRegistry
    ToolRegistry --> ExternalAPI
    ToolRegistry --> LocalFunctions
```

**Integration Points:**
- `client.chat.completions.create()` with `tools` parameter
- `tool_choice="auto"` for autonomous tool selection
- `finish_reason="tool_calls"` indicates tool execution needed
- `messages.append()` for tool results with `role="tool"`

Sources: [README.md:674-690](), [docs/tool_call_guidance.md:49-88]()

## Native Tool Parsing Format

Kimi K2 uses a specific delimiter format for tool calls that can be parsed manually when inference engines don't provide built-in tool parsing:

**Tool Call Delimiters:**
```
<|tool_calls_section_begin|>
<|tool_call_begin|>
functions.{function_name}:{index}
<|tool_call_argument_begin|>
{json_arguments}
<|tool_call_end|>
<|tool_calls_section_end|>
```

**Parsing Components:**
- `extract_tool_call_info()` function for manual parsing
- `functions.get_weather:0` format for tool IDs
- Regex patterns for extracting tool call sections
- JSON parsing for function arguments

Sources: [docs/tool_call_guidance.md:154-241]()

## Implementation Modes

The tool calling system supports three primary implementation modes:

| Mode | Use Case | Key Features |
|------|----------|--------------|
| **Synchronous** | Standard tool calling | `finish_reason` checking, message appending |
| **Streaming** | Real-time responses | Chunk aggregation, `tool_calls[]` building |
| **Manual Parsing** | Custom integrations | Direct `/completions` endpoint, regex parsing |

**Mode Selection Criteria:**
- **Synchronous**: When using OpenAI-compatible clients with tool parsing support
- **Streaming**: For real-time applications requiring immediate feedback
- **Manual**: When inference engine lacks native tool parsing capabilities

Sources: [docs/tool_call_guidance.md:89-153](), [docs/tool_call_guidance.md:154-241]()

## Temperature and Configuration

**Recommended Settings:**
- `temperature=0.6` for Kimi-K2-Instruct tool calling
- `tool_choice="auto"` for autonomous tool selection
- `max_tokens` based on expected tool output length

**API Compatibility:**
- OpenAI-compatible API available at `platform.moonshot.ai`
- Anthropic-compatible API with temperature mapping: `real_temperature = request_temperature * 0.6`

Sources: [README.md:652-655](), [README.md:692-694]()

---

# Page: Implementation Guide

# Implementation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tool_call_guidance.md](docs/tool_call_guidance.md)

</details>



This document provides step-by-step instructions for implementing tool calling functionality with Kimi K2. It covers the core implementation patterns, including tool definition, execution flow, and response handling. For advanced patterns like streaming aggregation and complex orchestration, see [Advanced Patterns](#5.2).

## Overview

Tool calling in Kimi K2 enables the model to autonomously decide when and how to invoke external functions during conversation. The implementation follows a structured request-response cycle where tools are defined using JSON schemas, passed to the model, and executed based on the model's decisions.

## Tool Definition and Preparation

### Function Schema Structure

Tools must be defined using a standardized JSON schema that describes the function signature, parameters, and purpose. The schema follows OpenAI's function calling format:

```mermaid
graph TD
    schema["Tool Schema"] --> type["type: 'function'"]
    schema --> func["function"]
    func --> name["name: string"]
    func --> desc["description: string"]
    func --> params["parameters"]
    params --> paramType["type: 'object'"]
    params --> required["required: array"]
    params --> properties["properties"]
    properties --> prop1["city: {type, description}"]
    properties --> prop2["date: {type, description}"]
```

**Sources: [docs/tool_call_guidance.md:13-40]()**

### Tool Registration Pattern

The implementation uses a dual-structure approach: a schema array for model communication and a function mapping dictionary for execution:

| Component | Purpose | Structure |
|-----------|---------|-----------|
| `tools` array | Model communication | JSON schema definitions |
| `tool_map` dictionary | Function execution | name → callable mapping |

**Sources: [docs/tool_call_guidance.md:17-39]()**

## Basic Implementation Flow

### Request-Response Cycle

The tool calling process follows a structured loop pattern that continues until the model determines it has sufficient information:

```mermaid
graph TD
    start["Start Conversation"] --> sendMsg["Send Message + Tools"]
    sendMsg --> modelResp["Model Response"]
    modelResp --> checkReason{"finish_reason == 'tool_calls'?"}
    checkReason -->|Yes| extractCalls["Extract Tool Calls"]
    checkReason -->|No| complete["Complete Response"]
    extractCalls --> executeTool["Execute Tool Function"]
    executeTool --> appendResult["Append Tool Result to Messages"]
    appendResult --> sendMsg
    complete --> end["End"]
```

**Sources: [docs/tool_call_guidance.md:41-88]()**

### Core Implementation Pattern

The implementation uses a `while` loop structure that checks `finish_reason` to determine when tool calling is complete:

```python
# From docs/tool_call_guidance.md:59-85
finish_reason = None
while finish_reason is None or finish_reason == "tool_calls":
    completion = client.chat.completions.create(...)
    choice = completion.choices[0]
    finish_reason = choice.finish_reason
```

**Sources: [docs/tool_call_guidance.md:59-85]()**

## Response Processing

### Tool Call Extraction

When `finish_reason` equals `"tool_calls"`, the response contains structured tool call information that must be parsed and executed:

```mermaid
graph LR
    response["Model Response"] --> message["choice.message"]
    message --> toolCalls["tool_calls array"]
    toolCalls --> callInfo["tool_call object"]
    callInfo --> functionName["function.name"]
    callInfo --> args["function.arguments"]
    callInfo --> callId["id"]
    args --> jsonParse["JSON.parse()"]
    jsonParse --> execute["tool_map[name](args)"]
```

**Sources: [docs/tool_call_guidance.md:73-77]()**

### Result Integration

Tool execution results must be properly formatted and appended to the conversation history:

| Field | Value | Purpose |
|-------|-------|---------|
| `role` | `"tool"` | Identifies message as tool result |
| `tool_call_id` | `tool_call.id` | Links result to specific call |
| `name` | `tool_call_name` | Function name for reference |
| `content` | `json.dumps(result)` | Serialized tool output |

**Sources: [docs/tool_call_guidance.md:80-85]()**

## Integration Patterns

### OpenAI Client Integration

The primary integration method uses the OpenAI Python client with Kimi K2 endpoints:

```python
# From docs/tool_call_guidance.md:51-67
client = OpenAI(base_url=endpoint, api_key='xxx')
completion = client.chat.completions.create(
    model='moonshotai/Kimi-K2-Instruct',
    messages=messages,
    tools=tools,
    tool_choice="auto"
)
```

**Sources: [docs/tool_call_guidance.md:51-67]()**

### Direct HTTP Integration

For scenarios requiring manual control, tool calls can be parsed directly from the `/completions` endpoint:

```mermaid
graph TD
    template["apply_chat_template()"] --> request["POST /completions"]
    request --> response["Raw Model Output"]
    response --> parse["extract_tool_call_info()"]
    parse --> delimiters["Parse Delimiters"]
    delimiters --> extract["Extract Tool Information"]
    extract --> execute["Execute Functions"]
```

**Sources: [docs/tool_call_guidance.md:162-211]()**

### Tool Call Format Specification

Kimi K2 uses specific delimiters for tool call formatting when parsing manually:

| Delimiter | Purpose |
|-----------|---------|
| `<|tool_calls_section_begin|>` | Start of tool calls block |
| `<|tool_calls_section_end|>` | End of tool calls block |
| `<|tool_call_begin|>` | Start of individual tool call |
| `<|tool_call_end|>` | End of individual tool call |
| `<|tool_call_argument_begin|>` | Separator between ID and arguments |

**Sources: [docs/tool_call_guidance.md:156-158]()**

## Error Handling Considerations

### Engine Compatibility

The `finish_reason` values may vary across different inference engines, requiring conditional logic adjustments:

```python
# From docs/tool_call_guidance.md:70
# Note: The finish_reason when tool calls end may vary across different engines
if finish_reason == "tool_calls":
```

**Sources: [docs/tool_call_guidance.md:70-71]()**

### Argument Parsing

Tool arguments are passed as JSON strings that must be parsed before function execution:

```python
# From docs/tool_call_guidance.md:75
tool_call_arguments = json.loads(tool_call.function.arguments)
```

**Sources: [docs/tool_call_guidance.md:75]()**

### Function Mapping

The `tool_map` dictionary must contain all functions referenced in the tool schema to avoid runtime errors:

```python
# From docs/tool_call_guidance.md:76
tool_function = tool_map[tool_call_name]
```

**Sources: [docs/tool_call_guidance.md:76]()**

---

# Page: Advanced Patterns

# Advanced Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tool_call_guidance.md](docs/tool_call_guidance.md)

</details>



This document covers advanced tool calling patterns for Kimi K2, including streaming mode implementations, manual parsing techniques, and complex orchestration workflows. These patterns extend beyond the basic tool calling setup covered in the Implementation Guide to handle edge cases, performance optimization, and integration with different inference engines.

For basic tool calling setup and simple implementation patterns, see [Implementation Guide](#5.1). For deployment-specific tool calling configurations, see [Inference Engines](#4.1).

## Streaming Tool Calls

Streaming mode tool calling enables real-time processing of tool call responses by aggregating chunks as they arrive. This pattern is essential for interactive applications and long-running tool operations.

### Chunk Aggregation Pattern

The streaming implementation requires careful handling of fragmented tool call data across multiple chunks:

```mermaid
graph TB
    StreamStart["client.chat.completions.create(stream=True)"] --> ChunkLoop["for chunk in completion"]
    ChunkLoop --> DeltaCheck["delta = chunk.choices[0].delta"]
    DeltaCheck --> ContentCheck["if delta.content"]
    ContentCheck --> ContentAppend["msg += delta.content"]
    
    DeltaCheck --> ToolCheck["if delta.tool_calls"]
    ToolCheck --> IndexCheck["if tool_call_chunk.index is not None"]
    IndexCheck --> ExtendList["while len(tool_calls) <= tool_call_chunk.index"]
    ExtendList --> AppendToolCall["tool_calls.append(empty_tool_call)"]
    
    AppendToolCall --> UpdateFields["Update tc['id'], tc['function']['name'], tc['function']['arguments']"]
    UpdateFields --> FinishCheck["finish_reason = chunk.choices[0].finish_reason"]
    FinishCheck --> ToolCallsExec["if finish_reason == 'tool_calls'"]
    ToolCallsExec --> ExecuteTools["Execute tools and append results"]
    ExecuteTools --> ResetMsg["msg = ''"]
    
    FinishCheck --> ChunkLoop
    ExecuteTools --> ChunkLoop
```

**Sources:** [docs/tool_call_guidance.md:89-153]()

### Implementation Details

The streaming pattern maintains state across chunks using a `tool_calls` list that grows dynamically based on the `index` field in each chunk. Key implementation aspects include:

| Component | Purpose | Code Pattern |
|-----------|---------|--------------|
| `tool_calls` list | Accumulate fragmented tool call data | `while len(tool_calls) <= tool_call_chunk.index` |
| Index-based updates | Handle concurrent tool calls | `tc = tool_calls[tool_call_chunk.index]` |
| Field concatenation | Rebuild complete tool call info | `tc["function"]["name"] += tool_call_chunk.function.name` |
| Message reset | Clear partial content after tool execution | `msg = ''` |

**Sources:** [docs/tool_call_guidance.md:107-150]()

## Manual Parsing Implementation

Manual parsing provides direct access to Kimi K2's native tool call format, essential for custom inference engines or when OpenAI-compatible parsers are unavailable.

### Delimiter-Based Extraction

Kimi K2 uses specific delimiters to structure tool calls in raw model output:

```mermaid
graph LR
    RawOutput["raw_output"] --> SectionCheck["<|tool_calls_section_begin|>"]
    SectionCheck --> SectionExtract["re.findall(pattern, tool_call_rsp, re.DOTALL)"]
    SectionExtract --> FuncPattern["func_call_pattern regex"]
    FuncPattern --> ParseLoop["for match in re.findall()"]
    ParseLoop --> ExtractId["function_id, function_args = match"]
    ExtractId --> ParseName["function_name = function_id.split('.')[1].split(':')[0]"]
    ParseName --> BuildToolCall["Build tool_call dict"]
    BuildToolCall --> AppendResult["tool_calls.append(tool_call)"]
```

**Sources:** [docs/tool_call_guidance.md:154-241]()

### Parsing Function Structure

The `extract_tool_call_info` function implements the core parsing logic:

```mermaid
graph TB
    FuncStart["extract_tool_call_info(tool_call_rsp: str)"] --> CheckSection["if '<|tool_calls_section_begin|>' not in tool_call_rsp"]
    CheckSection --> ReturnEmpty["return []"]
    CheckSection --> DefinePattern["pattern = r'<|tool_calls_section_begin|>(.*?)<|tool_calls_section_end|>'"]
    DefinePattern --> FindSections["tool_calls_sections = re.findall(pattern, tool_call_rsp, re.DOTALL)"]
    FindSections --> FuncCallPattern["func_call_pattern = r'<|tool_call_begin|>...(?P<tool_call_id>...)...(?P<function_arguments>...)...<|tool_call_end|>'"]
    FuncCallPattern --> ExtractMatches["for match in re.findall(func_call_pattern, tool_calls_sections[0], re.DOTALL)"]
    ExtractMatches --> ParseFunctionId["function_id, function_args = match"]
    ParseFunctionId --> SplitName["function_name = function_id.split('.')[1].split(':')[0]"]
    SplitName --> BuildDict["Build tool_call dict with id, type, function"]
    BuildDict --> AppendToList["tool_calls.append(tool_call)"]
```

**Sources:** [docs/tool_call_guidance.md:214-241]()

## Multi-Turn Orchestration

Complex tool calling workflows often require multiple rounds of interaction between the model and external systems. This pattern handles iterative tool execution until the model determines sufficient information has been gathered.

### Conversation Loop Pattern

The multi-turn pattern uses a `while` loop with `finish_reason` checking:

```mermaid
graph TB
    InitMessages["messages = [{'role': 'user', 'content': query}]"] --> InitFinish["finish_reason = None"]
    InitFinish --> LoopCheck["while finish_reason is None or finish_reason == 'tool_calls'"]
    LoopCheck --> CreateCompletion["client.chat.completions.create()"]
    CreateCompletion --> ExtractChoice["choice = completion.choices[0]"]
    ExtractChoice --> UpdateFinish["finish_reason = choice.finish_reason"]
    UpdateFinish --> CheckToolCalls["if finish_reason == 'tool_calls'"]
    CheckToolCalls --> AppendMessage["messages.append(choice.message)"]
    AppendMessage --> IterateToolCalls["for tool_call in choice.message.tool_calls"]
    IterateToolCalls --> ExtractName["tool_call_name = tool_call.function.name"]
    ExtractName --> ParseArgs["tool_call_arguments = json.loads(tool_call.function.arguments)"]
    ParseArgs --> GetFunction["tool_function = tool_map[tool_call_name]"]
    GetFunction --> ExecuteFunction["tool_result = tool_function(tool_call_arguments)"]
    ExecuteFunction --> AppendResult["messages.append({'role': 'tool', 'tool_call_id': tool_call.id, 'name': tool_call_name, 'content': json.dumps(tool_result)})"]
    AppendResult --> LoopCheck
    CheckToolCalls --> FinalOutput["print(choice.message.content)"]
```

**Sources:** [docs/tool_call_guidance.md:59-87]()

### Engine-Specific Considerations

Different inference engines may return varying `finish_reason` values for tool calls:

| Engine | Finish Reason | Pattern |
|--------|---------------|---------|
| vLLM | `"tool_calls"` | Standard OpenAI-compatible format |
| SGLang | `"tool_calls"` | Supports streaming aggregation |
| Manual parsing | Custom logic | Based on delimiter detection |

**Sources:** [docs/tool_call_guidance.md:70-71](), [docs/tool_call_guidance.md:136-137]()

## Error Handling and Edge Cases

Production tool calling implementations must handle various failure scenarios and edge cases.

### Common Error Patterns

```mermaid
graph TB
    ToolExecution["tool_function(tool_call_arguments)"] --> TryCatch["try/except block"]
    TryCatch --> JSONError["json.JSONDecodeError"]
    TryCatch --> KeyError["KeyError (invalid tool_map)")
    TryCatch --> TimeoutError["TimeoutError (external API)"]
    TryCatch --> NetworkError["NetworkError (connection issues)"]
    
    JSONError --> ErrorMessage["Append error message to conversation"]
    KeyError --> ErrorMessage
    TimeoutError --> ErrorMessage
    NetworkError --> ErrorMessage
    
    ErrorMessage --> ContinueLoop["Continue conversation loop"]
    TryCatch --> SuccessPath["Successful tool execution"]
    SuccessPath --> AppendResult["Append result to messages"]
```

**Sources:** [docs/tool_call_guidance.md:76-85]()

### Validation Patterns

Tool call validation should occur at multiple levels:

| Validation Level | Check | Implementation |
|------------------|-------|----------------|
| Schema validation | Required parameters present | `json.loads(tool_call.function.arguments)` |
| Function existence | Tool name in tool_map | `tool_map[tool_call_name]` |
| Parameter validation | Argument types and ranges | Custom validation functions |
| Result validation | Tool output format | JSON serialization check |

**Sources:** [docs/tool_call_guidance.md:75-77]()

## Integration with Inference Engines

Different deployment scenarios require engine-specific adaptations of tool calling patterns.

### Engine Compatibility Matrix

```mermaid
graph TB
    subgraph "OpenAI Compatible"
        vLLM["vLLM Engine"]
        SGLang["SGLang Engine"]
        API["Cloud API"]
    end
    
    subgraph "Manual Parsing Required"
        DirectHTTP["Direct HTTP /completions"]
        CustomEngine["Custom Inference Engine"]
    end
    
    subgraph "Tool Call Formats"
        OpenAIFormat["OpenAI tool_calls format"]
        NativeFormat["Kimi K2 delimiter format"]
    end
    
    vLLM --> OpenAIFormat
    SGLang --> OpenAIFormat
    API --> OpenAIFormat
    DirectHTTP --> NativeFormat
    CustomEngine --> NativeFormat
    
    OpenAIFormat --> StreamingSupport["Streaming chunk aggregation"]
    NativeFormat --> ManualParsing["extract_tool_call_info()"]
```

**Sources:** [docs/tool_call_guidance.md:89-153](), [docs/tool_call_guidance.md:154-241]()

### Direct HTTP Integration

For engines without OpenAI compatibility, the manual parsing approach uses the `/completions` endpoint:

```mermaid
graph LR
    ChatTemplate["tokenizer.apply_chat_template()"] --> HTTPPayload["{'model': model_name, 'prompt': text, 'max_tokens': 512}"]
    HTTPPayload --> PostRequest["requests.post(f'{endpoint}/completions')"]
    PostRequest --> ExtractText["raw_output = raw_out['choices'][0]['text']"]
    ExtractText --> ParseToolCalls["tool_calls = extract_tool_call_info(raw_output)"]
    ParseToolCalls --> CheckEmpty["if len(tool_calls) == 0"]
    CheckEmpty --> FinalMessage["msg = raw_output; break"]
    CheckEmpty --> ExecuteTools["Execute tools and continue loop"]
```

**Sources:** [docs/tool_call_guidance.md:170-210]()

---

# Page: Legal and Licensing

# Legal and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [figures/banner.png](figures/banner.png)

</details>



This document covers the legal terms, licensing requirements, and compliance obligations for using the Kimi K2 system. It outlines the modified MIT license terms, commercial usage requirements, and branding obligations that apply to all variants of the Kimi K2 model and associated software.

For information about deploying Kimi K2 in different environments, see [Deployment Guide](#4). For details about accessing Kimi K2 through APIs, see [API Access](#3.1).

## License Overview

The Kimi K2 system is distributed under a Modified MIT License with specific commercial usage requirements. The license grants broad permissions for use, modification, and distribution while maintaining standard MIT license protections and disclaimers.

### License Terms

The core license follows the standard MIT License structure with the following key permissions:

| Permission | Description |
|------------|-------------|
| Use | Free to use for any purpose |
| Modify | Can create derivative works |
| Distribute | Can distribute copies |
| Sublicense | Can sublicense to others |
| Commercial Use | Permitted with conditions |

### Copyright and Attribution

- **Copyright Holder**: Moonshot AI (2025)
- **License Type**: Modified MIT License
- **Attribution Requirement**: Copyright notice must be included in all copies or substantial portions

Sources: [LICENSE:1-21]()

## Commercial Usage Requirements

The primary modification to the standard MIT License involves commercial usage thresholds that trigger additional branding requirements.

### Threshold Criteria

Commercial products or services must display "Kimi K2" branding if they meet **either** of these criteria:

```mermaid
graph TD
    CommercialUse["Commercial Product/Service<br/>using Kimi K2"]
    
    MAUCheck{"Monthly Active Users<br/>>100 million?"}
    RevenueCheck{"Monthly Revenue<br/>>$20 million USD<br/>(or equivalent)?"}
    
    BrandingRequired["Must prominently display<br/>'Kimi K2' on user interface"]
    NoRequirement["No additional<br/>branding requirement"]
    
    CommercialUse --> MAUCheck
    CommercialUse --> RevenueCheck
    
    MAUCheck -->|Yes| BrandingRequired
    MAUCheck -->|No| RevenueCheck
    
    RevenueCheck -->|Yes| BrandingRequired
    RevenueCheck -->|No| NoRequirement
```

### Branding Obligations

When the commercial usage thresholds are met, the "Kimi K2" branding must be:

- **Prominently displayed** on the user interface
- **Visible to end users** of the commercial product or service
- **Associated with** the functionality powered by Kimi K2

Sources: [LICENSE:23-27]()

## License Application Scope

The license terms apply to different components of the Kimi K2 ecosystem based on how they incorporate the licensed software.

### Component Coverage

```mermaid
graph LR
    subgraph "Licensed Components"
        BaseModel["Kimi-K2-Base<br/>Model Weights"]
        InstructModel["Kimi-K2-Instruct<br/>Model Weights"]
        Documentation["Documentation<br/>README.md, guides"]
        Assets["Visual Assets<br/>banner.png, logo"]
    end
    
    subgraph "License Requirements"
        Attribution["Copyright Notice<br/>Required in all copies"]
        CommercialCheck["Commercial Usage<br/>Threshold Evaluation"]
        BrandingReq["Branding Requirement<br/>UI Display of 'Kimi K2'"]
    end
    
    subgraph "Usage Contexts"
        Research["Research Use<br/>Academic/Non-commercial"]
        SmallCommercial["Small Commercial<br/><100M MAU, <$20M revenue"]
        LargeCommercial["Large Commercial<br/>>100M MAU OR >$20M revenue"]
    end
    
    BaseModel --> Attribution
    InstructModel --> Attribution
    Documentation --> Attribution
    Assets --> Attribution
    
    Attribution --> CommercialCheck
    CommercialCheck --> Research
    CommercialCheck --> SmallCommercial
    CommercialCheck --> LargeCommercial
    
    LargeCommercial --> BrandingReq
```

### Deployment Scenarios

The license terms apply differently based on deployment method:

| Deployment Method | License Application | Branding Requirement |
|------------------|-------------------|-------------------|
| Cloud API (`platform.moonshot.ai`) | Managed by Moonshot AI | Not applicable to end users |
| Local Deployment (HuggingFace) | Full license terms apply | Required if thresholds met |
| Derivative Works | License terms inherited | Required if thresholds met |
| Research Use | Standard MIT terms | Not applicable |

Sources: [LICENSE:1-28]()

## Compliance Implementation

Organizations using Kimi K2 should implement compliance checks to ensure proper license adherence.

### Compliance Decision Flow

```mermaid
flowchart TD
    Start["Implementing Kimi K2<br/>in Commercial Product"]
    
    CheckMAU{"Current or projected<br/>Monthly Active Users<br/>>100 million?"}
    CheckRevenue{"Current or projected<br/>Monthly Revenue<br/>>$20 million USD?"}
    
    ImplementBranding["Implement 'Kimi K2'<br/>branding in UI"]
    StandardCompliance["Follow standard<br/>MIT license terms"]
    
    ReviewPeriodic["Periodic Review<br/>of usage metrics"]
    
    Start --> CheckMAU
    CheckMAU -->|Yes| ImplementBranding
    CheckMAU -->|No| CheckRevenue
    
    CheckRevenue -->|Yes| ImplementBranding
    CheckRevenue -->|No| StandardCompliance
    
    ImplementBranding --> ReviewPeriodic
    StandardCompliance --> ReviewPeriodic
    
    ReviewPeriodic --> CheckMAU
```

### Implementation Considerations

When implementing compliance measures:

1. **Threshold Monitoring**: Regularly assess MAU and revenue metrics
2. **UI Integration**: Plan for "Kimi K2" branding integration in user interfaces
3. **Legal Review**: Consult legal counsel for specific use cases
4. **Documentation**: Maintain records of compliance decisions

Sources: [LICENSE:23-27]()

## Warranty and Liability

The license includes standard MIT License disclaimers regarding warranty and liability.

### Warranty Disclaimer

The software is provided "AS IS" without warranty of any kind, including:
- **No Express Warranties**: No guarantees of functionality or performance
- **No Implied Warranties**: No warranties of merchantability or fitness for purpose
- **No Infringement Warranties**: No guarantee of non-infringement of third-party rights

### Liability Limitations

Moonshot AI and contributors are not liable for:
- Direct damages from software use
- Indirect or consequential damages
- Claims arising from software use
- Any liability whether in contract, tort, or otherwise

Sources: [LICENSE:15-21]()

## Additional Considerations

### Currency Conversion

For the $20 million USD revenue threshold:
- Convert to equivalent amounts in other currencies
- Use reasonable exchange rates for conversion
- Consider fluctuations in exchange rates for compliance decisions

### Derivative Works

When creating derivative works based on Kimi K2:
- License terms apply to derivative works
- Commercial usage thresholds apply to products using derivative works
- Attribution requirements must be maintained

### Third-Party Integration

When integrating Kimi K2 with third-party systems:
- License terms apply to the integrated system
- Branding requirements apply to the end-user interface
- Consider impact on overall product compliance

Sources: [LICENSE:1-28]()