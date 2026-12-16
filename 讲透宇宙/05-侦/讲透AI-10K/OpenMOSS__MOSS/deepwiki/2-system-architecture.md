<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/configuration_moss.py](models/configuration_moss.py)
- [models/modeling_moss.py](models/modeling_moss.py)
- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive overview of the MOSS language model system architecture, detailing its core components, their interactions, and implementation details. It covers the model's structural design, inference pipeline, and deployment architecture. For information about model variants and capabilities, see [Overview](#1) and [Model Variants](#1.1). For details on how to use MOSS in various environments, see [Usage and Interfaces](#3).

## Core Components Overview

The MOSS system is built around several key components that work together to enable efficient language model training and inference. The architecture follows a standard transformer-based design, optimized for causal language modeling.

```mermaid
graph TD
    subgraph "Core Model Architecture"
        MossConfig["MossConfig"]
        MossModel["MossModel"]
        MossForCausalLM["MossForCausalLM"]
        MossBlock["MossBlock"]
        MossAttention["MossAttention"]
        MossMLP["MossMLP"]
    end
    
    subgraph "Tokenization"
        MossTokenizer["MossTokenizer"]
    end
    
    subgraph "Inference"
        TextGen["Text Generation"]
        SearchAlgo["Streaming Top-k Search"]
    end
    
    subgraph "Interfaces"
        CLI["Command Line Interface"]
        WebDemo["Web Interface"]
        API["REST API"]
        JittorInterface["Jittor Interface"]
    end
    
    MossConfig --> MossModel
    MossModel --> MossForCausalLM
    MossModel --> MossBlock
    MossBlock --> MossAttention
    MossBlock --> MossMLP
    
    MossForCausalLM --> TextGen
    TextGen --> SearchAlgo
    TextGen --> MossTokenizer
    
    TextGen --> CLI
    TextGen --> WebDemo
    TextGen --> API
    TextGen --> JittorInterface
```

Sources: [models/modeling_moss.py](), [models/configuration_moss.py](), [README.md:115-147]()

## Model Architecture

The MOSS model follows the transformer architecture, implementing a causal language model with several enhancements for performance and efficiency.

### Configuration System

The model configuration is defined by the `MossConfig` class, which inherits from Hugging Face's `PretrainedConfig` base class. This configuration stores essential model parameters and serves as the blueprint for model initialization.

Key configuration parameters include:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| vocab_size | Size of the token vocabulary | 107,008 |
| n_positions | Maximum sequence length | 2,048 |
| n_embd | Embedding dimension | 4,096 |
| n_layer | Number of transformer layers | 28 |
| n_head | Number of attention heads | 16 |
| rotary_dim | Dimension for rotary position embeddings | 64 |
| activation_function | Activation function type | "gelu_new" |

Sources: [models/configuration_moss.py:10-123]()

### Model Hierarchy

MOSS implements a hierarchy of model classes, each with specific responsibilities:

```mermaid
classDiagram
    PreTrainedModel <|-- MossPreTrainedModel
    MossPreTrainedModel <|-- MossModel
    MossPreTrainedModel <|-- MossForCausalLM
    
    class MossPreTrainedModel {
        +config_class: MossConfig
        +base_model_prefix: String
        +_init_weights()
    }
    
    class MossModel {
        +wte: Embedding
        +h: ModuleList[MossBlock]
        +ln_f: LayerNorm
        +forward()
    }
    
    class MossForCausalLM {
        +transformer: MossModel
        +lm_head: Linear
        +forward()
        +prepare_inputs_for_generation()
        +quantize()
    }
```

Sources: [models/modeling_moss.py:293-327](), [models/modeling_moss.py:393-577](), [models/modeling_moss.py:586-738]()

### Transformer Block Architecture

The core computational building block of MOSS is the `MossBlock` class, which implements a standard transformer block with attention and feed-forward components:

