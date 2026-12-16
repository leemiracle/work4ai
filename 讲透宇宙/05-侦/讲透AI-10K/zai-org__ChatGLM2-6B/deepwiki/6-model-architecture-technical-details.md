<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM2-6B · page 6 Model Architecture & Technical Details · fetched 2026-11-19 -->

# Model Architecture & Technical Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



This page provides a deep dive into the technical architecture of ChatGLM2-6B, covering the GLM base model design, attention mechanism innovations, and inference optimization techniques. For information about using the model or deployment options, see [Getting Started](#2) and [Deployment Options](#3). For evaluation results demonstrating these architectural improvements, see [Performance Metrics & Results](#5.2).

## Overview

ChatGLM2-6B represents the second generation of the ChatGLM model family, built on three major architectural innovations:

| Innovation | Impact | Technical Detail |
|------------|--------|------------------|
| **FlashAttention** | 2K → 32K context | Extended context window with efficient attention computation |
| **Multi-Query Attention** | +42% inference speed | Reduced KV Cache memory, faster generation |
| **Causal Mask** | KV Cache reuse | Enables continuous dialogue with memory efficiency |

**Architecture Diagram: Core Model Components**

```mermaid
graph TB
    subgraph "Input Processing"
        Input["User Input<br/>(Text)"]
        Tokenizer["AutoTokenizer<br/>from_pretrained"]
        Tokens["Input Token IDs"]
        Input --> Tokenizer
        Tokenizer --> Tokens
    end
    
    subgraph "Model Core: ChatGLM2-6B"
        BaseModel["AutoModel.from_pretrained<br/>THUDM/chatglm2-6b"]
        Embedding["Token Embeddings<br/>6B parameters"]
        Layers["Transformer Layers"]
        
        Tokens --> BaseModel
        BaseModel --> Embedding
        Embedding --> Layers
        
        subgraph "Attention Layer Stack"
            FlashAttn["FlashAttention<br/>scaled_dot_product_attention"]
            MQA["Multi-Query Attention<br/>Shared K/V across heads"]
            CausalMask["Causal Mask<br/>KV Cache reuse"]
            
            Layers --> FlashAttn
            FlashAttn --> MQA
            MQA --> CausalMask
        end
    end
    
    subgraph "Output Generation"
        KVCache["KV Cache<br/>past_key_values"]
        Generation["model.chat()<br/>model.stream_chat()"]
        Response["Generated Response"]
        
        CausalMask --> KVCache
        KVCache --> Generation
        Generation --> Response
    end
    
    subgraph "Optimization Layer"
        PyTorch2["PyTorch 2.0+<br/>Optimized kernels"]
        Quantization["Quantization<br/>INT8/INT4"]
        
        BaseModel -.->|"optimized by"| PyTorch2
        BaseModel -.->|"compressed by"| Quantization
    end
```

**Sources:** [README.md:38-42](), [README.md:124-141](), [README.md:193-196]()

---

## 6.1: GLM Base Model & Pre-training

ChatGLM2-6B is built on the General Language Model (GLM) architecture, which uses a hybrid objective function combining autoregressive blank infilling and autoregressive generation.

### Pre-training Methodology

The model undergoes a multi-stage training process:

**Pre-training Pipeline**

```mermaid
graph LR
    subgraph "Stage 1: Pre-training"
        Corpus["1.4T Bilingual Tokens<br/>Chinese + English"]
        GLMObjective["GLM Hybrid Objective<br/>Blank infilling + AR"]
        BaseWeights["Base Model Weights<br/>6B parameters"]
        
        Corpus --> GLMObjective
        GLMObjective --> BaseWeights
    end
    
    subgraph "Stage 2: Alignment"
        BaseWeights --> Alignment["Human Preference<br/>Alignment Training"]
        Alignment --> ChatWeights["ChatGLM2-6B<br/>Aligned Weights"]
    end
    
    subgraph "Stage 3: Dialogue Training"
        ChatWeights --> DialogueTraining["Dialogue Training<br/>8K context length"]
        DialogueTraining --> FinalModel["ChatGLM2-6B<br/>Final Model"]
    end
    
    subgraph "Model Variants"
        FinalModel --> Base["chatglm2-6b-base<br/>Few-shot answer-only"]
        FinalModel --> Chat["chatglm2-6b<br/>Zero-shot CoT"]
        FinalModel --> Extended["chatglm2-6b-32k<br/>Extended context"]
    end
```

**Sources:** [README.md:38](), [README.md:39]()

### GLM Hybrid Objective Function

The GLM objective combines two training paradigms:

1. **Autoregressive Blank Infilling**: Random spans in the input are masked and predicted autoregressively
2. **Autoregressive Generation**: Standard left-to-right language modeling

This hybrid approach enables both understanding (through bidirectional context) and generation (through autoregressive prediction).

| Training Aspect | Configuration |
|----------------|---------------|
| **Corpus Size** | 1.4 trillion tokens |
| **Languages** | Chinese and English (bilingual) |
| **Model Size** | 6 billion parameters |
| **Alignment** | Human preference training |
| **Dialogue Context** | 8K tokens during alignment |

**Sources:** [README.md:38]()

### Model Loading in Code

The pre-trained model is loaded via the HuggingFace `transformers` library:

```python
from transformers import AutoTokenizer, AutoModel

# Load tokenizer
tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True)

# Load model (base or chat variant)
model = AutoModel.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True, device='cuda')
model = model.eval()
```

The `trust_remote_code=True` parameter is required because ChatGLM2-6B includes custom model implementation code hosted on HuggingFace Hub.

**Sources:** [README.md:193-196](), [README.md:214-230]()

---

## 6.2: Attention Mechanisms & Optimizations

ChatGLM2-6B introduces three critical attention mechanism optimizations that differentiate it from its predecessor.

### FlashAttention: Extended Context Window

FlashAttention is an efficient attention algorithm that extends the base model's context length from 2K to 32K tokens.

**FlashAttention Implementation**

```mermaid
graph TB
    subgraph "Traditional Attention (ChatGLM-6B)"
        TradInput["Input Sequence<br/>Max: 2K tokens"]
        TradQKV["Q, K, V Matrices<br/>O(n²) memory"]
        TradAttn["Standard Attention<br/>Materialized QK^T"]
        TradOutput["Output<br/>Limited to 2K context"]
        
        TradInput --> TradQKV
        TradQKV --> TradAttn
        TradAttn --> TradOutput
    end
    
    subgraph "FlashAttention (ChatGLM2-6B)"
        FlashInput["Input Sequence<br/>Max: 32K tokens"]
        FlashQKV["Q, K, V Matrices<br/>Tiled computation"]
        FlashAttn["FlashAttention<br/>Fused kernel, no QK^T materialization"]
        FlashOutput["Output<br/>32K context supported"]
        
        FlashInput --> FlashQKV
        FlashQKV --> FlashAttn
        FlashAttn --> FlashOutput
    end
    
    PyTorch2["PyTorch 2.0+<br/>torch.nn.functional.scaled_dot_product_attention"]
    
    FlashAttn -.->|"implemented via"| PyTorch2
```

**Key Benefits:**
- **Context Extension**: 2K → 32K tokens (16× increase)
- **Memory Efficiency**: Avoids materializing the full attention matrix
- **Training Context**: 8K tokens used during dialogue alignment phase
- **Extended Variant**: ChatGLM2-6B-32K model for full 32K context utilization

**Sources:** [README.md:39](), [README.md:141]()

### Multi-Query Attention (MQA): Inference Speedup

Multi-Query Attention reduces the number of key-value (K/V) heads while maintaining multiple query (Q) heads.

**Multi-Query Attention Architecture**

```mermaid
graph LR
    subgraph "Standard Multi-Head Attention"
        StdInput["Input<br/>Hidden State"]
        StdQ["Query Heads<br/>h heads"]
        StdK["Key Heads<br/>h heads"]
        StdV["Value Heads<br/>h heads"]
        StdKVCache["KV Cache<br/>h × seq_len × d_kv"]
        
        StdInput --> StdQ
        StdInput --> StdK
        StdInput --> StdV
        StdK --> StdKVCache
        StdV --> StdKVCache
    end
    
    subgraph "Multi-Query Attention"
        MQAInput["Input<br/>Hidden State"]
        MQAQ["Query Heads<br/>h heads"]
        MQAK["Key Head<br/>1 shared head"]
        MQAV["Value Head<br/>1 shared head"]
        MQAKVCache["KV Cache<br/>1 × seq_len × d_kv"]
        
        MQAInput --> MQAQ
        MQAInput --> MQAK
        MQAInput --> MQAV
        MQAK --> MQAKVCache
        MQAV --> MQAKVCache
    end
    
    SpeedImprovement["Speed: +42%<br/>31.49 → 44.62 tok/s"]
    MemoryImprovement["VRAM: Reduced KV Cache<br/>1K → 8K dialogue @ 6GB"]
    
    MQAKVCache -.-> SpeedImprovement
    MQAKVCache -.-> MemoryImprovement
```

**Performance Impact:**

| Metric | ChatGLM-6B | ChatGLM2-6B | Improvement |
|--------|------------|-------------|-------------|
| Inference Speed | 31.49 tok/s | 44.62 tok/s | +42% |
| Max Dialogue Length (6GB, INT4) | 1,119 tokens | 8,192+ tokens | +7× |
| KV Cache Size | h × seq_len × d_kv | 1 × seq_len × d_kv | ÷h reduction |

**Sources:** [README.md:40](), [README.md:124-129](), [README.md:133]()

### Causal Mask: KV Cache Reuse

ChatGLM2-6B uses a causal mask during dialogue training, enabling KV Cache reuse across conversation turns.

**KV Cache Reuse Mechanism**

```mermaid
graph TB
    subgraph "Turn 1: Initial Query"
        Turn1Input["User: 你好"]
        Turn1KV["KV Cache: Turn 1<br/>Stored in past_key_values"]
        Turn1Response["Response: 你好👋!我是..."]
        
        Turn1Input --> Turn1KV
        Turn1KV --> Turn1Response
    end
    
    subgraph "Turn 2: Follow-up Query"
        Turn2Input["User: 晚上睡不着应该怎么办"]
        Turn2Reuse["Reuse KV Cache<br/>from Turn 1<br/>(Causal Mask)"]
        Turn2NewKV["New KV Cache: Turn 2<br/>Appended to existing"]
        Turn2Response["Response: 晚上睡不着可能会..."]
        
        Turn1KV --> Turn2Reuse
        Turn2Input --> Turn2Reuse
        Turn2Reuse --> Turn2NewKV
        Turn2NewKV --> Turn2Response
    end
    
    subgraph "Turn N: Continuous Dialogue"
        TurnNInput["User: Follow-up N"]
        TurnNReuse["Reuse All Previous<br/>KV Cache"]
        TurnNResponse["Response N"]
        
        Turn2NewKV --> TurnNReuse
        TurnNInput --> TurnNReuse
        TurnNReuse --> TurnNResponse
    end
    
    MemoryBenefit["Memory Benefit<br/>No recomputation<br/>of previous turns"]
    
    TurnNReuse -.-> MemoryBenefit
```

**Code Interface:**

The KV Cache is exposed through the `history` parameter in the chat methods:

```python
# First turn - no history
response, history = model.chat(tokenizer, "你好", history=[])

# Subsequent turns - KV Cache reused via history parameter
response, history = model.chat(tokenizer, "晚上睡不着应该怎么办", history=history)
```

The `history` parameter maintains the conversation context, and the causal mask ensures that KV Cache from previous turns can be reused without recomputation.

**Sources:** [README.md:133](), [README.md:197-211]()

### PyTorch 2.0 Integration

ChatGLM2-6B leverages PyTorch 2.0's optimized attention implementation:

**Optimization Stack**

```mermaid
graph TB
    ModelCode["ChatGLM2-6B<br/>Model Implementation"]
    
    PyTorch2["PyTorch 2.0+<br/>torch.nn.functional.scaled_dot_product_attention"]
    
    subgraph "Kernel Backends (Auto-Selected)"
        FlashAttnKernel["FlashAttention Kernel<br/>(CUDA)"]
        MemEffKernel["Memory-Efficient Kernel<br/>(xFormers)"]
        MathKernel["Math Kernel<br/>(Fallback)"]
    end
    
    Performance["Performance Benefits<br/>Fused operations<br/>Reduced memory"]
    
    ModelCode --> PyTorch2
    PyTorch2 --> FlashAttnKernel
    PyTorch2 --> MemEffKernel
    PyTorch2 --> MathKernel
    FlashAttnKernel --> Performance
    MemEffKernel --> Performance
    MathKernel --> Performance
```

**Version Requirements:**
- **Recommended**: PyTorch 2.0 or higher
- **Fallback**: Older PyTorch versions will use naive attention implementation with higher memory usage

**Sources:** [README.md:141](), [README.md:186]()

---

## 6.3: Inference Efficiency

ChatGLM2-6B's inference efficiency stems from optimized KV Cache management, quantization support, and hardware-aware execution.

### KV Cache Management

The model's inference pipeline uses the `past_key_values` mechanism for efficient generation:

**Inference Pipeline with KV Cache**

```mermaid
graph TB
    subgraph "Initial Encoding Phase"
        InitInput["Input Tokens<br/>Batch encoded"]
        InitAttn["Full Attention Pass<br/>Generate initial KV Cache"]
        InitKV["past_key_values<br/>Initialized"]
        InitOutput["First Token Generated"]
        
        InitInput --> InitAttn
        InitAttn --> InitKV
        InitKV --> InitOutput
    end
    
    subgraph "Autoregressive Generation Loop"
        LoopInput["New Token<br/>(Previous output)"]
        LoopAttn["Attention with Cached KV<br/>Only compute new K/V"]
        LoopKV["past_key_values<br/>Incrementally updated"]
        LoopOutput["Next Token Generated"]
        
        LoopInput --> LoopAttn
        InitKV --> LoopAttn
        LoopAttn --> LoopKV
        LoopKV --> LoopOutput
        LoopOutput -.->|"repeat"| LoopInput
    end
    
    FinalOutput["Complete Response<br/>Generated"]
    
    LoopOutput --> FinalOutput
```

**Memory Usage by Quantization Level:**

| Quantization | Encoding 2048 Tokens | Decoding 8192 Tokens |
|--------------|----------------------|----------------------|
| FP16 / BF16 | 13.1 GB | 12.8 GB |
| INT8 | 8.2 GB | 8.1 GB |
| INT4 | 5.5 GB | 5.1 GB |

**Key Observations:**
- Encoding and decoding have similar memory requirements due to KV Cache
- Multi-Query Attention significantly reduces KV Cache size (shared K/V across heads)
- INT4 quantization enables 8K+ generation on consumer GPUs (6GB VRAM)

**Sources:** [README.md:135-140]()

### Quantization Methods

ChatGLM2-6B supports runtime quantization to reduce memory footprint:

**Quantization Code Paths**

```mermaid
graph LR
    subgraph "Loading Full Precision"
        FP16Load["AutoModel.from_pretrained<br/>THUDM/chatglm2-6b"]
        FP16Model["FP16/BF16 Model<br/>13.1 GB VRAM"]
        
        FP16Load --> FP16Model
    end
    
    subgraph "Loading Pre-Quantized"
        INT4Load["AutoModel.from_pretrained<br/>THUDM/chatglm2-6b-int4"]
        INT4Model["INT4 Model<br/>5.5 GB VRAM"]
        
        INT4Load --> INT4Model
    end
    
    subgraph "Runtime Quantization"
        RuntimeLoad["AutoModel.from_pretrained<br/>+ .quantize(bits)"]
        RuntimeQuant["model.quantize(8)<br/>or<br/>model.quantize(4)"]
        QuantModel["Quantized Model<br/>8.2 GB or 5.5 GB"]
        
        RuntimeLoad --> RuntimeQuant
        RuntimeQuant --> QuantModel
    end
    
    subgraph "Device Placement"
        FP16Model --> GPU["cuda()"]
        INT4Model --> GPU
        INT4Model --> CPU["float() - CPU inference"]
        QuantModel --> GPU
    end
```

**Performance Impact:**

| Quantization | MMLU Accuracy | C-Eval Accuracy | Quality Loss |
|--------------|---------------|-----------------|--------------|
| BF16 (baseline) | 45.47% | 53.57% | - |
| INT4 | 43.13% | 50.30% | ~2-3% |

The quality loss is considered acceptable for most deployment scenarios, especially given the dramatic memory savings.

**Sources:** [README.md:143-148](), [README.md:307-314](), [README.md:321-324]()

### Inference Speed Optimization

**Speed Comparison Architecture**

```mermaid
graph TB
    subgraph "ChatGLM-6B (Generation 1)"
        Gen1Attn["Standard Multi-Head Attention<br/>Full K/V heads"]
        Gen1KV["Large KV Cache<br/>h × seq_len × d"]
        Gen1Speed["31.49 tokens/s<br/>2000 char generation"]
        
        Gen1Attn --> Gen1KV
        Gen1KV --> Gen1Speed
    end
    
    subgraph "ChatGLM2-6B (Generation 2)"
        Gen2MQA["Multi-Query Attention<br/>Shared K/V"]
        Gen2Flash["FlashAttention<br/>Fused kernels"]
        Gen2PyTorch["PyTorch 2.0<br/>scaled_dot_product_attention"]
        Gen2KV["Reduced KV Cache<br/>1 × seq_len × d"]
        Gen2Speed["44.62 tokens/s<br/>2000 char generation"]
        
        Gen2MQA --> Gen2KV
        Gen2Flash --> Gen2PyTorch
        Gen2PyTorch --> Gen2KV
        Gen2KV --> Gen2Speed
    end
    
    Improvement["+42% Speed Improvement<br/>+13 tokens/s"]
    
    Gen2Speed -.-> Improvement
```

**Test Configuration:**
- Batch size: 1
- Max length: 2048
- Precision: BF16
- Hardware: A100-SXM4-80G
- Software: PyTorch 2.0.1

**Sources:** [README.md:124-131]()

### Hardware-Specific Optimizations

**Execution Path Selection**

```mermaid
graph TB
    ModelLoad["Model Loading Request"]
    
    subgraph "Hardware Detection"
        DeviceCheck{"Device<br/>Available?"}
        
        ModelLoad --> DeviceCheck
    end
    
    subgraph "GPU Execution"
        CUDAPath["CUDA Backend<br/>device='cuda'"]
        MPSPath["MPS Backend<br/>device='mps'<br/>(Mac)"]
        MultiGPU["Multi-GPU<br/>load_model_on_gpus()<br/>accelerate library"]
        
        DeviceCheck -->|"NVIDIA GPU"| CUDAPath
        DeviceCheck -->|"Apple Silicon"| MPSPath
        DeviceCheck -->|"Multiple GPUs"| MultiGPU
    end
    
    subgraph "CPU Execution"
        CPUFloat["CPU Float<br/>float()<br/>32GB RAM"]
        CPUINT4["CPU INT4<br/>quantize(4).float()<br/>gcc + openmp"]
        
        DeviceCheck -->|"No GPU"| CPUFloat
        DeviceCheck -->|"No GPU + Limited RAM"| CPUINT4
    end
    
    subgraph "Quantization Options"
        CUDAPath --> CUDAFP16["FP16: 13GB VRAM"]
        CUDAPath --> CUDAINT8["INT8: 8GB VRAM"]
        CUDAPath --> CUDAINT4["INT4: 6GB VRAM"]
    end
```

**Sources:** [README.md:307-338](), [README.md:342-348]()

### Custom Kernels and Accelerators

Beyond the built-in optimizations, the community has developed specialized accelerators:

| Accelerator | Implementation | Performance |
|-------------|----------------|-------------|
| **fastllm** | C++ kernels, multi-platform | 10,000+ tok/s (batch), 4-5 tok/s (mobile) |
| **chatglm.cpp** | llama.cpp-style quantization | Real-time on Mac CPU |
| **ChatGLM2-TPU** | TPU-optimized kernels | ~5 tok/s on BM1684X |

These accelerators typically require INT4 quantization and implement platform-specific optimizations.

**Sources:** [README.md:58-60]()

---

## Summary: Architectural Trade-offs

ChatGLM2-6B's architecture balances multiple competing objectives:

| Objective | Solution | Trade-off |
|-----------|----------|-----------|
| **Long Context** | FlashAttention (32K) | Training complexity, memory during encoding |
| **Fast Inference** | Multi-Query Attention | Slight quality reduction vs. multi-head |
| **Memory Efficiency** | INT4 quantization | 2-3% accuracy loss on benchmarks |
| **Dialogue Continuity** | Causal Mask + KV reuse | Architectural constraint (no parallel dialogue) |
| **Hardware Accessibility** | Quantization + PyTorch 2.0 | CPU inference ~10× slower than GPU |

These design choices enable ChatGLM2-6B to run efficiently on consumer hardware while maintaining competitive performance on academic benchmarks. For deployment guidance based on available hardware, see [Hardware Deployment Configurations](#3.4).

**Sources:** [README.md:38-42](), [README.md:78-95](), [README.md:124-148]()

---

