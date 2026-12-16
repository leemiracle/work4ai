<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/TinyChatEngine · page 2 Installation and Setup · fetched 2026-11-22 -->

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

