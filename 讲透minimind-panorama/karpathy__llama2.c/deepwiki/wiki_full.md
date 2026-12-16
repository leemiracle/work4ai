# Page: Overview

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

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides comprehensive instructions for installing and setting up the llama2.c repository on various platforms. It covers the initial setup process, compilation options, and preparing your environment to run Llama 2 models. For information about the repository structure, see [Repository Structure](#1.2), and for details on how to use the inference engines after installation, see [Using the Inference Engines](#2.4).

## System Requirements

Before installation, ensure your system meets the following requirements:

```mermaid
flowchart TD
    subgraph "System Requirements"
        os["Operating Systems"] --> linux["Linux"]
        os --> macos["macOS"]
        os --> windows["Windows"]
        
        compiler["Compilers"] --> gcc["GCC"]
        compiler --> clang["Clang"]
        compiler --> msvc["MSVC (Windows)"]
        
        hardware["Hardware"] --> cpu["CPU with reasonable specs"]
        hardware --> memory["Sufficient RAM for model size"]
        hardware --> disk["Storage space for models"]
    end
```

Sources: [README.md:9-13](), [Makefile:1-4]()

## Installation Steps

### 1. Clone the Repository

First, navigate to the folder where you want to install the repository and clone it:

```bash
git clone https://github.com/karpathy/llama2.c.git
cd llama2.c
```

Sources: [README.md:19-28]()

### 2. Install Dependencies

Install the required Python dependencies:

```bash
pip install -r requirements.txt
```

The dependencies include:

| Package | Version | Purpose |
|---------|---------|---------|
| numpy | 1.23.5 | Numerical operations |
| pytest | 7.4.0 | Testing framework |
| Requests | 2.31.0 | HTTP requests (for downloading models) |
| sentencepiece | 0.1.99 | Tokenization |
| torch | 2.0.1 | PyTorch for model training |
| tqdm | 4.64.1 | Progress bars |
| wandb | 0.15.5 | Experiment tracking |

Sources: [requirements.txt:1-7]()

## Compilation Options

The repository provides several compilation options via the Makefile to optimize performance for different platforms and use cases.

```mermaid
flowchart LR
    subgraph "Build System"
        direction TB
        make["make command"] --> targets["Compilation Targets"]
        
        targets --> basic["run: Basic build"]
        targets --> debug["rundebug: Debug build"]
        targets --> fast["runfast: Fast build (-Ofast)"]
        targets --> mp["runomp: OpenMP multithreaded"]
        targets --> win["win64: Windows build"]
        targets --> gnu["rungnu: GNU standard compatibility"]
        targets --> ompgnu["runompgnu: GNU with OpenMP"]
    end
    
    subgraph "Output Binaries"
        direction TB
        run["run: Full precision (fp32)"]
        runq["runq: Quantized (int8)"]
    end
    
    targets --> run
    targets --> runq
```

Sources: [Makefile:5-53](), [README.md:246-290]()

### Basic Compilation

For basic compilation that works on most systems:

```bash
make run
```

This will compile both the full precision (`run`) and quantized (`runq`) inference engines with `-O3` optimization.

Sources: [Makefile:6-9](), [README.md:37-42]()

### Optimized Compilation

For better performance, use:

```bash
make runfast
```

This uses the `-Ofast` flag which enables aggressive optimizations that disregard strict standards compliance but can significantly improve performance.

Sources: [Makefile:26-29](), [README.md:243-258]()

### Debug Build

For debugging purposes:

```bash
make rundebug
```

This builds with debugging symbols, which is useful for memory leak analysis with tools like Valgrind.

Sources: [Makefile:13-15]()

### OpenMP Multithreaded Build

For multi-threaded execution:

```bash
make runomp
```

When running, specify the number of threads:

```bash
OMP_NUM_THREADS=4 ./run model.bin
```

Sources: [Makefile:34-37](), [README.md:266-290]()

## Platform-Specific Setup

```mermaid
flowchart TD
    subgraph "Platform Setup Flow"
        start["Choose Platform"] --> platform{"Platform Type"}
        
        platform -->|"Linux/macOS"| unix["Standard Compilation"]
        platform -->|"Windows"| win["Windows Compilation"]
        
        unix --> unixOpt{"Optimization Level"}
        unixOpt -->|"Standard"| makeRun["make run"]
        unixOpt -->|"Debug"| makeDebug["make rundebug"]
        unixOpt -->|"Fast"| makeFast["make runfast"]
        unixOpt -->|"Multi-threaded"| makeOmp["make runomp"]
        
        win --> winOpt{"Build Method"}
        winOpt -->|"MSVC"| msvc["build_msvc.bat"]
        winOpt -->|"MinGW"| makeWin["make win64"]
        
        makeRun --> binaries["run & runq binaries"]
        makeDebug --> binaries
        makeFast --> binaries
        makeOmp --> binaries
        msvc --> winBin["run.exe & runq.exe"]
        makeWin --> winBin
    end
```

Sources: [README.md:282-288](), [Makefile:39-42]()

### Windows

For Windows, you have two options:

1. Using Visual Studio Command Prompt:
   ```bash
   build_msvc.bat
   ```

2. Using MinGW compiler (from Linux or Windows):
   ```bash
   make win64
   ```

The MSVC build automatically uses OpenMP and the appropriate number of threads for your CPU unless you set the `OMP_NUM_THREADS` environment variable.

Sources: [README.md:284-285](), [Makefile:39-42]()

### CentOS 7/Amazon Linux 2018

For older Linux distributions, use:

```bash
make rungnu
```

Or with OpenMP:

```bash
make runompgnu
```

Sources: [README.md:286-286](), [Makefile:46-53]()

### macOS

For macOS with OpenMP:

```bash
brew install llvm
make runomp CC=/opt/homebrew/opt/llvm/bin/clang
```

Sources: [README.md:288-288]()

## Model Setup

After installation, you'll need to obtain a model to run inference.

```mermaid
flowchart LR
    subgraph "Model Acquisition Process"
        direction TB
        start["Choose Model Source"] --> source{"Source Type"}
        
        source -->|"Pre-trained"| download["Download Model"]
        source -->|"Meta Llama 2"| export["Export Model"]
        source -->|"Custom"| train["Train Custom Model"]
        
        download --> downloaded["Downloaded .bin File"]
        export --> exported["Exported .bin File"]
        train --> trained["Trained Model"]
        
        downloaded --> ready["Ready for Inference"]
        exported --> ready
        trained --> ready
    end
```

Sources: [README.md:30-65](), [README.md:68-104](), [README.md:159-182]()

### Downloading Pre-trained Models

For a quick start, download one of the pre-trained TinyStories models:

```bash
# 15M parameter model
wget https://huggingface.co/karpathy/tinyllamas/resolve/main/stories15M.bin

# 42M parameter model
wget https://huggingface.co/karpathy/tinyllamas/resolve/main/stories42M.bin

# 110M parameter model
wget https://huggingface.co/karpathy/tinyllamas/resolve/main/stories110M.bin
```

Sources: [README.md:31-48](), [README.md:148-157]()

### Exporting Meta's Llama 2 Models

To use Meta's Llama 2 models:

1. Obtain the checkpoints following [Meta's instructions](https://github.com/facebookresearch/llama)
2. Export the model to llama2.c format:

```bash
python export.py llama2_7b.bin --meta-llama path/to/llama/model/7B
```

For the chat variant:

```bash
python export.py llama2_7b_chat.bin --meta-llama /path/to/7B-chat
```

Sources: [README.md:68-98]()

### Quantized Models

For improved performance with larger models, export to int8 quantized format:

```bash
python export.py llama2_7b_q80.bin --version 2 --meta-llama path/to/llama/model/7B
```

Run with the quantized inference engine:

```bash
./runq llama2_7b_q80.bin
```

Sources: [README.md:117-140]()

## Custom Tokenizers

You can train custom tokenizers for specialized tasks:

```bash
# Download dataset
python tinystories.py download

# Train a custom vocabulary
python tinystories.py train_vocab --vocab_size=4096

# Pretokenize the dataset
python tinystories.py pretokenize --vocab_size=4096
```

Export the tokenizer to binary format:

```bash
python tokenizer.py --tokenizer-model=data/tok4096.model
```

Use the custom tokenizer during inference:

```bash
./run model.bin -z data/tok4096.bin
```

Sources: [README.md:204-244]()

## Verification and Testing

To verify your installation works correctly:

```bash
# Run Python tests
pip install pytest
pytest

# Run C tests
make testcc
```

For more verbose C tests:

```bash
make testcc VERBOSITY=1
```

Sources: [README.md:291-307](), [Makefile:66-71]()

## Running Inference

After successful installation and setup, run inference:

```bash
# Basic inference
./run stories42M.bin

# With sampling parameters and prompt
./run stories42M.bin -t 0.8 -n 256 -i "One day, Lily met a Shoggoth"

# With top-p sampling (recommended)
./run stories42M.bin -t 1.0 -p 0.9

# Chat with chat model
./run llama2_7b_chat.bin -m chat
```

Sources: [README.md:41-65](), [README.md:94-98]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)

</details>



This document provides an overview of the llama2.c repository organization and its main components. It explains the file structure, the purpose of key files, and how they interact to form a complete system for training and running Llama 2 language models. For information about building and running the inference engines, see [Inference Engines](#2).

## Overview

The llama2.c repository is organized as a "fullstack" solution for working with Llama 2 language models, with a focus on minimalism and simplicity. The repository contains components for training models, exporting them to an optimized format, and running inference with minimal dependencies.

```mermaid
graph TD
    subgraph "Repository Structure"
        direction TB
        root["llama2.c Repository"]
        
        inference["Inference Engines"]
        training["Training System"]
        export["Model Export"]
        tokenization["Tokenization"]
        build["Build System"]
        utils["Utilities"]
        testing["Testing"]
        
        root --> inference
        root --> training
        root --> export
        root --> tokenization
        root --> build
        root --> utils
        root --> testing
    end
```

Sources: [README.md:1-26]()

## Core Components

The repository is structured around several core components that work together to provide a complete workflow for Llama 2 models.

### Inference Engines

The C implementation of the inference engines is the central focus of the repository:

- **run.c**: Full-precision (fp32) inference engine (~700 lines of pure C)
- **runq.c**: Quantized (int8) inference engine for improved performance
- **win.c**: Windows compatibility layer

Sources: [README.md:7-13](), [README.md:117-142]()

### Training System

The Python training system enables training models from scratch or fine-tuning existing ones:

- **train.py**: Main script for training models
- **model.py**: Implementation of the Transformer model architecture
- **configurator.py**: Handles configuration and hyperparameters

Sources: [README.md:159-176]()

### Data Preparation

Tools for preparing and processing training data:

- **tinystories.py**: Handles downloading, preparing, and tokenizing the TinyStories dataset
- Support for custom tokenizer training

Sources: [README.md:204-243]()

### Model Export

Bridge between training and inference:

- **export.py**: Converts models from various sources (Meta's Llama 2, custom trained models) into optimized binary formats

Sources: [README.md:68-86](), [README.md:125-131]()

### Tokenization

Tokenization support for both training and inference:

- **tokenizer.py**: Implementation of tokenizer functionality, supports both the default Llama 2 tokenizer and custom-trained tokenizers

Sources: [README.md:204-244]()

### Utilities

Additional tools for working with models:

- **sample.py**: Script for sampling from trained models using PyTorch
- **run.ipynb**: Jupyter notebook for easy model inference

Sources: [README.md:194-201]()

### Testing

Testing infrastructure to ensure code correctness:

- **test.c**: C-based tests for the inference engines
- **test_all.py**: Python tests that verify correctness by comparing C and Python implementations

Sources: [README.md:290-307]()

## File Organization

The repository has a flat file structure with most files in the root directory:

```mermaid
graph TD
    subgraph "File Organization"
        direction TB
        
        cFiles["C Files"]
        pyFiles["Python Files"]
        buildFiles["Build Files"]
        docFiles["Documentation"]
        dataDir["data/ Directory"]
        
        cFiles --> run["run.c<br/>Core inference engine"]
        cFiles --> runq["runq.c<br/>Quantized inference"]
        cFiles --> win["win.c<br/>Windows compatibility"]
        cFiles --> test["test.c<br/>C tests"]
        
        pyFiles --> train["train.py<br/>Training script"]
        pyFiles --> model["model.py<br/>Model definition"]
        pyFiles --> export["export.py<br/>Model export"]
        pyFiles --> tokenizer["tokenizer.py<br/>Tokenization"]
        pyFiles --> tinystories["tinystories.py<br/>Dataset handling"]
        pyFiles --> sample["sample.py<br/>Sampling utility"]
        pyFiles --> testpy["test_all.py<br/>Python tests"]
        pyFiles --> configurator["configurator.py<br/>Training configuration"]
        
        buildFiles --> makefile["Makefile<br/>Build targets"]
        buildFiles --> msvc["build_msvc.bat<br/>Windows build"]
        
        docFiles --> readme["README.md<br/>Main documentation"]
        
        dataDir --> tokenizerData["Tokenizer models"]
        dataDir --> trainingData["Training data"]
    end
```

Sources: [README.md:1-416](), [Makefile:1-77]()

## Data Flow

The following diagram illustrates how data flows through the system, from training to inference:

```mermaid
flowchart LR
    subgraph "Training Pipeline"
        direction TB
        rawData["Raw Text Data"] --> tinystoriesPy["tinystories.py<br/>download()"]
        tinystoriesPy --> trainVocab["tinystories.py<br/>train_vocab()"]
        trainVocab --> pretokenize["tinystories.py<br/>pretokenize()"]
        pretokenize --> trainPy["train.py"]
        trainPy --> modelCheckpoint["model.pt<br/>PyTorch checkpoint"]
    end
    
    subgraph "Export Pipeline"
        direction TB
        modelCheckpoint --> exportPy["export.py"]
        metaModel["Meta's Llama 2 Model"] --> exportPy
        exportPy --> modelBin["model.bin<br/>FP32 Format"]
        exportPy --> modelQBin["model_q.bin<br/>INT8 Format"]
    end
    
    subgraph "Inference Pipeline"
        direction TB
        modelBin --> runC["run.c"]
        modelQBin --> runqC["runq.c"]
        tokenizerBin["tokenizer.bin"] --> runC
        tokenizerBin --> runqC
        runC --> output["Generated Text"]
        runqC --> output
    end
```

Sources: [README.md:30-65](), [README.md:117-142](), [README.md:159-201](), [README.md:204-244]()

## Build System

The Makefile provides various build targets for different platforms and optimization levels:

| Target | Description | Command |
|--------|-------------|---------|
| `run` | Basic build with -O3 optimization | `make run` |
| `rundebug` | Debug build | `make rundebug` |
| `runfast` | Optimized build with -Ofast | `make runfast` |
| `runomp` | Build with OpenMP support for multithreading | `make runomp` |
| `win64` | Build for Windows using MinGW | `make win64` |
| `rungnu` | Build with GNU11 standard for compatibility | `make rungnu` |
| `runompgnu` | Build with GNU11 and OpenMP | `make runompgnu` |
| `test` | Run Python tests | `make test` |
| `testc` | Run only C implementation tests | `make testc` |
| `testcc` | Run C tests without Python | `make testcc` |

```mermaid
flowchart TD
    subgraph "Build System"
        direction TB
        makefile["Makefile"]
        msvc["build_msvc.bat"]
        
        makefile --> basicBuild["make run<br/>Basic optimization"]
        makefile --> fastBuild["make runfast<br/>Maximum optimization"]
        makefile --> ompBuild["make runomp<br/>Multi-threaded"]
        makefile --> winBuild["make win64<br/>Windows build"]
        makefile --> gnuBuild["make rungnu<br/>Amazon Linux/CoreOS"]
        
        msvc --> winMsvc["Windows MSVC build"]
    end
```

Sources: [Makefile:1-77](), [README.md:246-288]()

## Model Files and Formats

The repository works with several types of model files:

| File Format | Description | Creation Method |
|-------------|-------------|----------------|
| `.pt` | PyTorch model checkpoint | Output from `train.py` |
| `.bin` (v1) | FP32 model in llama2.c format | Created by `export.py` |
| `.bin` (v2) | INT8 quantized model | Created by `export.py --version 2` |
| `.model` | SentencePiece tokenizer model | Created by `tinystories.py train_vocab` |
| `.bin` (tokenizer) | Tokenizer in llama2.c format | Created by `tokenizer.py` |

Sources: [README.md:68-86](), [README.md:117-142](), [README.md:204-244]()

## Cross-Platform Support

The repository is designed to work across multiple platforms:

```mermaid
flowchart LR
    subgraph "Platform Support"
        direction TB
        buildSystem["Build System"]
        
        buildSystem --> linux["Linux Support<br/>gcc/clang"]
        buildSystem --> macos["macOS Support<br/>clang"]
        buildSystem --> windows["Windows Support<br/>MSVC/MinGW"]
        
        linux --> linuxBasic["Standard Build"]
        linux --> linuxOmp["OpenMP Build"]
        linux --> linuxGnu["GNU Compatibility"]
        
        macos --> macBasic["Standard Build"]
        macos --> macOmp["OpenMP Build<br/>(brew llvm)"]
        
        windows --> winMsvc["MSVC Build<br/>(build_msvc.bat)"]
        windows --> winMinGW["MinGW Build<br/>(make win64)"]
    end
```

Sources: [README.md:282-288](), [Makefile:40-53]()

## Related Components

The repository is part of a broader ecosystem:

1. **Original Models**: Meta's Llama 2 models that can be converted and run
2. **TinyStories**: Training dataset for small models
3. **TinyLlamas**: Small pretrained models that can be downloaded and run

Sources: [README.md:30-65](), [README.md:147-155]()

---

# Page: Inference Engines

# Inference Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run.c](run.c)
- [runq.c](runq.c)

</details>



The inference engines in the llama2.c repository are responsible for executing (inferencing) Llama 2 models to generate text outputs. This document provides a technical overview of the two primary inference implementations: the full precision engine (`run.c`) and the quantized engine (`runq.c`).

For information about training models that can be run with these inference engines, see [Training System](#3). For converting models between formats, see [Model Export](#4).

## Core Architecture

The inference engines are designed with a focus on simplicity, readability, and minimal dependencies. Both engines share the same core architecture while differing in their numerical precision and memory usage characteristics.

### Key Components Diagram

```mermaid
graph TD
    subgraph "Inference Architecture"
        TokenIn["Input Token"] --> Forward["forward()"]
        Forward --> Logits["Output Logits"]
        Logits --> Sampler["sample()"]
        Sampler --> TokenOut["Next Token"]
        TokenOut --> Forward
        
        ModelWeights["TransformerWeights"] --> Forward
        KVCache["Key-Value Cache"] --> Forward
        Forward --> KVCache
    end
    
    subgraph "Higher Level APIs"
        Generate["generate()"] --> TokenIn
        TokenOut --> Tokenizer["decode()"]
        Tokenizer --> Text["Generated Text"]
        Chat["chat()"] --> Generate
    end
```

Sources: [run.c:231-362](), [runq.c:344-481]()

### Core Data Structures

Both inference engines operate on the same fundamental structures:

```mermaid
classDiagram
    class Config {
        +int dim
        +int hidden_dim
        +int n_layers
        +int n_heads
        +int n_kv_heads
        +int vocab_size
        +int seq_len
    }
    
    class Transformer {
        +Config config
        +TransformerWeights weights
        +RunState state
        +int fd
        +float* data
        +ssize_t file_size
        +build_transformer()
        +free_transformer()
    }
    
    class RunState {
        +float* x
        +float* xb
        +float* att
        +float* logits
        +float* key_cache
        +float* value_cache
    }
    
    class Tokenizer {
        +char** vocab
        +float* vocab_scores
        +int vocab_size
        +encode()
        +decode()
    }
    
    class Sampler {
        +float temperature
        +float topp
        +unsigned long long rng_state
        +sample()
    }
    
    Transformer *-- Config
    Transformer *-- RunState
    Transformer *-- "TransformerWeights"
```

Sources: [run.c:19-75](), [runq.c:24-89]()

## Execution Flow

The inference engines follow a consistent execution flow for generating text:

```mermaid
flowchart TD
    Start["Initialize"] --> LoadModel["Load Model Checkpoint"]
    LoadModel --> AllocateBuffers["Allocate RunState Buffers"]
    AllocateBuffers --> EncodePrompt["Encode Prompt to Tokens"]
    EncodePrompt --> Loop["Main Generation Loop"]
    
    subgraph "Main Loop"
        Token["Current Token"] --> ForwardPass["Run Forward Pass"]
        ForwardPass --> GetLogits["Get Output Logits"]
        GetLogits --> SampleNext["Sample Next Token"]
        SampleNext --> Decode["Decode Token to Text"]
        Decode --> Output["Output Text Piece"]
        Output --> NextToken["Advance to Next Token"]
        NextToken --> Token
    end
    
    Loop --> Cleanup["Free Resources"]
```

Sources: [run.c:729-784](), [runq.c:848-903]()

## Full Precision Engine (run.c)

The full precision engine implements the Llama 2 architecture using 32-bit floating point operations throughout the entire calculation pipeline. This approach prioritizes accuracy and simplicity over memory efficiency.

### TransformerWeights Structure (Full Precision)

In the full precision engine, weights are stored directly as float arrays:

```mermaid
classDiagram
    class TransformerWeights {
        +float* token_embedding_table
        +float* rms_att_weight
        +float* rms_ffn_weight
        +float* wq
        +float* wk
        +float* wv
        +float* wo
        +float* w1
        +float* w2
        +float* w3
        +float* rms_final_weight
        +float* wcls
    }
```

Sources: [run.c:29-48]()

### Memory Mapping

The full precision engine maps the model file directly into memory for efficient loading:

```mermaid
flowchart LR
    subgraph "Model File"
        Config["Config Header"]
        WeightsData["Raw Weight Data"]
    end
    
    subgraph "Mapped Memory"
        MappedConfig["Config"]
        TokenEmbedding["Token Embedding Table"]
        AttentionWeights["Attention Weights"]
        FFNWeights["FFN Weights"]
        NormWeights["Normalization Weights"]
    end
    
    Config --> MappedConfig
    WeightsData --> TokenEmbedding
    WeightsData --> AttentionWeights
    WeightsData --> FFNWeights
    WeightsData --> NormWeights
```

Sources: [run.c:142-162]()

## Quantized Engine (runq.c)

The quantized engine uses 8-bit integer precision for weights and activations, significantly reducing memory usage and improving computation speed. This is achieved by quantizing weights and dynamically quantizing activations during the forward pass.

### Quantization Approach

```mermaid
flowchart LR
    subgraph "Quantization Process"
        FloatWeights["Float32 Weights"] --> GroupWeights["Group into Chunks"]
        GroupWeights --> FindScaleFactor["Find Max Absolute Value"]
        FindScaleFactor --> CalculateScale["Scale = Max / 127.0"]
        CalculateScale --> QuantizeValues["Quantize to int8"]
    end
    
    subgraph "Storage Format"
        Int8Values["Int8 Values"]
        ScaleFactors["Float Scale Factors"]
    end
    
    QuantizeValues --> Int8Values
    CalculateScale --> ScaleFactors
```

Sources: [runq.c:139-171]()

### QuantizedTensor Structure

The primary difference in the quantized engine is the introduction of the `QuantizedTensor` structure:

```mermaid
classDiagram
    class QuantizedTensor {
        +int8_t* q
        +float* s
    }
    
    class TransformerWeights {
        +QuantizedTensor* q_tokens
        +float* token_embedding_table
        +float* rms_att_weight
        +float* rms_ffn_weight
        +QuantizedTensor* wq
        +QuantizedTensor* wk
        +QuantizedTensor* wv
        +QuantizedTensor* wo
        +QuantizedTensor* w1
        +QuantizedTensor* w2
        +QuantizedTensor* w3
        +float* rms_final_weight
        +QuantizedTensor* wcls
    }
```

Sources: [runq.c:34-60]()

### Quantized Matrix Multiplication

The quantized engine performs efficient int8 matrix multiplication:

```mermaid
flowchart TD
    subgraph "Full Precision matmul"
        FPInputs["Float Inputs"] --> FPComputation["Float Matrix Multiplication"]
        FPComputation --> FPOutput["Float Output"]
    end
    
    subgraph "Quantized matmul"
        Input["Float Input"] --> Quantize["Quantize Input to int8"]
        Quantize --> Int8Computation["Int8 Matrix Multiplication"]
        Int8Computation --> Accumulate["Accumulate with Scale Factors"]
        Accumulate --> QOutput["Float Output"]
    end
```

Sources: [runq.c:317-342](), [run.c:217-229]()

## Shared Neural Network Operations

Both engines implement the core neural network operations needed for the Llama 2 architecture:

| Operation | Description | Implementation |
|-----------|-------------|----------------|
| RMSNorm | Root Mean Square Normalization | [run.c:182-195](), [runq.c:282-295]() |
| Softmax | Converts logits to probabilities | [run.c:197-215](), [runq.c:297-315]() |
| Attention | Multi-head attention mechanism | [run.c:281-319](), [runq.c:397-434]() |
| RoPE | Rotary Positional Encoding | [run.c:264-279](), [runq.c:373-387]() |
| Feed Forward | SwiGLU activation in MLP | [run.c:331-353](), [runq.c:454-466]() |

## Memory Consumption Comparison

Memory usage differs significantly between the two engines:

| Engine | Weight Storage | File Size | Memory Usage | Speed |
|--------|---------------|-----------|--------------|-------|
| Full Precision (run.c) | 4 bytes per parameter | 26GB for 7B model | Higher | Baseline |
| Quantized (runq.c) | ~1.03 bytes per parameter | 6.7GB for 7B model | ~4x lower | ~3x faster |

Sources: [README.md:119-140]()

## Key-Value Cache Management

Both engines implement a key-value cache to avoid recomputing attention for previous tokens:

```mermaid
flowchart LR
    subgraph "KV-Cache Structure"
        direction TB
        KeyCache["Key Cache (layers × seq_len × kv_dim)"]
        ValueCache["Value Cache (layers × seq_len × kv_dim)"]
    end
    
    subgraph "Cache Usage"
        StoreKV["Store K,V at current position"]
        UseKV["Reuse cached K,V for previous positions"]
    end
    
    ForwardPass["Forward Pass"] --> StoreKV
    ForwardPass --> UseKV
    StoreKV --> KeyCache & ValueCache
    KeyCache & ValueCache --> UseKV
```

Sources: [run.c:254-262](), [runq.c:390-394]()

## Text Generation and Sampling

Both engines use the same sampling mechanisms to generate text:

```mermaid
flowchart TD
    Logits["Output Logits"] --> Temperature["Apply Temperature"]
    Temperature --> SamplingStrategy["Select Sampling Strategy"]
    
    SamplingStrategy -->|temperature = 0| Greedy["Greedy (Argmax)"]
    SamplingStrategy -->|0 < topp < 1| TopP["Top-P (Nucleus) Sampling"]
    SamplingStrategy -->|Otherwise| Multinomial["Multinomial Sampling"]
    
    Greedy & TopP & Multinomial --> NextToken["Next Token"]
```

Sources: [run.c:690-714](), [runq.c:809-833]()

## Chat Mode Support

Both engines provide a chat interface for interaction with chat models:

```mermaid
flowchart TD
    Start["Start Chat"] --> SystemPrompt["Get System Prompt"]
    SystemPrompt --> UserPrompt["Get User Prompt"]
    UserPrompt --> FormatPrompt["Format in Chat Template"]
    FormatPrompt --> Encode["Encode to Tokens"]
    Encode --> Inference["Run Inference"]
    Inference --> Response["Generate Response"]
    Response --> DisplayOutput["Display Assistant Output"]
    DisplayOutput --> UserPrompt
```

Sources: [run.c:802-884](), [runq.c:921-1003]()

## Usage Examples

Both inference engines are invoked with similar command-line arguments:

```
./run <checkpoint> [options]
./runq <checkpoint> [options]
```

Common options include:
- `-t <float>` - Temperature (0.0 = greedy, 1.0 = standard)
- `-p <float>` - Top-p value for nucleus sampling (0.9 recommended)
- `-n <int>` - Maximum generation steps
- `-i <string>` - Input prompt
- `-m <string>` - Mode (generate or chat)

Sources: [run.c:892-904](), [runq.c:1010-1022]()

## Windows Compatibility

Both engines include Windows support via a compatibility layer:

```mermaid
flowchart TD
    subgraph "Platform Detection"
        CheckPlatform{"Is Windows?"}
        CheckPlatform -->|Yes| WinHeaders["Include win.h"]
        CheckPlatform -->|No| UnixHeaders["Include Unix headers"]
    end
    
    subgraph "Memory Mapping"
        Win["Windows Memory API"]
        Unix["Unix mmap API"]
    end
    
    WinHeaders --> Win
    UnixHeaders --> Unix
```

Sources: [run.c:10-15](), [runq.c:11-16]()

## Conclusion

The llama2.c inference engines provide a simple yet efficient solution for running Llama 2 models, with two different implementations optimized for different use cases:

1. **Full Precision (run.c)**: Simpler, accurate, but higher memory usage
2. **Quantized (runq.c)**: More complex implementation, but significantly more efficient

These engines demonstrate how the same architecture can be implemented with different numerical precision approaches to achieve different performance characteristics while maintaining the same functionality.

---

# Page: Full Precision Inference (run.c)

# Full Precision Inference (run.c)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run.c](run.c)
- [tokenizer.bin](tokenizer.bin)

</details>



## Purpose and Scope

This document details the implementation of the full precision (fp32) inference engine in the llama2.c repository. The engine is responsible for running Llama 2 models to generate text or engage in chat interactions, using 32-bit floating point arithmetic for maximum accuracy. For information about the quantized inference engine which trades some accuracy for improved performance, see [Quantized Inference (runq.c)](#2.2).

## System Architecture Overview

The full precision inference engine is implemented in `run.c` as a standalone C program with minimal dependencies. It loads a Llama 2 model from a binary file, initializes the necessary data structures, and provides functions for text generation and chat interaction.

```mermaid
flowchart TD
    subgraph "Inference Engine Components"
        direction TB
        transformer["Transformer"]
        tokenizer["Tokenizer"]
        sampler["Sampler"]
    end

    subgraph "Processing Flow"
        direction LR
        load["Model Loading"] --> forward["Forward Pass"] --> sample["Token Sampling"] --> decode["Token Decoding"]
    end

    subgraph "User Interfaces"
        generate["generate()"]
        chat["chat()"]
    end

    modelFile["model.bin file"] --> transformer
    tokenizerFile["tokenizer.bin file"] --> tokenizer
    
    transformer --> forward
    forward --> sampler
    sampler --> generate
    sampler --> chat
    tokenizer --> decode
    decode --> generate
    decode --> chat
    
    CLI["Command Line Interface"] --> generate
    CLI --> chat
```

Sources: [run.c:18-75](), [run.c:164-177](), [run.c:729-884](), [run.c:906-972]()

## Core Data Structures

The inference engine is built around four primary data structures:

### Transformer Model

The `Transformer` structure combines model configuration, weights, and runtime state:

```mermaid
classDiagram
    class Config {
        +int dim
        +int hidden_dim
        +int n_layers
        +int n_heads
        +int n_kv_heads
        +int vocab_size
        +int seq_len
    }
    
    class TransformerWeights {
        +float* token_embedding_table
        +float* rms_att_weight
        +float* rms_ffn_weight
        +float* wq, wk, wv, wo
        +float* w1, w2, w3
        +float* rms_final_weight
        +float* wcls
    }
    
    class RunState {
        +float* x, xb, xb2
        +float* hb, hb2
        +float* q, k, v
        +float* att
        +float* logits
        +float* key_cache
        +float* value_cache
    }
    
    class Transformer {
        +Config config
        +TransformerWeights weights
        +RunState state
        +int fd
        +float* data
        +ssize_t file_size
    }
    
    Transformer "1" *-- "1" Config
    Transformer "1" *-- "1" TransformerWeights
    Transformer "1" *-- "1" RunState
```

Sources: [run.c:19-75]()

### Tokenizer

The `Tokenizer` handles conversion between text and token IDs:

```mermaid
classDiagram
    class TokenIndex {
        +char* str
        +int id
    }
    
    class Tokenizer {
        +char** vocab
        +float* vocab_scores
        +TokenIndex* sorted_vocab
        +int vocab_size
        +unsigned int max_token_length
        +unsigned char byte_pieces[512]
        +encode()
        +decode()
    }
    
    Tokenizer "1" *-- "*" TokenIndex : contains
```

Sources: [run.c:367-380]()

### Sampler

The `Sampler` implements token selection strategies based on model outputs:

```mermaid
classDiagram
    class ProbIndex {
        +float prob
        +int index
    }
    
    class Sampler {
        +int vocab_size
        +ProbIndex* probindex
        +float temperature
        +float topp
        +unsigned long long rng_state
        +sample()
    }
    
    Sampler "1" *-- "*" ProbIndex : uses
```

Sources: [run.c:577-588]()

## Model Initialization and Loading

The model initialization process involves three main steps:

1. Loading the model weights from a binary checkpoint file
2. Setting up the runtime state buffers
3. Initializing the tokenizer and sampler

### Checkpoint Loading

Model loading occurs through `build_transformer()` which reads the configuration and weights from a binary file:

| Function | Purpose |
|----------|---------|
| `build_transformer()` | Entry point for model initialization |
| `read_checkpoint()` | Reads the model configuration and memory-maps the weights |
| `memory_map_weights()` | Maps memory regions to specific weight tensors |
| `malloc_run_state()` | Allocates buffers for activations and caches |

Sources: [run.c:77-177]()

## Inference Pipeline

The inference pipeline consists of a forward pass through the transformer model, followed by token sampling and text generation.

### Forward Pass

The `forward()` function implements the core transformer architecture:

```mermaid
flowchart TB
    subgraph "forward() Function"
        direction TB
        input["Input Token & Position"]
        embed["Token Embedding Lookup"]
        
        subgraph "Layer Loop"
            direction TB
            rmsnorm1["Attention RMSNorm"]
            qkv["QKV Projections"]
            rope["RoPE Position Encoding"]
            mha["Multi-head Attention"]
            attn_proj["Attention Output Projection"]
            residual1["Residual Connection"]
            rmsnorm2["FFN RMSNorm"]
            ffn["Feed-Forward Network (SwiGLU)"]
            ffn_proj["FFN Output Projection"]
            residual2["Residual Connection"]
        end
        
        final_norm["Final RMSNorm"]
        logits["Logits Projection"]
        output["Output Logits"]
    end
    
    input --> embed
    embed --> rmsnorm1
    rmsnorm1 --> qkv
    qkv --> rope
    rope --> mha
    mha --> attn_proj
    attn_proj --> residual1
    residual1 --> rmsnorm2
    rmsnorm2 --> ffn
    ffn --> ffn_proj
    ffn_proj --> residual2
    residual2 --> |"Next Layer"| rmsnorm1
    residual2 --> |"After All Layers"| final_norm
    final_norm --> logits
    logits --> output
```

Sources: [run.c:231-362]()

### Neural Network Operations

The following operations are used in the forward pass:

| Operation | Function | Purpose |
|-----------|----------|---------|
| Matrix Multiplication | `matmul()` | Implements weight projections |
| RMS Normalization | `rmsnorm()` | Normalizes activations |
| Softmax | `softmax()` | Normalizes attention scores and output probabilities |
| RoPE | Inline code | Applies rotary positional embeddings |
| SwiGLU | Inline code | Activation function in the feed-forward network |

Sources: [run.c:179-229](), [run.c:231-362]()

## Token Sampling

After the forward pass produces logits, the sampler selects the next token using one of three strategies:

1. **Greedy Sampling**: Always selects the token with highest probability (`sample_argmax()`)
2. **Temperature Sampling**: Adjusts probability distribution and samples proportionally (`sample_mult()`)
3. **Top-p (Nucleus) Sampling**: Samples from the smallest set of tokens that exceed a cumulative probability threshold (`sample_topp()`)

```mermaid
flowchart TD
    logits["Model Logits"] --> temp["Apply Temperature"]
    temp --> softmax["Softmax"]
    softmax --> strategy["Sampling Strategy"]
    
    strategy -->|"temperature = 0"| greedy["Greedy (Argmax)"]
    strategy -->|"topp ≤ 0 or topp ≥ 1"| multinomial["Multinomial Sampling"]
    strategy -->|"0 < topp < 1"| nucleus["Nucleus (Top-p) Sampling"]
    
    greedy --> token["Selected Token"]
    multinomial --> token
    nucleus --> token
```

Sources: [run.c:577-714]()

## Text Generation

The generation loop repeatedly calls the inference pipeline to produce text token by token:

### Generation Process

```mermaid
flowchart TB
    subgraph "generate() Function"
        direction TB
        encode["Encode Prompt"]
        
        subgraph "Generation Loop"
            direction TB
            forward["Forward Pass (Inference)"]
            sample["Sample Next Token"]
            decode["Decode to Text"]
            print["Print Token"]
            end_check["Check End Conditions"]
        end
    end
    
    start["Start Generation"] --> encode
    encode --> forward
    forward --> sample
    sample --> decode
    decode --> print
    print --> end_check
    end_check -->|"Continue"| forward
    end_check -->|"End"| finish["Finish Generation"]
```

Sources: [run.c:729-783]()

## Tokenization

The tokenizer translates between text and token IDs using the Byte Pair Encoding (BPE) algorithm:

### Encoding and Decoding

| Function | Purpose |
|----------|---------|
| `encode()` | Converts text to token IDs using BPE |
| `decode()` | Converts token IDs back to text |
| `build_tokenizer()` | Initializes the tokenizer from a file |
| `free_tokenizer()` | Cleans up tokenizer resources |

Sources: [run.c:367-571]()

## Command Line Interface

The inference engine provides a command line interface with the following options:

| Option | Description | Default |
|--------|-------------|---------|
| `-t <float>` | Temperature (0 = greedy, 1 = original) | 1.0 |
| `-p <float>` | Top-p sampling value (0-1, 1 = off) | 0.9 |
| `-s <int>` | Random seed | time(NULL) |
| `-n <int>` | Number of steps to run | 256 |
| `-i <string>` | Input prompt | None |
| `-z <string>` | Custom tokenizer path | "tokenizer.bin" |
| `-m <string>` | Mode (generate or chat) | "generate" |
| `-y <string>` | System prompt (for chat mode) | None |

Sources: [run.c:891-972]()

## Operational Flow

The overall operational flow of the inference engine can be summarized as follows:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant Trans as "Transformer"
    participant Tok as "Tokenizer"
    participant Samp as "Sampler"
    participant Gen as "Generator/Chat"
    
    User->>CLI: Launch with parameters
    CLI->>Trans: build_transformer()
    CLI->>Tok: build_tokenizer()
    CLI->>Samp: build_sampler()
    
    alt Mode is "generate"
        CLI->>Gen: generate()
        Gen->>Tok: encode(prompt)
        loop For each token position
            Gen->>Trans: forward(token, pos)
            Trans->>Gen: logits
            Gen->>Samp: sample(logits)
            Samp->>Gen: next token
            Gen->>Tok: decode(token, next)
            Tok->>Gen: text piece
            Gen->>User: Print text
        end
    else Mode is "chat"
        CLI->>Gen: chat()
        loop Until max steps
            User->>Gen: Provide input
            Gen->>Tok: encode(input)
            loop For response tokens
                Gen->>Trans: forward(token, pos)
                Trans->>Gen: logits
                Gen->>Samp: sample(logits)
                Samp->>Gen: next token
                Gen->>Tok: decode(token, next)
                Tok->>Gen: text piece
                Gen->>User: Print response
            end
        end
    end
    
    CLI->>Samp: free_sampler()
    CLI->>Tok: free_tokenizer()
    CLI->>Trans: free_transformer()
```

Sources: [run.c:729-884](), [run.c:906-972]()

## Performance Considerations

The full precision inference engine provides maximum accuracy but has higher memory requirements compared to quantized implementations. The most computationally intensive operation is the matrix multiplication in `matmul()`. OpenMP parallelization is included for performance optimization on compatible systems.

Sources: [run.c:217-229](), [run.c:282-319]()

---

# Page: Quantized Inference (runq.c)

# Quantized Inference (runq.c)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runq.c](runq.c)
- [tokenizer.bin](tokenizer.bin)

</details>



## Purpose and Scope

This document details the int8 quantized inference implementation for the Llama-2 Transformer model in the `runq.c` file. Quantization significantly reduces memory usage and can improve inference speed while maintaining reasonable accuracy. This implementation focuses specifically on int8 group-wise quantization techniques for model weights.

For information about the full precision inference engine, see [Full Precision Inference (run.c)](#2.1).

## Core Quantization Concepts

The quantized inference engine uses int8 quantization to represent model weights more efficiently. The core idea is to convert 32-bit floating-point numbers to 8-bit integers (int8) using a scaling factor, substantially reducing memory requirements by up to 75% compared to the full precision version.

### Group Quantization

Rather than using a single scaling factor for an entire weight matrix, `runq.c` implements group quantization where weights are divided into groups of size `GS` (group size), with each group having its own scaling factor.

```mermaid
flowchart LR
    subgraph "Quantization Process"
        direction TB
        FP["32-bit Float Weights"] --> |"Divide into groups of GS"| Groups
        Groups --> |"For each group"| ScaleCalc["Calculate Scale Factor"]
        ScaleCalc --> |"Scale = max(|values|) / 127.0"| Quantize["Convert to int8\nvalue = round(float_val / scale)"]
        Quantize --> |"Store"| QuantizedWeights["Quantized Weights\n(int8 values + float scales)"]
    end

    subgraph "Dequantization Process" 
        direction TB
        QuantizedWeights --> |"For inference"| Dequantize["Dequantize\nfloat_val = int8_val * scale"]
        Dequantize --> |"Use in"| MatMul["Matrix Multiplications"]
    end
```

Sources: [runq.c:139-171]()

### QuantizedTensor Structure

The key data structure for quantization is the `QuantizedTensor`, which stores:
- An array of int8 quantized values
- An array of floating-point scaling factors (one per group)

```mermaid
classDiagram
    class QuantizedTensor {
        int8_t* q
        float* s
    }
    
    class TransformerWeights {
        QuantizedTensor* q_tokens
        float* token_embedding_table
        float* rms_att_weight
        float* rms_ffn_weight
        QuantizedTensor* wq
        QuantizedTensor* wk
        QuantizedTensor* wv
        QuantizedTensor* wo
        QuantizedTensor* w1
        QuantizedTensor* w2
        QuantizedTensor* w3
        float* rms_final_weight
        QuantizedTensor* wcls
    }
    
    class Transformer {
        Config config
        TransformerWeights weights
        RunState state
        int fd
        float* data
        ssize_t file_size
    }
    
    QuantizedTensor --* TransformerWeights : "Contains"
    TransformerWeights --* Transformer : "Part of"
```

Sources: [runq.c:34-37](), [runq.c:40-60](), [runq.c:81-89]()

## Quantization Implementation

### Quantization and Dequantization Functions

The implementation provides two core functions for handling quantized tensors:

1. `quantize()`: Converts floating-point values to int8 with appropriate scaling factors
2. `dequantize()`: Converts quantized values back to floating-point for computation

```mermaid
flowchart TD
    subgraph "Quantization Function Flow"
        direction TB
        InputFloats["float* x (input float array)"] --> Q1["Divide into groups of GS size"]
        Q1 --> Q2["For each group, find max absolute value"]
        Q2 --> Q3["Calculate scale = max / 127.0"]
        Q3 --> Q4["Convert each value: q = round(x/scale)"]
        Q4 --> QuantizedOutput["QuantizedTensor (int8 values + scales)"]
    end
    
    subgraph "Dequantization Function Flow"
        direction TB
        QuantizedInput["QuantizedTensor (int8 values + scales)"] --> D1["For each value, multiply by scale"]
        D1 --> FloatOutput["float* x (output float array)"]
    end
    
    QuantizedOutput -.-> QuantizedInput
```

Sources: [runq.c:139-171]()

### Memory Mapping and Model Loading

The quantized model is loaded efficiently using memory mapping:

1. The checkpoint file is opened and its header is read
2. The file is memory-mapped for efficient access without loading the entire model into RAM
3. Weights are mapped in the memory structure according to the model configuration
4. Quantized tensors are initialized pointing to the appropriate memory locations

```mermaid
flowchart TD
    Checkpoint["Checkpoint File (model_q.bin)"] --> |"open"| ReadHeader["Read Header\n- Magic number\n- Version\n- Config\n- Quantization params"]
    ReadHeader --> |"Memory map file"| MapFile["Memory Map File\n(mmap)"]
    MapFile --> |"Initialize weights"| MapWeights["Map weights to memory locations"]
    MapWeights --> |"Build transformer"| TransformerReady["Transformer Ready\nfor Inference"]
    
    subgraph "Memory Layout after Mapping"
        direction LR
        HeaderSection["Header Section\n(256 bytes)"] --> FP32Weights["Full Precision Weights\n(rmsnorm weights)"]
        FP32Weights --> TokenQ["Quantized Token Embeddings\n(q + scales)"]
        TokenQ --> AttentionQ["Quantized Attention Weights\n(wq, wk, wv, wo)"]
        AttentionQ --> FFNQ["Quantized FFN Weights\n(w1, w2, w3)"]
        FFNQ --> ClassifierQ["Quantized Classifier Weights\n(optional)"]
    end
```

Sources: [runq.c:173-251]()

## Quantized Inference Pipeline

### Model Architecture

The quantized inference engine implements a standard Transformer decoder architecture with:
- Multi-head attention mechanism
- Feed-forward network with SwiGLU activation
- RMSNorm for layer normalization
- Rotary positional embeddings (RoPE)

```mermaid
flowchart TD
    subgraph "Inference Pipeline"
        direction TB
        Token["Input Token"] --> EmbeddingLookup["Embedding Lookup"]
        EmbeddingLookup --> |"for each layer"| TransformerLayer
        
        subgraph TransformerLayer["Transformer Layer"]
            direction TB
            Input["Layer Input"] --> |"1. RMSNorm"| Norm1["RMSNorm"]
            Norm1 --> |"2. Quantize"| QAttention["Quantize & QKV Projection"]
            QAttention --> |"3. Add RoPE"| RoPE["Rotary Position Embedding"]
            RoPE --> |"4. Save to KV cache"| KVCache["KV Cache"]
            KVCache --> |"5. Compute attention"| Attention["Multi-Head Attention"]
            Attention --> |"6. Quantize & Project"| QProject["Quantize & Project"]
            QProject --> |"7. Add residual"| Residual1["Residual Connection"]
            
            Residual1 --> |"8. RMSNorm"| Norm2["RMSNorm"]
            Norm2 --> |"9. Quantize"| QFFN["Quantize & FFN Projection"]
            QFFN --> |"10. Apply SwiGLU"| SwiGLU["SwiGLU Activation"]
            SwiGLU --> |"11. Quantize & Project"| QFFNProject["Quantize & Project"]
            QFFNProject --> |"12. Add residual"| Residual2["Residual Connection"]
        end
        
        TransformerLayer --> |"Final RMSNorm"| FinalNorm["Final RMSNorm"]
        FinalNorm --> |"Quantize & Project to logits"| Logits["Logits"]
        Logits --> |"Sampling"| NextToken["Next Token"]
    end
```

Sources: [runq.c:344-481]()

### The Forward Pass

The core of the inference engine is the `forward()` function, which processes one token at a time. The key optimization in the quantized version is the `matmul()` function, which performs matrix multiplication with quantized weights:

```mermaid
flowchart LR
    subgraph "Quantized Matrix Multiplication"
        direction TB
        Input["Quantized Input (x)"] --> QMatMul["For each output dim:"]
        QMatMul --> QProcess["1. Process in groups of GS\n2. Accumulate int values\n3. Scale result by both scaling factors"]
        QProcess --> Output["Float Output (xout)"]
    end
```

Sources: [runq.c:317-342]()

### Key Steps in the Forward Pass:

1. Token embedding lookup
2. For each transformer layer:
   - Apply RMSNorm to the input
   - Project to query, key, value vectors (using quantized matmul)
   - Apply rotary position embeddings
   - Save key/value to the cache
   - Compute attention scores and weighted values
   - Project attention output (using quantized matmul)
   - Apply residual connection
   - Apply RMSNorm
   - Process through feed-forward network (using quantized matmul)
   - Apply SwiGLU activation
   - Project back to model dimension (using quantized matmul)
   - Apply residual connection
3. Apply final RMSNorm
4. Project to vocabulary logits (using quantized matmul)

Sources: [runq.c:344-481]()

## Text Generation and Sampling

The quantized model uses the same sampling strategies as the full-precision version:

- Greedy sampling (temperature = 0): Always choose the most likely next token
- Temperature sampling: Apply temperature to logits before sampling
- Top-p (nucleus) sampling: Sample from the smallest set of tokens that exceed a probability threshold

```mermaid
flowchart TD
    subgraph "Text Generation Process"
        direction TB
        Prompt["Input Prompt"] --> |"Tokenize"| TokenizedPrompt["Tokenized Prompt"]
        TokenizedPrompt --> |"Process one token at a time"| TokenLoop["Token Processing Loop"]
        
        subgraph TokenLoop["Token Generation Loop"]
            direction TB
            Token["Current Token"] --> |"Forward pass"| Forward["Forward Pass"]
            Forward --> Logits["Output Logits"]
            Logits --> |"Sample next token"| NextToken["Next Token"]
            NextToken --> |"Decode and print"| Print["Print Token"]
            Print --> |"Continue until steps\nor EOS token"| Loop["Loop or Exit"]
        end
        
        Loop --> GeneratedText["Generated Text"]
    end
```

Sources: [runq.c:692-833](), [runq.c:848-902]()

## Memory Management and Cleanup

The implementation includes careful memory management with explicit allocation and deallocation of resources:

- `malloc_run_state()`: Allocates buffers for the transformer state
- `free_run_state()`: Frees allocated state buffers
- `free_transformer()`: Cleans up all transformer resources including memory mappings

Sources: [runq.c:91-134](), [runq.c:260-277]()

## Performance Considerations

The int8 quantized implementation in `runq.c` offers several performance benefits:

1. **Reduced Memory Usage**: 8-bit integers require 4x less memory than 32-bit floats
2. **Improved Memory Bandwidth**: Less data needs to be transferred between memory and CPU
3. **Potentially Faster Computation**: Integer operations can be faster than floating-point operations
4. **OpenMP Parallelization**: Critical sections like matrix multiplication use OpenMP for parallelization

However, there are trade-offs:
- Quantization introduces small accuracy losses
- The quantize/dequantize operations add some computational overhead

Sources: [runq.c:323-324](), [runq.c:398-399]()

## Command-Line Interface

The quantized inference engine provides a command-line interface similar to the full-precision version, with options for:

- Temperature and top-p sampling parameters
- Number of generation steps
- Input prompt
- Random seed
- Generation mode (text completion or chat)

```
Usage:   run <checkpoint> [options]
Example: run model.bin -n 256 -i "Once upon a time"
```

Sources: [runq.c:1010-1091]()

## Conclusion

The quantized inference engine in `runq.c` demonstrates an effective implementation of int8 quantization for efficient Llama-2 model inference. By converting weights to 8-bit integers with appropriate scaling factors, the implementation achieves significant memory savings while maintaining reasonable model quality. The group quantization approach, combined with efficient memory mapping and OpenMP parallelization, provides a practical solution for running large language models on systems with limited resources.

---

# Page: Windows Compatibility Layer

# Windows Compatibility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_msvc.bat](build_msvc.bat)
- [win.c](win.c)
- [win.h](win.h)

</details>



## Purpose and Scope

The Windows Compatibility Layer provides a bridge that enables the llama2.c inference engines to run on Windows platforms. It implements POSIX-like memory mapping and time functions using Windows API equivalents, allowing the core C inference code to remain platform-agnostic while still functioning correctly on Windows operating systems.

This page documents the implementation details of the Windows compatibility functions. For information about the actual inference engines that use this layer, see [Full Precision Inference (run.c)](#2.1) and [Quantized Inference (runq.c)](#2.2).

Sources: [win.h:1-69](), [win.c:1-181]()

## Architecture Overview

The Windows Compatibility Layer sits between the inference engines and the Windows operating system, providing a consistent interface that mimics POSIX functionality:

```mermaid
flowchart TD
    subgraph "Inference Engines"
        run["run.c"]
        runq["runq.c"]
    end
    
    subgraph "Windows Compatibility Layer"
        win_h["win.h"]
        win_c["win.c"]
    end
    
    subgraph "Operating System"
        windows["Windows API"]
        posix["POSIX API (Linux/macOS)"]
    end
    
    run --> win_h
    runq --> win_h
    win_h --> win_c
    win_c --> windows
    
    run -.-> posix
    runq -.-> posix
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

The compatibility layer intercepts memory-related calls from the inference engines and translates them to appropriate Windows API calls, enabling cross-platform compatibility without modifying the core inference code.

Sources: [win.h:1-69](), [win.c:1-181]()

## Key Components

### Memory Mapping Functions

```mermaid
classDiagram
    class "Memory Mapping API" {
        +mmap(void *addr, size_t len, int prot, int flags, int fildes, ssize_t off)
        +munmap(void *addr, size_t len)
        +mprotect(void *addr, size_t len, int prot)
        +msync(void *addr, size_t len, int flags)
        +mlock(const void *addr, size_t len)
        +munlock(const void *addr, size_t len)
    }
    
    class "Windows API Equivalents" {
        +CreateFileMapping()
        +MapViewOfFile()
        +UnmapViewOfFile()
        +VirtualProtect()
        +FlushViewOfFile()
        +VirtualLock()
        +VirtualUnlock()
    }
    
    class "Helper Functions" {
        -__map_mman_error()
        -__map_mmap_prot_page()
        -__map_mmap_prot_file()
    }
    
    "Memory Mapping API" --> "Helper Functions" : uses
    "Helper Functions" --> "Windows API Equivalents" : translates to
```

The memory mapping functions are essential for loading model weights efficiently. The compatibility layer provides the following POSIX-like functions:

| POSIX Function | Windows Implementation | Purpose |
|----------------|------------------------|---------|
| `mmap` | Uses `CreateFileMapping` + `MapViewOfFile` | Maps files or anonymous memory into address space |
| `munmap` | Uses `UnmapViewOfFile` | Unmaps memory regions |
| `mprotect` | Uses `VirtualProtect` | Changes memory region protection |
| `msync` | Uses `FlushViewOfFile` | Synchronizes memory with physical storage |
| `mlock` | Uses `VirtualLock` | Locks memory to prevent paging |
| `munlock` | Uses `VirtualUnlock` | Unlocks previously locked memory |

Sources: [win.h:34-62](), [win.c:9-172]()

### Time Functions

```mermaid
flowchart LR
    inference["Inference Engines"] --> clock_gettime["clock_gettime()"]
    clock_gettime --> GetTickCount["Windows GetTickCount()"]
```

The compatibility layer also provides a time function:

| POSIX Function | Windows Implementation | Purpose |
|----------------|------------------------|---------|
| `clock_gettime` | Uses `GetTickCount` | Gets current time for timing operations |

Sources: [win.h:55-63](), [win.c:174-180]()

## Implementation Details

### Memory Mapping

The memory mapping implementation translates POSIX protection flags to Windows memory protection constants:

```mermaid
flowchart TD
    subgraph "POSIX Protection Flags"
        PROT_NONE["PROT_NONE"]
        PROT_READ["PROT_READ"]
        PROT_WRITE["PROT_WRITE"]
        PROT_EXEC["PROT_EXEC"]
    end
    
    subgraph "Windows Memory Protection"
        PAGE_NOACCESS["PAGE_NOACCESS"]
        PAGE_READONLY["PAGE_READONLY"]
        PAGE_READWRITE["PAGE_READWRITE"]
        PAGE_EXECUTE_READ["PAGE_EXECUTE_READ"]
        PAGE_EXECUTE_READWRITE["PAGE_EXECUTE_READWRITE"]
    end
    
    PROT_NONE --> PAGE_NOACCESS
    PROT_READ --> PAGE_READONLY
    PROT_READ_WRITE["PROT_READ | PROT_WRITE"] --> PAGE_READWRITE
    PROT_READ_EXEC["PROT_READ | PROT_EXEC"] --> PAGE_EXECUTE_READ
    PROT_READ_WRITE_EXEC["PROT_READ | PROT_WRITE | PROT_EXEC"] --> PAGE_EXECUTE_READWRITE
    
    PROT_READ --> PROT_READ_WRITE
    PROT_WRITE --> PROT_READ_WRITE
    PROT_READ --> PROT_READ_EXEC
    PROT_EXEC --> PROT_READ_EXEC
    PROT_READ --> PROT_READ_WRITE_EXEC
    PROT_WRITE --> PROT_READ_WRITE_EXEC
    PROT_EXEC --> PROT_READ_WRITE_EXEC
```

The `mmap` function implementation includes the following key steps:

1. Translate protection flags to Windows equivalents using helper functions
2. Handle file or anonymous mapping (determined by MAP_ANONYMOUS flag)
3. Create a file mapping object with `CreateFileMapping`
4. Map a view of the file with `MapViewOfFile`
5. Return the mapped memory address

Sources: [win.c:17-118]()

### Error Handling

The compatibility layer includes an error translation function (`__map_mman_error`), though the implementation note indicates it's not fully implemented (marked with "TODO: implement" comment). Currently, it simply returns the Windows error code.

Sources: [win.c:9-15]()

## Building for Windows

The repository includes a simple batch file (`build_msvc.bat`) for building the inference engines with Microsoft Visual C++ compiler:

```
cl.exe /fp:fast /Ox /openmp /I. run.c win.c
```

This command compiles both the inference engine (`run.c`) and the Windows compatibility layer (`win.c`) with optimizations enabled (`/Ox`), fast floating-point math (`/fp:fast`), and OpenMP support (`/openmp`).

Sources: [build_msvc.bat:1-2]()

## Usage in Inference Engines

The Windows Compatibility Layer is used by the inference engines primarily for:

1. **Memory-mapped model loading**: Efficiently loading model weights from files using memory mapping
2. **Performance timing**: Measuring inference speed using the `clock_gettime` function

The compatibility layer is automatically included when building on Windows, making the following operations transparent to the inference engines:

```mermaid
sequenceDiagram
    participant IE as "Inference Engine"
    participant WCL as "Windows Compatibility Layer"
    participant Windows as "Windows API"
    
    Note over IE, Windows: Model Loading Process
    IE->>WCL: Call mmap() to load model.bin
    WCL->>Windows: Call CreateFileMapping()
    Windows-->>WCL: Return file mapping handle
    WCL->>Windows: Call MapViewOfFile()
    Windows-->>WCL: Return memory pointer
    WCL-->>IE: Return memory pointer
    
    Note over IE, Windows: Inference Process
    IE->>WCL: Call clock_gettime() for start time
    WCL->>Windows: Call GetTickCount()
    Windows-->>WCL: Return tick count
    WCL-->>IE: Return timespec
    
    IE->>IE: Run inference
    
    IE->>WCL: Call clock_gettime() for end time
    WCL->>Windows: Call GetTickCount()
    Windows-->>WCL: Return tick count
    WCL-->>IE: Return timespec
    
    Note over IE, Windows: Cleanup
    IE->>WCL: Call munmap() to free model memory
    WCL->>Windows: Call UnmapViewOfFile()
    Windows-->>WCL: Return success/failure
    WCL-->>IE: Return success/failure
```

Sources: [win.c:55-180](), [win.h:57-63]()

## Cross-Platform Considerations

The Windows Compatibility Layer is designed to minimize changes to the core inference code while enabling Windows support. The design principles include:

1. **Minimal dependencies**: Only depends on standard Windows headers
2. **Type compatibility**: Uses appropriate types like `ssize_t` definition for Windows
3. **Function compatibility**: Implements POSIX functions using Windows equivalents
4. **Error handling**: Translates between Windows and POSIX error codes

This approach allows the same inference code to work seamlessly across Windows, Linux, and macOS, with the compatibility layer automatically handling platform-specific differences.

Sources: [win.h:1-69](), [win.c:1-181]()

---

# Page: Using the Inference Engines

# Using the Inference Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run.c](run.c)
- [run.ipynb](run.ipynb)
- [runq.c](runq.c)
- [sample.py](sample.py)

</details>



This document provides a comprehensive guide on how to use the inference engines in the llama2.c repository. It covers both the full precision (`run.c`) and quantized (`runq.c`) inference engines, their command-line options, usage patterns, and optimization techniques. For details about the internal implementation of these engines, see [Full Precision Inference (run.c)](#2.1) and [Quantized Inference (runq.c)](#2.2).

## Overview of Inference Engines

The llama2.c repository provides two C-based inference engines for running Llama 2 language models:

1. **Full Precision Inference (`run.c`)**: Uses 32-bit floating point (fp32) calculations for model inference.
2. **Quantized Inference (`runq.c`)**: Uses 8-bit integer (int8) quantization for improved performance and reduced memory usage.

These engines allow you to run various types of models ranging from tiny custom-trained models to Meta's official Llama 2 models.

```mermaid
flowchart LR
    subgraph "Model Formats"
        model_fp32["Model (fp32)\n.bin files"]
        model_int8["Model (int8)\n_q80.bin files"]
    end
    
    subgraph "Inference Engines"
        run_c["run.c\nFull Precision"]
        runq_c["runq.c\nQuantized"]
    end
    
    subgraph "Output Modes"
        text_generation["Text Generation Mode\n(-m generate)"]
        chat["Chat Mode\n(-m chat)"]
    end
    
    model_fp32 --> run_c
    model_int8 --> runq_c
    run_c --> text_generation
    run_c --> chat
    runq_c --> text_generation
    runq_c --> chat
```

Sources: [run.c:1-974](), [runq.c:1-1003](), [README.md:1-416]()

## Compilation and Building

Before using the inference engines, you need to compile them. The repository provides several compilation options through the Makefile to optimize performance for different scenarios.

### Basic Compilation

For standard usage, you can compile the inference engines with:

```bash
# Compile the full precision inference engine
make run

# Compile the quantized inference engine
make runq
```

### Optimized Compilation

For better performance, several optimized build targets are available:

```bash
# Faster performance with -Ofast optimization
make runfast

# Multi-threading with OpenMP
make runomp

# Debugging build
make rundebug

# Windows-specific build
make win64

# GNU compiler specific build
make rungnu
```

The table below summarizes the different compilation options and their use cases:

| Target | Description | Best For |
|--------|-------------|----------|
| `run` | Standard build with `-O3` optimization | General usage |
| `runfast` | Uses `-Ofast` flag for maximum speed | Performance-critical applications |
| `runomp` | Enables OpenMP for multi-threading | Multi-core CPUs |
| `rundebug` | Debug build with minimal optimization | Troubleshooting |
| `win64` | Windows-specific build | Windows platforms |
| `rungnu` | GNU compiler specific build | Older Linux systems |

Sources: [README.md:245-289](), [Makefile]()

## Basic Usage

Once compiled, you can run the inference engines with different models and options.

### Running a Model

The most basic way to run a model is:

```bash
# For full precision models
./run <model_path.bin>

# For quantized models
./runq <model_path_q80.bin>
```

For example, to run a small pre-trained TinyStories model:

```bash
# Download a model
wget https://huggingface.co/karpathy/tinyllamas/resolve/main/stories15M.bin

# Run it
./run stories15M.bin
```

### Command-Line Options

Both inference engines accept the same set of command-line options:

```mermaid
flowchart TD
    engine["./run or ./runq"]
    model["Model Path (required)"]
    engine --> model
    model --> options["Command-Line Options"]
    
    options --> temp["-t: Temperature\n(default: 1.0)"]
    options --> topp["-p: Top-p sampling\n(default: 0.9)"]
    options --> seed["-s: Random seed\n(default: time)"]
    options --> steps["-n: Number of steps\n(default: 256)"]
    options --> prompt["-i: Input prompt\n(default: none)"]
    options --> tokenizer["-z: Custom tokenizer\n(default: tokenizer.bin)"]
    options --> mode["-m: Mode\n(default: generate)"]
    options --> sysprompt["-y: System prompt\n(for chat mode)"]
```

Here's a detailed explanation of each option:

| Option | Description | Default | Example |
|--------|-------------|---------|---------|
| `-t <float>` | Temperature for sampling (0.0 = deterministic) | 1.0 | `-t 0.8` |
| `-p <float>` | Top-p value for nucleus sampling | 0.9 | `-p 0.95` |
| `-s <int>` | Random seed for reproducible results | time(NULL) | `-s 42` |
| `-n <int>` | Number of tokens to generate | 256 | `-n 512` |
| `-i <string>` | Input prompt | None | `-i "Once upon a time"` |
| `-z <string>` | Path to custom tokenizer | "tokenizer.bin" | `-z custom_tokenizer.bin` |
| `-m <string>` | Mode (generate or chat) | "generate" | `-m chat` |
| `-y <string>` | System prompt (for chat mode) | None | `-y "You are a helpful AI"` |

For example, to generate text with specific parameters:

```bash
./run stories42M.bin -t 0.8 -p 0.9 -n 256 -i "One day, Lily met a Shoggoth"
```

Sources: [run.c:891-904](), [run.c:907-936](), [runq.c:1010-1023](), [runq.c:1026-1055]()

## Working with Different Models

### Pre-trained Models

The repository provides several pre-trained models of varying sizes:

| Model | Parameters | Context Length | Download URL |
|-------|------------|----------------|-------------|
| stories15M | 15M | 256 | [stories15M.bin](https://huggingface.co/karpathy/tinyllamas/resolve/main/stories15M.bin) |
| stories42M | 42M | 1024 | [stories42M.bin](https://huggingface.co/karpathy/tinyllamas/resolve/main/stories42M.bin) |
| stories110M | 110M | 1024 | [stories110M.bin](https://huggingface.co/karpathy/tinyllamas/resolve/main/stories110M.bin) |

### Meta's Llama 2 Models

You can also run Meta's official Llama 2 models. First, you need to export them to the format used by llama2.c:

```bash
# Export full precision model
python export.py llama2_7b.bin --meta-llama path/to/llama/model/7B

# Export quantized model
python export.py llama2_7b_q80.bin --version 2 --meta-llama path/to/llama/model/7B
```

Then run them with the appropriate engine:

```bash
# Run full precision model
./run llama2_7b.bin

# Run quantized model
./runq llama2_7b_q80.bin
```

### Different Model Types

The inference engines support various model types:

- **Base Models**: General purpose models for text generation
- **Chat Models**: Specialized for conversational interactions
- **Code Models**: Optimized for code generation

```mermaid
graph TD
    subgraph "Model Types"
        base["Base LLM Models"]
        chat["Chat Models"]
        code["Code Models"]
    end
    
    subgraph "Inference Modes"
        gen_mode["Generate Mode\n(-m generate)"]
        chat_mode["Chat Mode\n(-m chat)"]
    end
    
    base --> gen_mode
    chat --> chat_mode
    code --> gen_mode
    
    subgraph "User Interaction"
        prompt["Single Prompt"]
        conversation["Interactive Conversation"]
    end
    
    gen_mode --> prompt
    chat_mode --> conversation
```

Sources: [README.md:30-65](), [README.md:67-86](), [README.md:98-114]()

## Inference Modes

### Text Generation Mode

The default mode is text generation, where the model generates text based on a given prompt:

```bash
./run stories42M.bin -i "Once upon a time, there was a little girl named Lily."
```

The model will continue the prompt, generating a story until it reaches the token limit or produces a natural ending.

### Chat Mode

For chat-capable models (like Llama 2 Chat), you can use the chat mode:

```bash
./run llama2_7b_chat.bin -m chat
```

In chat mode, the program will:
1. Optionally ask for a system prompt to set the assistant's behavior
2. Enter an interactive loop where you can converse with the model
3. Format prompts according to the Llama 2 Chat schema

You can also provide initial prompts via command line:

```bash
./run llama2_7b_chat.bin -m chat -y "You are a helpful AI assistant" -i "Hello, who are you?"
```

```mermaid
sequenceDiagram
    participant User
    participant Engine as "Inference Engine"
    participant Model as "Llama2 Model"
    
    User->>Engine: Start chat with system prompt
    Engine->>Model: Initialize with system prompt
    
    loop Chat Conversation
        User->>Engine: Input user message
        Engine->>Model: Format and tokenize prompt
        Model->>Engine: Generate response tokens
        Engine->>User: Display response
    end
```

Sources: [run.c:728-783](), [run.c:802-884](), [runq.c:848-903](), [runq.c:921-1003]()

## Performance Optimization

### Choosing the Right Engine

- Use `run.c` (full precision) for highest accuracy and smaller models
- Use `runq.c` (quantized) for faster performance with larger models at slight quality reduction

### Multi-threading with OpenMP

For multi-core CPUs, OpenMP significantly improves performance:

```bash
# Compile with OpenMP support
make runomp

# Run with specific number of threads
OMP_NUM_THREADS=4 ./run model.bin
```

The optimal number of threads depends on your CPU. Try different values to find the best performance.

### Memory Management Considerations

The memory requirements increase with model size:
- Full precision models require 4 bytes per parameter
- Quantized models require approximately 1 byte per parameter

For example, a 7B parameter model requires:
- About 28GB in full precision
- About 7GB in quantized format

### Performance Comparison

Relative performance metrics for different configurations:

| Model | Engine | Optimization | Tokens/sec (example) |
|-------|--------|-------------|------------------|
| stories15M | run | Default | ~110 |
| stories15M | run | -Ofast | ~150-200 |
| stories15M | run | OpenMP (4 threads) | ~300-400 |
| llama2_7b | run | OpenMP | ~4-5 |
| llama2_7b | runq | OpenMP | ~12-15 |

Sources: [README.md:245-289](), [README.md:116-141]()

## Custom Tokenizers

By default, the inference engines use the Llama 2 tokenizer with 32,000 tokens. For specialized applications, you can use custom tokenizers.

### Using a Custom Tokenizer

To use a custom tokenizer:

```bash
# Train a custom tokenizer (example with 4096 vocab size)
python tinystories.py train_vocab --vocab_size=4096

# Export the tokenizer to binary format
python tokenizer.py --tokenizer-model=data/tok4096.model

# Use the custom tokenizer with the inference engine
./run model.bin -z data/tok4096.bin
```

Custom tokenizers can reduce model size and improve inference speed for specialized domains.

Sources: [README.md:203-244]()

## Troubleshooting

### Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| "Couldn't open file" | Incorrect file path | Verify the model path |
| "malloc failed!" | Not enough memory | Use a smaller model or quantization |
| Low token generation speed | Default compilation | Try `make runfast` or `make runomp` |
| Gibberish output | Wrong tokenizer | Use `-z` to specify the correct tokenizer |
| "Bad magic number" | Wrong model format | Check if using run vs runq correctly |
| "Bad version" | Incompatible model version | Export the model in the correct format |

### Debugging Tools

For debugging issues, try:

```bash
# Compile with debug symbols
make rundebug

# Run with fewer tokens to diagnose issues
./run model.bin -n 10

# Check model byte counts
ls -lh model.bin
```

Sources: [run.c:91-95](), [runq.c:111-114](), [runq.c:226-231]()

## Advanced Techniques

### Using the Jupyter Notebook Interface

For an interactive experience, you can use the provided Jupyter notebook:

```bash
jupyter notebook run.ipynb
```

Or open it in Google Colab using the link in the repository README.

### Working with Different Context Lengths

Models have a maximum context length defined in their configuration:

```bash
# Automatically use max context length
./run model.bin -n 0
```

Setting `-n` to 0 will use the model's maximum sequence length from its configuration.

### Sampling Strategies

For controlling the diversity and quality of generated text:

- **Temperature** (`-t`): Higher values (>1.0) increase randomness, lower values (<1.0) make output more deterministic
- **Top-p sampling** (`-p`): Controls the probability mass to sample from (0.9 is a good starting point)

```bash
# Greedy sampling (most likely tokens only)
./run model.bin -t 0.0

# Creative sampling with high temperature
./run model.bin -t 1.2

# Balanced quality with top-p
./run model.bin -t 1.0 -p 0.9
```

Sources: [README.md:65-66](), [run.ipynb:1-130](), [run.c:591-614](), [run.c:624-665](), [run.c:691-714]()

---

This guide should help you get started with using the inference engines in llama2.c. Whether you're running small models on resource-constrained devices or experimenting with larger models, the flexible design of these inference engines allows for various use cases and optimizations.

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model.py](model.py)
- [train.py](train.py)

</details>



This document provides a technical overview of the llama2.c training system, which allows users to train Llama 2 language models from scratch or fine-tune existing models. The training system is designed with a focus on simplicity, hackability, and educational value, enabling users to train custom models for specific domains.

For information about model inference, see [Inference Engines](#2). For details on exporting trained models for inference, see [Model Export](#4).

## System Overview

The training system in llama2.c consists of several Python components working together to train transformer-based language models:

```mermaid
graph TD
    subgraph "Training System Components"
        train["train.py - Main Training Script"]
        model["model.py - Model Architecture"]
        tinystories["tinystories.py - Data Pipeline"]
        configurator["configurator.py - Parameter Management"]
    end
    
    subgraph "Data Processing"
        rawData["Raw Text Data"]
        tokenizedData["Tokenized Data"]
        batches["Training Batches"]
    end
    
    subgraph "Model"
        modelArgs["ModelArgs Configuration"]
        transformer["Transformer Model"]
        checkpoint["PyTorch Checkpoint"]
        exportedModel["Binary Model Export"]
    end
    
    rawData --> tinystories
    tinystories --> tokenizedData
    tokenizedData --> batches
    batches --> train
    
    model --> transformer
    modelArgs --> transformer
    configurator --> train
    transformer --> train
    
    train --> checkpoint
    train --> exportedModel
```

Sources: [train.py:1-17](), [model.py:1-11]()

## Model Architecture

The Transformer model architecture is defined in `model.py` and implements the Llama 2 architecture with several key components:

```mermaid
classDiagram
    class ModelArgs {
        +dim: int
        +n_layers: int
        +n_heads: int
        +n_kv_heads: Optional[int]
        +vocab_size: int
        +hidden_dim: Optional[int]
        +multiple_of: int
        +norm_eps: float
        +max_seq_len: int
        +dropout: float
    }

    class Transformer {
        +tok_embeddings: nn.Embedding
        +layers: nn.ModuleList
        +norm: RMSNorm
        +output: nn.Linear
        +forward(tokens, targets)
        +generate(idx, max_new_tokens)
        +configure_optimizers()
        +estimate_mfu()
    }

    class TransformerBlock {
        +attention: Attention
        +feed_forward: FeedForward
        +attention_norm: RMSNorm
        +ffn_norm: RMSNorm
        +forward(x, freqs_cos, freqs_sin)
    }

    class Attention {
        +wq: nn.Linear
        +wk: nn.Linear
        +wv: nn.Linear
        +wo: nn.Linear
        +forward(x, freqs_cos, freqs_sin)
    }

    class FeedForward {
        +w1: nn.Linear
        +w2: nn.Linear
        +w3: nn.Linear
        +dropout: nn.Dropout
        +forward(x)
    }

    class RMSNorm {
        +weight: Parameter
        +eps: float
        +forward(x)
    }

    Transformer *-- ModelArgs
    Transformer *-- "n_layers" TransformerBlock
    TransformerBlock *-- Attention
    TransformerBlock *-- FeedForward
    TransformerBlock *-- RMSNorm
    Transformer *-- RMSNorm
```

Sources: [model.py:12-26](), [model.py:206-244](), [model.py:183-203](), [model.py:94-164](), [model.py:167-180](), [model.py:27-38]()

Key architectural features:
- **Token Embeddings**: Converts token indices to dense vector representations
- **Transformer Blocks**: Consists of alternating attention and feed-forward layers
- **RMSNorm**: Used instead of LayerNorm for normalization
- **Rotary Positional Embeddings (RoPE)**: Handles token positions in the sequence
- **Multi-Query Attention**: Optimized attention mechanism with shared key/value heads
- **SwiGLU Activation**: Enhanced activation function in the feed-forward network
- **Weight Tying**: Input embeddings and output projection share the same weights

Sources: [model.py:215-224](), [model.py:41-81](), [model.py:94-164]()

## Training Process Flow

The training process is orchestrated by `train.py` and follows a standard deep learning training loop with several enhancements:

```mermaid
flowchart TD
    subgraph "Initialization Phase"
        config["Load Configuration"]
        model_init["Initialize Model"]
        optimizer_init["Setup Optimizer"]
        ddp_setup["Setup Distributed Training"]
    end
    
    subgraph "Training Loop"
        get_lr["Set Learning Rate"]
        evaluate["Evaluate Model"]
        checkpoint["Save Checkpoint"]
        
        subgraph "Iteration"
            get_batch["Get Batch"]
            forward["Forward Pass"]
            loss_calc["Calculate Loss"]
            backward["Backward Pass"]
            grad_clip["Clip Gradients"]
            optimizer_step["Update Parameters"]
        end
        
        get_lr --> evaluate
        evaluate --> checkpoint
        checkpoint --> get_batch
        
        get_batch --> forward
        forward --> loss_calc
        loss_calc --> backward
        backward --> grad_clip
        grad_clip --> optimizer_step
        optimizer_step --> get_batch
    end
    
    config --> model_init
    model_init --> optimizer_init
    optimizer_init --> ddp_setup
    ddp_setup --> get_lr
```

Sources: [train.py:247-340](), [train.py:142-145](), [train.py:229-240]()

## Configuration System

The training system uses a comprehensive configuration system with sensible defaults that can be overridden through command line arguments or configuration files:

| Category | Parameters | Description |
|----------|------------|-------------|
| I/O | `out_dir`, `eval_interval`, `log_interval` | Control output and evaluation frequency |
| Data | `batch_size`, `max_seq_len`, `vocab_source`, `vocab_size` | Configure data processing |
| Model | `dim`, `n_layers`, `n_heads`, `n_kv_heads`, `multiple_of` | Define model architecture |
| Optimizer | `learning_rate`, `weight_decay`, `beta1`, `beta2`, `grad_clip` | Control optimization process |
| LR Schedule | `decay_lr`, `warmup_iters`, `max_iters` | Configure learning rate scheduling |
| System | `device`, `dtype`, `compile` | Hardware and performance settings |

Sources: [train.py:34-80](), [train.py:81-82]()

The configuration is loaded at the beginning of training:

```python
config_keys = [
    k
    for k, v in globals().items()
    if not k.startswith("_") and isinstance(v, (int, float, bool, str))
]
exec(open("configurator.py").read())  # overrides from command line or config file
config = {k: globals()[k] for k in config_keys}
```

Sources: [train.py:75-81]()

## Distributed Training Support

The training system supports distributed data parallel (DDP) training across multiple GPUs and nodes:

```mermaid
flowchart TB
    subgraph "Distributed Training Setup"
        init["Initialize Process Group"]
        device_setup["Set Device & CUDA"]
        world_size["Calculate World Size"]
        grad_accum["Scale Gradient Accumulation"]
        
        init --> device_setup
        device_setup --> world_size
        world_size --> grad_accum
    end
    
    subgraph "DDP Model Wrapping"
        compile_model["Optional: Compile Model"]
        ignore_buffers["Ignore freqs_cis Buffer"]
        wrap_ddp["Wrap Model in DDP"]
        
        compile_model --> ignore_buffers
        ignore_buffers --> wrap_ddp
    end
    
    subgraph "Synchronized Training"
        sync["Gradient Synchronization"]
        no_sync["Gradient Accumulation (no_sync)"]
        
        sync --> no_sync
    end
    
    device_setup --> compile_model
    wrap_ddp --> sync
```

Sources: [train.py:93-116](), [train.py:201-208](), [train.py:296-303]()

The code supports both single-node multi-GPU training and multi-node distributed training:

```python
# Single node multi-GPU example
# $ torchrun --standalone --nproc_per_node=4 train.py

# Multi-node example (2 nodes, 4 GPUs each)
# Node 1: $ torchrun --nproc_per_node=4 --nnodes=2 --node_rank=0 --master_addr=123.456.123.456 --master_port=1234 train.py
# Node 2: $ torchrun --nproc_per_node=4 --nnodes=2 --node_rank=1 --master_addr=123.456.123.456 --master_port=1234 train.py
```

Sources: [train.py:1-17]()

## Data Preparation and Batch Generation

Before training begins, raw text data must be processed and tokenized:

```mermaid
flowchart LR
    subgraph "Data Preparation"
        raw["Raw Text Data"]
        download["Download Dataset"]
        train_vocab["Train Tokenizer (Optional)"]
        pretokenize["Pretokenize Data"]
        tokens["Token IDs"]
    end
    
    subgraph "Batch Generation"
        iter_batches["iter_batches Function"]
        batch_X["Input Tokens (X)"]
        batch_Y["Target Tokens (Y)"]
        to_device["Move to Device"]
        data_loader["Training Data Loader"]
    end
    
    raw --> download
    download --> train_vocab
    download --> pretokenize
    train_vocab --> pretokenize
    pretokenize --> tokens
    tokens --> iter_batches
    iter_batches --> data_loader
    data_loader --> batch_X
    data_loader --> batch_Y
    batch_X --> to_device
    batch_Y --> to_device
```

Sources: [train.py:131-140](), [README.md:160-176](), [README.md:202-243]()

The `iter_batches` function from the `Task` class handles batch generation during training:

```python
iter_batches = partial(
    Task.iter_batches,
    batch_size=batch_size,
    max_seq_len=max_seq_len,
    vocab_size=vocab_size,
    vocab_source=vocab_source,
    device=device,
    num_workers=0,
)
```

Sources: [train.py:131-140]()

## Loss Calculation and Optimization

The training system uses cross-entropy loss and the AdamW optimizer with weight decay applied selectively:

```mermaid
flowchart TD
    subgraph "Forward Pass"
        input["Input Tokens"]
        embedding["Token Embeddings"]
        transformer["Transformer Layers"]
        norm["Final RMSNorm"]
        logits["Output Logits"]
    end
    
    subgraph "Loss Calculation"
        ce_loss["Cross Entropy Loss"]
        last_loss["Store in last_loss"]
    end
    
    subgraph "Optimization"
        decay_params["Weight Decay Parameters"]
        nodecay_params["No Decay Parameters"]
        adamw["AdamW Optimizer"]
        grad_scale["Gradient Scaling (FP16)"]
        grad_clip["Gradient Clipping"]
    end
    
    input --> embedding
    embedding --> transformer
    transformer --> norm
    norm --> logits
    logits --> ce_loss
    ce_loss --> last_loss
    
    last_loss --> grad_scale
    grad_scale --> grad_clip
    grad_clip --> adamw
    decay_params --> adamw
    nodecay_params --> adamw
```

Sources: [model.py:249-269](), [model.py:271-295](), [train.py:296-320]()

Key optimization features:
- **Weight Decay Separation**: Applied only to 2D parameter tensors (weights)
- **Gradient Scaling**: For mixed-precision training
- **Gradient Clipping**: To prevent exploding gradients 
- **Gradient Accumulation**: For simulating larger batch sizes
- **Learning Rate Scheduling**: Cosine decay with warmup

Sources: [model.py:271-295](), [train.py:229-240](), [train.py:296-320]()

## Performance Monitoring and Optimization

The training system includes several performance monitoring mechanisms:

```mermaid
flowchart TD
    subgraph "Performance Metrics"
        loss["Training/Validation Loss"]
        lr["Current Learning Rate"]
        mfu["Model FLOPs Utilization"]
        timing["Iteration Time"]
    end
    
    subgraph "Logging"
        console["Console Logging"]
        wandb["Weights & Biases (Optional)"]
        checkpoint["Checkpoint Saving"]
    end
    
    subgraph "Optimizations"
        dtype["Mixed Precision (BF16/FP16)"]
        tf32["TF32 Math Support"]
        compile["PyTorch Compilation"]
        flash["Flash Attention"]
    end
    
    loss --> console
    lr --> console
    mfu --> console
    timing --> console
    
    loss --> wandb
    lr --> wandb
    mfu --> wandb
    
    loss --> checkpoint
```

Sources: [train.py:262-277](), [train.py:322-334](), [train.py:196-200](), [train.py:120-129](), [model.py:112-118](), [model.py:297-311]()

The system includes Model FLOPs Utilization (MFU) estimation to measure hardware efficiency:

```python
def estimate_mfu(self, fwdbwd_per_iter, dt):
    """ estimate model flops utilization (MFU) in units of A100 bfloat16 peak FLOPS """
    # first estimate the number of flops we do per iteration.
    N = sum(p.numel() for p in self.parameters())
    cfg = self.params
    L, H, Q, T = cfg.n_layers, cfg.n_heads, cfg.dim//cfg.n_heads, cfg.max_seq_len
    flops_per_token = 6*N + 12*L*H*Q*T
    flops_per_fwdbwd = flops_per_token * T
    flops_per_iter = flops_per_fwdbwd * fwdbwd_per_iter
    # express our flops throughput as ratio of A100 bfloat16 peak flops
    flops_achieved = flops_per_iter * (1.0/dt) # per second
    flops_promised = 312e12 # A100 GPU bfloat16 peak flops is 312 TFLOPS
    mfu = flops_achieved / flops_promised
    return mfu
```

Sources: [model.py:297-311]()

## Example Usage

The training system is designed to be simple to use. Here's how to train a model from scratch:

1. Download and pretokenize a dataset (e.g., TinyStories):
   ```bash
   python tinystories.py download
   python tinystories.py pretokenize
   ```

2. Train a model with default parameters:
   ```bash
   python train.py
   ```

3. Train with custom parameters:
   ```bash
   python train.py --dim=512 --n_layers=8 --n_heads=8 --batch_size=32 --learning_rate=3e-4
   ```

4. Distributed training on multiple GPUs:
   ```bash
   torchrun --standalone --nproc_per_node=4 train.py
   ```

Sources: [README.md:160-176](), [train.py:1-17]()

## Model Sizes and Performance

The repository provides several example model sizes that can be trained:

| Model | Dimension | Layers | Heads | KV Heads | Context Length | Parameters |
|-------|-----------|--------|-------|----------|---------------|------------|
| Tiny  | 64        | 5      | 8     | 4        | 512           | 260K       |
| Small | 288       | 6      | 6     | 6        | 256           | 15M        |
| Medium| 512       | 8      | 8     | 8        | 1024          | 42M        |
| Large | 768       | 12     | 12    | 12       | 1024          | 110M       |

Sources: [README.md:147-157]()

## Configuration Guidelines

Based on the README, here are key guidelines for configuring the training system:

- Set the total batch size (batch_size × gradient_accumulation_steps × world_size) to around 100K tokens
- Use the highest stable learning rate (smaller models can use higher learning rates)
- Adjust model dimensions together following the patterns in Chinchilla scaling laws
- Context length should be set based on the specific application needs
- Dropout of 0.1 helps prevent overfitting for medium-sized models

Sources: [README.md:174]()

---

# Page: Transformer Model Architecture

# Transformer Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model.py](model.py)

</details>



This page details the transformer model architecture implemented in the llama2.c repository, specifically focusing on the PyTorch implementation in the training system. The architecture follows the design principles of the Llama 2 model from Meta, with specific optimizations for training and inference.

For information about the training process, see [Training Process](#3.2). For details about the inference engines that use this model, see [Inference Engines](#2).

## Model Architecture Overview

The transformer architecture in llama2.c follows a decoder-only transformer design similar to GPT models, but with specific architectural choices from the Llama 2 paper.

```mermaid
flowchart TD
    subgraph "Transformer Architecture"
        direction TB
        input["Input Tokens"] --> embed["Token Embeddings"]
        embed --> blocks["Transformer Blocks (x n_layers)"]
        blocks --> norm["Final Norm (RMSNorm)"]
        norm --> output["Output Layer"]
        output --> logits["Logits / Predictions"]
    end

    subgraph "Transformer Block"
        direction TB
        in["Block Input"] --> attn_norm["Attention Norm (RMSNorm)"]
        attn_norm --> attn["Self-Attention"]
        attn --> res1["Residual Connection"]
        res1 --> ffn_norm["FFN Norm (RMSNorm)"]
        ffn_norm --> ffn["Feed-Forward Network"]
        ffn --> res2["Residual Connection"]
        res2 --> out["Block Output"]
    end

    blocks -.-> in
    out -.-> blocks
```

Sources: [model.py:206-344]()

## Core Components

### ModelArgs

`ModelArgs` is a dataclass that defines the configuration parameters for the Llama 2 model, controlling aspects like dimensions, number of layers, and attention heads.

| Parameter | Default | Description |
|-----------|---------|-------------|
| dim | 4096 | Model dimension |
| n_layers | 32 | Number of transformer layers |
| n_heads | 32 | Number of attention heads |
| n_kv_heads | None | Number of key/value heads (for grouped-query attention) |
| vocab_size | 32000 | Size of the token vocabulary |
| hidden_dim | None | Hidden dimension for the feed-forward network |
| multiple_of | 256 | Makes hidden_dim a multiple of this value |
| norm_eps | 1e-5 | Epsilon for normalization layers |
| max_seq_len | 2048 | Maximum sequence length |
| dropout | 0.0 | Dropout probability |

Sources: [model.py:12-24]()

### Transformer 

The `Transformer` class is the main model implementation that combines all components:

```mermaid
classDiagram
    class Transformer {
        +ModelArgs params
        +nn.Embedding tok_embeddings
        +nn.ModuleList layers
        +RMSNorm norm
        +nn.Linear output
        +forward(tokens, targets)
        +generate(idx, max_new_tokens)
        +configure_optimizers()
    }
    
    class TransformerBlock {
        +Attention attention
        +FeedForward feed_forward
        +RMSNorm attention_norm
        +RMSNorm ffn_norm
        +forward(x, freqs_cos, freqs_sin)
    }
    
    class Attention {
        +nn.Linear wq, wk, wv, wo
        +forward(x, freqs_cos, freqs_sin)
    }
    
    class FeedForward {
        +nn.Linear w1, w2, w3
        +forward(x)
    }
    
    class RMSNorm {
        +nn.Parameter weight
        +forward(x)
    }
    
    Transformer *-- TransformerBlock : contains
    TransformerBlock *-- Attention : contains  
    TransformerBlock *-- FeedForward : contains
    TransformerBlock *-- RMSNorm : contains
```

Sources: [model.py:206-344]()

### Transformer Block

Each transformer block contains:
1. Self-attention mechanism with pre-normalization (RMSNorm)
2. Feed-forward network with pre-normalization (RMSNorm)
3. Residual connections around both components

The implementation follows a pre-norm architecture rather than post-norm:

```mermaid
flowchart LR
    subgraph "TransformerBlock"
        direction LR
        input["Input"] --> an["RMSNorm"] --> attn["Attention"] --> ar["+ Input"] --> fn["RMSNorm"] --> ff["FeedForward"] --> fr["+ Input from Attention"] --> output["Output"]
    end
```

Sources: [model.py:183-203]()

### Attention Mechanism

The attention mechanism includes:
1. Multi-head attention with optional grouped-query attention
2. Rotary positional embeddings (RoPE)
3. Optional Flash Attention for faster computation

```mermaid
flowchart TD
    subgraph "Attention Mechanism"
        direction TB
        input["Input"] --> qkv["Compute Q, K, V Projections"]
        qkv --> rope["Apply Rotary Position Embeddings"]
        rope --> gqa["Grouped-Query Attention (repeat KV)"]
        gqa --> att["Scaled Dot-Product Attention"]
        att --> out["Output Projection"]
    end
```

Key features:
- Supports both regular multi-head attention and grouped-query attention
- Uses Flash Attention when available (PyTorch ≥ 2.0)
- Falls back to a manual causal mask implementation

Sources: [model.py:94-164]()

### Feed-Forward Network

The feed-forward network uses the SwiGLU activation function which is a variant of GLU (Gated Linear Unit):

```mermaid
flowchart LR
    subgraph "Feed-Forward Network"
        direction LR
        input["Input"] --> w1["Linear (dim → hidden_dim)"] --> silu["SiLU Activation"]
        input --> w3["Linear (dim → hidden_dim)"]
        silu & w3 --> mul["Multiply"] --> w2["Linear (hidden_dim → dim)"] --> output["Output"]
    end
```

Sources: [model.py:167-180]()

## Key Architectural Features

### RMS Normalization

Instead of LayerNorm, the model uses RMSNorm (Root Mean Square Normalization), which improves training stability and efficiency:

```python
# Simplified RMSNorm implementation
def _norm(x):
    return x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + eps)
```

Sources: [model.py:27-38]()

### Rotary Positional Embeddings (RoPE)

The model uses Rotary Positional Embeddings instead of absolute or traditional relative positional embeddings:

```mermaid
flowchart LR
    subgraph "Rotary Position Embeddings"
        direction LR
        precomp["Precompute frequency components"]
        apply["Apply rotation to query and key vectors"]
        
        precomp --> apply
    end
```

Key steps:
1. Precompute frequency components using `precompute_freqs_cis`
2. Reshape query and key tensors to apply complex-number-like rotations
3. Apply rotations that encode relative positions directly in the attention computation

Sources: [model.py:41-81]()

### Grouped-Query Attention

The model implements Grouped-Query Attention, which allows using fewer key/value heads than query heads to reduce computation while maintaining performance:

```mermaid
flowchart LR
    subgraph "Grouped-Query Attention"
        direction LR
        input["Compute Q, K, V"]
        group["Group Q heads"]
        repeat["Repeat K, V heads"]
        attend["Multi-head Attention"]
        
        input --> group
        input --> repeat
        group & repeat --> attend
    end
```

When `n_kv_heads < n_heads`, each key/value head is shared across multiple query heads, reducing the computational and memory requirements.

Sources: [model.py:83-92](), [model.py:97-102]()

## Model Forward Pass

The forward pass follows this sequence:

1. Convert input tokens to embeddings
2. Process through a stack of transformer blocks
3. Apply final normalization
4. Project to vocabulary size for next-token prediction

During training, the model computes cross-entropy loss if targets are provided. During inference, it only computes logits for the last position, optimizing speed.

```mermaid
sequenceDiagram
    participant Input as "Input Tokens"
    participant Embed as "Token Embeddings"
    participant Blocks as "Transformer Blocks"
    participant Norm as "Final Norm"
    participant Output as "Output Projection"
    
    Input ->> Embed: tokens
    Embed ->> Blocks: embeddings
    loop For each transformer block
        Blocks ->> Blocks: Self-attention + FFN
    end
    Blocks ->> Norm: processed embeddings
    Norm ->> Output: normalized embeddings
    Output ->> Output: logits for next token prediction
```

Sources: [model.py:249-269]()

## Model Initialization

The model uses specific initialization techniques:
1. Normal initialization (μ=0, σ=0.02) for most linear and embedding layers
2. Zero initialization for biases
3. Special scaled initialization for projection layers in residual paths to improve stability in deep networks

Sources: [model.py:231-247]()

## Text Generation

The model includes a basic autoregressive generation method that:
1. Takes a conditioning sequence of tokens
2. Repeatedly feeds predictions back into the model
3. Supports temperature-based sampling and top-k filtering

While this implementation is educational, it is not optimized for efficient generation as it does not use a key/value cache.

Sources: [model.py:313-343]()

## Optimizer Configuration

The model provides a method to configure the optimizer with:
1. Weight decay applied only to 2D weight matrices
2. No weight decay for biases and normalization parameters
3. Optional fused AdamW implementation for CUDA devices

Sources: [model.py:271-295]()

## Implementation Notes

- The model supports both CPU and GPU execution
- Flash Attention is used when PyTorch ≥ 2.0 is available
- Weight tying between input embeddings and output projection is used to reduce parameter count
- The code includes a method to estimate Model FLOPs Utilization (MFU) for performance benchmarking

Sources: [model.py:113-119](), [model.py:224](), [model.py:297-311]()

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configurator.py](configurator.py)
- [train.py](train.py)

</details>



This document provides a detailed explanation of the training process for the Llama 2 model implemented in llama2.c. It covers the configuration of training parameters, the optimization process, distributed training capabilities, and model checkpointing. For information about the Transformer architecture itself, see [Transformer Model Architecture](#3.1), and for data preparation, see [Data Preparation](#3.3).

## Training Configuration

The training process is highly configurable through command-line arguments or configuration files using a simple configuration system. Key training parameters include:

| Parameter Group | Key Parameters | Description |
|-----------------|----------------|-------------|
| Model Architecture | `dim`, `n_layers`, `n_heads`, `n_kv_heads` | Dimensions and structure of the model |
| Training Data | `batch_size`, `max_seq_len`, `vocab_size` | Batch configuration and vocabulary settings |
| Optimization | `learning_rate`, `weight_decay`, `grad_clip` | Optimizer parameters |
| Learning Rate Schedule | `warmup_iters`, `decay_lr`, `min_lr` | Learning rate scheduling configuration |
| System | `device`, `dtype`, `compile` | Hardware and precision settings |
| Distributed Training | N/A | Configured through environment variables |

Configuration can be set using command-line arguments:

```bash
python train.py --batch_size=128 --learning_rate=5e-4
```

Or through configuration files:

```bash
python train.py config/my_training_config.py
```

Sources: [train.py:34-73](), [configurator.py:1-47]()

## Configuration System

The configuration system allows for flexible parameter setting through either configuration files or command-line arguments. The system uses Python's `exec()` function to execute configuration files directly, which override the default parameters defined in `train.py`. Command-line arguments in the format `--parameter=value` take precedence over configuration files.

```mermaid
flowchart TD
    subgraph "Configuration Flow"
        defaults["Default Parameters in train.py"]
        config_file["Config File (Optional)"]
        cmd_line["Command Line Arguments"]
        final["Final Configuration"]
        
        defaults -->|"Base values"| final
        config_file -->|"Overrides defaults"| final
        cmd_line -->|"Highest priority"| final
    end
```

Sources: [train.py:75-81](), [configurator.py:1-47]()

## Training Workflow

The training process follows a standard deep learning workflow with some specific optimizations for language models.

```mermaid
flowchart TD
    subgraph "Training Workflow"
        init["Initialize Model & Optimizer"]
        train_loop["Training Loop"]
        eval["Evaluation"]
        checkpoint["Checkpointing"]
        export["Model Export"]
        
        init --> train_loop
        train_loop -->|"Every eval_interval steps"| eval
        eval -->|"If val_loss improves"| checkpoint
        checkpoint --> export
        eval --> train_loop
        train_loop -->|"max_iters reached"| export
    end
```

Sources: [train.py:247-340]()

### Initialization

The training process begins with initialization of the model, optimizer, and data pipeline:

1. **Model initialization**: Either from scratch or resumed from a checkpoint
2. **Optimizer setup**: AdamW optimizer with configurable parameters
3. **Data pipeline**: Configured through the `Task` class from `tinystories.py`

```mermaid
classDiagram
    class ModelInit {
        +init_from_scratch()
        +init_from_checkpoint()
    }
    
    class OptimizerSetup {
        +configure_optimizers()
        +setup_gradient_scaler()
    }
    
    class DataPipelineSetup {
        +setup_iterators()
        +prepare_first_batch()
    }
    
    ModelInit --> OptimizerSetup
    OptimizerSetup --> DataPipelineSetup
```

Sources: [train.py:142-201]()

### Training Loop

The training loop consists of the following steps:

1. **Learning rate scheduling**: Adjusts learning rate based on current iteration
2. **Forward pass**: Computes model predictions and loss
3. **Backward pass**: Computes gradients
4. **Gradient accumulation**: Simulates larger batch sizes
5. **Gradient clipping**: Prevents exploding gradients
6. **Optimizer step**: Updates model parameters
7. **Logging and evaluation**: Periodically logs metrics and evaluates on validation data

```mermaid
flowchart TD
    subgraph "Training Loop"
        lr["Update Learning Rate"]
        forward["Forward Pass"]
        backward["Backward Pass & Accumulate"]
        clip["Clip Gradients"]
        optim["Optimizer Step"]
        log["Logging"]
        eval["Periodic Evaluation"]
        
        lr --> forward
        forward --> backward
        backward -->|"After gradient_accumulation_steps"| clip
        clip --> optim
        optim --> log
        log -->|"Every eval_interval"| eval
        eval --> lr
    end
```

Sources: [train.py:247-340]()

### Learning Rate Scheduling

The training process implements a learning rate schedule with warmup and cosine decay:

1. **Linear warmup**: Increases the learning rate linearly for `warmup_iters` iterations
2. **Cosine decay**: Decreases the learning rate following a cosine curve to `min_lr`

```mermaid
flowchart LR
    subgraph "Learning Rate Schedule"
        warmup["Linear Warmup"]
        decay["Cosine Decay"]
        minimum["Minimum LR"]
        
        warmup -->|"After warmup_iters"| decay
        decay -->|"After lr_decay_iters"| minimum
    end
```

Sources: [train.py:228-240]()

## Distributed Training

The codebase supports distributed training using PyTorch's Distributed Data Parallel (DDP). This allows training on multiple GPUs across multiple nodes, significantly speeding up the training process.

### DDP Configuration

Distributed training is configured through environment variables:
- `RANK`: Global rank of the process
- `LOCAL_RANK`: Local rank of the process within the node
- `WORLD_SIZE`: Total number of processes

```mermaid
flowchart TD
    subgraph "Distributed Training Setup"
        env["Environment Variables\nRANK, LOCAL_RANK, WORLD_SIZE"]
        init_process["Initialize Process Group"]
        device["Set Device to cuda:LOCAL_RANK"]
        grad_accum["Scale Gradient Accumulation Steps"]
        model_wrap["Wrap Model in DDP"]
        
        env --> init_process
        init_process --> device
        device --> grad_accum
        grad_accum --> model_wrap
    end
```

Sources: [train.py:93-106](), [train.py:202-208]()

### Multi-Node Training

For multi-node training, `torchrun` is used with additional parameters specifying node rank and master address:

```bash
# On master node
torchrun --nproc_per_node=8 --nnodes=2 --node_rank=0 --master_addr=123.456.123.456 --master_port=1234 train.py

# On worker node
torchrun --nproc_per_node=8 --nnodes=2 --node_rank=1 --master_addr=123.456.123.456 --master_port=1234 train.py
```

Sources: [train.py:1-17]()

## Performance Optimization

The training script implements several optimizations to maximize training efficiency:

### Mixed Precision Training

The training supports different precision formats:
- `float32`: Full precision
- `bfloat16`: Brain floating-point format
- `float16`: Half precision (uses automatic gradient scaling)

```mermaid
flowchart LR
    subgraph "Mixed Precision Training"
        dtype["dtype Selection"]
        ctx["Autocast Context"]
        scaler["GradScaler (for float16)"]
        
        dtype -->|"Sets"| ctx
        dtype -->|"Enables if float16"| scaler
        ctx -->|"Wraps"| forward["Forward Pass"]
        scaler -->|"Scales"| backward["Backward Pass"]
    end
```

Sources: [train.py:123-129](), [train.py:187-188](), [train.py:304-311]()

### Model Compilation

PyTorch 2.0's model compilation can be enabled to improve performance:

```python
if compile:
    print("compiling the model... (takes a ~minute)")
    unoptimized_model = model
    model = torch.compile(model)  # requires PyTorch 2.0
```

Sources: [train.py:196-200]()

### Model FLOPS Utilization

The training process tracks Model FLOPS Utilization (MFU), which measures how efficiently the hardware is being used:

```python
if local_iter_num >= 5:  # let the training loop settle a bit
    mfu = raw_model.estimate_mfu(batch_size * gradient_accumulation_steps, dt)
    running_mfu = mfu if running_mfu == -1.0 else 0.9 * running_mfu + 0.1 * mfu
```

Sources: [train.py:329-331]()

## Evaluation and Checkpointing

The training process periodically evaluates the model on validation data and saves checkpoints when performance improves.

### Loss Estimation

The `estimate_loss` function evaluates the model on both training and validation data using multiple batches:

```mermaid
flowchart TD
    subgraph "Loss Estimation"
        eval_mode["Set Model to Eval Mode"]
        batches["Get eval_iters Batches"]
        forward["Forward Pass"]
        collect["Collect Losses"]
        average["Average Losses"]
        train_mode["Set Model to Train Mode"]
        
        eval_mode --> batches
        batches --> forward
        forward --> collect
        collect --> average
        average --> train_mode
    end
```

Sources: [train.py:211-226]()

### Checkpointing

When validation loss improves, the training process saves a checkpoint containing:
- Model state
- Optimizer state
- Model arguments
- Current iteration number
- Best validation loss
- Configuration

Additionally, the model is exported to a binary format using the `model_export` function.

```mermaid
flowchart TD
    subgraph "Checkpointing Process"
        check["Check if val_loss Improved"]
        save_checkpoint["Save Checkpoint"]
        export["Export Model to Binary Format"]
        
        check -->|"If improved"| save_checkpoint
        save_checkpoint --> export
    end
```

Sources: [train.py:261-291]()

## Monitoring and Logging

The training process includes comprehensive logging:

1. **Console logging**: Prints loss, learning rate, iteration time, and MFU
2. **Weights & Biases (optional)**: Logs metrics to the wandb platform

```mermaid
flowchart TD
    subgraph "Logging System"
        console["Console Logging"]
        wandb["Weights & Biases\n(Optional)"]
        
        metrics["Training Metrics\n- Loss\n- Learning Rate\n- Iteration Time\n- MFU"]
        
        metrics --> console
        metrics -->|"If wandb_log=True"| wandb
    end
```

Sources: [train.py:242-246](), [train.py:322-334](), [train.py:261-277]()

## Conclusion

The training process in llama2.c provides a flexible, efficient approach to training Llama 2 models with support for distributed training, mixed precision, and comprehensive monitoring. The codebase emphasizes simplicity while maintaining performance, making it suitable for both educational purposes and practical applications.

Sources: [train.py:1-344]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tinystories.py](tinystories.py)

</details>



This document covers the data preparation pipeline for the llama2.c training system. Data preparation is a critical step that involves downloading raw text data, tokenizing it, and creating efficient data loaders for model training. The focus is on the TinyStories dataset, which is used as the default training corpus for the models in this repository.

For information about the overall training process, see [Training Process](#3.2). For details about the tokenizer implementation, see [Tokenizer](#3.4).

## Overview of Data Preparation Pipeline

The data preparation pipeline in llama2.c is designed to be executed in sequential stages, each building upon the previous one:

1. **Data Download**: Acquiring the TinyStories dataset
2. **Vocabulary Training** (Optional): Training a custom tokenizer vocabulary
3. **Pretokenization**: Converting raw text into token IDs
4. **Data Loading**: Efficiently loading pretokenized data during training

```mermaid
flowchart TD
    subgraph "Data Preparation Pipeline"
        A["Raw Text Data"] --> B["Download Stage"]
        B --> C["Raw Text Files (.json)"]
        
        C -->|"Optional"| D["Vocabulary Training Stage"]
        D -->|"Custom Tokenizer"| F["Tokenizer Model (.model)"]
        
        C -->|"Using Llama2 Tokenizer"| E["Pretokenization Stage"]
        F --> E
        
        E --> G["Pretokenized Files (.bin)"]
        G --> H["Data Loading Stage"]
        H --> I["Training Batches"]
    end
```

Sources: [tinystories.py:41-69](), [tinystories.py:71-124](), [tinystories.py:159-172](), [tinystories.py:175-224]()

## Dataset Acquisition

The TinyStories dataset is automatically downloaded and extracted using the `download()` function. This dataset consists of simple, short stories designed for training language models.

Key steps in the download process:
1. Download the compressed dataset archive from HuggingFace
2. Extract the archive into JSON data shards
3. Perform basic verification of the extracted data

```mermaid
flowchart LR
    subgraph "Dataset Download Process"
        A["download() Function"] --> B["Create Cache Directory"]
        B --> C{"Archive\nExists?"}
        C -->|"No"| D["Download .tar.gz File"]
        C -->|"Yes"| E["Skip Download"]
        D --> F{"Data Dir\nExists?"}
        E --> F
        F -->|"No"| G["Extract Archive"]
        F -->|"Yes"| H["Skip Extraction"]
        G --> I["Verify Data"]
        H --> I
    end
```

Sources: [tinystories.py:41-69]()

The download function creates a `data` directory to store all dataset files. The dataset is downloaded from the HuggingFace repository and extracted into JSON files, each representing a data shard.

## Tokenization Options

The pipeline supports two tokenization approaches:

1. **Llama 2 Default Tokenizer**: Using the pre-trained tokenizer from Meta's Llama 2
2. **Custom Tokenizer**: Training a new tokenizer with a specified vocabulary size

The choice affects both vocabulary size and tokenization quality for the specific dataset.

```mermaid
flowchart TD
    subgraph "Tokenization Options"
        A["Tokenization Choice"] --> B{"vocab_size = 0?"}
        B -->|"Yes"| C["Use Llama 2 Tokenizer"]
        B -->|"No"| D["Train Custom Tokenizer"]
        D --> E["SentencePiece Training"]
        E --> F["Custom Tokenizer Model"]
        C --> G["Pretokenization"]
        F --> G
    end
```

Sources: [tinystories.py:228-237](), [tinystories.py:71-124]()

The `vocab_size` parameter (default: 0) determines whether to use the Llama 2 tokenizer or train a custom one. A value of 0 means using the Llama 2 tokenizer, while a positive value specifies the vocabulary size for a custom tokenizer.

## Custom Vocabulary Training

When using a custom tokenizer, the `train_vocab()` function trains a SentencePiece tokenizer on a subset of the TinyStories dataset. This process:

1. Extracts a representative sample of text from the dataset
2. Trains a BPE (Byte Pair Encoding) tokenizer with the specified vocabulary size
3. Saves the tokenizer model for later use in pretokenization

```mermaid
flowchart TD
    subgraph "Vocabulary Training Process"
        A["train_vocab() Function"] --> B["Select Sample Shards"]
        B --> C["Extract Text to tiny.txt"]
        C --> D["Train SentencePiece Model"]
        D --> E["Save Tokenizer Model"]
        E --> F["tok{N}.model File"]
    end
```

Sources: [tinystories.py:71-124]()

The custom tokenizer is trained using SentencePiece with BPE encoding. The training uses a subset of the data shards (10 by default) to create an efficient vocabulary that captures the linguistic patterns in the TinyStories dataset.

## Pretokenization Process

The pretokenization stage converts all text data into sequences of token IDs, which are then stored as binary files for efficient loading during training.

Key operations in pretokenization:
1. Load the appropriate tokenizer (Llama 2 or custom)
2. Process each data shard in parallel
3. Convert text to token sequences with BOS (Beginning of Sequence) token
4. Save tokenized data as binary files

```mermaid
flowchart TD
    subgraph "Pretokenization Process"
        A["pretokenize() Function"] --> B["Select Tokenizer Model"]
        B --> C["Process Shards in Parallel Pool"]
        C --> D["For Each Shard"]
        D --> E["Load JSON Data"]
        E --> F["Tokenize Each Story"]
        F --> G["Add BOS Tokens"]
        G --> H["Convert to uint16 Array"]
        H --> I["Save as Binary File"]
    end
```

Sources: [tinystories.py:127-172](), [tinystories.py:159-172]()

The pretokenization process uses a ProcessPoolExecutor to parallelize the work across multiple CPU cores, significantly speeding up the tokenization of large datasets. Each text story is tokenized with a BOS token (ID=1) and saved as a binary file with the same base name as its source JSON file.

## Data Loading System

The `PretokDataset` class provides an efficient data loading mechanism that:

1. Dynamically loads pretokenized data from disk
2. Handles data sharding across multiple workers
3. Supports distributed training setups
4. Creates training examples of the specified sequence length

```mermaid
flowchart TD
    subgraph "Data Loading System"
        A["Task.iter_batches()"] --> B["Create PretokDataset"]
        B --> C["Create DataLoader"]
        C --> D["Iterator Yields Batches"]
        
        E["PretokDataset.__iter__()"] --> F["Find Binary Files"]
        F --> G["Split Train/Test"]
        G --> H["Memory-Map Binary Files"]
        H --> I["Extract Sequence Chunks"]
        I --> J["Create x,y Pairs"]
        J --> K["Yield Training Samples"]
    end
```

Sources: [tinystories.py:175-224](), [tinystories.py:239-250]()

The data loading system uses memory-mapped files to efficiently access the large pretokenized data files without loading them entirely into RAM. It creates input-target pairs for training by sliding a window over the token sequences, where each input `x` has a corresponding target `y` that is shifted by one position.

## End-to-End Data Pipeline

The complete data preparation workflow connects all stages from raw data to training batches:

```mermaid
flowchart TD
    subgraph "End-to-End Data Pipeline"
        A["Raw TinyStories Dataset"] --> B["download()"]
        B --> C["JSON Data Shards"]
        
        C -->|"vocab_size > 0"| D["train_vocab()"]
        D --> E["Custom Tokenizer Model"]
        E --> F["pretokenize()"]
        
        C -->|"vocab_size = 0"| F
        
        F --> G["Binary Token Files"]
        G --> H["PretokDataset"]
        H --> I["DataLoader"]
        I --> J["Training Batches"]
        J --> K["Model Training"]
    end
```

Sources: [tinystories.py:255-281]()

## Command-Line Interface

The data preparation pipeline can be executed from the command line with the following commands:

1. For using the Llama 2 tokenizer:
   ```
   python tinystories.py download
   python tinystories.py pretokenize
   ```

2. For training and using a custom tokenizer:
   ```
   python tinystories.py download
   python tinystories.py train_vocab --vocab_size=2048
   python tinystories.py pretokenize --vocab_size=2048
   ```

Sources: [tinystories.py:255-281]()

## Data Storage Structure

The data preparation pipeline creates a specific directory structure:

```
data/
├── TinyStories_all_data/        # Raw JSON shards and default tokenized files
│   ├── shard0.json              # Raw text data
│   ├── shard0.bin               # Tokenized with Llama 2 tokenizer
│   └── ...
├── tok{N}/                      # For custom tokenizer with vocab size N
│   ├── shard0.bin               # Tokenized with custom tokenizer
│   └── ...
├── tok{N}.model                 # Custom tokenizer model
└── tiny.txt                     # Temporary file for tokenizer training
```

The structure varies depending on whether the default Llama 2 tokenizer or a custom tokenizer is used. With a custom tokenizer, the binary files are stored in a separate `tok{N}` directory where `N` is the vocabulary size.

Sources: [tinystories.py:147-150](), [tinystories.py:165-166](), [tinystories.py:195-202]()

## Technical Implementation Details

### Pretokenization Workflow

The pretokenization process converts each text story into a sequence of token IDs:

| Step | Operation | Code Reference |
|------|-----------|----------------|
| 1 | Load the tokenizer model | `get_tokenizer_model_path()` |
| 2 | Process each shard in parallel | `ProcessPoolExecutor()` |
| 3 | Load and tokenize each story | `enc.encode(text, bos=True, eos=False)` |
| 4 | Convert tokens to uint16 array | `np.array(all_tokens, dtype=np.uint16)` |
| 5 | Save binary file | `f.write(all_tokens.tobytes())` |

Sources: [tinystories.py:127-157]()

### Data Loading Implementation

The data loading system creates training examples by:

| Step | Operation | Code Reference |
|------|-----------|----------------|
| 1 | Memory-map binary files | `np.memmap(shard, dtype=np.uint16, mode="r")` |
| 2 | Calculate batch indices | `num_batches = len(m) // self.max_seq_len` |
| 3 | Shuffle access order | `rng.shuffle(ixs)` |
| 4 | Extract sequence chunks | `chunk = torch.from_numpy((m[start:end]).astype(np.int64))` |
| 5 | Create input-target pairs | `x = chunk[:-1]; y = chunk[1:]` |

Sources: [tinystories.py:175-224]()

This implementation is optimized for both efficiency and randomization, ensuring that the model sees diverse examples during training while minimizing memory usage.

---

# Page: Tokenizer

# Tokenizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/train_llama_tokenizer.md](doc/train_llama_tokenizer.md)
- [tokenizer.py](tokenizer.py)

</details>



This document describes the tokenizer component in the llama2.c repository, which is responsible for converting between raw text and token IDs that the language model processes. The tokenizer is used in both the training process and inference engines. For information about the model architecture, see [Transformer Model Architecture](#3.1), and for information about the training process, see [Training Process](#3.2).

## Overview

The tokenizer in llama2.c is based on the SentencePiece library, using Byte Pair Encoding (BPE) as its tokenization algorithm. It plays a critical role in the system by:

1. Converting raw text into numerical token IDs during training
2. Encoding user prompts into tokens during inference
3. Decoding model outputs back into human-readable text

```mermaid
flowchart LR
    subgraph "Tokenization Flow"
        direction LR
        text["Raw Text"] --> tokenizer["Tokenizer.encode()"] --> tokens["Token IDs"]
        tokens --> decoder["Tokenizer.decode()"] --> out_text["Output Text"]
    end

    subgraph "System Integration"
        direction TB
        tok_model["tokenizer.model"] --> training["Training System"]
        tok_model --> export["Binary Export"]
        export --> c_inference["C Inference Engines"]
    end
```

Sources: [tokenizer.py:14-39]()

## Tokenizer Implementation

The main implementation of the tokenizer is in the `Tokenizer` class, which wraps the SentencePieceProcessor from the sentencepiece library. 

### Core Components

```mermaid
classDiagram
    class Tokenizer {
        -SentencePieceProcessor sp_model
        -str model_path
        -int n_words
        -int bos_id
        -int eos_id
        -int pad_id
        +__init__(tokenizer_model)
        +encode(s, bos, eos)
        +decode(t)
        +export()
    }
```

The tokenizer maintains several important properties:

| Property | Description |
|----------|-------------|
| `n_words` | Total vocabulary size |
| `bos_id` | Beginning-of-sequence token ID (typically 1) |
| `eos_id` | End-of-sequence token ID (typically 2) |
| `pad_id` | Padding token ID (typically -1) |

Sources: [tokenizer.py:14-28]()

### Core Functionality

The tokenizer provides three main functions:

1. **encode**: Converts a string to a list of token IDs, optionally adding BOS/EOS tokens
2. **decode**: Converts a list of token IDs back to a string
3. **export**: Exports the tokenizer model to a binary format for use in C inference engines

Sources: [tokenizer.py:29-71]()

## Tokenization Process

The tokenization process converts between text and token IDs that the model can process.

```mermaid
flowchart TD
    input["Input Text"] --> preprocessing["Preprocessing\n(unicode normalization)"]
    preprocessing --> bpe["BPE Tokenization"]
    bpe --> specialTokens["Add Special Tokens\n(BOS/EOS if requested)"]
    specialTokens --> tokenIds["Token IDs"]
    
    tokenIds --> decoding["Decoding"]
    decoding --> outputText["Output Text"]
```

### Encoding

When encoding text, the tokenizer:

1. Applies preprocessing (if configured in the model)
2. Splits the text according to the BPE algorithm 
3. Optionally prepends the beginning-of-sequence token
4. Optionally appends the end-of-sequence token

```python
# Example of encoding (pseudo-code based on the implementation)
encoded_tokens = sp_model.encode(text)
if add_bos:
    encoded_tokens = [bos_id] + encoded_tokens
if add_eos:
    encoded_tokens = encoded_tokens + [eos_id]
```

### Decoding

When decoding token IDs back to text, the tokenizer:

1. Passes the token IDs to the SentencePiece decoder
2. The decoder maps tokens back to text segments
3. These segments are joined to form the final output

Sources: [tokenizer.py:29-39]()

## Tokenizer Export for Inference

For the C inference engines to use the tokenizer, it must be exported to a binary format. The `export()` method handles this conversion:

```mermaid
flowchart LR
    tokenModel["tokenizer.model"] --> exportProcess["Tokenizer.export()"]
    exportProcess --> tokenBin["tokenizer.bin"]
    tokenBin --> cInference["C Inference Engines\n(run.c, runq.c)"]
```

### Binary Format Structure

The binary export creates a file with the following structure:

1. A 4-byte integer indicating the maximum token length
2. For each token in the vocabulary:
   - 4-byte float score
   - 4-byte integer for token byte length
   - The token's bytes (UTF-8 encoded)

This format is designed to be easy to load and use in the C inference engines.

Sources: [tokenizer.py:41-71]()

## Training a Custom Tokenizer

Llama2.c supports training custom tokenizers using SentencePiece. The process follows Meta's approach with some adjustments.

### Key Configuration Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `model_type` | BPE | Uses Byte Pair Encoding algorithm |
| `character_coverage` | 1.0 | Ensures all characters in the training data are covered |
| `split_digits` | true | Digits are split into separate tokens |
| `allow_whitespace_only_pieces` | true | Allows whitespace-only tokens |
| `byte_fallback` | true | Falls back to byte encoding for unknown characters |
| `normalization_rule_name` | identity | No normalization applied |

### Training Process Overview

```mermaid
flowchart TD
    trainingData["Training Text Data"] --> sentenceSplitting["Sentence Splitting"]
    sentenceSplitting --> bpeTraining["BPE Training Algorithm"]
    bpeTraining --> vocabGeneration["Vocabulary Generation"]
    vocabGeneration --> modelOutput["tokenizer.model File"]
```

The training can be performed either using the `spm_train` command-line tool or via the Python bindings, as implemented in `tinystories.py`.

Sources: [doc/train_llama_tokenizer.md:1-100]()

## Integration with System Components

The tokenizer is integrated with both the training system and the inference engines.

```mermaid
flowchart TD
    subgraph "Training Integration"
        rawData["Raw Text Data"] --> trainTok["Train Tokenizer/\nLoad Pretrained"]
        trainTok --> tokModel["tokenizer.model"]
        rawData --> encode["Encode Training Data"]
        tokModel --> encode
        encode --> tokenizedData["Tokenized Data"]
        tokenizedData --> modelTraining["Model Training"]
    end

    subgraph "Inference Integration"
        tokModel --> exportBin["Export to Binary"]
        exportBin --> tokBin["tokenizer.bin"]
        userPrompt["User Prompt"] --> encodePrompt["Encode Prompt"]
        tokModel --> encodePrompt
        encodePrompt --> inferenceEngine["Inference Engine\n(run.c/runq.c)"]
        inferenceEngine --> decodeOutput["Decode Output"]
        tokModel --> decodeOutput
        decodeOutput --> generatedText["Generated Text"]
    end
```

### In the Training Process

During training:
1. The tokenizer is used to convert the training corpus into token IDs
2. These token IDs are fed to the model for training
3. The tokenizer is stored for later use in inference

### In the Inference Process

During inference:
1. User prompts are tokenized using the same tokenizer
2. The model processes these tokens and generates new token IDs
3. The tokenizer decodes the generated token IDs back to text

Sources: [tokenizer.py:14-71](), [doc/train_llama_tokenizer.md:79-100]()

## Command-Line Usage

The tokenizer script can be run directly to export a tokenizer model to the binary format:

```bash
python tokenizer.py [--tokenizer-model PATH_TO_MODEL]
```

If no model path is provided, it defaults to `tokenizer.model` in the current directory.

Sources: [tokenizer.py:72-78]()

---

# Page: Model Export

# Model Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [export.py](export.py)

</details>



This document details the model export system in the llama2.c repository, which serves as a bridge between model training and inference. The export system converts models from various sources into optimized binary formats that can be efficiently loaded and run by the C inference engines ([run.c]() and [runq.c]()). For information about using the exported models with inference engines, see [Using the Inference Engines](#2.4).

## Overview

The model export system enables you to convert trained Llama 2 models from different sources (PyTorch checkpoints, Meta's official Llama 2 weights, or Hugging Face models) into binary formats optimized for the C-based inference engines. This conversion is essential as it translates the model architecture and weights into a format that can be directly loaded by the C code without requiring Python dependencies during inference.

```mermaid
flowchart LR
    subgraph "Input Sources"
        direction TB
        pytorch["PyTorch Models\n(llama2.c trained)"]
        meta["Meta Llama 2\nModels"]
        hf["Hugging Face\nLlama 2 Models"]
    end
    
    subgraph "Export System"
        direction TB
        export["export.py"]
    end
    
    subgraph "Output Formats"
        direction TB
        v0["Legacy Format (v0)\n.bin file"]
        v1["Float32 Format (v1)\n.bin file"]
        v2["Int8 Quantized (v2)\n.bin file"]
        hf_out["HuggingFace Format\npytorch_model.bin"]
    end
    
    pytorch --> export
    meta --> export
    hf --> export
    
    export --> v0
    export --> v1
    export --> v2
    export --> hf_out
    
    v0 --> run["run.c\n(fp32 inference)"]
    v1 --> run
    v2 --> runq["runq.c\n(int8 inference)"]
```

Sources: [export.py:1-16](), [README.md:68-141]()

## Supported Input Formats

The export system can load and convert models from three primary sources:

| Source Type | Description | Loading Function |
|-------------|-------------|------------------|
| PyTorch Checkpoints | Models trained using the llama2.c training system | `load_checkpoint()` |
| Meta Llama 2 | Official Llama 2 weights released by Meta | `load_meta_model()` |
| Hugging Face | Models available on Hugging Face Hub | `load_hf_model()` |

Each input format requires specific processing to normalize the model architecture and weights into a consistent internal representation before export.

Sources: [export.py:354-486]()

## Export Formats

The system supports multiple output formats, each with different characteristics and use cases:

```mermaid
classDiagram
    class ModelExport {
        +model_export()
        +version1_export()
        +version2_export()
        +legacy_export()
        +hf_export()
    }
    
    class Version0 {
        -No header
        -Float32 weights
        -Legacy format
        +Backward compatibility
    }
    
    class Version1 {
        -Proper 256-byte header
        -Float32 weights
        -Improved structure
        +Modern format for fp32
    }
    
    class Version2 {
        -Proper 256-byte header
        -Int8 quantized weights (Q8_0)
        -Smaller file size
        -Faster inference
        +Optimized for efficiency
    }
    
    class HuggingFace {
        -pytorch_model.bin
        -config.json
        +Standard HF format
    }
    
    ModelExport --> Version0 : exports
    ModelExport --> Version1 : exports
    ModelExport --> Version2 : exports
    ModelExport --> HuggingFace : exports
    
    Version0 -- Version1 : improved by
    Version1 -- Version2 : optimized by
```

Sources: [export.py:492-510](), [README.md:118-141]()

### Legacy Format (v0)

The original binary format used by llama2.c, which stores all weights in float32 precision without a proper header. This format is being deprecated but remains supported for backward compatibility.

Key characteristics:
- No formal header structure except for basic model parameters
- All weights stored in float32 precision
- Uses positive/negative vocab size as a flag for shared classifier

Sources: [export.py:75-127]()

### Float32 Format (v1)

An improved binary format that maintains full float32 precision but adds a proper header structure.

Key characteristics:
- 256-byte header with:
  - Magic number ("ak42" in ASCII)
  - Version identifier
  - Model parameters
  - Additional flags (e.g., shared classifier)
- All weights stored in float32 precision
- Uniform weight organization

The header structure ensures proper validation when loading models and allows for future extensions.

Sources: [export.py:132-180]()

### Int8 Quantized Format (v2)

A quantized format that reduces model size and potentially improves inference speed by storing weights in int8 precision.

Key characteristics:
- Same 256-byte header structure as v1
- Matrix multiplication weights quantized to int8 (Q8_0)
- Symmetric quantization in the range [-127, 127]
- Quantization performed in groups to reduce the effect of outliers
- RMSNorm parameters kept in float32 for accuracy
- Significantly smaller file size (roughly 4x reduction)

This format is optimized for use with the quantized inference engine ([runq.c]()) and provides a good balance between model size, inference speed, and prediction quality.

Sources: [export.py:182-260](), [README.md:118-141]()

### HuggingFace Export

Exports the model to the standard Hugging Face format for use outside of llama2.c.

Key characteristics:
- Creates a directory with `pytorch_model.bin` and `config.json`
- Follows Hugging Face's expected model structure
- Compatible with Hugging Face's Transformers library

Sources: [export.py:262-351]()

## File Format Structure

The binary file formats (v1 and v2) follow a structured layout to ensure consistency and ease of loading.

```mermaid
flowchart TD
    subgraph "Binary File Structure"
        header["Header (256 bytes)"]
        weights["Model Weights Section"]
    end
    
    subgraph "Header Details"
        magic["Magic Number ('ak42')"]
        version["Version (1 or 2)"]
        params["Model Parameters\n- dim\n- hidden_dim\n- n_layers\n- n_heads\n- n_kv_heads\n- vocab_size\n- max_seq_len"]
        flags["Additional Flags\n- shared_classifier\n- group_size (v2 only)"]
        padding["Padding (to 256 bytes)"]
    end
    
    subgraph "Weights Organization (v1)"
        attention_norm["Attention Norm Weights"]
        ffn_norm["FFN Norm Weights"]
        final_norm["Final Norm Weight"]
        embeddings["Token Embeddings"]
        attention_weights["Attention Weights\n(wq, wk, wv, wo)"]
        ffn_weights["FFN Weights\n(w1, w2, w3)"]
        classifier["Classifier (if not shared)"]
    end

    subgraph "Weights Organization (v2)"
        fp32_weights["Float32 Weights\n- All norm weights"]
        int8_weights["Int8 Weights + Scale Factors\n- Embeddings\n- Attention matrices\n- FFN matrices\n- Classifier (if not shared)"]
    end
    
    header --> magic
    header --> version
    header --> params
    header --> flags
    header --> padding
    
    weights --> attention_norm
    weights --> ffn_norm
    weights --> final_norm
    weights --> embeddings
    weights --> attention_weights
    weights --> ffn_weights
    weights --> classifier
    
    version -- "v1" --> attention_norm
    version -- "v2" --> fp32_weights
    version -- "v2" --> int8_weights
```

Sources: [export.py:132-180](), [export.py:182-260]()

## Usage Guide

The model export system is primarily accessed through the `export.py` script. Here are the main ways to use it:

### Basic Usage

To export a model, use the following command format:

```
python export.py <output_filepath> --<model_source> <path_to_model> [--version <version_number>]
```

Where:
- `<output_filepath>` is the path where the exported model will be saved
- `<model_source>` is one of: `--checkpoint`, `--meta-llama`, or `--hf`
- `<path_to_model>` is the path to the source model
- `<version_number>` is the export format version (0, 1, 2, or -1 for HuggingFace)

### Example Commands

1. Exporting a PyTorch checkpoint to float32 format:
   ```
   python export.py model.bin --checkpoint path/to/checkpoint.pt --version 1
   ```

2. Exporting Meta's Llama 2 model to quantized format:
   ```
   python export.py llama2_7b_q80.bin --meta-llama path/to/llama/model/7B --version 2
   ```

3. Exporting a Hugging Face model to float32 format:
   ```
   python export.py model.bin --hf organization/model-name --version 1
   ```

4. Exporting a model to HuggingFace format:
   ```
   python export.py hf_export_dir --checkpoint path/to/checkpoint.pt --version -1
   ```

Sources: [export.py:540-567](), [README.md:68-79]()

## Quantization Process

For int8 quantized format (v2), the system uses a technique called Q8_0 quantization, which is a symmetric quantization approach to convert float32 weights to int8.

The quantization process works as follows:

1. Weights are divided into groups of a fixed size (default: 64)
2. For each group:
   - Find the maximum absolute value
   - Calculate a scaling factor to map the range to [-127, 127]
   - Convert the float values to integers by multiplying by the scaling factor and rounding
   - Store both the quantized integers and the scaling factors

This approach allows for:
- Significant reduction in model size (approximately 4x)
- Faster inference due to integer arithmetic
- Minimal loss in model quality

The quantized model can be used with [runq.c](), which is specifically designed to work with int8 quantized weights.

Sources: [export.py:46-70](), [export.py:182-260](), [README.md:118-141]()

## Performance Considerations

When deciding which export format to use, consider the following performance trade-offs:

| Format | File Size | Inference Speed | Model Quality | Use Case |
|--------|-----------|-----------------|---------------|----------|
| v0/v1 (fp32) | Larger (4 bytes/param) | Slower | Original quality | Highest accuracy needed |
| v2 (int8) | Smaller (~1 byte/param) | Faster | Slightly reduced | Efficiency prioritized |

For most use cases, the int8 quantized format (v2) offers the best balance of size, speed, and quality. According to the documentation, users typically see around 3x speedup in inference while maintaining good output quality.

Sources: [README.md:118-141]()

## Integration with Inference Engines

The exported models are designed to be used with the C inference engines:

1. Float32 models (v0, v1) are used with [run.c]()
2. Int8 quantized models (v2) are used with [runq.c]()

To run inference with an exported model:

```
# For float32 models
./run model.bin [options]

# For int8 quantized models
./runq model_q80.bin [options]
```

For more details on inference options and capabilities, see [Using the Inference Engines](#2.4).

Sources: [README.md:118-141]()

---

# Page: Export Formats

# Export Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [export.py](export.py)

</details>



This document details the various model export formats available in the llama2.c codebase. It explains how models are converted from PyTorch into optimized binary formats for inference. For information about the actual conversion process, see [Converting Models](#4.2).

## Format Overview

The llama2.c codebase supports multiple export formats for trained models, each designed for specific use cases and performance characteristics:

```mermaid
flowchart TD
    subgraph "Model Sources"
        custom["Custom Trained Model"]
        meta["Meta's Llama2 Model"]
        hf_src["HuggingFace Model"]
    end
    
    subgraph "Export Formats"
        legacy["Legacy Format (v0)"]
        v1["Version 1 Format (v1)\nFull Float32"]
        v2["Version 2 Format (v2)\nInt8 Quantized"]
        hf["HuggingFace Format (v-1)"]
    end
    
    subgraph "Inference Engines"
        run["run.c\n(Full precision)"]
        runq["runq.c\n(Quantized)"]
        external["External Systems"]
    end
    
    custom --> export["model_export()"]
    meta --> export
    hf_src --> export
    
    export -- "version=0" --> legacy
    export -- "version=1" --> v1
    export -- "version=2" --> v2
    export -- "version=-1" --> hf
    
    legacy --> run
    v1 --> run
    v2 --> runq
    hf --> external
```

Sources: [export.py:490-510]()

## Export Format Details

The following table summarizes the key characteristics of each export format:

| Format | Version Number | Precision | Header | File Extension | Primary Use Case |
|--------|---------------|-----------|--------|---------------|-----------------|
| Legacy | 0 | float32 | Simple | .bin | Original format (deprecated) |
| Version 1 | 1 | float32 | 256-byte | .bin | Full-precision inference |
| Version 2 | 2 | int8 (quantized) | 256-byte | .bin | Memory-efficient inference |
| HuggingFace | -1 | Configurable | N/A | Directory | Integration with external systems |

Sources: [export.py:494-500]()

### Binary Format Structure

```mermaid
flowchart TD
    subgraph "Version 1 Format (v1)"
        direction TB
        v1_header["Header (256 bytes)"]
        v1_weights["Model Weights (fp32)"]
        
        subgraph "Header Structure"
            direction LR
            magic["Magic: 'ak42'\n(4 bytes)"] --> 
            version["Version: 1\n(4 bytes)"] --> 
            params["Model Parameters\n(28 bytes)"] --> 
            flags["Flags\n(1+ bytes)"] --> 
            padding["Zero Padding\n(to 256 bytes)"]
        end
    end
    
    subgraph "Version 2 Format (v2)"
        direction TB
        v2_header["Header (256 bytes)\n(Same structure as v1)"]
        v2_norm["Layer Norm Weights\n(fp32)"]
        v2_quant["Quantized Weights\n(int8)"]
        v2_scales["Scale Factors\n(fp32)"]
    end
```

Sources: [export.py:132-180](), [export.py:182-260]()

### Legacy Format (v0)

The original format used in early versions of llama2.c. This format is now deprecated but maintained for backward compatibility.

**Key characteristics:**
- Simple header structure (28 bytes) containing model dimensions
- All weights stored in float32 precision
- Shared classifier flag encoded in the sign of the vocabulary size

**Header structure:**
```
struct { 
    int dim;
    int hidden_dim;
    int n_layers; 
    int n_heads;
    int n_kv_heads; 
    int vocab_size; 
    int max_seq_len;
}
```

Sources: [export.py:75-127]()

### Version 1 Format (v1)

An improved format with a proper 256-byte header for better organization and compatibility.

**Key characteristics:**
- 256-byte header with magic number ("ak42")
- All weights stored in float32 precision
- Improved organization of weights for efficient loading
- Explicit shared classifier flag

The weights are organized in the following order:
1. Attention normalization weights
2. FFN normalization weights
3. Final normalization weight
4. Token embedding weights
5. Various attention and feed-forward weights

Sources: [export.py:132-180]()

### Version 2 Format (v2)

A quantized format that significantly reduces model size while maintaining reasonable accuracy.

**Key characteristics:**
- Same 256-byte header structure as Version 1
- Layer normalization weights remain in float32
- Other weights quantized to int8 in groups
- Each quantized weight followed by its scale factors

The quantization process:
- Weights are divided into groups (default size: 64)
- Each group is quantized to int8 range [-127,127]
- Scale factors (float32) stored for each group
- Provides 4x compression compared to float32

Sources: [export.py:182-260]()

### HuggingFace Format (v-1)

Converts the model to the HuggingFace Transformers format for use with external libraries.

**Key characteristics:**
- Creates a directory with multiple files
- Contains `pytorch_model.bin` and `config.json`
- Compatible with HuggingFace Transformers ecosystem
- Supports configurable precision (fp16/fp32)

Sources: [export.py:262-351]()

## Export Process

The export process follows these general steps:

```mermaid
sequenceDiagram
    participant User
    participant export.py as "export.py"
    participant Model as "PyTorch Model"
    participant Output as "Output File"
    
    User->>export.py: Invoke with model & format version
    export.py->>Model: Load model
    
    alt Legacy Format (v0)
        export.py->>export.py: Call "legacy_export()"
        export.py->>Output: Write simple header
        export.py->>Output: Write all weights in fp32
    else Version 1 Format (v1)
        export.py->>export.py: Call "version1_export()"
        export.py->>Output: Write 256-byte header
        export.py->>Output: Write all weights in fp32
    else Version 2 Format (v2)
        export.py->>export.py: Call "version2_export()"
        export.py->>Output: Write 256-byte header
        export.py->>Output: Write norm weights in fp32
        export.py->>Output: Quantize remaining weights
        export.py->>Output: Write quantized weights + scales
    else HuggingFace Format (v-1)
        export.py->>export.py: Call "hf_export()"
        export.py->>Output: Convert state dict
        export.py->>Output: Generate config.json
        export.py->>Output: Save files to directory
    end
    
    export.py->>User: Return success/failure
```

Sources: [export.py:490-568]()

## Compatibility Matrix

| Export Format | run.c | runq.c | External Tools |
|---------------|-------|--------|---------------|
| Legacy (v0)   | ✓     | ✗      | ✗             |
| Version 1 (v1)| ✓     | ✗      | ✗             |
| Version 2 (v2)| ✗     | ✓      | ✗             |
| HuggingFace   | ✗     | ✗      | ✓             |

Sources: [export.py:15-16]()

## Format Selection Guide

Use the following guidelines to choose the appropriate export format:

- **Legacy Format (v0)**: Only use if you need compatibility with older versions of llama2.c
- **Version 1 (v1)**: Use for highest accuracy, when memory usage is not a concern
- **Version 2 (v2)**: Use for most production scenarios - good balance of size and accuracy
- **HuggingFace Format**: Use when integrating with the broader ML ecosystem

Sources: [export.py:12-15]()

## Internal Implementation Details

The export mechanism utilizes several key functions to serialize tensor data:

- `serialize_fp32()`: Writes float32 tensor data to a file
- `serialize_int8()`: Writes int8 tensor data to a file
- `quantize_q80()`: Performs quantization of weights into int8 format

For the Version 2 format, the quantization algorithm:
1. Divides weights into groups of specified size
2. Finds maximum absolute value in each group
3. Computes scaling factor (max/127)
4. Scales and rounds values to int8 range [-127,127]
5. Stores both int8 values and scaling factors

Sources: [export.py:32-70]()

---

# Page: Converting Models

# Converting Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [export.py](export.py)

</details>



This document explains how to convert models between different formats in the llama2.c ecosystem. It covers converting models from various sources (Meta's Llama 2 models, Hugging Face models, and custom trained models) into formats that can be efficiently used with the llama2.c inference engines. For information about the specific formats supported, see [Export Formats](#4.1).

## Overview of Model Conversion

The model conversion system in llama2.c serves as a bridge between training and inference phases. It allows models trained in PyTorch or obtained from external sources to be exported into optimized binary formats that the C inference engines can efficiently load and use.

**Model Conversion Flow Diagram**
```mermaid
flowchart LR
    subgraph "Model Sources"
        direction TB
        llama2c["llama2.c Trained Models (.pt)"]
        meta["Meta's Llama 2 Models"]
        huggingface["Hugging Face Models"]
    end
    
    subgraph "Conversion System"
        export["export.py"]
    end
    
    subgraph "Export Formats"
        direction TB
        v0["Legacy Format (v0)"]
        v1["Full Precision (v1)"]
        v2["Quantized (v2)"]
        hf["HuggingFace Format"]
    end
    
    llama2c --> export
    meta --> export
    huggingface --> export
    
    export --> v0
    export --> v1
    export --> v2
    export --> hf
```

Sources: [export.py:1-17]()

## Supported Model Sources

The conversion system can import models from three main sources:

### llama2.c Trained Models

These are PyTorch models trained using the training pipeline in this repository. They are saved as `.pt` files with a specific structure expected by the `load_checkpoint` function.

### Meta's Llama 2 Models

Original Llama 2 models released by Meta can be converted. These typically come in a directory structure with parameters defined in a `params.json` file and model weights in `consolidated.*.pth` files.

### Hugging Face Models

Models hosted on Hugging Face that use the Llama 2 architecture can be converted. The system uses the Hugging Face transformers library to load these models.

**Model Loading Classes**
```mermaid
classDiagram
    class ModelImport {
        +load_checkpoint(checkpoint)
        +load_meta_model(model_path)
        +load_hf_model(model_path)
    }
    
    class Transformer {
        +ModelArgs params
        +layers[]
        +tok_embeddings
        +norm
        +output
    }
    
    class ModelExport {
        +model_export(model, filepath, version, dtype)
        +legacy_export(model, filepath)
        +version1_export(model, filepath)
        +version2_export(model, filepath, group_size)
        +hf_export(model, filepath, group_size, dtype)
    }
    
    ModelImport --> Transformer: creates
    Transformer --> ModelExport: feeds
```

Sources: [export.py:354-486]()

## Converting Models from Different Sources

### Converting Meta's Llama 2 Models

To convert a model released by Meta, use the `--meta-llama` flag:

```
python export.py llama2_7b.bin --meta-llama path/to/llama/model/7B
```

This creates a full precision (v0) model by default. For a quantized model (v2):

```
python export.py llama2_7b_q80.bin --version 2 --meta-llama path/to/llama/model/7B
```

The `load_meta_model` function handles the conversion of Meta's format to the internal Transformer representation:

1. Loads the `params.json` file for model configuration
2. Loads consolidated model weights from multiple `.pth` files if present
3. Concatenates weights across model parallel splits if needed
4. Creates a new `Transformer` instance with appropriate parameters
5. Maps Meta's weight names to the internal architecture

Sources: [export.py:371-435](), [README.md:67-86]()

### Converting Hugging Face Models

To convert a model from Hugging Face:

```
python export.py llama2_7b.bin --hf huggingface/llama-7b
```

The `load_hf_model` function handles the conversion:

1. Loads the model with `AutoModelForCausalLM.from_pretrained`
2. Maps Hugging Face configuration to the internal `ModelArgs`
3. Creates a new `Transformer` instance
4. Transfers and adjusts weights (including permuting attention weights)

Sources: [export.py:437-486]()

### Converting Custom Trained Models

To convert a model trained with llama2.c:

```
python export.py mymodel.bin --checkpoint out/model.pt
```

The `load_checkpoint` function handles reading the native checkpoint format:

1. Loads the checkpoint dictionary including model args and state_dict
2. Creates a Transformer with the saved configuration
3. Loads the state dictionary into the model

Sources: [export.py:356-369]()

## Export Format Details

The system supports multiple export formats:

| Format | Version | Description | File Size | Use Case | Run With |
|--------|---------|-------------|-----------|----------|----------|
| Legacy | 0 | Original format without header | 4 bytes/param | Backward compatibility | run.c |
| Full Precision | 1 | Float32 with 256-byte header | 4 bytes/param | Maximum accuracy | run.c |
| Quantized | 2 | Int8 (Q8_0) with scales | ~1 byte/param | Smaller size, faster inference | runq.c |
| HuggingFace | -1 | HF format for transformers | Varies | Use outside llama2.c | HF libraries |

Sources: [export.py:492-510](), [README.md:119-141]()

**Conversion to Binary Format**
```mermaid
flowchart TD
    subgraph "Export Process"
        direction TB
        model["Transformer Model"]
        header["Write Header (256 bytes)"]
        params["Write Parameters"]
        bin["Binary File (.bin)"]
    end
    
    model --> header
    header --> params
    params --> bin
    
    subgraph "Header Contents (v1/v2)"
        direction TB
        magic["Magic Number ('ak42')"]
        version["Version Number"]
        dims["Model Dimensions"]
        flags["Flags (shared weights, etc.)"]
        padding["Padding (to 256 bytes)"]
    end
    
    header --> magic
    magic --> version
    version --> dims
    dims --> flags
    flags --> padding
```

Sources: [export.py:132-158](), [export.py:214-231]()

## Quantization Process

The quantized export format (v2) uses symmetric quantization to convert float32 weights to int8 range [-127, 127]. This is done in groups of fixed size (default 64) to minimize the impact of outliers.

**Quantization Process**
```mermaid
flowchart LR
    subgraph "Quantization Process"
        direction TB
        fp32["Float32 Weight Matrix"]
        group["Split into Groups (size=64)"]
        scale["Calculate Scale Factor (max/127)"]
        quant["Quantize to Int8 (w/scale)"]
        store["Store Int8 Values + Scales"]
    end
    
    fp32 --> group
    group --> scale
    scale --> quant
    quant --> store
```

The quantization algorithm in `quantize_q80` function:
1. Reshapes the weight tensor into groups of size `group_size`
2. Computes the maximum absolute value within each group
3. Derives a scaling factor as `max/127.0`
4. Scales and rounds values to int8 range [-127, 127]
5. Stores both quantized values and scale factors

Only weights that participate in matrix multiplications are quantized. Parameters in normalization layers remain in float32 precision as they are more sensitive to quantization.

Sources: [export.py:46-70](), [export.py:182-260]()

## Command Line Usage

The `export.py` script provides a command-line interface for model conversion:

```
python export.py filepath [options]
```

Options:
- `filepath`: The output file path
- `--version`: Export format version (default: 0)
  - 0: Legacy format
  - 1: Full precision format
  - 2: Quantized format
  - -1: HuggingFace format
- `--dtype`: Model dtype (fp16, fp32, default: fp32)
- Model source (pick one):
  - `--checkpoint`: Path to a llama2.c checkpoint (.pt file)
  - `--meta-llama`: Path to a Meta Llama 2 model directory
  - `--hf`: Path to a Hugging Face model

Sources: [export.py:540-567]()

## Best Practices

1. **When to use each format**:
   - Use v1 (full precision) for maximum accuracy
   - Use v2 (quantized) for smaller file sizes and faster inference
   - Avoid v0 (legacy) for new projects

2. **Memory considerations**:
   - Full precision (v1) models are ~4x larger than quantized (v2) models
   - A 7B parameter model in full precision requires ~28GB of storage
   - The same model quantized requires ~7GB of storage

3. **Runtime compatibility**:
   - Models exported in v1 format should be run with `run.c`
   - Models exported in v2 format should be run with `runq.c`
   - Always use the appropriate tokenizer for the model

4. **Quantization quality**:
   - Monitor the maximum quantization error reported during export
   - Typical good values should be around 0.001 or less
   - Consider adjusting the group size if needed

Sources: [export.py:492-510](), [README.md:119-141]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [build_msvc.bat](build_msvc.bat)

</details>



This document describes the build system for llama2.c, which handles the compilation of the C-based inference engines with various optimization options and platform support. The build system enables users to compile the code for different use cases, from debugging to high-performance inference across multiple operating systems.

For information about using the compiled inference engines, see [Using the Inference Engines](#2.4).

## Overview

The llama2.c build system is designed to be simple yet flexible, primarily utilizing a Makefile for Unix-based systems and a dedicated batch script for Windows with MSVC. The system provides various compilation targets optimized for different scenarios, including debug builds, highly optimized builds, and builds with multi-threading support.

```mermaid
flowchart TD
    subgraph "Build System Core"
        makefile["Makefile"]
        msvc["build_msvc.bat"]
    end

    subgraph "Source Files"
        run_c["run.c"]
        runq_c["runq.c"]
        win_c["win.c"]
    end

    subgraph "Build Targets"
        run["run (Basic)"]
        rundebug["rundebug (Debug)"]
        runfast["runfast (Optimized)"]
        runomp["runomp (OpenMP)"]
        win64["win64 (MinGW)"]
        msvc_build["MSVC Build"]
        rungnu["rungnu (GNU-compatible)"]
    end

    makefile --> run & rundebug & runfast & runomp & win64 & rungnu
    msvc --> msvc_build
    
    run_c --> run & rundebug & runfast & runomp & win64 & rungnu & msvc_build
    runq_c --> run & rundebug & runfast & runomp & win64 & rungnu & msvc_build
    win_c --> win64 & msvc_build
```

Sources: [Makefile:1-77](), [build_msvc.bat:1-2]()

## Compilation Targets

The build system provides several compilation targets to accommodate different use cases:

| Target | Description | Optimization Level | Features | Use Case |
|--------|-------------|-------------------|----------|----------|
| `run` | Basic build | -O3 | Standard math lib | General use |
| `rundebug` | Debug build | None (-g) | Debug symbols | Debugging, memory analysis |
| `runfast` | Fast build | -Ofast | Fast math | Performance critical applications |
| `runomp` | OpenMP build | -Ofast | Multi-threading | Multi-core systems |
| `win64` | Windows cross-compile | -Ofast | MinGW support | Windows deployment |
| `rungnu` | GNU standard build | -Ofast | GNU C11 compatibility | Older systems compatibility |
| `runompgnu` | GNU with OpenMP | -Ofast | GNU C11 + Multi-threading | Older multi-core systems |

```mermaid
flowchart LR
    subgraph "User Requirements"
        debugging["Debugging Needs"]
        performance["Performance Needs"]
        platform["Platform Constraints"]
        threads["Threading Requirements"]
    end

    subgraph "Build Target Selection"
        target["Select Appropriate Target"]
    end

    subgraph "Compilation"
        compile["Compile run.c/runq.c"]
    end

    subgraph "Output"
        run_exe["run executable"]
        runq_exe["runq executable"]
    end

    debugging --> target
    performance --> target
    platform --> target
    threads --> target
    target --> compile
    compile --> run_exe
    compile --> runq_exe
```

Sources: [Makefile:5-53]()

## Optimization Levels

The build system provides multiple optimization levels to balance between compilation speed, debugging capabilities, and runtime performance:

| Flag | Description | Compatibility | Performance Impact |
|------|-------------|---------------|-------------------|
| -O3 | Full optimization | Standard-compliant | High |
| -g | Debug symbols | Standard-compliant | Low, enables debugging |
| -Ofast | Aggressive optimization | May violate standards | Very high |
| -march=native | CPU-specific optimization | Hardware-specific | Further increased |

The default build uses `-O3` optimization, which provides a good balance between performance and standard compliance. The `-Ofast` flag enables more aggressive optimizations, including fast math operations that may not strictly conform to IEEE standards but can significantly improve performance for LLM inference.

Sources: [Makefile:17-29]()

## Platform Support

### Unix-based Systems (Linux/macOS)

The primary build system is the Makefile, which works on most Unix-based systems. It automatically compiles both the full-precision (`run.c`) and quantized (`runq.c`) inference engines:

```mermaid
flowchart TB
    subgraph "Unix Build Process"
        makefile["Makefile"]
        gcc["GCC/Clang Compiler"]
        run_c["run.c"]
        runq_c["runq.c"]
        math["Math Library (-lm)"]
        
        run_exe["run executable"]
        runq_exe["runq executable"]
    end
    
    makefile -->|"selects compiler"| gcc
    run_c -->|"source"| gcc
    runq_c -->|"source"| gcc
    math -->|"links"| gcc
    gcc -->|"compiles"| run_exe
    gcc -->|"compiles"| runq_exe
```

The Makefile is designed to work with both GCC and Clang compilers, defaulting to GCC but allowing override through the `CC` variable.

Sources: [Makefile:1-9]()

### Windows Support

Windows is supported through two different methods:

1. **MinGW cross-compilation**: The `win64` target uses MinGW to compile Windows executables from a Unix environment.
2. **Native MSVC compilation**: The `build_msvc.bat` script enables building directly on Windows using Microsoft Visual C++.

Both methods include the Windows compatibility layer (`win.c`) which provides POSIX-like functions for the Windows environment.

```mermaid
flowchart TD
    subgraph "Windows Build Options"
        direction LR
        
        subgraph "Cross-compilation (Unix)"
            mingw["MinGW Compiler"]
            win64_target["win64 target"]
        end
        
        subgraph "Native Windows"
            msvc["Microsoft Visual C++"]
            bat["build_msvc.bat"]
        end
    end
    
    subgraph "Source Files"
        run_c["run.c"]
        runq_c["runq.c"]
        win_c["win.c"]
    end
    
    subgraph "Output"
        run_exe["run.exe"]
        runq_exe["runq.exe"]
    end
    
    win64_target --> mingw
    bat --> msvc
    
    run_c & win_c --> mingw
    run_c & win_c --> msvc
    runq_c & win_c --> mingw
    runq_c & win_c --> msvc
    
    mingw --> run_exe & runq_exe
    msvc --> run_exe & runq_exe
```

Sources: [Makefile:39-42](), [build_msvc.bat:1-2]()

## Multi-threading Support

The build system provides targets with OpenMP support for multi-threaded inference, which can significantly improve performance on multi-core systems:

| Target | OpenMP Support | Usage |
|--------|---------------|-------|
| `runomp` | Yes | Set `OMP_NUM_THREADS=N` before running |
| `runompgnu` | Yes (with GNU compatibility) | Set `OMP_NUM_THREADS=N` before running |
| MSVC build | Yes | Set `OMP_NUM_THREADS=N` before running |

OpenMP-enabled builds leverage multiple CPU cores to parallelize parts of the inference computation, particularly matrix operations.

Sources: [Makefile:31-37](), [Makefile:50-53](), [build_msvc.bat:1-2]()

## Testing Framework

The build system includes several targets for testing:

| Target | Description |
|--------|-------------|
| `test` | Runs all Python-based tests using pytest |
| `testc` | Runs only tests for the C implementation |
| `testcc` | Compiles and runs C-only tests without Python dependencies |

The testing framework ensures the correctness of the implementation across different compilation options and platforms.

```mermaid
flowchart LR
    subgraph "Testing Framework"
        test["test target (full test suite)"]
        testc["testc target (C-specific tests)"]
        testcc["testcc target (pure C tests)"]
    end
    
    subgraph "Test Tools"
        pytest["pytest"]
        test_c["test.c"]
    end
    
    test --> pytest
    testc --> pytest
    testcc --> test_c
    
    subgraph "Build Artifacts"
        run["run executable"]
        runq["runq executable"]
        testc_exe["testc executable"]
    end
    
    pytest -->|"tests"| run
    pytest -->|"tests"| runq
    test_c -->|"compiles to"| testc_exe
    testc_exe -->|"validates"| run
    testc_exe -->|"validates"| runq
```

Sources: [Makefile:55-71]()

## Usage Examples

### Basic Compilation

To compile the basic version of both inference engines:

```bash
make run
```

This will produce two executables: `run` (full-precision) and `runq` (quantized).

### Debug Build

For debugging or analysis with tools like Valgrind:

```bash
make rundebug
valgrind --leak-check=full ./run out/model.bin -n 3
```

### Multi-threaded Build

To compile with OpenMP support for multi-threading:

```bash
make runomp
OMP_NUM_THREADS=4 ./run out/model.bin
```

### Windows Build

Using MinGW for cross-compilation:

```bash
make win64
```

Using MSVC on Windows:

```cmd
build_msvc.bat
```

Sources: [Makefile:5-53](), [build_msvc.bat:1-2]()

## Relationship to Other System Components

The build system connects the model export process with the inference engine runtime:

```mermaid
flowchart LR
    subgraph "Model Export"
        export["export.py"]
        model_bin["model.bin (fp32)"]
        model_q_bin["model_q.bin (int8)"]
    end
    
    subgraph "Build System"
        makefile["Makefile"]
        msvc["build_msvc.bat"]
        run_c["run.c"]
        runq_c["runq.c"]
    end
    
    subgraph "Runtime"
        run_exe["run executable"]
        runq_exe["runq executable"]
        inference["Inference"]
    end
    
    export -->|"generates"| model_bin
    export -->|"generates"| model_q_bin
    
    makefile -->|"compiles"| run_c
    makefile -->|"compiles"| runq_c
    msvc -->|"compiles"| run_c
    msvc -->|"compiles"| runq_c
    
    run_c -->|"becomes"| run_exe
    runq_c -->|"becomes"| runq_exe
    
    model_bin -->|"loaded by"| run_exe
    model_q_bin -->|"loaded by"| runq_exe
    
    run_exe -->|"performs"| inference
    runq_exe -->|"performs"| inference
```

Sources: [Makefile:1-77](), [build_msvc.bat:1-2]()

## Conclusion

The llama2.c build system balances simplicity with flexibility, providing a range of compilation options to support different use cases and platforms. It enables users to optimize for debugging, performance, or compatibility depending on their specific requirements.

---

# Page: Makefile Targets

# Makefile Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)

</details>



## Purpose and Scope

This document provides detailed information about the build system and compilation options available in the llama2.c repository through its Makefile. The Makefile contains various targets that control how the C inference engines (`run.c` and `runq.c`) are compiled for different optimization levels, platforms, and debugging purposes. For information about the CI/CD pipeline, see [CI/CD Pipeline](#5.2).

## Overview of the Build System

The llama2.c project uses a standard Makefile as its build system, offering multiple compilation targets optimized for different use cases. The build system is designed to be flexible, allowing users to compile the code with various optimization levels and for different platforms.

```mermaid
flowchart TD
    subgraph "Source Files"
        run_c["run.c (fp32 inference)"]
        runq_c["runq.c (int8 inference)"]
        win_c["win.c (Windows compatibility)"]
        test_c["test.c (Testing)"]
    end

    subgraph "Makefile Targets"
        basic["Basic Targets:
        - run
        - rundebug"]
        perf["Performance Targets:
        - runfast
        - runomp"]
        platform["Platform Targets:
        - win64
        - rungnu
        - runompgnu"]
        test["Testing Targets:
        - test
        - testc
        - testcc"]
        util["Utility Targets:
        - clean"]
    end

    subgraph "Build Artifacts"
        run_exe["run executable"]
        runq_exe["runq executable"]
        test_exe["testc executable"]
        win_exe["Windows executables"]
    end

    run_c --> basic & perf & platform
    runq_c --> basic & perf & platform
    win_c --> platform
    test_c --> test
    
    basic --> run_exe & runq_exe
    perf --> run_exe & runq_exe
    platform --> run_exe & runq_exe & win_exe
    test --> test_exe
```

Sources: [Makefile:1-76]()

## Basic Build Targets

### Standard Build (`run`)

The `run` target is the most basic way of building that is likely to work on most systems. It compiles both the full-precision (`run.c`) and quantized (`runq.c`) inference engines with `-O3` optimization.

```bash
make run
```

This target produces two executables:
- `run` - Full-precision (fp32) inference engine
- `runq` - Quantized (int8) inference engine

Sources: [Makefile:5-9]()

### Debug Build (`rundebug`)

The `rundebug` target creates a debug build with debugging symbols included. This is useful for analyzing with tools like Valgrind to detect memory leaks and other issues.

```bash
make rundebug
```

Example usage with Valgrind:
```bash
valgrind --leak-check=full ./run out/model.bin -n 3
```

Sources: [Makefile:11-15]()

## Performance-Oriented Targets

### Aggressive Optimization Build (`runfast`)

The `runfast` target enables aggressive compiler optimizations using the `-Ofast` flag, which includes all `-O3` optimizations and additional ones that may not strictly adhere to standards but can provide performance benefits.

```bash
make runfast
```

The `-Ofast` flag enables:
- All `-O3` optimizations
- `-ffast-math` (relaxed IEEE compliance for faster math operations)
- Various other optimizations that may not be valid for all standard-compliant programs

Sources: [Makefile:17-29]()

### Multi-threaded Build (`runomp`)

The `runomp` target compiles with OpenMP support, allowing multi-threaded execution for improved performance on multi-core systems.

```bash
make runomp
```

When running the executable compiled with this target, you need to set the number of threads with the `OMP_NUM_THREADS` environment variable:

```bash
OMP_NUM_THREADS=4 ./run out/model.bin
```

Sources: [Makefile:31-37]()

## Platform-Specific Targets

### Windows 64-bit Build (`win64`)

The `win64` target creates Windows executables using MinGW cross-compiler:

```bash
make win64
```

This target compiles both `run.c` and `runq.c` with the Windows compatibility layer (`win.c`).

Sources: [Makefile:39-42]()

### GNU Standard Build (`rungnu`)

The `rungnu` target compiles with the GNU C11 standard for compatibility with specific Linux distributions like Amazon Linux and CoreOS:

```bash
make rungnu
```

Sources: [Makefile:44-48]()

### GNU Standard with OpenMP (`runompgnu`)

The `runompgnu` target combines GNU C11 standard compatibility with OpenMP support:

```bash
make runompgnu
```

Sources: [Makefile:50-53]()

## Testing Targets

### Run All Tests (`test`)

The `test` target runs all tests using pytest:

```bash
make test
```

Sources: [Makefile:55-58]()

### Run C Implementation Tests (`testc`)

The `testc` target runs only tests for the C implementation, which is faster if only C code has changed:

```bash
make testc
```

Sources: [Makefile:60-63]()

### Run C Tests Without Python (`testcc`)

The `testcc` target runs C tests without requiring Python/pytest:

```bash
make testcc
```

To increase verbosity level:

```bash
make testcc VERBOSITY=1
```

Sources: [Makefile:65-71]()

## Utility Targets

### Clean Build Artifacts (`clean`)

The `clean` target removes build artifacts:

```bash
make clean
```

This removes the generated `run` and `runq` executables.

Sources: [Makefile:73-76]()

## Compiler Selection

The Makefile allows you to override the default compiler (gcc) by specifying the `CC` variable:

```bash
make run CC=clang
```

Sources: [Makefile:1-3]()

## Build Target Comparison

The following table summarizes the different build targets, their compiler flags, and use cases:

| Target | Compiler Flags | Purpose | Output Files |
|--------|---------------|---------|-------------|
| `run` | `-O3` | Standard optimized build | `run`, `runq` |
| `rundebug` | `-g` | Debug build with symbols | `run`, `runq` |
| `runfast` | `-Ofast` | Aggressive optimization | `run`, `runq` |
| `runomp` | `-Ofast -fopenmp -march=native` | Multi-threaded build | `run`, `runq` |
| `win64` | `-Ofast -D_WIN32` | Windows 64-bit build | `run.exe`, `runq.exe` |
| `rungnu` | `-Ofast -std=gnu11` | GNU11 standard compatibility | `run`, `runq` |
| `runompgnu` | `-Ofast -fopenmp -std=gnu11` | GNU11 with OpenMP | `run`, `runq` |
| `test` | N/A | Run all tests | N/A |
| `testc` | N/A | Run C implementation tests | N/A |
| `testcc` | `-O3` | Run C tests without Python | `testc` |
| `clean` | N/A | Remove build artifacts | N/A |

Sources: [Makefile:1-76]()

## Build System Integration

```mermaid
flowchart LR
    subgraph "Code"
        run["run.c (Full-precision)"]
        runq["runq.c (Quantized)"]
        win["win.c (Windows Support)"]
        test["test.c (Testing)"]
    end

    subgraph "Makefile"
        std["Standard Builds
        - run
        - rundebug"]
        
        perf["Performance Builds
        - runfast
        - runomp"]
        
        platform["Platform Builds
        - win64
        - rungnu
        - runompgnu"]
        
        testing["Testing
        - test
        - testc
        - testcc"]
    end

    subgraph "Executables"
        exe_run["run (fp32)"]
        exe_runq["runq (int8)"]
        exe_win["Windows Executables"]
    end

    run --> std & perf & platform
    runq --> std & perf & platform
    win --> platform
    test --> testing
    
    std --> exe_run & exe_runq
    perf --> exe_run & exe_runq
    platform --> exe_run & exe_runq & exe_win
```

Sources: [Makefile:1-76]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)

</details>



This document describes the continuous integration and continuous deployment (CI/CD) pipeline implemented in the llama2.c repository. It covers the automated build and test processes that run across multiple platforms to ensure code quality and functionality as changes are made to the codebase. For information about the build system itself and available Makefile targets, see [Makefile Targets](#5.1).

## Pipeline Overview

The llama2.c project uses GitHub Actions to implement its CI/CD pipeline. The pipeline automatically builds and tests the codebase on multiple platforms whenever changes are pushed to the repository or pull requests are opened.

```mermaid
flowchart TD
    subgraph "Trigger Events"
        push["Push to master branch
        (.c, .h, .py files, Makefile)"]
        pr["Pull Request
        (.c, .h, .py files, Makefile)"]
        manual["Manual Trigger
        (workflow_dispatch)"]
    end
    
    subgraph "CI Jobs"
        ubuntu["ubuntu-focal-make"]
        macos["macOS-latest-make"]
        windows_msvc["windows-latest-make
        (MSVC - multiple architectures)"]
        windows_mingw["windows-latest-mingw
        (MinGW64)"]
    end
    
    subgraph "Build Steps"
        checkout["Checkout code"]
        deps["Install dependencies"]
        python["Set up Python"]
        pip["Install Python packages"]
        build["Build executables"]
        test["Run tests"]
    end
    
    push --> ubuntu & macos & windows_msvc & windows_mingw
    pr --> ubuntu & macos & windows_msvc & windows_mingw
    manual --> ubuntu & macos & windows_msvc & windows_mingw
    
    ubuntu & macos & windows_msvc & windows_mingw --> checkout
    checkout --> deps --> python --> pip --> build --> test
```

Sources: [.github/workflows/build.yml:1-193]()

## Workflow Configuration

The CI workflow is defined in the `.github/workflows/build.yml` file and is set to trigger under the following conditions:

- **Push events**: When code is pushed to the master branch and affects workflow files, Makefile, or C/H/Python source files
- **Pull request events**: When pull requests that modify Makefile or C/H/Python files are opened, synchronized, or reopened
- **Manual triggers**: The workflow can be manually triggered using GitHub's workflow_dispatch mechanism

```mermaid
graph TD
    subgraph "GitHub Actions Configuration"
        config["build.yml CI Configuration"]
        
        triggers["Trigger Events"]
        jobs["Pipeline Jobs"]
        env["Environment Variables"]
        
        config --> triggers
        config --> jobs
        config --> env
        
        triggers --> push["push:
        - master branch
        - specific file paths"]
        
        triggers --> pr["pull_request:
        - opened, synchronized, reopened
        - specific file paths"]
        
        triggers --> manual["workflow_dispatch:
        - manual triggering"]
        
        env --> branch["BRANCH_NAME:
        github.head_ref || github.ref_name"]
    end
```

Sources: [.github/workflows/build.yml:1-15]()

## Platform Coverage

The CI pipeline ensures cross-platform compatibility by building and testing on multiple operating systems and with different compiler toolchains:

| Job Name | Platform | Compiler | Architectures | Description |
|----------|----------|----------|---------------|-------------|
| ubuntu-focal-make | Ubuntu Latest | GCC | x86_64 | Standard Linux build using GCC |
| macOS-latest-make | macOS Latest | Clang & GCC | x86_64 | macOS builds using both Clang and GCC |
| windows-latest-make | Windows Latest | MSVC | amd64, amd64_x86, amd64_arm64 | Windows builds using Microsoft Visual C++ |
| windows-latest-mingw | Windows Latest | MinGW-w64 | x86_64 | Windows build using MinGW GCC |

Sources: [.github/workflows/build.yml:19-193]()

## Build and Test Process

Each CI job follows a similar pattern with platform-specific variations:

```mermaid
stateDiagram-v2
    [*] --> "Checkout Code"
    "Checkout Code" --> "Setup Environment"
    "Setup Environment" --> "Install Dependencies"
    "Install Dependencies" --> "Setup Python"
    
    "Setup Python" --> "Install Python Packages"
    "Install Python Packages" --> "Build Standard"
    
    "Build Standard" --> "Build Optimized"
    note right of "Build Optimized": "runfast target on Linux/macOS"
    
    "Build Optimized" --> "Run Tests"
    note right of "Run Tests": "pytest for all platforms except ARM64"
    
    "Run Tests" --> [*]
```

Sources: [.github/workflows/build.yml:22-193]()

## Platform-Specific Processes

### Ubuntu Build Process

The Ubuntu build job performs the following steps:

1. Checkout the source code
2. Install build-essential package
3. Set up Python 3.10
4. Install Python dependencies from requirements.txt
5. Build standard targets using `make`
6. Build optimized target using `make runfast`
7. Run tests using pytest

Sources: [.github/workflows/build.yml:19-56]()

### macOS Build Process

The macOS build job follows these steps:

1. Checkout the source code
2. Update brew (continue on error if this fails)
3. Set up Python 3.10
4. Install Python dependencies
5. Build using Clang compiler (`make run CC=clang`)
6. Build standard targets using `make`
7. Build optimized target using `make runfast`
8. Run tests using pytest

Sources: [.github/workflows/build.yml:57-97]()

### Windows MSVC Build Process

The Windows MSVC build process runs a matrix of builds across multiple architectures:

```mermaid
flowchart TD
    subgraph "Windows MSVC Build Matrix"
        arch1["amd64 (x64)"]
        arch2["amd64_x86 (32-bit)"]
        arch3["amd64_arm64 (ARM64)"]
    end
    
    subgraph "Common Steps"
        checkout["1. Checkout code"]
        msbuild["2. Setup MSBuild"]
        msvc["3. Setup MSVC for architecture"]
        python["4. Setup Python 3.10
        (except ARM64)"]
        pip["5. Install Python packages
        (except ARM64)"]
        build["6. Run build_msvc.bat"]
        test["7. Run pytest
        (except ARM64)"]
    end
    
    arch1 & arch2 & arch3 --> checkout
    checkout --> msbuild --> msvc --> python --> pip --> build --> test
    
    note["Note: ARM64 is cross-compiled
    and cannot run tests on the host"]
```

Sources: [.github/workflows/build.yml:102-148]()

### Windows MinGW Build Process

The Windows MinGW build follows these steps:

1. Checkout the source code
2. Set up MSYS2 with MinGW64
3. Build using `make win64`
4. Set up Python 3.10
5. Install Python dependencies
6. Run tests using pytest

Sources: [.github/workflows/build.yml:150-193]()

## Integration with Repository Structure

The CI/CD pipeline is designed to test the core components of the llama2.c codebase, focusing on the inference engines and their build system:

```mermaid
graph TD
    subgraph "Repository Components Tested by CI/CD"
        build["Build System
        (Makefile, build_msvc.bat)"]
        
        run["Inference Engines
        (run.c, runq.c)"]
        
        win["Windows Compatibility
        (win.c)"]
        
        python["Python Components
        (*.py files)"]
    end
    
    subgraph "CI/CD Pipeline"
        ubuntu["Ubuntu CI"]
        macos["macOS CI"]
        windows_msvc["Windows MSVC CI"]
        windows_mingw["Windows MinGW CI"]
    end
    
    build --> ubuntu & macos & windows_msvc & windows_mingw
    run --> ubuntu & macos & windows_msvc & windows_mingw
    win --> windows_msvc & windows_mingw
    python --> ubuntu & macos & windows_msvc & windows_mingw
```

Sources: [.github/workflows/build.yml:7-10]()

## Testing Strategy

The CI pipeline uses pytest to run automated tests on all supported platforms (except Windows ARM64, which is cross-compiled). The tests verify:

1. Successful compilation of the codebase
2. Correct functionality of the compiled binaries
3. Python component functionality

Tests are executed after the build process completes successfully, ensuring that any build or functionality issues are caught early in the development process.

Sources: [.github/workflows/build.yml:53-55](), [.github/workflows/build.yml:96-97](), [.github/workflows/build.yml:146-148](), [.github/workflows/build.yml:191-193]()

## CI Triggers and Path Filters

The CI pipeline uses path filters to determine when it should run, focusing on changes to relevant files:

| Trigger | Path Filters | Purpose |
|---------|--------------|---------|
| Push to master | `.github/workflows/**`<br>`**/Makefile`<br>`**/*.c`<br>`**/*.h`<br>`**/*.py` | Run CI when workflow files, build files or source code changes |
| Pull Request | `**/Makefile`<br>`**/*.c`<br>`**/*.h`<br>`**/*.py` | Run CI when build files or source code changes in PRs |

This selective triggering ensures that CI resources are only used when relevant files are modified, improving efficiency.

Sources: [.github/workflows/build.yml:3-12]()

## Conclusion

The CI/CD pipeline in llama2.c ensures that the codebase remains functional across multiple platforms and build environments. By automatically testing changes when they are pushed or submitted as pull requests, the pipeline helps maintain code quality and prevents regressions. The comprehensive platform coverage (Linux, macOS, and Windows with various compilers) ensures that llama2.c can be reliably built and run in diverse environments.

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/llama_cute.jpg](assets/llama_cute.jpg)
- [run.ipynb](run.ipynb)
- [sample.py](sample.py)
- [tokenizer.model](tokenizer.model)

</details>



This page documents the utility scripts and tools included in the llama2.c repository that facilitate working with trained language models. These utilities complement the core inference engines ([Inference Engines](#2)) and training systems ([Training System](#3)), providing convenient interfaces for model interaction, sampling, and inference experimentation.

## Overview of Utilities

The llama2.c repository includes several utilities that help users to easily interact with trained models:

```mermaid
flowchart TD
    subgraph "Utility Components"
        direction LR
        sample["sample.py\n(PyTorch sampling)"]
        notebook["run.ipynb\n(Interactive notebook)"]
    end

    subgraph "Core Components"
        direction LR
        model["model.py\n(Transformer model)"]
        tokenizer["tokenizer.py\n(Tokenization)"]
        run["run.c\n(C inference engine)"]
        export["export.py\n(Model conversion)"]
    end

    sample --> model
    sample --> tokenizer
    notebook --> run
    model --> sample
    tokenizer --> sample
    export --> notebook
```

Sources: [sample.py:1-79](), [run.ipynb:1-130]()

## PyTorch Sampling Tool (sample.py)

The `sample.py` utility allows users to generate text samples directly from a trained PyTorch model checkpoint. It's useful for quickly validating model outputs without needing to export to the C format first.

### Key Features

- Loads PyTorch checkpoints saved during training
- Automatically determines and loads the appropriate tokenizer
- Configurable sampling parameters (temperature, top-k, etc.)
- Supports various device types (CPU/CUDA) and precision formats
- Can accept prompts directly or from text files

### Workflow

```mermaid
flowchart TD
    checkpoint["Checkpoint (ckpt.pt)"] --> loadModel["Load model\nand configuration"]
    tokenizer["Tokenizer model"] --> loadTokenizer["Initialize tokenizer"]
    prompt["User prompt"] --> encodePrompt["Encode prompt\nto token IDs"]
    
    loadModel --> setupModel["Setup model\n(device, precision)"]
    loadTokenizer --> encodePrompt
    
    setupModel --> generate["Generate text\n(model.generate())"]
    encodePrompt --> generate
    
    generate --> decode["Decode token IDs\nto text"]
    decode --> output["Output generated text"]
```

Sources: [sample.py:36-79]()

### Configuration Parameters

The script provides numerous parameters that can be customized through command-line arguments or a configuration file:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `checkpoint` | 'out/ckpt.pt' | Path to the PyTorch model checkpoint |
| `start` | "" | Starting prompt (or "FILE:filename.txt" to read from file) |
| `num_samples` | 1 | Number of text samples to generate |
| `max_new_tokens` | 100 | Maximum number of new tokens to generate |
| `temperature` | 1.0 | Temperature for sampling (higher = more random) |
| `top_k` | 300 | Only sample from top k most likely tokens |
| `tokenizer` | "" | Override path to tokenizer model |
| `device` | 'cuda' or 'cpu' | Device to run inference on |
| `dtype` | 'float32' | Data type for model (float32, float16, bfloat16) |
| `compile` | False | Whether to use PyTorch 2.0 compile feature |

Sources: [sample.py:13-26]()

### Usage Example

To generate text with sample.py:

1. Train a model or have a checkpoint available
2. Run the script with desired parameters
3. View the generated output

The script automatically uses the `configurator.py` to override settings from command-line arguments or a config file, making it flexible for various usage scenarios.

Sources: [sample.py:26-35]()

## Interactive Jupyter Notebook (run.ipynb)

The `run.ipynb` notebook provides an interactive interface for running the C inference engine with pre-trained models. It's particularly useful for those who want to experiment with the system in an environment like Google Colab without setting up the toolchain locally.

### Workflow

```mermaid
flowchart TD
    clone["Clone repository"] --> build["Build C inference engine\n(make runfast)"]
    build --> selectModel["Select model\n(stories15M/42M/110M)"]
    selectModel --> download["Download model weights"]
    download --> setParams["Set generation parameters\n(tokens, temperature, top_p)"]
    setParams --> generateText["Generate text\nwith ./run command"]
    
    huggingface["HuggingFace access token"] --> metaLlama["Download Meta's Llama 2\nfrom HuggingFace"]
    metaLlama --> convertModel["Convert model\nwith export.py"]
    convertModel --> runLlama["Run inference\non converted model"]
```

Sources: [run.ipynb:17-112]()

### Key Components

1. **Setup Section**: Clones the repository and builds the inference engine
   ```python
   !git clone https://github.com/karpathy/llama2.c.git
   %cd llama2.c
   !make runfast
   ```

2. **Model Selection**: Provides options to download pre-trained TinyStories models
   - stories15M (15 million parameters)
   - stories42M (42 million parameters)
   - stories110M (110 million parameters)

3. **Generation Interface**: Interactive controls for:
   - Maximum tokens to generate
   - Temperature
   - Top-p (nucleus sampling parameter)
   - Custom prompt input

4. **Meta Llama 2 Integration**: Functions to:
   - Download official Meta Llama 2 models from HuggingFace (requires authentication)
   - Convert them to llama2.c format using `export.py`
   - Run inference with the converted models

Sources: [run.ipynb:48-112]()

### Usage Example

The notebook is designed to be run in environments like Google Colab:

1. Open the notebook via the "Open In Colab" button
2. Execute cells sequentially to set up the environment
3. Select a model size based on your needs
4. Configure generation parameters
5. Input a prompt and generate text
6. Optionally, download and run Meta's official Llama 2 models

Sources: [run.ipynb:9-13](), [run.ipynb:78-91]()

## Relationship to Core Components

The utilities build upon and interface with the core components of the llama2.c system:

```mermaid
flowchart TD
    subgraph "Training Ecosystem"
        train["train.py"]
        modelpy["model.py"]
        tokenizer["tokenizer.py"]
    end
    
    subgraph "Export System"
        export["export.py"]
    end
    
    subgraph "Inference Engines"
        run["run.c"]
        runq["runq.c"]
    end
    
    subgraph "Utilities"
        sample["sample.py"]
        notebook["run.ipynb"]
    end
    
    train --> |produces| checkpoint["PyTorch checkpoint\n(ckpt.pt)"]
    modelpy --> train
    modelpy --> sample
    tokenizer --> train
    tokenizer --> sample
    
    checkpoint --> sample
    checkpoint --> export
    
    export --> |produces| binary["Binary model\n(*.bin)"]
    binary --> run
    binary --> runq
    
    notebook --> |executes| run
    
    sample -.-> |alternative to| export
    sample -.-> |alternative to| run
```

Sources: [sample.py:8-9](), [run.ipynb:85-90](), [run.ipynb:107-111]()

## Conclusion

The utilities in the llama2.c repository provide flexible interfaces for working with the trained language models:

- `sample.py` offers a quick way to validate and experiment with model outputs directly from PyTorch checkpoints
- `run.ipynb` provides an interactive environment for running the C inference engine with various models and parameters

These tools make the system more accessible and easier to use, especially for experimentation and prototyping. While the core C implementation focuses on performance and efficiency, these utilities prioritize convenience and flexibility.

For more information about text generation using the core inference engines, see [Text Generation Scripts](#6.1).

---

# Page: Text Generation Scripts

# Text Generation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run.ipynb](run.ipynb)
- [sample.py](sample.py)

</details>



This document covers the text generation utilities in the llama2.c repository that enable users to generate text using trained Llama 2 models. The repository provides two primary approaches for text generation: a Python script (`sample.py`) for PyTorch-based generation and a Jupyter notebook (`run.ipynb`) for interactive generation using the C inference engines.

For information about the inference engines themselves, see [Inference Engines](#2), and for model training details, see [Training System](#3).

## Overview of Text Generation Options

The llama2.c repository provides two complementary methods for generating text from trained models:

```mermaid
flowchart LR
    subgraph "Text Generation Methods"
        direction TB
        sample["sample.py (PyTorch)"]
        notebook["run.ipynb (C Inference)"]
    end
    
    subgraph "Model Sources"
        checkpoint["PyTorch Checkpoint (.pt)"]
        binmodel["Binary Model (.bin)"]
    end
    
    checkpoint --> sample
    binmodel --> notebook
    
    subgraph "Use Cases"
        training["During/After Training"]
        production["Inference & Deployment"]
    end
    
    sample --> training
    notebook --> production
```

Sources: [sample.py:1-80](), [run.ipynb:1-114]()

## PyTorch-based Generation (sample.py)

The `sample.py` script allows text generation directly from PyTorch model checkpoints, making it useful for testing models during or immediately after training without needing to export them to the C inference format.

### Key Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `checkpoint` | 'out/ckpt.pt' | Path to the model checkpoint file |
| `start` | "" | Initial prompt text or file path (with "FILE:" prefix) |
| `num_samples` | 1 | Number of text samples to generate |
| `max_new_tokens` | 100 | Number of tokens to generate in each sample |
| `temperature` | 1.0 | Controls randomness (< 1.0 = less random, > 1.0 = more random) |
| `top_k` | 300 | Limits token selection to top k most likely tokens |
| `tokenizer` | "" | Override the tokenizer model path |
| `device` | auto-detect | Device to run on ('cpu', 'cuda', etc.) |
| `dtype` | "float32" | Data type to use ('float32', 'float16', 'bfloat16') |
| `compile` | False | Whether to use PyTorch 2.0 compilation for speed |

Sources: [sample.py:13-26]()

### Generation Process Flow

```mermaid
flowchart TD
    A["Load Configuration"] --> B["Initialize Model"]
    B --> C["Load Tokenizer"]
    C --> D["Encode Prompt"]
    D --> E["model.generate()"]
    E --> F["Decode Output"]
    F --> G["Print Generated Text"]
    
    subgraph "Configuration"
        config1["Command Line Args"]
        config2["configurator.py"]
    end
    
    config1 --> A
    config2 --> A
```

Sources: [sample.py:28-79]()

### Technical Implementation Details

The script implements the following key steps:

1. **Model Loading**: Loads the PyTorch checkpoint and initializes the Transformer model
   ```python
   checkpoint_dict = torch.load(checkpoint, map_location=device)
   gptconf = ModelArgs(**checkpoint_dict['model_args'])
   model = Transformer(gptconf)
   ```

2. **Tokenizer Setup**: Automatically finds or uses the specified tokenizer
   ```python
   enc = Tokenizer(tokenizer_model=tokenizer_model)
   ```

3. **Prompt Processing**: Handles both direct text input and file-based prompts
   ```python
   if start.startswith('FILE:'):
       with open(start[5:], 'r', encoding='utf-8') as f:
           start = f.read()
   start_ids = enc.encode(start, bos=True, eos=False)
   ```

4. **Text Generation**: Uses the model's `generate` method with specified parameters
   ```python
   y = model.generate(x, max_new_tokens, temperature=temperature, top_k=top_k)
   ```

Sources: [sample.py:37-78]()

## Interactive Notebook (run.ipynb)

The `run.ipynb` Jupyter notebook provides an interactive interface for generating text using the C inference engines. This approach is more user-friendly and offers better performance for deployment scenarios.

### Notebook Workflow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Build C Engine (make runfast)"]
    B --> C["Download Pre-trained Model"]
    C --> D["Configure Generation Parameters"]
    D --> E["Generate Text (./run command)"]
    
    F["HuggingFace Access Token"] --> G["Download Meta's Llama 2"]
    G --> H["Export to Binary Format"]
    H --> I["Run with C Inference Engine"]
```

Sources: [run.ipynb:17-113]()

### Model Options

The notebook supports several pre-trained models:

| Model | Size | Source |
|-------|------|--------|
| stories15M | 15M parameters | HuggingFace (karpathy/tinyllamas) |
| stories42M | 42M parameters | HuggingFace (karpathy/tinyllamas) |
| stories110M | 110M parameters | HuggingFace (karpathy/tinyllamas) |
| Meta's Llama 2 | 7B+ parameters | Meta AI (requires access token) |

Sources: [run.ipynb:49-67]()

### Generation Parameters

The notebook provides interactive controls for the following parameters:

```python
max_token = 256    # Maximum number of tokens to generate
temperature = 0.8  # Temperature for sampling
top_p = 0.9        # Top-p (nucleus) sampling parameter
prompt = "One day, Lily met a Shoggoth"  # Starting prompt
```

These parameters are passed to the C inference engine through a command like:

```shell
./run {model_file} -t {temperature} -p {top_p} -n {max_token} -i "{prompt}"
```

Sources: [run.ipynb:78-91]()

## Comparison of Generation Approaches

The two text generation approaches serve different use cases and have distinct characteristics:

| Feature | sample.py | run.ipynb with C Engine |
|---------|-----------|-------------------------|
| Framework | PyTorch | C |
| Model Format | PyTorch checkpoint (.pt) | Binary format (.bin) |
| Performance | Slower | Faster |
| Memory Usage | Higher | Lower |
| Flexibility | More parameters | Simpler interface |
| Use Case | Development/debugging | Production/deployment |
| Hardware | GPU support | CPU optimized |

## Technical Deep Dive: Token Generation Process

Both approaches follow a similar conceptual process for generating text, but with different implementations:

```mermaid
flowchart LR
    subgraph "Common Generation Process"
        P["Prompt"] --> T["Tokenize"]
        T --> M["Model Inference"]
        M --> S["Sample Next Token"]
        S --> A["Add to Sequence"]
        A -->|"Repeat until\nmax tokens or EOS"| M
        A --> D["Detokenize"]
        D --> O["Output Text"]
    end
```

### PyTorch Implementation (sample.py)

The PyTorch implementation handles the entire process through the `model.generate()` method, which internally:
1. Takes the prompt tokens as input
2. Runs forward passes through the Transformer model
3. Samples the next token based on the probability distribution and parameters
4. Adds the token to the sequence and repeats until complete
5. Returns the entire token sequence, which is then decoded

### C Implementation (via run.ipynb)

The C implementation follows the same logical steps but is optimized for:
1. Minimal memory usage
2. Fast inference on CPU
3. No dependency on PyTorch or other large frameworks
4. Simplified sampling logic

Sources: [sample.py:73-79](), [run.ipynb:87-91]()

## Usage Examples

### Using sample.py

To generate text from a checkpoint with custom parameters:

```shell
python sample.py --checkpoint=out/ckpt.pt --temperature=0.8 --top_k=50 --max_new_tokens=200 --start="Once upon a time"
```

### Using run.ipynb

The notebook provides interactive cells for:
1. Building the C inference engine
2. Downloading models
3. Setting generation parameters
4. Running text generation with the selected model

For advanced users, it also includes cells for working with Meta's official Llama 2 models (requires HuggingFace access token).

Sources: [run.ipynb:48-111]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test.c](test.c)
- [test_all.py](test_all.py)

</details>



This document describes the testing framework used in the llama2.c repository. The testing system ensures correctness and compatibility between the C and Python implementations of the Llama 2 model. It focuses on verifying tokenization, model inference, and output consistency across different implementations.

For information about text generation utilities, see [Text Generation Scripts](#6.1).

## Testing Architecture Overview

The testing framework consists of two main components:
1. Python tests using pytest that validate both the Python implementation and the C implementation via subprocess calls
2. C tests that directly verify the tokenizer functionality in the C code

These tests ensure that model inference gives consistent results and that tokenization works as expected across implementations.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        pyTest["test_all.py (pytest)"]
        cTest["test.c"]
    end

    subgraph "Test Targets"
        pyImpl["Python Model Implementation"]
        cImpl["C Model Implementation (run.c)"]
        tokenizer["Tokenizer"]
    end

    pyTest -->|"tests Python implementation"| pyImpl
    pyTest -->|"tests via subprocess"| cImpl
    cTest -->|"tests directly"| tokenizer

    pyImpl -.->|"results should match"| cImpl
```

Sources: [test_all.py:1-90](), [test.c:1-85]()

## Python Testing Framework

The Python testing framework uses pytest to verify model behavior. It includes two main tests:

1. **C implementation test** (`test_runc`): Runs the C executable as a subprocess and verifies its output.
2. **Python implementation test** (`test_python`): Runs the Python model directly and verifies its output.

Both tests compare the model output against a predefined expected output to ensure consistency.

```mermaid
sequenceDiagram
    participant pytest as "pytest"
    participant test_all as "test_all.py"
    participant run_c as "run.c executable"
    participant py_model as "Python Model"
    participant test_data as "Test Data"
    
    pytest->>test_all: Run tests
    test_all->>test_data: "attempt_download_files()"
    test_data-->>test_all: Test model & tokenizer
    
    test_all->>run_c: "subprocess.Popen('./run')"
    run_c-->>test_all: Model output
    test_all->>test_all: Compare with expected_stdout
    
    test_all->>py_model: "model.generate()"
    py_model-->>test_all: Generated tokens
    test_all->>test_all: Decode and compare with expected_stdout
```

Sources: [test_all.py:40-89]()

### Test Data Management

The testing framework automatically downloads required test files from HuggingFace to a `test` directory. This includes:

- Model checkpoint files (`stories260K.bin`, `stories260K.pt`)
- Tokenizer files (`tok512.bin`, `tok512.model`)

The test files are small models trained on the TinyStories dataset, making them ideal for quick testing.

| File | Purpose |
|------|---------|
| stories260K.bin | Model binary for C inference |
| stories260K.pt | PyTorch model checkpoint |
| tok512.bin | Tokenizer binary for C |
| tok512.model | Tokenizer model for Python |

Sources: [test_all.py:15-36]()

## C Testing Framework

The C testing framework focuses on validating the tokenizer implementation. It defines test cases with expected token IDs for various input prompts and verifies that the tokenizer produces the correct token sequences.

```mermaid
flowchart TD
    subgraph "C Test Framework"
        main["main()"]
        testPromptEncodings["test_prompt_encodings()"]
        testPromptEncoding["test_prompt_encoding()"]
        assertEq["assert_eq()"]
    end

    subgraph "Tokenizer"
        buildTokenizer["build_tokenizer()"]
        encode["encode()"]
    end

    main-->testPromptEncodings
    testPromptEncodings-->buildTokenizer
    testPromptEncodings-->testPromptEncoding
    testPromptEncoding-->encode
    testPromptEncoding-->assertEq
```

Sources: [test.c:1-85]()

### Tokenizer Test Cases

The C tests include several test cases that validate tokenizer behavior for different types of input:

1. Empty string
2. Simple sentence: "I believe the meaning of life is"
3. Statement with technical terms: "Simply put, the theory of relativity states that"
4. Complex text with formatting: "A brief message congratulating the team on the launch:\n\n        Hi everyone,\n\n        I just"
5. Translation prompt with special formatting: "Translate English to French:\n\n        sea otter => loutre de mer..."

Each test case includes the input text and the expected token IDs, verified against the actual tokenization output.

Sources: [test.c:40-79]()

## Running Tests

### Python Tests

To run the Python tests, use pytest from the repository root:

```
pytest
```

This automatically runs all tests in `test_all.py` and reports success or failure.

### C Tests

To run the C tests:

1. Compile the test program:
   ```
   gcc -o test test.c
   ```
   
2. Run the compiled test:
   ```
   ./test
   ```

Successful tests will output "ALL OK" at the end.

Sources: [test_all.py:1-4](), [test.c:81-84]()

## Cross-Implementation Verification

A key aspect of the testing framework is ensuring that both C and Python implementations produce identical results. This is achieved by:

1. Using the same test data (stories260K model)
2. Setting identical generation parameters (temperature=0.0, max_tokens=200)
3. Comparing generated output byte-by-byte against a known reference

```mermaid
flowchart LR
    subgraph "Input & Parameters"
        model["stories260K Model"]
        tokenizer["tok512 Tokenizer"]
        params["temperature=0.0\nmax_tokens=200"]
    end
    
    subgraph "Implementations"
        pyImpl["Python Implementation\n(Transformer.generate())"]
        cImpl["C Implementation\n(run.c)"]
    end
    
    subgraph "Verification"
        expectedOutput["expected_stdout\n(Reference Output)"]
        compareOutputs["Compare Outputs"]
    end
    
    model-->pyImpl
    model-->cImpl
    tokenizer-->pyImpl
    tokenizer-->cImpl
    params-->pyImpl
    params-->cImpl
    
    pyImpl-->compareOutputs
    cImpl-->compareOutputs
    expectedOutput-->compareOutputs
```

Sources: [test_all.py:37-60](), [test_all.py:61-89]()

## Test Coverage

The current testing framework focuses on two critical aspects:

1. **Tokenization accuracy**: Ensuring the tokenizer correctly converts text to token IDs
2. **Generation consistency**: Verifying that both implementations produce identical output

Areas covered by the tests include:

- Tokenizer encoding functionality
- Model loading from checkpoint files
- Text generation with specified parameters
- Output consistency between implementations

Note that the testing framework is minimal by design, in line with the project's focus on simplicity and hackability.

Sources: [test_all.py:1-90](), [test.c:1-85]()