```mermaid
classDiagram
    class MossBlock {
        +ln_1: LayerNorm
        +attn: MossAttention
        +mlp: MossMLP
        +forward()
    }
    
    class MossAttention {
        +embed_dim: Int
        +num_attention_heads: Int
        +head_dim: Int
        +rotary_dim: Int
        +qkv_proj: Linear
        +out_proj: Linear
        +forward()
        +_attn()
    }
    
    class MossMLP {
        +fc_in: Linear
        +fc_out: Linear
        +act: Activation
        +dropout: Dropout
        +forward()
    }
    
    MossBlock --> MossAttention
    MossBlock --> MossMLP
```

The `MossBlock` implements:
1. Layer normalization (`ln_1`)
2. Self-attention mechanism (`MossAttention`)
3. Feed-forward neural network (`MossMLP`)
4. Residual connections

Sources: [models/modeling_moss.py:250-290](), [models/modeling_moss.py:61-226](), [models/modeling_moss.py:230-246]()

### Attention Mechanism

MOSS uses a custom attention implementation that incorporates rotary position embeddings (RoPE) for better handling of positional information:

```mermaid
flowchart TD
    A["Input Hidden States"] --> B["Layer Normalization"]
    B --> C["QKV Projection"]
    C --> D["Split to Q, K, V"]
    D --> E["Apply Rotary Position Embeddings"]
    E --> F["Compute Attention"]
    F --> G["Output Projection"]
    G --> H["Add Residual Connection"]
    H --> I["MLP Layer"]
    I --> J["Final Layer Output"]
```

Sources: [models/modeling_moss.py:61-226]()

Key features of the attention mechanism:
- Multi-headed attention with configurable number of heads
- Rotary position embeddings (RoPE) applied to key and query vectors
- Causal attention masking to prevent attending to future tokens
- Support for past key-value caching for efficient autoregressive generation

## Inference Pipeline

The MOSS system's inference pipeline handles the generation of text from input prompts. The pipeline consists of several stages:

```mermaid
flowchart LR
    A["User Input"] --> B["Tokenization"]
    B --> C["Add Meta Instructions"]
    C --> D["Model Forward Pass"]
    
    subgraph "Token Generation Loop"
        D --> E["Apply Temperature"]
        E --> F["Top-k/Top-p Filtering"]
        F --> G["Sample Next Token"]
        G --> H{"Stop Condition?"}
        H -->|"No"| D
        H -->|"Yes"| I["End Generation"]
    end
    
    I --> J["Decode Tokens"]
    J --> K["Post-processing"]
    K --> L["Final Response"]
```

Sources: [README.md:157-184](), [README.md:299-337]()

The inference process supports several parameters to control generation:

| Parameter | Description |
|-----------|-------------|
| temperature | Controls randomness of sampling (higher = more random) |
| top_p | Nucleus sampling parameter (cumulative probability threshold) |
| top_k | Limits sampling to top k most likely tokens |
| repetition_penalty | Penalizes repeated tokens |
| max_new_tokens | Maximum number of tokens to generate |

## Quantization Support

MOSS supports model quantization to reduce memory requirements and improve inference speed on resource-constrained hardware. The quantization is implemented in the `MossForCausalLM.quantize()` method:

```mermaid
flowchart TD
    A["Full Precision Model (FP16)"] --> B["Quantization Method"]
    B --> C["Int4 Quantization"]
    B --> D["Int8 Quantization"]
    
    C --> E["~7.8GB Model Loading"]
    C --> F["~12GB for Inference"]
    
    D --> G["~16GB Model Loading"]
    D --> H["~24GB for Inference"]
```

Sources: [models/modeling_moss.py:735-737](), [README.md:115-124](), [README.md:228-261]()

Quantization is implemented using the GPTQ algorithm, which enables:
- 4-bit quantization: Reduces model size by ~8x, allowing inference on a single consumer GPU
- 8-bit quantization: Reduces model size by ~4x, offering a balance between performance and quality

The `quantize` method in `MossForCausalLM` delegates to the GPTQ implementation for the actual quantization process.

## User Interface Options

MOSS provides multiple user interface options for interacting with the model:

