# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [UPDATE.md](UPDATE.md)
- [resources/english-q4-new.png](resources/english-q4-new.png)
- [resources/english-q4-old.png](resources/english-q4-old.png)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the ChatGLM-6B system, an open-source bilingual conversational language model with 6.2 billion parameters. ChatGLM-6B enables natural language conversations in both Chinese and English through multiple deployment interfaces and supports efficient customization through parameter-efficient fine-tuning.

The system encompasses model loading and deployment, user interfaces, fine-tuning capabilities, and integration with the broader ChatGLM ecosystem. For detailed information about specific fine-tuning procedures, see [P-Tuning v2 Fine-tuning](#4). For community projects and third-party integrations, see [Ecosystem and Community](#5).

## Core Model Architecture

ChatGLM-6B is built on the General Language Model (GLM) architecture and offers multiple model variants optimized for different use cases and hardware constraints.

### Model Variants and Quantization Levels

```mermaid
graph TB
    subgraph "Base Models"
        BASE["THUDM/chatglm-6b<br/>6.2B parameters<br/>FP16: 13GB VRAM"]
        CHATGLM2["THUDM/chatglm2-6b<br/>Enhanced performance<br/>32K context length"]
        VISUAL["THUDM/visualglm-6b<br/>Multimodal capabilities<br/>Image understanding"]
    end
    
    subgraph "Quantized Variants"
        INT8["THUDM/chatglm-6b-int8<br/>8-bit quantization<br/>8GB VRAM"]
        INT4["THUDM/chatglm-6b-int4<br/>4-bit quantization<br/>6GB VRAM"]
    end
    
    subgraph "Specialized Models"
        CODEGEEX["CodeGeeX2<br/>Code generation<br/>600B code tokens"]
        WEBGLM["WebGLM<br/>Web-enhanced QA<br/>Accurate citations"]
    end
    
    BASE --> INT8
    BASE --> INT4
    CHATGLM2 --> CODEGEEX
    BASE --> VISUAL
    BASE --> WEBGLM
```

**Sources:** [README.md:34-70](), [README_en.md:36-68](), [UPDATE.md:2-6]()

## System Components and Code Architecture

The ChatGLM-6B system consists of core model components, multiple user interfaces, and deployment utilities that work together to provide flexible access to the conversational AI capabilities.

```mermaid
graph TD
    subgraph "Model Loading Core"
        TOKENIZER["AutoTokenizer.from_pretrained()"]
        MODEL_LOAD["AutoModel.from_pretrained()"]
        QUANTIZE["model.quantize()"]
        EVAL_MODE["model.eval()"]
    end
    
    subgraph "Conversation Interface"
        CHAT["model.chat()"]
        STREAM_CHAT["model.stream_chat()"]
        HISTORY["history=[]"]
    end
    
    subgraph "Interface Implementations"
        CLI_DEMO["cli_demo.py<br/>Interactive terminal"]
        WEB_GRADIO["web_demo.py<br/>Gradio interface"]
        WEB_STREAMLIT["web_demo2.py<br/>Streamlit interface"]
        API_SERVICE["api.py<br/>FastAPI endpoint"]
        VISION_CLI["cli_demo_vision.py<br/>VisualGLM interface"]
        VISION_WEB["web_demo_vision.py<br/>Multimodal web"]
    end
    
    subgraph "Deployment Utilities"
        MULTI_GPU["utils.load_model_on_gpus()"]
        DEVICE_MAP["device_map parameter"]
        NUM_GPUS["num_gpus parameter"]
    end
    
    TOKENIZER --> CHAT
    MODEL_LOAD --> QUANTIZE
    QUANTIZE --> EVAL_MODE
    EVAL_MODE --> CHAT
    EVAL_MODE --> STREAM_CHAT
    
    CHAT --> CLI_DEMO
    STREAM_CHAT --> WEB_GRADIO
    STREAM_CHAT --> WEB_STREAMLIT
    CHAT --> API_SERVICE
    
    MULTI_GPU --> MODEL_LOAD
    DEVICE_MAP --> MULTI_GPU
    NUM_GPUS --> MULTI_GPU
    
    HISTORY --> CHAT
    HISTORY --> STREAM_CHAT
```

**Sources:** [README.md:139-161](), [cli_demo.py](), [web_demo.py](), [api.py](), [utils.py:290-296]()

## Interface and Deployment Options

ChatGLM-6B provides multiple interfaces to accommodate different user preferences and integration requirements, from interactive terminals to web applications and programmatic APIs.

### Hardware Requirements and Deployment Strategies

| **Quantization Level** | **GPU Memory** | **CPU Memory** | **Use Case** |
|------------------------|----------------|----------------|--------------|
| FP16 (no quantization) | 13 GB | 32 GB | Maximum performance |
| INT8 | 8 GB | - | Balanced performance/memory |
| INT4 | 6 GB | 5.2 GB | Resource-constrained deployment |

```mermaid
graph LR
    subgraph "Input Methods"
        TEXT_INPUT["Text prompts"]
        IMAGE_INPUT["Images (VisualGLM)"]
        PARAMS["Generation parameters<br/>max_length, top_p, temperature"]
    end
    
    subgraph "Interface Entry Points"
        CLI["python cli_demo.py"]
        WEB_GRAD["python web_demo.py"]
        WEB_STREAM["python web_demo2.py"]
        API_SERV["python api.py"]
        VISION_CLI["python cli_demo_vision.py"]
        VISION_WEB["python web_demo_vision.py"]
    end
    
    subgraph "Deployment Backends"
        SINGLE_GPU[".half().cuda()"]
        MULTI_GPU["load_model_on_gpus()"]
        CPU_DEPLOY[".float()"]
        MPS_BACKEND[".to('mps')"]
    end
    
    TEXT_INPUT --> CLI
    TEXT_INPUT --> WEB_GRAD
    TEXT_INPUT --> API_SERV
    IMAGE_INPUT --> VISION_CLI
    IMAGE_INPUT --> VISION_WEB
    PARAMS --> WEB_GRAD
    PARAMS --> API_SERV
    
    CLI --> SINGLE_GPU
    WEB_GRAD --> SINGLE_GPU
    API_SERV --> MULTI_GPU
    CLI --> CPU_DEPLOY
    WEB_GRAD --> MPS_BACKEND
```

**Sources:** [README.md:185-298](), [README_en.md:177-297](), [cli_demo.py:212-218](), [web_demo.py:198-204](), [api.py:221-239]()

## Core Conversation Flow

The conversation system implements a stateful dialogue mechanism that maintains conversation history and supports both synchronous and streaming response generation.

```mermaid
sequenceDiagram
    participant User as "User Input"
    participant Interface as "Interface Layer<br/>(CLI/Web/API)"
    participant Tokenizer as "AutoTokenizer"
    participant Model as "ChatGLM Model"
    participant History as "Conversation History"
    
    User->>Interface: Input message + parameters
    Interface->>Tokenizer: Tokenize input
    Interface->>Model: model.chat(tokenizer, prompt, history)
    Model->>Model: Generate response
    Model->>History: Update conversation state
    Model->>Interface: Return (response, updated_history)
    Interface->>User: Display/return response
    
    Note over Model: Alternative: model.stream_chat() for real-time output
```

**Sources:** [README.md:141-161](), [cli_demo.py](), [web_demo.py](), [api.py]()

## Fine-tuning and Customization

ChatGLM-6B supports parameter-efficient fine-tuning through P-Tuning v2, enabling customization for specific domains and use cases with minimal computational requirements.

### P-Tuning v2 Architecture

```mermaid
graph TB
    subgraph "Fine-tuning System"
        PTUNING_DIR["ptuning/ directory"]
        MAIN_TRAIN["ptuning/main.py"]
        TRAINER["trainer.py"]
        ARGUMENTS["arguments.py"]
        TRAIN_SCRIPT["train.sh"]
        DS_SCRIPT["ds_train_finetune.sh"]
    end
    
    subgraph "Training Configuration"
        TRAIN_ARGS["TrainingArguments"]
        MODEL_ARGS["ModelArguments"]
        DATA_ARGS["DataArguments"]
        DEEPSPEED_CONFIG["deepspeed.json"]
    end
    
    subgraph "Training Process"
        PREFIX_ENCODER["PrefixEncoder weights"]
        SEQ2SEQ_TRAINER["Seq2SeqTrainer"]
        CHECKPOINTS["checkpoint-{step}/"]
        PYTORCH_MODEL["pytorch_model.bin"]
    end
    
    MAIN_TRAIN --> TRAINER
    ARGUMENTS --> TRAIN_ARGS
    ARGUMENTS --> MODEL_ARGS
    ARGUMENTS --> DATA_ARGS
    TRAIN_SCRIPT --> MAIN_TRAIN
    DS_SCRIPT --> DEEPSPEED_CONFIG
    
    TRAINER --> SEQ2SEQ_TRAINER
    SEQ2SEQ_TRAINER --> PREFIX_ENCODER
    PREFIX_ENCODER --> CHECKPOINTS
    CHECKPOINTS --> PYTORCH_MODEL
```

**Sources:** [README.md:298-299](), [ptuning/README.md](), [ptuning/main.py](), [ptuning/trainer.py](), [ptuning/arguments.py]()

## Ecosystem Integration

ChatGLM-6B integrates with a broader ecosystem of tools, frameworks, and community projects that extend its capabilities and provide specialized implementations.

```mermaid
graph TD
    subgraph "Core ChatGLM-6B"
        CORE["ChatGLM-6B Base"]
        UTILS["utils.py utilities"]
        DEMOS["Demo implementations"]
    end
    
    subgraph "Acceleration Projects"
        LYRA["lyraChatGLM<br/>9000+ tokens/s"]
        MNN["ChatGLM-MNN<br/>C++ implementation"]
        JITTOR["JittorLLMs<br/>3GB VRAM support"]
    end
    
    subgraph "Application Frameworks"
        LANGCHAIN["langchain-ChatGLM<br/>Knowledge base QA"]
        WENDA["闻达 (Wenda)<br/>ChatPDF functionality"]
        ACADEMIC["chatgpt_academic<br/>Academic toolbox"]
    end
    
    subgraph "Community Resources"
        PROJECT_MD["PROJECT.md<br/>Third-party projects"]
        WECHAT_MD["resources/WECHAT.md<br/>Community channels"]
        BADCASE["improve/ directory<br/>Model feedback"]
    end
    
    CORE --> LYRA
    CORE --> MNN
    CORE --> JITTOR
    CORE --> LANGCHAIN
    CORE --> WENDA
    CORE --> ACADEMIC
    
    PROJECT_MD --> LYRA
    PROJECT_MD --> LANGCHAIN
    WECHAT_MD --> CORE
    BADCASE --> CORE
```

**Sources:** [README.md:100-121](), [README_en.md:97-117](), [PROJECT.md](), [resources/WECHAT.md](), [improve/]()

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document covers the system requirements, dependency installation, and environment setup procedures for ChatGLM-6B. It provides comprehensive guidance for setting up the necessary software components and hardware configurations required to run ChatGLM-6B models across different platforms and deployment scenarios.

For information about different model variants and quantization options, see [Model Variants and Quantization](#1.2). For deployment configuration details, see [Model Deployment](#3).

## Hardware Requirements

ChatGLM-6B supports multiple quantization levels to accommodate different hardware configurations. The memory requirements vary significantly based on the precision level chosen:

| **Quantization Level** | **Minimum GPU Memory (Inference)** | **Minimum GPU Memory (Fine-tuning)** |
|------------------------|-------------------------------------|---------------------------------------|
| FP16 (No Quantization) | 13 GB                              | 14 GB                                 |
| INT8                   | 8 GB                               | 9 GB                                  |
| INT4                   | 6 GB                               | 7 GB                                  |

For CPU-only deployment, approximately 32GB of system RAM is required when using the full precision model.

Sources: [README.md:124-131]()

## Core Dependencies Architecture

The dependency structure for ChatGLM-6B follows a layered architecture with core ML libraries, platform-specific optimizations, and optional extensions:

```mermaid
graph TB
    subgraph "Core ML Framework"
        torch["torch>=1.10"]
        transformers["transformers==4.27.1"]
        accelerate["accelerate"]
    end
    
    subgraph "Model Components"
        protobuf["protobuf"]
        cpm_kernels["cpm_kernels"]
        sentencepiece["sentencepiece"]
    end
    
    subgraph "Interface Libraries"
        gradio["gradio"]
        mdtex2html["mdtex2html"]
        fastapi["fastapi (optional)"]
        uvicorn["uvicorn (optional)"]
    end
    
    subgraph "Platform Specific"
        gcc_openmp["gcc + openmp (CPU quantization)"]
        git_lfs["Git LFS (model download)"]
        pytorch_nightly["PyTorch-Nightly (MacOS MPS)"]
    end
    
    subgraph "Vision Extensions"
        sat["SwissArmyTransformer (VisualGLM)"]
        torchvision["torchvision (VisualGLM)"]
    end
    
    torch --> transformers
    transformers --> cpm_kernels
    torch --> accelerate
    gradio --> mdtex2html
    fastapi --> uvicorn
    
    style torch fill:#e1f5fe
    style transformers fill:#f3e5f5
    style cpm_kernels fill:#e8f5e8
```

Sources: [requirements.txt:1-8](), [README.md:133-136](), [README.md:70]()

## Installation Process Flow

The installation process varies depending on the intended use case and target platform:

```mermaid
flowchart TD
    start["Start Installation"]
    
    clone_repo["git clone https://github.com/THUDM/ChatGLM-6B<br/>cd ChatGLM-6B"]
    
    install_deps["pip install -r requirements.txt"]
    
    check_platform{"Target Platform?"}
    
    linux_setup["Linux: Verify gcc installation<br/>(usually pre-installed)"]
    windows_setup["Windows: Install TDM-GCC<br/>with openmp option"]
    macos_setup["MacOS: Install PyTorch-Nightly<br/>for MPS support"]
    
    check_features{"Additional Features?"}
    
    api_deps["pip install fastapi uvicorn<br/>(for api.py)"]
    vision_deps["pip install SwissArmyTransformer torchvision<br/>(for VisualGLM demos)"]
    
    model_download["Download model from HF Hub<br/>or local setup"]
    
    verify["Verify installation<br/>python cli_demo.py"]
    
    start --> clone_repo
    clone_repo --> install_deps
    install_deps --> check_platform
    
    check_platform -->|"Linux"| linux_setup
    check_platform -->|"Windows"| windows_setup
    check_platform -->|"MacOS"| macos_setup
    
    linux_setup --> check_features
    windows_setup --> check_features
    macos_setup --> check_features
    
    check_features -->|"API Service"| api_deps
    check_features -->|"Vision Support"| vision_deps
    check_features -->|"Basic Usage"| model_download
    
    api_deps --> model_download
    vision_deps --> model_download
    
    model_download --> verify
```

Sources: [README.md:187-192](), [README.md:221](), [README.md:70]()

## Core Dependency Installation

### Basic Dependencies

Install the core dependencies using the provided requirements file:

```bash
pip install -r requirements.txt
```

The `transformers` library version `4.27.1` is recommended, though versions `>= 4.23.1` should function properly. The complete dependency list includes:

- `protobuf` - Protocol buffer support for model serialization
- `transformers==4.27.1` - Hugging Face transformers library
- `cpm_kernels` - Custom kernels for ChatGLM model operations  
- `torch>=1.10` - PyTorch framework
- `gradio` - Web interface framework
- `mdtex2html` - Markdown and LaTeX rendering
- `sentencepiece` - Tokenization library
- `accelerate` - Multi-GPU and distributed training support

Sources: [requirements.txt:1-8](), [README.md:133]()

### Platform-Specific Requirements

#### CPU Quantization Support

For running quantized models on CPU, additional system-level dependencies are required:

- **Linux**: Most distributions include `gcc` and `openmp` by default (tested with `gcc 11.3.0`)
- **Windows**: Install [TDM-GCC](https://jmeubank.github.io/tdm-gcc/) with the `openmp` option selected (tested with `TDM-GCC 10.3.0`)
- **MacOS**: Requires separate OpenMP installation - refer to platform-specific guidance

Sources: [README.md:135-136]()

#### Model Download Dependencies

For downloading models from Hugging Face Hub:

```bash
# Install Git LFS for large file support
git lfs install
```

Alternative download methods are available for environments with limited network connectivity.

Sources: [README.md:167]()

## Optional Feature Dependencies

### API Service Components

For running the FastAPI-based REST service in `api.py`:

```bash
pip install fastapi uvicorn
```

These dependencies enable the HTTP API endpoint functionality for programmatic model access.

Sources: [README.md:221]()

### Vision Capabilities

For VisualGLM-6B multimodal functionality accessed through `cli_demo_vision.py` and `web_demo_vision.py`:

```bash
pip install SwissArmyTransformer torchvision
```

These dependencies are required specifically for the vision-enabled model variants and demos.

Sources: [README.md:70]()

## Platform-Specific Configuration

### MacOS with Apple Silicon

MacOS deployment requires PyTorch-Nightly for MPS (Metal Performance Shaders) backend support:

```bash
# Install PyTorch-Nightly (version should be 2.1.0.dev2023xxxx)
pip install --pre torch torchvision --index-url https://download.pytorch.org/whl/nightly/cpu
```

MacOS systems currently support only local model loading, not direct Hugging Face Hub downloads.

Sources: [README.md:276-278]()

### Multi-GPU Setup

For distributed deployment across multiple GPUs, ensure the `accelerate` library is properly configured:

```bash
pip install accelerate
```

The `utils.py` module provides the `load_model_on_gpus` function for multi-GPU model distribution.

Sources: [README.md:291](), [utils.py]()

## Environment Verification

### Basic Installation Test

Verify the installation by running the command-line demo:

```bash
python cli_demo.py
```

This command loads the model and initiates an interactive terminal session, confirming that all core dependencies are properly installed and configured.

Sources: [README.md:212-218]()

### Memory and Performance Validation

The installation can be validated across different quantization levels:

- **FP16 mode**: Requires ~13GB GPU memory
- **INT8 quantization**: `model.quantize(8)` - requires ~8GB GPU memory  
- **INT4 quantization**: `model.quantize(4)` - requires ~6GB GPU memory

Sources: [README.md:243-250]()

---

# Page: Model Variants and Quantization

# Model Variants and Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [UPDATE.md](UPDATE.md)
- [resources/english-q4-new.png](resources/english-q4-new.png)
- [resources/english-q4-old.png](resources/english-q4-old.png)

</details>



This document covers the different ChatGLM model variants available and quantization options for memory optimization. It explains the memory requirements, loading patterns, and hardware considerations for deploying different model configurations.

For information about installation and environment setup, see [Installation and Dependencies](#1.1). For deployment strategies across different hardware configurations, see [Model Deployment](#3).

## Model Variants Overview

The ChatGLM ecosystem includes several model variants designed for different use cases, each with specific capabilities and requirements.

```mermaid
graph TB
    subgraph "Base Models"
        CHATGLM6B["ChatGLM-6B<br/>THUDM/chatglm-6b"]
        CHATGLM2["ChatGLM2-6B<br/>THUDM/chatglm2-6b"]
    end
    
    subgraph "Specialized Variants"
        VISUAL["VisualGLM-6B<br/>Multimodal Image+Text"]
        CODEGEEX["CodeGeeX2<br/>Code Generation"]
    end
    
    subgraph "Quantized Versions"
        INT4["chatglm-6b-int4<br/>4-bit quantized"]
        INT8["chatglm-6b-int8<br/>8-bit quantized"]
    end
    
    subgraph "Demo Interfaces"
        CLI_VISION["cli_demo_vision.py"]
        WEB_VISION["web_demo_vision.py"]
        CLI_DEMO["cli_demo.py"]
        WEB_DEMO["web_demo.py"]
    end
    
    CHATGLM6B --> INT4
    CHATGLM6B --> INT8
    CHATGLM2 --> CODEGEEX
    CHATGLM6B --> VISUAL
    
    VISUAL --> CLI_VISION
    VISUAL --> WEB_VISION
    CHATGLM6B --> CLI_DEMO
    CHATGLM6B --> WEB_DEMO
    
    style CHATGLM6B fill:#f9f9f9
    style VISUAL fill:#f0f8ff
    style INT4 fill:#e8f5e8
```

**Sources:** [README.md:48-71](), [UPDATE.md:2-6]()

### ChatGLM-6B (Base Model)
The primary 6.2 billion parameter bilingual conversational model supporting Chinese and English dialogue. This is the main model documented in this repository.

**Model Identifier:** `THUDM/chatglm-6b`

### VisualGLM-6B (Multimodal)
A multimodal extension supporting both text and image understanding capabilities. Requires additional dependencies including `SwissArmyTransformer` and `torchvision`.

**Demo Files:** [cli_demo_vision.py](), [web_demo_vision.py]()

### ChatGLM2-6B (Enhanced Version)
An upgraded version with improved performance, longer context length (32K vs 2K), and more efficient inference using Multi-Query Attention.

### CodeGeeX2
A code generation model based on ChatGLM2-6B, specialized for programming tasks across 100+ programming languages.

**Sources:** [README.md:48-53](), [README.md:54-60](), [UPDATE.md:2-6]()

## Quantization Options and Memory Requirements

Quantization reduces model memory requirements by using lower precision number representations, enabling deployment on consumer-grade hardware.

| Quantization Level | GPU Memory (Inference) | GPU Memory (Fine-tuning) | CPU Memory |
|-------------------|------------------------|--------------------------|------------|
| FP16 (No Quantization) | 13 GB | 14 GB | 32 GB |
| INT8 | 8 GB | 9 GB | ~10 GB |
| INT4 | 6 GB | 7 GB | ~5.2 GB |

```mermaid
graph LR
    subgraph "Loading Methods"
        STANDARD["AutoModel.from_pretrained()"]
        QUANTIZE_RUNTIME["model.quantize(bits)"]
        PREQUANTIZED["Pre-quantized Models"]
    end
    
    subgraph "Runtime Quantization"
        QUANT4["quantize(4)"]
        QUANT8["quantize(8)"]
    end
    
    subgraph "Pre-quantized Models"
        MODEL_INT4["THUDM/chatglm-6b-int4"]
        MODEL_INT8["THUDM/chatglm-6b-int8"]
    end
    
    subgraph "Precision Backends"
        HALF[".half() - FP16"]
        FLOAT[".float() - FP32"]
        CUDA[".cuda() - GPU"]
        CPU_BACKEND["CPU Backend"]
        MPS[".to('mps') - Apple Silicon"]
    end
    
    STANDARD --> QUANTIZE_RUNTIME
    QUANTIZE_RUNTIME --> QUANT4
    QUANTIZE_RUNTIME --> QUANT8
    
    PREQUANTIZED --> MODEL_INT4
    PREQUANTIZED --> MODEL_INT8
    
    QUANT4 --> HALF
    QUANT8 --> HALF
    MODEL_INT4 --> HALF
    MODEL_INT8 --> HALF
    
    HALF --> CUDA
    FLOAT --> CPU_BACKEND
    HALF --> MPS
    
    style QUANT4 fill:#e8f5e8
    style MODEL_INT4 fill:#e8f5e8
```

**Sources:** [README.md:126-131](), [README.md:242-259]()

## Loading Patterns and Code Implementation

### Standard FP16 Loading
The default loading pattern uses FP16 precision for optimal quality with higher memory requirements:

```python
# Referenced from README.md:142-144
tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True)
model = AutoModel.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True).half().cuda()
```

### Runtime Quantization
Apply quantization during model loading to reduce memory usage:

```python
# Referenced from README.md:247
model = AutoModel.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True).quantize(8).half().cuda()
```

### Pre-quantized Model Loading
Load models that have been pre-quantized for faster initialization:

```python
# Referenced from README.md:257
model = AutoModel.from_pretrained("THUDM/chatglm-6b-int4", trust_remote_code=True).half().cuda()
```

**Sources:** [README.md:139-162](), [README.md:245-259]()

## Hardware-Specific Deployment Configurations

```mermaid
graph TD
    subgraph "Hardware Targets"
        SINGLE_GPU["Single GPU<br/>CUDA Backend"]
        MULTI_GPU["Multi-GPU<br/>load_model_on_gpus"]
        CPU_ONLY["CPU Only<br/>Float Backend"]
        APPLE_GPU["Apple Silicon<br/>MPS Backend"]
    end
    
    subgraph "Memory Constraints"
        HIGH_VRAM["≥13GB VRAM<br/>FP16 Models"]
        MID_VRAM["6-8GB VRAM<br/>Quantized Models"]
        LOW_VRAM["<6GB VRAM<br/>Multi-GPU Split"]
        HIGH_RAM["≥32GB RAM<br/>CPU Deployment"]
    end
    
    subgraph "Loading Functions"
        UTILS_LOAD["utils.load_model_on_gpus"]
        STANDARD_LOAD["AutoModel.from_pretrained"]
        LOCAL_LOAD["Local Path Loading"]
    end
    
    HIGH_VRAM --> SINGLE_GPU
    MID_VRAM --> SINGLE_GPU
    LOW_VRAM --> MULTI_GPU
    HIGH_RAM --> CPU_ONLY
    
    SINGLE_GPU --> STANDARD_LOAD
    MULTI_GPU --> UTILS_LOAD
    CPU_ONLY --> STANDARD_LOAD
    APPLE_GPU --> LOCAL_LOAD
    
    style UTILS_LOAD fill:#fff3e0
    style LOCAL_LOAD fill:#f3e5f5
```

**Sources:** [README.md:290-296](), [README.md:262-272](), [README.md:275-288]()

### Multi-GPU Deployment
For systems with multiple GPUs where individual GPU memory is insufficient:

```python
# Referenced from README.md:293-294
from utils import load_model_on_gpus
model = load_model_on_gpus("THUDM/chatglm-6b", num_gpus=2)
```

### CPU Deployment
For systems without GPU hardware:

```python
# Referenced from README.md:264
model = AutoModel.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True).float()
```

### Apple Silicon (MPS) Deployment
For Mac systems with Apple Silicon GPUs, requires local model loading:

```python
# Referenced from README.md:280
model = AutoModel.from_pretrained("your local path", trust_remote_code=True).half().to('mps')
```

**Sources:** [README.md:290-296](), [README.md:262-272](), [README.md:275-288](), [utils.py]()

## Quantization Performance Considerations

### Performance Impact
- **INT4 Quantization:** Minimal performance degradation while significantly reducing memory requirements
- **INT8 Quantization:** Better quality retention compared to INT4 with moderate memory savings
- **Context Length:** Performance degrades after 2048 tokens (training length) regardless of quantization

### Advanced Quantization
The codebase mentions support for advanced quantization methods like GPT-Q for further optimization, though specific implementations are not included in the current repository.

**Sources:** [README.md:250-252](), [README.md:252]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli_demo.py](cli_demo.py)
- [resources/cli-demo.png](resources/cli-demo.png)
- [resources/web-demo.png](resources/web-demo.png)

</details>



This document covers all available user interfaces for interacting with ChatGLM-6B models, including command-line, web-based, and programmatic interfaces. These interfaces provide different interaction modalities for various use cases, from development and testing to production deployment.

For information about model deployment and hardware configuration, see [Model Deployment](#3). For details about the core model implementation and loading strategies, see [Overview](#1).

## Interface Architecture Overview

ChatGLM-6B provides multiple interface layers that allow users to interact with the model through different channels. All interfaces share common underlying components while providing distinct user experiences.

### Core Interface Components

```mermaid
graph TB
    subgraph "Model Layer"
        TOKENIZER["AutoTokenizer.from_pretrained()"]
        MODEL["AutoModel.from_pretrained()"]
        STREAM_CHAT["model.stream_chat()"]
    end
    
    subgraph "Interface Layer"
        CLI["cli_demo.py"]
        WEB_GRADIO["web_demo.py"]
        WEB_STREAMLIT["web_demo2.py"]
        WEB_OLD["web_demo_old.py"]
        API["api.py"]
        VISION_CLI["cli_demo_vision.py"]
        VISION_WEB["web_demo_vision.py"]
    end
    
    subgraph "User Input"
        TERMINAL["Terminal Input"]
        BROWSER["Browser Interface"]
        HTTP["HTTP Requests"]
        IMAGES["Image + Text Input"]
    end
    
    TOKENIZER --> CLI
    TOKENIZER --> WEB_GRADIO
    TOKENIZER --> WEB_STREAMLIT
    TOKENIZER --> API
    TOKENIZER --> VISION_CLI
    TOKENIZER --> VISION_WEB
    
    MODEL --> CLI
    MODEL --> WEB_GRADIO
    MODEL --> WEB_STREAMLIT
    MODEL --> API
    MODEL --> VISION_CLI
    MODEL --> VISION_WEB
    
    STREAM_CHAT --> CLI
    STREAM_CHAT --> WEB_GRADIO
    STREAM_CHAT --> WEB_STREAMLIT
    STREAM_CHAT --> API
    
    TERMINAL --> CLI
    BROWSER --> WEB_GRADIO
    BROWSER --> WEB_STREAMLIT
    BROWSER --> WEB_OLD
    HTTP --> API
    IMAGES --> VISION_CLI
    IMAGES --> VISION_WEB
```

**Sources:** [README.md:185-240](), [cli_demo.py:1-59]()

### Interface Types and Use Cases

| Interface Type | File | Framework | Primary Use Case |
|---------------|------|-----------|------------------|
| Command Line | `cli_demo.py` | Native Python | Development, testing, terminal environments |
| Web (Primary) | `web_demo.py` | Gradio | Interactive web demonstrations |
| Web (Alternative) | `web_demo2.py` | Streamlit | Alternative web interface |
| Web (Legacy) | `web_demo_old.py` | Gradio | Backward compatibility |
| REST API | `api.py` | FastAPI | Programmatic integration |
| Vision CLI | `cli_demo_vision.py` | Native Python | Multimodal terminal interaction |
| Vision Web | `web_demo_vision.py` | Gradio | Multimodal web interface |

**Sources:** [README.md:185-240]()

## Command Line Interface

The CLI interface provides terminal-based interaction through [cli_demo.py:1-59](). It implements a continuous conversation loop with streaming response display and conversation history management.

### CLI Core Components

```mermaid
graph LR
    subgraph "CLI Flow"
        MAIN["main()"]
        INPUT["input() loop"]
        COMMANDS["Command Processing"]
        STREAM["Stream Response"]
        HISTORY["History Management"]
    end
    
    subgraph "Model Integration"
        TOKENIZER_LOAD["AutoTokenizer.from_pretrained()"]
        MODEL_LOAD["AutoModel.from_pretrained().half().cuda()"]
        STREAM_CHAT["model.stream_chat()"]
    end
    
    subgraph "User Commands"
        CLEAR_CMD["'clear' command"]
        STOP_CMD["'stop' command"]
        QUERY["Text queries"]
    end
    
    MAIN --> INPUT
    INPUT --> COMMANDS
    COMMANDS --> CLEAR_CMD
    COMMANDS --> STOP_CMD
    COMMANDS --> QUERY
    
    QUERY --> STREAM_CHAT
    STREAM_CHAT --> STREAM
    STREAM --> HISTORY
    
    TOKENIZER_LOAD --> STREAM_CHAT
    MODEL_LOAD --> STREAM_CHAT
    
    CLEAR_CMD --> HISTORY
```

**Sources:** [cli_demo.py:29-58]()

### CLI Implementation Details

The CLI interface loads the model components at startup:

```python
tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True)
model = AutoModel.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True).half().cuda()
```

The main interaction loop in [cli_demo.py:33-54]() handles:

- **User Input Processing**: Accepts text queries through `input()` 
- **Command Recognition**: Processes `clear` and `stop` commands
- **Streaming Response**: Uses `model.stream_chat()` for real-time output
- **History Management**: Maintains conversation context across turns
- **Signal Handling**: Supports interruption via SIGINT

### CLI Commands

| Command | Function | Implementation |
|---------|----------|----------------|
| `clear` | Reset conversation history | `history = []` and screen clear |
| `stop` | Exit program | Break from main loop |
| Text input | Generate response | Pass to `model.stream_chat()` |

**Sources:** [cli_demo.py:35-41]()

### CLI Display Management

The interface includes a display management system in [cli_demo.py:42-54]() that:

- Clears screen periodically during streaming (every 8 tokens)
- Uses `build_prompt()` to format conversation history
- Handles cross-platform screen clearing (`cls` for Windows, `clear` for Unix)
- Provides visual feedback through `flush=True` output

**Sources:** [cli_demo.py:16-21](), [cli_demo.py:48-54]()

## Web Interfaces

ChatGLM-6B provides multiple web-based interfaces for browser interaction, each using different web frameworks and offering distinct user experiences.

### Web Interface Architecture

```mermaid
graph TB
    subgraph "Web Frameworks"
        GRADIO["Gradio Framework"]
        STREAMLIT["Streamlit Framework"]
        GRADIO_OLD["Gradio (Legacy)"]
    end
    
    subgraph "Web Demo Files"
        WEB_DEMO["web_demo.py"]
        WEB_DEMO2["web_demo2.py"]
        WEB_OLD["web_demo_old.py"]
    end
    
    subgraph "Features"
        TYPEWRITER["Typewriter Effect"]
        PARAMS["Parameter Controls"]
        HISTORY_UI["Chat History UI"]
        SHARE["Public Sharing"]
    end
    
    subgraph "Deployment"
        LOCAL["Local Server"]
        PUBLIC["Public Access"]
        BROWSER["Browser Interface"]
    end
    
    GRADIO --> WEB_DEMO
    STREAMLIT --> WEB_DEMO2
    GRADIO_OLD --> WEB_OLD
    
    WEB_DEMO --> TYPEWRITER
    WEB_DEMO --> PARAMS
    WEB_DEMO --> HISTORY_UI
    
    WEB_DEMO --> LOCAL
    WEB_DEMO2 --> LOCAL
    WEB_OLD --> LOCAL
    
    LOCAL --> BROWSER
    PUBLIC --> BROWSER
    
    WEB_DEMO --> SHARE
```

**Sources:** [README.md:194-207]()

### Primary Web Demo (Gradio)

The main web interface [web_demo.py]() uses the Gradio framework and provides:

- **Typewriter Effect**: Real-time streaming response display
- **Parameter Configuration**: Adjustable generation parameters
- **Chat History**: Multi-turn conversation management
- **Public Sharing**: Optional public URL generation

Launch command:
```bash
python web_demo.py
```

The interface runs a web server accessible through browsers, with default configuration using `share=False` for better performance. The README notes that enabling `share=True` routes traffic through Gradio servers, which degrades the typewriter experience.

**Sources:** [README.md:198-204]()

### Alternative Web Demo (Streamlit)

The Streamlit-based interface [web_demo2.py]() provides an alternative web framework implementation. This was contributed by the community and offers a different user experience paradigm.

**Sources:** [README.md:206]()

### Legacy Web Demo

The legacy interface [web_demo_old.py]() maintains backward compatibility for older deployment scenarios or different feature requirements.

**Sources:** File reference from architecture diagrams

### Web Interface Features

| Feature | Primary Demo | Streamlit Demo | Legacy Demo |
|---------|-------------|----------------|-------------|
| Framework | Gradio | Streamlit | Gradio (old) |
| Typewriter Effect | ✓ | - | - |
| Parameter Controls | ✓ | ✓ | ✓ |
| Public Sharing | ✓ | - | ✓ |
| Multi-turn Chat | ✓ | ✓ | ✓ |

**Sources:** [README.md:194-207]()

## Vision Capabilities

ChatGLM-6B includes multimodal interfaces that support image understanding through VisualGLM-6B integration. These interfaces extend the base functionality to handle both text and image inputs.

### Vision Interface Components

```mermaid
graph TB
    subgraph "Vision Models"
        VISUAL_GLM["VisualGLM-6B"]
        SWISS_ARMY["SwissArmyTransformer"]
        TORCHVISION["torchvision"]
    end
    
    subgraph "Vision Interfaces"
        CLI_VISION["cli_demo_vision.py"]
        WEB_VISION["web_demo_vision.py"]
    end
    
    subgraph "Input Types"
        TEXT_INPUT["Text Queries"]
        IMAGE_INPUT["Image Files"]
        MULTIMODAL["Text + Image"]
    end
    
    subgraph "Processing"
        IMAGE_PROC["Image Processing"]
        TEXT_PROC["Text Processing"]
        FUSION["Multimodal Fusion"]
    end
    
    VISUAL_GLM --> CLI_VISION
    VISUAL_GLM --> WEB_VISION
    SWISS_ARMY --> VISUAL_GLM
    TORCHVISION --> VISUAL_GLM
    
    TEXT_INPUT --> CLI_VISION
    IMAGE_INPUT --> CLI_VISION
    MULTIMODAL --> CLI_VISION
    
    TEXT_INPUT --> WEB_VISION
    IMAGE_INPUT --> WEB_VISION
    MULTIMODAL --> WEB_VISION
    
    CLI_VISION --> IMAGE_PROC
    CLI_VISION --> TEXT_PROC
    WEB_VISION --> IMAGE_PROC
    WEB_VISION --> TEXT_PROC
    
    IMAGE_PROC --> FUSION
    TEXT_PROC --> FUSION
```

**Sources:** [README.md:66-70]()

### Vision Interface Requirements

The vision interfaces require additional dependencies beyond the base ChatGLM-6B installation:

- **SwissArmyTransformer**: Core framework for VisualGLM-6B
- **torchvision**: Image processing capabilities

These dependencies must be installed separately before using the vision demos.

**Sources:** [README.md:70]()

### Vision Demo Usage

The vision capabilities are accessible through two interfaces:

1. **CLI Vision Demo**: [cli_demo_vision.py]() for terminal-based multimodal interaction
2. **Web Vision Demo**: [web_demo_vision.py]() for browser-based multimodal interaction

Both interfaces support image understanding tasks combined with conversational capabilities, extending the base ChatGLM-6B functionality to multimodal scenarios.

**Sources:** [README.md:70]()

## REST API Service

The REST API provides programmatic access to ChatGLM-6B through HTTP endpoints, enabling integration with external applications and services.

### API Architecture

```mermaid
graph LR
    subgraph "API Stack"
        FASTAPI["FastAPI Framework"]
        UVICORN["Uvicorn Server"]
        API_PY["api.py"]
    end
    
    subgraph "HTTP Interface"
        POST_ENDPOINT["POST /"]
        JSON_REQUEST["JSON Request"]
        JSON_RESPONSE["JSON Response"]
    end
    
    subgraph "Request Processing"
        PROMPT_PROC["Prompt Processing"]
        HISTORY_PROC["History Processing"]
        MODEL_CALL["Model Inference"]
        RESPONSE_FORMAT["Response Formatting"]
    end
    
    subgraph "Model Integration"
        TOKENIZER_API["AutoTokenizer"]
        MODEL_API["AutoModel"]
        CHAT_API["model.chat()"]
    end
    
    FASTAPI --> API_PY
    UVICORN --> FASTAPI
    
    API_PY --> POST_ENDPOINT
    POST_ENDPOINT --> JSON_REQUEST
    JSON_REQUEST --> PROMPT_PROC
    JSON_REQUEST --> HISTORY_PROC
    
    PROMPT_PROC --> MODEL_CALL
    HISTORY_PROC --> MODEL_CALL
    MODEL_CALL --> CHAT_API
    
    TOKENIZER_API --> CHAT_API
    MODEL_API --> CHAT_API
    
    CHAT_API --> RESPONSE_FORMAT
    RESPONSE_FORMAT --> JSON_RESPONSE
```

**Sources:** [README.md:220-239]()

### API Deployment

The API service requires additional dependencies:
```bash
pip install fastapi uvicorn
```

Launch the service:
```bash
python api.py
```

The service deploys on localhost port 8000 by default.

**Sources:** [README.md:221-224]()

### API Request Format

The API accepts POST requests to the root endpoint with JSON payload:

```bash
curl -X POST "http://127.0.0.1:8000" \
     -H 'Content-Type: application/json' \
     -d '{"prompt": "你好", "history": []}'
```

**Request Fields:**
- `prompt`: String containing the user query
- `history`: Array of previous conversation turns

**Sources:** [README.md:225-230]()

### API Response Format

The API returns structured JSON responses:

```json
{
  "response": "你好👋！我是人工智能助手 ChatGLM-6B，很高兴见到你，欢迎问我任何问题。",
  "history": [["你好", "你好👋！我是人工智能助手 ChatGLM-6B，很高兴见到你，欢迎问我任何问题。"]],
  "status": 200,
  "time": "2023-03-23 21:38:40"
}
```

**Response Fields:**
- `response`: Generated model response string
- `history`: Updated conversation history array
- `status`: HTTP status code
- `time`: Response timestamp

**Sources:** [README.md:231-239]()

### API Integration Patterns

The REST API enables various integration patterns:

- **Microservice Architecture**: Embed ChatGLM-6B as a service component
- **Application Integration**: Add conversational AI to existing applications
- **Batch Processing**: Process multiple queries programmatically
- **Cross-Platform Access**: Access from any HTTP-capable environment

**Sources:** [README.md:220-239]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli_demo.py](cli_demo.py)
- [cli_demo_vision.py](cli_demo_vision.py)
- [resources/cli-demo.png](resources/cli-demo.png)
- [resources/web-demo.png](resources/web-demo.png)
- [web_demo_vision.py](web_demo_vision.py)

</details>



The Command Line Interface provides terminal-based interaction with ChatGLM-6B models for both text-only and multimodal conversations. This interface offers real-time streaming responses and conversation history management through simple command-line operations.

For web-based interfaces using Gradio or Streamlit, see [Web Interfaces](#2.2). For REST API access, see [REST API Service](#2.4).

## Basic Usage and Commands

The CLI demo operates through a simple interactive loop that accepts user input and generates streaming responses. The interface supports several built-in commands for session management:

| Command | Function | Description |
|---------|----------|-------------|
| `stop` | Exit program | Terminates the CLI session |
| `clear` | Clear history | Resets conversation history and clears screen |
| `Ctrl+C` | Interrupt streaming | Stops current response generation |

The main interaction flow follows this pattern:

```mermaid
graph TD
    START["Program Start"] --> INIT["Model Initialization"]
    INIT --> WELCOME["Display Welcome Message"]
    WELCOME --> INPUT["User Input Prompt"]
    INPUT --> CHECK_STOP{"Input == 'stop'?"}
    CHECK_STOP -->|Yes| EXIT["Program Exit"]
    CHECK_STOP -->|No| CHECK_CLEAR{"Input == 'clear'?"}
    CHECK_CLEAR -->|Yes| CLEAR_HIST["Clear History & Screen"]
    CLEAR_HIST --> WELCOME
    CHECK_CLEAR -->|No| STREAM_CHAT["model.stream_chat()"]
    STREAM_CHAT --> DISPLAY["Display Response"]
    DISPLAY --> INPUT
```

Sources: [cli_demo.py:29-58]()

## Model Initialization

The CLI automatically loads the ChatGLM-6B model during startup using the standard Hugging Face transformers library:

```mermaid
graph LR
    TOKENIZER["AutoTokenizer.from_pretrained()"] --> MODEL_LOAD["AutoModel.from_pretrained()"]
    MODEL_LOAD --> HALF_PRECISION[".half()"]
    HALF_PRECISION --> CUDA_MOVE[".cuda()"]
    CUDA_MOVE --> EVAL_MODE[".eval()"]
    EVAL_MODE --> READY["Model Ready"]
```

The initialization process includes:
- Loading from `"THUDM/chatglm-6b"` model identifier
- Converting to half-precision (FP16) for memory efficiency
- Moving to CUDA device for GPU acceleration  
- Setting evaluation mode to disable training-specific behaviors

Sources: [cli_demo.py:7-9]()

## Streaming Response System

The CLI implements a real-time streaming response mechanism using the `model.stream_chat()` method. This provides incremental response generation with periodic screen updates:

```mermaid
graph TD
    QUERY["User Query"] --> STREAM_START["model.stream_chat(tokenizer, query, history)"]
    STREAM_START --> RESPONSE_ITER["Response Iterator"]
    RESPONSE_ITER --> COUNT_CHECK{"count % 8 == 0?"}
    COUNT_CHECK -->|Yes| CLEAR_SCREEN["os.system(clear_command)"]
    CLEAR_SCREEN --> BUILD_PROMPT["build_prompt(history)"]
    BUILD_PROMPT --> DISPLAY_UPDATE["Print Updated Response"]
    COUNT_CHECK -->|No| CONTINUE_ITER["Continue Iteration"]
    DISPLAY_UPDATE --> SIGNAL_CHECK{"stop_stream signal?"}
    CONTINUE_ITER --> SIGNAL_CHECK
    SIGNAL_CHECK -->|Yes| BREAK_STREAM["Break Stream"]
    SIGNAL_CHECK -->|No| RESPONSE_ITER
    BREAK_STREAM --> FINAL_DISPLAY["Final Screen Update"]
```

The streaming system includes:
- **Response chunking**: Updates display every 8 iterations for smooth visual feedback
- **Signal handling**: `signal.SIGINT` handler allows graceful interruption with Ctrl+C
- **Screen management**: Platform-specific screen clearing (`cls` on Windows, `clear` on Unix)
- **History preservation**: Each response updates the conversation history for context

Sources: [cli_demo.py:42-54](), [cli_demo.py:24-27]()

## Vision CLI Variant

The `cli_demo_vision.py` implements multimodal capabilities for VisualGLM-6B, extending the basic CLI with image processing:

```mermaid
graph TD
    START_VISION["Vision CLI Start"] --> IMAGE_INPUT["Input Image Path"]
    IMAGE_INPUT --> CHECK_STOP_IMG{"Path == 'stop'?"}
    CHECK_STOP_IMG -->|Yes| EXIT_VISION["Exit Program"]
    CHECK_STOP_IMG -->|No| DEFAULT_QUERY["Default: '描述这张图片'"]
    DEFAULT_QUERY --> VISION_STREAM["model.stream_chat(tokenizer, image_path, query, history)"]
    VISION_STREAM --> DISPLAY_RESPONSE["Display Response"]
    DISPLAY_RESPONSE --> TEXT_INPUT["Text Input Loop"]
    TEXT_INPUT --> CHECK_CLEAR_VISION{"Input == 'clear'?"}
    CHECK_CLEAR_VISION -->|Yes| IMAGE_INPUT
    CHECK_CLEAR_VISION -->|No| CHECK_STOP_TEXT{"Input == 'stop'?"}
    CHECK_STOP_TEXT -->|Yes| EXIT_VISION
    CHECK_STOP_TEXT -->|No| VISION_STREAM
```

Key differences from text-only CLI:
- **Image path input**: Initial step requests file path to image
- **Three-parameter streaming**: `model.stream_chat(tokenizer, image_path, query, history)`
- **Nested loop structure**: Outer loop for image selection, inner loop for text conversation
- **Default description query**: Automatically asks "描述这张图片" (Describe this image) for new images

Sources: [cli_demo_vision.py:31-64]()

## Platform Compatibility and Technical Details

The CLI implementation includes cross-platform compatibility features:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| Platform Detection | `platform.system()` | Identify operating system |
| Screen Clearing | `'cls'` (Windows) / `'clear'` (Unix) | Platform-specific clear commands |
| Readline Support | `import readline` | Enhanced input editing capabilities |
| Signal Handling | `signal.SIGINT` | Graceful interruption handling |

The `build_prompt()` function constructs the display format by concatenating conversation history:

```mermaid
graph LR
    HISTORY["Conversation History"] --> ITERATE["Iterate Query/Response Pairs"]
    ITERATE --> FORMAT["Format: '用户：{query}\\n\\nChatGLM-6B：{response}'"]
    FORMAT --> CONCAT["Concatenate with Welcome Message"]
    CONCAT --> PROMPT_STRING["Complete Prompt String"]
```

Sources: [cli_demo.py:11-12](), [cli_demo.py:16-21](), [cli_demo_vision.py:18-23]()

## Memory and Performance Considerations

The CLI operates with the following resource characteristics:
- **GPU Memory**: Requires ~13GB VRAM for FP16 model loading
- **Streaming Efficiency**: Incremental response generation reduces perceived latency
- **History Management**: Conversation context maintained in memory for multi-turn dialogue
- **Screen Updates**: Periodic clearing prevents terminal overflow during long responses

The implementation prioritizes user experience through real-time feedback while maintaining efficient resource utilization for interactive terminal-based conversations.

Sources: [cli_demo.py:8](), [cli_demo.py:42-54]()

---

# Page: Web Interfaces

# Web Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils.py](utils.py)
- [web_demo.py](web_demo.py)
- [web_demo2.py](web_demo2.py)
- [web_demo_old.py](web_demo_old.py)

</details>



## Purpose and Scope

This document covers the web-based interfaces for interacting with ChatGLM-6B models through browser applications. The repository provides three distinct web interface implementations using different frameworks: Gradio, Streamlit, and a legacy Gradio interface. These interfaces enable users to engage in conversational interactions with the model through graphical user interfaces without requiring command-line interaction.

For command-line interaction, see [CLI Interface](#2.1). For REST API access, see [REST API Service](#2.4). For vision-enabled web interfaces, see [Vision Capabilities](#2.3).

## Architecture Overview

The web interfaces share a common architecture pattern while using different presentation frameworks. All interfaces load the ChatGLM-6B model directly and provide streaming conversational capabilities with configurable generation parameters.

**Web Interface Architecture**

```mermaid
graph TB
    subgraph "Model Layer"
        AutoTokenizer["AutoTokenizer.from_pretrained()"]
        AutoModel["AutoModel.from_pretrained()"]
        StreamChat["model.stream_chat()"]
    end
    
    subgraph "Interface Frameworks"
        GradioDemo["web_demo.py<br/>gr.Blocks()"]
        StreamlitDemo["web_demo2.py<br/>st.streamlit"]
        GradioLegacy["web_demo_old.py<br/>gr.Blocks()"]
    end
    
    subgraph "UI Components"
        ChatDisplay["Chatbot Display"]
        UserInput["Text Input"]
        Parameters["Generation Parameters<br/>max_length, top_p, temperature"]
        Controls["Submit/Clear Buttons"]
    end
    
    subgraph "Processing Layer"
        ParseText["parse_text()<br/>markdown processing"]
        Postprocess["postprocess()<br/>mdtex2html conversion"]
        StateManagement["Conversation History"]
    end
    
    AutoTokenizer --> StreamChat
    AutoModel --> StreamChat
    
    GradioDemo --> ChatDisplay
    StreamlitDemo --> ChatDisplay
    GradioLegacy --> ChatDisplay
    
    ChatDisplay --> ParseText
    ParseText --> Postprocess
    UserInput --> StreamChat
    Parameters --> StreamChat
    StreamChat --> StateManagement
    
    Controls --> StateManagement
```

Sources: [web_demo.py:1-101](), [web_demo2.py:1-72](), [web_demo_old.py:1-46]()

## Gradio Interface (web_demo.py)

The primary Gradio interface provides a polished conversational experience with advanced text processing and markdown rendering capabilities.

### Core Components

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| Model Loading | `AutoModel.from_pretrained("THUDM/chatglm-6b").half().cuda()` | Loads model in FP16 on GPU |
| Tokenizer | `AutoTokenizer.from_pretrained("THUDM/chatglm-6b")` | Handles text tokenization |
| Chatbot UI | `gr.Chatbot()` | Displays conversation history |
| Text Processing | `parse_text()` and custom `postprocess()` | Handles markdown and code blocks |

### Text Processing Pipeline

The interface includes sophisticated text processing for markdown rendering:

**Text Processing Flow**

```mermaid
graph LR
    UserInput["User Input"] --> ParseText["parse_text()"]
    ParseText --> CodeBlocks["Code Block Processing<br/>``` handling"]
    CodeBlocks --> HTMLEscape["HTML Entity Escaping<br/>&lt; &gt; &nbsp;"]
    HTMLEscape --> StreamChat["model.stream_chat()"]
    StreamChat --> Response["Model Response"]
    Response --> PostProcess["postprocess()"]
    PostProcess --> MDTexHTML["mdtex2html.convert()"]
    MDTexHTML --> ChatDisplay["gr.Chatbot Display"]
```

Sources: [web_demo.py:26-56](), [web_demo.py:12-20]()

The `parse_text()` function [web_demo.py:26-56]() handles code block formatting by:
- Detecting triple backtick code blocks
- Converting to HTML `<pre><code>` elements
- Escaping special characters within code blocks
- Adding line breaks for proper display

### Interface Layout

The Gradio interface uses a structured layout:

```python
with gr.Blocks() as demo:
    chatbot = gr.Chatbot()
    with gr.Row():
        with gr.Column(scale=4):
            user_input = gr.Textbox(placeholder="Input...", lines=10)
            submitBtn = gr.Button("Submit", variant="primary")
        with gr.Column(scale=1):
            emptyBtn = gr.Button("Clear History")
            max_length = gr.Slider(0, 4096, value=2048)
            top_p = gr.Slider(0, 1, value=0.7, step=0.01)
            temperature = gr.Slider(0, 1, value=0.95, step=0.01)
```

Sources: [web_demo.py:76-92]()

### Event Handling

The interface connects user interactions to model functionality through event handlers:
- `submitBtn.click()` triggers the `predict()` function [web_demo.py:95-97]()
- `emptyBtn.click()` calls `reset_state()` to clear conversation history [web_demo.py:99]()
- Conversation state is maintained using `gr.State([])` [web_demo.py:93]()

Sources: [web_demo.py:59-73](), [web_demo.py:95-99]()

## Streamlit Interface (web_demo2.py)

The Streamlit interface provides an alternative implementation with Chinese language support and session-based state management.

### Key Features

| Feature | Implementation | Description |
|---------|----------------|-------------|
| Caching | `@st.cache_resource` | Caches model loading for performance |
| Conversation Limit | `MAX_TURNS = 20` | Limits conversation history |
| Message Display | `streamlit_chat.message()` | Renders chat bubbles |
| Sidebar Controls | `st.sidebar.slider()` | Parameter controls in sidebar |

### Model Caching Strategy

```python
@st.cache_resource
def get_model():
    tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True)
    model = AutoModel.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True).half().cuda()
    model = model.eval()
    return tokenizer, model
```

The `@st.cache_resource` decorator [web_demo2.py:12]() ensures the model is loaded only once per session, improving performance for multiple interactions.

Sources: [web_demo2.py:12-17]()

### Session State Management

**Streamlit State Flow**

```mermaid
graph TB
    SessionInit["st.session_state['state'] = []"] --> UserSubmit["st.button('发送')"]
    UserSubmit --> Predict["predict() function"]
    Predict --> GetModel["get_model()<br/>@st.cache_resource"]
    GetModel --> StreamChat["model.stream_chat()"]
    StreamChat --> UpdateState["Update session_state['state']"]
    UpdateState --> MessageDisplay["message() components"]
    MessageDisplay --> HistoryLimit["MAX_TURNS truncation"]
```

Sources: [web_demo2.py:65-71](), [web_demo2.py:24-45]()

The interface maintains conversation history in `st.session_state['state']` [web_demo2.py:65-66]() and implements turn limiting to prevent memory issues [web_demo2.py:31-32]().

## Legacy Interface (web_demo_old.py)

The legacy Gradio interface represents an earlier implementation with a simpler design pattern.

### Design Differences

| Aspect | Legacy Interface | Current Interface |
|--------|------------------|-------------------|
| Display Method | Individual `gr.Markdown` components | Single `gr.Chatbot` component |
| Text Processing | None | `parse_text()` and `postprocess()` |
| Layout | Fixed visible/invisible text boxes | Dynamic chatbot interface |
| Updates | Manual visibility toggling | Automatic chatbot updates |

### Implementation Pattern

The legacy interface uses a fixed array of text boxes:

```python
text_boxes = []
for i in range(MAX_BOXES):
    if i % 2 == 0:
        text_boxes.append(gr.Markdown(visible=False, label="提问："))
    else:
        text_boxes.append(gr.Markdown(visible=False, label="回复："))
```

Updates are handled by toggling visibility and updating values of individual components [web_demo_old.py:17-23]().

Sources: [web_demo_old.py:28-34](), [web_demo_old.py:12-24]()

## Common Components and Functionality

All web interfaces share core functionality for model interaction and parameter configuration.

### Model Loading Pattern

```python
tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True)
model = AutoModel.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True).half().cuda()
model = model.eval()
```

This pattern is consistent across all interfaces [web_demo.py:5-7](), [web_demo2.py:14-16](), [web_demo_old.py:4-6]().

### Streaming Chat Integration

All interfaces use the `model.stream_chat()` method for real-time response generation:

**Stream Chat Flow**

```mermaid
graph LR
    UserInput["User Input"] --> StreamChat["model.stream_chat(tokenizer, input, history, max_length, top_p, temperature)"]
    StreamChat --> YieldResponse["Yield Response, History"]
    YieldResponse --> UpdateUI["Update UI Components"]
    UpdateUI --> ContinueStream{"More Tokens?"}
    ContinueStream -->|Yes| YieldResponse
    ContinueStream -->|No| Complete["Generation Complete"]
```

Sources: [web_demo.py:61-62](), [web_demo2.py:40-41](), [web_demo_old.py:15-16]()

## Parameter Configuration

All interfaces provide three key generation parameters:

| Parameter | Range | Default | Purpose |
|-----------|-------|---------|---------|
| `max_length` | 0-4096 | 2048 | Maximum tokens in response |
| `top_p` | 0.0-1.0 | 0.7 | Nucleus sampling threshold |
| `temperature` | 0.0-1.0 | 0.95 | Sampling randomness control |

### Parameter Implementation Variations

- **Gradio**: Horizontal sliders in right column [web_demo.py:89-91]()
- **Streamlit**: Sidebar sliders [web_demo2.py:55-63]()
- **Legacy**: Similar to main Gradio [web_demo_old.py:40-42]()

Sources: [web_demo.py:89-91](), [web_demo2.py:55-63](), [web_demo_old.py:40-42]()

## Deployment Considerations

### Launch Configuration

Each interface includes specific launch settings:

```python
# Gradio interfaces
demo.queue().launch(share=False, inbrowser=True)
```

The `queue()` method enables handling multiple concurrent users, while `inbrowser=True` automatically opens the browser [web_demo.py:101](), [web_demo_old.py:45]().

### Resource Requirements

All interfaces assume:
- CUDA-capable GPU for `.half().cuda()` model loading
- Sufficient GPU memory for the FP16 model (~13GB)
- Network access for downloading the model from Hugging Face Hub

For alternative deployment configurations including CPU and multi-GPU setups, see [Model Deployment](#3).

Sources: [web_demo.py:6](), [web_demo2.py:15](), [web_demo_old.py:5](), [utils.py:38-52]()

---

# Page: Vision Capabilities

# Vision Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UPDATE.md](UPDATE.md)
- [cli_demo_vision.py](cli_demo_vision.py)
- [resources/english-q4-new.png](resources/english-q4-new.png)
- [resources/english-q4-old.png](resources/english-q4-old.png)
- [web_demo_vision.py](web_demo_vision.py)

</details>



This section covers the vision capabilities provided by VisualGLM-6B, a multimodal conversational language model that supports image understanding alongside text-based conversations. The vision functionality allows users to upload images and engage in natural language conversations about visual content through both command-line and web interfaces.

For information about text-only conversational interfaces, see [Command Line Interface](#2.1) and [Web Interfaces](#2.2). For API-based access to vision capabilities, see [REST API Service](#2.4).

## Model Overview and Requirements

VisualGLM-6B extends the base ChatGLM-6B architecture with multimodal capabilities, enabling the model to process and understand images alongside text inputs. The vision functionality requires additional dependencies beyond the standard ChatGLM-6B installation.

### Dependencies and Model Loading

The vision capabilities rely on the `THUDM/visualglm-6b` model and require additional packages:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| SwissArmyTransformer | Required | Core transformer architecture for multimodal processing |
| torchvision | Required | Image preprocessing and computer vision utilities |
| transformers | Standard | Model loading and tokenization |

Both vision demo implementations load the model using identical patterns:

```python
tokenizer = AutoTokenizer.from_pretrained("THUDM/visualglm-6b", trust_remote_code=True)
model = AutoModel.from_pretrained("THUDM/visualglm-6b", trust_remote_code=True).half().cuda()
model = model.eval()
```

Sources: [cli_demo_vision.py:9-11](), [web_demo_vision.py:5-7](), [UPDATE.md:2,6,46,50]()

## Vision Interface Architecture

The vision capabilities are implemented through two primary interfaces that share common model interaction patterns but differ in user experience and input handling.

### System Architecture

```mermaid
graph TB
    subgraph "VisualGLM-6B Core"
        MODEL["THUDM/visualglm-6b<br/>AutoModel.from_pretrained"]
        TOKENIZER["AutoTokenizer<br/>trust_remote_code=True"]
        STREAM["model.stream_chat()<br/>Streaming Response Generator"]
    end
    
    subgraph "CLI Interface"
        CLI_MAIN["cli_demo_vision.py<br/>main()"]
        CLI_INPUT["image_path input<br/>File path string"]
        CLI_PROMPT["build_prompt()<br/>History formatting"]
        CLI_SIGNAL["signal_handler()<br/>Interrupt handling"]
    end
    
    subgraph "Web Interface"
        WEB_DEMO["web_demo_vision.py<br/>Gradio Application"]
        WEB_UPLOAD["gr.Image(type='filepath')<br/>File upload component"]
        WEB_PREDICT["predict()<br/>Chat handler"]
        WEB_NEW_IMAGE["predict_new_image()<br/>Upload handler"]
    end
    
    subgraph "User Interactions"
        IMAGE_PATH["Image File Path<br/>Local file system"]
        TEXT_QUERY["Natural Language Query<br/>Text input"]
        HISTORY["Conversation History<br/>List of tuples"]
    end
    
    MODEL --> CLI_MAIN
    MODEL --> WEB_DEMO
    TOKENIZER --> CLI_MAIN
    TOKENIZER --> WEB_DEMO
    
    CLI_INPUT --> CLI_MAIN
    IMAGE_PATH --> CLI_INPUT
    IMAGE_PATH --> WEB_UPLOAD
    TEXT_QUERY --> CLI_MAIN
    TEXT_QUERY --> WEB_PREDICT
    
    CLI_MAIN --> STREAM
    WEB_PREDICT --> STREAM
    WEB_NEW_IMAGE --> STREAM
    
    STREAM --> HISTORY
    CLI_PROMPT --> HISTORY
    
    style MODEL fill:#e1f5fe
    style STREAM fill:#f3e5f5
```

Sources: [cli_demo_vision.py:9-11,44](), [web_demo_vision.py:5-7,63,73]()

## Command Line Vision Interface

The CLI vision demo provides a terminal-based interface for interacting with images through natural language. The implementation focuses on simplicity and direct file system access.

### CLI Workflow and Components

```mermaid
flowchart TD
    START["main() entry point"]
    WELCOME["Display welcome message<br/>prefix = '欢迎使用 VisualGLM-6B 模型'"]
    IMAGE_INPUT["input('请输入图片路径：')<br/>image_path"]
    CHECK_STOP{"image_path == 'stop'"}
    INIT_QUERY["query = '描述这张图片。'<br/>Default description request"]
    
    STREAM_LOOP["model.stream_chat(tokenizer, image_path, query, history)"]
    RESPONSE_COUNT["count % 8 == 0<br/>Display refresh logic"]
    BUILD_DISPLAY["build_prompt(history, prefix)<br/>Format conversation"]
    CLEAR_SCREEN["os.system(clear_command)<br/>Terminal refresh"]
    
    USER_INPUT["input('用户：')<br/>Next query"]
    CHECK_CLEAR{"query == 'clear'"}
    CHECK_STOP_QUERY{"query == 'stop'"}
    
    START --> WELCOME
    WELCOME --> IMAGE_INPUT
    IMAGE_INPUT --> CHECK_STOP
    CHECK_STOP -->|Yes| START
    CHECK_STOP -->|No| INIT_QUERY
    INIT_QUERY --> STREAM_LOOP
    STREAM_LOOP --> RESPONSE_COUNT
    RESPONSE_COUNT --> BUILD_DISPLAY
    BUILD_DISPLAY --> CLEAR_SCREEN
    CLEAR_SCREEN --> USER_INPUT
    USER_INPUT --> CHECK_CLEAR
    CHECK_CLEAR -->|Yes| WELCOME
    CHECK_CLEAR -->|No| CHECK_STOP_QUERY
    CHECK_STOP_QUERY -->|Yes| START
    CHECK_STOP_QUERY -->|No| STREAM_LOOP
    
    style STREAM_LOOP fill:#e1f5fe
    style BUILD_DISPLAY fill:#f3e5f5
```

### Key CLI Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `main()` | Primary interface loop and conversation management | [cli_demo_vision.py:31-61]() |
| `build_prompt()` | Formats conversation history for display | [cli_demo_vision.py:18-23]() |
| `signal_handler()` | Handles Ctrl+C interruption during streaming | [cli_demo_vision.py:26-28]() |

The CLI interface uses a continuous loop structure where users first specify an image path, then engage in multi-turn conversations about that image. The `clear` command resets the conversation while `stop` terminates the program.

Sources: [cli_demo_vision.py:31-64]()

## Web Vision Interface

The web interface uses Gradio to provide a browser-based experience with image upload capabilities and real-time parameter adjustment.

### Web Interface Components

```mermaid
graph TB
    subgraph "Gradio Interface Components"
        IMAGE_COMP["gr.Image(type='filepath')<br/>Image upload component"]
        CHATBOT["gr.Chatbot()<br/>Conversation display"]
        USER_INPUT["gr.Textbox<br/>Text input field"]
        SUBMIT_BTN["submitBtn<br/>Submit button"]
        EMPTY_BTN["emptyBtn<br/>Clear History button"]
    end
    
    subgraph "Parameter Controls"
        MAX_LENGTH["gr.Slider(0, 4096, value=2048)<br/>Maximum response length"]
        TOP_P["gr.Slider(0, 1, value=0.4)<br/>Nucleus sampling parameter"]
        TEMPERATURE["gr.Slider(0, 1, value=0.8)<br/>Randomness control"]
    end
    
    subgraph "Event Handlers"
        PREDICT["predict(input, image_path, chatbot, ...)<br/>Chat response handler"]
        PREDICT_NEW["predict_new_image(image_path, ...)<br/>Image upload handler"]
        RESET_INPUT["reset_user_input()<br/>Clear text input"]
        RESET_STATE["reset_state()<br/>Clear all state"]
    end
    
    subgraph "State Management"
        HISTORY_STATE["gr.State([])<br/>Conversation history"]
        MARKDOWN["parse_text(text)<br/>Markdown processing"]
        POSTPROCESS["postprocess(self, y)<br/>Chatbot formatting"]
    end
    
    IMAGE_COMP --> PREDICT_NEW
    USER_INPUT --> PREDICT
    SUBMIT_BTN --> PREDICT
    EMPTY_BTN --> RESET_STATE
    
    PREDICT --> HISTORY_STATE
    PREDICT_NEW --> HISTORY_STATE
    RESET_STATE --> HISTORY_STATE
    
    MAX_LENGTH --> PREDICT
    TOP_P --> PREDICT
    TEMPERATURE --> PREDICT
    
    PREDICT --> MARKDOWN
    PREDICT_NEW --> MARKDOWN
    MARKDOWN --> POSTPROCESS
    
    style PREDICT fill:#e1f5fe
    style PREDICT_NEW fill:#f3e5f5
```

### Event Binding and Interactions

The web interface implements several event handlers that coordinate user interactions:

| Event | Handler | Purpose |
|-------|---------|---------|
| Submit button click | `predict()` | Process text input with current image |
| Image upload | `predict_new_image()` | Auto-describe new image |
| Image clear | `reset_state()` | Clear image and conversation |
| Empty button click | `reset_state()` | Reset entire interface |

The interface automatically triggers image description when a new image is uploaded using the default query "描述这张图片。" (Describe this image).

Sources: [web_demo_vision.py:59-78,109-118]()

## Model Interaction Patterns

Both interfaces share common patterns for interacting with the VisualGLM-6B model through the `stream_chat` method.

### Stream Chat Interface

```mermaid
sequenceDiagram
    participant USER as "User Interface"
    participant MODEL as "model.stream_chat()"
    participant TOKENIZER as "tokenizer"
    participant HISTORY as "history: List[Tuple]"
    
    USER->>MODEL: stream_chat(tokenizer, image_path, query, history, **params)
    MODEL->>TOKENIZER: Process image_path and query
    TOKENIZER->>MODEL: Encoded inputs
    
    loop Streaming Response
        MODEL->>USER: Partial response
        MODEL->>HISTORY: Update conversation state
        USER->>USER: Display/process partial response
    end
    
    MODEL->>USER: Final response
    MODEL->>HISTORY: Final conversation state
    USER->>HISTORY: Store for next turn
```

### Parameter Configuration

The vision interfaces support several generation parameters that control model behavior:

| Parameter | CLI Default | Web Default | Range | Purpose |
|-----------|-------------|-------------|-------|---------|
| `max_length` | Not specified | 2048 | 0-4096 | Maximum response length |
| `top_p` | Not specified | 0.4 | 0-1 | Nucleus sampling threshold |
| `temperature` | Not specified | 0.8 | 0-1 | Response randomness control |
| `history` | `[]` | `[]` | List | Conversation context |

The CLI interface uses default parameters while the web interface exposes these as configurable sliders.

Sources: [web_demo_vision.py:63-64,73-75,103-105]()

## Text Processing and Display

The web interface includes specialized text processing for markdown rendering and proper display formatting.

### Text Processing Pipeline

```mermaid
graph LR
    RAW_INPUT["Raw User Input<br/>String"]
    PARSE_TEXT["parse_text(text)<br/>Markdown conversion"]
    CHATBOT_APPEND["chatbot.append()<br/>Add to conversation"]
    POSTPROCESS["postprocess(self, y)<br/>HTML conversion"]
    MDTEX2HTML["mdtex2html.convert()<br/>Markdown to HTML"]
    DISPLAY["gr.Chatbot Display<br/>Rendered output"]
    
    RAW_INPUT --> PARSE_TEXT
    PARSE_TEXT --> CHATBOT_APPEND
    CHATBOT_APPEND --> POSTPROCESS
    POSTPROCESS --> MDTEX2HTML
    MDTEX2HTML --> DISPLAY
    
    style PARSE_TEXT fill:#e1f5fe
    style POSTPROCESS fill:#f3e5f5
```

The `parse_text()` function handles code block formatting, special character escaping, and line break processing to ensure proper markdown rendering in the web interface.

Sources: [web_demo_vision.py:12-21,26-56]()

---

# Page: REST API Service

# REST API Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api.py](api.py)

</details>



This document covers the FastAPI-based HTTP service that provides programmatic access to ChatGLM-6B models. The REST API allows applications to integrate with ChatGLM-6B by sending HTTP requests containing conversation prompts and receiving model-generated responses.

For information about interactive web interfaces, see [Web Interfaces](#2.2). For command-line usage, see [Command Line Interface](#2.1). For visual capabilities, see [Vision Capabilities](#2.3).

## Service Architecture

The REST API service is implemented as a FastAPI application that loads a ChatGLM-6B model instance and exposes it through HTTP endpoints. The service handles model initialization, request processing, and memory management.

### API Service Component Overview

```mermaid
graph TB
    subgraph "FastAPI Application"
        app["FastAPI()"]
        endpoint["@app.post('/')"]
        create_item["create_item()"]
    end
    
    subgraph "Model Components"
        tokenizer["AutoTokenizer"]
        model["AutoModel.from_pretrained()"]
        chat_method["model.chat()"]
    end
    
    subgraph "Request Processing"
        json_post_raw["await request.json()"]
        prompt_extract["json_post_list.get('prompt')"]
        history_extract["json_post_list.get('history')"]
        params_extract["max_length, top_p, temperature"]
    end
    
    subgraph "Memory Management"
        torch_gc_func["torch_gc()"]
        cuda_empty["torch.cuda.empty_cache()"]
        cuda_ipc["torch.cuda.ipc_collect()"]
    end
    
    endpoint --> create_item
    create_item --> json_post_raw
    json_post_raw --> prompt_extract
    json_post_raw --> history_extract
    json_post_raw --> params_extract
    
    create_item --> chat_method
    tokenizer --> chat_method
    model --> chat_method
    
    chat_method --> torch_gc_func
    torch_gc_func --> cuda_empty
    torch_gc_func --> cuda_ipc
```

**Sources:** [api.py:1-57]()

### Service Initialization Flow

```mermaid
flowchart TD
    start["if __name__ == '__main__'"]
    load_tokenizer["AutoTokenizer.from_pretrained('THUDM/chatglm-6b')"]
    load_model["AutoModel.from_pretrained('THUDM/chatglm-6b').half().cuda()"]
    eval_mode["model.eval()"]
    start_server["uvicorn.run(app, host='0.0.0.0', port=8000)"]
    
    start --> load_tokenizer
    load_tokenizer --> load_model
    load_model --> eval_mode
    eval_mode --> start_server
```

**Sources:** [api.py:52-57]()

## API Endpoint Specification

The service exposes a single POST endpoint that handles all conversation requests.

### Endpoint Details

| Property | Value |
|----------|-------|
| Method | POST |
| Path | `/` |
| Handler Function | `create_item()` |
| Content-Type | `application/json` |
| Default Port | 8000 |
| Default Host | `0.0.0.0` |

**Sources:** [api.py:21-22](), [api.py:56]()

### Request Format

The API accepts JSON requests with the following structure:

```json
{
  "prompt": "string",
  "history": [["user_message", "assistant_response"], ...],
  "max_length": 2048,
  "top_p": 0.7,
  "temperature": 0.95
}
```

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `prompt` | string | Yes | N/A | User input message |
| `history` | array | No | `[]` | Conversation history as pairs |
| `max_length` | integer | No | 2048 | Maximum response length |
| `top_p` | float | No | 0.7 | Nucleus sampling parameter |
| `temperature` | float | No | 0.95 | Sampling temperature |

**Sources:** [api.py:27-37]()

### Response Format

The API returns JSON responses with this structure:

```json
{
  "response": "string",
  "history": [["user_message", "assistant_response"], ...],
  "status": 200,
  "time": "YYYY-MM-DD HH:MM:SS"
}
```

| Field | Type | Description |
|-------|------|-------------|
| `response` | string | Model-generated response |
| `history` | array | Updated conversation history |
| `status` | integer | HTTP status code |
| `time` | string | Response timestamp |

**Sources:** [api.py:40-45]()

## Request Processing Pipeline

### Parameter Extraction and Validation

```mermaid
flowchart LR
    request["Request"]
    json_raw["json_post_raw = await request.json()"]
    json_dumps["json.dumps(json_post_raw)"]
    json_loads["json_post_list = json.loads(json_post)"]
    
    subgraph "Parameter Extraction"
        get_prompt["json_post_list.get('prompt')"]
        get_history["json_post_list.get('history')"]
        get_max_length["json_post_list.get('max_length')"]
        get_top_p["json_post_list.get('top_p')"]
        get_temp["json_post_list.get('temperature')"]
    end
    
    request --> json_raw
    json_raw --> json_dumps
    json_dumps --> json_loads
    json_loads --> get_prompt
    json_loads --> get_history
    json_loads --> get_max_length
    json_loads --> get_top_p
    json_loads --> get_temp
```

**Sources:** [api.py:24-31]()

### Model Inference Process

The service processes requests through the following sequence:

1. **Parameter Processing**: Extract parameters with fallback defaults
2. **Model Chat**: Call `model.chat()` with tokenizer and parameters  
3. **Response Assembly**: Create response JSON with timestamp
4. **Logging**: Log request and response details
5. **Memory Cleanup**: Execute `torch_gc()` for memory management

**Sources:** [api.py:32-49]()

## Device Configuration

The service includes configurable GPU device settings:

```python
DEVICE = "cuda"
DEVICE_ID = "0" 
CUDA_DEVICE = f"{DEVICE}:{DEVICE_ID}" if DEVICE_ID else DEVICE
```

| Variable | Default | Purpose |
|----------|---------|---------|
| `DEVICE` | `"cuda"` | Target device type |
| `DEVICE_ID` | `"0"` | Specific GPU device ID |
| `CUDA_DEVICE` | `"cuda:0"` | Combined device specification |

**Sources:** [api.py:6-8]()

## Memory Management

### Garbage Collection Function

The `torch_gc()` function handles GPU memory cleanup after each request:

```mermaid
flowchart TD
    torch_gc_start["torch_gc()"]
    check_cuda["torch.cuda.is_available()"]
    device_context["torch.cuda.device(CUDA_DEVICE)"]
    empty_cache["torch.cuda.empty_cache()"]
    ipc_collect["torch.cuda.ipc_collect()"]
    
    torch_gc_start --> check_cuda
    check_cuda -->|True| device_context
    device_context --> empty_cache
    empty_cache --> ipc_collect
    check_cuda -->|False| torch_gc_start
```

**Sources:** [api.py:11-15](), [api.py:48]()

## Usage Examples

### Basic Request

```bash
curl -X POST "http://127.0.0.1:8000" \
     -H 'Content-Type: application/json' \
     -d '{"prompt": "你好", "history": []}'
```

### Request with Parameters

```bash
curl -X POST "http://127.0.0.1:8000" \
     -H 'Content-Type: application/json' \
     -d '{
       "prompt": "继续上面的话题",
       "history": [["你好", "你好👋！我是人工智能助手 ChatGLM-6B，很高兴见到你，欢迎问我任何问题。"]],
       "max_length": 1024,
       "top_p": 0.8,
       "temperature": 0.9
     }'
