<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/llama2.c · page 1 Overview · fetched 2026-11-26 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a high-level introduction to the llama2.c repository, its architecture, and key components. llama2.c is a minimalist, full-stack solution for training and running Llama 2 language models with a focus on simplicity and minimal dependencies.

For installation instructions, see [Installation & Setup](#1.1). For details about the repository structure, see [Repository Structure](#1.2).

## Purpose and Scope

llama2.c allows you to:

1. Train the Llama 2 architecture in PyTorch (with varying model sizes)
2. Export trained models to an optimized binary format
3. Run inference using a simple 700-line C implementation with no dependencies
4. Use both custom-trained models and Meta's official Llama 2 models

The project emphasizes readability, hackability, and educational value over maximizing performance. It is designed to serve as a reference implementation that can be easily understood and modified for specific applications.

Sources: [README.md:7-13]()

## System Architecture Overview

llama2.c consists of four main subsystems working together to provide a complete pipeline from training to inference.

### High-Level System Architecture

```mermaid
graph TD
    subgraph "Training System"
        direction TB
        train["train.py"]
        model["model.py"]
        tinystories["tinystories.py"]
        configurator["configurator.py"]
    end
    
    subgraph "Model Export"
        direction TB
        export["export.py"]
    end
    
    subgraph "Inference Engines"
        direction TB
        run["run.c"]
        runq["runq.c"]
        tokenizer["tokenizer.py"]
        win["win.c"]
    end
    
    subgraph "Build System"
        direction TB
        makefile["Makefile"]
        build_msvc["build_msvc.bat"]
    end
    
    train --> export
    model --> train
    model --> export
    tinystories --> train
    configurator --> train
    export --> run
    export --> runq
    tokenizer --> run
    tokenizer --> runq
    win --> run
    win --> runq
    makefile --> run
    makefile --> runq
```

Sources: [README.md:9-13](), [README.md:160-200]()

### Data and Process Flow

The following diagram illustrates how data flows through the system from raw text to generated output:

```mermaid
flowchart LR
    subgraph "Data Processing"
        direction TB
        raw_data["Raw Text Data"] --> tinystories["tinystories.py"]
        tinystories --> tokenize["Tokenize Data"]
        tinystories --> train_tokenizer["Train Custom Tokenizer"]
        train_tokenizer --> tokenizer_model["tokenizer.model"]
        tokenizer_model --> tokenize
    end
    
    subgraph "Model Training"
        direction TB
        tokenized_data["Tokenized Data"] --> train["train.py"]
        train --> pytorch_model["PyTorch Model"]
    end
    
    subgraph "Model Conversion"
        direction TB
        pytorch_model --> export["export.py"]
        meta_model["Meta's Llama2 Model"] --> export
        export -- "v1 (float32)" --> model_bin["model.bin"]
        export -- "v2 (int8 quantized)" --> model_q_bin["model_q.bin"]
    end
    
    subgraph "Inference"
        direction TB
        model_bin --> run["run.c"]
        model_q_bin --> runq["runq.c"]
        prompt["User Prompt"] --> run
        prompt --> runq
        run --> output["Generated Text"]
        runq --> output
    end
    
    tokenized_data --> train
    tokenizer_model --> run
    tokenizer_model --> runq
```

Sources: [README.md:31-65](), [README.md:117-141]()

## Core Components

### Inference Engines

The core of the project consists of two C implementations:

1. **Full-precision inference engine** (`run.c`): Implements the Llama 2 architecture in pure C using float32 precision. This provides a clean reference implementation with good readability.

2. **Quantized inference engine** (`runq.c`): Implements int8 quantized inference for improved performance and smaller model size (at a slight quality cost).

Both engines implement the same architecture and API but differ in their numerical precision and performance characteristics.

Sources: [README.md:117-141]()

### Training System

The training system is implemented in Python and enables:

1. Training models from scratch on custom datasets
2. Fine-tuning existing models
3. Distributed training support
4. Comprehensive monitoring and logging

The training system is centered around `train.py`, which defines the training loop, and `model.py`, which implements the Llama 2 architecture in PyTorch.

Sources: [README.md:160-176]()

### Model Export

The `export.py` script serves as a bridge between training and inference:

1. Converts PyTorch models to the binary format expected by the C inference engines
2. Supports loading models from various sources (Meta's Llama 2, custom trained models)
3. Provides multiple export versions:
   - v1: Full-precision (float32) format for `run.c`
   - v2: Quantized (int8) format for `runq.c`

Sources: [README.md:68-76](), [README.md:117-141]()

### Tokenizer

The tokenizer is a critical component that:

1. Handles conversion between text and token IDs
2. Supports both the default Llama 2 tokenizer (32,000 tokens) and custom-trained tokenizers
3. Enables efficient compression of text for domain-specific applications

Sources: [README.md:204-244]()

### Component Relationships

```mermaid
classDiagram
    class "Transformer" {
        +forward(tokens)
        +generate(input_ids, max_new_tokens)
    }
    
    class "Tokenizer" {
        +encode(text)
        +decode(tokens)
        +export()
    }
    
    class "DataPipeline" {
        +download()
        +train_vocab()
        +pretokenize()
    }
    
    class "InferenceEngine" {
        +build_transformer()
        +forward()
        +generate()
        +sample()
    }
    
    class "ModelExport" {
        +model_export()
        +version1_export()
        +version2_export()
        +load_checkpoint()
    }
    
    class "BuildSystem" {
        +compile()
        +optimize()
    }
    
    Transformer <-- DataPipeline : "trains"
    Transformer --> ModelExport : "exports"
    Tokenizer <-- DataPipeline : "creates"
    ModelExport --> InferenceEngine : "feeds"
    Tokenizer --> InferenceEngine : "supports"
    BuildSystem --> InferenceEngine : "compiles"
```

Sources: [README.md:9-13](), [README.md:117-141](), [README.md:160-200]()

## Supported Models

llama2.c supports several model types:

### TinyStories Models

These are small models trained from scratch on the TinyStories dataset, suitable for demonstration purposes and learning:

| Model | Parameters | Dimensions | Layers | Heads | Context Length |
|-------|------------|------------|--------|-------|----------------|
| 260K  | 260K       | 64         | 5      | 8     | 512            |
| 15M   | 15M        | 288        | 6      | 6     | 256            |
| 42M   | 42M        | 512        | 8      | 8     | 1024           |
| 110M  | 110M       | 768        | 12     | 12    | 1024           |

### Meta's Llama 2 Models

The repository can also load and run Meta's official Llama 2 models:

1. Base models (7B, 13B, 70B)
2. Chat models (7B-chat, 13B-chat, 70B-chat)
3. Code Llama models

Note: Currently, models larger than 7B may experience performance issues due to the full-precision (fp32) inference.

Sources: [README.md:147-156](), [README.md:67-86]()

## Cross-Platform Support

The build system accommodates different platforms and optimization levels:

```mermaid
flowchart TD
    subgraph "Build System"
        makefile["Makefile"]
    end
    
    subgraph "Build Targets"
        run["run - Default build"]
        runq["runq - Quantized inference"]
        rundebug["rundebug - Debug build"]
        runfast["runfast - Optimized build"]
        runomp["runomp - OpenMP parallelization"]
        win64["win64 - Windows build"]
    end
    
    subgraph "Platforms"
        linux["Linux"]
        macos["macOS"]
        windows["Windows"]
    end
    
    makefile --> run & runq & rundebug & runfast & runomp & win64
    
    run --> linux & macos
    runq --> linux & macos
    rundebug --> linux & macos
    runfast --> linux & macos
    runomp --> linux & macos
    win64 --> windows
```

Sources: [README.md:246-289]()

## Performance Considerations

Several optimization options are available:

1. **Compiler optimizations**: `-O3`, `-Ofast`, `-march=native`
2. **Parallelization**: OpenMP support for multi-threading
3. **Quantization**: int8 quantization for smaller model size and faster inference
4. **Platform-specific builds**: Optimized compilation for different platforms

On supported hardware, the quantized inference can achieve up to 3X speedup compared to full-precision, while reducing model size by 4X.

Sources: [README.md:246-289](), [README.md:117-141]()

---