```mermaid
graph LR
    subgraph "Interface Options"
        CLI["Command Line Interface\nmoss_cli_demo.py"]
        WebDemoST["Web Demo\nmoss_web_demo_streamlit.py"]
        WebDemoGR["Web Demo\nmoss_web_demo_gradio.py"]
        RestAPI["REST API\nmoss_api_demo.py"]
        JitCLI["Jittor CLI\nmoss_cli_demo_jittor.py"]
    end
    
    subgraph "Core Interface Layers"
        ModelLoading["Model Loading Layer"]
        TokenizationLayer["Tokenization Layer"]
        GenerationLayer["Generation Layer"]
    end
    
    CLI --> ModelLoading
    WebDemoST --> ModelLoading
    WebDemoGR --> ModelLoading
    RestAPI --> ModelLoading
    JitCLI --> ModelLoading
    
    ModelLoading --> TokenizationLayer
    TokenizationLayer --> GenerationLayer
```

Sources: [README.md:358-446]()

Each interface option offers different advantages:

1. **Command Line Interface** (`moss_cli_demo.py`): Simple text-based interaction with the model
2. **Web Interfaces**:
   - Streamlit-based demo (`moss_web_demo_streamlit.py`): Interactive web UI with conversation history
   - Gradio-based demo (`moss_web_demo_gradio.py`): Alternative web UI with different features
3. **REST API** (`moss_api_demo.py`): HTTP endpoint for programmatic access
4. **Jittor Interface** (`moss_cli_demo_jittor.py`): Specialized interface using the Jittor deep learning framework for memory optimization

## Plugin Architecture

For models with plugin capabilities (`moss-moon-003-sft-plugin` variants), MOSS implements a structured plugin system:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "User Interface"
    participant Model as "MOSS Model"
    participant Plugins as "Plugin System"
    
    User->>Interface: Input query
    Interface->>Model: Process query
    
    alt Requires plugin
        Model->>Model: Generate Inner Thoughts <eot>
        Model->>Model: Generate Commands <eoc>
        Model->>Plugins: Execute plugin command
        Plugins->>Model: Return results <eor>
        Model->>Interface: Generate final response <eom>
    else No plugin needed
        Model->>Interface: Generate direct response <eom>
    end
    
    Interface->>User: Display response
```

Sources: [README.md:276-355]()

Plugin interaction follows a specific format:
```
<|Human|>: [user input]<eoh>
<|Inner Thoughts|>: [model reasoning]<eot>
<|Commands|>: [plugin command]<eoc>
<|Results|>: [plugin results]<eor>
<|MOSS|>: [final response]<eom>
```

MOSS currently supports four types of plugins:
1. Web search: `Search(query)`
2. Calculator: `Calculate(expression)`
3. Equation solver: `Solve(equation)`
4. Text-to-image: `Text2Image(description)`

## Deployment Architecture

MOSS can be deployed in several configurations depending on hardware availability and performance requirements:

```mermaid
graph TD
    subgraph "Deployment Options"
        FP16["Full Precision (FP16)"]
        Int8["Int8 Quantized"]
        Int4["Int4 Quantized"]
    end
    
    subgraph "Hardware Configurations"
        SingleA100["Single A100/A800 GPU"]
        TwoGPUs["Two 3090 GPUs"]
        SingleGPU["Single 3090 GPU"]
    end
    
    FP16 --> SingleA100
    FP16 --> TwoGPUs
    Int8 --> SingleGPU
    Int4 --> SingleGPU
    
    subgraph "Memory Requirements"
        FullMem["~30GB+ VRAM"]
        Int8Mem["~24GB VRAM"]
        Int4Mem["~12GB VRAM"]
    end
    
    SingleA100 --> FullMem
    TwoGPUs --> FullMem
    Int8 --> Int8Mem
    Int4 --> Int4Mem
```

Sources: [README.md:114-124](), [README.md:184-226]()

The deployment architecture provides flexibility based on available hardware:
1. Full precision model:
   - Single A100/A800 GPU with ~30GB+ VRAM
   - Two consumer GPUs (e.g., 3090) with model parallelism
2. Quantized models:
   - 8-bit quantization: ~24GB VRAM needed
   - 4-bit quantization: ~12GB VRAM needed

Engineering solutions to support deployment include:
- MOSS Vortex: Deployment and inference optimization
- WebSearchTool: Search plugin integration
- Model parallelism with Accelerate library

By considering these deployment options, users can choose the appropriate configuration based on their hardware constraints and performance requirements.

---