```

**Sources:** [README.md:227-239]()

## Service Deployment

### Starting the Service

The service is started using uvicorn with these configurations:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `host` | `'0.0.0.0'` | Listen on all interfaces |
| `port` | `8000` | Default HTTP port |
| `workers` | `1` | Single worker process |

```bash
python api.py
```

**Sources:** [api.py:56](), [README.md:221-224]()

### Dependencies

The service requires these additional packages beyond the base ChatGLM-6B requirements:

- `fastapi`: Web framework
- `uvicorn`: ASGI server

Install with: `pip install fastapi uvicorn`

**Sources:** [README.md:221]()

## Integration Considerations

### Multi-turn Conversations

The service maintains conversation state through the `history` parameter, which should be passed back in subsequent requests to maintain context.

### Error Handling

The service currently returns status 200 for successful responses. Error handling for invalid requests or model failures should be implemented in production deployments.

### Concurrency

The service runs with a single worker (`workers=1`), which means requests are processed sequentially. For high-throughput scenarios, consider scaling strategies covered in [Multi-GPU and Distributed Deployment](#3.2).

**Sources:** [api.py:56]()

---

# Page: Model Deployment

# Model Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [utils.py](utils.py)
- [web_demo2.py](web_demo2.py)

</details>



This document provides a comprehensive guide to deploying ChatGLM-6B across different hardware configurations and optimization strategies. It covers model loading approaches, hardware requirements, memory optimization techniques, and deployment targets ranging from single GPU systems to multi-GPU distributed setups and CPU-only environments.

For specific implementation details of single GPU deployment, see [Single GPU Deployment](#3.1). For multi-GPU and distributed deployment configurations, see [Multi-GPU and Distributed Deployment](#3.2). For CPU and alternative hardware deployment, see [CPU and Alternative Hardware](#3.3).

## Hardware Requirements and Memory Optimization

ChatGLM-6B supports multiple quantization levels that directly impact memory requirements and deployment feasibility across different hardware configurations.

| Quantization Level | Minimum GPU Memory (Inference) | Minimum GPU Memory (Fine-tuning) |
|-------------------|--------------------------------|----------------------------------|
| FP16 (No Quantization) | 13 GB | 14 GB |
| INT8 | 8 GB | 9 GB |
| INT4 | 6 GB | 7 GB |

### Memory Optimization Architecture

```mermaid
graph TB
    subgraph "Model_Sources"
        HF_BASE["THUDM/chatglm-6b"]
        HF_INT8["THUDM/chatglm-6b-int8"] 
        HF_INT4["THUDM/chatglm-6b-int4"]
        LOCAL["Local Model Path"]
    end
    
    subgraph "Loading_Methods"
        STANDARD["AutoModel.from_pretrained()"]
        QUANTIZE["model.quantize(8/4)"]
        DIRECT_QUANT["Pre-quantized Loading"]
    end
    
    subgraph "Precision_Targets"
        FP16["half() - 13GB GPU"]
        INT8["quantize(8) - 8GB GPU"]
        INT4["quantize(4) - 6GB GPU"]
        FLOAT["float() - 32GB CPU"]
    end
    
    subgraph "Device_Targets"
        CUDA["cuda() - NVIDIA GPU"]
        MPS["to('mps') - Apple Silicon"]
        CPU_TARGET["CPU Inference"]
        MULTI_GPU["Multi-GPU via accelerate"]
    end
    
    HF_BASE --> STANDARD
    HF_INT8 --> DIRECT_QUANT
    HF_INT4 --> DIRECT_QUANT
    LOCAL --> STANDARD
    
    STANDARD --> QUANTIZE
    STANDARD --> FP16
    DIRECT_QUANT --> INT8
    DIRECT_QUANT --> INT4
    QUANTIZE --> INT8
    QUANTIZE --> INT4
    
    FP16 --> CUDA
    FP16 --> MPS
    INT8 --> CUDA
    INT4 --> CUDA
    FLOAT --> CPU_TARGET
    FLOAT --> MPS
    
    CUDA --> MULTI_GPU
