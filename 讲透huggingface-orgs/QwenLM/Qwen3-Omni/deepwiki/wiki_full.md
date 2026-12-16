# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/Qwen3_Omni.pdf](assets/Qwen3_Omni.pdf)

</details>



This document provides a comprehensive introduction to the Qwen3-Omni repository, which implements a multimodal AI foundation model system capable of processing text, images, audio, and video inputs while generating both text and speech outputs. The system supports real-time streaming interactions and includes multiple specialized model variants for different use cases.

For detailed installation and setup instructions, see [Installation & Setup](#2.1). For specific deployment configurations, see [Docker Deployment](#6.1). For interactive interfaces and demos, see [User Interfaces](#4).

## System Purpose and Capabilities

Qwen3-Omni is designed as an end-to-end multilingual omni-modal foundation model that processes diverse input modalities and delivers real-time responses. The system features a novel MoE-based Thinker-Talker architecture with specialized components for reasoning and speech generation.

Key capabilities include:
- **Multimodal Processing**: Native support for text, images, audio, and video inputs
- **Multilingual Support**: 119 text languages, 19 speech input languages, 10 speech output languages  
- **Real-time Interaction**: Low-latency streaming with natural turn-taking
- **Flexible Deployment**: Multiple backend options including Transformers and vLLM
- **Specialized Variants**: Purpose-built models for instruction-following, reasoning, and audio captioning

Sources: [README.md:65-80]()

## Core Architecture Overview

```mermaid
graph TB
    subgraph "Input Processing"
        TextInput["Text Input<br/>(119 languages)"]
        AudioInput["Audio Input<br/>(19 languages)"]  
        ImageInput["Image Input"]
        VideoInput["Video Input"]
        ProcessorUtils["qwen_omni_utils.process_mm_info()"]
    end
    
    subgraph "Model Processing Pipeline"
        Processor["Qwen3OmniMoeProcessor"]
        ModelCore["Qwen3OmniMoeForConditionalGeneration"]
        ThinkerComponent["Thinker Component<br/>(MoE Architecture)"]
        TalkerComponent["Talker Component<br/>(Speech Generation)"]
    end
    
    subgraph "Output Generation"
        TextOutput["Text Output<br/>(Multilingual)"]
        AudioOutput["Audio Output<br/>(10 languages, 3 voices)"]
    end
    
    subgraph "Backend Systems"
        TransformersBackend["Transformers Backend"]
        VLLMBackend["vLLM Backend"] 
        DashScopeAPI["DashScope API"]
    end
    
    TextInput --> ProcessorUtils
    AudioInput --> ProcessorUtils
    ImageInput --> ProcessorUtils
    VideoInput --> ProcessorUtils
    
    ProcessorUtils --> Processor
    Processor --> ModelCore
    ModelCore --> ThinkerComponent
    ThinkerComponent --> TalkerComponent
    
    ThinkerComponent --> TextOutput
    TalkerComponent --> AudioOutput
    
    ModelCore --> TransformersBackend
    ModelCore --> VLLMBackend
    ModelCore --> DashScopeAPI
```

The architecture separates multimodal input processing, core model inference, and output generation into distinct components that can be configured for different deployment scenarios.

Sources: [README.md:81-86](), [README.md:263-276](), [README.md:504-576]()

## Model Variants and Specializations

```mermaid
graph LR
    subgraph "Model Variants"
        InstrcutModel["Qwen3-Omni-30B-A3B-Instruct<br/>Full Thinker + Talker"]
        ThinkingModel["Qwen3-Omni-30B-A3B-Thinking<br/>Thinker Only (CoT)"]
        CaptionerModel["Qwen3-Omni-30B-A3B-Captioner<br/>Audio Captioning Specialist"]
        FlashInstruct["Qwen3-Omni-Flash-Instruct<br/>Optimized Variant"]
        FlashThinking["Qwen3-Omni-Flash-Thinking<br/>Optimized CoT Variant"]
    end
    
    subgraph "Core Components"
        ThinkerArch["Thinker Architecture<br/>(MoE Reasoning)"]
        TalkerArch["Talker Architecture<br/>(Speech Synthesis)"]
        MultiCodebook["Multi-Codebook Design<br/>(Low Latency)"]
    end
    
    subgraph "Use Cases"
        ConversationalAI["Conversational AI<br/>Real-time Interaction"]
        ReasoningTasks["Complex Reasoning<br/>Chain-of-Thought"]
        AudioAnalysis["Audio Captioning<br/>Detailed Description"]
        ProductionDeploy["Production Deployment<br/>High Throughput"]
    end
    
    InstrcutModel --> ThinkerArch
    InstrcutModel --> TalkerArch
    ThinkingModel --> ThinkerArch
    CaptionerModel --> ThinkerArch
    FlashInstruct --> ThinkerArch
    FlashInstruct --> TalkerArch  
    FlashThinking --> ThinkerArch
    
    ThinkerArch --> MultiCodebook
    TalkerArch --> MultiCodebook
    
    InstrcutModel --> ConversationalAI
    ThinkingModel --> ReasoningTasks
    CaptionerModel --> AudioAnalysis
    FlashInstruct --> ProductionDeploy
    FlashThinking --> ProductionDeploy
```

Each model variant is optimized for specific use cases while sharing the core Thinker-Talker architecture. The Instruct model provides the complete experience with both reasoning and speech capabilities, while specialized variants focus on particular strengths.

Sources: [README.md:207-212](), [README.md:73-74]()

## Processing Pipeline and Data Flow

```mermaid
flowchart TD
    subgraph "Input Stage"
        RawInputs["Raw Multimodal Inputs<br/>(Text, Audio, Image, Video)"]
        ProcessMM["process_mm_info()<br/>(qwen_omni_utils)"]
        ChatTemplate["processor.apply_chat_template()"]
    end
    
    subgraph "Preprocessing Stage"  
        ProcessorInputs["processor()<br/>(Qwen3OmniMoeProcessor)"]
        TensorPrep["Tensor Preparation<br/>(return_tensors='pt')"]
        AudioInVideo["use_audio_in_video<br/>(Configuration)"]
    end
    
    subgraph "Model Inference Stage"
        ModelGenerate["model.generate()<br/>(Qwen3OmniMoeForConditionalGeneration)"]
        ThinkerProcess["Thinker Processing<br/>(thinker_return_dict_in_generate)"]
        TalkerProcess["Talker Processing<br/>(return_audio parameter)"]
        SpeakerConfig["Speaker Selection<br/>(Ethan/Chelsie/Aiden)"]
    end
    
    subgraph "Output Stage"
        TextDecoding["processor.batch_decode()<br/>(skip_special_tokens)"]
        AudioWrite["soundfile.write()<br/>(24000 Hz sampling)"]
        StreamingOutput["Real-time Streaming<br/>(Low-latency)"]
    end
    
    RawInputs --> ProcessMM
    ProcessMM --> ChatTemplate
    ChatTemplate --> ProcessorInputs
    ProcessorInputs --> TensorPrep
    TensorPrep --> AudioInVideo
    AudioInVideo --> ModelGenerate
    ModelGenerate --> ThinkerProcess
    ThinkerProcess --> TalkerProcess
    TalkerProcess --> SpeakerConfig
    SpeakerConfig --> TextDecoding
    SpeakerConfig --> AudioWrite
    TextDecoding --> StreamingOutput
    AudioWrite --> StreamingOutput
```

The processing pipeline handles multimodal inputs through a standardized flow that converts raw data into model-ready tensors, processes them through the Thinker-Talker architecture, and generates synchronized text and audio outputs.

Sources: [README.md:278-320](), [README.md:794-821]()

## Deployment Architectures

```mermaid
graph TB
    subgraph "Development Environment"
        LocalDev["Local Development<br/>(Transformers Backend)"]
        JupyterNB["Jupyter Notebooks<br/>(cookbooks/*.ipynb)"]
        WebDemoLocal["web_demo.py<br/>(Local Web UI)"]
        CaptionerDemo["web_demo_captioner.py<br/>(Captioner Interface)"]
    end
    
    subgraph "Production Environment"
        VLLMServe["vLLM Serve<br/>(High Throughput)"]
        DockerContainer["Docker Container<br/>(qwenllm/qwen3-omni)"]
        DashScopeCloud["DashScope API<br/>(Cloud Service)"]
    end
    
    subgraph "User Access Points"
        HFSpaces["Hugging Face Spaces<br/>(Online Demo)"]
        ModelScope["ModelScope Studio<br/>(Online Demo)"]
        QwenChat["Qwen Chat<br/>(Real-time Interaction)"]
        CLIAPI["CLI/API Access<br/>(curl, Python SDK)"]
    end
    
    subgraph "Backend Infrastructure"
        TransformersEngine["Transformers Engine<br/>(Full Features)"]
        VLLMEngine["vLLM Engine<br/>(Optimized Inference)"]
        FlashAttention["FlashAttention 2<br/>(Memory Optimization)"]
        MultiGPU["Multi-GPU Support<br/>(tensor_parallel_size)"]
    end
    
    LocalDev --> TransformersEngine
    JupyterNB --> TransformersEngine
    WebDemoLocal --> TransformersEngine
    WebDemoLocal --> VLLMEngine
    CaptionerDemo --> TransformersEngine
    
    VLLMServe --> VLLMEngine
    DockerContainer --> VLLMEngine
    DockerContainer --> TransformersEngine
    DashScopeCloud --> VLLMEngine
    
    HFSpaces --> DashScopeCloud
    ModelScope --> DashScopeCloud
    QwenChat --> DashScopeCloud
    CLIAPI --> VLLMServe
    CLIAPI --> DashScopeCloud
    
    TransformersEngine --> FlashAttention
    VLLMEngine --> FlashAttention
    VLLMEngine --> MultiGPU
```

The system supports multiple deployment patterns from local development to production cloud services, with backend engines optimized for different performance and feature requirements.

Sources: [README.md:484-503](), [README.md:884-919](), [README.md:741-750]()

## Repository Structure and Components

The repository is organized into several key components that support different aspects of the system:

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| **Model Implementation** | Core model classes and processing | `Qwen3OmniMoeForConditionalGeneration`, `Qwen3OmniMoeProcessor` |
| **Web Interfaces** | Interactive demos and UIs | `web_demo.py`, `web_demo_captioner.py` |
| **Utility Libraries** | Input processing and utilities | `qwen_omni_utils` package |
| **Example Notebooks** | Usage demonstrations | `cookbooks/*.ipynb` (18 different use cases) |
| **Deployment Config** | Containerization and deployment | `docker/Dockerfile-omni-3-cu124` |
| **Documentation** | Technical specifications | `assets/Qwen3_Omni.pdf`, `README.md` |

The cookbook examples span multiple categories including audio processing (speech recognition, translation, music analysis), visual processing (OCR, object grounding, video analysis), and multimodal applications (audio-visual dialogue, function calling).

Sources: [README.md:87-197](), [README.md:884-919]()

## Integration with External Systems

```mermaid
graph LR
    subgraph "Model Repositories"
        HuggingFace["Hugging Face Hub<br/>(Model Distribution)"]
        ModelScopeHub["ModelScope Hub<br/>(China Distribution)"]
    end
    
    subgraph "Inference Backends"
        HFTransformers["Hugging Face Transformers<br/>(github.com/huggingface/transformers)"]
        VLLMFork["vLLM Fork<br/>(github.com/wangxiongts/vllm)"]
        DashScopeService["DashScope Service<br/>(Alibaba Cloud)"]
    end
    
    subgraph "Development Tools"
        GradioUI["Gradio Framework<br/>(Web Interface)"]
        JupyterEnv["Jupyter Environment<br/>(Cookbook Execution)"]
        DockerHub["Docker Hub<br/>(qwenllm/qwen3-omni)"]
    end
    
    subgraph "External Dependencies"
        FlashAttn["FlashAttention 2<br/>(Memory Optimization)"]
        SoundFile["soundfile Library<br/>(Audio I/O)"]
        FFmpeg["FFmpeg<br/>(Media Processing)"]
        CUDA["CUDA Toolkit<br/>(GPU Acceleration)"]
    end
    
    HuggingFace --> HFTransformers
    ModelScopeHub --> HFTransformers
    HFTransformers --> FlashAttn
    VLLMFork --> CUDA
    VLLMFork --> FlashAttn
    
    GradioUI --> HFTransformers
    GradioUI --> VLLMFork
    JupyterEnv --> HFTransformers
    DockerHub --> VLLMFork
    
    SoundFile --> HFTransformers
    FFmpeg --> GradioUI
```

The system integrates with established ML infrastructure and tools, leveraging proven frameworks while providing specialized optimizations for multimodal processing.

Sources: [README.md:233-252](), [README.md:487-503](), [README.md:841-843]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-omni-3-cu124](docker/Dockerfile-omni-3-cu124)

</details>



