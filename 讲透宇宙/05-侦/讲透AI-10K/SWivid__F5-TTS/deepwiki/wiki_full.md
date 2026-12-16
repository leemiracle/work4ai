# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



F5-TTS is a flow matching-based text-to-speech synthesis system that generates high-quality speech from text input. The system implements Conditional Flow Matching (CFM) with transformer-based architectures to produce natural-sounding speech with voice cloning capabilities.

For installation instructions, see [Installation](#1.1). For details about the codebase organization, see [Project Structure](#1.2).

## System Purpose and Key Capabilities

F5-TTS provides:

1. **Speech Synthesis**: Flow matching-based TTS with `CFM` class implementation
2. **Voice Cloning**: Single reference audio sample voice adaptation
3. **Multi-Speaker Generation**: Support for multiple voices and speaking styles
4. **Real-time Streaming**: Socket-based streaming TTS via `SocketServer`
5. **Training Pipeline**: Complete training workflow with `Trainer` class
6. **Production Deployment**: Triton and TensorRT-LLM integration

## Model Architectures

The system supports two main model variants:

| Model | Architecture | Backbone | Description |
|-------|-------------|-----------|-------------|
| **F5-TTS** | Diffusion Transformer | `DiT`, `MMDiT` | ConvNeXt V2-based, optimized for speed |
| **E2-TTS** | Flat-UNet Transformer | `UNetT` | Faithful reproduction of E2-TTS paper |

Both models use the same `CFM` (Conditional Flow Matching) core with different transformer backbones.

Sources: [README.md:12-14](), [pyproject.toml:6-8]()

## System Architecture Overview

F5-TTS consists of interconnected components organized into distinct layers:

**High-Level System Architecture**

```mermaid
graph TB
    subgraph "User Interfaces"
        infer_gradio["infer_gradio.py<br/>Gradio Web UI"]
        infer_cli["infer_cli.py<br/>CLI Interface"]
        finetune_gradio["finetune_gradio.py<br/>Training UI"]
        F5TTS_API["F5TTS Class<br/>Python API"]
    end
    
    subgraph "Core Model System"
        CFM["CFM Class<br/>Conditional Flow Matching"]
        Trainer["Trainer Class<br/>Training Pipeline"]
        Dataset["Dataset Classes<br/>Data Processing"]
        Backbones["Model Backbones<br/>DiT, MMDiT, UNetT"]
    end
    
    subgraph "Production Serving"
        TritonServer["Triton Inference Server<br/>TensorRT-LLM"]
        SocketServer["Socket Server<br/>Real-time Streaming"]
    end
    
    subgraph "Model Variants"
        F5TTS_Models["F5-TTS Models<br/>DiT Architecture"]
        E2TTS_Models["E2-TTS Models<br/>UNetT Architecture"]
        ModelConfigs["Model Configurations<br/>Small, Base, v1_Base"]
    end
    
    subgraph "External Dependencies"
        HuggingFace["Hugging Face Hub<br/>Pre-trained Models"]
        Vocoders["Vocoders<br/>Vocos, BigVGAN"]
        ASR["ASR Models<br/>Whisper, FunASR"]
    end
    
    %% Interface connections
    infer_gradio --> CFM
    infer_cli --> CFM
    finetune_gradio --> Trainer
    F5TTS_API --> CFM
    
    %% Core system connections
    CFM --> Backbones
    CFM --> Vocoders
    Trainer --> CFM
    Trainer --> Dataset
    
    %% Production serving
    TritonServer --> CFM
    SocketServer --> CFM
    
    %% Model variants
    ModelConfigs --> F5TTS_Models
    ModelConfigs --> E2TTS_Models
    F5TTS_Models --> CFM
    E2TTS_Models --> CFM
    
    %% External dependencies
    HuggingFace --> CFM
    ASR --> infer_gradio
    ASR --> infer_cli
```

Sources: [README.md:12-17](), [README.md:98-108](), [README.md:110-123](), [pyproject.toml:60-64]()

## Core Components

### CFM (Conditional Flow Matching) System

The `CFM` class implements the core flow matching algorithm:

```mermaid
graph LR
    subgraph "CFM Implementation"
        CFM_Class["CFM Class<br/>src/f5_tts/model/cfm.py"]
        FlowMatching["Flow Matching<br/>Process"]
        ODE_Solver["ODE Solver<br/>torchdiffeq"]
    end
    
    subgraph "Model Backbones"
        DiT["DiT<br/>Diffusion Transformer"]
        MMDiT["MMDiT<br/>Multi-Modal DiT"]
        UNetT["UNetT<br/>UNet Transformer"]
    end
    
    subgraph "Processing Modules"
        MelSpec["MelSpec<br/>Spectrogram Processing"]
        TextProcessor["Text Processing<br/>Tokenization"]
        AudioProcessor["Audio Processing<br/>Feature Extraction"]
    end
    
    CFM_Class --> FlowMatching
    FlowMatching --> ODE_Solver
    CFM_Class --> DiT
    CFM_Class --> MMDiT
    CFM_Class --> UNetT
    CFM_Class --> MelSpec
    CFM_Class --> TextProcessor
    CFM_Class --> AudioProcessor
```

### Model Backbone Architectures

| Component | File Location | Description |
|-----------|---------------|-------------|
| `DiT` | `src/f5_tts/model/backbones/dit.py` | Diffusion Transformer for F5-TTS |
| `MMDiT` | `src/f5_tts/model/backbones/mmdit.py` | Multi-Modal Diffusion Transformer |
| `UNetT` | `src/f5_tts/model/backbones/unett.py` | UNet Transformer for E2-TTS |

### Vocoder Integration

The system integrates with neural vocoders through standardized interfaces:

- **Vocos**: Lightweight vocoder via `vocos` package
- **BigVGAN**: High-quality vocoder (optional git submodule)

Sources: [README.md:12-14](), [pyproject.toml:42]()

## TTS Processing Pipeline

The F5-TTS processing pipeline involves several key components working together:

**End-to-End Processing Flow**

```mermaid
flowchart LR
    subgraph "Input Processing"
        input_text["Input Text"]
        ref_audio["Reference Audio"]
        ref_text["Reference Text"]
        asr_model["ASR Model<br/>whisper/funasr"]
    end
    
    subgraph "Core Processing"
        text_tokenizer["Text Tokenizer<br/>tokenize()"]
        audio_processor["Audio Processor<br/>preprocess_audio()"]
        cfm_model["CFM Model<br/>cfm.sample()"]
        ode_sampler["ODE Sampler<br/>odeint()"]
    end
    
    subgraph "Output Generation"
        mel_spectrogram["Mel Spectrogram"]
        vocoder_model["Vocoder<br/>vocos.decode()"]
        output_audio["Generated Audio"]
    end
    
    input_text --> text_tokenizer
    ref_audio --> asr_model
    ref_text --> text_tokenizer
    asr_model --> text_tokenizer
    ref_audio --> audio_processor
    text_tokenizer --> cfm_model
    audio_processor --> cfm_model
    cfm_model --> ode_sampler
    ode_sampler --> mel_spectrogram
    mel_spectrogram --> vocoder_model
    vocoder_model --> output_audio
```

### Key Processing Steps

1. **Text Processing**: Input text is tokenized and processed through text normalization
2. **Audio Processing**: Reference audio is processed to extract voice characteristics
3. **ASR Transcription**: If no reference text is provided, ASR models transcribe the reference audio
4. **Flow Matching**: The `CFM.sample()` method generates mel spectrograms using flow matching
5. **ODE Sampling**: `torchdiffeq.odeint()` solves the flow ODE for spectrogram generation
6. **Vocoding**: Neural vocoder converts mel spectrograms to audio waveforms

Sources: [README.md:183-186](), [pyproject.toml:37]()

## System Interfaces

F5-TTS provides multiple entry points for different use cases:

**Interface Architecture**

```mermaid
graph TD
    subgraph "Primary Entry Points"
        main_cli["f5-tts_infer-cli<br/>Command Line"]
        main_gradio["f5-tts_infer-gradio<br/>Web Interface"]
        train_cli["f5-tts_finetune-cli<br/>Training CLI"]
        train_gradio["f5-tts_finetune-gradio<br/>Training UI"]
    end
    
    subgraph "Inference Features"
        basic_tts["Basic TTS Tab<br/>basic_tab()"]
        multi_style["Multi-Style Tab<br/>multistyle_tab()"]
        voice_chat["Voice Chat Tab<br/>chat_tab()"]
        custom_infer["Custom Inference<br/>custom_tab()"]
    end
    
    subgraph "Training Features"
        data_prep["Data Preparation<br/>data_tab()"]
        vocab_mgmt["Vocabulary Management<br/>vocab_tab()"]
        train_config["Training Configuration<br/>train_tab()"]
        model_infer["Model Inference<br/>inference_tab()"]
    end
    
    subgraph "Advanced APIs"
        python_api["F5TTS Class<br/>Python API"]
        socket_api["SocketServer<br/>Streaming API"]
        speech_edit["speech_edit.py<br/>Speech Editing"]
    end
    
    main_gradio --> basic_tts
    main_gradio --> multi_style
    main_gradio --> voice_chat
    main_gradio --> custom_infer
    
    train_gradio --> data_prep
    train_gradio --> vocab_mgmt
    train_gradio --> train_config
    train_gradio --> model_infer
    
    main_cli --> python_api
    train_cli --> python_api
```

### Interface Details

| Interface | Entry Point | Primary Use Case |
|-----------|-------------|------------------|
| **CLI Inference** | `f5-tts_infer-cli` | Batch processing, scripting |
| **CLI Training** | `f5-tts_finetune-cli` | Automated training workflows |
| **Web Inference** | `f5-tts_infer-gradio` | Interactive TTS generation |
| **Web Training** | `f5-tts_finetune-gradio` | Interactive model fine-tuning |
| **Python API** | `F5TTS` class | Programmatic integration |
| **Socket API** | `SocketServer` | Real-time streaming |

Sources: [pyproject.toml:60-64](), [README.md:140-149](), [README.md:178-195](), [README.md:206-208]()

## Training and Fine-tuning System

The training system provides comprehensive model training capabilities:

**Training Pipeline Architecture**

```mermaid
graph LR
    subgraph "Data Pipeline"
        raw_data["Raw Audio + Text"]
        dataset_classes["HFDataset<br/>CustomDataset"]
        batch_sampler["DynamicBatchSampler<br/>batch_sampler.py"]
        collate_fn["collate_fn<br/>Data Collation"]
    end
    
    subgraph "Training Core"
        trainer_class["Trainer Class<br/>trainer.py"]
        cfm_model["CFM Model<br/>Training Mode"]
        optimizer["AdamW Optimizer<br/>torch.optim"]
        scheduler["LR Scheduler<br/>Learning Rate"]
        ema_weights["EMA Weights<br/>ema_pytorch"]
    end
    
    subgraph "Training Interfaces"
        accelerate["Accelerate<br/>Distributed Training"]
        finetune_cli["finetune_cli.py<br/>CLI Training"]
        finetune_gradio["finetune_gradio.py<br/>Web Training"]
        checkpointing["Checkpoint<br/>Management"]
    end
    
    raw_data --> dataset_classes
    dataset_classes --> batch_sampler
    batch_sampler --> collate_fn
    collate_fn --> trainer_class
    trainer_class --> cfm_model
    trainer_class --> optimizer
    trainer_class --> scheduler
    trainer_class --> ema_weights
    
    accelerate --> trainer_class
    finetune_cli --> accelerate
    finetune_gradio --> accelerate
    trainer_class --> checkpointing
```

### Training Components

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| **Trainer** | `Trainer` class | Core training orchestration |
| **Dataset** | `HFDataset`, `CustomDataset` | Data loading and processing |
| **Sampler** | `DynamicBatchSampler` | Efficient batch sampling |
| **Optimization** | `AdamW`, `EMA` | Model optimization |
| **Distributed** | `Accelerate` | Multi-GPU training |

Sources: [README.md:200-211](), [pyproject.toml:17]()

## Deployment Options

F5-TTS supports multiple deployment strategies for different performance requirements:

### Production Deployment Architecture

```mermaid
graph TB
    subgraph "Development Environment"
        gradio_dev["Gradio Web UI<br/>Development"]
        cli_dev["CLI Interface<br/>Scripting"]
        jupyter_dev["Python API<br/>Research"]
    end
    
    subgraph "Production Serving"
        docker_container["Docker Container<br/>ghcr.io/swivid/f5-tts"]
        triton_server["Triton Inference Server<br/>GPU Optimization"]
        tensorrt_llm["TensorRT-LLM<br/>High Performance"]
        load_balancer["Load Balancer<br/>Multi-GPU"]
    end
    
    subgraph "Real-time Applications"
        socket_server["SocketServer<br/>Streaming TTS"]
        realtime_api["Real-time API<br/>Low Latency"]
        voice_chat["Voice Chat<br/>LLM Integration"]
    end
    
    gradio_dev --> docker_container
    cli_dev --> docker_container
    docker_container --> triton_server
    triton_server --> tensorrt_llm
    tensorrt_llm --> load_balancer
    
    socket_server --> realtime_api
    realtime_api --> voice_chat
```

### Performance Benchmarks

Testing conducted on single L20 GPU with 26 prompt-text pairs, 16 NFE steps:

| Configuration | Concurrency | Avg Latency | RTF | Implementation |
|---------------|-------------|-------------|-----|----------------|
| **TensorRT-LLM** | 2 | 253 ms | 0.0394 | Client-Server |
| **TensorRT-LLM** | 1 (Batch) | - | 0.0402 | Offline |
| **PyTorch** | 1 (Batch) | - | 0.1467 | Offline |

### Deployment Commands

```bash
# Docker deployment
docker run --rm -it --gpus=all \
  -p 7860:7860 \
  ghcr.io/swivid/f5-tts:main \
  f5-tts_infer-gradio --host 0.0.0.0

# Triton server deployment
# See src/f5_tts/runtime/triton_trtllm/ for detailed setup
```

Sources: [README.md:98-108](), [README.md:110-123]()

## Key Features and Capabilities

F5-TTS provides advanced TTS features across multiple domains:

### Core TTS Features

| Feature | Implementation | Description |
|---------|---------------|-------------|
| **Chunk Inference** | `chunk_inference()` | Handles long text by automatic segmentation |
| **Multi-Style Generation** | `multistyle_tab()` | Multiple voices/styles from single model |
| **Voice Chat** | `chat_tab()` | LLM integration with Qwen2.5-3B-Instruct |
| **Custom Inference** | `custom_tab()` | Extended language support and configurations |
| **Speech Editing** | `speech_edit.py` | Specialized audio editing capabilities |

### Advanced Capabilities

- **Sway Sampling**: Inference-time flow step sampling for improved performance
- **Multi-language Support**: English, Chinese, and extensible language support
- **Real-time Streaming**: Socket-based streaming for interactive applications
- **Voice Cloning**: Single reference audio sample adaptation
- **Batch Processing**: Efficient batch inference for large-scale applications

### Model Variants

| Model | Configuration | Use Case |
|-------|--------------|----------|
| **F5-TTS Small** | Lightweight | Resource-constrained environments |
| **F5-TTS Base** | Standard | General-purpose TTS |
| **F5-TTS v1_Base** | Latest | Improved training and inference |
| **E2-TTS** | Research | Academic and research applications |

Sources: [README.md:133-138](), [README.md:16](), [README.md:21]()

## Conclusion

F5-TTS is a comprehensive text-to-speech framework that provides high-quality speech synthesis using flow matching techniques. With its modular architecture, multiple interfaces, and deployment options, it caters to a wide range of use cases from research and development to production applications. The following pages in this documentation will cover each component in more detail.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This documentation page provides comprehensive instructions for installing F5-TTS, a Flow Matching-based Text-to-Speech synthesis system. It covers different installation methods for various platforms and hardware configurations, ensuring you can set up the system correctly for both inference and training purposes. For information about the project structure and codebase organization after installation, see [Project Structure](#1.2).

## System Requirements

Before installing F5-TTS, ensure your system meets these requirements:

| Component | Minimum Requirement | Recommended |
|-----------|---------------------|-------------|
| Python    | 3.10                | 3.10        |
| RAM       | 8GB                 | 16GB+       |
| GPU       | 4GB VRAM (for inference) | 8GB+ VRAM (for training) |
| Storage   | 2GB for base models | 10GB+ for multiple models |
| OS        | Windows 10/11, macOS 10.15+, Linux with glibc 2.17+ | Ubuntu 20.04+, Windows 11 |

F5-TTS supports various hardware configurations including NVIDIA GPUs, AMD GPUs, Intel GPUs, and Apple Silicon.

Sources: [README.md:24-79](), [pyproject.toml:1-44]()

## Installation Workflow

Here's an overview of the F5-TTS installation process:

```mermaid
flowchart TB
    subgraph "1. Environment Setup"
        A["Setup Python 3.10 Environment"]
    end
    
    subgraph "2. PyTorch Installation"
        B["Install PyTorch for<br>Your Hardware"]
        B1["NVIDIA GPU"]
        B2["AMD GPU"]
        B3["Intel GPU"]
        B4["Apple Silicon"]
        B --> B1
        B --> B2
        B --> B3
        B --> B4
    end
    
    subgraph "3. F5-TTS Installation"
        C1["PIP Package<br>(Inference Only)"]
        C2["Local Editable<br>(Training & Finetuning)"]
        C3["Docker<br>(Containerized)"]
    end
    
    A --> B
    B1 --> C1
    B1 --> C2
    B1 --> C3
    B2 --> C1
    B2 --> C2
    B3 --> C1
    B3 --> C2
    B4 --> C1
    B4 --> C2
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C1 fill:#f9f9f9,stroke:#333
    style C2 fill:#f9f9f9,stroke:#333
    style C3 fill:#f9f9f9,stroke:#333
```

Sources: [README.md:24-108]()

## 1. Environment Setup

Creating a dedicated Python environment is recommended to avoid dependency conflicts.

### Using Conda

```bash
conda create -n f5-tts python=3.10
conda activate f5-tts
```

### Using Virtualenv

```bash
python -m venv f5-tts-env
# On Windows
f5-tts-env\Scripts\activate
# On Linux/macOS
source f5-tts-env/bin/activate
```

Sources: [README.md:26-32]()

## 2. PyTorch Installation

F5-TTS requires PyTorch 2.0.0 or higher. The exact installation command depends on your hardware.

### NVIDIA GPU

```bash
# Install pytorch with your CUDA version, e.g.
pip install torch==2.4.0+cu124 torchaudio==2.4.0+cu124 --extra-index-url https://download.pytorch.org/whl/cu124
```

### AMD GPU

```bash
# Install pytorch with your ROCm version (Linux only), e.g.
pip install torch==2.5.1+rocm6.2 torchaudio==2.5.1+rocm6.2 --extra-index-url https://download.pytorch.org/whl/rocm6.2
```

### Intel GPU

```bash
# Install pytorch with XPU support
# Intel® Deep Learning Essentials or Intel® oneAPI Base Toolkit must be installed
pip install torch torchaudio --index-url https://download.pytorch.org/whl/test/xpu

# Alternatively, use IPEX (Intel® Extension for PyTorch)
# See: https://pytorch-extension.intel.com/installation?request=platform
```

### Apple Silicon

```bash
# Install the stable pytorch
pip install torch torchaudio
```

Sources: [README.md:34-79](), [pyproject.toml:35-37]()

## 3. F5-TTS Installation

After setting up the environment and installing PyTorch, you can install F5-TTS using one of the following methods:

**Installation Method Selection**
```mermaid
flowchart LR
    subgraph "Installation Methods"
        pip_pkg["pip install f5-tts"]
        local_install["git clone + pip install -e"]
        docker_install["docker build/pull"]
    end
    
    subgraph "Use Cases"
        inference_only["Inference Only"]
        training_dev["Training & Development"]
        isolated_env["Isolated Environment"]
        production_deploy["Production Deployment"]
    end
    
    pip_pkg --> inference_only
    local_install --> inference_only
    local_install --> training_dev
    docker_install --> inference_only
    docker_install --> isolated_env
    docker_install --> production_deploy
```

Sources: [README.md:81-108]()

### 3.1 Pip Package Installation (Inference Only)

For users who only need to perform inference with the F5-TTS system:

```bash
pip install f5-tts
```

This installs the latest stable version from PyPI. The package includes all required dependencies as specified in `pyproject.toml`.

Sources: [README.md:83-87](), [pyproject.toml:16-44]()

### 3.2 Local Editable Installation (Training & Finetuning)

For users who want to modify the code, perform training, or fine-tuning:

```bash
git clone https://github.com/SWivid/F5-TTS.git
cd F5-TTS
# Optional: needed only if you plan to use BigVGAN vocoder
git submodule update --init --recursive
pip install -e .
```

The `-e` flag installs the package in "editable" mode, allowing you to modify the source code without reinstalling.

Sources: [README.md:89-96](), [pyproject.toml:1-64]()

### 3.3 Docker Installation

For containerized deployment or if you want to avoid setting up the environment manually:

```bash
# Build from Dockerfile
docker build -t f5tts:v1 .

# Or run from GitHub Container Registry
docker container run --rm -it --gpus=all \
  --mount 'type=volume,source=f5-tts,target=/root/.cache/huggingface/hub/' \
  -p 7860:7860 ghcr.io/swivid/f5-tts:main

# Quickstart for web interface
docker container run --rm -it --gpus=all \
  --mount 'type=volume,source=f5-tts,target=/root/.cache/huggingface/hub/' \
  -p 7860:7860 ghcr.io/swivid/f5-tts:main \
  f5-tts_infer-gradio --host 0.0.0.0
```

The Docker container includes all necessary dependencies and comes with the codebase pre-installed.

Example docker-compose.yml for NVIDIA GPU:

```yaml
services:
  f5-tts:
    image: ghcr.io/swivid/f5-tts:main
    ports:
      - "7860:7860"
    environment:
      GRADIO_SERVER_PORT: 7860
    entrypoint: ["f5-tts_infer-gradio", "--port", "7860", "--host", "0.0.0.0"]
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]

volumes:
  f5-tts:
    driver: local
```

Sources: [README.md:98-176](), [Dockerfile:1-31]()

## 4. Installation Components

**F5-TTS Package Structure and Dependencies**
```mermaid
graph TD
    subgraph "F5-TTS Package Components"
        f5_tts_core["f5_tts core modules"]
        f5_tts_infer["f5_tts.infer<br>infer_cli.py<br>infer_gradio.py"]
        f5_tts_train["f5_tts.train<br>finetune_cli.py<br>finetune_gradio.py"]
        cli_scripts["CLI Entry Points<br>f5-tts_infer-cli<br>f5-tts_finetune-cli"]
        web_scripts["Web Entry Points<br>f5-tts_infer-gradio<br>f5-tts_finetune-gradio"]
    end
    
    subgraph "Core Dependencies"
        torch_deps["torch>=2.0.0<br>torchaudio>=2.0.0"]
        vocos_dep["vocos"]
        x_transformers["x_transformers>=1.31.14"]
        accelerate_dep["accelerate>=0.33.0"]
        gradio_dep["gradio>=3.45.2"]
        torchdiffeq_dep["torchdiffeq"]
    end
    
    torch_deps --> f5_tts_core
    vocos_dep --> f5_tts_infer
    x_transformers --> f5_tts_core
    torchdiffeq_dep --> f5_tts_core
    accelerate_dep --> f5_tts_train
    gradio_dep --> web_scripts
    
    f5_tts_core --> f5_tts_infer
    f5_tts_core --> f5_tts_train
    f5_tts_infer --> cli_scripts
    f5_tts_infer --> web_scripts
    f5_tts_train --> cli_scripts
    f5_tts_train --> web_scripts
```

### Optional Dependencies for Evaluation

For evaluation capabilities, additional dependencies can be installed:

```bash
pip install f5-tts[eval]
```

This installs additional packages for evaluation metrics:

| Package | Purpose |
|---------|---------|
| `faster_whisper==0.10.1` | ASR for evaluation |
| `funasr` | Chinese ASR support |
| `jiwer` | Word Error Rate calculation |
| `zhconv` | Chinese text processing |

Sources: [README.md:81-124](), [pyproject.toml:16-55]()

## 5. Verification

After installation, verify that F5-TTS is correctly installed by running one of the command-line tools:

```bash
# Check the CLI tool
f5-tts_infer-cli --help

# Or start the Gradio web interface
f5-tts_infer-gradio
```

If the installation is successful, the CLI tool will display help text, and the Gradio interface will start a local web server (typically at http://127.0.0.1:7860).

Sources: [README.md:140-149](), [pyproject.toml:59-63]()

## 6. Development Setup

If you're planning to contribute to the F5-TTS project, it's recommended to set up the pre-commit hooks to ensure code quality:

```bash
pip install pre-commit
pre-commit install
```

Before each commit, pre-commit will automatically run linters and formatters. To manually run the checks on all files:

```bash
pre-commit run --all-files
```

Sources: [README.md:217-233](), [.pre-commit-config.yaml:1-15]()

## 7. Troubleshooting

### Common Issues

1. **CUDA version mismatch**:
   - Symptom: `RuntimeError: CUDA error: no kernel image is available for execution on the device`
   - Solution: Install PyTorch with the correct CUDA version for your GPU driver

2. **Missing dependencies**:
   - Symptom: `ImportError: No module named 'xxx'`
   - Solution: Ensure you're using the correct Python environment and install missing packages

3. **Docker GPU access issues**:
   - Symptom: Docker container cannot access GPU
   - Solution: Install NVIDIA Container Toolkit and use `--gpus=all` flag

### Getting Help

If you encounter issues not covered here, check the [GitHub issues](https://github.com/SWivid/F5-TTS/issues) page for similar problems or create a new issue with details about your environment and the error you're experiencing.

Sources: [README.md:127-129]()

## 8. Next Steps

After successful installation, you can:

1. Try the basic inference examples described in [Inference System](#3)
2. Explore the [Project Structure](#1.2) to understand the codebase organization
3. Set up your own custom inference configuration using TOML files
4. Experiment with training and fine-tuning your own models

Sources: [README.md:126-195]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/f5_tts/infer/README.md](src/f5_tts/infer/README.md)
- [src/f5_tts/train/README.md](src/f5_tts/train/README.md)
- [src/f5_tts/train/datasets/prepare_libritts.py](src/f5_tts/train/datasets/prepare_libritts.py)
- [src/f5_tts/train/datasets/prepare_ljspeech.py](src/f5_tts/train/datasets/prepare_ljspeech.py)

</details>



This page documents the organization and components of the F5-TTS codebase. It provides an overview of how the repository is structured, identifying the key modules and their relationships. For installation instructions, see [Installation](#1.1), and for details about the underlying model architecture, see [Core Model Architecture](#2).

## Repository Organization

### Directory Structure and Key Files

The F5-TTS repository follows a standard Python package structure with the main code organized under `src/f5_tts/`:

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["F5-TTS Repository"]
        PyProject["pyproject.toml"]
        Src["src/"]
        F5TTS["f5_tts/"]
        
        subgraph "Core Modules"
            Model["model/"]
            Infer["infer/"]
            Train["train/"]
            Runtime["runtime/"]
            Eval["eval/"]
            API["api.py"]
        end
        
        subgraph "Key Model Files"
            CFM["model/cfm.py"]
            Dataset["model/dataset.py"]
            Modules["model/modules.py"]
            Backbones["model/backbones/"]
        end
        
        subgraph "Inference Files"
            InferCLI["infer/infer_cli.py"]
            InferGradio["infer/infer_gradio.py"]
            SocketServer["socket_server.py"]
            SpeechEdit["infer/speech_edit.py"]
        end
        
        subgraph "Training Files"
            TrainPy["train/train.py"]
            FinetuneCLI["train/finetune_cli.py"]
            FinetuneGradio["train/finetune_gradio.py"]
            Datasets["train/datasets/"]
        end
    end
    
    Root --> PyProject
    Root --> Src
    Src --> F5TTS
    F5TTS --> Model
    F5TTS --> Infer
    F5TTS --> Train
    F5TTS --> Runtime
    F5TTS --> Eval
    F5TTS --> API
    
    Model --> CFM
    Model --> Dataset
    Model --> Modules
    Model --> Backbones
    
    Infer --> InferCLI
    Infer --> InferGradio
    Infer --> SocketServer
    Infer --> SpeechEdit
    
    Train --> TrainPy
    Train --> FinetuneCLI
    Train --> FinetuneGradio
    Train --> Datasets
```

### Core Directory Structure

| Directory | Key Files | Purpose |
|-----------|-----------|---------|
| `src/f5_tts/model/` | `cfm.py`, `dataset.py`, `modules.py`, `backbones/` | Core model implementations including CFM, dataset classes, and transformer backbones |
| `src/f5_tts/infer/` | `infer_cli.py`, `infer_gradio.py`, `speech_edit.py` | Inference interfaces and specialized features |
| `src/f5_tts/train/` | `train.py`, `finetune_cli.py`, `finetune_gradio.py` | Training pipeline and fine-tuning tools |
| `src/f5_tts/runtime/` | `triton_trtllm/` | Production deployment with Triton and TensorRT-LLM |
| `src/f5_tts/eval/` | Evaluation metrics and assessment tools | Model evaluation and benchmarking |
| `src/f5_tts/` | `api.py`, `socket_server.py` | Main API interface and streaming server |

Sources: [README.md:1-258](), [pyproject.toml:1-64]()

## Entry Points and Interfaces

### Command-Line Entry Points

F5-TTS provides four main entry points defined in `pyproject.toml` that map to specific module functions:

```mermaid
flowchart TD
    subgraph "pyproject.toml Entry Points"
        InferCLI["f5-tts_infer-cli"]
        InferGradio["f5-tts_infer-gradio"]
        FinetuneCLI["f5-tts_finetune-cli"]
        FinetuneGradio["f5-tts_finetune-gradio"]
    end
    
    subgraph "Module Functions"
        InferCLIMain["f5_tts.infer.infer_cli:main"]
        InferGradioMain["f5_tts.infer.infer_gradio:main"]
        FinetuneCLIMain["f5_tts.train.finetune_cli:main"]
        FinetuneGradioMain["f5_tts.train.finetune_gradio:main"]
    end
    
    subgraph "Core Classes"
        F5TTS_API["F5TTS (api.py)"]
        TrainerClass["Trainer (train.py)"]
        GradioApp["Gradio App Components"]
    end
    
    InferCLI --> InferCLIMain
    InferGradio --> InferGradioMain
    FinetuneCLI --> FinetuneCLIMain
    FinetuneGradio --> FinetuneGradioMain
    
    InferCLIMain --> F5TTS_API
    InferGradioMain --> F5TTS_API
    InferGradioMain --> GradioApp
    FinetuneCLIMain --> TrainerClass
    FinetuneGradioMain --> TrainerClass
    FinetuneGradioMain --> GradioApp
```

### Entry Point Mapping

| Command | Module Path | Primary Function |
|---------|-------------|------------------|
| `f5-tts_infer-cli` | `f5_tts.infer.infer_cli:main` | Batch TTS inference via command line |
| `f5-tts_infer-gradio` | `f5_tts.infer.infer_gradio:main` | Interactive web interface for TTS |
| `f5-tts_finetune-cli` | `f5_tts.train.finetune_cli:main` | Model fine-tuning via command line |
| `f5-tts_finetune-gradio` | `f5_tts.train.finetune_gradio:main` | Web interface for fine-tuning configuration |

### Additional Interface Components

The system also provides:

- `socket_server.py`: Real-time streaming TTS server
- `speech_edit.py`: Speech editing capabilities
- `F5TTS` class in `api.py`: Core Python API for programmatic access

Sources: [pyproject.toml:60-64](), [src/f5_tts/infer/README.md:29-62](), [src/f5_tts/train/README.md:56-58]()

## Core Components Architecture

### Model Implementation Layer

The core model components are implemented in specific files with well-defined classes and functions:

```mermaid
graph TD
    subgraph "model/ Directory"
        CFM["cfm.py"]
        Dataset["dataset.py"]
        Modules["modules.py"]
        Backbones["backbones/"]
    end
    
    subgraph "CFM Classes (cfm.py)"
        CFMTrainer["CFMTrainer"]
        CFMInfer["CFMInfer"]
        ConditionalFlowMatcher["ConditionalFlowMatcher"]
    end
    
    subgraph "Dataset Classes (dataset.py)"
        HFDataset["HFDataset"]
        CustomDataset["CustomDataset"]
        DynamicBatchSampler["DynamicBatchSampler"]
    end
    
    subgraph "Model Modules (modules.py)"
        MelSpec["MelSpec"]
        TextEncoder["TextEncoder"]
        ModelUtils["Model utility functions"]
    end
    
    subgraph "Backbone Architectures (backbones/)"
        DiT["DiT (Diffusion Transformer)"]
        MMDiT["MMDiT (Multi-Modal DiT)"]
        UNetT["UNetT (Flat-UNet)"]
    end
    
    CFM --> CFMTrainer
    CFM --> CFMInfer
    CFM --> ConditionalFlowMatcher
    
    Dataset --> HFDataset
    Dataset --> CustomDataset
    Dataset --> DynamicBatchSampler
    
    Modules --> MelSpec
    Modules --> TextEncoder
    Modules --> ModelUtils
    
    Backbones --> DiT
    Backbones --> MMDiT
    Backbones --> UNetT
    
    CFMTrainer --> DiT
    CFMTrainer --> MMDiT
    CFMTrainer --> UNetT
    CFMInfer --> DiT
    CFMInfer --> MMDiT
    CFMInfer --> UNetT
```

### Inference System Architecture

The inference system connects user interfaces to the core model implementations:

```mermaid
graph TD
    subgraph "User Interfaces"
        infer_cli["infer_cli.py"]
        infer_gradio["infer_gradio.py"]
        socket_server["socket_server.py"]
        speech_edit["speech_edit.py"]
    end
    
    subgraph "Core API"
        F5TTS_API["F5TTS class (api.py)"]
        load_model["load_model()"]
        infer_process["infer_process()"]
    end
    
    subgraph "Model Components"
        CFMInfer_class["CFMInfer"]
        DiT_backbone["DiT backbone"]
        UNetT_backbone["UNetT backbone"]
        vocoder["Vocoder (Vocos/BigVGAN)"]
    end
    
    subgraph "Configuration"
        TOML_configs["TOML configuration files"]
        examples_dir["examples/ directory"]
    end
    
    infer_cli --> F5TTS_API
    infer_gradio --> F5TTS_API
    socket_server --> F5TTS_API
    speech_edit --> F5TTS_API
    
    F5TTS_API --> load_model
    F5TTS_API --> infer_process
    
    load_model --> CFMInfer_class
    infer_process --> CFMInfer_class
    
    CFMInfer_class --> DiT_backbone
    CFMInfer_class --> UNetT_backbone
    CFMInfer_class --> vocoder
    
    TOML_configs --> infer_cli
    examples_dir --> TOML_configs
```

### Model Architecture Variants

The system supports two main model architectures implemented as separate backbone classes:

| Architecture | Implementation | Primary Use Case |
|-------------|----------------|------------------|
| **F5-TTS** | `DiT` (Diffusion Transformer) | Faster training and inference with ConvNeXt V2 |
| **E2-TTS** | `UNetT` (Flat-UNet Transformer) | Reproduction of the original E2-TTS paper |

Both architectures use the same `CFMInfer` class for inference but different backbone implementations in the `backbones/` directory.

Sources: [README.md:12-16](), [src/f5_tts/infer/README.md:1-155]()

## Inference System

The inference system is designed to support multiple interfaces and usage patterns:

```mermaid
flowchart LR
    subgraph "Inference System"
        F5TTS_API["F5TTS API Class"]
        
        subgraph "Interfaces"
            InferCLI["infer_cli.py"]
            InferGradio["infer_gradio.py"]
            SocketServer["socket_server.py"]
        end
        
        subgraph "Features"
            BasicTTS["Basic TTS"]
            ChunkInfer["Chunk Inference"]
            MultiStyle["Multi-Style Generation"]
            VoiceChat["Voice Chat (with LLM)"]
            SpeechEdit["Speech Editing"]
        end
        
        subgraph "Configuration"
            TOMLConfig["TOML Files"]
            Examples["examples/"]
        end
    end
    
    InferCLI --> F5TTS_API
    InferGradio --> F5TTS_API
    SocketServer --> F5TTS_API
    
    F5TTS_API --> BasicTTS
    F5TTS_API --> ChunkInfer
    F5TTS_API --> MultiStyle
    F5TTS_API --> VoiceChat
    F5TTS_API --> SpeechEdit
    
    TOMLConfig --> InferCLI
    Examples --> TOMLConfig
```

Key inference features include:

- **Basic TTS**: Convert text to speech using a reference voice
- **Chunk Inference**: Process long text by automatically breaking it into chunks
- **Multi-Style Generation**: Use different voices for different parts of the text
- **Voice Chat**: Integration with LLMs for interactive voice conversations
- **Speech Editing**: Edit existing speech audio by modifying text

The inference system is configured through TOML files, with examples provided in the repository.

Sources: [src/f5_tts/infer/README.md:8-155]()

## Training and Fine-tuning System

### Training Pipeline Components

The training system is built around specific scripts and classes that handle the complete training workflow:

```mermaid
graph TD
    subgraph "Core Training Files"
        train_py["train.py"]
        finetune_cli["finetune_cli.py"]
        finetune_gradio["finetune_gradio.py"]
        trainer_class["Trainer class"]
    end
    
    subgraph "Dataset Preparation Scripts"
        prepare_emilia["prepare_emilia.py"]
        prepare_wenetspeech["prepare_wenetspeech4tts.py"]
        prepare_libritts["prepare_libritts.py"]
        prepare_ljspeech["prepare_ljspeech.py"]
        prepare_csv["prepare_csv_wavs.py"]
    end
    
    subgraph "Generated Dataset Files"
        raw_arrow["raw.arrow"]
        duration_json["duration.json"]
        vocab_txt["vocab.txt"]
    end
    
    subgraph "Configuration System"
        yaml_configs["YAML configs (configs/)"]
        accelerate_config["accelerate config"]
        hydra_config["Hydra configuration"]
    end
    
    subgraph "Training Infrastructure"
        accelerate_launch["accelerate launch"]
        wandb_logging["W&B logging"]
        tensorboard_logging["TensorBoard logging"]
        ema_weights["EMA weights"]
    end
    
    prepare_emilia --> raw_arrow
    prepare_wenetspeech --> raw_arrow
    prepare_libritts --> raw_arrow
    prepare_ljspeech --> raw_arrow
    prepare_csv --> raw_arrow
    
    prepare_emilia --> duration_json
    prepare_emilia --> vocab_txt
    
    raw_arrow --> train_py
    duration_json --> train_py
    vocab_txt --> train_py
    
    yaml_configs --> train_py
    accelerate_config --> accelerate_launch
    hydra_config --> train_py
    
    accelerate_launch --> train_py
    train_py --> trainer_class
    
    trainer_class --> wandb_logging
    trainer_class --> tensorboard_logging
    trainer_class --> ema_weights
    
    finetune_cli --> trainer_class
    finetune_gradio --> finetune_cli
```

### Dataset Preparation Scripts

Each dataset preparation script generates standardized output files:

| Script | Dataset | Output Files |
|--------|---------|-------------|
| `prepare_emilia.py` | Emilia multilingual dataset | `raw.arrow`, `duration.json`, `vocab.txt` |
| `prepare_wenetspeech4tts.py` | WenetSpeech4TTS | `raw.arrow`, `duration.json`, `vocab.txt` |
| `prepare_libritts.py` | LibriTTS English dataset | `raw.arrow`, `duration.json`, `vocab.txt` |
| `prepare_ljspeech.py` | LJSpeech single-speaker | `raw.arrow`, `duration.json`, `vocab.txt` |
| `prepare_csv_wavs.py` | Custom CSV metadata | `raw.arrow`, `duration.json`, `vocab.txt` |

### Training Configuration

The training system uses multiple configuration layers:

- **YAML Configuration**: Model architecture and training hyperparameters in `configs/`
- **Accelerate Configuration**: Distributed training setup via `accelerate config`
- **Hydra Configuration**: Dynamic configuration management with command-line overrides

### Training Execution

Training is launched using Hugging Face Accelerate:

```bash
accelerate launch src/f5_tts/train/train.py --config-name F5TTS_v1_Base.yaml
```

The `Trainer` class handles:
- Model initialization and EMA weights
- Loss computation and optimization
- Checkpoint saving and loading
- Logging integration (W&B, TensorBoard)

Sources: [src/f5_tts/train/README.md:1-93](), [src/f5_tts/train/datasets/prepare_ljspeech.py:1-68](), [src/f5_tts/train/datasets/prepare_libritts.py:1-95]()

## Deployment System

### Production Deployment Architecture

The deployment system provides multiple production-ready options with specific components and performance optimizations:

```mermaid
graph TD
    subgraph "Runtime Components"
        runtime_dir["runtime/"]
        triton_trtllm["triton_trtllm/"]
        docker_files["Docker files"]
        compose_yaml["docker-compose.yaml"]
    end
    
    subgraph "Deployment Methods"
        docker_build["docker build -t f5tts:v1"]
        docker_run["docker container run"]
        ghcr_image["ghcr.io/swivid/f5-tts:main"]
    end
    
    subgraph "Service Interfaces"
        gradio_server["f5-tts_infer-gradio --host 0.0.0.0"]
        socket_server["socket_server.py"]
        triton_server["Triton Inference Server"]
    end
    
    subgraph "Optimization Stack"
        pytorch_model["PyTorch Model (.safetensors)"]
        tensorrt_llm["TensorRT-LLM Engine"]
        triton_backend["Triton Backend"]
        gpu_optimization["GPU Optimization"]
    end
    
    runtime_dir --> triton_trtllm
    triton_trtllm --> triton_server
    
    docker_files --> docker_build
    docker_files --> docker_run
    docker_files --> ghcr_image
    
    compose_yaml --> docker_run
    
    docker_run --> gradio_server
    docker_run --> socket_server
    docker_run --> triton_server
    
    pytorch_model --> tensorrt_llm
    tensorrt_llm --> triton_backend
    triton_backend --> triton_server
    triton_server --> gpu_optimization
```

### Performance Benchmarks

The deployment system includes specific performance optimizations with measured results:

| Configuration | Concurrency | Avg Latency | RTF | Mode |
|---------------|-------------|-------------|-----|------|
| F5-TTS Base (Vocos) | 2 | 253 ms | 0.0394 | Client-Server |
| F5-TTS Base (Vocos) | 1 (Batch) | - | 0.0402 | Offline TRT-LLM |
| F5-TTS Base (Vocos) | 1 (Batch) | - | 0.1467 | Offline PyTorch |

### Docker Deployment Options

The system provides multiple Docker deployment methods:

1. **Build from Source**: `docker build -t f5tts:v1 .`
2. **GitHub Container Registry**: `ghcr.io/swivid/f5-tts:main`
3. **Docker Compose**: Multi-service deployment with GPU support

### TensorRT-LLM Integration

The `runtime/triton_trtllm/` directory contains:
- Model conversion scripts for TensorRT-LLM optimization
- Triton model configuration files
- Client libraries for HTTP and gRPC access
- Performance benchmarking tools

Sources: [README.md:98-123]()

## Dependencies and Requirements

F5-TTS has a comprehensive set of dependencies to support its features:

| Category | Dependencies |
|----------|--------------|
| Core | PyTorch, TorchAudio, Accelerate, TorchDiffEq, Vocos, X-Transformers |
| UI | Gradio, Click |
| Text Processing | Jieba, Pypinyin |
| Optional | Evaluation tools (faster-whisper, FunASR) |
| Logging | Weights & Biases |

The project supports different hardware platforms through appropriate PyTorch versions:
- NVIDIA GPUs (CUDA)
- AMD GPUs (ROCm)
- Intel GPUs (XPU)
- Apple Silicon

Sources: [pyproject.toml:16-44](), [README.md:24-79]()

## Configuration System

F5-TTS uses different configuration formats for different components:

| Component | Format | Purpose |
|-----------|--------|---------|
| Inference | TOML | Configure inference parameters, reference audio, multi-style generation |
| Training | YAML | Configure model architecture, training hyperparameters, dataset paths |
| Distributed Training | YAML | Accelerate configuration for multi-GPU training |

Example configuration files are provided in the repository to help users get started quickly.

Sources: [src/f5_tts/infer/README.md:87-130](), [src/f5_tts/train/README.md:35-47]()

---

# Page: Core Model Architecture

# Core Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/f5_tts/model/backbones/dit.py](src/f5_tts/model/backbones/dit.py)
- [src/f5_tts/model/backbones/mmdit.py](src/f5_tts/model/backbones/mmdit.py)
- [src/f5_tts/model/backbones/unett.py](src/f5_tts/model/backbones/unett.py)
- [src/f5_tts/model/cfm.py](src/f5_tts/model/cfm.py)
- [src/f5_tts/model/utils.py](src/f5_tts/model/utils.py)

</details>



This document explains the fundamental architecture of the F5-TTS and E2-TTS models, focusing on the core components, data flow, and key technical features. For details about the Flow Matching approach specifically, see [Flow Matching Approach](#2.1). For vocoder integration, see [Vocoder Integration](#2.2).

## Model Overview

F5-TTS implements a text-to-speech synthesis system using Conditional Flow Matching (CFM) as its core generation technique. The architecture centers around the `CFM` class in [src/f5_tts/model/cfm.py:33-303](), which wraps different transformer backbone architectures to generate mel spectrograms from text input.

Three transformer backbone variants are implemented:

| Backbone | Class | File | Architecture Type |
|----------|-------|------|-------------------|
| **F5-TTS** | `DiT` | `dit.py` | Diffusion Transformer with ConvNeXt V2 blocks |
| **F5-TTS Multi-Modal** | `MMDiT` | `mmdit.py` | Multi-Modal Diffusion Transformer |
| **E2-TTS** | `UNetT` | `unett.py` | Flat-UNet Transformer with skip connections |

Sources: [src/f5_tts/model/cfm.py:33-76](), [src/f5_tts/model/backbones/dit.py:102-260](), [src/f5_tts/model/backbones/mmdit.py:84-213](), [src/f5_tts/model/backbones/unett.py:106-274]()

## Core Architecture Components

### CFM Model Wrapper and Transformer Backbones

```mermaid
flowchart TB
    subgraph "CFM Model Wrapper"
        CFM["CFM<br>(cfm.py:33-303)"]
        CFMsample["CFM.sample()<br>Inference method"]
        CFMforward["CFM.forward()<br>Training method"]
        MelSpec["MelSpec<br>Audio preprocessing"]
    end
    
    subgraph "Transformer Backbones"
        DiT["DiT<br>(dit.py:102-260)"]
        MMDiT["MMDiT<br>(mmdit.py:84-213)"]
        UNetT["UNetT<br>(unett.py:106-274)"]
    end
    
    subgraph "Embedding Layers"
        DiTTextEmbed["dit.TextEmbedding<br>(dit.py:31-79)"]
        DiTInputEmbed["dit.InputEmbedding<br>(dit.py:84-97)"]
        MMDiTTextEmbed["mmdit.TextEmbedding<br>(mmdit.py:29-61)"]
        MMDiTAudioEmbed["mmdit.AudioEmbedding<br>(mmdit.py:66-79)"]
        UNetTTextEmbed["unett.TextEmbedding<br>(unett.py:35-83)"]
        UNetTInputEmbed["unett.InputEmbedding<br>(unett.py:88-101)"]
    end
    
    CFM --> DiT
    CFM --> MMDiT
    CFM --> UNetT
    CFM --> MelSpec
    
    DiT --> DiTTextEmbed
    DiT --> DiTInputEmbed
    MMDiT --> MMDiTTextEmbed
    MMDiT --> MMDiTAudioEmbed
    UNetT --> UNetTTextEmbed
    UNetT --> UNetTInputEmbed
```

### Transformer Block Components

```mermaid
flowchart TB
    subgraph "DiT Architecture Components"
        DiTBlock["DiTBlock<br>Diffusion transformer block"]
        DiTTime["TimestepEmbedding<br>Time conditioning"]
        DiTRope["RotaryEmbedding<br>Positional encoding"]
        DiTNorm["AdaLayerNorm_Final<br>Adaptive normalization"]
    end
    
    subgraph "MMDiT Architecture Components"
        MMDiTBlock["MMDiTBlock<br>Multi-modal block"]
        MMDiTTime["TimestepEmbedding<br>Time conditioning"]
        MMDiTRope["RotaryEmbedding<br>Positional encoding"]
        MMDiTNorm["AdaLayerNorm_Final<br>Adaptive normalization"]
    end
    
    subgraph "UNetT Architecture Components"
        UNetTAttn["Attention<br>Standard attention"]
        UNetTFF["FeedForward<br>Feed-forward network"]
        UNetTTime["TimestepEmbedding<br>Time conditioning"]
        UNetTRope["RotaryEmbedding<br>Positional encoding"]
        UNetTNorm["RMSNorm<br>Root mean square norm"]
    end
    
    subgraph "Shared Utilities"
        ConvNeXtV2["ConvNeXtV2Block<br>Feature extraction"]
        ConvPosEmbed["ConvPositionEmbedding<br>Convolutional positional encoding"]
    end
    
    DiTBlock --> DiTTime
    DiTBlock --> DiTRope
    DiTBlock --> DiTNorm
    DiTBlock --> ConvNeXtV2
    DiTBlock --> ConvPosEmbed
    
    MMDiTBlock --> MMDiTTime
    MMDiTBlock --> MMDiTRope
    MMDiTBlock --> MMDiTNorm
    
    UNetTAttn --> UNetTTime
    UNetTAttn --> UNetTRope
    UNetTAttn --> UNetTNorm
    UNetTFF --> UNetTNorm
```

Sources: [src/f5_tts/model/cfm.py:33-76](), [src/f5_tts/model/backbones/dit.py:102-164](), [src/f5_tts/model/backbones/mmdit.py:84-143](), [src/f5_tts/model/backbones/unett.py:106-179]()

### 1. Conditional Flow Matching (CFM)

The `CFM` class in [src/f5_tts/model/cfm.py:33-303]() serves as the main model wrapper, implementing the conditional flow matching algorithm. It manages both training and inference processes through two primary methods:

#### Key Methods

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `CFM.forward()` | Training | Flow matching loss computation, random masking, classifier-free guidance |
| `CFM.sample()` | Inference | ODE sampling, classifier-free guidance, vocoder integration |

#### Core Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `transformer` | `nn.Module` | Required | Backbone transformer (DiT, MMDiT, or UNetT) |
| `sigma` | `float` | `0.0` | Noise level for conditioning |
| `audio_drop_prob` | `float` | `0.3` | Probability of dropping audio conditioning during training |
| `cond_drop_prob` | `float` | `0.2` | Probability of dropping all conditioning during training |
| `frac_lengths_mask` | `tuple` | `(0.7, 1.0)` | Fraction of sequence to mask for training |
| `odeint_kwargs` | `dict` | `{"method": "euler"}` | ODE solver configuration |

#### Training Flow Implementation

The `CFM.forward()` method implements the training process:

1. **Input Processing**: Converts raw audio to mel spectrograms via `self.mel_spec()`
2. **Random Masking**: Generates random span masks using `mask_from_frac_lengths()`
3. **Flow Matching**: Computes interpolated states `φ = (1-t)*x0 + t*x1`
4. **Classifier-Free Guidance**: Randomly drops conditioning based on `audio_drop_prob` and `cond_drop_prob`
5. **Loss Computation**: MSE loss between predicted and true flow vectors

Sources: [src/f5_tts/model/cfm.py:33-76](), [src/f5_tts/model/cfm.py:230-303]()

### 2. Transformer Backbone Architectures

The model implements three distinct transformer backbone architectures, each with specific design patterns:

#### DiT (Diffusion Transformer)

The `DiT` class in [src/f5_tts/model/backbones/dit.py:102-260]() implements the F5-TTS architecture:

**Key Components:**
- `TextEmbedding`: Processes text input with optional ConvNeXt V2 blocks
- `InputEmbedding`: Combines noised audio, conditioning audio, and text embeddings
- `DiTBlock`: Transformer blocks with adaptive layer normalization
- `RotaryEmbedding`: Rotary positional embeddings for sequence modeling

**Architecture Features:**
- Unified sequence processing (audio + text concatenated)
- Adaptive layer normalization conditioned on timestep
- Optional long skip connections via `long_skip_connection`
- Checkpoint activation support for memory efficiency

#### MMDiT (Multi-Modal Diffusion Transformer)

The `MMDiT` class in [src/f5_tts/model/backbones/mmdit.py:84-213]() implements multi-modal processing:

**Key Components:**
- `TextEmbedding`: Separate text processing with sinusoidal positional embeddings
- `AudioEmbedding`: Audio-specific embedding layer
- `MMDiTBlock`: Multi-modal transformer blocks with joint attention
- Separate rotary embeddings for audio and text sequences

**Architecture Features:**
- Separate processing streams for audio and text
- Cross-modal attention in `MMDiTBlock`
- Context-aware processing with `context_pre_only` for final layer

#### UNetT (UNet Transformer)

The `UNetT` class in [src/f5_tts/model/backbones/unett.py:106-274]() implements E2-TTS architecture:

**Key Components:**
- `TextEmbedding`: Text processing with ConvNeXt V2 blocks
- `InputEmbedding`: Input combination layer
- Standard `Attention` and `FeedForward` layers
- `RMSNorm`: Root mean square normalization

**Architecture Features:**
- U-Net style skip connections between encoder and decoder layers
- Configurable skip connection types: `"add"`, `"concat"`, or `"none"`
- Timestep embedding packed into sequence: `[t, x1, x2, ..., xn]`
- Symmetric encoder-decoder structure

Sources: [src/f5_tts/model/backbones/dit.py:102-164](), [src/f5_tts/model/backbones/mmdit.py:84-143](), [src/f5_tts/model/backbones/unett.py:106-179]()

### 3. Embedding and Processing Components

Each transformer backbone implements specialized embedding layers for input processing:

#### Text Embedding Implementations

All three backbones implement `TextEmbedding` classes with varying capabilities:

| Backbone | Text Embedding Features | Key Methods |
|----------|------------------------|-------------|
| **DiT** | ConvNeXt V2 blocks, sinusoidal positional embeddings | `forward(text, seq_len, drop_text)` |
| **MMDiT** | Sinusoidal positional embeddings, padding mask | `forward(text, drop_text)` |
| **UNetT** | ConvNeXt V2 blocks, sinusoidal positional embeddings | `forward(text, seq_len, drop_text)` |

#### Input Embedding Implementations

**DiT and UNetT InputEmbedding:**
- Combines: noised audio (`x`) + conditioning audio (`cond`) + text embeddings
- Projection: `Linear(mel_dim * 2 + text_dim, out_dim)`
- Adds convolutional positional embeddings

**MMDiT AudioEmbedding:**
- Combines: noised audio (`x`) + conditioning audio (`cond`)
- Projection: `Linear(2 * mel_dim, out_dim)`
- Separate from text processing stream

#### MelSpec Integration

The `MelSpec` component handles audio preprocessing:
- Converts raw audio waveforms to mel spectrograms
- Integrated into `CFM.__init__()` as `self.mel_spec`
- Supports different mel spectrogram backends
- Configurable parameters for mel extraction

Sources: [src/f5_tts/model/backbones/dit.py:31-97](), [src/f5_tts/model/backbones/mmdit.py:29-79](), [src/f5_tts/model/backbones/unett.py:35-101](), [src/f5_tts/model/cfm.py:55-58]()

### 4. Attention Mechanisms

The model implements sophisticated attention mechanisms:

1. **Attention**:
   - Standard multi-head attention
   - Optional rotary positional embeddings
   - QK normalization

2. **AttnProcessor and JointAttnProcessor**:
   - Process attention operations for self-attention and cross-attention
   - Integrate with PyTorch's scaled dot-product attention
   - Support for masking and positional embeddings

Sources: [src/f5_tts/model/modules.py:360-604]()

### 5. Position and Time Encoding

Several position embedding methods are utilized:

1. **SinusPositionEmbedding**:
   - Sine and cosine-based embeddings
   - Similar to those used in Transformer models

2. **ConvPositionEmbedding**:
   - Convolutional-based positional encoding
   - Uses stacked 1D convolutions

3. **TimestepEmbedding**:
   - Encodes diffusion timesteps
   - Transforms sinusoidal embeddings through MLP

Sources: [src/f5_tts/model/modules.py:149-161](), [src/f5_tts/model/modules.py:167-190](), [src/f5_tts/model/modules.py:721-731]()

## Data Flow and Processing

### Training Data Flow

```mermaid
flowchart TD
    subgraph "CFM.forward() Training Process"
        T_inp["inp: float[b n d]<br>Raw audio or mel"]
        T_text["text: int[b nt]<br>Text tokens"]
        T_lens["lens: int[b]<br>Sequence lengths"]
        
        T_inp --> T_melspec["self.mel_spec(inp)<br>Convert to mel if needed"]
        T_melspec --> T_x1["x1: Target mel spectrogram"]
        
        T_x1 --> T_x0["x0: torch.randn_like(x1)<br>Gaussian noise"]
        T_x0 --> T_time["time: torch.rand((batch,))<br>Random timestep"]
        T_time --> T_phi["φ = (1-t)*x0 + t*x1<br>Flow interpolation"]
        
        T_lens --> T_mask["mask_from_frac_lengths()<br>Random span masking"]
        T_mask --> T_cond["cond: torch.where(mask, 0, x1)<br>Masked conditioning"]
        
        T_phi --> T_transformer["self.transformer(x=φ, cond=cond, text=text, time=time)"]
        T_cond --> T_transformer
        T_text --> T_transformer
        T_transformer --> T_pred["pred: Predicted flow"]
        
        T_x1 --> T_flow["flow = x1 - x0<br>True flow"]
        T_x0 --> T_flow
        T_pred --> T_loss["F.mse_loss(pred, flow)<br>Flow matching loss"]
        T_flow --> T_loss
    end
```

### Inference Data Flow

```mermaid
flowchart TD
    subgraph "CFM.sample() Inference Process"
        I_cond["cond: float[b n d]<br>Reference audio"]
        I_text["text: int[b nt]<br>Text tokens"]
        I_duration["duration: int[b]<br>Target duration"]
        
        I_cond --> I_melspec["self.mel_spec(cond)<br>Convert to mel if needed"]
        I_melspec --> I_step_cond["step_cond: Conditioning signal"]
        
        I_duration --> I_y0["y0: torch.randn(dur, num_channels)<br>Initial noise"]
        I_y0 --> I_fn["fn(t, x): ODE function"]
        I_step_cond --> I_fn
        I_text --> I_fn
        
        I_fn --> I_transformer["self.transformer(x=x, cond=step_cond, text=text, time=t)"]
        I_transformer --> I_pred["pred: Flow prediction"]
        
        I_pred --> I_ode["odeint(fn, y0, t, **odeint_kwargs)<br>ODE solver"]
        I_ode --> I_trajectory["trajectory: Sampling trajectory"]
        I_trajectory --> I_sampled["sampled = trajectory[-1]<br>Final sample"]
        
        I_sampled --> I_out["out: torch.where(cond_mask, cond, sampled)<br>Combine with conditioning"]
        I_out --> I_vocoder["vocoder(out)<br>Optional vocoder"]
        I_vocoder --> I_audio["Generated audio"]
    end
```

### Transformer Forward Pass

```mermaid
flowchart TD
    subgraph "Transformer Backbone Processing"
        TF_x["x: Noised audio"]
        TF_cond["cond: Conditioning audio"]
        TF_text["text: Text tokens"]
        TF_time["time: Timestep"]
        
        TF_time --> TF_time_embed["TimestepEmbedding(time)<br>Time conditioning"]
        TF_text --> TF_text_embed["TextEmbedding(text)<br>Text processing"]
        TF_x --> TF_input_embed["InputEmbedding(x, cond, text_embed)<br>Input combination"]
        TF_cond --> TF_input_embed
        TF_text_embed --> TF_input_embed
        
        TF_input_embed --> TF_rope["RotaryEmbedding<br>Positional encoding"]
        TF_rope --> TF_blocks["Transformer Blocks<br>(DiTBlock/MMDiTBlock/Attention+FF)"]
        TF_time_embed --> TF_blocks
        
        TF_blocks --> TF_norm["Final Normalization<br>(AdaLayerNorm/RMSNorm)"]
        TF_norm --> TF_proj["Linear Projection<br>proj_out(x)"]
        TF_proj --> TF_output["output: Predicted flow"]
    end
```

Sources: [src/f5_tts/model/cfm.py:82-229](), [src/f5_tts/model/cfm.py:230-303](), [src/f5_tts/model/backbones/dit.py:214-259](), [src/f5_tts/model/backbones/mmdit.py:171-212](), [src/f5_tts/model/backbones/unett.py:210-273]()

### Training Implementation Details

#### Flow Matching Algorithm

The `CFM.forward()` method implements the flow matching training algorithm:

1. **Input Preprocessing** [src/f5_tts/model/cfm.py:238-252]():
   ```python
   # Convert raw audio to mel if needed
   if inp.ndim == 2:
       inp = self.mel_spec(inp)
       inp = inp.permute(0, 2, 1)
   
   # Handle text tokenization
   if isinstance(text, list):
       text = list_str_to_idx(text, self.vocab_char_map)
   ```

2. **Random Span Masking** [src/f5_tts/model/cfm.py:260-266]():
   ```python
   # Generate random span masks for infilling
   frac_lengths = torch.zeros((batch,)).uniform_(*self.frac_lengths_mask)
   rand_span_mask = mask_from_frac_lengths(lens, frac_lengths)
   ```

3. **Flow Interpolation** [src/f5_tts/model/cfm.py:267-283]():
   ```python
   # x1 is target mel, x0 is noise
   x1 = inp
   x0 = torch.randn_like(x1)
   time = torch.rand((batch,))
   
   # Interpolate: φ = (1-t)*x0 + t*x1
   t = time.unsqueeze(-1).unsqueeze(-1)
   φ = (1 - t) * x0 + t * x1
   flow = x1 - x0
   ```

4. **Classifier-Free Guidance Training** [src/f5_tts/model/cfm.py:285-291]():
   ```python
   drop_audio_cond = random() < self.audio_drop_prob
   if random() < self.cond_drop_prob:
       drop_audio_cond = True
       drop_text = True
   ```

Sources: [src/f5_tts/model/cfm.py:230-303]()

### Inference Implementation Details

#### ODE Sampling Process

The `CFM.sample()` method implements neural ODE sampling for generation:

1. **Input Preparation** [src/f5_tts/model/cfm.py:102-152]():
   ```python
   # Convert conditioning audio to mel if needed
   if cond.ndim == 2:
       cond = self.mel_spec(cond)
       cond = cond.permute(0, 2, 1)
   
   # Set up duration and padding
   duration = torch.maximum(
       torch.maximum((text != -1).sum(dim=-1), lens) + 1, duration
   )
   cond = F.pad(cond, (0, 0, 0, max_duration - cond_seq_len), value=0.0)
   ```

2. **ODE Function Definition** [src/f5_tts/model/cfm.py:161-190]():
   ```python
   def fn(t, x):
       # Conditional and unconditional predictions for CFG
       if cfg_strength < 1e-5:
           return self.transformer(x=x, cond=step_cond, text=text, time=t)
       else:
           pred_cfg = self.transformer(x=x, cond=step_cond, text=text, time=t, cfg_infer=True)
           pred, null_pred = torch.chunk(pred_cfg, 2, dim=0)
           return pred + (pred - null_pred) * cfg_strength
   ```

3. **Initial Noise Generation** [src/f5_tts/model/cfm.py:195-200]():
   ```python
   # Generate initial noise for each sequence
   y0 = []
   for dur in duration:
       y0.append(torch.randn(dur, self.num_channels))
   y0 = pad_sequence(y0, padding_value=0, batch_first=True)
   ```

4. **ODE Integration** [src/f5_tts/model/cfm.py:210-228]():
   ```python
   # Solve ODE using torchdiffeq
   if use_epss:
       t = get_epss_timesteps(steps, device=self.device)
   else:
       t = torch.linspace(0, 1, steps + 1)
   
   trajectory = odeint(fn, y0, t, **self.odeint_kwargs)
   sampled = trajectory[-1]
   ```

#### Advanced Sampling Features

- **Empirically Pruned Step Sampling (EPSS)**: Uses predefined timesteps for efficient sampling
- **Sway Sampling**: Applies cosine-based timestep adjustment for improved quality
- **Classifier-Free Guidance**: Combines conditional and unconditional predictions
- **Audio Editing**: Supports mask-based audio editing through `edit_mask` parameter

Sources: [src/f5_tts/model/cfm.py:82-229](), [src/f5_tts/model/utils.py:207-221]()

## Text Processing and Tokenization

The model supports multiple text tokenization methods through utility functions in [src/f5_tts/model/utils.py]():

### Tokenization Methods

| Method | Function | Vocabulary Size | Use Case |
|--------|----------|-----------------|----------|
| **Byte** | `list_str_to_tensor()` | 256 | Universal language support |
| **Character** | `list_str_to_idx()` | Variable | Custom vocabulary files |
| **Pinyin** | `convert_char_to_pinyin()` | Variable | Chinese text processing |

### Implementation Details

#### Byte Tokenization
```python
# UTF-8 byte-level encoding
def list_str_to_tensor(text: list[str], padding_value=-1):
    list_tensors = [torch.tensor([*bytes(t, "UTF-8")]) for t in text]
    return pad_sequence(list_tensors, padding_value=padding_value, batch_first=True)
```

#### Character Tokenization
```python
# Character-level encoding with vocabulary mapping
def list_str_to_idx(text: list[str], vocab_char_map: dict[str, int], padding_value=-1):
    list_idx_tensors = [torch.tensor([vocab_char_map.get(c, 0) for c in t]) for t in text]
    return pad_sequence(list_idx_tensors, padding_value=padding_value, batch_first=True)
```

#### Pinyin Processing
The `convert_char_to_pinyin()` function handles Chinese text conversion:
- Uses `jieba` for text segmentation
- Converts Chinese characters to pinyin with tone marks
- Handles mixed Chinese/English text
- Supports polyphone disambiguation

### Integration with CFM

The CFM model handles text processing in both training and inference:

```python
# In CFM.forward() and CFM.sample()
if isinstance(text, list):
    if exists(self.vocab_char_map):
        text = list_str_to_idx(text, self.vocab_char_map).to(device)
    else:
        text = list_str_to_tensor(text).to(device)
```

Sources: [src/f5_tts/model/utils.py:90-105](), [src/f5_tts/model/utils.py:110-141](), [src/f5_tts/model/utils.py:146-188](), [src/f5_tts/model/cfm.py:118-123](), [src/f5_tts/model/cfm.py:247-252]()

## Key Implementation Features

### ODE Sampling Configuration

The model uses `torchdiffeq` for numerical ODE solving during inference. The solver configuration is specified in `CFM.__init__()`:

```python
# Default ODE solver configuration
odeint_kwargs: dict = dict(
    method="euler"  # Default solver method
    # Optional parameters:
    # atol = 1e-5,    # Absolute tolerance
    # rtol = 1e-5,    # Relative tolerance
)
```

#### Available Solver Methods
- `"euler"`: Euler's method (default, fastest)
- `"midpoint"`: Midpoint method (more accurate)
- `"rk4"`: 4th-order Runge-Kutta
- `"adaptive_heun"`: Adaptive Heun's method
- Other methods available through `torchdiffeq`

#### Empirically Pruned Step Sampling (EPSS)

The `get_epss_timesteps()` function provides optimized timestep schedules for efficient sampling:

```python
# Predefined timesteps for different step counts
predefined_timesteps = {
    5: [0, 2, 4, 8, 16, 32],
    10: [0, 2, 4, 6, 8, 12, 16, 20, 24, 28, 32],
    16: [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 16, 20, 24, 28, 32],
}
```

Sources: [src/f5_tts/model/cfm.py:37-43](), [src/f5_tts/model/cfm.py:217-218](), [src/f5_tts/model/utils.py:207-221]()

### Classifier-Free Guidance Implementation

The model implements classifier-free guidance (CFG) for both training and inference to improve generation quality and controllability.

#### Training CFG
During training, the model randomly drops conditioning to learn unconditional generation:

```python
# In CFM.forward()
drop_audio_cond = random() < self.audio_drop_prob  # Default: 0.3
if random() < self.cond_drop_prob:                 # Default: 0.2
    drop_audio_cond = True
    drop_text = True
else:
    drop_text = False
```

#### Inference CFG
During inference, the model combines conditional and unconditional predictions:

```python
# In CFM.sample() ODE function
if cfg_strength < 1e-5:
    # No CFG, use only conditional prediction
    pred = self.transformer(x=x, cond=step_cond, text=text, time=t)
else:
    # CFG: combine conditional and unconditional predictions
    pred_cfg = self.transformer(x=x, cond=step_cond, text=text, time=t, cfg_infer=True)
    pred, null_pred = torch.chunk(pred_cfg, 2, dim=0)
    return pred + (pred - null_pred) * cfg_strength
```

#### CFG in Transformer Backbones
All transformer backbones support CFG through the `cfg_infer` parameter:

- **DiT**: Packs conditional and unconditional inputs: `torch.cat((x_cond, x_uncond), dim=0)`
- **MMDiT**: Handles separate audio and text conditioning
- **UNetT**: Similar to DiT with U-Net specific processing

Sources: [src/f5_tts/model/cfm.py:60-62](), [src/f5_tts/model/cfm.py:166-190](), [src/f5_tts/model/cfm.py:285-291](), [src/f5_tts/model/backbones/dit.py:232-237](), [src/f5_tts/model/backbones/mmdit.py:189-195](), [src/f5_tts/model/backbones/unett.py:228-233]()

### Model Caching and Optimization

The transformer backbones implement caching mechanisms to optimize inference performance:

#### Text Embedding Caching
All backbones cache text embeddings during inference to avoid recomputation:

```python
# In DiT/MMDiT/UNetT.get_input_embed()
if cache:
    if drop_text:
        if self.text_uncond is None:
            self.text_uncond = self.text_embed(text, seq_len, drop_text=True)
        text_embed = self.text_uncond
    else:
        if self.text_cond is None:
            self.text_cond = self.text_embed(text, seq_len, drop_text=False)
        text_embed = self.text_cond
```

#### Cache Management
- `clear_cache()`: Resets cached embeddings between different inference runs
- Separate caches for conditional (`text_cond`) and unconditional (`text_uncond`) embeddings
- Memory-efficient inference for repeated generation with same text

#### Checkpoint Activation Support
The DiT backbone supports gradient checkpointing for memory-efficient training:

```python
# In DiT.__init__()
self.checkpoint_activations = checkpoint_activations

# In DiT.forward()
if self.checkpoint_activations:
    x = torch.utils.checkpoint.checkpoint(
        self.ckpt_wrapper(block), x, t, mask, rope, use_reentrant=False
    )
```

Sources: [src/f5_tts/model/backbones/dit.py:195-213](), [src/f5_tts/model/backbones/mmdit.py:153-169](), [src/f5_tts/model/backbones/unett.py:191-208](), [src/f5_tts/model/backbones/dit.py:247-250]()

## Model Configuration Parameters

### CFM Model Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `transformer` | `nn.Module` | Required | Backbone transformer (DiT/MMDiT/UNetT) |
| `sigma` | `float` | `0.0` | Noise level for conditioning |
| `odeint_kwargs` | `dict` | `{"method": "euler"}` | ODE solver configuration |
| `audio_drop_prob` | `float` | `0.3` | CFG audio conditioning drop probability |
| `cond_drop_prob` | `float` | `0.2` | CFG total conditioning drop probability |
| `num_channels` | `int` | `None` | Number of mel channels (auto-detected) |
| `mel_spec_module` | `nn.Module` | `None` | Custom mel spectrogram module |
| `mel_spec_kwargs` | `dict` | `{}` | Mel spectrogram configuration |
| `frac_lengths_mask` | `tuple` | `(0.7, 1.0)` | Training mask fraction range |
| `vocab_char_map` | `dict` | `None` | Character-to-index mapping |

### Transformer Backbone Parameters

#### Common Parameters (DiT/MMDiT/UNetT)

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dim` | `int` | Required | Model dimension |
| `depth` | `int` | `8` | Number of transformer layers |
| `heads` | `int` | `8` | Number of attention heads |
| `dim_head` | `int` | `64` | Dimension per attention head |
| `dropout` | `float` | `0.1` | Dropout rate |
| `ff_mult` | `int` | `4` | Feed-forward expansion factor |
| `mel_dim` | `int` | `100` | Mel spectrogram dimension |
| `text_num_embeds` | `int` | `256` | Text vocabulary size |
| `text_dim` | `int` | `None` | Text embedding dimension |
| `text_mask_padding` | `bool` | `True` | Mask padding tokens |
| `qk_norm` | `bool` | `None` | Query-key normalization |

#### Backbone-Specific Parameters

**DiT Additional Parameters:**
- `conv_layers`: Number of ConvNeXt V2 layers for text processing
- `pe_attn_head`: Positional encoding attention heads
- `attn_backend`: Attention implementation (`"torch"` or `"flash_attn"`)
- `attn_mask_enabled`: Enable attention masking
- `long_skip_connection`: Add long skip connections
- `checkpoint_activations`: Enable gradient checkpointing

**UNetT Additional Parameters:**
- `skip_connect_type`: Skip connection type (`"add"`, `"concat"`, `"none"`)

Sources: [src/f5_tts/model/cfm.py:33-76](), [src/f5_tts/model/backbones/dit.py:103-123](), [src/f5_tts/model/backbones/mmdit.py:85-98](), [src/f5_tts/model/backbones/unett.py:107-124]()

## Relation to Other System Components

The Core Model Architecture interfaces with other system components:

1. **Training System**:
   - Provides the model structure for training pipelines
   - Loads and saves model checkpoints

2. **Inference System**:
   - Provides the generation capabilities
   - Interfaces with CLI, web UI, and API components

3. **Vocoder Integration**:
   - Connects with Vocos and BigVGAN vocoders
   - Converts model outputs (mel spectrograms) to audio

For details about these connections, see the respective wiki pages.

---

# Page: Flow Matching Approach

# Flow Matching Approach

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/f5_tts/model/cfm.py](src/f5_tts/model/cfm.py)
- [src/f5_tts/model/utils.py](src/f5_tts/model/utils.py)

</details>



This document details the Continuous Flow Matching (CFM) technique used in F5-TTS, explaining the core principles behind this generative model approach and how it differs from traditional TTS methods. For information about vocoder integration with this approach, see [Vocoder Integration](#2.2).

## Overview of Flow Matching

Flow Matching is a generative modeling technique that defines a continuous transformation (flow) from a simple distribution (typically Gaussian noise) to a target distribution (mel spectrograms for speech). Unlike diffusion models that gradually add or remove noise, flow matching directly learns the vector field that guides this transformation.

```mermaid
flowchart LR
    subgraph "Flow Matching Process"
        A["Gaussian Noise\n(x₀)"] --> |"ODE Solver (Euler/Midpoint)"| B["Generated Mel\nSpectrogram (x₁)"]
        C["Vector Field\n(Transformer)"] -. "Guides Flow Direction" .-> B
        D["Time Step (t)"] --> C
        E["Conditioning\n(Text + Audio)"] --> C
    end
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
```

Sources: [src/f5_tts/model/cfm.py:33-303]()

## Comparison with Other TTS Approaches

F5-TTS uses flow matching as an alternative to more traditional TTS approaches, offering several advantages:

| Approach | Description | Pros | Cons |
|----------|-------------|------|------|
| **Flow Matching** | Learns continuous vector field between distributions | One-step generation, flexible sampling | Requires ODE solver |
| **Autoregressive** | Generates output sequentially | Simple training | Slow inference (sequential) |
| **Diffusion** | Gradually denoises signal | High quality | Many sampling steps |
| **GANs** | Adversarial training | Fast inference | Training instability |

The key advantage of flow matching is finding a balance between generation quality and inference speed. By using a flow matching approach with a transformer backbone, F5-TTS achieves high-quality speech while allowing flexible sampling strategies that reduce inference steps.

## Technical Implementation

The core of the flow matching approach in F5-TTS is implemented through the `CFM` class in `cfm.py`, which orchestrates both training and inference processes.

```mermaid
classDiagram
    class CFM {
        +transformer: nn.Module
        +mel_spec: MelSpec
        +sigma: float
        +odeint_kwargs: dict
        +audio_drop_prob: float
        +cond_drop_prob: float
        +frac_lengths_mask: tuple
        +vocab_char_map: dict
        +forward(inp, text, lens, noise_scheduler)
        +sample(cond, text, duration, lens, steps, cfg_strength, sway_sampling_coef, seed, max_duration, vocoder, use_epss, no_ref_audio)
        +device: property
    }
    
    class transformer {
        +dim: int
        +forward(x, cond, text, time, mask, drop_audio_cond, drop_text, cfg_infer, cache)
        +clear_cache()
    }
    
    class MelSpec {
        +n_mel_channels: int
        +forward(wav)
    }
    
    class torchdiffeq {
        +odeint(fn, y0, t, method, atol, rtol)
    }
    
    CFM --> transformer : uses
    CFM --> MelSpec : contains
    CFM --> torchdiffeq : uses for sampling
```

Sources: [src/f5_tts/model/cfm.py:33-77]()

### Training Process

During training, the `CFM.forward()` method:

1. Converts input audio to mel spectrograms using `self.mel_spec()` if `inp.ndim == 2`
2. Generates Gaussian noise as starting point: `x0 = torch.randn_like(x1)`
3. Randomly selects time step: `time = torch.rand((batch,), dtype=dtype, device=self.device)`
4. Linearly interpolates: `φ = (1 - t) * x0 + t * x1` where `t = time.unsqueeze(-1).unsqueeze(-1)`
5. Creates random mask spans using `mask_from_frac_lengths(lens, frac_lengths)`
6. Applies conditioning: `cond = torch.where(rand_span_mask[..., None], torch.zeros_like(x1), x1)`
7. Uses transformer to predict flow direction
8. Computes MSE loss on masked regions: `loss = F.mse_loss(pred, flow, reduction="none")`

```mermaid
sequenceDiagram
    participant inp as "inp (audio/mel)"
    participant CFM as "CFM.forward()"
    participant mel_spec as "self.mel_spec()"
    participant transformer as "self.transformer()"
    participant Loss as "F.mse_loss()"
    
    inp->>CFM: "inp, text, lens"
    CFM->>mel_spec: "if inp.ndim == 2"
    mel_spec->>CFM: "mel spectrogram"
    CFM->>CFM: "x0 = torch.randn_like(x1)"
    CFM->>CFM: "time = torch.rand()"
    CFM->>CFM: "φ = (1-t)*x0 + t*x1"
    CFM->>CFM: "mask_from_frac_lengths()"
    CFM->>transformer: "φ, cond, text, time, drop_audio_cond, drop_text"
    transformer->>CFM: "pred"
    CFM->>Loss: "pred, flow=(x1-x0)"
    Loss->>CFM: "loss.mean()"
```

Sources: [src/f5_tts/model/cfm.py:230-302]()

### Inference Process

During inference, the `CFM.sample()` method:

1. Converts conditioning audio to mel spectrograms using `self.mel_spec(cond)` if `cond.ndim == 2`
2. Creates initial noise: `y0 = torch.randn(dur, self.num_channels, device=self.device)`
3. Defines ODE function `fn(t, x)` that calls `self.transformer()` 
4. Samples time steps using `get_epss_timesteps()` or `torch.linspace()`
5. Optionally applies sway sampling: `t = t + sway_sampling_coef * (torch.cos(torch.pi / 2 * t) - 1 + t)`
6. Solves ODE using `odeint(fn, y0, t, **self.odeint_kwargs)`
7. Optionally applies vocoder to convert mel to audio

```mermaid
flowchart TD
    A["y0 = torch.randn()"] --> B["self.mel_spec(cond)"]
    B --> C["fn(t, x) definition"]
    C --> D["get_epss_timesteps()"]
    D --> E{{"sway_sampling_coef\n(optional)"}}
    E --> F["odeint(fn, y0, t)"]
    F --> G["trajectory[-1]"]
    G --> H["vocoder(out)\n(optional)"]
    H --> I["Generated Audio"]
    
    subgraph "fn(t, x) ODE Function"
        J["self.transformer(x, cond, text, time)"] --> K["cfg_infer=True"]
        K --> L["pred + (pred-null_pred)*cfg_strength"]
    end
    
    C -.-> J
```

Sources: [src/f5_tts/model/cfm.py:82-228]()

## Key Components

### Empirically Pruned Step Sampling (EPSS)

F5-TTS implements Empirically Pruned Step Sampling (EPSS) to reduce the number of function evaluations during inference while maintaining quality. The `get_epss_timesteps()` function provides predefined optimal timestep sequences for different numbers of steps.

```python
def get_epss_timesteps(n, device, dtype):
    dt = 1 / 32
    predefined_timesteps = {
        5: [0, 2, 4, 8, 16, 32],
        6: [0, 2, 4, 6, 8, 16, 32],
        7: [0, 2, 4, 6, 8, 16, 24, 32],
        10: [0, 2, 4, 6, 8, 12, 16, 20, 24, 28, 32],
        12: [0, 2, 4, 6, 8, 10, 12, 14, 16, 20, 24, 28, 32],
        16: [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 16, 20, 24, 28, 32],
    }
```

The CFM model uses EPSS by default when `use_epss=True` and `t_start == 0`:
```python
if t_start == 0 and use_epss:
    t = get_epss_timesteps(steps, device=self.device, dtype=step_cond.dtype)
else:
    t = torch.linspace(t_start, 1, steps + 1, device=self.device, dtype=step_cond.dtype)
```

```mermaid
flowchart TD
    A["use_epss=True"] --> B["get_epss_timesteps(steps)"]
    C["use_epss=False"] --> D["torch.linspace(0, 1, steps+1)"]
    B --> E["Predefined optimal timesteps"]
    D --> F["Uniform timesteps"]
    E --> G["odeint(fn, y0, t)"]
    F --> G
    
    subgraph "EPSS Timestep Options"
        H["5 steps: [0,2,4,8,16,32]"]
        I["10 steps: [0,2,4,6,8,12,16,20,24,28,32]"]
        J["16 steps: [0,1,2,3,4,5,6,7,8,10,12,14,16,20,24,28,32]"]
    end
    
    B -.-> H
    B -.-> I
    B -.-> J
```

Sources: [src/f5_tts/model/utils.py:207-220](), [src/f5_tts/model/cfm.py:210-213]()

### Time Step Conditioning

Time step conditioning is crucial for flow matching as it determines where in the transformation process the model is operating. The time parameter is passed directly to the transformer during both training and inference.

In the `CFM.forward()` method, time is sampled as:
```python
time = torch.rand((batch,), dtype=dtype, device=self.device)
```

During inference in `CFM.sample()`, the time steps are either:
- Generated using `get_epss_timesteps(steps, device=self.device)` for empirically pruned sampling
- Created with `torch.linspace(t_start, 1, steps + 1)` for uniform sampling

The transformer receives this time parameter and processes it through its internal time embedding mechanisms to condition the flow prediction at each step.

```mermaid
flowchart LR
    A["time = torch.rand()"] --> B["self.transformer()"]
    C["get_epss_timesteps()"] --> D["odeint(fn, y0, t)"]
    E["torch.linspace()"] --> D
    B --> F["flow prediction"]
    D --> G["trajectory"]
    
    subgraph "Time Sampling Options"
        H["EPSS: Empirically Pruned"] 
        I["Linear: Uniform Steps"]
    end
    
    C -.-> H
    E -.-> I
```

Sources: [src/f5_tts/model/cfm.py:273-274](), [src/f5_tts/model/cfm.py:210-213](), [src/f5_tts/model/utils.py:207-220]()

### Sway Sampling

Sway Sampling is a novel time step sampling strategy in F5-TTS that improves generation quality and convergence. It modifies the linear time steps with a cosine transformation:

```python
t = t + sway_sampling_coef * (torch.cos(torch.pi / 2 * t) - 1 + t)
```

This focuses more sampling steps in regions where the transformation is most significant, increasing efficiency by spending less computation on regions where the flow is more straightforward.

The implementation in `CFM.sample()` applies sway sampling conditionally:
```python
if sway_sampling_coef is not None:
    t = t + sway_sampling_coef * (torch.cos(torch.pi / 2 * t) - 1 + t)
```

Sources: [src/f5_tts/model/cfm.py:214-215]()

### Classifier-Free Guidance

F5-TTS implements Classifier-Free Guidance (CFG) to improve generation quality:

1. During training, the model randomly drops audio and text conditioning based on `audio_drop_prob` and `cond_drop_prob`
2. During inference, the model computes both conditional and unconditional predictions when `cfg_strength > 1e-5`
3. The final prediction combines them: `pred + (pred - null_pred) * cfg_strength`

Training dropout logic in `CFM.forward()`:
```python
drop_audio_cond = random() < self.audio_drop_prob
if random() < self.cond_drop_prob:
    drop_audio_cond = True
    drop_text = True
```

Inference CFG logic in the ODE function:
```python
pred_cfg = self.transformer(x=x, cond=step_cond, text=text, time=t, mask=mask, cfg_infer=True, cache=True)
pred, null_pred = torch.chunk(pred_cfg, 2, dim=0)
return pred + (pred - null_pred) * cfg_strength
```

```mermaid
flowchart LR
    A["x, step_cond, text, time"] --> B["self.transformer(cfg_infer=True)"]
    B --> C["torch.chunk(pred_cfg, 2)"]
    C --> D["pred, null_pred"]
    D --> E["pred + (pred-null_pred)*cfg_strength"]
    
    subgraph "Training Dropout"
        F["drop_audio_cond = random() < audio_drop_prob"]
        G["drop_text = random() < cond_drop_prob"]
    end
```

Sources: [src/f5_tts/model/cfm.py:286-291](), [src/f5_tts/model/cfm.py:180-190]()

## Advantages of Flow Matching for TTS

The flow matching approach in F5-TTS offers several key advantages:

1. **Balance of Speed and Quality**: Achieves high-quality synthesis while allowing flexible sampling strategies that reduce inference time

2. **Flexible Sampling**: Supports different ODE solvers and sampling strategies (like Sway Sampling) that can trade off between quality and speed

3. **Conditional Generation**: Naturally supports conditioning on both text and reference audio for voice cloning

4. **Parallel Generation**: Unlike autoregressive models, generates the entire sequence in parallel

5. **Stable Training**: Tends to be more stable than GAN-based approaches and requires fewer sampling steps than diffusion models

The real-time factor (RTF) of F5-TTS with flow matching is approximately 0.04 (as mentioned in the benchmarks), meaning it can generate speech 25 times faster than real-time on appropriate hardware.

Sources: [README.md:112-122]()

---

# Page: Model Backbones

# Model Backbones

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/f5_tts/model/backbones/dit.py](src/f5_tts/model/backbones/dit.py)
- [src/f5_tts/model/backbones/mmdit.py](src/f5_tts/model/backbones/mmdit.py)
- [src/f5_tts/model/backbones/unett.py](src/f5_tts/model/backbones/unett.py)

</details>



This document covers the transformer architectures that serve as the computational backbones for F5-TTS models. These backbones implement the core neural network structures that process audio and text inputs during the flow matching process. For information about the flow matching methodology that these backbones support, see [Flow Matching Approach](#2.1). For details about the supporting modules and data processing components, see [Data Processing and Modules](#2.3).

## Architecture Overview

F5-TTS implements three distinct transformer backbone architectures, each optimized for different model variants and use cases:

```mermaid
graph TB
    subgraph "F5-TTS Model Backbones"
        DiT["DiT<br/>(Diffusion Transformer)"]
        MMDiT["MMDiT<br/>(Multi-Modal DiT)"]
        UNetT["UNetT<br/>(UNet Transformer)"]
    end
    
    subgraph "Common Input Processing"
        TextEmbed["TextEmbedding"]
        AudioEmbed["InputEmbedding / AudioEmbedding"]
        TimeEmbed["TimestepEmbedding"]
    end
    
    subgraph "Core Transformer Blocks"
        DiTBlock["DiTBlock"]
        MMDiTBlock["MMDiTBlock"]
        AttnBlock["Attention + FeedForward"]
    end
    
    subgraph "Common Features"
        RotaryEmbed["RotaryEmbedding"]
        CFG["Classifier-Free Guidance"]
        Cache["Text/Audio Caching"]
    end
    
    DiT --> DiTBlock
    MMDiT --> MMDiTBlock
    UNetT --> AttnBlock
    
    DiT --> TextEmbed
    DiT --> AudioEmbed
    DiT --> TimeEmbed
    
    MMDiT --> TextEmbed
    MMDiT --> AudioEmbed
    MMDiT --> TimeEmbed
    
    UNetT --> TextEmbed
    UNetT --> AudioEmbed
    UNetT --> TimeEmbed
    
    DiT --> RotaryEmbed
    DiT --> CFG
    DiT --> Cache
    
    MMDiT --> RotaryEmbed
    MMDiT --> CFG
    MMDiT --> Cache
    
    UNetT --> RotaryEmbed
    UNetT --> CFG
    UNetT --> Cache
```

Sources: [src/f5_tts/model/backbones/dit.py:102-259](), [src/f5_tts/model/backbones/mmdit.py:84-212](), [src/f5_tts/model/backbones/unett.py:106-273]()

## DiT (Diffusion Transformer) Architecture

The `DiT` class implements the primary backbone architecture used in F5-TTS models. It processes concatenated audio and text inputs through a series of transformer blocks with adaptive layer normalization.

### DiT Structure

```mermaid
graph TB
    subgraph "DiT Forward Pass"
        Input["x: noised_audio<br/>cond: masked_audio<br/>text: text_tokens<br/>time: timestep"]
        
        TimeEmbed["TimestepEmbedding(dim)"]
        TextEmbed["TextEmbedding(text_num_embeds, text_dim)"]
        InputEmbed["InputEmbedding(mel_dim, text_dim, dim)"]
        
        TransformerBlocks["DiTBlock × depth"]
        
        NormOut["AdaLayerNorm_Final(dim)"]
        ProjOut["Linear(dim, mel_dim)"]
        
        Output["output: predicted_audio"]
    end
    
    Input --> TimeEmbed
    Input --> TextEmbed
    Input --> InputEmbed
    
    TimeEmbed --> TransformerBlocks
    TextEmbed --> InputEmbed
    InputEmbed --> TransformerBlocks
    
    TransformerBlocks --> NormOut
    NormOut --> ProjOut
    ProjOut --> Output
```

Sources: [src/f5_tts/model/backbones/dit.py:214-259]()

### Key DiT Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `TextEmbedding` | Processes text tokens into embeddings | [src/f5_tts/model/backbones/dit.py:31-78]() |
| `InputEmbedding` | Combines audio and text embeddings | [src/f5_tts/model/backbones/dit.py:84-96]() |
| `DiTBlock` | Core transformer block with adaptive norms | Referenced from modules |
| `initialize_weights` | Zero-initializes adaptive layers | [src/f5_tts/model/backbones/dit.py:165-175]() |

The DiT architecture supports advanced features including:
- **Checkpoint activations** for memory efficiency via `checkpoint_activations` parameter
- **Long skip connections** through `long_skip_connection` parameter
- **Classifier-free guidance** with `cfg_infer` mode
- **Text caching** for repeated inference with `text_cond` and `text_uncond` attributes

Sources: [src/f5_tts/model/backbones/dit.py:103-162]()

## MMDiT (Multi-Modal Diffusion Transformer) Architecture

The `MMDiT` class implements a multi-modal architecture that processes audio and text streams separately before combining them through specialized attention mechanisms.

### MMDiT Structure

```mermaid
graph TB
    subgraph "MMDiT Forward Pass"
        Input["x: noised_audio<br/>cond: masked_audio<br/>text: text_tokens<br/>time: timestep"]
        
        TimeEmbed["TimestepEmbedding(dim)"]
        TextEmbed["TextEmbedding(dim, text_num_embeds)"]
        AudioEmbed["AudioEmbedding(mel_dim, dim)"]
        
        MMDiTBlocks["MMDiTBlock × depth"]
        
        NormOut["AdaLayerNorm_Final(dim)"]
        ProjOut["Linear(dim, mel_dim)"]
        
        Output["output: predicted_audio"]
    end
    
    Input --> TimeEmbed
    Input --> TextEmbed
    Input --> AudioEmbed
    
    TimeEmbed --> MMDiTBlocks
    TextEmbed --> MMDiTBlocks
    AudioEmbed --> MMDiTBlocks
    
    MMDiTBlocks --> NormOut
    NormOut --> ProjOut
    ProjOut --> Output
```

Sources: [src/f5_tts/model/backbones/mmdit.py:171-212]()

### MMDiT Key Features

The MMDiT architecture differs from DiT by:
- **Separate embeddings**: `TextEmbedding` and `AudioEmbedding` process inputs independently
- **Multi-modal blocks**: `MMDiTBlock` handles cross-modal attention between text and audio
- **Context-aware processing**: Final layer uses `context_pre_only=True` for the last block

Sources: [src/f5_tts/model/backbones/mmdit.py:29-78](), [src/f5_tts/model/backbones/mmdit.py:111-124]()

## UNetT (UNet Transformer) Architecture

The `UNetT` class implements a transformer-based UNet architecture with skip connections, primarily used for E2-TTS models.

### UNetT Structure

```mermaid
graph TB
    subgraph "UNetT Forward Pass"
        Input["x: noised_audio<br/>cond: masked_audio<br/>text: text_tokens<br/>time: timestep"]
        
        TimeEmbed["TimestepEmbedding(dim)"]
        TextEmbed["TextEmbedding(text_num_embeds, text_dim)"]
        InputEmbed["InputEmbedding(mel_dim, text_dim, dim)"]
        
        PackTime["torch.cat([t.unsqueeze(1), x], dim=1)"]
        
        FirstHalf["Layers 1 to depth//2<br/>(store skips)"]
        SecondHalf["Layers depth//2+1 to depth<br/>(use skips)"]
        
        NormOut["RMSNorm(dim)"]
        ProjOut["Linear(dim, mel_dim)"]
        
        Output["output: predicted_audio"]
    end
    
    Input --> TimeEmbed
    Input --> TextEmbed
    Input --> InputEmbed
    
    TimeEmbed --> PackTime
    TextEmbed --> InputEmbed
    InputEmbed --> PackTime
    
    PackTime --> FirstHalf
    FirstHalf --> SecondHalf
    SecondHalf --> NormOut
    NormOut --> ProjOut
    ProjOut --> Output
```

Sources: [src/f5_tts/model/backbones/unett.py:210-273]()

### UNetT Skip Connection Types

The UNetT architecture supports three skip connection strategies:

| Type | Behavior | Implementation |
|------|----------|----------------|
| `"concat"` | Concatenate skip and current, then project | [src/f5_tts/model/backbones/unett.py:259-261]() |
| `"add"` | Element-wise addition of skip and current | [src/f5_tts/model/backbones/unett.py:263]() |
| `"none"` | No skip connections | Default behavior |

Sources: [src/f5_tts/model/backbones/unett.py:123](), [src/f5_tts/model/backbones/unett.py:244-267]()

## Common Components

All three backbones share several key components that provide consistent interfaces and functionality:

### Text Embedding Processing

```mermaid
graph LR
    TextTokens["text: int[b nt]"] --> AddOne["text + 1"]
    AddOne --> Embed["nn.Embedding(text_num_embeds + 1, text_dim)"]
    Embed --> PosEmbed["Positional Embedding"]
    PosEmbed --> ConvBlocks["ConvNeXtV2Block (optional)"]
    ConvBlocks --> TextOut["text_embed: float[b n d]"]
```

Sources: [src/f5_tts/model/backbones/dit.py:48-78](), [src/f5_tts/model/backbones/mmdit.py:39-60](), [src/f5_tts/model/backbones/unett.py:52-82]()

### Classifier-Free Guidance Support

All backbones implement CFG through the `cfg_infer` parameter, which:
- Packs conditional and unconditional forward passes into a single batch
- Doubles the batch size by concatenating `cond` and `uncond` inputs
- Supports `drop_audio_cond` and `drop_text` parameters for unconditional generation

Sources: [src/f5_tts/model/backbones/dit.py:232-237](), [src/f5_tts/model/backbones/mmdit.py:189-195](), [src/f5_tts/model/backbones/unett.py:228-233]()

### Caching Mechanism

Text embeddings are cached using `text_cond` and `text_uncond` attributes to avoid recomputation during inference:

```python
# Example from DiT implementation
if cache:
    if drop_text:
        if self.text_uncond is None:
            self.text_uncond = self.text_embed(text, seq_len, drop_text=True)
        text_embed = self.text_uncond
    else:
        if self.text_cond is None:
            self.text_cond = self.text_embed(text, seq_len, drop_text=False)
        text_embed = self.text_cond
```

Sources: [src/f5_tts/model/backbones/dit.py:195-205](), [src/f5_tts/model/backbones/mmdit.py:153-163](), [src/f5_tts/model/backbones/unett.py:191-201]()

## Configuration and Usage

The backbones are configured through their constructors with the following key parameters:

| Parameter | DiT | MMDiT | UNetT | Purpose |
|-----------|-----|-------|-------|---------|
| `dim` | ✓ | ✓ | ✓ | Hidden dimension |
| `depth` | ✓ | ✓ | ✓ | Number of transformer layers |
| `heads` | ✓ | ✓ | ✓ | Number of attention heads |
| `mel_dim` | ✓ | ✓ | ✓ | Mel-spectrogram dimension |
| `text_num_embeds` | ✓ | ✓ | ✓ | Text vocabulary size |
| `long_skip_connection` | ✓ | ✗ | ✗ | DiT-specific skip connections |
| `skip_connect_type` | ✗ | ✗ | ✓ | UNetT skip connection strategy |
| `checkpoint_activations` | ✓ | ✗ | ✗ | Memory optimization |

Sources: [src/f5_tts/model/backbones/dit.py:103-123](), [src/f5_tts/model/backbones/mmdit.py:85-98](), [src/f5_tts/model/backbones/unett.py:107-124]()

---

# Page: Data Processing and Modules

# Data Processing and Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/f5_tts/eval/utils_eval.py](src/f5_tts/eval/utils_eval.py)
- [src/f5_tts/model/dataset.py](src/f5_tts/model/dataset.py)
- [src/f5_tts/model/modules.py](src/f5_tts/model/modules.py)

</details>



This document explains the core data processing components and neural network modules that form the foundation of the F5-TTS system. These modules handle audio preprocessing, mel-spectrogram generation, dataset management, and the essential building blocks for transformer architectures.

## Overview of Data Processing Pipeline

The F5-TTS system processes audio and text data through a series of modular components that handle dataset loading, mel-spectrogram conversion, and batch preparation for training and inference.

```mermaid
flowchart TD
    subgraph "Data Processing Pipeline"
        RawAudio["Raw Audio Files"] --> AudioLoad["Audio Loading"]
        AudioLoad --> MelSpec["MelSpec Module"]
        MelSpec --> MelTensors["Mel Spectrograms"]
        
        RawText["Text Data"] --> TextProcess["Text Processing"]
        TextProcess --> TextTensors["Text Tensors"]
        
        MelTensors --> Dataset["Dataset Classes<br/>(HFDataset/CustomDataset)"]
        TextTensors --> Dataset
        
        Dataset --> BatchSampler["DynamicBatchSampler"]
        BatchSampler --> CollateFn["collate_fn"]
        CollateFn --> TrainingBatch["Training Batches"]
    end
```

Sources: [src/f5_tts/model/dataset.py:17-331](), [src/f5_tts/model/modules.py:107-147]()

The system provides flexible dataset classes and processing modules that support both HuggingFace datasets and custom data formats, along with efficient batching strategies for training.

## Dataset Classes and Data Loading

### HFDataset Class

The `HFDataset` class handles HuggingFace datasets and converts them into the format required by F5-TTS. It processes audio data and converts it to mel spectrograms on-the-fly.

```mermaid
flowchart TD
    subgraph "HFDataset Processing"
        HFData["HuggingFace Dataset"] --> HFDataset["HFDataset.__init__()"]
        HFDataset --> GetItem["__getitem__(index)"]
        GetItem --> AudioArray["row['audio']['array']"]
        AudioArray --> Resample["Audio Resampling"]
        Resample --> MelSpecModule["self.mel_spectrogram()"]
        MelSpecModule --> Output["{'mel_spec': tensor, 'text': str}"]
    end
```

Sources: [src/f5_tts/model/dataset.py:17-80]()

### CustomDataset Class

The `CustomDataset` class provides flexibility for custom data sources and supports both preprocessed mel spectrograms and raw audio processing.

```mermaid
flowchart TD
    subgraph "CustomDataset Processing"
        CustomData["Custom Dataset"] --> CustomDataset["CustomDataset.__init__()"]
        CustomDataset --> CheckPreprocessed{"preprocessed_mel?"}
        CheckPreprocessed -->|"Yes"| LoadMel["Load Tensor from row"]
        CheckPreprocessed -->|"No"| LoadAudio["torchaudio.load()"]
        LoadAudio --> ProcessAudio["Audio Processing"]
        ProcessAudio --> MelConversion["MelSpec Conversion"]
        LoadMel --> ReturnDict["Return Dictionary"]
        MelConversion --> ReturnDict
    end
```

Sources: [src/f5_tts/model/dataset.py:82-163]()

### DynamicBatchSampler

The `DynamicBatchSampler` optimizes training efficiency by grouping samples with similar lengths and ensuring batches stay within memory constraints.

```mermaid
classDiagram
    class DynamicBatchSampler {
        -sampler: Sampler
        -frames_threshold: int
        -max_samples: int
        -batches: list
        +__init__(sampler, frames_threshold, max_samples)
        +set_epoch(epoch)
        +__iter__()
        +__len__()
    }
    
    class Sampler {
        +data_source
    }
    
    DynamicBatchSampler --> Sampler : uses
```

Sources: [src/f5_tts/model/dataset.py:165-238]()

## Mel Spectrogram Generation

### MelSpec Module

The `MelSpec` class is the core module for converting raw audio waveforms into mel spectrograms. It supports two backend implementations for compatibility with different vocoders.

```mermaid
classDiagram
    class MelSpec {
        -n_fft: int
        -hop_length: int
        -win_length: int
        -n_mel_channels: int
        -target_sample_rate: int
        -extractor: function
        +__init__(n_fft, hop_length, win_length, n_mel_channels, target_sample_rate, mel_spec_type)
        +forward(wav)
    }
    
    class get_vocos_mel_spectrogram {
        +get_vocos_mel_spectrogram(waveform, n_fft, n_mel_channels, target_sample_rate, hop_length, win_length)
    }
    
    class get_bigvgan_mel_spectrogram {
        +get_bigvgan_mel_spectrogram(waveform, n_fft, n_mel_channels, target_sample_rate, hop_length, win_length, fmin, fmax, center)
    }
    
    MelSpec --> get_vocos_mel_spectrogram : uses
    MelSpec --> get_bigvgan_mel_spectrogram : uses
```

Sources: [src/f5_tts/model/modules.py:107-147](), [src/f5_tts/model/modules.py:78-105](), [src/f5_tts/model/modules.py:33-76]()

### Mel Spectrogram Extraction Methods

The system provides two mel spectrogram extraction methods:

| Method | Description | Usage |
|--------|-------------|-------|
| `get_vocos_mel_spectrogram` | Uses `torchaudio.transforms.MelSpectrogram` | Default, lightweight |
| `get_bigvgan_mel_spectrogram` | Uses librosa mel basis with custom STFT | Higher quality, more compute |

Sources: [src/f5_tts/model/modules.py:78-105](), [src/f5_tts/model/modules.py:33-76]()

## Position Embeddings

### SinusPositionEmbedding

The `SinusPositionEmbedding` class implements sinusoidal position embeddings for sequence modeling in transformer architectures.

```mermaid
flowchart TD
    subgraph "SinusPositionEmbedding"
        Input["Input Tensor x"] --> HalfDim["half_dim = dim // 2"]
        HalfDim --> Emb["emb = log(10000) / (half_dim - 1)"]
        Emb --> ExpCalc["torch.exp(torch.arange(half_dim) * -emb)"]
        ExpCalc --> ScalePos["scale * x.unsqueeze(1) * emb.unsqueeze(0)"]
        ScalePos --> SinCos["torch.cat((emb.sin(), emb.cos()), dim=-1)"]
        SinCos --> Output["Position Embeddings"]
    end
```

Sources: [src/f5_tts/model/modules.py:152-165]()

### ConvPositionEmbedding

The `ConvPositionEmbedding` class uses convolutional layers to generate position-aware features for sequences.

```mermaid
classDiagram
    class ConvPositionEmbedding {
        -conv1d: Sequential
        +__init__(dim, kernel_size, groups)
        +forward(x, mask)
    }
    
    class Sequential {
        +Conv1d(dim, dim, kernel_size, groups, padding)
        +Mish()
        +Conv1d(dim, dim, kernel_size, groups, padding)
        +Mish()
    }
    
    ConvPositionEmbedding --> Sequential : contains
```

Sources: [src/f5_tts/model/modules.py:170-194]()

## Attention Mechanisms

### Attention Class

The `Attention` class implements multi-head attention with support for both standard and joint attention processing.

```mermaid
classDiagram
    class Attention {
        -processor: AttnProcessor|JointAttnProcessor
        -dim: int
        -heads: int
        -inner_dim: int
        -to_q: Linear
        -to_k: Linear
        -to_v: Linear
        -q_norm: RMSNorm
        -k_norm: RMSNorm
        +__init__(processor, dim, heads, dim_head, dropout, context_dim, qk_norm)
        +forward(x, c, mask, rope, c_rope)
    }
    
    class AttnProcessor {
        -pe_attn_head: int
        -attn_backend: str
        -attn_mask_enabled: bool
        +__call__(attn, x, mask, rope)
    }
    
    class JointAttnProcessor {
        +__call__(attn, x, c, mask, rope, c_rope)
    }
    
    Attention --> AttnProcessor : uses
    Attention --> JointAttnProcessor : uses
```

Sources: [src/f5_tts/model/modules.py:363-433](), [src/f5_tts/model/modules.py:442-542](), [src/f5_tts/model/modules.py:548-643]()

### AttnProcessor Implementation

The `AttnProcessor` supports both PyTorch native attention and Flash Attention backends for efficient computation.

```mermaid
flowchart TD
    subgraph "AttnProcessor Flow"
        InputX["Input x"] --> Projections["Query/Key/Value Projections"]
        Projections --> Reshape["Reshape to Multi-head"]
        Reshape --> QKNorm["QK Normalization (optional)"]
        QKNorm --> RoPE["Apply RoPE (optional)"]
        RoPE --> BackendChoice{"Backend Choice"}
        BackendChoice -->|"torch"| TorchAttn["F.scaled_dot_product_attention"]
        BackendChoice -->|"flash_attn"| FlashAttn["flash_attn_func"]
        TorchAttn --> LinearProj["Linear Projection"]
        FlashAttn --> LinearProj
        LinearProj --> Dropout["Dropout"]
        Dropout --> Output["Output"]
    end
```

Sources: [src/f5_tts/model/modules.py:456-542]()

## Transformer Blocks

### DiTBlock

The `DiTBlock` implements a Diffusion Transformer block with adaptive layer normalization for time-conditioned generation.

```mermaid
classDiagram
    class DiTBlock {
        -attn_norm: AdaLayerNorm
        -attn: Attention
        -ff_norm: LayerNorm
        -ff: FeedForward
        +__init__(dim, heads, dim_head, ff_mult, dropout, qk_norm)
        +forward(x, t, mask, rope)
    }
    
    class AdaLayerNorm {
        -silu: SiLU
        -linear: Linear
        -norm: LayerNorm
        +forward(x, emb)
    }
    
    class FeedForward {
        -ff: Sequential
        +forward(x)
    }
    
    DiTBlock --> AdaLayerNorm : uses
    DiTBlock --> FeedForward : uses
```

Sources: [src/f5_tts/model/modules.py:648-695](), [src/f5_tts/model/modules.py:304-319](), [src/f5_tts/model/modules.py:345-357]()

### MMDiTBlock

The `MMDiTBlock` implements a Multi-Modal Diffusion Transformer block supporting joint processing of audio and text modalities.

```mermaid
flowchart TD
    subgraph "MMDiTBlock Processing"
        InputX["Input x (audio)"] --> NormX["attn_norm_x(x, t)"]
        InputC["Input c (text)"] --> NormC["attn_norm_c(c, t)"]
        NormX --> JointAttn["Joint Attention"]
        NormC --> JointAttn
        JointAttn --> AttnOutX["x attention output"]
        JointAttn --> AttnOutC["c attention output"]
        AttnOutX --> FFX["FeedForward x"]
        AttnOutC --> FFC["FeedForward c"]
        FFX --> OutputX["Output x"]
        FFC --> OutputC["Output c"]
    end
```

Sources: [src/f5_tts/model/modules.py:700-769]()

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `dim` | Hidden dimension | varies by model |
| `heads` | Number of attention heads | 8 |
| `dim_head` | Dimension per head | 64 |
| `ff_mult` | Feed-forward multiplier | 4 |
| `dropout` | Dropout rate | 0.1 |
| `qk_norm` | Query-Key normalization | None |

Sources: [src/f5_tts/model/modules.py:649-660](), [src/f5_tts/model/modules.py:711-712]()

## Batch Processing and Collation

### collate_fn Function

The `collate_fn` function handles batching of variable-length sequences by padding them to uniform lengths.

```mermaid
flowchart TD
    subgraph "Batch Collation Process"
        BatchInput["List of Samples"] --> ExtractMel["Extract mel_spec tensors"]
        ExtractMel --> CalcLengths["Calculate mel_lengths"]
        CalcLengths --> FindMax["Find max_mel_length"]
        FindMax --> PadSpecs["Pad mel spectrograms"]
        PadSpecs --> StackTensors["Stack tensors"]
        
        BatchInput --> ExtractText["Extract text strings"]
        ExtractText --> CalcTextLengths["Calculate text_lengths"]
        
        StackTensors --> OutputDict["Output Dictionary"]
        CalcTextLengths --> OutputDict
    end
```

Sources: [src/f5_tts/model/dataset.py:309-331]()

### Dataset Loading Function

The `load_dataset` function provides a unified interface for loading different dataset types with configurable parameters.

```mermaid
flowchart TD
    subgraph "Dataset Loading"
        DatasetName["dataset_name"] --> CheckType{"dataset_type"}
        CheckType -->|"CustomDataset"| LoadCustom["Load from data/{dataset_name}_{tokenizer}"]
        CheckType -->|"CustomDatasetPath"| LoadPath["Load from full path"]
        CheckType -->|"HFDataset"| LoadHF["Load HuggingFace dataset"]
        
        LoadCustom --> CheckAudioType{"audio_type"}
        CheckAudioType -->|"raw"| LoadRaw["Load raw audio"]
        CheckAudioType -->|"mel"| LoadMel["Load preprocessed mel"]
        
        LoadRaw --> CreateCustomDataset["Create CustomDataset"]
        LoadMel --> CreateCustomDataset
        LoadPath --> CreateCustomDataset
        LoadHF --> CreateHFDataset["Create HFDataset"]
        
        CreateCustomDataset --> ReturnDataset["Return Dataset"]
        CreateHFDataset --> ReturnDataset
    end
```

Sources: [src/f5_tts/model/dataset.py:243-303]()

## Optimized Deployment with ONNX and TensorRT

For production deployment, the vocoder can be optimized using ONNX export and TensorRT integration, which significantly improves inference speed.

```mermaid
flowchart TD
    subgraph "Vocoder Optimization Pipeline"
        PyTorch["PyTorch Vocoder"] --> ONNXExport["ONNX Export"]
        ONNXExport --> Triton["Triton Inference Server"]
        Triton --> Client["Client Application"]
    end
```

Sources: [src/f5_tts/runtime/triton_trtllm/scripts/export_vocoder_to_onnx.py:92-105](), [README.md:110-123]()

### ONNX Export Process

The vocoder can be exported to ONNX format for optimized deployment:

```mermaid
flowchart LR
    subgraph "ONNX Export Process"
        Load["Load Vocoder Model"] --> Prep["Prepare for Export"]
        Prep --> DynamicAxes["Configure Dynamic Axes"]
        DynamicAxes --> Export["Export to ONNX"]
    end
```

Sources: [src/f5_tts/runtime/triton_trtllm/scripts/export_vocoder_to_onnx.py:77-105]()

### Integration with Triton Inference Server

The exported vocoder can be deployed alongside the TTS model using NVIDIA's Triton Inference Server:

```mermaid
flowchart TD
    subgraph "Triton Deployment Architecture"
        F5TTSEngine["F5-TTS TensorRT-LLM Engine"] --> TritonServer["Triton Inference Server"]
        VocoderONNX["Vocoder ONNX Model"] --> TritonServer
        TritonServer --> gRPC["gRPC/HTTP Interface"]
        gRPC --> Client["Client Applications"]
    end
```

Sources: [README.md:110-123](), [src/f5_tts/runtime/triton_trtllm/model_repo_f5_tts/f5_tts/1/f5_tts_trtllm.py:133-166]()

## Performance Considerations

The choice of vocoder significantly impacts both quality and inference speed. Here are benchmark results:

| Model | Vocoder | Concurrency | Avg Latency | RTF | Mode |
|-------|---------|-------------|-------------|-----|------|
| F5-TTS Base | Vocos | 2 | 253 ms | 0.0394 | Client-Server |
| F5-TTS Base | Vocos | 1 (Batch_size) | - | 0.0402 | Offline TRT-LLM |
| F5-TTS Base | Vocos | 1 (Batch_size) | - | 0.1467 | Offline PyTorch |

Sources: [README.md:110-123]()

## Summary

The vocoder integration in F5-TTS provides a flexible system for high-quality audio synthesis. The system supports multiple vocoder options (Vocos and BigVGAN) and various deployment scenarios from research to production. The vocoder component is tightly integrated with the flow matching model architecture while maintaining modularity for easy switching between different vocoder implementations.

---

# Page: Inference System

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/f5_tts/api.py](src/f5_tts/api.py)
- [src/f5_tts/infer/SHARED.md](src/f5_tts/infer/SHARED.md)
- [src/f5_tts/infer/infer_cli.py](src/f5_tts/infer/infer_cli.py)
- [src/f5_tts/infer/infer_gradio.py](src/f5_tts/infer/infer_gradio.py)
- [src/f5_tts/infer/utils_infer.py](src/f5_tts/infer/utils_infer.py)

</details>



The F5-TTS Inference System provides the core functionality for converting text to speech using trained flow matching-based models. This page documents the inference architecture, workflow, available interfaces, and key features of the system. For information about training models, see [Training System](#4).

## Overview

The Inference System is built around the `F5TTS` class in `api.py` and core utilities in `utils_infer.py`. It takes a reference audio sample, optional reference text, and target text to generate natural-sounding speech using trained flow matching models. The system provides multiple interfaces: Python API, CLI, Gradio web interface, and streaming socket server.

### System Architecture

```mermaid
flowchart TD
    subgraph "F5TTS Inference System"
        F5TTS_API["F5TTS class\n(api.py)"]
        
        subgraph "Core Components"
            load_model["load_model()\n(utils_infer.py)"]
            load_vocoder["load_vocoder()\n(utils_infer.py)"]
            infer_process["infer_process()\n(utils_infer.py)"]
            preprocess_ref_audio_text["preprocess_ref_audio_text()\n(utils_infer.py)"]
            transcribe["transcribe()\n(utils_infer.py)"]
        end
        
        subgraph "Interface Layer"
            infer_gradio["infer_gradio.py\n(Web Interface)"]
            infer_cli["infer_cli.py\n(CLI Interface)"]
            socket_server["socket_server.py\n(Streaming)"]
        end
        
        F5TTS_API --> load_model
        F5TTS_API --> load_vocoder
        F5TTS_API --> infer_process
        F5TTS_API --> preprocess_ref_audio_text
        F5TTS_API --> transcribe
        
        infer_gradio --> F5TTS_API
        infer_cli --> F5TTS_API
        socket_server --> F5TTS_API
    end
```

Sources: [src/f5_tts/api.py:23-149](), [src/f5_tts/infer/utils_infer.py:1-606](), [src/f5_tts/infer/infer_gradio.py:1-1740](), [src/f5_tts/infer/infer_cli.py:1-384]()

## Inference Workflow

The inference process follows a series of steps implemented in specific functions:

### Core Inference Flow

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Interface Layer"
    participant F5TTS_API as "F5TTS.infer()"
    participant preprocess as "preprocess_ref_audio_text()"
    participant transcribe_fn as "transcribe()"
    participant infer_process_fn as "infer_process()"
    participant infer_batch as "infer_batch_process()"
    participant CFM_Model as "CFM.sample()"
    participant Vocoder as "vocoder.decode()"

    User->>Interface: "ref_file, ref_text, gen_text"
    Interface->>F5TTS_API: "infer() call"
    F5TTS_API->>preprocess: "preprocess_ref_audio_text(ref_file, ref_text)"
    
    alt "ref_text is empty"
        preprocess->>transcribe_fn: "transcribe(ref_audio)"
        transcribe_fn->>preprocess: "transcribed text"
    end
    
    preprocess->>F5TTS_API: "processed audio and text"
    F5TTS_API->>infer_process_fn: "infer_process(ref_audio, ref_text, gen_text, model, vocoder)"
    infer_process_fn->>infer_process_fn: "chunk_text(gen_text)"
    infer_process_fn->>infer_batch: "infer_batch_process(chunks)"
    
    loop "For each text chunk"
        infer_batch->>infer_batch: "convert_char_to_pinyin(text)"
        infer_batch->>CFM_Model: "model.sample(cond, text, duration)"
        CFM_Model->>infer_batch: "mel spectrogram"
        infer_batch->>Vocoder: "vocoder.decode(mel)"
        Vocoder->>infer_batch: "audio waveform"
    end
    
    infer_batch->>infer_process_fn: "generated audio segments"
    infer_process_fn->>infer_process_fn: "cross-fade and combine"
    infer_process_fn->>F5TTS_API: "final_wave, sample_rate, spectrogram"
    F5TTS_API->>Interface: "wav, sr, spec"
    Interface->>User: "Generated audio"
```

Sources: [src/f5_tts/api.py:98-149](), [src/f5_tts/infer/utils_infer.py:382-427](), [src/f5_tts/infer/utils_infer.py:433-580](), [src/f5_tts/infer/utils_infer.py:296-376]()

## Core Components

### Model and Vocoder Loading

The system supports loading F5-TTS and E2-TTS models from Hugging Face or local files, with two vocoder options: Vocos and BigVGAN.

```mermaid
classDiagram
    class F5TTS {
        +__init__(model, ckpt_file, vocab_file, ...)
        +transcribe(ref_audio, language)
        +export_wav(wav, file_wave, remove_silence)
        +export_spectrogram(spec, file_spec)
        +infer(ref_file, ref_text, gen_text, ...)
        -ema_model: CFM
        -vocoder: Vocoder
        -device: str
        -mel_spec_type: str
    }
    
    class load_model {
        +load_model(model_cls, model_cfg, ckpt_path, ...)
        +load_checkpoint(model, ckpt_path, device, ...)
    }
    
    class load_vocoder {
        +load_vocoder(vocoder_name, is_local, ...)
    }
    
    class CFM {
        +sample(cond, text, duration, steps, ...)
    }
    
    class Vocos {
        +decode(mel_spectrogram)
    }
    
    F5TTS --> load_model: "calls"
    F5TTS --> load_vocoder: "calls"
    load_model --> CFM: "returns"
    load_vocoder --> Vocos: "returns"
```

### Model Loading Process

The `load_model()` function handles model instantiation with the following steps:

1. **Tokenizer Setup**: `get_tokenizer(vocab_file, tokenizer)` for text processing
2. **Model Creation**: Instantiate `CFM` wrapper with transformer backbone (`DiT`, `UNetT`, or `MMDiT`)
3. **Checkpoint Loading**: `load_checkpoint()` loads and applies EMA weights
4. **Device Placement**: Automatically detects optimal device (CUDA, XPU, MPS, or CPU)

### Vocoder Loading Process

The `load_vocoder()` function supports two vocoder types:

| Vocoder | Model | Usage |
|---------|-------|-------|
| `vocos` | `charactr/vocos-mel-24khz` | Default high-quality vocoder |
| `bigvgan` | `nvidia/bigvgan_v2_24khz_100band_256x` | Alternative vocoder option |

Sources: [src/f5_tts/api.py:23-84](), [src/f5_tts/infer/utils_infer.py:104-143](), [src/f5_tts/infer/utils_infer.py:236-274](), [src/f5_tts/infer/utils_infer.py:188-231]()

### Text Processing

The text processing pipeline consists of several functions:

#### Text Chunking (`chunk_text`)
- **Function**: `chunk_text(text, max_chars=135)`
- **Purpose**: Splits long text into manageable chunks for processing
- **Algorithm**: Splits on punctuation followed by whitespace using regex pattern `r"(?<=[;:,.!?])\s+|(?<=[；：，。！？])"`
- **Smart Chunking**: Ensures chunks don't exceed `max_chars` while respecting sentence boundaries

#### Pinyin Conversion (`convert_char_to_pinyin`)
- **Function**: `convert_char_to_pinyin(text_list)`
- **Purpose**: Converts Chinese characters to pinyin representation
- **Integration**: Called within `infer_batch_process()` for each text chunk

#### Dynamic Chunk Sizing
The system calculates optimal chunk size based on reference audio duration:
```
max_chars = int(len(ref_text.encode("utf-8")) / (audio.shape[-1] / sr) * (22 - audio.shape[-1] / sr) * speed)
```

Sources: [src/f5_tts/infer/utils_infer.py:73-101](), [src/f5_tts/infer/utils_infer.py:402-403](), [src/f5_tts/infer/utils_infer.py:477-477]()

### Audio Processing

The audio processing pipeline includes several key functions:

#### Reference Audio Preprocessing (`preprocess_ref_audio_text`)
- **Function**: `preprocess_ref_audio_text(ref_audio_orig, ref_text, show_info=print)`
- **Features**:
  - Audio caching using MD5 hash to avoid reprocessing
  - Automatic silence detection and clipping using `silence.split_on_silence()`
  - Maximum 12-second audio length with intelligent clipping
  - Volume normalization and edge silence removal

#### Audio Normalization and Resampling
Within `infer_batch_process()`:
- **RMS Normalization**: Adjusts audio to target RMS level (default 0.1)
- **Resampling**: Converts to 24kHz target sample rate using `torchaudio.transforms.Resample`
- **Mono Conversion**: Converts multi-channel audio to mono

#### Cross-fade Processing
- **Function**: Implemented in `infer_batch_process()` lines 536-571
- **Algorithm**: Linear fade-out/fade-in with configurable duration
- **Purpose**: Seamlessly combines audio chunks to avoid artifacts

#### Post-processing (`remove_silence_for_generated_wav`)
- **Function**: `remove_silence_for_generated_wav(filename)`
- **Purpose**: Removes excessive silence from final generated audio
- **Parameters**: `min_silence_len=1000ms`, `silence_thresh=-50dB`

Sources: [src/f5_tts/infer/utils_infer.py:296-376](), [src/f5_tts/infer/utils_infer.py:452-462](), [src/f5_tts/infer/utils_infer.py:536-571](), [src/f5_tts/infer/utils_infer.py:585-594]()

### Automatic Speech Recognition (ASR)

The ASR subsystem uses OpenAI's Whisper model for automatic transcription:

#### ASR Pipeline (`initialize_asr_pipeline`, `transcribe`)
- **Model**: `openai/whisper-large-v3-turbo`
- **Initialization**: `initialize_asr_pipeline(device, dtype)` sets up pipeline
- **Transcription**: `transcribe(ref_audio, language=None)` processes audio
- **Parameters**: 
  - `chunk_length_s=30` for long audio processing
  - `batch_size=128` for efficiency
  - Automatic language detection or specified language

#### Caching System
- **Text Caching**: `_ref_text_cache` stores transcribed text by audio hash
- **Audio Caching**: `_ref_audio_cache` stores processed audio by MD5 hash
- **Performance**: Avoids redundant processing for repeated audio files

#### Integration Points
- Called automatically in `preprocess_ref_audio_text()` when `ref_text` is empty
- Cached results persist across inference calls
- Supports language specification for better accuracy

Sources: [src/f5_tts/infer/utils_infer.py:151-182](), [src/f5_tts/infer/utils_infer.py:35-36](), [src/f5_tts/infer/utils_infer.py:354-363]()

## Inference Parameters

The system provides several parameters to control the inference process:

### Core Parameters

| Parameter | Description | Default | Range/Notes |
|-----------|-------------|---------|-------------|
| `nfe_step` | Number of flow steps for ODE sampling | 32 | 4-64, higher = better quality |
| `cfg_strength` | Classifier-free guidance strength | 2.0 | Controls adherence to conditioning |
| `sway_sampling_coef` | Sway sampling coefficient | -1.0 | Advanced sampling parameter |
| `speed` | Speech speed factor | 1.0 | 0.3-2.0, affects generation speed |
| `fix_duration` | Fixed duration for output (seconds) | None | Optional duration constraint |
| `cross_fade_duration` | Duration of cross-fade between chunks | 0.15 | 0.0-1.0 seconds |
| `target_rms` | Target RMS for volume normalization | 0.1 | Audio loudness level |

### Model Configuration Parameters

| Parameter | Description | Default | Source |
|-----------|-------------|---------|---------|
| `target_sample_rate` | Output audio sample rate | 24000 | `utils_infer.py:52` |
| `n_mel_channels` | Mel spectrogram channels | 100 | `utils_infer.py:53` |
| `hop_length` | STFT hop length | 256 | `utils_infer.py:54` |
| `win_length` | STFT window length | 1024 | `utils_infer.py:55` |
| `n_fft` | FFT size | 1024 | `utils_infer.py:56` |
| `mel_spec_type` | Mel spectrogram type | "vocos" | `utils_infer.py:57` |
| `ode_method` | ODE solver method | "euler" | `utils_infer.py:60` |

### Parameter Usage in Gradio Interface

The Gradio interface exposes key parameters through sliders:
- **Speed Slider**: 0.3-2.0 range with 0.1 step
- **NFE Steps Slider**: 4-64 range with 2 step  
- **Cross-Fade Duration**: 0.0-1.0 seconds with 0.01 step
- **Seed Control**: 0 to 2^31-1 range for reproducibility

Sources: [src/f5_tts/infer/utils_infer.py:52-66](), [src/f5_tts/api.py:98-117](), [src/f5_tts/infer/infer_gradio.py:247-270]()

## User Interfaces

### Python API

The `F5TTS` class provides a programmatic interface for the inference system:

```python
f5tts = F5TTS(model="F5TTS_v1_Base")
wav, sr, spec = f5tts.infer(
    ref_file="reference.wav",
    ref_text="Reference audio text",
    gen_text="Text to be synthesized",
    file_wave="output.wav"
)
```

#### F5TTS Class Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `__init__()` | Initialize model and vocoder | `model`, `ckpt_file`, `vocab_file`, `device`, etc. |
| `infer()` | Generate speech from text | `ref_file`, `ref_text`, `gen_text`, inference params |
| `transcribe()` | Transcribe audio to text | `ref_audio`, `language=None` |
| `export_wav()` | Save audio to file | `wav`, `file_wave`, `remove_silence=False` |
| `export_spectrogram()` | Save spectrogram image | `spec`, `file_spec` |

Sources: [src/f5_tts/api.py:23-149]()

### Command Line Interface

The CLI supports both direct command-line arguments and TOML configuration files for complex use cases:

```bash
# Basic usage
f5-tts_infer-cli --model F5TTS_v1_Base \
  --ref_audio "reference.wav" \
  --ref_text "Reference text" \
  --gen_text "Text to generate"

# Using configuration file
f5-tts_infer-cli -c config.toml
```

#### CLI Arguments

| Argument | Purpose | Default |
|----------|---------|---------|
| `-c, --config` | Configuration file path | `basic/basic.toml` |
| `-m, --model` | Model name | From config |
| `-p, --ckpt_file` | Model checkpoint path | Auto-detected |
| `-v, --vocab_file` | Vocabulary file path | Auto-detected |
| `-r, --ref_audio` | Reference audio file | Required |
| `-s, --ref_text` | Reference text | Auto-transcribed |
| `-t, --gen_text` | Text to generate | Required |
| `-f, --gen_file` | Text file to generate | Overrides `--gen_text` |
| `-o, --output_dir` | Output directory | `tests` |
| `--save_chunk` | Save individual chunks | `false` |
| `--remove_silence` | Remove silence from output | `false` |

#### Multi-Voice Generation

The CLI supports multi-voice generation through TOML configuration:

```toml
[voices.speaker1]
ref_audio = "speaker1.wav"
ref_text = "Speaker 1 reference text"

[voices.speaker2]
ref_audio = "speaker2.wav"
ref_text = "Speaker 2 reference text"
```

Text uses voice tags: `[speaker1] Hello [speaker2] Hi there!`

Sources: [src/f5_tts/infer/infer_cli.py:35-177](), [src/f5_tts/infer/infer_cli.py:302-384]()

### Gradio Web Interface

The Gradio web interface provides an interactive experience with multiple tabs and advanced features:

```bash
# Launch the web interface
f5-tts_infer-gradio

# Launch with custom port and host
f5-tts_infer-gradio --port 7860 --host 0.0.0.0
```

#### Interface Components

```mermaid
graph TB
    subgraph "Gradio Interface Structure"
        app_main["Main App\n(gr.Blocks)"]
        
        subgraph "Tabs"
            app_tts["Basic TTS Tab\n(app_tts)"]
            app_multistyle["Multi-Style Tab\n(app_multistyle)"]
            app_chat["Voice Chat Tab\n(app_chat)"]
            app_credits["Credits Tab\n(app_credits)"]
        end
        
        subgraph "Core Functions"
            infer_fn["infer()\nline 133"]
            basic_tts_fn["basic_tts()\nline 276"]
            generate_multistyle_fn["generate_multistyle_speech()\nline 600"]
            chat_inference_fn["chat_model_inference()\nline 99"]
        end
        
        app_main --> app_tts
        app_main --> app_multistyle
        app_main --> app_chat
        app_main --> app_credits
        
        app_tts --> basic_tts_fn
        basic_tts_fn --> infer_fn
        
        app_multistyle --> generate_multistyle_fn
        generate_multistyle_fn --> infer_fn
        
        app_chat --> chat_inference_fn
    end
```

#### Tab Features

**Basic TTS Tab (`app_tts`)**:
- Reference audio upload with automatic transcription
- Text input with file upload support
- Advanced settings: seed control, speed, NFE steps, cross-fade duration
- Batch processing with chunk inference
- Spectrogram visualization

**Multi-Style Tab (`app_multistyle`)**:
- Support for up to 100 speech types/voices
- Dynamic speech type addition with `add_speech_type_btn`
- JSON-based voice configuration: `{"name": "Speaker1", "seed": -1, "speed": 1.0}`
- Text parsing with `parse_speechtypes_text()` function
- Cherry-pick interface for seed selection

**Voice Chat Tab (`app_chat`)**:
- Integration with Qwen2.5-3B-Instruct model
- Real-time voice conversation with TTS response
- Microphone input with automatic transcription
- Configurable system prompts
- Audio playback with autoplay

#### Model Loading Functions

| Function | Purpose | Model Types |
|----------|---------|-------------|
| `load_f5tts()` | Load F5-TTS v1 model | `DiT` architecture |
| `load_e2tts()` | Load E2-TTS model | `UNetT` architecture |
| `load_custom()` | Load custom model | Configurable architecture |

Sources: [src/f5_tts/infer/infer_gradio.py:212-336](), [src/f5_tts/infer/infer_gradio.py:372-693](), [src/f5_tts/infer/infer_gradio.py:728-931](), [src/f5_tts/infer/infer_gradio.py:65-92]()

### Socket Server for Streaming

For real-time applications, the system provides a socket-based streaming interface using `infer_batch_process()` with `streaming=True`:

```bash
# Start socket server
python src/f5_tts/socket_server.py

# Connect with client
python src/f5_tts/socket_client.py
```

#### Streaming Implementation

The streaming mode is implemented in `infer_batch_process()`:

```python
if streaming:
    for j in range(0, len(generated_wave), chunk_size):
        yield generated_wave[j : j + chunk_size], target_sample_rate
```

**Key Features**:
- **Chunk Size**: Configurable chunk size (default 2048 samples)
- **Real-time Processing**: Yields audio chunks as they are generated
- **Low Latency**: Minimal buffering for real-time applications
- **Same Quality**: Uses identical processing pipeline as batch mode

Sources: [src/f5_tts/infer/utils_infer.py:513-516](), [src/f5_tts/infer/utils_infer.py:449-450]()

## Advanced Features

### Chunk Inference

For generating long-form audio, the system automatically splits text into chunks, processes each separately, and then combines them with cross-fading:

```mermaid
flowchart TD
    subgraph "Chunk Inference Pipeline"
        input_text["Input Text\n(gen_text)"]
        
        subgraph "Text Processing"
            chunk_text_fn["chunk_text()\nmax_chars calculation"]
            text_chunks["Text Chunks\n[chunk1, chunk2, ...]"]
        end
        
        subgraph "Batch Processing"
            infer_batch_fn["infer_batch_process()"]
            thread_pool["ThreadPoolExecutor"]
        end
        
        subgraph "Per-Chunk Processing"
            process_batch["process_batch()\nlocal function"]
            convert_pinyin["convert_char_to_pinyin()"]
            model_sample["CFM.sample()"]
            vocoder_decode["vocoder.decode()"]
        end
        
        subgraph "Audio Combination"
            cross_fade["Cross-fade Algorithm\nlines 536-571"]
            final_audio["Final Audio\nnp.concatenate()"]
        end
        
        input_text --> chunk_text_fn
        chunk_text_fn --> text_chunks
        text_chunks --> infer_batch_fn
        infer_batch_fn --> thread_pool
        thread_pool --> process_batch
        process_batch --> convert_pinyin
        convert_pinyin --> model_sample
        model_sample --> vocoder_decode
        vocoder_decode --> cross_fade
        cross_fade --> final_audio
    end
```

#### Cross-fade Algorithm

The cross-fade implementation uses linear interpolation:

```python
# Calculate cross-fade samples
cross_fade_samples = int(cross_fade_duration * target_sample_rate)
cross_fade_samples = min(cross_fade_samples, len(prev_wave), len(next_wave))

# Linear fade out/in
fade_out = np.linspace(1, 0, cross_fade_samples)
fade_in = np.linspace(0, 1, cross_fade_samples)

# Apply cross-fade
cross_faded_overlap = prev_overlap * fade_out + next_overlap * fade_in
```

Sources: [src/f5_tts/infer/utils_infer.py:73-101](), [src/f5_tts/infer/utils_infer.py:402-403](), [src/f5_tts/infer/utils_infer.py:526-534](), [src/f5_tts/infer/utils_infer.py:536-571]()

### Multi-Style/Speaker Generation

The system supports switching between different voices within a single generation using two methods:

#### CLI Multi-Voice Configuration

Uses TOML configuration with voice markers in the text:

```toml
# Example configuration
model = "F5TTS_v1_Base"
ref_audio = "main.flac"
ref_text = "Main voice reference text"

[voices.second_voice]
ref_audio = "second.flac"
ref_text = "Second voice reference text"
```

Text format: `[main] This is spoken in the main voice. [second_voice] This is spoken in the second voice.`

#### Gradio Multi-Style Interface

Uses JSON-based voice configuration parsed by `parse_speechtypes_text()`:

**Simple Format**: `{Regular} Hello {Surprised} What?`

**Advanced Format**: `{"name": "Speaker1", "seed": 123, "speed": 1.2} Hello there!`

#### Multi-Style Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant parse_fn as "parse_speechtypes_text()"
    participant generate_fn as "generate_multistyle_speech()"
    participant infer_fn as "infer() function"
    
    User->>parse_fn: "Input text with voice markers"
    parse_fn->>parse_fn: "Regex split on {markers}"
    parse_fn->>generate_fn: "List of segments with voice info"
    
    loop "For each segment"
        generate_fn->>generate_fn: "Match voice to audio reference"
        generate_fn->>infer_fn: "Generate audio for segment"
        infer_fn->>generate_fn: "Audio segment"
    end
    
    generate_fn->>generate_fn: "np.concatenate(segments)"
    generate_fn->>User: "Combined multi-voice audio"
```

The `parse_speechtypes_text()` function uses regex pattern `r"(\{.*?\})"` to split text and extract voice configurations.

Sources: [src/f5_tts/infer/infer_cli.py:317-334](), [src/f5_tts/infer/infer_gradio.py:338-369](), [src/f5_tts/infer/infer_gradio.py:600-679]()

### Speech Editing

The system includes a speech editing capability that allows modifying existing audio by changing part of the transcript:

```bash
python src/f5_tts/infer/speech_edit.py
```

This feature enables:
- **Partial Audio Replacement**: Modify specific portions of existing audio
- **Seamless Integration**: Maintains original audio quality and characteristics
- **Transcript-Based Editing**: Edit by modifying the text transcript

### Voice Chat Integration

The Gradio interface includes a voice chat system that combines LLM and TTS:

#### Chat Model Integration

```mermaid
graph LR
    subgraph "Voice Chat Pipeline"
        user_input["User Input\n(Audio/Text)"]
        transcribe_step["transcribe()\nif audio input"]
        chat_model["chat_model_inference()\nQwen2.5-3B-Instruct"]
        tts_step["infer()\nF5-TTS Generation"]
        audio_output["Audio Output\nwith autoplay"]
        
        user_input --> transcribe_step
        transcribe_step --> chat_model
        chat_model --> tts_step
        tts_step --> audio_output
    end
```

#### Supported Chat Models

| Model | Description | Usage |
|-------|-------------|-------|
| `Qwen/Qwen2.5-3B-Instruct` | Default chat model | General conversation |
| `microsoft/Phi-4-mini-instruct` | Alternative model | Lighter inference |

#### Chat Functions

- **`load_chat_model()`**: Loads HuggingFace chat models with auto device mapping
- **`chat_model_inference()`**: Generates text responses using chat template
- **`process_audio_input()`**: Handles microphone input and transcription
- **`generate_audio_response()`**: Converts LLM response to speech

Sources: [src/f5_tts/infer/infer_gradio.py:746-760](), [src/f5_tts/infer/infer_gradio.py:837-887](), [src/f5_tts/infer/infer_gradio.py:99-118]()

## Deployment Options

For production deployment, the system supports:

1. **Docker containers** with pre-configured environments
2. **Triton Inference Server and TensorRT-LLM** for optimized inference

The optimized deployments show significant performance improvements, with the Triton+TRT-LLM solution achieving a Real-Time Factor (RTF) of 0.0394 compared to 0.1467 for the PyTorch implementation.

Sources: [README.md:98-123]()

## Best Practices and Troubleshooting

For optimal results, consider these recommendations:

1. Use reference audio less than 12 seconds with proper silence at the end
2. Use uppercase letters for spelling out acronyms (e.g., "K.F.C.")
3. Add spaces or punctuation to introduce pauses
4. Ensure English punctuation has a space after it for proper chunking
5. Preprocess numbers to Chinese letters if they should be read in Chinese
6. Check for ffmpeg installation if output is silent
7. Try turning off `use_ema` with early-stage finetuned checkpoints

Sources: [src/f5_tts/infer/README.md:7-18]()

---

# Page: Gradio Web Interface

# Gradio Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/f5_tts/infer/SHARED.md](src/f5_tts/infer/SHARED.md)
- [src/f5_tts/infer/infer_gradio.py](src/f5_tts/infer/infer_gradio.py)
- [src/f5_tts/infer/utils_infer.py](src/f5_tts/infer/utils_infer.py)

</details>



The Gradio Web Interface provides a browser-based interface for F5-TTS inference, implemented in `infer_gradio.py`. The interface consists of four main tabs wrapped in a `gr.TabbedInterface` and supports multiple model backends for text-to-speech generation.

## System Architecture

The interface is organized into four main `gr.Blocks` applications that handle different functionality:

```mermaid
flowchart TD
    subgraph "Main Application (app)"
        ModelSelect["choose_tts_model<br>gr.Radio"]
        CustomConfig["custom_ckpt_path<br>custom_vocab_path<br>custom_model_cfg"]
        
        subgraph "Tab Applications"
            app_tts["app_tts<br>Basic TTS Interface"]
            app_multistyle["app_multistyle<br>Multi-Style Generation"]
            app_chat["app_chat<br>Voice Chat Interface"]
            app_credits["app_credits<br>Credits Page"]
        end
        
        ModelSelect --> app_tts
        ModelSelect --> app_multistyle
        ModelSelect --> app_chat
        CustomConfig --> app_tts
        CustomConfig --> app_multistyle
        CustomConfig --> app_chat
    end
    
    subgraph "Model State Management"
        F5TTS_ema_model["F5TTS_ema_model<br>load_f5tts()"]
        E2TTS_ema_model["E2TTS_ema_model<br>load_e2tts()"]
        custom_ema_model["custom_ema_model<br>load_custom()"]
        chat_model_state["chat_model_state<br>AutoModelForCausalLM"]
        vocoder["vocoder<br>load_vocoder()"]
    end
    
    subgraph "Core Functions"
        infer["infer()<br>@gpu_decorator<br>@lru_cache"]
        basic_tts["basic_tts()<br>@gpu_decorator"]
        generate_multistyle_speech["generate_multistyle_speech()<br>@gpu_decorator"]
        chat_model_inference["chat_model_inference()<br>@gpu_decorator"]
    end
    
    app_tts --> basic_tts
    app_multistyle --> generate_multistyle_speech
    app_chat --> chat_model_inference
    
    basic_tts --> infer
    generate_multistyle_speech --> infer
    chat_model_inference --> infer
    
    infer --> F5TTS_ema_model
    infer --> E2TTS_ema_model
    infer --> custom_ema_model
    infer --> vocoder
```

Sources: [src/f5_tts/infer/infer_gradio.py:943-1076](), [src/f5_tts/infer/infer_gradio.py:212-336](), [src/f5_tts/infer/infer_gradio.py:372-726](), [src/f5_tts/infer/infer_gradio.py:728-931]()

## Model Selection and Loading

The interface uses a `gr.Radio` component (`choose_tts_model`) for model selection, with state management through global variables:

| Model Variable | Loading Function | Configuration |
|----------------|------------------|---------------|
| `F5TTS_ema_model` | `load_f5tts()` | `DEFAULT_TTS_MODEL_CFG` |
| `E2TTS_ema_model` | `load_e2tts()` | Hardcoded E2-TTS config |
| `custom_ema_model` | `load_custom()` | User-specified config |

```mermaid
flowchart TD
    subgraph "Model Selection Flow"
        switch_tts_model["switch_tts_model()<br>Radio change handler"]
        
        subgraph "Model Options"
            DEFAULT_TTS_MODEL["DEFAULT_TTS_MODEL<br>'F5-TTS_v1'"]
            E2TTS["'E2-TTS'"]
            Custom["'Custom'"]
        end
        
        switch_tts_model --> DEFAULT_TTS_MODEL
        switch_tts_model --> E2TTS
        switch_tts_model --> Custom
        
        Custom --> custom_ckpt_path["custom_ckpt_path<br>gr.Dropdown"]
        Custom --> custom_vocab_path["custom_vocab_path<br>gr.Dropdown"]
        Custom --> custom_model_cfg["custom_model_cfg<br>gr.Dropdown"]
    end
    
    subgraph "Model Loading Functions"
        load_f5tts["load_f5tts()<br>DiT + DEFAULT_TTS_MODEL_CFG"]
        load_e2tts["load_e2tts()<br>UNetT + E2TTS config"]
        load_custom["load_custom()<br>DiT + custom params"]
        
        load_f5tts --> load_model["load_model()<br>from utils_infer"]
        load_e2tts --> load_model
        load_custom --> load_model
        
        load_model --> CFM["CFM wrapper<br>with transformer backend"]
    end
    
    DEFAULT_TTS_MODEL --> load_f5tts
    E2TTS --> load_e2tts
    Custom --> load_custom
    
    subgraph "Model State"
        tts_model_choice["tts_model_choice<br>Global variable"]
        pre_custom_path["pre_custom_path<br>Caching variable"]
        last_used_custom["last_used_custom<br>File cache"]
    end
    
    switch_tts_model --> tts_model_choice
    load_custom --> pre_custom_path
    Custom --> last_used_custom
```

Sources: [src/f5_tts/infer/infer_gradio.py:65-92](), [src/f5_tts/infer/infer_gradio.py:974-1071](), [src/f5_tts/infer/infer_gradio.py:50-57]()

## Basic TTS Interface (`app_tts`)

The Basic TTS interface is implemented as a `gr.Blocks` application with core functionality centered around the `basic_tts()` function:

```mermaid
flowchart TD
    subgraph "Input Components"
        ref_audio_input["ref_audio_input<br>gr.Audio(type='filepath')"]
        gen_text_input["gen_text_input<br>gr.Textbox(lines=10)"]
        gen_text_file["gen_text_file<br>gr.File(.txt)"]
        
        subgraph "Advanced Settings"
            ref_text_input["ref_text_input<br>gr.Textbox"]
            ref_text_file["ref_text_file<br>gr.File(.txt)"]
            randomize_seed["randomize_seed<br>gr.Checkbox"]
            seed_input["seed_input<br>gr.Number"]
            remove_silence["remove_silence<br>gr.Checkbox"]
            speed_slider["speed_slider<br>gr.Slider(0.3-2.0)"]
            nfe_slider["nfe_slider<br>gr.Slider(4-64)"]
            cross_fade_duration_slider["cross_fade_duration_slider<br>gr.Slider(0.0-1.0)"]
        end
    end
    
    subgraph "Processing Pipeline"
        basic_tts["basic_tts()<br>@gpu_decorator"]
        infer["infer()<br>@lru_cache @gpu_decorator"]
        
        basic_tts --> infer
        
        subgraph "infer() Internal Flow"
            preprocess_ref_audio_text["preprocess_ref_audio_text()<br>Audio preprocessing"]
            model_selection["Model selection<br>F5TTS/E2TTS/Custom"]
            infer_process["infer_process()<br>Main inference"]
            remove_silence_for_generated_wav["remove_silence_for_generated_wav()<br>Optional"]
            save_spectrogram["save_spectrogram()<br>Visualization"]
        end
        
        infer --> preprocess_ref_audio_text
        preprocess_ref_audio_text --> model_selection
        model_selection --> infer_process
        infer_process --> remove_silence_for_generated_wav
        infer_process --> save_spectrogram
    end
    
    subgraph "Output Components"
        audio_output["audio_output<br>gr.Audio"]
        spectrogram_output["spectrogram_output<br>gr.Image"]
    end
    
    generate_btn["generate_btn<br>gr.Button('Synthesize')"]
    load_text_from_file["load_text_from_file()<br>@gpu_decorator"]
    
    ref_audio_input --> basic_tts
    gen_text_input --> basic_tts
    gen_text_file --> load_text_from_file
    load_text_from_file --> gen_text_input
    ref_text_file --> load_text_from_file
    load_text_from_file --> ref_text_input
    generate_btn --> basic_tts
    basic_tts --> audio_output
    basic_tts --> spectrogram_output
```

The `infer()` function includes sophisticated caching via `@lru_cache(maxsize=1000)` and requires hashable parameters. Key processing steps:

| Function | Purpose | Location |
|----------|---------|----------|
| `preprocess_ref_audio_text()` | Audio preprocessing and ASR | `utils_infer.py:296-376` |
| `infer_process()` | Main TTS pipeline | `utils_infer.py:382-427` |
| `remove_silence_for_generated_wav()` | Post-processing | `utils_infer.py:585-594` |
| `save_spectrogram()` | Visualization | `utils_infer.py:600-605` |

Sources: [src/f5_tts/infer/infer_gradio.py:212-336](), [src/f5_tts/infer/infer_gradio.py:133-209](), [src/f5_tts/infer/infer_gradio.py:275-301]()

## Multi-Style Speech Generation (`app_multistyle`)

The Multi-Style interface uses dynamic speech type management with up to 100 speech types (`max_speech_types`):

```mermaid
flowchart TD
    subgraph "Dynamic Speech Type Management"
        speech_type_rows["speech_type_rows[]<br>gr.Row(visible=False)"]
        speech_type_names["speech_type_names[]<br>gr.Textbox"]
        speech_type_audios["speech_type_audios[]<br>gr.Audio"]
        speech_type_ref_texts["speech_type_ref_texts[]<br>gr.Textbox"]
        speech_type_seeds["speech_type_seeds[]<br>gr.Slider(-1-999)"]
        speech_type_speeds["speech_type_speeds[]<br>gr.Slider(0.3-2.0)"]
        speech_type_insert_btns["speech_type_insert_btns[]<br>gr.Button"]
        speech_type_delete_btns["speech_type_delete_btns[]<br>gr.Button"]
        
        regular_row["regular_row<br>First type (always visible)"]
        add_speech_type_btn["add_speech_type_btn<br>gr.Button"]
        speech_type_count["speech_type_count<br>Global counter"]
        
        add_speech_type_btn --> add_speech_type_fn["add_speech_type_fn()<br>Makes next row visible"]
        add_speech_type_fn --> speech_type_count
        speech_type_delete_btns --> delete_speech_type_fn["delete_speech_type_fn()<br>Hides row"]
    end
    
    subgraph "Text Processing Pipeline"
        gen_text_input_multistyle["gen_text_input_multistyle<br>gr.Textbox with placeholder"]
        parse_speechtypes_text["parse_speechtypes_text()<br>Regex parsing"]
        generate_multistyle_speech["generate_multistyle_speech()<br>@gpu_decorator"]
        
        gen_text_input_multistyle --> parse_speechtypes_text
        parse_speechtypes_text --> generate_multistyle_speech
        
        subgraph "Speech Type Parsing"
            pattern["Pattern: r'(\{.*?\})'"]
            segments["segments[]<br>List of dicts"]
            current_type_dict["current_type_dict<br>{'name', 'seed', 'speed', 'text'}"]
        end
        
        parse_speechtypes_text --> pattern
        pattern --> segments
        segments --> current_type_dict
    end
    
    subgraph "Audio Generation Loop"
        speech_types["speech_types<br>OrderedDict"]
        inference_meta_data["inference_meta_data<br>Cherry-pick info"]
        generated_audio_segments["generated_audio_segments[]<br>Audio chunks"]
        
        generate_multistyle_speech --> speech_types
        speech_types --> infer["infer()<br>Per segment"]
        infer --> generated_audio_segments
        generated_audio_segments --> np_concatenate["np.concatenate()<br>Final audio"]
        infer --> inference_meta_data
    end
    
    subgraph "Validation and UI Logic"
        validate_speech_types["validate_speech_types()<br>Check missing types"]
        make_insert_speech_type_fn["make_insert_speech_type_fn()<br>Insert label factory"]
        
        validate_speech_types --> generate_multistyle_btn["generate_multistyle_btn<br>gr.Button state"]
        speech_type_insert_btns --> make_insert_speech_type_fn
        make_insert_speech_type_fn --> gen_text_input_multistyle
    end
```

Text format supports two syntax styles:
1. Simple: `{Regular} Hello there!`
2. Advanced: `{"name": "Speaker1", "seed": 42, "speed": 1.2} Hello there!`

The `parse_speechtypes_text()` function uses regex pattern `r"(\{.*?\})"` to split text and extract speech type configurations.

Sources: [src/f5_tts/infer/infer_gradio.py:372-726](), [src/f5_tts/infer/infer_gradio.py:338-369](), [src/f5_tts/infer/infer_gradio.py:599-679]()

## Voice Chat Interface (`app_chat`)

The Voice Chat interface integrates TTS with Large Language Models through state management and sequential processing:

```mermaid
flowchart TD
    subgraph "Chat Model Management"
        chat_model_name_list["chat_model_name_list<br>['Qwen/Qwen2.5-3B-Instruct', 'microsoft/Phi-4-mini-instruct']"]
        chat_model_name_input["chat_model_name_input<br>gr.Dropdown"]
        load_chat_model_btn["load_chat_model_btn<br>gr.Button"]
        load_chat_model["load_chat_model()<br>@gpu_decorator"]
        
        chat_model_name_input --> load_chat_model_btn
        load_chat_model_btn --> load_chat_model
        
        subgraph "Global Chat State"
            chat_model_state["chat_model_state<br>AutoModelForCausalLM"]
            chat_tokenizer_state["chat_tokenizer_state<br>AutoTokenizer"]
        end
        
        load_chat_model --> chat_model_state
        load_chat_model --> chat_tokenizer_state
    end
    
    subgraph "Conversation Interface"
        chat_interface_container["chat_interface_container<br>gr.Column"]
        chatbot_interface["chatbot_interface<br>gr.Chatbot(type='messages')"]
        
        subgraph "Input Methods"
            audio_input_chat["audio_input_chat<br>gr.Microphone"]
            text_input_chat["text_input_chat<br>gr.Textbox"]
            send_btn_chat["send_btn_chat<br>gr.Button"]
        end
        
        subgraph "Voice Configuration"
            ref_audio_chat["ref_audio_chat<br>gr.Audio"]
            ref_text_chat["ref_text_chat<br>gr.Textbox"]
            system_prompt_chat["system_prompt_chat<br>gr.Textbox"]
            randomize_seed_chat["randomize_seed_chat<br>gr.Checkbox"]
            seed_input_chat["seed_input_chat<br>gr.Number"]
            remove_silence_chat["remove_silence_chat<br>gr.Checkbox"]
        end
        
        audio_output_chat["audio_output_chat<br>gr.Audio(autoplay=True)"]
        clear_btn_chat["clear_btn_chat<br>gr.Button"]
    end
    
    subgraph "Processing Pipeline"
        process_audio_input["process_audio_input()<br>@gpu_decorator<br>Handle user input"]
        generate_text_response["generate_text_response()<br>@gpu_decorator<br>LLM inference"]
        generate_audio_response["generate_audio_response()<br>@gpu_decorator<br>TTS synthesis"]
        chat_model_inference["chat_model_inference()<br>@gpu_decorator<br>Qwen inference"]
        
        process_audio_input --> generate_text_response
        generate_text_response --> generate_audio_response
        generate_text_response --> chat_model_inference
        generate_audio_response --> infer["infer()<br>TTS generation"]
    end
    
    subgraph "Event Handling"
        user_operations["user_operations<br>[audio_input_chat.stop_recording,<br>text_input_chat.submit,<br>send_btn_chat.click]"]
        clear_operations["clear_operations<br>[clear_btn_chat.click,<br>system_prompt_chat.change,<br>chatbot_interface.clear]"]
        
        user_operations --> process_audio_input
        clear_operations --> clear_conversation["clear_conversation()<br>Reset state"]
    end
```

The conversation flow uses method chaining with `.then()` for sequential processing:

1. **User Input**: `audio_input_chat.stop_recording` → `process_audio_input()`
2. **LLM Response**: `generate_text_response()` → `chat_model_inference()`
3. **TTS Generation**: `generate_audio_response()` → `infer()`
4. **Cleanup**: Lambda function clears input fields

The `chat_model_inference()` function uses `transformers` pipeline with:
- `tokenizer.apply_chat_template()` for message formatting
- `model.generate()` with temperature=0.7, top_p=0.95, max_new_tokens=512

Sources: [src/f5_tts/infer/infer_gradio.py:728-931](), [src/f5_tts/infer/infer_gradio.py:99-118](), [src/f5_tts/infer/infer_gradio.py:837-887]()

## Technical Implementation Details

### Core Inference Pipeline

The `infer()` function [src/f5_tts/infer/infer_gradio.py:133-209]() serves as the main inference coordinator with several key features:

```mermaid
flowchart TD
    subgraph "infer() Function Architecture"
        cache_decorator["@lru_cache(maxsize=1000)<br>Parameter caching"]
        gpu_decorator["@gpu_decorator<br>HF Spaces GPU allocation"]
        
        subgraph "Input Validation"
            validate_ref_audio["if not ref_audio_orig:<br>gr.Warning()"]
            validate_gen_text["if not gen_text.strip():<br>gr.Warning()"]
            validate_seed["if seed < 0 or seed > 2**31-1:<br>np.random.randint()"]
        end
        
        subgraph "Model Selection Logic"
            model_switch["if model == DEFAULT_TTS_MODEL:<br>ema_model = F5TTS_ema_model"]
            e2tts_load["elif model == 'E2-TTS':<br>load E2TTS_ema_model if None"]
            custom_load["elif isinstance(model, tuple):<br>load custom_ema_model"]
        end
        
        subgraph "Processing Pipeline"
            preprocess["preprocess_ref_audio_text()<br>Audio + ASR"]
            infer_process["infer_process()<br>Main generation"]
            remove_silence_opt["if remove_silence:<br>remove_silence_for_generated_wav()"]
            save_spec["save_spectrogram()<br>Visualization"]
        end
        
        cache_decorator --> gpu_decorator
        gpu_decorator --> validate_ref_audio
        validate_ref_audio --> validate_gen_text
        validate_gen_text --> validate_seed
        validate_seed --> model_switch
        model_switch --> e2tts_load
        e2tts_load --> custom_load
        custom_load --> preprocess
        preprocess --> infer_process
        infer_process --> remove_silence_opt
        remove_silence_opt --> save_spec
        save_spec --> return_tuple["(final_sample_rate, final_wave),<br>spectrogram_path, ref_text, used_seed"]
    end
```

### Model Loading and State Management

The interface maintains model state through global variables with lazy loading:

| Global Variable | Type | Loading Strategy |
|----------------|------|------------------|
| `F5TTS_ema_model` | `CFM` | Eager loading at startup |
| `E2TTS_ema_model` | `CFM` | Lazy loading on first use |
| `custom_ema_model` | `CFM` | Lazy loading with path caching |
| `vocoder` | `Vocos` | Eager loading at startup |
| `chat_model_state` | `AutoModelForCausalLM` | User-triggered loading |
| `chat_tokenizer_state` | `AutoTokenizer` | User-triggered loading |

### Utility Functions and Decorators

Key utility functions bridge the interface with the core inference system:

```mermaid
flowchart LR
    subgraph "Decorator Functions"
        gpu_decorator["gpu_decorator()<br>spaces.GPU wrapper"]
        lru_cache["@lru_cache(maxsize=1000)<br>Result caching"]
    end
    
    subgraph "File Handling"
        load_text_from_file["load_text_from_file()<br>@gpu_decorator"]
        tempfile_kwargs["tempfile_kwargs<br>Platform compatibility"]
    end
    
    subgraph "UI State Management"
        switch_tts_model["switch_tts_model()<br>Model selection handler"]
        set_custom_model["set_custom_model()<br>Custom model persistence"]
        load_last_used_custom["load_last_used_custom()<br>Cache retrieval"]
    end
    
    subgraph "Validation Logic"
        validate_speech_types["validate_speech_types()<br>Multi-style validation"]
        make_insert_speech_type_fn["make_insert_speech_type_fn()<br>Closure factory"]
    end
    
    USING_SPACES["USING_SPACES<br>Global flag"] --> gpu_decorator
    gpu_decorator --> load_text_from_file
    
    switch_tts_model --> set_custom_model
    set_custom_model --> load_last_used_custom
    
    validate_speech_types --> make_insert_speech_type_fn
```

Sources: [src/f5_tts/infer/infer_gradio.py:31-46](), [src/f5_tts/infer/infer_gradio.py:974-992](), [src/f5_tts/infer/infer_gradio.py:122-128]()

## Deployment and CLI Integration

The Gradio interface supports multiple deployment modes through the `main()` function and click command-line interface:

```mermaid
flowchart TD
    subgraph "Entry Points"
        cli_entry["f5-tts_infer-gradio<br>Console script"]
        direct_run["if __name__ == '__main__':<br>main() or app.queue().launch()"]
        import_usage["from f5_tts.infer.infer_gradio import app<br>Programmatic usage"]
    end
    
    subgraph "CLI Configuration"
        click_command["@click.command()"]
        
        subgraph "Click Options"
            port_option["@click.option('--port', '-p')<br>default=None, type=int"]
            host_option["@click.option('--host', '-H')<br>default=None"]
            share_option["@click.option('--share', '-s')<br>is_flag=True"]
            api_option["@click.option('--api', '-a')<br>default=True, is_flag=True"]
            root_path_option["@click.option('--root_path', '-r')<br>default=None"]
            inbrowser_option["@click.option('--inbrowser', '-i')<br>is_flag=True"]
        end
        
        click_command --> port_option
        click_command --> host_option
        click_command --> share_option
        click_command --> api_option
        click_command --> root_path_option
        click_command --> inbrowser_option
    end
    
    subgraph "Deployment Logic"
        main_function["main(port, host, share, api, root_path, inbrowser)"]
        app_queue["app.queue(api_open=api)"]
        app_launch["app.launch(<br>server_name=host,<br>server_port=port,<br>share=share,<br>show_api=api,<br>root_path=root_path,<br>inbrowser=inbrowser)"]
        
        main_function --> app_queue
        app_queue --> app_launch
    end
    
    subgraph "Environment Detection"
        USING_SPACES_check["if not USING_SPACES:<br>main()"]
        spaces_launch["else:<br>app.queue().launch()"]
        
        USING_SPACES_check --> main_function
        USING_SPACES_check --> spaces_launch
    end
    
    cli_entry --> click_command
    click_command --> main_function
    direct_run --> USING_SPACES_check
    import_usage --> app["gr.TabbedInterface<br>app object"]
```

### Environment-Specific Behavior

The interface adapts to different deployment environments:

| Environment | Detection | Behavior |
|-------------|-----------|----------|
| Local Development | `USING_SPACES = False` | Full CLI options, custom models enabled |
| Hugging Face Spaces | `USING_SPACES = True` | Simplified UI, custom models disabled |
| Production | User-configured | Configurable via CLI options |

### Configuration Management

The interface includes persistent configuration for custom models:

```mermaid
flowchart LR
    subgraph "Configuration Files"
        last_used_custom["last_used_custom<br>files('f5_tts').joinpath('infer/.cache/last_used_custom_model_info_v1.txt')"]
        cache_directory["Cache Directory<br>.cache/ auto-created"]
    end
    
    subgraph "Configuration Functions"
        load_last_used_custom["load_last_used_custom()<br>Read cached config"]
        set_custom_model["set_custom_model()<br>Write config to file"]
        DEFAULT_TTS_MODEL_CFG["DEFAULT_TTS_MODEL_CFG<br>Fallback configuration"]
    end
    
    last_used_custom --> load_last_used_custom
    load_last_used_custom --> DEFAULT_TTS_MODEL_CFG
    set_custom_model --> last_used_custom
    
    subgraph "Model Configuration Format"
        config_format["Line 1: checkpoint_path<br>Line 2: vocab_path<br>Line 3: model_config_json"]
    end
    
    set_custom_model --> config_format
    load_last_used_custom --> config_format
```

Sources: [src/f5_tts/infer/infer_gradio.py:1079-1121](), [src/f5_tts/infer/infer_gradio.py:963-992](), [src/f5_tts/infer/infer_gradio.py:23-28]()

## Language Support

The Gradio interface supports multiple languages through different model checkpoints:

- The default models (F5-TTS v1 and E2-TTS) support English and Chinese
- Custom models can be loaded to support additional languages

A comprehensive list of community-contributed models for different languages is available in the `SHARED.md` file, including models for:
- Finnish
- French
- Hindi
- Italian
- Japanese
- Russian
- Spanish

Users can load these models through the Custom model option when running the interface locally.

Sources: [src/f5_tts/infer/SHARED.md](), [src/f5_tts/infer/infer_gradio.py:73-81]()

## Conclusion

The Gradio Web Interface provides a versatile and user-friendly way to interact with the F5-TTS system. It offers capabilities ranging from basic text-to-speech generation to advanced multi-style speech and interactive voice chat. The interface is designed to be accessible to users with varying levels of technical expertise while providing access to the powerful underlying TTS models.

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/f5_tts/api.py](src/f5_tts/api.py)
- [src/f5_tts/infer/examples/basic/basic.toml](src/f5_tts/infer/examples/basic/basic.toml)
- [src/f5_tts/infer/examples/multi/story.toml](src/f5_tts/infer/examples/multi/story.toml)
- [src/f5_tts/infer/examples/multi/story.txt](src/f5_tts/infer/examples/multi/story.txt)
- [src/f5_tts/infer/infer_cli.py](src/f5_tts/infer/infer_cli.py)

</details>



The Command Line Interface (CLI) provides a powerful batch processing system for F5-TTS inference, supporting advanced features like multi-voice generation, configuration file management, and automated audio processing. This interface is designed for production workflows, automated scripting, and scenarios requiring precise control over inference parameters.

For interactive development and experimentation, see [Gradio Web Interface](#3.1). For programmatic integration, see [Python API](#3.3). For production deployment options, see [Deployment](#5).

## CLI Architecture Overview

The CLI system is built around the `infer_cli.py` module, which orchestrates model loading, configuration management, and batch inference processing. The architecture supports both single-voice and multi-voice generation through a flexible configuration system.

### Core CLI Workflow

```mermaid
graph TB
    subgraph "CLI Entry Point"
        cli["infer_cli.py"]
        args["argparse.ArgumentParser"]
        config["TOML Configuration"]
    end
    
    subgraph "Configuration Processing"
        merge["Config Merge Logic"]
        validation["Parameter Validation"]
        paths["Path Resolution"]
    end
    
    subgraph "Model Loading"
        model_cfg["OmegaConf Model Config"]
        model_cls["get_class() Dynamic Import"]
        ckpt_file["Checkpoint Loading"]
        vocoder["load_vocoder()"]
        ema_model["load_model()"]
    end
    
    subgraph "Inference Processing"
        voices["Voice Configuration"]
        chunks["Text Chunking"]
        infer_process["infer_process()"]
        audio_segments["Audio Generation"]
    end
    
    subgraph "Output Management"
        concat["np.concatenate()"]
        save_chunk["Chunk Saving"]
        final_output["Final Audio Output"]
    end
    
    cli --> args
    cli --> config
    args --> merge
    config --> merge
    merge --> validation
    validation --> paths
    paths --> model_cfg
    model_cfg --> model_cls
    model_cls --> ckpt_file
    ckpt_file --> ema_model
    paths --> vocoder
    ema_model --> voices
    voices --> chunks
    chunks --> infer_process
    infer_process --> audio_segments
    audio_segments --> concat
    audio_segments --> save_chunk
    concat --> final_output
```

Sources: [src/f5_tts/infer/infer_cli.py:1-383]()

## Configuration System

The CLI uses a hierarchical configuration system combining TOML files and command-line arguments, where command-line arguments override configuration file values.

### Configuration File Structure

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        toml["TOML Config File"]
        basic["Basic Configuration"]
        voices["Multi-Voice Configuration"]
        override["CLI Arguments Override"]
    end
    
    subgraph "Basic Parameters"
        model["model = 'F5TTS_v1_Base'"]
        ref_audio["ref_audio = 'path/to/ref.wav'"]
        ref_text["ref_text = 'reference text'"]
        gen_text["gen_text = 'generate text'"]
        output_dir["output_dir = 'tests'"]
    end
    
    subgraph "Voice Sections"
        voice_main["[voices.main]"]
        voice_custom["[voices.custom_voice]"]
        voice_params["ref_audio, ref_text, speed"]
    end
    
    subgraph "Advanced Options"
        remove_silence["remove_silence = true"]
        save_chunk["save_chunk = false"]
        vocoder_name["vocoder_name = 'vocos'"]
        target_rms["target_rms = 0.1"]
    end
    
    toml --> basic
    toml --> voices
    basic --> model
    basic --> ref_audio
    basic --> ref_text
    basic --> gen_text
    basic --> output_dir
    voices --> voice_main
    voices --> voice_custom
    voice_custom --> voice_params
    toml --> remove_silence
    toml --> save_chunk
    toml --> vocoder_name
    toml --> target_rms
    override --> toml
```

Sources: [src/f5_tts/infer/examples/basic/basic.toml:1-12](), [src/f5_tts/infer/examples/multi/story.toml:1-21]()

### Configuration Loading Process

The CLI implements a sophisticated parameter resolution system that merges configuration files with command-line arguments:

| Parameter | CLI Argument | Config Key | Default Value |
|-----------|-------------|------------|---------------|
| Model | `--model` | `model` | `F5TTS_v1_Base` |
| Reference Audio | `--ref_audio` | `ref_audio` | `infer/examples/basic/basic_ref_en.wav` |
| Reference Text | `--ref_text` | `ref_text` | Auto-transcribed if empty |
| Generation Text | `--gen_text` | `gen_text` | - |
| Output Directory | `--output_dir` | `output_dir` | `tests` |
| Vocoder | `--vocoder_name` | `vocoder_name` | `vocos` |
| NFE Steps | `--nfe_step` | `nfe_step` | `32` |
| CFG Strength | `--cfg_strength` | `cfg_strength` | `2.0` |

Sources: [src/f5_tts/infer/infer_cli.py:187-223]()

## Command-Line Arguments

The CLI provides comprehensive argument parsing through `argparse.ArgumentParser`, supporting both basic and advanced inference parameters.

### Essential Arguments

```bash
# Basic usage
python infer_cli.py --ref_audio ref.wav --ref_text "reference text" --gen_text "generate this"

# Model selection
python infer_cli.py --model F5TTS_v1_Base --vocoder_name vocos

# File-based input
python infer_cli.py --gen_file story.txt --config story.toml
```

### Advanced Parameters

| Argument | Type | Description |
|----------|------|-------------|
| `--nfe_step` | int | Number of function evaluation steps (denoising) |
| `--cfg_strength` | float | Classifier-free guidance strength |
| `--sway_sampling_coef` | float | Sway sampling coefficient |
| `--speed` | float | Audio generation speed multiplier |
| `--fix_duration` | float | Fix total duration in seconds |
| `--target_rms` | float | Output loudness normalization |
| `--cross_fade_duration` | float | Cross-fade duration between segments |

### Output Control Arguments

| Argument | Type | Description |
|----------|------|-------------|
| `--save_chunk` | flag | Save individual audio chunks |
| `--remove_silence` | flag | Remove long silence from output |
| `--no_legacy_text` | flag | Disable ASCII transliteration for filenames |

Sources: [src/f5_tts/infer/infer_cli.py:35-177]()

## Multi-Voice Processing

The CLI supports sophisticated multi-voice generation through voice tags in text and voice configuration sections.

### Voice Tag Processing

```mermaid
graph TB
    subgraph "Text Processing"
        gen_text["Input Text"]
        regex_split["re.split(r'(?=\\[\\w+\\])', gen_text)"]
        chunks["Text Chunks"]
        voice_match["re.match(r'\\[(\\w+)\\]', text)"]
    end
    
    subgraph "Voice Resolution"
        voice_config["voices[voice_name]"]
        main_voice["voices['main']"]
        fallback["Default to 'main'"]
    end
    
    subgraph "Voice Processing"
        ref_audio["voices[voice]['ref_audio']"]
        ref_text["voices[voice]['ref_text']"]
        speed_override["voices[voice].get('speed', speed)"]
        preprocess["preprocess_ref_audio_text()"]
    end
    
    subgraph "Audio Generation"
        infer_process_call["infer_process()"]
        audio_segment["Generated Audio Segment"]
        segment_list["generated_audio_segments[]"]
    end
    
    gen_text --> regex_split
    regex_split --> chunks
    chunks --> voice_match
    voice_match --> voice_config
    voice_config --> main_voice
    main_voice --> fallback
    voice_config --> ref_audio
    voice_config --> ref_text
    voice_config --> speed_override
    ref_audio --> preprocess
    ref_text --> preprocess
    preprocess --> infer_process_call
    infer_process_call --> audio_segment
    audio_segment --> segment_list
```

Sources: [src/f5_tts/infer/infer_cli.py:302-366]()

### Voice Configuration Format

Voice configurations are defined in TOML format with per-voice parameters:

```toml
[voices.narrator]
ref_audio = "narrator.wav"
ref_text = "Narrator voice reference"
speed = 1.0

[voices.character]
ref_audio = "character.wav"
ref_text = "Character voice reference"
speed = 0.8
```

Text uses voice tags to switch between voices:
```
[narrator]Once upon a time, there was a character who said [character]Hello, world![narrator] And that was the end.
```

Sources: [src/f5_tts/infer/examples/multi/story.toml:13-21](), [src/f5_tts/infer/examples/multi/story.txt:1-1]()

## Model Loading and Inference

The CLI implements a comprehensive model loading system that supports multiple model architectures and checkpoint formats.

### Model Loading Pipeline

```mermaid
graph TB
    subgraph "Model Configuration"
        model_name["model = 'F5TTS_v1_Base'"]
        model_cfg["OmegaConf.load(model_config.yaml)"]
        model_cls["get_class(f'f5_tts.model.{backbone}')"]
        model_arc["model_cfg.model.arch"]
    end
    
    subgraph "Checkpoint Resolution"
        ckpt_file["ckpt_file parameter"]
        repo_name["repo_name = 'F5-TTS'"]
        ckpt_step["ckpt_step = 1250000"]
        ckpt_type["ckpt_type = 'safetensors'"]
        cached_path["cached_path(hf://SWivid/{repo}/{model}/model_{step}.{type})"]
    end
    
    subgraph "Vocoder Loading"
        vocoder_name["vocoder_name = 'vocos'"]
        vocoder_local["load_vocoder_from_local"]
        vocoder_path["vocoder_local_path"]
        load_vocoder["load_vocoder()"]
    end
    
    subgraph "Model Instantiation"
        load_model["load_model()"]
        ema_model["EMA Model Instance"]
        device_config["device configuration"]
    end
    
    model_name --> model_cfg
    model_cfg --> model_cls
    model_cfg --> model_arc
    ckpt_file --> cached_path
    repo_name --> cached_path
    ckpt_step --> cached_path
    ckpt_type --> cached_path
    vocoder_name --> load_vocoder
    vocoder_local --> load_vocoder
    vocoder_path --> load_vocoder
    model_cls --> load_model
    model_arc --> load_model
    cached_path --> load_model
    load_vocoder --> ema_model
    load_model --> ema_model
    device_config --> ema_model
```

Sources: [src/f5_tts/infer/infer_cli.py:268-296]()

### Supported Models and Configurations

| Model | Repository | Checkpoint Step | Format | Vocoder |
|-------|------------|-----------------|---------|---------|
| `F5TTS_v1_Base` | `F5-TTS` | 1250000 | safetensors | vocos |
| `F5TTS_Base` | `F5-TTS` | 1200000 | safetensors/pt | vocos/bigvgan |
| `E2TTS_Base` | `E2-TTS` | 1200000 | safetensors | vocos |

Sources: [src/f5_tts/infer/infer_cli.py:274-289]()

## Output Management

The CLI provides sophisticated output management capabilities including chunk saving, silence removal, and file naming conventions.

### Output File Structure

```mermaid
graph TB
    subgraph "Output Configuration"
        output_dir["output_dir = 'tests'"]
        output_file["output_file = 'infer_cli_timestamp.wav'"]
        wave_path["Path(output_dir) / output_file"]
    end
    
    subgraph "Chunk Management"
        save_chunk["--save_chunk flag"]
        output_chunk_dir["output_dir/filename_chunks/"]
        chunk_naming["'{index}_{text_preview}.wav'"]
        legacy_text["--no_legacy_text flag"]
        unidecode["unidecode(gen_text)"]
    end
    
    subgraph "Audio Processing"
        audio_segments["generated_audio_segments[]"]
        concatenate["np.concatenate()"]
        final_wave["final_wave"]
        soundfile["sf.write()"]
    end
    
    subgraph "Post-processing"
        remove_silence["--remove_silence flag"]
        silence_removal["remove_silence_for_generated_wav()"]
        final_output["Final Audio File"]
    end
    
    output_dir --> wave_path
    output_file --> wave_path
    save_chunk --> output_chunk_dir
    save_chunk --> chunk_naming
    legacy_text --> unidecode
    unidecode --> chunk_naming
    audio_segments --> concatenate
    concatenate --> final_wave
    final_wave --> soundfile
    soundfile --> remove_silence
    remove_silence --> silence_removal
    silence_removal --> final_output
```

Sources: [src/f5_tts/infer/infer_cli.py:244-379]()

### Chunk Saving Features

When `--save_chunk` is enabled, individual audio segments are saved with descriptive filenames:

```
tests/output_chunks/
├── 0_Once upon a time, there was a character who said.wav
├── 1_Hello, world!.wav
└── 2_And that was the end..wav
```

Text previews are limited to 200 characters and optionally converted to ASCII using `unidecode` for legacy compatibility.

Sources: [src/f5_tts/infer/infer_cli.py:357-366]()

## Usage Examples

### Basic Single-Voice Generation

```bash
python infer_cli.py \
    --ref_audio reference.wav \
    --ref_text "This is the reference text" \
    --gen_text "Generate this new speech" \
    --output_dir results \
    --output_file generated.wav
```

### Multi-Voice Story Generation

```bash
python infer_cli.py \
    --config story.toml \
    --gen_file story.txt \
    --save_chunk \
    --remove_silence
```

### Advanced Parameter Tuning

```bash
python infer_cli.py \
    --model F5TTS_v1_Base \
    --vocoder_name vocos \
    --nfe_step 16 \
    --cfg_strength 1.5 \
    --speed 1.2 \
    --target_rms 0.15 \
    --cross_fade_duration 0.1
```

Sources: [src/f5_tts/infer/infer_cli.py:1-383](), [src/f5_tts/infer/examples/basic/basic.toml:1-12](), [src/f5_tts/infer/examples/multi/story.toml:1-21]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/f5_tts/api.py](src/f5_tts/api.py)
- [src/f5_tts/infer/infer_cli.py](src/f5_tts/infer/infer_cli.py)

</details>



This document provides a comprehensive reference for the F5TTS Python API, which allows developers to integrate F5-TTS text-to-speech capabilities into their applications. For information about command-line and web interfaces, see [Command Line Interface](#3.2) and [Gradio Web Interface](#3.1).

## Core API Class

The `F5TTS` class serves as the primary entry point for all text-to-speech operations. It provides methods for model initialization, inference, and output management.

### F5TTS Class Structure

```mermaid
classDiagram
    class F5TTS {
        -ema_model
        -vocoder
        -mel_spec_type: str
        -target_sample_rate: int
        -ode_method: str
        -use_ema: bool
        -device: str
        -seed: int
        +__init__(model, ckpt_file, vocab_file, ode_method, use_ema, vocoder_local_path, device, hf_cache_dir)
        +transcribe(ref_audio, language)
        +export_wav(wav, file_wave, remove_silence)
        +export_spectrogram(spec, file_spec)
        +infer(ref_file, ref_text, gen_text, ...)
    }
    
    class utils_infer {
        +load_model(model_cls, model_arch, ckpt_file, mel_spec_type, vocab_file, ode_method, use_ema, device)
        +load_vocoder(vocoder_name, is_local, local_path, device, hf_cache_dir)
        +infer_process(ref_file, ref_text, gen_text, model, vocoder, mel_spec_type, ...)
        +preprocess_ref_audio_text(ref_audio, ref_text)
        +transcribe(ref_audio, language)
    }
    
    F5TTS --> utils_infer : uses
```

Sources: [src/f5_tts/api.py:23-149]()

## Initialization

The F5TTS class can be initialized with various parameters to customize the text-to-speech model:

```python
from f5_tts.api import F5TTS

tts = F5TTS(
    model="F5TTS_v1_Base",       # Model configuration
    ckpt_file="",                # Path to model checkpoint (default: download from HF)
    vocab_file="",               # Path to vocabulary file (default: built-in)
    ode_method="euler",          # ODE solving method
    use_ema=True,                # Use EMA model weights
    vocoder_local_path=None,     # Path to local vocoder
    device=None,                 # Computation device (auto-detected if None)
    hf_cache_dir=None            # HuggingFace cache directory
)
```

### Initialization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | str | "F5TTS_v1_Base" | Model configuration name (F5TTS_v1_Base, F5TTS_Base, E2TTS_Base) |
| `ckpt_file` | str | "" | Path to model checkpoint file (downloaded from HF if empty) |
| `vocab_file` | str | "" | Path to vocabulary file (uses built-in if empty) |
| `ode_method` | str | "euler" | ODE solver method for sampling |
| `use_ema` | bool | True | Whether to use EMA model weights |
| `vocoder_local_path` | str | None | Path to local vocoder files |
| `device` | str | None | Computation device (auto-detected if None) |
| `hf_cache_dir` | str | None | HuggingFace cache directory |

The initialization process loads the model configuration from `configs/{model}.yaml`, downloads checkpoints from HuggingFace Hub, and initializes both the EMA model and vocoder.

Sources: [src/f5_tts/api.py:24-84]()

## Core Methods

### Transcription

```python
transcription = tts.transcribe(ref_audio, language=None)
```

Transcribes reference audio using Whisper. This is typically used when you have reference audio but no reference text.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ref_audio` | str | | Path to reference audio file |
| `language` | str | None | Optional language specification |

Returns: Transcribed text (str)

Sources: [src/f5_tts/api.py:86-87](), [src/f5_tts/infer/utils_infer.py:148-179]()

### Inference

```python
wav, sr, spec = tts.infer(
    ref_file,               # Path to reference audio
    ref_text,               # Reference text (transcription)
    gen_text,               # Text to synthesize
    show_info=print,        # Function for displaying progress
    progress=tqdm,          # Progress bar function
    target_rms=0.1,         # Target RMS level
    cross_fade_duration=0.15, # Cross-fade duration between chunks
    sway_sampling_coef=-1,  # Sway sampling coefficient
    cfg_strength=2,         # Classifier-free guidance strength
    nfe_step=32,            # Number of function evaluations (ODE steps)
    speed=1.0,              # Speech speed adjustment
    fix_duration=None,      # Fixed duration in seconds (if specified)
    remove_silence=False,   # Remove silence from output
    file_wave=None,         # Output WAV file path (if saving)
    file_spec=None,         # Output spectrogram image path (if saving)
    seed=None               # Random seed (for reproducibility)
)
```

Generates speech audio from text using a reference voice.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ref_file` | str | | Path to reference audio file |
| `ref_text` | str | | Reference text (transcription of reference audio) |
| `gen_text` | str | | Text to synthesize |
| `show_info` | function | print | Function for displaying progress information |
| `progress` | function | tqdm | Progress bar function |
| `target_rms` | float | 0.1 | Target RMS level for output audio |
| `cross_fade_duration` | float | 0.15 | Cross-fade duration between audio chunks (seconds) |
| `sway_sampling_coef` | float | -1 | Sway sampling coefficient |
| `cfg_strength` | float | 2 | Classifier-free guidance strength |
| `nfe_step` | int | 32 | Number of function evaluations (ODE steps) |
| `speed` | float | 1.0 | Speech speed adjustment |
| `fix_duration` | float | None | Fixed duration in seconds (if specified) |
| `remove_silence` | bool | False | Remove silence from output audio |
| `file_wave` | str | None | Output WAV file path (if saving) |
| `file_spec` | str | None | Output spectrogram image path (if saving) |
| `seed` | int | None | Random seed (for reproducibility) |

Returns:
- `wav`: Generated audio waveform (numpy array)
- `sr`: Sample rate (int)
- `spec`: Generated mel spectrogram (numpy array)

Sources: [src/f5_tts/api.py:98-149](), [src/f5_tts/infer/utils_infer.py:367-412]()

### Output Export

```python
# Export audio to file
tts.export_wav(wav, file_wave, remove_silence=False)

# Export spectrogram to image
tts.export_spectrogram(spec, file_spec)
```

These methods export generated audio and spectrograms to files:

| Method | Parameter | Type | Default | Description |
|--------|-----------|------|---------|-------------|
| `export_wav` | `wav` | numpy array | | Audio waveform |
| | `file_wave` | str | | Output WAV file path |
| | `remove_silence` | bool | False | Remove silence from audio |
| `export_spectrogram` | `spec` | numpy array | | Mel spectrogram |
| | `file_spec` | str | | Output image file path |

Sources: [src/f5_tts/api.py:89-96]()

## Inference Process

The inference process in F5TTS involves several key steps managed by the `infer_process` function:

### Inference Pipeline

```mermaid
flowchart TB
    subgraph "Input_Processing" ["Input Processing"]
        ref_audio_input["ref_file<br/>(audio path)"]
        ref_text_input["ref_text<br/>(transcription)"]
        gen_text_input["gen_text<br/>(text to synthesize)"]
        
        preprocess_ref["preprocess_ref_audio_text()<br/>utils_infer.py:181-220"]
        chunk_text["chunk_text()<br/>utils_infer.py:70-97"]
    end
    
    subgraph "Model_Inference" ["Model Inference"]
        ema_model_process["ema_model.inference()<br/>CFM sampling"]
        ode_sampling["ODE sampling<br/>torchdiffeq.odeint"]
        mel_generation["mel spectrogram<br/>generation"]
    end
    
    subgraph "Audio_Generation" ["Audio Generation"]
        vocoder_process["vocoder.decode()<br/>mel to audio"]
        audio_waveform["audio waveform<br/>numpy array"]
        post_processing["target_rms normalization<br/>cross-fade chunks"]
    end
    
    ref_audio_input --> preprocess_ref
    ref_text_input --> preprocess_ref
    gen_text_input --> chunk_text
    
    preprocess_ref --> ema_model_process
    chunk_text --> ema_model_process
    
    ema_model_process --> ode_sampling
    ode_sampling --> mel_generation
    
    mel_generation --> vocoder_process
    vocoder_process --> audio_waveform
    audio_waveform --> post_processing
    
    post_processing --> final_output["final audio<br/>+ sample rate<br/>+ spectrogram"]
```

Sources: [src/f5_tts/infer/utils_infer.py:367-412](), [src/f5_tts/infer/utils_infer.py:418-564]()

### Text Chunking

For longer texts, F5TTS automatically chunks the input into manageable segments. These segments are processed in parallel and then combined with cross-fading to produce a seamless final output.

```mermaid
flowchart LR
    A["Input Text"] --> B["Split by Punctuation"]
    B --> C["Create Chunks"]
    C --> D["Process Each Chunk"]
    D --> E["Cross-fade Chunks"]
    E --> F["Final Audio"]
```

Sources: [src/f5_tts/infer/utils_infer.py:70-97](), [src/f5_tts/infer/utils_infer.py:500-561]()

## Advanced Usage

### Complete Example

```python
from f5_tts.api import F5TTS

# Initialize the model
tts = F5TTS(model="F5TTS_v1_Base")

# Generate speech with voice cloning
wav, sr, spec = tts.infer(
    ref_file="path/to/reference_audio.wav",  # Reference voice
    ref_text="This is a reference sample.",  # Reference transcription
    gen_text="This is the text I want to synthesize with the reference voice.",
    nfe_step=32,         # More steps = higher quality, slower generation
    cfg_strength=2.0,    # Higher values = stronger adherence to reference voice
    speed=1.0,           # Speech rate (higher = faster)
    file_wave="output.wav",  # Save to file
    file_spec="spectrogram.png",  # Save spectrogram visualization
    seed=42  # For reproducible results
)
```

### CLI Integration Example

The `F5TTS` class is also used internally by the CLI interface, showing how the API integrates with other system components:

```python
# From infer_cli.py - shows how API components are used
ema_model = load_model(model_cls, model_arc, ckpt_file, mel_spec_type=vocoder_name, vocab_file=vocab_file, device=device)
vocoder = load_vocoder(vocoder_name=vocoder_name, is_local=load_vocoder_from_local, local_path=vocoder_local_path, device=device)

# Process inference using the same infer_process function
audio_segment, final_sample_rate, spectrogram = infer_process(
    ref_audio_, ref_text_, gen_text_, ema_model, vocoder,
    mel_spec_type=vocoder_name, target_rms=target_rms, nfe_step=nfe_step,
    cfg_strength=cfg_strength, speed=speed, device=device
)
```

Sources: [src/f5_tts/api.py:152-164](), [src/f5_tts/infer/infer_cli.py:294-354]()

### Voice Cloning with Automatic Transcription

```python
# Initialize the model
tts = F5TTS()

# Automatic transcription of reference audio
ref_audio = "path/to/reference_audio.wav"
ref_text = tts.transcribe(ref_audio)

# Generate speech with automatically transcribed reference
wav, sr, spec = tts.infer(
    ref_file=ref_audio,
    ref_text=ref_text,
    gen_text="Generate this text in the same voice as the reference audio.",
    file_wave="output.wav"
)
```

Sources: [src/f5_tts/api.py:152-164]()

## API Integration with Core System

The `F5TTS` class integrates with the broader F5-TTS system components:

### API Component Architecture

```mermaid
graph TB
    subgraph "F5TTS_API" ["F5TTS API Layer"]
        F5TTS_class["F5TTS class<br/>api.py:23-84"]
        transcribe_method["transcribe()<br/>api.py:86-87"]
        infer_method["infer()<br/>api.py:98-149"]
        export_methods["export_wav()<br/>export_spectrogram()<br/>api.py:89-96"]
    end
    
    subgraph "utils_infer" ["utils_infer Module"]
        load_model_func["load_model()<br/>loads EMA model"]
        load_vocoder_func["load_vocoder()<br/>loads vocos/bigvgan"]
        infer_process_func["infer_process()<br/>core inference logic"]
        preprocess_func["preprocess_ref_audio_text()"]
        transcribe_func["transcribe()<br/>uses whisper"]
    end
    
    subgraph "Core_Models" ["Core Models"]
        CFM_model["CFM Model<br/>ema_model"]
        vocoder_model["Vocoder<br/>vocos/bigvgan"]
        ODE_sampling["ODE Sampling<br/>torchdiffeq"]
    end
    
    F5TTS_class --> load_model_func
    F5TTS_class --> load_vocoder_func
    transcribe_method --> transcribe_func
    infer_method --> infer_process_func
    infer_method --> preprocess_func
    
    load_model_func --> CFM_model
    load_vocoder_func --> vocoder_model
    infer_process_func --> CFM_model
    infer_process_func --> vocoder_model
    infer_process_func --> ODE_sampling
```

Sources: [src/f5_tts/api.py:23-149](), [src/f5_tts/infer/utils_infer.py:233-271](), [src/f5_tts/infer/utils_infer.py:293-362]()

## Model Configuration Options

The F5TTS API supports different model configurations:

| Model Name | Description |
|------------|-------------|
| `F5TTS_v1_Base` | Base F5-TTS model (default) |
| `F5TTS_Base` | Legacy base model |
| `F5TTS_Base_bigvgan` | Legacy base model with BigVGAN vocoder |
| `E2TTS_Base` | E2-TTS base model |

These models differ in their architecture, training data, and feature support. 

Sources: [src/f5_tts/api.py:66-76]()

## Vocoders

F5TTS supports two vocoder options:

| Vocoder | Description |
|---------|-------------|
| `vocos` | Default vocoder, from the Vocos library |
| `bigvgan` | Alternative vocoder with different quality characteristics |

The vocoder type is determined by the model configuration's `mel_spec_type` setting.

Sources: [src/f5_tts/infer/utils_infer.py:101-140]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/f5_tts/eval/eval_infer_batch.py](src/f5_tts/eval/eval_infer_batch.py)
- [src/f5_tts/infer/examples/basic/basic.toml](src/f5_tts/infer/examples/basic/basic.toml)
- [src/f5_tts/infer/examples/multi/story.toml](src/f5_tts/infer/examples/multi/story.toml)
- [src/f5_tts/infer/examples/multi/story.txt](src/f5_tts/infer/examples/multi/story.txt)
- [src/f5_tts/infer/speech_edit.py](src/f5_tts/infer/speech_edit.py)

</details>



This page documents the advanced features available in the F5-TTS inference system. These features build upon the core text-to-speech capabilities to provide more sophisticated and specialized functionality. For basic inference options, refer to the [Gradio Web Interface](#3.1) and [Command Line Interface](#3.2) pages.

## Multi-Voice Generation

The multi-voice generation feature allows creating conversational audio with different speakers or styles within a single generation. This is configured through TOML files in the examples directory and is particularly useful for creating dialogue, audiobooks, or presentations with multiple speakers.

### Configuration-Based Approach

```mermaid
flowchart LR
    subgraph "Configuration Files"
        storyToml["story.toml"]
        voiceConfigs["[voices.*] sections"]
        mainConfig["Main model config"]
    end
    
    subgraph "Text Processing"
        storyTxt["story.txt"]
        voiceTags["[voice] tags"]
        textSegments["Segmented text"]
    end
    
    subgraph "Audio Generation"
        refAudios["Reference audio files"]
        ttsEngine["F5-TTS Engine"]
        concatenation["Audio concatenation"]
    end
    
    storyToml --> voiceConfigs
    storyToml --> mainConfig
    storyTxt --> voiceTags
    voiceTags --> textSegments
    voiceConfigs --> refAudios
    textSegments --> ttsEngine
    refAudios --> ttsEngine
    ttsEngine --> concatenation
```

Sources: [src/f5_tts/infer/examples/multi/story.toml:1-21](), [src/f5_tts/infer/examples/multi/story.txt:1-1]()

### TOML Configuration Structure

The multi-voice system uses TOML configuration files to define voice mappings:

```toml
# Main model configuration
model = "F5TTS_v1_Base"
ref_audio = "infer/examples/multi/main.flac"
ref_text = ""
gen_file = "infer/examples/multi/story.txt"
remove_silence = true
output_dir = "tests"
output_file = "infer_cli_story.wav"

# Voice-specific configurations
[voices.town]
ref_audio = "infer/examples/multi/town.flac"
ref_text = ""
speed = 0.8  # Voice-specific speed override

[voices.country]
ref_audio = "infer/examples/multi/country.flac"
ref_text = ""
```

Sources: [src/f5_tts/infer/examples/multi/story.toml:1-21]()

### Text Markup Format

The system uses bracketed voice tags to indicate speaker changes within the text:

```
A Town Mouse and a Country Mouse were acquaintances... 
[town] "My poor dear friend, you live here no better than the ants!"
[main] So when he returned to town he took the Country Mouse with him...
[country] "Goodbye," [main] said he, [country] "I'm off. You live in the lap of luxury..."
```

This allows for dynamic switching between different voices throughout the narrative.

Sources: [src/f5_tts/infer/examples/multi/story.txt:1-1]()

### Voice Configuration Options

Each voice section in the TOML file supports the following parameters:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `ref_audio` | Reference audio file path | `"infer/examples/multi/town.flac"` |
| `ref_text` | Reference text (empty for auto-transcription) | `""` |
| `speed` | Voice-specific speed multiplier | `0.8` |

The system automatically transcribes reference audio when `ref_text` is empty, making it easier to work with audio-only references.

Sources: [src/f5_tts/infer/examples/multi/story.toml:13-21]()

### Usage Examples

#### Story Narration
The provided example demonstrates a classic fable with multiple character voices:
- `[main]` - Narrator voice
- `[town]` - Town Mouse character
- `[country]` - Country Mouse character

Each voice maintains consistent characteristics throughout the story while allowing for natural conversation flow.

#### Configuration for Different Use Cases
For basic single-voice generation, the configuration is simplified:

```toml
model = "F5TTS_v1_Base"
ref_audio = "infer/examples/basic/basic_ref_en.wav"
ref_text = "Some call me nature, others call me mother nature."
gen_text = "I don't really care what you call me..."
remove_silence = false
output_dir = "tests"
output_file = "infer_cli_basic.wav"
```

Sources: [src/f5_tts/infer/examples/basic/basic.toml:1-12]()

## Voice Chat with LLM Integration

The Voice Chat feature combines F5-TTS with large language models (LLMs) to create interactive conversational agents that speak with your voice. This feature enables natural voice-based interactions with AI assistants.

### How It Works

```mermaid
flowchart TD
    subgraph "User Input"
        mic["Microphone Input"]
        textInput["Text Input"]
    end
    
    subgraph "Processing"
        asr["Automatic Speech\nRecognition"]
        llm["LLM\nChat Model"]
        tts["F5-TTS\nSynthesis"]
    end
    
    subgraph "Output"
        response["AI Response\nAudio"]
        history["Conversation\nHistory"]
    end
    
    mic -->|audio| asr
    asr -->|transcribed text| llm
    textInput --> llm
    llm -->|generated response| tts
    llm -->|text response| history
    tts -->|audio response| response
    
    classDef process fill:#f5f5f5,stroke:#333
    class asr,llm,tts process
```

Sources: [src/f5_tts/infer/infer_gradio.py:544-763]()

### Supported LLM Models

The system supports various chat models through the Hugging Face Transformers library:

- Qwen/Qwen2.5-3B-Instruct
- microsoft/Phi-4-mini-instruct
- Custom models (for local installations)

These models are loaded dynamically using the `load_chat_model` function:

```mermaid
sequenceDiagram
    participant User
    participant Interface
    participant ModelLoader as "load_chat_model()"
    participant ChatProcessor as "process_audio_input()"
    participant TTSGenerator as "generate_audio_response()"
    
    User->>Interface: Select chat model
    Interface->>ModelLoader: Request model loading
    ModelLoader->>Interface: Return loaded model
    User->>Interface: Speak or type message
    Interface->>ChatProcessor: Process input
    ChatProcessor->>Interface: Update conversation
    Interface->>TTSGenerator: Generate speech
    TTSGenerator->>Interface: Return audio response
    Interface->>User: Play response audio
```

Sources: [src/f5_tts/infer/infer_gradio.py:560-595]()

### Conversation Flow

1. User uploads a reference audio for the AI's voice
2. User selects and loads a chat model
3. User speaks into microphone or types a message
4. If spoken, the system transcribes the audio
5. The message is sent to the LLM which generates a response
6. The response is converted to speech using the reference voice
7. The conversation history is updated and the audio is played

### Key Implementation Components

The Voice Chat feature integrates several function components:

- `load_chat_model`: Loads the selected LLM model
- `process_audio_input`: Handles user inputs (audio or text)
- `generate_response`: Processes the user message through the LLM
- `generate_audio_response`: Converts the LLM response to speech
- Conversation state management for contextual responses

Sources: [src/f5_tts/infer/infer_gradio.py:592-757]()

## Speech Editing

The Speech Editing feature allows for precise modifications to existing audio by replacing specific segments while maintaining the original voice characteristics. This is implemented in `speech_edit.py` and is useful for correcting mistakes, updating information, or changing content in pre-recorded speech.

### Architecture Overview

```mermaid
flowchart LR
    subgraph "Input Processing"
        audioFile["audio_to_edit"]
        originText["origin_text"]
        targetText["target_text"]
        partsToEdit["parts_to_edit"]
    end
    
    subgraph "Model Pipeline"
        cfmModel["CFM Model"]
        vocoder["load_vocoder()"]
        editMask["edit_mask"]
    end
    
    subgraph "Audio Processing"
        audioResampling["torchaudio.transforms.Resample"]
        rmsNormalization["RMS Normalization"]
        maskCreation["F.pad() for edit_mask"]
    end
    
    subgraph "Generation"
        sampling["model.sample()"]
        spectrogram["Generated Spectrogram"]
        waveGeneration["vocoder.decode()"]
    end
    
    audioFile --> audioResampling
    audioResampling --> rmsNormalization
    partsToEdit --> maskCreation
    maskCreation --> editMask
    originText --> targetText
    targetText --> cfmModel
    rmsNormalization --> cfmModel
    editMask --> sampling
    cfmModel --> sampling
    sampling --> spectrogram
    spectrogram --> waveGeneration
    vocoder --> waveGeneration
```

Sources: [src/f5_tts/infer/speech_edit.py:1-206]()

### Implementation Details

The speech editing workflow in `speech_edit.py` follows these steps:

1. **Audio Preprocessing**: Load and resample audio to target sample rate, apply RMS normalization
2. **Edit Mask Creation**: Generate boolean mask indicating which parts to preserve vs regenerate
3. **Text Processing**: Convert target text to appropriate format (pinyin for Chinese)
4. **Model Inference**: Use `CFM.sample()` with edit mask to generate modified audio
5. **Post-processing**: Apply vocoder and save results

#### Key Configuration Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `exp_name` | "F5TTS_v1_Base" | Model variant to use |
| `ckpt_step` | 1250000 | Checkpoint step |
| `nfe_step` | 32 | Number of function evaluations |
| `cfg_strength` | 2.0 | Classifier-free guidance strength |
| `ode_method` | "euler" | ODE solver method |
| `target_rms` | 0.1 | Target RMS for audio normalization |

Sources: [src/f5_tts/infer/speech_edit.py:35-44]()

#### Edit Mask Generation

The edit mask creation process:

```mermaid
flowchart TD
    subgraph "Edit Mask Creation"
        partsToEdit["parts_to_edit\n[[start, end], ...]"]
        fixDuration["fix_duration\n[dur1, dur2, ...]"]
        audioProcessing["Audio segmentation\nand zero-padding"]
        maskGeneration["Boolean mask generation\nwith F.pad()"]
    end
    
    partsToEdit --> audioProcessing
    fixDuration --> audioProcessing
    audioProcessing --> maskGeneration
    
    subgraph "Mask Logic"
        preserveAudio["True = preserve original"]
        regenerateAudio["False = regenerate"]
    end
    
    maskGeneration --> preserveAudio
    maskGeneration --> regenerateAudio
```

Sources: [src/f5_tts/infer/speech_edit.py:144-162]()

#### Model Inference with Edit Mask

The `CFM.sample()` method accepts an `edit_mask` parameter:

```python
generated, trajectory = model.sample(
    cond=audio,
    text=final_text_list,
    duration=duration,
    steps=nfe_step,
    cfg_strength=cfg_strength,
    sway_sampling_coef=sway_sampling_coef,
    seed=seed,
    edit_mask=edit_mask,
)
```

Sources: [src/f5_tts/infer/speech_edit.py:178-188]()

### CTC Forced Alignment Integration

For precise timestamp alignment, the system integrates with CTC forced alignment:

```bash
# Install alignment tool
pip install git+https://github.com/MahmoudAshraf97/ctc-forced-aligner.git

# Generate alignment
ctc-forced-aligner --audio_path "audio.wav" --text_path "text.txt" \
    --language "eng" --romanize --split_size "char"
```

The alignment generates character-level timestamps that can be used to populate `parts_to_edit`:

```python
parts_to_edit = [
    [1.42, 2.44],  # "nature" timestamps
    [4.04, 4.9],   # "mother nature" timestamps
]
```

Sources: [src/f5_tts/infer/speech_edit.py:66-80]()

### Example Usage

The script includes example configurations for both English and Chinese:

```python
# English example
origin_text = "Some call me nature, others call me mother nature."
target_text = "Some call me optimist, others call me realist."
parts_to_edit = [[1.42, 2.44], [4.04, 4.9]]
fix_duration = [1.2, 1]

# Chinese example (commented)
# origin_text = "对，这就是我，万人敬仰的太乙真人。"
# target_text = "对，那就是你，万人敬仰的太白金星。"
# parts_to_edit = [[0.84, 1.4], [1.92, 2.4], [4.26, 6.26]]
```

Sources: [src/f5_tts/infer/speech_edit.py:74-90]()

## Real-time Streaming TTS

The Real-time Streaming TTS feature provides continuous audio generation over a socket connection, enabling applications to receive speech as it's being generated rather than waiting for the entire utterance to complete.

### Architecture

```mermaid
flowchart TD
    subgraph "Client Application"
        client["Client\nApplication"]
        audio["Audio\nPlayback"]
    end
    
    subgraph "F5-TTS Socket Server"
        server["socket_server.py"]
        processor["TTSStreamingProcessor"]
        chunkingLogic["Text Chunking\nLogic"]
        ttsEngine["F5-TTS Engine"]
        streaming["Audio Streaming\nBuffer"]
    end
    
    client -->|"text via socket"| server
    server --> processor
    processor --> chunkingLogic
    chunkingLogic --> ttsEngine
    ttsEngine --> streaming
    streaming -->|"audio chunks via socket"| audio
    
    classDef component fill:#f5f5f5,stroke:#333
    class processor,chunkingLogic,ttsEngine,streaming component
```

Sources: [src/f5_tts/socket_server.py:1-268]()

### How It Works

1. A socket server is started that listens for text input from clients
2. When text is received, it's processed by the `TTSStreamingProcessor`
3. The text is chunked into smaller segments for faster initial response
4. The first chunks are made even smaller for lower latency on startup
5. Audio is generated in chunks and sent to the client as soon as each chunk is ready
6. Simultaneously, audio is written to a file in a separate thread

### Key Components

```mermaid
classDiagram
    class "TTSStreamingProcessor" {
        +generate_stream(text, conn)
        -chunk_text()
        -load_ema_model()
        -load_vocoder_model()
        -update_reference()
    }
    
    class "AudioFileWriterThread" {
        +run()
        +add_chunk(chunk)
        +stop()
        -queue
    }
    
    class "Socket Server" {
        +start_server(host, port, processor)
        +handle_client(conn, processor)
    }
    
    "Socket Server" --> "TTSStreamingProcessor" : uses
    "TTSStreamingProcessor" --> "AudioFileWriterThread" : writes to
```

Sources: [src/f5_tts/socket_server.py:31-177]()

### Chunking Strategy

The streaming implementation uses an adaptive chunking strategy:

- Initial chunks are made smaller to reduce first-time latency
- Subsequent chunks are larger for better audio continuity
- A chunk size of 2048 samples is used for streaming audio segments

```python
# Chunking example
if self.first_package:
    text_batches = chunk_text(text_batches[0], max_chars=self.few_chars) + text_batches[1:]
    text_batches = chunk_text(text_batches[0], max_chars=self.min_chars) + text_batches[1:]
    self.first_package = False
```

Sources: [src/f5_tts/socket_server.py:137-142]()

## Multilingual Support

F5-TTS supports multiple languages through community-contributed models. This enables generation of speech in various languages while maintaining the same underlying architecture.

### Available Language Models

The system supports a growing list of languages through shared model checkpoints:

| Language | Model | GitHub Repository | HuggingFace Repository |
|----------|-------|-------------------|------------------------|
| English/Chinese | F5-TTS v1 Base | SWivid/F5-TTS | SWivid/F5-TTS |
| Finnish | F5-TTS Base | AsmoKoskinen | AsmoKoskinen/F5-TTS_Finnish_Model |
| French | F5-TTS Base | RASPIAUDIO | RASPIAUDIO/F5-French-MixedSpeakers-reduced |
| Hindi | F5-TTS Small | SPRINGLab | SPRINGLab/F5-Hindi-24KHz |
| Italian | F5-TTS Base | MithrilMan | alien79/F5-TTS-italian |
| Japanese | F5-TTS Base | Jmica | Jmica/F5TTS/JA_21999120 |
| Russian | F5-TTS Base | HotDro4illa | hotstone228/F5-TTS-Russian |
| Spanish | F5-TTS Base | jpgallegoar | jpgallegoar/F5-Spanish |

Sources: [src/f5_tts/infer/SHARED.md:1-176]()

### Loading Custom Models

The system allows loading custom models, including those for additional languages:

```mermaid
flowchart LR
    subgraph "Model Selection"
        modelChoice["Choose TTS Model"]
        customModel["Custom Model Option"]
    end
    
    subgraph "Custom Model Loading"
        ckptPath["Model Checkpoint Path"]
        vocabPath["Vocabulary File Path"]
        modelConfig["Model Configuration"]
        loadCustom["load_custom() Function"]
    end
    
    subgraph "Usage"
        inference["Inference Engine"]
    end
    
    modelChoice --> customModel
    customModel --> ckptPath
    customModel --> vocabPath
    customModel --> modelConfig
    ckptPath --> loadCustom
    vocabPath --> loadCustom
    modelConfig --> loadCustom
    loadCustom --> inference
    
    classDef component fill:#f5f5f5,stroke:#333
    class loadCustom component
```

Sources: [src/f5_tts/infer/infer_gradio.py:73-86](), [src/f5_tts/infer/infer_gradio.py:796-816]()

### Language-Specific Processing

For languages with special requirements, the system has specific processing paths:

```python
# For Chinese, use pinyin conversion
if tokenizer == "pinyin":
    final_text_list = convert_char_to_pinyin(text_list)
else:
    final_text_list = [text_list]
```

Sources: [src/f5_tts/infer/speech_edit.py:164-167]()

## Performance Optimization for Advanced Features

When working with advanced features, performance considerations become more important, especially for features like streaming TTS and multi-style generation.

### Batch Inference

For scenarios requiring generation of multiple audio segments, the system supports batch inference to improve throughput:

```mermaid
flowchart TD
    subgraph "Input Processing"
        textChunks["Text Chunks"]
        batchCreation["Batch Creation"]
    end
    
    subgraph "Model Pipeline"
        modelInference["Model Inference"]
        vocoderBatch["Vocoder Processing"]
    end
    
    subgraph "Output Management"
        audioConcat["Audio Concatenation"]
        fileOutput["File Output"]
    end
    
    textChunks --> batchCreation
    batchCreation --> modelInference
    modelInference --> vocoderBatch
    vocoderBatch --> audioConcat
    audioConcat --> fileOutput
    
    classDef process fill:#f5f5f5,stroke:#333
    class batchCreation,modelInference,vocoderBatch,audioConcat process
```

Sources: [src/f5_tts/eval/eval_infer_batch.py:37-203]()

### Memory Management

For long-running applications like Voice Chat and Streaming TTS, memory management is critical:

```python
# Clean up resources when switching models
if chat_model_state is not None:
    chat_model_state = None
    chat_tokenizer_state = None
    gc.collect()
    torch.cuda.empty_cache()
```

Sources: [src/f5_tts/infer/infer_gradio.py:564-568]()

### Adaptive Batch Sizing

For optimal performance, especially in multi-style and batch generation, the system can use adaptive batch sizing:

```python
# Calculating optimal batch size
mini_batch_frames = frames_per_gpu * grad_accum * gpus
mini_batch_hours = mini_batch_frames * mel_hop_length / mel_sampling_rate / 3600
```

Sources: [src/f5_tts/scripts/count_max_epoch.py:1-34]()

## Summary

The advanced features of F5-TTS extend its capabilities beyond basic text-to-speech synthesis, enabling complex applications such as multi-speaker dialogue generation, interactive voice agents, precision speech editing, and real-time speech streaming. These features leverage the core flow matching technology while adding specialized processing for specific use cases.

Each feature is modular and can be used independently or combined to create sophisticated speech applications. The implementation provides both programmatic APIs and user interfaces through Gradio, making these advanced capabilities accessible to both developers and end users.

---

# Page: Real-time Streaming

# Real-time Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/f5_tts/socket_server.py](src/f5_tts/socket_server.py)

</details>



This document covers the real-time streaming TTS system in F5-TTS, which provides a socket-based server for streaming text-to-speech synthesis. The system allows clients to send text over TCP connections and receive generated audio chunks in real-time, enabling low-latency voice synthesis applications.

For batch inference capabilities, see [Python API](#3.3). For web-based real-time interfaces, see [Gradio Web Interface](#3.1).

## Architecture Overview

The streaming system is built around a socket server that processes text input and streams audio output in real-time. The architecture supports concurrent client connections and implements efficient chunking strategies for optimal streaming performance.

```mermaid
graph TB
    subgraph "Client Layer"
        ClientA["Client A"]
        ClientB["Client B"]
        ClientN["Client N"]
    end
    
    subgraph "Socket Server Layer"
        SocketServer["socket_server.py"]
        HandleClient["handle_client()"]
        StartServer["start_server()"]
    end
    
    subgraph "Processing Layer"
        TTSProcessor["TTSStreamingProcessor"]
        TextChunker["chunk_text()"]
        InferBatch["infer_batch_process()"]
    end
    
    subgraph "Model Layer"
        F5TTSModel["F5TTS Model"]
        Vocoder["Vocoder"]
        RefAudio["Reference Audio"]
    end
    
    subgraph "Output Layer"
        AudioWriter["AudioFileWriterThread"]
        WaveFile["output.wav"]
        SocketStream["TCP Stream"]
    end
    
    ClientA --> SocketServer
    ClientB --> SocketServer
    ClientN --> SocketServer
    
    SocketServer --> HandleClient
    SocketServer --> StartServer
    
    HandleClient --> TTSProcessor
    TTSProcessor --> TextChunker
    TTSProcessor --> InferBatch
    
    InferBatch --> F5TTSModel
    InferBatch --> Vocoder
    TTSProcessor --> RefAudio
    
    TTSProcessor --> AudioWriter
    TTSProcessor --> SocketStream
    AudioWriter --> WaveFile
```

**Sources:** [src/f5_tts/socket_server.py:1-269]()

## Core Components

### TTSStreamingProcessor

The `TTSStreamingProcessor` class is the main component that orchestrates the streaming TTS pipeline. It handles model loading, reference audio processing, and audio generation streaming.

```mermaid
graph LR
    subgraph "TTSStreamingProcessor Initialization"
        Init["__init__()"]
        LoadEMA["load_ema_model()"]
        LoadVocoder["load_vocoder_model()"]
        UpdateRef["update_reference()"]
        WarmUp["_warm_up()"]
    end
    
    subgraph "Streaming Pipeline"
        GenerateStream["generate_stream()"]
        ChunkText["chunk_text()"]
        InferBatch["infer_batch_process()"]
        SendChunk["conn.sendall()"]
    end
    
    subgraph "Audio Writing"
        WriterThread["AudioFileWriterThread"]
        Queue["queue.Queue()"]
        WaveOutput["wave.open()"]
    end
    
    Init --> LoadEMA
    Init --> LoadVocoder
    Init --> UpdateRef
    Init --> WarmUp
    
    GenerateStream --> ChunkText
    ChunkText --> InferBatch
    InferBatch --> SendChunk
    InferBatch --> WriterThread
    
    WriterThread --> Queue
    Queue --> WaveOutput
```

Key attributes and methods:

| Component | Purpose |
|-----------|---------|
| `model_cls` | Model class from configuration |
| `model_arc` | Model architecture specification |
| `sampling_rate` | Audio sampling rate from config |
| `max_chars`, `few_chars`, `min_chars` | Dynamic chunking parameters |
| `generate_stream()` | Main streaming generation method |
| `update_reference()` | Updates reference audio/text |

**Sources:** [src/f5_tts/socket_server.py:72-178]()

### AudioFileWriterThread

The `AudioFileWriterThread` implements asynchronous audio file writing to prevent blocking the streaming process. It uses a queue-based approach to buffer audio chunks.

```mermaid
graph TB
    subgraph "AudioFileWriterThread"
        QueueSystem["queue.Queue()"]
        StopEvent["threading.Event()"]
        AudioData["audio_data[]"]
    end
    
    subgraph "Thread Operations"
        Run["run()"]
        AddChunk["add_chunk()"]
        Stop["stop()"]
    end
    
    subgraph "File Writing"
        WaveFile["wave.open()"]
        WriteFrames["writeframes()"]
        Int16Convert["np.int16 conversion"]
    end
    
    AddChunk --> QueueSystem
    QueueSystem --> Run
    Run --> Int16Convert
    Int16Convert --> WriteFrames
    WriteFrames --> WaveFile
    
    Stop --> StopEvent
    StopEvent --> Run
```

**Sources:** [src/f5_tts/socket_server.py:32-70]()

### Socket Server Functions

The server implements a TCP socket-based protocol for handling client connections and text-to-audio streaming.

| Function | Purpose |
|----------|---------|
| `handle_client()` | Processes individual client connections |
| `start_server()` | Main server loop accepting connections |
| Socket configuration | `TCP_NODELAY` for low-latency streaming |

**Sources:** [src/f5_tts/socket_server.py:180-212]()

## Streaming Protocol

### Text Processing Pipeline

The system implements dynamic text chunking based on reference audio characteristics:

```mermaid
graph LR
    subgraph "Input Processing"
        InputText["Input Text"]
        ChunkText["chunk_text()"]
        MaxChars["max_chars limit"]
    end
    
    subgraph "Dynamic Chunking"
        FirstPackage["first_package flag"]
        FewChars["few_chars chunking"]
        MinChars["min_chars chunking"]
        RegularChunks["regular chunking"]
    end
    
    subgraph "Batch Processing"
        TextBatches["text_batches"]
        InferBatch["infer_batch_process()"]
        AudioStream["audio_stream generator"]
    end
    
    InputText --> ChunkText
    ChunkText --> MaxChars
    
    FirstPackage --> FewChars
    FewChars --> MinChars
    MinChars --> RegularChunks
    RegularChunks --> TextBatches
    
    TextBatches --> InferBatch
    InferBatch --> AudioStream
```

The chunking parameters are calculated based on reference audio duration and text length:

```python
# Calculated in update_reference()
max_chars = int(ref_text_byte_len / ref_audio_duration * (25 - ref_audio_duration))
few_chars = max_chars / 2
min_chars = max_chars / 4
```

**Sources:** [src/f5_tts/socket_server.py:112-143]()

### Audio Streaming Protocol

The system streams audio chunks over TCP using a binary protocol:

```mermaid
graph TB
    subgraph "Audio Generation"
        AudioChunk["audio_chunk"]
        ChunkSize["len(audio_chunk)"]
        StructPack["struct.pack()"]
    end
    
    subgraph "Network Transmission"
        TCPSocket["TCP Socket"]
        SendAll["conn.sendall()"]
        EndSignal["END signal"]
    end
    
    subgraph "File Writing"
        WriterThread["AudioFileWriterThread"]
        AddChunk["add_chunk()"]
        WaveFile["output.wav"]
    end
    
    AudioChunk --> ChunkSize
    ChunkSize --> StructPack
    StructPack --> SendAll
    SendAll --> TCPSocket
    
    AudioChunk --> AddChunk
    AddChunk --> WriterThread
    WriterThread --> WaveFile
    
    TCPSocket --> EndSignal
```

Protocol details:
- Audio chunks are sent as packed float arrays: `struct.pack(f"{len(audio_chunk)}f", *audio_chunk)`
- Stream termination is signaled with `b"END"`
- Concurrent file writing via `AudioFileWriterThread`

**Sources:** [src/f5_tts/socket_server.py:163-177]()

## Configuration and Usage

### Command Line Parameters

The socket server accepts the following configuration parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--host` | `0.0.0.0` | Server host address |
| `--port` | `9998` | Server port number |
| `--model` | `F5TTS_v1_Base` | Model name |
| `--ckpt_file` | HuggingFace download | Model checkpoint path |
| `--vocab_file` | `""` | Custom vocabulary file |
| `--ref_audio` | Example audio file | Reference audio path |
| `--ref_text` | `""` | Reference audio transcript |
| `--device` | Auto-detect | Compute device |
| `--dtype` | `torch.float32` | Model data type |

### Server Startup

```bash
python src/f5_tts/socket_server.py \
    --host 0.0.0.0 \
    --port 9998 \
    --model F5TTS_v1_Base \
    --ref_audio path/to/reference.wav \
    --ref_text "Reference audio transcript"
```

**Sources:** [src/f5_tts/socket_server.py:214-265]()

### Client Integration

Clients connect via TCP and send UTF-8 encoded text:

```python
# Client connection pattern
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.connect((host, port))
    s.sendall(text.encode('utf-8'))
    # Receive audio chunks until END signal
```

**Sources:** [src/f5_tts/socket_server.py:184-197]()

## Model Warm-up and Optimization

The system implements a warm-up mechanism to ensure optimal streaming performance:

```mermaid
graph LR
    subgraph "Warm-up Process"
        WarmUpText["Warm-up text"]
        InferBatch["infer_batch_process()"]
        StreamingFlag["streaming=True"]
        DiscardOutput["Discard output"]
    end
    
    subgraph "Performance Benefits"
        ModelCache["Model caching"]
        MemoryAlloc["Memory allocation"]
        CUDAContext["CUDA context"]
    end
    
    WarmUpText --> InferBatch
    InferBatch --> StreamingFlag
    StreamingFlag --> DiscardOutput
    
    InferBatch --> ModelCache
    InferBatch --> MemoryAlloc
    InferBatch --> CUDAContext
```

The warm-up process ensures that:
- Model weights are loaded into GPU memory
- CUDA kernels are compiled and cached
- Memory allocations are pre-allocated

**Sources:** [src/f5_tts/socket_server.py:122-136]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/f5_tts/model/trainer.py](src/f5_tts/model/trainer.py)
- [src/f5_tts/train/finetune_cli.py](src/f5_tts/train/finetune_cli.py)
- [src/f5_tts/train/finetune_gradio.py](src/f5_tts/train/finetune_gradio.py)

</details>



The Training System in F5-TTS provides a complete pipeline for training and fine-tuning conditional flow matching-based text-to-speech models. The system supports both command-line and web-based interfaces for training, comprehensive data preparation tools, and robust training orchestration with distributed training capabilities.

For detailed information about specific components, see [Dataset Preparation](#4.1), [Training Pipeline](#4.2), [Fine-tuning Interface](#4.3), [Model Configuration](#4.4), and [Evaluation](#4.5).

## System Architecture

The F5-TTS training system consists of multiple interfaces and components that work together to provide a complete training pipeline.

### Training System Overview

```mermaid
flowchart TD
    subgraph "User Interfaces"
        FinetuneGradio["finetune_gradio.py<br/>Web Interface"]
        FinetuneCLI["finetune_cli.py<br/>Command Line"]
    end

    subgraph "Data Management"
        DataProject["Project Management<br/>create_data_project()"]
        Transcribe["Audio Transcription<br/>transcribe_all()"]
        VocabMgmt["Vocabulary Management<br/>vocab_check(), vocab_extend()"]
        PrepareData["Data Preparation<br/>create_metadata()"]
    end

    subgraph "Training Core"
        TrainerClass["Trainer Class<br/>model/trainer.py"]
        CFMModel["CFM Model<br/>Conditional Flow Matching"]
        Dataset["Dataset Loading<br/>load_dataset()"]
        Checkpoints["Checkpoint Management<br/>save_checkpoint(), load_checkpoint()"]
    end

    subgraph "Training Execution"
        StartTraining["start_training()<br/>Process Management"]
        Accelerator["Accelerate<br/>Multi-GPU Support"]
        EMA["EMA Model<br/>Exponential Moving Average"]
        Optimizer["AdamW/BitsAndBytes<br/>8-bit Optimizer"]
    end

    subgraph "Monitoring"
        WandB["Weights & Biases<br/>Experiment Tracking"]
        TensorBoard["TensorBoard<br/>Local Monitoring"]
        LogSamples["Sample Generation<br/>Training Progress"]
    end

    FinetuneGradio --> DataProject
    FinetuneGradio --> Transcribe
    FinetuneGradio --> VocabMgmt
    FinetuneGradio --> PrepareData
    FinetuneGradio --> StartTraining
    
    FinetuneCLI --> Dataset
    FinetuneCLI --> TrainerClass
    
    DataProject --> PrepareData
    Transcribe --> VocabMgmt
    VocabMgmt --> PrepareData
    PrepareData --> Dataset
    
    StartTraining --> TrainerClass
    Dataset --> TrainerClass
    TrainerClass --> CFMModel
    TrainerClass --> Checkpoints
    TrainerClass --> Accelerator
    TrainerClass --> EMA
    TrainerClass --> Optimizer
    
    TrainerClass --> WandB
    TrainerClass --> TensorBoard
    TrainerClass --> LogSamples
```

Sources: [src/f5_tts/train/finetune_gradio.py:1-1695](), [src/f5_tts/train/finetune_cli.py:1-214](), [src/f5_tts/model/trainer.py:1-440]()

## Data Preparation Pipeline

The training system provides a comprehensive data preparation pipeline that handles everything from raw audio files to training-ready datasets.

### Data Project Management

The training system organizes data into projects, each containing its own dataset, vocabulary, and configuration:

```mermaid
flowchart TD
    subgraph "Project Structure"
        ProjectDir["Project Directory<br/>data/{project_name}"]
        Dataset["dataset/<br/>Raw Audio Files"]
        Wavs["wavs/<br/>Processed Audio"]
        Metadata["metadata.csv<br/>Audio-Text Pairs"]
        RawArrow["raw.arrow<br/>Training Dataset"]
        VocabFile["vocab.txt<br/>Vocabulary"]
        DurationJSON["duration.json<br/>Audio Durations"]
    end

    subgraph "Data Processing Functions"
        CreateProject["create_data_project()"]
        TranscribeAll["transcribe_all()"]
        CreateMetadata["create_metadata()"]
        VocabCheck["vocab_check()"]
        VocabExtend["vocab_extend()"]
    end

    CreateProject --> ProjectDir
    ProjectDir --> Dataset
    Dataset --> TranscribeAll
    TranscribeAll --> Wavs
    TranscribeAll --> Metadata
    Metadata --> CreateMetadata
    CreateMetadata --> RawArrow
    CreateMetadata --> VocabFile
    CreateMetadata --> DurationJSON
    
    VocabCheck --> VocabExtend
    VocabExtend --> VocabFile
```

Sources: [src/f5_tts/train/finetune_gradio.py:611-617](), [src/f5_tts/train/finetune_gradio.py:619-687](), [src/f5_tts/train/finetune_gradio.py:728-835]()

### Audio Processing and Transcription

The system includes automatic transcription capabilities using the `Slicer` class for audio segmentation:

| Component | Function | Purpose |
|-----------|----------|---------|
| `Slicer` | Audio segmentation | Splits long audio files into shorter segments |
| `transcribe_all()` | Transcription | Converts audio to text using speech recognition |
| `get_audio_duration()` | Duration calculation | Calculates audio file durations |
| `convert_char_to_pinyin()` | Text processing | Converts Chinese characters to pinyin |

The `Slicer` class implements intelligent audio segmentation based on silence detection and RMS energy analysis, ensuring optimal segment lengths for training.

Sources: [src/f5_tts/train/finetune_gradio.py:181-294](), [src/f5_tts/train/finetune_gradio.py:175-178]()

### Vocabulary Management

The training system provides sophisticated vocabulary management for multilingual support:

```mermaid
flowchart TD
    subgraph "Vocabulary Operations"
        VocabCheck["vocab_check()<br/>Check Missing Symbols"]
        VocabExtend["vocab_extend()<br/>Extend Vocabulary"]
        VocabCount["vocab_count()<br/>Count Symbols"]
        ExpandEmbeddings["expand_model_embeddings()<br/>Expand Model Embeddings"]
    end

    subgraph "Model Integration"
        BaseVocab["Base Vocabulary<br/>Emilia_ZH_EN_pinyin"]
        CustomVocab["Custom Vocabulary<br/>Project-specific"]
        ModelExpansion["Model Expansion<br/>New Embedding Layers"]
    end

    VocabCheck --> VocabExtend
    VocabExtend --> CustomVocab
    VocabExtend --> ExpandEmbeddings
    ExpandEmbeddings --> ModelExpansion
    
    BaseVocab --> VocabCheck
    CustomVocab --> ModelExpansion
```

Sources: [src/f5_tts/train/finetune_gradio.py:1063-1107](), [src/f5_tts/train/finetune_gradio.py:1000-1061](), [src/f5_tts/train/finetune_gradio.py:956-994]()

## Training Configuration

The training system supports both command-line and web-based configuration management with persistent settings storage.

### Configuration Parameters

| Parameter Category | Key Parameters | Description |
|-------------------|----------------|-------------|
| Model | `exp_name`, `file_checkpoint_train`, `tokenizer_type` | Model architecture and checkpoint configuration |
| Optimization | `learning_rate`, `epochs`, `grad_accumulation_steps`, `max_grad_norm` | Training hyperparameters |
| Batch Processing | `batch_size_per_gpu`, `batch_size_type`, `max_samples` | Data loading configuration |
| Checkpointing | `save_per_updates`, `keep_last_n_checkpoints`, `last_per_updates` | Checkpoint management |
| Logging | `logger`, `log_samples`, `mixed_precision` | Monitoring and precision configuration |
| Optimization | `bnb_optimizer`, `finetune` | Advanced optimizer settings |

### Configuration Management

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        CLIArgs["Command Line Arguments<br/>finetune_cli.py"]
        GradioUI["Gradio Interface<br/>finetune_gradio.py"]
        SettingsFile["settings.json<br/>Persistent Storage"]
    end

    subgraph "Configuration Functions"
        SaveSettings["save_settings()<br/>Store Configuration"]
        LoadSettings["load_settings()<br/>Load Configuration"]
        CalculateTrain["calculate_train()<br/>Auto-calculate Parameters"]
    end

    subgraph "Model Configuration"
        ModelCfg["Model Config<br/>F5TTS_v1_Base, F5TTS_Base, E2TTS_Base"]
        VocabSize["Vocabulary Size<br/>get_tokenizer()"]
        MelSpecKwargs["Mel Spectrogram Settings<br/>n_fft, hop_length, n_mel_channels"]
    end

    CLIArgs --> ModelCfg
    GradioUI --> SaveSettings
    SaveSettings --> SettingsFile
    SettingsFile --> LoadSettings
    LoadSettings --> GradioUI
    
    GradioUI --> CalculateTrain
    CalculateTrain --> ModelCfg
    
    ModelCfg --> VocabSize
    ModelCfg --> MelSpecKwargs
```

Sources: [src/f5_tts/train/finetune_gradio.py:60-171](), [src/f5_tts/train/finetune_cli.py:23-75](), [src/f5_tts/train/finetune_gradio.py:842-928]()

### Model Architecture Configuration

The system supports three main model configurations:

| Model | Architecture | Key Parameters |
|-------|-------------|----------------|
| `F5TTS_v1_Base` | DiT | `dim=1024, depth=22, heads=16, conv_layers=4` |
| `F5TTS_Base` | DiT | `dim=1024, depth=22, heads=16, text_mask_padding=False` |
| `E2TTS_Base` | UNetT | `dim=1024, depth=24, heads=16, ff_mult=4` |

Sources: [src/f5_tts/train/finetune_cli.py:86-140]()

## Training Execution

The training system provides both programmatic and interactive training execution through the `Trainer` class and user interfaces.

### Training Process Flow

```mermaid
flowchart TD
    subgraph "Training Initiation"
        StartTraining["start_training()<br/>finetune_gradio.py"]
        BuildCommand["Build Training Command<br/>accelerate launch"]
        SubprocessRun["Subprocess Execution<br/>finetune_cli.py"]
    end

    subgraph "Core Training Loop"
        TrainerInit["Trainer.__init__()<br/>Initialize Training"]
        ModelSetup["Model Setup<br/>CFM + Transformer"]
        DatasetLoad["Dataset Loading<br/>load_dataset()"]
        TrainingLoop["trainer.train()<br/>Main Training Loop"]
    end

    subgraph "Training Components"
        Accelerator["Accelerator<br/>Multi-GPU Support"]
        Optimizer["Optimizer<br/>AdamW/BitsAndBytes"]
        Scheduler["LR Scheduler<br/>warmup + decay"]
        EMA["EMA Model<br/>ema_pytorch"]
    end

    subgraph "Monitoring & Checkpoints"
        Logger["Logger<br/>wandb/tensorboard"]
        SaveCheckpoint["save_checkpoint()<br/>Model Persistence"]
        LoadCheckpoint["load_checkpoint()<br/>Resume Training"]
        LogSamples["Sample Generation<br/>Progress Monitoring"]
    end

    StartTraining --> BuildCommand
    BuildCommand --> SubprocessRun
    SubprocessRun --> TrainerInit
    
    TrainerInit --> ModelSetup
    TrainerInit --> DatasetLoad
    TrainerInit --> Accelerator
    TrainerInit --> Optimizer
    TrainerInit --> Scheduler
    TrainerInit --> EMA
    
    ModelSetup --> TrainingLoop
    DatasetLoad --> TrainingLoop
    
    TrainingLoop --> Logger
    TrainingLoop --> SaveCheckpoint
    TrainingLoop --> LogSamples
    
    LoadCheckpoint --> TrainingLoop
```

Sources: [src/f5_tts/train/finetune_gradio.py:326-581](), [src/f5_tts/model/trainer.py:26-141](), [src/f5_tts/model/trainer.py:262-438]()

### Process Management

The Gradio interface provides sophisticated process management for training:

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `start_training()` | Launches training process | Subprocess management, streaming output |
| `stop_training()` | Terminates training | Process tree termination |
| `terminate_process_tree()` | Process cleanup | Cross-platform process management |

The system supports both streaming and non-streaming training modes, with real-time output parsing for progress monitoring.

Sources: [src/f5_tts/train/finetune_gradio.py:584-592](), [src/f5_tts/train/finetune_gradio.py:298-324]()

### Training Loop Implementation

The core training loop in the `Trainer` class handles:

```mermaid
flowchart TD
    subgraph "Training Loop Core"
        DataLoaderSetup["DataLoader Setup<br/>DynamicBatchSampler"]
        SchedulerSetup["Scheduler Setup<br/>LinearLR + SequentialLR"]
        CheckpointResume["Resume from Checkpoint<br/>load_checkpoint()"]
        EpochLoop["Epoch Loop<br/>for epoch in range(epochs)"]
    end

    subgraph "Batch Processing"
        BatchLoop["Batch Loop<br/>for batch in dataloader"]
        GradAccum["Gradient Accumulation<br/>accelerator.accumulate()"]
        ForwardPass["Forward Pass<br/>model(mel_spec, text, lens)"]
        BackwardPass["Backward Pass<br/>accelerator.backward()"]
        OptimizerStep["Optimizer & Scheduler Step"]
        EMAUpdate["EMA Update<br/>ema_model.update()"]
    end

    subgraph "Monitoring & Saving"
        LogMetrics["Log Metrics<br/>loss, learning_rate"]
        SaveRegular["Save Checkpoint<br/>every save_per_updates"]
        SaveLast["Save Last Checkpoint<br/>every last_per_updates"]
        GenerateSamples["Generate Samples<br/>if log_samples"]
    end

    DataLoaderSetup --> SchedulerSetup
    SchedulerSetup --> CheckpointResume
    CheckpointResume --> EpochLoop
    
    EpochLoop --> BatchLoop
    BatchLoop --> GradAccum
    GradAccum --> ForwardPass
    ForwardPass --> BackwardPass
    BackwardPass --> OptimizerStep
    OptimizerStep --> EMAUpdate
    
    EMAUpdate --> LogMetrics
    LogMetrics --> SaveRegular
    LogMetrics --> SaveLast
    LogMetrics --> GenerateSamples
    
    GenerateSamples --> BatchLoop
```

Sources: [src/f5_tts/model/trainer.py:262-438]()

### Checkpoint and State Management

The system provides comprehensive checkpoint management:

| Operation | Function | Purpose |
|-----------|----------|---------|
| Save Checkpoint | `save_checkpoint()` | Saves model, optimizer, EMA, and scheduler state |
| Load Checkpoint | `load_checkpoint()` | Resumes training from saved state |
| Prune Checkpoint | `prune_checkpoint()` | Extracts EMA model for inference |
| Checkpoint Rotation | Built-in logic | Maintains configurable number of checkpoints |

Sources: [src/f5_tts/model/trainer.py:147-260](), [src/f5_tts/train/finetune_gradio.py:931-953]()

## Advanced Training Features

### Automatic Parameter Calculation

The training system includes intelligent parameter calculation based on available hardware resources:

```mermaid
flowchart TD
    subgraph "Parameter Calculation"
        CalculateTrain["calculate_train()<br/>Auto-calculate Parameters"]
        GPUDetection["GPU Detection<br/>CUDA/XPU/MPS"]
        MemoryAnalysis["Memory Analysis<br/>Available GPU Memory"]
        BatchSizeCalc["Batch Size Calculation<br/>Based on Memory"]
    end

    subgraph "Calculated Parameters"
        BatchSize["batch_size_per_gpu<br/>Optimized for Hardware"]
        WarmupUpdates["num_warmup_updates<br/>5% of Dataset"]
        LearningRate["learning_rate<br/>Finetune vs Pretrain"]
        MaxEpochs["epochs<br/>Based on Max Updates"]
    end

    subgraph "Hardware Monitoring"
        GPUStats["get_gpu_stats()<br/>Memory Usage"]
        CPUStats["get_cpu_stats()<br/>CPU and Memory"]
        CombinedStats["get_combined_stats()<br/>System Overview"]
    end

    CalculateTrain --> GPUDetection
    GPUDetection --> MemoryAnalysis
    MemoryAnalysis --> BatchSizeCalc
    
    BatchSizeCalc --> BatchSize
    CalculateTrain --> WarmupUpdates
    CalculateTrain --> LearningRate
    CalculateTrain --> MaxEpochs
    
    GPUStats --> CombinedStats
    CPUStats --> CombinedStats
```

Sources: [src/f5_tts/train/finetune_gradio.py:842-928](), [src/f5_tts/train/finetune_gradio.py:1268-1346]()

### Optimizer Support

The training system supports multiple optimizer configurations:

| Optimizer | Implementation | Use Case |
|-----------|---------------|----------|
| AdamW | PyTorch AdamW | Standard training |
| 8-bit AdamW | BitsAndBytes | Memory-efficient training |
| Mixed Precision | Accelerate | FP16/BF16 training |

Sources: [src/f5_tts/model/trainer.py:135-141]()

### Multi-GPU and Distributed Training

The system uses the Accelerate library for seamless multi-GPU support:

- Automatic device placement and synchronization
- Gradient accumulation across devices
- Dynamic batch distribution
- Distributed data parallelism with minimal code changes

Sources: [src/f5_tts/model/trainer.py:62-67](), [src/f5_tts/model/trainer.py:312-326]()

### Sample Generation and Monitoring

During training, the system can generate audio samples to monitor progress:

- Uses the current EMA model for inference
- Generates samples at configurable intervals
- Supports both reference and generated audio logging
- Integrates with vocoder for audio generation

Sources: [src/f5_tts/model/trainer.py:405-435]()

## Integration With Other Systems

The training system integrates with other components of F5-TTS:

```mermaid
flowchart TD
    subgraph "Training System"
        Trainer["Trainer Class"]
        Dataset["Dataset Classes"]
        CFM["CFM Model"]
    end
    
    subgraph "Core Model System"
        ModelArch["Model Architecture<br>(Transformer)"]
        MelSpec["Mel Spectrogram Module"]
        Tokenizer["Text Tokenizer"]
    end
    
    subgraph "Inference System"
        InferAPI["F5TTS Inference API"]
        Checkpoints["Model Checkpoints"]
    end
    
    subgraph "Fine-tuning System"
        FinetuneUI["Fine-tuning UI"]
        FinetuneDS["Fine-tuning Datasets"]
    end
    
    CFM --> ModelArch
    Dataset --> MelSpec
    Trainer --> Checkpoints
    CFM --> Tokenizer
    
    Checkpoints --> InferAPI
    Checkpoints --> FinetuneUI
    FinetuneDS --> Dataset
```

Sources: [src/f5_tts/model/trainer.py:25-40](), [src/f5_tts/train/train.py:15-40]()

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/f5_tts/eval/ecapa_tdnn.py](src/f5_tts/eval/ecapa_tdnn.py)
- [src/f5_tts/eval/utils_eval.py](src/f5_tts/eval/utils_eval.py)
- [src/f5_tts/model/dataset.py](src/f5_tts/model/dataset.py)
- [src/f5_tts/model/modules.py](src/f5_tts/model/modules.py)
- [src/f5_tts/train/datasets/prepare_csv_wavs.py](src/f5_tts/train/datasets/prepare_csv_wavs.py)
- [src/f5_tts/train/datasets/prepare_emilia.py](src/f5_tts/train/datasets/prepare_emilia.py)
- [src/f5_tts/train/datasets/prepare_wenetspeech4tts.py](src/f5_tts/train/datasets/prepare_wenetspeech4tts.py)

</details>



This document describes the tools and processes for preparing training datasets from various sources for F5-TTS model training. The system provides multiple dataset preparation scripts that convert raw audio and text data into optimized Arrow format datasets with mel-spectrogram processing capabilities. For information about the actual training process, see [Training Pipeline](#4.2).

## Overview

F5-TTS dataset preparation involves several key components that transform raw audio-text pairs into training-ready datasets. The system provides three main preparation scripts for different dataset sources, along with dataset loading classes that handle mel-spectrogram computation and dynamic batching during training.

| Component | Purpose | Key Classes/Functions |
|-----------|---------|----------------------|
| CSV-WAV Preparation | Process metadata.csv + wavs/ format | `prepare_csv_wavs_dir()`, `process_audio_file()` |
| Emilia Dataset Preparation | Process Emilia multilingual dataset | `deal_with_audio_dir()`, `convert_char_to_pinyin()` |
| WenetSpeech4TTS Preparation | Process WenetSpeech4TTS dataset | `deal_with_sub_path_files()` |
| Dataset Loading | Load processed datasets for training | `CustomDataset`, `HFDataset`, `load_dataset()` |
| Mel-Spectrogram Processing | Convert audio to mel-spectrograms | `MelSpec`, `get_vocos_mel_spectrogram()` |
| Dynamic Batching | Efficient batch creation | `DynamicBatchSampler`, `collate_fn()` |

Dataset Preparation Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Input Sources"
        CSVWAVInput["CSV-WAV Format\nmetadata.csv + wavs/"]
        EmiliaInput["Emilia Dataset\n.jsonl files"]
        WenetInput["WenetSpeech4TTS\ntxts/ + wavs/"]
    end

    subgraph "Preparation Scripts"
        PrepareCSVWAVs["prepare_csv_wavs.py\nprepare_csv_wavs_dir()"]
        PrepareEmilia["prepare_emilia.py\ndeal_with_audio_dir()"]
        PrepareWenet["prepare_wenetspeech4tts.py\ndeal_with_sub_path_files()"]
    end

    subgraph "Core Processing Functions"
        ProcessAudioFile["process_audio_file()\nget_audio_duration()"]
        BatchConvertTexts["batch_convert_texts()\nconvert_char_to_pinyin()"]
        SavePreppedDataset["save_prepped_dataset()\nArrowWriter"]
    end

    subgraph "Output Dataset"
        RawArrow["raw.arrow\nArrowWriter format"]
        DurationJSON["duration.json\n{\"duration\": [...]}"]
        VocabTXT["vocab.txt\ntoken per line"]
    end

    CSVWAVInput --> PrepareCSVWAVs
    EmiliaInput --> PrepareEmilia
    WenetInput --> PrepareWenet
    
    PrepareCSVWAVs --> ProcessAudioFile
    PrepareEmilia --> ProcessAudioFile
    PrepareWenet --> ProcessAudioFile
    
    PrepareCSVWAVs --> BatchConvertTexts
    PrepareEmilia --> BatchConvertTexts
    PrepareWenet --> BatchConvertTexts
    
    ProcessAudioFile --> SavePreppedDataset
    BatchConvertTexts --> SavePreppedDataset
    
    SavePreppedDataset --> RawArrow
    SavePreppedDataset --> DurationJSON
    SavePreppedDataset --> VocabTXT
```

Sources: [src/f5_tts/train/datasets/prepare_csv_wavs.py:93-155](), [src/f5_tts/train/datasets/prepare_emilia.py:111-144](), [src/f5_tts/train/datasets/prepare_wenetspeech4tts.py:21-46]()

## Dataset Formats and Preparation Scripts

F5-TTS supports three main dataset preparation pathways, each with specialized scripts and processing functions:

### CSV-WAV Format (`prepare_csv_wavs.py`)

The most common format validated by `is_csv_wavs_format()` function:

| Component | Description | Function |
|-----------|-------------|----------|
| `metadata.csv` | Pipe-delimited file with audio_id\|text | `read_audio_text_pairs()` |
| `wavs/` directory | Audio files referenced in CSV | `process_audio_file()` |
| Duration extraction | Uses ffprobe or torchaudio fallback | `get_audio_duration()` |
| Text processing | Batch pinyin conversion | `batch_convert_texts()` |

### Emilia Dataset Format (`prepare_emilia.py`)

Specialized for multilingual Chinese-English dataset:

| Component | Description | Function |
|-----------|-------------|----------|
| `.jsonl` files | JSON Lines format with audio paths and text | `deal_with_audio_dir()` |
| Language filtering | Removes low-quality samples | `out_zh`, `out_en` filter sets |
| Repetition detection | Filters repetitive transcriptions | `repetition_found()` |
| Concurrent processing | Multi-worker processing | `ProcessPoolExecutor` |

### WenetSpeech4TTS Format (`prepare_wenetspeech4tts.py`)

For WenetSpeech4TTS dataset structure:

| Component | Description | Function |
|-----------|-------------|----------|
| `txts/` directory | Text transcription files | `deal_with_sub_path_files()` |
| `wavs/` directory | Corresponding audio files | `torchaudio.load()` |
| Sub-path processing | Handles nested directory structure | Multi-level processing |

### Standardized Output Format

All preparation scripts generate consistent output:

- `raw.arrow`: Arrow format dataset via `ArrowWriter`
- `duration.json`: Duration list for `DynamicBatchSampler`
- `vocab.txt`: Vocabulary for tokenization

Sources: [src/f5_tts/train/datasets/prepare_csv_wavs.py:29-35](), [src/f5_tts/train/datasets/prepare_emilia.py:111-172](), [src/f5_tts/train/datasets/prepare_wenetspeech4tts.py:21-46]()

## Dataset Processing Implementation

### CSV-WAV Processing Pipeline (`prepare_csv_wavs.py`)

The main processing function `prepare_csv_wavs_dir()` coordinates dataset preparation:

CSV-WAV Processing Flow

```mermaid
flowchart TD
    subgraph "Input Validation"
        InputDir["input_dir"]
        CheckFormat["is_csv_wavs_format()\nvalidate metadata.csv + wavs/"]
    end

    subgraph "Parallel Processing"
        ReadPairs["read_audio_text_pairs()\nparse CSV metadata"]
        ThreadPool["ThreadPoolExecutor\nmax_workers=cpu_count()-1"]
        ProcessChunks["process_audio_file()\nCHUNK_SIZE=100"]
    end

    subgraph "Audio Processing"
        GetDuration["get_audio_duration()\nffprobe → torchaudio fallback"]
        ValidateAudio["validate audio existence\nfilter corrupted files"]
    end

    subgraph "Text Processing"
        BatchConvert["batch_convert_texts()\nBATCH_SIZE=100"]
        ConvertPinyin["convert_char_to_pinyin()\npolyphone=True"]
        VocabExtract["vocab_set.update()\ncharacter-level tokens"]
    end

    subgraph "Output Generation"
        SaveDataset["save_prepped_dataset()\nArrowWriter batch_size=100"]
        SaveDuration["duration.json\n{\"duration\": [2.43, 3.16, ...]}"]
        SaveVocab["vocab.txt\nsorted(text_vocab_set)"]
    end

    InputDir --> CheckFormat
    CheckFormat --> ReadPairs
    ReadPairs --> ThreadPool
    ThreadPool --> ProcessChunks
    ProcessChunks --> GetDuration
    ProcessChunks --> ValidateAudio
    ReadPairs --> BatchConvert
    BatchConvert --> ConvertPinyin
    ConvertPinyin --> VocabExtract
    GetDuration --> SaveDataset
    ValidateAudio --> SaveDataset
    VocabExtract --> SaveDataset
    SaveDataset --> SaveDuration
    SaveDataset --> SaveVocab
```

### Core Processing Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `process_audio_file()` | Validate and extract audio duration | `audio_path`, `text`, `polyphone` |
| `get_audio_duration()` | Extract duration via ffprobe/torchaudio | `timeout=5`, fallback handling |
| `batch_convert_texts()` | Convert text to pinyin in batches | `batch_size=100`, `polyphone=True` |
| `save_prepped_dataset()` | Save Arrow dataset with metadata | `writer_batch_size=100`, `is_finetune` |

### Parallel Processing Configuration

The system uses optimized parallel processing:
- `MAX_WORKERS = max(1, multiprocessing.cpu_count() - 1)`
- `CHUNK_SIZE = 100` files per worker batch
- `BATCH_SIZE = 100` for text conversion
- Graceful shutdown with signal handling

Sources: [src/f5_tts/train/datasets/prepare_csv_wavs.py:92-155](), [src/f5_tts/train/datasets/prepare_csv_wavs.py:67-90](), [src/f5_tts/train/datasets/prepare_csv_wavs.py:206-237]()

### Command Line Interface

The `prepare_csv_wavs.py` script provides a CLI through the `cli()` function:

```bash
# Fine-tuning (default - uses PRETRAINED_VOCAB_PATH)
python prepare_csv_wavs.py /input/dataset/path /output/dataset/path

# Pre-training (creates new vocabulary)
python prepare_csv_wavs.py /input/dataset/path /output/dataset/path --pretrain

# Custom worker count
python prepare_csv_wavs.py /input/dataset/path /output/dataset/path --workers 4
```

### CLI Implementation Details

| Parameter | Function | Default Value |
|-----------|----------|---------------|
| `inp_dir` | Input directory with CSV-WAV format | Required |
| `out_dir` | Output directory for processed dataset | Required |
| `--pretrain` | Create new vocabulary vs. use `PRETRAINED_VOCAB_PATH` | `False` (fine-tuning) |
| `--workers` | Number of `ThreadPoolExecutor` workers | `MAX_WORKERS` |

The CLI calls `prepare_and_save_set()` which orchestrates:
1. `prepare_csv_wavs_dir()` for processing
2. `save_prepped_dataset()` for output generation
3. Vocabulary handling based on `is_finetune` flag

Sources: [src/f5_tts/train/datasets/prepare_csv_wavs.py:245-283](), [src/f5_tts/train/datasets/prepare_csv_wavs.py:238-243]()

## Specialized Dataset Preparation Scripts

### Emilia Dataset Preparation (`prepare_emilia.py`)

The Emilia dataset preparation handles multilingual Chinese-English speech data:

Emilia Dataset Processing Pipeline

```mermaid
flowchart TD
    subgraph "Input Processing"
        JSONLFiles["*.jsonl files\nper audio directory"]
        AudioDirs["Audio directories\nZH/ and EN/"]
        FilterSets["Quality filters\nout_zh, out_en sets"]
    end

    subgraph "Processing Functions"
        DealWithAudioDir["deal_with_audio_dir()\nprocess single directory"]
        ProcessPoolExecutor["ProcessPoolExecutor\nmax_workers=32"]
        RepetitionFound["repetition_found()\nfilter repetitive text"]
        ConvertCharToPinyin["convert_char_to_pinyin()\npolyphone=True"]
    end

    subgraph "Quality Filtering"
        BadCaseZH["bad_case_zh counter\nfilter low-quality ZH"]
        BadCaseEN["bad_case_en counter\nfilter low-quality EN"]
        TextNormalization["Text normalization\n, → ，, ! → ！"]
    end

    subgraph "Output Generation"
        ArrowWriter["ArrowWriter\nraw.arrow dataset"]
        DurationJSON["duration.json\nmetadata file"]
        VocabTXT["vocab.txt\nsorted vocabulary"]
    end

    JSONLFiles --> DealWithAudioDir
    AudioDirs --> ProcessPoolExecutor
    FilterSets --> RepetitionFound
    
    DealWithAudioDir --> ConvertCharToPinyin
    ProcessPoolExecutor --> BadCaseZH
    ProcessPoolExecutor --> BadCaseEN
    RepetitionFound --> TextNormalization
    
    ConvertCharToPinyin --> ArrowWriter
    TextNormalization --> DurationJSON
    BadCaseZH --> VocabTXT
    BadCaseEN --> VocabTXT
```

### WenetSpeech4TTS Preparation (`prepare_wenetspeech4tts.py`)

Handles WenetSpeech4TTS dataset with nested directory structure:

| Component | Function | Purpose |
|-----------|----------|---------|
| Text Processing | `deal_with_sub_path_files()` | Process txts/ directory |
| Audio Loading | `torchaudio.load()` | Extract audio and duration |
| Dataset Creation | `Dataset.from_dict()` | Create HuggingFace dataset |
| Vocabulary Generation | Character/pinyin tokenization | Create vocab.txt |

### Dataset Statistics and Quality Metrics

The preparation scripts provide comprehensive statistics:

```python
# Example output from prepare_emilia.py
print(f"For {dataset_name}, sample count: {len(result)}")
print(f"For {dataset_name}, vocab size is: {len(text_vocab_set)}")
print(f"For {dataset_name}, total {sum(duration_list) / 3600:.2f} hours")
print(f"Bad zh transcription case: {total_bad_case_zh}")
print(f"Bad en transcription case: {total_bad_case_en}")
```

### Evaluation Dataset Preparation (`utils_eval.py`)

The evaluation utilities provide dataset preparation for benchmarking:

| Function | Purpose | Output Format |
|----------|---------|---------------|
| `get_seedtts_testset_metainfo()` | Process SeedTTS test metadata | `(utt, prompt_text, prompt_wav, gt_text, gt_wav)` |
| `get_librispeech_test_clean_metainfo()` | Process LibriSpeech test data | `(gen_utt, ref_txt, ref_wav, gen_txt, gen_wav)` |
| `get_inference_prompt()` | Create inference prompts | Batched prompts for evaluation |

Sources: [src/f5_tts/train/datasets/prepare_emilia.py:111-172](), [src/f5_tts/train/datasets/prepare_wenetspeech4tts.py:21-94](), [src/f5_tts/eval/utils_eval.py:18-205]()

## Data Structures and File Formats

### Input Format Processing

The `read_audio_text_pairs()` function processes CSV metadata:

```python
# CSV format parsed by read_audio_text_pairs()
audio_file|text_transcription
segment_0|this is a sample text
segment_1|another example of text
```

Processing details:
- Delimiter: Pipe character (`|`)
- UTF-8-sig encoding to handle BOM
- Relative paths resolved against parent directory
- `csv.reader(csvfile, delimiter="|")`

### Arrow Dataset Structure

The `ArrowWriter` creates datasets with consistent schema:

| Field | Type | Description | Source Function |
|-------|------|-------------|-----------------|
| `audio_path` | string | Absolute path to audio file | `process_audio_file()` |
| `text` | string | Processed text (pinyin if applicable) | `batch_convert_texts()` |
| `duration` | float | Audio duration in seconds | `get_audio_duration()` |

### Output File Generation

The `save_prepped_dataset()` function creates three output files:

1. **raw.arrow**: Main dataset via `ArrowWriter(writer_batch_size=100)`
2. **duration.json**: Duration list for `DynamicBatchSampler`
3. **vocab.txt**: Vocabulary tokens (sorted character set)

### Vocabulary Handling Logic

```python
# Fine-tuning: Copy pre-trained vocabulary
if is_finetune:
    shutil.copy2(PRETRAINED_VOCAB_PATH, voca_out_path)
# Pre-training: Create new vocabulary from dataset
else:
    with open(voca_out_path, "w") as f:
        for vocab in sorted(text_vocab_set):
            f.write(vocab + "\n")
```

Sources: [src/f5_tts/train/datasets/prepare_csv_wavs.py:189-204](), [src/f5_tts/train/datasets/prepare_csv_wavs.py:206-237](), [src/f5_tts/train/datasets/prepare_csv_wavs.py:223-231]()

## Text Processing and Tokenization

### Text Normalization

The system performs several text normalization steps:
- Converting to lowercase
- Stripping whitespace
- For Chinese: converting punctuation (`,` to `，`, `!` to `！`, `?` to `？`)

### Chinese Pinyin Conversion

For Chinese text, the system can convert characters to pinyin representation:

```
你好世界 → ni3 hao3 shi4 jie4
```

This conversion is performed using the `convert_char_to_pinyin` function, which handles polyphonic characters (characters with multiple pronunciations).

Sources: [src/f5_tts/train/finetune_gradio.py:182-184](), [src/f5_tts/train/datasets/prepare_emilia.py:140-141]()

### Vocabulary Handling

The system handles vocabulary in two different ways depending on whether you're fine-tuning or pre-training:

1. **Fine-tuning**: Uses the vocabulary from the pre-trained model (typically the Emilia ZH-EN pinyin vocabulary)
2. **Pre-training**: Creates a new vocabulary from all unique tokens in the dataset

If the vocabulary needs to be extended (for example, when fine-tuning with new tokens), the system can expand the model's embedding matrix to accommodate the new tokens.

Sources: [src/f5_tts/train/finetune_gradio.py:995-1032](), [src/f5_tts/train/datasets/prepare_csv_wavs.py:223-232]()

## Audio Processing and Mel-Spectrogram Conversion

### Audio Duration Extraction (`get_audio_duration()`)

The system uses a robust two-stage duration extraction:

Audio Duration Extraction Pipeline

```mermaid
flowchart TD
    subgraph "Primary Method"
        AudioPath["audio_path"]
        FFProbe["ffprobe subprocess\n-v error -show_entries format=duration"]
        ParseDuration["parse duration string\nfloat(result.stdout.strip())"]
    end

    subgraph "Fallback Method"
        TorchAudio["torchaudio.load(audio_path)"]
        CalcDuration["audio.shape[1] / sample_rate"]
    end

    subgraph "Error Handling"
        Timeout["subprocess timeout=5"]
        SubprocessError["SubprocessError handling"]
        RuntimeError["RuntimeError if both fail"]
    end

    AudioPath --> FFProbe
    FFProbe --> ParseDuration
    FFProbe --> Timeout
    Timeout --> SubprocessError
    SubprocessError --> TorchAudio
    TorchAudio --> CalcDuration
    ParseDuration --> Duration["return duration"]
    CalcDuration --> Duration
    TorchAudio --> RuntimeError
```

### Mel-Spectrogram Processing (`MelSpec` class)

The `MelSpec` module in `modules.py` provides mel-spectrogram conversion:

| Backend | Function | Usage |
|---------|----------|--------|
| Vocos | `get_vocos_mel_spectrogram()` | `torchaudio.transforms.MelSpectrogram` |
| BigVGAN | `get_bigvgan_mel_spectrogram()` | `librosa_mel_fn` with custom processing |

### Dataset Loading with Mel-Spectrogram Support

The `CustomDataset` class handles mel-spectrogram conversion during training:

```python
class CustomDataset(Dataset):
    def __init__(self, mel_spec_module=None, preprocessed_mel=False):
        self.mel_spectrogram = MelSpec(
            n_fft=1024, hop_length=256, win_length=1024,
            n_mel_channels=100, target_sample_rate=24000,
            mel_spec_type="vocos"
        )
    
    def __getitem__(self, index):
        # Load audio and convert to mel-spectrogram
        audio, source_sample_rate = torchaudio.load(audio_path)
        mel_spec = self.mel_spectrogram(audio)
        return {"mel_spec": mel_spec, "text": text}
```

### Audio Filtering Logic

The `process_audio_file()` function applies duration filtering:
- Validates file existence with `Path(audio_path).exists()`
- Filters duration range: typically 0.3-30 seconds
- Handles corrupted files gracefully

Sources: [src/f5_tts/train/datasets/prepare_csv_wavs.py:157-187](), [src/f5_tts/model/modules.py:107-147](), [src/f5_tts/model/dataset.py:82-162]()

### Audio Chunking

For longer audio files, the system includes a `Slicer` class that can automatically split audio into smaller segments based on silence detection:

```mermaid
flowchart LR
    subgraph "Audio Chunking"
        Input["Long Audio Input"]
        RMS["Calculate RMS Energy"]
        DetectSilence["Detect Silent Frames"]
        DetermineChunks["Determine Chunk Boundaries"]
        ExtractChunks["Extract Audio Chunks"]
        Output["Chunked Audio Segments"]
    end
    
    Input --> RMS
    RMS --> DetectSilence
    DetectSilence --> DetermineChunks
    DetermineChunks --> ExtractChunks
    ExtractChunks --> Output
```

The slicer uses these parameters:
- `threshold`: RMS energy threshold for silence detection
- `min_length`: Minimum chunk length in milliseconds
- `min_interval`: Minimum silence interval for splitting
- `max_sil_kept`: Maximum silence to keep at chunk boundaries

Sources: [src/f5_tts/train/finetune_gradio.py:186-333]()

## Dataset Loading and Training Integration

### Dataset Loading Architecture

The `load_dataset()` function in `dataset.py` creates training-ready datasets:

Dataset Loading and Integration Pipeline

```mermaid
flowchart TD
    subgraph "Prepared Dataset Files"
        RawArrow["raw.arrow\nArrow format dataset"]
        DurationJSON["duration.json\nDuration metadata"]
        VocabTXT["vocab.txt\nTokenizer vocabulary"]
    end

    subgraph "Dataset Loading Functions"
        LoadDataset["load_dataset()\ndataset.py:243-303"]
        LoadFromDisk["load_from_disk()\nDataset_.from_file()"]
        LoadDuration["json.load(duration.json)\nfor DynamicBatchSampler"]
    end

    subgraph "Dataset Classes"
        CustomDataset["CustomDataset\nAudio loading + MelSpec"]
        HFDataset["HFDataset\nHugging Face wrapper"]
        DynamicBatchSampler["DynamicBatchSampler\nFrame-based batching"]
    end

    subgraph "Training Components"
        CollateFn["collate_fn()\nBatch padding"]
        MelSpec["MelSpec\nmel-spectrogram conversion"]
        DataLoader["DataLoader\nPyTorch integration"]
    end

    RawArrow --> LoadFromDisk
    DurationJSON --> LoadDuration
    VocabTXT --> LoadDataset
    
    LoadFromDisk --> CustomDataset
    LoadDataset --> HFDataset
    LoadDuration --> DynamicBatchSampler
    
    CustomDataset --> MelSpec
    CustomDataset --> CollateFn
    DynamicBatchSampler --> DataLoader
    CollateFn --> DataLoader
```

### Dataset Class Implementation

The `CustomDataset` class handles audio loading and mel-spectrogram conversion:

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `__init__()` | Initialize with mel-spectrogram config | `MelSpec(n_fft=1024, hop_length=256)` |
| `get_frame_len()` | Calculate frame length for batching | `duration * sample_rate / hop_length` |
| `__getitem__()` | Load audio and convert to mel-spec | `torchaudio.load()` → `mel_spectrogram()` |

### Dynamic Batching (`DynamicBatchSampler`)

The `DynamicBatchSampler` creates efficient batches based on audio frame length:

```python
class DynamicBatchSampler(Sampler):
    def __init__(self, sampler, frames_threshold, max_samples=0):
        # Sort by frame length for efficient batching
        indices.sort(key=lambda elem: elem[1])
        # Create batches within frame threshold
        if batch_frames + frame_len <= self.frames_threshold:
            batch.append(idx)
```

### Collation Function (`collate_fn()`)

The `collate_fn()` handles batch padding:
- Pads mel-spectrograms to max length in batch
- Creates attention masks for variable-length sequences
- Returns tensors ready for model input

Sources: [src/f5_tts/model/dataset.py:243-303](), [src/f5_tts/model/dataset.py:82-162](), [src/f5_tts/model/dataset.py:166-237](), [src/f5_tts/model/dataset.py:309-331]()

## Best Practices

1. **Audio Quality**:
   - Use consistent audio quality (ideally 24kHz sample rate)
   - Keep audio segments between 1-30 seconds (ideally 2-15 seconds)
   - Ensure clean recordings with minimal background noise

2. **Text Quality**:
   - Ensure accurate transcriptions
   - Use consistent punctuation styles
   - Verify that text and audio are well-aligned

3. **Dataset Size**:
   - For fine-tuning: 30+ minutes of speech can produce good results
   - For pre-training: More data yields better results (ideally 10+ hours)

4. **Parallel Processing**:
   - Use the `--workers` option to speed up dataset preparation
   - The system automatically uses multiple CPU cores when available

5. **Vocabulary Management**:
   - For fine-tuning, check if new symbols need to be added to the vocabulary
   - If expanding vocabulary, the model embeddings will need to be expanded as well

Sources: [src/f5_tts/train/finetune_gradio.py:802-816](), [src/f5_tts/train/datasets/prepare_csv_wavs.py:37-43]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/f5_tts/model/trainer.py](src/f5_tts/model/trainer.py)
- [src/f5_tts/train/train.py](src/f5_tts/train/train.py)

</details>



This document covers the core training orchestration system for F5-TTS models, including the `Trainer` class, optimization strategies, checkpoint management, and training loop execution. The training pipeline handles model preparation, data loading, gradient computation, and model state management during training.

For dataset preparation and processing, see [Dataset Preparation](#4.1). For the interactive training interface, see [Fine-tuning Interface](#4.3). For model architecture details, see [Core Model Architecture](#2).

## Training System Architecture

The training pipeline centers around the `Trainer` class which orchestrates all aspects of model training including optimization, checkpointing, and monitoring.

```mermaid
graph TD
    subgraph "Configuration Layer"
        HydraConfig["Hydra Config Management<br/>@hydra.main decorator"]
        ModelConfig["model_cfg<br/>OmegaConf structure"]
        TrainingConfig["Training Parameters<br/>epochs, learning_rate, etc."]
    end
    
    subgraph "Core Training Components"
        TrainerClass["Trainer class<br/>src/f5_tts/model/trainer.py"]
        CFMModel["CFM model<br/>Conditional Flow Matching"]
        Accelerator["Accelerator<br/>Multi-GPU coordination"]
        EMAModel["EMA model<br/>Exponential Moving Average"]
    end
    
    subgraph "Optimization System"
        Optimizer["AdamW / BitsAndBytes<br/>self.optimizer"]
        Scheduler["SequentialLR<br/>warmup + decay"]
        GradAccum["Gradient Accumulation<br/>grad_accumulation_steps"]
        GradClip["Gradient Clipping<br/>max_grad_norm"]
    end
    
    subgraph "Data Pipeline"
        Dataset["train_dataset<br/>Dataset object"]
        DataLoader["DataLoader<br/>with collate_fn"]
        BatchSampler["DynamicBatchSampler<br/>frame-based batching"]
    end
    
    subgraph "Checkpointing & Logging"
        Checkpoints["Checkpoint Management<br/>save_checkpoint/load_checkpoint"]
        WandB["WandB Logger<br/>experiment tracking"]
        TensorBoard["TensorBoard Logger<br/>local logging"]
        SampleGen["Sample Generation<br/>log_samples"]
    end
    
    HydraConfig --> ModelConfig
    ModelConfig --> TrainingConfig
    TrainingConfig --> TrainerClass
    
    TrainerClass --> CFMModel
    TrainerClass --> Accelerator
    TrainerClass --> EMAModel
    TrainerClass --> Optimizer
    TrainerClass --> Scheduler
    
    Dataset --> DataLoader
    DataLoader --> BatchSampler
    DataLoader --> TrainerClass
    
    TrainerClass --> Checkpoints
    TrainerClass --> WandB
    TrainerClass --> TensorBoard
    TrainerClass --> SampleGen
    
    Optimizer --> GradAccum
    Optimizer --> GradClip
```

**Sources:** [src/f5_tts/model/trainer.py:26-141](), [src/f5_tts/train/train.py:17-67]()

## Training Loop Execution Flow

The training loop implements gradient accumulation, EMA updates, and periodic checkpointing with comprehensive logging.

```mermaid
sequenceDiagram
    participant Main as "train.py main()"
    participant Trainer as "Trainer.train()"
    participant DataLoader as "DataLoader"
    participant Model as "CFM model"
    participant EMA as "EMA model"
    participant Checkpoint as "Checkpoint System"
    
    Main->>Trainer: Initialize with model_cfg
    Trainer->>DataLoader: Create with DynamicBatchSampler
    Trainer->>Checkpoint: load_checkpoint()
    Checkpoint-->>Trainer: start_update
    
    loop "For each epoch"
        loop "For each batch"
            DataLoader->>Trainer: batch data
            Trainer->>Model: forward pass
            Model-->>Trainer: loss, cond, pred
            Trainer->>Trainer: accelerator.backward(loss)
            
            alt "sync_gradients"
                Trainer->>Trainer: clip_grad_norm_()
                Trainer->>Trainer: optimizer.step()
                Trainer->>Trainer: scheduler.step()
                Trainer->>EMA: ema_model.update()
                Trainer->>Trainer: global_update += 1
                
                alt "global_update % save_per_updates == 0"
                    Trainer->>Checkpoint: save_checkpoint(global_update)
                end
                
                alt "log_samples enabled"
                    Trainer->>Model: sample() for monitoring
                    Trainer->>Trainer: save generated audio
                end
            end
        end
    end
    
    Trainer->>Checkpoint: save_checkpoint(final, last=True)
    Trainer->>Trainer: accelerator.end_training()
```

**Sources:** [src/f5_tts/model/trainer.py:262-440](), [src/f5_tts/model/trainer.py:339-437]()

## Configuration Management

The training system uses Hydra for configuration management with structured config files that define model architecture, training parameters, and dataset specifications.

| Configuration Section | Purpose | Key Parameters |
|----------------------|---------|----------------|
| `model_cfg.model` | Model architecture and components | `backbone`, `arch`, `tokenizer`, `mel_spec` |
| `model_cfg.optim` | Optimization settings | `epochs`, `learning_rate`, `num_warmup_updates`, `grad_accumulation_steps` |
| `model_cfg.datasets` | Data loading configuration | `batch_size_per_gpu`, `batch_size_type`, `max_samples`, `num_workers` |
| `model_cfg.ckpts` | Checkpoint and logging settings | `save_per_updates`, `keep_last_n_checkpoints`, `logger` |

The training script initializes the model and trainer from these configurations:

```python
# Model initialization from config
model = CFM(
    transformer=model_cls(**model_arc, text_num_embeds=vocab_size, mel_dim=model_cfg.model.mel_spec.n_mel_channels),
    mel_spec_kwargs=model_cfg.model.mel_spec,
    vocab_char_map=vocab_char_map,
)

# Trainer initialization with config parameters
trainer = Trainer(
    model,
    epochs=model_cfg.optim.epochs,
    learning_rate=model_cfg.optim.learning_rate,
    # ... other parameters from config
)
```

**Sources:** [src/f5_tts/train/train.py:17-67](), [src/f5_tts/model/trainer.py:27-56]()

## Checkpoint Management System

The checkpoint system handles model state persistence with support for EMA models, optimizer states, and backward compatibility.

```mermaid
graph TD
    subgraph "Checkpoint Components"
        CheckpointDict["Checkpoint Dictionary<br/>model_state_dict, optimizer_state_dict, ema_model_state_dict"]
        SaveLogic["save_checkpoint()<br/>Regular and last checkpoints"]
        LoadLogic["load_checkpoint()<br/>Automatic checkpoint discovery"]
        RotationLogic["Checkpoint Rotation<br/>keep_last_n_checkpoints"]
    end
    
    subgraph "Checkpoint Types"
        Regular["model_{update}.pt<br/>Regular training checkpoints"]
        Last["model_last.pt<br/>Latest checkpoint"]
        Pretrained["pretrained_*.pt/.safetensors<br/>Base model checkpoints"]
    end
    
    subgraph "State Management"
        ModelState["Model State<br/>CFM parameters"]
        OptimizerState["Optimizer State<br/>AdamW state"]
        EMAState["EMA State<br/>Exponential moving average"]
        SchedulerState["Scheduler State<br/>Learning rate schedule"]
        UpdateCounter["Update Counter<br/>Training progress"]
    end
    
    SaveLogic --> CheckpointDict
    CheckpointDict --> Regular
    CheckpointDict --> Last
    LoadLogic --> Regular
    LoadLogic --> Last  
    LoadLogic --> Pretrained
    
    CheckpointDict --> ModelState
    CheckpointDict --> OptimizerState
    CheckpointDict --> EMAState
    CheckpointDict --> SchedulerState
    CheckpointDict --> UpdateCounter
    
    RotationLogic --> Regular
```

The checkpoint loading prioritizes training checkpoints over pretrained models and handles backward compatibility:

| Checkpoint Priority | File Pattern | Purpose |
|--------------------|-------------|----------|
| 1. Latest training | `model_last.pt` | Most recent training state |
| 2. Regular training | `model_{update}.pt` | Numbered training checkpoints |
| 3. Pretrained models | `pretrained_*.pt/.safetensors` | Base model initialization |

**Sources:** [src/f5_tts/model/trainer.py:147-261](), [src/f5_tts/model/trainer.py:182-260]()

## Optimization and Scheduling

The training pipeline implements a two-phase learning rate schedule with gradient accumulation and optional gradient clipping.

```mermaid
graph LR
    subgraph "Optimizer Configuration"
        OptimizerChoice["Optimizer Selection<br/>AdamW vs BitsAndBytes"]
        LearningRate["Base Learning Rate<br/>from config"]
        Parameters["Model Parameters<br/>CFM model params"]
    end
    
    subgraph "Learning Rate Schedule"
        WarmupPhase["Warmup Phase<br/>LinearLR: 1e-8 → 1.0"]
        DecayPhase["Decay Phase<br/>LinearLR: 1.0 → 1e-8"]
        SequentialLR["SequentialLR<br/>Combines warmup + decay"]
    end
    
    subgraph "Gradient Processing"
        GradAccumulation["Gradient Accumulation<br/>grad_accumulation_steps"]
        GradClipping["Gradient Clipping<br/>max_grad_norm"]
        SyncGradients["Gradient Synchronization<br/>accelerator.sync_gradients"]
    end
    
    OptimizerChoice --> LearningRate
    LearningRate --> Parameters
    Parameters --> WarmupPhase
    
    WarmupPhase --> DecayPhase
    WarmupPhase --> SequentialLR
    DecayPhase --> SequentialLR
    
    SequentialLR --> GradAccumulation
    GradAccumulation --> GradClipping
    GradClipping --> SyncGradients
```

The scheduler configuration adapts to multi-GPU training:

| Parameter | Formula | Purpose |
|-----------|---------|----------|
| `warmup_updates` | `num_warmup_updates * num_processes` | Fixed warmup steps across GPUs |
| `total_updates` | `ceil(len(dataloader) / grad_accumulation_steps) * epochs` | Total training steps |
| `decay_updates` | `total_updates - warmup_updates` | Decay phase duration |

**Sources:** [src/f5_tts/model/trainer.py:135-141](), [src/f5_tts/model/trainer.py:313-326](), [src/f5_tts/model/trainer.py:376-382]()

## Logging and Monitoring

The training pipeline supports multiple logging backends and includes sample generation for qualitative monitoring.

```mermaid
graph TD
    subgraph "Logging Backends"
        WandBLogger["WandB Logger<br/>accelerator.init_trackers()"]
        TensorBoardLogger["TensorBoard Logger<br/>SummaryWriter"]
        LocalLogger["Local Logging<br/>Progress bars and console"]
    end
    
    subgraph "Logged Metrics"
        TrainingLoss["Training Loss<br/>CFM loss per batch"]
        LearningRate["Learning Rate<br/>scheduler.get_last_lr()"]
        DurationLoss["Duration Loss<br/>Optional duration predictor"]
        UpdateProgress["Update Progress<br/>global_update counter"]
    end
    
    subgraph "Sample Generation"
        SampleCondition["Sample Condition<br/>log_samples=True"]
        VocoderSetup["Vocoder Setup<br/>load_vocoder()"]
        InferenceGeneration["Inference Generation<br/>model.sample()"]
        AudioSaving["Audio Saving<br/>torchaudio.save()"]
    end
    
    WandBLogger --> TrainingLoss
    WandBLogger --> LearningRate
    WandBLogger --> DurationLoss
    
    TensorBoardLogger --> TrainingLoss
    TensorBoardLogger --> LearningRate
    
    LocalLogger --> UpdateProgress
    
    SampleCondition --> VocoderSetup
    VocoderSetup --> InferenceGeneration
    InferenceGeneration --> AudioSaving
```

Sample generation creates comparative audio files for monitoring training progress:

| Sample Type | Filename Pattern | Purpose |
|-------------|-----------------|----------|
| Generated audio | `update_{global_update}_gen.wav` | Model output quality |
| Reference audio | `update_{global_update}_ref.wav` | Target audio comparison |

**Sources:** [src/f5_tts/model/trainer.py:59-100](), [src/f5_tts/model/trainer.py:391-436](), [src/f5_tts/model/trainer.py:405-436]()

---

# Page: Fine-tuning Interface

# Fine-tuning Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/f5_tts/train/finetune_cli.py](src/f5_tts/train/finetune_cli.py)
- [src/f5_tts/train/finetune_gradio.py](src/f5_tts/train/finetune_gradio.py)

</details>



The Fine-tuning Interface provides a comprehensive web-based graphical user interface for adapting pre-trained F5-TTS models to custom datasets and voices. This interface streamlines the entire fine-tuning workflow from data preparation through model evaluation, offering both novice and advanced users intuitive access to F5-TTS training capabilities.

For information about the underlying training pipeline and core algorithms, see [Training Pipeline](#4.2). For command-line alternatives, see [Command Line Interface](#3.2). For production deployment of fine-tuned models, see [Deployment](#5).

## Interface Architecture

The fine-tuning interface is implemented as a Gradio application that orchestrates multiple training components through a tabbed interface. The system manages the complete lifecycle of custom model creation.

```mermaid
graph TD
    subgraph "finetune_gradio.py"
        GradioApp["Gradio Application"]
        ProjectMgmt["Project Management"]
        DataPipeline["Data Processing Pipeline"]
        TrainingOrchestrator["Training Orchestrator"]
        InferenceEngine["Inference Engine"]
    end
    
    subgraph "Core Components"
        SettingsManager["Settings Manager<br/>save_settings()<br/>load_settings()"]
        ProcessManager["Process Manager<br/>start_training()<br/>stop_training()"]
        DataProcessor["Data Processor<br/>transcribe_all()<br/>create_metadata()"]
        ModelManager["Model Manager<br/>infer()<br/>prune_checkpoint()"]
    end
    
    subgraph "External Dependencies"
        FinetuneCliPy["finetune_cli.py"]
        F5TTSAPI["F5TTS API"]
        TranscribeUtils["transcribe utils"]
        TorchComponents["PyTorch Components"]
    end
    
    GradioApp --> ProjectMgmt
    GradioApp --> DataPipeline
    GradioApp --> TrainingOrchestrator
    GradioApp --> InferenceEngine
    
    ProjectMgmt --> SettingsManager
    DataPipeline --> DataProcessor
    TrainingOrchestrator --> ProcessManager
    InferenceEngine --> ModelManager
    
    ProcessManager --> FinetuneCliPy
    DataProcessor --> TranscribeUtils
    ModelManager --> F5TTSAPI
    SettingsManager --> TorchComponents
```

**Sources:** [src/f5_tts/train/finetune_gradio.py:1-1866]()

## Project Management System

The interface organizes fine-tuning work into discrete projects, each containing datasets, configurations, and trained models. Projects are managed through a centralized system that handles creation, selection, and persistence.

```mermaid
graph LR
    subgraph "Project Structure"
        ProjectRoot["path_data/{project_name}"]
        DatasetDir["dataset/"]
        WavsDir["wavs/"]
        MetadataFile["metadata.csv"]
        RawArrow["raw.arrow"]
        VocabFile["vocab.txt"]
        DurationJson["duration.json"]
    end
    
    subgraph "Project Operations"
        CreateProject["create_data_project()"]
        GetProjects["get_list_projects()"]
        LoadSettings["load_settings()"]
        SaveSettings["save_settings()"]
    end
    
    subgraph "Checkpoint Management"
        CheckpointDir["ckpts/{project_name}/"]
        PretrainedModels["pretrained_*.pt"]
        TrainedModels["model_*.pt"]
        LastModel["model_last.pt"]
        SampleAudio["samples/*.wav"]
    end
    
    CreateProject --> ProjectRoot
    GetProjects --> ProjectRoot
    LoadSettings --> CheckpointDir
    SaveSettings --> CheckpointDir
    
    ProjectRoot --> DatasetDir
    ProjectRoot --> WavsDir
    ProjectRoot --> MetadataFile
    ProjectRoot --> RawArrow
    ProjectRoot --> VocabFile
    ProjectRoot --> DurationJson
```

**Sources:** [src/f5_tts/train/finetune_gradio.py:45-47](), [src/f5_tts/train/finetune_gradio.py:595-617](), [src/f5_tts/train/finetune_gradio.py:61-171]()

## Data Processing Pipeline

The interface provides a comprehensive data processing pipeline that transforms raw audio files into training-ready datasets. This pipeline includes audio transcription, segmentation, and metadata generation.

### Transcription Workflow

```mermaid
graph TB
    subgraph "Input Sources"
        AudioFiles["Audio Files<br/>wav, mp3, flac, etc."]
        UserDataset["User Dataset<br/>dataset/ folder"]
        LanguageConfig["Language Configuration"]
    end
    
    subgraph "Audio Processing"
        AudioSlicer["Slicer Class<br/>slice audio segments"]
        AudioNormalization["Audio Normalization<br/>24kHz, mono"]
        DurationCalculation["get_audio_duration()"]
    end
    
    subgraph "Transcription Engine"
        TranscribeFunction["transcribe()<br/>from utils_infer"]
        TextProcessing["Text Processing<br/>convert_char_to_pinyin()"]
        MetadataGeneration["Metadata Generation<br/>name|text format"]
    end
    
    subgraph "Output Artifacts"
        ProcessedWavs["wavs/ directory"]
        MetadataCSV["metadata.csv"]
        TranscriptionInfo["transcription statistics"]
    end
    
    AudioFiles --> AudioSlicer
    UserDataset --> AudioSlicer
    LanguageConfig --> TranscribeFunction
    
    AudioSlicer --> AudioNormalization
    AudioNormalization --> DurationCalculation
    DurationCalculation --> TranscribeFunction
    
    TranscribeFunction --> TextProcessing
    TextProcessing --> MetadataGeneration
    
    MetadataGeneration --> ProcessedWavs
    MetadataGeneration --> MetadataCSV
    MetadataGeneration --> TranscriptionInfo
```

**Sources:** [src/f5_tts/train/finetune_gradio.py:619-687](), [src/f5_tts/train/finetune_gradio.py:181-295](), [src/f5_tts/train/finetune_gradio.py:175-179]()

### Data Preparation and Validation

The `create_metadata()` function processes transcribed audio files into Arrow format datasets suitable for training:

```mermaid
graph TD
    subgraph "Input Validation"
        MetadataCSV["metadata.csv"]
        AudioPathValidation["get_correct_audio_path()"]
        DurationValidation["Duration Validation<br/>1-30 seconds"]
        TextValidation["Text Length Validation<br/>minimum 3 characters"]
    end
    
    subgraph "Text Processing"
        PinyinConversion["convert_char_to_pinyin()"]
        VocabGeneration["Vocabulary Generation"]
        TokenizerSelection["Tokenizer Type Selection<br/>pinyin/char/custom"]
    end
    
    subgraph "Dataset Creation"
        ArrowWriter["ArrowWriter<br/>raw.arrow creation"]
        DurationJson["duration.json<br/>statistics"]
        VocabTxt["vocab.txt<br/>character mapping"]
    end
    
    subgraph "Output Statistics"
        SampleCount["Sample Count"]
        TotalDuration["Total Duration"]
        DurationRange["Min/Max Duration"]
        VocabSize["Vocabulary Size"]
    end
    
    MetadataCSV --> AudioPathValidation
    AudioPathValidation --> DurationValidation
    DurationValidation --> TextValidation
    
    TextValidation --> PinyinConversion
    PinyinConversion --> VocabGeneration
    VocabGeneration --> TokenizerSelection
    
    TokenizerSelection --> ArrowWriter
    ArrowWriter --> DurationJson
    ArrowWriter --> VocabTxt
    
    DurationJson --> SampleCount
    DurationJson --> TotalDuration
    DurationJson --> DurationRange
    VocabTxt --> VocabSize
```

**Sources:** [src/f5_tts/train/finetune_gradio.py:728-835](), [src/f5_tts/train/finetune_gradio.py:697-726]()

## Vocabulary Management

The interface provides sophisticated vocabulary management capabilities for handling multilingual and custom tokenization scenarios.

### Vocabulary Extension System

```mermaid
graph LR
    subgraph "Vocabulary Sources"
        BaseVocab["Emilia_ZH_EN_pinyin/vocab.txt<br/>Base vocabulary"]
        CustomSymbols["Custom Symbols<br/>comma-separated input"]
        ProjectVocab["Project vocab.txt<br/>extended vocabulary"]
    end
    
    subgraph "Vocabulary Operations"
        VocabCheck["vocab_check()<br/>missing symbol detection"]
        VocabExtend["vocab_extend()<br/>vocabulary expansion"]
        VocabCount["vocab_count()<br/>size calculation"]
    end
    
    subgraph "Model Updates"
        EmbeddingExpansion["expand_model_embeddings()<br/>model weight expansion"]
        CheckpointCreation["Extended Checkpoint<br/>pretrained_*.pt"]
        ModelCompatibility["Model Compatibility<br/>F5TTS_v1_Base/F5TTS_Base/E2TTS_Base"]
    end
    
    BaseVocab --> VocabCheck
    CustomSymbols --> VocabExtend
    VocabCheck --> VocabExtend
    
    VocabExtend --> EmbeddingExpansion
    EmbeddingExpansion --> CheckpointCreation
    CheckpointCreation --> ModelCompatibility
    
    VocabExtend --> ProjectVocab
    ProjectVocab --> VocabCount
```

**Sources:** [src/f5_tts/train/finetune_gradio.py:1000-1061](), [src/f5_tts/train/finetune_gradio.py:1063-1107](), [src/f5_tts/train/finetune_gradio.py:956-994]()

## Training Orchestration

The interface manages training through a sophisticated process orchestration system that handles both streaming and non-streaming training modes.

### Training Process Management

```mermaid
graph TD
    subgraph "Training Configuration"
        TrainingParams["Training Parameters<br/>epochs, learning_rate, batch_size"]
        ModelConfig["Model Configuration<br/>F5TTS_v1_Base/F5TTS_Base/E2TTS_Base"]
        DatasetConfig["Dataset Configuration<br/>tokenizer, mixed_precision"]
        CheckpointConfig["Checkpoint Configuration<br/>save_per_updates, keep_last_n"]
    end
    
    subgraph "Process Management"
        StartTraining["start_training()<br/>subprocess.Popen"]
        StopTraining["stop_training()<br/>process termination"]
        ProcessMonitoring["Process Monitoring<br/>training_process global"]
        StreamOutput["Stream Output<br/>stdout/stderr queues"]
    end
    
    subgraph "Training Execution"
        AccelerateLaunch["accelerate launch<br/>distributed training"]
        FinetuneCliPy["finetune_cli.py<br/>training script"]
        ProgressParsing["Progress Parsing<br/>regex pattern matching"]
        StatusUpdates["Status Updates<br/>Gradio interface"]
    end
    
    TrainingParams --> StartTraining
    ModelConfig --> StartTraining
    DatasetConfig --> StartTraining
    CheckpointConfig --> StartTraining
    
    StartTraining --> AccelerateLaunch
    AccelerateLaunch --> FinetuneCliPy
    FinetuneCliPy --> ProgressParsing
    ProgressParsing --> StatusUpdates
    
    StartTraining --> ProcessMonitoring
    ProcessMonitoring --> StopTraining
    ProcessMonitoring --> StreamOutput
    StreamOutput --> StatusUpdates
```

**Sources:** [src/f5_tts/train/finetune_gradio.py:326-582](), [src/f5_tts/train/finetune_gradio.py:584-593](), [src/f5_tts/train/finetune_gradio.py:298-324]()

### Auto-Configuration System

The interface includes intelligent auto-configuration that estimates optimal training parameters based on dataset characteristics and available hardware:

| Configuration Parameter | Auto-Calculation Method | Source Function |
|-------------------------|-------------------------|-----------------|
| `batch_size_per_gpu` | Based on GPU memory and max sample length | `calculate_train()` |
| `max_samples` | 25% of total samples if < 64 samples | `calculate_train()` |
| `num_warmup_updates` | 5% of total samples, minimum input value | `calculate_train()` |
| `epochs` | Based on target 1.2M updates maximum | `calculate_train()` |
| `learning_rate` | 1e-5 for finetune, 7.5e-5 for training | `calculate_train()` |

**Sources:** [src/f5_tts/train/finetune_gradio.py:842-929]()

## Model Testing and Inference

The interface provides integrated model testing capabilities that allow users to evaluate fine-tuned models without leaving the training environment.

### Inference Engine

```mermaid
graph LR
    subgraph "Inference Configuration"
        ModelSelection["Model Selection<br/>F5TTS_v1_Base/F5TTS_Base/E2TTS_Base"]
        CheckpointSelection["Checkpoint Selection<br/>get_checkpoints_project()"]
        InferenceParams["Inference Parameters<br/>nfe_step, speed, seed"]
        EMASettings["EMA Settings<br/>use_ema checkbox"]
    end
    
    subgraph "Inference Process"
        F5TTSInitialization["F5TTS API Initialization<br/>model, ckpt_file, vocab_file"]
        InferenceExecution["infer()<br/>ref_file, ref_text, gen_text"]
        AudioGeneration["Audio Generation<br/>tempfile output"]
        DeviceManagement["Device Management<br/>CPU/GPU switching"]
    end
    
    subgraph "Sample Management"
        RandomSampling["get_random_sample_infer()<br/>dataset sampling"]
        ReferenceAudio["Reference Audio<br/>ground truth"]
        ReferenceText["Reference Text<br/>transcription"]
        GeneratedText["Generated Text<br/>synthesis target"]
    end
    
    ModelSelection --> F5TTSInitialization
    CheckpointSelection --> F5TTSInitialization
    InferenceParams --> InferenceExecution
    EMASettings --> F5TTSInitialization
    
    F5TTSInitialization --> InferenceExecution
    InferenceExecution --> AudioGeneration
    InferenceExecution --> DeviceManagement
    
    RandomSampling --> ReferenceAudio
    RandomSampling --> ReferenceText
    RandomSampling --> GeneratedText
```

**Sources:** [src/f5_tts/train/finetune_gradio.py:1161-1207](), [src/f5_tts/train/finetune_gradio.py:1213-1266](), [src/f5_tts/train/finetune_gradio.py:1152-1159]()

## Configuration Persistence

The interface maintains training configurations through a JSON-based settings system that persists parameters across sessions and provides project-specific defaults.

### Settings Management

```mermaid
graph TD
    subgraph "Settings Structure"
        SettingsJson["setting.json<br/>per-project configuration"]
        DefaultSettings["Default Settings<br/>embedded in load_settings()"]
        ProjectPath["ckpts/{project_name}/setting.json"]
    end
    
    subgraph "Configuration Parameters"
        ModelParams["Model Parameters<br/>exp_name, tokenizer_type"]
        TrainingParams["Training Parameters<br/>learning_rate, batch_size_per_gpu"]
        OptimizationParams["Optimization Parameters<br/>grad_accumulation_steps, max_grad_norm"]
        CheckpointParams["Checkpoint Parameters<br/>save_per_updates, keep_last_n"]
        SystemParams["System Parameters<br/>mixed_precision, logger"]
    end
    
    subgraph "Settings Operations"
        LoadSettings["load_settings()<br/>JSON deserialization"]
        SaveSettings["save_settings()<br/>JSON serialization"]
        DefaultMerging["Default Merging<br/>update() operation"]
    end
    
    SettingsJson --> LoadSettings
    DefaultSettings --> DefaultMerging
    LoadSettings --> DefaultMerging
    
    ModelParams --> SaveSettings
    TrainingParams --> SaveSettings
    OptimizationParams --> SaveSettings
    CheckpointParams --> SaveSettings
    SystemParams --> SaveSettings
    
    SaveSettings --> ProjectPath
    ProjectPath --> SettingsJson
```

**Sources:** [src/f5_tts/train/finetune_gradio.py:61-111](), [src/f5_tts/train/finetune_gradio.py:114-171]()

## System Monitoring

The interface includes comprehensive system monitoring capabilities that provide real-time information about hardware utilization and training progress.

### Hardware Monitoring

```mermaid
graph LR
    subgraph "GPU Monitoring"
        CUDAStats["CUDA Statistics<br/>torch.cuda.get_device_properties()"]
        XPUStats["XPU Statistics<br/>torch.xpu.get_device_properties()"]
        MPSStats["MPS Statistics<br/>torch.backends.mps"]
        GPUMemory["GPU Memory<br/>allocated/reserved tracking"]
    end
    
    subgraph "System Monitoring"
        CPUStats["CPU Statistics<br/>psutil.cpu_percent()"]
        SystemMemory["System Memory<br/>psutil.virtual_memory()"]
        ProcessInfo["Process Information<br/>psutil.Process()"]
        ProcessPriority["Process Priority<br/>nice value"]
    end
    
    subgraph "Monitoring Functions"
        GetGPUStats["get_gpu_stats()"]
        GetCPUStats["get_cpu_stats()"]
        GetCombinedStats["get_combined_stats()"]
        AutoUpdate["Auto Update<br/>Gradio interface"]
    end
    
    CUDAStats --> GetGPUStats
    XPUStats --> GetGPUStats
    MPSStats --> GetGPUStats
    GPUMemory --> GetGPUStats
    
    CPUStats --> GetCPUStats
    SystemMemory --> GetCPUStats
    ProcessInfo --> GetCPUStats
    ProcessPriority --> GetCPUStats
    
    GetGPUStats --> GetCombinedStats
    GetCPUStats --> GetCombinedStats
    GetCombinedStats --> AutoUpdate
```

**Sources:** [src/f5_tts/train/finetune_gradio.py:1268-1347]()

## Interface Tabs and Workflow

The Gradio interface organizes functionality into logical tabs that guide users through the complete fine-tuning workflow:

| Tab Name | Primary Function | Key Components |
|----------|------------------|----------------|
| **Transcribe Data** | Audio transcription and segmentation | `transcribe_all()`, `Slicer` class |
| **Vocab Check** | Vocabulary validation and extension | `vocab_check()`, `vocab_extend()` |
| **Prepare Data** | Dataset preparation and validation | `create_metadata()`, Arrow format conversion |
| **Train Model** | Model training orchestration | `start_training()`, `stop_training()` |
| **Test Model** | Model inference and evaluation | `infer()`, F5TTS API integration |
| **Prune Checkpoint** | Model optimization and compression | `prune_checkpoint()`, safetensors support |
| **System Info** | Hardware monitoring and diagnostics | `get_combined_stats()`, real-time updates |

**Sources:** [src/f5_tts/train/finetune_gradio.py:1360-1845]()

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/f5_tts/configs/F5TTS_Base.yaml](src/f5_tts/configs/F5TTS_Base.yaml)
- [src/f5_tts/configs/F5TTS_Small.yaml](src/f5_tts/configs/F5TTS_Small.yaml)
- [src/f5_tts/configs/F5TTS_v1_Base.yaml](src/f5_tts/configs/F5TTS_v1_Base.yaml)

</details>



This document covers the configuration system for F5-TTS models, including the available model variants, their parameter settings, and how to customize configurations for different use cases. The configuration files define model architecture, training parameters, dataset settings, and checkpoint management.

For information about the training pipeline that uses these configurations, see [Training Pipeline](#4.2). For details about dataset preparation referenced in configurations, see [Dataset Preparation](#4.1).

## Configuration System Overview

The F5-TTS configuration system uses YAML files with Hydra framework integration for managing model parameters, training settings, and experiment tracking. Each configuration file defines a complete training setup including model architecture, optimizer settings, dataset parameters, and checkpoint management.

### Configuration Structure

```mermaid
graph TB
    Config["Configuration File (.yaml)"]
    
    Config --> Hydra["hydra"]
    Config --> Datasets["datasets"]
    Config --> Optim["optim"]
    Config --> Model["model"]
    Config --> Ckpts["ckpts"]
    
    Hydra --> RunDir["run.dir"]
    
    Datasets --> Name["name"]
    Datasets --> BatchSize["batch_size_per_gpu"]
    Datasets --> BatchType["batch_size_type"]
    Datasets --> MaxSamples["max_samples"]
    Datasets --> NumWorkers["num_workers"]
    
    Optim --> Epochs["epochs"]
    Optim --> LR["learning_rate"]
    Optim --> Warmup["num_warmup_updates"]
    Optim --> GradAccum["grad_accumulation_steps"]
    Optim --> MaxGradNorm["max_grad_norm"]
    
    Model --> ModelName["name"]
    Model --> Tokenizer["tokenizer"]
    Model --> Backbone["backbone"]
    Model --> Arch["arch"]
    Model --> MelSpec["mel_spec"]
    Model --> Vocoder["vocoder"]
    
    Arch --> Dim["dim"]
    Arch --> Depth["depth"]
    Arch --> Heads["heads"]
    Arch --> FFMult["ff_mult"]
    Arch --> TextDim["text_dim"]
    
    MelSpec --> SampleRate["target_sample_rate"]
    MelSpec --> MelChannels["n_mel_channels"]
    MelSpec --> HopLength["hop_length"]
    MelSpec --> SpecType["mel_spec_type"]
    
    Ckpts --> Logger["logger"]
    Ckpts --> SaveUpdates["save_per_updates"]
    Ckpts --> SaveDir["save_dir"]
```

Sources: [src/f5_tts/configs/F5TTS_Small.yaml:1-55](), [src/f5_tts/configs/F5TTS_Base.yaml:1-54](), [src/f5_tts/configs/F5TTS_v1_Base.yaml:1-55]()

## Model Variants

The F5-TTS system provides three pre-configured model variants with different computational requirements and performance characteristics.

### Variant Comparison

| Parameter | F5TTS_Small | F5TTS_Base | F5TTS_v1_Base |
|-----------|-------------|------------|---------------|
| `dim` | 768 | 1024 | 1024 |
| `depth` | 18 | 22 | 22 |
| `heads` | 12 | 16 | 16 |
| `ff_mult` | 2 | 2 | 2 |
| `text_dim` | 512 | 512 | 512 |
| `text_mask_padding` | False | False | True |
| `qk_norm` | - | - | null |
| `pe_attn_head` | 1 | 1 | null |
| `conv_layers` | 4 | 4 | 4 |
| `max_samples` | 64 | 64 | 64 |

### Model Architecture Differences

```mermaid
graph LR
    subgraph "F5TTS_Small"
        SmallDiT["DiT Backbone"]
        SmallDim["768 dim"]
        SmallDepth["18 layers"]
        SmallHeads["12 heads"]
        SmallDiT --> SmallDim
        SmallDiT --> SmallDepth
        SmallDiT --> SmallHeads
    end
    
    subgraph "F5TTS_Base"
        BaseDiT["DiT Backbone"]
        BaseDim["1024 dim"]
        BaseDepth["22 layers"]
        BaseHeads["16 heads"]
        BaseDiT --> BaseDim
        BaseDiT --> BaseDepth
        BaseDiT --> BaseHeads
    end
    
    subgraph "F5TTS_v1_Base"
        V1DiT["DiT Backbone"]
        V1Dim["1024 dim"]
        V1Depth["22 layers"]
        V1Heads["16 heads"]
        V1TextMask["text_mask_padding: True"]
        V1QKNorm["qk_norm: null"]
        V1DiT --> V1Dim
        V1DiT --> V1Depth
        V1DiT --> V1Heads
        V1DiT --> V1TextMask
        V1DiT --> V1QKNorm
    end
    
    SmallDiT -.-> BaseDiT
    BaseDiT -.-> V1DiT
```

Sources: [src/f5_tts/configs/F5TTS_Small.yaml:25-36](), [src/f5_tts/configs/F5TTS_Base.yaml:25-36](), [src/f5_tts/configs/F5TTS_v1_Base.yaml:25-37]()

## Configuration Parameters

### Model Architecture Parameters

The `model.arch` section defines the transformer architecture parameters:

| Parameter | Description | Small | Base | v1_Base |
|-----------|-------------|-------|------|---------|
| `dim` | Model dimension | 768 | 1024 | 1024 |
| `depth` | Number of transformer layers | 18 | 22 | 22 |
| `heads` | Number of attention heads | 12 | 16 | 16 |
| `ff_mult` | Feedforward multiplier | 2 | 2 | 2 |
| `text_dim` | Text embedding dimension | 512 | 512 | 512 |
| `text_mask_padding` | Enable text mask padding | False | False | True |
| `conv_layers` | Number of convolutional layers | 4 | 4 | 4 |
| `pe_attn_head` | Position encoding attention head | 1 | 1 | null |
| `attn_backend` | Attention backend | torch | torch | torch |
| `attn_mask_enabled` | Enable attention masking | False | False | False |
| `checkpoint_activations` | Enable activation checkpointing | False | False | False |

### Mel-Spectrogram Configuration

The `model.mel_spec` section configures audio processing parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `target_sample_rate` | 24000 | Target audio sample rate |
| `n_mel_channels` | 100 | Number of mel-frequency channels |
| `hop_length` | 256 | STFT hop length |
| `win_length` | 1024 | STFT window length |
| `n_fft` | 1024 | FFT size |
| `mel_spec_type` | vocos | Mel-spectrogram type (vocos or bigvgan) |

### Training Parameters

The `optim` section defines optimizer and training settings:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `epochs` | 11 | Number of training epochs |
| `learning_rate` | 7.5e-5 | Initial learning rate |
| `num_warmup_updates` | 20000 | Warmup steps |
| `grad_accumulation_steps` | 1 | Gradient accumulation steps |
| `max_grad_norm` | 1.0 | Gradient clipping threshold |
| `bnb_optimizer` | False | Use BitsAndBytes 8-bit optimizer |

### Dataset Configuration

The `datasets` section configures data loading parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `name` | Emilia_ZH_EN | Dataset name |
| `batch_size_per_gpu` | 38400 | Batch size per GPU |
| `batch_size_type` | frame | Batch size type (frame or sample) |
| `max_samples` | 64 | Maximum sequences per batch |
| `num_workers` | 16 | Number of data loader workers |

Sources: [src/f5_tts/configs/F5TTS_Small.yaml:5-18](), [src/f5_tts/configs/F5TTS_Base.yaml:5-18](), [src/f5_tts/configs/F5TTS_v1_Base.yaml:5-18]()

## Tokenizer Configuration

The tokenizer configuration determines how text is processed and encoded:

```mermaid
graph TB
    TokenizerConfig["model.tokenizer"]
    
    TokenizerConfig --> TokenizerType["tokenizer: pinyin"]
    TokenizerConfig --> TokenizerPath["tokenizer_path: null"]
    TokenizerConfig --> CustomPath["Custom tokenizer path"]
    
    TokenizerType --> PinyinProcessor["Pinyin Text Processing"]
    TokenizerPath --> DefaultVocab["Default Vocabulary"]
    CustomPath --> CustomVocab["Custom vocab.txt"]
    
    PinyinProcessor --> TextEmbedding["Text Embeddings"]
    DefaultVocab --> TextEmbedding
    CustomVocab --> TextEmbedding
    
    TextEmbedding --> ModelArch["Model Architecture"]
```

| Parameter | Value | Description |
|-----------|-------|-------------|
| `tokenizer` | pinyin | Tokenizer type (pinyin or custom) |
| `tokenizer_path` | null | Path to custom vocabulary file |

For custom tokenizers, set `tokenizer` to `"custom"` and provide a `tokenizer_path` pointing to a `vocab.txt` file.

Sources: [src/f5_tts/configs/F5TTS_Small.yaml:22-23](), [src/f5_tts/configs/F5TTS_Base.yaml:22-23](), [src/f5_tts/configs/F5TTS_v1_Base.yaml:22-23]()

## Vocoder Configuration

The vocoder configuration controls the neural vocoder used for audio synthesis:

| Parameter | Description | Value |
|-----------|-------------|-------|
| `is_local` | Use local vocoder checkpoint | False |
| `local_path` | Path to local vocoder | null |

When `is_local` is `False`, the system downloads pre-trained vocoders from Hugging Face. Set `is_local` to `True` and provide `local_path` to use a local vocoder checkpoint.

## Checkpoint Management

The `ckpts` section configures experiment tracking and checkpoint saving:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `logger` | wandb | Logging backend (wandb, tensorboard, or null) |
| `log_samples` | True | Generate inference samples during training |
| `save_per_updates` | 50000 | Save checkpoint every N updates |
| `keep_last_n_checkpoints` | -1 | Number of checkpoints to keep (-1 for all) |
| `last_per_updates` | 5000 | Save last checkpoint every N updates |
| `save_dir` | Dynamic path | Checkpoint save directory |

The `save_dir` uses Hydra interpolation to create organized checkpoint directories based on model configuration:
```
ckpts/${model.name}_${model.mel_spec.mel_spec_type}_${model.tokenizer}_${datasets.name}
```

Sources: [src/f5_tts/configs/F5TTS_Small.yaml:48-54](), [src/f5_tts/configs/F5TTS_Base.yaml:48-54](), [src/f5_tts/configs/F5TTS_v1_Base.yaml:49-55]()

## Hydra Integration

The configuration system integrates with Hydra for experiment management:

```mermaid
graph TB
    HydraConfig["hydra.run.dir"]
    
    HydraConfig --> DirTemplate["ckpts/${model.name}_${model.mel_spec.mel_spec_type}_${model.tokenizer}_${datasets.name}/${now:%Y-%m-%d}/${now:%H-%M-%S}"]
    
    DirTemplate --> ModelName["${model.name}"]
    DirTemplate --> MelSpecType["${model.mel_spec.mel_spec_type}"]
    DirTemplate --> TokenizerType["${model.tokenizer}"]
    DirTemplate --> DatasetName["${datasets.name}"]
    DirTemplate --> DateTime["${now:%Y-%m-%d}/${now:%H-%M-%S}"]
    
    ModelName --> ExampleDir["ckpts/F5TTS_Base_vocos_pinyin_Emilia_ZH_EN/2024-01-15/14-30-25/"]
    MelSpecType --> ExampleDir
    TokenizerType --> ExampleDir
    DatasetName --> ExampleDir
    DateTime --> ExampleDir
```

The Hydra `run.dir` configuration creates timestamped directories for each training run, ensuring experiment reproducibility and organization.

Sources: [src/f5_tts/configs/F5TTS_Small.yaml:1-3](), [src/f5_tts/configs/F5TTS_Base.yaml:1-3](), [src/f5_tts/configs/F5TTS_v1_Base.yaml:1-3]()

## Customizing Configurations

To create custom model configurations:

1. **Copy an existing configuration**: Start with the variant closest to your requirements
2. **Modify architecture parameters**: Adjust `dim`, `depth`, `heads` for different model sizes
3. **Update training settings**: Modify `learning_rate`, `epochs`, `batch_size_per_gpu` for your setup
4. **Configure dataset**: Set `datasets.name` and related parameters for your data
5. **Set checkpoint paths**: Update `ckpts.save_dir` and logging preferences

### Example Custom Configuration

To create a medium-sized model between Small and Base:

```yaml
model:
  name: F5TTS_Medium
  arch:
    dim: 896        # Between 768 (Small) and 1024 (Base)
    depth: 20       # Between 18 (Small) and 22 (Base)
    heads: 14       # Between 12 (Small) and 16 (Base)
    # ... other parameters
```

### Configuration Validation

The configuration system validates parameters during model initialization. Key validation points include:

- `dim` must be divisible by `heads`
- `max_samples` should be adjusted based on available GPU memory
- `batch_size_per_gpu` must fit within GPU memory constraints
- `mel_spec_type` must match available vocoder configurations

Sources: [src/f5_tts/configs/F5TTS_Small.yaml:20-46](), [src/f5_tts/configs/F5TTS_Base.yaml:20-46](), [src/f5_tts/configs/F5TTS_v1_Base.yaml:20-47]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/f5_tts/eval/README.md](src/f5_tts/eval/README.md)
- [src/f5_tts/eval/eval_infer_batch.py](src/f5_tts/eval/eval_infer_batch.py)
- [src/f5_tts/eval/eval_librispeech_test_clean.py](src/f5_tts/eval/eval_librispeech_test_clean.py)
- [src/f5_tts/eval/eval_seedtts_testset.py](src/f5_tts/eval/eval_seedtts_testset.py)
- [src/f5_tts/eval/eval_utmos.py](src/f5_tts/eval/eval_utmos.py)
- [src/f5_tts/infer/speech_edit.py](src/f5_tts/infer/speech_edit.py)

</details>



This page documents the evaluation system for F5-TTS, explaining the methods, metrics, and processes used to assess the quality and performance of text-to-speech models. The evaluation framework focuses on objective metrics that quantify various aspects of synthesized speech quality.

For information about the training process itself, see [Training Pipeline](#4.2).

## Evaluation Overview

The F5-TTS evaluation system employs multiple objective metrics to comprehensively assess generated speech quality. The evaluation pipeline consists of three main stages:

1. **Test Dataset Preparation**: Preparation of standardized datasets for consistent evaluation
2. **Batch Inference**: Generation of speech samples using the TTS models  
3. **Objective Evaluation**: Application of automated metrics to quantify speech quality
4. **Speech Editing Evaluation**: Assessment of speech modification capabilities

```mermaid
flowchart LR
    subgraph "Dataset_Preparation"
        get_seedtts_testset_metainfo["get_seedtts_testset_metainfo()"]
        get_librispeech_test_clean_metainfo["get_librispeech_test_clean_metainfo()"]
        get_inference_prompt["get_inference_prompt()"]
    end
    
    subgraph "Batch_Inference"
        eval_infer_batch_py["eval_infer_batch.py"]
        CFM_sample["CFM.sample()"]
        load_checkpoint["load_checkpoint()"]
        load_vocoder["load_vocoder()"]
    end
    
    subgraph "Objective_Evaluation"
        run_asr_wer["run_asr_wer()"]
        run_sim["run_sim()"]
        eval_utmos_py["eval_utmos.py"]
    end
    
    subgraph "Speech_Editing"
        speech_edit_py["speech_edit.py"]
        edit_mask["edit_mask processing"]
    end
    
    get_seedtts_testset_metainfo --> get_inference_prompt
    get_librispeech_test_clean_metainfo --> get_inference_prompt
    get_inference_prompt --> eval_infer_batch_py
    
    eval_infer_batch_py --> CFM_sample
    load_checkpoint --> CFM_sample
    load_vocoder --> CFM_sample
    
    CFM_sample --> run_asr_wer
    CFM_sample --> run_sim
    CFM_sample --> eval_utmos_py
    
    speech_edit_py --> edit_mask
    edit_mask --> CFM_sample
```

Diagram: F5-TTS Evaluation System Architecture

Sources: [src/f5_tts/eval/README.md:10-52](), [src/f5_tts/eval/eval_infer_batch.py:39-211](), [src/f5_tts/infer/speech_edit.py:1-206]()

## Evaluation Datasets

The evaluation system uses standardized datasets to ensure consistent and comparable results:

1. **Seed-TTS testset**: A dataset specifically designed for TTS evaluation, with support for both Chinese and English. Available from [seed-tts-eval](https://github.com/BytedanceSpeech/seed-tts-eval).

2. **LibriSpeech test-clean**: A standard dataset widely used in speech research. The F5-TTS evaluation focuses on a filtered subset with 4-10 second clips, particularly for cross-sentence evaluation.

```mermaid
flowchart LR
    subgraph "Dataset_Functions"
        get_seedtts_testset_metainfo["get_seedtts_testset_metainfo()"]
        get_librispeech_test_clean_metainfo["get_librispeech_test_clean_metainfo()"]
        get_seed_tts_test["get_seed_tts_test()"]
        get_librispeech_test["get_librispeech_test()"]
    end
    
    subgraph "Dataset_Paths"
        seedtts_test_zh["data/seedtts_testset/zh/meta.lst"]
        seedtts_test_en["data/seedtts_testset/en/meta.lst"]
        librispeech_pc["data/librispeech_pc_test_clean_cross_sentence.lst"]
    end
    
    subgraph "Testset_Identifiers"
        seedtts_zh_id["seedtts_test_zh"]
        seedtts_en_id["seedtts_test_en"]
        librispeech_id["ls_pc_test_clean"]
    end
    
    seedtts_test_zh --> get_seedtts_testset_metainfo
    seedtts_test_en --> get_seedtts_testset_metainfo
    librispeech_pc --> get_librispeech_test_clean_metainfo
    
    get_seedtts_testset_metainfo --> get_seed_tts_test
    get_librispeech_test_clean_metainfo --> get_librispeech_test
    
    get_seed_tts_test --> seedtts_zh_id
    get_seed_tts_test --> seedtts_en_id
    get_librispeech_test --> librispeech_id
```

Diagram: Dataset Processing Functions and Identifiers

Sources: [src/f5_tts/eval/README.md:12-18](), [src/f5_tts/eval/eval_seedtts_testset.py:37-42](), [src/f5_tts/eval/eval_librispeech_test_clean.py:39-42](), [src/f5_tts/eval/eval_infer_batch.py:84-95]()

## Evaluation Metrics

The F5-TTS evaluation framework utilizes three primary objective metrics:

### Word Error Rate (WER)

WER measures the accuracy of the synthesized speech by comparing ASR-transcribed text with the original input text.

- For Chinese: Uses the Paraformer-zh ASR model
- For English: Uses the Faster-Whisper ASR model

### Voice Similarity (SIM)

SIM measures how well the synthesized speech maintains the voice characteristics of the reference audio. It uses the WavLM model to extract speech embeddings and calculates similarity between the reference and generated speech.

### UTMOS Score

UTMOS (University of Tokyo Mean Opinion Score) provides an automated prediction of subjective speech quality, approximating human perceptual judgments.

```mermaid
flowchart TD
    subgraph "WER_Implementation"
        direction LR
        gen_audio1["Generated Audio"] --> asr_model["ASR Model\n(funasr/paraformer-zh\nSystran/faster-whisper-large-v3)"]
        asr_model --> transcript["Transcribed Text"]
        transcript --> run_asr_wer["run_asr_wer()"]
        orig_text["Original Text"] --> run_asr_wer
        run_asr_wer --> wer_score["WER Score\n(Lower is better)"]
    end
    
    subgraph "SIM_Implementation"
        direction LR
        gen_audio2["Generated Audio"] --> wavlm_model["WavLM Model\nwavlm_large_finetune.pth"]
        ref_audio["Reference Audio"] --> wavlm_model
        wavlm_model --> run_sim["run_sim()"]
        run_sim --> sim_score["Similarity Score\n(Higher is better)"]
    end
    
    subgraph "UTMOS_Implementation"
        direction LR
        gen_audio3["Generated Audio"] --> torch_hub_load["torch.hub.load()\ntarepan/SpeechMOS:v1.2.0"]
        torch_hub_load --> utmos_predictor["utmos22_strong"]
        utmos_predictor --> mos_score["MOS Quality Score\n(Higher is better)"]
    end
```

Diagram: Evaluation Metrics Implementation with Code Entities

Sources: [src/f5_tts/eval/eval_seedtts_testset.py:60-73](), [src/f5_tts/eval/eval_librispeech_test_clean.py:61-74](), [src/f5_tts/eval/eval_utmos.py:18-35]()

## Speech Editing Evaluation

The F5-TTS system includes specialized evaluation for speech editing tasks, implemented in `speech_edit.py`. This allows assessment of the model's ability to modify specific portions of existing speech while maintaining naturalness.

### Speech Editing Process

The speech editing evaluation uses an `edit_mask` to specify which portions of the audio should be regenerated:

```mermaid
flowchart LR
    subgraph "Speech_Edit_Pipeline"
        audio_to_edit["audio_to_edit\n(Reference Audio)"]
        origin_text["origin_text\n(Original Text)"]
        target_text["target_text\n(Target Text)"]
        parts_to_edit["parts_to_edit\n(Time Segments)"]
        
        audio_to_edit --> edit_mask_generation["edit_mask Generation"]
        parts_to_edit --> edit_mask_generation
        edit_mask_generation --> edit_mask["edit_mask\n(Boolean Tensor)"]
        
        edit_mask --> CFM_sample["CFM.sample()"]
        target_text --> CFM_sample
        audio_to_edit --> CFM_sample
        
        CFM_sample --> generated_wave["Generated Audio"]
        generated_wave --> save_output["torchaudio.save()"]
    end
```

Diagram: Speech Editing Evaluation Pipeline

The implementation supports both English and Chinese speech editing with configurable parameters:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `audio_to_edit` | Path to source audio file | `"examples/basic/basic_ref_en.wav"` |
| `origin_text` | Original transcription | `"Some call me nature, others call me mother nature."` |
| `target_text` | Target transcription | `"Some call me optimist, others call me realist."` |
| `parts_to_edit` | Time segments to modify (seconds) | `[[1.42, 2.44], [4.04, 4.9]]` |
| `fix_duration` | Fixed duration for replacements | `[1.2, 1]` |

Sources: [src/f5_tts/infer/speech_edit.py:74-91](), [src/f5_tts/infer/speech_edit.py:144-188]()

## Running Evaluations

### Setup

To run evaluations, you need to install the required dependencies:

```bash
pip install -e .[eval]
```

### Model Checkpoint Preparation

Download the necessary evaluation model checkpoints:

1. Chinese ASR Model: Paraformer-zh (for WER)
2. English ASR Model: Faster-Whisper (for WER)
3. WavLM Model (for similarity measurements)

### Batch Inference

To generate speech samples for evaluation, run the batch inference script:

```bash
accelerate config  # if not set before
bash src/f5_tts/eval/eval_infer_batch.sh
```

The script contains example commands for different models and configurations. For example:

```bash
# For F5-TTS with 16 NFE (Number of Function Evaluations)
accelerate launch src/f5_tts/eval/eval_infer_batch.py -s 0 -n "F5TTS_v1_Base" -t "seedtts_test_zh" -nfe 16

# For E2-TTS with 32 NFE and midpoint sampling
accelerate launch src/f5_tts/eval/eval_infer_batch.py -s 0 -n "E2TTS_Base" -c 1200000 -t "seedtts_test_zh" -o "midpoint" -ss 0
```

### Running Objective Evaluations

After generating samples, run the evaluation scripts to calculate objective metrics:

```mermaid
flowchart TD
    subgraph "Evaluation_Execution"
        direction TB
        eval_infer_batch_py["1. eval_infer_batch.py\n--expname --testset --nfestep"]
        
        subgraph "2. Evaluation Scripts"
            eval_seedtts_testset_py["eval_seedtts_testset.py\n--eval_task wer/sim --lang zh/en"]
            eval_librispeech_test_clean_py["eval_librispeech_test_clean.py\n--eval_task wer/sim"]
            eval_utmos_py["eval_utmos.py\n--audio_dir --ext"]
        end
        
        subgraph "3. Output Files"
            wer_results_jsonl["_wer_results.jsonl"]
            sim_results_jsonl["_sim_results.jsonl"]
            utmos_results_jsonl["_utmos_results.jsonl"]
        end
        
        eval_infer_batch_py --> eval_seedtts_testset_py
        eval_infer_batch_py --> eval_librispeech_test_clean_py
        eval_infer_batch_py --> eval_utmos_py
        
        eval_seedtts_testset_py --> wer_results_jsonl
        eval_seedtts_testset_py --> sim_results_jsonl
        eval_librispeech_test_clean_py --> wer_results_jsonl
        eval_librispeech_test_clean_py --> sim_results_jsonl
        eval_utmos_py --> utmos_results_jsonl
    end
```

Diagram: Evaluation Execution Workflow with File Names

Sources: [src/f5_tts/eval/README.md:20-52](), [src/f5_tts/eval/eval_infer_batch.py:39-52](), [src/f5_tts/eval/eval_seedtts_testset.py:74-75](), [src/f5_tts/eval/eval_utmos.py:24]()

#### WER Evaluation

For Chinese Seed-TTS test set:
```bash
python src/f5_tts/eval/eval_seedtts_testset.py --eval_task wer --lang zh --gen_wav_dir <GEN_WAV_DIR> --gpu_nums 8
```

For LibriSpeech test-clean (cross-sentence):
```bash
python src/f5_tts/eval/eval_librispeech_test_clean.py --eval_task wer --gen_wav_dir <GEN_WAV_DIR> --librispeech_test_clean_path <TEST_CLEAN_PATH>
```

#### SIM Evaluation

For similarity evaluation:
```bash
python src/f5_tts/eval/eval_seedtts_testset.py --eval_task sim --lang zh --gen_wav_dir <GEN_WAV_DIR> --gpu_nums 8
```

#### UTMOS Evaluation

For quality evaluation:
```bash
python src/f5_tts/eval/eval_utmos.py --audio_dir <WAV_DIR> --ext wav
```

## Evaluation Results

The evaluation scripts generate detailed JSON files with per-sample results and summary statistics. Results are saved to the following files in the generated audio directory:

- WER results: `_wer_results.jsonl`
- SIM results: `_sim_results.jsonl`
- UTMOS results: `_utmos_results.jsonl`

Each file contains individual metric scores for each sample and an overall average at the end.

| Metric | Higher is Better | Description | Implementation |
|--------|------------------|-------------|----------------|
| WER    | No (lower better)| Word Error Rate between transcribed and original text | [eval_seedtts_testset.py:60-71]() |
| SIM    | Yes              | Voice similarity between generated and reference audio | [eval_seedtts_testset.py:67-71]() |
| UTMOS  | Yes              | Predicted Mean Opinion Score for audio quality | [eval_utmos.py:26-35]() |

Sources: [src/f5_tts/eval/eval_seedtts_testset.py:75-85](), [src/f5_tts/eval/eval_librispeech_test_clean.py:76-86](), [src/f5_tts/eval/eval_utmos.py:24-38]()

## Multi-GPU Acceleration

The evaluation scripts support multi-GPU processing for faster evaluation using the `Accelerator` class and multiprocessing:

### Batch Inference Acceleration

```python
# Accelerator setup for distributed inference
accelerator = Accelerator()
device = f"cuda:{accelerator.process_index}"

# Splitting prompts across processes
with accelerator.split_between_processes(prompts_all) as prompts:
    for prompt in tqdm(prompts, disable=not accelerator.is_local_main_process):
        # Process each prompt on different GPU
```

### Evaluation Script Acceleration

```python
# Splitting test set across multiple GPUs
gpus = list(range(args.gpu_nums))
test_set = get_seed_tts_test(metalst, gen_wav_dir, gpus)

# Running evaluation in parallel
with mp.Pool(processes=len(gpus)) as pool:
    args = [(rank, lang, sub_test_set, asr_ckpt_dir) for (rank, sub_test_set) in test_set]
    results = pool.map(run_asr_wer, args)
```

| Component | Acceleration Method | Implementation |
|-----------|-------------------|----------------|
| Batch Inference | `Accelerator` | [eval_infer_batch.py:28-29]() |
| WER/SIM Evaluation | `multiprocessing.Pool` | [eval_seedtts_testset.py:60-71]() |
| Process Synchronization | `accelerator.wait_for_everyone()` | [eval_infer_batch.py:167-203]() |

Sources: [src/f5_tts/eval/eval_infer_batch.py:28-29](), [src/f5_tts/eval/eval_infer_batch.py:167-203](), [src/f5_tts/eval/eval_seedtts_testset.py:42-71](), [src/f5_tts/eval/eval_librispeech_test_clean.py:42-72]()

## Conclusion

The F5-TTS evaluation system provides a comprehensive framework for assessing TTS model quality through objective metrics. By combining WER (accuracy), SIM (voice similarity), and UTMOS (perceptual quality), the system offers a multi-dimensional view of speech synthesis performance. The automated evaluation pipeline facilitates consistent benchmarking across different model configurations and enables objective comparison between different TTS approaches.

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [src/f5_tts/runtime/triton_trtllm/README.md](src/f5_tts/runtime/triton_trtllm/README.md)
- [src/f5_tts/runtime/triton_trtllm/run.sh](src/f5_tts/runtime/triton_trtllm/run.sh)

</details>



This page provides an overview of deployment options for F5-TTS in production environments. We'll cover the different deployment strategies, how to containerize the system using Docker, and how to leverage Triton Inference Server with TensorRT-LLM for high-performance production deployments. For training and fine-tuning setup, see [Training System](#4), and for inference options, see [Inference System](#3).

## Deployment Architecture Overview

F5-TTS offers multiple deployment options to suit different performance requirements and infrastructure constraints. The general deployment architecture follows a progression from development to optimization to production deployment.

```mermaid
graph LR
    subgraph "Development"
        PyTorchModel["PyTorch Model"]
        F5TTSAPI["F5TTS API"]
    end
    
    subgraph "Optimization"
        TRTConversion["TensorRT-LLM Conversion"]
        VocoderONNX["Vocoder ONNX Export"]
    end
    
    subgraph "Deployment"
        TritonServer["Triton Inference Server"]
        DockerContainer["Docker Container"]
        gRPCInterface["gRPC/HTTP Interface"]
    end
    
    PyTorchModel --> TRTConversion
    PyTorchModel --> F5TTSAPI
    F5TTSAPI --> DockerContainer
    TRTConversion --> TritonServer
    VocoderONNX --> TritonServer
    TritonServer --> gRPCInterface
    gRPCInterface --> "Client Applications"
    DockerContainer --> "Web Interface / CLI"
```

Sources: [README.md:110-123]()

## Docker Deployment

Docker provides an easy way to package and deploy F5-TTS with all its dependencies, ensuring consistent operation across different environments.

### Using Pre-built Images

F5-TTS provides pre-built Docker images that can be pulled directly from GitHub Container Registry.

```bash
# Run from GitHub Container Registry
docker container run --rm -it --gpus=all --mount 'type=volume,source=f5-tts,target=/root/.cache/huggingface/hub/' -p 7860:7860 ghcr.io/swivid/f5-tts:main
```

For quick access to the web interface:

```bash
# Quickstart if you want to just run the web interface (not CLI)
docker container run --rm -it --gpus=all --mount 'type=volume,source=f5-tts,target=/root/.cache/huggingface/hub/' -p 7860:7860 ghcr.io/swivid/f5-tts:main f5-tts_infer-gradio --host 0.0.0.0
```

Sources: [README.md:98-108]()

### Building Custom Docker Images

You can build your own Docker image with the provided Dockerfile:

```bash
# Build from Dockerfile
docker build -t f5tts:v1 .
```

The Dockerfile configuration:
- Base image: `pytorch/pytorch:2.4.0-cuda12.4-cudnn9-devel`
- Installs system dependencies including `sox`, `ffmpeg`, `libsndfile1-dev`
- Clones the F5-TTS repository and installs via `pip install -e .`
- Exposes port 7860 for Gradio interface
- Sets up HuggingFace cache volume at `/root/.cache/huggingface/hub/`

Sources: [Dockerfile:1-31]()

### Docker Compose Example

Here's a Docker Compose example for deploying F5-TTS with GPU support:

```yaml
services:
  f5-tts:
    image: ghcr.io/swivid/f5-tts:main
    ports:
      - "7860:7860"
    environment:
      GRADIO_SERVER_PORT: 7860
    entrypoint: ["f5-tts_infer-gradio", "--port", "7860", "--host", "0.0.0.0"]
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]

volumes:
  f5-tts:
    driver: local
```

Sources: [README.md:151-173]()

## Triton and TensorRT-LLM Integration

For high-performance production environments, F5-TTS can be deployed using NVIDIA Triton Inference Server with TensorRT-LLM optimization. This approach offers significantly faster inference speeds compared to standard PyTorch deployment.

### Triton Deployment Architecture

```mermaid
graph TD
    subgraph "Model Preparation"
        F5TTSModel["F5TTS_Base model_1200000.pt"]
        VocabFile["vocab.txt"]
        VocosModel["Vocos Vocoder"]
        ConvertScript["scripts/convert_checkpoint.py"]
        ExportScript["scripts/export_vocoder_to_onnx.py"]
    end
    
    subgraph "TensorRT Optimization"
        TRTLLMCheckpoint["F5_TTS_TRT_LLM_CHECKPOINT_PATH"]
        TRTLLMBuild["trtllm-build"]
        TRTLLMEngine["F5_TTS_TRT_LLM_ENGINE_PATH"]
        VocosPlan["vocos_vocoder.plan"]
    end
    
    subgraph "Triton Server Setup"
        ModelRepo["model_repo"]
        F5TTSConfig["f5_tts/config.pbtxt"]
        VocoderConfig["vocoder/config.pbtxt"]
        FillTemplate["scripts/fill_template.py"]
        TritonServer["tritonserver"]
    end
    
    subgraph "Client Interface"
        HTTPClient["client_http.py"]
        GRPCClient["client_grpc.py"]
        BenchmarkScript["benchmark.py"]
    end
    
    F5TTSModel --> ConvertScript
    ConvertScript --> TRTLLMCheckpoint
    TRTLLMCheckpoint --> TRTLLMBuild
    TRTLLMBuild --> TRTLLMEngine
    VocosModel --> ExportScript
    ExportScript --> VocosPlan
    
    TRTLLMEngine --> FillTemplate
    VocabFile --> FillTemplate
    F5TTSModel --> FillTemplate
    FillTemplate --> F5TTSConfig
    VocosPlan --> VocoderConfig
    
    F5TTSConfig --> ModelRepo
    VocoderConfig --> ModelRepo
    ModelRepo --> TritonServer
    
    TritonServer --> HTTPClient
    TritonServer --> GRPCClient
    TritonServer --> BenchmarkScript
```

Sources: [src/f5_tts/runtime/triton_trtllm/run.sh:1-110]()

### Quick Start with Docker Compose

The fastest way to deploy F5-TTS with Triton is using the provided Docker Compose configuration:

```bash
# Quick start with F5TTS_Base model
MODEL=F5TTS_Base docker compose up
```

This command automatically handles model download, conversion, and server startup.

Sources: [src/f5_tts/runtime/triton_trtllm/README.md:4-8]()

### Manual Deployment Process

For custom deployments, the `run.sh` script provides a staged deployment process:

#### Stage 0: Model Download
```bash
bash run.sh 0 0 F5TTS_Base  # Download from HuggingFace
```

This stage downloads the model using `huggingface-cli download SWivid/F5-TTS`.

#### Stage 1: TensorRT-LLM Conversion
```bash
bash run.sh 1 1 F5TTS_Base  # Convert checkpoint and build TRT engine
```

This stage:
1. Runs `scripts/convert_checkpoint.py` to convert the PyTorch checkpoint
2. Executes `trtllm-build` to create the TensorRT-LLM engine with `max_batch_size 8`

#### Stage 2: Vocoder Export
```bash
bash run.sh 2 2 F5TTS_Base  # Export vocoder to ONNX/TensorRT
```

This stage exports the Vocos vocoder to ONNX format using `scripts/export_vocoder_to_onnx.py`.

#### Stage 3: Triton Model Repository Setup
```bash
bash run.sh 3 3 F5TTS_Base  # Build triton server model repository
```

This stage uses `scripts/fill_template.py` to configure the Triton model repository.

#### Stage 4: Server Launch
```bash
bash run.sh 4 4 F5TTS_Base  # Start triton server
```

This stage starts the Triton server with the configured model repository.

Sources: [src/f5_tts/runtime/triton_trtllm/run.sh:18-54]()

### Client Integration

#### HTTP Client
```bash
python3 client_http.py --reference-audio audio.wav --reference-text "text" --target-text "target"
```

#### gRPC Client with Benchmarking
```bash
python3 client_grpc.py --num-tasks 2 --huggingface-dataset yuekai/seed_tts --split-name wenetspeech4tts
```

Sources: [src/f5_tts/runtime/triton_trtllm/README.md:28-37](), [src/f5_tts/runtime/triton_trtllm/run.sh:65-70]()

### Custom Docker Image Build

For custom deployments, build the Triton server image:

```bash
docker build . -f Dockerfile.server -t soar97/triton-f5-tts:24.12
```

Run the container with GPU support:

```bash
docker run -it --name "f5-server" --gpus all --net host -v /mnt:/mnt --shm-size=2g soar97/triton-f5-tts:24.12
```

Sources: [src/f5_tts/runtime/triton_trtllm/README.md:10-21]()

## Performance Benchmarks

Benchmarks demonstrate significant performance improvements when using Triton with TensorRT-LLM compared to standard PyTorch deployment.

### Latency and Real-Time Factor (RTF) Comparison

The following table shows benchmark results for decoding on a single L20 GPU using 26 different prompt_audio & target_text pairs with 16 NFE (Neural Function Evaluations):

| Model | Concurrency | Avg Latency | RTF | Mode |
|-------|-------------|-------------|-----|------|
| F5-TTS Base (Vocos) | 2 | 253 ms | 0.0394 | Client-Server |
| F5-TTS Base (Vocos) | 1 (Batch_size) | - | 0.0402 | Offline TRT-LLM |
| F5-TTS Base (Vocos) | 1 (Batch_size) | - | 0.1467 | Offline Pytorch |

### Benchmark Execution

The benchmarks can be reproduced using the provided scripts:

#### TensorRT-LLM Benchmark
```bash
bash run.sh 7 7 F5TTS_Base  # TRT-LLM offline benchmark
```

This executes `benchmark.py` with `--backend-type trt` and measures RTF performance.

#### PyTorch Baseline Benchmark
```bash
bash run.sh 8 8 F5TTS_Base  # PyTorch offline benchmark
```

This executes `benchmark.py` with `--backend-type pytorch` for comparison.

#### Client-Server Benchmark
```bash
bash run.sh 5 5 F5TTS_Base  # Client-server concurrent benchmark
```

This runs `client_grpc.py` with configurable `--num-tasks` for concurrency testing.

Notes:
- RTF (Real-Time Factor) measures how quickly the system can generate audio compared to the audio duration (lower is better)
- TensorRT-LLM optimization provides approximately 3.6x performance improvement over PyTorch
- Client-server mode supports concurrent request handling

Sources: [src/f5_tts/runtime/triton_trtllm/README.md:59-67](), [src/f5_tts/runtime/triton_trtllm/run.sh:72-110]()

## Deployment Considerations

When deploying F5-TTS for production, consider the following aspects:

### Production Deployment Decision Matrix

```mermaid
flowchart TD
    subgraph "Deployment Options"
        GradioUI["f5-tts_infer-gradio"]
        CLI["f5-tts_infer-cli"]
        DockerContainer["Docker Container"]
        TritonServer["Triton Inference Server"]
        SocketServer["Socket Server"]
    end
    
    subgraph "Performance Tiers"
        PyTorchBackend["PyTorch Backend<br>RTF: 0.1467"]
        TensorRTBackend["TensorRT-LLM Backend<br>RTF: 0.0402"]
        ClientServer["Client-Server Mode<br>RTF: 0.0394"]
    end
    
    subgraph "Hardware Requirements"
        NVIDIAGPU["NVIDIA GPU<br>CUDA 12.4+"]
        SystemDeps["System Dependencies<br>sox, ffmpeg, libsndfile1"]
        HuggingFaceCache["HuggingFace Cache<br>/root/.cache/huggingface/hub/"]
    end
    
    subgraph "Scaling Strategies"
        MaxBatchSize["max_batch_size: 8<br>trtllm-build"]
        ConcurrentTasks["--num-tasks N<br>client_grpc.py"]
        GPUSharing["--gpus all<br>Docker deployment"]
    end
    
    GradioUI --> PyTorchBackend
    CLI --> PyTorchBackend
    DockerContainer --> PyTorchBackend
    TritonServer --> TensorRTBackend
    TritonServer --> ClientServer
    
    TensorRTBackend --> NVIDIAGPU
    ClientServer --> NVIDIAGPU
    PyTorchBackend --> NVIDIAGPU
    
    TritonServer --> MaxBatchSize
    ClientServer --> ConcurrentTasks
    DockerContainer --> GPUSharing
    
    DockerContainer --> SystemDeps
    DockerContainer --> HuggingFaceCache
```

Sources: [src/f5_tts/runtime/triton_trtllm/run.sh:31-33](), [Dockerfile:1-31]()

### Hardware Requirements

F5-TTS supports various hardware platforms:

- NVIDIA GPUs with CUDA
- AMD GPUs with ROCm (Linux only)
- Intel GPUs with XPU or IPEX
- Apple Silicon

The choice of hardware will affect both performance and compatibility with different deployment methods. TensorRT-LLM optimization is currently available only for NVIDIA GPUs.

Sources: [README.md:33-79]()

### Choosing the Right Deployment Method

| Deployment Method | Entry Point | RTF Performance | Batch Support | Concurrent Requests | Use Case |
|-------------------|-------------|-----------------|---------------|-------------------|----------|
| PyTorch Direct | `f5-tts_infer-cli` | 0.1467 | No | No | Development, Testing |
| Docker Container | `f5-tts_infer-gradio` | 0.1467 | No | Limited | Interactive demos |
| Triton + TensorRT-LLM | `tritonserver` | 0.0402 | Yes (max_batch_size=8) | Yes | Production, High-volume |
| Client-Server | `client_grpc.py` | 0.0394 | Yes | Yes (configurable) | Production APIs |

### Configuration Parameters

| Parameter | File/Script | Purpose | Default Value |
|-----------|-------------|---------|---------------|
| `max_batch_size` | `trtllm-build` | TensorRT batch optimization | 8 |
| `--num-tasks` | `client_grpc.py` | Concurrent request limit | 1 |
| `--gpus all` | Docker run | GPU allocation | all available |
| `--shm-size` | Docker run | Shared memory size | 2g |
| `CUDA_VISIBLE_DEVICES` | `run.sh` | GPU device selection | 0 |

Sources: [src/f5_tts/runtime/triton_trtllm/run.sh:9-33](), [src/f5_tts/runtime/triton_trtllm/README.md:17-37]()

## Conclusion

F5-TTS offers flexible deployment options ranging from simple Docker containers to high-performance Triton Inference Server with TensorRT-LLM optimization. For most production environments, the Triton + TensorRT-LLM approach provides the best performance, with up to 3.6x speedup compared to standard PyTorch deployment.

For specific deployment scenarios:
- For quick deployment and testing: Use Docker containers
- For production with moderate load: Docker with GPU support
- For high-performance production: Triton + TensorRT-LLM

Detailed documentation for Triton and TensorRT-LLM integration is available in the runtime directory of the repository.

Sources: [README.md:110-123]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)

</details>



This document covers containerized deployment of F5-TTS using Docker for consistent, portable execution environments. Docker deployment provides a standardized way to package the F5-TTS system with all its dependencies, making it suitable for development, testing, and production environments.

For high-performance production serving with GPU optimization, see [Triton and TensorRT-LLM Integration](#5.2). For performance benchmarking and optimization guidelines, see [Performance Benchmarks](#5.3).

## Container Architecture

The F5-TTS Docker container is built on the PyTorch CUDA base image and includes the complete F5-TTS system with all necessary dependencies. The container is configured to support both inference and training workloads.

### Container Components

```mermaid
graph TB
    subgraph "Docker Container"
        subgraph "Base Layer"
            BaseImage["pytorch/pytorch:2.4.0-cuda12.4-cudnn9-devel"]
            SystemDeps["System Dependencies<br/>sox, ffmpeg, openssh-server"]
            PythonEnv["Python Environment<br/>PyTorch 2.4.0, CUDA 12.4"]
        end
        
        subgraph "F5-TTS Layer"
            GitRepo["F5-TTS Repository<br/>/workspace/F5-TTS"]
            PackageInstall["pip install -e .<br/>Editable Installation"]
            Submodules["Git Submodules<br/>--init --recursive"]
        end
        
        subgraph "Runtime Configuration"
            WorkingDir["WORKDIR /workspace/F5-TTS"]
            ExposedPort["EXPOSE 7860<br/>Gradio Interface"]
            HFVolume["VOLUME /root/.cache/huggingface/hub/"]
            ShellEnv["SHELL=/bin/bash"]
        end
    end
    
    subgraph "Host System"
        HostGPU["NVIDIA GPU<br/>CUDA Runtime"]
        HostStorage["Host Storage<br/>Model Cache"]
        HostNetwork["Host Network<br/>Port 7860"]
    end
    
    BaseImage --> PythonEnv
    PythonEnv --> SystemDeps
    SystemDeps --> GitRepo
    GitRepo --> Submodules
    Submodules --> PackageInstall
    
    HFVolume --> HostStorage
    ExposedPort --> HostNetwork
    PythonEnv --> HostGPU
```

Sources: [Dockerfile:1-31]()

### System Dependencies

The container includes comprehensive system dependencies for audio processing, networking, and development tools:

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| Audio Processing | `sox`, `libsox-fmt-all`, `libsndfile1-dev`, `ffmpeg` | Audio format conversion and processing |
| Development Tools | `git`, `vim`, `tmux`, `build-essential` | Development and debugging support |
| Network Services | `openssh-server`, `curl`, `wget` | Remote access and data transfer |
| RDMA Support | `librdmacm1`, `libibumad3`, `ibverbs-utils` | High-performance networking |
| Compression | `unzip`, `unar`, `aria2` | Archive handling and downloads |

Sources: [Dockerfile:9-15]()

## Build Process

The Docker build process follows a multi-stage approach that installs system dependencies, clones the repository, and sets up the Python environment.

### Build Configuration

```mermaid
graph LR
    subgraph "Build Process"
        Start["docker build"] --> SystemUpdate["apt-get update"]
        SystemUpdate --> InstallDeps["Install System Dependencies"]
        InstallDeps --> CloneRepo["git clone F5-TTS"]
        CloneRepo --> InitSubmodules["git submodule update --init --recursive"]
        InitSubmodules --> PipInstall["pip install -e . --no-cache-dir"]
        PipInstall --> ConfigureEnv["Configure Environment"]
        ConfigureEnv --> FinalImage["Container Image"]
    end
    
    subgraph "Build Arguments"
        DEBIAN_FRONTEND["DEBIAN_FRONTEND=noninteractive"]
        USER_ROOT["USER root"]
        GITHUB_LABEL["LABEL github_repo"]
    end
    
    DEBIAN_FRONTEND --> SystemUpdate
    USER_ROOT --> SystemUpdate
    GITHUB_LABEL --> FinalImage
```

Sources: [Dockerfile:3-31]()

### Installation Commands

The build process uses several key installation commands:

1. **Repository Cloning**: `git clone https://github.com/SWivid/F5-TTS.git` [Dockerfile:19]()
2. **Submodule Initialization**: `git submodule update --init --recursive` [Dockerfile:21]()
3. **Package Installation**: `pip install -e . --no-cache-dir` [Dockerfile:22]()

The editable installation (`-e`) allows for development workflows where code changes are immediately reflected without rebuilding the container.

Sources: [Dockerfile:19-22]()

## Runtime Configuration

### Volume Management

The container defines a volume for HuggingFace model cache to persist downloaded models across container restarts:

```mermaid
graph TB
    subgraph "Container Filesystem"
        AppCode["/workspace/F5-TTS<br/>Application Code"]
        TempCache["/root/.cache/huggingface/hub/<br/>Temporary Cache"]
    end
    
    subgraph "Host Filesystem"
        HostCache["Host Cache Directory<br/>Persistent Storage"]
        HostCode["Host Code Directory<br/>Development Mount"]
    end
    
    subgraph "Volume Mounts"
        HFVolume["VOLUME /root/.cache/huggingface/hub/"]
        CodeMount["Optional: Code Mount<br/>Development Mode"]
    end
    
    TempCache --> HFVolume
    HFVolume --> HostCache
    AppCode --> CodeMount
    CodeMount --> HostCode
```

Sources: [Dockerfile:26]()

### Network Configuration

The container exposes port 7860 for the Gradio web interface, which is the standard port for F5-TTS web applications:

| Port | Service | Purpose |
|------|---------|---------|
| 7860 | Gradio Interface | Web-based inference and training UI |

Sources: [Dockerfile:28]()

### Environment Variables

Key environment variables configured in the container:

| Variable | Value | Purpose |
|----------|-------|---------|
| `SHELL` | `/bin/bash` | Default shell for interactive sessions |
| `WORKDIR` | `/workspace/F5-TTS` | Working directory for F5-TTS operations |

Sources: [Dockerfile:24,30]()

## Usage Examples

### Basic Container Execution

```bash
# Run with GPU support and port mapping
docker run --gpus all -p 7860:7860 f5-tts

# Run with volume mount for model cache
docker run --gpus all -p 7860:7860 \
  -v /host/cache:/root/.cache/huggingface/hub/ \
  f5-tts

# Run in development mode with code mount
docker run --gpus all -p 7860:7860 \
  -v /host/f5-tts:/workspace/F5-TTS \
  -v /host/cache:/root/.cache/huggingface/hub/ \
  f5-tts
```

### Integration with F5-TTS Commands

The container supports all F5-TTS command-line interfaces:

```mermaid
graph TB
    subgraph "Container Commands"
        GradioInfer["f5-tts_infer-gradio<br/>Port 7860"]
        GradioTrain["f5-tts_finetune-gradio<br/>Port 7860"]
        CLIInfer["f5-tts_infer-cli<br/>Batch Processing"]
        CLITrain["f5-tts_finetune-cli<br/>Training Jobs"]
    end
    
    subgraph "Container Environment"
        WorkingDir["/workspace/F5-TTS"]
        PythonPath["Python Path<br/>Editable Install"]
        GPUAccess["CUDA Runtime<br/>GPU Access"]
    end
    
    subgraph "Host Access"
        WebBrowser["Web Browser<br/>localhost:7860"]
        FileSystem["Host Filesystem<br/>Volume Mounts"]
        GPUHardware["NVIDIA GPU<br/>Hardware"]
    end
    
    GradioInfer --> WebBrowser
    GradioTrain --> WebBrowser
    CLIInfer --> FileSystem
    CLITrain --> FileSystem
    
    WorkingDir --> GradioInfer
    WorkingDir --> GradioTrain
    PythonPath --> CLIInfer
    PythonPath --> CLITrain
    GPUAccess --> GPUHardware
```

Sources: [Dockerfile:28,30]()

## Container Lifecycle Management

### Development Workflow

For development purposes, the container can be run with code mounted from the host system, allowing for real-time code changes without rebuilding:

1. **Mount Source Code**: `-v /host/f5-tts:/workspace/F5-TTS`
2. **Mount Model Cache**: `-v /host/cache:/root/.cache/huggingface/hub/`
3. **Enable GPU Access**: `--gpus all`
4. **Port Mapping**: `-p 7860:7860`

### Production Deployment

For production deployment, the container should be run with:

1. **Persistent Volume**: Model cache mounted to persistent storage
2. **Resource Limits**: CPU and memory limits configured
3. **Health Checks**: Container health monitoring
4. **Logging**: Centralized log collection

Sources: [Dockerfile:26,28]()

---

# Page: Triton and TensorRT-LLM Integration

# Triton and TensorRT-LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/f5_tts/runtime/triton_trtllm/README.md](src/f5_tts/runtime/triton_trtllm/README.md)
- [src/f5_tts/runtime/triton_trtllm/client_grpc.py](src/f5_tts/runtime/triton_trtllm/client_grpc.py)
- [src/f5_tts/runtime/triton_trtllm/client_http.py](src/f5_tts/runtime/triton_trtllm/client_http.py)
- [src/f5_tts/runtime/triton_trtllm/model_repo_f5_tts/f5_tts/config.pbtxt](src/f5_tts/runtime/triton_trtllm/model_repo_f5_tts/f5_tts/config.pbtxt)
- [src/f5_tts/runtime/triton_trtllm/run.sh](src/f5_tts/runtime/triton_trtllm/run.sh)

</details>



This page covers the high-performance production serving implementation for F5-TTS using NVIDIA Triton Inference Server and TensorRT-LLM optimization. The integration provides GPU-accelerated inference with support for dynamic batching, concurrent requests, and optimized model execution.

For general Docker deployment without TensorRT optimization, see [Docker Deployment](#5.1). For performance metrics and benchmarking details, see [Performance Benchmarks](#5.3).

## Architecture Overview

The Triton integration converts F5-TTS models to TensorRT-LLM format and deploys them through Triton Inference Server for production serving. The system supports both HTTP and gRPC client interfaces with dynamic batching capabilities.

### System Components

```mermaid
graph TB
    subgraph "Client Layer"
        HTTPClient["HTTP Client<br/>client_http.py"]
        GRPCClient["gRPC Client<br/>client_grpc.py"]
    end
    
    subgraph "Triton Server"
        TritonServer["Triton Inference Server<br/>tritonserver"]
        ModelRepo["Model Repository<br/>model_repo_f5_tts/"]
        BatchingEngine["Dynamic Batching<br/>max_queue_delay_microseconds"]
    end
    
    subgraph "Model Pipeline"
        F5TTSModel["F5-TTS Model<br/>f5_tts_trtllm.py"]
        TRTLLMEngine["TensorRT-LLM Engine<br/>f5_trt_llm_engine/"]
        VocoderEngine["Vocoder Engine<br/>vocoder.plan"]
    end
    
    subgraph "Model Conversion"
        HFCheckpoint["HuggingFace Model<br/>model_1200000.pt"]
        TRTLLMCheckpoint["TensorRT-LLM Checkpoint<br/>trtllm_ckpt/"]
        ONNXVocoder["ONNX Vocoder<br/>vocos_vocoder.onnx"]
    end
    
    HTTPClient --> TritonServer
    GRPCClient --> TritonServer
    TritonServer --> ModelRepo
    TritonServer --> BatchingEngine
    ModelRepo --> F5TTSModel
    F5TTSModel --> TRTLLMEngine
    F5TTSModel --> VocoderEngine
    
    HFCheckpoint --> TRTLLMCheckpoint
    TRTLLMCheckpoint --> TRTLLMEngine
    ONNXVocoder --> VocoderEngine
```

Sources: [src/f5_tts/runtime/triton_trtllm/README.md:1-70](), [src/f5_tts/runtime/triton_trtllm/run.sh:1-110](), [src/f5_tts/runtime/triton_trtllm/model_repo_f5_tts/f5_tts/config.pbtxt:1-81]()

## Model Conversion Pipeline

The deployment process involves converting F5-TTS models from PyTorch format to TensorRT-LLM optimized engines. This multi-stage process is orchestrated by the `run.sh` script.

### Conversion Stages

```mermaid
graph LR
    subgraph "Stage 0: Download"
        HF["HuggingFace Download<br/>huggingface-cli download"]
        ModelPT["model_1200000.pt<br/>vocab.txt"]
    end
    
    subgraph "Stage 1: Checkpoint Conversion"
        ConvertScript["convert_checkpoint.py"]
        TRTLLMCheckpoint["trtllm_ckpt/"]
        TRTLLMBuild["trtllm-build"]
        TRTLLMEngine["f5_trt_llm_engine/"]
    end
    
    subgraph "Stage 2: Vocoder Export"
        VocoderExport["export_vocoder_to_onnx.py"]
        ONNXVocoder["vocos_vocoder.onnx"]
        TRTExport["export_vocos_trt.sh"]
        VocoderPlan["vocoder.plan"]
    end
    
    subgraph "Stage 3: Model Repository"
        FillTemplate["fill_template.py"]
        ModelRepo["model_repo/"]
        ConfigPBTXT["config.pbtxt"]
    end
    
    HF --> ModelPT
    ModelPT --> ConvertScript
    ConvertScript --> TRTLLMCheckpoint
    TRTLLMCheckpoint --> TRTLLMBuild
    TRTLLMBuild --> TRTLLMEngine
    
    ModelPT --> VocoderExport
    VocoderExport --> ONNXVocoder
    ONNXVocoder --> TRTExport
    TRTExport --> VocoderPlan
    
    TRTLLMEngine --> FillTemplate
    VocoderPlan --> FillTemplate
    FillTemplate --> ModelRepo
    FillTemplate --> ConfigPBTXT
```

### Key Configuration Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `max_batch_size` | 8 | Maximum batch size for TensorRT-LLM engine |
| `max_queue_delay_microseconds` | 1000 | Dynamic batching delay |
| `remove_input_padding` | disable | TensorRT-LLM build option |
| `reference_audio_sample_rate` | 24000 | Fixed sample rate for audio input |

Sources: [src/f5_tts/runtime/triton_trtllm/run.sh:18-54](), [src/f5_tts/runtime/triton_trtllm/model_repo_f5_tts/f5_tts/config.pbtxt:17-42]()

## Triton Server Configuration

The Triton model configuration defines the input/output schema and server behavior for F5-TTS inference.

### Model Schema

```mermaid
graph TB
    subgraph "Input Tensors"
        RefWav["reference_wav<br/>TYPE_FP32<br/>[-1]"]
        RefWavLen["reference_wav_len<br/>TYPE_INT32<br/>[1]"]
        RefText["reference_text<br/>TYPE_STRING<br/>[1]"]
        TargetText["target_text<br/>TYPE_STRING<br/>[1]"]
    end
    
    subgraph "F5-TTS Model"
        PythonBackend["Python Backend<br/>f5_tts_trtllm.py"]
        TRTLLMEngine["TensorRT-LLM Engine"]
        VocoderEngine["Vocoder Engine"]
    end
    
    subgraph "Output Tensors"
        Waveform["waveform<br/>TYPE_FP32<br/>[-1]"]
    end
    
    RefWav --> PythonBackend
    RefWavLen --> PythonBackend
    RefText --> PythonBackend
    TargetText --> PythonBackend
    
    PythonBackend --> TRTLLMEngine
    TRTLLMEngine --> VocoderEngine
    VocoderEngine --> Waveform
```

### Dynamic Batching Configuration

The server supports dynamic batching with configurable queue delays to optimize throughput:

```
dynamic_batching {
    max_queue_delay_microseconds: 1000
}
```

Sources: [src/f5_tts/runtime/triton_trtllm/model_repo_f5_tts/f5_tts/config.pbtxt:44-81]()

## Client Interfaces

The integration provides both HTTP and gRPC client implementations for different use cases.

### HTTP Client

The HTTP client (`client_http.py`) provides a simple REST API interface:

```python
# Request format
{
    "inputs": [
        {"name": "reference_wav", "shape": samples.shape, "datatype": "FP32"},
        {"name": "reference_wav_len", "shape": lengths.shape, "datatype": "INT32"},
        {"name": "reference_text", "shape": [1, 1], "datatype": "BYTES"},
        {"name": "target_text", "shape": [1, 1], "datatype": "BYTES"}
    ]
}
```

### gRPC Client

The gRPC client (`client_grpc.py`) supports concurrent requests and batch processing:

```python
# Key client components
triton_client = grpcclient.InferenceServerClient(url=url, verbose=False)
response = await triton_client.infer(model_name, inputs, request_id=str(sequence_id))
```

### Client Features

| Feature | HTTP Client | gRPC Client |
|---------|-------------|-------------|
| Concurrent requests | No | Yes (asyncio) |
| Batch processing | Single | Multi-task |
| Dataset support | Single file | HuggingFace datasets |
| Performance metrics | Basic | Detailed (RTF, latency) |

Sources: [src/f5_tts/runtime/triton_trtllm/client_http.py:81-144](), [src/f5_tts/runtime/triton_trtllm/client_grpc.py:238-470]()

## Performance Benchmarking

The system includes comprehensive benchmarking capabilities for measuring inference performance.

### Benchmark Modes

```mermaid
graph TB
    subgraph "Client-Server Mode"
        GRPCBench["gRPC Client Benchmark<br/>client_grpc.py"]
        TritonMetrics["Triton Statistics<br/>get_inference_statistics()"]
        ConcurrentTasks["Concurrent Tasks<br/>--num-tasks"]
    end
    
    subgraph "Offline TRT-LLM Mode"
        OfflineBench["Offline Benchmark<br/>benchmark.py"]
        TRTBackend["TensorRT Backend<br/>--backend-type trt"]
        BatchProcessing["Batch Processing<br/>--batch-size"]
    end
    
    subgraph "Offline PyTorch Mode"
        PyTorchBench["PyTorch Benchmark<br/>benchmark.py"]
        PyTorchBackend["PyTorch Backend<br/>--backend-type pytorch"]
        BaselineComp["Baseline Comparison"]
    end
    
    GRPCBench --> TritonMetrics
    TritonMetrics --> ConcurrentTasks
    
    OfflineBench --> TRTBackend
    TRTBackend --> BatchProcessing
    
    PyTorchBench --> PyTorchBackend
    PyTorchBackend --> BaselineComp
```

### Performance Metrics

The benchmarking system tracks multiple performance indicators:

- **RTF (Real-Time Factor)**: `elapsed_time / total_audio_duration`
- **Latency Percentiles**: 50th, 90th, 95th, 99th percentiles
- **Queue Time**: Time spent waiting in dynamic batching queue
- **Compute Time**: Actual inference execution time

### Benchmark Results

| Model | Concurrency | Avg Latency | RTF | Mode |
|-------|-------------|-------------|-----|------|
| F5-TTS Base (Vocos) | 2 | 253 ms | 0.0394 | Client-Server |
| F5-TTS Base (Vocos) | 1 (Batch) | - | 0.0402 | Offline TRT-LLM |
| F5-TTS Base (Vocos) | 1 (Batch) | - | 0.1467 | Offline PyTorch |

Sources: [src/f5_tts/runtime/triton_trtllm/README.md:59-67](), [src/f5_tts/runtime/triton_trtllm/run.sh:72-110](), [src/f5_tts/runtime/triton_trtllm/client_grpc.py:436-462]()

## Deployment Workflow

The complete deployment process is automated through the `run.sh` script with configurable stages.

### Deployment Commands

```bash
# Complete deployment pipeline
MODEL=F5TTS_Base docker compose up

# Manual stage-by-stage deployment
bash run.sh 0 4 F5TTS_Base  # Download to server start
bash run.sh 5 5 F5TTS_Base  # Testing
bash run.sh 6 6 F5TTS_Base  # HTTP client test
bash run.sh 7 8 F5TTS_Base  # Benchmarking
```

### Stage Breakdown

| Stage | Description | Key Operations |
|-------|-------------|----------------|
| 0 | Download models | `huggingface-cli download` |
| 1 | Convert checkpoint | `convert_checkpoint.py`, `trtllm-build` |
| 2 | Export vocoder | `export_vocoder_to_onnx.py`, TensorRT conversion |
| 3 | Build model repository | `fill_template.py`, configuration setup |
| 4 | Start Triton server | `tritonserver --model-repository` |
| 5 | Test gRPC client | `client_grpc.py` with test dataset |
| 6 | Test HTTP client | `client_http.py` with sample audio |
| 7-8 | Benchmark performance | TensorRT-LLM vs PyTorch comparison |

Sources: [src/f5_tts/runtime/triton_trtllm/run.sh:1-110](), [src/f5_tts/runtime/triton_trtllm/README.md:22-57]()

---

# Page: Performance Benchmarks

# Performance Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/f5_tts/runtime/triton_trtllm/README.md](src/f5_tts/runtime/triton_trtllm/README.md)
- [src/f5_tts/runtime/triton_trtllm/run.sh](src/f5_tts/runtime/triton_trtllm/run.sh)

</details>



## Purpose and Scope

This document provides comprehensive performance benchmarks for the F5-TTS system across various deployment configurations. It covers efficiency metrics such as latency, Real-Time Factor (RTF), and throughput under different deployment scenarios. For detailed instructions on setting up these deployment options, see [Docker Deployment](#5.1) and [Triton and TensorRT-LLM Integration](#5.2).

Sources: [README.md:112-122](), [src/f5_tts/runtime/triton_trtllm/README.md:59-66]()

## Benchmark Methodology

### Measurement Framework

The F5-TTS benchmarking system measures performance using three distinct scripts and deployment configurations:

1. **Client-Server mode**: Using `client_grpc.py` with Triton Inference Server and concurrent requests
2. **Offline TRT-LLM mode**: Using `benchmark.py` with `--backend-type trt` and TensorRT-LLM optimization
3. **Offline PyTorch mode**: Using `benchmark.py` with `--backend-type pytorch` for baseline comparison

Performance is measured using the following metrics:
- **Real-Time Factor (RTF)**: Ratio of processing time to audio duration (lower is better)
- **Latency**: Average processing time per request
- **Throughput**: Number of audio samples generated per unit time

#### Benchmarking Scripts and Parameters

```mermaid
flowchart TD
    subgraph "Benchmark Execution"
        client_grpc["client_grpc.py<br>--num-tasks --log-dir"]
        benchmark_py["benchmark.py<br>--batch-size --backend-type"]
        run_sh["run.sh<br>Orchestration Script"]
    end
    
    subgraph "Test Data"
        hf_dataset["yuekai/seed_tts<br>--huggingface-dataset"]
        split_name["wenetspeech4tts<br>--split-name"]
        audio_pairs["26 prompt_audio<br>target_text pairs"]
    end
    
    subgraph "Backend Configurations"
        trt_backend["TensorRT-LLM<br>f5_trt_llm_engine"]
        pytorch_backend["PyTorch<br>model_1200000.pt"]
        triton_server["tritonserver<br>model-repository"]
    end
    
    run_sh --> client_grpc
    run_sh --> benchmark_py
    hf_dataset --> client_grpc
    hf_dataset --> benchmark_py
    split_name --> client_grpc
    split_name --> benchmark_py
    audio_pairs --> client_grpc
    audio_pairs --> benchmark_py
    
    client_grpc --> triton_server
    benchmark_py --> trt_backend
    benchmark_py --> pytorch_backend
```

Sources: [src/f5_tts/runtime/triton_trtllm/run.sh:58-110](), [src/f5_tts/runtime/triton_trtllm/README.md:33-57]()

### Test Dataset and Configuration

Benchmarks are conducted using the `yuekai/seed_tts` Hugging Face dataset with the `wenetspeech4tts` split, containing 26 different prompt_audio and target_text pairs. The benchmarking uses 16 NFE (Neural Function Evaluations) for consistent comparison across all configurations.

#### Benchmark Parameters

| Parameter | Value | Script Reference |
|-----------|-------|------------------|
| Dataset | `yuekai/seed_tts` | `client_grpc.py --huggingface-dataset` |
| Split | `wenetspeech4tts` | `--split-name wenetspeech4tts` |
| Batch Size | 1 | `benchmark.py --batch-size 1` |
| NFE | 16 | Fixed configuration |
| Concurrent Tasks | 2 | `client_grpc.py --num-tasks 2` |
| Warmup | Enabled | `benchmark.py --enable-warmup` |

Sources: [src/f5_tts/runtime/triton_trtllm/README.md:60](), [src/f5_tts/runtime/triton_trtllm/run.sh:61](), [src/f5_tts/runtime/triton_trtllm/run.sh:74-89]()

## Performance Results

### Summary Performance Comparison

The table below summarizes the benchmark results across different deployment configurations for the F5-TTS Base model with Vocos vocoder on a single L20 GPU:

| Model | Deployment Mode | Concurrency | Avg Latency | RTF | Relative Speedup |
|-------|----------------|-------------|-------------|-----|------------------|
| F5-TTS Base (Vocos) | Client-Server (Triton) | 2 | 253 ms | 0.0394 | 3.72x |
| F5-TTS Base (Vocos) | Offline TRT-LLM | 1 (Batch size) | - | 0.0402 | 3.65x |
| F5-TTS Base (Vocos) | Offline PyTorch | 1 (Batch size) | - | 0.1467 | 1.00x |

Sources: [README.md:117-122](), [src/f5_tts/runtime/triton_trtllm/README.md:62-66]()

### Performance Comparison Visualization

```mermaid
graph LR
    subgraph "RTF Comparison (Lower is Better)"
        CS["Client-Server<br>RTF: 0.0394"]
        TRTLLM["Offline TRT-LLM<br>RTF: 0.0402"]
        PyTorch["Offline PyTorch<br>RTF: 0.1467"]
    end
    
    PyTorch --- TRTLLM
    TRTLLM --- CS
    
    style CS fill:#f5f5f5,stroke:#333
    style TRTLLM fill:#f5f5f5,stroke:#333
    style PyTorch fill:#f5f5f5,stroke:#333
```

Sources: [README.md:117-122](), [src/f5_tts/runtime/triton_trtllm/README.md:62-66]()

## Deployment Architecture and Inference Flow

### Client-Server Architecture (Triton + TensorRT-LLM)

The Client-Server deployment using Triton Inference Server and TensorRT-LLM provides the best performance in terms of RTF (0.0394) with the added benefit of supporting concurrent requests.

#### Triton Model Repository Structure

```mermaid
flowchart TB
    subgraph "Client Applications"
        client_grpc["client_grpc.py<br>--num-tasks --log-dir"]
        client_http["client_http.py<br>--reference-audio --target-text"]
    end
    
    subgraph "Triton Server Process"
        tritonserver["tritonserver<br>--model-repository=model_repo"]
        config_pbtxt["config.pbtxt<br>fill_template.py"]
    end
    
    subgraph "Model Repository Structure"
        f5_tts_model["model_repo/f5_tts/<br>f5_tts_trtllm.py"]
        vocoder_model["model_repo/vocoder/<br>vocoder.plan"]
        trtllm_engine["f5_trt_llm_engine/<br>TensorRT-LLM optimized"]
        vocab_file["vocab.txt<br>F5_TTS_HF_DOWNLOAD_PATH"]
    end
    
    subgraph "Processing Pipeline"
        pytorch_model["model_1200000.pt<br>Original checkpoint"]
        vocos_onnx["vocos_vocoder.onnx<br>export_vocoder_to_onnx.py"]
        vocos_plan["vocos_vocoder.plan<br>export_vocos_trt.sh"]
    end
    
    client_grpc --> tritonserver
    client_http --> tritonserver
    tritonserver --> f5_tts_model
    tritonserver --> vocoder_model
    f5_tts_model --> trtllm_engine
    f5_tts_model --> vocab_file
    vocoder_model --> vocos_plan
    
    pytorch_model --> trtllm_engine
    vocos_onnx --> vocos_plan
    config_pbtxt --> f5_tts_model
```

Sources: [src/f5_tts/runtime/triton_trtllm/README.md:1-38](), [src/f5_tts/runtime/triton_trtllm/run.sh:43-54]()

### Offline Mode Architecture

In the offline mode, benchmarking is performed using the `benchmark.py` script with different backend configurations (TRT-LLM or PyTorch).

#### Offline Benchmark Script Execution

```mermaid
flowchart TB
    subgraph "Benchmark Execution Command"
        torchrun["torchrun --nproc_per_node=1<br>benchmark.py"]
        output_dir["--output-dir log_benchmark_*"]
        batch_size["--batch-size 1"]
        backend_type["--backend-type trt|pytorch"]
        warmup["--enable-warmup"]
    end
    
    subgraph "Input Files and Paths"
        model_path["--model-path model_1200000.pt"]
        vocab_file["--vocab-file vocab.txt"]
        trtllm_dir["--tllm-model-dir f5_trt_llm_engine"]
        vocoder_engine["--vocoder-trt-engine-path vocos_vocoder.plan"]
        split_name["--split-name wenetspeech4tts"]
    end
    
    subgraph "Backend Processing"
        trt_backend["TensorRT-LLM Backend<br>f5_tts_trtllm.py"]
        pytorch_backend["PyTorch Backend<br>Native PyTorch"]
        vocoder_processing["Vocoder Processing<br>vocos_vocoder.plan"]
    end
    
    subgraph "Output Generation"
        log_trt["log_benchmark_*_trt/<br>RTF: 0.0402"]
        log_pytorch["log_benchmark_*_pytorch/<br>RTF: 0.1467"]
        performance_metrics["Performance Metrics<br>RTF/Latency/Throughput"]
    end
    
    torchrun --> output_dir
    torchrun --> batch_size
    torchrun --> backend_type
    torchrun --> warmup
    
    backend_type --> trt_backend
    backend_type --> pytorch_backend
    model_path --> trt_backend
    model_path --> pytorch_backend
    vocab_file --> trt_backend
    vocab_file --> pytorch_backend
    trtllm_dir --> trt_backend
    vocoder_engine --> vocoder_processing
    
    trt_backend --> log_trt
    pytorch_backend --> log_pytorch
    vocoder_processing --> performance_metrics
```

Sources: [src/f5_tts/runtime/triton_trtllm/run.sh:72-110](), [src/f5_tts/runtime/triton_trtllm/README.md:39-57]()

## Performance Analysis and Optimization

### RTF Improvement with TensorRT-LLM

The performance comparison shows that TensorRT-LLM optimization significantly improves the Real-Time Factor:

1. **Offline PyTorch (Baseline)**: RTF = 0.1467
2. **Offline TRT-LLM**: RTF = 0.0402 (3.65x speedup)
3. **Client-Server (Triton)**: RTF = 0.0394 (3.72x speedup)

The TensorRT-LLM optimization provides nearly identical performance in both offline and client-server modes, with the client-server mode having the additional advantage of supporting concurrent requests.

Sources: [README.md:117-122](), [src/f5_tts/runtime/triton_trtllm/README.md:62-66]()

### Concurrency Benefits

The Client-Server mode using Triton Inference Server shows excellent performance with concurrent requests (2 concurrent tasks), achieving an average latency of 253 ms. This configuration is ideal for production environments where multiple requests need to be processed simultaneously.

Sources: [src/f5_tts/runtime/triton_trtllm/README.md:62-64]()

## Deployment Optimization Process

The optimization process involves several key steps to convert the F5-TTS model for high-performance inference, orchestrated by the `run.sh` script:

#### Model Conversion and Deployment Pipeline

```mermaid
flowchart LR
    subgraph "Stage 0-1: Model Conversion"
        hf_download["huggingface-cli download<br>SWivid/F5-TTS"]
        pytorch_model["model_1200000.pt<br>F5_TTS_HF_DOWNLOAD_PATH"]
        convert_checkpoint["convert_checkpoint.py<br>--timm_ckpt --output_dir"]
        trtllm_ckpt["trtllm_ckpt/<br>TensorRT-LLM Checkpoint"]
        trtllm_build["trtllm-build<br>--max_batch_size 8"]
        trt_engine["f5_trt_llm_engine/<br>TensorRT-LLM Engine"]
    end
    
    subgraph "Stage 2: Vocoder Optimization"
        export_vocoder["export_vocoder_to_onnx.py<br>--vocoder vocos"]
        vocos_onnx["vocos_vocoder.onnx<br>ONNX Format"]
        export_trt["export_vocos_trt.sh<br>TensorRT Conversion"]
        vocos_plan["vocos_vocoder.plan<br>TensorRT Engine"]
    end
    
    subgraph "Stage 3-4: Triton Deployment"
        model_repo_template["model_repo_f5_tts/<br>Template Repository"]
        fill_template["fill_template.py<br>config.pbtxt generation"]
        model_repo["model_repo/<br>Final Repository"]
        tritonserver["tritonserver<br>--model-repository"]
    end
    
    hf_download --> pytorch_model
    pytorch_model --> convert_checkpoint
    convert_checkpoint --> trtllm_ckpt
    trtllm_ckpt --> trtllm_build
    trtllm_build --> trt_engine
    
    export_vocoder --> vocos_onnx
    vocos_onnx --> export_trt
    export_trt --> vocos_plan
    
    model_repo_template --> fill_template
    fill_template --> model_repo
    trt_engine --> model_repo
    vocos_plan --> model_repo
    model_repo --> tritonserver
```

#### Script Configuration Variables

| Variable | Value | Usage |
|----------|-------|-------|
| `F5_TTS_HF_DOWNLOAD_PATH` | `./F5-TTS` | Hugging Face model download path |
| `F5_TTS_TRT_LLM_CHECKPOINT_PATH` | `./trtllm_ckpt` | TensorRT-LLM checkpoint directory |
| `F5_TTS_TRT_LLM_ENGINE_PATH` | `./f5_trt_llm_engine` | TensorRT-LLM engine directory |
| `vocoder_trt_engine_path` | `vocos_vocoder.plan` | Vocoder TensorRT engine file |
| `model_repo` | `./model_repo` | Triton model repository |

Sources: [src/f5_tts/runtime/triton_trtllm/run.sh:24-48](), [src/f5_tts/runtime/triton_trtllm/run.sh:11-16]()

## Hardware Considerations

The benchmarks were conducted on a single NVIDIA L20 GPU. Performance will vary based on hardware specifications. For production deployments, consider the following:

1. **GPU Memory**: The TensorRT-LLM optimized model requires less memory than the PyTorch model, allowing for higher batch sizes.
2. **Multi-GPU Setup**: Triton Inference Server supports distributing models across multiple GPUs for even higher throughput.
3. **CPU Performance**: For vocoder operations and preprocessing, CPU performance can impact overall system throughput.

Sources: [src/f5_tts/runtime/triton_trtllm/README.md:60]()

## Optimization Recommendations

Based on the benchmark results, we recommend the following approaches for different use cases:

### Deployment Strategy by Use Case

| Use Case | Recommended Approach | RTF Performance | Setup Complexity |
|----------|---------------------|----------------|------------------|
| **Production Environments** | Triton + TensorRT-LLM | 0.0394 | High |
| **Development/Testing** | Offline TensorRT-LLM | 0.0402 | Medium |
| **Resource-Constrained** | PyTorch Baseline | 0.1467 | Low |

### Production Deployment Commands

For production-grade deployments, use the docker compose method:

```bash
# Quick start with F5TTS_Base model
MODEL=F5TTS_Base docker compose up
```

Or build and run manually:

```bash
# Build custom image
docker build . -f Dockerfile.server -t soar97/triton-f5-tts:24.12

# Run with GPU support
docker run -it --name "f5-server" --gpus all --net host \
  -v /mnt:/mnt --shm-size=2g soar97/triton-f5-tts:24.12

# Execute optimization pipeline
bash run.sh 0 4 F5TTS_Base
```

### Performance Optimization Parameters

For optimal performance, configure the following parameters:

```bash
# TensorRT-LLM build parameters
trtllm-build --checkpoint_dir $F5_TTS_TRT_LLM_CHECKPOINT_PATH \
  --max_batch_size 8 \
  --output_dir $F5_TTS_TRT_LLM_ENGINE_PATH \
  --remove_input_padding disable

# Benchmark testing parameters
torchrun --nproc_per_node=1 benchmark.py \
  --batch-size 1 \
  --enable-warmup \
  --backend-type trt
```

Sources: [src/f5_tts/runtime/triton_trtllm/README.md:4-8](), [src/f5_tts/runtime/triton_trtllm/run.sh:31-33](), [src/f5_tts/runtime/triton_trtllm/run.sh:80-89]()

## Conclusion

The performance benchmarks demonstrate that optimizing F5-TTS with TensorRT-LLM and serving through Triton Inference Server provides substantial performance improvements over the baseline PyTorch implementation. For production environments, the client-server approach with Triton offers the best balance of performance and flexibility, while the offline TensorRT-LLM approach provides similar performance for simpler deployment scenarios.

Sources: [README.md:112-122](), [src/f5_tts/runtime/triton_trtllm/README.md:59-66]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/help_wanted.yml](.github/ISSUE_TEMPLATE/help_wanted.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/workflows/pre-commit.yaml](.github/workflows/pre-commit.yaml)
- [.github/workflows/publish-docker-image.yaml](.github/workflows/publish-docker-image.yaml)
- [.github/workflows/sync-hf.yaml](.github/workflows/sync-hf.yaml)

</details>



This guide provides comprehensive information for contributors to the F5-TTS project. It covers the development workflow, CI/CD processes, code quality standards, and contribution guidelines. For installation instructions, see [Installation](#1.1), and for project structure information, see [Project Structure](#1.2).

## Development Environment Setup

### Prerequisites

- Python 3.10
- Git
- A compatible device for PyTorch (NVIDIA GPU, AMD GPU, Intel GPU, or Apple Silicon)
- Basic understanding of TTS systems and the F5-TTS architecture

### Local Development Setup

1. Fork the F5-TTS repository on GitHub
2. Clone your fork locally
3. Create a virtual environment (recommended Python 3.10)
4. Install PyTorch with the appropriate configuration for your hardware
5. Install the project in development mode

```bash
# Create a python 3.10 environment
conda create -n f5-tts python=3.10
conda activate f5-tts

# Install PyTorch (example for CUDA)
pip install torch==2.4.0+cu124 torchaudio==2.4.0+cu124 --extra-index-url https://download.pytorch.org/whl/cu124

# Clone and install in development mode
git clone https://github.com/YourUsername/F5-TTS.git
cd F5-TTS
pip install -e .
```

### Pre-commit Setup

F5-TTS uses `pre-commit` hooks to enforce code quality standards. Install and configure pre-commit:

```bash
pip install pre-commit
pre-commit install
```

The pre-commit configuration runs automatically on each commit and includes linting, formatting, and other quality checks.

Sources: [README.md:28-32](), [README.md:89-96](), [README.md:34-79](), [README.md:219-231]()

## CI/CD Pipeline and Automation

### GitHub Actions Workflows

F5-TTS uses GitHub Actions for continuous integration and deployment. The repository includes several automated workflows:

CI/CD Pipeline Overview
```mermaid
flowchart TD
    subgraph "Code Changes"
        pr["Pull Request"] --> precommit_check["pre-commit.yaml"]
        push_main["Push to main"] --> precommit_check
        push_main --> docker_build["publish-docker-image.yaml"]
        release["Release Published"] --> hf_sync["sync-hf.yaml"]
    end
    
    subgraph "Automated Actions"
        precommit_check --> precommit_action["pre-commit/action@v3.0.1"]
        docker_build --> docker_login["docker/login-action"]
        docker_build --> docker_metadata["docker/metadata-action"]
        docker_build --> docker_push["docker/build-push-action"]
        hf_sync --> curl_request["cURL POST to HF Space"]
    end
    
    subgraph "Outputs"
        precommit_action --> code_quality["Code Quality Validation"]
        docker_push --> ghcr_image["ghcr.io/swivid/f5-tts"]
        curl_request --> hf_space["Hugging Face Space Sync"]
    end
    
    style precommit_check fill:#f0f0f0
    style docker_build fill:#f0f0f0
    style hf_sync fill:#f0f0f0
```

### Workflow Details

| Workflow | Trigger | Purpose | Key Actions |
|----------|---------|---------|-------------|
| `pre-commit.yaml` | PR, push to main | Code quality checks | `pre-commit/action@v3.0.1` |
| `publish-docker-image.yaml` | Push to main | Docker image publication | `docker/build-push-action` |
| `sync-hf.yaml` | Release published | Sync to Hugging Face Space | cURL POST request |

### Docker Image Publication

The `publish-docker-image.yaml` workflow automatically builds and publishes Docker images to the GitHub Container Registry (`ghcr.io`). The workflow:

1. Runs on Ubuntu with disk space optimization using `jlumbroso/free-disk-space@main`
2. Logs into GitHub Container Registry using `GITHUB_TOKEN`
3. Extracts metadata and tags using `docker/metadata-action`
4. Builds and pushes the image to `ghcr.io/${{ github.repository }}`

### Hugging Face Space Sync

The `sync-hf.yaml` workflow triggers when releases are published, automatically syncing the latest changes to the Hugging Face Space demo by sending a POST request to the refresh endpoint.

Sources: [.github/workflows/pre-commit.yaml:1-14](), [.github/workflows/publish-docker-image.yaml:1-61](), [.github/workflows/sync-hf.yaml:1-17]()

## Code Quality and Standards

### Pre-commit Hooks Configuration

F5-TTS uses automated code quality checks through pre-commit hooks. The `pre-commit.yaml` workflow runs on every pull request and push to main, ensuring consistent code quality across the codebase.

Development Workflow with Quality Gates
```mermaid
flowchart TD
    subgraph "Local Development"
        dev_branch["Feature Branch"]
        local_changes["Code Changes"]
        precommit_local["pre-commit run --all-files"]
        local_tests["Local Testing"]
    end
    
    subgraph "Remote Validation"
        push_pr["Push / Create PR"]
        precommit_ci["pre-commit.yaml workflow"]
        actions_setup["actions/setup-python@v3"]
        precommit_action["pre-commit/action@v3.0.1"]
    end
    
    subgraph "Quality Gates"
        lint_check["Linting Checks"]
        format_check["Format Validation"]
        type_check["Type Checking"]
        test_pass["All Checks Pass"]
    end
    
    dev_branch --> local_changes
    local_changes --> precommit_local
    precommit_local --> local_tests
    local_tests --> push_pr
    
    push_pr --> precommit_ci
    precommit_ci --> actions_setup
    actions_setup --> precommit_action
    
    precommit_action --> lint_check
    precommit_action --> format_check
    precommit_action --> type_check
    
    lint_check --> test_pass
    format_check --> test_pass
    type_check --> test_pass
    
    style precommit_local fill:#f0f0f0
    style precommit_action fill:#f0f0f0
    style test_pass fill:#f0f0f0
```

### Code Structure and Contribution Areas

| Component | Path | Primary Classes/Functions | Contribution Focus |
|-----------|------|---------------------------|-------------------|
| **Model Core** | `src/f5_tts/model/` | `CFM`, `DiT`, `MMDiT`, `UNetT` | Architecture improvements, performance optimization |
| **Inference** | `src/f5_tts/infer/` | `F5TTS`, `infer_cli.py`, `infer_gradio.py` | User experience, API enhancements |
| **Training** | `src/f5_tts/train/` | `Trainer`, `train.py`, `finetune_cli.py` | Training efficiency, convergence improvements |
| **Evaluation** | `src/f5_tts/eval/` | Evaluation metrics, benchmarking | Quality assessment, new metrics |
| **Vocoders** | `src/f5_tts/vocoder/` | `Vocos`, `BigVGAN` | Audio quality, vocoder integration |
| **Runtime** | `src/f5_tts/runtime/` | TensorRT-LLM, optimization | Performance, deployment efficiency |

### Coding Standards

- **Python Style**: PEP 8 compliance enforced by pre-commit hooks
- **Import Organization**: Consistent import ordering and grouping
- **Type Hints**: Encouraged for new code, especially in public APIs
- **Documentation**: Docstrings for all public functions and classes
- **Error Handling**: Proper exception handling with meaningful error messages

Sources: [.github/workflows/pre-commit.yaml:1-14](), [README.md:12-16](), [README.md:24-232]()

## Issue Management System

F5-TTS uses structured issue templates to manage different types of contributions and requests. The issue management system includes four specialized templates:

Issue Template System
```mermaid
flowchart TD
    subgraph "Issue Types"
        bug["Bug Report"]
        help["Help Wanted"]
        feature["Feature Request"]
        question["Question"]
    end
    
    subgraph "Templates"
        bug_template["bug_report.yml"]
        help_template["help_wanted.yml"]
        feature_template["feature_request.yml"]
        question_template["question.yml"]
    end
    
    subgraph "Required Information"
        env_details["Environment Details"]
        repro_steps["Reproduction Steps"]
        expected_behavior["Expected Behavior"]
        actual_behavior["Actual Behavior"]
    end
    
    subgraph "Validation Checks"
        template_check["Template Validation"]
        doc_review["Documentation Review"]
        search_existing["Search Existing Issues"]
        english_lang["English Language"]
    end
    
    bug --> bug_template
    help --> help_template
    feature --> feature_template
    question --> question_template
    
    bug_template --> env_details
    bug_template --> repro_steps
    help_template --> env_details
    help_template --> repro_steps
    
    bug_template --> template_check
    help_template --> template_check
    feature_template --> template_check
    question_template --> template_check
    
    template_check --> doc_review
    doc_review --> search_existing
    search_existing --> english_lang
    
    style bug_template fill:#f0f0f0
    style help_template fill:#f0f0f0
    style feature_template fill:#f0f0f0
    style question_template fill:#f0f0f0
```

### Issue Template Details

| Template | File | Purpose | Required Fields |
|----------|------|---------|-----------------|
| **Bug Report** | `bug_report.yml` | Report bugs and errors | Environment details, reproduction steps, expected/actual behavior |
| **Help Wanted** | `help_wanted.yml` | Usage problems and assistance | Environment details, reproduction steps, expected/actual behavior |
| **Feature Request** | `feature_request.yml` | Suggest new features | Problem description, proposed solution, additional context |
| **Question** | `question.yml` | Research questions and inquiries | Question details with proper markdown |

### Issue Validation Checklist

All issue templates include validation checks that submitters must confirm:

1. **Template Appropriateness**: Correct template for the issue type
2. **Documentation Review**: Thorough review of project documentation
3. **Existing Issue Search**: Search for existing issues, including closed ones
4. **English Language**: Use of English for community communication

### Environment Details Format

For bug reports and help requests, provide detailed environment information:

```
OS: macOS 13.5 / Ubuntu 20.04 / Windows 11
Python: 3.10.12
PyTorch: 2.3.0+cu118
CUDA: 11.8
GPU: RTX 3090 / A100 / Apple M2
Additional dependencies: Gradio 4.44.1, accelerate 0.24.0
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-49](), [.github/ISSUE_TEMPLATE/help_wanted.yml:1-53](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-62](), [.github/ISSUE_TEMPLATE/question.yml:1-27]()

## Pull Request Process

The pull request process integrates with the automated CI/CD pipeline to ensure code quality and consistency.

Pull Request Workflow
```mermaid
sequenceDiagram
    participant dev as "Developer"
    participant fork as "Forked Repository"
    participant main as "Main Repository"
    participant precommit as "pre-commit.yaml"
    participant docker as "publish-docker-image.yaml"
    participant maintainer as "Maintainer"
    
    dev->>fork: Create feature branch
    dev->>fork: Implement changes
    dev->>fork: Run pre-commit locally
    dev->>main: Create Pull Request
    
    main->>precommit: Trigger pre-commit workflow
    precommit->>precommit: Run pre-commit/action@v3.0.1
    
    alt Pre-commit fails
        precommit->>dev: Report failures
        dev->>fork: Fix issues
        dev->>main: Update PR
        main->>precommit: Re-trigger workflow
    end
    
    precommit->>maintainer: Quality checks passed
    maintainer->>main: Review code
    
    alt Changes requested
        maintainer->>dev: Request changes
        dev->>fork: Address feedback
        dev->>main: Update PR
    end
    
    maintainer->>main: Approve and merge
    main->>docker: Trigger Docker image build
    docker->>docker: Build and push to ghcr.io
    
    style precommit fill:#f0f0f0
    style docker fill:#f0f0f0
```

### Pre-commit Integration

Before creating a pull request, ensure your changes pass all quality checks:

```bash
# Run all pre-commit hooks
pre-commit run --all-files

# Run specific hooks
pre-commit run --hook-stage manual

# Update hook versions
pre-commit autoupdate
```

### Pull Request Checklist

- [ ] Code follows project coding standards
- [ ] Pre-commit hooks pass locally
- [ ] Changes are tested (if applicable)
- [ ] Documentation updated (if applicable)
- [ ] Clear, descriptive commit messages
- [ ] PR description explains changes and motivation
- [ ] Related issues referenced (if applicable)

### Code Review Process

1. **Automated Checks**: GitHub Actions run pre-commit hooks automatically
2. **Manual Review**: Maintainers review code for logic, architecture, and best practices
3. **Feedback Incorporation**: Address reviewer comments and suggestions
4. **Final Approval**: Maintainers approve and merge the PR

Sources: [.github/workflows/pre-commit.yaml:1-14](), [.github/workflows/publish-docker-image.yaml:1-61](), [README.md:217-232]()

## Release Process and Deployment

F5-TTS follows an automated release process that integrates with multiple deployment targets.

Release and Deployment Pipeline
```mermaid
flowchart TD
    subgraph "Development"
        dev_work["Development Work"]
        main_merge["Merge to Main"]
        version_tag["Version Tag"]
        release_publish["Publish Release"]
    end
    
    subgraph "Automated Deployment"
        docker_trigger["publish-docker-image.yaml"]
        hf_trigger["sync-hf.yaml"]
        docker_build["Build Docker Image"]
        hf_sync["Sync HF Space"]
    end
    
    subgraph "Deployment Targets"
        ghcr["ghcr.io/swivid/f5-tts"]
        hf_space["Hugging Face Space"]
        hf_refresh["gradio_api/call/refresh"]
    end
    
    dev_work --> main_merge
    main_merge --> docker_trigger
    main_merge --> version_tag
    version_tag --> release_publish
    release_publish --> hf_trigger
    
    docker_trigger --> docker_build
    hf_trigger --> hf_sync
    
    docker_build --> ghcr
    hf_sync --> hf_space
    hf_sync --> hf_refresh
    
    style docker_trigger fill:#f0f0f0
    style hf_trigger fill:#f0f0f0
    style ghcr fill:#f0f0f0
    style hf_space fill:#f0f0f0
```

### Docker Image Publication

The `publish-docker-image.yaml` workflow automatically handles Docker image creation and publication:

1. **Trigger**: Runs on every push to `main` branch
2. **Registry**: Publishes to GitHub Container Registry (`ghcr.io`)
3. **Optimization**: Uses `jlumbroso/free-disk-space@main` to free up runner space
4. **Authentication**: Uses `GITHUB_TOKEN` for registry authentication
5. **Tagging**: Uses `docker/metadata-action` for automatic tag generation

### Hugging Face Space Synchronization

The `sync-hf.yaml` workflow updates the Hugging Face Space demo:

1. **Trigger**: Runs when releases are published
2. **Method**: Sends cURL POST request to refresh endpoint
3. **Authentication**: Uses `REFRESH_PASSWORD` secret
4. **Endpoint**: `https://mrfakename-sync-f5.hf.space/gradio_api/call/refresh`

### Release Artifacts

| Artifact | Location | Purpose |
|----------|----------|---------|
| **Docker Image** | `ghcr.io/swivid/f5-tts` | Production deployment |
| **Python Package** | PyPI (manual) | pip installation |
| **HF Space Demo** | Hugging Face Spaces | Interactive demo |
| **Source Code** | GitHub Releases | Tagged versions |

Sources: [.github/workflows/publish-docker-image.yaml:1-61](), [.github/workflows/sync-hf.yaml:1-17]()

## License Information

F5-TTS uses multiple licenses:

- **Code**: Released under MIT License
- **Pre-trained models**: Licensed under CC-BY-NC license (due to the Emilia training data, which is an in-the-wild dataset)

When contributing, you agree that your contributions will be licensed under the same terms.

Sources: [README.md:259-261]()

## Community Resources

F5-TTS has a growing community of contributors and users. Connect with the community through:

- GitHub Issues and Discussions
- Pull Requests
- The project's official documentation

## Acknowledgment Guidelines

The F5-TTS project acknowledges contributions in several ways:

- Contributors are listed in the README.md
- Significant contributions may be mentioned in release notes
- All contributions, big or small, are valued

When contributing, it's good practice to acknowledge the work of others that your contribution builds upon or relates to.

Sources: [README.md:18](), [README.md:235-247](), [README.md:248-258]()