```

Sources: [README.md:124-131](), [README.md:243-259](), [README.md:262-272]()

## Model Loading Pipeline

The deployment process follows a consistent pattern from model source to target device, with different optimization strategies available at each stage.

### Core Loading Architecture

```mermaid
graph LR
    subgraph "Model_Initialization"
        TOKENIZER["AutoTokenizer.from_pretrained()"]
        MODEL_LOAD["AutoModel.from_pretrained()"]
    end
    
    subgraph "Precision_Configuration"
        HALF_PRECISION["model.half()"]
        QUANTIZATION["model.quantize(bits)"]
        FLOAT_PRECISION["model.float()"]
    end
    
    subgraph "Device_Assignment"
        CUDA_SINGLE["model.cuda()"]
        MPS_DEVICE["model.to('mps')"]
        CPU_DEVICE["CPU inference"]
        MULTI_GPU_LOAD["load_model_on_gpus()"]
    end
    
    subgraph "Model_Evaluation"
        EVAL_MODE["model.eval()"]
        CHAT_READY["model.chat() / model.stream_chat()"]
    end
    
    TOKENIZER --> MODEL_LOAD
    MODEL_LOAD --> HALF_PRECISION
    MODEL_LOAD --> QUANTIZATION
    MODEL_LOAD --> FLOAT_PRECISION
    
    HALF_PRECISION --> CUDA_SINGLE
    HALF_PRECISION --> MPS_DEVICE
    QUANTIZATION --> CUDA_SINGLE
    FLOAT_PRECISION --> CPU_DEVICE
    FLOAT_PRECISION --> MPS_DEVICE
    
    MODEL_LOAD --> MULTI_GPU_LOAD
    
    CUDA_SINGLE --> EVAL_MODE
    MPS_DEVICE --> EVAL_MODE
    CPU_DEVICE --> EVAL_MODE
    MULTI_GPU_LOAD --> EVAL_MODE
    
    EVAL_MODE --> CHAT_READY
```

Sources: [README.md:141-148](), [web_demo2.py:13-17](), [utils.py:38-52]()

## Deployment Strategies by Hardware Configuration

### Single GPU Deployment

Standard single GPU deployment uses the `AutoModel.from_pretrained()` method with precision and device configuration:

```python
# FP16 precision - requires 13GB GPU memory
model = AutoModel.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True).half().cuda()

# INT4 quantization - requires 6GB GPU memory  
model = AutoModel.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True).quantize(4).half().cuda()

# Pre-quantized model loading
model = AutoModel.from_pretrained("THUDM/chatglm-6b-int4", trust_remote_code=True).half().cuda()
```

Sources: [README.md:144](), [README.md:247](), [README.md:257]()

### Multi-GPU Distribution

The `utils.py` module provides specialized functions for multi-GPU deployment using the `accelerate` library:

```mermaid
graph TB
    subgraph "Multi_GPU_Utils"
        AUTO_CONFIG["auto_configure_device_map(num_gpus)"]
        LOAD_MULTI["load_model_on_gpus(checkpoint_path, num_gpus)"]
    end
    
    subgraph "Device_Mapping"
        WORD_EMBED["transformer.word_embeddings -> GPU 0"]
        FINAL_NORM["transformer.final_layernorm -> GPU 0"] 
        LM_HEAD["lm_head -> GPU 0"]
        LAYERS["transformer.layers.{i} -> GPU distribution"]
    end
    
    subgraph "Accelerate_Integration"
        DISPATCH["dispatch_model(model, device_map)"]
        DEVICE_MAP["Custom device_map Dict"]
    end
    
    AUTO_CONFIG --> WORD_EMBED
    AUTO_CONFIG --> FINAL_NORM
    AUTO_CONFIG --> LM_HEAD
    AUTO_CONFIG --> LAYERS
    
    LOAD_MULTI --> AUTO_CONFIG
    LOAD_MULTI --> DISPATCH
    
    DEVICE_MAP --> DISPATCH
    
    WORD_EMBED --> DISPATCH
    FINAL_NORM --> DISPATCH
    LM_HEAD --> DISPATCH
    LAYERS --> DISPATCH
```

The `auto_configure_device_map()` function distributes 30 total layers (28 transformer layers + 2 additional layers) across multiple GPUs, ensuring critical components remain on GPU 0 to avoid device mismatch issues.

Sources: [utils.py:8-35](), [utils.py:38-52](), [README.md:291-296]()

### CPU and Alternative Hardware

CPU deployment requires different precision handling and memory considerations:

```python
# CPU deployment - requires 32GB system memory
model = AutoModel.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True).float()

# Apple Silicon with MPS backend
model = AutoModel.from_pretrained("your local path", trust_remote_code=True).half().to('mps')

# CPU with pre-quantized model - reduced memory requirements
model = AutoModel.from_pretrained("THUDM/chatglm-6b-int4", trust_remote_code=True).float()
```

Sources: [README.md:264](), [README.md:280](), [README.md:286]()

## Integration with User Interfaces

Deployment configurations integrate seamlessly with various user interface implementations:

### Interface Integration Patterns

```mermaid
graph LR
    subgraph "Deployment_Config"
        MODEL_LOAD["Model Loading Strategy"]
        DEVICE_CONFIG["Device Configuration"]
        MEMORY_OPT["Memory Optimization"]
    end
    
    subgraph "Interface_Implementations"
        CLI_DEMO["cli_demo.py"]
        WEB_GRADIO["web_demo.py"]
        WEB_STREAMLIT["web_demo2.py"]
        API_SERVICE["api.py"]
        VISION_CLI["cli_demo_vision.py"]
        VISION_WEB["web_demo_vision.py"]
    end
    
    subgraph "Common_Methods"
        MODEL_CHAT["model.chat()"]
        STREAM_CHAT["model.stream_chat()"]
        TOKENIZER_USAGE["tokenizer processing"]
    end
    
    MODEL_LOAD --> CLI_DEMO
    MODEL_LOAD --> WEB_GRADIO
    MODEL_LOAD --> WEB_STREAMLIT
    MODEL_LOAD --> API_SERVICE
    MODEL_LOAD --> VISION_CLI
    MODEL_LOAD --> VISION_WEB
    
    DEVICE_CONFIG --> MODEL_LOAD
    MEMORY_OPT --> MODEL_LOAD
    
    CLI_DEMO --> MODEL_CHAT
    WEB_GRADIO --> STREAM_CHAT
    WEB_STREAMLIT --> STREAM_CHAT
    API_SERVICE --> MODEL_CHAT
    VISION_CLI --> MODEL_CHAT
    VISION_WEB --> STREAM_CHAT
    
    MODEL_CHAT --> TOKENIZER_USAGE
    STREAM_CHAT --> TOKENIZER_USAGE
```

Sources: [web_demo2.py:13-17](), [web_demo2.py:40-43](), [README.md:212-216]()

## Performance and Optimization Considerations

### Quantization Trade-offs

Model quantization significantly reduces memory requirements but introduces performance trade-offs:

- **FP16**: Baseline performance, 13GB GPU memory requirement
- **INT8**: Minimal performance loss, 8GB GPU memory requirement  
- **INT4**: Noticeable but acceptable performance degradation, 6GB GPU memory requirement

The quantization process initially requires loading the full FP16 model in memory (13GB) before compression, unless using pre-quantized model variants.

### Context Length Scaling

ChatGLM-6B uses relative position encoding supporting theoretically unlimited context length, but performance degrades beyond the 2048 token training length. Memory consumption scales with conversation history length across all deployment configurations.

Sources: [README.md:250-252](), [README.md:254-255]()

---

# Page: Single GPU Deployment

# Single GPU Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [UPDATE.md](UPDATE.md)
- [resources/english-q4-new.png](resources/english-q4-new.png)
- [resources/english-q4-old.png](resources/english-q4-old.png)

</details>



This document covers deploying ChatGLM-6B models on a single GPU system with various precision levels and memory optimizations. For multi-GPU distributed deployment, see [Multi-GPU and Distributed Deployment](#3.2). For CPU-only deployment, see [CPU and Alternative Hardware](#3.3).

## Memory Requirements and Hardware Prerequisites

Single GPU deployment supports different precision levels based on available GPU memory. The following table shows minimum GPU memory requirements for inference and fine-tuning:

| **Quantization Level** | **Minimum GPU Memory (Inference)** | **Minimum GPU Memory (Fine-tuning)** |
|------------------------|-------------------------------------|---------------------------------------|
| FP16 (No quantization) | 13 GB                              | 14 GB                                 |
| INT8                   | 8 GB                               | 9 GB                                  |
| INT4                   | 6 GB                               | 7 GB                                  |

**Hardware Prerequisites:**
- CUDA-compatible GPU with sufficient memory
- CUDA toolkit and appropriate PyTorch installation
- For quantized inference: Additional memory for initial FP16 model loading during quantization process

Sources: [README.md:124-130]()

## Standard FP16 Deployment

### Basic Model Loading

The standard deployment pattern loads the model in FP16 precision and moves it to GPU:

```python
from transformers import AutoTokenizer, AutoModel

tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True)
model = AutoModel.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True).half().cuda()
model = model.eval()
```

This approach provides the highest model quality but requires approximately 13GB of GPU memory.

### Local Model Loading

For environments with limited internet connectivity, models can be loaded from local directories:

```python
# After downloading model files locally
model = AutoModel.from_pretrained("/path/to/local/chatglm-6b", trust_remote_code=True).half().cuda()
```

**Download Methods:**
- Full download: `git clone https://huggingface.co/THUDM/chatglm-6b`
- Implementation only: `GIT_LFS_SKIP_SMUDGE=1 git clone https://huggingface.co/THUDM/chatglm-6b`

Sources: [README.md:141-145](), [README.md:164-178]()

## Single GPU Deployment Workflow

```mermaid
flowchart TD
    START["Model Deployment Request"]
    MEM_CHECK["Check Available GPU Memory"]
    PRECISION_CHOICE{"Select Precision Level"}
    
    FP16_PATH["FP16 Standard Loading"]
    INT8_PATH["INT8 Quantized Loading"]
    INT4_PATH["INT4 Quantized Loading"]
    
    LOAD_TOKENIZER["AutoTokenizer.from_pretrained()"]
    LOAD_FP16["AutoModel.from_pretrained().half().cuda()"]
    LOAD_QUANT["AutoModel.from_pretrained().quantize(bits).half().cuda()"]
    LOAD_PREQUANT["AutoModel.from_pretrained(int4_model).half().cuda()"]
    
    EVAL_MODE["model.eval()"]
    READY["Model Ready for Inference"]
    
    START --> MEM_CHECK
    MEM_CHECK --> PRECISION_CHOICE
    
    PRECISION_CHOICE -->|"≥13GB"| FP16_PATH
    PRECISION_CHOICE -->|"8-12GB"| INT8_PATH
    PRECISION_CHOICE -->|"6-7GB"| INT4_PATH
    
    FP16_PATH --> LOAD_TOKENIZER
    INT8_PATH --> LOAD_TOKENIZER
    INT4_PATH --> LOAD_TOKENIZER
    
    LOAD_TOKENIZER --> LOAD_FP16
    LOAD_TOKENIZER --> LOAD_QUANT
    LOAD_TOKENIZER --> LOAD_PREQUANT
    
    FP16_PATH --> LOAD_FP16
    INT8_PATH --> LOAD_QUANT
    INT4_PATH --> LOAD_PREQUANT
    
    LOAD_FP16 --> EVAL_MODE
    LOAD_QUANT --> EVAL_MODE
    LOAD_PREQUANT --> EVAL_MODE
    
    EVAL_MODE --> READY
```

Sources: [README.md:141-145](), [README.md:245-258]()

## Quantized Deployment Options

### Runtime Quantization

Runtime quantization applies quantization during model loading, requiring initial FP16 memory allocation:

```python
# INT8 quantization (requires ~13GB initial memory, then ~8GB)
model = AutoModel.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True).quantize(8).half().cuda()

# INT4 quantization (requires ~13GB initial memory, then ~6GB)
model = AutoModel.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True).quantize(4).half().cuda()
```

### Pre-quantized Models

Pre-quantized models avoid the initial memory spike by loading already-quantized weights:

```python
# INT4 pre-quantized model (requires only ~6GB memory)
model = AutoModel.from_pretrained("THUDM/chatglm-6b-int4", trust_remote_code=True).half().cuda()

# INT8 pre-quantized model (requires only ~8GB memory)
model = AutoModel.from_pretrained("THUDM/chatglm-6b-int8", trust_remote_code=True).half().cuda()
```

**Available Pre-quantized Models:**
- `THUDM/chatglm-6b-int4`: 4-bit quantized, ~5.2GB memory requirement
- `THUDM/chatglm-6b-int8`: 8-bit quantized, ~8GB memory requirement

Sources: [README.md:245-259]()

## Model Precision and Memory Optimization Strategy

```mermaid
graph TD
    INPUT["GPU Memory Available"]
    
    subgraph "Precision Selection"
        FP16_OPTION["FP16 Standard<br/>model.half().cuda()"]
        INT8_RUNTIME["INT8 Runtime Quantization<br/>model.quantize(8).half().cuda()"]
        INT8_PREQ["INT8 Pre-quantized<br/>from_pretrained('chatglm-6b-int8')"]
        INT4_RUNTIME["INT4 Runtime Quantization<br/>model.quantize(4).half().cuda()"]
        INT4_PREQ["INT4 Pre-quantized<br/>from_pretrained('chatglm-6b-int4')"]
    end
    
    subgraph "Memory Usage"
        MEM_13GB["13GB GPU Memory"]
        MEM_8GB["8GB GPU Memory"]
        MEM_6GB["6GB GPU Memory"]
    end
    
    subgraph "Quality vs Memory Tradeoff"
        QUALITY_HIGH["Highest Quality<br/>Full Precision"]
        QUALITY_MED["Good Quality<br/>Minimal Loss"]
        QUALITY_LOW["Acceptable Quality<br/>Some Performance Loss"]
    end
    
    INPUT -->|"≥13GB Available"| FP16_OPTION
    INPUT -->|"8-12GB Available"| INT8_RUNTIME
    INPUT -->|"8-12GB Available"| INT8_PREQ
    INPUT -->|"6-7GB Available"| INT4_RUNTIME
    INPUT -->|"6-7GB Available"| INT4_PREQ
    
    FP16_OPTION --> MEM_13GB
    INT8_RUNTIME --> MEM_8GB
    INT8_PREQ --> MEM_8GB
    INT4_RUNTIME --> MEM_6GB
    INT4_PREQ --> MEM_6GB
    
    FP16_OPTION --> QUALITY_HIGH
    INT8_RUNTIME --> QUALITY_MED
    INT8_PREQ --> QUALITY_MED
    INT4_RUNTIME --> QUALITY_LOW
    INT4_PREQ --> QUALITY_LOW
```

Sources: [README.md:124-130](), [README.md:245-259]()

## Inference Usage Patterns

### Basic Chat Interface

Once the model is loaded, the standard chat interface pattern is:

```python
response, history = model.chat(tokenizer, "你好", history=[])
response, history = model.chat(tokenizer, "晚上睡不着应该怎么办", history=history)
```

### Streaming Chat Interface

For real-time response generation, use the streaming interface:

```python
for response, history in model.stream_chat(tokenizer, query, history=history):
    print(response)
```

The streaming interface is used in demo implementations like `cli_demo.py` and `web_demo.py`.

Sources: [README.md:146-161]()

## Version and Compatibility Management

### Model Version Pinning

To ensure compatibility across deployments, specify model versions explicitly:

```python
model = AutoModel.from_pretrained(
    "THUDM/chatglm-6b", 
    trust_remote_code=True,
    revision="v1.1.0"
).half().cuda()
```

### Local Checkout for Fixed Versions

For local models, pin to specific versions:

```bash
git checkout v1.1.0
```

Sources: [README.md:162-163](), [README.md:180-183]()

## Performance Considerations

### Memory Usage During Conversation

Memory consumption increases with conversation length due to context accumulation. The model uses relative position encoding, theoretically supporting unlimited context length, but performance degrades beyond the 2048 training length.

### Quantization Performance Impact

- **INT8 quantization**: Minimal quality loss, significant memory savings
- **INT4 quantization**: Noticeable but acceptable quality loss, maximum memory efficiency
- **Runtime vs Pre-quantized**: Pre-quantized models avoid initial memory spikes but require downloading separate model files

Sources: [README.md:250-252]()

## Common Deployment Issues

### CUDA Memory Errors

**Issue**: `RuntimeError: CUDA out of memory`
**Solutions**:
1. Use a more aggressive quantization level
2. Clear GPU cache: `torch.cuda.empty_cache()`
3. Switch to pre-quantized models to avoid loading spikes

### Module Import Errors

**Issue**: `Could not find module 'nvcuda.dll'`
**Solution**: Load model from local files instead of automatic download

### Version Compatibility

**Issue**: Model behavior changes between updates
**Solution**: Pin to specific model versions using `revision` parameter or local checkpoints

Sources: [README.md:273]()

---

# Page: Multi-GPU and Distributed Deployment

# Multi-GPU and Distributed Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [utils.py](utils.py)
- [web_demo2.py](web_demo2.py)

</details>



This document covers deploying ChatGLM-6B across multiple GPUs using the accelerate library and custom utilities. This approach enables running the model when individual GPUs lack sufficient memory to hold the complete model.