This page provides an overview of how to get started with Qwen3-Omni, covering the essential concepts, model variants, and usage patterns needed to begin working with the system. For detailed installation instructions, see [Installation & Setup](#2.1). For immediate hands-on examples, see [Quick Start Guide](#2.2).

For information about the overall system architecture and design principles, see [Core System Architecture](#3). For production deployment considerations, see [Deployment & Infrastructure](#6).

## Overview of Qwen3-Omni System

Qwen3-Omni is a natively end-to-end multilingual omni-modal foundation model that processes multiple input modalities (text, images, audio, video) and generates both text and speech outputs. The system is built around a novel MoE-based Thinker-Talker architecture that enables real-time multimodal interactions.

### Getting Started Workflow

```mermaid
graph TD
    A["Start: Choose Use Case"] --> B["Select Model Variant"]
    B --> C["Choose Backend"]
    C --> D["Install Dependencies"]
    D --> E["Download Model"]
    E --> F["Initialize System"]
    F --> G["Process Inputs"]
    G --> H["Generate Outputs"]
    
    B --> B1["Qwen3-Omni-30B-A3B-Instruct<br/>Full multimodal + audio output"]
    B --> B2["Qwen3-Omni-30B-A3B-Thinking<br/>Text output + reasoning"]
    B --> B3["Qwen3-Omni-30B-A3B-Captioner<br/>Audio captioning specialist"]
    
    C --> C1["Transformers Backend<br/>Complete features"]
    C --> C2["vLLM Backend<br/>High throughput"]
    C --> C3["DashScope API<br/>Cloud service"]
    
    F --> F1["Qwen3OmniMoeForConditionalGeneration"]
    F --> F2["Qwen3OmniMoeProcessor"]
    F --> F3["process_mm_info"]
```

Sources: [README.md:199-875]()

## Model Variants and Selection

Qwen3-Omni provides three specialized model variants, each optimized for different use cases:

| Model Variant | Primary Use Case | Key Features | Code Identifier |
|---------------|------------------|--------------|-----------------|
| **Instruct** | Interactive multimodal applications | Thinker + Talker components, audio output | `Qwen/Qwen3-Omni-30B-A3B-Instruct` |
| **Thinking** | Complex reasoning tasks | Chain-of-thought reasoning, text-only output | `Qwen/Qwen3-Omni-30B-A3B-Thinking` |
| **Captioner** | Audio description tasks | Specialized for detailed audio captioning | `Qwen/Qwen3-Omni-30B-A3B-Captioner` |

### Core System Components

```mermaid
graph LR
    subgraph "Input Processing"
        A["process_mm_info"]
        B["Qwen3OmniMoeProcessor"]
    end
    
    subgraph "Model Execution"
        C["Qwen3OmniMoeForConditionalGeneration"]
        D["Thinker Component"]
        E["Talker Component"]
    end
    
    subgraph "Output Generation"
        F["Text Output"]
        G["Audio Output"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    D --> F
    E --> G
    
    A -.->|"conversation parameter"| A1["List of message dicts"]
    B -.->|"apply_chat_template"| B1["Formatted prompt text"]
    C -.->|"generate method"| C1["text_ids, audio tensors"]
```

Sources: [README.md:207-211](), [README.md:260-320]()

## Backend Options

Qwen3-Omni supports three primary backend options, each with different capabilities and performance characteristics:

### Backend Comparison

| Backend | Installation Complexity | Performance | Audio Output | Batch Processing |
|---------|------------------------|-------------|--------------|------------------|
| **Transformers** | Medium | Slower | ✅ Full support | ✅ Limited |
| **vLLM** | Higher | Faster | ⚠️ Coming soon | ✅ Optimized |
| **DashScope API** | Minimal | Cloud-optimized | ✅ Full support | ✅ Scalable |

### Backend Selection Flow

```mermaid
graph TD
    A["Need Audio Output?"] --> A1["Yes"]
    A --> A2["No"]
    
    A1 --> B1["Local Deployment?"]
    A2 --> B2["High Throughput?"]
    
    B1 --> B1Y["Yes: Use Transformers Backend<br/>Qwen3OmniMoeForConditionalGeneration"]
    B1 --> B1N["No: Use DashScope API<br/>Cloud-based inference"]
    
    B2 --> B2Y["Yes: Use vLLM Backend<br/>LLM class from vllm"]
    B2 --> B2N["No: Use Transformers Backend<br/>Qwen3OmniMoeForConditionalGeneration"]
```

Sources: [README.md:229-253](), [README.md:484-503](), [README.md:741-750]()

## Basic Usage Patterns

### Essential Imports and Initialization

The core Qwen3-Omni workflow requires importing key classes and utilities:

```python
# Core model classes
from transformers import Qwen3OmniMoeForConditionalGeneration, Qwen3OmniMoeProcessor

# Multimodal input processing
from qwen_omni_utils import process_mm_info

# Audio output handling  
import soundfile as sf
```

### Conversation Format

All interactions use a standardized conversation format with typed content:

```python
conversation = [
    {
        "role": "user",
        "content": [
            {"type": "image", "image": "path/to/image.jpg"},
            {"type": "audio", "audio": "path/to/audio.wav"},
            {"type": "text", "text": "Your question here"}
        ]
    }
]
```

### Model Loading Patterns

Different model variants require specific loading approaches:

```python
# For Instruct model with full capabilities
model = Qwen3OmniMoeForConditionalGeneration.from_pretrained(
    "Qwen/Qwen3-Omni-30B-A3B-Instruct",
    dtype="auto",
    device_map="auto",
    attn_implementation="flash_attention_2"
)

# Disable talker to save memory (text-only output)
model.disable_talker()  # Saves ~10GB GPU memory
```

Sources: [README.md:256-320](), [README.md:430-451]()

## Web Interface Access

Qwen3-Omni provides multiple interface options for immediate testing:

### Local Web Demos

| Demo Type | Script | Model Support | Primary Use |
|-----------|--------|---------------|-------------|
| **Full Demo** | `web_demo.py` | All variants | Complete multimodal interaction |
| **Captioner Demo** | `web_demo_captioner.py` | Captioner model | Audio captioning tasks |

### Docker Deployment

The system includes a pre-configured Docker image with all dependencies:

```bash
# Pull and run official Docker image
docker run --gpus all --name qwen3-omni \
    -v /path/to/workspace:/data/shared/Qwen3-Omni \
    -p 8901:80 \
    qwenllm/qwen3-omni:3-cu124
```

Sources: [README.md:847-875](), [README.md:884-919](), [docker/Dockerfile-omni-3-cu124:1-93]()

## Memory Requirements

Understanding GPU memory requirements is crucial for deployment planning:

| Model Variant | Precision | 15s Video | 30s Video | 60s Video | 120s Video |
|---------------|-----------|-----------|-----------|-----------|------------|
| **Instruct** | BF16 | 78.85 GB | 88.52 GB | 107.74 GB | 144.81 GB |
| **Thinking** | BF16 | 68.74 GB | 77.79 GB | 95.76 GB | 131.65 GB |

The Instruct model includes both `thinker` and `talker` components, while the Thinking model includes only the `thinker` component, resulting in lower memory usage.

Sources: [README.md:754-760]()

## Next Steps

After understanding these foundational concepts:

1. **Installation**: Follow detailed setup instructions in [Installation & Setup](#2.1)
2. **Quick Start**: Try hands-on examples in [Quick Start Guide](#2.2)
3. **Architecture**: Learn about system internals in [Core System Architecture](#3)
4. **Examples**: Explore practical applications in [Use Cases & Examples](#5)
5. **Deployment**: Plan production deployment using [Deployment & Infrastructure](#6)

For immediate experimentation without local setup, visit the online demos at Hugging Face Spaces or ModelScope Studio, or try the real-time interaction at Qwen Chat.

Sources: [README.md:825-831]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-omni-3-cu124](docker/Dockerfile-omni-3-cu124)

</details>



This document provides comprehensive instructions for installing and configuring the Qwen3-Omni multimodal AI system. It covers different deployment backends, dependency management, and environment setup procedures required to run Qwen3-Omni models locally or in production environments.

For information about basic usage after installation, see [Quick Start Guide](#2.2). For production deployment considerations, see [Docker Deployment](#6.1) and [Production Considerations](#6.2).

## System Requirements

Qwen3-Omni requires significant computational resources due to its multimodal architecture and MoE (Mixture of Experts) design. The system supports multiple backends with varying resource requirements.

### Hardware Requirements

| Component | Minimum Specification | Recommended |
|-----------|----------------------|-------------|
| GPU Memory | 68GB (Thinking model) | 78GB+ (Instruct model) |
| System RAM | 32GB | 64GB+ |
| Storage | 100GB free space | 200GB+ SSD |
| CUDA | Compatible GPU | CUDA 12.1+ |

### Software Prerequisites

The following software must be installed on the host system:

- Linux-based operating system (Ubuntu 22.04+ recommended)
- Python 3.8+
- CUDA drivers and toolkit
- `ffmpeg` for audio/video processing
- Git and Git LFS

Sources: [README.md:754-760]()

## Installation Architecture Overview

```mermaid
graph TD
    subgraph "Installation Methods"
        Docker["Docker Container<br/>qwenllm/qwen3-omni"]
        Transformers["Transformers Backend<br/>Local Installation"]
        vLLM["vLLM Backend<br/>High Performance"]
    end
    
    subgraph "Core Dependencies"
        HF["huggingface/transformers<br/>(from source)"]
        Utils["qwen-omni-utils<br/>Multimodal processing"]
        FlashAttn["flash-attn<br/>Memory optimization"]
        Accelerate["accelerate<br/>Model loading"]
    end
    
    subgraph "Backend-Specific"
        vLLMRepo["wangxiongts/vllm<br/>qwen3_omni branch"]
        Gradio["gradio==5.44.1<br/>Web interface"]
        AudioLibs["soundfile, librosa<br/>Audio processing"]
    end
    
    subgraph "Model Variants"
        Instruct["Qwen3-Omni-30B-A3B-Instruct<br/>Full thinker + talker"]
        Thinking["Qwen3-Omni-30B-A3B-Thinking<br/>Thinker only"]
        Captioner["Qwen3-Omni-30B-A3B-Captioner<br/>Audio captioning specialist"]
    end
    
    Docker --> HF
    Docker --> Utils
    Docker --> vLLMRepo
    
    Transformers --> HF
    Transformers --> Utils
    Transformers --> FlashAttn
    
    vLLM --> vLLMRepo
    vLLM --> HF
    vLLM --> Utils
    
    HF --> Instruct
    HF --> Thinking
    HF --> Captioner
```

Sources: [README.md:199-227](), [docker/Dockerfile-omni-3-cu124:71-89]()

## Transformers Backend Installation

The Transformers backend provides full feature support including audio output generation, but with slower inference speeds due to the MoE architecture.

### Basic Installation

```bash
# Create new Python environment (recommended)
# pip uninstall transformers  # if already installed

# Install Transformers from source (required for Qwen3-Omni)
pip install git+https://github.com/huggingface/transformers
pip install accelerate
```

### Multimodal Utilities

Install the utility package for handling various input formats:

```bash
pip install qwen-omni-utils -U
```

The `qwen-omni-utils` package provides the `process_mm_info` function for handling base64, URLs, and interleaved audio, images, and videos.

### Flash Attention (Optional but Recommended)

```bash
pip install -U flash-attn --no-build-isolation
```

Flash Attention 2 significantly reduces GPU memory usage and requires compatible hardware with models loaded in `torch.float16` or `torch.bfloat16`.

### Installation Verification

```python
from transformers import Qwen3OmniMoeForConditionalGeneration, Qwen3OmniMoeProcessor
from qwen_omni_utils import process_mm_info

# Test model loading
model = Qwen3OmniMoeForConditionalGeneration.from_pretrained(
    "Qwen/Qwen3-Omni-30B-A3B-Thinking",
    dtype="auto",
    device_map="auto"
)
processor = Qwen3OmniMoeProcessor.from_pretrained("Qwen/Qwen3-Omni-30B-A3B-Thinking")
```

Sources: [README.md:231-255](), [README.md:242-246](), [README.md:248-254]()

## vLLM Backend Installation

The vLLM backend is recommended for production deployments and high-throughput scenarios, offering significantly faster inference through optimized batch processing.

### Environment Setup

```bash
# Clone vLLM with Qwen3-Omni support
git clone -b qwen3_omni https://github.com/wangxiongts/vllm.git
cd vllm

# Install build dependencies
pip install -r requirements/build.txt
pip install -r requirements/cuda.txt
```

### vLLM Compilation

```bash
# Set precompiled wheel location
export VLLM_PRECOMPILED_WHEEL_LOCATION=https://wheels.vllm.ai/a5dd03c1ebc5e4f56f3c9d3dc0436e9c582c978f/vllm-0.9.2-cp38-abi3-manylinux1_x86_64.whl

# Install with precompiled components (faster)
VLLM_USE_PRECOMPILED=1 pip install -e . -v --no-build-isolation

# Alternative: build from source if undefined symbol errors occur
# pip install -e . -v
```

### Additional Dependencies

```bash
# Install Transformers and utilities
pip install git+https://github.com/huggingface/transformers
pip install accelerate qwen-omni-utils -U
pip install -U flash-attn --no-build-isolation
```

### vLLM Configuration

```python
import os
from vllm import LLM, SamplingParams

# Disable vLLM engine v1 (not supported yet)
os.environ['VLLM_USE_V1'] = '0'

llm = LLM(
    model="Qwen/Qwen3-Omni-30B-A3B-Instruct",
    trust_remote_code=True,
    gpu_memory_utilization=0.95,
    tensor_parallel_size=torch.cuda.device_count(),
    limit_mm_per_prompt={'image': 3, 'video': 3, 'audio': 3},
    max_num_seqs=8,
    max_model_len=32768
)
```

Sources: [README.md:487-503](), [README.md:524-531](), [README.md:518-520]()

## Docker Installation

Docker provides the simplest deployment method with a pre-configured environment including all dependencies.

### Docker Environment Architecture

```mermaid
graph TB
    subgraph "Host System"
        HostGPU["NVIDIA GPU<br/>CUDA Drivers"]
        HostStorage["/path/to/workspace<br/>Model storage"]
        HostPort["Port 8901<br/>Web access"]
    end
    
    subgraph "Docker Container qwenllm/qwen3-omni:3-cu124"
        ContainerRuntime["Ubuntu 22.04<br/>CUDA 12.4.0"]
        
        subgraph "Installed Components"
            Python["Python 3.x"]
            vLLMInstalled["vLLM qwen3_omni branch"]
            TransformersInstalled["transformers (from source)"]
            UtilsInstalled["qwen-omni-utils"]
            FlashAttnInstalled["flash-attn"]
            GradioInstalled["gradio==5.44.1"]
            AudioLibsInstalled["soundfile, librosa, av"]
            SystemTools["git, git-lfs, ffmpeg, cmake"]
        end
        
        ContainerWorkdir["/data/shared/Qwen3-Omni<br/>Working directory"]
        ContainerPort["Port 80<br/>Internal service"]
    end
    
    HostGPU --> ContainerRuntime
    HostStorage --> ContainerWorkdir
    HostPort --> ContainerPort
    
    ContainerRuntime --> Python
    Python --> vLLMInstalled
    Python --> TransformersInstalled
    Python --> UtilsInstalled
    Python --> FlashAttnInstalled
    Python --> GradioInstalled
    Python --> AudioLibsInstalled
    ContainerRuntime --> SystemTools
```

### Container Deployment

```bash
# Set local workspace and port configuration
LOCAL_WORKDIR=/path/to/your/workspace
HOST_PORT=8901
CONTAINER_PORT=80

# Pull and run container
docker run --gpus all --name qwen3-omni \
    -v /var/run/docker.sock:/var/run/docker.sock \
    -p $HOST_PORT:$CONTAINER_PORT \
    --mount type=bind,source=$LOCAL_WORKDIR,target=/data/shared/Qwen3-Omni \
    --shm-size=4gb \
    -it qwenllm/qwen3-omni:3-cu124
```

### Container Management

```bash
# Re-enter existing container
docker start qwen3-omni
docker exec -it qwen3-omni bash

# Remove container
docker rm -f qwen3-omni
```

### Service Configuration

Services inside the container must bind to `0.0.0.0` for proper port forwarding:

```bash
# Inside container - start web demo
python web_demo.py -c Qwen/Qwen3-Omni-30B-A3B-Instruct \
    --server-port 80 --server-name 0.0.0.0
```

Sources: [README.md:886-919](), [README.md:901-906](), [docker/Dockerfile-omni-3-cu124:1-93]()

## Model Download and Management

### Model Variants and Selection

| Model Name | Description | Use Case |
|------------|-------------|----------|
| `Qwen3-Omni-30B-A3B-Instruct` | Full model with thinker + talker | Complete multimodal interaction |
| `Qwen3-Omni-30B-A3B-Thinking` | Thinker component only | Text-only output, CoT reasoning |
| `Qwen3-Omni-30B-A3B-Captioner` | Specialized audio captioning | Detailed audio descriptions |

### Download Methods

#### Automatic Download
Models are automatically downloaded during first use when specifying the model name in code.

#### Manual Download

```bash
# Using ModelScope (recommended for Mainland China)
pip install -U modelscope
modelscope download --model Qwen/Qwen3-Omni-30B-A3B-Instruct \
    --local_dir ./Qwen3-Omni-30B-A3B-Instruct

# Using Hugging Face
pip install -U "huggingface_hub[cli]"
huggingface-cli download Qwen/Qwen3-Omni-30B-A3B-Instruct \
    --local-dir ./Qwen3-Omni-30B-A3B-Instruct
```

Sources: [README.md:207-227](), [README.md:215-227]()

## Web Interface Setup

### Dependencies Installation

```bash
pip install gradio==5.44.1 gradio_client==1.12.1 soundfile==0.13.1
```

### Demo Launching

```bash
# Instruct model with vLLM backend
python web_demo.py -c Qwen/Qwen3-Omni-30B-A3B-Instruct

# Instruct model with Transformers backend and audio generation
python web_demo.py -c Qwen/Qwen3-Omni-30B-A3B-Instruct \
    --use-transformers --generate-audio --flash-attn2

# Thinking model
python web_demo.py -c Qwen/Qwen3-Omni-30B-A3B-Thinking

# Audio captioner demo
python web_demo_captioner.py -c Qwen/Qwen3-Omni-30B-A3B-Captioner
```

### Web Demo Architecture

```mermaid
graph LR
    subgraph "Frontend Interface"
        Browser["Web Browser<br/>localhost:8901"]
        GradioUI["gradio==5.44.1<br/>User Interface"]
    end
    
    subgraph "Demo Applications"
        MainDemo["web_demo.py<br/>Full multimodal interface"]
        CaptionerDemo["web_demo_captioner.py<br/>Audio captioning interface"]
    end
    
    subgraph "Backend Processing"
        TransformersBackend["Qwen3OmniMoeForConditionalGeneration<br/>Full features + audio output"]
        vLLMBackend["vLLM LLM<br/>High performance, text only"]
    end
    
    subgraph "Model Processing"
        Processor["Qwen3OmniMoeProcessor<br/>Input preprocessing"]
        ModelGenerate["model.generate()<br/>Inference execution"]
        AudioUtils["soundfile, librosa<br/>Audio I/O"]
    end
    
    Browser --> GradioUI
    GradioUI --> MainDemo
    GradioUI --> CaptionerDemo
    
    MainDemo --> TransformersBackend
    MainDemo --> vLLMBackend
    CaptionerDemo --> TransformersBackend
    CaptionerDemo --> vLLMBackend
    
    TransformersBackend --> Processor
    vLLMBackend --> Processor
    Processor --> ModelGenerate
    ModelGenerate --> AudioUtils
```

Sources: [README.md:842-874](), [README.md:877-880]()

## Environment Configuration

### Memory Optimization

The Instruct model can be configured to save GPU memory by disabling the talker component:

```python
model = Qwen3OmniMoeForConditionalGeneration.from_pretrained(
    "Qwen/Qwen3-Omni-30B-A3B-Instruct",
    dtype="auto",
    device_map="auto"
)
model.disable_talker()  # Saves ~10GB GPU memory
```

### Multi-GPU Configuration

```python
# vLLM with tensor parallelism
llm = LLM(
    model="Qwen/Qwen3-Omni-30B-A3B-Instruct",
    tensor_parallel_size=torch.cuda.device_count(),
    gpu_memory_utilization=0.95
)
```

### Environment Variables

```bash
# Disable vLLM engine v1 (required)
export VLLM_USE_V1=0

# Compilation optimization
export MAX_JOBS=32
export NVCC_THREADS=2
export CCACHE_DIR=/root/.cache/ccache
```

Sources: [README.md:431-439](), [README.md:525-527](), [docker/Dockerfile-omni-3-cu124:51-53]()

## Troubleshooting Common Issues

### Installation Problems

| Issue | Solution |
|-------|----------|
| Transformers compatibility | Install from source: `pip install git+https://github.com/huggingface/transformers` |
| vLLM undefined symbols | Use `pip install -e . -v` instead of precompiled wheel |
| Flash Attention build failure | Ensure compatible GPU architecture and CUDA version |
| Out of memory during model loading | Use `device_map="auto"` and reduce `max_model_len` |

### Runtime Configuration

- Ensure `use_audio_in_video` parameter consistency across processing steps
- Set proper `limit_mm_per_prompt` values in vLLM based on available memory
- Use FlashAttention 2 with `attn_implementation="flash_attention_2"` for memory efficiency

Sources: [README.md:487-503](), [README.md:821-822](), [README.md:248-254]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cookbooks/audio_visual_question.ipynb](cookbooks/audio_visual_question.ipynb)

</details>



This guide provides the essential steps to get Qwen3-Omni running quickly with basic multimodal interactions. It covers installation, model selection, and simple usage examples for text, audio, image, and video inputs. For detailed usage patterns and advanced scenarios, see [Use Cases & Examples](#5). For production deployment considerations, see [Deployment & Infrastructure](#6).

## System Overview

Qwen3-Omni provides end-to-end multimodal AI capabilities through a unified architecture with three model variants and two inference backends. The system processes text, audio, image, and video inputs to generate text and audio outputs.

```mermaid
graph TD
    subgraph "Model Variants"
        A["Qwen3-Omni-30B-A3B-Instruct<br/>Full thinker + talker"]
        B["Qwen3-Omni-30B-A3B-Thinking<br/>Thinker only, CoT reasoning"]
        C["Qwen3-Omni-30B-A3B-Captioner<br/>Audio captioning specialist"]
    end
    
    subgraph "Core Classes"
        D["Qwen3OmniMoeForConditionalGeneration<br/>Main model class"]
        E["Qwen3OmniMoeProcessor<br/>Input preprocessing"]
        F["process_mm_info()<br/>Multimodal utilities"]
    end
    
    subgraph "Inference Backends"
        G["Transformers Backend<br/>Full feature support"]
        H["vLLM Backend<br/>High performance"]
    end
    
    subgraph "Input Processing"
        I["Text Messages"]
        J["Audio Files"]
        K["Image Files"]  
        L["Video Files"]
    end
    
    I --> F
    J --> F
    K --> F
    L --> F
    
    F --> E
    E --> D
    
    A --> G
    B --> G
    C --> G
    
    A --> H
    B --> H
    C --> H
    
    D --> G
```

Sources: [README.md:207-211](), [README.md:263-276](), [cookbooks/audio_visual_question.ipynb:35-57]()

## Model Selection and Download

Choose the appropriate model variant based on your use case:

| Model Name | Class Usage | Capabilities |
|------------|-------------|--------------|
| `Qwen3-Omni-30B-A3B-Instruct` | `Qwen3OmniMoeForConditionalGeneration` | Full multimodal interaction with text and audio output |
| `Qwen3-Omni-30B-A3B-Thinking` | `Qwen3OmniMoeForConditionalGeneration` | Chain-of-thought reasoning, text output only |
| `Qwen3-Omni-30B-A3B-Captioner` | `Qwen3OmniMoeForConditionalGeneration` | Specialized audio captioning |

Models are automatically downloaded when referenced by name, or can be pre-downloaded using:

```bash
# ModelScope (recommended for China)
modelscope download --model Qwen/Qwen3-Omni-30B-A3B-Instruct --local_dir ./model_path

# Hugging Face
huggingface-cli download Qwen/Qwen3-Omni-30B-A3B-Instruct --local-dir ./model_path
```

Sources: [README.md:205-227]()

## Quick Installation

### Transformers Backend
```bash
pip install git+https://github.com/huggingface/transformers
pip install accelerate qwen-omni-utils -U
pip install -U flash-attn --no-build-isolation  # Optional, for memory efficiency
```

### vLLM Backend (Recommended for Performance)
```bash
git clone -b qwen3_omni https://github.com/wangxiongts/vllm.git
cd vllm
pip install -r requirements/build.txt
pip install -r requirements/cuda.txt
VLLM_USE_PRECOMPILED=1 pip install -e . -v --no-build-isolation
pip install git+https://github.com/huggingface/transformers
pip install accelerate qwen-omni-utils -U
```

Sources: [README.md:232-252](), [README.md:487-503]()

## Basic Usage Patterns

The following workflow demonstrates the core interaction pattern across different input types:

```mermaid
graph LR
    subgraph "Input Preparation"
        A["messages = [conversation]"]
        B["process_mm_info()"]
        C["processor.apply_chat_template()"]
    end
    
    subgraph "Model Processing"
        D["processor(text, audio, images, videos)"]
        E["model.generate()"]
    end
    
    subgraph "Output Handling"
        F["processor.batch_decode()"]
        G["audio output (optional)"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
    E --> F
    E --> G
    
    B -.-> H["audios, images, videos"]
    C -.-> I["formatted_text"]
    
    H --> D
    I --> D
```

Sources: [README.md:278-320](), [cookbooks/audio_visual_question.ipynb:59-88]()

### Text and Image Input

```python
from transformers import Qwen3OmniMoeForConditionalGeneration, Qwen3OmniMoeProcessor
from qwen_omni_utils import process_mm_info

MODEL_PATH = "Qwen/Qwen3-Omni-30B-A3B-Instruct"

model = Qwen3OmniMoeForConditionalGeneration.from_pretrained(
    MODEL_PATH, dtype="auto", device_map="auto"
)
processor = Qwen3OmniMoeProcessor.from_pretrained(MODEL_PATH)

conversation = [{
    "role": "user",
    "content": [
        {"type": "image", "image": "path/to/image.jpg"},
        {"type": "text", "text": "What do you see in this image?"}
    ]
}]

text = processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False)
audios, images, videos = process_mm_info(conversation, use_audio_in_video=False)
inputs = processor(text=text, images=images, return_tensors="pt")

text_ids, audio = model.generate(**inputs, return_audio=False)
response = processor.batch_decode(text_ids.sequences[:, inputs["input_ids"].shape[1]:], 
                                 skip_special_tokens=True)[0]
```

Sources: [README.md:258-320]()

### Audio Input with Speech Output

```python
conversation = [{
    "role": "user", 
    "content": [
        {"type": "audio", "audio": "path/to/audio.wav"},
        {"type": "text", "text": "What do you hear in this audio?"}
    ]
}]

# Process with audio output enabled
text_ids, audio = model.generate(**inputs, speaker="Ethan", return_audio=True)

# Save audio output
import soundfile as sf
if audio is not None:
    sf.write("output.wav", audio.reshape(-1).detach().cpu().numpy(), samplerate=24000)
```

Sources: [README.md:304-320](), [README.md:457-478]()

### Video with Audio Processing

```python
conversation = [{
    "role": "user",
    "content": [
        {"type": "video", "video": "path/to/video.mp4"},
        {"type": "text", "text": "Describe what happens in this video."}
    ]
}]

# Enable audio processing from video
audios, images, videos = process_mm_info(conversation, use_audio_in_video=True)
inputs = processor(text=text, videos=videos, audios=audios, 
                  return_tensors="pt", use_audio_in_video=True)
```

Sources: [README.md:794-821](), [cookbooks/audio_visual_question.ipynb:193-212]()

## Key Configuration Options

### Audio Output Control

| Parameter | Description | Usage |
|-----------|-------------|-------|
| `return_audio` | Enable/disable audio generation | `model.generate(return_audio=True)` |
| `speaker` | Voice selection ("Ethan", "Chelsie", "Aiden") | `model.generate(speaker="Ethan")` |
| `model.disable_talker()` | Disable audio completely (saves ~10GB memory) | Called after model initialization |

### Video Audio Processing

| Parameter | Description | Impact |
|-----------|-------------|---------|
| `use_audio_in_video` | Process audio track from video | Must be consistent across `process_mm_info()`, `processor()`, and `model.generate()` |

### Backend-Specific Options

**vLLM Configuration:**
- `limit_mm_per_prompt`: Maximum multimodal inputs per message
- `tensor_parallel_size`: Multi-GPU parallelization
- `max_num_seqs`: Batch processing capacity

**Transformers Configuration:**
- `attn_implementation="flash_attention_2"`: Memory optimization
- `device_map="auto"`: Automatic GPU allocation

Sources: [README.md:428-478](), [README.md:754-821](), [cookbooks/audio_visual_question.ipynb:46-53]()

## Next Steps

- **Explore specific use cases**: See [Audio Processing Examples](#5.1), [Visual Processing Examples](#5.2), and [Multimodal Applications](#5.3)
- **Set up web interface**: Follow [Web Demo Interface](#4.1) for interactive usage
- **Deploy in production**: Review [Docker Deployment](#6.1) and [Production Considerations](#6.2)  
- **Optimize performance**: Compare backends in [Backend Systems](#3.3)

Sources: [README.md:482](), [README.md:835-883]()

---

# Page: Core System Architecture

# Core System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/Qwen3_Omni.pdf](assets/Qwen3_Omni.pdf)

</details>



This document provides a comprehensive overview of Qwen3-Omni's system architecture, covering its core components, design principles, and code organization. The architecture encompasses the model variants, multimodal processing pipeline, backend systems, and interface components that collectively enable Qwen3-Omni's omni-modal capabilities.

For specific deployment configurations and infrastructure setup, see [Deployment & Infrastructure](#6). For detailed usage examples and applications, see [Use Cases & Examples](#5).

## System Overview

Qwen3-Omni implements a novel MoE-based (Mixture of Experts) architecture with a Thinker-Talker design that enables native end-to-end multimodal processing. The system supports text, image, audio, and video inputs while delivering real-time streaming responses in both text and natural speech.

### Core Architecture Diagram

```mermaid
graph TB
    subgraph "Model Components"
        QMFCG["Qwen3OmniMoeForConditionalGeneration"]
        QMP["Qwen3OmniMoeProcessor"]
        Thinker["Thinker Component<br/>(CoT Reasoning)"]
        Talker["Talker Component<br/>(Audio Generation)"]
    end
    
    subgraph "Model Variants"
        Instruct["Qwen3-Omni-30B-A3B-Instruct<br/>(Thinker + Talker)"]
        Thinking["Qwen3-Omni-30B-A3B-Thinking<br/>(Thinker Only)"]
        Captioner["Qwen3-Omni-30B-A3B-Captioner<br/>(Audio Caption Specialist)"]
    end
    
    subgraph "Backend Systems"
        TFBackend["Transformers Backend<br/>(Full Features)"]
        VLLMBackend["vLLM Backend<br/>(High Throughput)"]
    end
    
    subgraph "Interface Layer"
        WebDemo["web_demo.py"]
        WebCaptioner["web_demo_captioner.py"]
        APIAccess["DashScope API"]
    end
    
    QMFCG --> Thinker
    QMFCG --> Talker
    QMP --> QMFCG
    
    Instruct --> Thinker
    Instruct --> Talker
    Thinking --> Thinker
    Captioner --> Thinker
    
    QMFCG --> TFBackend
    QMFCG --> VLLMBackend
    
    TFBackend --> WebDemo
    TFBackend --> WebCaptioner
    VLLMBackend --> WebDemo
    VLLMBackend --> WebCaptioner
    VLLMBackend --> APIAccess
```

**Sources:** [README.md:263-277](), [README.md:514-540](), [README.md:849-874]()

## Core Model Classes

The system's foundation rests on two primary classes that handle model operations and input processing:

### Qwen3OmniMoeForConditionalGeneration

The main model class implementing the MoE architecture with conditional generation capabilities. This class manages both the Thinker and Talker components and supports dynamic component enabling/disabling.

Key capabilities:
- **Thinker/Talker Management**: Methods like `disable_talker()` for memory optimization
- **Generation Control**: Parameters like `return_audio`, `speaker`, `use_audio_in_video`
- **Backend Compatibility**: Works with both Transformers and vLLM backends

### Qwen3OmniMoeProcessor  

Handles multimodal input preprocessing and tokenization across all supported modalities. The processor applies chat templates, manages different input types, and prepares data for model consumption.

**Sources:** [README.md:263-277](), [README.md:431-451]()

## Model Variants Architecture

### Variant Comparison

| Model Variant | Components | Primary Use Case | Audio Output |
|---------------|------------|------------------|--------------|
| `Qwen3-Omni-30B-A3B-Instruct` | Thinker + Talker | Interactive dialogue, full multimodal | Yes |
| `Qwen3-Omni-30B-A3B-Thinking` | Thinker only | Reasoning tasks, analysis | No |
| `Qwen3-Omni-30B-A3B-Captioner` | Thinker only | Audio captioning specialist | No |

### MoE Thinker-Talker Design

```mermaid
graph LR
    subgraph "Input Processing"
        TextInput["Text Input"]
        AudioInput["Audio Input"] 
        ImageInput["Image Input"]
        VideoInput["Video Input"]
    end
    
    subgraph "Thinker Component"
        MOE["MoE Layers"]
        CoT["Chain-of-Thought<br/>Reasoning"]
        TextGen["Text Generation"]
    end
    
    subgraph "Talker Component"
        MultiCodebook["Multi-codebook<br/>Design"]
        AudioGen["Audio Generation"]
        VoiceControl["Voice Selection<br/>(Ethan, Chelsie, Aiden)"]
    end
    
    TextInput --> MOE
    AudioInput --> MOE  
    ImageInput --> MOE
    VideoInput --> MOE
    
    MOE --> CoT
    CoT --> TextGen
    TextGen --> MultiCodebook
    MultiCodebook --> AudioGen
    AudioGen --> VoiceControl
```

The Thinker component handles reasoning and text generation using MoE layers, while the Talker component specializes in audio synthesis with a multi-codebook design for low-latency streaming.

**Sources:** [README.md:73-74](), [README.md:207-211](), [README.md:458-478]()

## Multimodal Processing Pipeline

### Input Modality Support

```mermaid
flowchart TD
    subgraph "Input Types"
        Text["Text Input<br/>119 languages"]
        Audio["Audio Input<br/>19 languages"]  
        Image["Image Input<br/>Various formats"]
        Video["Video Input<br/>+Optional audio track"]
    end
    
    subgraph "Processing Functions"
        ProcessMM["process_mm_info()"]
        ChatTemplate["apply_chat_template()"]
        Processor["Qwen3OmniMoeProcessor"]
    end
    
    subgraph "Model Input"
        InputIds["input_ids"]
        AudioTokens["audio tokens"]
        ImageTokens["image tokens"] 
        VideoTokens["video tokens"]
    end
    
    subgraph "Generation"
        Generate["model.generate()"]
        UseAudioInVideo["use_audio_in_video parameter"]
    end
    
    Text --> ProcessMM
    Audio --> ProcessMM
    Image --> ProcessMM
    Video --> ProcessMM
    
    ProcessMM --> ChatTemplate
    ChatTemplate --> Processor
    
    Processor --> InputIds
    Processor --> AudioTokens
    Processor --> ImageTokens
    Processor --> VideoTokens
    
    InputIds --> Generate
    AudioTokens --> Generate
    ImageTokens --> Generate
    VideoTokens --> Generate
    UseAudioInVideo --> Generate
```

### Key Processing Parameters

- **`use_audio_in_video`**: Controls whether video audio tracks are processed alongside visual content
- **`return_audio`**: Determines if the model generates audio output alongside text
- **`speaker`**: Selects voice characteristics for audio generation (Ethan, Chelsie, Aiden)

**Sources:** [README.md:292-302](), [README.md:794-821](), [README.md:556-572]()

## Backend Systems Architecture

### Transformers vs vLLM Comparison

```mermaid
graph TB
    subgraph "Transformers Backend"
        TFInstall["git+https://github.com/<br/>huggingface/transformers"]
        TFFeatures["Full Feature Support<br/>• Audio generation<br/>• Batch inference<br/>• FlashAttention 2"]
        TFUsage["Direct model.generate()<br/>calls with full control"]
    end
    
    subgraph "vLLM Backend" 
        VLLMInstall["Custom vLLM fork<br/>qwen3_omni branch"]
        VLLMFeatures["High Throughput<br/>• Multi-GPU support<br/>• Tensor parallelism<br/>• Memory optimization"]
        VLLMUsage["LLM class with<br/>sampling parameters"]
    end
    
    subgraph "Performance Characteristics"
        TFPerf["Slower inference<br/>More memory usage<br/>Full functionality"]
        VLLMPerf["Faster inference<br/>Better scaling<br/>Limited audio support"]
    end
    
    TFInstall --> TFFeatures
    TFFeatures --> TFUsage
    TFUsage --> TFPerf
    
    VLLMInstall --> VLLMFeatures  
    VLLMFeatures --> VLLMUsage
    VLLMUsage --> VLLMPerf
```

### Memory Requirements

| Model Variant | Precision | 15s Video | 30s Video | 60s Video | 120s Video |
|---------------|-----------|-----------|-----------|-----------|------------|
| Instruct | BF16 | 78.85 GB | 88.52 GB | 107.74 GB | 144.81 GB |
| Thinking | BF16 | 68.74 GB | 77.79 GB | 95.76 GB | 131.65 GB |

**Sources:** [README.md:484-503](), [README.md:754-760](), [README.md:524-531]()

## Interface Components

### Web Interface Architecture

```mermaid
graph TB
    subgraph "Web Interfaces"
        MainDemo["web_demo.py<br/>Main multimodal interface"]
        CaptionerDemo["web_demo_captioner.py<br/>Audio captioning specialist"]
        GradioFramework["Gradio Framework"]
    end
    
    subgraph "Backend Integration"
        TFMode["--use-transformers flag"]
        VLLMMode["Default vLLM mode"]
        AudioGen["--generate-audio flag"]
        FlashAttn["--flash-attn2 flag"]
    end
    
    subgraph "External Access"
        LocalHost["Local: http://127.0.0.1:8901/"]
        HFSpaces["Hugging Face Spaces"]
        ModelScope["ModelScope Studio"]
        DashScope["DashScope API"]
    end
    
    MainDemo --> GradioFramework
    CaptionerDemo --> GradioFramework
    
    GradioFramework --> TFMode
    GradioFramework --> VLLMMode
    TFMode --> AudioGen
    TFMode --> FlashAttn
    
    MainDemo --> LocalHost
    MainDemo --> HFSpaces
    MainDemo --> ModelScope
    VLLMMode --> DashScope
```

### Command Line Options

The web interfaces support various configuration options:

- **Backend Selection**: `--use-transformers` vs default vLLM
- **Audio Generation**: `--generate-audio` for Transformers backend
- **Performance**: `--flash-attn2` for FlashAttention optimization
- **Network Configuration**: `--server-port`, `--server-name` for deployment

**Sources:** [README.md:849-874](), [README.md:825-833](), [README.md:884-919]()

## Docker Integration

The system provides pre-built Docker containers at `qwenllm/qwen3-omni:3-cu124` with complete runtime environments supporting both Transformers and vLLM backends. Container services must bind to `0.0.0.0` for proper port forwarding from host systems.

**Sources:** [README.md:884-919]()

---

# Page: Model Variants

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cookbooks/omni_captioner.ipynb](cookbooks/omni_captioner.ipynb)

</details>



This page provides detailed technical documentation of the three distinct Qwen3-Omni model variants and their architectural components. It covers the capabilities, use cases, and implementation details of each variant, including the underlying code entities and configuration options.

For information about the overall system architecture and multimodal processing pipeline, see [Multimodal Processing Pipeline](#3.2). For backend configuration and deployment options, see [Backend Systems](#3.3).

## Overview

Qwen3-Omni offers three specialized model variants, each optimized for different use cases and computational requirements. All variants share the same foundational MoE-based architecture but differ in their component configurations and training objectives.

```mermaid
graph TB
    subgraph "Qwen3-Omni Model Variants"
        A["Qwen3-Omni-30B-A3B-Instruct"]
        B["Qwen3-Omni-30B-A3B-Thinking"]  
        C["Qwen3-Omni-30B-A3B-Captioner"]
    end
    
    subgraph "Components"
        D["Thinker Component<br/>Text reasoning & understanding"]
        E["Talker Component<br/>Audio synthesis"]
    end
    
    subgraph "Input Modalities"
        F["Text Input"]
        G["Audio Input"] 
        H["Image Input"]
        I["Video Input"]
    end
    
    subgraph "Output Modalities"
        J["Text Output"]
        K["Audio Output"]
    end
    
    A --> D
    A --> E
    B --> D
    C --> D
    
    F --> A
    G --> A
    H --> A
    I --> A
    
    F --> B
    G --> B
    H --> B
    I --> B
    
    G --> C
    
    A --> J
    A --> K
    B --> J
    C --> J
    
    style A fill:#e1f5fe
    style B fill:#f3e5f5
    style C fill:#fff3e0
```

**Sources:** [README.md:207-211]()

## Instruct Model

The `Qwen3-Omni-30B-A3B-Instruct` model represents the complete multimodal system, incorporating both the Thinker and Talker components for full input-output capabilities.

### Architecture Components

- **Thinker Component**: Handles multimodal understanding and text generation
- **Talker Component**: Synthesizes natural speech output from text representations
- **Total Parameters**: 30B with A3B (audio) specialization
- **Memory Requirements**: ~78.85 GB for 15s video input in BF16 precision

### Supported Capabilities

| Input Modalities | Output Modalities | Key Features |
|------------------|-------------------|--------------|
| Text (119 languages) | Text (multilingual) | Real-time streaming |
| Audio (19 languages) | Audio (10 languages) | Voice customization |
| Images | | Interactive dialogue |
| Videos (with audio) | | Function calling |

### Code Implementation

The Instruct model is instantiated using the `Qwen3OmniMoeForConditionalGeneration` class:

```python
model = Qwen3OmniMoeForConditionalGeneration.from_pretrained(
    "Qwen/Qwen3-Omni-30B-A3B-Instruct",
    dtype="auto",
    device_map="auto",
    attn_implementation="flash_attention_2"
)
```

### Voice Configuration

The model supports three distinct voice profiles controlled via the `speaker` parameter:

| Voice Type | Gender | Characteristics |
|------------|--------|-----------------|
| `"Ethan"` | Male | Bright, upbeat, warm |
| `"Chelsie"` | Female | Honeyed, velvety, gentle |
| `"Aiden"` | Male | Laid-back, boyish charm |

**Sources:** [README.md:266-276](), [README.md:458-478](), [README.md:755-760]()

## Thinking Model

The `Qwen3-Omni-30B-A3B-Thinking` model focuses exclusively on reasoning and understanding, containing only the Thinker component with enhanced chain-of-thought capabilities.

### Architecture Components

- **Thinker Component**: Enhanced reasoning with chain-of-thought processing
- **No Talker Component**: Text-only output for reduced memory footprint
- **Memory Requirements**: ~68.74 GB for 15s video input in BF16 precision
- **Memory Savings**: ~10GB compared to Instruct model

### Use Cases

- Complex reasoning tasks requiring step-by-step analysis
- Mathematical problem solving with detailed explanations
- Multimodal analysis where audio output is not required
- Batch processing scenarios for improved throughput

### Implementation Details

The Thinking model uses the same `Qwen3OmniMoeForConditionalGeneration` class but with audio output capabilities disabled:

```python
model = Qwen3OmniMoeForConditionalGeneration.from_pretrained(
    "Qwen/Qwen3-Omni-30B-A3B-Thinking"
)
# Talker component automatically disabled for Thinking variant
```

### Best Practices

The Thinking model performs optimally when provided with explicit textual instructions alongside multimodal inputs:

```python
messages = [
    {
        "role": "user",
        "content": [
            {"type": "audio", "audio": "/path/to/audio.wav"},
            {"type": "image", "image": "/path/to/image.png"},
            {"type": "video", "video": "/path/to/video.mp4"},
            {"type": "text", "text": "Analyze this audio, image, and video together."}
        ]
    }
]
```

**Sources:** [README.md:210](), [README.md:758](), [README.md:776-792]()

## Captioner Model

The `Qwen3-Omni-30B-A3B-Captioner` model is a specialized variant fine-tuned for high-quality audio captioning tasks.

### Architecture Components

- **Thinker Component**: Specialized for audio understanding and description
- **Fine-tuned Base**: Derived from the Instruct model with task-specific training
- **Input Focus**: Optimized specifically for audio processing
- **Output**: Detailed, low-hallucination text captions

### Specialized Capabilities

- **Detailed Audio Descriptions**: Comprehensive captioning of arbitrary audio inputs
- **Low Hallucination**: Reduced generation of incorrect or fabricated content
- **Multi-domain Audio**: Speech, music, environmental sounds, and mixed audio
- **Professional Use**: Fills critical gap in open-source audio captioning

### Integration

The Captioner model uses the same class structure but with specialized model weights:

```python
model = Qwen3OmniMoeForConditionalGeneration.from_pretrained(
    "Qwen/Qwen3-Omni-30B-A3B-Captioner"
)
processor = Qwen3OmniMoeProcessor.from_pretrained(
    "Qwen/Qwen3-Omni-30B-A3B-Captioner"
)
```

### Application Areas

- Audio content transcription and analysis
- Accessibility applications for hearing-impaired users
- Media indexing and search systems
- Audio quality assessment and categorization

**Sources:** [README.md:211](), [README.md:79](), [README.md:868-873]()

## Implementation Architecture

The following diagram illustrates how the model variants map to specific code entities and configuration options:

```mermaid
graph TD
    subgraph "Code Entity Layer"
        A["Qwen3OmniMoeForConditionalGeneration"]
        B["Qwen3OmniMoeProcessor"]
        C["model.disable_talker()"]
        D["model.generate()"]
    end
    
    subgraph "Model Path Constants"
        E["'Qwen/Qwen3-Omni-30B-A3B-Instruct'"]
        F["'Qwen/Qwen3-Omni-30B-A3B-Thinking'"]
        G["'Qwen/Qwen3-Omni-30B-A3B-Captioner'"]
    end
    
    subgraph "Generation Parameters"
        H["return_audio=True/False"]
        I["speaker='Ethan'/'Chelsie'/'Aiden'"]
        J["thinker_return_dict_in_generate=True"]
        K["use_audio_in_video=True/False"]
    end
    
    subgraph "Component Control"
        L["Thinker Component"]
        M["Talker Component"]
    end
    
    A --> E
    A --> F  
    A --> G
    B --> E
    B --> F
    B --> G
    
    D --> H
    D --> I
    D --> J
    D --> K
    
    C --> M
    H --> M
    I --> M
    
    E --> L
    E --> M
    F --> L
    G --> L
    
    style A fill:#e1f5fe
    style B fill:#e8f5e8
    style C fill:#fff3e0
    style D fill:#f3e5f5
```

### Memory Management

Each variant provides different memory optimization strategies:

| Variant | Memory Optimization | Implementation |
|---------|-------------------|----------------|
| Instruct | `model.disable_talker()` | Saves ~10GB, disables audio output |
| Thinking | Automatic | No Talker component loaded |
| Captioner | Audio-focused | Optimized for audio processing tasks |

### Runtime Configuration

The `model.generate()` method accepts variant-specific parameters:

```python
# Instruct model with audio output
text_ids, audio = model.generate(
    **inputs,
    return_audio=True,
    speaker="Ethan",
    thinker_return_dict_in_generate=True,
    use_audio_in_video=True
)

# Thinking model (audio output disabled)
text_ids, _ = model.generate(
    **inputs,
    return_audio=False,
    thinker_return_dict_in_generate=True
)
```

**Sources:** [README.md:263-276](), [README.md:430-451](), [README.md:466-478](), [README.md:795-821]()

## Usage Considerations

### Model Selection Guidelines

| Use Case | Recommended Variant | Rationale |
|----------|-------------------|-----------|
| Interactive dialogue with voice | Instruct | Full audio I/O capabilities |
| Complex reasoning tasks | Thinking | Enhanced CoT, reduced memory |
| Audio content analysis | Captioner | Specialized audio understanding |
| Production deployment | Thinking or Captioner | Lower memory requirements |

### Performance Characteristics

- **Instruct**: Highest memory usage, full multimodal capabilities
- **Thinking**: Balanced performance, text-focused output
- **Captioner**: Specialized performance, audio-centric tasks

### Backend Compatibility

All variants support both Transformers and vLLM backends, with vLLM recommended for production deployments due to improved inference speed and batch processing capabilities.

**Sources:** [README.md:484-488](), [README.md:751-760](), [README.md:776-792]()

---

# Page: Multimodal Processing Pipeline

# Multimodal Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/Qwen3_Omni.pdf](assets/Qwen3_Omni.pdf)
- [cookbooks/audio_visual_question.ipynb](cookbooks/audio_visual_question.ipynb)

</details>



This document describes the multimodal processing pipeline of Qwen3-Omni, which handles the ingestion, processing, and integration of multiple input modalities (text, audio, image, video) into a unified representation for model inference. The pipeline coordinates data preprocessing, tokenization, and backend-specific optimizations to enable seamless multimodal interactions.

For information about the different model variants and their specialized capabilities, see [Model Variants](#3.1). For backend-specific configuration and performance considerations, see [Backend Systems](#3.3).

## Overview

The Qwen3-Omni multimodal processing pipeline is built around the `Qwen3OmniMoeProcessor` class, which serves as the central coordinator for handling diverse input modalities. The pipeline supports both Transformers and vLLM backends, with different processing paths optimized for each backend's architecture.

```mermaid
graph TD
    subgraph "Input Layer"
        A["Text Input"]
        B["Audio Input"]
        C["Image Input"] 
        D["Video Input"]
    end
    
    subgraph "Processing Layer"
        E["Qwen3OmniMoeProcessor"]
        F["process_mm_info()"]
        G["apply_chat_template()"]
    end
    
    subgraph "Backend Layer"
        H["Transformers Backend"]
        I["vLLM Backend"]
    end
    
    subgraph "Output Layer"
        J["Text Output"]
        K["Audio Output"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    E --> G
    
    F --> H
    F --> I
    G --> H
    G --> I
    
    H --> J
    H --> K
    I --> J
```

**Pipeline Flow Diagram**

Sources: [cookbooks/audio_visual_question.ipynb:32-89]()

## Input Processing Stages

### Chat Template Application

The pipeline begins by applying chat templates to structure the conversation format. The `apply_chat_template()` method converts message arrays into properly formatted text prompts that the model can process.

```mermaid
graph LR
    subgraph "Message Structure"
        A["messages"]
        B["role: user"]
        C["content: []"]
        D["type: text"]
        E["type: video"] 
        F["type: audio"]
        G["type: image"]
    end
    
    subgraph "Template Processing"
        H["apply_chat_template()"]
        I["add_generation_prompt=True"]
        J["tokenize=False"]
    end
    
    subgraph "Output"
        K["Formatted Text Prompt"]
    end
    
    A --> H
    B --> H
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
    
    H --> I
    H --> J
    I --> K
    J --> K
```

**Chat Template Processing Flow**

Sources: [cookbooks/audio_visual_question.ipynb:61-79]()

### Multimodal Data Extraction

The `process_mm_info()` function extracts and organizes multimodal data from message content. It separates different modality types and handles the `use_audio_in_video` parameter for video processing.

| Modality | Processing Function | Output Format |
|----------|-------------------|---------------|
| Text | `apply_chat_template()` | Formatted string |
| Audio | `process_mm_info()` | Audio tensor list |
| Images | `process_mm_info()` | Image tensor list |
| Videos | `process_mm_info()` | Video tensor list |

Sources: [cookbooks/audio_visual_question.ipynb:62-64](), [cookbooks/audio_visual_question.ipynb:80-84]()

## Core Processor Components

### Qwen3OmniMoeProcessor Architecture

The `Qwen3OmniMoeProcessor` integrates multiple specialized processors for different modalities and provides a unified interface for both backend systems.

```mermaid
graph TD
    subgraph "Qwen3OmniMoeProcessor"
        A["from_pretrained()"]
        B["apply_chat_template()"]
        C["__call__()"]
        D["batch_decode()"]
    end
    
    subgraph "Input Parameters"
        E["text"]
        F["audio"] 
        G["images"]
        H["videos"]
        I["return_tensors"]
        J["padding"]
        K["use_audio_in_video"]
    end
    
    subgraph "Processing Options"
        L["return_tensors='pt'"]
        M["padding=True"]
        N["use_audio_in_video"]
    end
    
    A --> C
    B --> C
    
    E --> C
    F --> C
    G --> C
    H --> C
    I --> L
    J --> M
    K --> N
    
    L --> C
    M --> C
    N --> C
    
    C --> D
```

**Processor Component Architecture**

The processor handles device placement and dtype conversion automatically when working with the Transformers backend, as shown in the tensor preparation: `inputs.to(model.device).to(model.dtype)`.

Sources: [cookbooks/audio_visual_question.ipynb:56](), [cookbooks/audio_visual_question.ipynb:63-64]()

## Backend Integration

### Transformers Backend Processing

The Transformers backend provides full feature support including audio generation and thinker capabilities. It processes inputs directly through the processor's `__call__` method.

```mermaid
graph TD
    subgraph "Transformers Flow"
        A["Qwen3OmniMoeForConditionalGeneration"]
        B["processor()"]
        C["inputs.to(device).to(dtype)"]
        D["model.generate()"]
    end
    
    subgraph "Generation Parameters"
        E["thinker_return_dict_in_generate=True"]
        F["thinker_max_new_tokens=8192"]
        G["thinker_do_sample=False"] 
        H["speaker='Ethan'"]
        I["use_audio_in_video"]
        J["return_audio"]
    end
    
    subgraph "Output Processing"
        K["text_ids.sequences"]
        L["batch_decode()"]
        M["audio.reshape(-1)"]
        N["np.int16 conversion"]
    end
    
    B --> C
    C --> D
    
    E --> D
    F --> D
    G --> D
    H --> D
    I --> D
    J --> D
    
    D --> K
    D --> M
    K --> L
    M --> N
```

**Transformers Backend Processing**

Sources: [cookbooks/audio_visual_question.ipynb:37-44](), [cookbooks/audio_visual_question.ipynb:60-75]()

### vLLM Backend Processing

The vLLM backend optimizes for high throughput and uses a different input structure with `multi_modal_data` dictionaries and `SamplingParams` for generation control.

```mermaid
graph TD
    subgraph "vLLM Flow"
        A["LLM()"]
        B["SamplingParams"]
        C["Input Dictionary"]
        D["model.generate()"]
    end
    
    subgraph "LLM Configuration"
        E["trust_remote_code=True"]
        F["gpu_memory_utilization=0.95"]
        G["tensor_parallel_size"]
        H["limit_mm_per_prompt"]
        I["max_num_seqs=1"]
        J["max_model_len=32768"]
    end
    
    subgraph "Input Structure"
        K["prompt"]
        L["multi_modal_data"]
        M["mm_processor_kwargs"]
        N["use_audio_in_video"]
    end
    
    subgraph "Sampling Configuration"
        O["temperature=1e-2"]
        P["top_p=0.1"]
        Q["top_k=1"]
        R["max_tokens=8192"]
    end
    
    A --> D
    B --> D
    C --> D
    
    E --> A
    F --> A
    G --> A
    H --> A
    I --> A
    J --> A
    
    K --> C
    L --> C
    M --> C
    N --> M
    
    O --> B
    P --> B
    Q --> B
    R --> B
```

**vLLM Backend Processing**

Sources: [cookbooks/audio_visual_question.ipynb:46-54](), [cookbooks/audio_visual_question.ipynb:76-87]()

## Output Generation

### Text Output Processing

Both backends generate text outputs, but with different post-processing approaches:

| Backend | Output Access | Decoding Method |
|---------|---------------|-----------------|
| Transformers | `text_ids.sequences[:, input_length:]` | `processor.batch_decode()` |
| vLLM | `outputs[0].outputs[0].text` | Direct string access |

### Audio Output Processing

Audio generation is currently supported only in the Transformers backend. The audio output undergoes format conversion: `np.array(audio.reshape(-1).detach().cpu().numpy() * 32767).astype(np.int16)`.

```mermaid
graph LR
    subgraph "Audio Processing"
        A["model.generate()"]
        B["audio tensor"]
        C["reshape(-1)"]
        D["detach().cpu().numpy()"]
        E["* 32767"]
        F["astype(np.int16)"]
    end
    
    subgraph "Parameters"
        G["return_audio=True"]
        H["speaker='Ethan'"]
        I["rate=24000"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    G --> A
    H --> A
    I --> F
```

**Audio Output Processing Flow**

Sources: [cookbooks/audio_visual_question.ipynb:65-75]()

## Configuration Parameters

### Multimodal Limits

The vLLM backend enforces specific limits on multimodal inputs through the `limit_mm_per_prompt` parameter:

- Image: 1 per prompt
- Video: 3 per prompt  
- Audio: 3 per prompt

### Video Audio Processing

The `use_audio_in_video` parameter controls whether audio tracks from video files are processed separately or integrated with the video stream. This affects both input processing and model inference behavior.

Sources: [cookbooks/audio_visual_question.ipynb:50](), [cookbooks/audio_visual_question.ipynb:145]()

---

# Page: Backend Systems

# Backend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [web_demo.py](web_demo.py)

</details>



This document covers the two primary inference backends available in Qwen3-Omni: Transformers and vLLM. It explains their configuration, performance characteristics, and when to use each backend for optimal results.

For information about the multimodal processing pipeline that works with these backends, see [Multimodal Processing Pipeline](#3.2). For deployment strategies using these backends, see [Docker Deployment](#6.1).

## Backend Architecture Overview

Qwen3-Omni supports two distinct inference backends that serve different use cases and performance requirements.

```mermaid
graph TB
    subgraph "Application Layer"
        WD["web_demo.py"]
        CB["Cookbooks"]
        API["API Clients"]
    end
    
    subgraph "Processor Layer"
        PROC["Qwen3OmniMoeProcessor"]
    end
    
    subgraph "Backend Selection"
        TF_FLAG["--use-transformers"]
        VLLM_FLAG["default (vLLM)"]
    end
    
    subgraph "Transformers Backend"
        TF_MODEL["Qwen3OmniMoeForConditionalGeneration"]
        FLASH_ATN["flash_attention_2"]
        TALKER["Talker Component"]
        THINKER_TF["Thinker Component"]
    end
    
    subgraph "vLLM Backend"
        VLLM_LLM["LLM"]
        SAMPLING["SamplingParams"]
        TENSOR_PARALLEL["tensor_parallel_size"]
        THINKER_VLLM["Thinker Only"]
    end
    
    subgraph "Outputs"
        TEXT_OUT["Text Output"]
        AUDIO_OUT["Audio Output"]
    end
    
    WD --> PROC
    CB --> PROC
    API --> PROC
    
    PROC --> TF_FLAG
    PROC --> VLLM_FLAG
    
    TF_FLAG --> TF_MODEL
    VLLM_FLAG --> VLLM_LLM
    
    TF_MODEL --> FLASH_ATN
    TF_MODEL --> TALKER
    TF_MODEL --> THINKER_TF
    
    VLLM_LLM --> SAMPLING
    VLLM_LLM --> TENSOR_PARALLEL
    VLLM_LLM --> THINKER_VLLM
    
    TALKER --> AUDIO_OUT
    THINKER_TF --> TEXT_OUT
    THINKER_VLLM --> TEXT_OUT
```

**Backend Architecture Diagram**

Sources: [README.md:229-483](), [web_demo.py:19-43]()

## Transformers Backend

The Transformers backend provides full functionality including both text and audio generation capabilities through the `Qwen3OmniMoeForConditionalGeneration` class.

### Configuration Options

```mermaid
graph LR
    subgraph "Transformers Configuration"
        INSTALL["transformers installation"]
        FLASH["flash_attention_2"]
        DTYPE["dtype='auto'"]
        DEVICE["device_map='auto'"]
        TALKER_DISABLE["model.disable_talker()"]
    end
    
    subgraph "Generation Parameters"
        SPEAKER["speaker selection"]
        RETURN_AUDIO["return_audio flag"]
        THINKER_PARAMS["thinker_* parameters"]
        BATCH_SUPPORT["batch inference"]
    end
    
    subgraph "Memory Optimization"
        TALKER_MEMORY["~10GB saved when disabled"]
        FLASH_MEMORY["FlashAttention memory reduction"]
    end
    
    INSTALL --> FLASH
    FLASH --> DTYPE
    DTYPE --> DEVICE
    DEVICE --> TALKER_DISABLE
    
    TALKER_DISABLE --> SPEAKER
    SPEAKER --> RETURN_AUDIO
    RETURN_AUDIO --> THINKER_PARAMS
    THINKER_PARAMS --> BATCH_SUPPORT
    
    TALKER_DISABLE --> TALKER_MEMORY
    FLASH --> FLASH_MEMORY
```

**Transformers Backend Configuration Flow**

The Transformers backend requires installation from source and supports several key configuration options:

| Configuration | Purpose | Memory Impact |
|---------------|---------|---------------|
| `flash_attention_2` | Reduces GPU memory usage | Significant reduction |
| `model.disable_talker()` | Disables audio generation | Saves ~10GB GPU memory |
| `return_audio=False` | Skip audio in specific calls | Faster text responses |
| `speaker` parameter | Voice selection (Ethan, Chelsie, Aiden) | None |

### Code Implementation

The Transformers backend is initialized in the web demo as follows:

```python
# Backend selection logic
if args.use_transformers:
    from transformers import Qwen3OmniMoeForConditionalGeneration
    if args.flash_attn2:
        model = Qwen3OmniMoeForConditionalGeneration.from_pretrained(
            args.checkpoint_path,
            dtype='auto',
            attn_implementation='flash_attention_2',
            device_map="auto"
        )
```

Sources: [web_demo.py:22-30](), [README.md:231-252]()

## vLLM Backend

The vLLM backend is optimized for high-throughput text generation and supports only the Thinker component for reasoning tasks.

### Configuration Parameters

```mermaid
graph TB
    subgraph "vLLM Initialization"
        MODEL_PATH["model path"]
        TRUST_CODE["trust_remote_code=True"]
        GPU_UTIL["gpu_memory_utilization=0.95"]
    end
    
    subgraph "Parallelization"
        TENSOR_PAR["tensor_parallel_size"]
        DEVICE_COUNT["torch.cuda.device_count()"]
        MAX_SEQS["max_num_seqs"]
    end
    
    subgraph "Memory Limits"
        MM_LIMITS["limit_mm_per_prompt"]
        IMAGE_LIMIT["image: 3"]
        VIDEO_LIMIT["video: 3"] 
        AUDIO_LIMIT["audio: 3"]
        MODEL_LEN["max_model_len"]
    end
    
    subgraph "Sampling"
        SAMPLING_PARAMS["SamplingParams"]
        TEMPERATURE["temperature"]
        TOP_P["top_p"]
        TOP_K["top_k"]
        MAX_TOKENS["max_tokens"]
    end
    
    MODEL_PATH --> TRUST_CODE
    TRUST_CODE --> GPU_UTIL
    GPU_UTIL --> TENSOR_PAR
    
    TENSOR_PAR --> DEVICE_COUNT
    DEVICE_COUNT --> MAX_SEQS
    
    MAX_SEQS --> MM_LIMITS
    MM_LIMITS --> IMAGE_LIMIT
    MM_LIMITS --> VIDEO_LIMIT
    MM_LIMITS --> AUDIO_LIMIT
    MM_LIMITS --> MODEL_LEN
    
    MODEL_LEN --> SAMPLING_PARAMS
    SAMPLING_PARAMS --> TEMPERATURE
    SAMPLING_PARAMS --> TOP_P
    SAMPLING_PARAMS --> TOP_K
    SAMPLING_PARAMS --> MAX_TOKENS
```

**vLLM Backend Configuration Structure**

Key vLLM configuration parameters include:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `gpu_memory_utilization` | 0.95 | GPU memory allocation |
| `tensor_parallel_size` | `torch.cuda.device_count()` | Multi-GPU parallelism |
| `limit_mm_per_prompt` | `{'image': 3, 'video': 3, 'audio': 3}` | Multimodal input limits |
| `max_num_seqs` | 8 | Batch processing capability |
| `max_model_len` | 32768 | Maximum sequence length |

### vLLM Serve Mode

The vLLM backend also supports server mode for API-based access:

```bash
vllm serve Qwen/Qwen3-Omni-30B-A3B-Instruct \
    --port 8901 \
    --host 127.0.0.1 \
    --dtype bfloat16 \
    --max-model-len 32768 \
    --allowed-local-media-path / \
    -tp 4
```

Sources: [web_demo.py:32-40](), [README.md:484-738]()

## Performance Comparison

### Memory Requirements

The following table shows minimum GPU memory requirements for different configurations:

| Model | Backend | Precision | 15s Video | 30s Video | 60s Video | 120s Video |
|-------|---------|-----------|-----------|-----------|-----------|------------|
| Qwen3-Omni-30B-A3B-Instruct | Transformers | BF16 | 78.85 GB | 88.52 GB | 107.74 GB | 144.81 GB |
| Qwen3-Omni-30B-A3B-Thinking | Transformers | BF16 | 68.74 GB | 77.79 GB | 95.76 GB | 131.65 GB |

### Backend Selection Logic

```mermaid
flowchart TD
    START["Application Start"]
    AUDIO_REQUIRED{"Audio Generation Required?"}
    BATCH_SIZE{"Batch Size > 1?"}
    LATENCY{"Low Latency Required?"}
    MEMORY{"Limited GPU Memory?"}
    
    TRANSFORMERS["Use Transformers Backend"]
    VLLM["Use vLLM Backend"]
    DISABLE_TALKER["Disable Talker Component"]
    
    START --> AUDIO_REQUIRED
    AUDIO_REQUIRED -->|Yes| TRANSFORMERS
    AUDIO_REQUIRED -->|No| BATCH_SIZE
    BATCH_SIZE -->|Yes| VLLM
    BATCH_SIZE -->|No| LATENCY
    LATENCY -->|Yes| VLLM
    LATENCY -->|No| MEMORY
    MEMORY -->|Yes| DISABLE_TALKER
    MEMORY -->|No| TRANSFORMERS
    DISABLE_TALKER --> TRANSFORMERS
```

**Backend Selection Decision Tree**

### Use Case Recommendations

| Use Case | Recommended Backend | Configuration |
|----------|-------------------|---------------|
| Interactive audio chat | Transformers | `--use-transformers --generate-audio --flash-attn2` |
| High-throughput text processing | vLLM | Default configuration |
| Memory-constrained text inference | Transformers | `model.disable_talker()` |
| Multi-GPU deployment | vLLM | `tensor_parallel_size > 1` |
| Batch processing | vLLM | `max_num_seqs > 1` |

Sources: [README.md:754-761](), [web_demo.py:51-62]()

## Implementation Details

### Backend Switching in Web Demo

The web demo implements dynamic backend selection through command-line arguments:

```python
def _load_model_processor(args):
    if args.use_transformers:
        from transformers import Qwen3OmniMoeForConditionalGeneration
        # Transformers initialization
    else:
        from vllm import LLM
        # vLLM initialization
    
    processor = Qwen3OmniMoeProcessor.from_pretrained(args.checkpoint_path)
    return model, processor
```

### Inference Pipeline Differences

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Proc as "Qwen3OmniMoeProcessor"
    participant TF as "Transformers Backend"
    participant VLLM as "vLLM Backend"
    
    Note over App,VLLM: Transformers Pipeline
    App->>Proc: process_mm_info()
    App->>TF: apply_chat_template()
    App->>TF: processor()
    App->>TF: model.generate()
    TF-->>App: text + audio
    
    Note over App,VLLM: vLLM Pipeline  
    App->>Proc: process_mm_info()
    App->>VLLM: apply_chat_template()
    App->>VLLM: SamplingParams()
    App->>VLLM: llm.generate()
    VLLM-->>App: text only
```

**Backend Inference Pipeline Comparison**

The key difference is that vLLM uses `SamplingParams` for generation control while Transformers uses direct parameter passing to the `generate()` method.

Sources: [web_demo.py:181-216](), [README.md:484-576]()

## Configuration Best Practices

### Environment Variables

Both backends rely on specific environment variables for optimal performance:

```python
os.environ['VLLM_USE_V1'] = '0'  # Disable vLLM v1 engine
os.environ['VLLM_WORKER_MULTIPROC_METHOD'] = 'spawn'  # Process spawning method
```

### Docker Integration

The provided Docker images support both backends with pre-configured environments:

```bash
docker run --gpus all --name qwen3-omni \
    -v /var/run/docker.sock:/var/run/docker.sock \
    -p 8901:80 \
    --mount type=bind,source=$LOCAL_WORKDIR,target=/data/shared/Qwen3-Omni \
    --shm-size=4gb \
    -it qwenllm/qwen3-omni:3-cu124
```

### Multi-Modal Processing Consistency

Both backends use the same `Qwen3OmniMoeProcessor` and require consistent `use_audio_in_video` parameter settings across preprocessing, input processing, and generation phases.

Sources: [web_demo.py:5-6](), [README.md:886-919](), [README.md:796-821]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web_demo.py](web_demo.py)
- [web_demo_captioner.py](web_demo_captioner.py)

</details>



This document covers the interactive user interfaces provided for the Qwen3-Omni system, including web-based demos and their configuration options. These interfaces allow users to interact with Qwen3-Omni models through various input modalities (text, audio, image, video) and receive multimodal responses.

For information about the underlying model architectures and processing pipelines, see [Core System Architecture](#3). For deployment configurations and infrastructure setup, see [Deployment & Infrastructure](#6).

## Overview

Qwen3-Omni provides two primary user interfaces implemented as Gradio-based web applications:

| Interface | File | Primary Purpose | Model Target |
|-----------|------|-----------------|--------------|
| Main Demo | `web_demo.py` | Full multimodal interaction | `Qwen3-Omni-30B-A3B-Instruct` |
| Audio Captioner | `web_demo_captioner.py` | Audio-to-text captioning | `Qwen3-Omni-30B-A3B-Captioner` |

Both interfaces support multiple inference backends and provide configurable generation parameters for customizing model behavior.

## Interface Architecture

```mermaid
graph TD
    subgraph "User Interface Layer"
        WD["web_demo.py"]
        WDC["web_demo_captioner.py"]
        GR["Gradio Framework"]
    end
    
    subgraph "Processing Layer"
        LMP["_load_model_processor()"]
        QOP["Qwen3OmniMoeProcessor"]
        MMI["process_mm_info()"]
    end
    
    subgraph "Backend Selection"
        TF["Transformers Backend"]
        VLLM["vLLM Backend"]
        Q3OMCG["Qwen3OmniMoeForConditionalGeneration"]
        VLLM_LLM["LLM"]
    end
    
    subgraph "Model Variants"
        INST["Qwen3-Omni-30B-A3B-Instruct"]
        CAP["Qwen3-Omni-30B-A3B-Captioner"]
    end
    
    WD --> GR
    WDC --> GR
    WD --> LMP
    WDC --> LMP
    
    LMP --> QOP
    LMP --> TF
    LMP --> VLLM
    
    TF --> Q3OMCG
    VLLM --> VLLM_LLM
    
    Q3OMCG --> INST
    Q3OMCG --> CAP
    VLLM_LLM --> INST
    VLLM_LLM --> CAP
    
    WD --> MMI
    WDC --> MMI
```

Sources: [web_demo.py:19-43](), [web_demo_captioner.py:12-42]()

## Main Web Demo Interface

The main demo interface (`web_demo.py`) provides comprehensive multimodal interaction capabilities through a Gradio-based web application.

### Interface Modes

The demo offers two distinct interaction modes implemented as Gradio tabs:

| Mode | Description | Input Methods | Use Case |
|------|-------------|---------------|----------|
| Online | Real-time media capture | Microphone recording, Webcam recording | Live interaction scenarios |
| Offline | File upload interface | File uploads, Text input | Batch processing, file analysis |

### Input Modality Support

```mermaid
graph LR
    subgraph "Input Processing Pipeline"
        AI["audio_input"]
        II["image_input"] 
        VI["video_input"]
        TI["text_input"]
        MIC["microphone"]
        WC["webcam"]
    end
    
    subgraph "Format Handling"
        TMF["to_mp4()"]
        GMT["client_utils.get_mimetype()"]
        FH["format_history()"]
    end
    
    subgraph "Content Processing"
        UCC["current_user_content[]"]
        MIT["media_items"]
        TIT["text_items"]
    end
    
    AI --> FH
    II --> FH
    VI --> TMF
    VI --> FH
    TI --> FH
    MIC --> AI
    WC --> VI
    
    TMF --> GMT
    GMT --> FH
    FH --> UCC
    UCC --> MIT
    UCC --> TIT
```

Sources: [web_demo.py:84-179](), [web_demo.py:234-253]()

### Generation Parameters

The interface provides configurable generation parameters accessible through the parameter panel:

- **System Prompt**: Configurable system instructions via `system_prompt_textbox`
- **Voice Choice**: Speaker selection from `VOICE_LIST = ['Chelsie', 'Ethan', 'Aiden']` 
- **Temperature**: Randomness control (0.1-2.0, default 0.6)
- **Top P**: Nucleus sampling parameter (0.05-1.0, default 0.95)
- **Top K**: Top-k sampling parameter (1-100, default 20)

Sources: [web_demo.py:48-49](), [web_demo.py:264-268]()

### Content Limit Management

The system implements automatic content management to prevent memory overflow:

| Content Type | Turn Limit | Management Function |
|--------------|------------|-------------------|
| Images | 1 turn | `IMAGE_TURN_LIMIT = 1` |
| Videos | 5 turns | `VIDEO_TURN_LIMIT = 5` |
| Audio | 5 turns | `AUDIO_TURN_LIMIT = 5` |

Sources: [web_demo.py:116-178]()

## Audio Captioner Interface

The specialized audio captioner interface (`web_demo_captioner.py`) focuses specifically on audio-to-text conversion tasks using the Captioner model variant.

### Interface Components

```mermaid
graph TD
    subgraph "Audio Captioner UI Components"
        AI_CAP["audio_input"]
        GP["Generation Parameters"]
        SB["submit_btn"]
        CB["clear_btn"]
        OC["output_caption"]
    end
    
    subgraph "Processing Functions"
        GCFA["generate_caption_from_audio()"]
        OS["on_submit()"]
        CF["clear_fields()"]
    end
    
    subgraph "Backend Processing"
        MSG["messages"]
        PMI["process_mm_info()"]
        ACT["processor.apply_chat_template()"]
    end
    
    AI_CAP --> OS
    GP --> OS
    OS --> GCFA
    GCFA --> MSG
    MSG --> PMI
    MSG --> ACT
    
    SB --> OS
    CB --> CF
    CF --> AI_CAP
    CF --> OC
```

Sources: [web_demo_captioner.py:50-117](), [web_demo_captioner.py:141-150]()

### Audio Processing Workflow

The captioner implements a streamlined audio processing pipeline:

1. **Input Validation**: Checks for valid `audio_path` parameter
2. **Message Formatting**: Creates structured message with audio content
3. **Backend Processing**: Routes through either Transformers or vLLM backend
4. **Response Generation**: Returns text caption output

Sources: [web_demo_captioner.py:50-107]()

## Backend Configuration

Both interfaces support dual backend architectures with different optimization characteristics:

### Backend Selection Logic

```mermaid
graph TD
    subgraph "Backend Decision Flow"
        UT["use_transformers flag"]
        TF_PATH["Transformers Backend"]
        VLLM_PATH["vLLM Backend"]
    end
    
    subgraph "Transformers Configuration"
        FA2["flash_attn2 flag"]
        Q3OMCG_FA2["Qwen3OmniMoeForConditionalGeneration with flash_attention_2"]
        Q3OMCG_STD["Qwen3OmniMoeForConditionalGeneration standard"]
    end
    
    subgraph "vLLM Configuration"
        VLLM_LLM_CONF["LLM with GPU optimization"]
        GMU["gpu_memory_utilization=0.95"]
        TPS["tensor_parallel_size"]
        LMM["limit_mm_per_prompt"]
    end
    
    UT -->|True| TF_PATH
    UT -->|False| VLLM_PATH
    
    TF_PATH --> FA2
    FA2 -->|True| Q3OMCG_FA2
    FA2 -->|False| Q3OMCG_STD
    
    VLLM_PATH --> VLLM_LLM_CONF
    VLLM_LLM_CONF --> GMU
    VLLM_LLM_CONF --> TPS
    VLLM_LLM_CONF --> LMM
```

Sources: [web_demo.py:22-40](), [web_demo_captioner.py:13-39]()

### Backend Comparison

| Feature | Transformers Backend | vLLM Backend |
|---------|---------------------|--------------|
| Audio Generation | Supported via `model.generate()` | Not supported |
| Concurrency | Limited (`default_concurrency_limit=1`) | High (`default_concurrency_limit=100`) |
| Memory Usage | Standard device mapping | Optimized (`gpu_memory_utilization=0.95`) |
| Flash Attention | Optional (`flash_attn2` flag) | Built-in optimization |

Sources: [web_demo.py:54-56](), [web_demo.py:334](), [web_demo_captioner.py:152]()

## Launch Configuration

Both interfaces provide comprehensive launch configuration through command-line arguments:

### Common Launch Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--checkpoint-path` | Model-specific default | Model path specification |
| `--use-transformers` | `False` | Backend selection flag |
| `--flash-attn2` | `False` | Flash attention optimization |
| `--share` | `False` | Public link generation |
| `--inbrowser` | `False` | Auto-browser launch |
| `--server-port` | `8901` | Server port configuration |
| `--server-name` | `127.0.0.1` | Server hostname |

### Demo-Specific Parameters

The main demo includes additional audio generation control:
- `--generate-audio`: Enables audio output generation (Transformers backend only)

Sources: [web_demo.py:340-373](), [web_demo_captioner.py:162-179]()

---

# Page: Web Demo Interface

# Web Demo Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web_demo.py](web_demo.py)

</details>



The Web Demo Interface provides an interactive Gradio-based web application for running Qwen3-Omni models with full multimodal capabilities. This interface supports both text and audio output generation, multiple input modalities (text, audio, image, video), and can operate with either Transformers or vLLM backends.

For information about the specialized audio captioning interface, see [Audio Captioner Demo](#4.2). For backend system details and performance comparisons, see [Backend Systems](#3.3).

## Interface Overview

The web demo is implemented as a single-file Gradio application that provides a complete interface for interacting with Qwen3-Omni models. The interface supports two distinct chat modes and can be configured for different deployment scenarios.

### Web Demo Architecture

```mermaid
graph TD
    subgraph "Gradio Web Interface"
        A["`web_demo.py`"]
        B["`_launch_demo function`"]
        C["`Online Tab`"]
        D["`Offline Tab`"]
    end
    
    subgraph "Backend Loading"
        E["`_load_model_processor`"]
        F["`Qwen3OmniMoeForConditionalGeneration`"]
        G["`vLLM.LLM`"]
        H["`Qwen3OmniMoeProcessor`"]
    end
    
    subgraph "Core Processing Functions"
        I["`chat_predict`"]
        J["`media_predict`"] 
        K["`predict`"]
        L["`format_history`"]
    end
    
    subgraph "Multimodal Processing"
        M["`process_mm_info`"]
        N["`to_mp4`"]
        O["`Audio Processing`"]
        P["`Video Processing`"]
    end
    
    A --> B
    B --> C
    B --> D
    
    A --> E
    E --> F
    E --> G
    E --> H
    
    C --> J
    D --> I
    I --> K
    J --> K
    K --> L
    
    K --> M
    L --> N
    M --> O
    M --> P
    
    F --> K
    G --> K
    H --> K
```

Sources: [web_demo.py:1-379]()

### UI Component Structure

```mermaid
graph TD
    subgraph "Main Interface Components"
        A["`gr.Blocks demo`"]
        B["`Parameters Column`"]
        C["`Chat Tabs`"]
    end
    
    subgraph "Parameters Panel"
        D["`system_prompt_textbox`"]
        E["`voice_choice dropdown`"]
        F["`temperature slider`"]
        G["`top_p slider`"] 
        H["`top_k slider`"]
    end
    
    subgraph "Online Tab Components"
        I["`microphone gr.Audio`"]
        J["`webcam gr.Video`"]
        K["`media_chatbot gr.Chatbot`"]
        L["`submit_btn_online`"]
    end
    
    subgraph "Offline Tab Components"
        M["`chatbot gr.Chatbot`"]
        N["`text_input gr.Textbox`"]
        O["`audio_input gr.Audio`"]
        P["`image_input gr.Image`"]
        Q["`video_input gr.Video`"]
        R["`submit_btn_offline`"]
    end
    
    A --> B
    A --> C
    
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
    
    C --> I
    C --> J
    C --> K
    C --> L
    
    C --> M
    C --> N
    C --> O
    C --> P
    C --> Q
    C --> R
```

Sources: [web_demo.py:256-333]()

## Chat Modes

The interface provides two distinct interaction modes, each optimized for different use cases and input methods.

### Online Mode

Online mode is designed for real-time audio and video interaction, featuring a streamlined interface for recording and uploading media files.

| Component | Type | Purpose |
|-----------|------|---------|
| `microphone` | `gr.Audio` | Records audio input from microphone |
| `webcam` | `gr.Video` | Records video from webcam or accepts uploads |
| `media_chatbot` | `gr.Chatbot` | Displays conversation history with media |
| `submit_btn_online` | `gr.Button` | Processes media input via `media_predict` |

The online mode uses the `media_predict` function to handle input processing:

```mermaid
graph LR
    A["`Audio/Video Input`"] --> B["`media_predict function`"]
    B --> C["`format_history`"]
    C --> D["`predict function`"]
    D --> E["`Text Response`"]
    D --> F["`Audio Response`"]
    E --> G["`media_chatbot update`"]
    F --> G
```

Sources: [web_demo.py:218-232](), [web_demo.py:272-296]()

### Offline Mode

Offline mode provides comprehensive multimodal input capabilities with support for text, audio, images, and video in a single interface.

| Component | Type | Sources | Purpose |
|-----------|------|---------|---------|
| `text_input` | `gr.Textbox` | Manual input | Text message input |
| `audio_input` | `gr.Audio` | Upload/microphone | Audio file input |
| `image_input` | `gr.Image` | Upload/webcam | Image file input |
| `video_input` | `gr.Video` | Upload/webcam | Video file input |
| `chatbot` | `gr.Chatbot` | N/A | Conversation display |

The offline mode processes inputs through the `chat_predict` function, which aggregates all input modalities:

```mermaid
graph TD
    A["`text_input`"] --> E["`chat_predict function`"]
    B["`audio_input`"] --> E
    C["`image_input`"] --> E 
    D["`video_input`"] --> E
    E --> F["`format_history`"]
    F --> G["`predict function`"]
    G --> H["`Response Generation`"]
    H --> I["`chatbot update`"]
```

Sources: [web_demo.py:234-253](), [web_demo.py:298-325]()

## Backend Configuration

The web demo supports two inference backends, each with distinct characteristics and configuration options.

### Backend Selection

The backend is determined by the `--use-transformers` command-line argument:

| Backend | Condition | Audio Generation | Performance |
|---------|-----------|-----------------|-------------|
| Transformers | `args.use_transformers=True` | Supported | Full features |
| vLLM | `args.use_transformers=False` | Not supported | High throughput |

### Transformers Backend

When using the Transformers backend, the system loads `Qwen3OmniMoeForConditionalGeneration` with optional Flash Attention 2 optimization:

```mermaid
graph TD
    A["`_load_model_processor function`"] --> B{"`args.use_transformers`"}
    B -->|"True"| C["`Qwen3OmniMoeForConditionalGeneration.from_pretrained`"]
    C --> D{"`args.flash_attn2`"}
    D -->|"True"| E["`attn_implementation='flash_attention_2'`"]
    D -->|"False"| F["`Standard attention`"]
    E --> G["`Model loaded`"]
    F --> G
    G --> H["`Qwen3OmniMoeProcessor.from_pretrained`"]
```

Sources: [web_demo.py:19-43](), [web_demo.py:22-30]()

### vLLM Backend

The vLLM backend provides optimized inference with specific configuration for multimodal processing:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `gpu_memory_utilization` | 0.95 | Memory optimization |
| `tensor_parallel_size` | `torch.cuda.device_count()` | Multi-GPU support |
| `limit_mm_per_prompt` | `{'image': 1, 'video': 5, 'audio': 10}` | Multimodal limits |
| `max_num_seqs` | 1 | Sequence limit |
| `max_model_len` | 32768 | Context length |

Sources: [web_demo.py:32-40]()

## Multimodal Input Processing

The interface processes multiple input modalities through a sophisticated pipeline that handles format conversion, history management, and content aggregation.

### Message Formatting Pipeline

```mermaid
graph TD
    A["`Raw Input Messages`"] --> B["`format_history function`"]
    B --> C["`System Prompt Addition`"]
    C --> D["`Content Type Detection`"]
    D --> E["`MIME Type Processing`"]
    E --> F["`Video MP4 Conversion`"]
    F --> G["`Media Limit Enforcement`"]
    G --> H["`Formatted Messages`"]
    
    subgraph "Media Limits"
        I["`IMAGE_TURN_LIMIT = 1`"]
        J["`VIDEO_TURN_LIMIT = 5`"] 
        K["`AUDIO_TURN_LIMIT = 5`"]
    end
    
    G --> I
    G --> J
    G --> K
```

Sources: [web_demo.py:84-179](), [web_demo.py:116-118]()

### Content Type Processing

The system automatically detects and processes different media types:

| Media Type | Detection Method | Processing Function |
|------------|------------------|-------------------|
| Video | `mime_type.startswith("video")` | `to_mp4` conversion |
| Audio | `mime_type.startswith("audio")` | Direct processing |
| Image | `mime_type.startswith("image")` | Direct processing |
| Text | Default fallback | String processing |

The `to_mp4` function ensures video compatibility by converting WebM files to MP4 format using FFmpeg:

```mermaid
graph LR
    A["`Video Input`"] --> B{"`File Extension`"}
    B -->|"`.webm`"| C["`FFmpeg Conversion`"]
    B -->|"Other"| D["`Direct Return`"]
    C --> E["`MP4 Output`"]
    D --> E
```

Sources: [web_demo.py:64-82](), [web_demo.py:103-110]()

## Response Generation

The core response generation happens in the `predict` function, which handles both text and audio output generation based on the selected backend.

### Generation Pipeline

```mermaid
graph TD
    A["`predict function`"] --> B{"`Backend Type`"}
    B -->|"Transformers"| C["`processor.apply_chat_template`"]
    B -->|"vLLM"| D["`SamplingParams creation`"]
    
    C --> E["`process_mm_info`"]
    E --> F["`processor text/audio/images/videos`"]
    F --> G["`model.generate`"]
    G --> H["`Text Decoding`"]
    G --> I["`Audio Processing`"]
    
    D --> J["`vLLM inputs preparation`"]
    J --> K["`model.generate vLLM`"]
    K --> L["`Text Output Only`"]
    
    H --> M["`yield text response`"]
    I --> N["`Audio file creation`"]
    N --> O["`yield audio response`"]
    L --> M
```

Sources: [web_demo.py:181-217]()

### Audio Generation Configuration

When audio generation is enabled (`--generate-audio`), the system configures specific generation parameters:

| Parameter | Value Range | Default | Purpose |
|-----------|-------------|---------|---------|
| `thinker_max_new_tokens` | N/A | 32768 | Reasoning token limit |
| `thinker_temperature` | 0.1-2.0 | 0.7 | Randomness control |
| `thinker_top_p` | 0.05-1.0 | 0.8 | Nucleus sampling |
| `thinker_top_k` | 1-100 | 20 | Top-k sampling |
| `speaker` | Voice list | 'Chelsie' | Voice selection |

The generated audio is processed and saved using the `soundfile` library and Gradio's caching system:

```mermaid
graph LR
    A["`Generated Audio Tensor`"] --> B["`Float to Int16 Conversion`"]
    B --> C["`soundfile.write to BytesIO`"]
    C --> D["`processing_utils.save_bytes_to_cache`"]
    D --> E["`Audio File Path`"]
    E --> F["`yield audio response`"]
```

Sources: [web_demo.py:188-205]()

## Configuration Parameters

The web interface provides extensive configuration options through both command-line arguments and UI controls.

### Command-Line Arguments

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--checkpoint-path` | str | "Qwen/Qwen3-Omni-30B-A3B-Instruct" | Model path |
| `--generate-audio` | flag | False | Enable audio generation |
| `--flash-attn2` | flag | False | Use Flash Attention 2 |
| `--use-transformers` | flag | False | Use Transformers backend |
| `--share` | flag | False | Create public link |
| `--inbrowser` | flag | False | Auto-open browser |
| `--server-port` | int | 8901 | Server port |
| `--server-name` | str | "127.0.0.1" | Server address |

### Runtime Parameters

The interface provides real-time parameter adjustment through UI controls:

| Parameter | Control Type | Range | Default | Function |
|-----------|-------------|-------|---------|----------|
| System Prompt | `gr.Textbox` | Text | Audio assistant prompt | Context setting |
| Voice Choice | `gr.Dropdown` | ['Chelsie', 'Ethan', 'Aiden'] | 'Chelsie' | Audio voice |
| Temperature | `gr.Slider` | 0.1-2.0 | 0.6 | Response randomness |
| Top P | `gr.Slider` | 0.05-1.0 | 0.95 | Nucleus sampling |
| Top K | `gr.Slider` | 1-100 | 20 | Top-k sampling |

Sources: [web_demo.py:340-373](), [web_demo.py:264-268]()

### Default Audio Assistant Configuration

When audio generation is enabled, the system uses a specialized system prompt optimized for voice interaction:

```mermaid
graph TD
    A["`generate_audio enabled`"] --> B["`Default System Prompt`"]
    B --> C["`Voice Assistant Persona`"]
    C --> D["`Short Response Constraint`"]
    D --> E["`Language Matching`"]
    E --> F["`Natural Conversation`"]
    
    subgraph "Prompt Characteristics"
        G["`50 word limit`"]
        H["`No formal phrasing`"]
        I["`Same language as user`"]
        J["`Direct communication`"]
    end
    
    B --> G
    B --> H
    B --> I
    B --> J
```

Sources: [web_demo.py:59-60]()

## Deployment Options

The web demo can be deployed in multiple configurations depending on the target environment and requirements.

### Local Development

For local development and testing:

```bash
python web_demo.py --use-transformers --generate-audio --flash-attn2
```

### Production Deployment

For production environments with high throughput requirements:

```bash
python web_demo.py --server-name 0.0.0.0 --server-port 8080 --share
```

### Resource Considerations

| Backend | Memory Usage | GPU Requirements | Audio Support |
|---------|-------------|------------------|---------------|
| Transformers | Higher | Single/Multi-GPU | Full |
| vLLM | Optimized | Multi-GPU preferred | None |

The demo automatically configures concurrency limits based on the backend: 1 for Transformers (due to audio generation) and 100 for vLLM (optimized for throughput).

Sources: [web_demo.py:334](), [web_demo.py:53-56]()

---

# Page: Audio Captioner Demo

# Audio Captioner Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web_demo_captioner.py](web_demo_captioner.py)

</details>



## Purpose and Scope

This document covers the specialized audio captioning demonstration interface provided by Qwen3-Omni. The Audio Captioner Demo is a focused web application designed specifically to showcase the audio-to-text captioning capabilities of the `Qwen3-Omni-30B-A3B-Captioner` model variant. This interface provides a streamlined experience for users to upload audio files or record audio directly and receive detailed textual descriptions of the audio content.

For information about the full multimodal web interface, see [Web Demo Interface](#4.1). For details about the captioner model variant itself, see [Model Variants](#3.1). For comprehensive audio processing examples and use cases, see [Audio Processing Examples](#5.1).

## System Overview

The Audio Captioner Demo is implemented as a standalone Gradio-based web application in `web_demo_captioner.py`. It provides a specialized interface optimized for audio captioning tasks, featuring a simplified user interface compared to the full multimodal demo while maintaining full backend flexibility with support for both Transformers and vLLM inference backends.

## Audio Captioner Demo Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI_GradioBlocks["gr.Blocks()"]
        UI_AudioInput["gr.Audio()"]
        UI_TextOutput["gr.Textbox()"]
        UI_Parameters["Generation Parameters"]
    end
    
    subgraph "Demo Control Functions"
        DCF_on_submit["on_submit()"]
        DCF_generate_caption["generate_caption_from_audio()"]
        DCF_clear_fields["clear_fields()"]
    end
    
    subgraph "Model Loading System"
        MLS_load_model_processor["_load_model_processor()"]
        MLS_transformers_model["Qwen3OmniMoeForConditionalGeneration"]
        MLS_vllm_model["LLM"]
        MLS_processor["Qwen3OmniMoeProcessor"]
    end
    
    subgraph "Processing Pipeline"
        PP_process_mm_info["process_mm_info()"]
        PP_apply_chat_template["processor.apply_chat_template()"]
        PP_model_generate["model.generate()"]
        PP_batch_decode["processor.batch_decode()"]
    end
    
    subgraph "Configuration"
        CFG_args["args"]
        CFG_checkpoint_path["DEFAULT_CKPT_PATH"]
        CFG_use_transformers["--use-transformers"]
        CFG_flash_attn2["--flash-attn2"]
    end
    
    UI_AudioInput --> DCF_on_submit
    UI_Parameters --> DCF_on_submit
    DCF_on_submit --> DCF_generate_caption
    DCF_generate_caption --> UI_TextOutput
    
    DCF_generate_caption --> PP_process_mm_info
    DCF_generate_caption --> PP_apply_chat_template
    DCF_generate_caption --> PP_model_generate
    DCF_generate_caption --> PP_batch_decode
    
    MLS_load_model_processor --> MLS_transformers_model
    MLS_load_model_processor --> MLS_vllm_model
    MLS_load_model_processor --> MLS_processor
    
    CFG_args --> MLS_load_model_processor
    CFG_checkpoint_path --> MLS_load_model_processor
```

**Sources:** [web_demo_captioner.py:1-185]()

## User Interface Components

The Audio Captioner Demo provides a clean, focused interface built with Gradio that emphasizes ease of use for audio captioning tasks.

### Interface Layout

```mermaid
graph LR
    subgraph "Left Panel - Input Controls"
        LP_audio_input["gr.Audio(sources=['upload', 'microphone'])"]
        LP_accordion["gr.Accordion('Generation Parameters')"]
        LP_temperature["gr.Slider('Temperature')"]
        LP_top_p["gr.Slider('Top P')"]
        LP_top_k["gr.Slider('Top K')"]
        LP_submit_btn["gr.Button('Submit')"]
        LP_clear_btn["gr.Button('Clear')"]
    end
    
    subgraph "Right Panel - Output Display"
        RP_output_caption["gr.Textbox('Caption Result')"]
    end
    
    LP_audio_input --> RP_output_caption
    LP_temperature --> RP_output_caption
    LP_top_p --> RP_output_caption
    LP_top_k --> RP_output_caption
    LP_submit_btn --> RP_output_caption
```

**Sources:** [web_demo_captioner.py:118-151]()

### Interface Features

| Component | Type | Description | Configuration |
|-----------|------|-------------|---------------|
| Audio Input | `gr.Audio` | Upload files or record live audio | `sources=['upload', 'microphone']`, `type="filepath"` |
| Temperature | `gr.Slider` | Controls randomness in generation | Range: 0.1-2.0, Default: 0.6 |
| Top P | `gr.Slider` | Nucleus sampling parameter | Range: 0.05-1.0, Default: 0.95 |
| Top K | `gr.Slider` | Top-k sampling parameter | Range: 1-100, Default: 20 |
| Caption Output | `gr.Textbox` | Displays generated caption | 15 lines, non-interactive |

**Sources:** [web_demo_captioner.py:123-139]()

## Backend Processing Flow

The demo supports both Transformers and vLLM backends for inference, with automatic backend selection based on command-line arguments.

### Message Processing Pipeline

```mermaid
graph TD
    subgraph "Input Processing"
        IP_audio_path["audio_path"]
        IP_messages["messages = [{'role': 'user', 'content': [{'type': 'audio', 'audio': audio_path}]}]"]
        IP_process_mm_info["process_mm_info(messages, use_audio_in_video=True)"]
        IP_chat_template["processor.apply_chat_template()"]
    end
    
    subgraph "Backend Selection"
        BS_use_transformers["use_transformers"]
        BS_transformers_path["Transformers Backend"]
        BS_vllm_path["vLLM Backend"]
    end
    
    subgraph "Transformers Processing"
        TP_processor_inputs["processor(text=text, audio=audios)"]
        TP_model_generate["model.generate()"]
        TP_batch_decode["processor.batch_decode()"]
    end
    
    subgraph "vLLM Processing"
        VP_sampling_params["SamplingParams()"]
        VP_inputs["{'prompt': text, 'multi_modal_data': {'audio': audios}}"]
        VP_model_generate["model.generate()"]
        VP_extract_text["outputs[0].outputs[0].text"]
    end
    
    IP_audio_path --> IP_messages
    IP_messages --> IP_process_mm_info
    IP_messages --> IP_chat_template
    
    BS_use_transformers --> BS_transformers_path
    BS_use_transformers --> BS_vllm_path
    
    BS_transformers_path --> TP_processor_inputs
    TP_processor_inputs --> TP_model_generate
    TP_model_generate --> TP_batch_decode
    
    BS_vllm_path --> VP_sampling_params
    VP_sampling_params --> VP_inputs
    VP_inputs --> VP_model_generate
    VP_model_generate --> VP_extract_text
```

**Sources:** [web_demo_captioner.py:50-107]()

### Model Loading Configuration

The demo automatically loads the appropriate model based on the selected backend:

| Backend | Model Class | Configuration Options |
|---------|-------------|----------------------|
| Transformers | `Qwen3OmniMoeForConditionalGeneration` | `flash_attention_2`, `device_map="auto"`, `dtype='auto'` |
| vLLM | `LLM` | `gpu_memory_utilization=0.95`, `tensor_parallel_size`, `limit_mm_per_prompt={'audio': 1}` |

**Sources:** [web_demo_captioner.py:12-42]()

## Configuration Options

### Command Line Arguments

```mermaid
graph LR
    subgraph "Model Configuration"
        MC_checkpoint_path["--checkpoint-path"]
        MC_flash_attn2["--flash-attn2"]
        MC_use_transformers["--use-transformers"]
    end
    
    subgraph "Server Configuration"
        SC_share["--share"]
        SC_inbrowser["--inbrowser"]
        SC_server_port["--server-port"]
        SC_server_name["--server-name"]
    end
    
    subgraph "Default Values"
        DV_default_ckpt["DEFAULT_CKPT_PATH = 'Qwen/Qwen3-Omni-30B-A3B-Captioner'"]
        DV_default_port["server_port = 8901"]
        DV_default_name["server_name = '127.0.0.1'"]
    end
    
    MC_checkpoint_path --> DV_default_ckpt
    SC_server_port --> DV_default_port
    SC_server_name --> DV_default_name
```

**Sources:** [web_demo_captioner.py:162-179]()

### Generation Parameters

The interface provides real-time control over generation parameters through Gradio sliders:

- **Temperature** (`0.1-2.0`, default `0.6`): Controls the randomness of the generation
- **Top P** (`0.05-1.0`, default `0.95`): Nucleus sampling threshold
- **Top K** (`1-100`, default `20`): Limits vocabulary to top K tokens

For Transformers backend, additional thinker-specific parameters are automatically configured:
- `thinker_max_new_tokens=32768`
- `thinker_do_sample=True`
- `use_audio_in_video=True`

**Sources:** [web_demo_captioner.py:66-75](), [web_demo_captioner.py:86-91](), [web_demo_captioner.py:125-128]()

## Usage Workflow

### Basic Operation Flow

```mermaid
graph TD
    subgraph "User Actions"
        UA_upload_audio["Upload Audio File"]
        UA_record_audio["Record Audio"]
        UA_set_params["Adjust Parameters"]
        UA_submit["Click Submit"]
        UA_clear["Click Clear"]
    end
    
    subgraph "System Processing"
        SP_on_submit["on_submit()"]
        SP_generate_caption["generate_caption_from_audio()"]
        SP_validate_input["Validate audio_path"]
        SP_process_audio["Process Audio Content"]
        SP_return_caption["Return Caption"]
    end
    
    subgraph "Interface Updates"
        IU_disable_button["gr.update(interactive=False)"]
        IU_show_caption["Update output_caption"]
        IU_enable_button["gr.update(interactive=True)"]
        IU_clear_fields["Clear inputs and outputs"]
    end
    
    UA_upload_audio --> SP_on_submit
    UA_record_audio --> SP_on_submit
    UA_set_params --> SP_on_submit
    UA_submit --> SP_on_submit
    
    SP_on_submit --> SP_validate_input
    SP_validate_input --> SP_generate_caption
    SP_generate_caption --> SP_process_audio
    SP_process_audio --> SP_return_caption
    
    SP_on_submit --> IU_disable_button
    SP_return_caption --> IU_show_caption
    SP_return_caption --> IU_enable_button
    
    UA_clear --> IU_clear_fields
```

**Sources:** [web_demo_captioner.py:109-116](), [web_demo_captioner.py:141-150]()

### Environment Setup

The demo configures specific environment variables for optimal vLLM performance:

- `VLLM_USE_V1='0'`: Uses vLLM v0 API
- `VLLM_WORKER_MULTIPROC_METHOD='spawn'`: Sets multiprocessing method

**Sources:** [web_demo_captioner.py:9-10]()

## Server Configuration

The demo launches with queue management and concurrency settings optimized for the selected backend:

- **Transformers**: `default_concurrency_limit=1` (single request processing)
- **vLLM**: `default_concurrency_limit=100` (high concurrency support)
- **Common**: `max_size=100`, `max_threads=100`, `ssr_mode=False`

**Sources:** [web_demo_captioner.py:152-157]()

---

# Page: Use Cases & Examples

# Use Cases & Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/audio_visual_dialogue.ipynb](cookbooks/audio_visual_dialogue.ipynb)
- [cookbooks/audio_visual_question.ipynb](cookbooks/audio_visual_question.ipynb)
- [cookbooks/omni_captioner.ipynb](cookbooks/omni_captioner.ipynb)

</details>



This document provides a comprehensive collection of practical examples demonstrating Qwen3-Omni's capabilities across different domains and modalities. It covers audio processing, visual processing, and multimodal applications through the cookbook examples included in the repository.

For information about system architecture and model variants, see [Core System Architecture](#3). For details about web interfaces and deployment, see [User Interfaces](#4) and [Deployment & Infrastructure](#6).

## Overview of Example Categories

Qwen3-Omni supports three main categories of use cases, each implemented through dedicated cookbook examples that demonstrate specific capabilities and integration patterns.

```mermaid
graph TD
    subgraph "Audio Processing Use Cases"
        A1["audio_caption.ipynb"]
        A2["audio_function_call.ipynb"] 
        A3["speech_recognition.ipynb"]
        A4["speech_translation.ipynb"]
        A5["sound_analysis.ipynb"]
        A6["music_analysis.ipynb"]
        A7["mixed_audio_analysis.ipynb"]
    end
    
    subgraph "Visual Processing Use Cases"
        V1["image_question.ipynb"]
        V2["image_math.ipynb"]
        V3["object_grounding.ipynb"]
        V4["ocr.ipynb"]
        V5["video_description.ipynb"]
        V6["video_navigation.ipynb"]
        V7["video_scene_transition.ipynb"]
    end
    
    subgraph "Multimodal Use Cases"
        M1["audio_visual_dialogue.ipynb"]
        M2["audio_visual_interaction.ipynb"]
        M3["audio_visual_question.ipynb"]
        M4["omni_captioner.ipynb"]
    end
    
    subgraph "Core Processing Pipeline"
        CP["Qwen3OmniMoeProcessor"]
        MM["process_mm_info"]
        RM["run_model"]
    end
    
    A1 --> CP
    A2 --> CP
    A3 --> CP
    A4 --> CP
    A5 --> CP
    A6 --> CP
    A7 --> CP
    
    V1 --> CP
    V2 --> CP
    V3 --> CP
    V4 --> CP
    V5 --> CP
    V6 --> CP
    V7 --> CP
    
    M1 --> CP
    M2 --> CP
    M3 --> CP
    M4 --> CP
    
    CP --> MM
    MM --> RM
```

**Use Case Implementation Pattern**

All cookbook examples follow a consistent implementation pattern using core Qwen3-Omni components:

```mermaid
graph LR
    subgraph "Input Processing"
        I1["Audio Files"]
        I2["Image Files"]
        I3["Video Files"]
        I4["Text Prompts"]
    end
    
    subgraph "Core Components"
        PROC["Qwen3OmniMoeProcessor.from_pretrained"]
        MMINFO["process_mm_info"]
        MODEL["Qwen3OmniMoeForConditionalGeneration / LLM"]
    end
    
    subgraph "Backend Selection"
        TF["USE_TRANSFORMERS = True"]
        VLLM["USE_TRANSFORMERS = False"]
    end
    
    subgraph "Output Generation"
        O1["Text Response"]
        O2["Audio Output"]
        O3["Structured Data"]
    end
    
    I1 --> PROC
    I2 --> PROC
    I3 --> PROC
    I4 --> PROC
    
    PROC --> MMINFO
    MMINFO --> MODEL
    
    TF --> MODEL
    VLLM --> MODEL
    
    MODEL --> O1
    MODEL --> O2
    MODEL --> O3
```

Sources: [cookbooks/audio_visual_dialogue.ipynb:35-57](), [cookbooks/audio_visual_question.ipynb:35-57]()

## Common Implementation Components

### Model Loading and Configuration

All cookbook examples use a standardized model loading pattern through the `_load_model_processor` function:

| Component | Transformers Backend | vLLM Backend |
|-----------|---------------------|--------------|
| Model Class | `Qwen3OmniMoeForConditionalGeneration` | `LLM` |
| Configuration | Flash Attention 2 support, device mapping | GPU memory utilization, tensor parallelism |
| Multimodal Limits | Handled by processor | `limit_mm_per_prompt` parameter |

### Processing Pipeline

The `run_model` function provides a unified interface for both backends:

```mermaid
graph TD
    subgraph "Input Preparation"
        CT["processor.apply_chat_template"]
        PMM["process_mm_info"]
    end
    
    subgraph "Backend Processing"
        TF_PROC["Transformers: processor(text, audio, images, videos)"]
        VLLM_PROC["vLLM: multi_modal_data dict"]
    end
    
    subgraph "Generation Parameters"
        GP1["thinker_max_new_tokens: 8192"]
        GP2["speaker selection"]
        GP3["return_audio flag"]
        GP4["use_audio_in_video flag"]
    end
    
    subgraph "Output Processing"
        DEC["processor.batch_decode"]
        AUD["Audio conversion to int16"]
    end
    
    CT --> TF_PROC
    PMM --> TF_PROC
    CT --> VLLM_PROC
    PMM --> VLLM_PROC
    
    TF_PROC --> GP1
    VLLM_PROC --> GP1
    GP1 --> GP2
    GP2 --> GP3
    GP3 --> GP4
    
    GP4 --> DEC
    DEC --> AUD
```

Sources: [cookbooks/audio_visual_dialogue.ipynb:59-88](), [cookbooks/audio_visual_question.ipynb:59-88]()

## Audio Processing Examples

Audio processing capabilities demonstrate Qwen3-Omni's ability to understand and analyze various types of audio content, from speech to music and environmental sounds.

### Speech Recognition and Processing

| Use Case | Notebook | Key Features |
|----------|----------|--------------|
| Audio Captioning | `audio_caption.ipynb` | Generate descriptive text from audio content |
| Speech Recognition | `speech_recognition.ipynb` | Convert speech to text with high accuracy |
| Speech Translation | `speech_translation.ipynb` | Translate spoken content across 19 languages |
| Function Calling | `audio_function_call.ipynb` | Execute commands based on voice instructions |

### Advanced Audio Analysis

| Use Case | Notebook | Key Features |
|----------|----------|--------------|
| Sound Analysis | `sound_analysis.ipynb` | Identify and classify environmental sounds |
| Music Analysis | `music_analysis.ipynb` | Analyze musical content, tempo, and structure |
| Mixed Audio | `mixed_audio_analysis.ipynb` | Separate and analyze multiple audio sources |

```mermaid
graph TD
    subgraph "Audio Input Types"
        AI1["Speech Audio"]
        AI2["Music Files"]
        AI3["Environmental Sounds"]
        AI4["Mixed Audio Sources"]
    end
    
    subgraph "Processing Capabilities"
        PC1["19 Language Support"]
        PC2["Speaker Recognition"]
        PC3["Audio Captioning"]
        PC4["Command Processing"]
    end
    
    subgraph "Output Formats"
        OF1["Text Transcription"]
        OF2["Structured Analysis"]
        OF3["Function Calls"]
        OF4["Multilingual Translation"]
    end
    
    AI1 --> PC1
    AI2 --> PC2
    AI3 --> PC3
    AI4 --> PC4
    
    PC1 --> OF1
    PC2 --> OF2
    PC3 --> OF3
    PC4 --> OF4
```

Sources: Repository structure analysis from provided diagrams

## Visual Processing Examples

Visual processing capabilities cover both static images and dynamic video content, enabling comprehensive visual understanding and analysis.

### Image Understanding Tasks

| Use Case | Notebook | Key Features |
|----------|----------|--------------|
| Image Q&A | `image_question.ipynb` | Answer questions about image content |
| Mathematical OCR | `image_math.ipynb` | Solve mathematical problems from images |
| Object Grounding | `object_grounding.ipynb` | Locate and identify objects in images |
| Text Recognition | `ocr.ipynb` | Extract text from images with high accuracy |

### Video Analysis Applications

| Use Case | Notebook | Key Features |
|----------|----------|--------------|
| Video Description | `video_description.ipynb` | Generate detailed descriptions of video content |
| Video Navigation | `video_navigation.ipynb` | Navigate and search through video content |
| Scene Transition | `video_scene_transition.ipynb` | Detect and analyze scene changes |

```mermaid
graph TD
    subgraph "Visual Input Processing"
        VIP1["Static Images"]
        VIP2["Video Streams"]
        VIP3["Document Images"]
        VIP4["Mathematical Notation"]
    end
    
    subgraph "Analysis Capabilities"
        AC1["Object Detection"]
        AC2["Text Extraction"]
        AC3["Scene Understanding"]
        AC4["Temporal Analysis"]
    end
    
    subgraph "Application Domains"
        AD1["Educational Content"]
        AD2["Document Processing"]
        AD3["Media Analysis"]
        AD4["Navigation Systems"]
    end
    
    VIP1 --> AC1
    VIP2 --> AC3
    VIP3 --> AC2
    VIP4 --> AC2
    
    AC1 --> AD3
    AC2 --> AD2
    AC3 --> AD1
    AC4 --> AD4
```

Sources: Repository structure analysis from provided diagrams

## Multimodal Applications

Multimodal applications combine audio, visual, and text processing to create sophisticated interactive experiences that leverage Qwen3-Omni's comprehensive understanding capabilities.

### Interactive Dialogue Systems

The `audio_visual_dialogue.ipynb` cookbook demonstrates real-time multimodal conversation capabilities:

```mermaid
graph LR
    subgraph "Input Modalities"
        IM1["Video with Audio"]
        IM2["Images"]
        IM3["Text Queries"]
        IM4["Voice Commands"]
    end
    
    subgraph "Processing Configuration"
        PC1["USE_AUDIO_IN_VIDEO = True"]
        PC2["RETURN_AUDIO = True"]
        PC3["speaker = 'Ethan'"]
        PC4["thinker_do_sample = False"]
    end
    
    subgraph "Output Generation"
        OG1["Text Response"]
        OG2["Synthesized Audio"]
        OG3["Context Understanding"]
    end
    
    IM1 --> PC1
    IM2 --> PC1
    IM3 --> PC2
    IM4 --> PC3
    
    PC1 --> OG1
    PC2 --> OG2
    PC3 --> OG3
    PC4 --> OG3
```

### Question Answering with Media Context

The `audio_visual_question.ipynb` example shows how to perform contextual Q&A with multimedia content:

**Example Usage Pattern:**
```python
messages = [
    {
        "role": "user", 
        "content": [
            {"type": "video", "video": video_path},
            {"type": "text", "text": "What was the first sentence the boy said when he met the girl?"}
        ]
    }
]
```

| Configuration | Transformers Backend | vLLM Backend |
|---------------|---------------------|--------------|
| Model Loading | Flash Attention 2, device mapping | GPU utilization 0.95, tensor parallel |
| Input Processing | `processor(text, audio, images, videos)` | `multi_modal_data` dictionary |
| Generation | `model.generate(**inputs)` | `model.generate(inputs, sampling_params)` |

### Comprehensive Captioning

The `omni_captioner.ipynb` demonstrates unified captioning across all supported modalities:

```mermaid
graph TD
    subgraph "Captioner Model Variant"
        CMV["Qwen3-Omni-30B-A3B-Captioner"]
    end
    
    subgraph "Specialized Processing"
        SP1["Audio Content Analysis"]
        SP2["Visual Scene Description"]
        SP3["Temporal Understanding"]
        SP4["Context Integration"]
    end
    
    subgraph "Output Formats"
        OF1["Detailed Descriptions"]
        OF2["Structured Metadata"]
        OF3["Accessibility Text"]
        OF4["Content Summaries"]
    end
    
    CMV --> SP1
    CMV --> SP2
    CMV --> SP3
    CMV --> SP4
    
    SP1 --> OF1
    SP2 --> OF2
    SP3 --> OF3
    SP4 --> OF4
```

Sources: [cookbooks/audio_visual_dialogue.ipynb:193-212](), [cookbooks/audio_visual_question.ipynb:192-277]()

## Implementation Guidelines

### Backend Selection Criteria

| Requirement | Recommended Backend | Configuration |
|-------------|-------------------|---------------|
| Research & Development | Transformers | `USE_TRANSFORMERS = True`, Flash Attention 2 |
| Production Deployment | vLLM | High throughput, tensor parallelism |
| Audio Output Generation | Transformers | `return_audio = True`, speaker selection |
| Memory Constraints | vLLM | `gpu_memory_utilization = 0.95` |

### Multimodal Processing Configuration

Key parameters for multimodal processing:

| Parameter | Purpose | Default Value |
|-----------|---------|---------------|
| `use_audio_in_video` | Extract audio from video files | `True` |
| `limit_mm_per_prompt` | Restrict multimodal inputs per request | `{'image': 1, 'video': 3, 'audio': 3}` |
| `max_model_len` | Maximum sequence length | `32768` |
| `thinker_max_new_tokens` | Maximum reasoning tokens | `8192` |

### Error Handling and Optimization

Common configuration patterns for reliable operation:

```python
# Environment setup for optimal performance
os.environ['VLLM_USE_V1'] = '0'
os.environ['VLLM_WORKER_MULTIPROC_METHOD'] = 'spawn'
os.environ["VLLM_LOGGING_LEVEL"] = "ERROR"

# Warning suppression for clean output
warnings.filterwarnings('ignore', category=DeprecationWarning)
warnings.filterwarnings('ignore', category=FutureWarning)
warnings.filterwarnings('ignore', category=UserWarning)
```

Sources: [cookbooks/audio_visual_dialogue.ipynb:18-30](), [cookbooks/audio_visual_question.ipynb:18-30]()

---

# Page: Audio Processing Examples

# Audio Processing Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/audio_caption.ipynb](cookbooks/audio_caption.ipynb)
- [cookbooks/mixed_audio_analysis.ipynb](cookbooks/mixed_audio_analysis.ipynb)
- [cookbooks/music_analysis.ipynb](cookbooks/music_analysis.ipynb)
- [cookbooks/sound_analysis.ipynb](cookbooks/sound_analysis.ipynb)
- [cookbooks/speech_recognition.ipynb](cookbooks/speech_recognition.ipynb)
- [cookbooks/speech_translation.ipynb](cookbooks/speech_translation.ipynb)

</details>



This document covers the audio processing capabilities of Qwen3-Omni through practical cookbook examples. It demonstrates how to implement various audio-related tasks including speech recognition, audio captioning, music analysis, and audio translation using the Qwen3-Omni model infrastructure.

For visual processing examples, see [Visual Processing Examples](#5.2). For multimodal applications combining audio with other modalities, see [Multimodal Applications](#5.3).

## Overview

The audio processing examples showcase Qwen3-Omni's ability to understand and analyze audio content across multiple domains. The system supports both Transformers and vLLM backends, providing flexibility for different deployment scenarios and performance requirements.

## Audio Processing Pipeline Architecture

```mermaid
flowchart TD
    A["Audio Input"] --> B["librosa/audioread"]
    B --> C["process_mm_info()"]
    C --> D["Qwen3OmniMoeProcessor"]
    D --> E{"Backend Selection"}
    E --> F["Qwen3OmniMoeForConditionalGeneration"]
    E --> G["vLLM LLM"]
    F --> H["model.generate()"]
    G --> I["LLM.generate()"]
    H --> J["Text Response"]
    I --> J
    H --> K["Audio Response (optional)"]
    J --> L["Output Processing"]
    K --> L
```

**Sources:** [cookbooks/audio_caption.ipynb:32-88](), [cookbooks/speech_recognition.ipynb:32-88](), [cookbooks/mixed_audio_analysis.ipynb:32-88]()

## Backend Systems Configuration

The audio processing examples support two primary backends with different optimization characteristics:

### Transformers Backend

```mermaid
flowchart LR
    A["USE_TRANSFORMERS=True"] --> B["Qwen3OmniMoeForConditionalGeneration.from_pretrained()"]
    B --> C{"TRANSFORMERS_USE_FLASH_ATTN2?"}
    C -->|True| D["attn_implementation='flash_attention_2'"]
    C -->|False| E["Standard Attention"]
    D --> F["Model with Flash Attention"]
    E --> F
    F --> G["processor.apply_chat_template()"]
    G --> H["model.generate()"]
```

### vLLM Backend

```mermaid
flowchart LR
    A["USE_TRANSFORMERS=False"] --> B["vLLM.LLM()"]
    B --> C["tensor_parallel_size=torch.cuda.device_count()"]
    C --> D["limit_mm_per_prompt={'audio': 3}"]
    D --> E["SamplingParams"]
    E --> F["LLM.generate()"]
```

**Sources:** [cookbooks/audio_caption.ipynb:35-57](), [cookbooks/speech_recognition.ipynb:35-57]()

## Audio Processing Task Categories

The cookbook examples demonstrate six primary audio processing capabilities:

| Task Type | Notebook | Primary Function | Use Cases |
|-----------|----------|------------------|-----------|
| Audio Captioning | `audio_caption.ipynb` | Generate descriptive text from audio | Content description, accessibility |
| Speech Recognition | `speech_recognition.ipynb` | Convert speech to text | Transcription, voice commands |
| Speech Translation | `speech_translation.ipynb` | Translate spoken language | Multilingual communication |
| Music Analysis | `music_analysis.ipynb` | Analyze musical content | Genre detection, composition analysis |
| Sound Analysis | `sound_analysis.ipynb` | Identify and classify sounds | Environmental audio, sound effects |
| Mixed Audio Analysis | `mixed_audio_analysis.ipynb` | Process multi-source audio | Complex audio scenes, source separation |

**Sources:** [cookbooks/audio_caption.ipynb:7-9](), [cookbooks/speech_recognition.ipynb:7-9](), [cookbooks/speech_translation.ipynb:7-9](), [cookbooks/music_analysis.ipynb:7-9](), [cookbooks/sound_analysis.ipynb:7-9](), [cookbooks/mixed_audio_analysis.ipynb:7-9]()

## Common Implementation Pattern

All audio processing examples follow a consistent implementation pattern:

### Environment Setup

```mermaid
flowchart TD
    A["Environment Variables"] --> B["os.environ['VLLM_USE_V1'] = '0'"]
    A --> C["os.environ['VLLM_WORKER_MULTIPROC_METHOD'] = 'spawn'"]
    A --> D["os.environ['VLLM_LOGGING_LEVEL'] = 'ERROR'"]
    A --> E["os.environ['CUDA_VISIBLE_DEVICES'] = '0'"]
    B --> F["Warning Filters"]
    C --> F
    D --> F
    E --> F
    F --> G["Import Dependencies"]
```

### Model Loading Function

The `_load_model_processor()` function implements the backend selection logic:

```mermaid
flowchart TD
    A["_load_model_processor()"] --> B{"USE_TRANSFORMERS?"}
    B -->|True| C["Qwen3OmniMoeForConditionalGeneration"]
    B -->|False| D["vLLM.LLM"]
    C --> E{"TRANSFORMERS_USE_FLASH_ATTN2?"}
    E -->|True| F["Flash Attention 2"]
    E -->|False| G["Standard Loading"]
    F --> H["Qwen3OmniMoeProcessor.from_pretrained()"]
    G --> H
    D --> I["LLM Configuration"]
    I --> H
    H --> J["Return model, processor"]
```

**Sources:** [cookbooks/audio_caption.ipynb:35-57](), [cookbooks/speech_recognition.ipynb:35-57]()

### Audio Processing Workflow

The `run_model()` function handles the core audio processing pipeline:

```mermaid
flowchart TD
    A["run_model()"] --> B{"Backend Type?"}
    B -->|Transformers| C["processor.apply_chat_template()"]
    B -->|vLLM| D["SamplingParams"]
    C --> E["process_mm_info()"]
    E --> F["processor() - tokenization"]
    F --> G["model.generate()"]
    G --> H["processor.batch_decode()"]
    D --> I["vLLM input formatting"]
    I --> J["LLM.generate()"]
    J --> K["Extract response text"]
    H --> L["Return response, audio"]
    K --> L
```

**Sources:** [cookbooks/audio_caption.ipynb:59-88](), [cookbooks/speech_recognition.ipynb:59-88]()

## Generation Parameters

The audio processing examples use specific generation parameters optimized for different tasks:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `thinker_return_dict_in_generate` | `True` | Enable thinking mode output |
| `thinker_max_new_tokens` | `8192` | Maximum tokens for reasoning |
| `thinker_do_sample` | `False` | Deterministic thinking output |
| `speaker` | `"Ethan"` | Voice selection for audio output |
| `use_audio_in_video` | `True/False` | Audio extraction from video |
| `return_audio` | `True/False` | Generate audio response |

**Sources:** [cookbooks/audio_caption.ipynb:65-71](), [cookbooks/speech_recognition.ipynb:65-71]()

## Audio Input Processing

The examples utilize `librosa` and `audioread` for audio file handling:

```mermaid
flowchart LR
    A["Audio File"] --> B["librosa.load()"]
    B --> C["Audio Array"]
    C --> D["process_mm_info()"]
    D --> E["Processor Input"]
    E --> F["Model Generation"]
```

The `process_mm_info()` function extracts and processes multimodal information including audio data from the input messages.

**Sources:** [cookbooks/audio_caption.ipynb:130-134](), [cookbooks/speech_recognition.ipynb:130-134]()

## Model Configuration

All examples use consistent model configuration:

- **Model Path**: `"Qwen/Qwen3-Omni-30B-A3B-Instruct"` or `"Qwen/Qwen3-Omni-30B-A3B-Thinking"`
- **GPU Configuration**: Single GPU setup with `CUDA_VISIBLE_DEVICES`
- **vLLM Settings**: `gpu_memory_utilization=0.95`, `max_num_seqs=1`, `max_model_len=32768`

**Sources:** [cookbooks/audio_caption.ipynb:136-145](), [cookbooks/speech_recognition.ipynb:136-145]()

---

# Page: Visual Processing Examples

# Visual Processing Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/image_math.ipynb](cookbooks/image_math.ipynb)
- [cookbooks/image_question.ipynb](cookbooks/image_question.ipynb)
- [cookbooks/object_grounding.ipynb](cookbooks/object_grounding.ipynb)
- [cookbooks/ocr.ipynb](cookbooks/ocr.ipynb)
- [cookbooks/video_description.ipynb](cookbooks/video_description.ipynb)
- [cookbooks/video_navigation.ipynb](cookbooks/video_navigation.ipynb)
- [cookbooks/video_scene_transition.ipynb](cookbooks/video_scene_transition.ipynb)

</details>



This page provides comprehensive examples demonstrating Qwen3-Omni's visual processing capabilities for both image and video analysis tasks. The examples showcase practical implementations for image question answering, mathematical problem solving, optical character recognition, object detection, video description, navigation assistance, and scene transition analysis.

For audio-related processing tasks, see [Audio Processing Examples](#5.1). For examples combining multiple modalities, see [Multimodal Applications](#5.3).

## Architecture Overview

The visual processing examples follow a consistent architecture pattern using the core Qwen3-Omni components. All examples utilize the same foundational processing pipeline with specialized configurations for different visual tasks.

### Core Processing Pipeline

```mermaid
graph TD
    A["Visual Input"] --> B["process_mm_info()"]
    B --> C["Qwen3OmniMoeProcessor"]
    C --> D{"Backend Selection"}
    D -->|Transformers| E["Qwen3OmniMoeForConditionalGeneration"]
    D -->|vLLM| F["LLM"]
    E --> G["Model Generation"]
    F --> G
    G --> H["Text Response"]
    G --> I["Audio Response (Optional)"]
```

Sources: [cookbooks/image_math.ipynb:35-88](), [cookbooks/image_question.ipynb:35-88](), [cookbooks/ocr.ipynb:35-88]()

### Visual Processing Cookbook Structure

```mermaid
graph LR
    A["Image Processing"] --> B["image_question.ipynb"]
    A --> C["image_math.ipynb"] 
    A --> D["ocr.ipynb"]
    A --> E["object_grounding.ipynb"]
    
    F["Video Processing"] --> G["video_description.ipynb"]
    F --> H["video_navigation.ipynb"]
    F --> I["video_scene_transition.ipynb"]
    
    B --> J["_load_model_processor()"]
    C --> J
    D --> J
    E --> J
    G --> J
    H --> J
    I --> J
    
    J --> K["run_model()"]
```

Sources: [cookbooks/image_math.ipynb:1-10](), [cookbooks/image_question.ipynb:1-10](), [cookbooks/ocr.ipynb:1-10](), [cookbooks/object_grounding.ipynb:1-10](), [cookbooks/video_description.ipynb:1-10](), [cookbooks/video_navigation.ipynb:1-10](), [cookbooks/video_scene_transition.ipynb:1-10]()

## Image Processing Examples

### Image Question Answering

The `image_question.ipynb` cookbook demonstrates general-purpose image understanding through question-answering interactions. This example showcases the model's ability to analyze and describe visual content in response to natural language queries.

**Key Components:**
- Model: `Qwen/Qwen3-Omni-30B-A3B-Instruct`
- Processor: `Qwen3OmniMoeProcessor` 
- Backend: Configurable (Transformers/vLLM)

**Configuration Variables:**
- `USE_TRANSFORMERS = False` - Uses vLLM backend by default
- `USE_AUDIO_IN_VIDEO = True` - Enables audio processing in video inputs
- `RETURN_AUDIO = False` - Text-only responses

Sources: [cookbooks/image_question.ipynb:137-147](), [cookbooks/image_question.ipynb:59-87]()

### Mathematical Problem Solving

The `image_math.ipynb` cookbook specializes in solving mathematical problems from visual inputs. It processes images containing mathematical expressions, diagrams, or word problems and provides step-by-step solutions.

**Model Configuration:**
- Uses `Qwen/Qwen3-Omni-30B-A3B-Thinking` for enhanced reasoning
- Includes `thinker_max_new_tokens=8192` for extended chain-of-thought processing
- Supports complex mathematical reasoning through visual analysis

Sources: [cookbooks/image_math.ipynb:139](), [cookbooks/image_math.ipynb:65-71]()

### Optical Character Recognition (OCR)

The `ocr.ipynb` cookbook demonstrates text extraction from images with high accuracy across multiple languages and formats. This example handles various text layouts, fonts, and image qualities.

**Features:**
- Multi-language text recognition
- Document layout preservation
- Handwritten text support
- Table and structured text extraction

Sources: [cookbooks/ocr.ipynb:1-10]()

### Object Detection and Grounding

The `object_grounding.ipynb` cookbook provides object detection with spatial localization capabilities. It identifies objects in images and returns precise bounding box coordinates.

**Specialized Functions:**

| Function | Purpose |
|----------|---------|
| `extract_json_from_string()` | Parses JSON responses containing bounding box data |
| `draw_normalized_bounding_boxes()` | Visualizes detection results with overlay boxes |

**Output Format:**
- Normalized coordinates in 1000-scale format
- JSON structure with `bbox_2d` arrays
- Visual annotation support

Sources: [cookbooks/object_grounding.ipynb:163-217](), [cookbooks/object_grounding.ipynb:186-216]()

## Video Processing Examples

### Video Content Description

The `video_description.ipynb` cookbook analyzes video content and generates comprehensive descriptions of visual elements, actions, and scenes.

**Configuration:**
- `USE_AUDIO_IN_VIDEO = False` - Focuses on visual content only
- Supports remote video URLs via HTTP/HTTPS
- Temporal analysis across video frames

**Processing Pipeline:**
```mermaid
graph LR
    A["Video Input"] --> B["Frame Extraction"]
    B --> C["Visual Analysis"]
    C --> D["Temporal Understanding"]
    D --> E["Content Description"]
```

Sources: [cookbooks/video_description.ipynb:145](), [cookbooks/video_description.ipynb:195-214]()

### Video-Based Navigation

The `video_navigation.ipynb` cookbook provides directional guidance based on video content analysis. It interprets spatial relationships and provides navigation instructions.

**Use Cases:**
- Indoor navigation assistance
- Spatial orientation guidance
- Object location queries
- Route planning support

Sources: [cookbooks/video_navigation.ipynb:193-211]()

### Scene Transition Analysis

The `video_scene_transition.ipynb` cookbook analyzes temporal changes in video content, identifying scene boundaries and describing transitions between different visual contexts.

**Capabilities:**
- Scene boundary detection
- Transition type classification
- Content continuity analysis
- Temporal relationship understanding

Sources: [cookbooks/video_scene_transition.ipynb:193-212]()

## Backend Configuration

### Common Setup Pattern

All visual processing examples follow a standardized setup pattern using shared configuration functions:

```mermaid
graph TD
    A["Environment Setup"] --> B["Model Selection"]
    B --> C["Backend Configuration"]
    C --> D["Processor Initialization"]
    
    E["USE_TRANSFORMERS"] --> C
    F["TRANSFORMERS_USE_FLASH_ATTN2"] --> C
    G["MODEL_PATH"] --> B
    
    C --> H["Transformers Backend"]
    C --> I["vLLM Backend"]
    
    H --> J["Qwen3OmniMoeForConditionalGeneration"]
    I --> K["LLM with limit_mm_per_prompt"]
```

**Environment Variables:**
- `VLLM_USE_V1 = '0'` - vLLM version configuration
- `VLLM_WORKER_MULTIPROC_METHOD = 'spawn'` - Process spawning method
- `VLLM_LOGGING_LEVEL = "ERROR"` - Logging configuration
- `CUDA_VISIBLE_DEVICES` - GPU device selection

Sources: [cookbooks/image_math.ipynb:18-23](), [cookbooks/image_question.ipynb:18-23]()

### Model Loading Configuration

| Parameter | Transformers Backend | vLLM Backend |
|-----------|---------------------|--------------|
| Model Loading | `from_pretrained()` with device mapping | `LLM()` with tensor parallelism |
| Memory Management | `device_map="auto"` | `gpu_memory_utilization=0.95` |
| Attention | `flash_attention_2` support | Built-in optimization |
| Multimodal Limits | Processor-managed | `limit_mm_per_prompt={'image': 1, 'video': 3, 'audio': 3}` |

Sources: [cookbooks/image_math.ipynb:35-57](), [cookbooks/video_description.ipynb:47-54]()

### Generation Parameters

The `run_model()` function supports different generation parameters based on the selected backend:

**Transformers Parameters:**
- `thinker_return_dict_in_generate=True` - Enhanced reasoning output
- `thinker_max_new_tokens=8192` - Extended generation length
- `speaker="Ethan"` - Audio voice selection
- `return_audio` - Audio response control

**vLLM Parameters:**
- `SamplingParams(temperature=1e-2, top_p=0.1, top_k=1)` - Deterministic sampling
- `max_tokens=8192` - Response length limit

Sources: [cookbooks/image_math.ipynb:65-78](), [cookbooks/image_question.ipynb:77-86]()

---

# Page: Multimodal Applications

# Multimodal Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/audio_function_call.ipynb](cookbooks/audio_function_call.ipynb)
- [cookbooks/audio_visual_dialogue.ipynb](cookbooks/audio_visual_dialogue.ipynb)
- [cookbooks/audio_visual_interaction.ipynb](cookbooks/audio_visual_interaction.ipynb)
- [cookbooks/audio_visual_question.ipynb](cookbooks/audio_visual_question.ipynb)

</details>



This page covers advanced multimodal applications that combine multiple input modalities (text, audio, images, video) to create complex interactive systems and dialogue applications using Qwen3-Omni. These applications demonstrate sophisticated integration patterns that enable rich conversational experiences across different media types.

For basic audio processing tasks, see [Audio Processing Examples](#5.1). For visual processing capabilities, see [Visual Processing Examples](#5.2). For core system architecture details, see [Core System Architecture](#3).

## Architecture Overview

Multimodal applications in Qwen3-Omni leverage a unified processing pipeline that can simultaneously handle multiple input types and generate both text and audio responses. The architecture supports real-time dialogue systems, function calling with audio inputs, and complex audio-visual question answering.

```mermaid
graph TD
    subgraph "Input Modalities"
        A1["Text Input"]
        A2["Audio Input"] 
        A3["Image Input"]
        A4["Video Input"]
    end
    
    subgraph "Core Processing Pipeline"
        B1["Qwen3OmniMoeProcessor"]
        B2["process_mm_info"]
        B3["Qwen3OmniMoeForConditionalGeneration"]
        B4["vLLM LLM"]
    end
    
    subgraph "Multimodal Applications"
        C1["audio_function_call"]
        C2["audio_visual_dialogue"] 
        C3["audio_visual_interaction"]
        C4["audio_visual_question"]
    end
    
    subgraph "Output Generation"
        D1["Text Response"]
        D2["Audio Response"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    A4 --> B1
    
    B1 --> B2
    B2 --> B3
    B2 --> B4
    
    B3 --> C1
    B3 --> C2
    B3 --> C3
    B3 --> C4
    
    B4 --> C1
    B4 --> C2
    B4 --> C3
    B4 --> C4
    
    C1 --> D1
    C2 --> D1
    C3 --> D1
    C4 --> D1
    
    C1 --> D2
    C2 --> D2
    C3 --> D2
    C4 --> D2
```

**Sources:** [cookbooks/audio_function_call.ipynb:32-89](), [cookbooks/audio_visual_dialogue.ipynb:32-89](), [cookbooks/audio_visual_interaction.ipynb:32-89](), [cookbooks/audio_visual_question.ipynb:32-89]()

## Core Components

### Processing Pipeline

The multimodal processing pipeline consists of several key components that work together to handle diverse input types and generate appropriate responses.

| Component | Purpose | Key Parameters |
|-----------|---------|----------------|
| `Qwen3OmniMoeProcessor` | Tokenizes and processes multimodal inputs | `use_audio_in_video`, `return_tensors` |
| `process_mm_info` | Extracts and organizes multimodal data | `use_audio_in_video` parameter |
| `Qwen3OmniMoeForConditionalGeneration` | Transformers-based model for generation | `thinker_max_new_tokens`, `speaker`, `return_audio` |
| `LLM` (vLLM) | High-performance inference backend | `limit_mm_per_prompt`, `max_num_seqs` |

### Backend Configuration

```mermaid
graph LR
    subgraph "Model Loading Options"
        A1["USE_TRANSFORMERS=True"]
        A2["USE_TRANSFORMERS=False"]
    end
    
    subgraph "Transformers Backend"
        B1["Qwen3OmniMoeForConditionalGeneration.from_pretrained"]
        B2["Flash Attention 2"]
        B3["device_map='auto'"]
    end
    
    subgraph "vLLM Backend"  
        C1["LLM"]
        C2["trust_remote_code=True"]
        C3["limit_mm_per_prompt"]
        C4["max_num_seqs=1"]
    end
    
    A1 --> B1
    B1 --> B2
    B1 --> B3
    
    A2 --> C1
    C1 --> C2
    C1 --> C3
    C1 --> C4
```

**Sources:** [cookbooks/audio_function_call.ipynb:35-57](), [cookbooks/audio_visual_dialogue.ipynb:35-57](), [cookbooks/audio_visual_interaction.ipynb:35-57](), [cookbooks/audio_visual_question.ipynb:35-57]()

## Application Types

### Audio Function Calling

Audio function calling enables voice-based command execution and function invocation through natural speech inputs.

```mermaid
sequenceDiagram
    participant User
    participant audio_function_call
    participant process_mm_info
    participant Model
    participant Function
    
    User->>audio_function_call: Audio command
    audio_function_call->>process_mm_info: Extract audio data
    process_mm_info->>Model: Process audio + text
    Model->>Model: Generate function call
    Model->>Function: Execute function
    Function->>Model: Return result
    Model->>audio_function_call: Response + audio
    audio_function_call->>User: Audio response
```

**Sources:** [cookbooks/audio_function_call.ipynb:1-147]()

### Audio-Visual Dialogue

Interactive dialogue systems that process both audio and visual inputs to maintain context-aware conversations.

Key implementation features:
- `talker_do_sample=False` for consistent audio generation
- `thinker_return_dict_in_generate=True` for reasoning visibility
- `speaker="Ethan"` for voice selection
- Multi-turn conversation support

**Sources:** [cookbooks/audio_visual_dialogue.ipynb:59-89](), [cookbooks/audio_visual_dialogue.ipynb:121-127]()

### Audio-Visual Interaction

Real-time interaction systems that respond to combined audio and visual cues for complex multimodal understanding.

```mermaid
graph TD
    subgraph "Input Processing"
        A["Audio Stream"]
        B["Visual Data"] 
        C["Text Context"]
    end
    
    subgraph "Interaction Engine"
        D["run_model"]
        E["processor.apply_chat_template"]
        F["model.generate"]
    end
    
    subgraph "Generation Parameters"
        G["thinker_max_new_tokens=8192"]
        H["use_audio_in_video=True"]
        I["return_audio=False"]
    end
    
    A --> D
    B --> D 
    C --> D
    
    D --> E
    E --> F
    
    G --> F
    H --> F
    I --> F
```

**Sources:** [cookbooks/audio_visual_interaction.ipynb:59-89](), [cookbooks/audio_visual_interaction.ipynb:140-146]()

### Audio-Visual Question Answering

Sophisticated Q&A systems that analyze both audio and visual content to provide comprehensive answers.

**Sources:** [cookbooks/audio_visual_question.ipynb:1-150]()

## Implementation Patterns

### Common Setup Pattern

All multimodal applications follow a consistent setup pattern:

```python
# Environment configuration
os.environ['VLLM_USE_V1'] = '0'
os.environ['CUDA_VISIBLE_DEVICES'] = "0"

# Model selection
MODEL_PATH = "Qwen/Qwen3-Omni-30B-A3B-Instruct"
USE_TRANSFORMERS = True/False
TRANSFORMERS_USE_FLASH_ATTN2 = True

# Processing configuration  
USE_AUDIO_IN_VIDEO = True
RETURN_AUDIO = True/False
```

### Generation Configuration

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `thinker_max_new_tokens` | Reasoning token limit | 8192 |
| `thinker_do_sample` | Deterministic reasoning | False |
| `talker_do_sample` | Audio generation sampling | False |
| `speaker` | Voice selection | "Ethan" |
| `use_audio_in_video` | Video audio processing | True |
| `return_audio` | Audio response generation | True/False |

### Backend Selection Logic

The `_load_model_processor` function implements backend selection:

```python
if USE_TRANSFORMERS:
    # Transformers backend with optional Flash Attention 2
    model = Qwen3OmniMoeForConditionalGeneration.from_pretrained(...)
else:
    # vLLM backend with multimodal limits
    model = LLM(limit_mm_per_prompt={'image': 1, 'video': 3, 'audio': 3})
```

**Sources:** [cookbooks/audio_function_call.ipynb:35-57](), [cookbooks/audio_visual_dialogue.ipynb:35-57](), [cookbooks/audio_visual_interaction.ipynb:35-57](), [cookbooks/audio_visual_question.ipynb:35-57]()

---

# Page: Deployment & Infrastructure

# Deployment & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-omni-3-cu124](docker/Dockerfile-omni-3-cu124)

</details>



This document covers the deployment strategies, infrastructure requirements, and production considerations for Qwen3-Omni models. It includes containerized deployment, local installation methods, backend system configuration, and scaling strategies for production environments.

For specific usage examples and model interaction patterns, see [Use Cases & Examples](#5). For user interface configuration details, see [User Interfaces](#4).

## Deployment Architecture Overview

Qwen3-Omni supports multiple deployment architectures depending on performance requirements, resource constraints, and integration needs. The system provides flexibility through different backend engines and deployment methods.

```mermaid
graph TB
    subgraph "Deployment Methods"
        Docker["Docker Container<br/>qwenllm/qwen3-omni:3-cu124"]
        Local["Local Installation<br/>pip install"]
        Cloud["Cloud Services<br/>DashScope API"]
    end
    
    subgraph "Backend Engines"
        Transformers["Transformers Backend<br/>Qwen3OmniMoeForConditionalGeneration"]
        vLLM["vLLM Backend<br/>LLM class"]
        API["DashScope API<br/>Real-time & Offline"]
    end
    
    subgraph "Interface Layer"
        WebDemo["web_demo.py<br/>Full multimodal interface"]
        Captioner["web_demo_captioner.py<br/>Audio captioning"]
        DirectAPI["Direct Python API<br/>Qwen3OmniMoeProcessor"]
    end
    
    subgraph "Model Variants"
        Instruct["Qwen3-Omni-30B-A3B-Instruct<br/>Thinker + Talker"]
        Thinking["Qwen3-Omni-30B-A3B-Thinking<br/>Thinker only"]
        CaptionerModel["Qwen3-Omni-30B-A3B-Captioner<br/>Audio captioning"]
    end
    
    Docker --> Transformers
    Docker --> vLLM
    Local --> Transformers
    Local --> vLLM
    Cloud --> API
    
    Transformers --> WebDemo
    Transformers --> Captioner
    Transformers --> DirectAPI
    vLLM --> WebDemo
    vLLM --> Captioner
    vLLM --> DirectAPI
    API --> WebDemo
    
    WebDemo --> Instruct
    WebDemo --> Thinking
    Captioner --> CaptionerModel
    DirectAPI --> Instruct
    DirectAPI --> Thinking
    DirectAPI --> CaptionerModel
```

**Sources:** [README.md:52-53](), [README.md:199-201](), [README.md:884-919]()

## Container Infrastructure

### Docker Image Architecture

The official Docker image `qwenllm/qwen3-omni:3-cu124` provides a complete runtime environment with pre-configured dependencies for both Transformers and vLLM backends.

```mermaid
graph TD
    subgraph "Docker Container Structure"
        BaseImage["nvidia/cuda:12.4.0-devel-ubuntu22.04<br/>Base CUDA environment"]
        SystemDeps["System Dependencies<br/>git, python3, ffmpeg, cmake"]
        PythonEnv["Python Environment<br/>pip3, development tools"]
        vLLMBuild["vLLM Installation<br/>qwen3_omni branch build"]
        TransformersInstall["Transformers Installation<br/>git+https://github.com/huggingface/transformers"]
        FlashAttn["FlashAttention<br/>flash-attn package"]
        QwenUtils["Qwen Utils<br/>qwen-omni-utils"]
        WebDeps["Web Interface Dependencies<br/>gradio, soundfile, librosa"]
    end
    
    subgraph "Runtime Configuration"
        WorkDir["/data/shared/Qwen3-Omni<br/>Working directory"]
        Port80["Port 80<br/>Exposed for web services"]
        GPUAccess["GPU Access<br/>--gpus all"]
    end
    
    BaseImage --> SystemDeps
    SystemDeps --> PythonEnv
    PythonEnv --> vLLMBuild
    vLLMBuild --> TransformersInstall
    TransformersInstall --> FlashAttn
    FlashAttn --> QwenUtils
    QwenUtils --> WebDeps
    
    WebDeps --> WorkDir
    WorkDir --> Port80
    Port80 --> GPUAccess
```

**Sources:** [docker/Dockerfile-omni-3-cu124:1-93]()

### Container Deployment Commands

The Docker deployment supports volume mounting for model storage and port forwarding for web access:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `LOCAL_WORKDIR` | Host directory for models and data | `/path/to/your/workspace` |
| `HOST_PORT` | Host port for web access | `8901` |
| `CONTAINER_PORT` | Container internal port | `80` |
| `--shm-size` | Shared memory size | `4gb` |

**Sources:** [README.md:888-897]()

## Backend System Configuration

### Transformers Backend Architecture

The Transformers backend provides complete feature support including audio output generation through the `Qwen3OmniMoeForConditionalGeneration` model class.

```mermaid
graph LR
    subgraph "Model Loading"
        ModelPath["MODEL_PATH<br/>Qwen/Qwen3-Omni-30B-A3B-Instruct"]
        ModelClass["Qwen3OmniMoeForConditionalGeneration<br/>from_pretrained()"]
        ProcessorClass["Qwen3OmniMoeProcessor<br/>from_pretrained()"]
    end
    
    subgraph "Configuration Options"
        DType["dtype='auto'<br/>Automatic precision"]
        DeviceMap["device_map='auto'<br/>Multi-GPU distribution"]
        FlashAttn["attn_implementation='flash_attention_2'<br/>Memory optimization"]
        TalkerDisable["model.disable_talker()<br/>Audio output control"]
    end
    
    subgraph "Generation Parameters"
        Speaker["speaker='Ethan'<br/>Voice selection"]
        ReturnAudio["return_audio=True/False<br/>Audio output toggle"]
        ThinkerReturn["thinker_return_dict_in_generate=True<br/>Thinking output"]
        UseAudioVideo["use_audio_in_video=True<br/>Video audio processing"]
    end
    
    ModelPath --> ModelClass
    ModelPath --> ProcessorClass
    ModelClass --> DType
    ModelClass --> DeviceMap
    ModelClass --> FlashAttn
    ModelClass --> TalkerDisable
    
    ProcessorClass --> Speaker
    ProcessorClass --> ReturnAudio
    ProcessorClass --> ThinkerReturn
    ProcessorClass --> UseAudioVideo
```

**Sources:** [README.md:269-276](), [README.md:430-439](), [README.md:458-478]()

### vLLM Backend Architecture

The vLLM backend optimizes for high throughput and supports multi-GPU parallel inference with advanced memory management.

```mermaid
graph TB
    subgraph "vLLM Engine Configuration"
        LLMClass["LLM class<br/>from vllm import LLM"]
        ModelConfig["Model Configuration<br/>trust_remote_code=True"]
        GPUConfig["GPU Configuration<br/>gpu_memory_utilization=0.95"]
        ParallelConfig["Parallel Configuration<br/>tensor_parallel_size"]
    end
    
    subgraph "Memory Management"
        MMLimit["limit_mm_per_prompt<br/>{'image': 3, 'video': 3, 'audio': 3}"]
        MaxSeqs["max_num_seqs=8<br/>Batch processing"]
        MaxLen["max_model_len=32768<br/>Context length"]
    end
    
    subgraph "Serving Configuration"
        ServeCmd["vllm serve<br/>Command line interface"]
        HostConfig["--host 127.0.0.1<br/>Network binding"]
        PortConfig["--port 8901<br/>Service port"]
        TPConfig["-tp 4<br/>Tensor parallel size"]
        MediaPath["--allowed-local-media-path /<br/>Media file access"]
    end
    
    LLMClass --> ModelConfig
    ModelConfig --> GPUConfig
    GPUConfig --> ParallelConfig
    
    ParallelConfig --> MMLimit
    MMLimit --> MaxSeqs
    MaxSeqs --> MaxLen
    
    MaxLen --> ServeCmd
    ServeCmd --> HostConfig
    HostConfig --> PortConfig
    PortConfig --> TPConfig
    TPConfig --> MediaPath
```

**Sources:** [README.md:524-531](), [README.md:710-718](), [README.md:625-632]()

## Memory Requirements and Hardware Specifications

### GPU Memory Requirements

The following table shows theoretical minimum memory requirements for different model variants and video lengths:

| Model Variant | Precision | 15s Video | 30s Video | 60s Video | 120s Video |
|---------------|-----------|-----------|-----------|-----------|------------|
| `Qwen3-Omni-30B-A3B-Instruct` | BF16 | 78.85 GB | 88.52 GB | 107.74 GB | 144.81 GB |
| `Qwen3-Omni-30B-A3B-Thinking` | BF16 | 68.74 GB | 77.79 GB | 95.76 GB | 131.65 GB |

**Memory Optimization Options:**

- Use `model.disable_talker()` to save ~10GB for text-only output
- Set `return_audio=False` during generation for faster text responses
- Configure `attn_implementation="flash_attention_2"` for memory efficiency

**Sources:** [README.md:755-760](), [README.md:430-439](), [README.md:441-451]()

## Web Interface Deployment

### Demo Service Configuration

The web demo services provide browser-based interfaces for interacting with Qwen3-Omni models:

| Service | Script | Purpose | Backend Support |
|---------|--------|---------|-----------------|
| Main Demo | `web_demo.py` | Full multimodal interface | Transformers, vLLM |
| Captioner Demo | `web_demo_captioner.py` | Audio captioning interface | Transformers, vLLM |

**Deployment Commands:**

```bash
# Transformers backend with audio generation
python web_demo.py -c Qwen/Qwen3-Omni-30B-A3B-Instruct --use-transformers --generate-audio --flash-attn2

# vLLM backend (recommended for production)
python web_demo.py -c Qwen/Qwen3-Omni-30B-A3B-Instruct

# Captioner-specific interface
python web_demo_captioner.py -c Qwen/Qwen3-Omni-30B-A3B-Captioner
```

**Sources:** [README.md:850-873](), [README.md:838-843]()

### Network Configuration

For containerized deployments, ensure proper network configuration:

- Container services must bind to `0.0.0.0` for external access
- Port forwarding maps host ports to container ports
- Default service port is `80` inside containers

**Example Container Service Start:**
```bash
python web_demo.py -c Qwen/Qwen3-Omni-30B-A3B-Instruct --server-port 80 --server-name 0.0.0.0
```

**Sources:** [README.md:901-906]()

## Production Scaling Considerations

### Multi-GPU Configuration

For production deployments requiring high throughput:

1. **vLLM Tensor Parallelism:** Use `tensor_parallel_size=torch.cuda.device_count()` for automatic GPU distribution
2. **Memory Utilization:** Configure `gpu_memory_utilization=0.95` for optimal memory usage
3. **Batch Processing:** Adjust `max_num_seqs` based on available memory and throughput requirements

### Model Variant Selection

Choose the appropriate model variant based on deployment requirements:

- **Instruct Model:** Full thinker + talker capabilities, requires more memory
- **Thinking Model:** Thinker only, reduced memory footprint, text output only  
- **Captioner Model:** Specialized for audio captioning tasks

### Performance Optimization

1. **FlashAttention 2:** Essential for memory efficiency with large models
2. **Audio Output Control:** Use `disable_talker()` or `return_audio=False` when audio output is not needed
3. **Video Audio Processing:** Configure `use_audio_in_video` consistently across conversation turns

**Sources:** [README.md:484-503](), [README.md:207-211](), [README.md:795-821]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile-omni-3-cu124](docker/Dockerfile-omni-3-cu124)

</details>



This document covers the Docker-based deployment of Qwen3-Omni models, including the pre-built container images, build process, and configuration options. The Docker deployment provides a containerized environment with all necessary dependencies for running Qwen3-Omni models with CUDA acceleration.

For production scaling and performance optimization considerations, see [Production Considerations](#6.2). For basic installation without Docker, see [Installation & Setup](#2.1).

## Overview

The Qwen3-Omni repository provides a comprehensive Docker image (`qwenllm/qwen3-omni`) that includes all dependencies required for multimodal AI processing. The Docker deployment supports both vLLM and Transformers backends with CUDA 12.4 acceleration and includes web demo interfaces.

```mermaid
graph TD
    subgraph "Docker Image Components"
        BaseImage["nvidia/cuda:12.4.0-devel-ubuntu22.04"]
        Dependencies["System Dependencies<br/>git, python3, cmake, ffmpeg"]
        VLLMBuild["vLLM Backend<br/>qwen3_omni branch"]
        FlashAttn["Flash Attention<br/>Optimized kernels"]
        PythonPkgs["Python Packages<br/>transformers, gradio, qwen-omni-utils"]
    end
    
    subgraph "Runtime Environment"
        WorkDir["/data/shared/Qwen3-Omni/"]
        ExposedPort["Port 80<br/>Web interface"]
        ModelStorage["Model Storage<br/>Local or mounted"]
    end
    
    subgraph "Integration Points"
        WebDemo["web_demo.py"]
        CaptionerDemo["web_demo_captioner.py"]
        TransformersBackend["Transformers Backend"]
        VLLMBackend["vLLM Backend"]
    end
    
    BaseImage --> Dependencies
    Dependencies --> VLLMBuild
    VLLMBuild --> FlashAttn
    FlashAttn --> PythonPkgs
    
    PythonPkgs --> WorkDir
    WorkDir --> ExposedPort
    WorkDir --> ModelStorage
    
    WorkDir --> WebDemo
    WorkDir --> CaptionerDemo
    VLLMBuild --> VLLMBackend
    PythonPkgs --> TransformersBackend
```

**Sources:** [docker/Dockerfile-omni-3-cu124:1-93]()

## Docker Image Structure

The Docker image is built using a multi-stage approach with specific stages for different components. The build process creates a production-ready environment with optimized dependencies.

### Build Stages

```mermaid
graph LR
    subgraph "Multi-Stage Build Process"
        BaseStage["base<br/>CUDA + System Deps"]
        DevStage["dev<br/>Working Directory"]
        BundleReqStage["bundle_req<br/>Requirements Prep"]
        BundleVLLMStage["bundle_vllm<br/>vLLM + Flash Attention"]
    end
    
    subgraph "Stage Outputs"
        CUDAEnv["CUDA 12.4 Environment"]
        WorkspaceSetup["Workspace: /data/shared/Qwen3-Omni/"]
        VLLMInstall["vLLM qwen3_omni branch"]
        FlashAttention["flash-attn optimizations"]
        FinalImage["qwenllm/qwen3-omni:3-cu124"]
    end
    
    BaseStage --> DevStage
    DevStage --> BundleReqStage
    BundleReqStage --> BundleVLLMStage
    
    BaseStage --> CUDAEnv
    DevStage --> WorkspaceSetup
    BundleVLLMStage --> VLLMInstall
    BundleVLLMStage --> FlashAttention
    BundleVLLMStage --> FinalImage
```

**Sources:** [docker/Dockerfile-omni-3-cu124:6-48]()

| Stage | Purpose | Key Components |
|-------|---------|----------------|
| `base` | CUDA environment setup | nvidia/cuda:12.4.0-devel-ubuntu22.04, system packages |
| `dev` | Working directory | `/data/shared/Qwen3-Omni/` workspace |
| `bundle_req` | Requirements preparation | Dependency staging |
| `bundle_vllm` | vLLM and optimizations | vLLM compilation, Flash Attention, Python packages |

## System Dependencies

The Docker image includes comprehensive system-level dependencies required for multimodal processing and CUDA acceleration.

### Core System Packages

The base image installs essential system packages for development and runtime:

- **Git ecosystem**: `git`, `git-lfs` for model repository access
- **Python runtime**: `python3`, `python3-pip`, `python3-dev` for Python execution
- **Build tools**: `cmake`, `ccache`, `software-properties-common` for compilation
- **Media processing**: `ffmpeg`, `libsndfile1` for audio/video handling
- **Utilities**: `wget`, `vim` for system operations

**Sources:** [docker/Dockerfile-omni-3-cu124:10-22]()

### Build Environment Configuration

The image configures specific build environment variables for optimized compilation:

```
MAX_JOBS=32          # Parallel build jobs
NVCC_THREADS=2       # CUDA compiler threads  
CCACHE_DIR=/root/.cache/ccache  # Compiler cache location
```

**Sources:** [docker/Dockerfile-omni-3-cu124:51-53]()

## vLLM Backend Integration

The Docker image includes a specialized vLLM installation compiled from the `qwen3_omni` branch, providing optimized inference for Qwen3-Omni models.

```mermaid
graph TD
    subgraph "vLLM Build Process"
        VLLMRepo["github.com/wangxiongts/vllm<br/>qwen3_omni branch"]
        BuildReqs["requirements/build.txt<br/>requirements/cuda.txt"]
        CompileStep["pip3 install . -v --no-build-isolation"]
        CleanupStep["rm -rf /data/shared/code/vllm"]
    end
    
    subgraph "Build Configuration"
        CacheMount["--mount=type=cache,target=/root/.cache/ccache"]
        PipCache["--mount=type=cache,target=/root/.cache/pip"]
        BundleFlag["BUNDLE_VLLM=true"]
    end
    
    subgraph "Integration"
        VLLMBackend["vLLM Backend Support"]
        ModelSupport["Qwen3-Omni Model Optimization"]
        HighThroughput["High Throughput Inference"]
    end
    
    BundleFlag --> VLLMRepo
    VLLMRepo --> BuildReqs
    BuildReqs --> CompileStep
    CompileStep --> CleanupStep
    
    CacheMount --> CompileStep
    PipCache --> CompileStep
    
    CleanupStep --> VLLMBackend
    VLLMBackend --> ModelSupport
    ModelSupport --> HighThroughput
```

**Sources:** [docker/Dockerfile-omni-3-cu124:55-69]()

## Python Dependencies

The Docker image includes a comprehensive set of Python packages required for multimodal AI processing and web interface deployment.

### Core AI Libraries

| Package | Version | Purpose |
|---------|---------|---------|
| `transformers` | Latest (git) | Model loading and inference |
| `accelerate` | 1.10.1 | Multi-GPU acceleration |
| `flash-attn` | Latest | Optimized attention mechanisms |
| `qwen-omni-utils` | Latest | Qwen3-Omni specific utilities |

### Web Interface Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `gradio` | 5.44.1 | Web demo interface framework |
| `gradio_client` | 1.12.1 | Gradio client library |
| `modelscope_studio` | Latest | ModelScope integration |

### Audio Processing Libraries

| Package | Purpose |
|---------|---------|
| `soundfile` 0.13.1 | Audio file I/O |
| `librosa` | Audio analysis |
| `av` | Video/audio container handling |

**Sources:** [docker/Dockerfile-omni-3-cu124:71-89]()

## Container Configuration

The Docker container is configured with specific networking and workspace settings for optimal deployment.

### Networking Setup

The container exposes port 80 for web interface access:

```
EXPOSE 80
```

This allows direct access to the Gradio web interfaces (`web_demo.py` and `web_demo_captioner.py`) running inside the container.

### Workspace Structure

The container establishes a standardized workspace at `/data/shared/Qwen3-Omni/` which serves as the primary working directory for model storage and execution.

**Sources:** [docker/Dockerfile-omni-3-cu124:41-43, 92]()

## Usage and Deployment

The Docker image supports multiple deployment scenarios for Qwen3-Omni models with flexible configuration options.

```mermaid
graph LR
    subgraph "Deployment Options"
        LocalDev["Local Development<br/>docker run -it"]
        WebService["Web Service<br/>Port 80 exposed"]
        ModelMount["Model Volume Mount<br/>-v /models:/data/shared/Qwen3-Omni/models"]
        GPUAccess["GPU Access<br/>--gpus all"]
    end
    
    subgraph "Runtime Components"
        GradioInterface["Gradio Web Interface"]
        TransformersBackend["Transformers Backend"]
        VLLMOptimized["vLLM Optimized Backend"]
        ModelProcessor["Qwen3OmniMoeProcessor"]
    end
    
    subgraph "External Access"
        WebBrowser["Web Browser<br/>localhost:80"]
        APIClients["API Clients<br/>Gradio API"]
        FileSystem["Host File System<br/>Model Storage"]
    end
    
    LocalDev --> GradioInterface
    WebService --> GradioInterface
    ModelMount --> ModelProcessor
    GPUAccess --> VLLMOptimized
    
    GradioInterface --> WebBrowser
    GradioInterface --> APIClients
    ModelMount --> FileSystem
    
    TransformersBackend --> ModelProcessor
    VLLMOptimized --> ModelProcessor
```

**Sources:** [docker/Dockerfile-omni-3-cu124:41-43, 92]()

The containerized deployment integrates seamlessly with the web demo interfaces and supports both online and offline model access patterns as described in [Web Demo Interface](#4.1).

---

# Page: Production Considerations

# Production Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [web_demo.py](web_demo.py)

</details>



This document covers the essential production deployment considerations for Qwen3-Omni systems, including resource requirements, performance optimization, scaling strategies, and operational configurations. For basic installation and setup instructions, see [Installation & Setup](#2.1). For Docker deployment specifics, see [Docker Deployment](#6.1).

## Memory and Resource Requirements

### Model Memory Footprint

The memory requirements for Qwen3-Omni models vary significantly based on the model variant, precision, and input sequence length. The following table shows minimum GPU memory requirements for inference:

| Model Variant | Precision | 15s Video | 30s Video | 60s Video | 120s Video |
|---------------|-----------|-----------|-----------|-----------|------------|
| `Qwen3-Omni-30B-A3B-Instruct` | BF16 | 78.85 GB | 88.52 GB | 107.74 GB | 144.81 GB |
| `Qwen3-Omni-30B-A3B-Thinking` | BF16 | 68.74 GB | 77.79 GB | 95.76 GB | 131.65 GB |

The memory requirements include both the thinker and talker components for the Instruct model, while the Thinking model includes only the thinker component. Memory usage scales with video length due to the multimodal processing pipeline.

### Resource Optimization Strategies

#### Talker Component Management

For production deployments where audio output is not required, significant memory savings can be achieved by disabling the talker component:

```python
# Disable talker to save ~10GB GPU memory
model.disable_talker()
```

This optimization is implemented in [web_demo.py:62]() and reduces memory footprint while maintaining text-only inference capabilities.

#### Multi-GPU Configuration

The system supports tensor parallelism for scaling across multiple GPUs. Configuration is handled through the `tensor_parallel_size` parameter in vLLM deployments:

```python
# Multi-GPU setup in vLLM
tensor_parallel_size=torch.cuda.device_count()
```

Sources: [README.md:754-761](), [web_demo.py:34-40]()

## Backend Performance Analysis

### Inference Backend Comparison

```mermaid
graph TD
    subgraph "Production Deployment Architecture"
        A["Client Requests"] --> B["Load Balancer"]
        B --> C["Backend Selection"]
        
        C --> D["Transformers Backend"]
        C --> E["vLLM Backend"]
        
        D --> F["Qwen3OmniMoeForConditionalGeneration"]
        D --> G["Qwen3OmniMoeProcessor"]
        
        E --> H["LLM Engine"]
        E --> I["SamplingParams"]
        
        F --> J["model.generate()"]
        G --> J
        
        H --> K["llm.generate()"]
        I --> K
        
        J --> L["Response Processing"]
        K --> L
        
        L --> M["Audio Generation (Optional)"]
        L --> N["Text Response"]
    end
```

### Backend Selection Criteria

| Criterion | Transformers | vLLM |
|-----------|--------------|------|
| **Throughput** | Low (single sequence) | High (batch processing) |
| **Memory Efficiency** | Moderate | High |
| **Audio Output** | Supported | Not supported |
| **Batch Inference** | Limited | Optimized |
| **Deployment Complexity** | Simple | Moderate |

The backend selection logic is implemented in [web_demo.py:22-43]() with conditional loading based on the `use_transformers` flag.

### Performance Configuration Parameters

#### vLLM Optimization Settings

For production vLLM deployments, key parameters include:

- `gpu_memory_utilization`: Recommended 0.95 for maximum throughput
- `max_num_seqs`: Controls parallel sequence processing (higher = more memory, better throughput)
- `limit_mm_per_prompt`: Limits multimodal inputs per request
- `max_model_len`: Controls maximum sequence length

#### Transformers Optimization Settings

For Transformers deployments:

- `attn_implementation="flash_attention_2"`: Reduces memory usage
- `device_map="auto"`: Enables automatic multi-GPU distribution
- `dtype="auto"`: Optimizes precision automatically

Sources: [README.md:524-531](), [web_demo.py:33-40]()

## Deployment Architecture

### Production Deployment Patterns

```mermaid
graph TB
    subgraph "Production Environment"
        subgraph "Container Layer"
            A["qwenllm/qwen3-omni:3-cu124"]
            B["Model Volumes"]
            C["Configuration Mounts"]
        end
        
        subgraph "Application Layer"
            D["web_demo.py"]
            E["web_demo_captioner.py"]
            F["Qwen3OmniMoeProcessor"]
            G["Model Loading Logic"]
        end
        
        subgraph "Model Layer"
            H["Qwen3-Omni-30B-A3B-Instruct"]
            I["Qwen3-Omni-30B-A3B-Thinking"]
            J["Qwen3-Omni-30B-A3B-Captioner"]
        end
        
        subgraph "Infrastructure Layer"
            K["GPU Resources"]
            L["Storage Volumes"]
            M["Network Configuration"]
        end
    end
    
    A --> D
    A --> E
    D --> F
    E --> F
    F --> G
    G --> H
    G --> I
    G --> J
    
    B --> H
    B --> I
    B --> J
    C --> D
    C --> E
    
    K --> A
    L --> B
    M --> A
```

### Container Configuration

Production Docker deployments should use the provided image with proper resource allocation:

```bash
# Production container configuration
docker run --gpus all --name qwen3-omni-prod \
    -v /data/models:/data/shared/Qwen3-Omni \
    --shm-size=8gb \
    -p 8901:80 \
    qwenllm/qwen3-omni:3-cu124
```

Key configuration considerations:
- `--shm-size`: Increase for larger batch sizes
- GPU allocation: Use `--gpus all` for multi-GPU setups
- Volume mounts: Separate model storage from container lifecycle

Sources: [README.md:886-919]()

## Scaling and Concurrency Management

### Concurrency Configuration

The web demo implements different concurrency strategies based on the backend:

```python
# Concurrency limits by backend
default_concurrency_limit=1 if use_transformers else 100
```

This configuration in [web_demo.py:334]() reflects the different scaling characteristics of each backend.

### Request Limiting and Queuing

Production deployments should implement request limiting to prevent resource exhaustion:

- **Media Turn Limits**: Configurable in [web_demo.py:116-119]()
  - `IMAGE_TURN_LIMIT = 1`
  - `VIDEO_TURN_LIMIT = 5` 
  - `AUDIO_TURN_LIMIT = 5`

- **vLLM Sequence Limits**: Controlled by `limit_mm_per_prompt` parameter
- **Queue Management**: Gradio queue with configurable `max_size`

### Multi-Modal Input Constraints

```mermaid
graph LR
    subgraph "Request Processing Pipeline"
        A["format_history()"] --> B["Media Validation"]
        B --> C["Turn Limit Enforcement"]
        C --> D["process_mm_info()"]
        D --> E["Backend Processing"]
        
        subgraph "Limit Enforcement"
            F["image_turn_indices"]
            G["video_turn_indices"] 
            H["audio_turn_indices"]
            I["indices_to_delete"]
        end
        
        C --> F
        C --> G
        C --> H
        F --> I
        G --> I
        H --> I
        I --> D
    end
```

The media limiting logic is implemented in [web_demo.py:116-178]() to prevent memory exhaustion from excessive multimodal inputs.

Sources: [web_demo.py:116-178](), [web_demo.py:334]()

## Configuration Management

### Environment Variable Configuration

Critical environment variables for production:

- `VLLM_USE_V1='0'`: Disables vLLM v1 engine (set in [web_demo.py:5]())
- `VLLM_WORKER_MULTIPROC_METHOD='spawn'`: Process spawning method
- `VLLM_PRECOMPILED_WHEEL_LOCATION`: For optimized builds

### Model Loading Configuration

The model loading logic in [web_demo.py:19-43]() supports flexible configuration:

| Parameter | Purpose | Production Recommendation |
|-----------|---------|--------------------------|
| `checkpoint_path` | Model location | Use local paths for faster loading |
| `flash_attn2` | Memory optimization | Enable for production |
| `generate_audio` | Audio output capability | Disable if not needed |
| `use_transformers` | Backend selection | Use vLLM for high throughput |

### System Prompt Management

For production audio-visual interactions, the default system prompt is configured in [web_demo.py:60]() with specific guidance for voice assistants. This can be customized for different use cases while maintaining performance characteristics.

Sources: [web_demo.py:5-6](), [web_demo.py:19-43](), [web_demo.py:60]()

## Monitoring and Operational Considerations

### Health Check Implementation

Production deployments should implement health checks that verify:

1. Model loading status
2. GPU memory availability  
3. Backend responsiveness
4. Queue status

### Performance Metrics

Key metrics to monitor in production:

- **Memory Usage**: GPU memory utilization per model variant
- **Request Latency**: End-to-end response time including multimodal processing
- **Queue Depth**: Number of pending requests
- **Error Rates**: Failed inference attempts
- **Resource Utilization**: GPU utilization across tensor parallel workers

### Troubleshooting Common Issues

1. **OOM Errors**: Reduce `max_num_seqs` or `limit_mm_per_prompt`
2. **Slow Inference**: Verify FlashAttention2 installation and GPU compatibility
3. **Audio Generation Failures**: Ensure sufficient memory for talker component
4. **Multi-GPU Issues**: Check CUDA visibility and tensor parallelism configuration

Sources: [README.md:754-761](), [web_demo.py:334]()

---

# Page: Repository Management

# Repository Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)

</details>



This document covers the organizational structures, processes, and automated systems that govern the Qwen3-Omni repository. It focuses on issue management, community interaction workflows, and the infrastructure that supports collaborative development.

For detailed information about contributing code and participating in development, see [Contributing Guidelines](#7.2). For specific details about issue templates and automated workflows, see [Issue Templates & Workflows](#7.1).

## Repository Management Overview

The Qwen3-Omni repository implements a structured approach to community management through GitHub's native features, automated workflows, and clear documentation standards. The system is designed to handle the high volume of interactions typical of a large-scale AI model repository while maintaining quality and organization.

```mermaid
graph TD
    subgraph "Community_Entry_Points"
        A["GitHub Issues"]
        B["GitHub Discussions"]
        C["Pull Requests"]
    end
    
    subgraph "Issue_Management_System"
        D["bug_report.yml"]
        E["config.yml"]
        F["Issue Templates"]
    end
    
    subgraph "Automated_Workflows"
        G["translate.yaml"]
        H["inactive.yaml"]
        I["Stale Management"]
    end
    
    subgraph "Documentation_Framework"
        J["README.md"]
        K["LICENSE"]
        L["Cookbook Examples"]
    end
    
    A --> D
    A --> E
    B --> E
    C --> J
    
    D --> F
    E --> F
    
    G --> A
    G --> B
    H --> A
    I --> A
    
    J --> L
    K --> J
```

**Repository Management System Architecture**

Sources: `.github/ISSUE_TEMPLATE/bug_report.yml`, `.github/ISSUE_TEMPLATE/config.yml`

## Issue Management System

The repository uses a sophisticated issue management system that categorizes different types of community interactions and routes them to appropriate channels. This system reduces noise in the main issue tracker while ensuring all community needs are addressed.

### Issue Template Structure

The primary issue template is the bug report template located at [.github/ISSUE_TEMPLATE/bug_report.yml:1-74](). This template enforces structured reporting with the following required sections:

| Section | Purpose | Required |
|---------|---------|----------|
| Description | Problem description | Yes |
| Reproduction | Minimal reproducible code | Yes |
| Logs | Error output and debugging information | No |
| Environment Information | System specifications and versions | Yes |
| Known Issue | Confirmation of due diligence | Optional |

The template includes comprehensive guidelines that emphasize:
- English-only submissions for global accessibility [.github/ISSUE_TEMPLATE/bug_report.yml:13-14]()
- Clear, descriptive titles with model ID and framework [.github/ISSUE_TEMPLATE/bug_report.yml:16-18]()
- Reproducible steps with environment details [.github/ISSUE_TEMPLATE/bug_report.yml:20-24]()
- One issue per report for better tracking [.github/ISSUE_TEMPLATE/bug_report.yml:27-28]()

### Community Interaction Routing

The issue template configuration system routes different types of interactions through [.github/ISSUE_TEMPLATE/config.yml:1-11]():

```mermaid
graph LR
    subgraph "User_Intents"
        A["Bug Reports"]
        B["Feature Requests"]
        C["Questions"]
        D["General Discussion"]
    end
    
    subgraph "Routing_Destinations"
        E["GitHub Issues<br/>bug_report.yml"]
        F["Discussions/Polls<br/>QwenLM/Qwen3"]
        G["Discussions/Q&A<br/>QwenLM/Qwen3"]
        H["Discussions/General<br/>QwenLM/Qwen3"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
```

**Issue Routing System**

This routing system prevents issue tracker pollution by directing non-bug reports to the appropriate discussion categories in the main Qwen3 repository.

Sources: `.github/ISSUE_TEMPLATE/config.yml`

## Community Standards and Guidelines

### Issue Quality Standards

The bug report template enforces several quality standards to maintain high signal-to-noise ratio:

1. **Repository Scope Clarity**: Issues must relate to open-weight Qwen Omni models [.github/ISSUE_TEMPLATE/bug_report.yml:32-34]()
2. **Reproducibility Requirements**: All bug reports must include minimal reproducible code [.github/ISSUE_TEMPLATE/bug_report.yml:46-49]()
3. **Environment Specification**: Complete environment information is mandatory [.github/ISSUE_TEMPLATE/bug_report.yml:63-67]()
4. **Due Diligence**: Users must verify the issue hasn't been previously addressed [.github/ISSUE_TEMPLATE/bug_report.yml:72-73]()

### Multi-Modal Issue Reporting

The template specifically accommodates the multi-modal nature of Qwen3-Omni by requesting:
- Model variant identification (e.g., `Qwen3-Omni-30B-A3B-Instruct`) [.github/ISSUE_TEMPLATE/bug_report.yml:17-18]()
- Framework specification (`transformers`, `vllm`) [.github/ISSUE_TEMPLATE/bug_report.yml:17]()
- Sampling parameters for quality issues [.github/ISSUE_TEMPLATE/bug_report.yml:23]()
- Support for Qwen Chat share links for demonstration [.github/ISSUE_TEMPLATE/bug_report.yml:47]()

## Automated Repository Management

The repository implements several automated workflows to maintain organization and community engagement:

```mermaid
graph TD
    subgraph "Workflow_Triggers"
        A["New Issues"]
        B["Inactive Issues"]
        C["Stale Content"]
        D["Translation Needs"]
    end
    
    subgraph "Automated_Actions"
        E["translate.yaml<br/>Content Translation"]
        F["inactive.yaml<br/>Issue Management"]
        G["Stale Cleanup<br/>Thread Locking"]
        H["Label Assignment"]
    end
    
    subgraph "Outcomes"
        I["Multilingual Support"]
        J["Repository Hygiene"]
        K["Reduced Maintenance"]
        L["Better Organization"]
    end
    
    A --> E
    A --> F
    B --> F
    B --> G
    C --> G
    D --> E
    
    E --> I
    F --> J
    F --> K
    G --> J
    G --> K
    H --> L
```

**Automated Workflow System**

Sources: `.github/ISSUE_TEMPLATE/config.yml`

## Documentation Management Framework

The repository management system integrates with the broader documentation ecosystem to ensure consistency and accessibility:

- **Central Documentation**: Primary documentation in `README.md` serves as the entry point
- **Technical Specifications**: Detailed technical documentation in `assets/Qwen3_Omni.pdf`
- **Interactive Examples**: Comprehensive cookbook collection in `cookbooks/` directory
- **Legal Framework**: Apache 2.0 licensing with clear copyright attribution

### Quality Assurance Mechanisms

The repository implements several mechanisms to maintain code and documentation quality:

1. **Template Enforcement**: Structured issue templates prevent incomplete reports
2. **Automated Workflows**: Background processes manage repository hygiene
3. **Community Routing**: Clear channels for different types of interactions
4. **Documentation Standards**: Consistent formatting and organization across all materials

This integrated approach ensures that the Qwen3-Omni repository remains manageable and accessible despite its scale and the complexity of the multimodal AI system it supports.

Sources: `.github/ISSUE_TEMPLATE/bug_report.yml`, `.github/ISSUE_TEMPLATE/config.yml`

---

# Page: Issue Templates & Workflows

# Issue Templates & Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/workflows/inactive.yaml](.github/workflows/inactive.yaml)
- [.github/workflows/translate.yaml](.github/workflows/translate.yaml)

</details>



This document covers the repository's automated systems for managing community interactions, including issue templates, automated workflows for inactive content management, and translation services. These systems ensure consistent issue reporting, maintain repository hygiene, and provide accessibility for international contributors.

For information about contributing guidelines and community participation, see [Contributing Guidelines](#7.2).

## Issue Template System

The repository uses structured GitHub issue templates to standardize bug reporting and direct different types of community interactions to appropriate channels.

### Bug Report Template Structure

The primary issue template is defined in [.github/ISSUE_TEMPLATE/bug_report.yml:1-74]() and provides a comprehensive form for bug reporting with the following key components:

| Section | Purpose | Required |
|---------|---------|----------|
| Description | Problem description | Yes |
| Reproduction | Minimal reproducible code or steps | Yes |
| Logs | Relevant log output (auto-formatted) | No |
| Environment Information | System specs, versions, hardware details | Yes |
| Known Issue | Confirmation of due diligence | No |

The template enforces specific guidelines [.github/ISSUE_TEMPLATE/bug_report.yml:13-29]():
- English language requirement for global accessibility
- Clear, descriptive titles with model ID and framework specification
- Reproducible steps with environment details
- One issue per report principle

### Issue Configuration and Routing

The issue configuration in [.github/ISSUE_TEMPLATE/config.yml:1-11]() disables blank issues and redirects specific interaction types:

```mermaid
graph TD
    A["User wants to interact"] --> B{"Interaction type"}
    B --> C["🐞 Bug Report"]
    B --> D["🚀 Feature Request"]
    B --> E["🙏 Question"]
    B --> F["💬 General Discussion"]
    
    C --> G["bug_report.yml template"]
    D --> H["Qwen3 Discussions - Polls"]
    E --> I["Qwen3 Discussions - Q&A"]
    F --> J["Qwen3 Discussions - General"]
    
    G --> K["GitHub Issues"]
    H --> L["GitHub Discussions"]
    I --> L
    J --> L
```

**Issue Routing Configuration**

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-11]()

## Automated Workflow Management

The repository implements two key automated workflows for maintaining repository health and accessibility.

### Inactive Content Management

The inactive content workflow [.github/workflows/inactive.yaml:1-40]() runs daily at 8:00 UTC and manages the lifecycle of stale issues and pull requests:

```mermaid
graph TD
    subgraph "Stale Management (actions/stale@v9)"
        A["Daily cron: 0 8 * * *"] --> B["Check issue activity"]
        B --> C{"Days since last activity"}
        C -->|"45 days"| D["Mark as 'inactive'"]
        C -->|"30 additional days"| E["Auto-close issue"]
        D --> F["Post stale message"]
        E --> G["Issue closed"]
    end
    
    subgraph "Thread Locking (dessant/lock-threads@v5)"
        G --> H{"60 days since close"}
        H -->|"Yes"| I["Lock issue thread"]
        I --> J["Post lock comment"]
    end
    
    subgraph "Exemptions"
        K["enhancement label"] --> L["Exempt from stale"]
        M["discussion label"] --> L
    end
```

**Inactive Content Lifecycle Management**

Key parameters from [.github/workflows/inactive.yaml:15-27]():
- `days-before-issue-stale: 45`
- `days-before-issue-close: 30` 
- `stale-issue-label: inactive`
- `exempt-issue-labels: enhancement,discussion`
- `operations-per-run: 128`

Pull requests are exempt from auto-closure (`days-before-pr-stale: -1`), but follow the same locking schedule after 90 days of inactivity.

Sources: [.github/workflows/inactive.yaml:1-40]()

### Translation Workflow

The translation workflow [.github/workflows/translate.yaml:1-26]() automatically translates community content to improve accessibility:

```mermaid
graph TD
    subgraph "Translation Triggers"
        A["Issue opened/edited"] --> E["lizheming/github-translate-action"]
        B["Issue comment created/edited"] --> E
        C["Discussion created/edited"] --> E
        D["Discussion comment created/edited"] --> E
    end
    
    subgraph "Translation Process"
        E --> F["IS_MODIFY_TITLE: true"]
        E --> G["APPEND_TRANSLATION: true"]
        F --> H["Translate issue/discussion titles"]
        G --> I["Append translations to content"]
    end
    
    subgraph "Permissions"
        J["issues: write"] --> E
        K["discussions: write"] --> E
        L["pull-requests: write"] --> E
    end
```

**Automated Translation System**

The workflow configuration [.github/workflows/translate.yaml:24-26]() enables:
- Title modification for translated titles
- Translation appending to preserve original content
- Comprehensive coverage of issues, discussions, and comments

Sources: [.github/workflows/translate.yaml:1-26]()

## Community Interaction Flow

The complete community interaction system integrates templates, routing, and automated management:

```mermaid
graph TD
    subgraph "Entry Points"
        A["GitHub Issues page"] --> B["New Issue button"]
        B --> C["Issue template selection"]
    end
    
    subgraph "Template Processing"
        C --> D["bug_report.yml"]
        C --> E["Feature Request → Discussions"]
        C --> F["Question → Discussions"]
        C --> G["General → Discussions"]
    end
    
    subgraph "Content Management"
        D --> H["Issue created"]
        H --> I["translate.yaml triggers"]
        I --> J["Auto-translation applied"]
        J --> K["Issue enters lifecycle"]
    end
    
    subgraph "Lifecycle Management"
        K --> L["45 days: inactive label"]
        L --> M["75 days: auto-close"]
        M --> N["135 days: thread lock"]
    end
    
    subgraph "Exemptions"
        O["enhancement/discussion labels"] --> P["Skip auto-close"]
        P --> Q["Follow lock schedule only"]
    end
```

**Complete Issue Management Pipeline**

This integrated system ensures:
- Structured input through templates
- Appropriate routing based on interaction type
- Automatic translation for accessibility
- Systematic cleanup of inactive content
- Preservation of valuable discussions through exemptions

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-74](), [.github/ISSUE_TEMPLATE/config.yml:1-11](), [.github/workflows/inactive.yaml:1-40](), [.github/workflows/translate.yaml:1-26]()

## Template Validation and Requirements

The bug report template implements comprehensive validation to ensure quality submissions:

| Field | Validation | Purpose |
|-------|------------|---------|
| Description | `required: true` | Ensures problem description is provided |
| Reproduction | `required: true` | Mandates reproducible steps or code |
| Environment Information | `required: true` | Captures system configuration details |
| Logs | `required: false`, `render: shell` | Optional but formatted log output |

The template specifically targets the Qwen3-Omni repository scope [.github/ISSUE_TEMPLATE/bug_report.yml:32-34](), clarifying that API services and closed-source variants should be directed to Alibaba Cloud support.

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:35-67]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)

</details>



This document provides comprehensive guidelines for contributing to the Qwen3-Omni repository, including reporting bugs, requesting features, submitting code changes, and participating in community discussions. It outlines the processes, standards, and expectations for all types of contributions to ensure effective collaboration and maintain project quality.

For information about the repository's automated workflows and issue template configurations, see [Issue Templates & Workflows](#7.1). For technical specifications and API documentation, see [Technical Reference](#8).

## Types of Contributions

The Qwen3-Omni project welcomes several types of contributions, each with specific processes and requirements. Understanding these contribution types helps ensure your efforts are channeled effectively.

```mermaid
graph TD
    subgraph "Community Contributions"
        A["Bug Reports"]
        B["Feature Requests"]
        C["Questions & Support"]
        D["Code Contributions"]
        E["Documentation Improvements"]
        F["Example Notebooks"]
    end
    
    subgraph "GitHub Infrastructure"
        G["bug_report.yml"]
        H["config.yml"]
        I["Discussions Categories"]
        J["Pull Request System"]
    end
    
    subgraph "Repository Components"
        K["cookbooks/ Directory"]
        L["web_demo.py"]
        M["README.md"]
        N["Core Model Files"]
    end
    
    A --> G
    B --> I
    C --> I
    D --> J
    E --> M
    F --> K
    
    G --> A
    H --> B
    H --> C
    J --> D
    
    style A fill:#ffcdd2
    style B fill:#e1f5fe
    style C fill:#f3e5f5
    style D fill:#e8f5e8
```

**Contribution Workflow Overview**

| Contribution Type | Primary Channel | Required Information | Processing Method |
|-------------------|----------------|---------------------|-------------------|
| Bug Reports | GitHub Issues | Environment, reproduction steps, logs | `bug_report.yml` template |
| Feature Requests | GitHub Discussions | Use case, implementation ideas | Polls category |
| Questions | GitHub Discussions | Clear problem statement | Q&A category |
| Code Changes | Pull Requests | Tests, documentation, examples | Review process |
| Documentation | Pull Requests | Clear improvements, accuracy | Direct contribution |
| Examples | Pull Requests | Working notebooks, clear explanations | Cookbook integration |

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-74](), [.github/ISSUE_TEMPLATE/config.yml:1-11]()

## Bug Reporting Process

The repository uses a structured bug reporting process through GitHub Issues with a comprehensive template that ensures all necessary information is collected for efficient resolution.

### Bug Report Requirements

The bug reporting process follows specific guidelines outlined in the issue template:

1. **Language Requirement**: All bug reports must be written in English [.github/ISSUE_TEMPLATE/bug_report.yml:13-14]()
2. **Clear Descriptive Titles**: Include model ID and framework information [.github/ISSUE_TEMPLATE/bug_report.yml:16-18]()
3. **Reproducible Steps**: Provide minimal, self-contained code snippets [.github/ISSUE_TEMPLATE/bug_report.yml:20-24]()
4. **Single Issue Focus**: One bug per report [.github/ISSUE_TEMPLATE/bug_report.yml:27]()

### Required Information Sections

The bug report template includes four mandatory sections:

```mermaid
graph LR
    subgraph "Bug Report Template Structure"
        A["Description"]
        B["Reproduction"]
        C["Environment Information"]
        D["Known Issue Checkbox"]
    end
    
    subgraph "Technical Details"
        E["Model Variants"]
        F["Framework Backend"]
        G["System Configuration"]
        H["Error Logs"]
    end
    
    subgraph "Repository Scope"
        I["Qwen3-Omni-30B-A3B-Instruct"]
        J["Qwen3-Omni-30B-A3B-Thinking"]
        K["Qwen3-Omni-30B-A3B-Captioner"]
        L["transformers Backend"]
        M["vllm Backend"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    E --> I
    E --> J
    E --> K
    F --> L
    F --> M
```

**Template Field Specifications**

| Field | Required | Purpose | Format |
|-------|----------|---------|---------|
| Description | Yes | Problem explanation | Free text |
| Reproduction | Yes | Minimal reproducible code | Code blocks or Qwen Chat links |
| Logs | No | Error output and debugging info | Automatically formatted shell output |
| Environment Information | Yes | System and software versions | Structured environment details |
| Known Issue | Optional | Confirmation of uniqueness | Checkbox validation |

### Scope Limitations

The bug reporting process specifically applies to open-weight Qwen3-Omni models. Issues related to Qwen API services or closed-source variants should be directed to Alibaba Cloud support [.github/ISSUE_TEMPLATE/bug_report.yml:32-33]().

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:35-74]()

## Feature Requests and Discussions

Feature requests and general questions are handled through GitHub Discussions rather than Issues, providing a more collaborative environment for community input and discussion.

### Discussion Categories

The repository uses three primary discussion categories configured in the issue template:

```mermaid
graph TB
    subgraph "GitHub Discussions System"
        A["Feature Requests"]
        B["Questions & Support"]
        C["General Discussion"]
    end
    
    subgraph "Discussion URLs"
        D["polls category"]
        E["q-a category"]
        F["general category"]
    end
    
    subgraph "Community Process"
        G["Poll Creation"]
        H["Community Interest"]
        I["Quick Q&A"]
        J["Open Discussion"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> G
    E --> I
    F --> J
    
    G --> H
```

**Discussion Channel Guidelines**

| Category | URL Path | Purpose | Process |
|----------|----------|---------|---------|
| Feature Request | `/discussions/categories/polls` | New feature proposals | Create polls to gauge community interest |
| Questions | `/discussions/categories/q-a` | Quick questions and support | Direct Q&A format |
| General Discussion | `/discussions/categories/general` | Open-ended discussions | Collaborative conversation |

### Feature Request Process

1. **Poll Creation**: Use the polls category to propose new features [.github/ISSUE_TEMPLATE/config.yml:3-5]()
2. **Community Validation**: Gauge interest from other community members
3. **Implementation Discussion**: Discuss technical approaches and feasibility
4. **Development Planning**: Move to development if sufficient interest exists

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-11]()

## Code Contribution Process

Code contributions to Qwen3-Omni follow standard GitHub pull request workflows with specific requirements for different types of code changes.

### Contribution Areas

The repository structure defines several key areas where code contributions are welcomed:

```mermaid
graph TD
    subgraph "Core Components"
        A["Model Implementation"]
        B["Processor Pipeline"]
        C["Backend Integration"]
    end
    
    subgraph "User Interfaces"
        D["web_demo.py"]
        E["web_demo_captioner.py"]
        F["Gradio Components"]
    end
    
    subgraph "Examples & Documentation"
        G["cookbooks/ Notebooks"]
        H["README.md"]
        I["Technical Documentation"]
    end
    
    subgraph "Infrastructure"
        J["Docker Configuration"]
        K["GitHub Workflows"]
        L["Issue Templates"]
    end
    
    subgraph "File Mappings"
        M["Qwen3OmniMoeProcessor"]
        N["Transformers Backend"]
        O["vLLM Backend"]
    end
    
    A --> M
    B --> M
    C --> N
    C --> O
    
    D --> F
    E --> F
    
    G --> H
    H --> I
    
    J --> K
    K --> L
```

### Pull Request Requirements

All code contributions must meet the following standards:

1. **Code Quality**: Follow existing code style and patterns
2. **Testing**: Include appropriate tests for new functionality
3. **Documentation**: Update relevant documentation
4. **Examples**: Provide usage examples when applicable
5. **Compatibility**: Ensure compatibility with existing model variants

### Development Areas

**High-Priority Contribution Areas**:
- Cookbook examples demonstrating new use cases
- Web interface improvements and new features
- Backend optimization and integration improvements
- Documentation enhancements and translations

**Technical Integration Points**:
- Model processor pipeline extensions
- Multimodal input/output handling
- Performance optimization
- Deployment and containerization improvements

Sources: Based on repository structure analysis and contribution patterns

## Community Guidelines and Standards

The Qwen3-Omni community maintains high standards for collaboration, communication, and code quality to ensure a productive environment for all contributors.

### Communication Standards

1. **Language**: All community interactions must be conducted in English to ensure broad accessibility [.github/ISSUE_TEMPLATE/bug_report.yml:13-14]()
2. **Respect**: Maintain professional and respectful communication
3. **Clarity**: Provide clear, concise information and questions
4. **Constructive Feedback**: Offer helpful, actionable feedback on contributions

### Quality Expectations

```mermaid
graph LR
    subgraph "Contribution Quality Framework"
        A["Technical Excellence"]
        B["Documentation Completeness"]
        C["Community Benefit"]
        D["Maintenance Sustainability"]
    end
    
    subgraph "Quality Metrics"
        E["Code Standards"]
        F["Test Coverage"]
        G["Clear Examples"]
        H["Performance Impact"]
    end
    
    subgraph "Review Process"
        I["Peer Review"]
        J["Maintainer Approval"]
        K["Automated Testing"]
        L["Documentation Review"]
    end
    
    A --> E
    A --> F
    B --> G
    C --> H
    
    E --> I
    F --> K
    G --> L
    H --> J
```

### Contribution Recognition

The project recognizes valuable contributions through:
- Attribution in commit history and release notes
- Recognition in project documentation
- Community acknowledgment in discussions
- Opportunity for ongoing collaboration

### Repository Governance

The repository follows these governance principles:
- Open source Apache 2.0 licensing
- Transparent decision-making through discussions
- Community-driven feature prioritization
- Maintainer oversight for code quality and project direction

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:6-11](), [.github/ISSUE_TEMPLATE/config.yml:1-11]()

## Automated Workflows and Integration

The repository employs automated workflows to streamline contribution management and maintain project quality standards.

### Issue Management Automation

The GitHub configuration disables blank issues and redirects different types of contributions to appropriate channels [.github/ISSUE_TEMPLATE/config.yml:1]():

```mermaid
graph TD
    subgraph "Automated Routing System"
        A["Incoming Contribution"]
        B["Issue Type Detection"]
        C["Automatic Redirection"]
    end
    
    subgraph "Routing Destinations"
        D["bug_report.yml Template"]
        E["Discussions Polls"]
        F["Discussions Q&A"]
        G["Discussions General"]
    end
    
    subgraph "Processing Workflows"
        H["Template Validation"]
        I["Community Polling"]
        J["Q&A Resolution"]
        K["Discussion Moderation"]
    end
    
    A --> B
    B --> C
    
    C --> D
    C --> E
    C --> F
    C --> G
    
    D --> H
    E --> I
    F --> J
    G --> K
```

### Contribution Lifecycle

The automated systems support the complete contribution lifecycle:

1. **Initial Submission**: Template-guided issue creation or discussion initiation
2. **Community Engagement**: Automated routing to appropriate discussion channels
3. **Review Process**: Structured review workflows for code contributions
4. **Integration**: Automated testing and validation processes
5. **Documentation**: Automatic documentation updates and maintenance

This automation ensures consistent quality while reducing manual overhead for both contributors and maintainers.

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-11](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-74]()

---

# Page: Technical Reference

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/Qwen3_Omni.pdf](assets/Qwen3_Omni.pdf)

</details>



This document provides comprehensive technical specifications, API documentation, and implementation details for the Qwen3-Omni multimodal AI system. It covers core architecture components, model variants, processing pipelines, and deployment configurations for developers integrating or extending the system.

For installation and setup instructions, see [Installation & Setup](#2.1). For practical usage examples, see [Use Cases & Examples](#5). For production deployment guidance, see [Deployment & Infrastructure](#6).

## Core Architecture Overview

Qwen3-Omni implements a MoE-based Thinker-Talker architecture that processes multimodal inputs and generates both text and audio outputs. The system separates reasoning (Thinker) from speech synthesis (Talker) to enable flexible deployment configurations.

### System Architecture Diagram

```mermaid
graph TD
    subgraph "Input Processing Layer"
        A["Qwen3OmniMoeProcessor"]
        B["process_mm_info()"]
        C["apply_chat_template()"]
    end
    
    subgraph "Model Core"
        D["Qwen3OmniMoeForConditionalGeneration"]
        E["Thinker Component"]
        F["Talker Component"]
    end
    
    subgraph "Backend Systems"
        G["Transformers Backend"]
        H["vLLM Backend"]
    end
    
    subgraph "Input Modalities"
        I["Text Input"]
        J["Audio Input"] 
        K["Image Input"]
        L["Video Input"]
    end
    
    subgraph "Output Generation"
        M["Text Output"]
        N["Audio Output"]
        O["Speaker Selection"]
    end
    
    I --> A
    J --> A
    K --> A
    L --> A
    
    A --> B
    B --> C
    C --> D
    
    D --> E
    D --> F
    E --> G
    E --> H
    F --> G
    
    E --> M
    F --> N
    F --> O
    
    style D fill:#e1f5fe
    style A fill:#f3e5f5
    style G fill:#e8f5e8
    style H fill:#fff3e0
```

Sources: [README.md:263-320](), [README.md:509-576]()

### Component Interaction Flow

```mermaid
graph LR
    subgraph "Processing Pipeline"
        A["conversation"] --> B["process_mm_info()"]
        B --> C["processor.apply_chat_template()"]
        C --> D["processor()"]
        D --> E["model.generate()"]
        E --> F["processor.batch_decode()"]
    end
    
    subgraph "Core Classes"
        G["Qwen3OmniMoeProcessor.from_pretrained()"]
        H["Qwen3OmniMoeForConditionalGeneration.from_pretrained()"]
        I["model.disable_talker()"]
        J["model.generate() parameters"]
    end
    
    G --> D
    H --> E
    I --> E
    J --> E
    
    subgraph "Configuration Options"
        K["speaker='Ethan'"]
        L["return_audio=True"]
        M["use_audio_in_video=True"]
        N["thinker_return_dict_in_generate=True"]
    end
    
    K --> J
    L --> J
    M --> J
    N --> J
```

Sources: [README.md:278-320](), [README.md:394-451]()

## Model Variants and Specifications

### Model Architecture Comparison

| Component | Instruct Model | Thinking Model | Captioner Model |
|-----------|---------------|----------------|-----------------|
| **Thinker** | ✅ Included | ✅ Included | ✅ Included |
| **Talker** | ✅ Included | ❌ Not included | ❌ Not included |
| **Primary Use Case** | Full multimodal interaction | Chain-of-thought reasoning | Audio captioning |
| **Input Modalities** | Text, Audio, Image, Video | Text, Audio, Image, Video | Audio only |
| **Output Modalities** | Text + Audio | Text only | Text only |
| **Memory Requirements (BF16)** | 78.85-144.81 GB | 68.74-131.65 GB | ~68.74 GB |

Sources: [README.md:207-212](), [README.md:754-761]()

### Technical Specifications

```mermaid
graph TB
    subgraph "Qwen3-Omni-30B-A3B-Instruct"
        A["Thinker + Talker Components"]
        B["Text/Audio/Image/Video → Text/Audio"]
        C["Speaker Options: Ethan, Chelsie, Aiden"]
        D["Real-time Streaming Capable"]
    end
    
    subgraph "Qwen3-Omni-30B-A3B-Thinking"
        E["Thinker Component Only"]
        F["Text/Audio/Image/Video → Text"]
        G["Chain-of-Thought Reasoning"]
        H["Lower Memory Requirements"]
    end
    
    subgraph "Qwen3-Omni-30B-A3B-Captioner"
        I["Specialized Thinker"]
        J["Audio → Text"]
        K["Detailed Audio Descriptions"]
        L["Low Hallucination"]
    end
    
    subgraph "Common Features"
        M["MoE Architecture"]
        N["Flash Attention Support"]
        O["Batch Processing"]
        P["Multi-GPU Support"]
    end
    
    A --> M
    E --> M
    I --> M
    
    B --> N
    F --> N
    J --> N
    
    C --> O
    G --> O
    K --> O
    
    D --> P
    H --> P
    L --> P
```

Sources: [README.md:207-212](), [README.md:458-478]()

## API Reference

### Core Classes and Methods

#### Qwen3OmniMoeForConditionalGeneration

Primary model class for multimodal generation with the following key methods:

- `from_pretrained(model_path, **kwargs)` - Load model with configuration options
- `generate(**inputs, **generation_kwargs)` - Generate text and optionally audio output
- `disable_talker()` - Disable audio generation to save ~10GB GPU memory

**Key Parameters:**
- `dtype="auto"` - Automatic precision selection
- `device_map="auto"` - Automatic device placement
- `attn_implementation="flash_attention_2"` - Enable Flash Attention

Sources: [README.md:269-276](), [README.md:431-451]()

#### Qwen3OmniMoeProcessor

Handles multimodal input preprocessing and output decoding:

- `from_pretrained(model_path)` - Initialize processor
- `apply_chat_template(conversation, **kwargs)` - Format conversation for model input
- `__call__(text, audio, images, videos, **kwargs)` - Process multimodal inputs
- `batch_decode(sequences, **kwargs)` - Decode model outputs to text

Sources: [README.md:276](), [README.md:293-312]()

### Generation Parameters

#### Audio Output Configuration

```mermaid
graph LR
    subgraph "Audio Generation Control"
        A["return_audio=True/False"]
        B["speaker selection"]
        C["model.disable_talker()"]
    end
    
    subgraph "Speaker Options"
        D["Ethan - Male, upbeat energy"]
        E["Chelsie - Female, velvety voice"]
        F["Aiden - Male, laid-back charm"]
    end
    
    subgraph "Implementation"
        G["model.generate(..., speaker='Ethan')"]
        H["model.generate(..., return_audio=False)"]
        I["Memory savings: ~10GB"]
    end
    
    A --> G
    B --> D
    B --> E
    B --> F
    C --> I
    
    D --> G
    E --> G
    F --> G
```

Sources: [README.md:458-478](), [README.md:431-451]()

#### Multimodal Processing Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `use_audio_in_video` | bool | Extract audio from video inputs | `True` |
| `thinker_return_dict_in_generate` | bool | Return structured generation output | `True` |
| `limit_mm_per_prompt` | dict | vLLM memory allocation limits | `{'image': 3, 'video': 3, 'audio': 3}` |
| `max_model_len` | int | Maximum sequence length | `32768` |

Sources: [README.md:795-821](), [README.md:524-531]()

## Processing Pipeline

### Input Processing Flow

The system processes multimodal inputs through a standardized pipeline:

```mermaid
sequenceDiagram
    participant U as "User Input"
    participant P as "process_mm_info()"
    participant T as "apply_chat_template()"
    participant PR as "Qwen3OmniMoeProcessor"
    participant M as "Model.generate()"
    participant D as "batch_decode()"
    
    U->>P: "conversation with mixed media"
    P->>P: "Extract audios, images, videos"
    P->>T: "Formatted multimedia data"
    T->>PR: "Chat template applied"
    PR->>PR: "Tokenize and encode inputs"
    PR->>M: "Model input tensors"
    M->>M: "Generate text_ids, audio"
    M->>D: "Raw model outputs"
    D->>U: "Decoded text, audio files"
```

Sources: [README.md:293-320](), [README.md:556-576]()

### Conversation Format Structure

Input conversations follow a standardized format:

```python
conversation = [
    {
        "role": "user",
        "content": [
            {"type": "image", "image": "path/url"},
            {"type": "audio", "audio": "path/url"}, 
            {"type": "video", "video": "path/url"},
            {"type": "text", "text": "query text"}
        ]
    }
]
```

Sources: [README.md:278-287](), [README.md:542-549]()

## Backend Systems

### Transformers vs vLLM Comparison

| Feature | Transformers Backend | vLLM Backend |
|---------|---------------------|--------------|
| **Installation** | `pip install git+https://github.com/huggingface/transformers` | Custom build from source |
| **Audio Output** | ✅ Full support | ⚠️ Limited (text only currently) |
| **Batch Processing** | ✅ Supported | ✅ Optimized for high throughput |
| **Memory Efficiency** | Standard | ✅ Optimized memory usage |
| **Inference Speed** | Slower for MoE models | ✅ Significantly faster |
| **Multi-GPU** | Manual configuration | ✅ Automatic with `tensor_parallel_size` |

Sources: [README.md:229-252](), [README.md:487-503]()

### vLLM Configuration

```mermaid
graph TD
    subgraph "vLLM Initialization"
        A["LLM() constructor"]
        B["model path specification"]
        C["tensor_parallel_size"]
        D["gpu_memory_utilization"]
        E["limit_mm_per_prompt"]
    end
    
    subgraph "Runtime Parameters"
        F["SamplingParams()"]
        G["temperature, top_p, top_k"]
        H["max_tokens"]
        I["seed"]
    end
    
    subgraph "Multimodal Data"
        J["multi_modal_data dict"]
        K["mm_processor_kwargs"]
        L["use_audio_in_video"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    F --> G
    F --> H
    F --> I
    
    J --> K
    K --> L
```

Sources: [README.md:524-538](), [README.md:558-572]()

## Memory and Performance Specifications

### GPU Memory Requirements

The following table shows minimum memory requirements for different video lengths:

| Model Variant | Precision | 15s Video | 30s Video | 60s Video | 120s Video |
|---------------|-----------|-----------|-----------|-----------|------------|
| **Instruct** | BF16 | 78.85 GB | 88.52 GB | 107.74 GB | 144.81 GB |
| **Thinking** | BF16 | 68.74 GB | 77.79 GB | 95.76 GB | 131.65 GB |

**Memory Optimization Options:**
- `model.disable_talker()` - Saves ~10GB for text-only output
- `attn_implementation="flash_attention_2"` - Reduces memory usage
- `gpu_memory_utilization=0.95` - vLLM memory allocation control

Sources: [README.md:754-761](), [README.md:431-439]()

### Performance Optimization

```mermaid
graph LR
    subgraph "Memory Optimization"
        A["disable_talker()"]
        B["Flash Attention 2"]
        C["BF16 precision"]
        D["Gradient checkpointing"]
    end
    
    subgraph "Throughput Optimization"
        E["vLLM backend"]
        F["tensor_parallel_size"]
        G["max_num_seqs"]
        H["batch processing"]
    end
    
    subgraph "Quality vs Speed"
        I["return_audio=False"]
        J["Sampling parameters"]
        K["max_tokens limit"]
        L["use_audio_in_video control"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    E --> I
    F --> J
    G --> K
    H --> L
```

Sources: [README.md:248-252](), [README.md:526-531](), [README.md:441-451]()

## Configuration Reference

### System Prompt Configuration

For audio-visual interactions, the system supports detailed system prompts to control behavior:

```python
user_system_prompt = "You are Qwen-Omni, a smart voice assistant created by Alibaba Qwen."
system_message = {
    "role": "system", 
    "content": [{"type": "text", "text": f"{user_system_prompt} <detailed_instructions>"}]
}
```

Sources: [README.md:767-774]()

### Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `VLLM_USE_V1` | vLLM engine version control | `'0'` |
| `VLLM_PRECOMPILED_WHEEL_LOCATION` | Pre-compiled wheel URL | Specified in installation |
| `VLLM_USE_PRECOMPILED` | Use pre-compiled binaries | `1` |

Sources: [README.md:495-496](), [README.md:519]()

### File Format Support

The system accepts various input formats through `qwen_omni_utils`:

- **Images**: JPEG, PNG, WebP, base64 encoded, URLs
- **Audio**: WAV, MP3, FLAC, base64 encoded, URLs  
- **Video**: MP4, AVI, MOV, base64 encoded, URLs
- **Text**: UTF-8 strings, 119 supported languages

Sources: [README.md:242-246](), [README.md:69-71]()

---

# Page: Legal & Licensing

# Legal & Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document covers the legal framework, licensing terms, and copyright information governing the use, distribution, and contribution to the Qwen3-Omni project. It provides essential information for users, developers, and organizations planning to use or contribute to this multimodal AI system.

For information about contributing code and community guidelines, see page [7.2](#7.2). For deployment and production considerations, see page [6](#6).

## License Overview

The Qwen3-Omni project is distributed under the Apache License, Version 2.0, providing broad permissions for commercial and non-commercial use while maintaining clear attribution requirements.

### License Structure and Terms

```mermaid
graph TD
    subgraph "Apache License 2.0 Structure"
        AL["LICENSE file"]
        TERMS["Terms and Conditions"]
        PERMS["Permissions Granted"]
        REQS["Requirements"]
        LIMITS["Limitations"]
    end
    
    subgraph "Key Permissions"
        USE["Commercial Use"]
        MODIFY["Modification"]
        DISTRIB["Distribution"]
        PATENT["Patent Use"]
        PRIVATE["Private Use"]
    end
    
    subgraph "Requirements"
        NOTICE["Include License"]
        CHANGES["State Changes"]
        ATTRIBUTION["Include Attribution"]
        COPYRIGHT["Include Copyright"]
    end
    
    subgraph "Limitations"
        LIABILITY["Limited Liability"]
        WARRANTY["No Warranty"]
        TRADEMARK["No Trademark Rights"]
    end
    
    AL --> TERMS
    TERMS --> PERMS
    TERMS --> REQS
    TERMS --> LIMITS
    
    PERMS --> USE
    PERMS --> MODIFY
    PERMS --> DISTRIB
    PERMS --> PATENT
    PERMS --> PRIVATE
    
    REQS --> NOTICE
    REQS --> CHANGES
    REQS --> ATTRIBUTION
    REQS --> COPYRIGHT
    
    LIMITS --> LIABILITY
    LIMITS --> WARRANTY
    LIMITS --> TRADEMARK
```

**Sources:** [LICENSE:1-202]()

### License Compatibility Matrix

| Use Case | Permitted | Requirements | Notes |
|----------|-----------|--------------|-------|
| Commercial Use | ✅ Yes | Include license text | Full commercial rights granted |
| Modification | ✅ Yes | Document changes | Must state modifications made |
| Distribution | ✅ Yes | Include license + attribution | Both source and object form |
| Private Use | ✅ Yes | None | Internal use without distribution |
| Patent Grant | ✅ Yes | Respect patent terms | Automatic patent license included |
| Sublicensing | ✅ Yes | Maintain license terms | Can sublicense under same terms |

**Sources:** [LICENSE:66-128]()

## Copyright Information

The Qwen3-Omni project is copyrighted by Alibaba Cloud, as specified in the license appendix.

### Copyright Details

```mermaid
graph LR
    subgraph "Copyright Ownership"
        OWNER["Alibaba Cloud"]
        YEAR["2025"]
        PROJECT["Qwen3-Omni Repository"]
    end
    
    subgraph "Copyright Grant"
        APACHE["Apache License 2.0"]
        PERMISSIONS["Broad Usage Rights"]
        CONDITIONS["License Conditions"]
    end
    
    subgraph "Attribution Requirements"
        NOTICE["Copyright Notice"]
        LICENSE_TEXT["License Text"]
        CHANGES["Modification Notice"]
    end
    
    OWNER --> PROJECT
    YEAR --> PROJECT
    PROJECT --> APACHE
    
    APACHE --> PERMISSIONS
    APACHE --> CONDITIONS
    
    CONDITIONS --> NOTICE
    CONDITIONS --> LICENSE_TEXT
    CONDITIONS --> CHANGES
```

**Sources:** [LICENSE:189-201]()

The copyright notice that must be included in derivative works is:
```
Copyright 2025 Alibaba Cloud
```

## Usage Permissions

The Apache License 2.0 grants extensive permissions for using Qwen3-Omni in various contexts.

### Permitted Activities

| Activity | Description | Commercial Use | Attribution Required |
|----------|-------------|----------------|---------------------|
| **Reproduction** | Copy the software | ✅ | ✅ |
| **Derivative Works** | Create modified versions | ✅ | ✅ |
| **Distribution** | Share original or modified code | ✅ | ✅ |
| **Public Display** | Show the software publicly | ✅ | ✅ |
| **Public Performance** | Execute software publicly | ✅ | ✅ |
| **Sublicensing** | License to third parties | ✅ | ✅ |

**Sources:** [LICENSE:66-71]()

### Patent License Grant

The license includes an automatic patent license grant:

```mermaid
graph TD
    subgraph "Patent License Terms"
        CONTRIB["Contributor"]
        WORK["Qwen3-Omni Work"]
        PATENT["Patent Claims"]
        LICENSE["Patent License"]
    end
    
    subgraph "License Scope"
        MAKE["Make"]
        USE["Use"]
        SELL["Sell"]
        IMPORT["Import"]
        TRANSFER["Transfer"]
    end
    
    subgraph "Termination Conditions"
        LITIGATION["Patent Litigation"]
        TERMINATION["License Termination"]
        DATE["Filing Date"]
    end
    
    CONTRIB --> PATENT
    PATENT --> LICENSE
    LICENSE --> WORK
    
    LICENSE --> MAKE
    LICENSE --> USE
    LICENSE --> SELL
    LICENSE --> IMPORT
    LICENSE --> TRANSFER
    
    LITIGATION --> TERMINATION
    TERMINATION --> DATE
```

**Sources:** [LICENSE:73-87]()

## Distribution Requirements

When distributing Qwen3-Omni or derivative works, specific requirements must be met to comply with the license terms.

### Distribution Compliance Checklist

#### For Source Distribution
- [ ] Include complete license text from [LICENSE:1-202]()
- [ ] Retain all copyright notices
- [ ] Retain all patent notices
- [ ] Retain all trademark notices
- [ ] Include NOTICE file if present
- [ ] Document any modifications made

#### For Binary/Object Distribution
- [ ] Include license text or reference
- [ ] Include attribution notices
- [ ] Include readable copy of NOTICE file (if applicable)
- [ ] Document modifications in prominent notices

**Sources:** [LICENSE:89-121]()

### Distribution Workflow

```mermaid
flowchart TD
    START["Start Distribution"]
    TYPE{"Distribution Type?"}
    SOURCE["Source Form"]
    OBJECT["Object Form"]
    
    subgraph "Source Requirements"
        SRC_LICENSE["Include LICENSE file"]
        SRC_NOTICES["Retain all notices"]
        SRC_CHANGES["Document changes"]
        SRC_NOTICE["Include NOTICE if exists"]
    end
    
    subgraph "Object Requirements"
        OBJ_LICENSE["Include license reference"]
        OBJ_ATTRIBUTION["Include attribution"]
        OBJ_NOTICES["Include NOTICE copy"]
        OBJ_CHANGES["Document modifications"]
    end
    
    VALIDATE["Validate Compliance"]
    DISTRIBUTE["Distribute"]
    
    START --> TYPE
    TYPE -->|"Source Code"| SOURCE
    TYPE -->|"Compiled/Binary"| OBJECT
    
    SOURCE --> SRC_LICENSE
    SRC_LICENSE --> SRC_NOTICES
    SRC_NOTICES --> SRC_CHANGES
    SRC_CHANGES --> SRC_NOTICE
    SRC_NOTICE --> VALIDATE
    
    OBJECT --> OBJ_LICENSE
    OBJ_LICENSE --> OBJ_ATTRIBUTION
    OBJ_ATTRIBUTION --> OBJ_NOTICES
    OBJ_NOTICES --> OBJ_CHANGES
    OBJ_CHANGES --> VALIDATE
    
    VALIDATE --> DISTRIBUTE
```

**Sources:** [LICENSE:89-121]()

## Contribution Terms

The license defines how contributions are handled when submitted to the Qwen3-Omni project.

### Contribution License Grant

All contributions submitted to the project are automatically licensed under the same Apache License 2.0 terms unless explicitly stated otherwise.

| Contribution Type | License Terms | Additional Agreements |
|-------------------|---------------|----------------------|
| **Code Contributions** | Apache 2.0 | None required |
| **Documentation** | Apache 2.0 | None required |
| **Bug Reports** | Apache 2.0 | None required |
| **Feature Requests** | Apache 2.0 | None required |

**Sources:** [LICENSE:130-136]()

### Contributor Rights and Responsibilities

```mermaid
graph LR
    subgraph "Contributor Actions"
        SUBMIT["Submit Contribution"]
        AUTHORIZE["Authorization Required"]
        OWNER["Copyright Owner"]
        ENTITY["Legal Entity"]
    end
    
    subgraph "License Grant"
        AUTOMATIC["Automatic License"]
        TERMS["Apache 2.0 Terms"]
        PERPETUAL["Perpetual Grant"]
        WORLDWIDE["Worldwide Scope"]
    end
    
    subgraph "Project Integration"
        REVIEW["Project Review"]
        INCORPORATION["Incorporation"]
        DISTRIBUTION["Future Distribution"]
    end
    
    SUBMIT --> AUTHORIZE
    AUTHORIZE --> OWNER
    AUTHORIZE --> ENTITY
    
    SUBMIT --> AUTOMATIC
    AUTOMATIC --> TERMS
    AUTOMATIC --> PERPETUAL
    AUTOMATIC --> WORLDWIDE
    
    AUTOMATIC --> REVIEW
    REVIEW --> INCORPORATION
    INCORPORATION --> DISTRIBUTION
```

**Sources:** [LICENSE:48-64]()

## Warranty and Liability Disclaimers

The Apache License 2.0 includes important disclaimers that users and distributors must understand.

### Warranty Disclaimer

The software is provided "AS IS" without warranties of any kind:

| Warranty Type | Status | Description |
|---------------|--------|-------------|
| **Express Warranties** | ❌ Disclaimed | No explicit guarantees |
| **Implied Warranties** | ❌ Disclaimed | No implied guarantees |
| **Title** | ❌ Disclaimed | No guarantee of clear title |
| **Non-infringement** | ❌ Disclaimed | No guarantee against IP claims |
| **Merchantability** | ❌ Disclaimed | No fitness for sale |
| **Fitness for Purpose** | ❌ Disclaimed | No guarantee for specific use |

**Sources:** [LICENSE:143-151]()

### Liability Limitations

```mermaid
graph TD
    subgraph "Liability Exclusions"
        DIRECT["Direct Damages"]
        INDIRECT["Indirect Damages"]
        SPECIAL["Special Damages"]
        INCIDENTAL["Incidental Damages"]
        CONSEQUENTIAL["Consequential Damages"]
    end
    
    subgraph "Damage Types Excluded"
        GOODWILL["Loss of Goodwill"]
        STOPPAGE["Work Stoppage"]
        COMPUTER["Computer Failure"]
        COMMERCIAL["Commercial Damages"]
        OTHER["Other Losses"]
    end
    
    subgraph "Legal Theories"
        TORT["Tort (Negligence)"]
        CONTRACT["Contract"]
        OTHER_THEORY["Other Legal Theory"]
    end
    
    DIRECT --> GOODWILL
    INDIRECT --> STOPPAGE
    SPECIAL --> COMPUTER
    INCIDENTAL --> COMMERCIAL
    CONSEQUENTIAL --> OTHER
    
    TORT --> DIRECT
    CONTRACT --> INDIRECT
    OTHER_THEORY --> SPECIAL
```

**Sources:** [LICENSE:153-163]()

## Legal Considerations for Use Cases

Different use cases may have varying legal implications when using Qwen3-Omni.

### Use Case Analysis

#### Commercial Applications
- **Permitted:** Full commercial use is explicitly allowed
- **Requirements:** Include license text and attribution
- **Considerations:** Patent license protection applies
- **Risk Level:** Low - broad commercial permissions

#### Modification and Redistribution
- **Permitted:** Creating derivative works is allowed
- **Requirements:** Document changes, maintain attribution
- **Considerations:** Must comply with distribution requirements
- **Risk Level:** Low - with proper compliance

#### Integration with Other Software
- **Permitted:** Can be combined with other software
- **Requirements:** License compatibility check recommended
- **Considerations:** Apache 2.0 is compatible with most licenses
- **Risk Level:** Low - highly compatible license

#### SaaS and Cloud Services
- **Permitted:** Can be used in service offerings
- **Requirements:** No special requirements for SaaS use
- **Considerations:** Only distribution triggers license obligations
- **Risk Level:** Very Low - internal use has minimal obligations

**Sources:** [LICENSE:1-202]()

### Compliance Recommendations

1. **Maintain License Files:** Always keep [LICENSE:1-202]() with distributions
2. **Document Modifications:** Clearly mark any changes made to the code
3. **Attribution:** Include copyright notice [LICENSE:189]() in derivative works
4. **Legal Review:** Consider legal review for complex integration scenarios
5. **Patent Awareness:** Understand patent license grant and termination conditions

This legal framework provides a permissive foundation for using Qwen3-Omni while maintaining clear attribution and copyright requirements that protect both the original authors and users of the software.