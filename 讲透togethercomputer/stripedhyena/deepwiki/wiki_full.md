# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [configs/7b-sh-32k-v1.yml](configs/7b-sh-32k-v1.yml)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This documentation provides a comprehensive guide to StripedHyena, a novel hybrid architecture that combines rotary attention mechanisms with gated convolutions through Hyena blocks. StripedHyena is designed as an alternative to traditional Transformer models, offering competitive performance with improved efficiency for both short and long-context processing. This overview introduces the architecture, key features, and components of the StripedHyena model implementation.

For details on project structure and organization, see [Project Structure](#1.1). For installation instructions, see [Installation & Setup](#1.2).

Sources: [README.md:10-21](), [pyproject.toml:5-9]()

## What is StripedHyena?

StripedHyena is a deep signal processing, hybrid architecture that represents the first alternative model architecture competitive with the best open-source Transformers of similar sizes in both short and long-context evaluations. The architecture consists of two main components:

1. **Rotary (grouped) attention layers** - Specialized for targeted pattern recall
2. **Gated convolutions in Hyena blocks** - Handling the bulk of sequence processing computation

This specialized layer composition allows StripedHyena to achieve efficient autoregressive generation while maintaining high performance on various language tasks.

Sources: [README.md:11-14]()

## Key Features

StripedHyena offers several advantages over traditional Transformer architectures:

- **Efficient long-context processing** - Generate sequences over 500k tokens with a single 80GB GPU
- **Low latency generation** - Faster decoding and higher throughput than Transformers
- **Improved training efficiency** - Significantly faster training and finetuning at long context (>3x at 131k)
- **Better scaling laws** - Improved scaling compared to state-of-the-art architectures on both natural language and biological sequences
- **Training robustness** - Can be trained beyond the compute-optimal frontier (beyond Chinchilla-optimal token amounts)

Sources: [README.md:16-20]()

## StripedHyena Architecture

The architecture of StripedHyena employs a hybrid approach that leverages the specialization of different layer types. Below is a high-level view of the model architecture:

```mermaid
graph TD
    subgraph "StripedHyena Model"
        Input["Input Tokens"] --> Embedding["Embedding Layer"]
        Embedding --> LayerStack["Layer Stack"]
        LayerStack --> UnEmbedding["Unembedding Layer"]
        UnEmbedding --> Output["Output Logits"]
        
        subgraph "Layer Stack Components"
            LayerStack --> AttentionLayers["Attention Layers"]
            LayerStack --> HyenaLayers["Hyena Layers"]
            
            AttentionLayers --> RotaryAttention["Rotary Attention\nwith GroupedQKV"]
            RotaryAttention --> ParallelGatedMLP["Parallel Gated MLP"]
            
            HyenaLayers --> ShortFilter["Short Filter (FIR)"]
            HyenaLayers --> LongFilter["Long Filter (Hyena)"]
            LongFilter --> HybridFilter["Hybrid (IIR + FIR) Filter"]
            HybridFilter --> ParallelGatedMLP2["Parallel Gated MLP"]
        end
    end
```

The model interleaves attention and Hyena layers throughout the network. According to the configuration, the default 7B model has 32 layers total, with 16 attention layers and 17 Hyena layers arranged in a specific pattern.

Sources: [README.md:13-14](), [configs/7b-sh-32k-v1.yml:3-9]()

## Core Components

```mermaid
classDiagram
    class StripedHyena {
        vocab_size
        hidden_size
        num_layers
        embedding_layer
        layer_stack
        final_norm
        unembedding_layer
        forward()
    }
    
    class AttentionBlock {
        norm_attn
        attn
        norm_mlp
        mlp
        forward()
    }
    
    class ParallelGatedConvBlock {
        norm_conv
        conv
        norm_mlp
        mlp
        forward()
    }
    
    class ParallelHyenaFilter {
        short_filter
        long_filter
        forward()
    }
    
    class RotaryAttention {
        num_heads
        proj_groups
        rotary_emb
        forward()
    }
    
    StripedHyena --> AttentionBlock: contains
    StripedHyena --> ParallelGatedConvBlock: contains
    AttentionBlock --> RotaryAttention: uses
    ParallelGatedConvBlock --> ParallelHyenaFilter: uses
```

The StripedHyena model is composed of several key components:

1. **Embedding and Unembedding Layers** - Convert tokens to/from hidden representations
2. **Layer Stack** - Alternating attention and Hyena layers:
   - **Attention Blocks** - Implement rotary attention with grouped query-key-value projections
   - **Parallel Gated Conv Blocks** - Implement the Hyena filters with short and long components
3. **Normalization** - RMSNorm layers applied before each component

Sources: [configs/7b-sh-32k-v1.yml:1-32]()

## Inference Engine

StripedHyena includes a specialized inference engine that optimizes text generation:

```mermaid
flowchart TD
    subgraph "Text Generation Pipeline"
        Input["Input Prompt"] --> Tokenizer["Tokenizer"]
        Tokenizer --> TokenizedPrompt["Tokenized Prompt"]
        TokenizedPrompt --> Prefill["Prefill Stage\nprocess entire prompt"]
        Prefill --> Cache["KV Cache + Filter States"]
        Cache --> AutoregressiveGeneration["Autoregressive Generation"]
        AutoregressiveGeneration --> NextToken["Next Token"]
        NextToken -->|Add to sequence| AutoregressiveGeneration
        NextToken -->|Stop condition met| Detokenizer["Detokenizer"]
        Detokenizer --> Output["Generated Text"]
    end
```

The inference engine supports different prefill styles that optimize for different scenarios:

- **FFT-based prefill** (`prefill_style: fft`) - Default for most prompts, balances speed and memory usage
- **Recurrence-based prefill** (`prefill_style: recurrence`) - For very long prompts, uses less memory but is slower

The engine also leverages several optimizations:
- Flash Attention v2 for efficient attention computation
- Custom kernels for operations like normalization
- Optional FlashFFTConv for optimized convolutions

Sources: [configs/7b-sh-32k-v1.yml:36-48](), [README.md:79-81]()

## Available Models

StripedHyena currently offers two main model variants:

1. **StripedHyena-Hessian-7B** - The base language model
2. **StripedHyena-Nous-7B** - A chat-optimized variant developed in collaboration with Nous Research

Additionally, there is a biological foundation model:

3. **Evo-1-7B** - A biological foundation model for long-context modeling and design of biological sequences

These models share the same architecture but are trained on different datasets and optimized for different tasks.

Sources: [README.md:22-40]()

## Usage and Integration

StripedHyena can be used in two main ways:

1. **Standalone Implementation** - Direct use of the StripedHyena model through the provided scripts
2. **HuggingFace Integration** - Using the models through the HuggingFace Transformers library

The implementation also supports integration with custom kernels for performance optimization, such as:

- **FlashAttention-v2** (required)
- **FusedRMSNorm** (required) 
- **FlashDepthwise** (compatible)
- **FlashFFTConv** (compatible)

For more detailed information about text generation, see [Text Generation](#3), and for HuggingFace integration details, see [HuggingFace Integration](#3.2).

Sources: [README.md:51-96](), [configs/7b-sh-32k-v1.yml:39-48]()

## Performance and Benchmarks

StripedHyena models have been evaluated on standard language model benchmarks to validate their performance. For the 7B model, reported scores on common benchmarks include:

- ARC Challenge: 0.570 (acc norm)
- HellaSwag: 0.816 (acc norm)
- Winogrande: 0.735 (acc)

These scores serve as a baseline to verify correct model operation in your environment.

Sources: [README.md:98-106]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [configs/7b-sh-32k-v1.yml](configs/7b-sh-32k-v1.yml)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a detailed overview of the StripedHyena repository organization and its main components. It serves as a map to help developers understand the codebase structure, key files, and their purposes. For information about installing and configuring the environment, see [Installation & Setup](#1.2), and for details about the model's technical architecture, see [Model Architecture](#2).

## Repository Organization

The StripedHyena repository is structured as a Python package implementing a hybrid model architecture that combines rotary attention mechanisms with gated convolutions through Hyena blocks. The repository contains both a standalone implementation and HuggingFace integration.

**Repository Structure Diagram**

```mermaid
graph TD
    A["Repository Root"] --> B["stripedhyena/ (Core Package)"]
    A --> C["configs/ (Model Configurations)"]
    A --> D["Entry Points"]
    A --> E["Development Files"]
    
    D --> D1["generate.py (Standalone)"]
    D --> D2["generate_transformers.py (HuggingFace)"]
    
    E --> E1["setup.py"]
    E --> E2["pyproject.toml"]
    E --> E3["requirements.txt"]
    E --> E4["Dockerfile"]
    E --> E5["LICENSE"]
```

Sources: [README.md](), [pyproject.toml](), [setup.py]()

## Core Package Structure

The `stripedhyena` package contains the primary model implementation and supporting components. Based on the system architecture diagrams and repository analysis, the package is organized around several key functional areas:

**stripedhyena Package Structure**

```mermaid
graph TD
    subgraph "stripedhyena Package"
        SH["stripedhyena/"] --> MODEL["Model Implementation"]
        SH --> ATTN["Attention Components"]
        SH --> HYENA["Hyena Components"]
        SH --> INF["Inference Engine"]
        SH --> UTILS["Utilities"]
        
        MODEL --> MODEL1["StripedHyena (Main Model)"]
        MODEL --> MODEL2["Layer Stack"]
        MODEL --> MODEL3["Embedding/Unembedding"]
        
        ATTN --> ATTN1["AttentionBlock"]
        ATTN --> ATTN2["RotaryEmbeddings"]
        ATTN --> ATTN3["MultiHeadAttention"]
        
        HYENA --> HYENA1["ParallelGatedConvBlock"]
        HYENA --> HYENA2["ParallelHyenaFilter"]
        HYENA --> HYENA3["IIR/FIR Filters"]
        
        INF --> INF1["HyenaInferenceEngine"]
        INF --> INF2["Prefill Mechanisms"]
        INF --> INF3["InferenceParams"]
    end
```

Sources: Repository architecture analysis and model architecture diagrams

## Key Files and Their Purposes

### Root Directory Files

| File | Purpose |
|------|---------|
| `README.md` | Project overview, installation instructions, and usage examples |
| `setup.py` | Python package setup script for installation |
| `pyproject.toml` | Modern Python project configuration (PEP 518) |
| `requirements.txt` | Project dependencies |
| `Dockerfile` | Instructions for building Docker image with dependencies |
| `LICENSE` | Apache License 2.0 license file |

Sources: [README.md](), [setup.py](), [pyproject.toml](), [LICENSE]()

### Configuration Files

The `configs/` directory contains YAML configuration files that define model hyperparameters, architecture details, and inference settings. The primary configuration file is `7b-sh-32k-v1.yml`, which specifies the parameters for the 7 billion parameter StripedHyena model with a 32K context length.

**Model Configuration Components**

```mermaid
graph TD
    subgraph "Configuration Structure"
        A["7b-sh-32k-v1.yml"] --> B["Architecture Parameters"]
        A --> C["Layer Organization"]
        A --> D["Optimization Settings"]
        A --> E["Inference Configuration"]
        
        B --> B1["hidden_size: 4096"]
        B --> B2["vocab_size: 32000"]
        B --> B3["num_layers: 32"]
        
        C --> C1["attn_layer_idxs: [1,3,5,...,31]"]
        C --> C2["hyena_layer_idxs: [0,2,4,...,32]"]
        
        D --> D1["Custom Kernels Config"]
        D --> D2["Initialization Methods"]
        
        E --> E1["prefill_style: fft"]
        E --> E2["max_seqlen: 32768"]
    end
```

Sources: [configs/7b-sh-32k-v1.yml]()

Key configuration parameters include:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `model_name` | Name identifier for the model | `sh-7b-32k-v1` |
| `vocab_size` | Size of the vocabulary | `32000` |
| `hidden_size` | Dimension of hidden layers | `4096` |
| `num_filters` | Number of long convolution filters | `4096` |
| `attn_layer_idxs` | Indices for attention layers | `[1, 3, 5, ..., 31]` |
| `hyena_layer_idxs` | Indices for hyena layers | `[0, 2, 4, ..., 32]` |
| `num_layers` | Total number of layers | `32` |
| `prefill_style` | Method for computing prefill | `fft` |

Sources: [configs/7b-sh-32k-v1.yml]()

## Entry Points

The repository provides two main scripts for text generation:

### Standalone Implementation (`generate.py`)

This script uses the native StripedHyena implementation with architecture-specific optimizations:

```
python generate.py --config_path ./configs/7b-sh-32k-v1.yml \
--checkpoint_path <path_to_ckpt> --cached_generation \
--prompt_file ./test_prompt.txt
```

### HuggingFace Integration (`generate_transformers.py`)

This script uses the HuggingFace Transformers library integration:

```
python generate_transformers.py --model-name togethercomputer/StripedHyena-Hessian-7B \
--input-file ./test_prompt.txt
```

Sources: [README.md:72-96]()

## Dependencies and Optimizations

### Core Dependencies

The StripedHyena implementation relies on several key dependencies:

```mermaid
graph TD
    A["stripedhyena"] --> B["transformers"]
    A --> C["tokenizers"]
    A --> D["flash_attn >= 2.0.0"]
```

Sources: [pyproject.toml:12-16]()

### Custom Kernels

The implementation can leverage several custom kernels for improved performance:

| Kernel | Status | Purpose |
|--------|--------|---------|
| `FlashAttention-v2` | Required | Optimized attention computation |
| `FusedRMSNorm` | Required | Optimized normalization |
| `FlashDepthwise` | Compatible | Optimized depthwise convolution |
| `FlashFFTConv` | Compatible | Optimized FFT-based convolution |
| `LaughingHyena` | Unreleased | Optimized decoding |

Sources: [configs/7b-sh-32k-v1.yml:38-48]()

## Development Tools

The repository includes configuration for several development tools:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `black` | Code formatting | Line length: 119 |
| `isort` | Import sorting | Profile: black, Line length: 119 |
| Docker | Development environment | Custom Dockerfile |

Sources: [pyproject.toml:18-25](), [README.md:57-68]()

## Model Checkpoints

StripedHyena provides two main model checkpoints:

1. Base model: `togethercomputer/StripedHyena-Hessian-7B`
2. Chat model: `togethercomputer/StripedHyena-Nous-7B`

The chat model uses this prompt format: 
```
### Instruction:
{prompt}

### Response:
{response}
```

Sources: [README.md:32-41](), [README.md:87-91]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [configs/7b-sh-32k-v1.yml](configs/7b-sh-32k-v1.yml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [test_prompt.txt](test_prompt.txt)

</details>



This page provides comprehensive instructions for installing and setting up the StripedHyena project. It covers environment preparation, dependency installation, model checkpoints, and basic verification steps to ensure your setup is working correctly. For detailed information about using the model after installation, see [Text Generation](#3) and [Inference Engine](#4).

## Overview

```mermaid
flowchart TD
    A["StripedHyena Installation Options"]
    A --> B["Docker Installation\n(Recommended)"]
    A --> C["Manual Installation"]
    
    B --> D["Build Docker Image"]
    D --> E["Run Container"]
    
    C --> F["Install Base Dependencies"]
    F --> G["Install Flash Attention"]
    G --> H["Install Optional Dependencies"]
    
    E --> I["Download Checkpoints"]
    H --> I
    
    I --> J["Verify Installation"]
    J --> K["Ready to Generate Text"]

    subgraph "Verification"
        J
    end
    
    subgraph "Core Dependencies"
        L["PyTorch"]
        M["flash-attn"]
        N["tokenizers"]
        O["transformers"]
    end
    
    G --> L
    G --> M
    G --> N
    G --> O
```

Sources: [README.md:58-69](), [Dockerfile:1-12](), [requirements.txt:1-4]()

## System Requirements

### Hardware Requirements

- **GPU**: NVIDIA GPU with CUDA support
- **Memory**: At least 16GB GPU memory for running the 7B model (recommended: 24GB+)
- **Storage**: Approximately 14GB for model weights

### Software Prerequisites

- CUDA drivers (compatible with PyTorch 2.0+)
- Python 3.8 or higher
- Git

## Installation Methods

StripedHyena provides two installation methods: Docker (recommended) and manual installation.

### Docker Installation (Recommended)

Using Docker ensures a consistent environment with all dependencies properly configured. The provided Dockerfile sets up the necessary environment with all required dependencies.

#### Build Docker Image

```bash
docker build --tag sh:test .
```

#### Run Container

```bash
docker run -it --gpus all --network="host" --shm-size 900G -v=<path_to_repo>:/mnt:rw --rm sh:test
```

Replace `<path_to_repo>` with the absolute path to your cloned StripedHyena repository.

Sources: [README.md:62-68](), [Dockerfile:1-12]()

### Manual Installation

If you prefer not to use Docker, you can install the dependencies manually:

1. **Install Base Dependencies**:

```bash
pip install -r requirements.txt
```

2. **Install Flash Attention and Required Kernels**:

```bash
git clone https://github.com/Dao-AILab/flash-attention.git
cd flash-attention/csrc/rotary && python setup.py install
cd ../layer_norm && python setup.py install
cd ../../ && python setup.py install
```

3. **Install Additional Dependencies**:

```bash
pip install ninja tokenizers==0.14.1 einops triton transformers==4.34.1
```

4. **(Optional) Install FlashFFTConv**:

If you want to use the flash FFT convolution acceleration:

```bash
pip install git+https://github.com/HazyResearch/flash-fft-conv.git#subdirectory=csrc/flashfftconv
pip install git+https://github.com/HazyResearch/flash-fft-conv.git
```

Sources: [README.md:58-61](), [requirements.txt:1-7](), [Dockerfile:5-10]()

## StripedHyena Dependencies Architecture

```mermaid
flowchart LR
    A["StripedHyena"]
    
    A --> B["Core Dependencies"]
    A --> C["Optional Acceleration"]
    
    B --> D["PyTorch"]
    B --> E["transformers"]
    B --> F["tokenizers"]
    B --> G["flash_attn"]
    
    G --> H["Rotary Embeddings\n(flash_attn/csrc/rotary)"]
    G --> I["Layer Normalization\n(flash_attn/csrc/layer_norm)"]
    
    C --> J["FlashFFTConv"]
    
    subgraph "Flash Attention Components"
        G
        H
        I
    end
    
    subgraph "Optional Kernels"
        J
    end
```

Sources: [Dockerfile:5-10](), [requirements.txt:1-7]()

## Model Checkpoints

### Downloading Checkpoints

StripedHyena offers several model checkpoints:

1. **Base Model (StripedHyena-Hessian-7B)**:
   - Download from [HuggingFace repository](https://huggingface.co/togethercomputer/StripedHyena-Hessian-7B)
   - You need the `pytorch-model.bin` file

2. **Chat Model (StripedHyena-Nous-7B)**:
   - Available at [HuggingFace](https://huggingface.co/togethercomputer/StripedHyena-Nous-7B)

### Checkpoint Storage

Store the downloaded checkpoints in a location accessible to your StripedHyena installation. Make note of the path as you'll need it when running the model.

Sources: [README.md:52-56](), [README.md:86-92]()

## Running StripedHyena

There are two ways to run StripedHyena models:

### 1. Standalone Generation

```bash
python generate.py --config_path ./configs/7b-sh-32k-v1.yml \
--checkpoint_path <path_to_ckpt> --cached_generation \
--prompt_file ./test_prompt.txt
```

Replace `<path_to_ckpt>` with the path to your downloaded checkpoint file.

#### Configuration Options

For different prompt lengths, adjust the `prefill_style` in the config file [configs/7b-sh-32k-v1.yml]():

- For regular prompts: `prefill_style: fft`
- For very long prompts: `prefill_style: recurrence` (slower but uses less memory)

Sources: [README.md:72-84](), [configs/7b-sh-32k-v1.yml:50-52]()

### 2. HuggingFace Integration

StripedHyena also provides integration with the HuggingFace Transformers library:

```bash
python generate_transformers.py --model-name <model_id> --input-file ./test_prompt.txt
```

Where `<model_id>` can be:
- Base model: `togethercomputer/StripedHyena-Hessian-7B`
- Chat model: `togethercomputer/StripedHyena-Nous-7B`

Sources: [README.md:86-96]()

## Generation Pipeline

```mermaid
flowchart LR
    A["User Input"] --> B["Load Configuration\n(7b-sh-32k-v1.yml)"]
    A --> C["Provide Input Prompt\n(test_prompt.txt)"]
    
    B --> D["Initialize Model\n(StripedHyena)"]
    C --> E["Tokenize Input"]
    
    D --> F["Process Input"]
    E --> F
    
    F --> G["Generate Output"]
    G --> H["Detokenize"]
    H --> I["Final Text Output"]
    
    subgraph "Configuration"
        J["prefill_style"]
        K["use_flash_attn"]
        L["use_flash_rmsnorm"]
        M["use_flashfft"]
    end
    
    B --> J
    B --> K
    B --> L
    B --> M
```

Sources: [README.md:72-84](), [configs/7b-sh-32k-v1.yml:1-52]()

## Verification

To confirm your installation is working correctly, run the test prompt provided in the repository:

```bash
python generate.py --config_path ./configs/7b-sh-32k-v1.yml \
--checkpoint_path <path_to_ckpt> --cached_generation \
--prompt_file ./test_prompt.txt
```

You should see output similar to:
```
The four species of hyenas are the striped hyena (Hyaena hyaena), the brown hyena (Parahyaena brunnea), the spotted hyena (Crocuta crocuta), and the aardwolf (Proteles cristata).

The striped hyena is the most widespread species, occurring in Africa, the Middle East, and Asia.
```

For further verification, you can check benchmark scores using `lm-evaluation-harness` (10-shot):
- arc_challenge: 0.570 (acc norm)
- hellaswag: 0.816 (acc norm)
- winogrande: 0.735 (acc)

Sources: [README.md:72-84](), [README.md:98-104](), [test_prompt.txt:1]()

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Flash Attention version conflicts | Reinstall the latest version of `flash_attn` (should be `>= 2.0.0`) |
| Mixed precision errors | Ensure `poles` and `residues` parameters are kept in `float32` precision |
| Out of memory errors | Try using `prefill_style: recurrence` in the configuration |
| Generation errors with long prompts | Set `prefill_style: recurrence` in the config file |
| Import errors | Ensure all dependencies are installed correctly |

### Verifying Flash Attention Installation

To check if Flash Attention is installed correctly:

```bash
pip freeze | grep flash-attn
```

This should return a version `>= 2.0.0`.

Sources: [README.md:112-116]()

## Next Steps

After successful installation and verification, you're ready to use StripedHyena for text generation. For detailed information on:

- Text generation capabilities: See [Text Generation](#3)
- Inference engine details: See [Inference Engine](#4)
- Model architecture: See [Model Architecture](#2)

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [configs/7b-sh-32k-v1.yml](configs/7b-sh-32k-v1.yml)
- [stripedhyena/model.py](stripedhyena/model.py)

</details>



## Purpose and Scope

This document provides a technical overview of the StripedHyena model architecture, detailing its hybrid design that combines rotary attention mechanisms and gated convolutions in Hyena blocks. This page focuses on the core architectural components and their organization, explaining how these elements work together to form a complete language model. For details about specific attention mechanisms, see [Attention Mechanisms](#2.1), and for information about Hyena filters, see [Hyena Filters](#2.2).

Sources: [README.md:11-14]()

## Overview

StripedHyena is a hybrid deep signal processing architecture designed as an alternative to traditional Transformer models. It specializes its layer types, with Hyena layers implementing the bulk of sequence processing computation and attention layers supplementing targeted pattern recall capabilities. This architecture offers several advantages including efficient autoregressive generation, lower latency, faster decoding, and improved scaling on long contexts.

```mermaid
graph TD
    subgraph "StripedHyena Model"
        A["Embedding Layer"] --> B["Layer Stack"]
        B --> C["Normalization"]
        C --> D["Unembedding Layer"]
        
        subgraph "Layer Stack"
            E["Alternating Layers"]
            E --> F["AttentionBlock"]
            E --> G["ParallelGatedConvBlock"]
        end
    end
```

Sources: [README.md:11-14](), [stripedhyena/model.py:336-370]()

## Architecture Components

The StripedHyena model follows a sequential architecture consisting of:

1. **Embedding Layer**: Converts input tokens to embeddings
2. **Layer Stack**: Processes embeddings through alternating attention and Hyena blocks
3. **Normalization**: Applies final RMSNorm
4. **Unembedding Layer**: Projects to vocabulary logits

The key innovation is in the alternating pattern of different layer types throughout the model depth.

```mermaid
flowchart TB
    subgraph "StripedHyena Class Structure"
        SH["StripedHyena"]
        SH --> EL["VocabParallelEmbedding"]
        SH --> BS["Blocks (ModuleList)"]
        SH --> NORM["RMSNorm"]
        SH --> UE["Unembedding"]
        
        BS --> AB["AttentionBlock(s)"]
        BS --> GC["ParallelGatedConvBlock(s)"]
        
        AB --> ANorm["RMSNorm"]
        AB --> MHA["MHA (Flash Attention)"]
        AB --> PMLP1["ParallelGatedMLP"]
        
        GC --> GNorm["RMSNorm"]
        GC --> PHF["ParallelHyenaFilter"]
        GC --> PMLP2["ParallelGatedMLP"]
    end
```

Sources: [stripedhyena/model.py:336-370](), [configs/7b-sh-32k-v1.yml:1-52]()

## Layer Organization

StripedHyena uses a specific alternating pattern of attention and Hyena layers. In the default 7B configuration (StripedHyena-7B), the model consists of 32 total layers with:

- **Attention Layers**: Located at indices 1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 29, 31
- **Hyena Layers**: Located at indices 0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32

This means Hyena layers slightly outnumber attention layers, with Hyena layers at both the input and output boundaries of the network.

| Layer Type | Count | Position |
|------------|-------|----------|
| Attention  | 16    | Even-indexed positions (after 0) |
| Hyena      | 17    | Odd-indexed positions (including 0) |

Sources: [configs/7b-sh-32k-v1.yml:6-8](), [stripedhyena/model.py:324-333]()

## AttentionBlock

The `AttentionBlock` class implements the attention mechanism in StripedHyena. It contains:

1. Pre-normalization and post-normalization layers (RMSNorm)
2. Multi-head attention with rotary embeddings
3. Parallel gated MLP

```mermaid
flowchart TB
    subgraph "AttentionBlock"
        Input["Input Tensor"] --> PreNorm["pre_norm (RMSNorm)"]
        PreNorm --> MHA["inner_mha_cls (MHA)"]
        MHA --> Add1["+ Input (Residual)"]
        Add1 --> PostNorm["post_norm (RMSNorm)"]
        PostNorm --> PGMLP["mlp (ParallelGatedMLP)"]
        PGMLP --> Add2["+ Add1 (Residual)"]
        Add2 --> Output["Output Tensor"]
    end
```

The attention module uses rotary position embeddings and can optionally use Flash Attention for improved performance. The block employs two residual connections: one after the attention module and another after the MLP.

Sources: [stripedhyena/model.py:26-82]()

## ParallelGatedConvBlock

The `ParallelGatedConvBlock` class implements the Hyena portion of the architecture and consists of:

1. Pre-normalization and post-normalization layers (RMSNorm)
2. Projections for input transformation 
3. ParallelHyenaFilter for sequence processing
4. Output projection
5. Parallel gated MLP

```mermaid
flowchart TB
    subgraph "ParallelGatedConvBlock"
        Input["Input Tensor"] --> PreNorm["pre_norm (RMSNorm)"]
        PreNorm --> Proj["projections (Linear)"]
        Proj --> Filter["filter (ParallelHyenaFilter)"]
        Filter --> OutDense["out_filter_dense (Linear)"]
        OutDense --> Add1["+ Input (Residual)"]
        Add1 --> PostNorm["post_norm (RMSNorm)"]
        PostNorm --> PGMLP["mlp (ParallelGatedMLP)"]
        PGMLP --> Add2["+ Add1 (Residual)"]
        Add2 --> Output["Output Tensor"]
    end
```

This block combines convolution-like processing with MLP operations. Like the attention block, it also uses two residual connections.

Sources: [stripedhyena/model.py:277-321]()

## ParallelHyenaFilter

The `ParallelHyenaFilter` class is a key innovation in StripedHyena. It processes sequences through a combination of:

1. Short-range FIR (Finite Impulse Response) filters
2. Long-range IIR (Infinite Impulse Response) filters based on complex poles and residues

```mermaid
flowchart TB
    subgraph "ParallelHyenaFilter"
        Input["Input Tensor"] --> ShortFIR["Short Filter (FIR)"]
        ShortFIR --> Split["Split into x1, x2, v"]
        Split --> LongIIR["Long Filter (IIR)"]
        LongIIR --> Output["Output Tensor"]
        
        subgraph "Inference Paths"
            Parallel["parallel_forward"] --- PFir["parallel_fir"]
            Parallel --- PIir["parallel_iir"]
            Sequential["sequential_forward"] --- SFir["step_fir"]
            Sequential --- SIir["step_iir"]
        end
    end
```

The filter can operate in two modes:
- **Parallel mode**: Processes the entire sequence at once (during training and prefill)
- **Sequential mode**: Processes tokens one by one (during autoregressive generation)

Sources: [stripedhyena/model.py:85-275]()

## Forward Pass Flow

The model supports two types of forward passes:

1. **Stateless Forward**: Used during training and when processing complete sequences
2. **Stateful Forward**: Used during inference, particularly for autoregressive generation

```mermaid
flowchart TB
    subgraph "StripedHyena Forward Pass"
        Input["Input Tokens"] --> Embed["embedding_layer.embed"]
        
        Embed --> Check{"inference_params_dict?"}
        Check -->|Yes| Stateful["stateful_forward"]
        Check -->|No| Stateless["stateless_forward"]
        
        Stateful --> Norm["norm (RMSNorm)"]
        Stateless --> Norm
        
        Norm --> Unembed["unembed.unembed"]
        Unembed --> Output["Output Logits"]
    end
```

During inference, the model maintains state information to enable efficient autoregressive generation, particularly for the recurrent components in the Hyena filters.

Sources: [stripedhyena/model.py:358-387]()

## Inference Parameters

For efficient inference, StripedHyena uses two types of inference parameter objects:

1. **InferenceParams**: Used by attention blocks, storing key-value caches
2. **RecurrentInferenceParams**: Used by Hyena blocks, storing states for FIR and IIR filters

This allows the model to efficiently process sequences token-by-token during generation without recomputing previous states.

```mermaid
flowchart TB
    subgraph "Inference Parameters"
        IP["initialize_inference_params"]
        IP --> MHA["mha: InferenceParams"]
        IP --> HY["hyena: RecurrentInferenceParams"]
        
        MHA --> MS["max_seqlen"]
        MHA --> MB["max_batch_size"]
        MHA --> SO1["seqlen_offset"]
        
        HY --> FL["fir_filter_length"]
        HY --> SD["state_dim"]
        HY --> SO2["seqlen_offset"]
    end
```

Sources: [stripedhyena/model.py:389-402]()

## Configuration

The model architecture is highly configurable through a YAML configuration file. Key configuration parameters include:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| vocab_size | Size of the vocabulary | 32000 |
| hidden_size | Model dimension | 4096 |
| num_filters | Number of filters in Hyena blocks | 4096 |
| attn_layer_idxs | Indices of attention layers | [1,3,5,...] |
| hyena_layer_idxs | Indices of Hyena layers | [0,2,4,...] |
| num_layers | Total number of layers | 32 |
| short_filter_length | Length of FIR filter | 3 |
| num_attention_heads | Number of attention heads | 32 |
| state_size | Number of recurrent states per channel | 2 |
| proj_groups | Number of groups in GQA | 4 |
| hyena_filter_groups | Number of groups in Hyena | 1 |

Sources: [configs/7b-sh-32k-v1.yml:1-52]()

## Optimization Features

StripedHyena supports several optimization features for improved performance:

1. **Flash Attention**: Fast attention implementation
2. **Flash RMSNorm**: Optimized normalization 
3. **Flash Depthwise**: Optimized FIR filtering (optional)
4. **FlashFFTConv**: Fast FFT-based convolution (optional)

These optimizations, particularly Flash Attention, are critical for efficient processing of long sequences.

Sources: [configs/7b-sh-32k-v1.yml:38-48](), [stripedhyena/model.py:438-445]()

## Numerical Precision

The model supports mixed precision for improved performance while maintaining numerical stability:

- Most parameters use `bfloat16` for efficiency
- Poles and residues in Hyena filters are kept in `float32` for stability

This is particularly important for the stable computation of the complex-valued operations in the IIR filters.

Sources: [stripedhyena/model.py:438-445](), [README.md:116]()

---

# Page: Attention Mechanisms

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stripedhyena/model.py](stripedhyena/model.py)
- [stripedhyena/positional_embeddings.py](stripedhyena/positional_embeddings.py)

</details>



## Purpose and Scope

This document details the attention mechanisms used in the StripedHyena model. It covers the implementation of the `AttentionBlock` class, rotary positional embeddings (RoPE), and how these components integrate with the broader hybrid architecture that combines attention with Hyena filters. For information about Hyena filters specifically, see [Hyena Filters](#2.2).

## Architecture Overview

The attention component in StripedHyena uses Flash Attention v2's multi-head attention implementation with rotary positional embeddings. It follows a pre-normalization architecture pattern and includes support for linearly interpolated RoPE for handling longer contexts.

```mermaid
flowchart TD
    u["Input tensor u"] --> PaddingMask{"Padding\nMask?"}
    PaddingMask -->|"Yes"| MaskedInput["u * padding_mask"]
    PaddingMask -->|"No"| PreNorm
    MaskedInput --> PreNorm["pre_norm\n(RMSNorm)"]
    PreNorm --> MHA["inner_mha_cls\n(Flash Attention MHA)"]
    MHA --> Add1["+ u\n(Residual connection)"]
    u --> Add1
    Add1 --> PMask2{"Padding\nMask?"}
    PMask2 -->|"Yes"| Masked2["result * padding_mask"] 
    PMask2 -->|"No"| PostNorm
    Masked2 --> PostNorm["post_norm\n(RMSNorm)"]
    PostNorm --> MLP["mlp\n(ParallelGatedMLP)"]
    MLP --> Add2["+ result from Add1\n(Residual connection)"]
    Add1 --> Add2
    Add2 --> Output["Output tensor"]
```

Sources: [stripedhyena/model.py:26-82]()

## AttentionBlock Implementation

The `AttentionBlock` class is the primary implementation of attention in StripedHyena. It handles normalization, multi-head attention with rotary embeddings, and includes a gated MLP component.

```mermaid
classDiagram
    class AttentionBlock {
        +config: dict
        +pre_norm: RMSNorm
        +post_norm: RMSNorm
        +layer_idx: int
        +proj_groups: int
        +num_attention_heads: int
        +hidden_size_per_attention_head: int
        +inner_mha_cls: MHA
        +mlp: ParallelGatedMLP
        +forward(u, inference_params, padding_mask): tuple
    }
    
    class MHA {
        +embed_dim: int
        +num_heads: int
        +num_heads_kv: int
        +rotary_emb_dim: int
        +rotary_emb: RotaryEmbedding
        +causal: bool
        +forward(x, inference_params): tensor
    }
    
    AttentionBlock --> MHA: uses
    AttentionBlock --> "RMSNorm" as PreNorm: pre_norm
    AttentionBlock --> "RMSNorm" as PostNorm: post_norm
    AttentionBlock --> ParallelGatedMLP: mlp
```

Sources: [stripedhyena/model.py:26-82]()

### Initialization

The `AttentionBlock` is initialized with a configuration object (`config`) and a layer index (`layer_idx`). Key parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `num_attention_heads` | Number of attention heads | Required |
| `hidden_size` | Model hidden dimension | Required |
| `proj_groups` | Controls groups for GQA | 1 |
| `attn_block_dtype` | Data type for attention | `torch.bfloat16` |
| `mlp_dtype` | Data type for MLP | `torch.bfloat16` |
| `qkv_proj_bias` | Bias in Q/K/V projections | `True` |
| `rotary_emb_base` | Base for rotary embeddings | 10000 |
| `use_flash_attn` | Use Flash Attention | Required |
| `use_interpolated_rotary_pos_emb` | Use interpolated RoPE | `False` |
| `rotary_emb_scaling_factor` | Scaling factor for RoPE | 1.0 |
| `smeared_gqa` | Use "smeared" GQA | `False` |

Sources: [stripedhyena/model.py:27-63]()

### Forward Pass

During the forward pass, the `AttentionBlock` processes input tensors through the following steps:

1. Apply padding mask if provided (zeroing out padded positions)
2. Normalize input using `pre_norm` (RMSNorm)
3. Process through Flash Attention's `MHA` module with rotary embeddings
4. Add residual connection to the original input 
5. Apply padding mask again if needed
6. Normalize result using `post_norm` (RMSNorm)
7. Process through the `ParallelGatedMLP`
8. Add another residual connection

Sources: [stripedhyena/model.py:65-82]()

## Rotary Positional Embeddings (RoPE)

StripedHyena uses rotary positional embeddings to encode positional information. RoPE applies a rotation to the query and key vectors based on their positions, allowing the model to effectively capture relative positional relationships.

### Standard and Interpolated RoPE

The model supports both standard rotary embeddings and linearly interpolated RoPE, which is useful for extending the model's effective context length.

```mermaid
flowchart TD
    subgraph "Standard RoPE"
        S_Pos["Position indices t"] --> S_Freq["Compute frequencies\nt · inv_freq"]
        S_Freq --> S_Rot["Apply rotation\ncos(freq), sin(freq)"]
        S_Rot --> S_QK["Rotated Q, K vectors"]
    end
    
    subgraph "Interpolated RoPE"
        I_Pos["Position indices t"] --> I_Scale["Scale positions\nt / scaling_factor"]
        I_Scale --> I_Freq["Compute frequencies\n(t/scale) · inv_freq"]
        I_Freq --> I_Rot["Apply rotation\ncos(freq), sin(freq)"]
        I_Rot --> I_QK["Rotated Q, K vectors"]
    end
```

Sources: [stripedhyena/positional_embeddings.py:17-86]()

### LinearlyScaledRotaryEmbedding

The interpolated RoPE is implemented through the `LinearlyScaledRotaryEmbedding` class, which extends Flash Attention's `RotaryEmbedding` class:

```mermaid
classDiagram
    class RotaryEmbedding {
        +dim: int
        +base: float
        +interleaved: bool
        +scale_base: float
        +pos_idx_in_fp32: bool
        +inv_freq: Tensor
        +_compute_inv_freq(): Tensor
        +_update_cos_sin_cache(seqlen, device, dtype): void
        +forward(x): Tensor
    }
    
    class LinearlyScaledRotaryEmbedding {
        +_linear_scaling_factor: float
        +_update_cos_sin_cache(seqlen, device, dtype): void
    }
    
    RotaryEmbedding <|-- LinearlyScaledRotaryEmbedding: extends
```

The key modification is in the `_update_cos_sin_cache` method, which divides position indices by the scaling factor before computing embeddings:

```python
t = torch.arange(seqlen, device=device, dtype=torch.float32)
# linear scaling:
t = t / self._linear_scaling_factor
```

Sources: [stripedhyena/positional_embeddings.py:17-86](), [stripedhyena/positional_embeddings.py:55-57](), [stripedhyena/positional_embeddings.py:68-69]()

### Swapping RoPE Implementation

To enable interpolated RoPE, StripedHyena provides the `swap_mha_rope` function, which replaces the standard rotary embeddings in an MHA layer with the linearly scaled version:

```mermaid
sequenceDiagram
    participant AB as AttentionBlock
    participant MHA as inner_mha_cls (MHA)
    participant Swap as swap_mha_rope
    participant LSRE as LinearlyScaledRotaryEmbedding
    
    Note over AB: If use_interpolated_rotary_pos_emb=True
    AB->>Swap: Call with MHA and scaling_factor
    Swap->>MHA: Extract current RoPE settings
    Swap->>MHA: Delete old RotaryEmbedding
    Swap->>LSRE: Create with scaling_factor
    Swap->>MHA: Attach new LSRE
    Swap->>AB: Return updated MHA
```

Sources: [stripedhyena/positional_embeddings.py:90-112](), [stripedhyena/model.py:53-57]()

## Group Query Attention (GQA)

StripedHyena supports Group Query Attention (GQA), where multiple query heads share the same key-value heads. This reduces computational requirements while maintaining model quality.

The implementation handles GQA through the `num_heads_kv` parameter, which is set to `num_attention_heads // proj_groups`. StripedHyena also includes a "smeared GQA" option that sets `num_heads_kv` equal to `num_heads`, effectively using a GQA implementation but with a 1:1 mapping.

```mermaid
flowchart TD
    subgraph "Standard Multi-Head Attention"
        S_Q["Q Heads (n)"] --> S_A["Attention\nScores"]
        S_K["K Heads (n)"] --> S_A
        S_A --> S_W["Weighted\nValues"]
        S_V["V Heads (n)"] --> S_W
    end
    
    subgraph "Group Query Attention"
        G_Q["Q Heads (n)"] --> G_A["Attention\nScores"]
        G_K["K Heads (n/g)"] --> G_A
        G_A --> G_W["Weighted\nValues"]
        G_V["V Heads (n/g)"] --> G_W
    end
    
    subgraph "Smeared GQA"
        SM_Q["Q Heads (n)"] --> SM_A["Attention\nScores"]
        SM_K["K Heads (n)"] --> SM_A
        SM_A --> SM_W["Weighted\nValues"]
        SM_V["V Heads (n)"] --> SM_W
        Note right of SM_V: "Using GQA implementation\nbut with num_heads_kv = num_heads"
    end
```

Sources: [stripedhyena/model.py:40-44](), [stripedhyena/model.py:59-61]()

## Integration with StripedHyena Model

The `AttentionBlock` is integrated into the overall StripedHyena model through the `get_block` function, which selects between attention blocks and Hyena filter blocks based on the layer index.

```mermaid
flowchart LR
    subgraph "StripedHyena Initialization"
        Config["Configuration with:\n- attn_layer_idxs\n- hyena_layer_idxs"]
        Blocks["nn.ModuleList()"]
        
        Config --> GetBlock
        
        subgraph "get_block function"
            GetBlock["get_block(config, layer_idx)"]
            IsAttn{"layer_idx in\nconfig.attn_layer_idxs?"}
            IsHyena{"layer_idx in\nconfig.hyena_layer_idxs?"}
            CreateAttn["AttentionBlock(config, layer_idx)"]
            CreateHyena["ParallelGatedConvBlock(config, layer_idx)"]
            Error["NotImplementedError"]
            
            GetBlock --> IsAttn
            IsAttn -->|"Yes"| CreateAttn
            IsAttn -->|"No"| IsHyena
            IsHyena -->|"Yes"| CreateHyena
            IsHyena -->|"No"| Error
        end
        
        CreateAttn --> Blocks
        CreateHyena --> Blocks
    end
```

Sources: [stripedhyena/model.py:324-333](), [stripedhyena/model.py:354-356]()

During forward propagation, the model processes inputs through each block sequentially. For attention blocks, the inference can use either stateful or stateless processing depending on whether inference parameters are provided.

```mermaid
flowchart TD
    Input["Input tokens"] --> Embedding["embedding_layer.embed()"]
    Embedding --> ForwardType{"inference_params_dict\npresent?"}
    
    ForwardType -->|"Yes"| Stateful["stateful_forward()\nUses inference params"]
    ForwardType -->|"No"| Stateless["stateless_forward()\nOptional padding mask"]
    
    Stateful --> Norm["norm(x)"]
    Stateless --> Norm
    
    Norm --> Unembed["unembed.unembed(x)"]
    Unembed --> Output["Output logits"]
    
    subgraph "stateful_forward()"
        S_Loop["For each block:"]
        S_Type{"Block type?"}
        S_Type -->|"Attention"| S_Attn["inference_params_dict['mha']"]
        S_Type -->|"Hyena"| S_Hyena["inference_params_dict['hyena']"]
        S_Block["block(x, inference_params)"]
        S_Attn --> S_Block
        S_Hyena --> S_Block
    end
    
    subgraph "stateless_forward()"
        SL_Mask{"padding_mask?"}
        SL_Mask -->|"Yes"| SL_Apply["x = x * padding_mask"]
        SL_Mask -->|"No"| SL_Loop
        SL_Apply --> SL_Loop
        SL_Loop["For each block:"]
        SL_Block["block(x, inference_params=None, padding_mask)"]
        SL_Loop --> SL_Block
    end
```

Sources: [stripedhyena/model.py:358-370](), [stripedhyena/model.py:373-379](), [stripedhyena/model.py:381-387]()

## Inference Parameters and Caching

For efficient inference, the `AttentionBlock` uses a caching mechanism through the `InferenceParams` class. When initializing inference parameters for StripedHyena, the model creates specific parameter objects for attention and Hyena blocks:

```mermaid
flowchart TD
    Init["initialize_inference_params()"] --> ParamsDict["inference_params_dict"]
    ParamsDict --> MHA["'mha': InferenceParams(\nmax_seqlen,\nmax_batch_size,\nseqlen_offset)"]
    ParamsDict --> Hyena["'hyena': RecurrentInferenceParams(\nfir_filter_length,\nstate_dim,\nseqlen_offset)"]
```

Sources: [stripedhyena/model.py:389-402]()

During attention-based inference, the `InferenceParams` object maintains KV caches to avoid redundant computation of key and value matrices for previously processed tokens.

## Performance Considerations

The attention mechanism in StripedHyena includes several optimizations:

1. **Flash Attention Integration**: Leverages the highly optimized Flash Attention v2 implementation when available.

2. **Data Type Control**: Uses configurable precision with separate control for different components:
   - `attn_block_dtype` for attention blocks (default: `torch.bfloat16`)
   - `mlp_dtype` for MLP components (default: `torch.bfloat16`)

3. **Caching Strategies**: Uses KV caching for efficient autoregressive inference.

4. **Interpolated RoPE**: Enables extending effective context length through RoPE scaling.

Sources: [stripedhyena/model.py:33-34](), [stripedhyena/model.py:48-49](), [stripedhyena/model.py:63]()

---

# Page: Hyena Filters

# Hyena Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stripedhyena/engine.py](stripedhyena/engine.py)
- [stripedhyena/model.py](stripedhyena/model.py)

</details>



## Purpose and Scope

This document explains the Hyena filter architecture used in the StripedHyena model. Hyena filters are a key component that enables the model to process long sequences efficiently by combining short-range and long-range filters. This page covers the structure of these filters, their implementation details, and how they process sequences during both training and inference.

For information about the overall model architecture that integrates these filters, see [Model Architecture](#2). For details on attention mechanisms that work alongside Hyena filters, see [Attention Mechanisms](#2.1).

## Overview of Hyena Filters

Hyena filters represent an alternative to traditional attention mechanisms for capturing long-range dependencies in sequences. The StripedHyena model uses a hybrid approach, combining both attention and Hyena filters in different layers.

```mermaid
flowchart TD
    subgraph "StripedHyena Model"
        Input["Input Tokens"] --> Embedding["Embedding Layer"]
        Embedding --> Blocks["Layer Stack"]
        Blocks --> Norm["Final Normalization"]
        Norm --> Unembed["Unembedding Layer"]
        Unembed --> Output["Output Logits"]
    end

    subgraph "Layer Stack Detail"
        B1["Layer 1 (Attention)"] --> B2["Layer 2 (Hyena)"]
        B2 --> B3["Layer 3 (Attention)"]
        B3 --> B4["..."]
    end

    subgraph "Hyena Layer Structure"
        H1["Input"] --> H2["Layer Normalization"]
        H2 --> H3["Projections (Linear)"]
        H3 --> H4["ParallelHyenaFilter"]
        H4 --> H5["Output Projection"] 
        H5 --> H6["Residual Connection"]
        H6 --> H7["MLP Block"]
        H7 --> H8["Output"]
    end

    Blocks --- B1
    B2 --- H1
```

Sources: [stripedhyena/model.py:277-321](), [stripedhyena/model.py:336-388]()

## Hyena Filter Architecture

Hyena filters in StripedHyena are implemented as a combination of two types of filters:

1. **Short Filter (FIR)**: A Finite Impulse Response filter that captures local patterns
2. **Long Filter (IIR)**: An Infinite Impulse Response filter that captures long-range dependencies

```mermaid
flowchart TB
    Input["Input Sequence"] --> Proj["Projections (x1, x2, v)"]
    
    subgraph "ParallelHyenaFilter"
        Proj --> FIR["Short Filter (FIR)"]
        FIR --> Split["Split Projections"]
        Split --> x2["x2 Gate"]
        Split --> x1["x1"]
        Split --> v["v Value"]
        
        x1 --> Mult1["×"]
        v --> Mult1
        
        Mult1 --> IIR["Long Filter (IIR)"]
        IIR --> Add["+ D (bias)"]
        Add --> Mult2["×"]
        x2 --> Mult2
    end
    
    Mult2 --> Output["Output Sequence"]
```

Sources: [stripedhyena/model.py:85-275](), [stripedhyena/engine.py:65-109](), [stripedhyena/engine.py:111-225]()

### Filter Components

The Hyena filter consists of several key components:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| Short Filter Weight | Convolutional kernel for the FIR filter | `short_filter_weight` parameter |
| Short Filter Bias | Bias term for the FIR filter | `short_filter_bias` parameter |
| D | Additive bias for the IIR filter output | Parameter tensor of size `hidden_size` |
| Poles | Complex-valued parameters controlling the IIR filter behavior | Parameter tensor with real and imaginary parts |
| Residues | Complex-valued parameters defining the strength of each pole | Parameter tensor with real and imaginary parts |

Sources: [stripedhyena/model.py:102-114](), [stripedhyena/model.py:145-153]()

## Processing Modes

The Hyena filters support two processing modes:

### Parallel Processing

This mode is used during training and batch inference, where all tokens in a sequence are processed simultaneously.

```mermaid
sequenceDiagram
    participant Input as "Input Sequence"
    participant FIR as "FIR Filter"
    participant Split as "Split Projections"
    participant IIR as "IIR Filter"
    participant Gate as "Gating Mechanism"
    participant Output as "Output Sequence"
    
    Input->>FIR: Entire sequence
    FIR->>Split: z_pre
    Split->>Split: Split into x1, x2, v
    Split->>IIR: x1 * v
    IIR->>Gate: y (filtered sequence)
    Split->>Gate: x2
    Gate->>Output: y * x2
```

Sources: [stripedhyena/model.py:163-215](), [stripedhyena/engine.py:65-109](), [stripedhyena/engine.py:111-225]()

### Sequential Processing

This mode is used during step-by-step text generation, where a single token is processed at a time while maintaining state.

```mermaid
flowchart LR
    Input["New Token"] --> FIR["step_fir"]
    FIRState["FIR State"] --> FIR
    FIR --> NewFIRState["Updated FIR State"]
    FIR --> Split["Split x1, x2, v"]
    
    Split --> IIR["step_iir"]
    IIRState["IIR State"] --> IIR
    IIR --> NewIIRState["Updated IIR State"]
    IIR --> Output["Output Token"]
    
    NewFIRState --> CacheFIR["Cache FIR State"]
    NewIIRState --> CacheIIR["Cache IIR State"]
```

Sources: [stripedhyena/model.py:217-251](), [stripedhyena/engine.py:227-241](), [stripedhyena/engine.py:243-261]()

## Filter Computation

### FIR Filter

The FIR (Finite Impulse Response) filter is implemented as a depthwise convolution, which processes each channel independently using the same kernel.

```mermaid
flowchart LR
    subgraph "FIR Filter"
        Input["Input u"] --> Reshape["Reshape for Conv1D"]
        Reshape --> Conv["Convolution with weight"]
        Conv --> Bias["Add bias"]
        Bias --> Output["Output z_pre"]
    end
    
    subgraph "FIR State Management"
        Output --> ExtractState["Extract last values"]
        ExtractState --> CacheState["Cache state for next step"]
    end
```

Sources: [stripedhyena/engine.py:65-109](), [stripedhyena/engine.py:227-241]()

### IIR Filter

The IIR (Infinite Impulse Response) filter is implemented as a state-space model with poles and residues in modal form. This allows efficient computation through:

1. Direct time-domain recurrence for sequential processing
2. FFT-based computation for parallel processing

```mermaid
flowchart TD
    subgraph "IIR Filter"
        Input["Input x1v"] --> Mode{"Processing Mode?"}
        
        Mode -->|"Parallel"| FFT["FFT of Input"]
        FFT --> Multiply["Multiply with Filter Response"]
        Multiply --> IFFT["Inverse FFT"]
        IFFT --> AddBias["Add bias (D term)"]
        
        Mode -->|"Sequential"| StateUpdate["Update State with Poles"]
        StateUpdate --> WeightedSum["Weighted Sum with Residues"]
        WeightedSum --> AddBias2["Add bias (D term)"]
    end
    
    AddBias --> Gate["Multiply with Gate (x2)"]
    AddBias2 --> Gate
    Gate --> Output["Output y"]
```

Sources: [stripedhyena/engine.py:111-225](), [stripedhyena/engine.py:243-261](), [stripedhyena/model.py:266-274]()

## Prefill Mechanisms

During generation, the model needs to efficiently handle the transition from processing the initial prompt (prefill phase) to generating tokens one by one (decode phase). The Hyena filters support several prefill mechanisms:

### Direct Recurrence

This approach computes the IIR state via explicit recurrence through the sequence. It's the most memory-efficient method but can be slower for long sequences.

```mermaid
flowchart TD
    Input["Input Sequence x1v"] --> InitState["Initialize State = 0"]
    InitState --> Loop["For each position i in sequence"]
    
    Loop --> UpdateState["Update State with Poles"]
    UpdateState --> ComputeOutput["Compute Output with Residues"]
    ComputeOutput --> NextIter["Next i"]
    NextIter --> |"i < L"| Loop
    NextIter --> |"i = L"| FinalState["Final State"]
    FinalState --> CacheState["Cache State for Decoding"]
```

Sources: [stripedhyena/engine.py:267-300]()

### Modal FFT

This approach uses FFT to compute the IIR state more efficiently for long sequences, trading off memory for speed.

```mermaid
flowchart LR
    Input["Input Sequence"] --> FFT["FFT of Input"]
    Poles["Poles"] --> PoleResponse["Compute Pole Response"]
    PoleResponse --> FFT_Poles["FFT of Pole Response"]
    
    FFT --> Multiply["Multiply in Frequency Domain"]
    FFT_Poles --> Multiply
    
    Multiply --> IFFT["Inverse FFT"]
    IFFT --> ExtractState["Extract Final State"]
    ExtractState --> CacheState["Cache State for Decoding"]
```

Sources: [stripedhyena/engine.py:321-374]()

## Optimization Techniques

StripedHyena implements several optimization techniques for the Hyena filters:

1. **FlashFFTConv**: Optional fast implementation of FFT-based convolution
2. **FlashDepthwiseConv1d**: Optional fast implementation of depthwise convolution for the FIR filter
3. **Long FIR Threshold**: Option to use direct convolution for IIR filters up to a certain length for performance

Sources: [stripedhyena/model.py:123-136](), [stripedhyena/model.py:139-141]()

## Integration with the Model

Hyena filters are integrated into the StripedHyena model through the `ParallelGatedConvBlock` class. This block includes:

1. Layer normalization before the filter
2. Projections to create the inputs for the filter
3. The ParallelHyenaFilter itself
4. Output projection and residual connection
5. Additional MLP layer after the filter output

```mermaid
flowchart TD
    Input["Input Sequence"] --> PreNorm["Pre-Normalization"]
    PreNorm --> Proj["Projections (3x hidden_size)"]
    Proj --> HyenaFilter["ParallelHyenaFilter"]
    HyenaFilter --> OutProj["Output Projection"]
    OutProj --> Add["+ Input (Residual)"]
    Add --> PostNorm["Post-Normalization"]
    PostNorm --> MLP["Gated MLP"]
    MLP --> Add2["+ Previous (Residual)"]
    Add2 --> Output["Output Sequence"]
```

Sources: [stripedhyena/model.py:277-321]()

## Inference and Caching

During inference, the Hyena filters maintain two types of state:

1. **FIR State**: The last `short_filter_length - 1` input values
2. **IIR State**: The internal state of the IIR filter, based on poles and residues

These states are managed by the `RecurrentInferenceParams` class, which provides dictionaries to store and update these states during generation.

Sources: [stripedhyena/model.py:217-251](), [stripedhyena/model.py:396-401]()

---

# Page: Core Building Blocks

# Core Building Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stripedhyena/layers.py](stripedhyena/layers.py)
- [test/test_numerics.py](test/test_numerics.py)

</details>



This document describes the fundamental components that serve as building blocks for the StripedHyena model architecture. We cover layer normalization, parallel gated MLPs, and embedding layers that are combined to form the complete neural network. For information about attention mechanisms, see [Attention Mechanisms](#2.1), and for details on Hyena Filters, see [Hyena Filters](#2.2).

## Overview of Core Components

StripedHyena's architecture relies on several essential building blocks that provide the foundation for its hybrid design combining attention and convolutional approaches.

```mermaid
flowchart TD
    subgraph "StripedHyena Core Building Blocks"
        A["Embedding Layer"] --> B["Layer Stack"]
        B --> C["Unembedding Layer"]
        
        subgraph "Layer Stack Components"
            D["RMSNorm"] 
            E["ParallelGatedMLP"]
            F["Embedding Operations"]
        end
        
        B --- D
        B --- E
        A --- F
        C --- F
    end
```

Sources: [stripedhyena/layers.py:1-147]()

## RMSNorm

Root Mean Square Normalization (RMSNorm) is a variant of layer normalization that normalizes by the root mean square of activations rather than using both mean and variance. This results in more stable training and generally better performance.

```mermaid
flowchart LR
    A["Input Tensor x"] --> B["Square Each Element"]
    B --> C["Mean Across Features"]
    C --> D["Square Root"]
    D --> E["Divide Input by RMS"]
    E --> F["Apply Learnable Scale"]
    F --> G["Normalized Output"]
```

StripedHyena implements RMSNorm with an optional Flash RMSNorm optimization for better performance on GPU hardware.

### Implementation Details

The RMSNorm implementation has two variants:
1. Standard implementation that computes normalization directly
2. Flash optimized implementation using `flash_attn.ops.rms_norm`

```
RMSNorm(x) = scale * x / (RMS(x) + eps)
```

where:
- RMS(x) = sqrt(mean(x²))
- scale is a learnable parameter
- eps is a small constant for numerical stability

Sources: [stripedhyena/layers.py:14-34](), [test/test_numerics.py:31-51]()

## ParallelGatedMLP

The ParallelGatedMLP is a feed-forward neural network component that uses a gating mechanism to control information flow. This architecture is used in both attention blocks and parallel gated convolution blocks.

```mermaid
flowchart LR
    A["Input z"] --> B["Linear 1 (hidden_size → inner_size)"]
    A --> C["Linear 2 (hidden_size → inner_size)"]
    B --> D["Activation (SiLU/GELU)"]
    D --> F["Multiply"]
    C --> F
    F --> G["Linear 3 (inner_size → hidden_size)"]
    G --> H["Output"]
```

### Implementation Details

The ParallelGatedMLP consists of three linear layers:
- Two parallel projection layers that transform the input from hidden_size to inner_size
- One final projection layer that transforms back to hidden_size

The key feature is the gating mechanism: the output of one projection path is passed through an activation function (SiLU/GELU) and then multiplied element-wise with the output of the second projection path.

The inner size is typically calculated as:
```
inner_size = int(2 * hidden_size * 4/3)
```

This is then rounded up to a multiple of `inner_size_multiple_of` (typically 64) for optimal hardware utilization.

Sources: [stripedhyena/layers.py:36-79]()

## Embedding Layers

The embedding layers are responsible for converting token IDs to vector representations and vice versa. StripedHyena provides two embedding implementations:

1. **Standard Embedding**: A basic implementation for single-device training and inference
2. **VocabParallelEmbedding**: A distributed implementation that partitions the vocabulary across multiple devices for parallel processing

```mermaid
flowchart TD
    subgraph "Embedding Process"
        A["Input Token IDs"] --> B["Embedding Layer"]
        B --> C["Token Embeddings"]
        
        D["Hidden States"] --> E["Unembed (Weight Transpose)"]
        E --> F["Logits Over Vocabulary"]
    end
    
    subgraph "VocabParallelEmbedding Process"
        G["Input Token IDs"] --> H["Partition by Rank"]
        H --> I["Local Embedding"]
        I --> J["AllReduce Across Devices"]
        J --> K["Final Embeddings"]
    end
```

### Standard Embedding

The standard `Embedding` class provides basic embedding functionality:
- Converting input token IDs to embeddings via the `embed` method
- Converting hidden states back to vocabulary logits via the `unembed` method (which performs a dot product with the transposed embedding weights)

### Vocabulary-Parallel Embedding

The `VocabParallelEmbedding` class distributes the embedding table across multiple GPUs:
- Each device stores only a slice of the full vocabulary embedding matrix
- During the forward pass, it masks out tokens outside its assigned range and embeds only its portion
- Results are combined using an AllReduce operation across the process group
- This approach reduces memory requirements per device for models with large vocabularies

Sources: [stripedhyena/layers.py:82-146]()

## Integration Within Model Architecture

These building blocks are combined in a specific way to form the StripedHyena architecture:

```mermaid
flowchart TD
    A["Input Tokens"] --> B["Embedding Layer"]
    B --> C["Layer Stack"]
    
    subgraph "Layer Stack (N Layers)"
        C --> D["RMSNorm"]
        D --> E["AttentionBlock"]
        E --> F["RMSNorm"]
        F --> G["ParallelGatedConvBlock"]
        
        subgraph "AttentionBlock"
            E1["Rotary Attention"] --> E2["ParallelGatedMLP"]
        end
        
        subgraph "ParallelGatedConvBlock"
            G1["Hyena Filters"] --> G2["ParallelGatedMLP"]
        end
    end
    
    G --> H["RMSNorm"]
    H --> I["Unembedding Layer"]
    I --> J["Output Logits"]
```

### Key Architectural Patterns

1. **Layernorm-first Architecture**: RMSNorm is applied before each specialized block (attention and convolution), rather than after, which has been shown to improve training stability.

2. **Parallel Processing**: Both the AttentionBlock and ParallelGatedConvBlock use a parallel structure where specialized processing (attention or convolution) is followed by a ParallelGatedMLP.

3. **Shared Parameters**: The embedding weights are shared between the input embedding and output unembedding layers, reducing the total parameter count.

Sources: [stripedhyena/layers.py:1-147]()

## Numerical Considerations

The StripedHyena model is designed to work with mixed precision training, primarily using bfloat16 for computation efficiency while maintaining numerical stability. The core building blocks have been tested for numerical stability:

- RMSNorm is carefully implemented to avoid numerical instability when working with low-precision formats
- The ParallelGatedMLP uses an activation function (SiLU/GELU) that works well with bfloat16
- Tests validate that the components maintain correct behavior across batch sizes and precision formats

Sources: [test/test_numerics.py:1-51]()

---

# Page: Text Generation

# Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generate.py](generate.py)
- [generate_transformers.py](generate_transformers.py)

</details>



This page provides an overview of text generation capabilities in the StripedHyena model. It explains the text generation interfaces available in the codebase, covering both the native StripedHyena API and HuggingFace integration. For details about the model architecture itself, see [Model Architecture](#2).

## Text Generation Overview

StripedHyena provides two main interfaces for text generation:

1. **Native generation API** - A dedicated generator implementation in the StripedHyena codebase
2. **HuggingFace integration** - Support for using the model through the HuggingFace Transformers library

Both approaches follow the standard autoregressive text generation paradigm where tokens are generated one by one, but they differ in their implementation details and available options.

### Generation Pipeline

The text generation process follows this general flow:

```mermaid
flowchart TD
    A["User Prompt"] --> B["Tokenization"]
    B --> C["Model Initialization"]
    C --> D["Generation Loop"]
    
    subgraph "Generation Loop"
        D1["Forward Pass"] --> D2["Sampling"]
        D2 --> D3["Token Selection"]
        D3 --> D4["Append to Context"]
        D4 --> D5["Check Stopping Criteria"]
        D5 -->|"Continue"| D1
        D5 -->|"Stop"| E
    end
    
    D --> E["Detokenization"]
    E --> F["Generated Text"]
```

Sources: [generate.py:50-61](), [generate_transformers.py:36-51]()

## Native Generation API

The native generation API is implemented through the `Generator` class, which wraps the StripedHyena model and provides a simple interface for generating text.

### Generator Class Structure

```mermaid
classDiagram
    class Generator {
        +StripedHyena model
        +HFAutoTokenizer tokenizer
        +float temperature
        +int top_k
        +float top_p
        +generate()
    }
    
    Generator --> StripedHyena : uses
    Generator --> HFAutoTokenizer : uses
    Generator --> "sample" : calls for token selection
```

Sources: [generate.py:52-60]()

### Usage Example

The native generation API is used in the `generate.py` script, which serves as a command-line interface for text generation. It loads a model configuration and checkpoint, initializes the tokenizer and model, and then uses the `Generator` to generate text based on a prompt.

The script supports several parameters:

- `config_path` - Path to the model configuration file
- `checkpoint_path` - Path to the model checkpoint
- `num_tokens` - Number of tokens to generate
- `prompt_file` - File containing the input prompt
- `cached_generation` - Whether to use KV and Hyena caching to speed up generation

Example workflow:

```mermaid
flowchart LR
    A["Load Config"] --> B["Initialize Tokenizer"]
    B --> C["Initialize Model"]
    C --> D["Load Checkpoint"]
    D --> E["Load Prompt"]
    E --> F["Initialize Generator"]
    F --> G["Generate Text"]
    
    subgraph "Generator Configuration"
        F1["top_k=1"]
        F2["top_p=1"]
        F3["temperature=1"]
    end
    
    F --> F1
    F --> F2
    F --> F3
```

Sources: [generate.py:33-61]()

### Cached Generation

The native API supports cached generation, which uses KV caching and Hyena caching to speed up the generation process. This is particularly useful for generating long sequences, as it avoids recomputing the hidden states for the entire sequence at each step.

```mermaid
flowchart TD
    A["Input Prompt"] --> B["Initial Forward Pass"]
    
    B --> C["Cache KV States"]
    B --> D["Cache Hyena States"]
    
    C --> E["Subsequent Token Generations"]
    D --> E
    
    E -->|"New Token"| F["Update Caches"]
    F --> E
```

Sources: [generate.py:53-57]()

## HuggingFace Integration

StripedHyena also provides integration with the HuggingFace Transformers library, allowing users to leverage the familiar HuggingFace API for text generation.

### Integration Structure

```mermaid
flowchart TD
    A["AutoModelForCausalLM.from_pretrained()"] --> B["StripedHyena Model"]
    C["AutoTokenizer.from_pretrained()"] --> D["Tokenizer"]
    
    B --> E["model.generate()"]
    D --> E
    
    E --> F["Generated Text"]
    
    subgraph "HuggingFace Interface"
        A
        C
        E
    end
    
    subgraph "StripedHyena Implementation"
        B
        D
    end
```

Sources: [generate_transformers.py:10-25](), [generate_transformers.py:36-51]()

### Usage Example

The HuggingFace integration is used in the `generate_transformers.py` script, which provides a command-line interface for text generation using the HuggingFace API.

Example workflow:

```mermaid
flowchart LR
    A["Load Tokenizer"] --> B["Load Config"]
    B --> C["Load Model"]
    C --> D["Read Prompt"]
    D --> E["Tokenize Prompt"]
    E --> F["Generate Text"]
    F --> G["Stream Output"]
```

Sources: [generate_transformers.py:9-51]()

## Generation Parameters

Both the native API and HuggingFace integration support various parameters to control the generation process:

| Parameter | Description | Native API | HuggingFace |
|-----------|-------------|------------|-------------|
| `temperature` | Controls randomness in sampling | ✓ | ✓ |
| `top_k` | Limit sampling to top k tokens | ✓ | ✓ |
| `top_p` | Nucleus sampling threshold | ✓ | ✓ |
| `num_tokens`/`max_new_tokens` | Maximum tokens to generate | ✓ | ✓ |
| `repetition_penalty` | Penalizes repeated tokens | ✗ | ✓ |
| `penalty_alpha` | Controls penalty for frequency and presence | ✗ | ✓ |
| `cached_generation` | Uses KV and Hyena caching | ✓ | ✓ (via `use_cache`) |

Sources: [generate.py:52-61](), [generate_transformers.py:40-50]()

## Sampling Strategies

Token sampling is a critical part of the generation process. StripedHyena supports several sampling strategies:

```mermaid
flowchart TD
    A["Model Logits"] --> B["Temperature Scaling"]
    B --> C["Top-k Filtering"]
    C --> D["Top-p Filtering"]
    D --> E["Multinomial Sampling"]
    E --> F["Selected Token"]
```

- **Temperature scaling**: Divides logits by temperature value to control randomness
- **Top-k filtering**: Keeps only the top k most likely tokens
- **Top-p filtering**: Keeps minimal set of tokens whose cumulative probability exceeds p
- **Multinomial sampling**: Samples from the resulting probability distribution

Sources: [generate.py:52](), [generate_transformers.py:42-47]()

## Performance Considerations

When generating text with StripedHyena, several factors can affect performance:

1. **Cached generation**: Enabling cached generation in the native API or `use_cache` in the HuggingFace integration can significantly speed up generation, especially for long sequences.

2. **Precision**: The native API uses bfloat16 precision for most model parameters while maintaining full precision for critical components (poles and residues).

3. **Device placement**: Both APIs support running the model on GPU for faster generation.

4. **Sequence length**: The maximum sequence length (`max_seqlen` in native API) can affect memory usage and generation speed.

Sources: [generate.py:45](), [generate.py:60]()

---

# Page: Generation Pipeline

# Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generate.py](generate.py)
- [stripedhyena/generation.py](stripedhyena/generation.py)
- [stripedhyena/sample.py](stripedhyena/sample.py)

</details>



## Purpose and Scope

This document details the text generation pipeline in StripedHyena, explaining how the model generates text step-by-step from initialization to final output. The pipeline covers tokenization, model inference, token sampling, and detokenization processes. For information about HuggingFace integration, see [HuggingFace Integration](#3.2). For details about the inference engine's prefill mechanisms, see [Prefill Mechanisms](#4.1).

## Generation Overview

The StripedHyena text generation pipeline provides a streamlined process for generating text completions given a prompt. It incorporates efficient caching mechanisms, customizable sampling strategies, and integration with the model's hybrid architecture of attention and Hyena filters.

```mermaid
flowchart TD
    subgraph "Initialization"
        A["Load Config"] --> B["Initialize Model"]
        A --> C["Initialize Tokenizer"]
        B --> D["Setup Generator"]
        C --> D
    end
    
    subgraph "Generation Process"
        D --> E["Tokenize Prompt"]
        E --> F["Initialize Inference Parameters"]
        F --> G["Generation Loop"]
        G --> H["Detokenize Output"]
    end
    
    subgraph "Generation Loop"
        I["Forward Pass"] --> J["Get Logits"]
        J --> K["Sample Next Token"]
        K --> L["Append to Sequence"]
        L --> M{"Stop Condition?"}
        M -->|"No"| I
        M -->|"Yes"| N["Return Generated Tokens"]
    end
    
    G --- I
```

Sources: [generate.py:32-61](), [stripedhyena/generation.py:14-21]()

## Entry Points and Setup

The generation pipeline can be initiated through the command-line interface in `generate.py` or programmatically through the `Generator` class. The setup process involves:

1. Loading configuration from a YAML file
2. Initializing the StripedHyena model
3. Loading model weights from a checkpoint (if provided)
4. Converting the model to bfloat16 precision (except for poles and residues)
5. Creating a Generator instance with the model and tokenizer

```mermaid
classDiagram
    class Generator {
        +model
        +tokenizer
        +top_k
        +top_p
        +temperature
        +untils
        +__init__(model, tokenizer, top_k, top_p, temperature)
        +generate(device, input_string, input_ids, num_tokens, cached_generation, print_generation, verbose, skip_special_tokens, stop_at_eos, max_seqlen)
    }
    
    class StripedHyena {
        +initialize_inference_params()
        +forward(x, inference_params_dict)
    }
    
    class HFAutoTokenizer {
        +tokenize(text)
        +detokenize_batch(ids, skip_special_tokens)
    }
    
    Generator --> StripedHyena : uses
    Generator --> HFAutoTokenizer : uses
```

Sources: [generate.py:17-52](), [stripedhyena/generation.py:14-21]()

## Generation Process

### Initialization

Before generation begins, several preparatory steps take place:

1. The input prompt is tokenized or input tokens are used directly
2. Memory is allocated for storing generated tokens and scores
3. For cached generation, inference parameters are initialized
4. Sequence length constraints are applied if specified

```python
# Initialization pseudocode
tokenized_input = tokenizer.tokenize(input_string)
generation = torch.empty([batch_size, num_tokens], dtype=torch.long)
scores = torch.empty([batch_size, num_tokens, vocab_size], dtype=torch.float)
inference_params = model.initialize_inference_params() if cached_generation else None
```

Sources: [stripedhyena/generation.py:42-83]()

### Generation Loop

The core of the generation pipeline is a loop that generates tokens one by one:

1. For each position in the sequence:
   - Determine if in prefill or decoding mode
   - Update sequence length offsets for cached generation
   - Perform forward pass through the model
   - Extract logits for the last position
   - Sample the next token based on the logits
   - Append the new token to the sequence or replace input with just the new token
   - Check for stopping conditions

```mermaid
flowchart TD
    A["Start Generation Loop"] --> B{"Cached Generation?"}
    
    B -->|"Yes & Not First Token"| C["Process Only Last Token\nUpdate Sequence Offsets"]
    B -->|"No or First Token"| D["Process Full Sequence"]
    
    C --> E["Forward Pass"]
    D --> E
    
    E --> F["Extract Last Position Logits"]
    F --> G["Sample Next Token"]
    G --> H["Store Token & Scores"]
    
    H --> I{"Cached Generation?"}
    I -->|"Yes"| J["Replace input with new token"]
    I -->|"No"| K["Append new token to input"]
    
    J --> L{"More Tokens to Generate?"}
    K --> L
    
    L -->|"Yes"| A
    L -->|"No"| M["End Generation Loop"]
```

Sources: [stripedhyena/generation.py:94-141]()

### Forward Pass and Token Sampling

During each iteration of the generation loop, the model performs a forward pass and samples the next token:

1. Forward pass:
   - The model processes the input sequence and returns logits
   - For cached generation, the inference parameters are updated
   - The last position's logits are extracted for sampling

2. Token sampling:
   - The `sample` function applies temperature scaling if specified
   - Top-k filtering selects the k most probable tokens
   - Top-p (nucleus) filtering removes tokens below a cumulative probability threshold
   - Multinomial sampling selects the next token from the filtered distribution
   - For greedy decoding (top_k=1), simply use argmax

```mermaid
flowchart LR
    subgraph "Model Forward Pass"
        A["Input Sequence"] --> B["StripedHyena Model"]
        B --> C["Output Logits"]
    end
    
    subgraph "Sampling Process"
        C --> D["Apply Temperature"]
        D --> E{"Top-k > 1?"}
        E -->|"Yes"| F["Top-k Filtering"]
        E -->|"No"| G["Greedy (Argmax)"]
        F --> H{"Top-p > 0?"}
        H -->|"Yes"| I["Top-p Filtering"]
        H -->|"No"| J["Multinomial Sampling"]
        I --> J
        J --> K["Selected Token"]
        G --> K
    end
```

Sources: [stripedhyena/generation.py:109-123](), [stripedhyena/sample.py:30-59]()

### Cached Generation

StripedHyena supports cached generation to improve efficiency:

1. Initial prefill processes the entire prompt
2. Subsequent steps only process the last token
3. Sequence length offsets are maintained for both attention and Hyena components
4. KV caching in attention and state caching in Hyena filters reduce computational overhead

The difference between cached and non-cached generation:

| Cached Generation | Non-cached Generation |
|-------------------|----------------------|
| Processes only the last token after prefill | Processes entire sequence each step |
| Maintains sequence length offsets | No offset tracking |
| Uses KV and Hyena state caching | No caching |
| More memory-efficient for long sequences | More computationally intensive |
| Lower latency for token-by-token generation | Higher latency for each new token |

Sources: [stripedhyena/generation.py:78-83](), [stripedhyena/generation.py:95-108]()

## Sampling Strategies

StripedHyena supports several sampling strategies to control the diversity and quality of generated text:

### Top-K Sampling

Top-K sampling restricts token selection to the k most probable tokens:

```python
# Pseudocode for Top-K sampling
if top_k > 0:
    top_k = min(top_k, logits.size(-1))
    logits_top, indices = torch.topk(logits, top_k, dim=-1)
    # Select from top-k tokens only
```

Sources: [stripedhyena/sample.py:6-9](), [stripedhyena/sample.py:44-54]()

### Top-P (Nucleus) Sampling

Top-P sampling selects from tokens whose cumulative probability exceeds a threshold p:

```python
# Pseudocode for Top-P sampling
sorted_logits, sorted_indices = torch.sort(logits, descending=False)
cumulative_probs = sorted_logits.softmax(dim=-1).cumsum(dim=-1)
sorted_indices_to_remove = cumulative_probs <= (1 - top_p)
indices_to_remove = sorted_indices_to_remove.scatter(1, sorted_indices, sorted_indices_to_remove)
logits.masked_fill_(indices_to_remove, float("-inf"))
```

Sources: [stripedhyena/sample.py:14-26](), [stripedhyena/sample.py:48-58]()

### Temperature Scaling

Temperature controls randomness in sampling:
- Higher temperature (>1.0) increases diversity but may reduce coherence
- Lower temperature (<1.0) makes sampling more deterministic
- Temperature of 1.0 leaves probabilities unchanged

Sources: [stripedhyena/sample.py:47-48](), [stripedhyena/sample.py:57]()

## Complete Generation Flow

```mermaid
flowchart TD
    A["CLI Arguments/Config"] --> B["Load Model & Tokenizer"]
    B --> C["Create Generator\nwith Sampling Parameters"]
    C --> D["Tokenize Input Prompt"]
    D --> E["Initialize Generation Buffers"]
    
    E --> F{"Cached Generation?"}
    F -->|"Yes"| G["Initialize Inference Params"]
    F -->|"No"| H["No Caching"]
    
    G --> I["Start Generation Loop"]
    H --> I
    
    I --> J{"Token Index < Num Tokens?"}
    J -->|"No"| Q["Detokenize Output"]
    
    J -->|"Yes"| K{"Cached & Not First Token?"}
    K -->|"Yes"| L["Process Last Token Only\nUpdate Offsets"]
    K -->|"No"| M["Process Full Sequence"]
    
    L --> N["Model Forward Pass"]
    M --> N
    
    N --> O["Sample Next Token"]
    O --> P["Append Token & Update"]
    P --> J
    
    Q --> R["Return Generated Text"]
```

Sources: [generate.py:17-61](), [stripedhyena/generation.py:23-158]()

## Usage Example

The generation pipeline can be used from the command line via `generate.py`:

```bash
python generate.py --config_path path/to/config.yaml --checkpoint_path path/to/checkpoint --num_tokens 100 --prompt_file prompt.txt --cached_generation
```

Or programmatically via the `Generator` class:

```python
# Pseudocode for programmatic usage
model = StripedHyena(config)
tokenizer = HFAutoTokenizer(config.vocab_file)
generator = Generator(model, tokenizer, top_k=50, top_p=0.9, temperature=0.7)
generated_tokens, scores = generator.generate(
    device=device,
    input_string="Your prompt here",
    num_tokens=100,
    cached_generation=True,
    verbose=True
)
```

Sources: [generate.py:17-61](), [stripedhyena/generation.py:14-21]()

---

# Page: HuggingFace Integration

# HuggingFace Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [configs/7b-sh-32k-v1.yml](configs/7b-sh-32k-v1.yml)
- [generate_transformers.py](generate_transformers.py)

</details>



## Purpose and Scope

This document explains how StripedHyena models integrate with the HuggingFace Transformers library. It describes how to load, configure, and use StripedHyena models through HuggingFace interfaces for text generation tasks. For information about the core model architecture, see [Model Architecture](#2).

## Available Models

StripedHyena provides two main models on the HuggingFace Hub:

| Model Type | Model ID | Description |
|------------|----------|-------------|
| Base model | `togethercomputer/StripedHyena-Hessian-7B` | The foundation model with 7B parameters |
| Chat model | `togethercomputer/StripedHyena-Nous-7B` | Fine-tuned for chat applications |

The chat model uses this prompt format: `### Instruction:\n{prompt}\n\n### Response:\n{response}`

Sources: [README.md:88-91]()

## Integration Architecture

The following diagram illustrates how StripedHyena integrates with HuggingFace's Transformers ecosystem:

```mermaid
graph TD
    A["User Application"] --> B["generate_transformers.py"]
    B --> C["AutoTokenizer.from_pretrained()"]
    B --> D["AutoModelForCausalLM.from_pretrained()"]
    B --> E["AutoConfig.from_pretrained()"]
    C --> F["StripedHyena Tokenizer"]
    D --> G["StripedHyenaForCausalLM"]
    E --> H["StripedHyenaConfig"]
    G --> I["AttentionBlock/ParallelGatedConvBlock"]
    F --> J["tokenizer.__call__()/tokenizer.decode()"]
```

This integration allows StripedHyena models to be used with the standard HuggingFace pipeline for text generation while preserving its unique hybrid architecture of attention and Hyena blocks.

Sources: [generate_transformers.py:10-25]()

## Text Generation Process Flow

The following diagram shows the process flow when generating text with StripedHyena through the HuggingFace interface:

```mermaid
sequenceDiagram
    participant User
    participant Script as "generate_transformers.py"
    participant Tokenizer as "AutoTokenizer"
    participant Config as "AutoConfig"
    participant Model as "AutoModelForCausalLM"
    participant Streamer as "TextStreamer"
    
    User->>Script: Call with --model-name and parameters
    Script->>Tokenizer: from_pretrained(model_name)
    Note over Tokenizer: Sets pad_token = eos_token
    Script->>Config: from_pretrained(model_name)
    Note over Config: Sets use_cache = True
    Script->>Model: from_pretrained(model_name, config)
    
    User->>Script: Provide input text or file
    Script->>Tokenizer: tokenizer(prompt_text)
    Tokenizer->>Script: Return input_ids tensor
    
    Script->>Streamer: Initialize TextStreamer(tokenizer)
    Script->>Model: generate(input_ids, parameters, streamer)
    
    loop Generation Loop
        Model->>Model: Forward pass and token sampling
        Model->>Streamer: Stream each generated token
        Streamer->>User: Display tokens incrementally
    end
```

This diagram illustrates the end-to-end flow when using the `generate_transformers.py` script to generate text with a StripedHyena model.

Sources: [generate_transformers.py:9-51]()

## Using generate_transformers.py

StripedHyena provides a dedicated script for text generation via HuggingFace integration. This script simplifies the process of generating text with StripedHyena models.

Basic usage:

```bash
python generate_transformers.py --model-name togethercomputer/StripedHyena-Hessian-7B --input-file ./test_prompt.txt
```

When run without an input file, the script enters an interactive mode where you can provide prompts directly.

Sources: [generate_transformers.py:54-65](), [README.md:93-96]()

### Generation Parameters

The script supports the following generation parameters:

| Parameter | Description | Default | Code Reference |
|-----------|-------------|---------|---------------|
| `--model-name` | HuggingFace model ID (required) | - | [generate_transformers.py:56]() |
| `--max-new-tokens` | Maximum number of tokens to generate | 64 | [generate_transformers.py:57]() |
| `--input-file` | File containing the input prompt | None | [generate_transformers.py:58]() |
| `--temperature` | Controls randomness (lower = more deterministic) | None | [generate_transformers.py:59]() |
| `--repetition-penalty` | Penalizes repetition in generated text | None | [generate_transformers.py:60]() |
| `--top-k` | Limits sampling to top k most probable tokens | None | [generate_transformers.py:62]() |
| `--top-p` | Nucleus sampling parameter | None | [generate_transformers.py:63]() |
| `--penalty-alpha` | Parameter for contrastive search | None | [generate_transformers.py:61]() |

These parameters are passed to the model's `generate()` method, controlling various aspects of the text generation process.

Sources: [generate_transformers.py:40-51]()

## Implementation Components

The HuggingFace integration uses the following key components from the Transformers library:

```mermaid
classDiagram
    class generate_transformers {
        +main(args)
        +parse_arguments()
    }
    
    class AutoConfig {
        +from_pretrained(model_name)
        +use_cache
    }
    
    class AutoTokenizer {
        +from_pretrained(model_name)
        +pad_token
        +eos_token
        +__call__(text)
        +decode(tokens)
    }
    
    class AutoModelForCausalLM {
        +from_pretrained(model_name, config)
        +generate(input_ids, parameters)
    }
    
    class TextStreamer {
        +__init__(tokenizer)
        +put(token)
        +end()
    }
    
    generate_transformers --> AutoConfig : "creates"
    generate_transformers --> AutoTokenizer : "creates"
    generate_transformers --> AutoModelForCausalLM : "creates"
    generate_transformers --> TextStreamer : "creates"
    AutoModelForCausalLM --> TextStreamer : "uses"
```

This diagram shows the primary classes used in the HuggingFace integration and their relationships.

Sources: [generate_transformers.py:6-6](), [generate_transformers.py:11-25](), [generate_transformers.py:38-51]()

## Code Example

Complete example of loading and using a StripedHyena model through HuggingFace:

```python
import sys
import torch
from transformers import AutoConfig, AutoModelForCausalLM, AutoTokenizer, TextStreamer

# Load tokenizer
model_name = "togethercomputer/StripedHyena-Hessian-7B"
tokenizer = AutoTokenizer.from_pretrained(
    model_name,
    model_max_length=sys.maxsize,
    trust_remote_code=True,
)
tokenizer.pad_token = tokenizer.eos_token

# Load configuration and model
config = AutoConfig.from_pretrained(model_name, trust_remote_code=True)
config.use_cache = True
device = torch.device("cuda")
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    config=config,
    trust_remote_code=True,
).to(device)

# Tokenize input
prompt_text = "The striped hyena is "
input_ids = tokenizer(prompt_text, return_tensors="pt").input_ids.to(device)

# Generate with streaming
streamer = TextStreamer(tokenizer)
model.generate(
    input_ids,
    max_new_tokens=50,
    do_sample=True,
    temperature=0.7,
    streamer=streamer,
)
```

This example shows how to load a StripedHyena model using HuggingFace's Auto classes, tokenize input text, and generate output with streaming.

Sources: [generate_transformers.py:10-51]()

## Key Implementation Notes

1. **trust_remote_code=True**: This parameter is essential when loading StripedHyena models as they use custom model code.

2. **Tokenizer Configuration**: The tokenizer's pad token is set to the EOS token (`tokenizer.pad_token = tokenizer.eos_token`).

3. **Config Settings**: The configuration's `use_cache` parameter is set to `True` to enable efficient generation.

4. **Text Streaming**: The `TextStreamer` class is used to display generated text in real-time.

5. **Device Placement**: The model is explicitly moved to the desired device (CPU or CUDA) after loading.

Sources: [generate_transformers.py:11-25]()

---

# Page: Inference Engine

# Inference Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [configs/7b-sh-32k-v1.yml](configs/7b-sh-32k-v1.yml)
- [stripedhyena/engine.py](stripedhyena/engine.py)

</details>



The StripedHyena Inference Engine is a specialized component that handles efficient text generation by managing the computational flow through the model's hybrid architecture. This document provides a technical overview of the inference engine's architecture, processing methods, and optimization techniques.

For information about specific prefill mechanisms used in the inference engine, see [Prefill Mechanisms](#4.1). For details on caching strategies, see [Caching Strategies](#4.2).

## Purpose and Role

The inference engine enables efficient text generation using the StripedHyena model by:

1. Managing both parallel processing (for context prefill) and step-by-step processing (for token-by-token generation)
2. Implementing specialized filtering operations (FIR and IIR filters)
3. Providing multiple prefill mechanisms to balance memory usage and computation speed
4. Supporting optimized custom kernels for accelerated inference

```mermaid
flowchart TD
    subgraph "StripedHyena Model"
        IE["HyenaInferenceEngine"] --> PF["Parallel Processing"]
        IE --> SP["Step-by-Step Processing"]
        
        PF --> PF_FIR["parallel_fir()"]
        PF --> PF_IIR["parallel_iir()"]
        
        SP --> SP_FIR["step_fir()"]
        SP --> SP_IIR["step_iir()"]
        
        subgraph "Prefill Methods"
            PM[("Prefill\nMechanisms")]
            PM --> FFT["prefill_via_modal_fft()"]
            PM --> DR["prefill_via_direct_recurrence()"]
        end
        
        PF_IIR --> PM
    end
    
    IE --> CK["Custom Kernels"]
    CK --> FA["FlashAttention-v2"]
    CK --> FFT_CONV["FlashFFTConv"]
    
    subgraph "Caching"
        CP["Inference Parameters"]
        CP --> SD["state_dict"]
    end
    
    IE --> CP
```

Sources: [stripedhyena/engine.py:52-65](), [configs/7b-sh-32k-v1.yml:38-48]()

## Inference Engine Architecture

The `HyenaInferenceEngine` class is the central component that orchestrates the inference process. It manages both parallel processing for sequence prefill and step-by-step processing for autoregressive generation.

```mermaid
classDiagram
    class HyenaInferenceEngine {
        +fir_fn
        +iir_prefill_style
        +layer_idx
        +low_mem_mode
        +parallel_fir()
        +parallel_iir()
        +step_fir()
        +step_iir()
        +prefill_via_direct_recurrence()
        +prefill_via_modal_fft()
    }
    
    class IIR_PREFILL_MODES {
        "recurrence"
        "modal-fft"
        "hybrid-modal-recurrence"
        "modal-scan"
        "canonical-fft"
        "iir-fir-caching"
    }
    
    HyenaInferenceEngine -- IIR_PREFILL_MODES : uses
```

The inference engine handles two primary types of filters:

1. **FIR (Finite Impulse Response) filters**: Implemented through `parallel_fir()` and `step_fir()` methods
2. **IIR (Infinite Impulse Response) filters**: Implemented through `parallel_iir()` and `step_iir()` methods

The engine is initialized with configuration parameters:
- `fir_fn`: A function to compute FIR filter outputs
- `iir_prefill_style`: The method used for prefilling IIR states (e.g., "modal-fft" or "recurrence")
- `layer_idx`: The index of the layer being processed
- `low_mem_mode`: Flag to enable memory-efficient operation at the cost of speed

Sources: [stripedhyena/engine.py:52-65](), [stripedhyena/engine.py:16-23]()

## Parallel Processing

Parallel processing is used during the prefill phase to process the entire input sequence at once. This is faster than step-by-step processing but requires more memory.

### Parallel FIR Processing

The `parallel_fir()` method handles the long convolutional filter in parallel mode:

```mermaid
flowchart LR
    Input["Input Sequence"] --> Layout["Prepare Input Layout"]
    Layout --> Kernel["Dispatch to FIR Kernel"]
    Kernel --> Apply["Apply FIR Filter"]
    Apply --> Handle["Handle Padding"]
    Handle --> Output["Output FIR Result"]
    Handle --> Cache["Cache FIR State for Decoding"]
```

Key operations:
- Prepares input layout for efficient computation
- Dispatches to the appropriate FIR kernel (either custom convolution or standard `nn.functional.conv1d`)
- Handles padding and applies the filter
- Returns both the filtered output and the state needed for subsequent autoregressive generation

Sources: [stripedhyena/engine.py:65-109]()

### Parallel IIR Processing

The `parallel_iir()` method processes the short convolutional filter:

```mermaid
flowchart LR
    Input["z_pre from FIR"] --> Split["Split into x2, x1, v Components"]
    Split --> MultiplyX1V["Multiply x1 * v"]
    MultiplyX1V --> Prefill{"prefill_style?"}
    Prefill -->|"recurrence"| Recurrence["Direct Recurrence"]
    Prefill -->|"fft"| FFT["FFT-based Processing"]
    Recurrence --> CombineY["y = (y + x1v * D) * x2"]
    FFT --> CombineY
    CombineY --> Output["Output IIR Result"]
```

Key operations:
- Splits input into components (`x2`, `x1`, `v`) for processing
- Handles the computation based on the selected prefill style
- For "fft" style, uses FFT-based convolution for efficient computation
- For "recurrence" style, uses explicit recurrence for memory efficiency
- Combines the processed components to produce the final output

Sources: [stripedhyena/engine.py:111-225]()

## Step-by-Step Processing

Step-by-step processing is used during autoregressive generation to process one token at a time, using cached states from previous tokens.

### Step FIR Processing

The `step_fir()` method implements token-by-token processing for the FIR filter:

```mermaid
flowchart LR
    Input["Current Token u"] --> Extract["Extract Filter Coefficients"]
    Extract --> Apply["Apply h0 * u + Sum(fir_state * h)"]
    Apply --> Update["Update FIR State"]
    Update --> Output["Output Token and Updated State"]
```

Key operations:
- Extracts filter coefficients (`h0` and `h`) from weights
- Applies the filter to the current token using the cached state
- Updates the state by rolling previous values and adding the current token
- Returns both the filtered output and the updated state

Sources: [stripedhyena/engine.py:227-241]()

### Step IIR Processing

The `step_iir()` method implements token-by-token processing for the IIR filter:

```mermaid
flowchart LR
    Input["Current Token Components"] --> Multiply["Compute x1v = x1 * v"]
    Multiply --> Convert["Convert Residues and Poles to Complex"]
    Convert --> Update["Update IIR State"]
    Update --> Sum["Sum Residues * State"]
    Sum --> Combine["Combine with Input: y = x2 * (res_state + D * x1v)"]
    Combine --> Output["Output Token and Updated State"]
```

Key operations:
- Computes intermediate value `x1v = x1 * v`
- Converts system parameters (residues and poles) to complex numbers
- Updates the state using the recurrence relation: `state = poles * state + x1v`
- Computes the output as a combination of the state and input
- Returns both the filtered output and the updated state

Sources: [stripedhyena/engine.py:243-261]()

## Prefill Methods

The inference engine supports multiple methods for prefilling the IIR state before autoregressive generation. These methods balance memory usage and computation speed.

### Direct Recurrence Prefill

The `prefill_via_direct_recurrence()` method computes the IIR state via explicit SSM (State Space Model) recurrence:

```mermaid
flowchart TD
    Input["Input x1v"] --> Reshape["Reshape for State Computation"]
    Reshape --> Initialize["Initialize State and Output"]
    Initialize --> Loop["Loop Through Sequence"]
    Loop --> UpdateState["Update State Using Poles"]
    UpdateState --> ComputeOutput["Compute Output Using Residues"]
    ComputeOutput --> NextToken{"More Tokens?"}
    NextToken -->|"Yes"| UpdateState
    NextToken -->|"No"| Store["Store Final State in inference_params"]
    Store --> Return["Return Output"]
```

This is the most memory-efficient prefill method but is slower due to the sequential processing.

Sources: [stripedhyena/engine.py:267-300]()

### Modal FFT Prefill

The `prefill_via_modal_fft()` method computes the IIR state via a single FFT operation:

```mermaid
flowchart TD
    Input["Input x1v and FFT Data"] --> Check{"Using FlashFFT?"}
    Check -->|"Yes"| Flash["Compute with FlashFFTConv"]
    Check -->|"No"| Standard["Compute with Standard FFT"]
    Flash --> Reshape["Reshape State Data"]
    Standard --> FFT["Compute State via FFT"]
    Reshape --> Store["Store State in inference_params"]
    FFT --> Store
```

This method is faster than direct recurrence but uses more memory due to the FFT computations.

Sources: [stripedhyena/engine.py:321-374]()

## Custom Kernels and Optimizations

The StripedHyena inference engine supports several custom kernels to optimize performance:

| Kernel | Required/Compatible | Purpose |
|--------|---------------------|---------|
| FlashAttention-v2 | Required | Accelerates attention computation |
| FusedRMSNorm | Required | Optimizes normalization operations |
| FlashDepthwise | Compatible | Accelerates FIR filter computation |
| FlashFFTConv | Compatible | Optimizes FFT-based convolution for prefill |
| LaughingHyena | Unreleased | Future optimization for decoding |

These optimizations can be enabled through configuration settings and significantly impact inference speed.

```mermaid
flowchart LR
    Config["Model Config"] --> EnableOpt["Enable Optimizations"]
    EnableOpt --> FA["use_flash_attn: True"]
    EnableOpt --> FRN["use_flash_rmsnorm: True"]
    EnableOpt --> FD["use_flash_depthwise: False"]
    EnableOpt --> FFFT["use_flashfft: False"]
    EnableOpt --> LH["use_laughing_hyena: False"]
    
    FA --> IE["HyenaInferenceEngine"]
    FRN --> IE
    FD --> IE
    FFFT --> IE
    LH --> IE
```

Sources: [configs/7b-sh-32k-v1.yml:38-48]()

## Inference Parameters and Caching

The inference engine uses parameter objects to manage state information across processing steps:

1. **InferenceParams**: Stores general inference parameters and states
2. **state_dict**: A dictionary within inference parameters that maps layer indices to their states

During autoregressive generation, these parameters store and update the states of both FIR and IIR filters, allowing efficient token-by-token processing.

```mermaid
flowchart TD
    IP["InferenceParams"] --> SD["state_dict: {layer_idx: state}"]
    SD --> L0["Layer 0 State"]
    SD --> L1["Layer 1 State"]
    SD --> LE["..."]
    
    Engine["HyenaInferenceEngine"] --> Methods["Processing Methods"]
    Methods --> PF["parallel_fir/iir"]
    Methods --> SF["step_fir/iir"]
    
    PF --> Update["Update States"]
    SF --> UseState["Use & Update States"]
    
    Update --> SD
    UseState --> SD
```

Sources: [stripedhyena/engine.py:298-299](), [stripedhyena/engine.py:374]()

## Memory Management

The inference engine includes options for memory management during inference:

- `low_mem_mode`: When enabled, the engine aggressively frees memory after certain operations
- Prefill style selection: Using "recurrence" for prefill uses less memory than "fft" style
- State dtype control: The engine can use different precision for state variables

These options allow users to balance memory usage and computation speed based on their hardware constraints.

Sources: [stripedhyena/engine.py:220-223](), [stripedhyena/engine.py:333]()

---

# Page: Prefill Mechanisms

# Prefill Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [configs/7b-sh-32k-v1.yml](configs/7b-sh-32k-v1.yml)
- [stripedhyena/engine.py](stripedhyena/engine.py)
- [test/test_prefill.py](test/test_prefill.py)

</details>



## Purpose and Scope

This document details the prefill mechanisms implemented in the StripedHyena model architecture. Prefill mechanisms are specialized techniques used to efficiently process the initial sequence (prompt) before transitioning to token-by-token generation. These mechanisms are critical for optimizing memory usage and computation speed during inference, particularly for long contexts. For information about how these prefill mechanisms interact with caching strategies during inference, see [Caching Strategies](#4.2).

## Introduction to Prefill Mechanisms

In the StripedHyena architecture, prefill mechanisms are responsible for computing the initial state of the IIR (Infinite Impulse Response) filters in Hyena blocks. During inference, the model processes input in two phases:

1. **Prefill Phase**: Process the entire prompt at once
2. **Generation Phase**: Generate new tokens one at a time

The prefill phase presents unique computational challenges, especially for long contexts. StripedHyena implements multiple prefill strategies to balance speed and memory efficiency.

```mermaid
flowchart TD
    subgraph "Inference Process"
        A["Input Prompt"] --> B["Prefill Phase"]
        B --> C["Initial Model State"]
        C --> D["Generation Phase"]
        D --> E["Generated Text"]
    end

    subgraph "Prefill Mechanisms"
        F["FFT-based Prefill"]
        G["Recurrence-based Prefill"]
    end

    B --> F
    B --> G
    F --> C
    G --> C

    style A fill:#fff,stroke:#000
    style E fill:#fff,stroke:#000
```

Sources: [stripedhyena/engine.py:321-375](), [configs/7b-sh-32k-v1.yml:52]()

## Available Prefill Methods

StripedHyena currently implements two main prefill mechanisms:

| Method | File | Function | Description | Memory Usage | Speed |
|--------|------|----------|-------------|--------------|-------|
| FFT-based | engine.py | `prefill_via_modal_fft` | Uses Fast Fourier Transform to compute IIR states | Higher | Faster |
| Recurrence-based | engine.py | `prefill_via_direct_recurrence` | Computes IIR states via explicit SSM recurrence | Lower | Slower |

Additional methods referenced in the codebase but not fully implemented include:
- `prefill_via_fir_caching`
- `prefill_via_hybrid_recurrence`
- `prefill_via_scan`
- `prefill_via_canonical_fft`

Sources: [stripedhyena/engine.py:16-23](), [stripedhyena/engine.py:267-375]()

## FFT-based Prefill

The FFT-based prefill method (`prefill_via_modal_fft`) computes the IIR state through a single Fast Fourier Transform operation. This approach is optimized for parallel computation and is generally faster for processing long contexts.

### Implementation Details

```mermaid
flowchart TD
    A["Input Sequence x1v"] --> B["Compute FFT of Input (X_s)"]
    C["Poles"] --> D["Compute state_s = poles^t"]
    D --> E["Compute FFT of state_s (state_S)"]
    B --> F["Multiply X_s and state_S in Fourier Domain"]
    E --> F
    F --> G["Compute Inverse FFT"]
    G --> H["Extract Final State"]
    H --> I["Store in inference_params.state_dict"]

    style A fill:#fff,stroke:#000
    style C fill:#fff,stroke:#000
    style I fill:#fff,stroke:#000
```

The implementation performs these steps:
1. Convert poles to complex form
2. Compute `state_s = poles^t` where `t` is time
3. Compute FFT of `state_s`
4. Multiply the FFT of the input with the FFT of `state_s`
5. Compute inverse FFT to get the state
6. Store the final state for use in generation

For models with FlashFFT support, a specialized implementation is used that operates directly on real numbers rather than complex numbers.

Sources: [stripedhyena/engine.py:321-375]()

## Recurrence-based Prefill

The recurrence-based prefill method (`prefill_via_direct_recurrence`) computes the IIR state through explicit state-space model (SSM) recurrence. This is described in the code comments as "the most memory efficient prefilling method for Hyena filters."

### Implementation Details

```mermaid
flowchart TD
    A["Input Sequence x1v"] --> B["Initialize State (zeros)"]
    B --> C["Loop through sequence"]
    C --> D["Update State via Recurrence Equation"]
    D --> E["Compute Output"]
    E --> F["Next Position in Sequence"]
    F -->|"Until end of sequence"| C
    C -->|"Sequence processed"| G["Store Final State"]
    G --> H["Return Output"]

    style A fill:#fff,stroke:#000
    style H fill:#fff,stroke:#000
```

The recurrence equation used is:
```
state[..., 0] = poles[..., 0] * state[..., 0] - poles[..., 1] * state[..., 1] + x1v[..., 0]
state[..., 1] = poles[..., 0] * state[..., 1] + poles[..., 1] * state[..., 0] + x1v[..., 1]
```

Where:
- `state` is the recurrent state (complex numbers represented as pairs of real numbers)
- `poles` are the poles of the IIR filter
- `x1v` is the input sequence

The output is computed as:
```
output = sum(residues * state, dim=-2)[..., 0]
```

Sources: [stripedhyena/engine.py:267-300]()

## Memory and Performance Trade-offs

The choice between FFT-based and recurrence-based prefill methods involves trade-offs between memory usage and computation speed:

```mermaid
graph TD
    subgraph "Prefill Method Selection"
        A["Context Length"] --> B{"Memory Constrained?"}
        B -->|"Yes"| C["Use Recurrence-based Prefill"]
        B -->|"No"| D["Use FFT-based Prefill"]
        
        E["Speed Requirement"] --> F{"Is Speed Critical?"}
        F -->|"Yes"| D
        F -->|"No"| C
    end

    style A fill:#fff,stroke:#000
    style E fill:#fff,stroke:#000
```

### Key Considerations:

1. **Memory Usage**:
   - FFT-based prefill requires more memory as it stores the entire sequence's FFT
   - Recurrence-based prefill has constant memory usage regardless of sequence length

2. **Computation Speed**:
   - FFT-based prefill is faster for long sequences due to parallelization
   - Recurrence-based prefill scales linearly with sequence length

3. **When to Use Which**:
   - Use FFT-based prefill (default) for standard inference with moderate context lengths
   - Switch to recurrence-based prefill for very long contexts when memory is limited

Sources: [README.md:79-80](), [stripedhyena/engine.py:267-375]()

## Configuration and Usage

The prefill mechanism can be configured in the model's configuration file or during runtime:

### Configuration File Method

In the model configuration YAML file:
```yaml
prefill_style: fft  # Options: "fft" or "recurrence"
```

Sources: [configs/7b-sh-32k-v1.yml:52]()

### Runtime Method

During inference, the prefill style can be changed by modifying the relevant configuration:

```python
# Change prefill style to recurrence for all modules
for module in model.modules():
    if hasattr(module, "config"):
        module.config.prefill_style = "recurrence"
```

Sources: [test/test_prefill.py:120-122]()

## Implementation Architecture

The prefill mechanisms are implemented in the `HyenaInferenceEngine` class, which provides a unified interface for different prefill methods:

```mermaid
classDiagram
    class HyenaInferenceEngine {
        +__init__(fir_fn, iir_prefill_style, layer_idx)
        +parallel_fir(fir_fn, u, weight, bias, L, etc)
        +parallel_iir(z_pre, h, D, L, poles, etc)
        +step_fir(u, fir_state, weight, bias)
        +step_iir(x2, x1, v, D, residues, etc)
        +prefill_via_direct_recurrence(params, x1v, L, etc)
        +prefill_via_modal_fft(params, x1v, L, poles, etc)
    }

    class IIR_PREFILL_MODES {
        +recurrence
        +modal-fft
        +hybrid-modal-recurrence
        +modal-scan
        +canonical-fft
        +iir-fir-caching
    }

    HyenaInferenceEngine --> IIR_PREFILL_MODES
```

The engine handles:
1. Parallel processing for prefill (using `parallel_fir` and `parallel_iir`)
2. Step-by-step processing for generation (using `step_fir` and `step_iir`)
3. Various prefill methods through specialized functions

Sources: [stripedhyena/engine.py:52-63](), [stripedhyena/engine.py:16-23]()

## Testing and Verification

StripedHyena includes tests to verify the correctness of different prefill mechanisms:

```mermaid
flowchart TD
    A["test_recurrent_prefill"] --> B["Initialize Model"]
    B --> C["Run with FFT-based Prefill"]
    C --> D["Save FFT State and Output"]
    D --> E["Switch to Recurrence-based Prefill"]
    E --> F["Run with Recurrence-based Prefill"]
    F --> G["Save Recurrence State and Output"]
    G --> H["Compare States and Outputs"]
    H --> I["Assert Equality (within tolerance)"]

    style A fill:#fff,stroke:#000
    style I fill:#fff,stroke:#000
```

The test ensures that both prefill methods produce numerically equivalent results (within a small tolerance), validating that the more memory-efficient recurrence-based method correctly approximates the FFT-based method.

Sources: [test/test_prefill.py:90-234]()

## Practical Recommendations

When working with StripedHyena models, consider these recommendations:

1. **Default Setting**: Use the default FFT-based prefill for most cases
2. **Long Contexts**: For very long prompts (tens of thousands of tokens), switch to recurrence-based prefill
3. **Memory Constraints**: On devices with limited memory, recurrence-based prefill may be the only viable option
4. **Performance Tuning**: For maximum throughput with sufficient memory, use FFT-based prefill

Sources: [README.md:79-80](), [stripedhyena/engine.py:267-375]()

---

# Page: Caching Strategies

# Caching Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stripedhyena/cache.py](stripedhyena/cache.py)
- [stripedhyena/engine.py](stripedhyena/engine.py)

</details>



This page documents the caching mechanisms used in StripedHyena to optimize inference performance. Caching is essential for efficient autoregressive text generation, where computational state is maintained and reused between generation steps. For information about prefill mechanisms that work alongside these caching strategies, see [Prefill Mechanisms](#4.1).

## Cache Data Structures

StripedHyena implements two primary cache data structures for maintaining state during inference:

```mermaid
classDiagram
    class "InferenceParams" {
        +int max_seqlen
        +int max_batch_size
        +int seqlen_offset
        +int batch_size_offset
        +dict key_value_memory_dict
        +Tensor lengths_per_sample
        +reset(max_seqlen, max_batch_size)
    }
    
    class "RecurrentInferenceParams" {
        +int fir_filter_length
        +int state_dim
        +int seqlen_offset
        +dict fir_state_dict
        +dict state_dict
        +reset()
    }
    
    InferenceParams <|-- RecurrentInferenceParams : extends
```

### InferenceParams

The base `InferenceParams` class stores essential information for tracking the context during inference:

- `max_seqlen`: Maximum sequence length for the generation
- `max_batch_size`: Maximum batch size for batched inference
- `seqlen_offset`: Current offset in the sequence
- `key_value_memory_dict`: Dictionary for storing key-value memory
- `lengths_per_sample`: Optional tensor tracking sequence lengths per sample

This cache structure provides methods to reset parameters when starting a new generation.

### RecurrentInferenceParams

The `RecurrentInferenceParams` class extends caching capabilities specifically for blocks with recurrent operations:

- `fir_filter_length`: Length of the FIR (Finite Impulse Response) filter
- `state_dim`: Dimension of the state vectors
- `fir_state_dict`: Dictionary storing FIR filter states by layer
- `state_dict`: Dictionary storing IIR (Infinite Impulse Response) filter states by layer

Sources: [stripedhyena/cache.py:10-47]()

## Caching Workflow

The caching strategy in StripedHyena operates differently during parallel prefill and sequential decoding phases:

```mermaid
flowchart TB
    subgraph "Prefill Phase"
        A["Input Sequence"] --> B["Parallel Processing"]
        B --> C["Initialize Cache States"]
        C --> D{"Prefill Strategy"}
        D -->|"Direct Recurrence"| E["Direct Recurrence Prefill"]
        D -->|"Modal FFT"| F["FFT-based Prefill"]
    end
    
    subgraph "Decoding Phase"
        G["New Token Input"] --> H["Step Processing"]
        H --> I["Update FIR Cache"]
        I --> J["Update IIR Cache"]
        J --> K["Generate Next Token"]
        K -->|"Loop"| G
    end
    
    C -.->|"Cached States"| I
    C -.->|"Cached States"| J
```

During prefill, the model processes the entire prompt in parallel, initializing cache states that will be used in the subsequent decoding phase. During decoding, the model processes one token at a time, updating cache states incrementally.

Sources: [stripedhyena/engine.py:52-63](), [stripedhyena/engine.py:65-109](), [stripedhyena/engine.py:111-225]()

## FIR Filter Caching

The FIR (Finite Impulse Response) filter caching strategy stores the most recent `fir_filter_length - 1` inputs for convolution operations.

### Parallel FIR Caching

During parallel processing (prefill phase), the last `fir_length - 1` elements of the input are stored as the FIR state:

```mermaid
sequenceDiagram
    participant Input as "Input Sequence"
    participant FIRPrefill as "parallel_fir()"
    participant Cache as "FIR State Cache"
    
    Input->>FIRPrefill: u (B, L, D)
    FIRPrefill->>FIRPrefill: Apply convolution
    FIRPrefill->>Cache: Store u[:, -fir_length+1:]
    FIRPrefill->>FIRPrefill: Return z_pre, fir_state
```

The cached FIR state enables efficient processing of subsequent tokens without recomputing convolutions over the entire sequence.

### Step-by-Step FIR Caching

During the decoding phase, the FIR state is updated with each new token using a circular buffer pattern:

```mermaid
sequenceDiagram
    participant Input as "New Token"
    participant StepFIR as "step_fir()"
    participant Cache as "FIR State Cache"
    
    Input->>StepFIR: u (new token)
    StepFIR->>StepFIR: Compute y using u and cached state
    StepFIR->>Cache: Roll state and update with u
    StepFIR->>StepFIR: Return y, updated_state
```

The `step_fir` method:
1. Computes the output using the new input and cached state
2. Rolls the state buffer to make room for the new input
3. Updates the last position of the state with the new input

Sources: [stripedhyena/engine.py:65-109](), [stripedhyena/engine.py:227-241]()

## IIR Filter Caching

The IIR (Infinite Impulse Response) filter caching maintains recurrent state for the State Space Model (SSM) component of StripedHyena.

### Parallel IIR Caching

During the prefill phase, IIR filter caching can use different strategies depending on the `prefill_style` parameter:

```mermaid
flowchart TD
    A["parallel_iir()"] --> B{"prefill_style?"}
    B -->|"recurrence"| C["prefill_via_direct_recurrence()"]
    B -->|"modal-fft"| D["prefill_via_modal_fft()"]
    
    C --> E["Update state_dict"]
    D --> E
    
    subgraph "Direct Recurrence Mode"
        C --> C1["Initialize state = 0"]
        C1 --> C2["For each position in sequence"]
        C2 --> C3["Update state with poles and input"]
        C3 --> C4["Compute output from state"]
        C4 -->|"Loop"| C2
    end
    
    subgraph "Modal FFT Mode"
        D --> D1["Compute FFT of input"]
        D1 --> D2["Compute poles^t"]
        D2 --> D3["Multiply in frequency domain"]
        D3 --> D4["Inverse FFT"]
        D4 --> D5["Extract final state"]
    end
```

The choice of prefill strategy impacts memory usage and computation speed:
- Direct recurrence: Most memory efficient but sequential (slower)
- Modal FFT: Parallelized but more memory intensive

### Step-by-Step IIR Caching

During decoding, the IIR state is updated with each new token using the `step_iir` method:

```mermaid
sequenceDiagram
    participant Input as "New Token Components (x1, x2, v)"
    participant StepIIR as "step_iir()"
    participant Cache as "IIR State Cache"
    
    Input->>StepIIR: x1, x2, v
    StepIIR->>StepIIR: Compute x1v = x1 * v
    StepIIR->>StepIIR: Convert poles/residues to complex
    StepIIR->>Cache: Update state = poles * state + x1v
    StepIIR->>StepIIR: Compute output from state
    StepIIR->>StepIIR: Return y, updated_state
```

The IIR state encodes the "memory" of the sequence, allowing the model to capture long-range dependencies efficiently.

Sources: [stripedhyena/engine.py:111-225](), [stripedhyena/engine.py:243-261](), [stripedhyena/engine.py:267-300](), [stripedhyena/engine.py:321-374]()

## Prefill Strategies for Caching

StripedHyena supports multiple prefill strategies to initialize caches, each with different tradeoffs:

| Prefill Strategy | Implementation Status | Memory Efficiency | Computation Speed | Notes |
|-----------------|---------------------|-------------------|-------------------|-------|
| Direct Recurrence | Implemented | High | Lower | Most memory efficient method, sequential processing |
| Modal FFT | Implemented | Medium | High | Parallelized, uses FFT for efficient computation |
| FIR Caching | Not Implemented | - | - | Mentioned in code but not implemented |
| Hybrid Recurrence | Not Implemented | - | - | Mentioned in code but not implemented |
| Canonical FFT | Not Implemented | - | - | Referenced as potentially memory efficient |
| Modal Scan | Not Implemented | - | - | Mentioned in code but not implemented |

The available prefill modes are defined in the `IIR_PREFILL_MODES` constant:

```python
IIR_PREFILL_MODES = [
    "recurrence",
    "modal-fft",
    "hybrid-modal-recurrence",
    "modal-scan",
    "canonical-fft",
    "iir-fir-caching",
]
```

Sources: [stripedhyena/engine.py:16-23](), [stripedhyena/engine.py:267-300](), [stripedhyena/engine.py:321-374]()

## Memory Management

StripedHyena includes memory optimization features through the `low_mem_mode` flag in the `HyenaInferenceEngine`. When enabled, this flag triggers garbage collection to free memory after prefill operations:

```python
if self.low_mem_mode:
    # TODO: smarter gc
    del z_pre, x2, x1, v, x1v, h, poles, residues
    torch.cuda.empty_cache()
```

This is particularly useful for resource-constrained environments or when processing very long sequences.

Sources: [stripedhyena/engine.py:220-223]()

## Cache Implementation and Usage

The following diagram shows how caching components are utilized in the full inference pipeline:

```mermaid
flowchart TD
    subgraph "Inference Setup"
        A["Initialize HyenaInferenceEngine"] --> B["Set prefill_style"]
        B --> C["Create InferenceParams/RecurrentInferenceParams"]
    end
    
    subgraph "Prefill Phase"
        D["Process prompt"] --> E["parallel_fir()"]
        E --> F["parallel_iir()"]
        F --> G["Initialize caches"]
    end
    
    subgraph "Decoding Phase"
        H["Process new token"] --> I["step_fir()"]
        I --> J["step_iir()"]
        J --> K["Generate next token"]
        K -->|"Loop"| H
    end
    
    C --> D
    G --> H
```

To use the caching system in StripedHyena:

1. Initialize an appropriate `InferenceParams` or `RecurrentInferenceParams` object
2. Pass this object to model forward methods
3. The engine will automatically manage states between generation steps
4. Reset the cache when starting a new generation sequence

Sources: [stripedhyena/engine.py:52-63](), [stripedhyena/cache.py:10-47]()

## Integration with Prefill Mechanisms

Caching strategies work hand-in-hand with prefill mechanisms. The cache stores the state that results from the prefill operation, and this state is then used during the token-by-token generation phase. For a detailed explanation of prefill mechanisms, see [Prefill Mechanisms](#4.1).

Sources: [stripedhyena/engine.py:267-300](), [stripedhyena/engine.py:321-374]()

---

# Page: Optimizations

# Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [configs/7b-sh-32k-v1.yml](configs/7b-sh-32k-v1.yml)
- [csrc/README.md](csrc/README.md)

</details>



This page provides an overview of optimization techniques used in the StripedHyena model architecture. It focuses on architectural design choices, performance improvements, and memory efficiency strategies that make StripedHyena competitive with state-of-the-art Transformer models while offering unique advantages in terms of scaling and inference speed.

For detailed information about custom kernels used in StripedHyena, see [Custom Kernels](#5.1). For specifics on numerical precision handling, see [Numerical Precision](#5.2).

## Optimization Architecture Overview

StripedHyena employs a hybrid architecture with several optimization-focused design choices:

```mermaid
flowchart TD
    subgraph "StripedHyena Optimization Architecture"
        A["Model Architecture"] --> B["Performance Optimizations"]
        A --> C["Memory Optimizations"]
        
        B --> D["Hybrid Design"]
        B --> E["Custom Kernels"]
        B --> F["Prefill Mechanisms"]
        
        D --> G["Rotary Attention"]
        D --> H["Hyena Filters"]
        
        E --> I["FlashAttention-v2"]
        E --> J["FusedRMSNorm"]
        E --> K["FlashFFTConv/FlashDepthwise"]
        
        F --> L["FFT-based Prefill"]
        F --> M["Recurrence-based Prefill"]
        
        C --> N["Efficient Caching"]
        C --> O["Recurrent State Tracking"]
    end
```

Sources: [README.md:13-14](), [configs/7b-sh-32k-v1.yml:39-48]()

## Core Performance Strategies

StripedHyena achieves its performance through several complementary strategies:

| Optimization Strategy | Description | Benefit |
|---|---|---|
| Hybrid Architecture | Combines rotary attention with Hyena blocks | Leverages specialization of each layer type |
| Efficient Recurrent Mode | Uses state tracking for autoregressive generation | Enables processing sequences >500k tokens on a single GPU |
| Custom Kernel Integration | Utilizes specialized CUDA kernels | Improves computational efficiency |
| Flexible Prefill Mechanisms | Offers different prefill strategies based on needs | Optimizes for either speed or memory usage |
| Targeted Computation | Hyena layers handle bulk processing, attention provides targeted recall | Better scaling than pure attention models |

The model offers significant performance advantages:
- Low latency and faster decoding than Transformers
- Higher throughput for text generation
- Approximately 3x faster training and finetuning at long context lengths (131k tokens)
- Improved scaling laws over state-of-the-art architectures

Sources: [README.md:13-19](), [configs/7b-sh-32k-v1.yml:16-17]()

## Memory Efficiency

StripedHyena achieves memory efficiency through carefully designed components:

```mermaid
flowchart TD
    subgraph "Memory Efficiency Components"
        A["Memory Optimization"] --> B["State Size Management"]
        A --> C["Split Strategy Options"]
        A --> D["Prefill Mechanisms"]
        
        B --> E["Recurrent State Tracking"]
        B --> F["state_size: 2 per channel"]
        
        C --> G["column_split_hyena: true"]
        C --> H["column_split: false"]
        
        D --> I["FFT-based Prefill"]
        D --> J["Recurrence-based Prefill"]
        
        I --> K["Lower latency"]
        J --> L["Lower memory usage"]
    end
```

Key memory optimization parameters:
- `state_size: 2` (Number of states in the recurrence per channel)
- `column_split_hyena: True` (Split strategy for channels)
- `hyena_filter_groups: 1` (Number of groups in grouped Hyena)
- `prefill_style: fft` (Default prefill mechanism)

The model supports different prefill strategies that can be selected based on the use case:
- FFT-based prefill: Default and faster option for most prompts
- Recurrence-based prefill: Uses less memory for very long prompts

Sources: [configs/7b-sh-32k-v1.yml:16-17](), [configs/7b-sh-32k-v1.yml:24-26](), [README.md:79-81]()

## Custom Kernel Integration

StripedHyena integrates various custom kernels to achieve optimal performance:

```mermaid
flowchart LR
    subgraph "Custom Kernel Configuration"
        A["StripedHyena Model"] --> B["Required Kernels"]
        A --> C["Compatible Kernels"]
        A --> D["Unreleased Kernels"]
        
        B --> E["FlashAttention-v2"]
        B --> F["FusedRMSNorm"]
        
        C --> G["FlashDepthwise"]
        C --> H["FlashFFTConv"]
        
        D --> I["LaughingHyena"]
    end
```

The configuration settings for kernel usage:
```
use_flash_attn: True      # Required
use_flash_rmsnorm: True   # Required
use_flash_depthwise: False # Compatible
use_flashfft: False       # Compatible
use_laughing_hyena: False # Unreleased
```

These kernels are critical for the model's performance, with FlashAttention-v2 and FusedRMSNorm being required for proper operation. The kernel dependencies are also frozen to specific commit hashes for reproducibility (FlashFFTConv: `b0e1fcf`).

Sources: [configs/7b-sh-32k-v1.yml:39-48](), [csrc/README.md:3-4]()

## Inference Optimizations

StripedHyena implements several inference-specific optimizations:

| Optimization | Description | Configuration |
|---|---|---|
| Cached Generation | Stores intermediate states for efficient autoregressive generation | `--cached_generation` flag |
| Prefill Styles | Different approaches for initial sequence processing | `prefill_style: fft` or `recurrence` |
| Batch Size Control | Limits maximum batch size for memory management | `max_batch_size: 1` |
| Sequence Length Control | Configurable maximum sequence length | `max_seqlen: 32768` |
| Model Parallelism | Options for model and pipeline parallelism | `model_parallel_size: 1`, `pipe_parallel_size: 1` |

The model can handle extremely long sequences, with the ability to generate beyond 500,000 tokens on a single 80GB GPU using the recurrent mode.

Sources: [README.md:16](), [configs/7b-sh-32k-v1.yml:28-36](), [README.md:73-81]()

## Architecture-Specific Optimizations

The StripedHyena architecture contains optimizations specific to its hybrid design:

```mermaid
flowchart TD
    subgraph "Architecture-Specific Optimizations"
        A["StripedHyena Model"] --> B["Attention Layers"]
        A --> C["Hyena Layers"]
        
        B --> D["Rotary Embeddings"]
        B --> E["Multi-Head Attention"]
        
        C --> F["Short Filter (FIR)"]
        C --> G["Long Filter (IIR)"]
        
        D --> H["rotary_emb_base: 500000"]
        E --> I["num_attention_heads: 32"]
        E --> J["proj_groups: 4 (GQA)"]
        
        F --> K["short_filter_length: 3"]
        F --> L["short_filter_bias: true"]
        G --> M["Recurrent State Tracking"]
    end
```

Key architectural optimizations include:
- Strategic placement of attention and Hyena layers: Attention layers at specified indices (odd indices from 1-31) and Hyena layers at other indices (even indices 0-32)
- Grouped Query Attention (GQA) with 4 groups for efficiency
- Short FIR filters (length 3) with bias for local processing
- Specialized initialization methods for MLP layers

Sources: [configs/7b-sh-32k-v1.yml:6-7](), [configs/7b-sh-32k-v1.yml:9-10](), [configs/7b-sh-32k-v1.yml:13-14](), [configs/7b-sh-32k-v1.yml:22]()

## Code-to-Optimization Mapping

The following diagram maps key optimization features to their corresponding code entities:

```mermaid
flowchart LR
    subgraph "Code-to-Optimization Mapping"
        A["configs/7b-sh-32k-v1.yml"] --> B["use_flash_attn: True"]
        A --> C["use_flash_rmsnorm: True"]
        A --> D["prefill_style: fft"]
        A --> E["state_size: 2"]
        
        F["generate.py"] --> G["--cached_generation"]
        F --> H["--prompt_file"]
        
        I["csrc/"] --> J["FlashFFTConv"]
        I --> K["FlashAttention-v2"]
        
        L["Optimization Mechanisms"] --> M["Efficient Inference"]
        L --> N["Memory Efficiency"]
        L --> O["Computational Efficiency"]
        
        B --> O
        C --> O
        D --> M
        E --> N
        G --> M
        H --> M
        J --> O
        K --> O
    end
```

Sources: [configs/7b-sh-32k-v1.yml:44-45](), [configs/7b-sh-32k-v1.yml:52](), [README.md:73-76](), [csrc/README.md:3-4]()

## Performance Benefits

The optimization techniques in StripedHyena provide several measurable performance benefits:

1. **Long Context Processing**: The ability to handle context lengths up to 500k tokens on a single 80GB GPU
2. **Training Efficiency**: 3x faster training and finetuning at 131k context length compared to Transformers
3. **Inference Speed**: Lower latency and faster decoding than comparable Transformer models
4. **Scaling Efficiency**: Improved scaling laws over state-of-the-art architectures like Transformer++

For benchmarking model correctness, the following `lm-evaluation-harness` (10-shot) scores are provided:
- arc_challenge: 0.570 (acc norm)
- hellaswag: 0.816 (acc norm)
- winogrande: 0.735 (acc)

Sources: [README.md:16-20](), [README.md:100-105]()

## Troubleshooting Optimization Issues

Some optimization-related issues may occur when using StripedHyena:

1. **Flash Attention Issues**: Can be resolved by reinstalling the latest version of `flash_attn` (ensure version >= 2.0.0)
2. **Precision Problems**: Ensure that `poles` and `residues` remain in `float32` precision for stability
3. **Memory Errors with Long Prompts**: Switch from `prefill_style: fft` to `prefill_style: recurrence` to reduce memory usage at the cost of speed

Sources: [README.md:112-116](), [README.md:79-81]()

---

# Page: Custom Kernels

# Custom Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [configs/7b-sh-32k-v1.yml](configs/7b-sh-32k-v1.yml)
- [csrc/README.md](csrc/README.md)
- [test/test_forward.py](test/test_forward.py)

</details>



This page provides detailed information about the custom CUDA kernels used in the StripedHyena architecture to optimize performance. These kernels are specialized implementations that accelerate key computational operations, particularly for attention mechanisms and convolution operations.

For general information about the model architecture, see [Model Architecture](#2).

## Overview of Custom Kernels

StripedHyena uses several custom CUDA kernels to accelerate performance-critical operations. These kernels are implementations of algorithms that run directly on the GPU with highly optimized memory access patterns and computation.

```mermaid
flowchart TD
    subgraph "StripedHyena Model"
        A["Model Architecture"] --> B["Attention Blocks"]
        A --> C["Hyena Filter Blocks"]
        A --> D["Normalization Layers"]
    end
    
    subgraph "Custom Kernels"
        K1["FlashAttention-v2"] --> B
        K2["FlashFFTConv"] --> C
        K3["FlashDepthwise"] --> C
        K4["FusedRMSNorm"] --> D
        K5["LaughingHyena"] --> C
    end
```

**Diagram: High-level integration of custom kernels with StripedHyena model components**

Sources: [README.md:38-48](), [configs/7b-sh-32k-v1.yml:38-48]()

## Kernel Status and Requirements

The following table summarizes the custom kernels used in StripedHyena, their status, and purpose:

| Kernel | Status | Purpose |
|--------|--------|---------|
| FlashAttention-v2 | Required | Accelerates attention computation with optimized memory access patterns |
| FusedRMSNorm | Required | Provides optimized implementation of RMSNorm for faster normalization |
| FlashDepthwise | Compatible | Optimizes depthwise convolutions used in short FIR filters |
| FlashFFTConv | Compatible | Accelerates FFT-based convolutions for prefill operations and parallel inference |
| LaughingHyena | Unreleased | Specialized kernel for optimized decoding |

Sources: [configs/7b-sh-32k-v1.yml:38-48](), [README.md:38-48]()

## Kernel Integration with Model Components

The following diagram shows how the custom kernels integrate with specific components of the StripedHyena architecture:

```mermaid
flowchart TD
    subgraph "Model Components"
        MHA["Multi-Head Attention with\nRotary Embeddings"]
        PGC["ParallelGatedConvBlock"]
        PHF["ParallelHyenaFilter"]
        NORM["RMSNorm Layer"]
        SHORT["Short Filter (IIR)"]
        LONG["Long Filter (FIR)"]
    end
    
    subgraph "Custom Kernels"
        FA["FlashAttention-v2"]
        FFTC["FlashFFTConv"]
        FD["FlashDepthwise"]
        FRMS["FusedRMSNorm"]
        LH["LaughingHyena (Unreleased)"]
    end
    
    MHA --> FA
    PHF --> FFTC
    SHORT --> FD
    NORM --> FRMS
    PHF --> LH
    PGC --> PHF
    PHF --> SHORT
    PHF --> LONG
    LONG --> FFTC
```

**Diagram: Detailed mapping of kernels to model components**

Sources: [configs/7b-sh-32k-v1.yml:38-48](), [README.md:38-48]()

## Detailed Kernel Descriptions

### FlashAttention-v2

FlashAttention-v2 is a memory-efficient attention implementation that significantly reduces the GPU memory access overhead during attention computation. This kernel is required for optimal performance of the StripedHyena model.

Key features:
- Improves memory efficiency by using a tiling strategy to compute attention
- Reduces GPU memory I/O by orders of magnitude compared to standard attention implementations
- Optimizes for mixed-precision computation
- Particularly beneficial for long sequence lengths

#### Integration in StripedHyena

In StripedHyena, FlashAttention-v2 is used within the attention blocks to efficiently compute the multi-head attention with rotary positional embeddings.

Sources: [configs/7b-sh-32k-v1.yml:44](), [README.md:39-40]()

### FusedRMSNorm

FusedRMSNorm is an optimized implementation of the Root Mean Square Layer Normalization. It combines multiple operations into a single CUDA kernel to reduce memory bandwidth requirements and computational overhead.

Key features:
- Fuses multiple operations (computing mean, variance, and normalization) into a single kernel
- Reduces memory access overhead
- Improves throughput for normalization operations

#### Integration in StripedHyena

This kernel is used for all RMSNorm operations in the model, which are critical for stabilizing the activations throughout the network.

Sources: [configs/7b-sh-32k-v1.yml:45](), [README.md:41]()

### FlashDepthwise

FlashDepthwise provides an optimized implementation for depthwise convolutions, which are used in the short Finite Impulse Response (FIR) filters within the StripedHyena model.

Key features:
- Optimizes memory access patterns for depthwise convolutions
- Reduces computational overhead for short filter operations
- Compatible but not required for StripedHyena operation

#### Integration in StripedHyena

This kernel is used in the short filter components of the ParallelHyenaFilter blocks when enabled.

Sources: [configs/7b-sh-32k-v1.yml:46](), [README.md:42]()

### FlashFFTConv

FlashFFTConv is an optimized implementation of Fast Fourier Transform based convolutions. It accelerates the computation of long convolutions by leveraging the efficiency of FFT for converting convolutions to multiplications in the frequency domain.

Key features:
- Accelerates long convolution operations using FFT
- Particularly useful for prefill operations with the `prefill_style=fft` setting
- Enables efficient parallel inference
- Compatible but not required for StripedHyena

#### Integration Testing

The codebase includes tests to verify the correctness and causality of the FlashFFTConv operations:

1. Standard FFT convolution test that compares against a reference implementation
2. Causality test to ensure the convolution respects causal boundaries
3. Higher-dimensional test for batched operations

Sources: [test_forward.py:57-118](), [configs/7b-sh-32k-v1.yml:47](), [README.md:43](), [csrc/README.md:1-4]()

### LaughingHyena

LaughingHyena is mentioned as an unreleased custom kernel specialized for decoding operations in StripedHyena.

Since this kernel is unreleased, detailed information about its functionality and implementation is not available in the current codebase.

Sources: [configs/7b-sh-32k-v1.yml:48](), [README.md:44]()

## Configuration and Usage

Custom kernels can be enabled or disabled through the model configuration file. The following configuration parameters control the usage of custom kernels:

```yaml
use_flash_attn: True
use_flash_rmsnorm: True
use_flash_depthwise: False
use_flashfft: False
use_laughing_hyena: False
```

When set to `True`, the corresponding kernel will be used if available. Otherwise, standard PyTorch implementations will be used as fallbacks.

The kernel dependencies are tracked with specific commit hashes to ensure compatibility:
- FlashFFTConv is frozen to commit hash `b0e1fcf`

Sources: [configs/7b-sh-32k-v1.yml:44-48](), [csrc/README.md:1-4]()

## Installation Requirements

To use the custom kernels, you need to install the appropriate dependencies. The easiest way to ensure all requirements are installed is to use the Docker build process described in the project README.

For manual installation, the following dependencies are required:
- Flash Attention from the `flash_attn` package (for FlashAttention-v2 and FusedRMSNorm)
- FlashFFTConv (optional, for optimized FFT convolutions)

Sources: [README.md:58-68](), [README.md:108-111]()

## Performance Considerations

Using the custom kernels can significantly improve both inference and training performance:

1. **Memory Efficiency**: Kernels like FlashAttention-v2 reduce memory overhead, enabling processing of longer sequences.
   
2. **Computation Speed**: Optimized kernels reduce the time required for key operations, leading to faster inference and training.
   
3. **Long Context Processing**: Kernels like FlashFFTConv are particularly beneficial for processing long contexts efficiently.

These optimizations contribute to StripedHyena's capabilities for efficient autoregressive generation, low latency, faster decoding, and higher throughput compared to standard Transformer implementations.

Sources: [README.md:16-19]()

## Integration Flow

The following diagram illustrates the data flow through the custom kernels during forward propagation:

```mermaid
flowchart LR
    subgraph "Input Processing"
        IP["Input Tokens"]
        EMB["Embedding Layer"]
    end
    
    subgraph "Layer Processing"
        NORM1["RMSNorm\n(FusedRMSNorm)"]
        ATT["Attention Block\n(FlashAttention-v2)"]
        NORM2["RMSNorm\n(FusedRMSNorm)"]
        HYE["Hyena Filter Block"]
    end
    
    subgraph "Hyena Internals"
        SHORT["Short Filter\n(FlashDepthwise)"]
        LONG["Long Filter\n(FlashFFTConv)"]
    end
    
    IP --> EMB
    EMB --> NORM1
    NORM1 --> ATT
    ATT --> NORM2
    NORM2 --> HYE
    HYE --> SHORT
    HYE --> LONG
    SHORT --> OUT["Output"]
    LONG --> OUT
```

**Diagram: Data flow through custom kernels during forward propagation**

Sources: [README.md:38-48](), [configs/7b-sh-32k-v1.yml:38-48]()

## Conditional Import Pattern

Custom kernels in StripedHyena are imported conditionally, allowing the model to fall back to standard implementations when the optimized kernels are not available. This pattern is demonstrated in the test code for FlashFFTConv:

```python
try:
    from flashfftconv import FlashFFTConv
except:
    FlashFFTConv = None
```

This approach ensures that the model can run in environments where not all custom kernels are available, while taking advantage of the optimizations when they are present.

Sources: [test_forward.py:12-15]()

---

# Page: Numerical Precision

# Numerical Precision

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [configs/7b-sh-32k-v1.yml](configs/7b-sh-32k-v1.yml)
- [test/test_numerics.py](test/test_numerics.py)

</details>



## Purpose and Scope

This document details the numerical precision considerations in the StripedHyena model architecture. It covers the mixed precision strategy employed throughout the codebase, specific components that require particular precision handling, and techniques used to maintain numerical stability during both training and inference. For information about specific optimized kernels that may impact numerical precision, see [Custom Kernels](#5.1).

## Mixed Precision Overview

StripedHyena employs a mixed precision approach, primarily using `bfloat16` for most operations to improve computational efficiency while strategically using `float32` for operations that require higher numerical stability.

```mermaid
flowchart LR
    subgraph "StripedHyena Mixed Precision Strategy"
        A["Input"] --> B["Embedding Layer"]
        B --> C["Model Computation"]
        C --> D["Output Layer"]
        
        subgraph "Default Precision: bfloat16"
            B
            E["Most Linear Layers"]
            F["Attention Mechanisms"]
            G["Basic Operations"]
        end
        
        subgraph "High Precision: float32"
            H["Critical Parameters"]
            I["Poles & Residues"]
            J["Normalization Statistics"]
            K["Hyena Filter Parameters"]
        end
        
        C --> E
        C --> F
        C --> G
        C --> H
        H --> I
        H --> J
        H --> K
    end
```

Sources: [README.md:116-117](), [test/test_numerics.py:14-15](), [test/test_numerics.py:40]()

## Critical Components Requiring High Precision

Certain components in StripedHyena require `float32` precision to maintain numerical stability and accuracy.

### Poles and Residues

The poles and residues in the Hyena filter computation are particularly sensitive to numerical precision issues. These parameters define the impulse response characteristics of the recurrent system and must be kept in `float32` precision even during inference to avoid instability.

```mermaid
flowchart TD
    subgraph "Hyena Filter Component Precision"
        A["Input (bfloat16)"] --> B["Parameter Conversion"]
        B --> C["Poles (float32)"]
        B --> D["Residues (float32)"]
        B --> E["Other Parameters (bfloat16)"]
        
        C --> F["Filter Computation"]
        D --> F
        E --> F
        
        F --> G["Output Conversion"]
        G --> H["Output (bfloat16)"]
    end
```

Sources: [README.md:116-117]()

### Normalization Operations

RMSNorm operations require careful precision handling. While the forward pass can use `bfloat16`, the computation of normalization statistics sometimes requires higher precision to avoid numerical instabilities.

Sources: [test/test_numerics.py:31-51](), [configs/7b-sh-32k-v1.yml:14]()

## Implementation of Mixed Precision

### Tensor Type Conversion

Throughout the codebase, tensor type conversion is handled explicitly to ensure the right precision for each operation. Important considerations include:

1. Converting model parameters to `bfloat16` for general computation
2. Maintaining critical parameters in `float32`
3. Converting between precisions at appropriate boundaries

```mermaid
sequenceDiagram
    participant Input as "Input Tensor"
    participant Model as "Model"
    participant NormLayer as "Normalization Layer"
    participant HyenaFilter as "Hyena Filter"
    participant Output as "Output Tensor"
    
    Input->>Model: bfloat16 Tensor
    
    Model->>NormLayer: Forward Pass (bfloat16)
    NormLayer->>NormLayer: Internal Stats (float32)
    NormLayer->>Model: Normalized Output (bfloat16)
    
    Model->>HyenaFilter: Forward Pass (bfloat16)
    HyenaFilter->>HyenaFilter: Process with Poles/Residues (float32)
    HyenaFilter->>Model: Filtered Output (bfloat16)
    
    Model->>Output: Final Output (bfloat16)
```

Sources: [test/test_numerics.py:40-47]()

### Epsilon Values for Stability

To prevent division by zero and improve numerical stability in normalization operations, the codebase uses small epsilon values:

```
eps: 0.00001
```

This epsilon value is particularly important in operations like RMSNorm where division operations can lead to instability with low-precision datatypes.

Sources: [configs/7b-sh-32k-v1.yml:14]()

## Precision-Related Issues and Testing

### Batch-Dependent Behavior

Numerical precision can sometimes lead to batch-dependent behavior, where running the same input in different batch sizes can produce slightly different results due to floating-point accumulation differences. The codebase includes tests to identify such issues.

For example, a test in the repository checks if RMSNorm produces identical results when processing a single sample versus processing it as part of a batch:

```
inputs = torch.randn(1, 64, dtype=torch.bfloat16, device=device)
inputs = inputs.repeat(4, 1, 1)
outputs_1 = rmsnorm(inputs[:1])
outputs_4 = rmsnorm(inputs)
```

Sources: [test/test_numerics.py:31-51]()

### Linear Layer FP Precision

Similarly, tests verify that linear layers maintain consistent behavior regardless of batch size, which can affect accumulation order and thus results in reduced precision:

```
x1 = torch.randn(1, input_dim)
x4 = x1.repeat(4, 1).to(dtype).to(device)

y1 = linear(x1)
y4 = linear(x4)
```

Sources: [test/test_numerics.py:11-28]()

## Precision Recommendations for Users

When working with the StripedHyena model, especially when modifying or extending it, follow these guidelines for numerical precision:

1. Keep the model in mixed precision with `bfloat16` as the default
2. Maintain `poles` and `residues` in `float32` precision
3. Be cautious with normalization operations, especially when removing or modifying epsilon values
4. When encountering numerical instabilities, consider upconverting critical operations to `float32`
5. Test with different batch sizes to identify batch-dependent numerical behaviors

This approach balances computational efficiency with numerical stability for optimal model performance.

Sources: [README.md:116-117]()

## Kernel-Specific Precision Considerations

The StripedHyena model uses several optimized kernels that may have their own precision requirements:

1. **FlashAttention-v2**: Required and has specific internal precision handling
2. **FusedRMSNorm**: Required and handles mixed precision internally
3. **FlashDepthwise (FIR)**: Compatible optional kernel
4. **FlashFFTConv**: Compatible optional kernel for parallel inference
5. **LaughingHyena**: Unreleased kernel for decoding

When using these kernels, their internal precision handling typically aligns with the overall mixed precision strategy of the model.

Sources: [configs/7b-sh-32k-v1.yml:38-48]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/test_forward.py](test/test_forward.py)
- [test/test_prefill.py](test/test_prefill.py)

</details>



This document provides an overview of the testing framework and methodology used in the StripedHyena project. It covers the types of tests implemented, their purposes, and how they ensure the correctness and reliability of the model's core functionalities.

## Testing Framework Overview

The StripedHyena project implements a comprehensive testing approach primarily using the pytest framework. The tests focus on verifying the correctness of core model components, ensuring consistent behavior across different execution modes, and validating the numerical stability of optimized implementations.

**Test Types and Their Purposes**

| Test Type | Purpose | Key Test Files |
|-----------|---------|----------------|
| Forward Pass Tests | Verify model produces correct outputs during inference | test_forward.py |
| Backward Pass Tests | Ensure gradients flow correctly for training | test_backward.py |
| Prefill Tests | Validate different prefill mechanisms work correctly | test_prefill.py |
| Numerics Tests | Ensure numerical stability across implementations | test_numerics.py |

The testing architecture is organized to test both individual components (unit tests) and integrated functionality (integration tests):

```mermaid
graph TD
    A["Testing Framework"] --> B["Forward Pass Tests"]
    A --> C["Backward Pass Tests"]
    A --> D["Prefill Tests"]
    A --> E["Numerics Tests"]
    
    B --> F["test_batched_forward"]
    B --> G["test_custom_fftconv_siso"]
    B --> H["test_custom_fftconv_causality"]
    
    D --> I["test_long_prefill"]
    D --> J["test_recurrent_prefill"]
    
    K["Common Test Utilities"] --> L["Config Loading"]
    K --> M["Device Setup"]
    K --> N["Model Initialization"]
    
    F --> N
    G --> N
    H --> N
    I --> N
    J --> N
```

Sources: [test/test_forward.py:1-26](), [test/test_prefill.py:1-11]()

## Common Testing Patterns

Most tests in the StripedHyena project follow a common pattern that includes these key steps:

1. **Configuration loading**: Tests load model configurations from YAML files
2. **Model initialization**: The StripedHyena model is instantiated with the loaded configuration
3. **Precision setting**: Model is converted to the appropriate precision (often bfloat16)
4. **Device placement**: Model is moved to the appropriate device (CPU/GPU)
5. **Test execution**: The specific test functionality is executed
6. **Results verification**: Outputs are compared against expected results or reference implementations

This standard testing flow can be visualized as:

```mermaid
sequenceDiagram
    participant Test as "Test Function"
    participant Config as "Configuration"
    participant Model as "StripedHyena"
    participant Assert as "Verification"
    
    Test->>Config: Load config from YAML
    Config-->>Test: Return config as dotdict
    Test->>Model: Initialize model
    Test->>Model: Set precision (e.g., bfloat16)
    Test->>Model: Move to device (GPU/CPU)
    Test->>Model: Set to eval mode
    Test->>Test: Prepare test inputs
    Test->>Model: Execute forward pass
    Model-->>Test: Return outputs
    Test->>Assert: Verify results with assertions
```

Sources: [test/test_forward.py:27-54](), [test/test_prefill.py:12-87]()

## Forward Pass Testing

The forward pass tests focus on ensuring the model produces correct and consistent outputs during inference. These tests verify:

1. **Batched execution**: Outputs for batched inputs match single-example outputs
2. **Custom kernel correctness**: Optimized implementations match reference implementations
3. **Causal behavior**: Ensuring the model maintains proper causality in sequence processing

### Batched Forward Testing

The `test_batched_forward` function verifies that the model produces identical outputs for the same input, whether processed individually or as part of a batch:

```mermaid
flowchart TD
    A["test_batched_forward"] --> B["Load configuration"]
    B --> C["Initialize model"]
    C --> D["Generate random input_ids"]
    D --> E["Create single example (input_ids_1)"]
    D --> F["Create batch of examples (input_ids_4)"]
    E --> G["Run model on single example"]
    F --> H["Run model on batched examples"]
    G --> I["Compare outputs"]
    H --> I
    I --> J["Assert outputs match exactly"]
```

Sources: [test/test_forward.py:27-54]()

### Custom FFT Convolution Testing

The project includes specialized tests for the custom FFT convolution implementation, which is a critical performance optimization:

1. **SISO Testing**: `test_custom_fftconv_siso` compares the custom FlashFFTConv implementation against a reference implementation for single-input single-output scenarios.

2. **Causality Testing**: `test_custom_fftconv_causality` verifies that the convolution implementation maintains proper causality by ensuring that future inputs don't affect current outputs.

Sources: [test/test_forward.py:57-89]()

## Prefill Testing

Prefill testing is crucial for validating the model's ability to efficiently process long sequences and maintain consistency across different prefill mechanisms.

### Long Sequence Prefill

The `test_long_prefill` function tests the model's ability to handle long sequences (2000 tokens in the test) correctly:

```mermaid
flowchart TD
    A["test_long_prefill"] --> B["Set random seed"]
    B --> C["Load configuration (7b-sh-32k-v1.yml)"]
    C --> D["Set sequence length to 2000"]
    D --> E["Initialize model"]
    E --> F["Convert to bfloat16 precision"]
    F --> G["Move model to device"]
    G --> H["Set model to eval mode"]
    H --> I["Initialize inference params"]
    I --> J["Run forward pass with long sequence"]
    J --> K["Examine outputs"]
```

Sources: [test/test_prefill.py:12-87]()

### FFT vs Recurrence-based Prefill

The `test_recurrent_prefill` function compares two different prefill mechanisms:

1. **FFT-based prefill**: The default approach using FFT for convolution operations
2. **Recurrence-based prefill**: An alternative that uses recurrent computation

The test verifies that both methods produce numerically equivalent results within a specified tolerance:

```mermaid
flowchart TD
    A["test_recurrent_prefill"] --> B["Set random seed"]
    B --> C["Load test configuration"]
    C --> D["Initialize model"]
    D --> E["Run model with FFT-based prefill"]
    E --> F["Save FFT state and logits"]
    F --> G["Switch model to recurrence-based prefill"]
    G --> H["Run model with recurrence-based prefill"]
    H --> I["Save recurrence state and logits"]
    I --> J["Compare states (torch.allclose)"]
    J --> K["Compare logits (torch.allclose)"]
    K --> L["Assert results match within tolerance"]
```

Sources: [test/test_prefill.py:90-234]()

## Testing Coverage

The testing framework covers key components of the StripedHyena model:

```mermaid
graph TD
    subgraph "Testing Framework"
        A["Forward Pass Tests"]
        B["Prefill Tests"]
    end
    
    subgraph "StripedHyena Model"
        C["Embedding Layer"]
        D["AttentionBlock"]
        E["ParallelGatedConvBlock"]
        F["RMSNorm"]
        G["StripedHyena.forward()"]
    end
    
    subgraph "Core Components"
        H["FlashFFTConv"]
        I["Recurrent Prefill"]
        J["FFT-based Prefill"]
    end
    
    A --> G
    A --> H
    B --> I
    B --> J
    
    G --> C
    G --> D
    G --> E
    G --> F
    
    E --> H
    I --> E
    J --> E
```

Sources: [test/test_forward.py:1-118](), [test/test_prefill.py:1-234]()

## Running Tests

Tests can be run using the pytest framework. The verbosity level can be adjusted to display more detailed information during test execution.

Example of running a specific test with verbose output:
```
pytest test/test_prefill.py::test_recurrent_prefill -v
```

The tests include various assertion checks to verify:
- Numerical equivalence (using `torch.allclose` with appropriate tolerances)
- Exact matching (using direct equality comparisons)
- Causality properties (by examining gradients)

Sources: [test/test_prefill.py:135-140](), [test/test_forward.py:53-73]()

## Limitations and Future Improvements

While the current testing framework is comprehensive, potential areas for improvement include:

1. **Parametrized testing**: As noted by the TODO comment in `test_forward.py`, more parametrized tests could be added to improve coverage
2. **Performance testing**: Adding tests specifically for benchmarking performance
3. **Edge cases**: Expanding tests to cover more edge cases and failure modes

Sources: [test/test_forward.py:56-57]()

---

# Page: Forward & Backward Pass Tests

# Forward & Backward Pass Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/test_backward.py](test/test_backward.py)
- [test/test_forward.py](test/test_forward.py)

</details>



This document details the testing framework used to verify the correct functionality of both forward and backward passes through the StripedHyena model. These tests are critical for ensuring model correctness, maintaining numerical stability, and validating optimization techniques.

For information about testing the prefill mechanisms, see [Prefill Tests](#6.2). For testing tools and code quality, see [Development Tools](#6.3).

## Test Framework Overview

The StripedHyena model has a dedicated test suite for verifying computational correctness in both forward and backward propagation. These tests ensure that:

1. Model produces consistent outputs across different batch sizes
2. Custom optimized kernels (like FlashFFTConv) match reference implementations
3. Model components maintain causality (no information leakage from future to past)
4. Gradients flow correctly during backpropagation

```mermaid
flowchart TB
    subgraph "Testing Framework"
        direction TB
        Tests["Test Suite"]
        Tests --> ForwardTests["Forward Pass Tests"]
        Tests --> BackwardTests["Backward Pass Tests"]
        
        subgraph "Forward Pass Tests"
            BatchTest["test_batched_forward()"]
            FFTConvTest["test_custom_fftconv_siso()"]
            CausalityTest["test_custom_fftconv_causality()"]
            HierarchicalTest["test_custom_fftconv_hsiso()"]
        end
        
        subgraph "Backward Pass Tests"
            BackwardSISO["test_custom_fftconv_backward_siso()"]
            BackwardHSISO["test_custom_fftconv_backward_hsiso()"]
        end
        
        RefImpl["Reference Implementations"] --> FFTConvTest
        RefImpl --> HierarchicalTest
    end
    
    subgraph "StripedHyena Model Components"
        Model["StripedHyena Model"]
        FFTConv["FlashFFTConv"]
        Layers["Model Layers"]
        
        Model --> Layers
        Layers --> FFTConv
    end
    
    ForwardTests --> Model
    BackwardTests --> Model
```

Sources: [test/test_forward.py:1-118](), [test/test_backward.py:1-18]()

## Forward Pass Tests

The forward pass tests verify that the model correctly processes inputs and produces the expected outputs.

### Batch Consistency Testing

This test ensures that the model produces identical outputs when processing a single input versus when processing the same input as part of a batch:

```mermaid
flowchart LR
    Input["Input Tensor"] --> Clone["Clone Input"]
    Clone --> SingleBatch["Single Sample (1,seq_len)"]
    Clone --> MultiBatch["Batched Samples (batch_size,seq_len)"]
    
    SingleBatch --> ModelA["StripedHyena Model"]
    MultiBatch --> ModelB["StripedHyena Model\n(Same weights)"]
    
    ModelA --> OutputSingle["Output Logits (Single)"]
    ModelB --> OutputBatch["Output Logits (Batch)"]
    
    OutputSingle --> Compare["Assert torch.allclose()"]
    OutputBatch --> Compare
```

The test loads the model configuration, initializes the model, and verifies that processing a single input produces the same result as when that input is part of a larger batch.

Sources: [test/test_forward.py:27-53]()

### FFT Convolution Testing

The StripedHyena model uses optimized FFT convolution operations. These tests verify that the custom implementation (`FlashFFTConv`) produces results consistent with reference implementations.

#### Single-Input Single-Output (SISO) Testing

This test verifies that the optimized `FlashFFTConv` implementation produces results that match the reference FFT convolution implementation:

```mermaid
flowchart TB
    Input["Input Tensor x"] --> CustomFFT["FlashFFTConv"]
    Input --> RefImpl["Reference FFT Convolution"]
    Kernel["Kernel Tensor h"] --> CustomFFT
    Kernel --> RefImpl
    
    CustomFFT --> CustomOutput["y_fn"]
    RefImpl --> RefOutput["y_ref"]
    
    CustomOutput --> Compare["Assert torch.allclose()"]
    RefOutput --> Compare
```

The reference implementation uses PyTorch's standard FFT functions to compute the convolution in the frequency domain.

Sources: [test/test_forward.py:57-73]()

#### Causality Testing

This test ensures that the FFT convolution maintains causality - a critical property for autoregressive models. It verifies that gradients from an output at position `i` don't flow back to inputs at positions `i+1` and beyond:

```mermaid
flowchart TB
    Input["Input Tensor x"] --> FFTConv["FlashFFTConv"]
    Kernel["Kernel Tensor h"] --> FFTConv
    FFTConv --> Output["Output y"]
    
    Output --> LoopOverPositions["For each position i"]
    LoopOverPositions --> ComputeGrad["Compute gradient of y[i] w.r.t x"]
    ComputeGrad --> VerifyZero["Verify grad[i+1:] = 0"]
```

The test computes gradients using PyTorch's autograd functionality and asserts that there's no gradient flow from future positions.

Sources: [test/test_forward.py:76-89]()

#### Hierarchical SISO Testing

This test verifies the FFT convolution for more complex input structures mirroring those used in the actual model. It tests the convolution operation when applied to hierarchically structured inputs, where the inputs are organized by heads and channels.

Sources: [test/test_forward.py:91-118]()

## Reference Implementations

The tests use reference implementations to validate the correctness of optimized kernels. The primary reference implementation is for FFT convolution:

```python
def ref_fftconv(x, h):
    fft_s = 2 * x.shape[-1]
    x = x.to(torch.float32)
    h = h.to(torch.float32)
    y = torch.fft.irfft(torch.fft.rfft(x, n=fft_s) * torch.fft.rfft(h, n=fft_s) / fft_s, n=fft_s, norm="forward")
    y = y[..., : x.shape[-1]]
    return y
```

This implementation:
1. Converts inputs to float32 for precision
2. Computes the FFT of both input and kernel
3. Performs element-wise multiplication in the frequency domain
4. Applies inverse FFT to get the result
5. Truncates to the original input length

Sources: [test/test_forward.py:18-24]()

## Backward Pass Tests

The backward pass tests are designed to verify that gradients flow correctly through the model, particularly through custom optimized kernels like FlashFFTConv. Currently, the backward test file contains placeholder functions for:

1. `test_custom_fftconv_backward_siso()` - Testing gradient flow through the single-input, single-output FFT convolution
2. `test_custom_fftconv_backward_hsiso()` - Testing gradient flow through the hierarchical FFT convolution

```mermaid
flowchart TB
    subgraph "Backward Pass Testing Structure"
        direction TB
        Input["Input Tensor"] --> CustomImpl["Custom Implementation"]
        Input --> RefImpl["Reference Implementation"]
        
        CustomImpl --> ForwardCustom["Forward Output"]
        RefImpl --> ForwardRef["Forward Output"]
        
        ForwardCustom --> LossCustom["Loss"]
        ForwardRef --> LossRef["Loss"]
        
        LossCustom --> BackwardCustom["Backward (Custom)"]
        LossRef --> BackwardRef["Backward (Reference)"]
        
        BackwardCustom --> GradCustom["Gradients"]
        BackwardRef --> GradRef["Gradients"]
        
        GradCustom --> Compare["Compare Gradients"]
        GradRef --> Compare
    end
```

These tests validate that the optimized implementations correctly propagate gradients, which is essential for training the model.

Sources: [test/test_backward.py:12-17]()

## Test Configuration and Setup

The tests use a specific test configuration file (`./configs/sh-stem-test.yml`) to initialize a smaller version of the StripedHyena model suitable for testing:

```mermaid
flowchart TB
    ConfigFile["sh-stem-test.yml"] --> LoadConfig["Load Configuration"]
    LoadConfig --> ConfigDict["Configuration Dictionary"]
    
    ConfigDict --> ModelParams["Model Parameters"]
    ModelParams --> InitModel["Initialize StripedHyena Model"]
    
    InitModel --> SetDevice["Set to CPU/CUDA"]
    SetDevice --> SetPrecision["Set Precision (float16/32)"]
    SetPrecision --> SetEvalMode["Set to Evaluation Mode"]
    
    SetEvalMode --> RunTests["Run Tests"]
```

The tests set specific PyTorch configurations to ensure deterministic results:
- `torch.backends.cudnn.deterministic = True`
- `torch.backends.cudnn.benchmark = False`

Sources: [test/test_forward.py:27-44]()

## Integration with Development Workflow

These tests are designed to be run as part of the development workflow, ensuring that any changes to the model architecture, implementation details, or optimization techniques don't break the fundamental functionality:

```mermaid
flowchart LR
    CodeChanges["Code Changes"] --> RunTests["Run Tests"]
    RunTests --> TestResults{"Tests Pass?"}
    
    TestResults --> |Yes| Commit["Commit Changes"]
    TestResults --> |No| Debug["Debug Issues"]
    Debug --> FixCode["Fix Code"]
    FixCode --> RunTests
```

The forward and backward pass tests form a critical part of the validation pipeline, ensuring that the model remains mathematically correct while optimization efforts continue.

Sources: [test/test_forward.py:1-118](), [test/test_backward.py:1-18]()

---

# Page: Prefill Tests

# Prefill Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/test_prefill.py](test/test_prefill.py)

</details>



This document details the testing framework for the prefill functionality in the StripedHyena model. Prefill tests verify the correctness and consistency of different prefill mechanisms used during inference. These tests are essential for ensuring that the model maintains consistent outputs regardless of which prefill method is employed.

For information about the prefill mechanisms themselves and how they work, see [Prefill Mechanisms](#4.1).

## Overview of Prefill Testing

Prefill testing verifies that the model behaves correctly when processing longer input sequences. The StripedHyena model uses specialized algorithms to "prefill" the model state when processing long sequences, and these tests ensure that these algorithms produce correct and consistent results.

```mermaid
flowchart TD
    subgraph "Prefill Test Types"
        A["test_long_prefill"] --> B["Tests long sequence processing (2000 tokens)"]
        C["test_recurrent_prefill"] --> D["Tests equivalence between FFT-based and recurrence-based prefill"]
    end

    subgraph "Test Process"
        E["Initialize Model"] --> F["Process Sequence"]
        F --> G["Verify Results"]
    end

    A --> E
    C --> E
```

Sources: [test/test_prefill.py:12-87](), [test/test_prefill.py:90-234]()

## Long Prefill Test

The long prefill test verifies that the model can correctly process sequences of 2000 tokens. This test is particularly important for ensuring that the model's prefill mechanism scales effectively to longer contexts.

```mermaid
flowchart TB
    A["Initialize model with config from 7b-sh-32k-v1.yml"] --> B["Set sequence length to 2000"]
    B --> C["Create input tensor (ones)"]
    C --> D["Convert model to bfloat16 precision"]
    D --> E["Initialize inference parameters"]
    E --> F["Run model forward pass on input"]
    F --> G["Check logits output"]
```

The test initializes a StripedHyena model using a standard configuration file and processes a fixed input sequence to validate the output logits. This ensures the prefill mechanism works correctly for longer contexts.

Sources: [test/test_prefill.py:12-87]()

## Recurrent Prefill Test

The recurrent prefill test compares two prefill methods to ensure they produce numerically equivalent results. This is crucial for validating that optimized prefill methods maintain the same computational behavior as their reference implementations.

```mermaid
flowchart TB
    subgraph "FFT-based Prefill"
        A1["Initialize model"] --> B1["Set prefill_style to default (FFT)"]
        B1 --> C1["Initialize inference parameters"] 
        C1 --> D1["Run model forward pass"]
        D1 --> E1["Store output logits and IIR state"]
    end

    subgraph "Recurrence-based Prefill"
        A2["Same model"] --> B2["Set prefill_style to 'recurrence'"]
        B2 --> C2["Initialize inference parameters"] 
        C2 --> D2["Run model forward pass"]
        D2 --> E2["Store output logits and IIR state"]
    end

    E1 --> F["Compare outputs"]
    E2 --> F
    F --> G["Assert close match (atol=1e-3 for state, atol=1e-4 for logits)"]
```

The test explicitly verifies that:
1. The IIR (Infinite Impulse Response) state matches between methods
2. The output logits match between methods
3. Any numerical differences are within acceptable tolerance thresholds

Sources: [test/test_prefill.py:90-234]()

## Test Implementation Details

### Model Configuration

The tests use different configuration files:
- `7b-sh-32k-v1.yml` for the long prefill test
- `sh-stem-test.yml` for the recurrent prefill test

These configurations define model parameters like sequence length, vocabulary size, and prefill style.

### Testing Methodology

```mermaid
graph TD
    subgraph "StripedHyena Components Tested"
        A["StripedHyena Model"] --> B["Hyena Filters"]
        A --> C["MHA (Multi-Head Attention)"]
        B --> D["IIR States"]
        B --> E["FIR Processing"]
    end

    subgraph "Testing Process"
        F["Model Forward Pass"] --> G["Extract States/Logits"]
        G --> H["Compare Results"]
        H --> I["Assert within Tolerance"]
    end

    D --> G
    C --> G
```

The tests verify correctness through:

1. **State Equivalence**: For the `test_recurrent_prefill` test, the internal states produced by both prefill methods are compared:
   ```python
   assert torch.allclose(state_fft, state_rec, atol=1e-3)
   ```

2. **Output Equivalence**: The output logits from different prefill methods are compared:
   ```python
   assert torch.allclose(logits_fft, logits_rec, atol=1e-4)
   ```

Sources: [test/test_prefill.py:233-234]()

## Relationship to Inference Engine

The prefill tests directly validate the functionality of the inference engine components, particularly focusing on how the model processes input sequences during the initial "prefill" phase of generation.

```mermaid
flowchart LR
    subgraph "StripedHyena Inference"
        A["Inference Engine"] --> B["Prefill Phase"]
        A --> C["Generation Phase"]
        B --> D["FFT-based Prefill"]
        B --> E["Recurrence-based Prefill"]
    end
    
    subgraph "Testing Framework"
        F["test_prefill.py"] --> G["test_long_prefill()"]
        F --> H["test_recurrent_prefill()"]
        G -- "Tests" --> B
        H -- "Validates Equivalence" --> D
        H -- "Validates Equivalence" --> E
    end
```

Sources: [test/test_prefill.py:12-87](), [test/test_prefill.py:90-234]()

## Numerical Precision Considerations

The tests include specific steps to handle numerical precision:

1. **Conversion to bfloat16**: The model is converted to bfloat16 precision except for poles and residues:
   ```python
   model.to_bfloat16_except_poles_residues()
   ```

2. **Tolerance Settings**: The assert statements use tolerance thresholds appropriate for the precision being used:
   - `atol=1e-3` for state comparisons
   - `atol=1e-4` for logit comparisons

These considerations are important because different prefill methods may involve different computational paths with slightly different floating-point behaviors.

Sources: [test/test_prefill.py:29](), [test/test_prefill.py:106](), [test/test_prefill.py:233-234]()

## Summary

The prefill tests in StripedHyena verify two critical aspects of the model's operation:

1. The ability to correctly process long sequences (up to 2000 tokens)
2. The numerical equivalence between different prefill methods (FFT-based and recurrence-based)

These tests ensure that optimizations in the prefill phase maintain the correct behavior of the model, which is essential for reliable text generation, especially when handling longer contexts.

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the development tools and code quality utilities used in the StripedHyena project. These tools ensure consistency, maintainability, and reliability throughout the codebase. For information about testing functionality, see [Forward & Backward Pass Tests](#6.1) and [Prefill Tests](#6.2).

## Overview of Development Toolchain

StripedHyena employs a comprehensive set of development tools to maintain code quality and consistency. These tools are configured through the project's configuration files and integrated into the continuous integration (CI) pipeline.

```mermaid
flowchart TD
    subgraph "Development Environment"
        Dev["Developer"]
        Code["Source Code"]
        Dev -->|writes| Code
        Code -->|formatted by| Black["black"]
        Code -->|imports organized by| Isort["isort"]
        Code -->|spelling checked by| Codespell["codespell"]
    end

    subgraph "CI Pipeline"
        PR["Pull Request"]
        BlackCheck["Black Format Check"]
        IsortCheck["Isort Check"]
        CodespellCheck["Codespell Check"]
        
        PR --> BlackCheck
        PR --> IsortCheck
        PR --> CodespellCheck
        
        BlackCheck -->|pass/fail| CIResult["CI Result"]
        IsortCheck -->|pass/fail| CIResult
        CodespellCheck -->|pass/fail| CIResult
    end
    
    Code -->|committed and pushed| PR
    CIResult -->|feedback| Dev
```

Sources: [pyproject.toml:1-29](), [.github/workflows/style.yml:1-32]()

## Code Formatters

### Black

Black is an opinionated code formatter that automatically formats Python code to conform to a consistent style. In StripedHyena, Black is configured with a line length of 119 characters.

### Isort

Isort is a utility for sorting imports alphabetically and automatically separating them into sections. It's configured to work in harmony with Black's formatting style.

```mermaid
graph TD
    subgraph "Code Formatter Configuration"
        PyProject["pyproject.toml"]
        
        PyProject -->|configures| BlackConfig["[tool.black]\nline-length = 119"]
        PyProject -->|configures| IsortConfig["[tool.isort]\nprofile = 'black'\nline_length = 119\ncombine_as_imports = true\ncombine_star = true"]
    end
    
    subgraph "Formatter Usage"
        Dev["Developer"]
        Code["Python Files"]
        
        Dev -->|edits| Code
        Code -->|formatted by| Black["black"]
        Code -->|imports sorted by| Isort["isort"]
        Black -->|formatted code| FormattedCode["Formatted Code"]
        Isort -->|organized imports| FormattedCode
        FormattedCode -->|reviewed by| Dev
    end
```

Sources: [pyproject.toml:18-25]()

## Code Quality Checks

### Codespell

Codespell is a tool that checks for common misspellings in text files. It helps catch typos in code comments, documentation, and string literals.

| Tool | Purpose | Configuration |
|------|---------|---------------|
| black | Code formatting | line-length = 119 |
| isort | Import organization | profile = "black", line_length = 119, combine_as_imports = true, combine_star = true |
| codespell | Spell checking | only_warn = 1 (in CI) |

Sources: [.github/workflows/style.yml:25-32](), [pyproject.toml:18-25]()

## CI Integration

The development tools are integrated into the continuous integration pipeline through GitHub Actions workflows. This ensures that all code changes adhere to the project's style guidelines before merging.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Repo as "GitHub Repository"
    participant CI as "GitHub Actions"
    participant Tools as "Code Quality Tools"
    
    Dev->>Repo: Push code changes
    Repo->>CI: Trigger workflow
    
    CI->>Tools: Run black check
    Tools-->>CI: Black check results
    
    CI->>Tools: Run isort check
    Tools-->>CI: Isort check results
    
    CI->>Tools: Run codespell check
    Tools-->>CI: Codespell check results
    
    alt All checks pass
        CI->>Repo: Update PR status (success)
        Repo-->>Dev: PR ready for review
    else Any check fails
        CI->>Repo: Update PR status (failure)
        Repo-->>Dev: Fix issues
        Dev->>Repo: Push fixes
    end
```

The GitHub Actions workflow (`style.yml`) defines jobs for each tool:

1. **Black**: Checks code formatting using version 23.12.0
2. **Isort**: Verifies import ordering using version 5.13.2
3. **Codespell**: Identifies potential spelling errors in the codebase

These jobs run on every pull request and push to the main branch, ensuring consistent code quality throughout the development lifecycle.

Sources: [.github/workflows/style.yml:1-32]()

## Tool Configuration and Project Structure

The tools are configured through the `pyproject.toml` file, which serves as a central configuration point for Python projects following PEP 518. This file also contains project metadata and dependencies.

```mermaid
graph TD
    subgraph "Project Configuration"
        PyProject["pyproject.toml"]
        PyProject -->|defines| ProjectMeta["Project Metadata\n- name: stripedhyena\n- version: 0.2.1"]
        PyProject -->|defines| Dependencies["Dependencies\n- transformers\n- tokenizers\n- flash_attn>=2.0.0"]
        PyProject -->|configures| DevTools["Development Tools"]
    end
    
    subgraph "Development Tools"
        DevTools -->|configures| Black["black"]
        DevTools -->|configures| Isort["isort"]
        DevTools -->|used with| GHActions["GitHub Actions"]
    end
    
    subgraph "GitHub Actions"
        GHActions -->|runs| BlackCheck["Black Check Job"]
        GHActions -->|runs| IsortCheck["Isort Check Job"]
        GHActions -->|runs| CodespellCheck["Codespell Job"]
    end
```

Sources: [pyproject.toml:1-29](), [.github/workflows/style.yml:1-32]()

## Getting Started with Development Tools

For developers working on the StripedHyena project, these tools can be installed and used locally to ensure code quality before committing changes:

1. **Installing the tools:**
   ```
   pip install black==23.12.0 isort==5.13.2 codespell
   ```

2. **Using the tools:**
   - Format code with Black: `black .`
   - Sort imports with isort: `isort .`
   - Check spelling with codespell: `codespell`

3. **Pre-commit setup:**
   It's recommended to set up these tools as pre-commit hooks to automatically check code quality before commits.

By consistently using these development tools, contributors help maintain a clean, consistent codebase that adheres to the project's style guidelines.

Sources: [pyproject.toml:18-25](), [.github/workflows/style.yml:1-32]()