For single GPU deployment, see [Single GPU Deployment](#3.1). For CPU-only deployment, see [CPU and Alternative Hardware](#3.3).

## Overview

The ChatGLM-6B multi-GPU deployment system splits the 6B parameter model across multiple GPU devices when individual GPUs have insufficient memory. The implementation uses Hugging Face's accelerate library combined with custom device mapping logic to distribute model layers across available hardware.

### Model Distribution Architecture

```mermaid
graph TD
    subgraph "Model Structure"
        WE["transformer.word_embeddings<br/>(Layer 0)"]
        L0["transformer.layers.0"]
        L1["transformer.layers.1"]
        LDOTS["..."]
        L27["transformer.layers.27"]
        FLN["transformer.final_layernorm"]
        LMH["lm_head"]
    end
    
    subgraph "GPU Distribution"
        GPU0["GPU 0<br/>word_embeddings<br/>final_layernorm<br/>lm_head<br/>layers 0-13"]
        GPU1["GPU 1<br/>layers 14-27"]
    end
    
    subgraph "Loading Process"
        LOAD["load_model_on_gpus()"]
        CONFIG["auto_configure_device_map()"]
        DISPATCH["accelerate.dispatch_model()"]
    end
    
    WE --> GPU0
    L0 --> GPU0
    L1 --> GPU0
    L27 --> GPU1
    FLN --> GPU0
    LMH --> GPU0
    
    LOAD --> CONFIG
    CONFIG --> DISPATCH
    DISPATCH --> GPU0
    DISPATCH --> GPU1
```

Sources: [utils.py:8-52](), [README.md:290-296]()

## Implementation Details

### Device Map Configuration

The `auto_configure_device_map` function implements the core distribution strategy:

```mermaid
graph LR
    subgraph "Layer Distribution Logic"
        TOTAL["30 Total Layers<br/>28 transformer.layers<br/>1 word_embeddings<br/>1 final_layernorm + lm_head"]
        CALC["per_gpu_layers = 30 / num_gpus"]
        MAP["device_map Dict[str, int]"]
    end
    
    subgraph "Special Placement Rules"
        RULE1["word_embeddings → GPU 0"]
        RULE2["final_layernorm → GPU 0"] 
        RULE3["lm_head → GPU 0"]
        RULE4["Prevents Linux device mismatch"]
    end
    
    TOTAL --> CALC
    CALC --> MAP
    RULE1 --> MAP
    RULE2 --> MAP  
    RULE3 --> MAP
    RULE4 --> MAP
```

Sources: [utils.py:8-35]()

The function places critical components on GPU 0 to avoid device mismatch issues between Linux and Windows platforms, as documented in the comments at [utils.py:16-21]().

### Model Loading Process

```mermaid
graph TD
    subgraph "Entry Point"
        USER["User calls load_model_on_gpus()"]
        PARAMS["checkpoint_path, num_gpus, device_map, **kwargs"]
    end
    
    subgraph "Loading Decision"
        CHECK["num_gpus < 2 and device_map is None?"]
        SINGLE["Single GPU: AutoModel.from_pretrained().half().cuda()"]
        MULTI["Multi GPU Path"]
    end
    
    subgraph "Multi-GPU Loading"
        BASE["AutoModel.from_pretrained().half()"]
        DEVMAP["device_map = auto_configure_device_map(num_gpus)"]
        DISPATCH["dispatch_model(model, device_map)"]
    end
    
    USER --> PARAMS
    PARAMS --> CHECK
    CHECK -->|Yes| SINGLE
    CHECK -->|No| MULTI
    MULTI --> BASE
    BASE --> DEVMAP
    DEVMAP --> DISPATCH
```

Sources: [utils.py:38-52]()

## Usage and Configuration

### Basic Multi-GPU Deployment

The standard deployment pattern uses the utility function:

```python
from utils import load_model_on_gpus
model = load_model_on_gpus("THUDM/chatglm-6b", num_gpus=2)
```

Sources: [README.md:293-295]()

### Custom Device Mapping

For advanced configurations, users can provide custom device mappings:

| Layer Type | Default GPU | Purpose |
|------------|-------------|---------|
| `transformer.word_embeddings` | 0 | Input token embedding |
| `transformer.final_layernorm` | 0 | Final normalization |
| `lm_head` | 0 | Output projection |
| `transformer.layers.0-13` | 0 | First half of transformer layers |
| `transformer.layers.14-27` | 1 | Second half of transformer layers |

Sources: [utils.py:22-33]()

### Memory Requirements

Multi-GPU deployment becomes necessary when individual GPUs cannot accommodate the full model:

| Configuration | Total GPU Memory | Individual GPU Memory | Use Case |
|---------------|------------------|----------------------|----------|
| Single GPU | 13GB+ | 13GB+ | Standard deployment |
| 2 GPU Split | 13GB total | 6.5GB+ each | Limited VRAM per card |
| Custom Split | Variable | Based on device_map | Heterogeneous hardware |

Sources: [README.md:290-296]()

## Platform Considerations

### Linux vs Windows Device Handling

The implementation addresses platform-specific device assignment behavior:

```mermaid
graph LR
    subgraph "Platform Differences"
        LINUX["Linux<br/>model.device = lm_head.device"]
        WINDOWS["Windows<br/>model.device = word_embeddings.device"]
    end
    
    subgraph "Solution"
        UNIFIED["Place all critical components on GPU 0<br/>word_embeddings, final_layernorm, lm_head"]
        PREVENT["Prevents RuntimeError on input_ids placement"]
    end
    
    LINUX --> UNIFIED
    WINDOWS --> UNIFIED
    UNIFIED --> PREVENT
```

Sources: [utils.py:16-23]()

## Integration with Accelerate Library

The system leverages Hugging Face's accelerate library for model distribution:

```mermaid
graph TD
    subgraph "Accelerate Integration"
        IMPORT["from accelerate import dispatch_model"]
        MODEL["Half-precision model loaded in CPU memory"]
        DEVMAP["Device mapping configuration"]
        DISPATCH["dispatch_model(model, device_map)"]
    end
    
    subgraph "Result"
        DISTRIBUTED["Model distributed across GPUs"]
        INFERENCE["Ready for inference"]
    end
    
    IMPORT --> MODEL
    MODEL --> DEVMAP
    DEVMAP --> DISPATCH
    DISPATCH --> DISTRIBUTED
    DISTRIBUTED --> INFERENCE
```

Sources: [utils.py:43-50]()

## Performance and Limitations

### Memory Distribution Strategy

The automatic distribution assumes uniform layer sizes and distributes layers evenly across available GPUs. The calculation `per_gpu_layers = 30 / num_gpus` ensures balanced memory usage across devices.

### Communication Overhead

Multi-GPU inference introduces inter-GPU communication overhead during forward passes, as activations must be transferred between devices according to the layer distribution.

Sources: [utils.py:14-33]()

---

# Page: CPU and Alternative Hardware

# CPU and Alternative Hardware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [UPDATE.md](UPDATE.md)
- [resources/english-q4-new.png](resources/english-q4-new.png)
- [resources/english-q4-old.png](resources/english-q4-old.png)

</details>



This page covers deploying ChatGLM-6B on CPU-only systems, Apple Silicon with Metal Performance Shaders (MPS) backend, and other alternative hardware configurations. It includes memory requirements, optimization strategies, and platform-specific deployment considerations.

For GPU-based deployment, see [Single GPU Deployment](#3.1) and [Multi-GPU and Distributed Deployment](#3.2).

## CPU Deployment Overview

ChatGLM-6B supports CPU-only inference when GPU hardware is unavailable, though with significantly slower inference speeds compared to GPU deployment. The model requires substantial system memory but can run on standard CPU hardware.

### Basic CPU Deployment

The simplest CPU deployment uses the standard model loading pattern with `.float()` precision:

```python
model = AutoModel.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True).float()
```

This configuration requires approximately 32GB of system memory for the full FP32 model.

### CPU Deployment Decision Tree

```mermaid
graph TD
    START["Hardware Assessment"]
    GPU_CHECK{"GPU Available?"}
    MEMORY_CHECK{"System Memory >= 32GB?"}
    QUANTIZED_CHECK{"Use Quantized Model?"}
    
    CPU_FULL["CPU Deployment<br/>FP32 Model<br/>~32GB RAM"]
    CPU_QUANT["CPU Deployment<br/>Quantized Model<br/>~6-8GB RAM"]
    MPS_CHECK{"Apple Silicon Mac?"}
    MPS_DEPLOY["MPS Backend<br/>Apple Silicon GPU"]
    
    ERROR_MEM["Insufficient Memory<br/>Consider quantization"]
    GPU_DEPLOY["GPU Deployment<br/>See sections 3.1-3.2"]
    
    START --> GPU_CHECK
    GPU_CHECK -->|No| MEMORY_CHECK
    GPU_CHECK -->|Yes| GPU_DEPLOY
    
    MEMORY_CHECK -->|Yes| CPU_FULL
    MEMORY_CHECK -->|No| QUANTIZED_CHECK
    
    QUANTIZED_CHECK -->|Yes| CPU_QUANT
    QUANTIZED_CHECK -->|No| ERROR_MEM
    
    CPU_FULL --> MPS_CHECK
    CPU_QUANT --> MPS_CHECK
    
    MPS_CHECK -->|Yes| MPS_DEPLOY
    MPS_CHECK -->|No| CPU_FULL
```

Sources: [README.md:261-288]()

## Memory Requirements and Optimization

### Memory Usage by Configuration

| Configuration | Model Precision | Memory Required | Use Case |
|---------------|----------------|-----------------|----------|
| Standard CPU | FP32 | ~32GB RAM | High-memory systems |
| Quantized INT8 | INT8 | ~8GB RAM | Medium-memory systems |
| Quantized INT4 | INT4 | ~6GB RAM | Low-memory systems |
| Mac CPU Quantized | INT4/INT8 | ~6-8GB RAM | MacOS with limited memory |

### Quantized Model Loading for CPU

For systems with limited memory, quantized models provide significant memory savings:

```python
# INT4 quantized model (requires ~6GB memory)
model = AutoModel.from_pretrained("THUDM/chatglm-6b-int4", trust_remote_code=True).float()

# INT8 quantized model (requires ~8GB memory)  
model = AutoModel.from_pretrained("THUDM/chatglm-6b-int8", trust_remote_code=True).float()
```

### Memory Optimization Architecture

```mermaid
graph LR
    subgraph "Memory Optimization Strategies"
        FULL_MODEL["Full FP32 Model<br/>AutoModel.from_pretrained<br/>32GB RAM"]
        INT8_MODEL["INT8 Quantized<br/>chatglm-6b-int8<br/>8GB RAM"]
        INT4_MODEL["INT4 Quantized<br/>chatglm-6b-int4<br/>6GB RAM"]
    end
    
    subgraph "Loading Methods"
        STANDARD_LOAD[".float()<br/>CPU inference"]
        QUANT_DIRECT["Direct quantized<br/>model loading"]
    end
    
    subgraph "Platform Considerations"
        LINUX_CPU["Linux CPU<br/>GCC + OpenMP"]
        WINDOWS_CPU["Windows CPU<br/>TDM-GCC + OpenMP"]
        MAC_CPU["Mac CPU<br/>Custom OpenMP install"]
    end
    
    FULL_MODEL --> STANDARD_LOAD
    INT8_MODEL --> QUANT_DIRECT
    INT4_MODEL --> QUANT_DIRECT
    
    STANDARD_LOAD --> LINUX_CPU
    STANDARD_LOAD --> WINDOWS_CPU
    STANDARD_LOAD --> MAC_CPU
    
    QUANT_DIRECT --> LINUX_CPU
    QUANT_DIRECT --> WINDOWS_CPU
    QUANT_DIRECT --> MAC_CPU
```

Sources: [README.md:254-271]()

## Apple Silicon and MPS Backend

### MPS Backend Deployment

Apple Silicon Macs (M1, M2, M3) can utilize the Metal Performance Shaders (MPS) backend for GPU acceleration. This provides better performance than CPU-only inference while maintaining compatibility with Mac hardware.

```python
# MPS backend deployment
model = AutoModel.from_pretrained("your local path", trust_remote_code=True).half().to('mps')
```

### MPS Requirements and Limitations

- **PyTorch Version**: Requires PyTorch-Nightly (version 2.1.0.dev2023xxxx)
- **Model Loading**: Only supports local model loading on macOS
- **Memory**: Half-precision model requires ~13GB system memory
- **Quantization**: GPU quantization kernels use CUDA and cannot run on MPS; CPU inference required for quantized models

### Apple Silicon Deployment Flow

```mermaid
graph TD
    MAC_START["Apple Silicon Mac"]
    PYTORCH_CHECK{"PyTorch-Nightly<br/>Installed?"}
    MEMORY_CHECK{"Memory >= 13GB?"}
    LOCAL_MODEL{"Local Model<br/>Available?"}
    
    MPS_DEPLOY["MPS Backend Deployment<br/>.half().to('mps')<br/>~13GB memory"]
    CPU_QUANTIZED["CPU Quantized Deployment<br/>chatglm-6b-int4<br/>~6GB memory"]
    INSTALL_PYTORCH["Install PyTorch-Nightly<br/>from Apple docs"]
    DOWNLOAD_MODEL["Download model locally<br/>from Hugging Face"]
    
    VIRTUAL_MEMORY["Virtual Memory Usage<br/>Slower inference"]
    OPENMP_INSTALL["Install OpenMP<br/>for CPU parallelism"]
    
    MAC_START --> PYTORCH_CHECK
    PYTORCH_CHECK -->|No| INSTALL_PYTORCH
    PYTORCH_CHECK -->|Yes| MEMORY_CHECK
    
    MEMORY_CHECK -->|Yes| LOCAL_MODEL
    MEMORY_CHECK -->|No| CPU_QUANTIZED
    
    LOCAL_MODEL -->|Yes| MPS_DEPLOY
    LOCAL_MODEL -->|No| DOWNLOAD_MODEL
    
    MPS_DEPLOY --> VIRTUAL_MEMORY
    CPU_QUANTIZED --> OPENMP_INSTALL
    
    INSTALL_PYTORCH --> MEMORY_CHECK
    DOWNLOAD_MODEL --> MPS_DEPLOY
```

Sources: [README.md:275-288]()

## Platform-Specific Considerations

### Linux Deployment

Linux systems typically have GCC and OpenMP pre-installed, making CPU deployment straightforward:

- **Compiler**: GCC 11.3.0 or compatible
- **OpenMP**: Usually included with GCC
- **Memory**: Standard memory allocation without platform-specific limitations

### Windows Deployment

Windows requires additional setup for optimal CPU performance:

- **Compiler**: TDM-GCC 10.3.0 with OpenMP support
- **Installation**: Download TDM-GCC and ensure OpenMP is selected during installation
- **Memory**: Standard Windows memory management applies

### macOS Deployment

macOS has specific requirements for CPU optimization:

- **OpenMP**: Requires separate installation (not included by default)
- **Installation**: Follow FAQ Q1 for OpenMP setup instructions
- **Memory Management**: Virtual memory usage when system memory is insufficient
- **Model Loading**: Only local model loading supported

### Platform Compatibility Matrix

```mermaid
graph TB
    subgraph "Platform Support Matrix"
        LINUX["Linux<br/>✓ GCC + OpenMP included<br/>✓ Standard memory<br/>✓ Remote model loading"]
        WINDOWS["Windows<br/>⚠ TDM-GCC required<br/>✓ Standard memory<br/>✓ Remote model loading"]
        MACOS["macOS<br/>⚠ OpenMP install required<br/>⚠ Virtual memory issues<br/>✗ Local loading only"]
    end
    
    subgraph "Common Error Patterns"
        NVCUDA_ERROR["'nvcuda.dll' not found<br/>→ Use local loading"]
        DARWIN_ERROR["Unknown platform: darwin<br/>→ Use local loading"]
        MEMORY_ERROR["Insufficient memory<br/>→ Use quantized models"]
    end
    
    subgraph "Resolution Strategies"
        LOCAL_LOADING["Local Model Loading<br/>from_pretrained(local_path)"]
        QUANTIZATION["Model Quantization<br/>INT4/INT8 variants"]
        OPENMP_SETUP["OpenMP Installation<br/>Platform-specific"]
    end
    
    WINDOWS --> NVCUDA_ERROR
    MACOS --> DARWIN_ERROR
    LINUX --> MEMORY_ERROR
    WINDOWS --> MEMORY_ERROR
    MACOS --> MEMORY_ERROR
    
    NVCUDA_ERROR --> LOCAL_LOADING
    DARWIN_ERROR --> LOCAL_LOADING
    MEMORY_ERROR --> QUANTIZATION
    
    LOCAL_LOADING --> OPENMP_SETUP
    QUANTIZATION --> OPENMP_SETUP
```

Sources: [README.md:273-288](), [README.md:135]()

## Performance Considerations

### Inference Speed Comparison

CPU inference is significantly slower than GPU inference but provides universal compatibility. Key performance factors include:

- **CPU Architecture**: Modern multi-core processors with high memory bandwidth
- **Memory Speed**: Faster RAM improves model loading and inference times
- **OpenMP Utilization**: Proper parallel processing setup maximizes CPU usage
- **Quantization Trade-offs**: Reduced precision for memory savings with minimal quality loss

### Optimization Strategies

1. **Model Quantization**: Use INT4/INT8 models to reduce memory footprint
2. **OpenMP Configuration**: Ensure proper parallel processing setup
3. **Memory Management**: Avoid virtual memory usage when possible
4. **Local Storage**: Use fast SSD storage for model files on systems with limited memory

### Device Selection Code Pattern

```mermaid
graph LR
    subgraph "Device Selection Logic"
        DEVICE_CHECK["Device Availability Check"]
        GPU_AVAILABLE{"cuda.is_available()"}
        MPS_AVAILABLE{"torch.backends.mps.is_available()"}
        CPU_FALLBACK["CPU Fallback<br/>.float()"]
    end
    
    subgraph "Model Loading Patterns"
        GPU_LOAD[".half().cuda()"]
        MPS_LOAD[".half().to('mps')"]
        CPU_LOAD[".float()"]
        QUANTIZED_LOAD["Quantized model<br/>direct loading"]
    end
    
    DEVICE_CHECK --> GPU_AVAILABLE
    GPU_AVAILABLE -->|Yes| GPU_LOAD
    GPU_AVAILABLE -->|No| MPS_AVAILABLE
    MPS_AVAILABLE -->|Yes| MPS_LOAD
    MPS_AVAILABLE -->|No| CPU_FALLBACK
    
    CPU_FALLBACK --> CPU_LOAD
    CPU_FALLBACK --> QUANTIZED_LOAD
```

Sources: [README.md:261-288]()

---

# Page: Fine-tuning with P-Tuning v2

# Fine-tuning with P-Tuning v2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ptuning/README.md](ptuning/README.md)
- [ptuning/README_en.md](ptuning/README_en.md)
- [ptuning/main.py](ptuning/main.py)

</details>



This document covers the P-Tuning v2 fine-tuning system for ChatGLM-6B models, including training setup, execution, and deployment of fine-tuned models. P-Tuning v2 is a parameter-efficient fine-tuning approach that reduces trainable parameters to 0.1% of the original model while maintaining competitive performance.

For information about basic model deployment and inference, see [Model Deployment](#3). For details about the web interfaces that can load P-Tuning checkpoints, see [Deployment of Fine-tuned Models](#4.6).

## P-Tuning v2 Methodology Overview

P-Tuning v2 works by freezing the main ChatGLM-6B model parameters and only training a lightweight prefix encoder module. This approach significantly reduces memory requirements and training time while achieving performance comparable to full fine-tuning.

### Key Components and Benefits

| Component | Purpose | Memory Impact |
|-----------|---------|---------------|
| Frozen Base Model | Preserves original capabilities | Can be quantized (INT4/INT8) |
| Trainable PrefixEncoder | Task-specific adaptation | Only ~0.1% of total parameters |
| Gradient Checkpointing | Memory optimization | Reduces activation memory |
| Quantization Support | Further memory reduction | Down to 6.7GB GPU memory |

The system supports both P-Tuning v2 (prefix-only training) and traditional full fine-tuning approaches through the same training pipeline.

Sources: [ptuning/README.md:1-10](), [ptuning/README_en.md:1-5]()

## System Architecture

### Training Pipeline Architecture

```mermaid
graph TD
    subgraph "Data Processing"
        DATASET["Raw JSON Dataset<br/>train.json, dev.json"]
        PREPROCESS["preprocess_function_train()<br/>preprocess_function_eval()"]
        TOKENIZED["Tokenized Dataset<br/>input_ids, labels"]
    end
    
    subgraph "Model Loading"
        CONFIG["AutoConfig.from_pretrained()<br/>pre_seq_len, prefix_projection"]
        BASE_MODEL["AutoModel.from_pretrained()<br/>THUDM/chatglm-6b"]
        QUANTIZE["model.quantize()<br/>quantization_bit"]
    end
    
    subgraph "Training Components"
        TRAINER["Seq2SeqTrainer<br/>save_prefixencoder=True"]
        COLLATOR["DataCollatorForSeq2Seq"]
        METRICS["compute_metrics()<br/>Rouge, BLEU-4"]
    end
    
    subgraph "Training Modes"
        PTUNING["P-Tuning v2<br/>model.half(), prefix_encoder.float()"]
        FULL_TUNE["Full Fine-tuning<br/>model.float()"]
    end
    
    subgraph "Outputs"
        CHECKPOINTS["Model Checkpoints<br/>checkpoint-1000/"]
        PREFIX_WEIGHTS["PrefixEncoder Weights<br/>pytorch_model.bin"]
        PREDICTIONS["generated_predictions.txt"]
    end
    
    DATASET --> PREPROCESS
    PREPROCESS --> TOKENIZED
    
    CONFIG --> BASE_MODEL
    BASE_MODEL --> QUANTIZE
    
    TOKENIZED --> TRAINER
    QUANTIZE --> TRAINER
    COLLATOR --> TRAINER
    METRICS --> TRAINER
    
    TRAINER --> PTUNING
    TRAINER --> FULL_TUNE
    
    PTUNING --> PREFIX_WEIGHTS
    FULL_TUNE --> CHECKPOINTS
    TRAINER --> PREDICTIONS
```

Sources: [ptuning/main.py:49-431](), [ptuning/README.md:27-48]()

### Model Configuration and Loading Flow

```mermaid
graph LR
    subgraph "Configuration Setup"
        ARGS["ModelArguments<br/>pre_seq_len, quantization_bit"]
        CONFIG_OBJ["AutoConfig<br/>pre_seq_len, prefix_projection"]
    end
    
    subgraph "Model Initialization"
        BASE_LOAD["AutoModel.from_pretrained()<br/>model_name_or_path"]
        PTUNING_LOAD["prefix_state_dict.load()<br/>pytorch_model.bin"]
        QUANT_APPLY["model.quantize()<br/>quantization_bit"]
    end
    
    subgraph "Training Preparation"
        PRECISION["model.half()<br/>prefix_encoder.float()"]
        GRAD_CKPT["gradient_checkpointing_enable()"]
        INPUT_GRADS["enable_input_require_grads()"]
    end
    
    ARGS --> CONFIG_OBJ
    CONFIG_OBJ --> BASE_LOAD
    BASE_LOAD --> PTUNING_LOAD
    PTUNING_LOAD --> QUANT_APPLY
    QUANT_APPLY --> PRECISION
    PRECISION --> GRAD_CKPT
    GRAD_CKPT --> INPUT_GRADS
```

Sources: [ptuning/main.py:107-136](), [ptuning/main.py:367-368]()

## Training Data Processing

The training system supports multiple data formats and conversation contexts through flexible preprocessing functions.

### Data Format Support

| Format Type | Description | Key Requirements |
|-------------|-------------|------------------|
| Single-turn | Simple prompt-response pairs | `prompt_column`, `response_column` |
| Multi-turn | Conversation with history | Additional `history_column` |
| ADGEN | Advertisement generation task | Structured content → summary |

### Data Preprocessing Pipeline

The system uses two main preprocessing functions:

- **`preprocess_function_train`** [ptuning/main.py:187-232](): Creates training-optimized token sequences with proper masking
- **`preprocess_function_eval`** [ptuning/main.py:159-185](): Prepares evaluation data with separate input/target encoding

```mermaid
graph TD
    subgraph "Input Processing"
        RAW["Raw JSON Entry<br/>{prompt, response, history}"]
        HIST_CHECK["history_column check<br/>len(examples[history_column])"]
        CONTEXT_BUILD["Context Building<br/>[Round N] format"]
    end
    
    subgraph "Tokenization"
        ENCODE_A["tokenizer.encode(prompt)"]
        ENCODE_B["tokenizer.encode(answer)"]
        BUILD_INPUTS["build_inputs_with_special_tokens()"]
    end
    
    subgraph "Label Creation"
        CONTEXT_LEN["context_length = input_ids.index(bos_token_id)"]
        MASK_POS["mask_position = context_length - 1"]
        LABELS["labels = [-100] * context_length + input_ids[mask_position+1:]"]
    end
    
    RAW --> HIST_CHECK
    HIST_CHECK --> CONTEXT_BUILD
    CONTEXT_BUILD --> ENCODE_A
    CONTEXT_BUILD --> ENCODE_B
    ENCODE_A --> BUILD_INPUTS
    ENCODE_B --> BUILD_INPUTS
    BUILD_INPUTS --> CONTEXT_LEN
    CONTEXT_LEN --> MASK_POS
    MASK_POS --> LABELS
```

Sources: [ptuning/main.py:187-232](), [ptuning/main.py:159-185]()

## Training Execution and Memory Optimization

### Memory Optimization Strategies

The P-Tuning v2 system implements several memory optimization techniques:

| Technique | Implementation | Memory Savings |
|-----------|----------------|----------------|
| Model Quantization | `model.quantize(4)` | ~50% GPU memory |
| Mixed Precision | `model.half()`, `prefix_encoder.float()` | Maintains prefix precision |
| Gradient Checkpointing | `gradient_checkpointing_enable()` | Trades compute for memory |
| Batch Accumulation | `gradient_accumulation_steps` | Simulates larger batches |

### Training Mode Selection

```mermaid
graph TD
    subgraph "Training Mode Decision"
        PRE_SEQ_CHECK["pre_seq_len is not None?"]
        PTUNING_MODE["P-Tuning v2 Mode<br/>model.half()<br/>prefix_encoder.float()"]
        FINETUNE_MODE["Full Fine-tuning Mode<br/>model.float()"]
    end
    
    subgraph "Optimization Setup"
        QUANT_CHECK["quantization_bit is not None?"]
        APPLY_QUANT["model.quantize(quantization_bit)"]
        TRAINER_INIT["Seq2SeqTrainer<br/>save_prefixencoder=True"]
    end
    
    PRE_SEQ_CHECK -->|Yes| PTUNING_MODE
    PRE_SEQ_CHECK -->|No| FINETUNE_MODE
    
    PTUNING_MODE --> QUANT_CHECK
    FINETUNE_MODE --> QUANT_CHECK
    
    QUANT_CHECK -->|Yes| APPLY_QUANT
    QUANT_CHECK -->|No| TRAINER_INIT
    APPLY_QUANT --> TRAINER_INIT
```

Sources: [ptuning/main.py:126-136](), [ptuning/main.py:349-358]()

## Evaluation and Metrics

The training system includes comprehensive evaluation capabilities with Chinese text-specific metrics.

### Evaluation Metrics Implementation

```mermaid
graph LR
    subgraph "Metric Computation"
        DECODE["tokenizer.batch_decode()<br/>skip_special_tokens=True"]
        SEGMENT["jieba.cut()<br/>Chinese segmentation"]
        ROUGE_CALC["Rouge().get_scores()"]
        BLEU_CALC["sentence_bleu()<br/>SmoothingFunction"]
    end
    
    subgraph "Supported Metrics"
        ROUGE1["Rouge-1"]
        ROUGE2["Rouge-2"]
        ROUGEL["Rouge-L"]
        BLEU4["BLEU-4"]
    end
    
    DECODE --> SEGMENT
    SEGMENT --> ROUGE_CALC
    SEGMENT --> BLEU_CALC
    
    ROUGE_CALC --> ROUGE1
    ROUGE_CALC --> ROUGE2
    ROUGE_CALC --> ROUGEL
    BLEU_CALC --> BLEU4
```

Sources: [ptuning/main.py:307-337]()

## Model Deployment with P-Tuning Checkpoints

### Loading P-Tuning v2 Checkpoints

The deployment process differs depending on whether you're loading P-Tuning v2 checkpoints (prefix-only) or full model checkpoints.

#### New P-Tuning v2 Checkpoints (Prefix-only)

```python
# Configuration with P-Tuning parameters
config = AutoConfig.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True, pre_seq_len=128)
model = AutoModel.from_pretrained("THUDM/chatglm-6b", config=config, trust_remote_code=True)

# Load prefix encoder weights
prefix_state_dict = torch.load(os.path.join(CHECKPOINT_PATH, "pytorch_model.bin"))
new_prefix_state_dict = {}
for k, v in prefix_state_dict.items():
    if k.startswith("transformer.prefix_encoder."):
        new_prefix_state_dict[k[len("transformer.prefix_encoder."):]] = v
model.transformer.prefix_encoder.load_state_dict(new_prefix_state_dict)
```

#### Legacy Full Checkpoints

```python
# Direct checkpoint loading for full fine-tuning checkpoints
model = AutoModel.from_pretrained(CHECKPOINT_PATH, trust_remote_code=True)
```

### Deployment Configuration

```mermaid
graph TD
    subgraph "Checkpoint Detection"
        CKPT_PATH["CHECKPOINT_PATH"]
        CHECK_TYPE["Check checkpoint type<br/>prefix_encoder vs full"]
    end
    
    subgraph "Loading Strategy"
        PREFIX_LOAD["Load base model +<br/>prefix_encoder weights"]
        FULL_LOAD["Load complete checkpoint"]
    end
    
    subgraph "Post-processing"
        QUANTIZE_OPT["Optional: model.quantize(4)"]
        PRECISION_SET["model.half().cuda()<br/>prefix_encoder.float()"]
        EVAL_MODE["model.eval()"]
    end
    
    CKPT_PATH --> CHECK_TYPE
    CHECK_TYPE -->|Prefix-only| PREFIX_LOAD
    CHECK_TYPE -->|Full model| FULL_LOAD
    
    PREFIX_LOAD --> QUANTIZE_OPT
    FULL_LOAD --> QUANTIZE_OPT
    
    QUANTIZE_OPT --> PRECISION_SET
    PRECISION_SET --> EVAL_MODE
```

Sources: [ptuning/README.md:132-171](), [ptuning/main.py:113-125]()

### Integration with Demo Applications

P-Tuning v2 checkpoints can be loaded directly into the standard ChatGLM-6B demo applications by specifying the `ptuning_checkpoint` parameter. The system automatically handles the dual loading of base model and prefix encoder weights.

| Demo Type | Integration Method | Configuration |
|-----------|-------------------|---------------|
| CLI Demo | Command-line parameter | `--ptuning_checkpoint $CHECKPOINT_PATH` |
| Web Demo | Script modification | Update `web_demo.sh` paths |
| API Service | Model loading configuration | Set checkpoint paths in initialization |

Sources: [ptuning/README.md:173-177](), [ptuning/main.py:51-57]()

---

# Page: Training Setup and Configuration

# Training Setup and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ptuning/arguments.py](ptuning/arguments.py)
- [ptuning/deepspeed.json](ptuning/deepspeed.json)
- [ptuning/ds_train_finetune.sh](ptuning/ds_train_finetune.sh)
- [ptuning/evaluate.sh](ptuning/evaluate.sh)
- [ptuning/train.sh](ptuning/train.sh)

</details>



This document covers the setup and configuration aspects of fine-tuning ChatGLM-6B using P-Tuning v2 methodology. It focuses on understanding the training arguments system, configuring training environments, and managing different training scenarios including single-GPU and distributed training setups.

For information about the actual training process and execution, see [Training Process and Scripts](#4.2). For advanced distributed training with DeepSpeed, see [Advanced Training Techniques](#4.3).

## Training Arguments Architecture

The training configuration system is built around two main dataclasses that define all configurable parameters for fine-tuning operations.

### ModelArguments and DataTrainingArguments Classes

```mermaid
graph TD
    subgraph "Training Configuration System"
        ModelArgs["ModelArguments<br/>ptuning/arguments.py:6-62"]
        DataArgs["DataTrainingArguments<br/>ptuning/arguments.py:65-224"]
        TrainingArgs["TrainingArguments<br/>from transformers"]
    end
    
    subgraph "Model Configuration"
        ModelPath["model_name_or_path"]
        PTuningCheckpoint["ptuning_checkpoint"]
        QuantBit["quantization_bit"]
        PreSeqLen["pre_seq_len"]
        PrefixProj["prefix_projection"]
    end
    
    subgraph "Data Configuration"
        TrainFile["train_file"]
        ValidationFile["validation_file"]
        PromptCol["prompt_column"]
        ResponseCol["response_column"]
        HistoryCol["history_column"]
        MaxSourceLen["max_source_length"]
        MaxTargetLen["max_target_length"]
    end
    
    subgraph "Training Execution"
        TrainScript["train.sh"]
        DeepSpeedScript["ds_train_finetune.sh"]
        EvalScript["evaluate.sh"]
    end
    
    ModelArgs --> ModelPath
    ModelArgs --> PTuningCheckpoint
    ModelArgs --> QuantBit
    ModelArgs --> PreSeqLen
    ModelArgs --> PrefixProj
    
    DataArgs --> TrainFile
    DataArgs --> ValidationFile
    DataArgs --> PromptCol
    DataArgs --> ResponseCol
    DataArgs --> HistoryCol
    DataArgs --> MaxSourceLen
    DataArgs --> MaxTargetLen
    
    ModelArgs --> TrainScript
    DataArgs --> TrainScript
    TrainingArgs --> TrainScript
    
    ModelArgs --> DeepSpeedScript
    DataArgs --> DeepSpeedScript
    TrainingArgs --> DeepSpeedScript
    
    ModelArgs --> EvalScript
    DataArgs --> EvalScript
```

The `ModelArguments` class [ptuning/arguments.py:6-62]() defines model-specific parameters:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `model_name_or_path` | str | HuggingFace model identifier or local path | Required |
| `ptuning_checkpoint` | str | Path to existing P-Tuning v2 checkpoint | None |
| `quantization_bit` | int | Bit precision for quantization (4, 8, or None) | None |
| `pre_seq_len` | int | Length of prefix sequence for P-Tuning v2 | None |
| `prefix_projection` | bool | Whether to use projection in prefix encoder | False |

The `DataTrainingArguments` class [ptuning/arguments.py:65-224]() manages data processing configuration:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `train_file` | str | Path to training data JSON file | None |
| `validation_file` | str | Path to validation data JSON file | None |
| `prompt_column` | str | Column name containing input prompts | None |
| `response_column` | str | Column name containing target responses | None |
| `history_column` | str | Column name containing conversation history | None |
| `max_source_length` | int | Maximum input sequence length | 1024 |
| `max_target_length` | int | Maximum output sequence length | 128 |

Sources: [ptuning/arguments.py:1-225]()

## Training Script Configuration

### P-Tuning v2 Training Setup

The standard P-Tuning v2 configuration is defined in the training shell script:

```mermaid
graph LR
    subgraph "Environment Variables"
        PreSeqLen["PRE_SEQ_LEN=128"]
        LearningRate["LR=2e-2"]
        CudaDevices["CUDA_VISIBLE_DEVICES=0"]
    end
    
    subgraph "Core Training Parameters"
        ModelPath["--model_name_or_path THUDM/chatglm-6b"]
        OutputDir["--output_dir output/adgen-chatglm-6b-pt-$PRE_SEQ_LEN-$LR"]
        BatchSize["--per_device_train_batch_size 1"]
        GradAccum["--gradient_accumulation_steps 16"]
        MaxSteps["--max_steps 3000"]
        SaveSteps["--save_steps 1000"]
    end
    
    subgraph "P-Tuning Specific"
        PreSeqLenArg["--pre_seq_len $PRE_SEQ_LEN"]
        QuantBit["--quantization_bit 4"]
        LRArg["--learning_rate $LR"]
    end
    
    PreSeqLen --> PreSeqLenArg
    LearningRate --> LRArg
    CudaDevices --> ModelPath
```

Key configuration parameters from [ptuning/train.sh:1-27]():

- **Prefix Length**: `PRE_SEQ_LEN=128` defines the length of trainable prefix tokens
- **Learning Rate**: `LR=2e-2` sets the optimizer learning rate for P-Tuning
- **Quantization**: `--quantization_bit 4` enables 4-bit quantization to reduce memory usage
- **Batch Configuration**: Effective batch size of 16 (1 × 16 gradient accumulation steps)
- **Training Duration**: 3000 steps with checkpoints every 1000 steps

### Full Fine-tuning with DeepSpeed

The DeepSpeed configuration enables full parameter fine-tuning across multiple GPUs:

```mermaid
graph TD
    subgraph "DeepSpeed Configuration"
        DSScript["ds_train_finetune.sh"]
        DSConfig["deepspeed.json"]
        NumGPUs["--num_gpus=4"]
        MasterPort["MASTER_PORT=$(shuf -n 1 -i 10000-65535)"]
    end
    
    subgraph "Training Differences"
        LRFull["LR=1e-4 (lower than P-Tuning)"]
        BatchSizeFull["--per_device_train_batch_size 4"]
        GradAccumFull["--gradient_accumulation_steps 1"]
        FP16["--fp16"]
        NoQuantization["No quantization_bit"]
    end
    
    subgraph "DeepSpeed Features"
        ZeroStage2["ZeRO Stage 2"]
        FP16Auto["FP16 Auto-scaling"]
        GradientComm["Gradient Communication Optimization"]
    end
    
    DSScript --> DSConfig
    DSConfig --> ZeroStage2
    DSConfig --> FP16Auto
    DSConfig --> GradientComm
    
    DSScript --> LRFull
    DSScript --> BatchSizeFull
    DSScript --> GradAccumFull
    DSScript --> FP16
```

Full fine-tuning configuration differences [ptuning/ds_train_finetune.sh:1-29]():

- **Lower Learning Rate**: `LR=1e-4` (vs 2e-2 for P-Tuning)
- **Larger Batch Size**: 4 per device with no gradient accumulation
- **Multi-GPU Setup**: Uses DeepSpeed with 4 GPUs
- **FP16 Training**: Mixed precision without quantization
- **No P-Tuning Parameters**: Trains all model parameters

Sources: [ptuning/train.sh:1-27](), [ptuning/ds_train_finetune.sh:1-29]()

## Environment and Hardware Configuration

### GPU Memory Requirements

Different training configurations have varying memory requirements:

| Configuration | Memory per GPU | Total GPUs | Effective Batch Size |
|---------------|----------------|------------|---------------------|
| P-Tuning + 4-bit | ~6 GB | 1 | 16 (1×16 grad_accum) |
| P-Tuning + 8-bit | ~8 GB | 1 | 16 (1×16 grad_accum) |
| Full Fine-tune + FP16 | ~13 GB | 4 | 16 (4×4 per_device) |

### Environment Variable Configuration

The training scripts use several environment variables for configuration:

```mermaid
graph LR
    subgraph "Environment Setup"
        CudaVisible["CUDA_VISIBLE_DEVICES"]
        MasterPort["MASTER_PORT"]
        PreSeqLen["PRE_SEQ_LEN"]
        LearningRate["LR"]
    end
    
    subgraph "Script Usage"
        SingleGPU["Single GPU: CUDA_VISIBLE_DEVICES=0"]
        MultiGPU["Multi GPU: --num_gpus=4"]
        PortRandom["Random Port: $(shuf -n 1 -i 10000-65535)"]
        ParamSubst["Parameter Substitution: $PRE_SEQ_LEN-$LR"]
    end
    
    CudaVisible --> SingleGPU
    CudaVisible --> MultiGPU
    MasterPort --> PortRandom
    PreSeqLen --> ParamSubst
    LearningRate --> ParamSubst
```

Sources: [ptuning/train.sh:1-4](), [ptuning/ds_train_finetune.sh:4-5]()

## DeepSpeed Configuration Management

### DeepSpeed JSON Configuration

The DeepSpeed configuration file [ptuning/deepspeed.json:1-21]() defines optimization strategies:

```mermaid
graph TD
    subgraph "DeepSpeed Configuration Structure"
        RootConfig["deepspeed.json"]
        TrainBatch["train_micro_batch_size_per_gpu: auto"]
        ZeroConfig["zero_optimization"]
        FP16Config["fp16"]
    end
    
    subgraph "ZeRO Optimization Settings"
        Stage2["stage: 2"]
        AllGatherPart["allgather_partitions: true"]
        OverlapComm["overlap_comm: false"]
        ReduceScatter["reduce_scatter: true"]
        ContiguousGrad["contiguous_gradients: true"]
    end
    
    subgraph "FP16 Settings"
        FP16Enabled["enabled: auto"]
        LossScale["loss_scale: 0"]
        InitialScale["initial_scale_power: 16"]
        LossWindow["loss_scale_window: 1000"]
        MinScale["min_loss_scale: 1"]
    end
    
    RootConfig --> ZeroConfig
    RootConfig --> FP16Config
    ZeroConfig --> Stage2
    ZeroConfig --> AllGatherPart
    ZeroConfig --> OverlapComm
    ZeroConfig --> ReduceScatter
    ZeroConfig --> ContiguousGrad
    FP16Config --> FP16Enabled
    FP16Config --> LossScale
    FP16Config --> InitialScale
    FP16Config --> LossWindow
    FP16Config --> MinScale
```

Key DeepSpeed configuration components:

- **ZeRO Stage 2**: Partitions optimizer states and gradients across GPUs
- **Auto Batch Size**: Automatically determines optimal micro-batch size
- **FP16 Auto-scaling**: Dynamic loss scaling for mixed precision training
- **Gradient Optimization**: Contiguous gradients and efficient communication

### Configuration File Management

Training configurations follow a structured naming convention:

- **P-Tuning Output**: `output/adgen-chatglm-6b-pt-$PRE_SEQ_LEN-$LR`
- **Full Fine-tune Output**: `output/adgen-chatglm-6b-ft-$LR`
- **Evaluation Checkpoints**: `output/$CHECKPOINT/checkpoint-$STEP`

This naming scheme allows easy identification of training parameters from directory names.

Sources: [ptuning/deepspeed.json:1-21](), [ptuning/train.sh:12](), [ptuning/ds_train_finetune.sh:15](), [ptuning/evaluate.sh:13-14]()

## Configuration Validation and Best Practices

### Argument Validation

The `DataTrainingArguments` class includes validation logic [ptuning/arguments.py:212-224]():

- **File Requirements**: At least one of `dataset_name`, `train_file`, `validation_file`, or `test_file` must be specified
- **File Format Validation**: Training and validation files must be CSV or JSON format
- **Target Length Defaults**: `val_max_target_length` defaults to `max_target_length` if not specified

### Memory Optimization Strategies

| Strategy | Configuration | Memory Impact |
|----------|---------------|---------------|
| Quantization | `--quantization_bit 4` | ~50% reduction |
| Gradient Accumulation | `--gradient_accumulation_steps 16` | Simulate larger batches |
| DeepSpeed ZeRO Stage 2 | `"stage": 2` in deepspeed.json | Partition optimizer states |
| Mixed Precision | `--fp16` | ~50% memory reduction |

The configuration system provides flexible options for balancing training efficiency with hardware constraints, enabling both resource-constrained single-GPU training and large-scale distributed training scenarios.

Sources: [ptuning/arguments.py:212-224](), [ptuning/train.sh:25](), [ptuning/ds_train_finetune.sh:27]()

---

# Page: Training Process and Scripts

# Training Process and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ptuning/evaluate.sh](ptuning/evaluate.sh)
- [ptuning/main.py](ptuning/main.py)
- [ptuning/train.sh](ptuning/train.sh)

</details>



This document covers the core training process and scripts for fine-tuning ChatGLM-6B using P-Tuning v2. It explains how to execute training jobs, monitor training progress, and manage checkpoints during the training lifecycle.

For training setup and configuration details, see [Training Setup and Configuration](#4.1). For advanced training techniques including DeepSpeed integration, see [Advanced Training Techniques](#4.3). For evaluation procedures, see [Evaluation and Model Testing](#4.4).

## Training Scripts Overview

The P-Tuning v2 training system consists of three primary scripts that handle different phases of the training lifecycle:

| Script | Purpose | Primary Function |
|--------|---------|------------------|
| `main.py` | Core training orchestrator | Handles model loading, data preprocessing, training execution, and evaluation |
| `train.sh` | Training job launcher | Shell script with predefined training parameters for standard P-Tuning jobs |
| `evaluate.sh` | Evaluation runner | Shell script for evaluating trained checkpoints on validation/test datasets |

The `main.py` script serves as the central entry point, implementing a comprehensive sequence-to-sequence training pipeline using HuggingFace Transformers. It supports both P-Tuning v2 (parameter-efficient) and full fine-tuning modes.

**Training Process Flow**

```mermaid
graph TD
    START["Training Job Start"] --> PARSE["Argument Parsing<br/>HfArgumentParser"]
    PARSE --> SETUP["Environment Setup<br/>Logging, Seeds, Device"]
    SETUP --> DATA["Dataset Loading<br/>load_dataset()"]
    DATA --> MODEL["Model Initialization<br/>AutoModel.from_pretrained()"]
    MODEL --> CONFIG["P-Tuning Configuration<br/>pre_seq_len, prefix_projection"]
    CONFIG --> PREPROCESS["Data Preprocessing<br/>preprocess_function_train()"]
    PREPROCESS --> TRAINER["Trainer Initialization<br/>Seq2SeqTrainer"]
    TRAINER --> TRAIN["Training Loop<br/>trainer.train()"]
    TRAIN --> CHECKPOINT["Checkpoint Saving<br/>trainer.save_state()"]
    CHECKPOINT --> EVAL["Evaluation<br/>trainer.evaluate()"]
    EVAL --> PREDICT["Prediction<br/>trainer.predict()"]
    PREDICT --> END["Training Complete"]
    
    TRAIN --> MONITOR["Progress Monitoring<br/>logging_steps, save_steps"]
    MONITOR --> TRAIN
```

Sources: [ptuning/main.py:49-430]()

## Core Training Components

### Main Training Script

The `main.py` script implements the complete training pipeline through several key components:

**Argument Processing**: The script uses `HfArgumentParser` to handle three argument classes - `ModelArguments`, `DataTrainingArguments`, and `Seq2SeqTrainingArguments`. Arguments can be passed via command line or JSON configuration file [ptuning/main.py:51-57]().

**Model and Tokenizer Setup**: The training process loads the base ChatGLM-6B model and configures it for P-Tuning v2 by setting `pre_seq_len` and `prefix_projection` parameters in the model config [ptuning/main.py:107-109](). For P-Tuning mode, the model is converted to half precision while keeping the prefix encoder in float precision [ptuning/main.py:129-135]().

**Data Processing Pipeline**: The script implements separate preprocessing functions for training and evaluation. The `preprocess_function_train` handles conversation formatting with multi-turn dialogue support and proper tokenization [ptuning/main.py:187-232]().

### Training Execution Flow

```mermaid
graph LR
    subgraph "Data Processing"
        LOAD["load_dataset()"] --> PREPROCESS_TRAIN["preprocess_function_train()"]
        PREPROCESS_TRAIN --> TOKENIZE["Tokenization<br/>build_inputs_with_special_tokens()"]
        TOKENIZE --> MASK["Label Masking<br/>context_length masking"]
    end
    
    subgraph "Model Setup"
        MODEL_LOAD["AutoModel.from_pretrained()"] --> CONFIG_APPLY["Apply P-Tuning Config<br/>pre_seq_len, prefix_projection"]
        CONFIG_APPLY --> PRECISION["Set Precision<br/>model.half(), prefix_encoder.float()"]
        PRECISION --> QUANT["Optional Quantization<br/>model.quantize()"]
    end
    
    subgraph "Training Loop"
        TRAINER_INIT["Seq2SeqTrainer"] --> GRAD_CHECKPOINT["Enable Gradient Checkpointing<br/>model.gradient_checkpointing_enable()"]
        GRAD_CHECKPOINT --> INPUT_GRADS["Enable Input Gradients<br/>model.enable_input_require_grads()"]
        INPUT_GRADS --> TRAIN_LOOP["trainer.train()"]
        TRAIN_LOOP --> SAVE_STATE["Save Checkpoints<br/>trainer.save_state()"]
    end
    
    MASK --> TRAINER_INIT
    QUANT --> TRAINER_INIT
```

Sources: [ptuning/main.py:106-125](), [ptuning/main.py:360-381]()

## Running Training Jobs

### Standard Training Execution

The `train.sh` script provides a template for running P-Tuning v2 training with standard parameters:

```bash
PRE_SEQ_LEN=128
LR=2e-2

CUDA_VISIBLE_DEVICES=0 python3 main.py \
    --do_train \
    --train_file AdvertiseGen/train.json \
    --validation_file AdvertiseGen/dev.json \
    --model_name_or_path THUDM/chatglm-6b \
    --output_dir output/adgen-chatglm-6b-pt-$PRE_SEQ_LEN-$LR \
    --pre_seq_len $PRE_SEQ_LEN \
    --learning_rate $LR
```

Key training parameters include:
- `PRE_SEQ_LEN=128`: Length of prefix sequence for P-Tuning v2
- `LR=2e-2`: Learning rate (higher than full fine-tuning due to parameter efficiency)
- `max_steps=3000`: Total training steps
- `gradient_accumulation_steps=16`: Simulate larger batch sizes
- `quantization_bit=4`: Use 4-bit quantization for memory efficiency

Sources: [ptuning/train.sh:1-26]()

### Training Arguments and Configuration

The training process accepts three categories of arguments:

| Argument Category | Key Parameters | Purpose |
|------------------|----------------|---------|
| Model Arguments | `model_name_or_path`, `pre_seq_len`, `quantization_bit` | Model loading and P-Tuning configuration |
| Data Arguments | `train_file`, `max_source_length`, `max_target_length` | Dataset configuration and sequence lengths |
| Training Arguments | `learning_rate`, `max_steps`, `save_steps`, `logging_steps` | Training hyperparameters and monitoring |

The script supports both P-Tuning v2 mode (when `pre_seq_len` is set) and full fine-tuning mode (when `pre_seq_len` is None) [ptuning/main.py:129-135]().

## Training Progress Monitoring

### Logging and Metrics

The training system implements comprehensive logging through several mechanisms:

**Step-level Logging**: Progress is logged every `logging_steps` (default 10) with training loss and learning rate information [ptuning/train.sh:21]().

**Checkpoint Saving**: Model state is saved every `save_steps` (default 1000) to enable training resumption [ptuning/train.sh:22]().

**Evaluation Metrics**: When evaluation is enabled, the system computes ROUGE and BLEU scores using the `compute_metrics` function [ptuning/main.py:307-337]().

### Checkpoint Management

```mermaid
graph TD
    subgraph "Checkpoint Creation"
        TRAIN_STEP["Training Step"] --> CHECK_SAVE["Check save_steps Interval"]
        CHECK_SAVE --> SAVE_MODEL["Save Model State<br/>trainer.save_state()"]
        SAVE_MODEL --> SAVE_METRICS["Save Training Metrics<br/>trainer.save_metrics()"]
    end
    
    subgraph "Checkpoint Structure"
        CHECKPOINT_DIR["checkpoint-{step}/"] --> MODEL_BIN["pytorch_model.bin<br/>PrefixEncoder weights"]
        CHECKPOINT_DIR --> TRAINER_STATE["trainer_state.json<br/>Training metadata"]
        CHECKPOINT_DIR --> CONFIG_JSON["config.json<br/>Model configuration"]
    end
    
    subgraph "Resume Training"
        RESUME_ARG["--resume_from_checkpoint"] --> LOAD_STATE["Load Checkpoint State"]
        LOAD_STATE --> CONTINUE_TRAINING["Continue Training<br/>from saved step"]
    end
    
    SAVE_METRICS --> CHECKPOINT_DIR
    CHECKPOINT_DIR --> LOAD_STATE
```

Sources: [ptuning/main.py:362-380](), [ptuning/main.py:113-122]()

### Evaluation During Training

The training script supports evaluation during training when `--do_eval` is specified. Evaluation runs with generation parameters optimized for quality:

- `do_sample=True`: Enable sampling-based generation
- `top_p=0.7`: Nucleus sampling parameter
- `temperature=0.95`: Control randomness in generation
- `max_length`: Combined source and target length

The evaluation generates predictions and computes metrics including ROUGE-1, ROUGE-2, ROUGE-L, and BLEU-4 scores using Chinese text segmentation [ptuning/main.py:385-392]().

## Training Pipeline Components

### Data Preprocessing

The training pipeline implements different preprocessing strategies for training and evaluation data:

**Training Preprocessing**: Uses `preprocess_function_train` which formats conversations with proper prompt structure, handles multi-turn dialogues, and creates input-label pairs with appropriate masking [ptuning/main.py:187-232]().

**Evaluation Preprocessing**: Uses `preprocess_function_eval` which prepares data for generation-based evaluation with separate input and target processing [ptuning/main.py:159-185]().

### Memory Optimization

The training system implements several memory optimization techniques:

- **Gradient Checkpointing**: Enabled via `model.gradient_checkpointing_enable()` to trade computation for memory [ptuning/main.py:367]()
- **Mixed Precision**: P-Tuning models use half precision for main parameters and float precision for prefix encoder [ptuning/main.py:131-132]()
- **Quantization Support**: Optional 4-bit or 8-bit quantization for further memory reduction [ptuning/main.py:126-128]()

Sources: [ptuning/main.py:187-232](), [ptuning/main.py:159-185](), [ptuning/main.py:126-135](), [ptuning/main.py:367-368]()

---

# Page: Advanced Training Techniques

# Advanced Training Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ptuning/arguments.py](ptuning/arguments.py)
- [ptuning/deepspeed.json](ptuning/deepspeed.json)
- [ptuning/ds_train_finetune.sh](ptuning/ds_train_finetune.sh)
- [ptuning/trainer.py](ptuning/trainer.py)
- [ptuning/trainer_seq2seq.py](ptuning/trainer_seq2seq.py)

</details>



This page covers sophisticated training methodologies and optimizations available in the ChatGLM-6B fine-tuning system, including DeepSpeed integration, custom trainer implementations, and memory optimization strategies. These techniques enable efficient training on large models with limited hardware resources and support distributed training across multiple GPUs.

For basic training setup and configuration, see [Training Setup and Configuration](#4.1). For the core training process, see [Training Process and Scripts](#4.2).

## DeepSpeed Integration

The ChatGLM-6B fine-tuning system integrates Microsoft DeepSpeed for memory-efficient distributed training. DeepSpeed enables training larger models with reduced memory footprint through ZeRO (Zero Redundancy Optimizer) stages.

### DeepSpeed Configuration

The system uses a JSON configuration file to control DeepSpeed behavior:

```mermaid
graph TB
    subgraph "DeepSpeed Configuration System"
        DS_CONFIG["deepspeed.json"]
        DS_SCRIPT["ds_train_finetune.sh"]
        TRAINER["Trainer Class"]
        ZERO_OPT["ZeRO Optimization"]
    end
    
    subgraph "Configuration Parameters"
        MICRO_BATCH["train_micro_batch_size_per_gpu"]
        FP16_CONFIG["fp16 configuration"]
        ZERO_STAGE["zero_optimization.stage"]
        COMM_OPT["Communication optimizations"]
    end
    
    DS_CONFIG --> MICRO_BATCH
    DS_CONFIG --> FP16_CONFIG
    DS_CONFIG --> ZERO_STAGE
    DS_CONFIG --> COMM_OPT
    
    DS_SCRIPT --> DS_CONFIG
    DS_SCRIPT --> TRAINER
    TRAINER --> ZERO_OPT
```

The DeepSpeed configuration enables several key optimizations:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `zero_optimization.stage` | 2 | Partitions optimizer states and gradients |
| `allgather_partitions` | true | Enables gradient gathering optimizations |
| `overlap_comm` | false | Controls communication/computation overlap |
| `contiguous_gradients` | true | Reduces memory fragmentation |

Sources: [ptuning/deepspeed.json:1-21](), [ptuning/ds_train_finetune.sh:1-29]()

### DeepSpeed Training Script

The `ds_train_finetune.sh` script demonstrates distributed training with DeepSpeed:

```bash
deepspeed --num_gpus=4 --master_port $MASTER_PORT main.py \
    --deepspeed deepspeed.json \
    --do_train \
    --per_device_train_batch_size 4 \
    --gradient_accumulation_steps 1 \
    --max_steps 5000 \
    --fp16
```

This configuration enables 4-GPU training with automatic batch size scaling and mixed precision.

Sources: [ptuning/ds_train_finetune.sh:6-27]()

## Custom Trainer Architecture

The fine-tuning system implements custom trainer classes that extend HuggingFace Transformers' base `Trainer` with ChatGLM-specific optimizations.

### Trainer Class Hierarchy

```mermaid
graph TD
    subgraph "Trainer Inheritance Chain"
        BASE_TRAINER["transformers.Trainer"]
        CUSTOM_TRAINER["ptuning.trainer.Trainer"]
        SEQ2SEQ_TRAINER["trainer_seq2seq.Seq2SeqTrainer"]
    end
    
    subgraph "Key Modifications"
        PREFIX_SAVE["save_prefixencoder parameter"]
        MIXED_PRECISION["Mixed precision handling"]
        QUANTIZATION["Quantization support"]
        MEMORY_OPT["Memory optimizations"]
    end
    
    subgraph "Training Components"
        OPTIMIZER["Optimizer creation"]
        SCHEDULER["Learning rate scheduler"]
        CALLBACKS["Training callbacks"]
        METRICS["Evaluation metrics"]
    end
    
    BASE_TRAINER --> CUSTOM_TRAINER
    CUSTOM_TRAINER --> SEQ2SEQ_TRAINER
    
    CUSTOM_TRAINER --> PREFIX_SAVE
    CUSTOM_TRAINER --> MIXED_PRECISION
    CUSTOM_TRAINER --> QUANTIZATION
    CUSTOM_TRAINER --> MEMORY_OPT
    
    CUSTOM_TRAINER --> OPTIMIZER
    CUSTOM_TRAINER --> SCHEDULER
    CUSTOM_TRAINER --> CALLBACKS
    CUSTOM_TRAINER --> METRICS
```

### Prefix Encoder Saving

The custom trainer includes specialized handling for P-Tuning v2's prefix encoder weights:

The `Trainer.__init__` method accepts a `save_prefixencoder` parameter that controls whether only the prefix encoder weights are saved during checkpointing, rather than the entire model. This significantly reduces checkpoint size for P-Tuning v2 training.

Sources: [ptuning/trainer.py:320-322]()

### Seq2Seq Training Optimizations

The `Seq2SeqTrainer` class provides generation-specific optimizations:

```mermaid
graph LR
    subgraph "Seq2SeqTrainer Methods"
        EVALUATE["evaluate()"]
        PREDICT["predict()"]
        PRED_STEP["prediction_step()"]
    end
    
    subgraph "Generation Parameters"
        MAX_LENGTH["max_length handling"]
        NUM_BEAMS["num_beams configuration"]
        GEN_KWARGS["Generation kwargs"]
        PADDING["Tensor padding"]
    end
    
    EVALUATE --> MAX_LENGTH
    PREDICT --> NUM_BEAMS
    PRED_STEP --> GEN_KWARGS
    PRED_STEP --> PADDING
```

The trainer automatically handles generation parameters and ensures proper tensor padding for batch processing during evaluation.

Sources: [ptuning/trainer_seq2seq.py:30-248]()

## Memory Optimization Strategies

### Mixed Precision Training

The trainer implements comprehensive mixed precision support across different backends:

| Backend | Dtype | Memory Reduction | Gradient Scaling |
|---------|-------|------------------|------------------|
| `cuda_amp` | float16/bfloat16 | ~50% | Automatic for FP16 |
| `cpu_amp` | bfloat16 | ~50% | Not required |
| `apex` | float16 | ~50% | Manual configuration |

The system automatically selects the appropriate backend based on hardware capabilities and training arguments.

Sources: [ptuning/trainer.py:587-634]()

### Quantization Support

The trainer detects and handles quantized models (8-bit precision) with special considerations:

- Models loaded with `is_loaded_in_8bit=True` require additional adapter modules
- Training on 8-bit models needs PEFT library integration
- Quantization reduces memory requirements but may need specialized training techniques

Sources: [ptuning/trainer.py:375-387]()

### Gradient Accumulation and Scaling

Advanced gradient handling includes:

- Automatic gradient scaling for FP16 training
- Support for sharded gradient scalers in distributed training
- Integration with FSDP (Fully Sharded Data Parallel) for large model training

Sources: [ptuning/trainer.py:600-624]()

## Advanced Configuration Options

### Model-Specific Arguments

The `ModelArguments` class defines advanced model configuration options:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `quantization_bit` | Optional[int] | Enables quantized training (4-bit, 8-bit) |
| `pre_seq_len` | Optional[int] | Controls prefix sequence length for P-Tuning |
| `prefix_projection` | bool | Enables prefix projection layer |
| `ptuning_checkpoint` | str | Path to existing P-Tuning checkpoint |

Sources: [ptuning/arguments.py:53-61]()

### Data Processing Configuration

The `DataTrainingArguments` class provides fine-grained control over data handling:

- `max_source_length` and `max_target_length` for sequence truncation
- `preprocessing_num_workers` for parallel data processing
- `ignore_pad_token_for_loss` for improved loss calculation
- Support for custom column names (`prompt_column`, `response_column`, `history_column`)

Sources: [ptuning/arguments.py:114-131](), [ptuning/arguments.py:78-89]()

## Distributed Training Architecture

### Multi-GPU Training Setup

```mermaid
graph TB
    subgraph "Distributed Training Components"
        MASTER_NODE["Master Node (Rank 0)"]
        WORKER_NODES["Worker Nodes (Rank 1-N)"]
        DEEPSPEED_LAUNCHER["deepspeed launcher"]
    end
    
    subgraph "Memory Distribution"
        MODEL_SHARDS["Model Parameter Shards"]
        OPTIMIZER_SHARDS["Optimizer State Shards"]
        GRADIENT_SHARDS["Gradient Shards"]
    end
    
    subgraph "Communication"
        ALLGATHER["AllGather Operations"]
        REDUCE_SCATTER["ReduceScatter Operations"]
        BROADCAST["Broadcast Operations"]
    end
    
    DEEPSPEED_LAUNCHER --> MASTER_NODE
    DEEPSPEED_LAUNCHER --> WORKER_NODES
    
    MASTER_NODE --> MODEL_SHARDS
    WORKER_NODES --> OPTIMIZER_SHARDS
    WORKER_NODES --> GRADIENT_SHARDS
    
    MODEL_SHARDS --> ALLGATHER
    OPTIMIZER_SHARDS --> REDUCE_SCATTER
    GRADIENT_SHARDS --> BROADCAST
```

### Training Process Flow

The distributed training process follows this sequence:

1. **Initialization**: DeepSpeed launcher spawns processes across GPUs
2. **Model Sharding**: Parameters are distributed according to ZeRO stage
3. **Forward Pass**: Each GPU processes its batch partition
4. **Gradient Computation**: Gradients computed locally then gathered
5. **Optimizer Step**: Sharded optimizer states updated
6. **Parameter Synchronization**: Updated parameters broadcast to all GPUs

The `MASTER_PORT` environment variable ensures proper inter-process communication setup.

Sources: [ptuning/ds_train_finetune.sh:4-6](), [ptuning/trainer.py:512-518]()

### Communication Optimization

The system provides several communication optimization strategies:

- **Gradient Bucketing**: Groups gradients to reduce communication overhead
- **Overlap Communication**: Overlaps gradient communication with computation
- **Contiguous Memory**: Reduces memory fragmentation during distributed operations

These optimizations are configured through the DeepSpeed JSON configuration and significantly improve training throughput on multi-GPU setups.

Sources: [ptuning/deepspeed.json:12-19]()

---

# Page: Evaluation and Model Testing

# Evaluation and Model Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ptuning/evaluate.sh](ptuning/evaluate.sh)
- [ptuning/main.py](ptuning/main.py)
- [ptuning/train.sh](ptuning/train.sh)

</details>



This page covers the evaluation and testing of fine-tuned ChatGLM-6B models using the P-Tuning v2 framework. This includes loading trained checkpoints, running evaluations with metrics computation, and analyzing model performance on test datasets.

For information about the training process itself, see [Training Process and Scripts](#4.2). For deployment of evaluated models, see [Deployment of Fine-tuned Models](#4.6).

## Purpose and Scope

The evaluation system in ChatGLM-6B's P-Tuning framework provides comprehensive testing capabilities for fine-tuned models. It supports both validation during training (`do_eval`) and standalone prediction on test datasets (`do_predict`), with automatic computation of standard NLP metrics including ROUGE and BLEU scores.

## Evaluation vs Prediction Modes

The framework provides two distinct modes for model testing, each serving different purposes in the evaluation workflow.

```mermaid
graph TD
    subgraph "Evaluation Modes"
        EVAL["do_eval Mode<br/>Validation during training"]
        PREDICT["do_predict Mode<br/>Standalone testing"]
    end
    
    subgraph "Data Sources"
        TRAIN_DATA["Train Dataset<br/>--train_file"]
        VAL_DATA["Validation Dataset<br/>--validation_file"] 
        TEST_DATA["Test Dataset<br/>--test_file"]
    end
    
    subgraph "Timing"
        DURING_TRAIN["During Training<br/>At evaluation_strategy intervals"]
        POST_TRAIN["After Training<br/>Standalone evaluation"]
    end
    
    subgraph "Outputs"
        METRICS_ONLY["Metrics Only<br/>ROUGE/BLEU scores"]
        PREDICTIONS_FILE["Generated Predictions<br/>generated_predictions.txt"]
    end
    
    EVAL --> VAL_DATA
    PREDICT --> TEST_DATA
    EVAL --> DURING_TRAIN
    PREDICT --> POST_TRAIN
    EVAL --> METRICS_ONLY
    PREDICT --> PREDICTIONS_FILE
    
    VAL_DATA --> METRICS_ONLY
    TEST_DATA --> PREDICTIONS_FILE
```

**Sources:** [ptuning/main.py:143-149](), [ptuning/main.py:385-420]()

### Validation Mode (`do_eval`)

Validation mode runs during training to monitor model performance on the validation set. This mode is controlled by the `--do_eval` flag and typically runs at regular intervals during training.

| Parameter | Purpose | Default Behavior |
|-----------|---------|------------------|
| `--validation_file` | Validation dataset path | Required for evaluation |
| `--per_device_eval_batch_size` | Batch size for evaluation | Controls memory usage |
| `--eval_steps` | Evaluation frequency | Set via training arguments |

### Prediction Mode (`do_predict`)

Prediction mode performs standalone testing on a test dataset after training completion. This generates both metrics and actual prediction outputs for detailed analysis.

| Parameter | Purpose | Output |
|-----------|---------|---------|
| `--do_predict` | Enable prediction mode | Required flag |
| `--test_file` | Test dataset path | Input for predictions |
| `--predict_with_generate` | Generate text outputs | Enables prediction file creation |

**Sources:** [ptuning/main.py:394-420](), [ptuning/evaluate.sh:5-21]()

## Loading Fine-tuned Models for Testing

The evaluation system supports loading both standard ChatGLM-6B models and P-Tuning fine-tuned checkpoints for testing.

```mermaid
graph TD
    subgraph "Model Loading Flow"
        CHECKPOINT_ARG["--ptuning_checkpoint<br/>Path to checkpoint directory"]
        BASE_MODEL["--model_name_or_path<br/>THUDM/chatglm-6b"]
        
        LOAD_BASE["AutoModel.from_pretrained()<br/>Load base model"]
        LOAD_PREFIX["torch.load()<br/>pytorch_model.bin"]
        FILTER_KEYS["Filter prefix_encoder keys<br/>Remove transformer.prefix_encoder prefix"]
        LOAD_STATE["prefix_encoder.load_state_dict()<br/>Load P-Tuning weights"]
        
        CONFIG_SETUP["config.pre_seq_len<br/>config.prefix_projection"]
        QUANTIZE["model.quantize()<br/>Apply quantization if specified"]
        PRECISION["model.half()<br/>prefix_encoder.float()"]
    end
    
    CHECKPOINT_ARG --> LOAD_BASE
    BASE_MODEL --> LOAD_BASE
    CHECKPOINT_ARG --> LOAD_PREFIX
    LOAD_BASE --> CONFIG_SETUP
    LOAD_PREFIX --> FILTER_KEYS
    FILTER_KEYS --> LOAD_STATE
    LOAD_STATE --> QUANTIZE
    QUANTIZE --> PRECISION
    CONFIG_SETUP --> QUANTIZE
```

**Sources:** [ptuning/main.py:113-135]()

### P-Tuning Checkpoint Loading

When a P-Tuning checkpoint is specified, the system loads the base model and then applies the fine-tuned prefix encoder weights:

```python
# Key loading logic from main.py
prefix_state_dict = torch.load(os.path.join(model_args.ptuning_checkpoint, "pytorch_model.bin"))
new_prefix_state_dict = {}
for k, v in prefix_state_dict.items():
    if k.startswith("transformer.prefix_encoder."):
        new_prefix_state_dict[k[len("transformer.prefix_encoder."):]] = v
model.transformer.prefix_encoder.load_state_dict(new_prefix_state_dict)
```

The checkpoint directory structure expected:
```
output/adgen-chatglm-6b-pt-128-2e-2/checkpoint-3000/
├── pytorch_model.bin          # P-Tuning prefix encoder weights
├── trainer_state.json         # Training state
└── training_args.bin          # Training arguments
```

**Sources:** [ptuning/main.py:117-122](), [ptuning/evaluate.sh:13]()

## Metrics Computation System

The evaluation framework implements a comprehensive metrics system using standard NLP evaluation measures suitable for Chinese text generation tasks.

```mermaid
graph TD
    subgraph "Metrics Pipeline"
        PREDICTIONS["Decoded Predictions<br/>tokenizer.batch_decode()"]
        LABELS["Decoded Labels<br/>tokenizer.batch_decode()"]
        
        JIEBA_PRED["jieba.cut(pred)<br/>Chinese word segmentation"]
        JIEBA_LABEL["jieba.cut(label)<br/>Chinese word segmentation"]
        
        ROUGE_CALC["Rouge().get_scores()<br/>ROUGE-1, ROUGE-2, ROUGE-L"]
        BLEU_CALC["sentence_bleu()<br/>BLEU-4 with smoothing"]
        
        SCORE_DICT["score_dict<br/>Aggregated metrics"]
        MEAN_SCORES["np.mean(scores)<br/>Average across samples"]
    end
    
    PREDICTIONS --> JIEBA_PRED
    LABELS --> JIEBA_LABEL
    JIEBA_PRED --> ROUGE_CALC
    JIEBA_LABEL --> ROUGE_CALC
    JIEBA_PRED --> BLEU_CALC
    JIEBA_LABEL --> BLEU_CALC
    ROUGE_CALC --> SCORE_DICT
    BLEU_CALC --> SCORE_DICT
    SCORE_DICT --> MEAN_SCORES
```

**Sources:** [ptuning/main.py:307-337]()

### Supported Metrics

| Metric | Implementation | Purpose |
|--------|---------------|---------|
| **ROUGE-1** | `rouge_chinese.Rouge` | Unigram overlap |
| **ROUGE-2** | `rouge_chinese.Rouge` | Bigram overlap |
| **ROUGE-L** | `rouge_chinese.Rouge` | Longest common subsequence |
| **BLEU-4** | `nltk.translate.bleu_score` | 4-gram precision with smoothing |

### Metrics Computation Function

The `compute_metrics` function processes evaluation predictions and computes all metrics:

```python
def compute_metrics(eval_preds):
    preds, labels = eval_preds
    # Decode predictions and labels
    decoded_preds = tokenizer.batch_decode(preds, skip_special_tokens=True)
    decoded_labels = tokenizer.batch_decode(labels, skip_special_tokens=True)
    
    # Compute metrics for each sample
    for pred, label in zip(decoded_preds, decoded_labels):
        hypothesis = list(jieba.cut(pred))
        reference = list(jieba.cut(label))
        # ROUGE and BLEU calculations...
```

**Sources:** [ptuning/main.py:307-337]()

## Evaluation Workflow and Commands

The evaluation process can be initiated through shell scripts or direct Python commands, with different configurations for various testing scenarios.

### Standard Evaluation Command Structure

```bash
# Basic evaluation command pattern
CUDA_VISIBLE_DEVICES=0 python3 main.py \
    --do_predict \
    --validation_file path/to/validation.json \
    --test_file path/to/test.json \
    --model_name_or_path THUDM/chatglm-6b \
    --ptuning_checkpoint ./output/checkpoint-path \
    --predict_with_generate \
    --pre_seq_len 128 \
    --quantization_bit 4
```

### Evaluation Parameters

| Parameter Category | Key Parameters | Values |
|-------------------|----------------|---------|
| **Generation** | `max_length` | `max_source_length + max_target_length + 1` |
|               | `do_sample` | `True` for diverse outputs |
|               | `top_p` | `0.7` (nucleus sampling) |
|               | `temperature` | `0.95` (controlled randomness) |
| **Processing** | `per_device_eval_batch_size` | `1` (memory-efficient) |
|               | `predict_with_generate` | Required for text generation |
| **Model** | `pre_seq_len` | Must match training configuration |
|          | `quantization_bit` | `4` or `8` for memory efficiency |

**Sources:** [ptuning/main.py:387](), [ptuning/main.py:396](), [ptuning/evaluate.sh:1-21]()

### Sample Evaluation Script

The provided evaluation script demonstrates a complete evaluation setup:

```bash
# evaluate.sh configuration
PRE_SEQ_LEN=128
CHECKPOINT=adgen-chatglm-6b-pt-128-2e-2
STEP=3000

CUDA_VISIBLE_DEVICES=0 python3 main.py \
    --do_predict \
    --validation_file AdvertiseGen/dev.json \
    --test_file AdvertiseGen/dev.json \
    --prompt_column content \
    --response_column summary \
    --model_name_or_path THUDM/chatglm-6b \
    --ptuning_checkpoint ./output/$CHECKPOINT/checkpoint-$STEP \
    --max_source_length 64 \
    --max_target_length 64 \
    --predict_with_generate \
    --pre_seq_len $PRE_SEQ_LEN \
    --quantization_bit 4
```

**Sources:** [ptuning/evaluate.sh:1-21]()

## Output Formats and Results Analysis

The evaluation system generates structured outputs for both automated analysis and manual inspection of model performance.

```mermaid
graph TD
    subgraph "Evaluation Outputs"
        METRICS_LOG["trainer.log_metrics()<br/>Console/tensorboard logging"]
        METRICS_FILE["trainer.save_metrics()<br/>JSON metrics files"]
        PRED_FILE["generated_predictions.txt<br/>Prediction/label pairs"]
    end
    
    subgraph "File Structure"
        EVAL_METRICS["eval_results.json<br/>Validation metrics"]
        PREDICT_METRICS["predict_results.json<br/>Test metrics"]
        PREDICTIONS["generated_predictions.txt<br/>Line-by-line predictions"]
    end
    
    subgraph "Content Format"
        JSON_METRICS["{'eval_rouge-1': 45.67,<br/>'eval_rouge-2': 23.45,<br/>'eval_bleu-4': 15.23}"]
        JSON_PREDICTIONS["{'labels': 'reference text',<br/>'predict': 'generated text'}"]
    end
    
    METRICS_LOG --> EVAL_METRICS
    METRICS_FILE --> PREDICT_METRICS
    PRED_FILE --> PREDICTIONS
    
    EVAL_METRICS --> JSON_METRICS
    PREDICTIONS --> JSON_PREDICTIONS
```

**Sources:** [ptuning/main.py:391-392](), [ptuning/main.py:403-404](), [ptuning/main.py:416-420]()

### Metrics Output Format

Evaluation metrics are saved in JSON format with standardized naming:

```json
{
  "eval_rouge-1": 45.67,
  "eval_rouge-2": 23.45,
  "eval_rouge-l": 38.91,
  "eval_bleu-4": 15.23,
  "eval_samples": 1070,
  "eval_runtime": 234.56,
  "eval_steps_per_second": 4.57
}
```

### Predictions Output Format

When `predict_with_generate` is enabled, detailed predictions are saved:

```jsonl
{"labels": "高效节能的空调产品", "predict": "节能环保型空调设备"}
{"labels": "舒适透气的运动鞋", "predict": "透气舒适运动休闲鞋"}
```

### Result Analysis Workflow

1. **Metrics Review**: Check ROUGE and BLEU scores against baseline models
2. **Sample Inspection**: Review `generated_predictions.txt` for qualitative analysis
3. **Performance Comparison**: Compare metrics across different checkpoints or configurations
4. **Error Analysis**: Identify patterns in prediction failures through manual inspection

**Sources:** [ptuning/main.py:417-420]()

---

# Page: Custom Datasets and Data Preparation

# Custom Datasets and Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ptuning/README.md](ptuning/README.md)
- [ptuning/README_en.md](ptuning/README_en.md)
- [ptuning/train_chat.sh](ptuning/train_chat.sh)

</details>



This page covers the preparation and formatting of custom datasets for P-Tuning v2 fine-tuning with ChatGLM-6B. It explains the required data formats, configuration parameters, and workflow for adapting your own datasets to work with the training pipeline.

For information about the actual training process, see [Training Process and Scripts](#4.2). For configuration of training parameters, see [Training Setup and Configuration](#4.1).

## Dataset Format Requirements

ChatGLM-6B P-Tuning v2 supports two primary dataset formats: simple prompt-response pairs and multi-turn conversation data. All datasets must be in JSON Lines format (`.jsonl`) or JSON format with appropriate field mappings.

### Data Format Flow

```mermaid
flowchart TD
    subgraph "Raw Data Sources"
        CUSTOM["Custom Domain Data"]
        ADGEN["ADGEN Dataset"]
        CHAT["Conversation Logs"]
    end
    
    subgraph "JSON Format Processing"
        SIMPLE["Simple Format"]
        MULTI["Multi-turn Format"]
        FIELDS["Field Mapping"]
    end
    
    subgraph "Training Configuration"
        TRAIN_FILE["train_file parameter"]
        VAL_FILE["validation_file parameter"]
        PROMPT_COL["prompt_column parameter"]
        RESPONSE_COL["response_column parameter"]
        HISTORY_COL["history_column parameter"]
    end
    
    subgraph "Training Pipeline"
        MAIN_PY["main.py"]
        TOKENIZATION["Text Tokenization"]
        DATASET_LOAD["Dataset Loading"]
    end
    
    CUSTOM --> SIMPLE
    ADGEN --> SIMPLE
    CHAT --> MULTI
    
    SIMPLE --> FIELDS
    MULTI --> FIELDS
    
    FIELDS --> TRAIN_FILE
    FIELDS --> VAL_FILE
    FIELDS --> PROMPT_COL
    FIELDS --> RESPONSE_COL
    FIELDS --> HISTORY_COL
    
    TRAIN_FILE --> MAIN_PY
    VAL_FILE --> MAIN_PY
    PROMPT_COL --> MAIN_PY
    RESPONSE_COL --> MAIN_PY
    HISTORY_COL --> MAIN_PY
    
    MAIN_PY --> TOKENIZATION
    MAIN_PY --> DATASET_LOAD
```

Sources: [ptuning/README.md:179-181](), [ptuning/README_en.md:174-176](), [ptuning/train_chat.sh:6-10]()

## Simple Prompt-Response Format

The basic dataset format consists of input-output pairs stored in JSON format. Each record contains a prompt (input) and corresponding response (output).

### Standard JSON Structure

```json
{
    "content": "类型#上衣*版型#宽松*版型#显瘦*图案#线条*衣样式#衬衫*衣袖型#泡泡袖*衣款式#抽绳",
    "summary": "这件衬衫的款式非常的宽松，利落的线条可以很好的隐藏身材上的小缺点，穿在身上有着很好的显瘦效果。"
}
```

### Custom Field Mapping

You can customize the field names by modifying the column parameters in your training script:

| Parameter | Description | Default | Example |
|-----------|-------------|---------|---------|
| `prompt_column` | JSON key for input text | `"content"` | `"prompt"`, `"question"`, `"input"` |
| `response_column` | JSON key for output text | `"summary"` | `"response"`, `"answer"`, `"output"` |

Sources: [ptuning/README.md:18-22](), [ptuning/README.md:179-181](), [ptuning/README_en.md:16-21]()

## Multi-turn Conversation Format

For training on conversational data, the system supports multi-turn dialogue format with conversation history. Each record represents one turn in a conversation.

### Conversation Data Structure

```mermaid
graph TD
    subgraph "Turn 1"
        T1_PROMPT["prompt: Initial question"]
        T1_RESPONSE["response: Initial answer"]
        T1_HISTORY["history: []"]
    end
    
    subgraph "Turn 2"
        T2_PROMPT["prompt: Follow-up question"]
        T2_RESPONSE["response: Follow-up answer"]
        T2_HISTORY["history: [[turn1_prompt, turn1_response]]"]
    end
    
    subgraph "Turn 3"
        T3_PROMPT["prompt: Next question"]
        T3_RESPONSE["response: Next answer"]
        T3_HISTORY["history: [[turn1_prompt, turn1_response], [turn2_prompt, turn2_response]]"]
    end
    
    T1_PROMPT --> T1_RESPONSE
    T1_RESPONSE --> T2_HISTORY
    T2_PROMPT --> T2_RESPONSE
    T2_RESPONSE --> T3_HISTORY
    T3_PROMPT --> T3_RESPONSE
```

### Example Conversation Dataset

```json
{"prompt": "长城h3风扇不转。继电器好的。保险丝好的传感器新的风扇也新的这是为什么。就是继电器缺一个信号线", "response": "用电脑能读数据流吗？水温多少", "history": []}
{"prompt": "95", "response": "上下水管温差怎么样啊？空气是不是都排干净了呢？", "history": [["长城h3风扇不转。继电器好的。保险丝好的传感器新的风扇也新的这是为什么。就是继电器缺一个信号线", "用电脑能读数据流吗？水温多少"]]}
{"prompt": "是的。上下水管都好的", "response": "那就要检查线路了，一般风扇继电器是由电脑控制吸合的，如果电路存在断路，或者电脑坏了的话会出现继电器不吸合的情况！", "history": [["长城h3风扇不转。继电器好的。保险丝好的传感器新的风扇也新的这是为什么。就是继电器缺一个信号线", "用电脑能读数据流吗？水温多少"], ["95", "上下水管温差怎么样啊？空气是不是都排干净了呢？"]]}
```

### Conversation Configuration

For conversation datasets, specify the `history_column` parameter:

```bash
--history_column history
```

The system automatically concatenates conversation history during training. Content exceeding `max_source_length` will be truncated.

Sources: [ptuning/README.md:184-192](), [ptuning/README_en.md:180-188](), [ptuning/train_chat.sh:10]()

## Configuration Parameters

### File Path Configuration

Configure dataset file paths in training scripts:

| Parameter | Description | Required |
|-----------|-------------|----------|
| `train_file` | Path to training dataset | Yes |
| `validation_file` | Path to validation dataset | Optional |
| `test_file` | Path to test dataset | Optional |

### Text Length Parameters

| Parameter | Description | Default | Considerations |
|-----------|-------------|---------|---------------|
| `max_source_length` | Maximum input token length | 64 | Increase for longer prompts |
| `max_target_length` | Maximum output token length | 64 | Increase for longer responses |

### Example Configuration in train_chat.sh

```bash
CUDA_VISIBLE_DEVICES=0 python3 main.py \
    --train_file $CHAT_TRAIN_DATA \
    --validation_file $CHAT_VAL_DATA \
    --prompt_column prompt \
    --response_column response \
    --history_column history \
    --max_source_length 256 \
    --max_target_length 256
```

Sources: [ptuning/train_chat.sh:6-16](), [ptuning/README.md:179-181](), [ptuning/README_en.md:174-176]()

## Data Preparation Workflow

### Training Script Configuration Process

```mermaid
flowchart LR
    subgraph "Script Parameters"
        TRAIN_SH["train.sh / train_chat.sh"]
        ENV_VARS["Environment Variables"]
        CMD_ARGS["Command Line Arguments"]
    end
    
    subgraph "Parameter Mapping"
        TRAIN_FILE_VAR["$CHAT_TRAIN_DATA"]
        VAL_FILE_VAR["$CHAT_VAL_DATA"]
        CHECKPOINT_VAR["$CHECKPOINT_NAME"]
    end
    
    subgraph "main.py Processing"
        ARG_PARSER["Argument Parser"]
        DATASET_LOADER["Dataset Loader"]
        FIELD_MAPPING["Field Mapping Logic"]
    end
    
    subgraph "Data Pipeline"
        JSON_PARSING["JSON Parsing"]
        TEXT_PROCESSING["Text Processing"]
        TOKENIZATION["Tokenization"]
    end
    
    TRAIN_SH --> ENV_VARS
    ENV_VARS --> TRAIN_FILE_VAR
    ENV_VARS --> VAL_FILE_VAR
    ENV_VARS --> CHECKPOINT_VAR
    
    TRAIN_FILE_VAR --> ARG_PARSER
    VAL_FILE_VAR --> ARG_PARSER
    CMD_ARGS --> ARG_PARSER
    
    ARG_PARSER --> DATASET_LOADER
    DATASET_LOADER --> FIELD_MAPPING
    
    FIELD_MAPPING --> JSON_PARSING
    JSON_PARSING --> TEXT_PROCESSING
    TEXT_PROCESSING --> TOKENIZATION
```

### Step-by-Step Data Preparation

1. **Format your data** according to the required JSON structure
2. **Set column mappings** in your training script using `prompt_column` and `response_column`
3. **Configure file paths** by setting `train_file`, `validation_file`, and optionally `test_file`
4. **Adjust length parameters** by modifying `max_source_length` and `max_target_length` as needed
5. **Add history column** for conversation data using `history_column` parameter

### File Organization

```
ptuning/
├── train.sh              # Simple prompt-response training
├── train_chat.sh          # Conversation training
├── main.py               # Training orchestrator
└── your_datasets/
    ├── train.json        # Training data
    ├── validation.json   # Validation data
    └── test.json         # Test data (optional)
```

Sources: [ptuning/train_chat.sh:1-28](), [ptuning/README.md:179-181](), [ptuning/README_en.md:174-176]()

## Data Quality Considerations

### Input Length Management

The system handles input length through truncation based on `max_source_length`. For conversation data, history is automatically concatenated, but content exceeding the limit will be truncated. Consider:

- **Monitor truncation**: Ensure important context isn't lost
- **Adjust parameters**: Increase length limits for complex conversations
- **Balance memory usage**: Longer sequences require more GPU memory

### Data Split Strategy

Organize your data into appropriate splits:

- **Training set**: 80-90% of total data
- **Validation set**: 10-15% for monitoring training progress
- **Test set**: 5-10% for final evaluation (optional)

Sources: [ptuning/README.md:192](), [ptuning/README_en.md:188]()

---

# Page: Deployment of Fine-tuned Models

# Deployment of Fine-tuned Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ptuning/README.md](ptuning/README.md)
- [ptuning/README_en.md](ptuning/README_en.md)
- [ptuning/web_demo.py](ptuning/web_demo.py)
- [ptuning/web_demo.sh](ptuning/web_demo.sh)

</details>



This document covers the deployment and serving of ChatGLM-6B models that have been fine-tuned using P-Tuning v2. It explains how to load fine-tuned checkpoints, integrate them with existing user interfaces, and configure them for production deployment.

For information about the fine-tuning process itself, see [Fine-tuning with P-Tuning v2](#4). For general model deployment without fine-tuning, see [Model Deployment](#3).

## Checkpoint Types and Structure

P-Tuning v2 produces two different types of checkpoints depending on the training configuration:

### New Format Checkpoints (PrefixEncoder Only)
When using P-Tuning v2, only the `PrefixEncoder` parameters are trainable and saved. These checkpoints contain:
- `pytorch_model.bin` - Contains only the prefix encoder weights
- Size: ~2MB (much smaller than full model)
- Requires base model to be loaded separately

### Legacy Format Checkpoints (Full Parameters)
Older training methods or full fine-tuning produce checkpoints containing:
- Complete model state including base ChatGLM-6B parameters
- `PrefixEncoder` weights (if applicable)
- Size: ~12GB+ (full model size)

## Deployment Architecture

```mermaid
graph TD
    subgraph "Checkpoint Loading"
        CHECKPOINT_PATH["checkpoint-3000/"]
        PYTORCH_MODEL["pytorch_model.bin"]
        BASE_MODEL["THUDM/chatglm-6b"]
    end
    
    subgraph "Model Loading Process"
        AUTO_CONFIG["AutoConfig.from_pretrained()"]
        AUTO_MODEL["AutoModel.from_pretrained()"]
        TORCH_LOAD["torch.load()"]
        LOAD_STATE_DICT["load_state_dict()"]
    end
    
    subgraph "Model Components"
        TOKENIZER["AutoTokenizer"]
        BASE_TRANSFORMER["transformer (base)"]
        PREFIX_ENCODER["prefix_encoder"]
        QUANTIZATION["model.quantize()"]
    end
    
    subgraph "Deployment Targets"
        WEB_DEMO["web_demo.py"]
        CLI_DEMO["cli_demo.py"]
        API_SERVICE["api.py"]
        CUSTOM_APP["Custom Applications"]
    end
    
    CHECKPOINT_PATH --> PYTORCH_MODEL
    BASE_MODEL --> AUTO_CONFIG
    AUTO_CONFIG --> AUTO_MODEL
    AUTO_MODEL --> BASE_TRANSFORMER
    
    PYTORCH_MODEL --> TORCH_LOAD
    TORCH_LOAD --> LOAD_STATE_DICT
    LOAD_STATE_DICT --> PREFIX_ENCODER
    
    BASE_TRANSFORMER --> WEB_DEMO
    PREFIX_ENCODER --> WEB_DEMO
    TOKENIZER --> WEB_DEMO
    
    BASE_TRANSFORMER --> CLI_DEMO
    BASE_TRANSFORMER --> API_SERVICE
    BASE_TRANSFORMER --> CUSTOM_APP
    
    QUANTIZATION --> WEB_DEMO
    
    style PYTORCH_MODEL fill:#e1f5fe
    style PREFIX_ENCODER fill:#f3e5f5
    style WEB_DEMO fill:#e8f5e8
```

Sources: [ptuning/README.md:131-178](), [ptuning/web_demo.py:139-161]()

## Loading New Format Checkpoints

For checkpoints containing only `PrefixEncoder` parameters, follow this loading pattern:

### Basic Loading Process

```mermaid
graph TD
    subgraph "Configuration Setup"
        SET_PRE_SEQ_LEN["config.pre_seq_len = 128"]
        SET_PREFIX_PROJ["config.prefix_projection = True"]
    end
    
    subgraph "Model Initialization"
        LOAD_BASE["AutoModel.from_pretrained('THUDM/chatglm-6b')"]
        CREATE_PREFIX["transformer.prefix_encoder"]
    end
    
    subgraph "Checkpoint Loading"
        TORCH_LOAD_CHECKPOINT["torch.load('checkpoint/pytorch_model.bin')"]
        FILTER_KEYS["Filter 'transformer.prefix_encoder.' prefix"]
        LOAD_PREFIX_WEIGHTS["prefix_encoder.load_state_dict()"]
    end
    
    subgraph "Post-Processing"
        QUANTIZE["model.quantize(4)"]
        HALF_CUDA["model.half().cuda()"]
        PREFIX_FLOAT["prefix_encoder.float()"]
        EVAL_MODE["model.eval()"]
    end
    
    SET_PRE_SEQ_LEN --> LOAD_BASE
    SET_PREFIX_PROJ --> LOAD_BASE
    LOAD_BASE --> CREATE_PREFIX
    
    TORCH_LOAD_CHECKPOINT --> FILTER_KEYS
    FILTER_KEYS --> LOAD_PREFIX_WEIGHTS
    LOAD_PREFIX_WEIGHTS --> CREATE_PREFIX
    
    CREATE_PREFIX --> QUANTIZE
    QUANTIZE --> HALF_CUDA
    HALF_CUDA --> PREFIX_FLOAT
    PREFIX_FLOAT --> EVAL_MODE
    
    style LOAD_PREFIX_WEIGHTS fill:#f3e5f5
    style PREFIX_FLOAT fill:#fff3e0
```

The implementation involves these key steps:

1. **Load tokenizer**: [ptuning/README.md:132-138]()
2. **Configure model with prefix settings**: [ptuning/README.md:144]()
3. **Load base model**: [ptuning/README.md:145]()
4. **Load and filter prefix weights**: [ptuning/README.md:146-151]()
5. **Apply optimizations**: [ptuning/README.md:164-171]()

### Key Configuration Parameters

| Parameter | Purpose | Default Value |
|-----------|---------|---------------|
| `pre_seq_len` | Length of soft prompt | 128 |
| `prefix_projection` | Enable prefix projection layer | True |
| `quantization_bit` | Model quantization level | 4 |

Sources: [ptuning/README.md:35](), [ptuning/web_demo.py:136-137]()

## Loading Legacy Checkpoints

For checkpoints containing full model parameters, the loading process is simplified:

The `AutoModel.from_pretrained()` function can directly load the entire checkpoint without additional prefix weight handling. This approach is compatible with:
- Full parameter fine-tuning results
- Older P-Tuning v2 checkpoints that saved complete models
- Standard model deployment workflows

Sources: [ptuning/README.md:155-159]()

## Integration with Web Demo

The P-Tuning web demo ([ptuning/web_demo.py]()) demonstrates production-ready deployment patterns:

### Command Line Arguments

The web demo accepts these deployment arguments via [ptuning/web_demo.sh:1-7]():
- `--model_name_or_path`: Base model path
- `--ptuning_checkpoint`: Path to P-Tuning checkpoint
- `--pre_seq_len`: Prefix sequence length

### Loading Logic

The demo implements conditional loading logic in [ptuning/web_demo.py:139-149]():

1. **Check for P-Tuning checkpoint**: If `ptuning_checkpoint` is provided, load prefix weights
2. **Filter state dict keys**: Remove `transformer.prefix_encoder.` prefix from saved keys
3. **Load into prefix encoder**: Apply filtered weights to the model's prefix encoder
4. **Fallback to base model**: If no checkpoint provided, use base model only

### Model Preparation

After loading, the model undergoes preparation in [ptuning/web_demo.py:151-161]():
- **Quantization**: Optional quantization based on `quantization_bit` parameter
- **Device placement**: Move to CUDA with half precision
- **Prefix encoder handling**: Keep prefix encoder in float precision
- **Evaluation mode**: Set model to evaluation mode

Sources: [ptuning/web_demo.py:119-166](), [ptuning/web_demo.sh:1-8]()

## Deployment Configuration

### Memory Requirements

| Configuration | GPU Memory | Notes |
|---------------|------------|-------|
| INT4 + P-Tuning | 6.7GB | Minimum requirement |
| FP16 + P-Tuning | 13GB | Standard deployment |
| CPU Deployment | 32GB RAM | Slower inference |

### Precision Handling

The deployment requires careful precision management:
- **Base model**: Half precision (FP16) or quantized (INT4/INT8)
- **Prefix encoder**: Full precision (Float32) for stability
- **Quantization compatibility**: P-Tuning works with quantized base models

### Production Considerations

For production deployment:
1. **Checkpoint validation**: Verify `pre_seq_len` matches training configuration
2. **Path management**: Use absolute paths for model and checkpoint locations
3. **Error handling**: Implement fallback loading strategies
4. **Resource monitoring**: Monitor GPU memory usage during inference

Sources: [ptuning/README.md:37](), [ptuning/README.md:153](), [ptuning/web_demo.py:155-158]()

## Usage Examples

### Direct Model Loading

```python
# Example pattern from README
tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True)
config = AutoConfig.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True, pre_seq_len=128)
model = AutoModel.from_pretrained("THUDM/chatglm-6b", config=config, trust_remote_code=True)

# Load P-Tuning weights
prefix_state_dict = torch.load(os.path.join(CHECKPOINT_PATH, "pytorch_model.bin"))
new_prefix_state_dict = {}
for k, v in prefix_state_dict.items():
    if k.startswith("transformer.prefix_encoder."):
        new_prefix_state_dict[k[len("transformer.prefix_encoder."):]] = v
model.transformer.prefix_encoder.load_state_dict(new_prefix_state_dict)
```

### Inference Usage

After loading, the model supports the standard ChatGLM interface:
- `model.chat()` for single-turn interaction
- `model.stream_chat()` for streaming responses
- Conversation history management

Sources: [ptuning/README.md:170-171](), [ptuning/web_demo.py:77-78]()

---

# Page: Ecosystem and Community

# Ecosystem and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PROJECT.md](PROJECT.md)
- [resources/WECHAT.md](resources/WECHAT.md)
- [resources/wechat.jpg](resources/wechat.jpg)

</details>



This document provides an overview of the broader ChatGLM-6B ecosystem, including third-party projects, community resources, and integration patterns. It covers acceleration projects, application frameworks, fine-tuning extensions, and community support channels that extend the functionality and reach of the core ChatGLM-6B model.

For information about the core model capabilities and usage, see [Overview](#1). For details about the built-in fine-tuning system, see [Fine-tuning with P-Tuning v2](#4).

## Ecosystem Overview

The ChatGLM-6B ecosystem consists of multiple layers of projects and integrations that extend the core model's capabilities across different use cases and hardware configurations.

### Ecosystem Architecture

```mermaid
graph TB
    subgraph "Core ChatGLM"
        BASE["ChatGLM-6B<br/>THUDM/chatglm-6b"]
        VARIANTS["Model Variants<br/>ChatGLM2-6B<br/>VisualGLM-6B"]
    end
    
    subgraph "Acceleration Projects"
        LYRA["lyraChatGLM<br/>9000+ tokens/s"]
        MNN["ChatGLM-MNN<br/>C++ MNN inference"]
        JITTOR["JittorLLMs<br/>3GB VRAM support"]
        INFER["InferLLM<br/>C++ lightweight"]
        SAT["SwissArmyTransformer<br/>Unified framework"]
    end
    
    subgraph "Application Frameworks"
        LANGCHAIN["langchain-ChatGLM<br/>Knowledge base Q&A"]
        CHINESE_LC["Chinese-LangChain<br/>Localized features"]
        ACADEMIC["chatgpt_academic<br/>Academic toolkit"]
        WENDA["闻达<br/>ChatPDF-like platform"]
        OPENAI_API["ChatGLM-OpenAI-API<br/>OpenAI compatibility"]
    end
    
    subgraph "Fine-tuning Extensions"
        INSTRUCT["InstructGLM<br/>Instruction learning"]
        EFFICIENT["ChatGLM-Efficient-Tuning<br/>RLHF + LoRA"]
        GENERAL_FT["ChatGLM-Finetuning<br/>Multiple techniques"]
        SIMPLE_LORA["ChatGLM-Tuning<br/>LoRA-based"]
    end
    
    subgraph "Web Interfaces & Tools"
        WEB_DEMO["ChatGLM-web<br/>FastAPI + Vue3"]
        CHUANHU["Chuanhu Chat<br/>Multi-model UI"]
        BOT["glm-bot<br/>Koishi integration"]
        ENGINEERING["ChatGLM-6B-Engineering<br/>Web search + SD"]
    end
    
    BASE --> LYRA
    BASE --> MNN
    BASE --> JITTOR
    BASE --> INFER
    BASE --> SAT
    BASE --> LANGCHAIN
    BASE --> CHINESE_LC
    BASE --> ACADEMIC
    BASE --> WENDA
    BASE --> OPENAI_API
    BASE --> INSTRUCT
    BASE --> EFFICIENT
    BASE --> GENERAL_FT
    BASE --> SIMPLE_LORA
    BASE --> WEB_DEMO
    BASE --> CHUANHU
    BASE --> BOT
    BASE --> ENGINEERING
    
    VARIANTS --> ACADEMIC
    VARIANTS --> WEB_DEMO
```

**Sources:** [PROJECT.md:1-38]()

## Acceleration and Optimization Projects

Several third-party projects focus on accelerating ChatGLM-6B inference or providing alternative implementations for resource-constrained environments.

### Performance Optimization Projects

| Project | Technology | Key Features | Memory Requirements |
|---------|------------|--------------|-------------------|
| `lyraChatGLM` | GPU acceleration | 9000+ tokens/s inference speed | Standard GPU |
| `ChatGLM-MNN` | MNN C++ framework | Auto GPU/CPU task allocation | Flexible memory |
| `JittorLLMs` | Jittor framework | FP16 on 3GB VRAM, CPU fallback | 3GB VRAM minimum |
| `InferLLM` | Lightweight C++ | ARM/x86 support, mobile deployment | 4GB RAM |
| `SwissArmyTransformer` | Unified framework | P-tuning integration, SAT ecosystem | Variable |

### Technical Integration Patterns

```mermaid
graph LR
    subgraph "Original ChatGLM Stack"
        PYTORCH["PyTorch Model<br/>AutoModel.from_pretrained"]
        TOKENIZER["AutoTokenizer<br/>from_pretrained"]
        CUDA["CUDA Runtime<br/>.cuda()"]
    end
    
    subgraph "Acceleration Layers"
        MNN_ENGINE["MNN Engine<br/>C++ inference"]
        JITTOR_ENGINE["Jittor Backend<br/>JittorLLMs framework"]
        LYRA_OPT["Lyra Optimization<br/>TMElyralab/lyraChatGLM"]
        INFER_ENGINE["InferLLM Engine<br/>MegEngine backend"]
    end
    
    subgraph "Hardware Targets"
        GPU_ACCEL["GPU Acceleration<br/>CUDA/OpenCL"]
        CPU_ONLY["CPU-only Deployment<br/>ARM/x86"]
        MOBILE["Mobile Platforms<br/>Android/iOS"]
        HYBRID["Hybrid GPU/CPU<br/>Memory-aware"]
    end
    
    PYTORCH --> MNN_ENGINE
    PYTORCH --> JITTOR_ENGINE
    PYTORCH --> LYRA_OPT
    PYTORCH --> INFER_ENGINE
    
    MNN_ENGINE --> HYBRID
    JITTOR_ENGINE --> GPU_ACCEL
    LYRA_OPT --> GPU_ACCEL
    INFER_ENGINE --> CPU_ONLY
    INFER_ENGINE --> MOBILE
```

**Sources:** [PROJECT.md:3-8]()

## Application Frameworks and Integrations

The ecosystem includes numerous application frameworks that integrate ChatGLM-6B into larger systems for specific use cases.

### Knowledge Base and RAG Applications

Several projects implement Retrieval-Augmented Generation (RAG) patterns using ChatGLM-6B:

- **`langchain-ChatGLM`**: Implements extensible knowledge base Q&A using the LangChain framework
- **`Chinese-LangChain`**: Provides localized Chinese language support with web search and incremental knowledge updates
- **`闻达` (Wenda)**: Creates ChatPDF-like functionality for document analysis
- **`bibliothecarius`**: Offers rapid service construction for local data and AI model integration

### Web Interfaces and Platforms

Multiple projects provide enhanced web interfaces beyond the built-in demos:

- **`ChatGLM-web`**: FastAPI + Vue3 implementation with streaming output and parameter adjustment
- **`Chuanhu Chat`**: Multi-model interface supporting various LLMs including ChatGLM-6B
- **`ChatGLM-6B-Engineering`**: Integration with web crawling and Stable Diffusion for image generation

### API Compatibility Projects

- **`ChatGLM-OpenAI-API`**: Wraps ChatGLM-6B in OpenAI-compatible API format, enabling integration with OpenAI ecosystem tools
- **`glm-bot`**: Integrates ChatGLM into Koishi framework for multi-platform chat deployment

**Sources:** [PROJECT.md:12-23]()

## Fine-tuning and Training Extensions

The ecosystem includes several projects that extend the fine-tuning capabilities beyond the built-in P-Tuning v2 implementation.

### Advanced Fine-tuning Frameworks

| Project | Techniques | Datasets | Key Features |
|---------|------------|----------|--------------|
| `InstructGLM` | LoRA, Instruction Learning | Alpaca, Belle | Multi-language instruction data |
| `ChatGLM-Efficient-Tuning` | LoRA, RLHF, P-Tuning | 10+ instruction datasets | 4/8-bit quantization |
| `ChatGLM-Finetuning` | Freeze, LoRA, P-Tuning | Custom tasks | Comparative evaluation |
| `ChatGLM-Tuning` | LoRA-focused | Custom | Simplified LoRA implementation |

### Training Method Comparison

```mermaid
graph TD
    subgraph "Base Model"
        CHATGLM["ChatGLM-6B<br/>6B parameters"]
    end
    
    subgraph "Built-in Methods"
        PTUNING["P-Tuning v2<br/>ptuning/ directory"]
        FULL_FT["Full Fine-tuning<br/>All parameters"]
    end
    
    subgraph "Third-party Extensions"
        LORA["LoRA Methods<br/>InstructGLM, ChatGLM-Tuning"]
        RLHF["RLHF Training<br/>ChatGLM-Efficient-Tuning"]
        FREEZE["Freeze Methods<br/>ChatGLM-Finetuning"]
        QUANT_TRAIN["Quantized Training<br/>4-bit, 8-bit"]
    end
    
    subgraph "Training Outcomes"
        INSTRUCT_MODEL["Instruction-following<br/>Enhanced capability"]
        TASK_SPECIFIC["Task-specific<br/>Domain adaptation"]
        EFFICIENT_MODEL["Memory-efficient<br/>LoRA weights"]
    end
    
    CHATGLM --> PTUNING
    CHATGLM --> FULL_FT
    CHATGLM --> LORA
    CHATGLM --> RLHF
    CHATGLM --> FREEZE
    
    PTUNING --> TASK_SPECIFIC
    LORA --> EFFICIENT_MODEL
    RLHF --> INSTRUCT_MODEL
    FREEZE --> TASK_SPECIFIC
    QUANT_TRAIN --> EFFICIENT_MODEL
```

**Sources:** [PROJECT.md:25-29]()

## Community Resources and Support

The ChatGLM-6B community provides multiple channels for support, collaboration, and knowledge sharing.

### Communication Channels

The primary community communication occurs through:

- **WeChat Groups**: Official "ChatGLM交流群" (ChatGLM Discussion Group) accessible via QR code
- **GitHub Issues**: Bug reports, feature requests, and technical discussions
- **Pull Requests**: Community contributions to extend functionality

### Documentation and Learning Resources

Community-contributed documentation includes:

- **Windows Deployment Guide**: Specialized documentation for Windows environment setup
- **Docker Container Tutorials**: Deep learning container configurations for ChatGLM-6B deployment
- **Integration Examples**: Code examples and deployment patterns from third-party projects

### Contributing to the Ecosystem

The project encourages community contributions through:

1. **Third-party Project Listings**: Adding new projects to `PROJECT.md` via Pull Requests
2. **Badcase Feedback**: Contributing training data to improve model performance
3. **Documentation Improvements**: Enhancing guides and tutorials

**Sources:** [PROJECT.md:32-36](), [resources/WECHAT.md:1-8]()

## Integration Patterns

Third-party projects typically integrate with ChatGLM-6B through several common patterns:

### Model Loading Patterns

```mermaid
graph TB
    subgraph "Standard Integration"
        HF_LOAD["AutoModel.from_pretrained<br/>THUDM/chatglm-6b"]
        TOKENIZER_LOAD["AutoTokenizer.from_pretrained<br/>THUDM/chatglm-6b"]
    end
    
    subgraph "Acceleration Wrappers"
        MNN_WRAPPER["MNN Model Wrapper<br/>ChatGLM-MNN conversion"]
        JITTOR_WRAPPER["Jittor Model Wrapper<br/>JittorLLMs backend"]
        LYRA_WRAPPER["Lyra Optimization<br/>Performance enhancement"]
    end
    
    subgraph "API Abstractions"
        OPENAI_WRAPPER["OpenAI API Format<br/>ChatGLM-OpenAI-API"]
        LANGCHAIN_WRAPPER["LangChain Integration<br/>LLM interface"]
        FASTAPI_WRAPPER["FastAPI Service<br/>HTTP endpoints"]
    end
    
    HF_LOAD --> MNN_WRAPPER
    HF_LOAD --> JITTOR_WRAPPER
    HF_LOAD --> LYRA_WRAPPER
    HF_LOAD --> OPENAI_WRAPPER
    HF_LOAD --> LANGCHAIN_WRAPPER
    HF_LOAD --> FASTAPI_WRAPPER
    
    TOKENIZER_LOAD --> MNN_WRAPPER
    TOKENIZER_LOAD --> JITTOR_WRAPPER
    TOKENIZER_LOAD --> OPENAI_WRAPPER
```

### Application Architecture Patterns

Most application frameworks follow common architectural patterns:

1. **RAG Pattern**: Knowledge base + retrieval + ChatGLM generation
2. **API Gateway Pattern**: ChatGLM wrapped in standardized API interfaces
3. **Multi-Modal Pattern**: ChatGLM + additional modalities (vision, web search)
4. **Platform Integration Pattern**: ChatGLM embedded in existing platforms

**Sources:** [PROJECT.md:1-38]()

The ecosystem demonstrates the flexibility and extensibility of ChatGLM-6B, with projects spanning from low-level optimization to high-level application frameworks, enabling deployment across diverse hardware configurations and use cases.

---

# Page: Third-party Integrations

# Third-party Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PROJECT.md](PROJECT.md)

</details>



This document provides a comprehensive overview of third-party projects, frameworks, and tools that extend, optimize, or integrate with ChatGLM-6B. These community-developed solutions address various aspects including performance acceleration, application development, fine-tuning enhancements, and deployment optimizations.

For information about the core ChatGLM-6B system architecture, see [Overview](#1). For details about official fine-tuning capabilities, see [Fine-tuning with P-Tuning v2](#4).

## Integration Ecosystem Overview

The ChatGLM-6B ecosystem has grown to include numerous third-party projects that can be categorized into four main areas: performance acceleration, application frameworks, fine-tuning extensions, and development tools. These integrations leverage the open-source nature of ChatGLM-6B to provide specialized functionality and optimizations.

### Integration Categories

```mermaid
graph TB
    subgraph "Core ChatGLM-6B"
        CORE["ChatGLM-6B Base Model"]
        API_CORE["model.chat() / model.stream_chat()"]
        PRETRAINED["THUDM/chatglm-6b"]
    end
    
    subgraph "Performance Acceleration"
        LYRA["lyraChatGLM<br/>9000+ tokens/s"]
        MNN["ChatGLM-MNN<br/>C++ + GPU/CPU auto-allocation"]
        JITTOR["JittorLLMs<br/>3GB VRAM minimum"]
        INFER["InferLLM<br/>Mobile + x86/ARM"]
        SAT["SwissArmyTransformer<br/>Unified framework"]
    end
    
    subgraph "Application Frameworks"
        LANGCHAIN_GLM["langchain-ChatGLM<br/>Knowledge base Q&A"]
        CHINESE_LC["Chinese-LangChain<br/>Localized features"]
        ACADEMIC["chatgpt_academic<br/>Academic toolbox"]
        WENDA["闻达<br/>ChatPDF platform"]
        CHUANHU["Chuanhu Chat<br/>Multi-LLM UI"]
    end
    
    subgraph "API & Integration Tools"
        OPENAI_API["ChatGLM-OpenAI-API<br/>OpenAI compatibility"]
        GLM_BOT["glm-bot<br/>Koishi chat platforms"]
        BIBLIOTHECARIUS["bibliothecarius<br/>Local data integration"]
        CHATSQL["ChatSQL<br/>NL2SQL conversion"]
    end
    
    subgraph "Fine-tuning Extensions"
        INSTRUCT["InstructGLM<br/>Instruction learning + LoRA"]
        EFFICIENT["ChatGLM-Efficient-Tuning<br/>RLHF + quantization"]
        FINETUNING["ChatGLM-Finetuning<br/>Multiple techniques"]
        TUNING["ChatGLM-Tuning<br/>LoRA specialization"]
    end
    
    CORE --> LYRA
    CORE --> MNN
    CORE --> JITTOR
    CORE --> INFER
    CORE --> SAT
    
    API_CORE --> LANGCHAIN_GLM
    API_CORE --> CHINESE_LC
    API_CORE --> ACADEMIC
    API_CORE --> WENDA
    
    CORE --> OPENAI_API
    CORE --> GLM_BOT
    CORE --> BIBLIOTHECARIUS
    CORE --> CHATSQL
    
    PRETRAINED --> INSTRUCT
    PRETRAINED --> EFFICIENT
    PRETRAINED --> FINETUNING
    PRETRAINED --> TUNING
```

**Sources:** [PROJECT.md:1-38]()

## Performance Acceleration Projects

Third-party acceleration projects focus on optimizing ChatGLM-6B inference speed, memory usage, and deployment flexibility across different hardware configurations.

### High-Performance Inference Engines

| Project | Language | Key Feature | Performance Gain |
|---------|----------|-------------|------------------|
| lyraChatGLM | Python/CUDA | Inference acceleration | 9000+ tokens/s |
| ChatGLM-MNN | C++ | GPU/CPU auto-allocation | Memory-adaptive |
| JittorLLMs | Python/Jittor | Low VRAM deployment | 3GB minimum |
| InferLLM | C++ | Mobile optimization | 4GB RAM total |

### Technical Implementation Patterns

```mermaid
graph LR
    subgraph "Original ChatGLM-6B"
        PYTORCH["PyTorch Model<br/>AutoModel.from_pretrained()"]
        TOKENIZER["AutoTokenizer<br/>encode/decode"]
        STREAM["model.stream_chat()"]
    end
    
    subgraph "Acceleration Approaches"
        OPERATOR["Operator Optimization<br/>lyraChatGLM"]
        FRAMEWORK["Framework Replacement<br/>MNN, Jittor"]
        NATIVE["Native Implementation<br/>InferLLM C++"]
        UNIFIED["Unified Framework<br/>SwissArmyTransformer"]
    end
    
    subgraph "Deployment Targets"
        HIGH_PERF["High-Performance<br/>9000+ tokens/s"]
        LOW_MEM["Low Memory<br/>3-4GB total"]
        MOBILE["Mobile Devices<br/>ARM processors"]
        CROSS_PLATFORM["Cross-Platform<br/>Linux/Windows/Mac"]
    end
    
    PYTORCH --> OPERATOR
    PYTORCH --> FRAMEWORK
    PYTORCH --> NATIVE
    PYTORCH --> UNIFIED
    
    OPERATOR --> HIGH_PERF
    FRAMEWORK --> LOW_MEM
    NATIVE --> MOBILE
    UNIFIED --> CROSS_PLATFORM
```

**Sources:** [PROJECT.md:3-8]()

### SwissArmyTransformer Integration

The SwissArmyTransformer (SAT) framework provides a unified programming interface for ChatGLM-6B, enabling P-tuning fine-tuning within the SAT ecosystem. This integration maintains compatibility with the original model while providing additional optimization and training capabilities.

**Sources:** [PROJECT.md:5]()

## Application Frameworks and Platforms

Community-developed application frameworks extend ChatGLM-6B functionality for specific use cases, particularly knowledge base integration, document processing, and conversational AI platforms.

### Knowledge Base and Document Processing

| Framework | Primary Use Case | Integration Method | Key Features |
|-----------|------------------|-------------------|--------------|
| langchain-ChatGLM | Knowledge base Q&A | LangChain integration | Scalable knowledge retrieval |
| Chinese-LangChain | Localized AI applications | Chinese-optimized LangChain | Web search, incremental updates |
| 闻达 (wenda) | Document chat platform | ChatPDF-like functionality | Large language model orchestration |
| ChatSQL | Database querying | NL2SQL + SBERT | Direct database connection |

### Platform Integration Architecture

```mermaid
graph TD
    subgraph "ChatGLM-6B Core"
        MODEL_API["model.chat()<br/>model.stream_chat()"]
        TOKENIZER_API["tokenizer.encode()<br/>tokenizer.decode()"]
    end
    
    subgraph "LangChain Ecosystem"
        LANGCHAIN_BASE["langchain-ChatGLM"]
        CHINESE_LANG["Chinese-LangChain"]
        COMPONENTS["LLM, VectorStore, Chain"]
    end
    
    subgraph "Knowledge Processing"
        VECTORDB["Vector Database<br/>Embeddings storage"]
        RETRIEVAL["Document Retrieval<br/>Similarity search"]
        CONTEXT["Context Assembly<br/>Prompt engineering"]
    end
    
    subgraph "Specialized Applications"
        WENDA_PLATFORM["闻达 Platform<br/>Multi-model support"]
        ACADEMIC_TOOLS["chatgpt_academic<br/>Writing & coding tools"]
        SQL_ENGINE["ChatSQL<br/>NL2SQL + execution"]
    end
    
    MODEL_API --> LANGCHAIN_BASE
    MODEL_API --> CHINESE_LANG
    MODEL_API --> WENDA_PLATFORM
    MODEL_API --> ACADEMIC_TOOLS
    MODEL_API --> SQL_ENGINE
    
    LANGCHAIN_BASE --> COMPONENTS
    CHINESE_LANG --> COMPONENTS
    COMPONENTS --> VECTORDB
    COMPONENTS --> RETRIEVAL
    RETRIEVAL --> CONTEXT
    CONTEXT --> MODEL_API
```

**Sources:** [PROJECT.md:12-23]()

### Multi-Platform Chat Interfaces

Several projects provide enhanced user interfaces and multi-platform deployment capabilities:

- **Chuanhu Chat**: Unified interface supporting multiple LLMs including ChatGLM-6B
- **ChatGLM-web**: FastAPI and Vue3 implementation with streaming output and parameter adjustment
- **glm-bot**: Koishi integration enabling ChatGLM deployment across various chat platforms

**Sources:** [PROJECT.md:15,19-20]()

## API Integration and Compatibility Tools

Third-party projects provide standardized API interfaces and integration tools to connect ChatGLM-6B with existing ecosystems and development workflows.

### OpenAI API Compatibility

The `ChatGLM-OpenAI-API` project wraps ChatGLM-6B with OpenAI-compatible endpoints, enabling integration with OpenAI ecosystem tools through ngrok or cloudflare tunneling.

```mermaid
graph LR
    subgraph "ChatGLM-6B Instance"
        GLM_MODEL["ChatGLM-6B Model"]
        GLM_API["model.chat() method"]
    end
    
    subgraph "OpenAI Wrapper"
        WRAPPER["ChatGLM-OpenAI-API"]
        ENDPOINTS["/v1/chat/completions<br/>/v1/models"]
        TUNNEL["ngrok/cloudflare<br/>External access"]
    end
    
    subgraph "OpenAI Ecosystem"
        CLIENTS["OpenAI SDK clients"]
        TOOLS["Third-party tools<br/>expecting OpenAI API"]
        INTEGRATIONS["Existing integrations"]
    end
    
    GLM_MODEL --> GLM_API
    GLM_API --> WRAPPER
    WRAPPER --> ENDPOINTS
    ENDPOINTS --> TUNNEL
    TUNNEL --> CLIENTS
    CLIENTS --> TOOLS
    TOOLS --> INTEGRATIONS
```

**Sources:** [PROJECT.md:22]()

## Fine-tuning and Training Extensions

Community projects extend the official P-tuning v2 capabilities with additional fine-tuning approaches, dataset integration, and training optimizations.

### Enhanced Fine-tuning Frameworks

| Project | Fine-tuning Methods | Special Features | Dataset Support |
|---------|-------------------|------------------|-----------------|
| InstructGLM | LoRA + Instruction learning | Alpaca/Belle weights | Chinese/English instructions |
| ChatGLM-Efficient-Tuning | RLHF + Supervised FT + LoRA | 4/8-bit quantization | 10+ instruction datasets |
| ChatGLM-Finetuning | Freeze, LoRA, P-tuning | Technique comparison | Task-specific datasets |
| ChatGLM-Tuning | LoRA specialization | Simple LoRA implementation | Custom data formats |

### Training Pipeline Comparison

```mermaid
graph TB
    subgraph "Official P-Tuning v2"
        OFFICIAL_DATA["AdvertiseGen Dataset<br/>train.json, dev.json"]
        OFFICIAL_TRAIN["main.py<br/>Seq2SeqTrainer"]
        OFFICIAL_OUTPUT["PrefixEncoder weights<br/>pytorch_model.bin"]
    end
    
    subgraph "InstructGLM Extension"
        INSTRUCT_DATA["Alpaca + Belle<br/>Chinese/English instructions"]
        INSTRUCT_TRAIN["LoRA + P-tuning<br/>Instruction learning"]
        INSTRUCT_OUTPUT["LoRA weights<br/>adapter_model.bin"]
    end
    
    subgraph "Efficient-Tuning Extension"
        EFFICIENT_DATA["10+ instruction datasets<br/>Quantized training"]
        EFFICIENT_TRAIN["RLHF pipeline<br/>4/8-bit optimization"]
        EFFICIENT_OUTPUT["Merged weights<br/>Fast deployment"]
    end
    
    subgraph "Comparison Framework"
        COMPARE_DATA["Task-specific datasets"]
        COMPARE_TRAIN["Freeze vs LoRA vs P-tuning"]
        COMPARE_OUTPUT["Performance metrics<br/>Technique evaluation"]
    end
    
    OFFICIAL_DATA --> OFFICIAL_TRAIN
    OFFICIAL_TRAIN --> OFFICIAL_OUTPUT
    
    INSTRUCT_DATA --> INSTRUCT_TRAIN
    INSTRUCT_TRAIN --> INSTRUCT_OUTPUT
    
    EFFICIENT_DATA --> EFFICIENT_TRAIN
    EFFICIENT_TRAIN --> EFFICIENT_OUTPUT
    
    COMPARE_DATA --> COMPARE_TRAIN
    COMPARE_TRAIN --> COMPARE_OUTPUT
```

**Sources:** [PROJECT.md:25-29]()

### RLHF and Advanced Training

The `ChatGLM-Efficient-Tuning` project implements complete RLHF (Reinforcement Learning from Human Feedback) training pipelines, extending beyond the official P-tuning v2 approach to include:

- Supervised fine-tuning with multiple instruction datasets
- Reward model training
- PPO (Proximal Policy Optimization) training
- Model weight merging and quantization support

**Sources:** [PROJECT.md:27]()

## Development Tools and Documentation

The community has contributed deployment guides, development tools, and platform-specific documentation to support ChatGLM-6B adoption across different environments.

### Platform-Specific Deployment

| Resource | Platform | Focus Area | Contribution Type |
|----------|----------|------------|-------------------|
| Windows deployment | Windows | Installation guide | Official documentation |
| Docker containers | Linux/Docker | Containerized deployment | Community tutorial |
| ChatGLM-6B-Engineering | Web integration | Stable Diffusion + web crawling | Application example |

### Integration Patterns

Community projects demonstrate several common integration patterns:

1. **Model Wrapper Pattern**: Projects like `ChatGLM-OpenAI-API` wrap the core model with standardized interfaces
2. **Framework Extension Pattern**: LangChain integrations extend existing AI frameworks
3. **Performance Optimization Pattern**: Acceleration projects replace or optimize core inference components
4. **Application Template Pattern**: Projects like `ChatGLM-web` provide complete application templates

**Sources:** [PROJECT.md:32-36]()

## Integration Guidelines and Contribution

The ChatGLM-6B project encourages community contributions to the third-party ecosystem. New integrations should follow the established categorization:

- **Acceleration/Reimplementation**: Performance optimization and alternative implementations
- **Application Development**: Frameworks and platforms building on ChatGLM-6B
- **Fine-tuning Extensions**: Training methodologies and dataset integration
- **Documentation/Tutorials**: Platform-specific guides and educational resources

Contributors can submit projects via Pull Request to the main repository's `PROJECT.md` file following the established format and categorization structure.

**Sources:** [PROJECT.md:36-38]()

---

# Page: Community Resources and Support

# Community Resources and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [resources/WECHAT.md](resources/WECHAT.md)
- [resources/wechat.jpg](resources/wechat.jpg)

</details>



This document covers the communication channels, support mechanisms, and community engagement options available for ChatGLM-6B users and developers. It provides guidance on how to get help, report issues, and participate in community discussions.

For information about third-party projects and integrations, see [Third-party Integrations](#5.1). For details about contributing model improvements through badcase feedback, see [Model Improvement and Feedback](#5.3).

## Communication Channels

The ChatGLM-6B project provides multiple channels for community interaction and support, ranging from real-time chat groups to structured issue tracking.

### WeChat Community Group

The primary real-time communication channel is through WeChat, which serves the Chinese-speaking community that forms the core user base of ChatGLM-6B.

```mermaid
graph TD
    WECHAT_QR[WeChat QR Code<br/>"resources/wechat.jpg"]
    PUBLIC_ACCOUNT["公众号<br/>Official Account"]
    CHAT_GROUP["ChatGLM交流群<br/>Discussion Group"]
    
    WECHAT_QR --> PUBLIC_ACCOUNT
    PUBLIC_ACCOUNT --> CHAT_GROUP
    
    subgraph "Community Activities"
        DISCUSSIONS["Real-time Discussions"]
        HELP_REQUESTS["Help Requests"]
        ANNOUNCEMENTS["Project Announcements"]
        EXPERIENCE_SHARING["Experience Sharing"]
    end
    
    CHAT_GROUP --> DISCUSSIONS
    CHAT_GROUP --> HELP_REQUESTS
    CHAT_GROUP --> ANNOUNCEMENTS
    CHAT_GROUP --> EXPERIENCE_SHARING
```

The WeChat group provides immediate community support and is particularly useful for:
- Quick questions about model usage
- Sharing deployment experiences
- Discussing fine-tuning results
- Getting real-time help from other users

Sources: [resources/WECHAT.md:1-8]()

### GitHub Communication

GitHub serves as the primary platform for technical discussions, issue tracking, and development coordination.

| Communication Type | Channel | Purpose |
|-------------------|---------|---------|
| Bug Reports | GitHub Issues | Structured problem reporting |
| Feature Requests | GitHub Issues | New functionality proposals |
| Technical Discussions | GitHub Discussions | In-depth technical conversations |
| Code Contributions | Pull Requests | Code changes and improvements |
| Documentation | Wiki/README | Project documentation |

## Getting Help and Support

### Issue Reporting Process

The project uses structured GitHub issue templates to ensure consistent and actionable bug reports and help requests.

```mermaid
graph TD
    USER_ISSUE["User Encounters Issue"]
    SEARCH_EXISTING["Search Existing Issues<br/>Required Step"]
    CREATE_ISSUE["Create New Issue"]
    
    BUG_TEMPLATE["bug_report.yaml<br/>Template"]
    
    subgraph "Required Information"
        CURRENT_BEHAVIOR["Current Behavior<br/>Description + Screenshots"]
        EXPECTED_BEHAVIOR["Expected Behavior<br/>What should happen"]
        REPRODUCTION_STEPS["Steps To Reproduce<br/>1. Environment<br/>2. Config<br/>3. Commands<br/>4. Error"]
        ENVIRONMENT_INFO["Environment Details<br/>OS, Python, Transformers,<br/>PyTorch, CUDA Support"]
    end
    
    ADDITIONAL_CONTEXT["Additional Context<br/>Links, References"]
    
    USER_ISSUE --> SEARCH_EXISTING
    SEARCH_EXISTING --> CREATE_ISSUE
    CREATE_ISSUE --> BUG_TEMPLATE
    
    BUG_TEMPLATE --> CURRENT_BEHAVIOR
    BUG_TEMPLATE --> EXPECTED_BEHAVIOR
    BUG_TEMPLATE --> REPRODUCTION_STEPS
    BUG_TEMPLATE --> ENVIRONMENT_INFO
    BUG_TEMPLATE --> ADDITIONAL_CONTEXT
```

### Required Environment Information

When reporting issues, users must provide specific environment details to enable effective troubleshooting:

```yaml
Environment:
  - OS: Ubuntu 20.04
  - Python: 3.8
  - Transformers: 4.26.1
  - PyTorch: 1.12
  - CUDA Support: python -c "import torch; print(torch.cuda.is_available())"
```

This standardized format helps maintainers quickly identify environment-specific issues and provide targeted solutions.

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:41-53]()

## Issue Template Structure

The bug report template implements a comprehensive validation system to ensure quality issue submissions.

### Template Components

| Field | Type | Required | Purpose |
|-------|------|----------|---------|
| `Is there an existing issue?` | Checkbox | Yes | Prevents duplicate issues |
| `Current Behavior` | Textarea | Yes | Problem description with screenshots |
| `Expected Behavior` | Textarea | No | Desired outcome |
| `Steps To Reproduce` | Textarea | Yes | Reproducible test case |
| `Environment` | Textarea | Yes | System configuration |
| `Anything else?` | Textarea | No | Additional context |

### Validation Requirements

The template enforces several validation rules through the GitHub issue system:

- **Duplicate Check**: Users must confirm they have searched existing issues [.github/ISSUE_TEMPLATE/bug_report.yaml:6-12]()
- **Required Fields**: Current behavior and reproduction steps are mandatory [.github/ISSUE_TEMPLATE/bug_report.yaml:19-37]()
- **Environment Standards**: Structured environment information using predefined format [.github/ISSUE_TEMPLATE/bug_report.yaml:41-56]()

```mermaid
graph LR
    SUBMISSION["Issue Submission"]
    
    subgraph "Validation Checks"
        DUPLICATE_CHECK["Existing Issue Search<br/>required: true"]
        BEHAVIOR_DESC["Current Behavior<br/>required: true"]
        REPRO_STEPS["Reproduction Steps<br/>required: true"]
        ENV_INFO["Environment Info<br/>required: true"]
    end
    
    OPTIONAL_FIELDS["Optional Fields<br/>Expected Behavior<br/>Additional Context"]
    
    ISSUE_CREATED["Valid Issue Created"]
    
    SUBMISSION --> DUPLICATE_CHECK
    SUBMISSION --> BEHAVIOR_DESC
    SUBMISSION --> REPRO_STEPS
    SUBMISSION --> ENV_INFO
    SUBMISSION --> OPTIONAL_FIELDS
    
    DUPLICATE_CHECK --> ISSUE_CREATED
    BEHAVIOR_DESC --> ISSUE_CREATED
    REPRO_STEPS --> ISSUE_CREATED
    ENV_INFO --> ISSUE_CREATED
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:1-64]()

## Best Practices for Community Engagement

### Getting Effective Help

1. **Search First**: Always check existing issues and discussions before creating new ones
2. **Provide Context**: Include relevant code snippets, error messages, and environment details
3. **Be Specific**: Describe exact steps to reproduce issues
4. **Use Screenshots**: Visual aids help communicate UI-related problems
5. **Follow Templates**: Use the provided issue templates for consistent reporting

### Contributing to Discussions

1. **Share Solutions**: Help other community members by sharing working configurations
2. **Document Workarounds**: Post temporary solutions while waiting for official fixes
3. **Provide Feedback**: Share experiences with different deployment scenarios
4. **Report Success Stories**: Document successful fine-tuning and deployment cases

## Support Response Expectations

| Issue Type | Expected Response Time | Resolution Channel |
|------------|----------------------|-------------------|
| Critical Bugs | 1-3 days | GitHub Issues |
| Feature Requests | 1-2 weeks | GitHub Discussions |
| General Questions | Same day | WeChat Group |
| Documentation Issues | 3-7 days | GitHub Issues |
| Third-party Integration | Community-driven | WeChat/GitHub |

The maintainers prioritize issues based on:
- Severity and impact on users
- Reproducibility and clarity of the report
- Availability of proposed solutions
- Community interest and upvotes

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:1-64](), [resources/WECHAT.md:1-8]()

---

# Page: Model Improvement and Feedback

# Model Improvement and Feedback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [improve/README.md](improve/README.md)
- [improve/data_sample.jsonl](improve/data_sample.jsonl)

</details>



This document covers the ChatGLM-6B Badcase Feedback Program, a community-driven initiative designed to continuously improve model performance through user-submitted corrections and examples. The system allows users to identify problematic model outputs and provide corrected responses, which are then integrated into the training pipeline to enhance model capabilities.

For information about fine-tuning techniques, see [P-Tuning v2](#4). For community resources and support channels, see [Community Resources and Support](#5.2).

## System Overview

The ChatGLM-6B Badcase Feedback Program addresses common limitations in conversational AI models, including misunderstanding complex instructions, lack of domain knowledge, factual errors, harmful content generation, and dialogue consistency issues. Rather than relying solely on traditional fine-tuning approaches that can suffer from catastrophic forgetting, this system implements a continuous improvement loop powered by community feedback.

```mermaid
graph TD
    subgraph "Community Feedback Loop"
        USER["User Interaction"] --> IDENTIFY["Identify Badcase"]
        IDENTIFY --> CORRECT["Write Correct Response"]
        CORRECT --> SUBMIT["Submit via Survey Form"]
        SUBMIT --> REVIEW["Data Review Process"]
        REVIEW --> FILTER["Filter Valid Submissions"]
        FILTER --> INTEGRATE["Integrate into Training"]
        INTEGRATE --> UPDATE["Model Update Release"]
        UPDATE --> USER
    end
    
    subgraph "Data Processing Pipeline"
        JSONL["JSONL Format Data"] --> VALIDATION["Data Validation"]
        VALIDATION --> QUALITY["Quality Assessment"]
        QUALITY --> TRAINING_DATA["Training Dataset"]
        TRAINING_DATA --> MODEL_TRAINING["Model Training"]
        MODEL_TRAINING --> NEW_CHECKPOINT["New Model Checkpoint"]
    end
    
    SUBMIT --> JSONL
    NEW_CHECKPOINT --> UPDATE
    
    subgraph "Contributor Benefits"
        EARLY_ACCESS["Early Model Access"]
        RECOGNITION["GitHub Recognition"]
        COMMUNITY_STATUS["Contributor Status"]
    end
    
    FILTER --> EARLY_ACCESS
    FILTER --> RECOGNITION
```

**Sources:** [improve/README.md:1-15]()

## Data Format and Requirements

The feedback system uses a standardized JSON Lines format where each line contains a single training example. The format ensures consistency and enables automated processing of submitted data.

### Required Format Structure

```mermaid
graph LR
    subgraph "JSONL Record Structure"
        RECORD["Single Line Record"] --> PROMPT["prompt field"]
        RECORD --> RESPONSE["response field"]
        
        PROMPT --> TASK_DESC["Task Description"]
        PROMPT --> OUTPUT_FORMAT["Expected Output Format"]
        PROMPT --> DETAILED_INSTRUCT["Detailed Instructions"]
        
        RESPONSE --> CORRECT_OUTPUT["Corrected Model Output"]
        RESPONSE --> EXPECTED_BEHAVIOR["Expected Behavior Example"]
    end
    
    subgraph "Example Categories"
        ADGEN["Advertisement Generation"]
        QA["Question Answering"]
        INSTRUCTION["Instruction Following"]
        CREATIVE["Creative Writing"]
    end
    
    TASK_DESC --> ADGEN
    TASK_DESC --> QA
    TASK_DESC --> INSTRUCTION
    TASK_DESC --> CREATIVE
```

Each submission must include:
- `prompt`: The input that produced the problematic output, with detailed task description
- `response`: The corrected or expected output that the model should have generated

The system recommends approximately 100 training examples per specific task type to ensure adequate model learning. Submissions must exclude personal information, trade secrets, and content that could harm national security or violate intellectual property rights.

**Sources:** [improve/README.md:10-14](), [improve/data_sample.jsonl:1-100]()

## Data Content Analysis

The sample data demonstrates the system's focus on structured text generation tasks, particularly advertisement copy generation with specific attribute constraints.

| Task Type | Example Count | Format Pattern |
|-----------|---------------|----------------|
| Advertisement Generation | 100 | Attribute tags → Marketing copy |
| Product Descriptions | 95+ | Style/material tags → Descriptive text |
| Fashion Content | 80+ | Clothing attributes → Commercial text |

### Prompt Structure Patterns

The training data follows consistent patterns for different content types:

```mermaid
graph TD
    subgraph "Prompt Template Structure"
        TASK_INTRO["Task Introduction"] --> ATTRIBUTE_LIST["Attribute List"]
        ATTRIBUTE_LIST --> TYPE_TAG["类型#value"]
        ATTRIBUTE_LIST --> STYLE_TAG["风格#value"]
        ATTRIBUTE_LIST --> MATERIAL_TAG["材质#value"]
        ATTRIBUTE_LIST --> PATTERN_TAG["图案#value"]
        
        TYPE_TAG --> CLOTHING_TYPES["裤/裙/上衣"]
        STYLE_TAG --> STYLE_VALUES["休闲/复古/简约/性感"]
        MATERIAL_TAG --> MATERIALS["牛仔布/雪纺/针织/棉"]
        PATTERN_TAG --> PATTERNS["条纹/印花/纯色/格子"]
    end
    
    subgraph "Response Generation"
        ATTRIBUTES --> COPY_GENERATION["Marketing Copy"]
        COPY_GENERATION --> FEATURE_DESC["Feature Description"]
        COPY_GENERATION --> BENEFIT_CLAIMS["Benefit Claims"]
        COPY_GENERATION --> EMOTIONAL_APPEAL["Emotional Appeal"]
    end
    
    ATTRIBUTE_LIST --> ATTRIBUTES
```

**Sources:** [improve/data_sample.jsonl:1-15](), [improve/data_sample.jsonl:20-30]()

## Submission and Review Process

The feedback system implements a structured submission and review workflow to maintain data quality and ensure appropriate content integration.

```mermaid
graph TD
    subgraph "Submission Workflow"
        SURVEY_FORM["Survey Form Submission"] --> PRIVACY_CHECK["Privacy Content Check"]
        PRIVACY_CHECK --> FORMAT_VALIDATION["JSONL Format Validation"]
        FORMAT_VALIDATION --> CONTENT_REVIEW["Content Quality Review"]
    end
    
    subgraph "Review Criteria"
        USEFULNESS["Data Usefulness"]
        CORRECTNESS["Response Correctness"]
        SAFETY["Content Safety"]
        RELEVANCE["Task Relevance"]
    end
    
    subgraph "Review Schedule"
        BIWEEKLY["Every 2-4 Weeks"]
        BATCH_PROCESS["Batch Processing"]
        QUALITY_FILTER["Quality Filtering"]
    end
    
    CONTENT_REVIEW --> USEFULNESS
    CONTENT_REVIEW --> CORRECTNESS
    CONTENT_REVIEW --> SAFETY
    CONTENT_REVIEW --> RELEVANCE
    
    CONTENT_REVIEW --> BIWEEKLY
    BIWEEKLY --> BATCH_PROCESS
    BATCH_PROCESS --> QUALITY_FILTER
    
    subgraph "Integration Pipeline"
        APPROVED_DATA["Approved Data"] --> GENERAL_DOMAIN["General Domain Data"]
        GENERAL_DOMAIN --> TRAINING_PIPELINE["Training Pipeline"]
        TRAINING_PIPELINE --> MODEL_UPDATE["Model Parameter Update"]
        MODEL_UPDATE --> RELEASE["Open Source Release"]
    end
    
    QUALITY_FILTER --> APPROVED_DATA
```

The review process evaluates submissions based on data usefulness, response correctness, content safety, and task relevance. Approved submissions are combined with general domain dialogue data for training, addressing the catastrophic forgetting problem mentioned in the system documentation.

**Sources:** [improve/README.md:6-8]()

## Integration with Training Pipeline

The feedback system connects directly to the ChatGLM-6B training infrastructure, particularly the P-Tuning v2 fine-tuning pipeline.

```mermaid
graph LR
    subgraph "Data Sources"
        BADCASE_DATA["Badcase Feedback Data"] --> COMBINED_DATASET["Combined Training Dataset"]
        GENERAL_DIALOGUE["General Domain Dialogue"] --> COMBINED_DATASET
        EXISTING_DATASETS["Existing Training Data"] --> COMBINED_DATASET
    end
    
    subgraph "Training Integration"
        COMBINED_DATASET --> PTUNING_PIPELINE["P-Tuning v2 Pipeline"]
        PTUNING_PIPELINE --> PREFIX_ENCODER["PrefixEncoder Training"]
        PREFIX_ENCODER --> MODEL_CHECKPOINTS["Model Checkpoints"]
        MODEL_CHECKPOINTS --> EVALUATION["Model Evaluation"]
    end
    
    subgraph "Release Process"
        EVALUATION --> QUALITY_GATE["Quality Gate"]
        QUALITY_GATE --> PARAMETER_RELEASE["Parameter Release"]
        PARAMETER_RELEASE --> COMMUNITY_ACCESS["Community Access"]
    end
    
    subgraph "Technical Components"
        TRAINER_PY["trainer.py"]
        MAIN_PY["main.py"]
        ARGUMENTS_PY["arguments.py"]
        CHECKPOINT_DIR["checkpoint-1000/2000/3000"]
    end
    
    PTUNING_PIPELINE --> TRAINER_PY
    PTUNING_PIPELINE --> MAIN_PY
    PREFIX_ENCODER --> CHECKPOINT_DIR
```

The system leverages the existing P-Tuning v2 infrastructure for parameter-efficient fine-tuning, allowing integration of community feedback without full model retraining. This approach maintains the model's general capabilities while improving specific areas identified through user feedback.

**Sources:** [improve/README.md:4-6](), [improve/README.md:6-8]()

## Contributor Recognition and Benefits

The feedback program includes recognition mechanisms and benefits for active contributors to incentivize high-quality submissions.

### Contributor Benefits

| Benefit Type | Description | Eligibility |
|--------------|-------------|-------------|
| Early Access | Priority access to latest model versions | Approved submissions |
| GitHub Recognition | Listed in contributor acknowledgments | Optional, with permission |
| Community Status | Recognized as data contributor | Active participation |

### Data Privacy and Usage

The system implements strict privacy protections for submitted data:
- Submitted data is not publicly shared unless explicitly permitted
- Content must exclude personal information and trade secrets
- Usage restricted to model improvement purposes only
- Compliance with national security and intellectual property requirements

**Sources:** [improve/README.md:8-9]()

## Impact on Model Development

The Badcase Feedback Program represents a systematic approach to addressing common limitations in large language models through community-driven improvement. By collecting targeted examples of problematic outputs and integrating corrected responses into the training pipeline, the system enables continuous model enhancement while maintaining general dialogue capabilities.

The program specifically targets issues including complex instruction comprehension, domain knowledge gaps, factual accuracy, content safety, and dialogue consistency - areas where traditional training datasets may be insufficient or outdated.

**Sources:** [improve/README.md:4-5]()

---

# Page: Legal and Licensing

# Legal and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [MODEL_LICENSE](MODEL_LICENSE)

</details>



This document provides comprehensive information about the licensing terms and legal considerations for using ChatGLM-6B. The project uses a dual licensing structure that separates the codebase licensing from the model licensing, each with distinct terms and restrictions.

For information about community contributions and development guidelines, see [Development and Contributing](#7). For third-party integrations and their respective licenses, see [Third-party Integrations](#5.1).

## Dual Licensing Structure

The ChatGLM-6B project employs a dual licensing approach that distinguishes between the source code and the model parameters. This separation is crucial for understanding your rights and obligations when using different components of the project.

```mermaid
graph TB
    subgraph "ChatGLM-6B Project"
        CODEBASE["Source Code Repository<br/>Python files, scripts, demos"]
        MODEL["ChatGLM-6B Model Parameters<br/>pytorch_model.bin, config.json"]
    end
    
    subgraph "Licensing Framework"
        APACHE["Apache License 2.0<br/>LICENSE"]
        CUSTOM["ChatGLM-6B License<br/>MODEL_LICENSE"]
    end
    
    subgraph "Licensed Components"
        CODE_FILES["Code Files<br/>*.py, *.sh, *.json configs"]
        MODEL_FILES["Model Weights<br/>THUDM/chatglm-6b"]
        DOCS["Documentation<br/>README, examples"]
    end
    
    CODEBASE --> APACHE
    MODEL --> CUSTOM
    
    APACHE --> CODE_FILES
    APACHE --> DOCS
    CUSTOM --> MODEL_FILES
    
    CODE_FILES --> |"Permissive licensing"| USAGE1["Commercial use allowed<br/>Modification allowed<br/>Distribution allowed"]
    MODEL_FILES --> |"Restricted licensing"| USAGE2["No military use<br/>No illegal purposes<br/>China jurisdiction"]
```

**Licensing Structure Overview**

| Component | License Type | File Reference | Coverage |
|-----------|--------------|----------------|----------|
| Source Code | Apache License 2.0 | [LICENSE:1-200]() | Python files, configuration scripts, documentation |
| Model Parameters | ChatGLM-6B License | [MODEL_LICENSE:1-66]() | Model weights, tokenizer configurations |
| Third-party Dependencies | Various | Requirements files | External libraries and frameworks |

Sources: [LICENSE:1-200](), [MODEL_LICENSE:1-66]()

## Code Licensing - Apache License 2.0

The source code, including all Python files, shell scripts, configuration files, and documentation, is licensed under the Apache License 2.0. This is a permissive open-source license that allows significant freedom in usage, modification, and distribution.

### Key Permissions

The Apache License 2.0 grants the following permissions for the codebase:

- **Commercial Use**: The code can be used for commercial purposes without restriction
- **Modification**: You can modify the source code to suit your needs
- **Distribution**: You can distribute the original or modified code
- **Patent Grant**: Patent rights are granted for contributions
- **Private Use**: The code can be used privately without disclosure

### Requirements

When using or distributing the code, you must:

- Include the original license text ([LICENSE:1-176]())
- Include copyright notices ([LICENSE:189]())
- State changes made to the original code ([LICENSE:97-98]())
- Include attribution notices if present ([LICENSE:106-121]())

### Copyright Information

The codebase is copyrighted by Zhengxiao Du, as stated in [LICENSE:189](). The license contact for code-related questions can be inferred from the license structure, though model-specific licensing questions should be directed to the model license contact.

Sources: [LICENSE:1-200]()

## Model Licensing - ChatGLM-6B License

The ChatGLM-6B model parameters are governed by a custom license that imposes specific restrictions and requirements. This license applies exclusively to the ChatGLM-6B model and explicitly excludes second-generation models like ChatGLM2-6B.

### License Scope

```mermaid
graph LR
    subgraph "Covered Models"
        CHATGLM6B["ChatGLM-6B<br/>THUDM/chatglm-6b"]
    end
    
    subgraph "Excluded Models"
        CHATGLM2["ChatGLM2-6B<br/>Future models"]
        OTHER["Subsequent models<br/>Different licenses"]
    end
    
    subgraph "License Terms"
        GRANT["License Grant<br/>Non-exclusive, worldwide"]
        RESTRICT["Usage Restrictions<br/>Military, illegal purposes"]
        DISCLAIM["Disclaimers<br/>AS IS basis"]
    end
    
    CHATGLM6B --> GRANT
    CHATGLM6B --> RESTRICT
    CHATGLM6B --> DISCLAIM
    
    CHATGLM2 -.-> |"Not covered"| OTHER
```

As defined in [MODEL_LICENSE:37-39](), the license covers "the ChatGLM-6B model parameters made available under this license (does not include the second-generation model ChatGLM2-6B and subsequent models)."

### Grant of Rights

The license provides a **non-exclusive, worldwide, non-transferable, non-sublicensable, revocable, royalty-free copyright license** ([MODEL_LICENSE:43]()) to use the ChatGLM-6B model parameters.

**Key characteristics of the license grant:**

| Aspect | Limitation | Implication |
|--------|------------|-------------|
| Exclusivity | Non-exclusive | Others can also receive the same license |
| Geography | Worldwide | Can be used globally |
| Transfer | Non-transferable | Cannot transfer license to others |
| Sublicensing | Non-sublicensable | Cannot grant sublicenses |
| Revocation | Revocable | License can be terminated |
| Cost | Royalty-free | No payment required |

Sources: [MODEL_LICENSE:35-46]()

## Usage Restrictions

The ChatGLM-6B License imposes significant restrictions that users must carefully observe. These restrictions are legally binding and violation may result in license termination.

### Prohibited Uses

The license explicitly prohibits several categories of usage as outlined in [MODEL_LICENSE:47-52]():

```mermaid
graph TB
    subgraph "Prohibited Activities"
        MILITARY["Military Purposes<br/>Any military application"]
        ILLEGAL["Illegal Purposes<br/>Any unlawful activity"]
        SECURITY["National Security Threats<br/>Undermining China's security"]
        UNITY["National Unity Threats<br/>Harming national unity"]
        PUBLIC["Public Interest Harm<br/>Damaging social interests"]
        RIGHTS["Human Rights Violations<br/>Infringing personal rights"]
    end
    
    subgraph "Enforcement Mechanism"
        DETECT["Violation Detection"]
        REVOKE["License Revocation"]
        LEGAL["Legal Action"]
    end
    
    MILITARY --> DETECT
    ILLEGAL --> DETECT
    SECURITY --> DETECT
    UNITY --> DETECT
    PUBLIC --> DETECT
    RIGHTS --> DETECT
    
    DETECT --> REVOKE
    REVOKE --> LEGAL
```

**Specific Prohibition Categories:**

1. **Military Applications** ([MODEL_LICENSE:49]()): Any use for military purposes is strictly forbidden
2. **Illegal Purposes** ([MODEL_LICENSE:49]()): Usage for any illegal activities is prohibited
3. **National Security** ([MODEL_LICENSE:51]()): Activities that may undermine China's national security
4. **Social Harm** ([MODEL_LICENSE:51]()): Actions that harm public interest or infringe human rights

### Compliance Requirements

Users must ensure their applications and use cases do not fall into any prohibited categories. This includes:

- Reviewing application purposes before deployment
- Monitoring usage to prevent misuse
- Implementing appropriate safeguards in production systems
- Regular compliance audits for commercial deployments

Sources: [MODEL_LICENSE:47-52]()

## Legal Framework and Disclaimers

### Warranty Disclaimers

Both licenses include comprehensive warranty disclaimers that limit the liability of the licensors.

**Apache License Disclaimers** ([LICENSE:143-151]()):
- Software provided "AS IS"
- No warranties of merchantability or fitness for purpose
- No guarantee of non-infringement
- Users assume all risks

**Model License Disclaimers** ([MODEL_LICENSE:53-55]()):
- Model provided "AS IS" without any warranties
- No liability for claims, damages, or other issues
- Users responsible for determining appropriateness of use

### Limitation of Liability

Both licenses include strong liability limitations:

```mermaid
graph LR
    subgraph "Liability Exclusions"
        DIRECT["Direct Damages<br/>Immediate losses"]
        INDIRECT["Indirect Damages<br/>Consequential losses"]
        SPECIAL["Special Damages<br/>Specific circumstances"]
        COMMERCIAL["Commercial Losses<br/>Business damages"]
    end
    
    subgraph "Protection Scope"
        AUTHORS["Authors/Copyright Holders"]
        LICENSORS["Licensors"]
        CONTRIBUTORS["Contributors"]
    end
    
    AUTHORS --> DIRECT
    AUTHORS --> INDIRECT
    LICENSORS --> SPECIAL
    LICENSORS --> COMMERCIAL
    CONTRIBUTORS --> DIRECT
    CONTRIBUTORS --> INDIRECT
```

**Liability Limitations:**

- **Apache License** ([LICENSE:153-163]()): No liability for direct, indirect, special, or consequential damages
- **Model License** ([MODEL_LICENSE:57-59]()): Similar comprehensive liability exclusions
- **Exception**: Only where prohibited by applicable law

### Jurisdictional Considerations

The licensing framework involves different jurisdictional considerations:

**Apache License**: Generally governed by the jurisdiction where the license is enforced, with standard international copyright principles.

**Model License Jurisdiction** ([MODEL_LICENSE:61-63]()):
- Governed by **People's Republic of China law**
- Disputes resolved in **Haidian District People's Court in Beijing**
- This applies specifically to model parameter usage

Sources: [LICENSE:143-163](), [MODEL_LICENSE:53-65]()

## License Updates and Contact Information

### Version Management

Both licenses include provisions for updates:

**Model License Updates** ([MODEL_LICENSE:65]()): "Note that the license is subject to update to a more comprehensive version."

This means users should:
- Monitor for license updates
- Review new versions when available
- Ensure compliance with current license terms
- Update internal policies accordingly

### Contact Information

For licensing questions and clarifications:

**Model License Contact** ([MODEL_LICENSE:65]()): 
- Email: `license@zhipuai.cn`
- Purpose: Questions related to license and copyright for model parameters

**General Inquiries**:
- The Apache License for code follows standard Apache Foundation guidelines
- For code-specific licensing questions, standard Apache License resources apply

### Third-party Dependencies

The project includes various third-party dependencies with their own licenses:

```mermaid
graph TB
    subgraph "Dependency Categories"
        ML["ML Frameworks<br/>torch, transformers"]
        WEB["Web Frameworks<br/>gradio, streamlit, fastapi"]
        UTILS["Utilities<br/>numpy, sentencepiece"]
        DEV["Development<br/>deepspeed, accelerate"]
    end
    
    subgraph "License Compliance"
        CHECK["License Compatibility Check"]
        ATTRIBUTION["Attribution Requirements"]
        DISTRIBUTION["Distribution Terms"]
    end
    
    ML --> CHECK
    WEB --> CHECK
    UTILS --> CHECK
    DEV --> CHECK
    
    CHECK --> ATTRIBUTION
    CHECK --> DISTRIBUTION
```

Users must ensure compliance with all dependency licenses when distributing or modifying the codebase.

Sources: [MODEL_LICENSE:65]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)

</details>



This document provides guidance for developers who want to contribute to the ChatGLM-6B project, including development environment setup, contribution workflows, and understanding the codebase structure. For information about reporting bugs and requesting features, see [Reporting Issues and Feature Requests](#7.1). For community resources and support channels, see [Community Resources and Support](#5.2).

## Development Environment Setup

Setting up a development environment for ChatGLM-6B requires understanding both the core model dependencies and the various interface components that may need testing.

### Core Development Dependencies

The development environment mirrors the standard installation requirements but includes additional considerations for testing multiple interfaces and fine-tuning capabilities.

```mermaid
graph TB
    subgraph "Development Environment"
        PYTHON["Python 3.8+"]
        PYTORCH["PyTorch 2.0+"]
        TRANSFORMERS["transformers>=4.27.1"]
        ACCELERATE["accelerate"]
        QUANTIZATION["cpm_kernels, bitsandbytes"]
    end
    
    subgraph "Interface Dependencies"
        GRADIO["gradio>=3.38"]
        STREAMLIT["streamlit>=1.24.0"]
        FASTAPI["fastapi, uvicorn"]
        VISION_DEPS["PIL, torchvision"]
    end
    
    subgraph "Training Dependencies"
        DEEPSPEED["deepspeed>=0.9.0"]
        DATASETS["datasets"]
        ROUGE["rouge_chinese"]
        NLTK["nltk"]
    end
    
    subgraph "Development Tools"
        GIT["Git for version control"]
        CUDA["CUDA toolkit"]
        NVIDIA_DRIVER["NVIDIA drivers"]
    end
    
    PYTHON --> PYTORCH
    PYTORCH --> TRANSFORMERS
    TRANSFORMERS --> ACCELERATE
    ACCELERATE --> QUANTIZATION
    
    PYTHON --> GRADIO
    PYTHON --> STREAMLIT
    PYTHON --> FASTAPI
    PYTHON --> VISION_DEPS
    
    PYTORCH --> DEEPSPEED
    TRANSFORMERS --> DATASETS
    DATASETS --> ROUGE
    ROUGE --> NLTK
    
    CUDA --> PYTORCH
    NVIDIA_DRIVER --> CUDA
```

Sources: [requirements.txt](), [web_demo.py:1-10](), [api.py:1-15](), [ptuning/main.py:1-20]()

### Codebase Structure for Development

Understanding the project structure is essential for effective contribution. The codebase follows a modular design with clear separation between interfaces, training, and core functionality.

```mermaid
graph TB
    subgraph "Entry Points"
        CLI_DEMO["cli_demo.py"]
        WEB_DEMO["web_demo.py"]
        WEB_DEMO2["web_demo2.py"]
        API_PY["api.py"]
        CLI_VISION["cli_demo_vision.py"]
        WEB_VISION["web_demo_vision.py"]
    end
    
    subgraph "Core Utilities"
        UTILS_PY["utils.py"]
        MODEL_LOADING["load_model_on_gpus()"]
        AUTO_CONFIGURE["auto_configure_device_map()"]
    end
    
    subgraph "Training System"
        PTUNING_DIR["ptuning/"]
        MAIN_PY["ptuning/main.py"]
        TRAINER_PY["ptuning/trainer.py"]
        ARGUMENTS_PY["ptuning/arguments.py"]
        TRAIN_SH["ptuning/train.sh"]
        DS_TRAIN_SH["ptuning/ds_train_finetune.sh"]
    end
    
    subgraph "Configuration"
        ISSUE_TEMPLATES[".github/ISSUE_TEMPLATE/"]
        BUG_REPORT["bug_report.yaml"]
        FEATURE_REQUEST["feature_request.yml"]
        REQUIREMENTS["requirements.txt"]
    end
    
    subgraph "Community Assets"
        PROJECT_MD["PROJECT.md"]
        IMPROVE_DIR["improve/"]
        RESOURCES_DIR["resources/"]
    end
    
    CLI_DEMO --> UTILS_PY
    WEB_DEMO --> UTILS_PY
    API_PY --> UTILS_PY
    UTILS_PY --> MODEL_LOADING
    UTILS_PY --> AUTO_CONFIGURE
    
    MAIN_PY --> TRAINER_PY
    MAIN_PY --> ARGUMENTS_PY
    TRAIN_SH --> MAIN_PY
    DS_TRAIN_SH --> MAIN_PY
    
    ISSUE_TEMPLATES --> BUG_REPORT
    ISSUE_TEMPLATES --> FEATURE_REQUEST
```

Sources: [cli_demo.py](), [web_demo.py](), [api.py](), [utils.py](), [ptuning/main.py](), [.github/ISSUE_TEMPLATE/bug_report.yaml](), [.github/ISSUE_TEMPLATE/feature_request.yml]()

## Code Contribution Workflow

### GitHub Development Process

Contributing to ChatGLM-6B follows standard GitHub collaboration patterns with specific considerations for the machine learning model deployment context.

| Stage | Action | Key Files | Validation Required |
|-------|--------|-----------|-------------------|
| Setup | Fork repository | All project files | Environment setup verification |
| Development | Create feature branch | Modified source files | Local testing |
| Testing | Run demos and training | `*_demo.py`, `ptuning/` | Multi-interface validation |
| Documentation | Update relevant docs | `README.md`, wiki pages | Accuracy verification |
| Submission | Create pull request | Changed files | CI/CD pipeline |

### Local Development Testing

Before submitting contributions, developers should verify functionality across the major interface entry points to ensure compatibility.

```mermaid
graph LR
    subgraph "Testing Entry Points"
        TEST_CLI["python cli_demo.py"]
        TEST_WEB["python web_demo.py"]
        TEST_API["python api.py"]
        TEST_PTUNING["bash ptuning/train.sh"]
    end
    
    subgraph "Validation Steps"
        MODEL_LOAD["Model Loading"]
        RESPONSE_GEN["Response Generation"]
        STREAM_FUNC["stream_chat() Function"]
        TOKENIZER_FUNC["tokenizer.decode()"]
    end
    
    subgraph "Environment Checks"
        CUDA_CHECK["torch.cuda.is_available()"]
        MEM_CHECK["GPU Memory Usage"]
        DEPS_CHECK["Import Validation"]
    end
    
    TEST_CLI --> MODEL_LOAD
    TEST_WEB --> MODEL_LOAD
    TEST_API --> MODEL_LOAD
    TEST_PTUNING --> MODEL_LOAD
    
    MODEL_LOAD --> RESPONSE_GEN
    RESPONSE_GEN --> STREAM_FUNC
    STREAM_FUNC --> TOKENIZER_FUNC
    
    MODEL_LOAD --> CUDA_CHECK
    CUDA_CHECK --> MEM_CHECK
    MEM_CHECK --> DEPS_CHECK
```

Sources: [cli_demo.py:50-80](), [web_demo.py:30-60](), [api.py:40-70](), [ptuning/train.sh]()

## Testing and Quality Assurance

### Interface Compatibility Testing

Contributors should ensure changes maintain compatibility across all provided interfaces. Each interface has specific requirements and interaction patterns.

| Interface | Entry Point | Key Functions | Test Requirements |
|-----------|-------------|---------------|------------------|
| CLI | `cli_demo.py` | `main()`, input handling | Terminal interaction flow |
| Web Gradio | `web_demo.py` | `predict()`, `reset_user_input()` | Browser functionality |
| Web Streamlit | `web_demo2.py` | Streamlit components | UI responsiveness |
| REST API | `api.py` | FastAPI endpoints | HTTP request/response |
| Vision CLI | `cli_demo_vision.py` | Image processing | Multimodal capabilities |
| Vision Web | `web_demo_vision.py` | Image upload handling | File processing |

### Model Loading Validation

Changes affecting model loading require testing across different hardware configurations and quantization settings.

```mermaid
graph TB
    subgraph "Model Loading Tests"
        STANDARD_LOAD["AutoModel.from_pretrained()"]
        QUANT_LOAD["Quantized Loading"]
        PTUNING_LOAD["P-Tuning Checkpoint Loading"]
        MULTI_GPU_LOAD["load_model_on_gpus()"]
    end
    
    subgraph "Hardware Configurations"
        SINGLE_GPU["Single GPU: .half().cuda()"]
        MULTI_GPU_DIST["Multiple GPUs: device_map"]
        CPU_ONLY["CPU: .float()"]
        APPLE_MPS["Apple Silicon: .to('mps')"]
    end
    
    subgraph "Memory Validation"
        FP16_MEM["FP16: ~13GB"]
        INT8_MEM["INT8: ~8GB"]
        INT4_MEM["INT4: ~6GB"]
        CPU_MEM["CPU: ~32GB RAM"]
    end
    
    STANDARD_LOAD --> SINGLE_GPU
    QUANT_LOAD --> SINGLE_GPU
    PTUNING_LOAD --> SINGLE_GPU
    MULTI_GPU_LOAD --> MULTI_GPU_DIST
    
    STANDARD_LOAD --> CPU_ONLY
    STANDARD_LOAD --> APPLE_MPS
    
    SINGLE_GPU --> FP16_MEM
    SINGLE_GPU --> INT8_MEM
    SINGLE_GPU --> INT4_MEM
    CPU_ONLY --> CPU_MEM
```

Sources: [utils.py:20-50](), [cli_demo.py:20-40](), [web_demo.py:20-40]()

## Project Architecture for Contributors

### Core Component Relationships

Understanding how the main components interact helps contributors identify the impact scope of their changes.

```mermaid
graph TB
    subgraph "Model Core"
        CHATGLM_MODEL["ChatGLMForConditionalGeneration"]
        CHATGLM_TOKENIZER["ChatGLMTokenizer"]
        STREAM_CHAT_METHOD["model.stream_chat()"]
        CHAT_METHOD["model.chat()"]
    end
    
    subgraph "Interface Layer"
        GRADIO_PREDICT["predict() in web_demo.py"]
        STREAMLIT_COMPONENTS["Streamlit UI components"]
        FASTAPI_ENDPOINTS["/chat endpoint in api.py"]
        CLI_MAIN["main() in cli_demo.py"]
    end
    
    subgraph "Utility Functions"
        LOAD_MODEL_FUNC["load_model_on_gpus()"]
        AUTO_CONFIG_FUNC["auto_configure_device_map()"]
        TORCH_GC["torch.cuda.empty_cache()"]
    end
    
    subgraph "Training Extensions"
        PREFIX_ENCODER["PrefixEncoder class"]
        SEQ2SEQ_TRAINER["Seq2SeqTrainer"]
        PTUNING_ARGS["ModelArguments, TrainingArguments"]
    end
    
    CHATGLM_MODEL --> STREAM_CHAT_METHOD
    CHATGLM_MODEL --> CHAT_METHOD
    CHATGLM_TOKENIZER --> STREAM_CHAT_METHOD
    
    STREAM_CHAT_METHOD --> GRADIO_PREDICT
    STREAM_CHAT_METHOD --> STREAMLIT_COMPONENTS
    STREAM_CHAT_METHOD --> FASTAPI_ENDPOINTS
    STREAM_CHAT_METHOD --> CLI_MAIN
    
    LOAD_MODEL_FUNC --> CHATGLM_MODEL
    AUTO_CONFIG_FUNC --> LOAD_MODEL_FUNC
    TORCH_GC --> GRADIO_PREDICT
    
    PREFIX_ENCODER --> CHATGLM_MODEL
    SEQ2SEQ_TRAINER --> PREFIX_ENCODER
    PTUNING_ARGS --> SEQ2SEQ_TRAINER
```

Sources: [cli_demo.py:30-50](), [web_demo.py:40-80](), [api.py:50-90](), [utils.py:30-80](), [ptuning/trainer.py](), [ptuning/arguments.py]()

### File Modification Impact Analysis

Different files have varying impact scopes when modified. Contributors should understand these relationships to assess testing requirements.

| File Category | Files | Impact Scope | Testing Required |
|---------------|-------|--------------|------------------|
| Core Model Interface | `utils.py` | All demos and API | Complete interface testing |
| Web Interfaces | `web_demo.py`, `web_demo2.py` | Browser-based access | UI/UX validation |
| API Service | `api.py` | Programmatic access | HTTP endpoint testing |
| CLI Interfaces | `cli_demo.py`, `cli_demo_vision.py` | Terminal usage | Command-line workflows |
| Training System | `ptuning/*.py` | Fine-tuning capabilities | Training pipeline validation |
| Configuration | `.github/`, `requirements.txt` | Development environment | Setup verification |

## Community Contribution Guidelines

### Issue Reporting and Feature Requests

The project uses structured GitHub issue templates to streamline community contributions. For detailed information about using these templates, see [Reporting Issues and Feature Requests](#7.1).

The issue templates are located in [.github/ISSUE_TEMPLATE/]() and include:

- **Bug Reports**: [bug_report.yaml]() with required fields for environment details, reproduction steps, and current/expected behavior
- **Feature Requests**: [feature_request.yml]() for suggesting new functionality with solution descriptions

### Contribution Areas

| Contribution Type | Examples | Entry Point | Validation Requirements |
|-------------------|----------|-------------|------------------------|
| Interface Improvements | UI enhancements, new demo features | `*_demo.py` files | Cross-interface compatibility |
| Performance Optimization | Memory usage, inference speed | `utils.py`, core functions | Benchmark comparisons |
| Training Enhancements | New fine-tuning techniques | `ptuning/` directory | Training pipeline testing |
| Documentation | Wiki updates, code comments | Documentation files | Accuracy verification |
| Bug Fixes | Error handling, edge cases | Relevant source files | Regression testing |
| Integration Support | New hardware, frameworks | Platform-specific code | Multi-environment testing |

### Code Review Process

Pull requests undergo review focusing on:

1. **Functionality**: Changes work as intended across supported configurations
2. **Compatibility**: Modifications maintain backward compatibility with existing interfaces
3. **Performance**: Changes don't negatively impact model loading or inference speed
4. **Documentation**: Code changes include appropriate comments and documentation updates
5. **Testing**: Adequate validation across relevant interface entry points

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:1-64](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-27]()

---

# Page: Reporting Issues and Feature Requests

# Reporting Issues and Feature Requests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)

</details>



This document provides comprehensive guidance for reporting bugs, requesting features, and using the GitHub issue system effectively for the ChatGLM-6B project. It covers the structured issue templates, required information, and best practices for community contributions.

For general community support and resources, see [Community Resources and Support](#5.2). For information about contributing code changes, see [Development and Contributing](#7).

## Issue Types and Template System

The ChatGLM-6B project uses GitHub's issue template system to standardize bug reports and feature requests. This ensures consistent information collection and helps maintainers efficiently address community feedback.

### Available Issue Templates

The project provides two primary issue templates located in the `.github/ISSUE_TEMPLATE/` directory:

| Template File | Issue Type | Purpose |
|---------------|------------|---------|
| `bug_report.yaml` | 🐞 Bug/Help | Report bugs, errors, or request help with existing functionality |
| `feature_request.yml` | Feature request | Suggest new features or enhancements |

**Issue Template Architecture**
```mermaid
graph TD
    subgraph "GitHub Issue System"
        ISSUE_CREATE["Issue Creation"]
        TEMPLATE_SELECT["Template Selection"]
    end
    
    subgraph "Bug Report Template"
        BUG_YAML[".github/ISSUE_TEMPLATE/bug_report.yaml"]
        BUG_FIELDS["Required Fields:<br/>- Current Behavior<br/>- Steps to Reproduce<br/>- Environment Info"]
        BUG_VALIDATION["Field Validation:<br/>- Existing issue check<br/>- Required fields"]
    end
    
    subgraph "Feature Request Template"
        FEATURE_YML[".github/ISSUE_TEMPLATE/feature_request.yml"]
        FEATURE_FIELDS["Required Fields:<br/>- Problem Description<br/>- Proposed Solution"]
        FEATURE_OPTIONAL["Optional Fields:<br/>- Additional Context"]
    end
    
    ISSUE_CREATE --> TEMPLATE_SELECT
    TEMPLATE_SELECT --> BUG_YAML
    TEMPLATE_SELECT --> FEATURE_YML
    BUG_YAML --> BUG_FIELDS
    BUG_YAML --> BUG_VALIDATION
    FEATURE_YML --> FEATURE_FIELDS
    FEATURE_YML --> FEATURE_OPTIONAL
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:1-64](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-27]()

## Bug Reports and Help Requests

### Bug Report Structure

The bug report template follows a structured format defined in [.github/ISSUE_TEMPLATE/bug_report.yaml:1-64](). Each bug report must include:

#### Mandatory Information

1. **Existing Issue Check** - Confirmation that similar issues haven't been reported
2. **Current Behavior** - Description of the problem with optional screenshots
3. **Steps to Reproduce** - Detailed reproduction steps
4. **Environment Information** - System configuration details

#### Environment Specification

The template requires specific environment details [.github/ISSUE_TEMPLATE/bug_report.yaml:48-53]():

```yaml
- OS:
- Python:
- Transformers:
- PyTorch:
- CUDA Support (`python -c "import torch; print(torch.cuda.is_available())"`) :
```

**Bug Report Workflow**
```mermaid
graph TD
    subgraph "Issue Submission Process"
        USER_ISSUE["User Encounters Issue"]
        SEARCH_CHECK["Search Existing Issues"]
        CREATE_ISSUE["Create New Issue"]
        SELECT_TEMPLATE["Select Bug/Help Template"]
    end
    
    subgraph "Required Information Collection"
        CURRENT_BEHAVIOR["Current Behavior Description"]
        EXPECTED_BEHAVIOR["Expected Behavior (Optional)"]
        REPRODUCTION_STEPS["Steps To Reproduce"]
        ENVIRONMENT_INFO["Environment Details"]
        ADDITIONAL_CONTEXT["Additional Context (Optional)"]
    end
    
    subgraph "Template Validation"
        CHECKBOXES_VALIDATION["Existing Issue Search Validation"]
        REQUIRED_FIELDS["Required Field Validation"]
        SUBMIT_ISSUE["Submit Issue"]
    end
    
    USER_ISSUE --> SEARCH_CHECK
    SEARCH_CHECK --> CREATE_ISSUE
    CREATE_ISSUE --> SELECT_TEMPLATE
    SELECT_TEMPLATE --> CURRENT_BEHAVIOR
    SELECT_TEMPLATE --> EXPECTED_BEHAVIOR
    SELECT_TEMPLATE --> REPRODUCTION_STEPS
    SELECT_TEMPLATE --> ENVIRONMENT_INFO
    SELECT_TEMPLATE --> ADDITIONAL_CONTEXT
    
    CURRENT_BEHAVIOR --> CHECKBOXES_VALIDATION
    REPRODUCTION_STEPS --> REQUIRED_FIELDS
    ENVIRONMENT_INFO --> REQUIRED_FIELDS
    CHECKBOXES_VALIDATION --> SUBMIT_ISSUE
    REQUIRED_FIELDS --> SUBMIT_ISSUE
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:6-63]()

### Common Bug Categories

Based on the ChatGLM-6B system architecture, common bug categories include:

| Category | Description | Key Information Required |
|----------|-------------|-------------------------|
| Model Loading | Issues with model initialization, quantization, or checkpoint loading | Model variant, quantization type, available memory |
| Interface Errors | Problems with CLI, web demos, or API service | Interface type, browser version (for web), request format |
| Training Issues | P-Tuning v2 or fine-tuning related problems | Training script, dataset format, hardware configuration |
| Performance | Memory usage, speed, or optimization concerns | Hardware specs, model precision, batch size |

## Feature Requests

### Feature Request Structure

Feature requests use the template defined in [.github/ISSUE_TEMPLATE/feature_request.yml:1-27](). The structure includes:

#### Required Components

1. **Problem Description** - Context for why the feature is needed
2. **Proposed Solution** - Clear description of the desired functionality

#### Optional Information

1. **Additional Context** - Screenshots, examples, or references

**Feature Request Processing Flow**
```mermaid
graph TD
    subgraph "Feature Request Submission"
        IDENTIFY_NEED["Identify Feature Need"]
        CHECK_EXISTING["Check Existing Issues/Features"]
        CREATE_REQUEST["Create Feature Request"]
    end
    
    subgraph "Template Fields"
        PROBLEM_DESC["Problem Description<br/>(Optional)"]
        SOLUTION_DESC["Solution Description<br/>(Required)"]
        ADDITIONAL_CONTEXT["Additional Context<br/>(Optional)"]
    end
    
    subgraph "Community Evaluation"
        MAINTAINER_REVIEW["Maintainer Review"]
        COMMUNITY_FEEDBACK["Community Discussion"]
        IMPLEMENTATION_PLANNING["Implementation Planning"]
    end
    
    IDENTIFY_NEED --> CHECK_EXISTING
    CHECK_EXISTING --> CREATE_REQUEST
    CREATE_REQUEST --> PROBLEM_DESC
    CREATE_REQUEST --> SOLUTION_DESC
    CREATE_REQUEST --> ADDITIONAL_CONTEXT
    
    SOLUTION_DESC --> MAINTAINER_REVIEW
    MAINTAINER_REVIEW --> COMMUNITY_FEEDBACK
    COMMUNITY_FEEDBACK --> IMPLEMENTATION_PLANNING
```

Sources: [.github/ISSUE_TEMPLATE/feature_request.yml:6-26]()

## Best Practices for Issue Reporting

### Pre-Submission Checklist

Before creating any issue, follow these steps:

1. **Search Existing Issues** - Use GitHub's search functionality to check for duplicates
2. **Review Documentation** - Ensure the issue isn't addressed in existing documentation
3. **Test Multiple Configurations** - Verify the issue persists across different setups
4. **Gather Logs** - Collect relevant error messages and stack traces

### Information Quality Guidelines

#### For Bug Reports

- **Reproducibility** - Provide minimal, complete, and verifiable examples
- **Environment Specificity** - Include exact version numbers for all dependencies
- **Error Details** - Include full stack traces and error messages
- **Screenshots** - Attach visual evidence for UI-related issues

#### For Feature Requests

- **Use Case Clarity** - Explain the specific problem the feature would solve
- **Implementation Awareness** - Consider technical feasibility and project scope
- **Alternative Solutions** - Mention any workarounds currently used

### Template Field Mapping

The following table shows how template fields correspond to GitHub issue components:

| Template Field | GitHub Element | Validation | Purpose |
|----------------|----------------|------------|---------|
| `name` | Issue template title | N/A | Template identification |
| `title` | Issue title prefix | Auto-populated | Categorization |
| `labels` | Issue labels | Auto-applied | Organization |
| `checkboxes` | Checkbox validation | Required | Duplicate prevention |
| `textarea` | Text input fields | Optional/Required | Information collection |

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:1-4](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-4]()

## Integration with Project Workflow

### Issue Lifecycle Management

Issues integrate with the broader ChatGLM-6B development workflow:

1. **Triage** - Maintainers review and categorize new issues
2. **Investigation** - Technical analysis and reproduction attempts
3. **Resolution** - Bug fixes or feature implementation
4. **Closure** - Issue resolution and user notification

### Community Feedback Loop

The issue system supports the project's community feedback mechanisms referenced in [Model Improvement and Feedback](#5.3), providing structured channels for:

- Bug discovery and resolution
- Feature prioritization
- User experience improvement
- Documentation enhancement

This systematic approach ensures that community contributions effectively drive project development and maintain code quality standards.

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:1-64](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-27]()

---

# Page: Resources and Assets

# Resources and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/english-q1-new.png](resources/english-q1-new.png)
- [resources/english-q1-old.png](resources/english-q1-old.png)
- [resources/english-q2-new.png](resources/english-q2-new.png)
- [resources/english-q2-old.png](resources/english-q2-old.png)
- [resources/english-q3-new.png](resources/english-q3-new.png)
- [resources/english-q3-old.png](resources/english-q3-old.png)
- [resources/web-demo.gif](resources/web-demo.gif)

</details>



This page documents the visual demonstrations, example outputs, and supplementary materials that showcase ChatGLM-6B's capabilities. These assets serve as concrete examples of the model's performance across different interfaces and use cases, helping users understand what to expect when deploying and using the system.

For technical implementation details of the interfaces shown in these assets, see [User Interfaces](#2). For model deployment configurations that enable these demonstrations, see [Model Deployment](#3).

## Asset Types and Organization

The ChatGLM-6B repository includes several categories of demonstration assets that illustrate the model's capabilities across different interfaces and configurations.

### Web Interface Demonstrations

The primary demonstration asset is an animated GIF showing the Gradio-based web interface in action, captured from the running `web_demo.py` implementation.

```mermaid
graph TB
    subgraph "Live_System"
        GRADIO["web_demo.py<br/>Gradio Interface"]
        MODEL["ChatGLM Model<br/>THUDM/chatglm-6b"]
        STREAM["model.stream_chat()"]
    end
    
    subgraph "Demonstration_Assets"
        WEBGIF["web-demo.gif<br/>Animated Demo"]
        SCREENSHOTS["Screenshot Gallery<br/>PNG Files"]
    end
    
    subgraph "Asset_Generation"
        CAPTURE["Screen Capture<br/>Browser Recording"]
        EDITING["Post Processing<br/>GIF Optimization"]
    end
    
    GRADIO --> STREAM
    MODEL --> STREAM
    GRADIO --> CAPTURE
    CAPTURE --> EDITING
    EDITING --> WEBGIF
    GRADIO --> SCREENSHOTS
    
    style MODEL fill:#e1f5fe
    style WEBGIF fill:#e8f5e8
```

Sources: [resources/web-demo.gif:1-405]()

### Conversation Examples Gallery

Multiple screenshot assets demonstrate the model's English language capabilities through question-answer pairs, showing both input prompts and generated responses.

```mermaid
graph LR
    subgraph "Question_Categories"
        Q1["Question 1<br/>english-q1-new.png"]
        Q2_OLD["Question 2 (Old)<br/>english-q2-old.png"]
        Q2_NEW["Question 2 (New)<br/>english-q2-new.png"]
        Q3_OLD["Question 3 (Old)<br/>english-q3-old.png"] 
        Q3_NEW["Question 3 (New)<br/>english-q3-new.png"]
    end
    
    subgraph "Version_Comparison"
        OLD_VERSION["Earlier Model<br/>Baseline Responses"]
        NEW_VERSION["Updated Model<br/>Improved Responses"]
    end
    
    subgraph "Interface_Context"
        WEB_UI["Web Interface<br/>Browser Screenshots"]
        GRADIO_ELEMENTS["Gradio Components<br/>Input/Output Areas"]
    end
    
    Q2_OLD --> OLD_VERSION
    Q3_OLD --> OLD_VERSION
    Q2_NEW --> NEW_VERSION
    Q3_NEW --> NEW_VERSION
    
    Q1 --> WEB_UI
    Q2_OLD --> WEB_UI
    Q2_NEW --> WEB_UI
    Q3_OLD --> WEB_UI
    Q3_NEW --> WEB_UI
    
    WEB_UI --> GRADIO_ELEMENTS
```

Sources: [resources/english-q1-new.png:1-16](), [resources/english-q2-old.png:1-16](), [resources/english-q2-new.png:1-16](), [resources/english-q3-old.png:1-16](), [resources/english-q3-new.png:1-16]()

## Asset Integration with Codebase

These demonstration assets directly correspond to executable components in the ChatGLM-6B codebase, providing visual evidence of system functionality.

### Web Demo Asset Mapping

The animated web demo showcases the complete user interaction flow implemented in the Gradio interface.

| Asset | Corresponding Code | Interface Elements Shown |
|-------|-------------------|-------------------------|
| `web-demo.gif` | [web_demo.py]() | Input textbox, chat history, parameter controls |
| Screenshot series | [web_demo.py]() + [web_demo2.py]() | Gradio and Streamlit interfaces |

### Model Response Capture Workflow

```mermaid
sequenceDiagram
    participant User as "User Input"
    participant UI as "web_demo.py<br/>Interface"
    participant Model as "ChatGLM Model"
    participant Stream as "stream_chat()"
    participant Capture as "Screenshot<br/>Capture"
    
    User->>UI: "Submit question"
    UI->>Model: "tokenizer.encode()"
    Model->>Stream: "generate_response()"
    Stream->>UI: "streaming tokens"
    UI->>UI: "update chat_history"
    UI->>Capture: "visual_state"
    Capture->>Capture: "save_screenshot()"
    
    Note over User,Capture: Assets capture this complete flow
```

Sources: [web_demo.py](), [web_demo2.py]()

## Demonstration Capabilities Coverage

The asset collection comprehensively covers the major capabilities and interfaces of ChatGLM-6B.

### Interface Coverage Matrix

| Interface Type | Asset Coverage | Code References |
|---------------|----------------|-----------------|
| Gradio Web UI | ✅ `web-demo.gif` | [web_demo.py]() |
| Streamlit UI | ✅ Screenshots | [web_demo2.py]() |
| CLI Interface | ❌ Not shown | [cli_demo.py]() |
| REST API | ❌ Not shown | [api.py]() |

### Language and Task Coverage

The English question examples demonstrate specific model capabilities:

```mermaid
graph TD
    subgraph "Capability_Areas"
        QA["Question Answering<br/>Factual Responses"]
        REASON["Reasoning Tasks<br/>Multi-step Logic"]
        CONVERSE["Conversational AI<br/>Natural Dialogue"]
        EXPLAIN["Explanations<br/>Concept Clarification"]
    end
    
    subgraph "Asset_Examples"
        Q1_ASSET["english-q1-new.png<br/>Example Response"]
        Q2_ASSETS["Q2 Old/New Comparison<br/>Response Quality"]
        Q3_ASSETS["Q3 Old/New Comparison<br/>Improvement Demo"]
    end
    
    subgraph "Model_Variants"
        BASE_MODEL["ChatGLM-6B Base"]
        TUNED_MODEL["Fine-tuned Variants"]
        COMPARE["Version Comparison"]
    end
    
    QA --> Q1_ASSET
    REASON --> Q2_ASSETS
    CONVERSE --> Q3_ASSETS
    EXPLAIN --> Q2_ASSETS
    
    Q2_ASSETS --> COMPARE
    Q3_ASSETS --> COMPARE
    COMPARE --> BASE_MODEL
    COMPARE --> TUNED_MODEL
```

Sources: [resources/english-q1-new.png](), [resources/english-q2-old.png](), [resources/english-q2-new.png](), [resources/english-q3-old.png](), [resources/english-q3-new.png]()

## Asset Usage Scenarios

### Documentation and Tutorials

These assets serve multiple purposes in the ChatGLM-6B ecosystem:

1. **Quick Start Validation** - Users can compare their setup against known working examples
2. **Performance Benchmarking** - Old vs new comparisons show expected improvement patterns  
3. **Interface Familiarization** - Screenshots help users navigate the web interfaces
4. **Capability Assessment** - Examples demonstrate the model's strengths and limitations

### Integration Examples

```mermaid
graph TB
    subgraph "Development_Workflow"
        SETUP["System Setup<br/>Installation"]
        DEMO["Run web_demo.py"]
        VERIFY["Compare Output<br/>vs Assets"]
        DEPLOY["Production Deploy"]
    end
    
    subgraph "Asset_Validation"
        EXPECTED["Expected Output<br/>Screenshot Reference"]
        ACTUAL["Actual Output<br/>Browser View"]
        MATCH["Visual Validation<br/>Success Criteria"]
    end
    
    subgraph "Troubleshooting"
        MISMATCH["Output Differs<br/>from Assets"]
        DEBUG["Check Configuration<br/>Model Loading"]
        FIX["Adjust Parameters<br/>Re-test"]
    end
    
    SETUP --> DEMO
    DEMO --> ACTUAL
    EXPECTED --> MATCH
    ACTUAL --> MATCH
    MATCH -->|Pass| DEPLOY
    MATCH -->|Fail| MISMATCH
    MISMATCH --> DEBUG
    DEBUG --> FIX
    FIX --> DEMO
```

Sources: [web_demo.py](), [web_demo2.py]()

## Asset Maintenance and Updates

The demonstration assets require periodic updates to reflect model improvements and interface changes.

### Update Triggers

- **Model Version Updates** - New ChatGLM releases require fresh demonstration captures
- **Interface Modifications** - Changes to `web_demo.py` or `web_demo2.py` necessitate new screenshots
- **Performance Improvements** - Enhanced responses warrant new comparison assets
- **Bug Fixes** - Corrected outputs should replace outdated examples

### Asset Generation Process

When updating assets, maintainers should:

1. Ensure consistent testing environment matching deployment requirements
2. Use representative questions that showcase key capabilities  
3. Capture high-quality screenshots at standard resolutions
4. Document the exact model configuration and parameters used
5. Maintain version history for comparison purposes

Sources: [web_demo.py](), [web_demo2.py](), [resources/]()