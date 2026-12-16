<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive overview of MOSS, an open-source plugin-augmented conversational language model. MOSS is designed to support both Chinese and English languages, handle multi-turn conversations, and integrate with various plugins to extend its capabilities. This page explains the high-level architecture, key components, and functionality of the MOSS system.

For specific details about model variants, see [Model Variants](#1.1). For information about deployment, see [Deployment Guide](#4).

Sources: [README.md:61-66](), [README_en.md:61-66]()

## What is MOSS?

MOSS (Moon-Oriented Stratum System) is a conversational large language model with 16 billion parameters. The model was developed with several key characteristics:

- Bilingual support for Chinese and English
- Multi-turn conversation capabilities
- Integration with external plugins (search engine, calculator, equation solver, text-to-image generation)
- Deployment flexibility from high-end servers to consumer hardware through quantization

The base model was pretrained on approximately 700 billion tokens of high-quality Chinese and English text and code, consuming roughly 6.67×10²² floating-point operations during training.

Sources: [README.md:32-45](), [README.md:61-66](), [README_en.md:32-45](), [README_en.md:61-66]()

## System Architecture

### Overall Architecture

The following diagram illustrates the high-level architecture of the MOSS system:

```mermaid
graph TD
    subgraph "Core Components"
        MossModelArch["MOSS Model Architecture"] --> MossConfig["MossConfig"]
        MossModelArch --> MossTokenizer["MossTokenizer"]
        MossModelArch --> MossForCausalLM["MossForCausalLM"]
        MossForCausalLM --> QuantizationSystem["Quantization System"]
    end
    
    subgraph "Inference Systems"
        InferencePipeline["Inference Pipeline"] --> MossModelArch
        InferencePipeline --> StreamingTopK["Streaming Top-k Search"]
    end
    
    subgraph "User Interfaces"
        CLI["Command Line Interface\n(moss_cli_demo.py)"] --> InferencePipeline
        WebDemo["Web Demos\n(moss_web_demo_streamlit.py,\nmoss_web_demo_gradio.py)"] --> InferencePipeline
        API["REST API\n(moss_api_demo.py)"] --> InferencePipeline
        JittorCLI["Jittor CLI\n(moss_cli_demo_jittor.py)"] --> InferencePipeline
    end
    
    subgraph "Model Variants"
        BaseModel["moss-moon-003-base"]
        SFTModel["moss-moon-003-sft"]
        PluginModel["moss-moon-003-sft-plugin"]
        QuantModels["Quantized Models\n(int4/int8 variants)"]
    end
    
    MossModelArch --- BaseModel
    MossModelArch --- SFTModel
    MossModelArch --- PluginModel
    QuantizationSystem --- QuantModels
```

Sources: [README.md:34-42](), [README.md:114-124](), [README_en.md:34-42](), [README_en.md:113-119]()

### Model Components

The following diagram shows the hierarchical structure of the MOSS model components:

```mermaid
classDiagram
    PreTrainedConfig <|-- MossConfig
    PreTrainedTokenizer <|-- MossTokenizer
    PreTrainedModel <|-- MossPreTrainedModel
    MossPreTrainedModel <|-- MossModel
    MossPreTrainedModel <|-- MossForCausalLM
    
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
        +generate()
        +quantize()
    }
    
    class MossBlock {
        +ln_1: LayerNorm
        +attn: MossAttention
        +ln_2: LayerNorm
        +mlp: MossMLP
        +forward()
    }
    
    class MossAttention {
        +rotary_dim: int
        +qkv_proj: Linear
        +out_proj: Linear
        +forward()
    }
    
    MossModel *-- MossBlock
    MossBlock *-- MossAttention
    MossBlock *-- MossMLP
```

Sources: [README.md:32-42]()

## Model Variants

MOSS is available in several variants to accommodate different use cases and hardware constraints:

| Model | Description | Recommended VRAM |
|-------|-------------|------------------|
| moss-moon-003-base | Base model pretrained on Chinese/English corpus | 31GB |
| moss-moon-003-sft | Base model fine-tuned on ~1.1M multi-turn dialogues | 31GB |
| moss-moon-003-sft-plugin | SFT model with plugin capabilities | 31GB |
| moss-moon-003-sft-int8 | 8-bit quantized SFT model | 24GB |
| moss-moon-003-sft-int4 | 4-bit quantized SFT model | 12GB |
| moss-moon-003-sft-plugin-int8 | 8-bit quantized plugin model | 24GB |
| moss-moon-003-sft-plugin-int4 | 4-bit quantized plugin model | 12GB |

The quantized models make MOSS accessible on consumer-grade hardware like NVIDIA RTX 3090 GPUs, while the full-precision models deliver maximum performance on high-end GPUs like A100/A800.

Sources: [README.md:34-45](), [README.md:114-124](), [README_en.md:34-45](), [README_en.md:113-119]()

## Inference Pipeline

The inference process in MOSS involves several stages, from preprocessing user input to generating the final response:

```mermaid
flowchart TD
    UserInput["User Input"] --> PreprocessInput["Preprocess Input"]
    PreprocessInput --> AddMetaInstruction["Add Meta Instruction/Prefix"]
    AddMetaInstruction --> TokenizeInput["Tokenize Input"]
    TokenizeInput --> StreamingTopKSearch["streaming_topk_search"]
    
    subgraph "Token Generation Loop"
        StreamingTopKSearch --> ModelForwardPass["Model Forward Pass"]
        ModelForwardPass --> ApplyTemperature["Apply Temperature"]
        ApplyTemperature --> ApplyFiltering["Apply Top-k/Top-p Filtering"]
        ApplyFiltering --> SampleToken["Sample Token"]
        SampleToken --> CheckStopToken{"Stop Token?"}
        CheckStopToken -->|"No"| StreamingTopKSearch
        CheckStopToken -->|"Yes"| EndGeneration["End Generation"]
    end
    
    EndGeneration --> DecodeOutput["Decode Output"]
    DecodeOutput --> PostprocessOutput["Postprocess Output"]
    PostprocessOutput --> FinalResponse["Final Response"]
```

For plugin-enhanced models, the inference process includes additional steps for plugin execution:

```mermaid
sequenceDiagram
    participant User
    participant MOSS
    participant Plugins
    
    User->>MOSS: Send query
    Note over MOSS: Process query
    
    alt Requires plugin assistance
        MOSS->>MOSS: Generate Inner Thoughts <eot>
        MOSS->>MOSS: Generate Commands <eoc>
        MOSS->>Plugins: Execute commands (Search/Calculate/Solve)
        Plugins->>MOSS: Return results <eor>
        MOSS->>User: Generate response with plugin data <eom>
    else Standard response
        MOSS->>User: Generate direct response <eom>
    end
```

Sources: [README.md:265-276](), [README_en.md:267-277]()

## User Interfaces

MOSS provides multiple interfaces for interaction:

```mermaid
graph LR
    subgraph "User Interfaces"
        direction TB
        CLI["Command Line Interface\nmoss_cli_demo.py"] --> ModelInterface
        WebDemoStreamlit["Web Demo Streamlit\nmoss_web_demo_streamlit.py"] --> ModelInterface
        WebDemoGradio["Web Demo Gradio\nmoss_web_demo_gradio.py"] --> ModelInterface
        RestAPI["REST API\nmoss_api_demo.py"] --> ModelInterface
        JitCLI["Jittor CLI\nmoss_cli_demo_jittor.py"] --> ModelInterface
    end
    
    subgraph "Model Interface"
        direction TB
        ModelInterface["Model Interface"] --> ModelLoading["Model Loading"]
        ModelInterface --> TokenizationProcess["Tokenization"]
        ModelInterface --> TextGeneration["Text Generation"]
    end
    
    ModelLoading --> MossModel["MossForCausalLM"]
    TokenizationProcess --> TokenizerComponent["MossTokenizer"]
    TextGeneration --> GenerateMethod["generate()"]
```

### Command Line Interface

The command line interface is provided by `moss_cli_demo.py`, allowing for text-based interaction with the model. This interface supports multi-turn dialogue, with commands for clearing conversation history and stopping the demo.

### Web Interfaces

Two web interfaces are provided:
- Streamlit-based web demo (`moss_web_demo_streamlit.py`)
- Gradio-based web demo (`moss_web_demo_gradio.py`)

Both provide a user-friendly graphical interface for interacting with MOSS.

### REST API

The REST API (`moss_api_demo.py`) allows programmatic access to MOSS, enabling integration with other applications and services.

### Jittor Interface

The Jittor CLI (`moss_cli_demo_jittor.py`) uses the Jittor deep learning framework, which can swap GPU memory into CPU memory when GPU memory is insufficient, allowing MOSS to run on memory-constrained devices.

Sources: [README.md:359-434](), [README_en.md:360-434]()

## Plugin System

The plugin system extends MOSS's capabilities by enabling it to interact with external tools:

```mermaid
graph TD
    subgraph "Plugin System"
        PluginManager["Plugin Manager"] --> WebSearch["Web Search\nSearch(query)"]
        PluginManager --> Calculator["Calculator\nCalculate(expression)"]
        PluginManager --> EquationSolver["Equation Solver\nSolve(equation)"]
        PluginManager --> TextToImage["Text-to-Image\nText2Image(description)"]
    end
    
    subgraph "Model Interaction"
        MossModel["MossForCausalLM"] --> InnerThoughts["<|Inner Thoughts|>"]
        InnerThoughts --> Commands["<|Commands|>"]
        Commands --> PluginManager
        PluginManager --> Results["<|Results|>"]
        Results --> MossResponse["<|MOSS|>"]
    end
    
    User["User Input"] --> MossModel
    MossResponse --> User
```

The plugin system uses a special format for interactions:

```
<|Human|>: [user question]<eoh>
<|Inner Thoughts|>: [model reasoning]<eot>
<|Commands|>: [plugin command]<eoc>
<|Results|>: [plugin results]<eor>
<|MOSS|>: [final response]<eom>
```

Plugins are configured through a meta instruction, where each plugin can be enabled or disabled:

```
- Web search: enabled. API: Search(query)
- Calculator: enabled. API: Calculate(expression)
- Equation solver: disabled.
- Text-to-image: disabled.
```

Sources: [README.md:265-327](), [README_en.md:267-327]()

## Hardware Requirements

The following table summarizes the hardware requirements for running different MOSS variants:

| Precision | Loading Model | One-turn Dialogue | Max Dialogue Length |
|-----------|---------------|-------------------|---------------------|
| FP16      | 31GB          | 42GB              | 81GB                |
| Int8      | 16GB          | 24GB              | 46GB                |
| Int4      | 7.8GB         | 12GB              | 26GB                |

For full-precision models, MOSS can be deployed on:
- Single high-end GPU (A100/A800)
- Multiple consumer GPUs (e.g., two NVIDIA RTX 3090)

For memory-constrained environments, quantized models can be used:
- 8-bit quantization: ~24GB VRAM needed
- 4-bit quantization: ~12GB VRAM needed

Sources: [README.md:114-124](), [README_en.md:113-119]()

## Implementation Notes

MOSS uses the Hugging Face Transformers library as its foundation. The model architecture is based on a transformer decoder model with several custom components:

- `MossConfig`: Configuration class for MOSS model parameters
- `MossTokenizer`: Custom tokenizer for handling MOSS-specific tokens
- `MossPreTrainedModel`: Base class for MOSS models
- `MossModel`: Implementation of the transformer architecture
- `MossForCausalLM`: Model class for causal language modeling tasks
- `MossBlock`: Implementation of transformer blocks
- `MossAttention`: Custom attention mechanism

For quantization, MOSS uses the GPTQ algorithm and OpenAI's triton backend to reduce the model size while maintaining performance.

Sources: [README.md:229-251](), [README_en.md:233-263](), [requirements.txt:1-11]()

---

This overview provides a high-level understanding of the MOSS system architecture, components, and capabilities. For more detailed information about specific aspects of the system, please refer to the other wiki pages.

---

