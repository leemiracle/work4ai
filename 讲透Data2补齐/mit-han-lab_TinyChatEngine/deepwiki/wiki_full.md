# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



TinyChatEngine is an on-device inference library for running large language models (LLMs) and vision-language models (VLMs) on edge devices. It enables efficient execution of state-of-the-art AI models on consumer hardware like laptops, smartphones, and IoT devices, providing instant responses with improved privacy by keeping data local.

For information about installation, refer to [Installation and Setup](#2).

## Core Features

- **Universal platform support**: Runs on x86 (Intel/AMD), ARM (Apple M1/M2, Raspberry Pi), CUDA (NVIDIA GPUs), and Metal (Apple GPUs)
- **Dependency-free**: Implemented from scratch in C/C++ with no external library dependencies
- **High performance**: Optimized for real-time inference on consumer hardware
- **Multiple model support**: Works with various LLM and VLM architectures including LLaMA, LLaMA3, OPT, Mistral, and vision models like LLaVA/VILA
- **Quantization support**: Implements efficient INT8 and INT4 quantization techniques

Sources: [README.md:3-34]()

## System Architecture

TinyChatEngine follows a layered architecture design that separates concerns and enables optimization at different levels:

```mermaid
graph TD
    User(["User"]) <--> |"Text/Voice/Image"| APP["Application Layer"]
    APP <--> GEN["Generation Layer"]
    GEN <--> MOD["Model Layer"]
    MOD <--> KER["Kernel Layer"]
    
    subgraph "Application Layer"
        Chat["chat.cc"]
        VoiceChat["voice_chat"]
        VILA["vila"]
    end
    
    subgraph "Generation Layer"
        LLaMAGen["LLaMAGenerate"]
        LLaMA3Gen["LLaMA3Generate"] 
        GPTBigCodeGen["GPTBigCodeGenerate"]
        OPTGen["OPTGenerate"]
        MistralGen["MistralGenerate"]
        LLaVAGen["LLaVAGenerate"]
    end
    
    subgraph "Model Layer"
        LLaMA["LLaMA Models"]
        LLaMA3["LLaMA3 Models"]
        OPT["OPT Models"]
        GPTBigCode["GPTBigCode Models"]
        Mistral["Mistral Models"]
        LLAVA["LLaVA/VILA Models"]
        Attention["Attention Mechanisms"]
        Decoder["Decoder Layers"]
    end
    
    subgraph "Kernel Layer"
        MatMul["Matrix Multiplication"]
        Linear["Linear Operations"]
        GELU["GELU Activation"]
        BMM["Batch Matrix Multiplication"]
    end
    
    KER <--> HW["Hardware Optimizations"]
    
    subgraph "Hardware Optimizations"
        NEON["ARM NEON"]
        AVX2["x86 AVX2"]
        CUDA["CUDA"]
        Metal["Apple Metal"]
    end
    
    subgraph "Tools"
        Download["download_model.py"]
        Quantizer["model_quantizer.py"]
        Exporters["Model Exporters"]
    end
    
    Tools --> |"Prepare Models"| MOD
```

### Layer Descriptions

1. **Application Layer**: Front-end interfaces for users, including text chat, voice chat, and vision-language chat applications.
   
2. **Generation Layer**: Implements text generation logic for different model architectures, handling token generation, sampling, and model-specific processing.

3. **Model Layer**: Contains implementations of various LLM and VLM architectures, including their attention mechanisms and decoder structures.

4. **Kernel Layer**: Provides optimized mathematical operations that form the computational foundation, including matrix multiplications and activation functions.

Sources: [README.md:29-33]()

## Model Support and Quantization

TinyChatEngine supports multiple model architectures with various precision formats:

```mermaid
graph TD
    subgraph "Supported Models"
        M1["LLaMA/LLaMA2"]
        M2["LLaMA3"]
        M3["OPT"]
        M4["GPTBigCode/StarCoder"]
        M5["Mistral"]
        M6["LLaVA/VILA"]
    end
    
    subgraph "Precision Formats"
        P1["FP32 (Full Precision)"]
        P2["INT8/SmoothQuant"]
        P3["INT4/AWQ"]
    end
    
    subgraph "Hardware-Specific Implementations"
        H1["QM_x86 (Intel/AMD)"]
        H2["QM_ARM (M1/M2/RPi)"]
        H3["QM_CUDA (NVIDIA GPU)"]
        H4["QM_METAL (Apple GPU)"]
    end
    
    M1 & M2 & M3 & M4 & M5 & M6 --> P1 & P2 & P3
    
    P1 --> H1 & H2 & H3 & H4
    P2 --> H1 & H2 & H3
    P3 --> H1 & H2 & H3 & H4
```

Sources: [README.md:207-215](), [README.md:220-235]()

### Backend Support Matrix

| Precision | x86 (Intel/AMD CPU) | ARM (Apple M1/M2 & RPi) | NVIDIA GPU |
|-----------|---------------------|-----------------------|------------|
| FP32      | ✅                 | ✅                     |            |
| W4A16     |                     |                       | ✅          |
| W4A32     | ✅                 | ✅                     |            |
| W4A8      | ✅                 | ✅                     |            |
| W8A8      | ✅                 | ✅                     |            |

Where:
- W4A16: 4-bit weights, 16-bit activations
- W4A32: 4-bit weights, 32-bit activations
- W4A8: A specialized 4-bit weights, 8-bit activations format
- W8A8: 8-bit weights, 8-bit activations (SmoothQuant)

Sources: [README.md:207-215]()

## Model Compression Techniques

TinyChatEngine leverages two main model compression techniques:

1. **SmoothQuant**: Smooths activation outliers by migrating quantization difficulty from activations to weights through mathematically equivalent transformations.

2. **AWQ (Activation-aware Weight Quantization)**: Protects important weight channels by analyzing activation magnitude rather than weights themselves.

Sources: [README.md:7](), [README.md:22-27]()

## Inference Pipeline

The following diagram illustrates the complete inference pipeline from user input to generated output:

```mermaid
graph TD
    Input["User Input"] --> Tokenize["Tokenization"]
    Tokenize --> InputType{"Input Type"}
    
    InputType -->|"Text"| TextEmbed["Text Embedding"]
    InputType -->|"Image"| ImgProc["Image Processing"]
    
    ImgProc --> CLIP["CLIP Vision Transformer"]
    CLIP --> ImgEmbed["Image Embedding"]
    ImgEmbed --> Projector["Multi-Modal Projector"]
    TextEmbed --> CombinedEmbed["Combined Embedding"]
    Projector --> CombinedEmbed
    
    CombinedEmbed --> Decoder["Decoder Layers"]
    
    subgraph "Decoder Processing"
        LN1["Layer Normalization 1"]
        Attn["Self-Attention"]
        LN2["Layer Normalization 2"]
        FFN["Feed-Forward Network"]
        
        LN1 --> Attn
        Attn --> Residual1["Residual Connection"]
        Residual1 --> LN2
        LN2 --> FFN
        FFN --> Residual2["Residual Connection"]
    end
    
    Decoder --> LMHead["Language Model Head"]
    LMHead --> Logits["Output Logits"]
    Logits --> Sampling["Token Sampling"]
    Sampling --> NextToken["Next Token"]
    NextToken --> |"Feedback Loop"| Tokenize
    NextToken --> Output["Generated Output"]
    
    Sampling --> |"Controls"| GenParams["Generation Parameters"]
    GenParams --> Temp["Temperature"]
    GenParams --> TopK["Top-K"]
    GenParams --> TopP["Top-P"]
    GenParams --> RepPen["Repetition Penalty"]
```

Sources: [README.md:137-138]()

## Model Preparation and Execution Workflow

```mermaid
flowchart LR
    Start(["Start"]) --> Download["Download Model"]
    Download --> HF[("HuggingFace\nModel Zoo")]
    Download --> Quantized{"Already\nQuantized?"}
    
    Quantized -->|"No"| Exporter["Model Exporter"]
    Exporter --> BinModel["FP32 Binary Model"]
    BinModel --> Quantizer["model_quantizer.py"]
    Quantizer --> QuantModel["Quantized Model"]
    
    Quantized -->|"Yes"| QuantModel
    
    QuantModel --> Compile["Compile TinyChatEngine"]
    Compile --> Run["Run Chat Application"]
    
    Run --> TextChat["Text Chat (chat.cc)"]
    Run --> VoiceChat["Voice Chat (voice_chat)"]
    Run --> ImageChat["Vision-Language Chat (vila)"]
    
    subgraph "Model Acquisition"
        Download
        HF
    end
    
    subgraph "Model Preparation"
        Quantized
        Exporter
        BinModel
        Quantizer
        QuantModel
    end
    
    subgraph "User Interaction"
        Compile
        Run
        TextChat
        VoiceChat
        ImageChat
    end
```

This workflow shows how models are downloaded, prepared, and executed:

1. Models are downloaded from the HuggingFace Model Zoo using `download_model.py`
2. If needed, models are converted and quantized using exporters and `model_quantizer.py`
3. TinyChatEngine is compiled with the prepared model
4. The application is run, providing different interaction modes

Sources: [README.md:84-122](), [README.md:161-204]()

## Device-specific Optimizations

TinyChatEngine implements platform-specific optimizations for different hardware targets:

| Platform            | ISA      | Quantization Method |
|---------------------|----------|---------------------|
| Intel & AMD         | x86-64   | QM_x86              |
| Apple M1/M2 & RPi   | ARM      | QM_ARM              |
| NVIDIA GPU          | CUDA     | QM_CUDA             |
| Apple GPU           | Metal    | QM_METAL            |

For example, on ARM devices, TinyChatEngine rearranges 4-bit weights to facilitate efficient decoding using 128-bit SIMD operations, eliminating runtime reordering overhead.

Sources: [README.md:225-231](), [README.md:233-234]()

## Supported Applications

TinyChatEngine supports several application types:

1. **Text Chat**: Interactive text-based conversations with LLMs
2. **Voice Chat**: Speech-to-speech interactions using audio processing components
3. **Vision-Language Chat**: Multi-modal interactions that process both text and images

For more information about these applications, see [Chat Applications](#5).

Sources: [README.md:11-18](), [README.md:161-204]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llm/Makefile](llm/Makefile)
- [llm/include/nn_modules/Int4llamaForCausalLM.h](llm/include/nn_modules/Int4llamaForCausalLM.h)
- [llm/tools/download_assets.sh](llm/tools/download_assets.sh)
- [llm/tools/download_model_from_dropbox.py](llm/tools/download_model_from_dropbox.py)
- [llm/tools/upload.py](llm/tools/upload.py)
- [llm/tools/upload_to_dropbox.py](llm/tools/upload_to_dropbox.py)
- [requirements.txt](requirements.txt)

</details>



This page guides you through the process of installing and setting up TinyChatEngine, an on-device inference library for Large Language Models (LLMs) and Vision-Language Models (VLMs). We'll cover system requirements, prerequisites, Python environment setup, model download, and compilation across different platforms.

For details about supported models, see [Supported Models](#3). For information about model quantization, see [Model Quantization](#4).

## Installation Workflow

```mermaid
flowchart TB
    A["Clone Repository"] --> B["Install Prerequisites"]
    B --> C["Set up Python Environment"]
    C --> D["Download Model"]
    D --> E["Compile TinyChatEngine"]
    E --> F["Run Chat Application"]
    
    B --> B1["Platform-Specific Prerequisites"]
    B1 --> B11["MacOS: boost, llvm"]
    B1 --> B12["Windows CPU: GCC, MSYS2"]
    B1 --> B13["Windows GPU: CUDA, Visual Studio"]
    
    D --> D1["Hardware-Specific Model"]
    D1 --> D11["x86: QM_x86"]
    D1 --> D12["ARM: QM_ARM"]
    D1 --> D13["CUDA: QM_CUDA"]
```

Sources: [README.md:83-138]()

## System Requirements

### Supported Platforms and Hardware

```mermaid
graph TD
    A["TinyChatEngine Platforms"] --> B["CPU Platforms"]
    A --> C["GPU Platforms"]
    
    B --> B1["x86_64 (Intel/AMD)"]
    B --> B2["aarch64 (Apple M1/M2, RPi)"]
    
    C --> C1["NVIDIA CUDA GPUs"]
    C --> C2["Apple Metal (experimental)"]
    
    A --> D["Memory Requirements"]
    D --> D1["7B Models: 8GB+ RAM"]
    D --> D2["13B Models: 16GB+ RAM"]
    D --> D3["15B+ Models: 32GB+ RAM"]
```

TinyChatEngine supports multiple hardware platforms with different precision formats:

| Platform | FP32 | W4A32 (INT4) | W4A16 (INT4) | W4A8 (INT4) | W8A8 (INT8) |
|----------|------|-------------|-------------|------------|------------|
| x86 CPU  | ✅   | ✅          |             | ✅         | ✅         |
| ARM CPU  | ✅   | ✅          |             | ✅         | ✅         |
| NVIDIA GPU |    |             | ✅          |            |            |

For Raspberry Pi, 8GB RAM is recommended, and testing was primarily done on Raspberry Pi 4 Model B Rev 1.4 with aarch64.

For NVIDIA GPU, compute capability ≥ 6.1 is required.

Sources: [README.md:49-82](), [README.md:206-217]()

## Prerequisites Installation

### For MacOS

```bash
brew install boost
brew install llvm
```

For M1/M2 users, install Xcode from the App Store to enable the metal compiler for GPU support.

Sources: [README.md:52-60]()

### For Windows with CPU

1. Download and install the GCC compiler with MSYS2 following this tutorial: https://code.visualstudio.com/docs/cpp/config-mingw

2. Install required dependencies:
```bash
pacman -S --needed base-devel mingw-w64-x86_64-toolchain make unzip git
```

3. Add binary directories to the environment path:
   - C:\msys64\mingw64\bin
   - C:\msys64\usr\bin

Sources: [README.md:62-73]()

### For Windows with Nvidia GPU (Experimental)

1. Install CUDA toolkit for Windows. Use an installation path without spaces.

2. Install Visual Studio with C and C++ support.

3. Use x64 Native Tools Command Prompt from Visual Studio to compile TinyChatEngine.

Sources: [README.md:74-81]()

## Python Environment Setup

The Python environment is only needed for downloading and converting models. The primary TinyChatEngine codebase is written in C/C++.

```bash
conda create -n TinyChatEngine python=3.10 pip -y
conda activate TinyChatEngine
pip install -r requirements.txt
```

Required Python packages include:
- requests
- tqdm
- torch
- transformers
- pillow
- huggingface_hub

Sources: [README.md:93-99](), [requirements.txt]()

## Model Download and Setup

```mermaid
flowchart LR
    A["Start"] --> B["Select Model"]
    B --> C["Choose Hardware Target"]
    C --> D["Download Model"]
    D --> E["Verify Installation"]
    
    B --> B1["LLaMA_3_8B_Instruct"]
    B --> B2["LLaMA2_7B_chat"]
    B --> B3["CodeLLaMA_7B_Instruct"]
    B --> B4["VILA_7B"]
    B --> B5["Other Models"]
    
    C --> C1["x86: QM_x86"]
    C --> C2["ARM: QM_ARM"]
    C --> C3["CUDA: QM_CUDA"]
    
    D -- "Automatic" --> D1["Download"]
    D1 --> D2["Extract"]
    D2 --> D3["Ready for Use"]
```

Navigate to the `llm` directory:
```bash
cd llm
```

Download a model based on your hardware platform:

- For x86 devices (Intel/AMD):
```bash
python tools/download_model.py --model LLaMA_3_8B_Instruct_awq_int4 --QM QM_x86
```

- For ARM devices (M1/M2 Macbook, Raspberry Pi):
```bash
python tools/download_model.py --model LLaMA_3_8B_Instruct_awq_int4 --QM QM_ARM
```

- For CUDA devices (Nvidia GPU):
```bash
python tools/download_model.py --model LLaMA2_7B_chat_awq_int4 --QM QM_CUDA
```

For CUDA users, you may need to modify the Makefile based on your GPU's compute capability:
- For Windows with Nvidia GPU: Modify `-arch=sm_xx` in [llm/Makefile:54]()
- For other platforms with Nvidia GPU: Modify `-gencode arch=compute_xx,code=sm_xx` in [llm/Makefile:60]()

Sources: [README.md:100-116](), [README.md:502-515]()

## Building TinyChatEngine

```mermaid
flowchart TB
    make["make chat -j"] --> detect["Platform Detection in Makefile"]
    detect --> compile["Compile Source Files"]
    compile --> link["Link Objects"]
    link --> exe["Generate chat Executable"]
    
    detect --> ifx86["x86_64 Detection"]
    detect --> ifarm["ARM Detection"]
    detect --> ifcuda["CUDA Detection"]
    
    ifx86 --> avx["AVX2/FMA Optimizations"]
    ifarm --> neon["NEON Optimizations"]
    ifcuda --> cuda["CUDA Optimizations"]
    
    avx --> qmx86["Define QM_x86"]
    neon --> qmarm["Define QM_ARM"]
    cuda --> qmcuda["Define QM_CUDA"]
    
    qmx86 --> optimize1["Optimized Matrix Operations"]
    qmarm --> optimize2["Optimized Matrix Operations"]
    qmcuda --> optimize3["GPU-Accelerated Operations"]
```

Compile TinyChatEngine with:
```bash
make chat -j
```

The `-j` flag enables parallel compilation for faster build times.

The Makefile automatically detects your platform and applies appropriate optimizations:
- For x86 platforms: AVX2 and FMA instructions (`-mavx2 -mfma`)
- For ARM platforms: NEON instructions (`-march=native`)
- For NVIDIA GPUs: CUDA optimizations

Based on platform detection, appropriate define flags (QM_x86, QM_ARM, QM_CUDA) are set during compilation to enable platform-specific optimizations.

Sources: [llm/Makefile:1-235]()

## Running TinyChatEngine

After compilation, you can run the chat application:

```bash
./chat
```

Or specify a model name, precision, and number of threads:

```bash
# On CPU platforms
./chat <model_name> <precision> <num_threads>
./chat LLaMA2_7B_chat INT4 8

# On GPU platforms
./chat <model_name> <precision>
./chat LLaMA2_7B_chat INT4
```

You should see output like:
```
TinyChatEngine by MIT HAN Lab: https://github.com/mit-han-lab/TinyChatEngine
Using model: LLaMA_3_8B_Instruct
Using AWQ for 4bit quantization: https://github.com/mit-han-lab/llm-awq
Loading model... Finished!
USER: 
```

Sources: [README.md:120-138](), [README.md:517-531]()

## Vision-Language Model Setup

For vision-language models like VILA, additional setup is required:

1. Install tools to display images in the terminal:
   - Install [termvisage](https://github.com/AnonymouX47/termvisage)
   - For MacOS, install [iTerm2](https://iterm2.com/index.html)

2. Download the VILA model:
   ```bash
   # For x86
   python tools/download_model.py --model VILA_7B_awq_int4_CLIP_ViT-L --QM QM_x86
   
   # For ARM
   python tools/download_model.py --model VILA_7B_awq_int4_CLIP_ViT-L --QM QM_ARM
   ```

3. Start the chatbot with an image:
   ```bash
   ./vila ../assets/figures/vlm_demo/pedestrian.png
   ```

Sources: [README.md:161-204]()

## Troubleshooting

If you encounter issues during installation:

1. Make sure all prerequisites are correctly installed for your platform
2. Check that your hardware meets the minimum requirements for the model you're trying to run
3. For CUDA users, verify your GPU's compute capability is supported and properly configured in the Makefile
4. For specialized models (like vision-language models), ensure you've installed all required additional dependencies

Sources: [README.md:49-215]()

## Device-Specific Quantization Methods

TinyChatEngine uses device-specific int4 weight reordering to optimize performance for different hardware architectures:

| Platform | ISA | Quantization Method |
|----------|-----|---------------------|
| Intel & AMD | x86-64 | QM_x86 |
| Apple M1/M2 & Raspberry Pi | ARM | QM_ARM |
| Nvidia GPU | CUDA | QM_CUDA |

This approach eliminates runtime reordering overheads by arranging the weights in a hardware-optimized layout during model conversion.

Sources: [README.md:219-233]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llm/Makefile](llm/Makefile)

</details>



This page describes the TinyChatEngine build system, which is responsible for compiling the codebase across different platforms and hardware architectures. The build system enables users to compile optimized binaries for their specific hardware, leveraging platform-specific optimizations and quantization methods.

For information about downloading pre-trained models, see [Model Download](#2.2).

## Overview

TinyChatEngine's build system is based on GNU Make and uses a comprehensive Makefile to handle different target platforms, compilers, and hardware-specific optimizations. The build system is designed to:

1. Detect the host platform and select appropriate compilers and flags
2. Enable hardware-specific optimizations (AVX2, NEON, CUDA, Metal)
3. Support different precision formats (FP32, INT8, INT4)
4. Generate optimized binaries for the chat applications

```mermaid
graph TD
    subgraph "Build System Components"
        Makefile["Makefile"]
        CompilerFlags["Compiler Flags"]
        PlatformDetection["Platform Detection"]
        SourceFiles["Source Files"]
        BuildRules["Build Rules"]
    end

    Makefile --> CompilerFlags
    Makefile --> PlatformDetection
    Makefile --> SourceFiles
    Makefile --> BuildRules

    subgraph "Platform Detection"
        DetectX86["x86_64 Detection"]
        DetectARM["ARM Detection"]
        DetectCUDA["CUDA Detection"]
        DetectMetal["Metal Detection"]
    end

    PlatformDetection --> DetectX86
    PlatformDetection --> DetectARM
    PlatformDetection --> DetectCUDA
    PlatformDetection --> DetectMetal

    subgraph "Output Targets"
        ChatApp["Chat Application"]
        TestTargets["Test Targets"]
        ProfileTargets["Profile Targets"]
    end

    BuildRules --> ChatApp
    BuildRules --> TestTargets
    BuildRules --> ProfileTargets
```

Sources: [llm/Makefile:1-236]()

## Supported Platforms and Hardware

TinyChatEngine's build system supports multiple platforms and hardware architectures, each with optimized kernels for maximum performance:

| Platform | Architecture | Compiler | Optimizations | Quantization Method |
|----------|-------------|----------|---------------|---------------------|
| Intel/AMD PC | x86_64 | g++ | AVX2, FMA | QM_x86 |
| Apple Silicon | ARM | clang++ | NEON | QM_ARM |
| Raspberry Pi | ARM | g++ | NEON | QM_ARM |
| NVIDIA GPU | CUDA | nvcc | CUDA | QM_CUDA |
| Apple GPU | Metal | clang++ | Metal | QM_METAL |

```mermaid
graph TB
    subgraph "Hardware Targets"
        X86["x86_64\n(Intel/AMD CPUs)"]
        ARM["ARM\n(Apple M1/M2, RPi)"]
        CUDA["NVIDIA GPUs"]
        Metal["Apple Metal GPUs"]
    end

    subgraph "Optimization Libraries"
        AVX["AVX2/FMA Instructions"]
        NEON["NEON SIMD Instructions"]
        CUDALib["CUDA Libraries\n(cublas, cudart)"]
        MetalLib["Metal Framework"]
    end

    X86 --- AVX
    ARM --- NEON
    CUDA --- CUDALib
    Metal --- MetalLib

    subgraph "Quantization Methods"
        QMx86["QM_x86"]
        QMARM["QM_ARM"]
        QMCUDA["QM_CUDA"]
        QMMetal["QM_METAL"]
    end

    AVX --- QMx86
    NEON --- QMARM
    CUDALib --- QMCUDA
    MetalLib --- QMMetal
```

Sources: [llm/Makefile:72-130](), [README.md:29-35]()

## Build Process

The build process in TinyChatEngine follows these steps:

1. Platform detection to determine the hardware architecture and available features
2. Compiler and flag selection based on the detected platform
3. Source file compilation with appropriate optimization flags
4. Linking object files to create the final executables

```mermaid
flowchart TD
    Start["Start Build"] --> PlatformDetect["Detect Platform"]
    PlatformDetect --> CompilerSelect["Select Compiler & Flags"]
    CompilerSelect --> SourceCompile["Compile Source Files"]
    SourceCompile --> Linking["Link Object Files"]
    Linking --> Executable["Generate Executable"]
    
    subgraph "Platform Detection"
        IsX86{"Is x86_64?"}
        IsARM{"Is ARM?"}
        IsCUDA{"CUDA Available?"}
        IsMetal{"Metal Available?"}
    end
    
    PlatformDetect --> IsX86
    IsX86 -->|Yes| IsCUDA
    IsX86 -->|No| IsARM
    
    IsCUDA -->|Yes| CUDACompiler["Use NVCC"]
    IsCUDA -->|No| X86Compiler["Use GCC with AVX2"]
    
    IsARM --> IsMetal
    IsMetal -->|Yes| MetalCompiler["Use Clang++ with Metal"]
    IsMetal -->|No| ARMCompiler["Use Clang++/GCC with NEON"]
    
    subgraph "Compilation Process"
        CompileSrc["Compile .cc Files"]
        CompileCUDA["Compile .cu Files"]
        GenObjFiles["Generate Object Files"]
    end
    
    SourceCompile --> CompileSrc
    SourceCompile --> CompileCUDA
    CompileSrc --> GenObjFiles
    CompileCUDA --> GenObjFiles
```

Sources: [llm/Makefile:134-195]()

## Platform-Specific Compilation

### x86_64 Compilation

For Intel and AMD CPUs, the build system uses AVX2 and FMA instructions for optimization:

```bash
CXXFLAGS += -mavx2 -mfma -ffast-math -DUSE_INT8_INT4_PRODUCT -fpermissive -DQM_x86
```

The build system uses the `g++` compiler with specific flags that enable AVX2 vector instructions, which significantly improve the performance of matrix operations in the model.

Sources: [llm/Makefile:84-89]()

### ARM Compilation

For ARM-based systems like Apple M1/M2 or Raspberry Pi, the build system enables NEON SIMD instructions:

```bash
CXXFLAGS += -march=native -DUSE_INT8_INT4_PRODUCT -DQM_ARM -fPIC
```

On Apple Silicon devices, there's additional support for the Accelerate framework:

```bash
CXXFLAGS += -march=native -DUSE_INT8_INT4_PRODUCT -DQM_ARM -fPIC -march=armv8.2-a -DACCELERATE_NEW_LAPACK -DACCELERATE_LAPACK_ILP64 -DUSE_ACCELERATE
LDFLAGS += -framework Accelerate
```

Sources: [llm/Makefile:98-119]()

### CUDA Compilation

For NVIDIA GPUs, the build system uses NVCC compiler with optimizations specific to the GPU architecture:

```bash
CXXFLAGS = -std=c++17 -Xptxas -O3 -gencode arch=compute_87,code=sm_87 --forward-unknown-to-host-compiler -Xcompiler "-pthread" -DQM_CUDA
```

The compute capability (`arch=compute_87,code=sm_87`) should be adjusted according to your GPU. For Windows, this is specified with `-arch=sm_86`.

Sources: [llm/Makefile:44-60]()

### Metal Compilation (Apple Silicon)

For Apple Silicon GPUs, the build system can utilize Metal for GPU acceleration:

```bash
CXXFLAGS += -std=c++17 -stdlib=libc++ -DQM_METAL
LIB += -framework Metal -framework Foundation -framework MetalKit
```

Metal shaders are compiled using `xcrun`:

```bash
xcrun -sdk macosx metal -ffast-math -fno-fast-math $(LIB_ACC_INC) -c $< -o library.air
xcrun -sdk macosx metallib library.air -o default.metallib
```

Sources: [llm/Makefile:106-112](), [llm/Makefile:150-153]()

## Build Targets

TinyChatEngine defines several build targets:

### Chat Application

The main chat application is built with:

```bash
make chat -j
```

This compiles the chat application with multithreading support (`-j` flag). The resulting executable is named `chat` (or `chat.exe` on Windows).

Sources: [llm/Makefile:224-225]()

### Test Targets

Test targets verify different components of the system:

```bash
make test_Fp32llamaForCausalLM -j
```

Test targets include:
- LLM model tests (LLaMA, OPT, GPT-BigCode, Mistral)
- Attention mechanism tests
- Decoder layer tests
- Tokenizer tests

Sources: [llm/Makefile:189-198]()

### Profile Targets

Profile targets are used for benchmarking performance:

```bash
make profile_Fp32llamaForCausalLM -j
```

These targets compile the code with additional profiling instrumentation.

Sources: [llm/Makefile:203-221]()

## Building for Different Platforms

### Prerequisites

Before building TinyChatEngine, ensure you have the required dependencies for your platform:

#### macOS

```bash
brew install boost
brew install llvm
```

For M1/M2 users, install Xcode from AppStore to enable Metal support.

#### Windows with CPU

Install MSYS2 with required dependencies:

```bash
pacman -S --needed base-devel mingw-w64-x86_64-toolchain make unzip git
```

#### Windows with NVIDIA GPU

Install CUDA toolkit and Visual Studio with C/C++ support.

Sources: [README.md:49-80]()

### Basic Build Commands

To build the chat application for your platform:

```bash
git clone --recursive https://github.com/mit-han-lab/TinyChatEngine
cd TinyChatEngine/llm
make chat -j
```

The resulting executable can be run with:

```bash
./chat [model_name] [precision] [num_threads]  # For CPU
./chat [model_name] [precision]                # For GPU
```

Sources: [README.md:519-531]()

## Advanced Build Options

### Customizing CUDA Compilation

For NVIDIA GPUs, you may need to adjust the compute capability in the Makefile:

- For Windows: Modify `-arch=sm_xx` in [llm/Makefile:54]()
- For other platforms: Modify `-gencode arch=compute_xx,code=sm_xx` in [llm/Makefile:60]()

The compute capability should match your GPU. For example:
- GTX 1080: sm_61
- RTX 2080: sm_75
- RTX 3090: sm_86
- RTX 4090: sm_89

Sources: [README.md:117](), [llm/Makefile:52-60]()

### Disabling CUDA

To disable CUDA even if it's available on your system:

```bash
DISABLE_CUDA=1 make chat -j
```

This forces the build system to use CPU-based compilation.

Sources: [llm/Makefile:6](), [llm/Makefile:35-41]()

### Enabling Shared Memory for Decoder Layers

To enable shared memory allocation for decoder layers (CPU only):

```bash
DEC_SHARED_MEM=1 make chat -j
```

This can improve memory usage efficiency for certain models.

Sources: [llm/Makefile:6-7](), [llm/Makefile:29-32]()

## Cross-Platform Build Process

TinyChatEngine's build system automatically adapts to different platforms, but the compilation process follows a general pattern:

```mermaid
flowchart LR
    subgraph "Source Files"
        direction TB
        CppSrc["C++ Source Files (.cc)"]
        CudaSrc["CUDA Source Files (.cu)"]
        MetalSrc["Metal Shader Files (.metal)"]
    end
    
    subgraph "Compilation Tools"
        direction TB
        GCC["GCC/G++\n(x86/ARM CPU)"]
        Clang["Clang++\n(macOS)"]
        NVCC["NVCC\n(NVIDIA GPU)"]
        XCRun["XCRun\n(Apple Metal)"]
    end
    
    subgraph "Object Files"
        direction TB
        CppObj["C++ Object Files (.o)"]
        CudaObj["CUDA Object Files (.o)"]
        MetalLib["Metal Library (.metallib)"]
    end
    
    subgraph "Final Binaries"
        direction TB
        ChatApp["Chat Application\n(chat)"]
        TestBins["Test Binaries"]
        ProfileBins["Profile Binaries"]
    end
    
    CppSrc --> GCC & Clang
    CudaSrc --> NVCC
    MetalSrc --> XCRun
    
    GCC & Clang --> CppObj
    NVCC --> CudaObj
    XCRun --> MetalLib
    
    CppObj --> ChatApp & TestBins & ProfileBins
    CudaObj --> ChatApp & TestBins & ProfileBins
    MetalLib --> ChatApp
```

Sources: [llm/Makefile:169-225]()

## Troubleshooting Build Issues

### Common Issues

1. **Compiler not found**: Ensure the required compiler (g++, clang++, nvcc) is installed and in your PATH.

2. **Missing dependencies**: Install required dependencies for your platform (boost, llvm for macOS).

3. **CUDA compilation errors**: Verify that the compute capability in the Makefile matches your GPU.

4. **Metal compilation errors**: Ensure Xcode is installed and up-to-date on macOS.

5. **Compilation fails with "unknown architecture"**: Check if your compiler supports the specified architecture flags.

Solutions often involve:
- Updating compilers and dependencies
- Adjusting platform-specific flags in the Makefile
- Ensuring correct path settings for libraries

Sources: [README.md:49-80]()

## Summary

TinyChatEngine's build system provides a flexible and optimized compilation process for running LLMs and VLMs across different hardware platforms. By automatically detecting the host platform and applying appropriate optimizations, the build system ensures maximum performance for the target hardware.

Key features of the build system include:
- Support for multiple platforms (x86, ARM, CUDA, Metal)
- Hardware-specific optimizations (AVX2, NEON, CUDA, Metal)
- Different precision formats (FP32, INT8, INT4) via quantization methods
- Comprehensive test and profiling targets

For deploying models after building, refer to [Model Download](#2.2) and [Chat Applications](#5).

---

# Page: Model Download

# Model Download

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llm/tools/download_model.py](llm/tools/download_model.py)

</details>



This page explains how to download pre-trained and quantized models from the TinyChatEngine model zoo for use with the system. For information about building TinyChatEngine from source, see [Build System](#2.1). For details about the supported models and their architectures, see [Supported Models](#3).

## Overview

TinyChatEngine provides a model zoo with a variety of pre-trained models that have been quantized for efficient inference on different hardware platforms. These models are hosted on Hugging Face and can be easily downloaded using the provided `download_model.py` script.

Sources: [README.md:99-116](), [README.md:235-251]()

## Model Zoo Architecture

The TinyChatEngine model zoo contains models organized by both model type and quantization method. The structure follows a consistent pattern based on hardware targets and precision formats.

```mermaid
flowchart TD
    subgraph "TinyChatEngine Model Zoo"
        HF["HuggingFace Repository\nmit-han-lab/tinychatengine-model-zoo"]
        
        HF --- FP32["FP32 Models"]
        HF --- QM_ARM["ARM-optimized Models"]
        HF --- QM_x86["x86-optimized Models"]
        HF --- QM_CUDA["CUDA-optimized Models"]
        HF --- INT8["INT8 Models"]
        
        subgraph "Model Types"
            LLM1["LLaMA Models"]
            LLM2["OPT Models"]
            LLM3["GPTBigCode Models"]
            LLM4["Mistral Models"]
            VLM1["LLaVA Models"]
            VLM2["VILA Models"]
            LLM5["LLaMA3 Models"]
            LLM6["StarCoder Models"]
        end
        
        FP32 --- LLM1 & LLM2 & LLM3 & LLM4 & VLM1 & VLM2 & LLM5 & LLM6
        QM_ARM --- LLM1 & LLM2 & LLM3 & LLM4 & VLM1 & VLM2 & LLM5 & LLM6
        QM_x86 --- LLM1 & LLM2 & LLM3 & LLM4 & VLM1 & VLM2 & LLM5 & LLM6
        QM_CUDA --- LLM1 & LLM3 & LLM5
        INT8 --- LLM2
    end
```

Sources: [llm/tools/download_model.py:21-254]()

## Download Process

The model download workflow automatically fetches the specified model from Hugging Face, verifies its integrity using MD5 checksums, and extracts it to the correct location.

```mermaid
sequenceDiagram
    participant User
    participant Script as "download_model.py"
    participant HF as "Hugging Face"
    participant Local as "Local Storage"
    
    User->>Script: Request model with ID and QM
    Script->>Script: Identify model in dictionary
    Script->>HF: Request model download
    HF->>Script: Transfer model file (.zip)
    Script->>Script: Calculate MD5 checksum
    Script->>Script: Verify checksum
    alt Checksum matches
        Script->>Local: Extract model files
        Script->>Local: Delete zip file
        Script->>User: Report success
    else Checksum fails
        Script->>User: Report error
    end
```

Sources: [llm/tools/download_model.py:257-345]()

## Download Command

To download a model, you use the `download_model.py` script with the following parameters:

- `--model`: The model ID from the model zoo
- `--QM`: The quantization method tailored to your hardware (QM_ARM, QM_x86, QM_CUDA, or FP32)

The basic command structure is:

```
python tools/download_model.py --model <MODEL_ID> --QM <QUANTIZATION_METHOD>
```

Sources: [README.md:101-116](), [llm/tools/download_model.py:1-8]()

## Quantization Methods

The TinyChatEngine supports different quantization methods optimized for specific hardware platforms:

| Quantization Method | Target Hardware | Description |
|---------------------|-----------------|-------------|
| FP32 | All platforms | Full precision models (no quantization) |
| QM_ARM | Apple M1/M2, Raspberry Pi | ARM-optimized 4-bit weight quantization |
| QM_x86 | Intel/AMD CPUs | x86-optimized 4-bit weight quantization |
| QM_CUDA | NVIDIA GPUs | CUDA-optimized 4-bit weight quantization |
| INT8 | All platforms | 8-bit integer quantization using SmoothQuant |

The quantization methods use device-specific weight reordering to optimize inference performance on the target hardware.

Sources: [README.md:219-233](), [README.md:206-215]()

## Hardware-Specific Considerations

TinyChatEngine uses different weight layouts optimized for specific hardware platforms:

```mermaid
graph TD
    subgraph "Hardware-Specific Quantization"
        ARM["ARM Platform\n(Apple M1/M2, Raspberry Pi)"]
        x86["x86 Platform\n(Intel/AMD CPUs)"]
        CUDA["CUDA Platform\n(NVIDIA GPUs)"]
        
        ARM --> ARM_QM["QM_ARM\n128-bit SIMD Optimized"]
        x86 --> x86_QM["QM_x86\n256-bit SIMD Optimized"]
        CUDA --> CUDA_QM["QM_CUDA\nGPU Kernels Optimized"]
        
        subgraph "Optimization Techniques"
            WR["Weight Reordering"]
            MO["Memory Layout Optimization"]
            QP["Quantization Parameters"]
        end
        
        ARM_QM --> WR & MO & QP
        x86_QM --> WR & MO & QP
        CUDA_QM --> WR & MO & QP
    end
```

For QM_ARM, TinyChatEngine rearranges 4-bit weights to facilitate efficient decoding using 128-bit AND and shift operations, eliminating runtime reordering overhead.

Sources: [README.md:225-233]()

## Available Models

The TinyChatEngine model zoo offers a variety of models across different families and sizes:

| Model Family | Model Sizes | Quantized Versions |
|--------------|-------------|-------------------|
| LLaMA 3 | 8B | FP32, INT4 (ARM, x86) |
| LLaMA 2 | 7B, 13B | FP32, INT4 (ARM, x86, CUDA) |
| LLaMA | 7B | FP32, INT4 (ARM, x86, CUDA) |
| CodeLLaMA | 7B, 13B | FP32, INT4 (ARM, x86, CUDA) |
| Mistral | 7B | FP32, INT4 (ARM, x86) |
| VILA | 2.7B, 7B | FP32, INT4 (ARM, x86) |
| LLaVA | 7B, 13B | FP32, INT4 (ARM, x86) |
| StarCoder | 15.5B | FP32, INT4 (ARM, x86) |
| OPT | 125M, 1.3B, 6.7B | FP32, INT8, INT4 (ARM, x86) |

Each model ID in the zoo follows a naming convention that indicates the model type, size, and quantization method.

Sources: [README.md:238-499](), [llm/tools/download_model.py:22-253]()

## Download Examples

Here are examples of downloading models for different platforms:

### For ARM devices (e.g., Apple M1/M2, Raspberry Pi)

```bash
# Download LLaMA 3 8B Instruct model
python tools/download_model.py --model LLaMA_3_8B_Instruct_awq_int4 --QM QM_ARM

# Download VILA 7B model
python tools/download_model.py --model VILA_7B_awq_int4_CLIP_ViT-L --QM QM_ARM
```

### For x86 devices (e.g., Intel/AMD CPUs)

```bash
# Download LLaMA 3 8B Instruct model
python tools/download_model.py --model LLaMA_3_8B_Instruct_awq_int4 --QM QM_x86

# Download CodeLLaMA 7B Instruct model
python tools/download_model.py --model CodeLLaMA_7B_Instruct_awq_int4 --QM QM_x86
```

### For NVIDIA GPUs

```bash
# Download LLaMA2 7B Chat model
python tools/download_model.py --model LLaMA2_7B_chat_awq_int4 --QM QM_CUDA

# Download CodeLLaMA 13B Instruct model
python tools/download_model.py --model CodeLLaMA_13B_Instruct_awq_int4 --QM QM_CUDA
```

Sources: [README.md:504-515](), [README.md:108-115](), [README.md:180-188]()

## Download Script Internals

The `download_model.py` script performs several key functions:

1. **Model Selection**: Matches the requested model ID with entries in predefined dictionaries
2. **Download**: Fetches the model file from Hugging Face using the `hf_hub_download` function
3. **Verification**: Calculates MD5 checksum of the downloaded file and verifies it against expected value
4. **Extraction**: Unzips the model files to the appropriate directory
5. **Cleanup**: Removes the zip file after successful extraction

```mermaid
graph TD
    subgraph "download_model.py Flow"
        A["Parse Arguments\n--model and --QM"] --> B["Select Model Dictionary\nbased on QM"]
        B --> C["Get URL and MD5 Checksum\nfrom Dictionary"]
        C --> D["Download File via\nhf_hub_download()"]
        D --> E["Calculate MD5 Checksum"]
        E --> F{"Checksums\nMatch?"}
        F -->|"Yes"| G["Unzip File\nunzip_file()"]
        G --> H["Remove Zip File\nremove_file()"]
        F -->|"No"| I["Report Error"]
    end
```

Sources: [llm/tools/download_model.py:257-345]()

## After Downloading

Once you've downloaded a model, you can use it with TinyChatEngine by compiling and running the chat application. For information on how to do this, see [Text Chat](#5.1) or [Vision-Language Chat](#5.3).

For basic usage, you can compile and run the chat application using:

```bash
make chat -j
./chat <model_name> <precision> <num_threads>  # For CPU platforms
# or
./chat <model_name> <precision>  # For GPU platforms
```

For example:
```bash
./chat LLaMA2_7B_chat INT4 8  # For CPU with 8 threads
```

Sources: [README.md:517-531]()

---

# Page: Supported Models

# Supported Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llm/include/model.h](llm/include/model.h)

</details>



## Overview

This page provides a comprehensive overview of the language models (LLMs) and vision-language models (VLMs) supported by TinyChatEngine. TinyChatEngine is designed to enable efficient on-device inference across a variety of hardware platforms through model compression techniques like SmoothQuant and AWQ (Activation-aware Weight Quantization).

For information about model quantization techniques, see [Model Quantization](#4). For details on how to download pre-trained models, see [Model Download](#2.2).

## Model Family Overview

TinyChatEngine supports a diverse range of model architectures, each with specific configurations and capabilities. Below is a hierarchical view of the supported model families:

```mermaid
graph TD
    subgraph "TinyChatEngine Model Support"
        LLM["Language Models (LLMs)"]
        VLM["Vision-Language Models (VLMs)"]
        
        LLM --> LLaMA["LLaMA Models"]
        LLM --> OPT["OPT Models"]
        LLM --> GPT["GPT Models"]
        LLM --> Mistral["Mistral Models"]
        
        LLaMA --> LLaMA2["LLaMA-2 7B/13B"]
        LLaMA --> LLaMA3["LLaMA-3 8B"]
        LLaMA --> CodeLLaMA["CodeLLaMA 7B/13B"]
        
        GPT --> SC["StarCoder 15.5B"]
        
        OPT --> OPT125m["OPT-125M"]
        OPT --> OPT1_3B["OPT-1.3B"]
        OPT --> OPT6_7B["OPT-6.7B"]
        
        VLM --> LLaVA["LLaVA Models"]
        VLM --> VILA["VILA Models"]
        
        LLaVA --> LLaVA7B["LLaVA-v1.5 7B"]
        LLaVA --> LLaVA13B["LLaVA-v1.5 13B"]
        
        VILA --> VILA2_7B["VILA 2.7B"]
        VILA --> VILA7B["VILA 7B"]
        VILA --> VILA13B["VILA 13B"]
        VILA --> VILA1_5_8B["VILA-1.5 8B"]
    end
```

Sources: [README.md:238-500](), [llm/include/model.h:65-65]()

## Model Configurations

Each model in TinyChatEngine has specific architectural parameters defined in the codebase. The table below outlines the key parameters for each supported model:

| Model | Heads | KV Heads | Layers | Embedding Dim | Hidden Dim | Vocab Size |
|-------|-------|----------|--------|---------------|------------|------------|
| OPT-125M | 12 | 12 | 12 | 768 | 3072 | 50272 |
| OPT-1.3B | 32 | 32 | 24 | 2048 | 8192 | 50272 |
| OPT-6.7B | 32 | 32 | 32 | 4096 | 16384 | 50272 |
| LLaMA-7B | 32 | 32 | 32 | 4096 | 11008 | 32000 |
| LLaMA-13B | 40 | 40 | 40 | 5120 | 13824 | 32000 |
| CodeLLaMA-7B | 32 | 32 | 32 | 4096 | 11008 | 32016 |
| CodeLLaMA-13B | 40 | 40 | 40 | 5120 | 13824 | 32016 |
| StarCoder-15.5B | 48 | 40 | 40 | 6144 | 24576 | 49152 |
| Mistral-7B | 32 | 8 | 32 | 4096 | 14336 | 32000 |
| LLaMA-3-8B | 32 | 8 | 32 | 4096 | 14336 | 128256 |
| LLaVA-7B | 32 | 32 | 32 | 4096 | 11008 | 32000 |
| LLaVA-13B | 40 | 40 | 40 | 5120 | 13824 | 32000 |
| VILA-2.7B | 20 | 20 | 32 | 2560 | 6912 | 32000 |
| VILA-7B | 32 | 32 | 32 | 4096 | 11008 | 32000 |
| VILA-13B | 40 | 40 | 40 | 5120 | 13824 | 32000 |

Sources: [llm/include/model.h:68-84](), [llm/include/model.h:5-63]()

## Model Architecture Implementations

Below is a diagram showing how the model implementations in TinyChatEngine relate to the corresponding model classes:

```mermaid
graph TD
    subgraph "Model Base Classes"
        MC["model_config"]
    end
    
    subgraph "Model Types"
        LLaMAModel["LLaMA Models"]
        OPTModel["OPT Models"]
        GPTBCModel["GPTBigCode Models"]
        MistralModel["Mistral Models"]
        VLModel["Vision-Language Models"]
    end
    
    subgraph "Attention Mechanisms"
        LLaMA_Attn["LlamaAttention"]
        OPT_Attn["OPTAttention"]
        GPTBC_Attn["GPTBigCodeAttention"]
        Mistral_Attn["MistralAttention"]
        VL_Attn["VLMAttention"]
    end
    
    subgraph "Generation Logic"
        LLaMAGen["LLaMAGenerate"]
        LLaMA3Gen["LLaMA3Generate"] 
        OPTGen["OPTGenerate"]
        GPTBCGen["GPTBigCodeGenerate"]
        MistralGen["MistralGenerate"]
        LLaVAGen["LLaVAGenerate"]
        VILAGen["VILAGenerate"]
    end
    
    MC --> LLaMAModel & OPTModel & GPTBCModel & MistralModel & VLModel
    
    LLaMAModel --> LLaMA_Attn
    OPTModel --> OPT_Attn
    GPTBCModel --> GPTBC_Attn
    MistralModel --> Mistral_Attn
    VLModel --> VL_Attn
    
    LLaMA_Attn --> LLaMAGen & LLaMA3Gen
    OPT_Attn --> OPTGen
    GPTBC_Attn --> GPTBCGen
    Mistral_Attn --> MistralGen
    VL_Attn --> LLaVAGen & VILAGen
```

Sources: [README.md:21-35]()

## Language Models (LLMs)

TinyChatEngine supports several families of language models, each with specific architectural characteristics:

### LLaMA Models

The TinyChatEngine supports several variants of LLaMA models:

1. **LLaMA-2 (7B/13B)**
   - Chat-optimized versions of LLaMA-2 models
   - Based on the decoder-only transformer architecture
   - Uses RMSNorm (epsilon: 1e-6)

2. **LLaMA-3 (8B)**
   - Latest LLaMA model version
   - Uses grouped-query attention (GQA) with 32 heads and 8 KV heads
   - Larger vocabulary size (128,256 tokens)
   - Uses RMSNorm (epsilon: 1e-5)

3. **CodeLLaMA (7B/13B)**
   - Specialized for code generation tasks
   - Slightly modified vocabulary size (32,016 tokens)
   - Uses RMSNorm (epsilon: 1e-5)

Sources: [llm/include/model.h:71-74](), [llm/include/model.h:83-83](), [README.md:100-111]()

### OPT Models

OPT (Open Pre-trained Transformer) models supported:

1. **OPT-125M**
   - Smallest OPT model (768 dimensions, 12 layers)
   - 50,272 vocabulary size

2. **OPT-1.3B**
   - Medium-sized OPT model (2048 dimensions, 24 layers)

3. **OPT-6.7B**
   - Largest supported OPT model (4096 dimensions, 32 layers)

Sources: [llm/include/model.h:68-70](), [README.md:476-498]()

### GPTBigCode Models

TinyChatEngine supports:

1. **StarCoder (15.5B)**
   - Largest supported model in the library (6144 dimensions)
   - Specialized for code generation
   - 48 attention heads with 40 layers
   - Vocabulary size of 49,152 tokens

Sources: [llm/include/model.h:75-75](), [README.md:412-426]()

### Mistral Models

TinyChatEngine supports:

1. **Mistral-7B-Instruct-v0.2**
   - Uses sliding window attention with efficient KV cache
   - Implements grouped-query attention (GQA)
   - 32 attention heads but only 8 KV heads
   - 32 layers with 4096 embedding dimension

Sources: [llm/include/model.h:82-82](), [README.md:348-362]()

## Vision-Language Models (VLMs)

TinyChatEngine also supports multimodal models that can process both images and text:

### LLaVA Models

1. **LLaVA-v1.5 (7B/13B)**
   - Uses CLIP ViT-Large for vision encoding
   - Based on LLaMA architecture for the language part
   - Vision encoder has 336x336 image size, 14x14 patch size
   - Projection dimension of 768 and multimodal projection dimension of 4096

Sources: [llm/include/model.h:76-77](), [llm/include/model.h:81-81](), [README.md:393-410]()

### VILA Models

1. **VILA (2.7B/7B/13B/1.5-8B)**
   - Enhanced vision-language model architecture
   - Uses CLIP ViT-Large vision encoder (same as LLaVA)
   - Matches corresponding LLaMA dimensions for the language part
   - Improved vision-language alignment capabilities

Sources: [llm/include/model.h:78-80](), [README.md:363-378]()

## Precision Formats and Quantization

TinyChatEngine supports multiple precision formats for efficient inference:

```mermaid
graph TD
    subgraph "Precision Formats"
        FP32["FP32 (Full Precision)"]
        INT8["INT8/QINT8 (SmoothQuant)"]
        INT4["INT4 (AWQ)"]
    end
    
    subgraph "Hardware Targets"
        x86["x86 CPUs (Intel/AMD)"]
        ARM["ARM CPUs (Apple M1/M2, RPi)"]
        CUDA["NVIDIA GPUs"]
        Metal["Apple Metal"]
    end
    
    FP32 --> x86 & ARM & CUDA & Metal
    INT8 --> x86 & ARM
    INT4 --> x86 & ARM & CUDA
    
    subgraph "Quantization Variants"
        QM_x86["QM_x86 (256-bit SIMD)"]
        QM_ARM["QM_ARM (128-bit SIMD)"]
        QM_CUDA["QM_CUDA (GPU)"]
        QM_METAL["QM_METAL (Metal)"]
    end
    
    x86 --- QM_x86
    ARM --- QM_ARM
    CUDA --- QM_CUDA
    Metal --- QM_METAL
```

Sources: [README.md:66-66](), [README.md:219-232](), [README.md:207-215]()

### Precision Support Matrix

The table below outlines the precision formats supported for different hardware targets:

| Precision | x86 (Intel/AMD) | ARM (Apple M1/M2 & RPi) | Nvidia GPU | Apple Metal |
|-----------|-----------------|--------------------------|------------|-------------|
| FP32      | ✅              | ✅                      |            | ✅          |
| W4A16     |                 |                          | ✅         |            |
| W4A32     | ✅              | ✅                      |            |            |
| W4A8      | ✅              | ✅                      |            |            |
| W8A8      | ✅              | ✅                      |            |            |

Sources: [README.md:207-215]()

## Model Zoo and Availability

TinyChatEngine provides a model zoo with pre-quantized models ready for deployment. These models can be downloaded using the provided scripts:

```bash
python tools/download_model.py --model <MODEL_ID> --QM <QUANTIZATION_METHOD>
```

Where:
- `<MODEL_ID>` is the model identifier (e.g., `LLaMA2_7B_chat_awq_int4`)
- `<QUANTIZATION_METHOD>` is the hardware-specific quantization (e.g., `QM_x86`, `QM_ARM`, `QM_CUDA`)

The model zoo includes multiple combinations of models and precision formats:

| Model Family | FP32 | INT8/QINT8 | INT4/AWQ |
|--------------|------|------------|----------|
| LLaMA-3      | ✅   |            | ✅      |
| LLaMA-2      | ✅   |            | ✅      |
| CodeLLaMA    | ✅   |            | ✅      |
| Mistral      | ✅   |            | ✅      |
| StarCoder    | ✅   |            | ✅      |
| OPT          | ✅   | ✅         | ✅      |
| LLaVA        | ✅   |            | ✅      |
| VILA         | ✅   |            | ✅      |

Sources: [README.md:235-516]()

## Hardware Compatibility

Different models and quantization techniques are optimized for specific hardware platforms:

1. **x86 CPUs (Intel/AMD)**
   - Optimized for 256-bit SIMD operations
   - All models support FP32 and INT4 (AWQ)
   - OPT models additionally support INT8 (SmoothQuant)

2. **ARM CPUs (Apple M1/M2, Raspberry Pi)**
   - Optimized for 128-bit SIMD operations
   - All models support FP32 and INT4 (AWQ)
   - OPT models additionally support INT8 (SmoothQuant)

3. **NVIDIA GPUs**
   - Optimized for CUDA operations
   - Select models support W4A16 quantization

4. **Apple Metal**
   - Support for Apple GPUs via Metal framework
   - Currently limited to specific models and precisions

Sources: [README.md:30-33](), [README.md:207-215](), [README.md:225-231]()

---

# Page: LLaMA Models

# LLaMA Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/src/nn_modules/cuda/LLaMA3Generate.cu](llm/src/nn_modules/cuda/LLaMA3Generate.cu)
- [llm/src/nn_modules/cuda/LLaMAGenerate.cu](llm/src/nn_modules/cuda/LLaMAGenerate.cu)
- [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc](llm/src/nn_modules/non_cuda/LLaMAGenerate.cc)

</details>



This page provides a detailed explanation of LLaMA and LLaMA3 models in TinyChatEngine, including their architecture, implementation details, and usage patterns. For information about other supported models like GPT variants or Mistral, see the respective pages: [GPT Models](#3.2) and [Mistral Models](#3.3).

## 1. Overview

LLaMA (Large Language Model Meta AI) models are a family of open-source language models developed by Meta AI that serve as foundational components in TinyChatEngine. These models are implemented as transformer-based decoders and are optimized for efficient inference on various hardware platforms.

TinyChatEngine supports both the original LLaMA models and the newer LLaMA3 models, each with specific implementations tailored for their architectural differences.

```mermaid
graph TD
    subgraph "Model Types"
        LLaMA["LLaMA Model Family"]
        LLaMA1["LLaMA/LLaMA2"]
        LLaMA3["LLaMA3"]
        LLaMA --> LLaMA1
        LLaMA --> LLaMA3
    end

    subgraph "Implementation Variants"
        Int4["Int4LlamaForCausalLM"]
        FP32["Fp32LlamaForCausalLM"]
    end
    
    subgraph "Hardware Targets"
        CPU["CPU Implementation"]
        GPU["CUDA Implementation"]
    end

    LLaMA1 --> Int4
    LLaMA1 --> FP32
    LLaMA3 --> Int4
    LLaMA3 --> FP32
    
    Int4 --> CPU
    Int4 --> GPU
    FP32 --> CPU
    FP32 --> GPU
    
    subgraph "Generation Functions"
        LLaMAGen["LLaMAGenerate()"]
        LLaMA3Gen["LLaMA3Generate()"]
    end
    
    LLaMA1 --> LLaMAGen
    LLaMA3 --> LLaMA3Gen
```

**Diagram: LLaMA Model Variants and Implementation Paths in TinyChatEngine**

Sources: [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc](), [llm/src/nn_modules/cuda/LLaMAGenerate.cu](), [llm/src/nn_modules/cuda/LLaMA3Generate.cu]()

## 2. LLaMA Model Architecture

The LLaMA models in TinyChatEngine follow the standard transformer decoder architecture with self-attention mechanisms and feed-forward networks. 

```mermaid
graph TD
    inputs["Input Tokens"] --> embed["Token Embeddings"]
    embed --> layers["Transformer Decoder Layers"]
    
    subgraph "Decoder Layer"
        ln1["LayerNorm"] --> attn["Self-Attention"]
        attn --> res1["Residual Connection"]
        res1 --> ln2["LayerNorm"]
        ln2 --> ffn["Feed-Forward Network"]
        ffn --> res2["Residual Connection"]
        
        subgraph "Self-Attention"
            qkv["QKV Projection"] --> qmat["Query Matrix"]
            qkv --> kmat["Key Matrix"]
            qkv --> vmat["Value Matrix"]
            qmat & kmat --> qkprod["QK Product"]
            qkprod --> softmax["Softmax"]
            softmax & vmat --> attnout["Attention Output"]
        end
    end
    
    layers --> lnout["Final LayerNorm"]
    lnout --> lmhead["LM Head"]
    lmhead --> logits["Output Logits"]
```

**Diagram: LLaMA Model Architecture**

Sources: [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:64-101](), [llm/src/nn_modules/cuda/LLaMAGenerate.cu:74-112]()

### 2.1 Implementation Variants

TinyChatEngine provides two main implementation variants for LLaMA models:

1. **INT4 Quantized** (`Int4LlamaForCausalLM`): 4-bit quantized implementation for memory efficiency
2. **FP32 Full Precision** (`Fp32LlamaForCausalLM`): 32-bit floating-point implementation for maximum accuracy

Both variants are available for CPU (non-CUDA) and GPU (CUDA) platforms, with optimized kernels for each target architecture.

## 3. Text Generation Process

The generation process in LLaMA models follows a standard autoregressive approach, implemented in the `LLaMAGenerate` and `LLaMA3Generate` functions.

```mermaid
sequenceDiagram
    participant Input as "User Input"
    participant Tokenizer as "LLaMA Tokenizer"
    participant Model as "LLaMA Model"
    participant Sampler as "Token Sampler"
    participant Output as "Generated Text"
    
    Input->>Tokenizer: raw text
    Tokenizer->>Model: input_ids
    
    loop Generation Loop
        Model->>Model: forward(input_ids, past_kv)
        Model->>Sampler: logits
        
        Sampler->>Sampler: Apply sampling strategy<br>(temp, top_k, top_p)
        Sampler->>Model: next_token_id
        
        Model->>Tokenizer: next_token_id
        Tokenizer->>Output: decoded token
        
        Model->>Model: Update KV cache
        
        alt Not EOS
            Model->>Model: Continue generation
        else EOS or max length
            Model->>Output: Complete response
        end
    end
```

**Diagram: LLaMA Text Generation Process**

Sources: [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:18-259](), [llm/src/nn_modules/cuda/LLaMAGenerate.cu:24-268](), [llm/src/nn_modules/cuda/LLaMA3Generate.cu:40-281]()

### 3.1 Generation Parameters

The generation process is controlled by several parameters specified in the `opt_params` structure:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `temp` | Temperature for controlling randomness | 0.8 |
| `top_k` | Keep only top k tokens with highest probability | 40 |
| `top_p` | Keep top tokens with cumulative probability >= top_p | 0.95 |
| `repeat_penalty` | Penalty for repeating tokens | 1.1 |
| `n_predict` | Maximum number of tokens to generate | 128 |
| `n_ctx` | Context window size | 512 |

These parameters allow fine-tuning the generation process for different use cases, balancing between deterministic outputs and creative diversity.

Sources: [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:104-118](), [llm/src/nn_modules/cuda/LLaMAGenerate.cu:116-129]()

## 4. LLaMA vs LLaMA3

TinyChatEngine supports both original LLaMA (including LLaMA2) and the newer LLaMA3 models. While the core architecture remains similar, there are several key differences in their implementation:

### 4.1 Tokenization Differences

```mermaid
graph TB
    subgraph "LLaMA Tokenizer"
        llamaInput["Input Text"] --> llamaTokenize["llama_tokenize()"]
        llamaTokenize --> llamaTokens["Token IDs"]
        llamaTokens --> lookupToken["llama_id_to_token()"]
        lookupToken --> decodedText["Decoded Text"]
    end
    
    subgraph "LLaMA3 Tokenizer"
        llama3Input["Input Text"] --> buildTokenizer["build_tokenizer()"]
        buildTokenizer --> encode["encode()"]
        encode --> llama3Tokens["Token IDs"]
        llama3Tokens --> decode["decode()"]
        decode --> decodedText3["Decoded Text"]
    end
    
    llamaSpecial["Special Tokens:<br>EOS=2, BOS=1"] --> llamaTokenize
    llama3Special["Special Tokens:<br>EOS=128001, BOS=128000"] --> encode
```

**Diagram: Tokenization Differences Between LLaMA and LLaMA3**

Sources: [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:27-35](), [llm/src/nn_modules/cuda/LLaMA3Generate.cu:46-58](), [llm/src/nn_modules/cuda/LLaMA3Generate.cu:285-481]()

### 4.2 Implementation Differences

The key implementation differences include:

1. **Tokenization**:
   - LLaMA uses the `llama_tokenize` function
   - LLaMA3 implements a custom BPE tokenizer with byte fallback mechanism

2. **Special Token IDs**:
   - LLaMA: EOS=2, BOS=1
   - LLaMA3: EOS=128001, BOS=128000

3. **Generation Control**:
   - LLaMA detects end of generation using tokens `##`
   - LLaMA3 detects end of generation using tokens "Human" (ID=35075) or EOT (ID=128009)

## 5. Usage in TinyChatEngine

### 5.1 Model Loading and Inference

LLaMA models can be loaded into TinyChatEngine and used for inference through the following process:

```mermaid
flowchart LR
    download["Download Model"] --> modelPath["Model Path"]
    vocabPath["Vocabulary Path"] --> tokenizer["Tokenizer"]
    
    modelPath --> modelPtr["Model Pointer<br>(Int4LlamaForCausalLM or<br>Fp32LlamaForCausalLM)"]
    
    modelPtr & tokenizer & params["Generation Parameters"] --> generate["LLaMAGenerate() or<br>LLaMA3Generate()"]
    
    input["User Input"] --> generate
    generate --> output["Generated Response"]
```

**Diagram: LLaMA Model Loading and Inference Flow**

Sources: [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:18-25](), [llm/src/nn_modules/cuda/LLaMA3Generate.cu:40-47]()

### 5.2 Voice Chat Integration

TinyChatEngine provides voice chat capability with LLaMA models through text-to-speech integration:

1. Text is generated token by token
2. When a complete sentence is detected (by punctuation), it's sent to the text-to-speech engine
3. This allows for a more natural conversational experience with incremental sentence output

For more details on voice chat functionality, see [Voice Chat](#5.2).

Sources: [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:192-239](), [llm/src/nn_modules/cuda/LLaMAGenerate.cu:198-248](), [llm/src/nn_modules/cuda/LLaMA3Generate.cu:208-259]()

## 6. Performance Considerations

The performance of LLaMA models in TinyChatEngine varies depending on several factors:

1. **Precision Format**:
   - INT4 quantized models offer better performance and memory efficiency
   - FP32 models provide maximum accuracy but require more memory and computation

2. **Hardware Target**:
   - CUDA (GPU) implementations offer significantly faster inference
   - CPU implementations are available for systems without dedicated GPUs

3. **Model Size**:
   - Smaller models (e.g., 7B parameters) are faster but less capable
   - Larger models (e.g., 70B parameters) provide better results but require more resources

4. **KV Cache**:
   - TinyChatEngine optimizes inference by maintaining a key-value cache (`past_keys` and `past_values`)
   - This avoids redundant computation for previously processed tokens

For detailed performance optimization information, see [Performance Optimizations](#7).

Sources: [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:52-112](), [llm/src/nn_modules/cuda/LLaMAGenerate.cu:58-112]()

---

# Page: GPT Models

# GPT Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/src/GPTBigCodeGenerate.cc](llm/src/GPTBigCodeGenerate.cc)
- [llm/src/nn_modules/Fp32GPTBigCodeAttention.cc](llm/src/nn_modules/Fp32GPTBigCodeAttention.cc)
- [llm/src/nn_modules/Fp32GPTBigCodeDecoder.cc](llm/src/nn_modules/Fp32GPTBigCodeDecoder.cc)
- [llm/src/nn_modules/Int4GPTBigCodeDecoder.cc](llm/src/nn_modules/Int4GPTBigCodeDecoder.cc)

</details>



This page provides a detailed explanation of the GPT-derived models supported by TinyChatEngine, with a primary focus on GPTBigCode. For information about other language models, see [LLaMA Models](#3.1) or [Mistral Models](#3.3). For multimodal models, see [Vision-Language Models](#3.4).

## 1. GPTBigCode Overview

GPTBigCode is a family of language models specialized for code generation and understanding tasks. TinyChatEngine implements optimized versions of these models for on-device inference, supporting both full precision (FP32) and quantized (INT4) variants.

### Key Characteristics

- Based on the GPT architecture with decoder-only Transformer structure
- Specialized for code generation across multiple programming languages
- Supports causal attention masking for autoregressive generation
- Implements key-value caching for efficient inference

Sources: [llm/src/GPTBigCodeGenerate.cc:1-183]()

## 2. Model Architecture

### High-Level Architecture

```mermaid
graph TD
    Input["Input Tokens"] --> Embeddings["Token + Position Embeddings"]
    Embeddings --> DecoderStack["Decoder Layer Stack"]
    DecoderStack --> LayerNorm["Final Layer Norm"]
    LayerNorm --> LMHead["Language Model Head"]
    LMHead --> Output["Output Logits"]
    
    subgraph "Decoder Layer"
        LN1["LayerNorm 1"] --> Attention["Self-Attention"]
        Attention --> AddNorm1["Residual Connection"]
        AddNorm1 --> LN2["LayerNorm 2"]
        LN2 --> MLP["MLP Block"]
        MLP --> AddNorm2["Residual Connection"]
    end
```

Sources: [llm/src/nn_modules/Fp32GPTBigCodeDecoder.cc:41-79](), [llm/src/nn_modules/Int4GPTBigCodeDecoder.cc:41-78]()

### Embeddings and Positional Encoding

GPTBigCode uses two separate embedding matrices:
- `wte`: Token embeddings that convert input tokens to vectors
- `wpe`: Position embeddings that encode sequence position information

These embeddings are added together before being processed by the decoder layers.

Sources: [llm/src/nn_modules/Fp32GPTBigCodeDecoder.cc:55-60](), [llm/src/nn_modules/Int4GPTBigCodeDecoder.cc:55-60]()

### Attention Mechanism

```mermaid
graph TD
    Hidden["Hidden States"] --> QKVProj["c_attn (QKV Projection)"]
    QKVProj --> ShapeQKV["Shape QKV"]
    ShapeQKV --> Q["Query"]
    ShapeQKV --> K["Key"]
    ShapeQKV --> V["Value"]
    
    K --> |"Past Keys"| KVCache["Key-Value Cache"]
    V --> |"Past Values"| KVCache
    
    Q & K --> QKBMM["QK Batch Matrix Multiplication"]
    QKBMM --> Scale["Scale"]
    Scale --> Mask["Add Attention Mask"]
    Mask --> Softmax["Softmax"]
    Softmax & V --> PVBMM["PV Batch Matrix Multiplication"]
    PVBMM --> Unshape["Unshape"]
    Unshape --> OutProj["c_proj (Output Projection)"]
    OutProj --> Out["Attention Output"]
```

The attention mechanism in GPTBigCode has several key components:

1. **Fused QKV Projection**: A single linear layer (`c_attn`) projects hidden states to query, key, and value vectors
2. **Key-Value Caching**: Stores past keys and values to avoid recomputation during autoregressive generation
3. **Multi-head Attention**: Performs attention operations in parallel across multiple heads
4. **Causal Masking**: Prevents attending to future tokens during training and inference

Sources: [llm/src/nn_modules/Fp32GPTBigCodeAttention.cc:64-98](), [llm/src/nn_modules/Fp32GPTBigCodeAttention.cc:174-286]()

## 3. Implementation Details

TinyChatEngine implements GPTBigCode in two precision formats:

### 3.1 FP32 Implementation

The full precision implementation uses 32-bit floating point operations throughout the model:

- `Fp32GPTBigCodeAttention`: Implements the attention mechanism
- `Fp32GPTBigCodeDecoder`: Implements the full decoder with embedding lookup
- `Fp32GPTBigCodeDecoderLayer`: Implements a single decoder layer

Key components of the FP32 implementation:
- Matrix operations use float arrays with aligned memory allocation
- Batch matrix multiplication (BMM) for attention operations
- Layer normalization implemented with float operations

Sources: [llm/src/nn_modules/Fp32GPTBigCodeAttention.cc:1-286](), [llm/src/nn_modules/Fp32GPTBigCodeDecoder.cc:1-157]()

### 3.2 INT4 Implementation

The quantized implementation uses 4-bit integer operations for weight matrices:

- `Int4GPTBigCodeAttention`: Quantized implementation of the attention mechanism
- `Int4GPTBigCodeDecoder`: Quantized implementation of the full decoder

The INT4 implementation offers significant memory reduction and performance improvements while maintaining acceptable accuracy. It uses the same overall architecture but with quantized matrix operations.

Sources: [llm/src/nn_modules/Int4GPTBigCodeDecoder.cc:1-160]()

## 4. Text Generation Process

```mermaid
flowchart TD
    Input["Input Text"] --> Tokenize["Tokenize Input"]
    Tokenize --> InitialForward["Initial Model Forward Pass"]
    InitialForward --> GenerationLoop["Generation Loop"]
    
    subgraph "Generation Loop"
        Logits["Get Logits"] --> Penalties["Apply Repetition Penalties"]
        Penalties --> SamplingStrategies["Apply Sampling Strategies"]
        SamplingStrategies --> NextToken["Sample Next Token"]
        NextToken --> TokenizeNew["Add Token to Sequence"]
        TokenizeNew --> StopCheck["Check Stop Condition"]
        StopCheck --> |"Continue"| Logits
        StopCheck --> |"Stop"| End["End Generation"]
    end
    
    subgraph "Sampling Strategies"
        Temperature["Temperature Sampling"]
        TopK["Top-K Sampling"]
        TopP["Top-P (Nucleus) Sampling"]
        TailFree["Tail Free Sampling"]
        Typical["Typical Sampling"]
        Mirostat["Mirostat Sampling"]
    end
```

The GPTBigCodeGenerate function implements text generation with the following steps:

1. **Tokenization**: Convert input text to token IDs using the StarCoder tokenizer
2. **Initial Processing**: Process the entire prompt with the model
3. **Autoregressive Generation**: Generate tokens one by one
4. **Sampling**: Apply various sampling strategies based on configuration:
   - Temperature sampling
   - Top-K sampling
   - Top-P (nucleus) sampling
   - Tail-free sampling
   - Typical sampling
   - Mirostat sampling
5. **Repetition Penalties**: Apply penalties to discourage repetition

Sources: [llm/src/GPTBigCodeGenerate.cc:11-183]()

## 5. Model Configuration

GPTBigCode models in TinyChatEngine can be configured with various parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `n_ctx` | Maximum context length | 2048 |
| `temp` | Temperature for sampling | 0.8 |
| `top_k` | Number of highest probability tokens to keep | 40 |
| `top_p` | Cumulative probability threshold | 0.95 |
| `repeat_penalty` | Penalty for repeating tokens | 1.1 |
| `presence_penalty` | Penalty for token presence | 0.0 |
| `frequency_penalty` | Penalty for token frequency | 0.0 |
| `tfs_z` | Parameter for Tail Free Sampling | 1.0 |
| `typical_p` | Parameter for Typical Sampling | 1.0 |
| `mirostat` | Mirostat sampling algorithm version | 0 |

Sources: [llm/src/GPTBigCodeGenerate.cc:97-111]()

## 6. Memory Management

Memory in GPTBigCode implementation is managed with aligned memory allocation for efficient computation:

- Static memory buffers for attention operations
- Key-value caches to store past computed values
- Structured memory allocation for embedding matrices
- Quantized weights for INT4 implementation to reduce memory footprint

Sources: [llm/src/nn_modules/Fp32GPTBigCodeAttention.cc:10-62]()

## 7. Integration with TinyChatEngine

GPTBigCode integrates with the broader TinyChatEngine ecosystem:

- Uses the common matrix operations defined in the kernel layer
- Implements the generation interface consistent with other model types
- Supports the same sampling strategies as other models
- Can be quantized using the common quantization tools

For more information about the generation mechanism and sampling strategies, see [Generation Mechanism](#6) and [Sampling Strategies](#6.2).

---

# Page: Mistral Models

# Mistral Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/mistral](llm/mistral)
- [llm/src/nn_modules/cuda/MistralGenerate.cu](llm/src/nn_modules/cuda/MistralGenerate.cu)
- [llm/src/nn_modules/non_cuda/MistralGenerate.cc](llm/src/nn_modules/non_cuda/MistralGenerate.cc)
- [llm/src/ops/Gelu.cc](llm/src/ops/Gelu.cc)
- [llm/tools/mistral_exporter.py](llm/tools/mistral_exporter.py)
- [llm/voice_mistral](llm/voice_mistral)

</details>



## Introduction

This document provides detailed information about the Mistral language models as implemented in TinyChatEngine. Mistral models are a family of powerful transformer-based language models that offer strong performance while being optimized for efficient inference. TinyChatEngine provides specialized implementation for Mistral models with support for both full precision (FP32) and quantized (INT4) versions across various hardware platforms.

For information about other model architectures available in TinyChatEngine, see [LLaMA Models](#3.1), [GPT Models](#3.2), or [Vision-Language Models](#3.4).

Sources: [llm/tools/mistral_exporter.py:1-3]()

## Model Architecture

Mistral's architecture follows the decoder-only transformer design with several optimizations. The standard Mistral-7B model includes the following specifications:

- Hidden dimension: 4096
- 32 attention heads 
- 8 key-value heads (grouped-query attention)
- Head dimension: 128 (4096 ÷ 32)
- Sliding Window Attention (default window size: 4096 tokens)
- RMSNorm for layer normalization
- SwiGLU activation function in MLP blocks

### Architecture Diagram

```mermaid
graph TD
    subgraph "Mistral Model Architecture"
        Input["Input Tokens"] --> Embed["Token Embeddings"]
        Embed --> Decoder["Decoder Layers"]
        Decoder --> Norm["Final RMSNorm"]
        Norm --> LMHead["LM Head"]
        LMHead --> Output["Output Logits"]
        
        subgraph "Decoder Layer"
            InLN["Input RMSNorm"] --> SelfAttn["Self Attention"]
            SelfAttn --> ResConn1["Residual Connection"]
            ResConn1 --> PostLN["Post Attention RMSNorm"]
            PostLN --> MLP["MLP (SwiGLU)"]
            MLP --> ResConn2["Residual Connection"]
        end
        
        subgraph "Self Attention"
            Q["Q Projection (32 heads)"] 
            K["K Projection (8 KV heads)"]
            V["V Projection (8 KV heads)"]
            RotPE["Rotary Position Embedding"]
            QK["QK Attention (dim=128)"]
            Soft["Softmax"]
            AV["Attention * Values"]
            O["Output Projection"]
            
            Q & K & V
            Q --> RotPE
            K --> RotPE
            RotPE --> QK
            QK --> Soft
            Soft & V --> AV
            AV --> O
        end
        
        subgraph "MLP (SwiGLU)"
            GateProj["Gate Projection"]
            UpProj["Up Projection"]
            SiLU["SiLU Activation"]
            DownProj["Down Projection"]
            
            GateProj --> SiLU
            SiLU & UpProj --> Mul["Multiplication"]
            Mul --> DownProj
        end
    end
```

Sources: [llm/tools/mistral_exporter.py:18-23](), [llm/tools/mistral_exporter.py:51-56](), [llm/tools/mistral_exporter.py:58-69]()

## Implementation Details

### Grouped-Query Attention

A key architectural feature of Mistral models is Grouped-Query Attention (GQA), which reduces computational overhead compared to vanilla multi-head attention. In Mistral-7B:

- 32 query heads share 8 key-value heads (ratio 4:1)
- This significantly reduces memory usage and improves inference speed
- Each key-value head is shared by 4 query heads

```mermaid
graph LR
    subgraph "Mistral GQA Implementation"
        Q1["Query Head 1"] --> KV1["Key-Value Head 1"]
        Q2["Query Head 2"] --> KV1
        Q3["Query Head 3"] --> KV1
        Q4["Query Head 4"] --> KV1
        
        Q5["Query Head 5"] --> KV2["Key-Value Head 2"]
        Q6["Query Head 6"] --> KV2
        Q7["Query Head 7"] --> KV2
        Q8["Query Head 8"] --> KV2
        
        QN["..."] --- KVN["..."]
        
        Q29["Query Head 29"] --> KV8["Key-Value Head 8"]
        Q30["Query Head 30"] --> KV8
        Q31["Query Head 31"] --> KV8
        Q32["Query Head 32"] --> KV8
    end
```

Sources: [llm/tools/mistral_exporter.py:18-21](), [llm/tools/mistral_exporter.py:117-129]()

### Layer Normalization

Mistral uses RMSNorm (Root Mean Square Normalization) instead of the traditional LayerNorm:

- More computationally efficient than standard LayerNorm
- Only normalizes by the root mean square, without centering the mean
- Helps maintain stability during training and inference

The code exports these normalization layers separately for:
- Input layer normalization (`input_layernorm`)
- Post-attention layer normalization (`post_attention_layernorm`)
- Final normalization (`norm`)

Sources: [llm/tools/mistral_exporter.py:51-55](), [llm/tools/mistral_exporter.py:62-66]()

### MLP Structure (SwiGLU)

The feed-forward network in each transformer block uses SwiGLU activation:

- Split into three projection layers:
  - `gate_proj`: Projects to an intermediate dimension and applies SiLU activation
  - `up_proj`: Projects to an intermediate dimension
  - `down_proj`: Projects back to the model dimension

- The outputs of `gate_proj` (after SiLU) and `up_proj` are multiplied element-wise
- The result is projected back using `down_proj`

This structure provides better performance than standard ReLU-based MLPs.

Sources: [llm/tools/mistral_exporter.py:67-69]()

## Exporting Mistral Models

TinyChatEngine provides a dedicated exporter tool for converting Mistral models from PyTorch/Hugging Face format to the TinyChatEngine binary format.

### Export Workflow

```mermaid
flowchart LR
    subgraph "Mistral Model Export Process"
        HF["HuggingFace Mistral Model"] --> Exporter["mistral_exporter.py"]
        Exporter --> TCE["TinyChatEngine Binary Format"]
        
        subgraph "Exported Components"
            Embed["embed_tokens/weight.bin"]
            RMSNorm["norm/weight.bin"]
            Layers["layer{0-31}/..."]
            LMHead["lm_head.bin"]
        end
        
        subgraph "Layer Components"
            Attn["self_attn/..."]
            LayerNorm1["input_layernorm/weight.bin"]
            LayerNorm2["post_attention_layernorm/weight.bin"]
            Gate["gate_proj/weight.bin"]
            Up["up_proj/weight.bin"]
            Down["down_proj/weight.bin"]
        end
        
        TCE --> Embed & RMSNorm & Layers & LMHead
        Layers --> Attn & LayerNorm1 & LayerNorm2 & Gate & Up & Down
    end
```

### Usage

The exporter can be used with the following command:

```bash
python tools/mistral_exporter.py --model models/mistral-7b-v0.2 --output models/Mistral_7B
```

Or to export directly from Hugging Face:

```bash
python tools/mistral_exporter.py --hf_path mistralai/Mistral-7B-v0.1 --output models/Mistral_7B
```

The exporter converts each component of the model into separate binary files, preserving the structure necessary for TinyChatEngine's inference.

Sources: [llm/tools/mistral_exporter.py:1-8](), [llm/tools/mistral_exporter.py:133-169]()

## Generation Process

The generation process for Mistral models is implemented in `MistralGenerate` functions, with specialized versions for CUDA and non-CUDA environments.

### Generation Workflow

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "LLaMA Tokenizer"
    participant Model as "Mistral Model"
    participant Cache as "KV Cache"
    participant Sampler as "Token Sampler"
    
    User->>Tokenizer: Input text
    Tokenizer->>Model: Tokenized input
    Model->>Model: Forward pass through layers
    Model->>Cache: Store keys and values
    Model->>Sampler: Output logits for last token
    
    Note over Sampler: Apply repetition penalty
    Note over Sampler: Apply sampling strategies (temperature, top-k, top-p)
    
    Sampler->>User: Generated token
    
    loop Until EOS or max tokens
        Tokenizer->>Model: Next token
        Model->>Cache: Retrieve past keys & values
        Model->>Model: Forward pass with KV cache
        Model->>Cache: Update KV cache
        Model->>Sampler: Output logits
        
        Note over Sampler: Apply penalties & sampling
        
        Sampler->>User: Generated token
    end
```

### Token Sampling

TinyChatEngine supports multiple sampling strategies for Mistral models:

| Sampling Method | Description | Implementation |
|-----------------|-------------|----------------|
| Greedy | Always selects the most probable token | `sample_token_greedy` |
| Temperature | Adjusts the probability distribution | `sample_temperature` |
| Top-K | Restricts sampling to K most likely tokens | `sample_top_k` |
| Top-P (Nucleus) | Samples from the smallest set of tokens with cumulative probability ≥ P | `sample_top_p` |
| Tail Free | Reduces impact of low-probability tokens | `sample_tail_free` |
| Typical | Focuses on tokens with typical prediction probability | `sample_typical` |
| Mirostat | Adaptive algorithm to maintain a target surprise value | `sample_token_mirostat` |

Sources: [llm/src/nn_modules/non_cuda/MistralGenerate.cc:130-153](), [llm/src/nn_modules/cuda/MistralGenerate.cu:130-153]()

### Voice Chat Integration

Mistral models in TinyChatEngine include built-in voice chat capabilities:

- The generated text can be spoken using system TTS
- Text is processed before speaking (quotes, hashtags, and dashes are removed)
- Speech is performed sentence-by-sentence in a background thread
- Punctuation detection is used to determine sentence boundaries

```
if (voicechat) {
    // Clean up text for speech
    // Detect sentence boundaries using punctuation
    // Speak completed sentences in background thread
}
```

Sources: [llm/src/nn_modules/non_cuda/MistralGenerate.cc:179-223](), [llm/src/nn_modules/cuda/MistralGenerate.cu:179-223]()

## Usage Examples

### Text Chat

To run a Mistral model in text chat mode:

```bash
./chat Mistral_7B INT4 5 0
```

Where:
- `Mistral_7B` is the model directory
- `INT4` is the quantization format
- `5` is the temperature (in tenths, so this equals 0.5)
- `0` is the top-p value

Sources: [llm/mistral:1-2]()

### Voice Chat

To run a Mistral model in voice chat mode:

```bash
./chat -v Mistral_7B INT4 5 0
```

The `-v` flag enables voice mode, which allows spoken interaction with the model.

Sources: [llm/voice_mistral:1-2]()

## Hardware Optimization

Mistral models in TinyChatEngine support multiple hardware targets:

- CPU-based inference (x86, ARM)
- CUDA-accelerated inference for NVIDIA GPUs

Both FP32 (full precision) and INT4 (4-bit quantized) versions are available, with INT4 offering significant speed and memory improvements with minimal accuracy loss.

Sources: [llm/src/nn_modules/cuda/MistralGenerate.cu:47-52](), [llm/src/nn_modules/non_cuda/MistralGenerate.cc:46-47]()

---

# Page: Vision-Language Models

# Vision-Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/src/nn_modules/cuda/LLaVAGenerate.cu](llm/src/nn_modules/cuda/LLaVAGenerate.cu)
- [llm/tools/llama_exporter.py](llm/tools/llama_exporter.py)
- [llm/tools/vila_exporter.py](llm/tools/vila_exporter.py)
- [llm/vila_2.7b](llm/vila_2.7b)

</details>



This page details the architecture, implementation, and usage of Vision-Language Models (VLMs) in TinyChatEngine. VLMs extend language models with the ability to understand and reason about visual content, enabling multimodal conversations that combine both text and images. For text-only models, see [LLaMA Models](#3.1), [GPT Models](#3.2), and [Mistral Models](#3.3).

## Overview

TinyChatEngine supports the following vision-language models:

| Model | Sizes | Description |
|-------|-------|-------------|
| LLaVA | 7B, 13B | Large Language and Vision Assistant - combines CLIP vision encoder with LLaMA for multimodal understanding |
| VILA | 2.7B, 7B, 13B | Vision-Language Assistant - extends LLaVA with improved multimodal capabilities and additional training data |

Both models are implemented using a similar architecture that combines a CLIP Vision Transformer for image understanding with an LLaMA-based language model for text generation.

Sources: [llm/tools/vila_exporter.py:132-166](), [llm/src/nn_modules/cuda/LLaVAGenerate.cu:15-27]()

## Architecture

Vision-Language Models combine vision and language understanding through a specialized architecture:

**Vision-Language Model Architecture**
```mermaid
flowchart TD
    subgraph "Inputs"
        I1["Image Input"] 
        I2["Text Input"]
    end

    subgraph "Vision Pathway"
        I1 --> PREP["Image Preprocessing"]
        PREP --> CLIP["CLIP Vision Transformer"]
        CLIP --> IMG_EMB["Image Embeddings"]
    end

    subgraph "Language Pathway"
        I2 --> TOK["Tokenization"]
        TOK --> TXT_EMB["Text Embeddings"]
    end

    subgraph "Multimodal Integration"
        IMG_EMB --> MMPROJ["MultiModal Projector"]
        MMPROJ --> COMB["Combined Embeddings"]
        TXT_EMB --> COMB
    end

    subgraph "Language Generation"
        COMB --> DEC["LLaMA Decoder"]
        DEC --> OUT["Generated Text"]
    end
```

Sources: [llm/src/nn_modules/cuda/LLaVAGenerate.cu:69-181](), [llm/tools/vila_exporter.py:38-45]()

### Key Components

1. **CLIP Vision Transformer**: Processes images to extract visual features
2. **MultiModal Projector**: Aligns the visual features with the text embedding space
3. **LLaMA Decoder**: Processes the combined embeddings to generate textual output

The image is processed through the CLIP Vision Transformer to obtain embeddings, which are then projected into the language model's embedding space. These projected embeddings are prepended to the text embeddings, allowing the language model to reason about both visual and textual information.

Sources: [llm/src/nn_modules/cuda/LLaVAGenerate.cu:130-140](), [llm/src/nn_modules/cuda/LLaVAGenerate.cu:166-171]()

## Image Processing Pipeline

TinyChatEngine's image processing workflow for VLMs:

**Image Processing Workflow**
```mermaid
flowchart LR
    IMG["Image File"] --> LOAD["load_image()"]
    LOAD --> BYTES["Image Bytes"]
    BYTES --> PREPROC["clip_image_preprocess()"]
    
    subgraph "Preprocessing Steps"
        PREPROC --> PAD["Pad to Square"]
        PAD --> RESIZE["Resize to 336x336"]
        RESIZE --> NORM["Normalize"]
    end
    
    NORM --> CLIP_FWD["CLIP Forward Pass"]
    CLIP_FWD --> EMB["Image Embeddings\n(576 x 4096)"]
```

The image processing pipeline includes:

1. Loading the image using `stb_image` library
2. Padding the image to a square shape with a background color (RGB: 122, 116, 104)
3. Resizing to 336×336 pixels (the CLIP model's input size)
4. Normalizing pixel values using mean and standard deviation
5. Passing the preprocessed image through the CLIP Vision Transformer to get embeddings

Sources: [llm/src/nn_modules/cuda/LLaVAGenerate.cu:353-364](), [llm/src/nn_modules/cuda/LLaVAGenerate.cu:485-505](), [llm/src/nn_modules/cuda/LLaVAGenerate.cu:508-605]()

## Model Implementation

TinyChatEngine implements VLMs with support for both INT4 and FP32 precision:

**Model Implementation Structure**
```mermaid
graph TD
    subgraph "Model Types"
        LLAVA_INT4["LLaVA_INT4"]
        LLAVA_FP32["LLaVA_FP32"]
        VILA_INT4["VILA_INT4"]
        VILA_FP32["VILA_FP32"]
    end
    
    subgraph "Implementation Classes"
        INT4LLM["Int4LlamaForCausalLM"]
        FP32LLM["Fp32LlamaForCausalLM"]
        CLIPVIT["Fp32CLIPVisionTransformer"]
    end
    
    subgraph "Generation Process"
        LOAD_IMG["Load Image"]
        PROC_IMG["Process Image"]
        GET_EMB["Get Image Embeddings"]
        COMB["Combine with Text"]
        INFER["Run Inference"]
        GEN["Generate Tokens"]
    end
    
    LLAVA_INT4 & VILA_INT4 --> INT4LLM
    LLAVA_FP32 & VILA_FP32 --> FP32LLM
    LLAVA_INT4 & LLAVA_FP32 & VILA_INT4 & VILA_FP32 --> CLIPVIT
    
    INT4LLM & FP32LLM & CLIPVIT --> LOAD_IMG
    LOAD_IMG --> PROC_IMG
    PROC_IMG --> GET_EMB
    GET_EMB --> COMB
    COMB --> INFER
    INFER --> GEN
```

The key difference between LLaVA and VILA implementations is in the structure of the multimodal projector and the trained model weights. The underlying architecture remains similar.

Sources: [llm/src/nn_modules/cuda/LLaVAGenerate.cu:69-181](), [llm/src/nn_modules/cuda/LLaVAGenerate.cu:121-181]()

## Model Export Process

To use LLaVA or VILA models with TinyChatEngine, you need to export them from their PyTorch format:

**Model Export Workflow**
```mermaid
flowchart TD
    PyTorch["PyTorch Model"] --> EXPORT["vila_exporter.py"]
    
    subgraph "Export Components"
        EXP1["Export LM Head"]
        EXP2["Export Embed Tokens"]
        EXP3["Export Layers"]
        EXP4["Export MM Projector"]
    end
    
    EXPORT --> EXP1 & EXP2 & EXP3 & EXP4
    
    EXP1 & EXP2 & EXP3 & EXP4 --> BIN["Binary Model Files"]
    
    BIN --> LOAD["Load in TinyChatEngine"]
```

The export process handles:

1. Language model components (similar to LLaMA export)
2. MultiModal projector weights
3. Conversion to TinyChatEngine's binary format

Command-line usage:
```
python tools/vila_exporter.py --model models/vila-7b --output models/VILA_7B
```

Sources: [llm/tools/vila_exporter.py:1-190](), [llm/tools/vila_exporter.py:130-186](), [llm/tools/vila_exporter.py:38-45]()

## Using Vision-Language Models

TinyChatEngine provides a simple interface for using VLMs:

### Example Usage:

```bash
./chat VILA_7B INT4 5 path/to/image.jpg
```

This command:
1. Loads the VILA 7B model in INT4 precision
2. Uses a temperature of 0.5 for generation
3. Processes the image at the specified path

For simpler usage, you can use the provided `vila_2.7b` script:

```bash
./vila_2.7b path/to/image.jpg
```

Sources: [llm/vila_2.7b:1-8]()

### Internal Generation Flow

The `LLaVAGenerate` function implements multimodal generation with the following steps:

1. Tokenize the text input
2. Process the image and extract embeddings using CLIP
3. Combine image and text embeddings
4. Run the language model's forward pass
5. Generate text tokens using standard sampling techniques
6. Return the generated text

The function also supports interactive mode and voice chat functionality.

Sources: [llm/src/nn_modules/cuda/LLaVAGenerate.cu:69-345]()

## Performance Considerations

When using Vision-Language Models in TinyChatEngine, consider:

1. **Memory Usage**: VLMs require additional memory for the CLIP model and image processing.
2. **Inference Speed**: The image processing step adds overhead to the generation process.
3. **Quantization**: INT4 models offer faster inference with lower memory usage compared to FP32 models.
4. **Image Size**: Larger images require more preprocessing time but may provide better visual understanding.

For optimal performance on resource-constrained devices, the INT4 quantized models are recommended.

Sources: [llm/src/nn_modules/cuda/LLaVAGenerate.cu:121-152](), [llm/src/nn_modules/cuda/LLaVAGenerate.cu:158-180]()

---

# Page: Model Quantization

# Model Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llm/tools/model_quantizer.py](llm/tools/model_quantizer.py)

</details>



This document outlines the model quantization techniques and strategies implemented in TinyChatEngine. Quantization is a crucial component that enables efficient deployment of large language models (LLMs) and visual language models (VLMs) on edge devices by reducing memory footprint and computational requirements while maintaining acceptable inference quality.

For information about exporting models from PyTorch to TinyChatEngine's binary format, see [Exporting Models](#4.1).

## 1. Quantization Overview

TinyChatEngine employs advanced quantization techniques to compress models for efficient on-device inference. The primary quantization strategies used are SmoothQuant and AWQ (Activation-aware Weight Quantization), which enable significant model compression with minimal accuracy loss.

```mermaid
flowchart TD
    subgraph "Quantization Techniques"
        SQ["SmoothQuant"]
        AWQ["Activation-aware Weight Quantization"]
    end
    
    subgraph "Precision Formats"
        FP32["FP32 (Full Precision)"]
        INT8["INT8/QINT8 (8-bit)"]
        INT4["INT4 (4-bit)"]
    end
    
    subgraph "Device-Specific Methods"
        QMx86["QM_x86\nIntel/AMD CPUs"]
        QMARM["QM_ARM\nApple M1/M2, Raspberry Pi"]
        QMCUDA["QM_CUDA\nNVIDIA GPUs"]
        QMMetal["QM_METAL\nApple Metal"]
    end
    
    SQ --> INT8
    AWQ --> INT4
    
    INT8 --> QMx86
    INT8 --> QMARM
    INT8 --> QMCUDA
    
    INT4 --> QMx86
    INT4 --> QMARM
    INT4 --> QMCUDA
    INT4 --> QMMetal
```

Sources: [README.md:21-27](), [README.md:219-221]()

## 2. Quantization Techniques

### 2.1 SmoothQuant

SmoothQuant is a quantization technique that addresses the challenge of quantizing both weights and activations in LLMs. It works by "smoothing" the activation outliers by migrating the quantization difficulty from activations to weights through a mathematically equivalent transformation.

The key insight of SmoothQuant is that in the expression `y = Wx`, where `W` represents weights and `x` represents activations, the product can be rewritten as `y = (W·S)(S⁻¹·x)` where `S` is a diagonal scaling matrix. By carefully choosing `S`, the dynamic range of activations can be reduced, making them easier to quantize.

```mermaid
flowchart LR
    subgraph "Before SmoothQuant"
        W1["Weights (W)"] --> Mult1["×"]
        X1["Activations (x)\nwith outliers"] --> Mult1
        Mult1 --> Y1["Output (y)"]
    end
    
    subgraph "After SmoothQuant"
        W2["Adjusted Weights\n(W·S)"] --> Mult2["×"]
        X2["Smoothed Activations\n(S⁻¹·x)"] --> Mult2
        Mult2 --> Y2["Output (y)\nequivalent to original"]
    end
```

Sources: [README.md:23-25]()

### 2.2 AWQ (Activation-aware Weight Quantization)

AWQ is an approach that focuses on preserving the most salient weight channels during quantization. Unlike methods that treat all weights equally, AWQ analyzes the activation patterns to identify which weight channels have the most impact on the model's output.

The core principle of AWQ is to apply channel-wise scaling factors to protect the most important weight channels from quantization error. By identifying and preserving these channels, AWQ achieves better performance than traditional weight-only quantization methods.

```mermaid
flowchart TD
    Act["Analyze Activations"] --> Imp["Identify Important\nWeight Channels"]
    Imp --> Scale["Apply Channel-Wise\nScaling Factors"]
    Scale --> Quant["Quantize Weights\nto 4-bit"]
    Quant --> Store["Store Scaling Factors\nfor Dequantization"]
```

Sources: [README.md:27]()

## 3. Device-Specific Quantization Methods

TinyChatEngine implements different quantization methods optimized for specific hardware targets. These methods are designed to leverage the capabilities of each platform for optimal performance.

### 3.1 Quantization Method Mapping

| Quantization Method | Target Platform | Instruction Set | Implementation |
|---------------------|-----------------|----------------|----------------|
| QM_x86 | Intel & AMD CPUs | x86-64 (AVX2) | quantize_row_q4_3 |
| QM_ARM | Apple M1/M2, Raspberry Pi | ARM (NEON) | quantize_row_q4_4 |
| QM_CUDA | NVIDIA GPUs | CUDA | quantize_row_q4_6 |
| QM_METAL | Apple GPUs | Metal | quantize_row_q4_2 |

Sources: [llm/tools/model_quantizer.py:26-31](), [README.md:227-232]()

### 3.2 Weight Layout Optimization

To improve runtime performance, TinyChatEngine performs device-specific weight reordering during the offline quantization process. This eliminates the need for runtime weight reordering, resulting in faster inference.

For example, in QM_ARM, a 128-bit weight vector [w0, w1, ..., w30, w31] (where each wi is a 4-bit weight) is rearranged to [w0, w16, w1, w17, ..., w15, w31] by interleaving the lower and upper halves. This arrangement facilitates efficient decoding using 128-bit AND and shift operations available in ARM NEON.

```mermaid
flowchart LR
    subgraph "Original Layout"
        OL["[w0, w1, ..., w30, w31]"]
    end
    
    subgraph "QM_ARM Layout"
        AL["[w0, w16, w1, w17, ..., w15, w31]"]
    end
    
    subgraph "Benefits"
        B1["Eliminates Runtime\nReordering Overhead"]
        B2["Optimized for 128-bit\nSIMD Operations"]
        B3["Improves Inference\nPerformance"]
    end
    
    OL --> AL
    AL --> B1
    AL --> B2
    AL --> B3
```

Sources: [README.md:223-233]()

## 4. Quantization Process

The quantization process in TinyChatEngine converts full-precision model weights to lower-precision formats (INT4 or INT8) with associated scaling factors to preserve model accuracy.

### 4.1 Quantization Workflow

```mermaid
flowchart TD
    Model["Full Precision Model\n(FP32)"] --> Check{"Already\nQuantized?"}
    
    Check -->|"No"| QP["Quantization Process"]
    QP --> Select["Select Quantization Method\n(QM_x86, QM_ARM, QM_CUDA, QM_METAL)"]
    Select --> Process["Process Model Components\n- lm_head\n- embed_tokens\n- layer weights\n- attention matrices"]
    Process --> Quant["Quantized Model\n(INT4 or INT8)"]
    
    Check -->|"Yes"| Quant
    
    Quant --> Deploy["Deploy on Target Device"]
    
    subgraph "Quantization Step Details"
        QS1["Read original weights"]
        QS2["Compute quantization parameters\n(scales, zero-points)"]
        QS3["Quantize weights to lower precision"]
        QS4["Store quantized weights and parameters"]
        
        QS1 --> QS2 --> QS3 --> QS4
    end
    
    Process -.-> QS1
```

Sources: [llm/tools/model_quantizer.py:112-449]()

### 4.2 Model Components Quantized

The quantization process handles different components of the model architecture:

1. **Language Model Head (lm_head)**: The final projection layer that converts hidden states to vocabulary logits
2. **Embedding Layers**: Token embeddings and positional embeddings
3. **Attention Layers**: Query, key, value, and output projections
4. **Feed-Forward Networks**: Gate, up, and down projections in LLaMA-style models or fc1/fc2 in OPT-style models
5. **Layer Normalization**: Parameters for normalization layers

```mermaid
flowchart TD
    subgraph "Model Architecture Components"
        LM["Language Model Head\n(lm_head.bin)"]
        Embed["Embeddings\n(embed_tokens/)"]
        
        subgraph "Transformer Layers"
            Attn["Attention Module"]
            FFN["Feed-Forward Network"]
            LN["Layer Normalization"]
            
            Attn --> |"q_proj\nk_proj\nv_proj\no_proj"| QKV["Query, Key, Value\nOutput Projections"]
            FFN --> |"LLaMA-style"| LFFN["gate_proj\nup_proj\ndown_proj"]
            FFN --> |"OPT-style"| OFFN["fc1\nfc2"]
        end
    end
    
    subgraph "Quantized Outputs"
        QW["weight_int4.bin"]
        QS["scaling_factor_int4.bin"]
        QO["offset_int4.bin"]
        QZ["zero_point_int4.bin"]
    end
    
    LM --> Quant["Quantization\nProcess"]
    Embed --> Quant
    QKV --> Quant
    LFFN --> Quant
    OFFN --> Quant
    LN --> Quant
    
    Quant --> QW
    Quant --> QS
    Quant --> QO
    Quant --> QZ
```

Sources: [llm/tools/model_quantizer.py:162-291](), [llm/tools/model_quantizer.py:301-454]()

## 5. Using the Model Quantizer

TinyChatEngine provides a `model_quantizer.py` script to quantize models to different precision formats for various hardware targets.

### 5.1 Script Usage

```
python tools/model_quantizer.py --model_path <path to model> --method <quantization method> [--output_path <output directory>] [--data_type <fp32|fp16|int8>]
```

Example commands:
```
python tools/model_quantizer.py --model_path models/LLaMA_7B_2_chat --method QM_x86
python tools/model_quantizer.py --model_path FP32/models/OPT_125m --method QM_ARM --output_path INT4
```

Sources: [llm/tools/model_quantizer.py:1-11](), [llm/tools/model_quantizer.py:650-674]()

### 5.2 Supported Models and Quantization Methods

TinyChatEngine supports quantizing various models with different quantization methods depending on the target device.

| Model Family | Supported Sizes | Quantization Methods |
|--------------|-----------------|----------------------|
| LLaMA | 7B, 13B | QM_x86, QM_ARM, QM_CUDA, QM_METAL |
| LLaMA-3 | 8B | QM_x86, QM_ARM, QM_CUDA, QM_METAL |
| CodeLLaMA | 7B, 13B | QM_x86, QM_ARM, QM_CUDA |
| Mistral | 7B | QM_x86, QM_ARM |
| OPT | 125M, 1.3B, 6.7B | QM_x86, QM_ARM |
| LLaVA | 7B, 13B | QM_x86, QM_ARM |
| VILA | 2.7B, 7B, 13B | QM_x86, QM_ARM |
| StarCoder | 15.5B | QM_x86, QM_ARM |

Sources: [llm/tools/model_quantizer.py:120-140](), [README.md:234-500]()

## 6. Model Zoo

TinyChatEngine provides a model zoo with pre-quantized models that can be directly downloaded and used. This eliminates the need to perform quantization manually.

```mermaid
flowchart LR
    User(["User"]) --> DL["Download Script\n(tools/download_model.py)"]
    DL --> MZ[("Model Zoo\nhttps://huggingface.co/\nmit-han-lab/tinychatengine-model-zoo")]
    MZ --> QM{"Select Quantization\nMethod for Device"}
    
    QM -->|"Intel/AMD CPUs"| QMx86["QM_x86"]
    QM -->|"Apple M1/M2, Raspberry Pi"| QMARM["QM_ARM"]
    QM -->|"NVIDIA GPUs"| QMCUDA["QM_CUDA"]
    
    QMx86 --> LM["Quantized Model\n(local storage)"]
    QMARM --> LM
    QMCUDA --> LM
    
    LM --> TC["TinyChatEngine\nInference"]
```

Example command to download a model:
```
python tools/download_model.py --model LLaMA2_7B_chat_awq_int4 --QM QM_ARM
```

Sources: [README.md:237-516]()

## 7. Conclusion

Model quantization is a critical component of TinyChatEngine that enables efficient deployment of large language models on edge devices. By using techniques like SmoothQuant and AWQ, combined with device-specific optimizations, TinyChatEngine achieves significant model compression while maintaining acceptable inference quality.

The quantization process is highly customizable, supporting various model architectures and hardware targets. For most users, the pre-quantized models available in the model zoo provide the simplest path to deploying models on edge devices.

For advanced users who need to quantize custom models, the `model_quantizer.py` script provides a flexible tool to convert full-precision models to optimized low-precision formats targeting specific hardware platforms.

---

# Page: Exporting Models

# Exporting Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/tools/llama_exporter.py](llm/tools/llama_exporter.py)
- [llm/tools/mistral_exporter.py](llm/tools/mistral_exporter.py)
- [llm/tools/vila_exporter.py](llm/tools/vila_exporter.py)

</details>



This document explains how to export models from PyTorch/HuggingFace format to TinyChatEngine's binary format. Model export is a critical preprocessing step that converts publicly available models into a format that can be efficiently loaded and used by TinyChatEngine. For information about quantizing these exported models, see [Model Quantization](#4).

## Export Process Overview

The export process extracts weights and parameters from PyTorch models and saves them as binary files in a specific directory structure that TinyChatEngine can read.

### Export Workflow

```mermaid
flowchart LR
    start([Start]) --> HF[(HuggingFace Model)]
    HF --> |"Load via transformers"| PyTorch["PyTorch Model\n(FP16/BF16/FP32)"]
    PyTorch --> Exporter["Model Exporter\n(model-specific)"]
    Exporter --> |"Extract & Write"| BinaryModel["TinyChatEngine Binary Model\n(FP32)"]
    BinaryModel --> |"Optional"| Quantizer["model_quantizer.py\n(INT4/INT8)"]
    BinaryModel --> |"Use directly"| Engine["TinyChatEngine"]
    Quantizer --> Engine
    
    classDef important stroke-width:2px;
    class Exporter,BinaryModel important;
```

Sources: [llm/tools/llama_exporter.py](), [llm/tools/mistral_exporter.py](), [llm/tools/vila_exporter.py]()

## Supported Exporters

TinyChatEngine provides dedicated exporters for different model architectures:

| Model Type | Exporter Script | Source File |
|------------|----------------|-------------|
| LLaMA/LLaMA2 | `llama_exporter.py` | [llm/tools/llama_exporter.py]() |
| Mistral | `mistral_exporter.py` | [llm/tools/mistral_exporter.py]() |
| VILA (Vision-Language) | `vila_exporter.py` | [llm/tools/vila_exporter.py]() |

## Usage Instructions

### Command Line Arguments

All exporters support similar command-line arguments:

| Argument | Description |
|----------|-------------|
| `--model` | Path to the local model checkpoint (HuggingFace format) |
| `--output` | Output directory for the exported binary model |
| `--hf_path` | Alternative: Direct HuggingFace model hub path |

### Example Usage

For LLaMA models:
```bash
python tools/llama_exporter.py --model models/llama2-chat/hf7B --output models/LLaMA_7B_2_chat
```

For Mistral models:
```bash
python tools/mistral_exporter.py --model models/mistral-7b-v0.2 --output models/Mistral_7B
```

For VILA models:
```bash
python tools/vila_exporter.py --model models/vila-7b --output models/VILA_7B
```

Sources: [llm/tools/llama_exporter.py:1-8](), [llm/tools/mistral_exporter.py:1-8](), [llm/tools/vila_exporter.py:1-8]()

## Exporter Architecture

### Common Export Components

```mermaid
graph TD
    subgraph "TinyChatEngine Exporters"
        Exporter["`_export_model`"] --> Decoder["`_export_*_model`"]
        Exporter --> LMHead["`lm_head.bin`"]
        
        Decoder --> EmbedTokens["`_export_embed_tokens`"]
        Decoder --> LayerNorm["`_export_*RMSNorm`"]
        Decoder --> Layers["`_export_*_layer`"]
        
        Layers --> Attention["`_export_attention_params`"]
        Layers --> InputLayerNorm["`_export_*RMSNorm`"]
        Layers --> PostAttnLayerNorm["`_export_*RMSNorm`"]
        Layers --> MLP["`_export_linearfp`"]
        
        Attention --> QProj["`_export_linearfp`"]
        Attention --> KProj["`_export_linearfp`"]
        Attention --> VProj["`_export_linearfp`"]
        Attention --> OProj["`_export_linearfp`"]
        Attention --> QK_BMM["`_export_BMM_F32T`"]
        Attention --> RotaryEmb["`_export_rotaryEmbedding`"]
        
        MLP --> GateProj["`gate_proj`"]
        MLP --> DownProj["`down_proj`"]
        MLP --> UpProj["`up_proj`"]
    end
    
    classDef important stroke-width:2px;
    class Exporter,Attention important;
```

Sources: [llm/tools/llama_exporter.py:18-98](), [llm/tools/mistral_exporter.py:24-130](), [llm/tools/vila_exporter.py:30-127]()

### Model-Specific Export Functions

Each exporter has model-specific implementations for the export functions:

| Function | LLaMA | Mistral | VILA |
|----------|-------|---------|------|
| Main export | `_export_model` | `_export_model` | `_export_model` |
| Model export | `_export_llama_model` | `_export_mistral_model` | `_export_llama_model` |
| Layer export | `_export_llama_layer` | `_export_mistral_layer` | `_export_llama_layer` |
| Normalization | `_export_LlamaRMSNorm` | `_export_MistralRMSNorm` | `_export_LlamaRMSNorm` |
| Linear layers | `_export_linearfp` | `_export_linearfp` | `_export_linearfp` |
| Attention | `_export_attention_params` | `_export_attention_params` | `_export_attention_params` |
| MM Projector | N/A | N/A | `_export_mm_projector` |

Sources: [llm/tools/llama_exporter.py:18-98](), [llm/tools/mistral_exporter.py:24-130](), [llm/tools/vila_exporter.py:30-127]()

## Output Directory Structure

The export process generates a specific directory structure that TinyChatEngine's model loading system expects:

```mermaid
graph TD
    Root["Output Directory"] --> LMHead["lm_head.bin"]
    Root --> Decoder["decoder/"]
    
    Decoder --> EmbedTokens["embed_tokens/\nweight.bin"]
    Decoder --> Norm["norm/\nweight.bin"]
    Decoder --> Layer0["layer0/"]
    Decoder --> Layer1["layer1/"]
    Decoder --> LayerN["... layerN/"]
    
    Layer0 --> SelfAttn["self_attn/"]
    Layer0 --> InputLN["input_layernorm/\nweight.bin"]
    Layer0 --> PostAttnLN["post_attention_layernorm/\nweight.bin"]
    Layer0 --> GateProj["gate_proj/\nweight.bin"]
    Layer0 --> DownProj["down_proj/\nweight.bin"]
    Layer0 --> UpProj["up_proj/\nweight.bin"]
    
    SelfAttn --> QProj["q_proj/\nweight.bin"]
    SelfAttn --> KProj["k_proj/\nweight.bin"]
    SelfAttn --> VProj["v_proj/\nweight.bin"]
    SelfAttn --> OProj["o_proj/\nweight.bin"]
    SelfAttn --> QKBMM["qk_bmm/\nalpha.bin"]
    SelfAttn --> RotaryEmb["rotary_emb/\ncos_cached.bin\nsin_cached.bin"]
```

Sources: [llm/tools/llama_exporter.py:25-98](), [llm/tools/mistral_exporter.py:31-130](), [llm/tools/vila_exporter.py:37-127]()

## Binary Format Details

All exporters convert PyTorch tensors to binary files using the following process:

1. Move tensor to CPU if it's on GPU
2. Convert to float32 precision
3. Convert to NumPy array
4. Write raw bytes to binary file

For example, the export of a linear layer:

```python
def _export_linearfp(op, prefix):
    outpath = prefix
    os.makedirs(outpath, exist_ok=True)
    with open(os.path.join(f"{outpath}", "weight.bin"), "wb") as f:
        f.write(op._parameters["weight"].cpu().float().numpy().tobytes())
```

Sources: [llm/tools/llama_exporter.py:66-70](), [llm/tools/mistral_exporter.py:72-76](), [llm/tools/vila_exporter.py:95-99]()

## Model-Specific Export Details

### LLaMA Export

The LLaMA exporter handles standard LLaMA and LLaMA2 architectures by loading the model using HuggingFace's `LlamaForCausalLM`. The main export process begins at [llm/tools/llama_exporter.py:19-25]().

Key components:
- Language model head: [llm/tools/llama_exporter.py:23-24]()
- Decoder model: [llm/tools/llama_exporter.py:35-42]()
- Layers: [llm/tools/llama_exporter.py:52-63]()
- Attention: [llm/tools/llama_exporter.py:89-98]()

### Mistral Export

The Mistral exporter handles unique aspects of the Mistral architecture, including different normalization layers and potentially grouped-query attention (GQA). The exporter can be found at [llm/tools/mistral_exporter.py]().

Key components:
- Language model head: [llm/tools/mistral_exporter.py:29-31]()
- Decoder model: [llm/tools/mistral_exporter.py:41-48]()
- Layers: [llm/tools/mistral_exporter.py:58-69]()
- GQA to MHA conversion (commented out): [llm/tools/mistral_exporter.py:78-96]()

### VILA Export (Vision-Language)

The VILA exporter handles multimodal models with both text and image processing capabilities. It exports standard LLaMA components plus additional multimodal projectors.

Key components:
- Language model head: [llm/tools/vila_exporter.py:37-38]()
- Multimodal projectors: [llm/tools/vila_exporter.py:40-45](), [llm/tools/vila_exporter.py:48-54]()
- Decoder model: [llm/tools/vila_exporter.py:64-71]()

## Model Loading Process in TinyChatEngine

After export, TinyChatEngine can directly load these binary files for inference or further process them through quantization. The loading process:

1. Identifies the model architecture based on directory structure
2. Maps binary files to corresponding model components
3. Loads weights into the appropriate format (FP32 or quantized)

## Next Steps

After exporting a model, you have two options:

1. Use the exported FP32 model directly with TinyChatEngine
2. Quantize the model to INT8 or INT4 using [model_quantizer.py](#4)

For quantization instructions, see [Model Quantization](#4).

---

# Page: Chat Applications

# Chat Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/figures/chat_demo_gpu.gif](assets/figures/chat_demo_gpu.gif)
- [assets/figures/chat_demo_m1.gif](assets/figures/chat_demo_m1.gif)
- [assets/figures/coding_demo_gpu.gif](assets/figures/coding_demo_gpu.gif)
- [assets/figures/coding_demo_m1.gif](assets/figures/coding_demo_m1.gif)
- [llm/application/chat.cc](llm/application/chat.cc)

</details>



This page provides an overview of the different chat interfaces available in TinyChatEngine. It covers text chat, voice chat, and vision-language chat capabilities, explaining how they work and how to use them. For detailed information about model-specific generation mechanisms, see [Generation Mechanism](#6) and [Sampling Strategies](#6.2).

## Overview of Chat Applications

TinyChatEngine provides several interactive chat interfaces to enable users to interact with various language and vision-language models. The chat applications serve as the entry point for end users to interact with the underlying models.

The main chat application (`chat.cc`) supports:

1. **Text Chat**: Standard text-based conversation with language models
2. **Voice Chat**: Chat using speech-to-text for input and optional text-to-speech for output
3. **Vision-Language Chat**: Chat that accepts both text and image inputs for multimodal models

```mermaid
graph TD
    User(["User"]) <-->|"Text/Voice/Image"| Chat["Chat Application"]
    Chat <-->|"Prompts & Responses"| Generation["Generation Layer"]
    Generation <-->|"Token Processing"| Model["Model Layer"]
    
    subgraph "Chat Interfaces"
        TextChat["Text Chat Interface"]
        VoiceChat["Voice Chat Interface"]
        VisionChat["Vision-Language Chat"]
    end
    
    Chat --> TextChat
    Chat --> VoiceChat
    Chat --> VisionChat
    
    TextChat --> |"User Input"| TextProcess["Text Processing"]
    VoiceChat --> |"Voice Input"| STT["Speech-to-Text"]
    VisionChat --> |"Image Input"| ImageProcess["Image Processing"]
    
    STT --> TextProcess
    TextProcess --> Generation
    ImageProcess --> Generation
```

Sources: [llm/application/chat.cc:1-147](llm/application/chat.cc:1-147)

## Chat Application Command-Line Interface

The chat application is accessed through the command line and supports various parameters to configure the chat experience:

```
./chat [model_name] [precision_format] [num_threads] [additional_parameters]
```

### Common Parameters

- **model_name**: Specifies which model to use (e.g., "LLaMA_7B", "LLaMA_3_8B_Instruct", "VILA_7B")
- **precision_format**: Specifies the precision format ("FP32" or "INT4")
- **num_threads**: Number of threads to use for inference (default is 5)
- **-v**: Optional flag to enable voice chat mode

For vision-language models, an additional parameter specifies the image path:
```
./chat VILA_7B INT4 5 images/your_image.jpg
```

Sources: [llm/application/chat.cc:124-225](llm/application/chat.cc:124-225)

## Chat Workflow

The general workflow of the chat application follows this pattern:

```mermaid
sequenceDiagram
    participant User
    participant ChatApp as "Chat Application"
    participant Model as "Model Interface"
    participant Generator as "Text Generator"
    
    User->>ChatApp: Launch with model parameters
    ChatApp->>Model: Load model
    
    loop Chat Session
        ChatApp->>User: Display "USER:" prompt
        User->>ChatApp: Enter text/voice input
        alt Voice Chat Mode
            ChatApp->>ChatApp: Convert speech to text
        end
        
        alt Vision-Language Model
            ChatApp->>ChatApp: Process image input
        end
        
        ChatApp->>ChatApp: Format prompt based on model
        ChatApp->>Generator: Send formatted prompt
        Generator->>Model: Generate tokens
        Model->>Generator: Return token stream
        Generator->>ChatApp: Stream tokens as they're generated
        ChatApp->>User: Display "ASSISTANT:" response
        
        alt User types "quit"
            ChatApp->>User: End session
        end
    end
```

Sources: [llm/application/chat.cc:259-346](llm/application/chat.cc:259-346), [llm/application/chat.cc:389-446](llm/application/chat.cc:389-446)

## Text Chat

The text chat interface is the simplest and default mode of interaction with TinyChatEngine. It provides a command-line interface where users can type messages and receive responses from the model.

### Text Chat Features

- Interactive command-line interface with colored prompts
- Support for a variety of models with different capabilities
- Consistent chat history formatting for continued conversation
- Streaming output displaying tokens as they're generated
- System prompt templates tailored to different model families

### Example Text Chat Session

```
USER: What is the capital of France?
ASSISTANT: The capital of France is Paris. Paris is located in the north-central part of the country on the Seine River...
```

The text chat includes special formatting for different model families, ensuring proper prompting for optimal results:

| Model Family | Prompt Format |
|--------------|---------------|
| LLaMA 3 | `"Human: {user_input}\nAssistant: "` |
| LLaMA 2 | `"### Human: {user_input}\n### Assistant: "` |
| CodeLLaMA | `"<s>[INST] {user_input} [/INST] "` |
| LLaVA/VILA | `"### USER: {user_input}\n### ASSISTANT: "` |

Sources: [llm/application/chat.cc:259-283](llm/application/chat.cc:259-283), [llm/application/chat.cc:406-414](llm/application/chat.cc:406-414), [llm/application/chat.cc:435-442](llm/application/chat.cc:435-442)

## Voice Chat

TinyChatEngine supports voice chat functionality, allowing users to speak to the model and receive text responses. This feature is enabled with the `-v` flag when launching the chat application.

### Voice Chat Workflow

```mermaid
graph LR
    User(["User"]) -->|"Speaks"| Mic["Microphone Input"]
    Mic -->|"Audio Data"| STT["Speech-to-Text"]
    STT -->|"Transcribed Text"| Prompt["Prompt Formatter"]
    Prompt -->|"Formatted Prompt"| Model["LLM/VLM Model"]
    Model -->|"Generated Text"| Response["Text Response"]
    Response -->|"Displayed"| User
    
    subgraph "Voice Chat Components"
        Mic
        STT
        Prompt
    end
```

### Voice Chat Implementation

The voice chat functionality relies on external tools in the `application/sts_utils/` directory:
- The `listen` utility captures audio from the microphone
- Captured audio is processed into text
- Text is then passed to the standard chat pipeline

When voice chat is enabled, the application provides instructions to the user:

```
You are using the TinyVoiceChat.
*Usage instructions*
- Please use this mode in a quiet environment to have a better user experience and avoid speech misdetection.
- Please start speaking after "USER: [Start speaking]" shows up.
- Please press `Ctrl+C` multiple times to exit the program.
```

Sources: [llm/application/chat.cc:356-360](llm/application/chat.cc:356-360), [llm/application/chat.cc:392-404](llm/application/chat.cc:392-404), [llm/application/chat.cc:455-467](llm/application/chat.cc:455-467)

## Vision-Language Chat

For multimodal models like LLaVA and VILA, TinyChatEngine provides a vision-language chat interface that can process both text and images.

### Vision-Language Chat Workflow

```mermaid
graph TD
    User(["User"]) -->|"Image + Text"| Input["Input Processing"]
    Input -->|"Image Path"| ImgProc["Image Processing"]
    Input -->|"Text Query"| TextProc["Text Processing"]
    
    ImgProc -->|"Image Features"| CLIP["CLIP Vision Transformer"]
    CLIP -->|"Visual Embeddings"| Combine["Feature Combination"]
    TextProc -->|"Text Tokens"| Combine
    
    Combine -->|"Multimodal Input"| VLModel["Vision-Language Model"]
    VLModel -->|"Generated Response"| Response["Text Response"]
    Response -->|"Displayed"| User
    
    subgraph "Vision-Language Components"
        ImgProc
        CLIP
        Combine
    end
```

### Vision-Language Model Support

TinyChatEngine supports the following vision-language models:

| Model | Description | Image Processor |
|-------|-------------|-----------------|
| LLaVA_7B | 7B parameter LLaVA model | CLIP ViT Large |
| LLaVA_13B | 13B parameter LLaVA model | CLIP ViT Large |
| VILA_2.7B | 2.7B parameter VILA model | CLIP ViT Large |
| VILA_7B | 7B parameter VILA model | CLIP ViT Large |
| VILA_13B | 13B parameter VILA model | CLIP ViT Large |
| VILA1.5_8B | 8B parameter VILA 1.5 model | CLIP ViT Large |

### Using Vision-Language Chat

Vision-language models require an image path to be provided:

```
./chat VILA_7B INT4 5 images/my_image.jpg
```

The application processes both the image and the user's text query, allowing for questions about the image content:

```
USER: What do you see in this image?
ASSISTANT: In this image, I can see a beautiful landscape photograph of...
```

Sources: [llm/application/chat.cc:575-725](llm/application/chat.cc:575-725), [llm/application/chat.cc:726-872](llm/application/chat.cc:726-872)

## Model Compatibility and Chat Interfaces

TinyChatEngine's chat application supports multiple model architectures, each with different capabilities and prompt formats. The application detects the model type and applies the appropriate processing.

```mermaid
graph TD
    Chat["Chat Application"] --> ModelDetect["Model Type Detection"]
    
    ModelDetect -->|"LLaMA/LLaMA2"| LLaMA["LLaMAGenerate()"]
    ModelDetect -->|"LLaMA3"| LLaMA3["LLaMA3Generate()"]
    ModelDetect -->|"StarCoder"| StarCoder["GPTBigCodeGenerate()"]
    ModelDetect -->|"LLaVA/VILA"| VLM["LLaVAGenerate()"]
    
    subgraph "Model-Specific Processing"
        LLaMA
        LLaMA3
        StarCoder
        VLM
    end
    
    LLaMA -->|"Formats Prompt"| LLaMAFormat["LLaMA Format:
    ### Human: {input}
    ### Assistant: "]
    
    LLaMA3 -->|"Formats Prompt"| LLaMA3Format["LLaMA3 Format:
    Human: {input}
    Assistant: "]
    
    StarCoder -->|"Formats Prompt"| StarCoderFormat["StarCoder Format:
    {direct input}"]
    
    VLM -->|"Formats Prompt"| VLMFormat["VLM Format:
    ### USER: {input}
    ### ASSISTANT: "]
    
    LLaMAFormat --> Generation["Text Generation"]
    LLaMA3Format --> Generation
    StarCoderFormat --> Generation
    VLMFormat --> Generation
```

The application defines helper functions to determine the model type:

- `isLLaMA3(std::string s)`: Checks if the model is a LLaMA 3 model
- `isLLaMA(std::string s)`: Checks if the model is a LLaMA or CodeLLaMA model
- `isCodeLLaMA(std::string s)`: Checks if the model is a CodeLLaMA model
- `isStarCoder(std::string s)`: Checks if the model is a StarCoder model
- `isLLaVA(std::string s)`: Checks if the model is a LLaVA model
- `isVILA(std::string s)`: Checks if the model is a VILA model
- `isVILA1_5(std::string s)`: Checks if the model is a VILA 1.5 model
- `isMistral(std::string s)`: Checks if the model is a Mistral model

Sources: [llm/application/chat.cc:45-108](llm/application/chat.cc:45-108), [llm/application/chat.cc:224-350](llm/application/chat.cc:224-350), [llm/application/chat.cc:513-574](llm/application/chat.cc:513-574)

## Generation Configuration

The chat application configures the text generation parameters based on the model type. These parameters control aspects like maximum token length, temperature, and repetition penalty.

### Common Generation Parameters

```cpp
struct opt_params generation_config;
generation_config.n_predict = 512;        // Maximum number of tokens to generate
generation_config.repeat_penalty = 1.1f;  // Penalty for repeating tokens
generation_config.temp = 0.2f;            // Temperature for sampling
generation_config.n_vocab = 32000;        // Vocabulary size
```

Different models have slightly different default configurations:

| Model | n_predict | temp | n_vocab | Additional Parameters |
|-------|-----------|------|---------|----------------------|
| LLaMA 3 | 2048 | 0.7 | 128256 | top_p = 0.9 |
| LLaMA/LLaMA 2 | 512 | 0.2 | 32000 | - |
| CodeLLaMA | 512 | 0.2 | 32016 | - |
| StarCoder | 128 | 0.2 | 49152 | top_k = 0 |
| LLaVA/VILA | 512 | 0.2 | 32000 | - |

These parameters affect the quality and diversity of the generated responses. For more details on how these parameters influence text generation, see [Sampling Strategies](#6.2).

Sources: [llm/application/chat.cc:372-381](llm/application/chat.cc:372-381), [llm/application/chat.cc:525-530](llm/application/chat.cc:525-530), [llm/application/chat.cc:245-250](llm/application/chat.cc:245-250)

## Implementation Architecture

Under the hood, the chat application interfaces with different model implementations based on the selected model and precision format. The application follows this general pattern for instantiating and using models:

```mermaid
graph TD
    Main["main()"] -->|"Parse Arguments"| ModelConfig["Model Configuration"]
    ModelConfig -->|"LLaMA Model"| LoadLLaMA["Load LLaMA Model"]
    ModelConfig -->|"StarCoder Model"| LoadSC["Load StarCoder Model"]
    ModelConfig -->|"LLaVA/VILA Model"| LoadVLM["Load Vision+Language Model"]
    
    subgraph "Model Instantiation"
        LoadLLaMA -->|"FP32"| FP32LLaMA["Fp32LlamaForCausalLM"]
        LoadLLaMA -->|"INT4"| INT4LLaMA["Int4LlamaForCausalLM"]
        
        LoadSC -->|"FP32"| FP32SC["Fp32GPTBigCodeForCausalLM"]
        LoadSC -->|"INT4"| INT4SC["Int4GPTBigCodeForCausalLM"]
        
        LoadVLM -->|"Load Vision Model"| CLIPModel["Fp32CLIPVisionTransformer"]
        LoadVLM -->|"Load Language Model"| LLaMAModel["LlamaForCausalLM"]
    end
    
    FP32LLaMA -->|"Generate"| LLaMAGen["LLaMAGenerate()"]
    INT4LLaMA -->|"Generate"| LLaMAGen
    
    FP32SC -->|"Generate"| SCGen["GPTBigCodeGenerate()"]
    INT4SC -->|"Generate"| SCGen
    
    CLIPModel -->|"Process Image"| VLMProc["Vision Processing"]
    LLaMAModel -->|"Generate Text"| VLMGen["LLaVAGenerate()"]
    VLMProc --> VLMGen
```

The application creates instances of the appropriate model classes based on the selected model type and precision format, then calls the corresponding generation functions to produce responses.

Sources: [llm/application/chat.cc:386-447](llm/application/chat.cc:386-447), [llm/application/chat.cc:533-570](llm/application/chat.cc:533-570), [llm/application/chat.cc:609-662](llm/application/chat.cc:609-662)

## Handling Special Cases and Commands

The chat application includes special handling for certain user inputs:

1. **Quit Command**: When the user types "quit", "Quit", "quit.", or "Quit.", the application exits the chat loop.

2. **First Prompt Formatting**: The first prompt in a conversation often includes a system prompt to set the behavior of the model, with different formats for different model families.

3. **Continued Conversation**: After the first prompt, the application formats subsequent prompts to maintain conversation history.

4. **Model-Specific Formatting**: Each model type (LLaMA, LLaMA3, CodeLLaMA, etc.) has specific prompt formatting requirements that are applied.

Sources: [llm/application/chat.cc:284-306](llm/application/chat.cc:284-306), [llm/application/chat.cc:436-442](llm/application/chat.cc:436-442), [llm/application/chat.cc:499-505](llm/application/chat.cc:499-505)

## Summary

The chat application in TinyChatEngine provides a flexible interface for interacting with various language and vision-language models. It supports text, voice, and image inputs, and handles the complexities of prompt formatting and model-specific configurations automatically.

Key features include:
- Support for multiple model architectures (LLaMA, StarCoder, LLaVA, VILA, etc.)
- Different precision formats (FP32, INT4)
- Voice input capability
- Vision-language model support with image input
- Interactive chat experience with history management
- Streaming token output

For users who want to implement their own chat applications using TinyChatEngine, the chat.cc file provides a reference implementation that can be adapted for different use cases.

Sources: [llm/application/chat.cc:1-147](llm/application/chat.cc:1-147), [llm/application/chat.cc:224-350](llm/application/chat.cc:224-350)

---

# Page: Text Chat

# Text Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/application/chat.cc](llm/application/chat.cc)
- [llm/include/Generate.h](llm/include/Generate.h)

</details>



This page documents the text-based chat interface provided by TinyChatEngine. It covers how to use the text chat application, the command-line options, supported models, and generation parameters. For voice interaction, see [Voice Chat](#5.2), and for chat with image input capabilities, see [Vision-Language Chat](#5.3).

## 1. Overview

TinyChatEngine's text chat is a command-line application that enables interactive conversations with various large language models. It supports a range of models from LLaMA and OPT families to specialized models like StarCoder and Mistral, with different precision formats (FP32, INT8, INT4) for optimal performance on various hardware.

```mermaid
flowchart TD
    subgraph "Text Chat Application Flow"
        start["Start Application"] --> args["Parse Arguments"]
        args --> load["Load Model"]
        load --> chat_loop["Chat Loop"]
        chat_loop --> input["Get User Input"]
        input --> format["Format Input for Model"]
        format --> generate["Generate Response"]
        generate --> output["Display Output"]
        output --> |"Continue"| input
        input --> |"quit"| end["End Application"]
    end
```

Sources: [llm/application/chat.cc:125-1300]()

## 2. Command Line Interface

The text chat application can be launched with various command-line arguments to specify the model, precision format, and other parameters.

### 2.1 Command Syntax

```
./chat [model_name] [data_format] [num_threads] [optional_parameters]
```

### 2.2 Command Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| model_name | Name of the model (e.g., "LLaMA_7B", "LLaMA_3_8B_Instruct") | "LLaMA_3_8B_Instruct" |
| data_format | Precision format: "FP32", "INT8", or "INT4" | "INT4" |
| num_threads | Number of threads for processing | 5 |
| -v | Optional flag to enable voice chat mode | Disabled |

For models that support instruction tuning (like CodeLLaMA, Mistral), an additional boolean parameter can be added to toggle instruction mode.

Sources: [llm/application/chat.cc:125-205]()

### 2.3 Model Selection

TinyChatEngine supports a wide range of text models that can be specified by name:

```mermaid
graph TD
    subgraph "Supported Text Models"
        LLM["Language Models"] --> LLaMA["LLaMA Family"]
        LLM --> OPT["OPT Family"]
        LLM --> Mistral["Mistral Models"]
        LLM --> Code["Code Models"]
        
        LLaMA --> LLaMA7B["LLaMA_7B"]
        LLaMA --> LLaMA13B["LLaMA_13B"]
        LLaMA --> LLaMA3["LLaMA_3_8B_Instruct"]
        
        OPT --> OPT125M["OPT_125m"]
        OPT --> OPT13B["OPT_1.3B"]
        OPT --> OPT67B["OPT_6.7B"]
        
        Mistral --> Mistral7B["Mistral_7B"]
        
        Code --> CodeLLaMA["CodeLLaMA_7B/13B_Instruct"]
        Code --> StarCoder["StarCoder_15.5B"]
    end
```

Sources: [llm/application/chat.cc:9-39]()

## 3. Text Chat Architecture

The text chat functionality follows a layered design, with the chat application calling model-specific generation functions that interface with the underlying model implementations.

```mermaid
flowchart TD
    subgraph "Text Chat Architecture"
        chat["chat.cc\n(Main Application)"]
        
        subgraph "Generation Layer"
            llama_gen["LLaMAGenerate()"]
            llama3_gen["LLaMA3Generate()"]
            opt_gen["OPTGenerate()"]
            mistral_gen["MistralGenerate()"]
            starcode_gen["GPTBigCodeGenerate()"]
        end
        
        subgraph "Model Layer"
            llama_models["LLaMA Models\n- Fp32LlamaForCausalLM\n- Int4LlamaForCausalLM"]
            opt_models["OPT Models\n- OPTForCausalLM\n- Fp32OPTForCausalLM\n- Int4OPTForCausalLM"]
            bigcode_models["GPTBigCode Models\n- Fp32GPTBigCodeForCausalLM\n- Int4GPTBigCodeForCausalLM"]
        end
        
        chat --> llama_gen & llama3_gen & opt_gen & mistral_gen & starcode_gen
        
        llama_gen & llama3_gen & mistral_gen --> llama_models
        opt_gen --> opt_models
        starcode_gen --> bigcode_models
    end
```

Sources: 
- [llm/application/chat.cc:224-1298]()
- [llm/include/Generate.h:100-119]()

## 4. Chat Loop Process

The text chat application follows a common pattern for all model types, with some model-specific variations in prompt formatting.

### 4.1 Basic Chat Loop

```mermaid
sequenceDiagram
    participant User
    participant ChatApp as "chat.cc"
    participant Generation as "Generation Layer"
    participant Model as "Model Layer"
    
    User->>ChatApp: Start with model selection
    ChatApp->>Model: Load model
    Model-->>ChatApp: Model loaded
    
    loop Chat Session
        ChatApp->>User: Display "USER:" prompt
        User->>ChatApp: Enter text input
        
        alt Input is "quit"
            ChatApp->>User: Exit application
        else Continue chat
            ChatApp->>ChatApp: Format input for model
            ChatApp->>Generation: Call model-specific generate function
            Generation->>Model: Forward to model implementation
            Model->>Model: Process input and generate tokens
            Model-->>Generation: Return generated tokens
            Generation-->>ChatApp: Return formatted response
            ChatApp->>User: Display "ASSISTANT:" response
        end
    end
```

Sources: [llm/application/chat.cc:306-346]()

### 4.2 Prompt Formatting

Different models require specific prompt formatting:

| Model Type | First Prompt Format | Subsequent Prompt Format |
|------------|---------------------|--------------------------|
| LLaMA | `"A chat between a curious human (\"Human\") and an artificial intelligence assistant (\"Assistant\"). The assistant gives helpful, detailed, and polite answers to the human's questions.\n\n### Human: {input}\n### Assistant: "` | `"### Human: {input}\n### Assistant: \n"` |
| LLaMA 3 | `"A chat between a curious human (\"Human\") and an artificial intelligence assistant (\"Assistant\"). The assistant gives detailed, helpful, and polite answers to the human's questions.\n\nHuman: {input}\nAssistant: "` | `"Human: {input}\nAssistant: \n"` |
| CodeLLaMA (Instruct) | `"<s>[INST] {input} [/INST] "` | `" </s> <s>[INST] {input} [/INST] "` |
| Mistral (Instruct) | `"<s>[INST] {input} [/INST] "` | `" </s> <s>[INST] {input} [/INST] "` |
| StarCoder | Direct input (no special formatting) | Direct input (no special formatting) |

Sources: 
- [llm/application/chat.cc:435-442]() (LLaMA)
- [llm/application/chat.cc:337-343]() (LLaMA 3)
- [llm/application/chat.cc:419-426]() (CodeLLaMA)
- [llm/application/chat.cc:1093-1108]() (Mistral)
- [llm/application/chat.cc:543-550]() (StarCoder)

## 5. Generation Parameters

Text generation is controlled by various parameters that can be configured in the `opt_params` structure:

```mermaid
graph TD
    subgraph "Generation Parameters"
        config["opt_params"] --> basic["Basic Parameters"]
        config --> sampling["Sampling Parameters"]
        
        basic --> n_predict["n_predict\n(512-2048 tokens)"]
        basic --> n_vocab["n_vocab\n(model vocabulary size)"]
        
        sampling --> temp["temp\n(temperature: 0.2-0.8)"]
        sampling --> top_p["top_p\n(nucleus sampling: 0.9-1.0)"]
        sampling --> top_k["top_k\n(40 tokens by default)"]
        sampling --> penalty["repeat_penalty\n(1.0-1.1)"]
    end
```

Common parameter settings across models:

| Model | n_predict | temp | top_p | repeat_penalty | n_vocab |
|-------|-----------|------|-------|---------------|---------|
| LLaMA | 512 | 0.2 | - | 1.1 | 32000 |
| LLaMA 3 | 2048 | 0.7 | 0.9 | 1.1 | 128256 |
| Mistral | 512 | 0.3 | - | 1.0 | 32000 |
| CodeLLaMA | 512 | 0.2 | - | 1.1 | 32016 |
| StarCoder | 128 | 0.2 | - | - | 49152 |
| OPT | 512 | 0.8 | 0.95 | 1.1 | 50272 |

Sources: 
- [llm/application/chat.cc:244-250]() (LLaMA 3)
- [llm/application/chat.cc:372-381]() (LLaMA)
- [llm/application/chat.cc:525-530]() (StarCoder)
- [llm/application/chat.cc:1051-1055]() (Mistral)
- [llm/include/Generate.h:47-72]() (Parameter structure)

## 6. Using the Text Chat Interface

### 6.1 Basic Interaction

When running the text chat application:

1. The prompt "USER:" appears, colored in yellow
2. User types their message and presses Enter
3. The "ASSISTANT:" prompt appears (for most models)
4. The model generates and displays its response
5. The cycle repeats until the user types "quit"

### 6.2 Usage Examples

```
# Running with LLaMA-3 model (default)
./chat

# Running with LLaMA-7B model in FP32 precision
./chat LLaMA_7B FP32

# Running with Mistral-7B model with 8 threads
./chat Mistral_7B INT4 8

# Running with CodeLLaMA in instruct mode
./chat CodeLLaMA_7B_Instruct INT4 5 true
```

Sources: [llm/application/chat.cc:406-414]()

### 6.3 Exiting the Chat

To exit the chat application, simply type any of these at the "USER:" prompt:
- `quit`
- `Quit`
- `quit.`
- `Quit.`

Sources: [llm/application/chat.cc:415-416]()

## 7. Advanced Configuration

### 7.1 Model Path Configuration

Model paths are defined in the `model_path` map, which maps model names to their filesystem locations. By default, models are expected to be in the "models/" directory.

```
models/
  ├── LLaMA_7B/
  ├── LLaMA_7B_2_chat/
  ├── LLaMA_13B_2_chat/
  ├── LLaMA_3_8B_Instruct/
  ├── Mistral_7B/
  ├── OPT_125m/
  ├── ...
  ├── INT4/
  │    ├── LLaMA_7B/
  │    ├── LLaMA_7B_2_chat/
  │    ├── ...
```

For INT4 quantized models, the models are loaded from the "INT4/" subdirectory.

Sources: [llm/application/chat.cc:18-39]()

---

# Page: Voice Chat

# Voice Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [assets/figures/vlm_demo_m1.gif](assets/figures/vlm_demo_m1.gif)
- [llm/application/README.md](llm/application/README.md)
- [llm/application/sts_utils/clean_up.patch](llm/application/sts_utils/clean_up.patch)
- [llm/application/sts_utils/listen](llm/application/sts_utils/listen)
- [llm/voicechat_setup.sh](llm/voicechat_setup.sh)

</details>



This page documents the voice chat functionality in TinyChatEngine, which enables speech-to-speech interaction with language models. Users can speak to the model and receive spoken responses, creating a natural conversational experience. For text-only interactions, see [Text Chat](#5.1), and for image input capabilities, see [Vision-Language Chat](#5.3).

## System Overview

The voice chat system integrates three primary components: speech recognition (speech-to-text), language model inference, and speech synthesis (text-to-speech), creating a complete audio conversation pipeline.

```mermaid
flowchart TD
    User([User]) -- "Speech Input" --> STT["Speech-to-Text\n(whisper.cpp)"]
    STT -- "Transcribed Text\n(tmpfile)" --> LLM["TinyChatEngine\nLLM Processing"]
    LLM -- "Generated Response" --> TTS["Text-to-Speech\n(piper/espeak)"]
    TTS -- "Speech Output" --> User
    
    subgraph "Speech Recognition"
        STT
        listen["listen script\nruns whisper.cpp/stream"]
    end
    
    subgraph "TinyChatEngine Core"
        LLM
        chat["chat executable\n(-v flag for voice mode)"]
    end
    
    subgraph "Speech Synthesis"
        TTS
        speak["speak script\ncalls TTS engine"]
    end
    
    listen --> tmpfile[("tmpfile\n(text storage)")]
    tmpfile --> chat
    chat --> speak
```

Sources:
- [llm/application/README.md]()
- [llm/application/sts_utils/listen]()

## Setup and Components

### Required Components

To use voice chat functionality, TinyChatEngine requires:

1. **whisper.cpp** - For speech recognition
2. **TTS engine** - Either piper (recommended) or espeak
3. **Support scripts** - Shell scripts in the `sts_utils` directory

```mermaid
graph TD
    subgraph "Voice Chat Dependencies"
        whisper["whisper.cpp\nSpeech Recognition"]
        tts["TTS System\n(piper or espeak)"]
        scripts["Support Scripts\n(listen, speak)"]
        model["whisper model\n(base.en)"]
    end
    
    subgraph "Main Components"
        chat["chat executable\nwith -v flag"]
    end
    
    whisper --> chat
    tts --> chat
    scripts --> chat
    model --> whisper
    patch["clean_up.patch"] --> whisper
```

Sources:
- [llm/application/README.md]()
- [llm/voicechat_setup.sh]()

### Automated Setup

The `voicechat_setup.sh` script automates the installation and configuration of all required components:

```bash
./llm/voicechat_setup.sh
```

This script performs the following steps:
1. Clones whisper.cpp and checks out a specific commit (a4bb2df)
2. Installs SDL2 library (platform-specific)
3. Applies the clean_up patch
4. Downloads the English speech recognition model
5. Compiles whisper.cpp (with CUDA support if available)
6. Sets up piper for text-to-speech
7. Compiles the TinyChatEngine chat application

Sources:
- [llm/voicechat_setup.sh]()

### Manual Setup

If you prefer to set up components manually:

1. **Set up whisper.cpp**:
   ```bash
   cd llm
   git clone https://github.com/ggerganov/whisper.cpp
   cd whisper.cpp
   git checkout a4bb2df

   # Install SDL2 (platform dependent)
   sudo apt-get install libsdl2-dev  # Linux
   brew install sdl2                  # macOS

   git apply ../application/sts_utils/clean_up.patch
   bash ./models/download-ggml-model.sh base.en

   # Compile with CUDA support if available
   WHISPER_CUBLAS=1 make -j stream
   # Or without CUDA
   make -j stream
   ```

2. **Set up text-to-speech**:
   ```bash
   mkdir TTS
   cd TTS
   wget https://github.com/rhasspy/piper/releases/download/v1.2.0/piper_arm64.tar.gz
   tar -xvzf piper_arm64.tar.gz
   
   # Download piper voice model
   wget "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/amy/medium/en_US-amy-medium.onnx" -O en_US-amy-medium.onnx
   wget "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/amy/medium/en_US-amy-medium.onnx.json" -O en_US-amy-medium.onnx.json
   ```

3. **Compile TinyChatEngine**:
   ```bash
   make -j chat
   ```

Sources:
- [llm/application/README.md]()
- [llm/voicechat_setup.sh]()

## Technical Implementation

### Speech Recognition

The system uses whisper.cpp for speech-to-text conversion through a bash script wrapper (`listen`). The script:

1. Runs the `stream` utility from whisper.cpp
2. Captures audio from the microphone
3. Processes it with configurable parameters
4. Outputs transcribed text to a temporary file

Key parameters in the default configuration:
- Model: `ggml-base.en.bin`
- Threads: 6
- Audio length: 30000ms (30 seconds)
- Voice activity detection threshold: 0.6

The `clean_up.patch` modifies whisper.cpp to:
- Reduce verbose logging output
- Simplify the output format
- Improve usability for voice chat integration

Sources:
- [llm/application/sts_utils/listen]()
- [llm/application/sts_utils/clean_up.patch]()

### Voice Chat Process Flow

```mermaid
sequenceDiagram
    participant User
    participant Chat as "chat executable"
    participant Listen as "listen script"
    participant Whisper as "whisper.cpp"
    participant Tmpfile as "tmpfile"
    participant LLM as "Language Model"
    participant Speak as "speak script"
    participant TTS as "TTS Engine"
    
    User->>Chat: Start with "./chat -v"
    Chat->>Listen: Execute listen script
    Listen->>Whisper: Run whisper.cpp/stream
    Note over Whisper: Records and processes audio
    Whisper->>Tmpfile: Write transcribed text
    Listen->>Chat: Return control
    Chat->>Tmpfile: Read transcribed text
    Chat->>LLM: Pass text to model
    Note over LLM: Generate response
    LLM->>Chat: Return generated text
    Chat->>Speak: Pass response text
    Speak->>TTS: Call TTS engine
    TTS->>User: Play synthesized speech
```

Sources:
- [llm/application/README.md]()

### Interaction Flow

1. The user launches TinyChatEngine with the voice flag: `./chat -v`
2. The system prompts the user to start speaking
3. The `listen` script is executed to capture and transcribe speech
4. Transcribed text is stored in a temporary file (`tmpfile`)
5. The main program reads this file and passes the content to the language model
6. The model generates a response
7. The response is passed to the `speak` script, which calls the TTS engine
8. The TTS engine converts the text to speech and plays it back

Sources:
- [llm/application/README.md]()

## Usage and Configuration

### Starting Voice Chat

To start the voice chat interface:

```bash
./chat -v      # On Linux/macOS
chat.exe -v    # On Windows
```

### Customizing Speech Recognition

To modify the speech recognition behavior, edit the `listen` script:

```bash
nano llm/application/sts_utils/listen
```

Key parameters you can adjust:
- `-t N`: Number of threads (default: 6)
- `--step N`: Audio step size in milliseconds
- `--length N`: Audio length in milliseconds (default: 30000)
- `-vth N`: Voice activity detection threshold (default: 0.6)
- `-c ID`: Capture device ID (default: 1)

Sources:
- [llm/application/sts_utils/listen]()

### Customizing Text-to-Speech

To configure the text-to-speech engine, edit the `speak` script. You can switch between piper and espeak, or adjust voice parameters based on your preference.

For piper, you can:
- Change the voice model
- Adjust speech rate
- Modify output format

Sources:
- [llm/application/README.md]()

## Troubleshooting

### Common Issues

| Issue | Possible Solutions |
|-------|-------------------|
| No speech recognition | • Check microphone connection<br>• Verify capture device ID in `listen` script<br>• Test microphone with another application |
| Poor transcription quality | • Speak clearly at a moderate pace<br>• Reduce background noise<br>• Try a different whisper model (medium/large) |
| TTS not working | • Ensure TTS engine is properly installed<br>• Check voice model files exist<br>• Verify audio output device is working |
| System performance issues | • Reduce number of threads<br>• Use smaller/quantized language models<br>• Close resource-intensive applications |

### Testing Components Separately

To test each component individually:

1. **Test speech recognition**:
   ```bash
   ./llm/application/sts_utils/listen
   cat tmpfile
   ```

2. **Test text-to-speech**:
   ```bash
   ./llm/application/sts_utils/speak "Hello, this is a test."
   ```

Sources:
- [llm/application/README.md]()

## Integration with TinyChatEngine Architecture

Voice chat sits at the application layer and interfaces with the model layer through the generation layer. It represents one of the three primary user interfaces in TinyChatEngine, alongside text chat and vision-language chat.

```mermaid
graph TD
    User([User]) <--> |"Speech Input/Output"| VoiceChat["Voice Chat\n(speech-to-speech)"]
    
    subgraph "Application Layer"
        VoiceChat
        TextChat["Text Chat\n(text-to-text)"]
        ImageChat["Vision-Language Chat\n(image+text input)"]
    end
    
    subgraph "Generation Layer"
        Generator["LLM Generation\n(LLaMAGenerate, etc)"]
    end
    
    subgraph "Model Layer"
        Models["Language Models\n(LLaMA, OPT, etc)"]
    end
    
    VoiceChat --> Generator
    TextChat --> Generator
    ImageChat --> Generator
    Generator --> Models
    Models --> Generator
    Generator --> VoiceChat
    Generator --> TextChat
    Generator --> ImageChat
```

Sources:
- System architecture diagram provided in the context

## Conclusion

The voice chat functionality in TinyChatEngine provides a natural speech-based interface for interacting with language models. By integrating whisper.cpp for speech recognition and piper/espeak for speech synthesis, it creates a seamless conversational experience that doesn't require text input or output.

For developing more complex applications or customizing the voice interaction further, you may need to modify the support scripts or adjust the language model parameters to suit your specific use case.

---

# Page: Vision-Language Chat

# Vision-Language Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/figures/vlm_demo/pedestrian.png](assets/figures/vlm_demo/pedestrian.png)
- [kernels/matmul.h](kernels/matmul.h)
- [llm/include/nn_modules/Int4llamaAttention.h](llm/include/nn_modules/Int4llamaAttention.h)
- [llm/scripts/llava.sh](llm/scripts/llava.sh)
- [llm/scripts/voice_llava.sh](llm/scripts/voice_llava.sh)
- [llm/src/nn_modules/cuda/LLaVAGenerate.cu](llm/src/nn_modules/cuda/LLaVAGenerate.cu)
- [llm/src/nn_modules/non_cuda/Int4llamaAttention.cc](llm/src/nn_modules/non_cuda/Int4llamaAttention.cc)
- [llm/src/nn_modules/non_cuda/LLaVAGenerate.cc](llm/src/nn_modules/non_cuda/LLaVAGenerate.cc)
- [llm/vila](llm/vila)
- [llm/voice_vila](llm/voice_vila)

</details>



This document explains how to use the vision-language capabilities in TinyChatEngine, which allow the model to understand and respond to queries about images. TinyChatEngine supports multimodal models like LLaVA and VILA, enabling chat interactions with both text and image inputs.

For text-only chat functionality, see [Text Chat](#5.1). For voice-enabled chat interfaces, see [Voice Chat](#5.2).

## 1. Overview

Vision-Language Chat enables multimodal interactions by combining:
1. A vision encoder (CLIP Vision Transformer) to process image inputs
2. A language model (LLaMA) to generate responses
3. A multimodal projector to connect visual and language features

This functionality allows users to provide an image along with text prompts and receive responses that demonstrate understanding of the image content.

```mermaid
flowchart LR
    User(["User"]) -- "Text + Image" --> App["Vision-Language Chat"]
    App -- "Image" --> VE["Vision Encoder (CLIP)"]
    App -- "Text" --> TT["Text Tokenization"]
    VE -- "Image Embeddings" --> MM["Multimodal Projector"]
    TT -- "Text Tokens" --> LLM["LLaMA Model"]
    MM -- "Projected Features" --> LLM
    LLM -- "Response" --> User
```

Sources:
- [llm/src/nn_modules/cuda/LLaVAGenerate.cu:69-346]()
- [llm/src/nn_modules/non_cuda/LLaVAGenerate.cc:69-341]()

## 2. Supported Models

TinyChatEngine supports two primary vision-language models:

| Model | Description | Variants |
|-------|-------------|----------|
| LLaVA | Large Language and Vision Assistant | LLaVA_7B |
| VILA | Vision-Language Assistant | VILA1.5_8B |

Both models are available in INT4 quantized versions for efficient on-device inference, as well as FP32 variants for higher accuracy when hardware resources permit.

Sources:
- [llm/vila:7]()
- [llm/scripts/llava.sh:7]()

## 3. System Architecture

The vision-language chat system follows a multi-stage pipeline:

```mermaid
flowchart TD
    subgraph "Image Processing"
        IMG["Image Input"] --> PRE["Image Preprocessing"]
        PRE --> CLIP["CLIP Vision Transformer"]
        CLIP --> EMB["Image Embeddings"]
    end
    
    subgraph "Text Processing"
        TXT["Text Input"] --> TOK["Tokenization"]
        TOK --> TID["Input IDs"]
    end
    
    subgraph "Multimodal Integration"
        EMB --> PROJ["Multimodal Projector"]
        PROJ --> FEAT["Projected Features"]
        TID --> COMB["Combined Input"]
        FEAT --> COMB
    end
    
    subgraph "Text Generation"
        COMB --> LLM["LLaMA Model"]
        LLM --> ATT["Self-Attention"]
        ATT --> GEN["Token Generation"]
        GEN --> OUT["Output Text"]
        
        GEN -- "Feedback Loop" --> ATT
    end
```

Sources:
- [llm/src/nn_modules/cuda/LLaVAGenerate.cu:125-176]()
- [llm/src/nn_modules/non_cuda/LLaVAGenerate.cc:125-176]()

## 4. Image Processing Pipeline

### 4.1 CLIP Model Configuration

The CLIP Vision Transformer uses the following configuration:

```
Image size: 336×336 pixels
Patch size: 14×14 pixels
Number of patches: 576 (24×24)
Projection dimension: 768
Multimodal projection dimension: 4096
```

These parameters determine how the image is processed by the vision encoder before being integrated with the language model.

Sources:
- [llm/src/nn_modules/cuda/LLaVAGenerate.cu:15-26]()
- [llm/src/nn_modules/non_cuda/LLaVAGenerate.cc:15-26]()

### 4.2 Image Loading and Preprocessing

The image processing pipeline follows these steps:

1. Load image from file or byte array
2. Preprocess image:
   - Resize to 336×336 pixels
   - Pad to square if necessary (with background color RGB 122, 116, 104)
   - Normalize pixel values using means [0.48145466, 0.48145466, 0.48145466] and standard deviations [0.26862954, 0.26862954, 0.26862954]
3. Forward pass through CLIP Vision Transformer
4. Obtain image embeddings (576 embeddings with 4096 dimensions each)

```mermaid
flowchart LR
    subgraph "Image Preprocessing"
        direction TB
        IMG["Raw Image"] --> LOAD["Load Image"]
        LOAD --> PAD["Pad to Square"]
        PAD --> RESIZE["Resize to 336×336"]
        RESIZE --> NORM["Normalize Pixels"]
    end
    
    subgraph "CLIP Vision Transformer"
        direction TB
        NORM --> PATCH["Split into Patches"]
        PATCH --> EMBED["Patch Embedding"]
        EMBED --> TRANS["Transformer Layers"]
        TRANS --> IMGEMB["Image Embeddings"]
    end
    
    IMGEMB --> FINAL["Final Embeddings\n(1×576×4096)"]
```

Sources:
- [llm/src/nn_modules/cuda/LLaVAGenerate.cu:348-605]()
- [llm/src/nn_modules/non_cuda/LLaVAGenerate.cc:348-483]()

## 5. Text Generation with Visual Context

### 5.1 Combining Text and Image Inputs

The system combines text and image inputs as follows:

1. Tokenize the text input using the LLaMA tokenizer
2. Process the image to obtain image embeddings
3. Combine text tokens and image embeddings into a single input for the language model

The multimodal input structure is:

```
[Text Tokens] + [Image Embeddings]
```

Where:
- Text tokens shape: `[1, 1, text_length]`
- Image embeddings shape: `[1, 576, 4096]`

Sources:
- [llm/src/nn_modules/cuda/LLaVAGenerate.cu:131-135]()
- [llm/src/nn_modules/non_cuda/LLaVAGenerate.cc:131-135]()

### 5.2 Generation Process

The generation process uses:

1. LLaMA model with combined text and image inputs
2. Autoregressive token generation with various sampling strategies
3. Key-value caching to improve performance for subsequent tokens

The diagram below shows the generation loop:

```mermaid
flowchart TD
    INPUT["Combined Input\n(Text + Image)"] --> MODEL["LLaMA Model"]
    MODEL --> LOGITS["Output Logits"]
    LOGITS --> SAMP["Token Sampling"]
    
    subgraph "Sampling Options"
        TEMP["Temperature"]
        TOPK["Top-K"]
        TOPP["Top-P"]
        REP["Repetition Penalty"]
    end
    
    SAMP --> TOKEN["Next Token"]
    TOKEN -- "End of Sequence?" --> DONE["Done"]
    TOKEN -- "Continue" --> CACHE["Update KV Cache"]
    
    TEMP --> SAMP
    TOPK --> SAMP
    TOPP --> SAMP
    REP --> SAMP
    
    CACHE --> MODEL
```

TinyChatEngine implements various sampling strategies controlled by generation parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| temp | Temperature for sampling | 0.7 |
| top_k | Limit to top K tokens | 40 |
| top_p | Nucleus sampling threshold | 0.95 |
| repeat_penalty | Penalty for repeating tokens | 1.1 |

Sources:
- [llm/src/nn_modules/cuda/LLaVAGenerate.cu:184-238]()
- [llm/src/nn_modules/non_cuda/LLaVAGenerate.cc:184-238]()

## 6. Command-Line Usage

TinyChatEngine provides easy-to-use shell scripts for vision-language chat interactions:

### 6.1 Basic Usage

To start a vision-language chat session:

```
# For LLaVA model
./llm/scripts/llava.sh path/to/image.jpg

# For VILA model
./llm/vila path/to/image.jpg
```

### 6.2 Voice Chat with Images

TinyChatEngine also supports voice chat with images:

```
# For LLaVA model with voice
./llm/scripts/voice_llava.sh path/to/image.jpg

# For VILA model with voice
./llm/voice_vila path/to/image.jpg
```

These scripts handle:
1. Displaying the image in the terminal (using termvisage)
2. Setting up the appropriate model and quantization
3. Processing the image and initiating the chat session

Sources:
- [llm/scripts/llava.sh:1-8]()
- [llm/scripts/voice_llava.sh:1-8]()
- [llm/vila:1-8]()
- [llm/voice_vila:1-8]()

## 7. Implementation Details

### 7.1 LLaVA Generation Core Function

The core function for vision-language generation is `LLaVAGenerate`, which handles:

1. Tokenizing the input text
2. Loading and preprocessing the image
3. Initializing the model with text tokens and image embeddings
4. Running the generation loop for producing the response
5. Handling voice output if enabled

The function supports different model types (INT4 or FP32) and can be used with both LLaVA and VILA models.

```mermaid
flowchart TD
    START["LLaVAGenerate Function"] --> TOK["Tokenize Input Text"]
    TOK --> IMGLOAD["Load & Process Image"]
    IMGLOAD --> MODEL{"Model Type?"}
    
    MODEL -- "INT4" --> INT4["Int4LlamaForCausalLM"]
    MODEL -- "FP32" --> FP32["Fp32LlamaForCausalLM"]
    
    INT4 --> FORWARD["Forward Pass"]
    FP32 --> FORWARD
    
    FORWARD --> GENERATE["Token Generation Loop"]
    GENERATE --> OUTPUT["Return Generated Text"]
    
    subgraph "Processing Options"
        VOICE["Voice Output"]
        INTERACTIVE["Interactive Mode"]
    end
    
    VOICE --> GENERATE
    INTERACTIVE --> GENERATE
```

Sources:
- [llm/src/nn_modules/cuda/LLaVAGenerate.cu:69-346]()
- [llm/src/nn_modules/non_cuda/LLaVAGenerate.cc:69-341]()

### 7.2 Image Embedding with CLIP

The system uses a CLIP Vision Transformer to convert images into embedding vectors:

1. The `load_image` function handles loading and preprocessing of images
2. `encode_image_with_clip` passes the preprocessed image through the CLIP model
3. `clip_image_preprocess` handles normalization and resizing

The result is a set of 576 image patch embeddings (24×24 patches) with 4096 dimensions each, which are provided to the LLaMA model.

Sources:
- [llm/src/nn_modules/cuda/LLaVAGenerate.cu:348-359]()
- [llm/src/nn_modules/cuda/LLaVAGenerate.cu:485-504]()
- [llm/src/nn_modules/non_cuda/LLaVAGenerate.cc:348-359]()

## 8. Practical Usage Examples

### Example 1: Basic Vision-Language Query

Ask the model to describe an image:
```
> ./llm/vila path/to/image.jpg
> What can you see in this image?
```

### Example 2: Detailed Analysis

Ask the model for specific information about an image:
```
> ./llm/vila path/to/image.jpg
> How many people are in this image? What are they doing?
```

### Example 3: Voice Interaction

Use voice chat for hands-free interaction:
```
> ./llm/voice_vila path/to/image.jpg
> Please describe what's happening in this picture.
```

## 9. Limitations and Considerations

When using vision-language chat:

1. **Image Size**: The models work best with images of reasonable size (preferably 336×336 or larger that will be resized)
2. **Content Limitations**: The models may not perfectly recognize:
   - Text within images
   - Small details
   - Multiple complex objects
3. **Performance**: Image processing adds computational overhead
   - INT4 quantized models are recommended for faster inference
   - First inference includes image processing time
   - Subsequent responses in the same session are faster as they reuse image embeddings

---

# Page: Generation Mechanism

# Generation Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/include/Generate.h](llm/include/Generate.h)
- [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc](llm/src/nn_modules/non_cuda/LLaMAGenerate.cc)

</details>



## Purpose and Scope

This document explains the text generation process in TinyChatEngine, covering how the library produces text outputs from language models. It details the generation pipeline, sampling strategies, and implementation for various model architectures. For information about specific attention mechanisms used in the models, see [Attention Mechanisms](#6.1). For details on the various sampling strategies available, see [Sampling Strategies](#6.2).

## Generation Process Overview

The generation mechanism in TinyChatEngine follows the standard autoregressive text generation approach used by modern language models while implementing various optimizations for on-device inference.

```mermaid
flowchart TD
    subgraph "Generation Process"
        A["User Input"] --> B["Tokenization"]
        B --> C["Model Inference"]
        C --> D["Logits Processing"]
        D --> E["Token Sampling"]
        E --> F["Token Selection"]
        F --> G["Output Token"]
        G -->|"Feedback Loop"| C
        G --> H["Generated Text"]
    end

    subgraph "Sampling Configuration"
        P1["Temperature"]
        P2["Top-K"]
        P3["Top-P (Nucleus)"]
        P4["Repetition Penalty"]
        P5["Frequency/Presence Penalty"]
        P6["Mirostat"]
    end

    P1 & P2 & P3 & P4 & P5 & P6 -->|"Affects"| E
```

Sources: [llm/include/Generate.h:48-72](), [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:137-158]()

## Text Generation Pipeline

The generation pipeline in TinyChatEngine follows these steps:

1. **Input Processing**: The user's input text is tokenized into token IDs
2. **Initial Inference**: The model processes the input tokens to generate logits
3. **Generation Loop**: For each new token:
   - Process model output logits
   - Apply sampling strategies
   - Select the next token
   - Feed the selected token back into the model
   - Repeat until stopping criteria is met

### Detailed Pipeline Implementation

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "Tokenizer"
    participant Generator as "Generator Function<br>(e.g., LLaMAGenerate)"
    participant Model as "Model<br>(Int4LlamaForCausalLM/Fp32LlamaForCausalLM)"
    participant Sampler as "Token Sampling Functions"
    
    User->>Generator: Input text
    Generator->>Tokenizer: Tokenize input
    Tokenizer->>Generator: Input token IDs
    
    loop Until completion
        Generator->>Model: Forward pass (token IDs)
        Model->>Generator: Logits
        Generator->>Sampler: Process logits with sampling parameters
        Sampler->>Generator: Selected token ID
        Generator->>Generator: Update context
        Generator->>User: Output token
    end
```

Sources: [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:18-259]()

### Key Generation Components

The generation process relies on several core components:

1. **Generation Parameters**: Configuration options defined in the `opt_params` struct
2. **Token Data Structures**: `OPT_token_data` and `OPT_token_data_array` manage token probabilities
3. **Model Inference**: Model-specific forward passes (e.g., `Int4LlamaForCausalLM::forward`)
4. **Sampling Functions**: Various functions to implement different sampling strategies
5. **KV-Cache Management**: Past key and value states that enable efficient generation

Sources: [llm/include/Generate.h:36-46](), [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:52-53]()

## Generation Parameters

The generation behavior is controlled by parameters defined in the `opt_params` struct:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `n_predict` | 128 | Maximum number of tokens to generate |
| `n_ctx` | 512 | Context size (window of tokens considered) |
| `n_batch` | 512 | Batch size for prompt processing |
| `top_k` | 40 | Number of highest probability tokens to keep (≤0 = disabled) |
| `top_p` | 0.95 | Cumulative probability threshold (1.0 = disabled) |
| `temp` | 0.80 | Temperature for sampling (1.0 = unchanged, <1.0 = more deterministic) |
| `repeat_penalty` | 1.10 | Penalty for repeating tokens (1.0 = disabled) |
| `repeat_last_n` | 64 | Number of past tokens to check for repetition |
| `frequency_penalty` | 0.0 | Penalty based on frequency of tokens (0.0 = disabled) |
| `presence_penalty` | 0.0 | Penalty based on presence of tokens (0.0 = disabled) |
| `mirostat` | 0 | Mirostat sampling algorithm version (0 = disabled) |

Sources: [llm/include/Generate.h:48-72]()

## Generation Functions

TinyChatEngine implements model-specific generation functions:

```mermaid
classDiagram
    class GenFunctions {
        LLaMAGenerate()
        GPTBigCodeGenerate()
        LLaVAGenerate()
        MistralGenerate()
        LLaMA3Generate()
        OPTGenerate()
    }
    
    class opt_params {
        int32_t seed
        int32_t n_predict
        int32_t n_ctx
        int32_t n_batch
        float temp
        int32_t top_k
        float top_p
        float repeat_penalty
        int32_t repeat_last_n
        float frequency_penalty
        float presence_penalty
        int mirostat
    }
    
    class OPT_token_data {
        int id
        float logit
        float p
    }
    
    class OPT_token_data_array {
        OPT_token_data* data
        size_t size
        bool sorted
    }
    
    GenFunctions --> opt_params : uses
    GenFunctions --> OPT_token_data_array : manipulates
```

Sources: [llm/include/Generate.h:100-119]()

### LLaMA Generation Implementation

The `LLaMAGenerate` function demonstrates the core generation loop:

1. Tokenize input text using the LLaMA tokenizer
2. Initialize token tracking data structures
3. Process initial prompt tokens
4. Enter generation loop:
   - Get logits from model forward pass
   - Create token candidates and apply penalties
   - Sample next token using configured strategy
   - Add token to output and repeat

Special handling exists for:
- KV-caching for efficient inference
- Model type detection (INT4 vs FP32)
- Special tokens and sequences
- Voice chat functionality

Sources: [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:18-259]()

## Sampling Strategies

TinyChatEngine implements several sampling strategies that can be used individually or combined:

### Available Samplers

```mermaid
flowchart TD
    subgraph "Sampling Functions"
        A["sample_token_greedy"] -->|"Select highest probability"| OUT["Token Selection"]
        B["sample_temperature"] -->|"Apply temperature"| OUT
        C["sample_top_k"] -->|"Keep top K tokens"| OUT
        D["sample_top_p"] -->|"Nucleus sampling"| OUT
        E["sample_typical"] -->|"Typical sampling"| OUT
        F["sample_tail_free"] -->|"Tail-free sampling"| OUT
        G["sample_token_mirostat"] -->|"Mirostat v1"| OUT
        H["sample_token_mirostat_v2"] -->|"Mirostat v2"| OUT
    end
    
    subgraph "Penalty Functions"
        P1["sample_repetition_penalty"] -->|"Penalize repeated tokens"| POUT["Modified Logits"]
        P2["sample_frequency_and_presence_penalties"] -->|"Apply frequency/presence penalties"| POUT
    end
    
    POUT --> A & B & C & D & E & F & G & H
```

Sources: [llm/include/Generate.h:74-98](), [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:129-158]()

### Sampling Selection Logic

The code in `LLaMAGenerate.cc` shows how sampling strategies are applied in sequence:

1. First, apply repetition and frequency/presence penalties
2. Then, choose sampling method:
   - If temperature <= 0, use greedy sampling
   - If mirostat enabled, use appropriate mirostat version
   - Otherwise, apply standard sampling cascade:
     - Apply top-k filtering
     - Apply tail-free sampling
     - Apply typical sampling
     - Apply top-p filtering
     - Apply temperature
     - Sample token from resulting distribution

Sources: [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:137-158]()

## Model-Specific Generation Differences

While the core generation mechanism is similar across models, there are model-specific differences:

| Model Family | Generation Function | Special Handling |
|--------------|---------------------|-----------------|
| LLaMA/LLaMA3 | `LLaMAGenerate`/`LLaMA3Generate` | CodeLLaMA special token detection |
| GPTBigCode/StarCoder | `GPTBigCodeGenerate` | Different attention mechanism |
| Mistral | `MistralGenerate` | Sliding window attention |
| LLaVA/VILA | `LLaVAGenerate` | Image processing with CLIP |

Sources: [llm/include/Generate.h:100-119]()

## Generation Performance Optimizations

TinyChatEngine implements several optimizations to make generation efficient on resource-constrained devices:

1. **KV-Cache Management**: Storing past key-value states to avoid recomputation
2. **Batch Processing**: Efficient handling of prompt tokens in batches
3. **Quantization Support**: INT4/INT8 model support for faster inference
4. **Model-specific Paths**: Specialized code paths for different model architectures

```mermaid
flowchart TD
    subgraph "Generation Optimizations"
        KV["KV-Cache"] -->|"Avoid recomputation"| PERF["Generation Performance"]
        QUANT["Quantization<br>(INT4/INT8)"] -->|"Reduce compute"| PERF
        BATCH["Batch Processing"] -->|"Efficient prompt handling"| PERF 
        SPEC["Model-Specific Paths"] -->|"Specialized optimization"| PERF
    end
```

Sources: [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:52-53](), [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:60-101]()

## Generation Flow Integration

The generation mechanism integrates with the broader TinyChatEngine system as follows:

```mermaid
flowchart TB
    subgraph "Application Layer"
        CHAT["chat.cc"]
        VOICE["voice_chat"]
        VILA["vila"]
    end
    
    subgraph "Generation Layer"
        LLAMAGEN["LLaMAGenerate"]
        LLAMA3GEN["LLaMA3Generate"]
        GPTGEN["GPTBigCodeGenerate"]
        MISTRALGEN["MistralGenerate"]
        LLAVAGEN["LLaVAGenerate"]
    end
    
    subgraph "Model Layer"
        INT4LLAMA["Int4LlamaForCausalLM"]
        FP32LLAMA["Fp32LlamaForCausalLM"]
        INT4OPT["Int4OPTForCausalLM"]
        FP32OPT["Fp32OPTForCausalLM"]
        GPT["Fp32GPTBigCodeForCausalLM"]
    end
    
    CHAT --> LLAMAGEN & LLAMA3GEN & GPTGEN & MISTRALGEN
    VOICE --> LLAMAGEN & LLAMA3GEN & MISTRALGEN
    VILA --> LLAVAGEN
    
    LLAMAGEN --> INT4LLAMA & FP32LLAMA
    GPTGEN --> GPT
    LLAVAGEN --> INT4LLAMA & FP32LLAMA
    MISTRALGEN --> INT4LLAMA & FP32LLAMA
```

Sources: [llm/include/Generate.h:100-119]()

## Conclusion

The generation mechanism in TinyChatEngine provides a flexible and efficient system for text generation across multiple model architectures. It supports various sampling strategies that can be configured through generation parameters and implements performance optimizations to enable efficient on-device inference.

For more detailed information about specific aspects of the generation mechanism, please refer to:
- [Attention Mechanisms](#6.1) for details on the attention mechanisms used in different models
- [Sampling Strategies](#6.2) for a deeper explanation of the available sampling methods
- [Performance Optimizations](#7) for more information about the performance optimizations implemented in TinyChatEngine

---

# Page: Attention Mechanisms

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/figures/vlm_demo/pedestrian.png](assets/figures/vlm_demo/pedestrian.png)
- [kernels/matmul.h](kernels/matmul.h)
- [llm/include/nn_modules/Int4llamaAttention.h](llm/include/nn_modules/Int4llamaAttention.h)
- [llm/src/nn_modules/non_cuda/Int4llamaAttention.cc](llm/src/nn_modules/non_cuda/Int4llamaAttention.cc)
- [llm/vila](llm/vila)
- [llm/voice_vila](llm/voice_vila)

</details>



## Purpose & Overview

This document describes the attention mechanisms implemented in TinyChatEngine, a critical component of transformer-based language models like LLaMA, Mistral, GPT-BigCode, and OPT. Attention mechanisms allow models to focus on relevant parts of input sequences when generating output tokens.

TinyChatEngine implements several optimized attention variants with support for different precision formats (FP32, INT8, INT4) and hardware targets. For information about the generation pipeline that uses these attention mechanisms, see [Generation Mechanism](#6).

## Attention Flow in TinyChatEngine

```mermaid
flowchart TD
    subgraph "Attention Process"
        input["Hidden States"] --> qproj["Query Projection"]
        input --> kproj["Key Projection"] 
        input --> vproj["Value Projection"]
        
        qproj --> qstate["Query States"]
        kproj --> kstate["Key States"]
        vproj --> vstate["Value States"]
        
        qstate --> rotary["Rotary Position\nEmbedding"]
        kstate --> rotary
        
        rotary --> |"Q'"|qk["Q·K^T Matrix\nMultiplication"]
        rotary --> |"K'"|kvcache["Key-Value Cache"]
        vstate --> kvcache
        
        kvcache --> |"K'"|qk
        qk --> |"QK"|scale["Scale (1/√d)"]
        scale --> mask["Apply Attention Mask"]
        mask --> softmax["Softmax"]
        
        softmax --> |"Attention Weights"|pv["Attention·V Matrix\nMultiplication"]
        kvcache --> |"V"|pv
        
        pv --> oproj["Output Projection"]
        oproj --> output["Attention Output"]
    end
    
    class qk,softmax,kvcache important;
```

Sources: [llm/src/nn_modules/non_cuda/Int4llamaAttention.cc:288-442](), [llm/include/nn_modules/Int4llamaAttention.h:3-91]()

## Attention Mechanism Variants

```mermaid
classDiagram
    class AttentionBase {
        <<interface>>
        +forward()
    }
    
    class LlamaAttention {
        +shape()
        +unshape()
        +repeat() 
        +rotary_pos_emb
        +q_proj, k_proj, v_proj, o_proj
        +qk_bmm, pv_bmm
    }
    
    class Int4llamaAttention {
        +forward()
        +int4 weights
        +optimized matmul
    }
    
    class Fp32LlamaAttention {
        +forward()
        +fp32 weights
    }
    
    class MistralAttention {
        +sliding_window
        +forward()
    }
    
    class GPTBigCodeAttention {
        +alibi attention bias
        +forward()
    }
    
    AttentionBase <|-- LlamaAttention
    AttentionBase <|-- MistralAttention
    AttentionBase <|-- GPTBigCodeAttention
    LlamaAttention <|-- Int4llamaAttention
    LlamaAttention <|-- Fp32LlamaAttention
```

Sources: [llm/include/nn_modules/Int4llamaAttention.h:54-91](), [llm/src/nn_modules/non_cuda/Int4llamaAttention.cc:36-442]()

## Key Components

### 1. Linear Projections

The attention mechanism begins with three linear projections of the input hidden states:

- **Query Projection**: Projects input to query representation
- **Key Projection**: Projects input to key representation
- **Value Projection**: Projects input to value representation

For INT4 quantized models, these projections use optimized matrix multiplication routines:

```
Matrix3D<float> query_states_unshape(query_states_unshape_arr, b, sqlen, embed_dim);
this->q_proj.forward(input.hidden_states, query_states_unshape);
```

Sources: [llm/src/nn_modules/non_cuda/Int4llamaAttention.cc:320-323](), [llm/src/nn_modules/non_cuda/Int4llamaAttention.cc:340-352]()

### 2. Multi-head Attention

Input vectors are reshaped into multiple attention heads, allowing the model to focus on different parts of the sequence:

```mermaid
flowchart LR
    subgraph "Multi-head Attention"
        input["Hidden States\n[1, seq_len, hidden_dim]"] --> qkv["Linear Projections\nQ, K, V"]
        
        qkv --> reshape["Reshape"]
        reshape --> mh["Multiple Heads\n[num_heads, seq_len, head_dim]"]
        
        mh --> attn_calc["Attention Calculation\nper Head"]
        attn_calc --> concat["Concatenate Results"]
        concat --> output["Output Projection\n[1, seq_len, hidden_dim]"]
    end
    
    class mh,attn_calc important;
```

The `shape()` and `unshape()` methods handle the reshaping of tensors for multi-head processing:

```cpp
// Reshape from [1, sqlen, embed_dim] to [num_heads, sqlen, head_dim]
this->shape(query_states_unshape, query_states, this->num_heads, this->head_dim, sqlen);

// Reshape back from [num_heads, sqlen, head_dim] to [1, sqlen, embed_dim]
this->unshape(attn_output, attn_output_transpose, this->num_heads, this->head_dim, sqlen);
```

Sources: [llm/src/nn_modules/non_cuda/Int4llamaAttention.cc:95-112](), [llm/src/nn_modules/non_cuda/Int4llamaAttention.cc:147-164](), [llm/src/nn_modules/non_cuda/Int4llamaAttention.cc:324-325](), [llm/src/nn_modules/non_cuda/Int4llamaAttention.cc:427-428]()

### 3. Grouped-Query Attention

TinyChatEngine supports Grouped-Query Attention (GQA), where multiple query heads share the same key and value heads, reducing computation and memory requirements:

```mermaid
flowchart TD
    subgraph "Grouped-Query Attention"
        q["Query Heads\n(num_heads)"]
        k["Key Heads\n(num_kv_heads)"]
        v["Value Heads\n(num_kv_heads)"]
        
        k --> repeat["Repeat Keys"]
        v --> repeat_v["Repeat Values"]
        
        repeat --> k_expanded["Expanded Keys\n(num_heads)"]
        repeat_v --> v_expanded["Expanded Values\n(num_heads)"]
        
        q --> attn["Attention Calculation"]
        k_expanded --> attn
        v_expanded --> attn
    end
    
    class repeat,repeat_v important;
```

The `repeat()` method duplicates key and value heads when num_kv_heads < num_heads:

```cpp
// Repeat KV
Matrix3D<float> final_value_states(final_value_states_arr, this->num_heads, tgz, this->head_dim);
Matrix3D<float> final_key_states(final_key_states_arr, this->num_heads, tgz, this->head_dim);
this->repeat(final_GQA_value_states, final_value_states, this->num_heads, this->num_kv_heads, tgz, this->head_dim);
this->repeat(final_GQA_key_states, final_key_states, this->num_heads, this->num_kv_heads, tgz, this->head_dim);
```

Sources: [llm/src/nn_modules/non_cuda/Int4llamaAttention.cc:166-184](), [llm/src/nn_modules/non_cuda/Int4llamaAttention.cc:390-393]()

### 4. Position Encoding

TinyChatEngine implements Rotary Position Embedding (RoPE) for position-aware attention:

```cpp
// Rotate position
int start_idx = 0;
if (input.has_past_key_value) start_idx = input.past_key.m_dim_y;
this->rotary_pos_emb.forward(query_states, key_states, start_idx, sqlen);
```

RoPE applies a rotation to the query and key vectors based on their position in the sequence, helping the model understand relative positions.

Sources: [llm/src/nn_modules/non_cuda/Int4llamaAttention.cc:356-358](), [llm/src/nn_modules/non_cuda/Int4llamaAttention.cc:219-226]()

### 5. Attention Calculation

The core of the attention mechanism involves:

1. **Query-Key Multiplication**: Computes the similarity between query and key vectors
2. **Scaling**: Divides by square root of dimension to prevent softmax saturation
3. **Masking**: Applies attention mask to prevent attending to invalid positions
4. **Softmax**: Normalizes attention weights
5. **Weighted Value Aggregation**: Computes weighted sum of value vectors

```cpp
// QK_BMM (Batch Matrix Multiplication)
Matrix3D<float> attn_weights(attn_weights_arr, this->num_heads, sqlen, tgz);
this->qk_bmm.forward(query_states, final_key_states, attn_weights);

// Add mask
batch_Add(attn_weights, input.attention_mask, attn_weights);
for (int i = 0; i < attn_weights.length(); i++) {
    if (std::isinf(attn_weights.m_data[i])) {
        attn_weights.m_data[i] = std::numeric_limits<float>::lowest();
    }
}

// Softmax QK
Matrix3D<float> attn_probs(attn_weights_arr, this->num_heads, sqlen, tgz);
softmax(attn_weights, attn_probs, 2);

// PV_BMM (Batch Matrix Multiplication)
Matrix3D<float> attn_output(attn_output_arr, this->num_heads, sqlen, this->head_dim);
this->pv_bmm.forward_weight_untransposed(attn_probs, final_value_states, attn_output);
```

Sources: [llm/src/nn_modules/non_cuda/Int4llamaAttention.cc:396-425]()

### 6. Key-Value Caching

For efficient autoregressive generation, TinyChatEngine implements key-value caching to reuse computed key and value vectors from previous steps:

```mermaid
flowchart TD
    subgraph "Key-Value Caching"
        input["New Token\nInput"] --> qproj["Query Projection"]
        input --> kproj["Key Projection"]
        input --> vproj["Value Projection"]
        
        kproj --> knew["New Key Vector"]
        vproj --> vnew["New Value Vector"]
        
        cache["K-V Cache\n(Previous Tokens)"] --> kcat["Concatenate Keys"]
        cache --> vcat["Concatenate Values"]
        
        knew --> kcat
        vnew --> vcat
        
        kcat --> kcache["Updated K Cache"]
        vcat --> vcache["Updated V Cache"]
        
        kcache --> attention["Attention\nCalculation"]
        vcache --> attention
        qproj --> attention
        
        kcache --> newcache["Store Updated Cache"]
        vcache --> newcache
    end
    
    class cache,newcache important;
```

The cache management code handles both creation and updating of the key-value cache:

```cpp
// Concate with past key, value if exists
int tgz = sqlen;
if (input.has_past_key_value) {
    // Reuse k, v, self_attention
    assert(input.past_key.m_dim_z == this->head_dim);
    tgz += input.past_key.m_dim_y;
    float *val_ptr = ret_value_states, *key_ptr = ret_key_states;
    int past_block = input.past_key.m_dim_y * input.past_key.m_dim_z;
    int sq_block = sqlen * this->head_dim;
    for (int i = 0; i < input.past_key.m_dim_x; i++) {
        memcpy(val_ptr, &input.past_value.m_data[past_block * i], past_block * sizeof(float));
        val_ptr += past_block;
        memcpy(val_ptr, &value_states.m_data[sq_block * i], sq_block * sizeof(float));
        val_ptr += sq_block;
        memcpy(key_ptr, &input.past_key.m_data[past_block * i], past_block * sizeof(float));
        key_ptr += past_block;
        memcpy(key_ptr, &key_states.m_data[sq_block * i], sq_block * sizeof(float));
        key_ptr += sq_block;
    }
} else {
    // Put the data into the buffer
    memcpy(ret_value_states, value_states_arr, (this->num_kv_heads * tgz * this->head_dim) * sizeof(float));
    memcpy(ret_key_states, key_states_arr, (this->num_kv_heads * tgz * this->head_dim) * sizeof(float));
}
```

Sources: [llm/src/nn_modules/non_cuda/Int4llamaAttention.cc:361-387](), [llm/src/nn_modules/non_cuda/Int4llamaAttention.cc:438-439]()

## Model-Specific Attention Variants

TinyChatEngine implements different attention variants for each supported model:

| Attention Variant | Model | Features |
|-------------------|-------|----------|
| LlamaAttention | LLaMA, LLaMA3 | Rotary positional embeddings, grouped-query attention |
| MistralAttention | Mistral | Sliding window attention, rotary positional embeddings |
| GPTBigCodeAttention | StarCoder, GPT-BigCode | ALiBi positional bias |

Each variant is optimized for different hardware targets (x86, ARM, CUDA) and precision formats (FP32, INT8, INT4).

Sources: [llm/include/nn_modules/Int4llamaAttention.h]()

## Performance Optimizations

TinyChatEngine implements several optimizations to improve attention computation performance:

1. **Quantization**: Support for INT4 and INT8 weights to reduce memory footprint and improve computation speed
2. **Batch Matrix Multiplication**: Optimized matrix multiplication routines for different hardware targets
3. **Memory Reuse**: Preallocated buffers to avoid dynamic memory allocation during inference
4. **Parallelization**: Multi-threaded implementations for matrix operations
5. **Hardware-Specific Optimizations**: CUDA for NVIDIA GPUs, NEON for ARM processors, and AVX2 for x86 processors

For details on matrix multiplication optimizations used by attention mechanisms, see [Linear Operations](#7.3).

Sources: [llm/src/nn_modules/non_cuda/Int4llamaAttention.cc:36-92](), [kernels/matmul.h:109-154]()

## Integration with Generation Pipeline

The attention mechanism is a key component of the decoder layer in transformer-based language models. Its output is passed to feed-forward networks and ultimately contributes to the next token prediction. For details on how attention fits into the overall generation process, see [Sampling Strategies](#6.2).

---

# Page: Sampling Strategies

# Sampling Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/include/Generate.h](llm/include/Generate.h)
- [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc](llm/src/nn_modules/non_cuda/LLaMAGenerate.cc)

</details>



## Introduction

This document details the sampling strategies implemented in TinyChatEngine for text generation. Sampling strategies are algorithmic methods used to select the next token during the text generation process. They control the trade-off between creativity (randomness) and determinism in the generated text.

For information about the overall generation mechanism, see [Generation Mechanism](#6), and for attention mechanisms specifically, see [Attention Mechanisms](#6.1).

Sources: [llm/include/Generate.h:58-71](), [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:105-159]()

## Overview of Sampling Process

The sampling process in TinyChatEngine works by first running the language model to generate logits (unnormalized probabilities) for all possible next tokens. Various sampling strategies are then applied to these logits to select the next token based on the specified generation parameters.

```mermaid
flowchart TD
    A["Model Output Logits"] --> B["Apply Penalties"]
    B --> C{"temp <= 0?"}
    C -->|"Yes"| D["Greedy Sampling\nsample_token_greedy"]
    C -->|"No"| E{"mirostat enabled?"}
    
    E -->|"Yes (mirostat=1)"| F["Mirostat v1\nsample_token_mirostat"]
    E -->|"Yes (mirostat=2)"| G["Mirostat v2\nsample_token_mirostat_v2"]
    E -->|"No"| H["Temperature Sampling\nsample_temperature"]
    
    H --> I["Top-K Sampling\nsample_top_k"]
    I --> J["Tail-Free Sampling\nsample_tail_free"]
    J --> K["Typical Sampling\nsample_typical"]
    K --> L["Top-P Sampling\nsample_top_p"]
    L --> M["Final Token Selection\nsample_token"]
    
    D & F & G & M --> N["Selected Token ID"]
```

Sources: [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:105-159]()

## Generation Parameters

TinyChatEngine provides a comprehensive set of parameters to control the generation process, defined in the `opt_params` structure:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `temp` | 0.80 | Temperature for sampling (1.0 = disabled) |
| `top_k` | 40 | Max tokens to consider (≤0 uses vocab size) |
| `top_p` | 0.95 | Nucleus sampling threshold (1.0 = disabled) |
| `tfs_z` | 1.00 | Tail-free sampling parameter (1.0 = disabled) |
| `typical_p` | 1.00 | Typical sampling parameter (1.0 = disabled) |
| `repeat_penalty` | 1.10 | Penalty for repeated tokens (1.0 = disabled) |
| `repeat_last_n` | 64 | Number of past tokens to penalize (0 = disabled, -1 = context size) |
| `frequency_penalty` | 0.00 | Penalty based on token frequency (0.0 = disabled) |
| `presence_penalty` | 0.00 | Penalty based on token presence (0.0 = disabled) |
| `mirostat` | 0 | Mirostat algorithm (0 = disabled, 1 = mirostat, 2 = mirostat 2.0) |
| `mirostat_tau` | 5.00 | Mirostat target entropy |
| `mirostat_eta` | 0.10 | Mirostat learning rate |

Sources: [llm/include/Generate.h:48-72]()

## Basic Sampling Strategies

### Greedy Decoding

The simplest strategy that always selects the token with the highest probability. This is deterministic but can lead to repetitive or low-quality text.

```mermaid
graph LR
    A["Token Logits"] --> B["Find Maximum Logit"]
    B --> C["Return Token ID with Max Logit"]
```

This strategy is used when `temp` ≤ 0 and is implemented in the `sample_token_greedy` function.

Sources: [llm/include/Generate.h:80](), [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:137-138]()

### Temperature Sampling

Temperature sampling adjusts the probability distribution of the next token. A higher temperature makes the distribution more uniform (more randomness), while a lower temperature makes it more peaked (less randomness).

```mermaid
graph LR
    A["Token Logits"] --> B["Divide Logits by Temperature"]
    B --> C["Apply Softmax"]
    C --> D["Return Sampled Token ID"]
```

This strategy is applied when `temp` > 0 and is implemented in the `sample_temperature` function.

Sources: [llm/include/Generate.h:82](), [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:156]()

### Top-K Sampling

Top-K sampling restricts token selection to the K most likely tokens, which helps avoid selecting tokens with very low probabilities.

```mermaid
graph LR
    A["Token Logits"] --> B["Sort Tokens by Probability"]
    B --> C["Keep Top K Tokens"]
    C --> D["Normalize Probabilities"]
    D --> E["Return Sampled Token ID"]
```

This strategy is applied with the `top_k` parameter and is implemented in the `sample_top_k` function.

Sources: [llm/include/Generate.h:88](), [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:152]()

### Top-P (Nucleus) Sampling

Top-P sampling keeps tokens whose cumulative probability exceeds the threshold P, which dynamically adjusts the number of candidate tokens based on their probabilities.

```mermaid
graph LR
    A["Token Logits"] --> B["Sort Tokens by Probability"]
    B --> C["Accumulate Probabilities"]
    C --> D["Keep Tokens Until Sum >= P"]
    D --> E["Normalize Probabilities"]
    E --> F["Return Sampled Token ID"]
```

This strategy is applied with the `top_p` parameter and is implemented in the `sample_top_p` function.

Sources: [llm/include/Generate.h:98](), [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:155]()

## Advanced Sampling Strategies

### Repetition Penalty

This strategy penalizes tokens that have appeared in the recent context, reducing the likelihood of repetitive text.

```mermaid
graph TD
    A["Token Logits"] --> B["Identify Tokens in Recent Context"]
    B --> C["For Each Token in Context"]
    C --> D{"Logit > 0?"}
    D -->|"Yes"| E["Divide Logit by Penalty"]
    D -->|"No"| F["Multiply Logit by Penalty"]
    E & F --> G["Apply to All Context Tokens"]
    G --> H["Return Modified Logits"]
```

This strategy is applied with the `repeat_penalty` parameter and is implemented in the `sample_repetition_penalty` function.

Sources: [llm/include/Generate.h:74](), [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:130-131]()

### Frequency and Presence Penalties

These penalties adjust token probabilities based on their frequency (how many times they appear) and presence (whether they appear at all) in the recent context.

```mermaid
graph LR
    A["Token Logits"] --> B["Calculate Token Frequency in Context"]
    B --> C["Apply Frequency Penalty (frequency * alpha_frequency)"]
    C --> D["Apply Presence Penalty (presence * alpha_presence)"]
    D --> E["Return Modified Logits"]
```

This strategy is applied with the `frequency_penalty` and `presence_penalty` parameters and is implemented in the `sample_frequency_and_presence_penalties` function.

Sources: [llm/include/Generate.h:77-78](), [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:132-134]()

### Tail-Free Sampling

Tail-free sampling removes the "tail" of the distribution, focusing on tokens with higher probabilities while dynamically determining the cutoff based on the distribution shape.

```mermaid
graph LR
    A["Token Logits"] --> B["Sort by Probability"]
    B --> C["Calculate Second Derivative of CDF"]
    C --> D["Keep Tokens with Derivative <= Z"]
    D --> E["Normalize Probabilities"]
    E --> F["Return Sampled Token ID"]
```

This strategy is applied with the `tfs_z` parameter and is implemented in the `sample_tail_free` function.

Sources: [llm/include/Generate.h:94](), [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:153]()

### Typical Sampling

Typical sampling selects tokens that have probabilities close to the expected entropy of the distribution, promoting more "typical" outputs.

```mermaid
graph LR
    A["Token Logits"] --> B["Calculate Entropy"]
    B --> C["Keep Tokens with Probabilities Close to Expected"]
    C --> D["Normalize Probabilities"]
    D --> E["Return Sampled Token ID"]
```

This strategy is applied with the `typical_p` parameter and is implemented in the `sample_typical` function.

Sources: [llm/include/Generate.h:96](), [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:154]()

### Mirostat Algorithms

Mirostat algorithms (v1 and v2) dynamically adjust sampling parameters to maintain a target entropy level, providing consistent randomness throughout the generation.

```mermaid
graph TD
    A["Token Logits"] --> B["Apply Temperature Sampling"]
    B --> C{"Mirostat Version?"}
    C -->|"v1"| D["Calculate Entropy Surprise"]
    C -->|"v2"| E["Estimate Token Entropy"]
    D --> F["Adjust Sampling Mu Parameter"]
    E --> G["Adjust Sampling Mu Parameter"]
    F & G --> H["Return Sampled Token ID"]
```

These strategies are applied when `mirostat` is set to 1 or 2 and are implemented in the `sample_token_mirostat` and `sample_token_mirostat_v2` functions.

Sources: [llm/include/Generate.h:90-92](), [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:140-149]()

## TinyChatEngine Sampling Pipeline

The full sampling pipeline in TinyChatEngine combines these strategies in a specific sequence for optimal text generation:

```mermaid
graph TD
    A["Model Output Logits"] --> B["Create Token Candidates Array"]
    B --> C["Apply Repetition Penalty"]
    C --> D["Apply Frequency and Presence Penalties"]
    D --> E{"Temperature <= 0?"}
    
    E -->|"Yes"| F["Greedy Sampling"]
    
    E -->|"No"| G{"Mirostat Enabled?"}
    
    G -->|"Yes"| H["Apply Temperature"]
    H --> I{"Mirostat Version?"}
    I -->|"v1"| J["Mirostat v1 Sampling"]
    I -->|"v2"| K["Mirostat v2 Sampling"]
    
    G -->|"No"| L["Apply Top-K Sampling"]
    L --> M["Apply Tail-Free Sampling"]
    M --> N["Apply Typical Sampling"]
    N --> O["Apply Top-P Sampling"]
    O --> P["Apply Temperature Sampling"]
    P --> Q["Final Token Sampling"]
    
    F & J & K & Q --> R["Selected Token ID"]
    R --> S["Add to Generation"]
    S --> T["Update Context"]
    T --> U["Repeat Until Complete"]
```

Sources: [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:120-159]()

## Code Implementation Details

TinyChatEngine implements these sampling strategies in the `Generate.h` header file and uses them in the generation functions such as `LLaMAGenerate`, `GPTBigCodeGenerate`, `LLaVAGenerate`, `MistralGenerate`, and `LLaMA3Generate`.

The core sampling process is implemented in the `LLaMAGenerate` function, where the model output logits are processed through various sampling strategies to select the next token:

1. First, penalties are applied to the logits
2. Then, based on the temperature parameter:
   - If `temp` ≤ 0, greedy sampling is used
   - If `mirostat` is enabled, the corresponding mirostat algorithm is used
   - Otherwise, a sequence of sampling strategies is applied: top-k, tail-free, typical, top-p, and temperature

The selected token is then added to the generated text, and the process repeats until the specified number of tokens is generated or an end condition is met.

Sources: [llm/include/Generate.h:58-159](), [llm/src/nn_modules/non_cuda/LLaMAGenerate.cc:105-159]()

## Recommended Configurations

Here are some recommended configurations for different use cases:

**Deterministic Output (e.g., for coding or factual responses)**
- `temp`: 0.0 (uses greedy sampling)
- `repeat_penalty`: 1.1-1.2

**Creative Text Generation (e.g., for stories)**
- `temp`: 0.7-0.9
- `top_p`: 0.9
- `repeat_penalty`: 1.1

**Balanced Output (general use case)**
- `temp`: 0.8
- `top_k`: 40
- `top_p`: 0.95
- `repeat_penalty`: 1.1
- `repeat_last_n`: 64

**Consistent Randomness (e.g., for interactive applications)**
- `mirostat`: 2
- `mirostat_tau`: 5.0
- `mirostat_eta`: 0.1

Sources: [llm/include/Generate.h:48-72]()

---

# Page: Performance Optimizations

# Performance Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [kernels/neon/matmul_neon_int8_int4.cc](kernels/neon/matmul_neon_int8_int4.cc)

</details>



TinyChatEngine implements a comprehensive set of performance optimizations designed to enable efficient inference of Large Language Models (LLMs) and Vision-Language Models (VLMs) on resource-constrained edge devices. This page documents the key performance optimization techniques employed across different hardware targets. For more specific details, see [ARM NEON Optimizations](#7.1), [CUDA Optimizations](#7.2), and [Linear Operations](#7.3).

## Model Compression Techniques

TinyChatEngine leverages two primary model compression techniques:

### SmoothQuant

SmoothQuant smooths activation outliers by migrating quantization difficulty from activations to weights through mathematically equivalent transformations. This technique is particularly effective for int8 quantization.

### Activation-aware Weight Quantization (AWQ)

AWQ protects important weight channels by analyzing activation magnitudes rather than the weights themselves. This enables aggressive 4-bit quantization with minimal accuracy loss.

Sources: [README.md:21-27]()

## Hardware-Specific Optimizations

```mermaid
graph TD
    A["TinyChatEngine Backend Support"] --> B["x86_backend"]
    A --> C["arm_backend"]
    A --> D["cuda_backend"]
    A --> E["metal_backend"]
    
    B --> B1["AVX2 SIMD Intrinsics"]
    B --> B2["QM_x86 Weight Layout"]
    B --> B3["W4A32/W4A8/W8A8 Support"]
    
    C --> C1["NEON SIMD Intrinsics"]
    C --> C2["QM_ARM Weight Layout"]
    C --> C3["W4A32/W4A8/W8A8 Support"]
    
    D --> D1["CUDA Kernels"]
    D --> D2["QM_CUDA Weight Layout"]
    D --> D3["W4A16 Support"]
    
    E --> E1["Metal Compute Shaders"]
    E --> E2["QM_METAL Weight Layout"]
```

TinyChatEngine provides optimized backends for multiple hardware targets:

### x86 (Intel/AMD) Optimizations

The x86 backend utilizes AVX2 instructions for 256-bit SIMD operations, significantly accelerating matrix multiplications through vectorized computation. The implementation includes custom weight layouts optimized for AVX2 operations.

### ARM (Apple M1/M2, Raspberry Pi) Optimizations

The ARM backend leverages NEON SIMD instructions for efficient vector operations. As shown in the `matmul_neon_int8_int4.cc` file, TinyChatEngine implements highly optimized matrix multiplication routines specific to ARM architectures.

### CUDA (NVIDIA GPU) Optimizations

The CUDA backend supports NVIDIA GPUs with compute capability ≥ 6.1, enabling efficient parallel matrix operations through specialized CUDA kernels optimized for tensor core operations where available.

### Apple Metal Optimizations

For Apple Silicon devices, TinyChatEngine provides a Metal backend that leverages the unified memory architecture and GPU compute capabilities of M1/M2 chips.

Sources: [README.md:207-217]()

## Precision and Quantization Support

TinyChatEngine supports multiple precision formats:

| Precision | Description | Hardware Support |
|-----------|-------------|------------------|
| FP32 | 32-bit floating point | x86, ARM |
| W4A16 | 4-bit weights, 16-bit activations | NVIDIA GPU |
| W4A32 | 4-bit weights, 32-bit activations | x86, ARM |
| W4A8 | 4-bit weights, 8-bit activations | x86, ARM |
| W8A8 | 8-bit weights, 8-bit activations | x86, ARM |

Sources: [README.md:207-215]()

## Device-specific Weight Layout Optimization

```mermaid
graph TD
    A["Weight Layout Optimization"] --> B["QM_ARM"]
    A --> C["QM_x86"]
    A --> D["QM_CUDA"]
    A --> E["QM_METAL"]
    
    B --> B1["128-bit SIMD Optimized Layout"]
    B --> B2["4-bit Weight Processing"]
    B --> B3["matmul_neon_int8_int4.cc"]
    
    C --> C1["256-bit SIMD Optimized Layout"]
    C --> C2["4-bit Weight Processing"]
    
    D --> D1["GPU Memory Access Pattern"]
    D --> D2["Tensor Core Optimizations"]
    
    E --> E1["Apple GPU Optimizations"]
```

TinyChatEngine conducts weight reordering offline during model conversion to eliminate runtime overheads:

### QM_ARM (ARM-specific Layout)

For ARM processors, TinyChatEngine rearranges weights to optimize for 128-bit NEON SIMD operations. For example, a vector of 4-bit weights `[w0, w1, ..., w30, w31]` is reordered as `[w0, w16, w1, w17, ..., w15, w31]`, interleaving the lower and upper halves. This allows efficient extraction using bit operations:

```
w0_low = vreinterpretq_s8_u8(vandq_u8(w0, mask_low4bit));
w0_high = vreinterpretq_s8_u8(vshrq_n_u8(w0, 4));
```

Sources: [kernels/neon/matmul_neon_int8_int4.cc:97-102](), [README.md:233-234]()

### QM_x86 (x86-specific Layout)

For x86 processors, a similar but AVX2-optimized layout facilitates 256-bit SIMD operations.

### QM_CUDA and QM_METAL

GPU-specific layouts optimize for memory access patterns and specialized hardware capabilities.

## Optimized Matrix Operations

```mermaid
graph TD
    A["Matrix Multiplication Optimization"] --> B["SIMD Vectorization"]
    A --> C["Quantization"]
    A --> D["Loop Unrolling"]
    A --> E["Tiling"]
    A --> F["Multi-threading"]
    
    B --> B1["my_vdotq_s32 (ARM)"]
    B --> B2["_mm256_dpbusd_epi32 (x86)"]
    
    C --> C1["quantize_fp32_to_int8"]
    C --> C2["dequantize_int4_to_fp32"]
    
    D --> D1["Unroll by 128 Elements"]
    D --> D2["MatmulOperator::mat_mul_accelerator_int8_int4_fast_no_offset"]
    
    E --> E1["Cache-friendly Blocking"]
    E --> E2["a8w4_thread_args.tile_size"]
    
    F --> F1["Thread Pool"]
    F --> F2["Work Distribution"]
```

TinyChatEngine heavily optimizes matrix operations:

### SIMD Vectorization

Matrix operations use architecture-specific SIMD instructions (NEON for ARM, AVX2 for x86) to process multiple elements simultaneously. For example, in the ARM implementation, the `my_vdotq_s32` function performs dot products with NEON intrinsics.

Sources: [kernels/neon/matmul_neon_int8_int4.cc:228-236]()

### On-the-fly Quantization

The `quantize_fp32_to_int8` function converts 32-bit floating-point activations to 8-bit integers at runtime, reducing memory bandwidth requirements and computational complexity.

Sources: [kernels/neon/matmul_neon_int8_int4.cc:22-80]()

### Loop Unrolling and Tiling

Functions like `gemm_int8_int4_no_offset_over_column_unroll128` implement aggressive loop unrolling (processing 128 elements per iteration) and tiling to improve instruction-level parallelism and cache utilization.

Sources: [kernels/neon/matmul_neon_int8_int4.cc:413-662]()

## Multi-threading and Parallelism

TinyChatEngine employs a thread pool architecture to efficiently parallelize matrix operations:

### Thread Pool Implementation

The thread pool manages a collection of worker threads, eliminating the overhead of frequent thread creation and destruction during inference.

### Work Distribution Strategies

Matrix operations are parallelized either by rows or columns, depending on the specific operation and matrix dimensions. For example:

- Row-based parallelism: `gemm_accelerator_int8_int4_fast_no_offset`
- Column-based parallelism: `mat_mul_accelerator_int8_int4_fast_no_offset`

Sources: [kernels/neon/matmul_neon_int8_int4.cc:1294-1439]()

## Performance Comparison

TinyChatEngine's optimizations result in significant performance improvements:

1. **Quantization**: 4-bit weight quantization reduces memory usage by up to 8x compared to FP32, with minimal accuracy loss
2. **SIMD Acceleration**: Architecture-specific SIMD instructions provide up to 4x speedup for matrix operations
3. **Multi-threading**: Near-linear scaling on multi-core processors 
4. **GPU Acceleration**: CUDA backend offers approximately 40% performance improvement over previous versions

Sources: [README.md:46-47]()

## Conclusion

Through the combination of advanced model compression techniques and hardware-specific optimizations, TinyChatEngine achieves real-time LLM and VLM inference on resource-constrained edge devices. This enables practical applications like on-device chatbots, coding assistants, and vision-language interfaces without compromising user privacy.

---

# Page: ARM NEON Optimizations

# ARM NEON Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernels/neon/matmul_neon_fp32.cc](kernels/neon/matmul_neon_fp32.cc)
- [kernels/neon/matmul_neon_int8_int4.cc](kernels/neon/matmul_neon_int8_int4.cc)
- [llm/src/ops/BMM_F32T.cc](llm/src/ops/BMM_F32T.cc)

</details>



## Purpose and Scope

This document details the implementation and techniques of ARM NEON optimizations in TinyChatEngine. These optimizations leverage the ARM NEON SIMD (Single Instruction, Multiple Data) instruction set to accelerate matrix operations critical for Large Language Model (LLM) inference on ARM-based processors, such as those found in Apple Silicon (M1/M2) and mobile devices.

The focus is on matrix multiplication kernels optimized for different data types, particularly INT8/INT4 quantized operations and FP32 (32-bit floating point) operations. These optimizations occur at the Kernel Layer of the system architecture and are a key component of the hardware-specific optimizations. For CUDA-specific optimizations, see [CUDA Optimizations](#7.2).

## ARM NEON Basics

ARM NEON is a SIMD architecture extension for ARM processors that allows performing the same operation on multiple data elements simultaneously. In TinyChatEngine, NEON instructions are used extensively to parallelize operations at the instruction level, particularly for the compute-intensive matrix multiplication operations that dominate LLM inference.

```mermaid
flowchart TD
    subgraph "ARM NEON Register Types"
        f32["float32x4_t
        (4 x 32-bit floats)"]
        
        i8["int8x16_t
        (16 x 8-bit integers)"]
        
        i32["int32x4_t
        (4 x 32-bit integers)"]
    end
    
    subgraph "NEON Operations"
        load["Loading
        vld1q_f32, vld1q_s8"]
        
        arith["Arithmetic
        vmlaq_f32, vaddq_f32"]
        
        bit["Bit Manipulation
        vandq_u8, vshrq_n_u8"]
        
        init["Initialization
        vdupq_n_f32, vdupq_n_s32"]
        
        reduce["Reduction
        vaddvq_f32"]
    end
    
    f32 & i8 & i32 --> load
    load --> arith & bit
    arith & bit --> reduce
    init --> arith
```

Sources: [kernels/neon/matmul_neon_int8_int4.cc:7-12](), [kernels/neon/matmul_neon_fp32.cc:7-11]()

## Quantized Matrix Multiplication (INT8/INT4)

The most significant NEON optimizations in TinyChatEngine are for quantized matrix operations, particularly the INT8/INT4 matrix multiplication which is essential for running memory-efficient LLM models on resource-constrained devices.

### INT8/INT4 Matrix Multiplication Implementation

```mermaid
flowchart TD
    input["Matrix Input"] --> quantize["Quantize FP32 to INT8"]
    weight["Weight Input"] --> extract["Extract INT4 Values"]
    
    quantize --> load_act["Load INT8 Activation 
    int8x16_t"]
    extract --> load_wt["Load & Process INT4 Weights
    uint8x16_t → int8x16_t"]
    
    load_act & load_wt --> dot["Dot Product
    my_vdotq_s32"]
    
    dot --> accum["Accumulate Results
    vmlaq_n_f32"]
    
    accum --> reduce["Horizontal Sum
    vaddvq_f32"]
    
    reduce --> output["Output Matrix"]
    
    style input fill:#f9f9f9,stroke:#333
    style weight fill:#f9f9f9,stroke:#333
    style output fill:#f9f9f9,stroke:#333
```

Sources: [kernels/neon/matmul_neon_int8_int4.cc:159-247](), [kernels/neon/matmul_neon_int8_int4.cc:23-80]()

### Quantization and Dequantization

TinyChatEngine implements efficient quantization from FP32 to INT8 and dequantization from INT4 to FP32 using NEON instructions. This is critical for model loading and inference with quantized models.

The quantization process:
1. Divides weight matrices into blocks (typically 32 elements)
2. Finds the maximum absolute value in each block
3. Calculates scaling factors to maintain numeric range
4. Converts floating-point values to integer values
5. Stores both quantized values and scales for later use

```mermaid
flowchart TD
    fp32["FP32 Input Data"] --> find_max["Find Max Value
    (using vabsq_f32, vmaxq_f32)"]
    
    find_max --> calc_scale["Calculate Scale Factor
    scale = max / 127"]
    
    calc_scale --> mult["Multiply by Inverse Scale
    (using vmulq_n_f32)"]
    
    mult --> convert["Convert to INT8
    (using vcvtnq_s32_f32)"]
    
    convert --> store["Store Quantized Values
    and Scale Factors"]
    
    subgraph "INT4 Extraction Process"
        q_weight["INT4 Quantized Weight"] --> mask_lo["Extract Low 4 bits
        (using vandq_u8)"]
        
        q_weight --> shift["Shift Right by 4
        (using vshrq_n_u8)"] 
        
        shift --> mask_hi["Extract High 4 bits"]
        
        mask_lo & mask_hi --> offset["Apply Offset
        (using vsubq_s8)"]
        
        offset --> dequant["Dequantize with Scale
        (using vmulq_n_f32)"]
    end
```

Sources: [kernels/neon/matmul_neon_int8_int4.cc:23-80](), [kernels/neon/matmul_neon_int8_int4.cc:82-156]()

## Optimized Vector and Matrix Operations

TinyChatEngine implements several specialized matrix multiplication functions optimized for different scenarios:

### Optimized Matrix-Vector Multiplication (GEMV)

Specialized for when one dimension is 1 (vector), this optimization leverages the fact that vectors can fit entirely in cache, allowing for higher computational efficiency.

```mermaid
flowchart LR
    subgraph "GEMV Function"
        direction TB
        input1["INT8 Matrix Input"] --> unroll["Process 128 Elements at Once"]
        input2["INT4 Weight Vector"] --> extraction["Extract INT4 Values"]
        extraction --> unroll
        unroll --> pack["Process in NEON Registers"]
        pack --> dot["Dot Product (my_vdotq_s32)"]
        dot --> sum["Accumulate and Scale"]
        sum --> result["Result Vector"]
    end
```

Sources: [kernels/neon/matmul_neon_int8_int4.cc:315-411]()

### Tiled Matrix Multiplication (GEMM)

For matrix-matrix operations, TinyChatEngine employs blocking/tiling techniques to improve cache locality:

```mermaid
flowchart TD
    input_A["Matrix A (INT8)"] --> tile_A["Tile Matrix A"]
    input_B["Matrix B (INT4)"] --> tile_B["Tile Matrix B"]
    
    tile_A & tile_B --> process_tiles["Process Tile Pair"]
    
    subgraph "Tile Processing"
        direction LR
        inner_loop1["NEON Vectorized
        Inner Loop"] 
        inner_loop2["Unroll by 4 Blocks"]
        inner_loop3["4 Accumulator Registers"]
    end
    
    process_tiles --> inner_loop1 & inner_loop2 & inner_loop3
    
    inner_loop1 & inner_loop2 & inner_loop3 --> accum["Accumulate Results"]
    
    accum --> result["Result Matrix C"]
```

Sources: [kernels/neon/matmul_neon_int8_int4.cc:413-755]()

### Multi-Threaded Execution

TinyChatEngine uses a thread pool for parallel execution of matrix operations, partitioning the work based on matrix dimensions:

```mermaid
flowchart LR
    matrix["Large Matrix Multiplication"] --> partition["Partition By Rows/Columns"]
    
    partition --> thread1["Thread 1
    start_i → end_i"]
    partition --> thread2["Thread 2
    start_i → end_i"]
    partition --> thread3["..."]
    partition --> threadN["Thread N
    start_i → end_i"]
    
    thread1 & thread2 & thread3 & threadN --> join["Join Results"]
    
    join --> final["Final Result Matrix"]
```

Sources: [kernels/neon/matmul_neon_int8_int4.cc:249-313](), [kernels/neon/matmul_neon_int8_int4.cc:957-1094]()

## FP32 Matrix Multiplication

While quantized operations are essential for efficient inference, TinyChatEngine also optimizes FP32 matrix operations using ARM NEON:

### Key FP32 NEON Optimizations

| Optimization Technique | Implementation | Benefit |
|------------------------|----------------|---------|
| Register Blocking | Using multiple NEON registers per operation | Reduces memory accesses |
| Loop Unrolling | Processing 4 values at once with float32x4_t | Reduces loop overhead |
| FMA (Fused Multiply-Add) | Using vmlaq_f32 intrinsic | More efficient than separate multiply and add |
| Tiling | Processing matrices in smaller blocks | Better cache utilization |
| Vectorized Accumulation | Using vaddvq_f32 for horizontal sums | Efficient reduction |

Sources: [kernels/neon/matmul_neon_fp32.cc:137-261]()

## Batch Matrix Multiplication

Many LLM operations involve batch matrix multiplication, where multiple independent matrix multiplications are performed with the same dimensions:

```mermaid
flowchart TD
    subgraph "BMM_F32T Implementation"
        direction TB
        input["Input: Batched Matrices
        A (batch × m × k)
        B (batch × n × k)"] 
        
        loop["For Each Batch"]
        
        matmul["NEON-Optimized Matrix Multiplication
        (mat_mul_accelerator_transposed_fastover_column)"]
        
        scaling["Apply Alpha Scaling Factor"]
        
        output["Output: Batched Result C (batch × m × n)"]
    end
    
    input --> loop
    loop --> matmul
    matmul --> scaling
    scaling --> output
```

Sources: [llm/src/ops/BMM_F32T.cc:8-56]()

## Performance Considerations

When implementing ARM NEON optimizations, several key factors are considered in TinyChatEngine:

1. **Quantization Approach**: The INT8/INT4 operations leverage NEON's ability to process multiple low-precision values simultaneously, significantly increasing throughput.

2. **Memory Access Patterns**: Careful attention to how data is loaded into NEON registers minimizes cache misses.

3. **Instruction Selection**: Using specialized instructions like NEON's multiply-accumulate (MAC) operations for efficient computation.

4. **Register Pressure**: Balancing the number of NEON registers used to avoid register spilling.

5. **Unrolling Factor**: Determining the optimal unrolling factor (typically 4 for FP32, 4 or 8 for INT8/INT4) for each operation.

6. **Accelerate Framework Integration**: On Apple platforms, the system will use Apple's Accelerate framework when available for further optimization.

## Integration with TinyChatEngine Components

The NEON-optimized functions serve as low-level building blocks that are used by higher-level components of TinyChatEngine:

```mermaid
flowchart BT
    kernel["NEON Kernel Implementation
    (matmul_neon_*.cc)"] --> matop["Matrix Operations
    (MatmulOperator)"]
    
    matop --> bmm["Batch Matrix Multiplication
    (BMM_F32T)"]
    
    bmm --> attn["Attention Mechanisms"]
    bmm --> linear["Linear Layers"]
    bmm --> mlp["MLP Layers"]
    
    attn & linear & mlp --> model["LLM Model Inference
    (LLaMA, Mistral, etc.)"]
    
    model --> app["TinyChatEngine Applications"]
```

Sources: [llm/src/ops/BMM_F32T.cc:8-56](), [kernels/neon/matmul_neon_fp32.cc:22-270](), [kernels/neon/matmul_neon_int8_int4.cc:957-1094]()

## Summary

The ARM NEON optimizations in TinyChatEngine provide significant performance improvements for matrix operations, which are the computational backbone of LLM inference. These optimizations include:

1. Specialized vectorized implementations for INT8/INT4 quantized matrices
2. Optimized FP32 matrix operations
3. Efficient quantization and dequantization routines
4. Tiling and blocking strategies for cache efficiency
5. Multi-threaded execution for parallel computation

These optimizations allow TinyChatEngine to run efficiently on ARM-based processors, making on-device LLM inference possible even on resource-constrained hardware like mobile devices and ARM-based laptops.

---

# Page: CUDA Optimizations

# CUDA Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/src/nn_modules/cuda/LLaMA3Generate.cu](llm/src/nn_modules/cuda/LLaMA3Generate.cu)
- [llm/src/nn_modules/cuda/LLaMAGenerate.cu](llm/src/nn_modules/cuda/LLaMAGenerate.cu)

</details>



## Purpose and Scope

This page documents the CUDA-specific optimizations implemented in TinyChatEngine for accelerating large language model (LLM) inference on NVIDIA GPUs. These optimizations enable efficient execution of models like LLaMA and LLaMA3 on GPU hardware, significantly improving inference speed compared to CPU-only execution.

For other hardware-specific optimizations, see:
- [ARM NEON Optimizations](#7.1)
- [Linear Operations](#7.3)

## Model Types with CUDA Support

TinyChatEngine implements CUDA optimizations for multiple model types:

```mermaid
graph TD
    CUDA["CUDA Acceleration"] --> ModelTypes["Model Types"]
    ModelTypes --> Int4["Int4LlamaForCausalLM"]
    ModelTypes --> FP32["Fp32LlamaForCausalLM"]
    Int4 --> LLaMA_Int4["LLaMA Int4"]
    Int4 --> LLaMA3_Int4["LLaMA3 Int4"]
    FP32 --> LLaMA_FP32["LLaMA FP32"]
    FP32 --> LLaMA3_FP32["LLaMA3 FP32"]
```

| Model Type | Precision | Description |
|------------|-----------|-------------|
| `Int4LlamaForCausalLM` | 4-bit Integer | Quantized model with significantly reduced memory footprint and faster computation |
| `Fp32LlamaForCausalLM` | 32-bit Float | Full precision model with higher accuracy but larger memory requirements |

Sources: [llm/src/nn_modules/cuda/LLaMAGenerate.cu:74-94](), [llm/src/nn_modules/cuda/LLaMA3Generate.cu:90-109]()

## Half-Precision Memory Optimization

A key CUDA optimization is the use of half-precision (FP16) for key-value cache when compiled with CUDA support:

```mermaid
graph LR
    Compile["Compilation"] --> QM_CUDA{"#ifdef QM_CUDA?"}
    QM_CUDA --> |"Yes"| HalfPrec["float16_t Key-Value Cache"]
    QM_CUDA --> |"No"| FullPrec["float Key-Value Cache"]
```

This optimization provides several benefits:
- Reduces memory usage by approximately 50% compared to FP32
- Increases effective batch size and context length capabilities
- Improves inference speed by reducing memory bandwidth requirements

Sources: [llm/src/nn_modules/cuda/LLaMAGenerate.cu:59-63](), [llm/src/nn_modules/cuda/LLaMA3Generate.cu:75-79]()

## CUDA Inference Pipeline

The CUDA-accelerated inference pipeline in TinyChatEngine is optimized for autoregressive generation:

```mermaid
graph TD
    Input["User Input"] --> Tokenize["Tokenize Input"]
    Tokenize --> FirstFwd["Initial CUDA Forward Pass"]
    FirstFwd --> StoreKV["Store Key-Value Cache"]
    FirstFwd --> InitLogits["Initial Logits"]
    InitLogits --> Sample["Sample Next Token"]
    Sample --> |"Continue"| NextToken["Next Token Input"]
    NextToken --> ReuseKV["Forward with KV Cache"]
    ReuseKV --> UpdateKV["Update KV Cache"]
    ReuseKV --> NewLogits["New Token Logits"]
    NewLogits --> Sample
    Sample --> |"Complete"| Output["Generated Text"]
```

This pipeline optimizes inference by:
1. Processing the initial prompt in a single forward pass
2. Maintaining a key-value cache to avoid redundant computation
3. Performing efficient single-token processing for subsequent tokens

Sources: [llm/src/nn_modules/cuda/LLaMAGenerate.cu:67-112](), [llm/src/nn_modules/cuda/LLaMA3Generate.cu:83-128]()

## Key-Value Cache Management

A critical CUDA optimization in TinyChatEngine is the efficient management of key-value cache for attention computation:

```mermaid
graph TD
    ModelInput["Model Input"] --> HasPastKV{"Has Past KV Cache?"}
    HasPastKV --> |"Yes"| UseCache["Use Cached Keys & Values"]
    HasPastKV --> |"No"| FirstPass["Initial Forward Pass"]
    UseCache --> Forward["Forward Pass with Cache"]
    FirstPass --> Forward
    Forward --> UpdateCache["Update KV Cache"]
    UpdateCache --> NextToken["Process Next Token"]
```

This optimization:
- Avoids recomputing attention for previously processed tokens
- Significantly improves performance for autoregressive generation
- Enables efficient processing of long sequences

The implementation differs slightly between model types:
- For Int4 models: [llm/src/nn_modules/cuda/LLaMAGenerate.cu:77-92]()
- For FP32 models: [llm/src/nn_modules/cuda/LLaMAGenerate.cu:94-111]()

Sources: [llm/src/nn_modules/cuda/LLaMAGenerate.cu:77-102](), [llm/src/nn_modules/cuda/LLaMA3Generate.cu:93-118]()

## Performance Measurement

TinyChatEngine includes built-in performance measurement for CUDA inference latency:

```mermaid
graph LR
    Start["STATS_START('Inference latency')"] --> Forward["CUDA Model Forward Pass"]
    Forward --> End["STATS_END('Inference latency')"]
    End --> Report["Performance Report via Profiler"]
```

This performance measurement specifically targets single-token generation latency, which is critical for interactive applications. Results are reported through the `Profiler` singleton class at the end of generation.

Sources: [llm/src/nn_modules/cuda/LLaMAGenerate.cu:85-87](), [llm/src/nn_modules/cuda/LLaMAGenerate.cu:104-106](), [llm/src/nn_modules/cuda/LLaMA3Generate.cu:101-103](), [llm/src/nn_modules/cuda/LLaMA3Generate.cu:120-122](), [llm/src/nn_modules/cuda/LLaMAGenerate.cu:261-265]()

## Conditional Compilation

TinyChatEngine uses conditional compilation via preprocessor directives to enable CUDA-specific optimizations:

```cpp
#ifdef QM_CUDA
    static std::vector<Matrix3D<float16_t>> past_keys, past_values;
#else
    static std::vector<Matrix3D<float>> past_keys, past_values;
#endif
```

This approach provides multiple benefits:
- Enables platform-specific optimizations without code duplication
- Allows for fallback to CPU implementations when CUDA is unavailable
- Maintains a unified codebase across different hardware targets

Sources: [llm/src/nn_modules/cuda/LLaMAGenerate.cu:59-63](), [llm/src/nn_modules/cuda/LLaMA3Generate.cu:75-79]()

## Token Generation and Sampling

After CUDA-accelerated model execution, TinyChatEngine implements various token sampling strategies that benefit from GPU-generated logits:

| Sampling Strategy | Implementation | Use Case |
|-------------------|----------------|----------|
| Greedy | `sample_token_greedy` | Deterministic generation (temperature = 0) |
| Top-K | `sample_top_k` | Restrict sampling to K most likely tokens |
| Top-P (nucleus) | `sample_top_p` | Dynamic restriction based on cumulative probability |
| Temperature | `sample_temperature` | Control randomness of sampling |
| Repetition Penalty | `sample_repetition_penalty` | Discourage repetitive text patterns |
| Mirostat | `sample_token_mirostat` | Adaptive token sampling |

The sampling process is fully optimized to work with CUDA-generated logits, ensuring minimal CPU-GPU transfer overhead.

Sources: [llm/src/nn_modules/cuda/LLaMAGenerate.cu:130-170](), [llm/src/nn_modules/cuda/LLaMA3Generate.cu:146-186]()

---

# Page: Linear Operations

# Linear Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernels/neon/matmul_neon_int8_int4.cc](kernels/neon/matmul_neon_int8_int4.cc)
- [llm/src/ops/linear.cc](llm/src/ops/linear.cc)

</details>



## Purpose and Scope

This page documents the linear operation implementations in TinyChatEngine, focusing on the optimized matrix multiplication routines that form the backbone of large language model inference. Linear operations represent one of the most computationally intensive components in the kernel layer of TinyChatEngine, and are heavily optimized for various hardware targets and precision formats. This document covers both the high-level linear layer interfaces and the low-level optimized matrix multiplication kernels.

For information about other kernel operations like GELU activation functions, see [Performance Optimizations](#7).

## Overview of Linear Operations

Linear operations in TinyChatEngine primarily implement matrix multiplications of the form Y = X·W (+ bias), where X is the input, W is the weight matrix, and bias is an optional bias term. These operations constitute the majority of computation in transformer-based LLMs.

```mermaid
flowchart LR
    subgraph "Linear Operation Components"
        X["Input (X)"] --> MM["Matrix\nMultiplication"]
        W["Weights (W)"] --> MM
        MM --> |Optional| AB["Add Bias"]
        AB --> Y["Output (Y)"]
    end
```

Sources: [llm/src/ops/linear.cc:5-27]()

## Architecture

TinyChatEngine implements linear operations through a layered approach, with high-level linear classes that use lower-level matrix multiplication kernels. These kernels are optimized for specific hardware targets and precision formats.

```mermaid
flowchart TD
    subgraph "Linear Layer Classes"
        LFP["Linear_FP"]
        LFPI4["Linear_FP_int4"]
    end
    
    subgraph "Matrix Multiplication Kernels"
        MMF["mat_mul_accelerator_transposed_fastover_column"]
        MMI4["mat_mul_accelerator_int4_fast"]
        MMI8I4["mat_mul_accelerator_int8_int4_fast_no_offset"]
    end
    
    subgraph "Hardware-Specific Implementations"
        NEON["ARM NEON Implementation"]
        AVX["x86 AVX Implementation"]
        CUDA["CUDA Implementation"]
        METAL["Metal Implementation"]
    end
    
    LFP --> MMF
    LFPI4 --> MMI4
    LFPI4 --> MMI8I4
    
    MMF --> NEON & AVX & CUDA & METAL
    MMI4 --> NEON & AVX & CUDA & METAL
    MMI8I4 --> NEON & AVX & CUDA & METAL
```

Sources: [llm/src/ops/linear.cc:36-236](), [kernels/neon/matmul_neon_int8_int4.cc:1295-1479]()

## Linear Layer Implementations

TinyChatEngine provides two main linear layer implementations:

1. **Linear_FP**: Full-precision (FP32) linear layer
2. **Linear_FP_int4**: Quantized linear layer using INT4 weights

Both implementations follow a similar interface but differ in how they store and process weights.

### Linear_FP

The full-precision implementation stores weights directly as floating-point values and performs standard matrix multiplication.

```mermaid
flowchart TD
    Input["Input (FP32)"] --> Forward["Linear_FP::forward()"]
    Weights["Weights (FP32)"] --> Forward
    Bias["Bias (Optional)"] --> Forward
    Forward --> |"mat_mul_accelerator_transposed_fastover_column"| Output["Output (FP32)"]
```

Sources: [llm/src/ops/linear.cc:37-78]()

### Linear_FP_int4

The quantized implementation uses INT4 weights (4-bit integers) to reduce memory usage and increase computational efficiency. It includes dequantization scales to convert back to FP32 during computation.

```mermaid
flowchart TD
    Input["Input (FP32)"] --> Forward["Linear_FP_int4::forward()"]
    Weights["Weights (INT4)"] --> Forward
    Scales["Scale Factors"] --> Forward
    Bias["Bias (Optional)"] --> Forward
    Forward --> |"Multiple implementation paths"| Variants
    
    subgraph "Variants"
        V1["Reference\nImplementation"]
        V2["INT8/INT4\nFast Implementation"]
        V3["Accelerate\nImplementation"]
    end
    
    Variants --> Output["Output (FP32)"]
```

Sources: [llm/src/ops/linear.cc:80-236]()

## Matrix Multiplication Kernels

The core computational routines are implemented as matrix multiplication kernels, which are heavily optimized for different hardware architectures.

### INT8/INT4 Matrix Multiplication

A key optimization in TinyChatEngine is the use of INT8/INT4 operations, where:
- Input activations are quantized from FP32 to INT8
- Weights are stored as INT4 (4-bit integers)
- Matrix multiplication is performed in lower precision
- Results are dequantized back to FP32

```mermaid
flowchart LR
    subgraph "INT8/INT4 Matrix Multiplication"
        FP32_Input["FP32 Input"] --> Quantize["quantize_fp32_to_int8()"]
        Quantize --> INT8_Input["INT8 Input"]
        INT4_Weights["INT4 Weights"] --> MatMul["Matrix Multiplication"]
        INT8_Input --> MatMul
        Scales["Scale Factors"] --> MatMul
        MatMul --> FP32_Output["FP32 Output"]
    end
```

Sources: [kernels/neon/matmul_neon_int8_int4.cc:23-80](), [kernels/neon/matmul_neon_int8_int4.cc:159-1200]()

## ARM NEON Optimizations

For ARM processors, TinyChatEngine uses NEON SIMD instructions to accelerate matrix multiplication. The key techniques include:

1. **SIMD Vector Operations**: Processing multiple elements simultaneously using NEON registers
2. **Unrolled Loops**: Manual loop unrolling to reduce branch prediction penalties
3. **Tiling**: Process data in small tiles to maximize cache usage
4. **Multi-threading**: Parallel processing across multiple CPU cores

```mermaid
flowchart TD
    subgraph "ARM NEON Optimization Techniques"
        Ops["NEON Vector Operations"]
        Unroll["Loop Unrolling"]
        Tile["Tiling"]
        Thread["Multi-threading"]
        Pack["Data Packing"]
    end
    
    subgraph "Implementation Functions"
        M1["matmul_int8_int4_no_offset"]
        M2["matmul_int8_int4_no_offset_over_column"]
        M3["gemv_int8_int4_no_offset_over_column_unroll128"]
        M4["gemm_int8_int4_no_offset_over_column_unroll128"]
    end
    
    Ops & Unroll & Tile & Thread & Pack --> M1 & M2 & M3 & M4
```

Sources: [kernels/neon/matmul_neon_int8_int4.cc:159-247](), [kernels/neon/matmul_neon_int8_int4.cc:249-313](), [kernels/neon/matmul_neon_int8_int4.cc:315-411](), [kernels/neon/matmul_neon_int8_int4.cc:413-755]()

## Quantization Implementation

Quantization is a key technique used to reduce the memory footprint and computational requirements. TinyChatEngine implements two important quantization functions:

### FP32 to INT8 Quantization

This function converts FP32 input values to INT8 for faster computation:

```mermaid
flowchart TD
    FP32["FP32 Data"] --> |"Block by block"| FindMax["Find Max Absolute Value\n(using NEON)"]
    FindMax --> CalcScale["Calculate Scale\n(max/127)"]
    CalcScale --> ScaleData["Apply Scale and Convert\nto INT8"]
    ScaleData --> INT8["INT8 Data"]
    CalcScale --> StoreScale["Store Scale Values\nfor Dequantization"]
```

Sources: [kernels/neon/matmul_neon_int8_int4.cc:23-80]()

### INT4 to FP32 Dequantization

This function converts INT4 weights back to FP32 for certain operations:

```mermaid
flowchart TD
    INT4["INT4 Data"] --> |"4-bits per value"| Extract["Extract Low/High Nibbles\n(using NEON)"]
    Extract --> Offset["Apply Offset\n(-8)"]
    Offset --> Convert["Convert to FP32"]
    Scales["Scale Values"] --> ApplyScale["Apply Scales"]
    Convert --> ApplyScale
    ApplyScale --> FP32["FP32 Data"]
```

Sources: [kernels/neon/matmul_neon_int8_int4.cc:82-156]()

## Thread Pooling and Parallel Execution

TinyChatEngine implements thread pooling to efficiently parallelize matrix multiplication operations across multiple CPU cores. The implementation divides the work across threads based on matrix dimensions and computational patterns.

```mermaid
flowchart TD
    subgraph "Thread Pool Architecture"
        Job["Matrix Multiplication Job"] --> Split["Split Work\nby Columns/Rows"]
        Split --> T1["Thread #1\nProcesses Range 1"]
        Split --> T2["Thread #2\nProcesses Range 2"]
        Split --> TN["Thread #N\nProcesses Range N"]
        T1 & T2 & TN --> Join["Join Results"]
        Join --> Result["Final Result"]
    end
```

Sources: [kernels/neon/matmul_neon_int8_int4.cc:1295-1441]()

## Special Optimizations

### Accelerate Framework Integration

On Apple platforms, TinyChatEngine can use the Accelerate framework for certain operations to leverage platform-specific optimizations.

```mermaid
flowchart LR
    subgraph "Accelerate Framework Integration"
        Input["Input Data"] --> Check{"Is Apple Platform?"}
        Check --> |"Yes"| CBLAS["Use CBLAS routines\nfrom Accelerate"]
        Check --> |"No"| Custom["Use Custom\nImplementation"]
        CBLAS & Custom --> Output["Output Data"]
    end
```

Sources: [llm/src/ops/linear.cc:29-35](), [kernels/neon/matmul_neon_int8_int4.cc:1271-1293]()

### Tiling for Cache Efficiency

Matrix multiplication operations are tiled to improve cache efficiency, particularly for large matrices.

```mermaid
flowchart TD
    subgraph "Tiling Implementation"
        Matrix["Large Matrix"] --> Tiles["Divide into Tiles"]
        Tiles --> Process["Process Each Tile"]
        Process --> Result["Combined Result"]
        
        subgraph "Tile Processing"
            LoadTile["Load Tile into Cache"]
            Compute["Compute Multiplication"]
            Store["Store Result"]
        end
        
        Process --> LoadTile --> Compute --> Store
    end
```

Sources: [kernels/neon/matmul_neon_int8_int4.cc:413-662]()

## Performance Considerations

The linear operations in TinyChatEngine are designed with performance as a primary consideration, with several key optimizations:

1. **Quantization**: Reduces memory bandwidth requirements by using smaller data types (INT4/INT8)
2. **SIMD Parallelism**: Utilizes NEON vector instructions for parallel computation
3. **Multi-threading**: Divides work across multiple CPU cores
4. **Cache Optimization**: Uses tiling to improve cache utilization
5. **Platform-specific Optimizations**: Leverages platform-specific libraries when available

These optimizations collectively enable efficient execution of linear operations, which are critical for language model inference performance.

Sources: [llm/src/ops/linear.cc:171-236](), [kernels/neon/matmul_neon_int8_int4.cc:1295-1479]()