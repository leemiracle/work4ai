# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/audio-transcription-cli/README.md](examples/audio-transcription-cli/README.md)
- [examples/audio-transcription-cli/examples.sh](examples/audio-transcription-cli/examples.sh)
- [examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py](examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/config.py](examples/audio-transcription-cli/src/audio_transcription_cli/config.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py](examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py)
- [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb](finetuning/notebooks/grpo_with_trl_ifstruct.ipynb)

</details>



This document provides a high-level overview of the Liquid AI Cookbook repository, its purpose, structure, and core components [README.md:17-18](). The Cookbook is a collection of production-ready examples, tutorials, and applications that demonstrate how to deploy and customize Liquid AI's LFM (Liquid Foundation Models) across different platforms [README.md:17-18]().

**Scope**: This page introduces the repository's organization, model families, deployment frameworks, and example categories [README.md:17-27](). For detailed setup instructions, see **Getting Started**. For model specifications, see **Model Families**. For deployment guides, see **Deployment Frameworks**. For fine-tuning workflows, see **Fine-Tuning Guide**.

Sources: [README.md:1-27]()

## Repository Purpose

The Cookbook serves three primary functions:

1. **Model Showcase**: Demonstrates capabilities of LFM models across text, vision-language, and audio modalities [README.md:17-18]().
2. **Deployment Reference**: Provides working implementations for `llama.cpp` (local/server), LEAP SDK (mobile), and WebGPU (browser) deployment stacks [README.md:31-85]().
3. **Learning Resource**: Offers complete, runnable examples ranging from simple CLI tools to complex multi-model agents [README.md:19-27]().

All examples emphasize **local-first inference** with no cloud API dependencies, enabling privacy-preserving AI applications that run entirely on-device [examples/audio-transcription-cli/README.md:73-77]().

Sources: [README.md:1-110](), [examples/audio-transcription-cli/README.md:73-77]()

## Repository Structure

Diagram: Repository Structure and Code Entity Map
```mermaid
graph TB
    subgraph ["RepositoryRoot"]
        README["README.md"]
        
        subgraph ["examples/audio-transcription-cli/"]
            CLI_SRC["src/audio_transcription_cli/"]
            CFG["config.py<br/>Config"]
            DL["model_downloader.py<br/>ModelDownloader"]
            WRAP["model_wrapper.py<br/>LFM2AudioWrapper"]
            TR["transcribe.py<br/>main() / cli()"]
        end
        
        subgraph ["finetuning/"]
            NOTEBOOKS["notebooks/<br/>grpo_with_trl_ifstruct.ipynb"]
            SCRIPTS["scripts/<br/>unsloth-sft-lfm2.5.py"]
            HOOKS["hooks/<br/>pre-commit"]
        end
    end
    
    TR --> CFG
    TR --> DL
    TR --> WRAP
    DL --> WRAP
```

**Directory Organization**

| Path | Purpose | Key Contents |
|------|---------|--------------|
| `examples/` | Ready-to-run applications | 15+ complete applications demonstrating various LFM capabilities [README.md:31-85]() |
| `finetuning/` | Model customization | Jupyter notebooks and scripts for SFT, GRPO, CPT with Unsloth/TRL [README.md:86-110]() |
| `finetuning/scripts/` | Training & Tooling | `unsloth-sft-lfm2.5.py` for optimized SFT; `clean_notebook.py` for output stripping [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb:34-43]() |
| `finetuning/hooks/` | Git automation | Pre-commit hook for notebook cleaning |
| External: `LeapSDK-Examples/` | Mobile applications | Native Android (Kotlin) and iOS (Swift) examples [README.md:59-83]() |

Sources: [README.md:19-110](), [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py:14-132]()

## Model Families Overview

The Cookbook supports three model families from the LiquidAI HuggingFace organization, each optimized for different modalities and deployment targets [README.md:17-18]().

### Model Family Specifications

| Model Family | Parameter Range | Variants | Primary Use Cases |
|--------------|----------------|----------|-------------------|
| **LFM2/2.5 Text** | 350M - 24B | Base, Instruct, Thinking, Tool | Text generation, reasoning, function calling [README.md:39-42]() |
| **LFM2/2.5 Vision-Language** | 450M - 3B | VL models | Image understanding, OCR, visual Q&A [README.md:37]() |
| **LFM2/2.5 Audio** | 1.5B | Audio models | ASR, TTS, interleaved audio-text [README.md:38]() |

Diagram: Model Family and Execution Pipeline Mapping
```mermaid
graph LR
    subgraph ["ModelFamilySpace"]
        subgraph ["TextModels"]
            LFM_INST["LFM2.5-1.2B-Instruct"]
            LFM_THINK["LFM2.5-1.2B-Thinking"]
            LFM_24B["LFM2-24B-A2B"]
        end
        
        subgraph ["AudioModels"]
            AUDIO["LFM2.5-Audio-1.5B"]
        end
    end
    
    subgraph ["CodeEntityExecution"]
        DL_CLASS["ModelDownloader<br/>model_downloader.py"]
        WRAP_CLASS["LFM2AudioWrapper<br/>model_wrapper.py"]
        CFG_CLASS["Config<br/>config.py"]
    end
    
    AUDIO --> DL_CLASS
    DL_CLASS --> WRAP_CLASS
    CFG_CLASS --> WRAP_CLASS
```

**Model Specializations**:
- **Base**: Foundation models for fine-tuning [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb:34-43]().
- **Instruct**: Chat-optimized with instruction following [README.md:103]().
- **Thinking**: Chain-of-thought reasoning with explicit reasoning traces [README.md:55]().
- **Tool**: Function calling with JSON schema validation [README.md:52]().
- **A2B MoE**: Mixture-of-Experts with 24B total, 2.3B active parameters [README.md:41]().

Sources: [README.md:36-46](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-83]()

## Deployment Framework Mapping

The repository demonstrates three parallel deployment stacks, each with distinct model formats and runtimes [README.md:31-85]().

**Deployment Stack Comparison**

| Stack | Runtime | Format | Platform | Example Projects |
|-------|---------|--------|----------|------------------|
| **llama.cpp** | `llama-server`, `llama-cpp-python` | GGUF | Linux, macOS, Windows | `invoice-parser`, `flight-search-assistant` [README.md:37-39]() |
| **LEAP SDK** | `leap-ai-sdk` | `.bundle` | Android, iOS, macOS | `LeapChat`, `Telco Triage` [README.md:61-84]() |
| **WebGPU** | `@microsoft/onnxruntime-web` | ONNX | Chrome, Edge browsers | `audio-webgpu-demo`, `vl-webgpu-demo` [README.md:53-54]() |

Sources: [README.md:32-84]()

## Example Application Categories

Examples are organized by architectural complexity and deployment pattern [README.md:31-85]().

### Simple Examples: Single-Model Inference
- **LeapSloganExample**: LFM2.5-1.2B-Instruct via LEAP SDK [README.md:80]()
- **audio-transcription-cli**: LFM2.5-Audio-1.5B via `llama.cpp` (`ModelDownloader`, `LFM2AudioWrapper`) [README.md:38](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-83]()
- **meeting-summarization**: Structured summary generation [README.md:38]()

### Advanced Examples: Agentic Workflows & Orchestration
- **flight-search-assistant**: Uses LFM2.5-1.2B-Thinking with tool calling [README.md:39]()
- **localcowork**: Dual-model orchestration with 24B MoE planner and 1.2B router [README.md:41]()

Sources: [README.md:37-42](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:12-81]()

## Fine-Tuning Pipeline

The `finetuning/` directory provides a comprehensive pipeline for model customization [README.md:86-110]().

**Key Fine-Tuning Features**:
- **TRL & Unsloth Integration**: Uses libraries like `trl` and `unsloth` for efficient training (e.g., `grpo_with_trl_ifstruct.ipynb`) [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb:34-110]().
- **Flexible Configuration**: Supports dataset preparation, reward modeling, and PEFT adapters [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb:34-110]().

Sources: [README.md:85-110](), [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb:34-110]()

## Development Tooling

The repository includes automation for notebook management and training [README.md:86-110]().
- **Notebook Cleaner** (`finetuning/scripts/clean_notebook.py`): Strips execution outputs and metadata.
- **Pre-commit Hook** (`finetuning/hooks/pre-commit`): Automatically cleans notebook outputs before Git commits.

Sources: [README.md:85-110]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [examples/audio-transcription-cli/README.md](examples/audio-transcription-cli/README.md)
- [examples/audio-transcription-cli/examples.sh](examples/audio-transcription-cli/examples.sh)
- [examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py](examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/config.py](examples/audio-transcription-cli/src/audio_transcription_cli/config.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py](examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py)
- [finetuning/clean_notebooks.sh](finetuning/clean_notebooks.sh)
- [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb](finetuning/notebooks/grpo_with_trl_ifstruct.ipynb)
- [finetuning/remove_widget_metadata.py](finetuning/remove_widget_metadata.py)

</details>



This page guides you through initial setup, installation requirements (`uv`, `llama.cpp`, Modal, Xcode), running your first examples from the Liquid AI Cookbook, and understanding the overall repository structure. It covers the initial steps needed to work with Liquid Foundation Models (LFMs) across local, mobile, and browser deployment targets.

---

## Repository Overview and Track Architecture

The Liquid AI Cookbook is organized around three primary deployment tracks, each with its own runtime environment, quantization formats, and specialized example applications.

### Deployment Track Architecture

```mermaid
graph TB
    subgraph "Repository_Root"
        RootRead["README.md"]
        ExDir["examples/"]
        FtDir["finetuning/"]
    end
    
    subgraph "Local_Server_Track"
        InvParser["examples/invoice-parser"]
        AudioCli["examples/audio-transcription-cli"]
        FlightAssist["examples/flight-search-assistant"]
        LocalCowork["examples/localcowork"]
        RuntimeLocal["Runtime: llama.cpp / llama-server"]
        FormatGGUF["Format: GGUF"]
    end
    
    subgraph "Mobile_Track"
        LeapSDK["LeapSDK-Examples (External)"]
        AndroidApp["Android (Kotlin)"]
        iOSApp["iOS (Swift)"]
        RuntimeMobile["Runtime: LEAP Edge SDK"]
        FormatBundle["Format: .bundle"]
    end
    
    subgraph "Browser_Track"
        AudioWeb["examples/audio-webgpu-demo"]
        VlWeb["examples/vl-webgpu-demo"]
        RacerWeb["examples/hand-voice-racer"]
        RuntimeBrowser["Runtime: ONNX Runtime Web / WebGPU"]
        FormatOnnx["Format: ONNX"]
    end
    
    ExDir --> InvParser
    ExDir --> AudioCli
    ExDir --> AudioWeb
    RootRead --> LeapSDK
    
    InvParser --> RuntimeLocal
    AudioCli --> RuntimeLocal
    RuntimeLocal --> FormatGGUF
    
    LeapSDK --> AndroidApp
    LeapSDK --> iOSApp
    AndroidApp --> RuntimeMobile
    iOSApp --> RuntimeMobile
    RuntimeMobile --> FormatBundle
    
    AudioWeb --> RuntimeBrowser
    VlWeb --> RuntimeBrowser
    RuntimeBrowser --> FormatOnnx
```

**Sources:** [README.md:19-83](), [README.md:111-142]()

---

## Prerequisites by Deployment Track

The following table summarizes the requirements for each deployment track within the cookbook:

| Deployment Track | Required Tools | Platform Support | Typical Use Cases |
|-----------------|----------------|------------------|-------------------|
| **Local/Server** | `llama.cpp`, `uv`, Python 3.10+ | macOS, Linux, Windows | CLI tools, local agents, transcription |
| **Mobile** | Xcode 15+ (iOS) or Android Studio, LEAP SDK | iOS, Android (arm64) | Mobile apps, on-device inference |
| **Browser** | Node.js, npm/yarn | Modern browsers (WebGPU) | Web apps, zero-install demos |
| **Fine-tuning** | `uv`, PyTorch, TRL, GPU access (Modal/HF) | Linux (CUDA) | Model customization, SFT, GRPO |

**Sources:** [README.md:31-84](), [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb:51-56](), [examples/audio-transcription-cli/README.md:21-43]()

---

## Installing Core Dependencies

### llama.cpp (for Local/Server Track)

The `llama.cpp` project provides optimized inference engines and binaries like `llama-server` and custom platform runners used by desktop examples to run Liquid models locally [examples/audio-transcription-cli/README.md:73-80]().

**Installation (macOS):**
```bash
brew install llama.cpp
```

**Installation (Linux - Build from source):**
```bash
git clone https://github.com/ggerganov/llama.cpp.git
cd llama.cpp
cmake -B build
cmake --build build --config Release
```

For specialized audio and multimodal workloads (such as `LFM2.5-Audio-1.5B`), the cookbook's automation scripts download pre-compiled Liquid AI runners directly from Hugging Face [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-32]().

**Sources:** [examples/audio-transcription-cli/README.md:73-90](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-54]()

### uv (Python Package Manager)

`uv` is the recommended package manager and runner for Python environments across this repository [examples/audio-transcription-cli/README.md:29-43]().

**Installation:**
```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**Sources:** [examples/audio-transcription-cli/README.md:29-43](), [.pre-commit-config.yaml:4-9]()

---

## Repository Structure and Tooling

The repository separates application code, local CLI utilities, mobile wrappers, and fine-tuning pipelines:

- **`examples/`**: Contains standalone application directories [README.md:31-86]().
  - **`audio-transcription-cli/`**: Real-time audio transcription utilizing `llama.cpp` and `LFM2.5-Audio-1.5B` [examples/audio-transcription-cli/README.md:1-18]().
  - **`invoice-parser/`**: Structured data extraction using VLM models [README.md:37-37]().
  - **`telco-triage-ios/`**: Edge-first mobile reference implementation [README.md:84-84]().
- **`finetuning/`**: Model customization scripts and Colab notebooks [README.md:86-93]().
  - **`notebooks/`**: Jupyter notebooks for supervised fine-tuning and reinforcement learning (e.g., `grpo_with_trl_ifstruct.ipynb`) [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb:34-42]().
  - **`remove_widget_metadata.py`**: Utility script used by pre-commit hooks to strip Colab widget metadata [finetuning/remove_widget_metadata.py:1-30]().
- **`.pre-commit-config.yaml`**: Development guardrails enforcing clean notebook formatting [.pre-commit-config.yaml:1-9]().

**Sources:** [README.md:31-93](), [finetuning/remove_widget_metadata.py:1-30](), [.pre-commit-config.yaml:1-9]()

---

## Your First Example: Audio Transcription CLI

The `audio-transcription-cli` example demonstrates how to use `LFM2.5-Audio-1.5B` with `llama.cpp` to transcribe audio files locally in real-time without cloud service dependencies [examples/audio-transcription-cli/README.md:5-18]().

### Natural Language Space to Code Entity Space: Audio Transcription

The following diagram maps natural language invocation intents and audio processing steps to their concrete Python and C++ code entities within the `audio-transcription-cli` codebase:

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NLQuery[""Run audio transcription on sample.mp3 with Q8 quantization""]
        NLDownload[""Auto-download platform llama.cpp runner and GGUF shards""]
    end

    subgraph "Code_Entity_Space"
        CLIEntry[""transcribe.cli() in src/audio_transcription_cli/transcribe.py""]
        MainFunc[""transcribe.main(audio_file, quantization) in transcribe.py""]
        DownloaderClass[""ModelDownloader in model_downloader.py""]
        WrapperClass[""LFM2AudioWrapper in model_wrapper.py""]
        SubprocessRun[""subprocess.run(cmd) executing llama-liquid-audio-cli""]
    end

    NLQuery --> CLIEntry
    CLIEntry --> MainFunc
    MainFunc --> DownloaderClass
    DownloaderClass --> NLDownload
    MainFunc --> WrapperClass
    WrapperClass --> SubprocessRun
```

**Sources:** [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py:80-128](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-45](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:12-65]()

### Execution Steps

1. **Clone and Navigate:**
   ```sh
   git clone https://github.com/Liquid4All/cookbook.git
   cd cookbook/examples/audio-transcription-cli
   ```

2. **Download Audio Samples:**
   ```sh
   uv run download_audio_samples.py
   ```

3. **Run the Transcription CLI:**
   ```sh
   uv run transcribe --audio './audio-samples/barackobamafederalplaza.mp3' --play-audio
   ```
   The `ModelDownloader` verifies or downloads the necessary GGUF files (`model`, `mmproj`, `vocoder`, `tokenizer`) and platform runner binaries automatically [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:33-126](). You can trade accuracy for speed using the `--quantization` flag [examples/audio-transcription-cli/README.md:59-64]():

   | Quantization | Total Size on Disk |
   | --- | --- |
   | `Q4_0` | ~1.1 GB |
   | `Q8_0` (default) | ~1.8 GB |
   | `F16` | ~3.3 GB |

**Sources:** [examples/audio-transcription-cli/README.md:21-71](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:24-62]()

---

## Mobile Quick Start: iOS Slogan Generator

For mobile developers, the LEAP SDK examples demonstrate how to deploy small language models natively on mobile devices [README.md:59-62]().

### Natural Language Space to Code Entity Space: Mobile Inference

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NLMobile[""Trigger on-device token generation for marketing slogan in SwiftUI app""]
    end

    subgraph "Code_Entity_Space"
        SwiftUIComponent[""ChatView / SloganView in SwiftUI layer""]
        ViewModelClass[""SloganViewModel handling user actions""]
        LeapSDKRunner[""LeapSDK:ModelRunner and Conversation API""]
        EdgeInference[""On-device LFM execution engine""]
    end

    NLMobile --> SwiftUIComponent
    SwiftUIComponent --> ViewModelClass
    ViewModelClass --> LeapSDKRunner
    LeapSDKRunner --> EdgeInference
```

### Integration Steps
1. Add the LEAP Swift package dependency to your Xcode project [README.md:75-81]().
2. Download model bundles (`.bundle`) from the LEAP Model Library and include them in your target copy resources [README.md:59-62]().
3. Initialize the conversation loop and consume streaming tokens asynchronously within your view model [README.md:79-80]().

**Sources:** [README.md:59-85]()

---

## Browser Quick Start: WebGPU Demos

Zero-install web examples run LFM models entirely in-browser using WebGPU and ONNX Runtime [README.md:46-48]().

1. **Navigate to a demo directory:**
   ```bash
   cd examples/audio-webgpu-demo
   ```
2. **Install and Run:**
   ```bash
   npm install
   npm run dev
   ```
3. **Access:** Open `http://localhost:5173` in a WebGPU-compatible browser [README.md:46-58]().

**Sources:** [README.md:46-58]()

---

## Next Steps

- **Model Families**: Explore LFM model variants, parameter counts, and modality specializations.
- **Deployment Frameworks**: Review detailed guides for `llama.cpp`, LEAP Edge SDK, and WebGPU.
- **Fine-Tuning Guide**: Customize models using the provided TRL and Unsloth training scripts and Colab notebooks [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb:34-42]().

---

# Page: Model Families

# Model Families

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/audio-transcription-cli/README.md](examples/audio-transcription-cli/README.md)
- [examples/audio-transcription-cli/examples.sh](examples/audio-transcription-cli/examples.sh)
- [examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py](examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/config.py](examples/audio-transcription-cli/src/audio_transcription_cli/config.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py](examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py)
- [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb](finetuning/notebooks/grpo_with_trl_ifstruct.ipynb)

</details>



This page provides a high-level overview of the Liquid Foundation Model (LFM) families. LFMs are a new generation of generative and bidirectional AI models designed for high performance and efficiency, particularly on edge devices like laptops, phones, and IoT hardware [README.md:17-18]().

For detailed specifications and implementation guides, please refer to the specific child pages:
*   [Text-to-Text Models](#3.1) — Document LFM2 and LFM2.5 text models including Base, Instruct, Thinking, and Tool variants.
*   [Vision-Language Models](#3.2) — Document LFM2-VL / LFM2.5-VL models for image understanding, OCR, and visual reasoning.
*   [Audio Models](#3.3) — Document LFM2-Audio and LFM2.5-Audio models for speech recognition, text-to-speech, and conversation.
*   [Encoder Models](#3.4) — Document the LFM2.5-Encoder bidirectional encoder family (230M/350M, 8k context) and classification tasks.

---

## Model Family Hierarchy

The Liquid AI ecosystem is categorized by modality and reasoning capability. While LFM2 introduced the core hybrid architecture, LFM2.5 expands these capabilities with advanced reasoning (`Thinking`), native audio processing, multimodal vision, and bidirectional encoder representations.

```mermaid
graph TB
    subgraph "Liquid_Foundation_Models"
        direction TB
        LFM_Text["LFM_Text_Family"]
        LFM_Vision["LFM_Vision_Family"]
        LFM_Audio["LFM_Audio_Family"]
        LFM_Encoder["LFM_Encoder_Family"]
    end

    subgraph "Text_Variants"
        LFM_Text --> BaseInstruct["Base_Instruct"]
        LFM_Text --> ThinkingCoT["Thinking_CoT"]
        LFM_Text --> ToolAgentic["Tool_Agentic"]
    end

    subgraph "Vision_Variants"
        LFM_Vision --> Vl16["LFM2.5-VL-1.6B"]
        LFM_Vision --> Vl3["LFM2-VL-3B"]
    end

    subgraph "Audio_Variants"
        LFM_Audio --> Audio15["LFM2.5-Audio-1.5B"]
    end

    subgraph "Encoder_Variants"
        LFM_Encoder --> Enc350["LFM2.5-Encoder-350M"]
        LFM_Encoder --> Enc230["LFM2.5-Encoder-230M"]
    end
```
**Diagram: High-level Model Categorization by Modality**

Sources: [README.md:31-100]()

---

## Text-to-Text Models

The text family includes models ranging from 350M to 24B parameters. These models are optimized for on-device deployment using frameworks like `llama.cpp` and the `LEAP SDK` [README.md:17-18](). Variants include the standard instruction-following models, Chain-of-Thought reasoning models (`Thinking`), and API orchestration models (`Tool`).

For details, see [Text-to-Text Models](#3.1).

Sources: [README.md:39-42](), [finetuning/scripts/unsloth-sft-lfm2.5.py:102-105]()

---

## Vision-Language Models (VLM)

LFM2-VL and LFM2.5-VL models bridge the gap between visual perception and textual reasoning. Ranging from 450M to 3B parameters, they are used for tasks such as OCR, real-time video captioning, and structured data extraction from images [README.md:37-37](), [README.md:54-54]().

For details, see [Vision-Language Models](#3.2).

Sources: [README.md:37-37](), [README.md:54-54](), [examples/vl-webgpu-demo/README.md:40-44]()

---

## Audio Models

The Audio family consists of native multimodal models that handle audio input and output directly, rather than relying on separate STT/TTS pipelines. This allows for lower latency and real-time conversation. LFM2.5-Audio-1.5B supports interleaved audio-text conversations, Automatic Speech Recognition (ASR), and Text-to-Speech (TTS) [README.md:38-38](), [README.md:53-53]().

For details, see [Audio Models](#3.3).

Sources: [README.md:38-38](), [README.md:53-53](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-32]()

---

## Encoder Models

Unlike generative LFMs, the LFM2.5-Encoder family provides bidirectional representations optimized for tasks such as document classification, embedding generation, and multi-label categorization [README.md:27-27](). Available in 230M and 350M parameter variants with an 8k context window, these models are integrated with specialized fine-tuning workflows [README.md:27-27]().

For details, see [Encoder Models](#3.4).

Sources: [README.md:27-28]()

---

## Bridging Capabilities to Code

The following diagram maps specific model families to the primary application examples and code entry points found in this cookbook repository.

```mermaid
graph LR
    subgraph "Model_Space"
        M1["LFM2.5-1.2B-Thinking"]
        M2["LFM2.5-Audio-1.5B"]
        M3["LFM2.5-VL-1.6B"]
        M4["LFM2.5-Encoder-350M"]
    end

    subgraph "Code_Entity_Space"
        C1["examples/flight-search-assistant/"]
        C2["examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py"]
        C3["examples/vl-webgpu-demo/"]
        C4["examples/lfm-encoder-classification/"]
    end

    M1 --> C1
    M2 --> C2
    M3 --> C3
    M4 --> C4
```
**Diagram: Association of Model Families to Code Entry Points**

Sources: [README.md:35-58](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-32]()

---

## Deployment and Optimization

The choice of model family is closely tied to the target deployment architecture:
*   **Mobile (iOS/Android):** Use the `LEAP Edge SDK` for optimized NPU/GPU execution on edge devices [README.md:61-61]().
*   **Browser:** Use `WebGPU` and `ONNX Runtime Web` for zero-install client-side inference [README.md:48-48]().
*   **Local Server/CLI:** Use `llama.cpp` with specialized GGUF runner binaries for local CPU/GPU workloads [README.md:38-38](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-32]().

Sources: [README.md:17-61](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-32]()

---

# Page: Text-to-Text Models

# Text-to-Text Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/audio-transcription-cli/README.md](examples/audio-transcription-cli/README.md)
- [examples/audio-transcription-cli/examples.sh](examples/audio-transcription-cli/examples.sh)
- [examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py](examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/config.py](examples/audio-transcription-cli/src/audio_transcription_cli/config.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py](examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py)
- [examples/meeting-intelligence-agent/README.md](examples/meeting-intelligence-agent/README.md)
- [examples/meeting-intelligence-agent/benchmark/results/20260304-123423-LiquidAI-LFM2.5-1.2B-Thinking-GGUF-Q4_0.json](examples/meeting-intelligence-agent/benchmark/results/20260304-123423-LiquidAI-LFM2.5-1.2B-Thinking-GGUF-Q4_0.json)
- [examples/meeting-intelligence-agent/benchmark/results/20260304-124332-LiquidAI-LFM2-8B-A1B-GGUF-Q4_0.json](examples/meeting-intelligence-agent/benchmark/results/20260304-124332-LiquidAI-LFM2-8B-A1B-GGUF-Q4_0.json)
- [examples/meeting-intelligence-agent/benchmark/results/20260304-125834-LiquidAI-LFM2.5-1.2B-Instruct-GGUF-Q4_0.json](examples/meeting-intelligence-agent/benchmark/results/20260304-125834-LiquidAI-LFM2.5-1.2B-Instruct-GGUF-Q4_0.json)
- [examples/meeting-intelligence-agent/benchmark/results/20260304-130730-LiquidAI-LFM2-24B-A2B-GGUF-Q4_0.json](examples/meeting-intelligence-agent/benchmark/results/20260304-130730-LiquidAI-LFM2-24B-A2B-GGUF-Q4_0.json)
- [examples/meeting-intelligence-agent/benchmark/results/summary.md](examples/meeting-intelligence-agent/benchmark/results/summary.md)
- [examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py](examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py)
- [examples/meeting-intelligence-agent/src/meeting_intelligence/config.py](examples/meeting-intelligence-agent/src/meeting_intelligence/config.py)
- [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb](finetuning/notebooks/grpo_with_trl_ifstruct.ipynb)

</details>



## Purpose and Scope

This page documents the Liquid Foundation Model (LFM) text-to-text family, specifically focusing on the LFM2 and LFM2.5 generations. These models provide high-performance, low-latency inference across resource-constrained hardware profiles, including local laptops, mobile edge devices, and serverless GPU environments [README.md:17-18](). This documentation details parameter counts, specializations across Base, Instruct, Thinking, and Tool variants, and their architectural integration within the repository's agentic and CLI workflows.

---

## Model Family Overview

The text model portfolio spans the LFM2 and LFM2.5 architectures. While LFM2 introduced hybrid recurrent-transformer structures, LFM2.5 advances complex chain-of-thought reasoning, tool invocation precision, and structured output compliance.

### LFM2 and LFM2.5 Variants

| Generation | Model Name | Parameters | Specialization | Key Capability / Reference |
| :--- | :--- | :--- | :--- | :--- |
| **LFM2.5** | `LFM2.5-1.2B-Thinking` | 1.2B | Reasoning / CoT | Chain-of-thought reasoning loops [README.md:55]() |
| **LFM2.5** | `LFM2.5-1.2B-Instruct` | 1.2B | Instruction Following | General-purpose conversation and task orchestration [README.md:45]() |
| **LFM2.5** | `LFM2.5-350M` | 350M | Structured Output / SFT | GRPO fine-tuning for schema compliance [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb:34-42]() |
| **LFM2** | `LFM2-24B-A2B` | 24B | High Capacity | Advanced agentic orchestration and multi-tool logic [README.md:41]() |
| **LFM2** | `LFM2-2.6B-Transcript` | 2.6B | Summarization | Long-form conversational extraction [README.md:37]() |
| **LFM2** | `LFM2-1.2B-Tool` | 1.2B | API / Function Calling | High-precision tool invocation [README.md:40]() |
| **LFM2** | `LFM2-350M` | 350M | Ultra-Lightweight | IoT and edge control with minimal memory footprint [README.md:42]() |

### Architectural Specializations

1. **Thinking Models**: Configured to produce internal reasoning chains before emitting user-facing responses, suited for multi-step logic [README.md:55]().
2. **Tool / Function Calling Models**: Trained to map natural language requirements directly to structured JSON tool definitions and arguments [README.md:40]().
3. **Instruct Models**: General-purpose conversational assistants balanced for adherence to complex user system prompts [README.md:45]().
4. **Lightweight & Edge Variants (350M)**: Optimized for fast evaluation loops, mobile edge deployment via LEAP SDK, and reinforcement learning tuning like GRPO schema compliance [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb:34-42]().

Sources: [README.md:17-55](), [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb:34-42]()

---

## Implementation Patterns & Code Integration

Text models interact with runtime environments via wrapper classes, configuration handlers, and agentic loops. 

### Diagram: Natural Language Space to Configuration Entity Space
The following diagram maps high-level user text and audio inputs to the concrete Python code structures (`Config`, `ModelDownloader`, and `LFM2AudioWrapper`) responsible for executing LFM text and audio workloads.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        NL_Prompt["User Prompt / Audio Input"]
        Sys_Prompt["System Instructions (e.g., ASR, Tool Use)"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        ConfigClass["Config (config.py)"]
        DownloaderClass["ModelDownloader (model_downloader.py)"]
        WrapperClass["LFM2AudioWrapper (model_wrapper.py)"]
        CLIExec["llama-liquid-audio-cli / llama-server"]
    end

    NL_Prompt --> WrapperClass
    Sys_Prompt --> ConfigClass
    ConfigClass --> DownloaderClass
    DownloaderClass --> CLIExec
    WrapperClass --> CLIExec
```
Sources: [examples/audio-transcription-cli/src/audio_transcription_cli/config.py:10-75](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-83](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:12-45]()

### Diagram: Agentic Loop Execution Flow
When text models act as agents (such as in meeting intelligence or tool-calling assistants), the `Agent` class coordinates the loop between user input, LLM generation, and tool execution.

```mermaid
sequenceDiagram
    participant User as User
    participant AgentClass as Agent (agent.py)
    participant ContextMgr as ContextManager (context.py)
    participant LLMClient as LLMClient (base.py)
    participant ToolExec as Tools (tools.py)

    User->>AgentClass: run_turn(user_input)
    AgentClass->>ContextMgr: add(user_message)
    loop Inner Agent Loop
        AgentClass->>ContextMgr: get_messages()
        ContextMgr-->>LLMClient: chat(messages, tools, system)
        LLMClient-->>AgentClass: Response (Text or tool_use)
        alt is tool_use
            AgentClass->>ToolExec: execute_tool(name, input)
            ToolExec-->>AgentClass: tool_result
            AgentClass->>ContextMgr: add(tool_result)
        else is final_text
            AgentClass->>User: Print Final Output
        end
    end
```
Sources: [examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py:7-75](), [examples/meeting-intelligence-agent/src/meeting_intelligence/context.py]()

---

## Fine-Tuning and Optimization

Customizing text models for specialized domains relies on supervised fine-tuning (SFT) and reinforcement learning via Group Relative Policy Optimization (GRPO).

### Fine-Tuning Workflows
- **Supervised Fine-Tuning (SFT)**: Adapts instruction-following models using frameworks like Unsloth to minimize VRAM requirements [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb:34-40]().
- **GRPO Reinforcement Learning**: Used to train models like `LFM2.5-350M` for structural compliance (e.g., valid JSON schemas and tool arguments) without relying on semantic correctness rewards [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb:34-38]().
- **Quantization Formats**: GGUF variants (`Q4_0`, `Q8_0`, `F16`) allow scaling memory overhead against inference latency across local execution engines [examples/audio-transcription-cli/README.md:66-70]().

Sources: [README.md:86-89](), [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb:34-42](), [examples/audio-transcription-cli/README.md:66-70]()

---

## Deployment Frameworks

LFM text-to-text models deploy across three primary runtime stacks:

1. **llama.cpp / llama-server**: Local CPU/GPU execution using GGUF formatted checkpoints and high-performance C++ runtimes [README.md:31-45]().
2. **LEAP Edge SDK**: Native mobile deployment on iOS (Swift) and Android (Kotlin) for on-device applications with streaming generation [README.md:59-85]().
3. **WebGPU**: Zero-install browser inference powered by ONNX Runtime Web and transformers.js [README.md:46-58]().

Sources: [README.md:31-85]()

---

# Page: Vision-Language Models

# Vision-Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/vision-capabilities/lfm25_vl_image_understanding.ipynb](examples/vision-capabilities/lfm25_vl_image_understanding.ipynb)
- [finetuning/notebooks/dpo_with_trl.ipynb](finetuning/notebooks/dpo_with_trl.ipynb)
- [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb](finetuning/notebooks/grpo_for_verifiable_tasks.ipynb)
- [finetuning/notebooks/sft_for_vision_language_model.ipynb](finetuning/notebooks/sft_for_vision_language_model.ipynb)
- [finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb](finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb)

</details>



## Purpose and Scope

This document covers the **LFM2-VL and LFM2.5-VL model families**, which extend Liquid AI's foundation models to multimodal tasks involving both text and image inputs. These models, ranging from 450M to 3B parameters, are optimized for efficiency, enabling tasks like Optical Character Recognition (OCR), structured data extraction, visual grounding, and real-time visual reasoning to run locally on edge devices or in-browser via WebGPU.

For text-only models, see [Text-to-Text Models](3.1). For deployment details, see [Deployment Frameworks](4). For fine-tuning workflows, see [Fine-Tuning Guide](5).

Sources: [README.md:37-54](), [examples/vl-webgpu-demo/README.md:1-9](), [examples/satellite-vlm/README.md:1-7]()

---

## Model Variants and Architecture

LFM2-VL models are available in three primary sizes, each balanced for different hardware constraints and task complexities:

| Model | Parameters | Best For | Deployment Target |
|-------|------------|----------|-------------------|
| **LFM2.5-VL-3B** | 3 Billion | High-accuracy visual reasoning, Invoice parsing, Layout parsing | Desktop/Server (llama.cpp) |
| **LFM2.5-VL-1.6B** | 1.6 Billion | Balanced OCR and real-time video captioning | Mobile/WebGPU/Desktop |
| **LFM2.5-VL-450M** | 450 Million | Real-time edge processing, Satellite imagery | Mobile/Edge/Modal |

### Loading and Processing Pipeline

In standard Python environments (`transformers`), vision-language inputs are processed using `AutoProcessor` (which handles image patches, tokenization, and multi-modal formatting) and `AutoModelForImageTextToText` (the core multimodal backbone). Alternatively, optimized training and inference pipelines leverage Unsloth's `FastVisionModel`.

**Diagram 1: Natural Language Space to Code Entity Space - Inference Pipeline**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserImage["Raw User Image"]
        UserQuery["Text Instruction / Prompt"]
    end

    subgraph "Code_Entity_Space"
        Proc["AutoProcessor.from_pretrained()"]
        Model["AutoModelForImageTextToText.from_pretrained()"]
        Forward["model.generate() / forward()"]
    end

    subgraph "Output_Space"
        TextOut["Generated Text / Structured JSON"]
    end

    UserImage --> Proc
    UserQuery --> Proc
    Proc --> Model
    Model --> Forward
    Forward --> TextOut
```

Sources: [finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb:173-202](), [examples/vision-capabilities/lfm25_vl_image_understanding.ipynb:112-115]()

---

## Core Capabilities

### 1. Structured Data Extraction and OCR
The `invoice-parser` and image understanding notebooks demonstrate the model's ability to extract specific fields from complex documents, tables, and receipts using `LFM2.5-VL-3B`.
- **Implementation**: Utilizes `llama.cpp` or Hugging Face transformers `AutoModelForImageTextToText`.

### 2. Real-Time Video Captioning
Running entirely in-browser via WebGPU, the `LFM2.5-VL-1.6B` model processes live video streams to generate descriptive text without network latency.
- **Framework**: ONNX Runtime Web with modular JavaScript components like `vl-processor.js` and `vl-model.js`.

### 3. Satellite Imagery and Grounding
Specialized for remote sensing tasks, LFM2.5-VL-450M performs Visual Question Answering (VQA), object localization via normalized bounding boxes, and multi-image comparison.

Sources: [README.md:37-54](), [examples/vl-webgpu-demo/README.md:1-9](), [examples/vision-capabilities/lfm25_vl_image_understanding.ipynb:10-17]()

---

## Fine-Tuning LFM2-VL

LFM2-VL models support Supervised Fine-Tuning (SFT) using specialized frameworks like Unsloth (`FastVisionModel`) and Hugging Face TRL (`AutoModelForImageTextToText`).

### SFT Workflow with Unsloth and TRL

**Diagram 2: Natural Language Space to Code Entity Space - Training Pipeline**

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        RawDataset["Multimodal Dataset (Images + Conversations)"]
    end

    subgraph "Code_Entity_Space"
        FastModel["FastVisionModel.from_pretrained()"]
        PeftModel["FastVisionModel.get_peft_model()"]
        Trainer["trl.SFTTrainer / Trainer"]
    end

    subgraph "Execution_Output"
        LoRAAdapters["Saved LoRA Adapters / GGUF"]
    end

    RawDataset --> FastModel
    FastModel --> PeftModel
    PeftModel --> Trainer
    Trainer --> LoRAAdapters
```

- **Unsloth Integration**: `FastVisionModel.from_pretrained()` loads `LiquidAI/LFM2.5-VL-3B`, `LiquidAI/LFM2.5-VL-1.6B`, or `LiquidAI/LFM2.5-VL-450M` with memory optimizations [finetuning/notebooks/sft_for_vision_language_model.ipynb:120-134](). `FastVisionModel.get_peft_model()` configures LoRA parameters (`finetuning_vision_layers = False`, `finetuning_language_layers = True`) [finetuning/notebooks/sft_for_vision_language_model.ipynb:165-169]().
- **TRL Integration**: `AutoModelForImageTextToText` and `AutoProcessor` can be trained via standard Hugging Face workflows with `torch_dtype="bfloat16"` and `device_map="auto"` [finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb:173-202]().

Sources: [finetuning/notebooks/sft_for_vision_language_model.ipynb:120-169](), [finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb:173-202]()

---

## Deployment Frameworks

- **llama.cpp / llama-server**: Local GGUF format quantization for desktop and server environments.
- **WebGPU**: Browser-based inference using ONNX Runtime.
- **LEAP Edge SDK**: On-device mobile integration for Android (Kotlin) and iOS (Swift/SwiftUI).

Sources: [README.md:59-85](), [examples/vl-webgpu-demo/README.md:40-53]()

---

# Page: Audio Models

# Audio Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/audio-transcription-cli/README.md](examples/audio-transcription-cli/README.md)
- [examples/audio-transcription-cli/download_audio_samples.py](examples/audio-transcription-cli/download_audio_samples.py)
- [examples/audio-transcription-cli/examples.sh](examples/audio-transcription-cli/examples.sh)
- [examples/audio-transcription-cli/pyproject.toml](examples/audio-transcription-cli/pyproject.toml)
- [examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py](examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/audio_playback.py](examples/audio-transcription-cli/src/audio_transcription_cli/audio_playback.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/audio_preprocessing.py](examples/audio-transcription-cli/src/audio_transcription_cli/audio_preprocessing.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/config.py](examples/audio-transcription-cli/src/audio_transcription_cli/config.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/platform_utils.py](examples/audio-transcription-cli/src/audio_transcription_cli/platform_utils.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/raw_transcript_logger.py](examples/audio-transcription-cli/src/audio_transcription_cli/raw_transcript_logger.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py](examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py)
- [examples/audio-transcription-cli/uv.lock](examples/audio-transcription-cli/uv.lock)
- [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb](finetuning/notebooks/grpo_with_trl_ifstruct.ipynb)

</details>



This page documents the LFM audio model family, specifically **LFM2-Audio** and **LFM2.5-Audio-1.5B**, which provide automatic speech recognition (ASR), text-to-speech (TTS), and interleaved audio-text conversation capabilities for on-device and edge deployment.

## Model Specifications

### LFM2.5-Audio-1.5B

The LFM2.5-Audio model is a 1.5 billion parameter multi-modal model supporting audio input (speech recognition) and audio output (text-to-speech synthesis) through specialized GGUF and ONNX file architectures.

| Property | Value |
|----------|-------|
| **Model Name** | LFM2.5-Audio-1.5B |
| **Parameters** | 1.5B |
| **Capabilities** | ASR, TTS, Interleaved Conversation |
| **Context Length** | 2048 tokens (default configuration) |
| **HuggingFace Repository** | `LiquidAI/LFM2.5-Audio-1.5B-GGUF` (GGUF), `LiquidAI/LFM2.5-Audio-1.5B-ONNX` (ONNX) |
| **License** | LFM 1.0 License |

Sources: [examples/audio-car-cockpit/README.md:1-12](), [examples/audio-car-cockpit/Makefile:62-70](), [examples/audio-webgpu-demo/README.md:52-56]()

## Architecture and Components

The LFM2.5-Audio model distributes its runtime footprint across four distinct GGUF files that share a common model prefix structure managed by automated downloaders.

### Component Structure

```mermaid
graph TB
    subgraph "LFM2.5-Audio Architecture"
        MainModel["Main Model<br/>LFM2.5-Audio-1.5B-Q8_0.gguf<br/>1.5B parameters"]
        MMProj["Multi-Modal Projector<br/>mmproj-LFM2.5-Audio-1.5B-Q8_0.gguf<br/>Audio encoder bridge"]
        Vocoder["Vocoder<br/>vocoder-LFM2.5-Audio-1.5B-Q8_0.gguf<br/>Waveform synthesis"]
        Tokenizer["TTS Speaker File<br/>tokenizer-LFM2.5-Audio-1.5B-Q8_0.gguf<br/>Speaker embeddings"]
    end
    
    AudioInput["Audio Input<br/>Speech waveform"]
    TextInput["Text Input<br/>Prompt/query"]
    AudioOutput["Audio Output<br/>Synthesized speech"]
    TextOutput["Text Output<br/>Transcription"]
    
    AudioInput --> MMProj
    MMProj --> MainModel
    TextInput --> MainModel
    MainModel --> TextOutput
    MainModel --> Vocoder
    Vocoder --> Tokenizer
    Tokenizer --> AudioOutput
```

**Component Descriptions:**

1. **Main Model** (`LFM2.5-Audio-1.5B-Q8_0.gguf`): The core 1.5B parameter language model handling token generation.
2. **Multi-Modal Projector** (`mmproj-LFM2.5-Audio-1.5B-Q8_0.gguf`): Projects input audio features into the language model's embedding space [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:26-31]().
3. **Vocoder** (`vocoder-LFM2.5-Audio-1.5B-Q8_0.gguf`): Synthesizes raw audio waveforms from model latent representations.
4. **TTS Speaker File / Tokenizer** (`tokenizer-LFM2.5-Audio-1.5B-Q8_0.gguf`): Manages speaker embeddings and speech tokenization [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:26-31]().

Sources: [examples/audio-car-cockpit/Makefile:218-224](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:26-31]()

## Operating Modes

LFM2.5-Audio supports three distinct operating modes driven by prompt configuration and binary flags:

### 1. ASR (Automatic Speech Recognition)
Transcribes audio input to text by setting the system prompt to `"Perform ASR."` and supplying an audio file via `--audio` [examples/audio-transcription-cli/README.md:101-108]().

### 2. TTS (Text-to-Speech)
Converts text inputs into synthesized audio files using speaker specifications (e.g., `"Perform TTS. Use the US male voice."`) [examples/audio-transcription-cli/README.md:110-121]().

### 3. Interleaved Conversation
Combines bidirectional audio-text streaming for real-time conversational agents.

Sources: [examples/audio-transcription-cli/README.md:96-134](), [examples/audio-webgpu-demo/README.md:39-44]()

## Deployment Frameworks & Code Integration

### Natural Language to Code Entity Space: Transcription Pipeline

The following diagram bridges natural language concepts with concrete Python and binary code entities responsible for local speech recognition execution.

```mermaid
graph TB
    subgraph "Natural Language & System Architecture"
        UserCmd["CLI Transcription Command<br/>uv run transcribe --audio"]
        Downloader["Model & Binary Downloader"]
        Wrapper["Audio Model Wrapper"]
        BinaryExec["llama-liquid-audio-cli Binary"]
    end
    
    subgraph "Code Entity Space"
        CLIEntryPoint["audio_transcription_cli.transcribe:cli()<br/>[examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py:80]"]
        DownloaderClass["ModelDownloader<br/>[examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15]"]
        WrapperClass["LFM2AudioWrapper<br/>[examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:12]"]
        ParseMethod["LFM2AudioWrapper._parse_output()<br/>[examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:82]"]
        CleanMethod["LFM2AudioWrapper._clean_transcription()<br/>[examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:150]"]
    end
    
    UserCmd --> CLIEntryPoint
    CLIEntryPoint --> DownloaderClass
    DownloaderClass --> WrapperClass
    WrapperClass --> ParseMethod
    ParseMethod --> CleanMethod
```

Sources: [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py:80-132](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-83](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:12-182]()

### Quantization Options and Disk Footprint

The transcription CLI supports multiple quantization profiles via `ModelDownloader` [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:33-35]():

| Quantization | Total Size on Disk Across 4 GGUF Files | Performance Characteristic |
|--------------|--------------------------------------|--------------------------|
| `Q4_0`       | ~1.1 GB [examples/audio-transcription-cli/README.md:68]() | Maximum speed, lower precision |
| `Q8_0` (default) | ~1.8 GB [examples/audio-transcription-cli/README.md:69]() | Optimal accuracy/speed balance |
| `F16`        | ~3.3 GB [examples/audio-transcription-cli/README.md:70]() | Unquantized weight precision |

Sources: [examples/audio-transcription-cli/README.md:66-71](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:33-35]()

## Multi-Modal Integration Patterns

### Dual-Model Architecture: Audio + Tool Calling

The `audio-car-cockpit` application integrates `LFM2.5-Audio-1.5B` for voice understanding with `LFM2-1.2B-Tool` for downstream API execution [examples/audio-car-cockpit/README.md:7-12]().

```mermaid
graph LR
    subgraph "Interaction Space"
        VoiceIn["Voice Command Input"]
    end
    
    subgraph "Audio Processing Entity"
        AudioSrv["llama-liquid-audio-server<br/>Port 8142"]
        ASR_Out["Transcript Extraction"]
    end
    
    subgraph "Logic & Tool Entity Space"
        ToolSrv["llama-server<br/>Tool Model Runtime"]
        RuntimeClass["ToolCallingRuntime<br/>[examples/audio-car-cockpit/src/llamacpp_inference.py:151]"]
    end
    
    VoiceIn --> AudioSrv
    AudioSrv --> ASR_Out
    ASR_Out --> RuntimeClass
    RuntimeClass --> ToolSrv
```

Sources: [examples/audio-car-cockpit/README.md:7-12](), [examples/audio-car-cockpit/src/llamacpp_inference.py:151-188]()

### Tool Calling Code Mapping

```mermaid
graph TB
    subgraph "Natural Language Concept"
        ToolExecution["Execute Tool from Spoken Command"]
    end
    
    subgraph "Code Entity Space"
        SpawnServer["spawn_server()<br/>[examples/audio-car-cockpit/src/llamacpp_inference.py:126]"]
        SpawnEmbed["spawn_embedding_runtime()<br/>[examples/audio-car-cockpit/src/llamacpp_inference.py:57]"]
        ParseArgs["function_to_args()<br/>[examples/audio-car-cockpit/src/llamacpp_inference.py:26]"]
        Runtime["ToolCallingRuntime<br/>[examples/audio-car-cockpit/src/llamacpp_inference.py:151]"]
    end
    
    ToolExecution --> Runtime
    Runtime --> SpawnServer
    SpawnServer --> SpawnEmbed
    Runtime --> ParseArgs
```

Sources: [examples/audio-car-cockpit/src/llamacpp_inference.py:26-151]()

## Fine-Tuning Audio Models

Audio models can be specialized using supervised fine-tuning (SFT) workflows to map spoken instructions directly to function calls or domain-specific actions.

### Function Calling Fine-Tuning (OHF-Voice)
The voice assistant and audio function calling workflows involve:
*   **Dataset Preprocessing**: Aligning audio utterances with structured tool execution outputs using the OHF-Voice dataset.
*   **System Prompts**: Utilizing standard behavioral switches such as `"Perform ASR."` during training to preserve pre-trained multi-modal attention weights [examples/voice-assistant/configs/finetuned-q4.yaml:8-19]().
*   **Evaluation**: Benchmarking GGUF quants (e.g., `Q4_0`) against syntax compliance and argument accuracy [examples/voice-assistant/configs/finetuned-q4.yaml:1-7]().

Sources: [examples/voice-assistant/configs/finetuned-q4.yaml:1-24]()

## Technical Considerations

### Server Port Allocation and Configuration
*   **Audio Server**: Operates on default port `8142` [examples/audio-car-cockpit/Makefile:36]().
*   **Tool Server**: Dynamically allocated using `find_available_port(preferred_port=8989)` [examples/audio-car-cockpit/src/llamacpp_inference.py:62]().

### Hardware Acceleration Settings
*   **GPU Offloading**: Configured via `--n-gpu-layers 9999` to ensure complete VRAM residency [examples/audio-car-cockpit/src/llamacpp_inference.py:74]().
*   **Memory Locking**: Employs `--mlock` to inhibit swapping [examples/audio-car-cockpit/src/llamacpp_inference.py:76]().

Sources: [examples/audio-car-cockpit/src/llamacpp_inference.py:57-83]()

---

# Page: Encoder Models

# Encoder Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lfm-encoder-classification/README.md](examples/lfm-encoder-classification/README.md)
- [examples/lfm-encoder-classification/pyproject.toml](examples/lfm-encoder-classification/pyproject.toml)
- [examples/lfm-encoder-classification/train.py](examples/lfm-encoder-classification/train.py)
- [examples/lfm-encoder-classification/uv.lock](examples/lfm-encoder-classification/uv.lock)

</details>



The purpose of this page is to document the **LFM2.5-Encoder** bidirectional encoder family (`230M` and `350M` parameter variants with an 8,192-token context window) provided in the Liquid AI Cookbook [examples/lfm-encoder-classification/README.md:8-13](). It details how bidirectional encoders differ fundamentally from generative Liquid Foundation Models (LFMs), outlines their architectural pipeline, and explains the reusable fine-tuning workflow for multi-label document classification [examples/lfm-encoder-classification/README.md:15-18]().

---

## 1. Family Architecture and Specifications

The LFM2.5-Encoder family is designed for feature extraction, semantic search, clustering, and document classification tasks where full bidirectional context is required [examples/lfm-encoder-classification/README.md:10-16](). Unlike autoregressive models, encoders process the entire input sequence simultaneously using bidirectional attention mechanisms.

| Model ID | Parameters | Context Window | Primary Pretraining | Recommended Use Cases |
| :--- | :--- | :--- | :--- | :--- |
| `LiquidAI/LFM2.5-Encoder-230M` | ~230M | 8,192 tokens | Masked Language Modeling | Low-latency inference, resource-constrained environments [examples/lfm-encoder-classification/README.md:108-110]() |
| `LiquidAI/LFM2.5-Encoder-350M` | ~350M | 8,192 tokens | Masked Language Modeling | High-capacity multi-label classification, complex long-document analysis [examples/lfm-encoder-classification/README.md:108-118]() |

Sources: `examples/lfm-encoder-classification/README.md:8-13`, `examples/lfm-encoder-classification/README.md:108-118`

---

## 2. Generative LFMs vs. Bidirectional Encoders

Understanding the operational differences between generative LFM architectures and LFM2.5-Encoder models is critical for selecting the appropriate model for an application:

* **Generative LFMs (Autoregressive):** Use causal masking where token $t$ can only attend to tokens $1 \dots t-1$. They are optimized for text generation, conversational chat, tool-calling loops, and next-token prediction via decoding algorithms.
* **LFM2.5-Encoder (Bidirectional):** Uses unmasked self-attention across the full input sequence. Pretrained via Masked Language Modeling (MLM), the encoder backbone generates contextualized token embeddings. For classification tasks, the masked-token prediction head is dropped, and token representations are pooled and fed into task-specific linear heads [examples/lfm-encoder-classification/README.md:32-36]().

Sources: `examples/lfm-encoder-classification/README.md:32-36`

---

## 3. End-to-End Data Flow and Pipeline

The following diagram bridges natural language inputs to the underlying code entities in the `lfm-encoder-classification` example pipeline, showing how documents flow through tokenization, bidirectional encoder layers, mean pooling, and classification heads.

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["RawDocumentString\n(e.g., support tickets or legal text)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B["load_splits()\n(dataset.py / datasets library)"] --> C["Tokenizer\n(transformers.AutoTokenizer)"]
        C --> D["AutoModel.from_pretrained()\n(LFM2.5-Encoder Backbone)"]
        D --> E["MeanPooling Operation\n(Contextual Token Representations)"]
        E --> F["LinearClassificationHead\n(nn.Linear per label)"]
        F --> G["compute_metrics()\n(Binary Cross-Entropy & AP)"]
    end

    A --> B
```

Sources: `examples/lfm-encoder-classification/README.md:25-30`, `examples/lfm-encoder-classification/train.py:79-109`, `examples/lfm-encoder-classification/train.py:147-182`

---

## 4. Fine-Tuning Pipeline Implementation (`train.py`)

The fine-tuning architecture for multi-label text classification is encapsulated in `train.py` [examples/lfm-encoder-classification/train.py:1-5](). The implementation relies on Hugging Face `transformers.Trainer`, `torch.nn`, and `scikit-learn` metrics [examples/lfm-encoder-classification/train.py:20-36]().

### Core Functions and Modules

* **Configuration Management (`load_config`)**: Parses YAML configuration files, verifying mandatory sections (`model`, `dataset`, `training`) and validating label uniqueness [examples/lfm-encoder-classification/train.py:51-65]().
* **Dataset Splitting (`load_splits`)**: Supports both local JSONL files and Hugging Face datasets (such as `coastalcph/lex_glue`) [examples/lfm-encoder-classification/train.py:79-99]().
* **Target Multi-Hot Encoding (`multi_hot`)**: Normalizes label strings or integer `ClassLabel` metadata into multi-hot floating-point vectors [examples/lfm-encoder-classification/train.py:111-138]().
* **Evaluation Metrics (`compute_metrics`)**: Computes micro/macro precision, recall, F1, exact match accuracy, hamming loss, micro average precision, and per-label average precision scores [examples/lfm-encoder-classification/train.py:147-182]().

The following diagram maps the execution control flow of the fine-tuning script to specific Python functions:

```mermaid
flowchart LR
    Config["load_config()\nconfig.yaml"] --> Splits["load_splits()\nTrain/Val/Test Splits"]
    Splits --> Tokenize["Tokenizer & multi_hot()\nTarget Vectors"]
    Tokenize --> ModelInit["AutoModel\nBackbone Initialization"]
    ModelInit --> Train["Trainer.train()\nBinary Cross-Entropy"]
    Train --> Eval["compute_metrics()\nValidation AP & Threshold Tuning"]
```

Sources: `examples/lfm-encoder-classification/train.py:51-182`

---

## 5. Inference and Classification Execution (`predict.py`)

Once fine-tuned, the encoder model processes new documents in a single forward pass without autoregressive generation overhead [examples/lfm-encoder-classification/README.md:34-36](). 

1. **Document Loading & Preprocessing:** Text input is tokenized up to the model's maximum length (`max_length: 512` or up to `8192`) [examples/lfm-encoder-classification/README.md:101-102]().
2. **Forward Pass:** The encoder outputs contextual representations which are mean-pooled across the sequence dimension [examples/lfm-encoder-classification/README.md:32-35]().
3. **Threshold Application:** Logits are converted to probabilities using the sigmoid function, and labels are filtered according to tuned decision thresholds (global or per-label) established during validation [examples/lfm-encoder-classification/README.md:177-180]().

Sources: `examples/lfm-encoder-classification/README.md:32-43`, `examples/lfm-encoder-classification/train.py:159-161`

---

# Page: Deployment Frameworks

# Deployment Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/audio-transcription-cli/README.md](examples/audio-transcription-cli/README.md)
- [examples/audio-transcription-cli/examples.sh](examples/audio-transcription-cli/examples.sh)
- [examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py](examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/config.py](examples/audio-transcription-cli/src/audio_transcription_cli/config.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py](examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py)
- [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb](finetuning/notebooks/grpo_with_trl_ifstruct.ipynb)

</details>



## Purpose and Scope

This document provides an overview of the three primary deployment frameworks used to run LFM models across different platforms: **llama.cpp** for local and server deployment, **LEAP SDK** for mobile devices, and **WebGPU with ONNX Runtime** for browser-based inference. Each framework is optimized for specific deployment targets and uses different model formats and runtime architectures.

For detailed implementation guides, see:
- [llama.cpp Local Inference](#4.1) — Guide to using llama.cpp and llama-server for local AI inference, including GGUF format, quantization options, and API usage.
- [LEAP Edge SDK](#4.2) — Comprehensive guide to LEAP SDK for deploying LFM models on mobile devices (Android and iOS).
- [WebGPU Browser Deployment](#4.3) — Guide to running LFM models entirely in-browser using WebGPU, ONNX Runtime, and Transformers.js.

Sources: [README.md:1-147]()

## Deployment Stack Architecture

The repository implements three parallel deployment pipelines, each tailored to specific platform requirements and code-level abstractions:

```mermaid
graph TB
    subgraph "Model Sources"
        HF["HuggingFace Hub<br/>huggingface.co/LiquidAI"]
    end
    
    subgraph "Model Formats"
        GGUF["GGUF Files<br/>Quantized weights<br/>Q4_0, Q8_0, etc"]
        BUNDLE["Model Bundles<br/>.bundle format<br/>iOS/Android"]
        ONNX["ONNX Models<br/>WebGPU-optimized<br/>Graph format"]
    end
    
    subgraph "Inference Runtimes"
        LLAMA_CPP["llama-liquid-audio-cli<br/>ModelDownloader<br/>LFM2AudioWrapper"]
        LEAP_RT["LEAP Runtime<br/>LeapSDK framework<br/>Native mobile"]
        ONNX_RT["ONNX Runtime Web<br/>Transformers.js<br/>WebGPU backend"]
    end
    
    subgraph "Application Layer"
        CLI["CLI Tools<br/>invoice-parser<br/>audio-transcription-cli"]
        AGENTS["AI Agents<br/>flight-search-assistant<br/>localcowork<br/>home-assistant"]
        MOBILE["Mobile Apps<br/>LeapChat<br/>Telco Triage<br/>SloganApp"]
        WEB["Browser Apps<br/>audio-webgpu-demo<br/>vl-webgpu-demo<br/>hand-voice-racer"]
    end
    
    HF --> GGUF
    HF --> BUNDLE
    HF --> ONNX
    
    GGUF --> LLAMA_CPP
    BUNDLE --> LEAP_RT
    ONNX --> ONNX_RT
    
    LLAMA_CPP --> CLI
    LLAMA_CPP --> AGENTS
    LEAP_RT --> MOBILE
    ONNX_RT --> WEB
```

Sources: [README.md:1-147](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-83]()

## Model Format and Runtime Mapping

Each deployment framework requires models in specific formats, optimized for the target runtime environment:

| Framework | Model Format | File Extension | Quantization Support | Typical Size Range |
|-----------|--------------|----------------|---------------------|-------------------|
| llama.cpp | GGUF | `.gguf` | Q4_0, Q4_K_M, Q8_0, F16 | 700MB - 8GB |
| LEAP SDK | Model Bundle | `.bundle` | Built-in (Q4) | 500MB - 2GB |
| ONNX Runtime | ONNX Graph | `.onnx` | Q4, INT8 | 600MB - 3GB |

### Format Characteristics

**GGUF (GPT-Generated Unified Format)**
- Memory-mapped file format for fast loading [README.md:32-45]().
- Used for high-performance local inference in CLI and desktop apps like `invoice-parser` [README.md:37-37]().
- Primary format for `llama.cpp` integrations [README.md:38-38]().

**Model Bundle (.bundle)**
- Optimized format for the [LEAP Edge SDK](https://leap.liquid.ai/docs/edge-sdk/overview) [README.md:61-61]().
- Designed for mobile hardware acceleration on iOS and Android [README.md:59-61]().
- Used by the `Telco Triage` reference app and `LeapChat` [README.md:67-84]().

**ONNX (Open Neural Network Exchange)**
- Cross-platform graph representation used via ONNX Runtime Web [README.md:48-48]().
- Enables zero-install, browser-based inference via WebGPU [README.md:48-50]().
- Used for `LFM2.5-Audio-1.5B-ONNX` and vision demos [examples/audio-webgpu-demo/README.md:52-52](), [examples/vl-webgpu-demo/README.md:42-42]().

Sources: [README.md:32-47](), [README.md:48-72](), [README.md:61-61](), [examples/vl-webgpu-demo/README.md:42-45]()

## Framework Overview

### llama.cpp

C++-based inference engine providing the foundation for local AI. It is utilized in two primary modes within this repository, interfacing via `ModelDownloader` [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-83]() and `LFM2AudioWrapper` [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:12-21]():

```mermaid
graph LR
    subgraph "llama.cpp Integration Modes"
        GGUF_FILE["GGUF Model File"]
        
        subgraph "Server Mode"
            LLAMA_SERVER["llama-server<br/>Binary executable<br/>OpenAI-compatible API"]
            HTTP["HTTP Client<br/>requests/httpx"]
        end
        
        subgraph "Library Mode"
            LLAMA_LIB["LFM2AudioWrapper<br/>llama-cpp-python<br/>Direct inference"]
        end
        
        APP_SERVER["Application<br/>invoice-parser<br/>flight-search-assistant<br/>localcowork"]
        APP_LIB["Application<br/>audio-transcription-cli"]
    end
    
    GGUF_FILE --> LLAMA_SERVER
    GGUF_FILE --> LLAMA_LIB
    LLAMA_SERVER --> HTTP
    HTTP --> APP_SERVER
    LLAMA_LIB --> APP_LIB
```

- **Server Mode:** Provides a REST API compatible with OpenAI's format. Used by `invoice-parser` [README.md:37-37]() and `localcowork` [README.md:41-41]().
- **Library Mode:** Direct Python integration via `LFM2AudioWrapper` [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:12-21]() and `llama-cpp-python`. Used by the `audio-transcription-cli` for real-time speech-to-text [README.md:38-38]().

Sources: [README.md:33-43](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-83](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:12-21]()

### LEAP SDK

Mobile-optimized framework for deploying LFM models on Android and iOS. The goal is to make Small Language Model (SLM) deployment as easy as calling a cloud API [README.md:61-61]().

- **Android:** Built with Kotlin, supporting apps like `LeapChat`, `LeapKoogAgent`, and `VLM Example` [README.md:67-73]().
- **iOS:** Built with Swift/SwiftUI, including the advanced `Telco Triage` support assistant [README.md:79-84]().
- **WebAssembly:** Supports browser-based on-device voice assistants via Wasm [README.md:57-57]().

For details, see [LEAP Edge SDK](#4.2).

Sources: [README.md:59-85]()

### WebGPU and ONNX Runtime

Enables zero-install applications running LFM models directly in the browser via WebGPU and ONNX Runtime Web [README.md:48-48]().

- **Privacy:** Data never leaves the device [examples/vl-webgpu-demo/README.md:48-48]().
- **Real-time Performance:** Low latency for video captioning and audio conversation [examples/vl-webgpu-demo/README.md:49-49](), [examples/audio-webgpu-demo/README.md:41-43]().
- **Demos:** Includes `LFM2.5-VL-1.6B` live video captioning and `LFM2.5-Audio-1.5B` for speech/TTS [README.md:53-54]().

For details, see [WebGPU Browser Deployment](#4.3).

Sources: [README.md:48-58](), [examples/vl-webgpu-demo/README.md:40-52]()

## Framework Selection Guide

| Consideration | llama.cpp | LEAP SDK | WebGPU/ONNX |
|--------------|-----------|----------|-------------|
| **Target Platform** | Desktop, Server, CLI | Android, iOS | Modern browsers (Chrome/Edge) |
| **GPU Support** | CUDA, Metal, Vulkan | CoreML, NNAPI | WebGPU |
| **Model Format** | GGUF | .bundle | ONNX |
| **Primary Language** | Python / C++ | Kotlin / Swift | JavaScript / TypeScript |
| **Connectivity** | Full Offline | Full Offline | Offline after cache |

### Decision Tree

```mermaid
graph TD
    START["Select Deployment<br/>Framework"]
    
    PLATFORM{"Target<br/>Platform?"}
    MOBILE{"Mobile App?"}
    SERVER{"Desktop/CLI<br/>or Server?"}
    BROWSER{"Web Browser?"}
    
    LLAMA["llama-liquid-audio-cli"]
    LEAP["LeapSDK"]
    WEBGPU["ONNX Runtime Web"]
    
    START --> PLATFORM
    PLATFORM -->|"Mobile"| MOBILE
    PLATFORM -->|"Desktop/Server"| SERVER
    PLATFORM -->|"Web Browser"| BROWSER
    
    MOBILE --> LEAP
    SERVER --> LLAMA
    BROWSER --> WEBGPU
```

Sources: [README.md:31-85](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:18-23]()

## Performance and Latency

Runtime performance is influenced by quantization and hardware acceleration:
- **llama.cpp:** Leverages Metal on Mac and CUDA on NVIDIA for high-throughput inference [README.md:43-44]().
- **LEAP SDK:** Optimized for mobile NPU/GPU, enabling real-time streaming on edge devices [README.md:61-61]().
- **WebGPU:** Uses browser-native GPU access, avoiding network round-trips for real-time video/audio processing [examples/vl-webgpu-demo/README.md:49-49]().

Sources: [README.md:43-44](), [README.md:61-61](), [examples/vl-webgpu-demo/README.md:46-52]()

---

# Page: llama.cpp Local Inference

# llama.cpp Local Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/audio-car-cockpit/Makefile](examples/audio-car-cockpit/Makefile)
- [examples/audio-car-cockpit/README.md](examples/audio-car-cockpit/README.md)
- [examples/audio-car-cockpit/hf_download.py](examples/audio-car-cockpit/hf_download.py)
- [examples/audio-car-cockpit/src/llamacpp_inference.py](examples/audio-car-cockpit/src/llamacpp_inference.py)
- [examples/flight-search-assistant/README.md](examples/flight-search-assistant/README.md)
- [examples/invoice-parser/CLAUDE.md](examples/invoice-parser/CLAUDE.md)
- [examples/invoice-parser/Makefile](examples/invoice-parser/Makefile)
- [examples/invoice-parser/PLAN.md](examples/invoice-parser/PLAN.md)
- [examples/invoice-parser/media/diagram.jpg](examples/invoice-parser/media/diagram.jpg)
- [examples/invoice-parser/pyproject.toml](examples/invoice-parser/pyproject.toml)
- [examples/invoice-parser/src/invoice_parser/invoice_file_handler.py](examples/invoice-parser/src/invoice_parser/invoice_file_handler.py)
- [examples/invoice-parser/src/invoice_parser/invoice_processor.py](examples/invoice-parser/src/invoice_parser/invoice_processor.py)
- [examples/invoice-parser/src/invoice_parser/llama_server.py](examples/invoice-parser/src/invoice_parser/llama_server.py)
- [examples/invoice-parser/src/invoice_parser/main.py](examples/invoice-parser/src/invoice_parser/main.py)
- [examples/invoice-parser/uv.lock](examples/invoice-parser/uv.lock)

</details>



## Purpose and Scope

This page documents how to deploy and run LFM models locally using `llama.cpp` and `llama-server`, high-performance C++ inference engines. It covers the GGUF model format, quantization options, automated downloader helpers, and the primary integration patterns implemented across the cookbook examples—such as managed subprocess server orchestration (`llama-server`), direct python bindings (`llama-cpp-python`), and specialized audio runners (`llama-liquid-audio-server`).

Sources: [examples/audio-car-cockpit/src/llamacpp_inference.py:57-83](), [examples/invoice-parser/src/invoice_parser/invoice_processor.py:19-29]()

---

## Architecture Overview

The codebase demonstrates three main execution paths for local inference:
1. **Managed Subprocess Server (`llama-server`)**: Spawns an HTTP server providing an OpenAI-compatible API, used extensively for Vision-Language Models (VLM) and tool-calling runtimes.
2. **In-Process Bindings (`llama-cpp-python`)**: Loads models directly into Python process memory for lightweight CLI tools.
3. **Specialized Audio Runners (`llama-liquid-audio-server`)**: Custom builds or pre-compiled runners to handle multi-modal audio and text simultaneously.

### System Mapping: Application to Code Entities

The following diagram bridges the high-level application space to the concrete code entities, helper functions, and runtime binaries responsible for local inference execution.

```mermaid
graph TD
    subgraph "Natural Language & Application Space"
        INV["Invoice Parser Tool"]
        CPT["Audio Car Cockpit Simulation"]
        FLT["Flight Search & Summarization"]
    end

    subgraph "Code Entity Space"
        IP["InvoiceProcessor"]
        TCR["ToolCallingRuntime"]
        SER["spawn_embedding_runtime"]
        LCS["llama_server.py"]
    end

    subgraph "Inference Runtimes"
        LS["llama-server binary"]
        LAS["llama-liquid-audio-server"]
    end

    INV --> IP
    CPT --> TCR
    TCR --> SER
    IP --> LCS
    SER --> LS
    LCS --> LS
    CPT --> LAS
```

Sources: [examples/audio-car-cockpit/src/llamacpp_inference.py:57-124](), [examples/invoice-parser/src/invoice_parser/invoice_processor.py:19-29](), [examples/invoice-parser/src/invoice_parser/llama_server.py:21-26]()

---

## Pattern 1: llama-server (Subprocess API)

Many examples use `llama-server` as a managed subprocess. This pattern isolates the C++ execution engine while exposing an OpenAI-compatible HTTP interface that Python scripts can query via standard libraries like `httpx` or `openai`.

### Server Spawning and Health Checks
In the car cockpit and invoice parser applications, servers are programmatically launched via `subprocess.Popen` with specific flags for context windows, memory locking (`--mlock`), GPU offloading (`--n-gpu-layers`), and special tokens (`--special`) [examples/audio-car-cockpit/src/llamacpp_inference.py:66-83](). A health-check loop polls the `/health` endpoint until the server is responsive [examples/audio-car-cockpit/src/llamacpp_inference.py:92-112]().

### Vision and Tool Runtime Interaction
The `ToolCallingRuntime` class applies message templates, executes completions with zero temperature, and handles tool schemas [examples/audio-car-cockpit/src/llamacpp_inference.py:151-207](). Similarly, `InvoiceProcessor` transmits base64-encoded image payloads alongside structured JSON schemas [examples/invoice-parser/src/invoice_parser/invoice_processor.py:39-81]().

```mermaid
sequenceDiagram
    participant App as ToolCallingRuntime / InvoiceProcessor
    participant Srv as llama-server
    participant Model as GGUF Model Runtime

    App->>Srv: POST /v1/chat/completions (Prompt / Image / Schema)
    Srv->>Model: Execute token generation / Vision processing
    Model-->>Srv: Return raw tokens / JSON payload
    Srv-->>App: HTTP 200 Response
    App->>App: Parse / Validate structured response
```

Sources: [examples/audio-car-cockpit/src/llamacpp_inference.py:57-207](), [examples/invoice-parser/src/invoice_parser/invoice_processor.py:30-89]()

---

## Pattern 2: Direct Python Bindings

For simpler text-processing CLI tools, the codebase utilizes `llama-cpp-python` to interact with model weights directly in-process via C-types bindings, omitting the overhead of an HTTP server wrapper.

### Implementation Details
Models are initialized via the `Llama` class binding, passing configuration options such as thread counts, context window sizes, and weight paths [examples/meeting-summarization/summarize.py:55-60]().

### KV Cache Management
To avoid state leakage between independent inference tasks (such as batch summarization), scripts explicitly invoke cleanup methods like `model.reset()` before initiating new completion streams [examples/meeting-summarization/summarize.py:120-121]().

Sources: [examples/meeting-summarization/summarize.py:21-62](), [examples/meeting-summarization/summarize.py:120-155]()

---

## Audio Model Support and Runners

Processing multi-modal models like `LFM2.5-Audio` requires specialized `llama.cpp` builds (such as `llama-liquid-audio-server`) capable of handling interleaved audio tokens, text prompts, and speech-to-text (ASR) pipelines.

### Build Configuration and Fallbacks
The build systems (e.g., in `examples/audio-car-cockpit/Makefile`) inspect the host environment for ROCm support to compile HIP GPU-accelerated binaries from PR branches, or download pre-compiled CPU runners when ROCm is absent [examples/audio-car-cockpit/Makefile:100-141]().

Sources: [examples/audio-car-cockpit/Makefile:1-164]()

---

## GGUF Format and Quantization

LFM models are distributed in the **GGUF** format, allowing for efficient quantization that minimizes memory usage while preserving generation accuracy.

| Quantization | Bits | Description | Usage Example |
|--------------|------|-------------|----------------|
| **Q8_0** | 8-bit | High precision, minimal perplexity loss | Invoice Parser VLM [examples/invoice-parser/Makefile:4]() |
| **Q4_0** | 4-bit | Aggressive compression for memory-constrained environments | Text summarization and tool agents [examples/meeting-summarization/summarize.py:181]() |

### Automated Model Acquisition & WSL2 Networking Workarounds
When downloading models from Hugging Face, helper scripts such as `hf_download.py` patch Python's socket module to force IPv4 resolution [examples/audio-car-cockpit/hf_download.py:14-21](). This prevents silent hanging issues common in WSL2 environments where IPv6 routing fails [examples/audio-car-cockpit/hf_download.py:1-13]().

Sources: [examples/audio-car-cockpit/hf_download.py:1-35](), [examples/invoice-parser/Makefile:1-10]()

---

## Performance Tuning and Configuration

To achieve real-time response rates on local hardware, several performance knobs are tuned across runtime wrappers:

1. **Thread Allocation (`n_threads`)**: Configured to match physical CPU core counts (typically `4`) to prevent context-switching overhead [examples/audio-car-cockpit/Makefile:37]().
2. **Context Windows (`--ctx-size`)**: Sized adequately for target payloads (e.g., `2048` or `16384` for extended documents) [examples/audio-car-cockpit/src/llamacpp_inference.py:77-78](), [examples/meeting-summarization/summarize.py:57]().
3. **Deterministic Sampling (`temperature=0.0`)**: Enforced during structured extraction, classification, and tool-calling workflows to ensure predictable parsing [examples/audio-car-cockpit/src/llamacpp_inference.py:159-162](), [examples/invoice-parser/src/invoice_parser/invoice_processor.py:73]().
4. **Memory Locking (`--mlock`)**: Prevents the operating system from swapping model weights out of RAM, reducing latency jitter during inference [examples/audio-car-cockpit/src/llamacpp_inference.py:76]().

Sources: [examples/audio-car-cockpit/src/llamacpp_inference.py:66-83](), [examples/invoice-parser/src/invoice_parser/invoice_processor.py:70-81](), [examples/meeting-summarization/summarize.py:55-60]()

---

# Page: LEAP Edge SDK

# LEAP Edge SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/car-maker-identification/README.md](examples/car-maker-identification/README.md)
- [examples/invoice-parser/README.md](examples/invoice-parser/README.md)
- [examples/invoice-parser/invoices/castlewater1.png](examples/invoice-parser/invoices/castlewater1.png)
- [examples/leap-slogan-example-ios/README.md](examples/leap-slogan-example-ios/README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the **LEAP Edge SDK**, Liquid AI's native framework for deploying Liquid Foundation Models (LFMs) on mobile and edge devices. The SDK makes Small Language Model (SLM) deployment as simple as calling a cloud API while running entirely on-device [examples/leap-slogan-example-ios/README.md:7-14]().

As a parent page, this guide outlines the high-level architecture, core entities, and deployment workflows. For detailed implementation instructions, refer to the following child pages:
- **[SDK Architecture and Concepts](#4.2.1)**: Detailed look at the inference engine, model bundle format, and the Conversation API.
- **[Android Development](#4.2.2)**: Implementation guide for Kotlin-based apps, covering `StateFlow` streaming and Jetpack Compose integration.
- **[iOS Development](#4.2.3)**: Implementation guide for Swift/SwiftUI apps, covering `AsyncStream` and Swift Package Manager setup.

Sources: [examples/leap-slogan-example-ios/README.md:7-14]()

## Overview and Core Entities

The LEAP Edge SDK enables high-performance, local inference of LFM2 and LFM2.5 models on Android and iOS. By executing models locally, the SDK ensures data privacy, eliminates network latency, and allows applications to function without an internet connection [examples/leap-slogan-example-ios/README.md:7-14]().

The SDK provides platform-native bindings (Kotlin for Android, Swift for iOS) rather than a cross-platform wrapper, ensuring optimal performance and hardware acceleration.

### Core SDK Entities

| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Inference Engine** | `ModelRunner` | Manages the model lifecycle, memory, and token generation [examples/leap-slogan-example-ios/README.md:148-149](). |
| **Context Manager** | `Conversation` | Tracks multi-turn chat history and manages prompt templates [examples/leap-slogan-example-ios/README.md:190-193](). |
| **Data Unit** | `ChatMessage` | Represents an individual turn (user or assistant) in a conversation [examples/leap-slogan-example-ios/README.md:54](). |
| **Deployment Unit** | `.bundle` | A packaged file containing weights, tokenizer, and config [examples/leap-slogan-example-ios/README.md:107-112](). |

Sources: [examples/leap-slogan-example-ios/README.md:7-14](), [examples/leap-slogan-example-ios/README.md:54](), [examples/leap-slogan-example-ios/README.md:107-112](), [examples/leap-slogan-example-ios/README.md:148-149](), [examples/leap-slogan-example-ios/README.md:190-193]()

## System Architecture

The LEAP Edge SDK bridges raw model weights and high-level mobile application logic using a high-performance C++ core runtime exposed through native platform layers.

### Architecture: From Natural Language to Code Entities

This diagram maps natural language architectural concepts to the concrete code entities used across the SDK.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLModel["Model Bundle"]
        NLRunner["Inference Engine"]
        NLConv["Chat Context"]
        NLUI["User Interface"]
    end

    subgraph "Code Entity Space"
        Bundle[".bundle file"]
        LeapClass["Leap"]
        Runner["ModelRunner"]
        Conv["Conversation"]
        VM["SloganViewModel"]
        UI["ContentView"]
    end

    NLModel --> Bundle
    NLRunner --> Runner
    NLConv --> Conv
    NLUI --> UI

    Bundle -->|"Leap.load()"| LeapClass
    LeapClass -->|"instantiates"| Runner
    Runner -->|"managed by"| Conv
    Conv -->|"stream events"| VM
    VM -->|"renders"| UI
```

Sources: [examples/leap-slogan-example-ios/README.md:26-43](), [examples/leap-slogan-example-ios/README.md:166-203]()

## Model Bundles and Compatibility

The SDK utilizes a proprietary `.bundle` format optimized for mobile hardware. Bundles can be acquired from the Leap Model Library and embedded directly into mobile targets [examples/leap-slogan-example-ios/README.md:105-113]().

### Supported Model Families

| Family | Variants | Use Case |
| :--- | :--- | :--- |
| **LFM2 / LFM2.5** | 350M, 1.2B | General text generation and reasoning [examples/leap-slogan-example-ios/README.md:110](). |
| **LFM2-VL** | 450M, 1.6B, 3B | Visual language tasks (OCR, image classification) [examples/car-maker-identification/README.md:159](), [examples/invoice-parser/README.md:35](). |
| **LFM2-Audio** | 1.5B | Speech-to-text (ASR), TTS, and audio conversation [examples/audio-transcription-cli/README.md:7-9](). |

Sources: [examples/leap-slogan-example-ios/README.md:110](), [examples/invoice-parser/README.md:35](), [examples/audio-transcription-cli/README.md:7-9](), [examples/car-maker-identification/README.md:159]()

## Native Implementation Patterns

The SDK leverages platform-specific asynchronous primitives to stream responses without blocking the main UI thread.

### Streaming Generation: Natural Language to Code Events

This diagram illustrates how streaming text generation maps conceptual token progression to asynchronous code events.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NLGen["Token Generation"]
        NLStream["Real-time UI Update"]
    end

    subgraph "Code Entity Space"
        Gen["Conversation.generateResponse()"]
        Chunk[".chunk(String)"]
        Reasoning[".reasoningChunk(String)"]
        Complete[".complete"]
        Display["SwiftUI View Layer"]
    end

    NLGen --> Gen
    NLStream --> Display

    Gen --> Chunk
    Gen --> Reasoning
    Gen --> Complete

    Chunk -->|"updates text"| Display
    Complete -->|"unlocks input"| Display
```

Sources: [examples/leap-slogan-example-ios/README.md:45-68](), [examples/leap-slogan-example-ios/README.md:238-271]()

## Example Applications and Integration

The cookbook features several mobile reference apps demonstrating LEAP SDK usage. For implementation details, see [Android Development](#4.2.2) and [iOS Development](#4.2.3).

### Mobile App Catalog

| Platform | Example App | Key Code Integration |
| :--- | :--- | :--- |
| **iOS** | `LeapSloganExample` | Minimal integration using SwiftUI and `ModelRunner` [examples/leap-slogan-example-ios/README.md:26-43](). |
| **iOS** | `Telco Triage` | Edge-first support with classifier heads and local RAG. |
| **Cross** | `VLM Invoice Parser` | Extracting structured output from images using LFM2.5-VL [examples/invoice-parser/README.md:35](). |
| **Cross** | `Audio Transcription` | Real-time ASR using LFM2-Audio-1.5B [examples/audio-transcription-cli/README.md:7-9](). |

Sources: [examples/leap-slogan-example-ios/README.md:1-22](), [examples/invoice-parser/README.md:31-35](), [examples/audio-transcription-cli/README.md:1-9]()

---

# Page: SDK Architecture and Concepts

# SDK Architecture and Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/car-maker-identification/README.md](examples/car-maker-identification/README.md)
- [examples/invoice-parser/README.md](examples/invoice-parser/README.md)
- [examples/invoice-parser/invoices/castlewater1.png](examples/invoice-parser/invoices/castlewater1.png)
- [examples/leap-slogan-example-ios/README.md](examples/leap-slogan-example-ios/README.md)

</details>



## Purpose and Scope

This page documents the architecture and core concepts of the LEAP Edge SDK, which enables deployment of LFM models on mobile devices (Android and iOS). The SDK provides native Swift and Kotlin APIs for loading models, managing conversations, and generating streaming responses entirely on-device.

For platform-specific implementation details, see:
- Android development patterns and examples: [Android Development](#4.2.2)
- iOS development patterns and examples: [iOS Development](#4.2.3)

For alternative deployment frameworks, see:
- Local/server deployment with llama.cpp: [llama.cpp Local Inference](#4.1)
- Browser deployment with WebGPU: [WebGPU Browser Deployment](#4.3)

---

## Three-Layer Architecture

The LEAP SDK follows a clean separation of concerns, organizing mobile applications into three distinct layers. This structure ensures that the UI remains responsive while the heavy lifting of AI inference happens in dedicated components.

**Mobile Application Architecture**
```mermaid
graph TB
    subgraph "Layer 1: UI Layer"
        A["SwiftUI Views (iOS)<br/>Jetpack Compose (Android)"]
        B["User Input Handling"]
        C["Display State"]
    end
    
    subgraph "Layer 2: ViewModel Layer"
        D["@Observable SloganViewModel (iOS)<br/>StateFlow ViewModel (Android)"]
        E["Business Logic"]
        F["State Management"]
    end
    
    subgraph "Layer 3: SDK Layer"
        G["ModelRunner"]
        H["Conversation"]
        I["ChatMessage"]
        J["Response Stream"]
    end
    
    A --> D
    B --> D
    D --> C
    
    D --> G
    D --> H
    G --> H
    H --> I
    H --> J
    J --> D
    D --> A
```

**Sources:** [examples/leap-slogan-example-ios/README.md:26-43]()

### Layer 1: UI Layer
Platform-specific declarative UI frameworks render the interface and capture user input. On iOS, this is SwiftUI; on Android, Jetpack Compose. This layer observes state from the ViewModel and triggers actions.

### Layer 2: ViewModel Layer
Contains business logic and manages application state. Uses platform observation patterns (`@Observable` on iOS, `StateFlow` on Android) to provide reactive state updates to the UI. The ViewModel interacts with the SDK layer but shields the UI from SDK implementation details.

**Code Reference:** [examples/leap-slogan-example-ios/README.md:139-156]()

### Layer 3: SDK Layer
Core LEAP SDK components handle model lifecycle, conversation management, and inference. This layer is pure Swift (iOS) or Kotlin (Android) and provides a simple API surface for the ViewModel to consume.

---

## Model Bundle Format

LEAP SDK uses **model bundles** (`.bundle` files) as the distribution format for LFM models. These bundles are self-contained packages that include the model weights, configuration, and metadata required for edge inference.

**Model Bundle Composition**
```mermaid
graph LR
    A["Model Bundle (.bundle)"] --> B["Model Weights<br/>(quantized GGUF/Internal)"]
    A --> C["Configuration<br/>(context length, vocab)"]
    A --> D["Tokenizer"]
    A --> E["Runtime Metadata"]
```

**Sources:** [examples/leap-slogan-example-ios/README.md:107-123](), [examples/invoice-parser/README.md:109-114]()

### Bundle Distribution
Model bundles are distributed through the [Leap Model Library](https://leap.liquid.ai/models) and embedded directly into the application package at build time. Common bundle sizes and modalities:

| Model | Size | Typical Use Case |
|-------|------|------------------|
| LFM2-350M | ~500MB | Mobile chat, simple generation |
| LFM2.5-1.2B | ~1.2GB | Advanced reasoning, tool calling |
| LFM2.5-Audio-1.5B | ~1.5GB | Speech recognition and synthesis |
| LFM2.5-VL-1.6B | ~1.8GB | Vision-language tasks (OCR, etc) |

**Sources:** [examples/leap-slogan-example-ios/README.md:109-111](), [examples/invoice-parser/README.md:35-35](), [examples/audio-transcription-cli/README.md:1-9]()

### Loading Process

The SDK provides platform-specific APIs for loading bundles. On iOS, this is handled via the `Leap.load(url:)` static method.

**iOS Loading Flow**
```mermaid
sequenceDiagram
    participant App as "Application"
    participant Bundle as "Bundle.main"
    participant Leap as "Leap.load()"
    participant Runner as "ModelRunner"
    
    App->>Bundle: url(forResource:withExtension:)
    Bundle-->>App: URL to .bundle
    App->>Leap: load(url: bundleURL)
    Note over Leap: Load model weights<br/>Initialize tokenizer<br/>Allocate memory
    Leap-->>Runner: ModelRunner instance
    App->>Runner: Ready for inference
```

**Code Reference:** [examples/leap-slogan-example-ios/README.md:175-203]()

The loading process is asynchronous (typically 1-5 seconds) and should be performed once during app initialization. The returned `ModelRunner` object is then reused for all subsequent generations.

**Sources:** [examples/leap-slogan-example-ios/README.md:165-212]()

---

## Core SDK Components

### ModelRunner

`ModelRunner` is the primary interface to the loaded model. It encapsulates model weights, tokenizer, and inference engine. Applications typically create one `ModelRunner` instance per loaded model and reuse it throughout the app lifecycle.

**Key Responsibilities:**
- Model weight management
- Tokenization and detokenization
- Inference execution
- Memory management

**iOS API:**
```swift
let modelRunner = try await Leap.load(url: bundleURL)
```

**Sources:** [examples/leap-slogan-example-ios/README.md:186-193]()

### Conversation

`Conversation` manages the dialogue context and generation state. Each conversation maintains its own message history, allowing multiple independent conversations with the same model.

**Key Responsibilities:**
- Message history tracking
- Context window management
- Streaming response generation
- Token usage accounting

**iOS API:**
```swift
let conversation = Conversation(
    modelRunner: modelRunner,
    history: []  // Can pre-populate with prior messages
)
```

**Code Reference:** [examples/leap-slogan-example-ios/README.md:189-193]()

### ChatMessage

`ChatMessage` represents a single message in the conversation. It follows the standard role-content pattern used by most LLM APIs, supporting both text and multi-modal content.

**ChatMessage Structure**
```mermaid
graph TD
    A["ChatMessage"] --> B["role: MessageRole"]
    A --> C["content: [ContentItem]"]
    
    B --> D["user"]
    B --> E["assistant"]
    B --> F["system"]
    
    C --> G["text(String)"]
    C --> H["image(Data)"]
```

**iOS API:**
```swift
let userMessage = ChatMessage(
    role: .user,
    content: [.text("Generate a slogan for a coffee shop")]
)
```

**Code Reference:** [examples/leap-slogan-example-ios/README.md:238-242]()

**Sources:** [examples/leap-slogan-example-ios/README.md:217-271]()

---

## Conversation API

### Message Roles

The SDK supports three message roles:

| Role | Purpose | Usage |
|------|---------|-------|
| `system` | Defines model behavior and constraints | Set once at conversation start |
| `user` | User input and queries | Each user turn in dialogue |
| `assistant` | Model-generated responses | Added automatically by SDK |

### Content Types

Messages can contain multiple content items, enabling multi-modal interactions. This is particularly relevant for Vision Language Models (VLM) like LFM2.5-VL-1.6B used in tasks such as invoice parsing.

**Content Item Types**
```mermaid
graph LR
    A["ContentItem"] --> B["text(String)<br/>Plain text content"]
    A --> C["image(Data)<br/>Image data for VLM"]
```

**iOS Example:**
```swift
// Multi-modal message (VLM)
ChatMessage(role: .user, content: [
    .text("Extract payment details from this invoice:"),
    .image(invoiceImageData)
])
```

**Sources:** [examples/leap-slogan-example-ios/README.md:238-242](), [examples/invoice-parser/README.md:35-35](), [examples/car-maker-identification/README.md:1-5]()

---

## Streaming Generation

The LEAP SDK provides real-time token streaming, enabling responsive UIs that display text as it's generated rather than waiting for completion.

### Stream Response Types

The generation stream emits events that allow the application to handle incremental text, reasoning processes, and final completion stats.

**Generation Event Flow**
```mermaid
graph TD
    A["generateResponse()"] --> B["AsyncStream/Flow<Response>"]
    
    B --> C["chunk(text: String)<br/>Incremental text token"]
    B --> D["reasoningChunk(reasoning: String)<br/>Model's thinking process"]
    B --> E["complete(usage, stats)<br/>Generation finished"]
    
    C --> F["Append to UI string"]
    D --> G["Display reasoning block"]
    E --> H["Finalize UI state"]
```

**Sources:** [examples/leap-slogan-example-ios/README.md:244-271]()

### Event Types

**1. `.chunk(text: String)`**
- Emitted for each generated text fragment.
- Append directly to display text for real-time feedback.

**2. `.reasoningChunk(reasoning: String)`**
- Emitted by "Thinking" models (e.g., LFM2.5-Thinking).
- Contains the model's internal chain-of-thought.

**3. `.complete(usage: TokenUsage, info: CompleteInfo)`**
- Final event signaling generation end.
- Contains token count statistics and performance metrics (tokens/second).

**Code Reference:** [examples/leap-slogan-example-ios/README.md:248-271]()

### iOS Streaming Pattern

```swift
@MainActor
func generateSlogan(for businessType: String) async {
    let stream = conversation.generateResponse(message: userMessage)
    
    for await response in stream {
        switch response {
        case .chunk(let text):
            generatedSlogan += text  // Update UI incrementally
            
        case .complete(let usage, let info):
            print("Speed: \(info.stats?.tokenPerSecond ?? 0) t/s")
            isGenerating = false
        default: break
        }
    }
}
```

**Code Reference:** [examples/leap-slogan-example-ios/README.md:217-271]()

---

## Generation Flow

The complete generation flow from user input to displayed output:

**End-to-End Inference Sequence**
```mermaid
sequenceDiagram
    participant UI as "SwiftUI View"
    participant VM as "SloganViewModel"
    participant Conv as "Conversation"
    participant Runner as "ModelRunner"
    
    UI->>VM: User taps Generate
    VM->>VM: Create ChatMessage
    VM->>Conv: generateResponse(message)
    
    Conv->>Runner: Start inference
    
    loop Token Generation
        Runner-->>Conv: Token generated
        Conv-->>VM: .chunk(text)
        VM-->>UI: Update display state
    end
    
    Runner-->>Conv: Generation complete
    Conv-->>VM: .complete(usage, stats)
    VM-->>UI: Re-enable inputs
```

**Sources:** [examples/leap-slogan-example-ios/README.md:45-68](), [examples/leap-slogan-example-ios/README.md:217-271]()

---

## Memory and Performance Considerations

### Model Loading Time
- **350M models**: 1-3 seconds on modern devices.
- **1.2B+ models**: 3-8 seconds.
Load models once during app initialization or show a loading screen. Never block the main thread.

### Inference Speed
- **Physical Devices**: 10-50 tokens/second (depending on model size and NPU/GPU capabilities).
- **Simulators**: Significantly slower (often <2 tokens/second).

### Memory Requirements
Models require 2-3x their bundle size in RAM during active inference.
- **350M models**: ~1.5GB RAM
- **1.2B models**: ~3.5GB RAM  

**Code Reference:** [examples/leap-slogan-example-ios/README.md:207-212](), [examples/leap-slogan-example-ios/README.md:78-79]()

**Sources:** [examples/leap-slogan-example-ios/README.md:489-520]()

---

## Key Design Principles

The LEAP SDK architecture embodies several core principles:

1. **Local-First Inference**: All processing happens on-device. No network calls, no API keys, no cloud dependencies.
2. **Native Platform Integration**: Swift-first APIs on iOS, Kotlin-first on Android. No cross-platform abstraction layers like React Native or Flutter are required for core functionality.
3. **Streaming by Default**: All generation is streaming, providing responsive UIs.
4. **Multi-modal Support**: Unified API for text, vision (VL), and audio models.

**Sources:** [examples/leap-slogan-example-ios/README.md:1-68](), [examples/invoice-parser/README.md:9-13](), [examples/audio-transcription-cli/README.md:60-64]()

---

# Page: Android Development

# Android Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/audio-transcription-cli/README.md](examples/audio-transcription-cli/README.md)
- [examples/audio-transcription-cli/examples.sh](examples/audio-transcription-cli/examples.sh)
- [examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py](examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/config.py](examples/audio-transcription-cli/src/audio_transcription_cli/config.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py](examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py)
- [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb](finetuning/notebooks/grpo_with_trl_ifstruct.ipynb)

</details>



## Purpose and Scope

This document provides comprehensive guidance for Android developers building applications with the LEAP Edge SDK using Kotlin. It covers the Android SDK API, integration patterns, and detailed analysis of the Android example applications that demonstrate different use cases and implementation approaches, including text generation, vision-language tasks, and audio integration.

For general LEAP SDK architecture and cross-platform concepts, see section 4.2.1. For iOS-specific development, see section 4.2.3.

Sources: [README.md:59-62](), [README.md:63-73]()

---

## Android SDK Overview

The LEAP Edge SDK for Android provides native Kotlin APIs for running LFM2 and LFM2.5 models on Android devices. The SDK enables on-device inference with low latency, offline operation, and privacy preservation.

### Key Capabilities

| Capability | Description |
|------------|-------------|
| **Model Loading** | Load LFM2 text, LFM2-VL vision-language, and LFM2.5-Audio models |
| **Text Generation** | Single-turn and multi-turn conversation generation |
| **Streaming Output** | Real-time token streaming for responsive UX |
| **Structured Output** | Generate JSON, XML, and YAML responses |
| **Multimodal Tasks** | Image understanding with VLM and speech-to-text/conversation with Audio models |
| **Memory Management** | Efficient on-device resource utilization for mobile hardware |

Sources: [README.md:61-62](), [README.md:65-73]()

---

## SDK Architecture

The Android SDK follows a layered architecture that separates model inference from application logic. The following diagram bridges the logical "Natural Language Space" of user features to the "Code Entity Space" of the SDK.

### System-to-Code Mapping

```mermaid
graph TB
    subgraph "ApplicationLayer [Code Entity Space]"
        UI["Jetpack Compose UI Components"]
        ViewModel["ViewModel State Management"]
        Repository["Repository Data Orchestration"]
    end
    
    subgraph "LEAPSDKLayer [System Names]"
        API["LeapSDK API Interface"]
        ModelLoader["ModelBundle Loader"]
        Inference["Inference Engine"]
        Memory["Resource Manager"]
    end
    
    subgraph "DeviceLayer"
        Storage["Local Storage bundle files"]
        Hardware["Mobile Hardware CPU GPU NPU"]
    end
    
    UI --> ViewModel
    ViewModel --> Repository
    Repository --> API
    API --> ModelLoader
    API --> Inference
    Inference --> Memory
    
    ModelLoader --> Storage
    Inference --> Hardware
    Memory --> Hardware
```

Sources: [README.md:61-62](), [README.md:67-73]()

---

## Example Applications Architecture

The repository provides several specialized Android examples demonstrating different implementation patterns and model families.

| Name | Model Type | Core Code Entities | Key Feature |
|------|------------|-------------------|-------------|
| **LeapChat** | Text | `ChatViewModel`, `LeapSDK` | Multi-turn streaming chat |
| **Voice Assistant** | Audio | `AudioInference`, `LFM2.5-Audio-1.5B` | On-device voice conversation |
| **VLM Example** | Vision | `VLMProcessor`, `LFM2-VL` | Image understanding & Q&A |
| **Recipe Generator** | Text | `StructuredOutput`, `JSONParser` | Schema-based JSON generation |
| **ShareAI** | Text | `IntentHandler`, `Summarizer` | Web content summarization via Share Intent |
| **SloganApp** | Text | `AndroidViews`, `SingleTurn` | Simple marketing text generation |
| **LeapKoogAgent** | Agent | `Koog Framework`, `LeapSDK` | AI agent functionality integration |

Sources: [README.md:67-73]()

---

## Detailed Example Analysis

### 1. LeapChat (Conversational AI)
Demonstrates multi-turn conversation implementation with chat history management and real-time streaming using `ChatViewModel` and `LeapSDK`.

Sources: [README.md:67]()

### 2. Voice Assistant (Audio Integration)
Demonstrates the use of `LFM2.5-Audio-1.5B` for on-device speech-to-text and conversation.

### Voice Assistant Data Flow Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserSpeech["User Voice Input"]
        AISpeech["AI Voice Response"]
    end

    subgraph "CodeEntitySpace"
        AudioRecord["AudioRecord Recording"]
        LeapAudio["LeapSDK Audio API"]
        AudioModel["LFM2.5-Audio-1.5B Model"]
        AudioTrack["AudioTrack Playback"]
    end

    UserSpeech --> AudioRecord
    AudioRecord --> LeapAudio
    LeapAudio --> AudioModel
    AudioModel --> AudioTrack
    AudioTrack --> AISpeech
```

Sources: [README.md:68](), [examples/audio-transcription-cli/README.md:87-94]()

### 3. VLM Example (Multimodal Vision)
Integrates Visual Language Models (`LFM2-VL`) for processing images with text prompts via `VLMProcessor`.

Sources: [README.md:73]()

### 4. Recipe Generator (Structured Output)
Demonstrates how to force the model to output structured data like JSON using `StructuredOutput` and `JSONParser`.

Sources: [README.md:72]()

---

## Model Selection for Android

Developers should choose models based on device hardware capabilities and memory constraints.

| Model Variant | Best For | Memory Footprint |
|---------------|----------|------------------|
| **LFM2-350M** | Low-end devices, ultra-fast latency | ~500MB - 700MB |
| **LFM2-700M** | Mid-range devices, balanced performance | ~1.4GB |
| **LFM2-1.2B** | High-end devices, complex reasoning | ~2.4GB |
| **LFM2-VL-1.6B** | Vision tasks (OCR, Captioning) | ~3.2GB |
| **LFM2.5-Audio-1.5B** | Voice assistants, transcription | ~3.0GB |

Sources: [README.md:53-54](), [README.md:61-62](), [README.md:68]()

---

## Development Workflow

1. **Environment Setup:** Use a physical Android device for inference performance benchmarking.
2. **SDK Initialization:** Initialize the `LeapSDK` runtime environment.
3. **Model Loading:** Download the `.bundle` artifact and load asynchronously using `Leap.load`.
4. **Inference Loop:** Instantiate a `Conversation` object and stream token events into reactive UI components.
5. **Lifecycle Management:** Release model resources on Activity or Fragment destruction to prevent memory leaks.

Sources: [README.md:61-62](), [README.md:67-73]()

---

# Page: iOS Development

# iOS Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/car-maker-identification/README.md](examples/car-maker-identification/README.md)
- [examples/invoice-parser/README.md](examples/invoice-parser/README.md)
- [examples/invoice-parser/invoices/castlewater1.png](examples/invoice-parser/invoices/castlewater1.png)
- [examples/leap-slogan-example-ios/README.md](examples/leap-slogan-example-ios/README.md)
- [examples/telco-triage-ios/MODELS.md](examples/telco-triage-ios/MODELS.md)
- [examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift](examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift)
- [examples/telco-triage-ios/README.md](examples/telco-triage-ios/README.md)
- [examples/telco-triage-ios/TelcoTriage/App/TelcoTriageApp.swift](examples/telco-triage-ios/TelcoTriage/App/TelcoTriageApp.swift)
- [examples/telco-triage-ios/TelcoTriageTests/ChatViewModelIntegrationTests.swift](examples/telco-triage-ios/TelcoTriageTests/ChatViewModelIntegrationTests.swift)
- [examples/telco-triage-ios/TelcoTriageTests/Fixtures/TestChatHarness.swift](examples/telco-triage-ios/TelcoTriageTests/Fixtures/TestChatHarness.swift)
- [examples/telco-triage-ios/project.yml](examples/telco-triage-ios/project.yml)

</details>



## Purpose and Scope

This page provides a technical guide to building iOS applications with the LEAP Edge SDK using Swift and SwiftUI. It covers Swift Package Manager integration, model loading, the Conversation API, streaming generation patterns, and MVVM architecture for on-device AI inference.

For SDK architecture concepts and model bundle format, see [SDK Architecture and Concepts](#4.2.1). For Android implementation details, see [Android Development](#4.2.2). For deployment strategies across platforms, see [LEAP Edge SDK](#4.2).

**Sources:** [examples/leap-slogan-example-ios/README.md:1-81]()

---

## Swift Package Manager Integration

### Package Dependencies

The LEAP SDK is distributed as a Swift Package from the `leap-ios` repository. Starting with version 0.5.0, both `LeapSDK` and `LeapSDKTypes` packages must be added to the target for proper runtime linking.

**Integration Steps:**

1. Add package dependency: `https://github.com/Liquid4All/leap-ios.git` [examples/leap-slogan-example-ios/README.md:94-97]()
2. Select version 0.6.0 or newer [examples/leap-slogan-example-ios/README.md:98-98]()
3. Add both products to target: [examples/leap-slogan-example-ios/README.md:99-101]()
   - `LeapSDK` - Core inference engine
   - `LeapSDKTypes` - Type definitions and protocol contracts

```mermaid
graph TB
    subgraph "Xcode Project"
        Target["TelcoTriage App Target"]
    end
    
    subgraph "Swift Package Manager"
        Package["leap-ios Package<br/>v0.6.0+"]
        LeapSDK["LeapSDK<br/>Inference Runtime"]
        LeapSDKTypes["LeapSDKTypes<br/>Type System"]
    end
    
    subgraph "Model Resources"
        Bundle["Model .bundle Files<br/>Packaged with App"]
    end
    
    Target --> LeapSDK
    Target --> LeapSDKTypes
    Package --> LeapSDK
    Package --> LeapSDKTypes
    Target --> Bundle
```

**Diagram: Swift Package Dependencies and Model Resources**

**Minimum Requirements:**
- Xcode 15.0+ with Swift 5.9 [examples/leap-slogan-example-ios/README.md:76-76]()
- iOS 15.0+ deployment target [examples/leap-slogan-example-ios/README.md:77-77]()
- Physical device recommended (simulator significantly slower) [examples/leap-slogan-example-ios/README.md:78-79]()

**Sources:** [examples/leap-slogan-example-ios/README.md:89-103]()

---

## Model Bundle Management

### Bundle Structure and Loading

Model bundles are `.bundle` files containing the quantized model weights and configuration metadata. Bundles are added to the Xcode project and packaged with the application binary.

```mermaid
graph LR
    subgraph "Leap Model Library"
        Library["leap.liquid.ai/models"]
    end
    
    subgraph "Xcode Project"
        Bundle["LFM2-350M-8da4w.bundle"]
        Resources["App Bundle Resources"]
    end
    
    subgraph "Runtime"
        BundleMain["Bundle.main"]
        URL["Bundle URL"]
        Leap["Leap.load(url:)"]
        ModelRunner["ModelRunner"]
    end
    
    Library -->|Download| Bundle
    Bundle -->|Add to Target| Resources
    Resources --> BundleMain
    BundleMain -->|url(forResource:withExtension:)| URL
    URL --> Leap
    Leap -->|async load| ModelRunner
```

**Diagram: Model Bundle Loading Pipeline**

### Loading Pattern

The async loading pattern uses `Leap.load(url:)` to initialize a `ModelRunner`:

```swift
// Pattern from examples/leap-slogan-example-ios/README.md:176-187
guard let modelURL = Bundle.main.url(
    forResource: "qwen-0.6b",  // Change to match your bundle name
    withExtension: "bundle"
) else {
    errorMessage = "Model bundle not found in app bundle"
    isModelLoading = false
    return
}

modelRunner = try await Leap.load(url: modelURL)
```

Model loading is I/O and compute intensive (1-5 seconds). Best practice is to load during app initialization with a loading screen, not on-demand during user interaction.

**Sources:** [examples/leap-slogan-example-ios/README.md:105-123](), [examples/leap-slogan-example-ios/README.md:166-214]()

---

## Core API Components

### ModelRunner

`ModelRunner` is the central inference engine. It manages model state, tokenization, and generation. A single `ModelRunner` instance can be reused across multiple `Conversation` objects.

**Lifecycle:**
1. Created via `Leap.load(url:)` - async initialization [examples/leap-slogan-example-ios/README.md:187-187]()
2. Passed to `Conversation` instances [examples/leap-slogan-example-ios/README.md:190-193]()
3. Retained for app lifetime (model loading is expensive) [examples/leap-slogan-example-ios/README.md:213-214]()

### Conversation API

`Conversation` encapsulates a stateful dialogue with the model. It tracks message history and provides the generation interface.

```mermaid
graph TB
    subgraph "ViewModel Layer"
        ViewModel["SloganViewModel<br/>@Observable"]
        State["UI State<br/>isGenerating, generatedSlogan"]
    end
    
    subgraph "LEAP SDK Layer"
        ModelRunner["ModelRunner<br/>Inference Engine"]
        Conversation["Conversation<br/>Stateful Dialogue"]
        ChatMessage["ChatMessage<br/>role + content"]
    end
    
    subgraph "Generation Stream"
        Stream["AsyncStream&lt;GenerationEvent&gt;"]
        Chunk[".chunk(text)"]
        Reasoning[".reasoningChunk(reasoning)"]
        Complete[".complete(usage, info)"]
    end
    
    ViewModel --> ModelRunner
    ViewModel --> Conversation
    Conversation --> ModelRunner
    ViewModel -->|"generateResponse(message:)"| ChatMessage
    ChatMessage --> Conversation
    Conversation -->|stream| Stream
    Stream --> Chunk
    Stream --> Reasoning
    Stream --> Complete
    Chunk -->|append| State
    Complete -->|finalize| State
```

**Diagram: Conversation API Architecture**

### Message Construction

`ChatMessage` represents a single turn in the conversation:

```swift
// Pattern from examples/leap-slogan-example-ios/README.md:238-242
let userMessage = ChatMessage(
    role: .user,
    content: [.text(prompt)]
)
```

Roles: `.system`, `.user`, `.assistant`. Content types: `.text(String)`, image inputs (for vision models).

**Sources:** [examples/leap-slogan-example-ios/README.md:125-155](), [examples/leap-slogan-example-ios/README.md:220-271]()

---

## Streaming Generation

### AsyncStream Response Pattern

The `generateResponse(message:)` method returns an `AsyncStream<GenerationEvent>` that emits three event types:

| Event Type | Description | Frequency |
|------------|-------------|-----------|
| `.chunk(String)` | Text token fragments | Multiple per generation |
| `.reasoningChunk(String)` | Model reasoning output | Optional, model-dependent |
| `.complete(TokenUsage, CompleteInfo)` | Final statistics | Once at end |

```mermaid
sequenceDiagram
    participant UI as "ContentView"
    participant VM as "SloganViewModel"
    participant Conv as "Conversation"
    participant Model as "ModelRunner"
    
    UI->>VM: generateSlogan(businessType)
    VM->>VM: Set isGenerating = true
    VM->>Conv: generateResponse(message)
    Conv->>Model: Start inference
    
    loop Token Generation
        Model-->>Conv: .chunk("Wake")
        Conv-->>VM: .chunk("Wake")
        VM->>VM: generatedSlogan += "Wake"
        VM-->>UI: State update
        
        Model-->>Conv: .chunk(" up")
        Conv-->>VM: .chunk(" up")
        VM->>VM: generatedSlogan += " up"
        VM-->>UI: State update
    end
    
    Model-->>Conv: .complete(usage, stats)
    Conv-->>VM: .complete(usage, stats)
    VM->>VM: Set isGenerating = false
    VM-->>UI: Final state update
```

**Diagram: Streaming Generation Sequence**

### Implementation Pattern

```swift
// Pattern from examples/leap-slogan-example-ios/README.md:244-270
let stream = conversation.generateResponse(message: userMessage)

do {
    for await response in stream {
        switch response {
        case .chunk(let text):
            generatedSlogan += text  // Real-time UI update
            
        case .reasoningChunk(let reasoning):
            print("Reasoning: \(reasoning)")
            
        case .complete(let usage, let completeInfo):
            print("Tokens: \(usage.totalTokens)")
            print("Speed: \(completeInfo.stats?.tokenPerSecond ?? 0) t/s")
            isGenerating = false
        }
    }
} catch {
    errorMessage = "Generation failed: \(error.localizedDescription)"
    isGenerating = false
}
```

The streaming pattern enables progressive rendering where text appears word-by-word, providing immediate user feedback.

**Sources:** [examples/leap-slogan-example-ios/README.md:220-271](), [examples/leap-slogan-example-ios/README.md:44-68]()

---

## Advanced Pattern: Classifier Heads

In complex applications like the Telco Triage reference app, multiple small linear "heads" are used on top of the LFM's hidden state to perform rapid classification tasks without full generative decoding.

### Architecture

The `ClassifierHead` struct [examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift:14-14]() uses `Accelerate.framework` (specifically `cblas_sgemv`) for sub-millisecond matrix-vector multiplication [examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift:9-10](). It loads weights from `.bin` files and metadata from `.json` files [examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift:51-55]().

```mermaid
graph TD
    subgraph "LFMEngine Space"
        Backbone["LFM2.5-350M Base"]
        Hidden["Hidden State Vector<br/>(float32, hiddenDim)"]
        
        subgraph "ClassifierHead Entities"
            W["Weights: classifier_weights.bin"]
            B["Bias: classifier_bias.bin"]
            Meta["Metadata: classifier_meta.json"]
            CH["ClassifierHead.classify(_:)"]
        end
    end
    
    Backbone -->|"Forward Pass"| Hidden
    Hidden --> CH
    W --> CH
    B --> CH
    Meta --> CH
    CH -->|"Result"| Prediction["ClassifierHead.Prediction<br/>(label, confidence)"]
```

**Diagram: Classifier Head Execution Flow**

### Multi-Head Decision Vector

The Telco Triage app uses nine ADR-015 classifier heads (e.g., `support_intent`, `routing_lane`, `required_tool`) in a single forward pass to produce a decision vector [examples/telco-triage-ios/MODELS.md:31-48]().

| Task | Head Output Example | Purpose |
|------|---------------------|---------|
| `chat_mode_routing` | `kb_question`, `tool_action` | Determines the UI branch [examples/telco-triage-ios/TelcoTriage/Resources/chat-mode_classifier_meta.json:8-13]() |
| `tool_selection` | `restart-router`, `run-speed-test` | Selects local agentic actions [examples/telco-triage-ios/TelcoTriage/Resources/tool-selector_classifier_meta.json:8-17]() |
| `kb_entry_selection` | `internet-slow-troubleshoot` | Identifies specific local KB articles [examples/telco-triage-ios/TelcoTriage/Resources/kb-extract_classifier_meta.json:8-43]() |

**Sources:** [examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift:1-165](), [examples/telco-triage-ios/MODELS.md:29-49]()

---

## MVVM Architecture Pattern

### ViewModel Structure

The recommended architecture uses SwiftUI's `@Observable` macro for reactive state management. ViewModels manage model lifecycle, generation state, and error handling.

```mermaid
graph TB
    subgraph "ContentView.swift"
        ContentView["ContentView: View"]
        StateVar["@State viewModel"]
        Body["body: View"]
    end
    
    subgraph "SloganViewModel.swift"
        ViewModel["@Observable<br/>SloganViewModel"]
        Properties["Published Properties<br/>isModelLoading<br/>isGenerating<br/>generatedSlogan<br/>errorMessage"]
        Methods["Methods<br/>setupModel()<br/>generateSlogan(for:)"]
        Private["Private Properties<br/>modelRunner: ModelRunner?<br/>conversation: Conversation?"]
    end
    
    subgraph "LEAP SDK"
        Leap["Leap.load(url:)"]
        Conv["Conversation"]
        MR["ModelRunner"]
    end
    
    ContentView --> StateVar
    StateVar --> ViewModel
    ViewModel --> Properties
    ViewModel --> Methods
    ViewModel --> Private
    Methods --> Leap
    Methods --> Conv
    Private --> MR
    Private --> Conv
```

**Diagram: MVVM Component Relationships**

### Observable State

```swift
// Pattern from examples/leap-slogan-example-ios/README.md:139-155
@Observable
class SloganViewModel {
    var isModelLoading = true
    var isGenerating = false
    var generatedSlogan = ""
    var errorMessage: String?
    
    private var modelRunner: ModelRunner?
    private var conversation: Conversation?
}
```

`@Observable` provides automatic SwiftUI binding. Changes to properties trigger view re-rendering. The `@MainActor` annotation is used on methods to ensure state updates occur on the main thread [examples/leap-slogan-example-ios/README.md:169-170]().

**Sources:** [examples/leap-slogan-example-ios/README.md:126-212](), [examples/leap-slogan-example-ios/README.md:24-68]()

---

## SwiftUI Integration

### View Binding Pattern

SwiftUI views bind directly to ViewModel state using `@State` property wrapper. The `.task` modifier triggers async initialization when the view appears [examples/leap-slogan-example-ios/README.md:315-317]().

```swift
// Pattern from examples/leap-slogan-example-ios/README.md:298-327
struct ContentView: View {
    @State private var viewModel = SloganViewModel()
    @State private var businessType = ""
    
    var body: some View {
        VStack(spacing: 24) {
            if viewModel.isModelLoading {
                ProgressView("Loading AI Model...")
            } else {
                mainContentView
            }
        }
        .task {
            await viewModel.setupModel()
        }
    }
}
```

### Progressive UI States

```mermaid
stateDiagram-v2
    [*] --> ModelLoading
    ModelLoading --> Ready: Model loaded
    ModelLoading --> Error: Load failed
    
    Ready --> Generating: User taps Generate
    Generating --> StreamingChunks: First token
    StreamingChunks --> StreamingChunks: More tokens
    StreamingChunks --> Ready: Generation complete
    Generating --> Error: Generation failed
    
    Error --> Ready: User dismisses error
```

**Diagram: UI State Machine**

**Sources:** [examples/leap-slogan-example-ios/README.md:290-487]()

---

## Common Patterns and Best Practices

### Performance Considerations

| Optimization | Impact | Implementation |
|--------------|--------|----------------|
| Physical Device Testing | 10-100x speedup vs Simulator | Deploy to iPhone/iPad [examples/leap-slogan-example-ios/README.md:78-79]() |
| Model Size Selection | Memory and speed tradeoff | Choose 350M-1B for mobile [examples/leap-slogan-example-ios/README.md:110-110]() |
| Async Loading | Non-blocking UI | Use `await Leap.load()` [examples/leap-slogan-example-ios/README.md:187-187]() |
| Streaming Display | Perceived responsiveness | Append chunks immediately [examples/leap-slogan-example-ios/README.md:250-251]() |

### Troubleshooting

- **Model Bundle Not Found**: Verify `.bundle` file exists in Xcode project navigator and check "Target Membership" in File Inspector [examples/leap-slogan-example-ios/README.md:493-497]().
- **Failed to Load Model**: Test on physical device and ensure iOS version meets 15.0+ requirement [examples/leap-slogan-example-ios/README.md:499-503]().
- **Missing LeapSDKTypes**: Ensure both `LeapSDK` and `LeapSDKTypes` are added to the target for version 0.5.0+ [examples/leap-slogan-example-ios/README.md:103-103]().

**Sources:** [examples/leap-slogan-example-ios/README.md:489-544](), [examples/leap-slogan-example-ios/README.md:220-271](), [examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift:1-165]()

---

# Page: WebGPU Browser Deployment

# WebGPU Browser Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/audio-webgpu-demo/README.md](examples/audio-webgpu-demo/README.md)
- [examples/hand-voice-racer/README.md](examples/hand-voice-racer/README.md)
- [examples/hand-voice-racer/audio-model.js](examples/hand-voice-racer/audio-model.js)
- [examples/hand-voice-racer/audio-processor.js](examples/hand-voice-racer/audio-processor.js)
- [examples/hand-voice-racer/audio-worker.js](examples/hand-voice-racer/audio-worker.js)
- [examples/hand-voice-racer/index.html](examples/hand-voice-racer/index.html)
- [examples/hand-voice-racer/main.js](examples/hand-voice-racer/main.js)
- [examples/hand-voice-racer/media/demo.png](examples/hand-voice-racer/media/demo.png)
- [examples/hand-voice-racer/package.json](examples/hand-voice-racer/package.json)
- [examples/hand-voice-racer/public/silero_vad_v5.onnx](examples/hand-voice-racer/public/silero_vad_v5.onnx)
- [examples/vl-webgpu-demo/README.md](examples/vl-webgpu-demo/README.md)
- [examples/vl-webgpu-demo/media/local-inference.gif](examples/vl-webgpu-demo/media/local-inference.gif)
- [examples/vl-webgpu-demo/media/remote-inference.gif](examples/vl-webgpu-demo/media/remote-inference.gif)
- [examples/vl-webgpu-demo/media/vite.jpg](examples/vl-webgpu-demo/media/vite.jpg)

</details>



This page serves as a comprehensive technical guide to running Liquid Foundation Models (LFMs) entirely in-browser using WebGPU, ONNX Runtime Web, and Transformers.js. By executing models client-side, applications achieve complete data privacy, near-zero latency, and zero inference costs post-download.

For server-based deployments, see [llama.cpp Local Inference](). For mobile deployments, see [LEAP Edge SDK]().

## Overview

WebGPU browser deployment shifts model execution from remote servers to client GPUs via standard web APIs. This paradigm eliminates network bottlenecks for multi-modal applications like real-time video captioning and voice-controlled web games.

| Aspect | WebGPU Browser | Traditional Cloud API |
|--------|----------------|----------------------|
| **Data Privacy** | All processing on-device via WebGPU | Data transmitted to external endpoints |
| **Latency** | Zero network overhead (hardware-bound) | Network round-trip delays |
| **Cost** | Zero recurring inference costs | Metered API charges |
| **Offline Capability** | Fully functional after local caching | Requires active network connection |
| **Rate Limits** | Bound only by local GPU capabilities | Subject to API quotas and throttling |

**Sources:** [examples/vl-webgpu-demo/README.md:26-53](), [examples/audio-webgpu-demo/README.md:1-8]()

## Technical Architecture

The architecture separates UI rendering, coordination, and model execution across browser threads using Web Workers and ONNX Runtime Web sessions.

```mermaid
graph TB
    subgraph Browser["Browser Runtime Environment"]
        subgraph MainThread["Main Thread"]
            UI["UI Layer<br/>(ui.js, index.html)"]
            Coordinator["Request Coordinator<br/>(main.js, infer.js)"]
            CacheLayer["Cache API & IndexedDB<br/>(fetchWithCache, openIDB)"]
        end
        
        subgraph WebWorkerContext["Web Worker Context"]
            WorkerScript["Worker Message Handler<br/>(audio-worker.js)"]
            ModelRunner["Model Runner Class<br/>(AudioModel in audio-model.js)"]
            ORTWeb["ONNX Runtime Web<br/>(onnxruntime-web / ort)"]
        end
        
        subgraph WebGPULayer["WebGPU Backend"]
            Shaders["GPU Compute Shaders"]
            Memory["GPU VRAM Allocation"]
        end
    end
    
    subgraph RemoteServer["Hugging Face Hub"]
        ONNXFiles["ONNX Artifacts<br/>(*.onnx, *.onnx_data)"]
    end

    UI -->|"User Action / Stream"| Coordinator
    Coordinator -->|"postMessage({type, data})"| WorkerScript
    WorkerScript -->|"model.transcribe()"| ModelRunner
    ModelRunner -->|"Session.run()"| ORTWeb
    ORTWeb -->|"WebGPU API"| Shaders
    Shaders -->|"Execute"| Memory
    
    ONNXFiles -->|"fetchWithCache()"| CacheLayer
    CacheLayer -->|"Cached Blob"| ModelRunner
    ModelRunner -->|"Result / Transcript"| WorkerScript
    WorkerScript -->|"postMessage({type, result})"| Coordinator
    Coordinator -->|"DOM Updates"| UI
```

**Bridge from Natural Language Space to Code Entity Space: WebGPU Execution Flow**

**Sources:** [examples/vl-webgpu-demo/README.md:124-139](), [examples/hand-voice-racer/audio-model.js:26-177](), [examples/hand-voice-racer/audio-worker.js:22-47]()

## Model Loading and Caching

To prevent repeated multi-gigabyte downloads across browser sessions, the codebase implements a dual-layer caching strategy combining the browser Cache API and `IndexedDB` [examples/hand-voice-racer/audio-model.js:18-177]().

```mermaid
graph TD
    Start["Model Initialization<br/>(AudioModel.load / AudioModel)"]
    CheckCache{"Cache API / IDB<br/>Hit? (fetchWithCache)"}
    FetchRemote["Fetch from Hugging Face<br/>(fetch)"]
    StoreCache["Store Blob in IDB/Cache<br/>(idbSet / cache.put)"]
    LoadLocal["Load ArrayBuffer from Storage"]
    CreateSession["Initialize ONNX Session<br/>(ort.InferenceSession.create)"]
    Ready["Execution Session Ready"]

    Start --> CheckCache
    CheckCache -->|"Yes"| LoadLocal
    CheckCache -->|"No"| FetchRemote
    FetchRemote -->|"Success"| StoreCache
    StoreCache --> LoadLocal
    LoadLocal --> CreateSession
    CreateSession --> Ready
```

**Bridge from Natural Language Space to Code Entity Space: Caching and Initialization Pipeline**

### Key Storage Functions
- `openIDB()`: Establishes a connection to the `onnx-model-cache` IndexedDB database [examples/hand-voice-racer/audio-model.js:26-42]().
- `fetchWithCache(url, options)`: Inspects the Cache API first; falls back to IndexedDB via `idbGet(url)` and `idbSet(url)` before performing a network fetch [examples/hand-voice-racer/audio-model.js:116-177]().
- `clearModelCache()`: Purges both Cache API storage and drops the IndexedDB database to free up disk space [examples/hand-voice-racer/audio-model.js:182-211]().

**Sources:** [examples/hand-voice-racer/audio-model.js:18-211]()

## Inference Pipeline

### Vision-Language Pipeline
The vision-language WebGPU demo (`vl-webgpu-demo`) processes video frames locally using a modular structure:
- **`vl-processor.js`**: Preprocesses raw HTML video or webcam frames into model-ready tensor patches [examples/vl-webgpu-demo/README.md:136]().
- **`infer.js` / `webgpu-inference.js` / `vl-model.js`**: Manages the ONNX Runtime session lifecycle, manages KV caches, and executes autoregressive token generation [examples/vl-webgpu-demo/README.md:132-135]().
- **`ui.js`**: Renders captions and progression updates to the DOM [examples/vl-webgpu-demo/README.md:137]().

### Audio Pipeline
The audio demo (`hand-voice-racer` / `audio-webgpu-demo`) encapsulates LFM audio inference inside `AudioModel` and offloads execution to `audio-worker.js` [examples/hand-voice-racer/audio-worker.js:1-47](), [examples/hand-voice-racer/audio-model.js:1-12]():
1. **Audio Capture & VAD**: The browser captures microphone audio, filtering silence via Voice Activity Detection [examples/hand-voice-racer/README.md:57]().
2. **Worker Dispatch**: The main thread sends audio chunks to `audio-worker.js` via `postMessage({type: 'transcribe', audioData, sampleRate})` [examples/hand-voice-racer/audio-worker.js:34-36]().
3. **Inference Execution**: `AudioModel.transcribe()` computes mel-spectrogram features and runs the decoder session via ONNX Runtime Web [examples/hand-voice-racer/audio-model.js:1-17]().
4. **Keyword Routing**: Transcribed text strings are evaluated against regular expression keyword lists (e.g., `FASTER_WORDS`, `LIGHTS_ON_WORDS`) to trigger game state changes [examples/hand-voice-racer/audio-worker.js:12-46]().

**Sources:** [examples/vl-webgpu-demo/README.md:124-139](), [examples/hand-voice-racer/audio-model.js:1-17](), [examples/hand-voice-racer/audio-worker.js:22-47]()

## Browser Requirements and Compatibility

WebGPU deployment relies heavily on modern browser capabilities:
- **WebGPU Support**: Requires Chrome or Edge 113+ [examples/audio-webgpu-demo/README.md:47](). On experimental builds, WebGPU must be enabled at `chrome://flags/#enable-unsafe-webgpu` [examples/audio-webgpu-demo/README.md:48]().
- **SharedArrayBuffer & CORS Headers**: Multi-threaded ONNX execution and WebGPU memory sharing require specific isolation headers:
  ```http
  Cross-Origin-Embedder-Policy: require-corp
  Cross-Origin-Opener-Policy: same-origin
  ```
  *Note*: Static hosts like GitHub Pages do not support configuring these required headers [examples/vl-webgpu-demo/README.md:121]().

**Sources:** [examples/vl-webgpu-demo/README.md:121](), [examples/audio-webgpu-demo/README.md:45-49]()

## Build and Deployment

### Development Workflow
WebGPU examples utilize **Vite** as a lightning-fast build tool and ES module bundler [examples/vl-webgpu-demo/README.md:126](). Dependencies are managed via `npm` [examples/vl-webgpu-demo/README.md:62-74]():

```bash
# Install Node.js dependencies
npm install

# Start Vite development server with hot module replacement (HMR)
npm run dev
```

### Production Bundling and Hosting
Running `npm run build` compiles production artifacts into the `dist/` directory [examples/vl-webgpu-demo/README.md:100](). Supported deployment targets include:
- **Hugging Face Spaces**: Built using the provided root `Dockerfile` [examples/vl-webgpu-demo/README.md:106]().
- **PaaS & CDN**: Vercel, Netlify, AWS S3 + CloudFront, or Nginx servers configured with correct CORS/COEP/COOP headers [examples/vl-webgpu-demo/README.md:108-119]().

**Sources:** [examples/vl-webgpu-demo/README.md:62-126](), [examples/hand-voice-racer/package.json:1-18]()

## Example Applications

- **Hand & Voice Racer (`hand-voice-racer`)**: A fully client-side driving game combining MediaPipe Hand Landmarker (running at ~30 fps on the main thread) with `LFM2.5-Audio-1.5B` executing inside a Web Worker [examples/hand-voice-racer/README.md:1-60]().
- **Vision-Language Demo (`vl-webgpu-demo`)**: Real-time video captioning using `LFM2.5-VL-1.6B` and ONNX Runtime Web [examples/vl-webgpu-demo/README.md:1-10]().
- **Audio WebGPU Demo (`audio-webgpu-demo`)**: Showcases ASR, TTS, and interleaved conversation modes using `LFM2.5-Audio-1.5B-ONNX` [examples/audio-webgpu-demo/README.md:1-44]().

**Sources:** [examples/vl-webgpu-demo/README.md:1-10](), [examples/audio-webgpu-demo/README.md:1-44](), [examples/hand-voice-racer/README.md:1-60]()

---

# Page: Fine-Tuning Guide

# Fine-Tuning Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/vision-capabilities/lfm25_vl_image_understanding.ipynb](examples/vision-capabilities/lfm25_vl_image_understanding.ipynb)
- [finetuning/notebooks/cpt_text_completion_with_unsloth.ipynb](finetuning/notebooks/cpt_text_completion_with_unsloth.ipynb)
- [finetuning/notebooks/cpt_translation_with_unsloth.ipynb](finetuning/notebooks/cpt_translation_with_unsloth.ipynb)
- [finetuning/notebooks/dpo_with_trl.ipynb](finetuning/notebooks/dpo_with_trl.ipynb)
- [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb](finetuning/notebooks/grpo_for_verifiable_tasks.ipynb)
- [finetuning/notebooks/grpo_with_unsloth.ipynb](finetuning/notebooks/grpo_with_unsloth.ipynb)
- [finetuning/notebooks/sft_for_vision_language_model.ipynb](finetuning/notebooks/sft_for_vision_language_model.ipynb)
- [finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb](finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb)
- [finetuning/notebooks/sft_with_trl.ipynb](finetuning/notebooks/sft_with_trl.ipynb)
- [finetuning/notebooks/sft_with_unsloth.ipynb](finetuning/notebooks/sft_with_unsloth.ipynb)

</details>



## Purpose and Scope

This document provides a high-level guide to customizing Liquid Foundation Models (LFMs) through various training methodologies, including supervised fine-tuning, reinforcement learning, preference optimization, and continued pre-training. The `cookbook` repository provides a robust suite of tools, scripts, and Jupyter notebooks for adapting these models to specific domains, styles, or reasoning tasks [finetuning/notebooks/sft_with_trl.ipynb:24-33]().

This is a **PARENT** page. For detailed implementation guides, source code, and step-by-step walkthroughs, please refer to the following child pages:
*   [Fine-Tuning Techniques](#5.1) — Detailed explanation of SFT, GRPO reinforcement learning, DPO preference alignment, and CPT approaches.
*   [Notebook Workflows](#5.2) — Guide to using Google Colab notebooks for text, vision, and audio model fine-tuning.
*   [Development Tooling](#5.3) — Documentation on notebook cleaning, pre-commit hooks, and development workflows.
*   [Optimization Techniques](#5.4) — Deep dive into LoRA, QLoRA, quantization, Flash Attention, Liger kernels, and Unsloth.
*   [Advanced Fine-Tuning Examples](#5.5) — Specialized workflows for browser control, satellite imagery, wildfire prevention, manufacturing QA, encoder classification, and audio models using Modal.

---

## Fine-Tuning Methodologies and Techniques

The cookbook supports multiple training paradigms targeting the LFM2 and LFM2.5 model families. For detailed dataset requirements, hyperparameter configurations, and use cases, see [Fine-Tuning Techniques](#5.1).

### 1. Supervised Fine-Tuning (SFT)
SFT adapts a model to follow instructions or domain-specific formatting using paired input-output demonstrations [finetuning/notebooks/sft_with_trl.ipynb:24-38](). 
*   **Key Libraries:** Hugging Face `trl` (`SFTTrainer`) [finetuning/notebooks/sft_with_trl.ipynb:32-38](), `transformers` [finetuning/notebooks/sft_with_trl.ipynb:122-122](), and `unsloth` [finetuning/notebooks/sft_with_unsloth.ipynb:16-17]().
*   **Modalities:** Supported for text (`LFM2.5-1.2B-Instruct`) [finetuning/notebooks/sft_with_trl.ipynb:33-33](), vision (`LFM2.5-VL-1.6B`) [finetuning/notebooks/sft_for_vision_language_model.ipynb:11-18](), and audio models.

### 2. Reinforcement Learning (GRPO)
Group Relative Policy Optimization (GRPO) trains models on verifiable tasks (such as mathematical reasoning or code generation) without requiring a separate reward critic model [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:17-25]().
*   **Key Libraries:** `trl.GRPOTrainer`, `vllm`, and `unsloth` [finetuning/notebooks/grpo_with_unsloth.ipynb:16-24]().

### 3. Preference Alignment (DPO)
Direct Preference Optimization (DPO) aligns model responses directly with human preferences using chosen vs. rejected pairs [finetuning/notebooks/dpo_with_trl.ipynb:158-162]().

### 4. Continued Pre-training (CPT)
CPT trains base models on large raw text corpora (e.g., Tiny Stories or domain-specific language data) to inject foundational domain knowledge prior to instruction tuning [finetuning/notebooks/cpt_text_completion_with_unsloth.ipynb:16-18](), [finetuning/notebooks/cpt_translation_with_unsloth.ipynb:16-18]().

Title: Training Logic to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Domain Adaptation SFT"]
        Reasoning["Verifiable Reasoning GRPO"]
        Knowledge["Raw Knowledge CPT"]
    end

    subgraph "Code Entity Space (finetuning/)"
        SFT_NB["sft_with_unsloth.ipynb"]
        GRPO_NB["grpo_with_unsloth.ipynb"]
        CPT_NB["cpt_text_completion_with_unsloth.ipynb"]
        
        subgraph "Core Classes and Functions"
            SFTT["trl.SFTTrainer"]
            GRPOT["trl.GRPOTrainer"]
            AutoModel["transformers.AutoModelForCausalLM"]
            PEFT["peft.get_peft_model"]
        end
    end

    Task --> SFT_NB
    Reasoning --> GRPO_NB
    Knowledge --> CPT_NB

    SFT_NB --> SFTT
    GRPO_NB --> GRPOT
    CPT_NB --> AutoModel
    
    SFTT --> PEFT
    GRPOT --> PEFT
```
Sources: [finetuning/notebooks/sft_with_trl.ipynb:32-39](), [finetuning/notebooks/grpo_with_unsloth.ipynb:15-25](), [finetuning/notebooks/sft_with_trl.ipynb:171-198]()

---

## Notebook Workflows

The repository includes ready-to-run Google Colab notebooks covering text, vision, and audio fine-tuning workflows [finetuning/notebooks/sft_for_vision_language_model.ipynb:9-11](), [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:9-13](), [finetuning/notebooks/dpo_with_trl.ipynb:22-22](). 

For step-by-step guides on executing these notebooks, managing dependencies, and handling hardware constraints, see [Notebook Workflows](#5.2).

Title: Notebook Workflow Execution Pipeline
```mermaid
graph LR
    subgraph "Execution Environments"
        Colab["Google Colab T4/L4 GPU"]
        Modal["Modal Serverless H100/A100"]
    end

    subgraph "Notebook Assets"
        SFTNotebook["sft_with_trl.ipynb"]
        GRPONotebook["grpo_with_unsloth.ipynb"]
        DPONotebook["dpo_with_trl.ipynb"]
        VLNotebook["sft_for_vision_language_model.ipynb"]
    end

    Colab --> SFTNotebook
    Colab --> GRPONotebook
    Colab --> DPONotebook
    Colab --> VLNotebook
    Modal --> GRPONotebook
```
Sources: [finetuning/notebooks/sft_for_vision_language_model.ipynb:9-15](), [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:9-15](), [finetuning/notebooks/dpo_with_trl.ipynb:22-25]()

---

## Development Tooling

Maintaining cleanliness and reproducibility across fine-tuning code assets is supported by repository tooling. This includes notebook output cleaning scripts, pre-commit hooks, and environment configuration checks.

For complete documentation on setting up local hooks and CI checks, see [Development Tooling](#5.3).

---

## Optimization Techniques

Fine-tuning efficiency is maximized on consumer and edge hardware through parameter-efficient adaptation and memory reduction techniques. 

| Optimization | Target Class / Tool | Role in Training |
| :--- | :--- | :--- |
| **LoRA / QLoRA** | `peft.get_peft_model` [finetuning/notebooks/sft_for_vision_language_model.ipynb:165-165]() | Trains low-rank adaptation matrices to minimize memory overhead [finetuning/notebooks/dpo_with_trl.ipynb:160-163]() |
| **Unsloth** | `unsloth.FastVisionModel` / `FastLanguageModel` [finetuning/notebooks/sft_for_vision_language_model.ipynb:120-120]() | Provides 2x faster memory-optimized training patches for LFM architectures [finetuning/notebooks/sft_for_vision_language_model.ipynb:93-96]() |
| **Quantization** | `bitsandbytes` [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:112-113]() | Enables 4-bit and 8-bit loading for large model fine-tuning on limited VRAM |
| **Kernels** | `liger-kernel`, `Flash Attention` [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:113-113], [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:139-140]() | Speeds up attention and cross-entropy computations |

For detailed breakdowns of these optimization primitives, see [Optimization Techniques](#5.4).

---

## Advanced Fine-Tuning Examples

Specialized domains require customized training pipelines extending beyond standard instruction tuning. The cookbook provides production-grade examples leveraging Modal for serverless GPU execution.

For detailed documentation on browser control reinforcement learning, satellite imagery, wildfire prevention, manufacturing QA, encoder classification, and audio function calling, see [Advanced Fine-Tuning Examples](#5.5).

Title: Advanced Fine-Tuning Artifact Flow
```mermaid
graph TD
    subgraph "Specialized Domains"
        Browser["Browser Control (GRPO)"]
        Satellite["Satellite / Wildfire VLM"]
        Audio["Audio Function Calling"]
        Encoder["Document Classification"]
    end

    subgraph "Cloud Compute & Export"
        Modal["Modal Serverless GPU"]
        GGUF["GGUF / LEAP Export"]
    end

    Browser --> Modal
    Satellite --> Modal
    Audio --> Modal
    Encoder --> Modal

    Modal --> GGUF
```
Sources: [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:17-32](), [finetuning/notebooks/sft_for_vision_language_model.ipynb:11-20]()

---

# Page: Fine-Tuning Techniques

# Fine-Tuning Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/audio-transcription-cli/README.md](examples/audio-transcription-cli/README.md)
- [examples/audio-transcription-cli/examples.sh](examples/audio-transcription-cli/examples.sh)
- [examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py](examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/config.py](examples/audio-transcription-cli/src/audio_transcription_cli/config.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py](examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py)
- [examples/vision-capabilities/lfm25_vl_image_understanding.ipynb](examples/vision-capabilities/lfm25_vl_image_understanding.ipynb)
- [finetuning/notebooks/dpo_with_trl.ipynb](finetuning/notebooks/dpo_with_trl.ipynb)
- [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb](finetuning/notebooks/grpo_for_verifiable_tasks.ipynb)
- [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb](finetuning/notebooks/grpo_with_trl_ifstruct.ipynb)
- [finetuning/notebooks/sft_for_vision_language_model.ipynb](finetuning/notebooks/sft_for_vision_language_model.ipynb)
- [finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb](finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb)

</details>



## Purpose and Scope

This document explains the primary fine-tuning methodologies available for customizing Liquid AI's LFM model family: **Supervised Fine-Tuning (SFT)** for task adaptation, **Group Relative Policy Optimization (GRPO)** for reinforcement learning on verifiable tasks, **Direct Preference Optimization (DPO)** for preference alignment, and **Continued Pre-training (CPT)** for domain adaptation.

The Liquid AI Cookbook provides specialized workflows for text, vision, and audio models, utilizing optimized frameworks like **Unsloth** and **TRL** to enable training on consumer-grade hardware.

---

## Overview of Fine-Tuning Approaches

The repository categorizes fine-tuning into four main technical paths based on the starting model state and the desired objective:

### Fine-Tuning Methodology Diagram
```mermaid
graph TB
    BaseModel["Base LFM Model<br/>(e.g., LFM2.5-1.2B-Base)"]
    InstructModel["Instruct LFM Model<br/>(e.g., LFM2.5-1.2B-Instruct)"]
    
    subgraph "Fine-Tuning Techniques"
        CPT["Continued Pre-training<br/>(CPT)"]
        SFT["Supervised Fine-Tuning<br/>(SFT)"]
        DPO["Preference Optimization<br/>(DPO)"]
        GRPO["Reinforcement Learning<br/>(GRPO)"]
    end
    
    subgraph "Data Requirements"
        RawText["Raw Text/Domain Data<br/>• Wiki articles<br/>• Books/Stories<br/>• Specialized docs"]
        SFT_Data["Input-Output Pairs<br/>• Prompts<br/>• Ground truth answers<br/>• Image-Text tuples"]
        Pref_Data["Preference Pairs<br/>• Prompt<br/>• Chosen response<br/>• Rejected response"]
        RL_Data["Verifiable Tasks<br/>• Math problems<br/>• Code snippets<br/>• Logic puzzles"]
    end
    
    subgraph "Optimization Objectives"
        CPT_Goal["Domain Adaptation<br/>• New languages<br/>• Technical jargon<br/>• Writing styles"]
        SFT_Goal["Task Adaptation<br/>• Format following<br/>• Chat behavior<br/>• OCR/Vision tasks"]
        DPO_Goal["Preference Alignment<br/>• Human preference<br/>• Safety & tone<br/>• Style tuning"]
        GRPO_Goal["Reasoning Alignment<br/>• Verifiable correctness<br/>• Multi-step logic<br/>• Reduced hallucination"]
    end
    
    BaseModel --> CPT
    BaseModel --> SFT
    InstructModel --> DPO
    InstructModel --> GRPO
    
    RawText --> CPT
    SFT_Data --> SFT
    Pref_Data --> DPO
    RL_Data --> GRPO
    
    CPT --> CPT_Goal
    SFT --> SFT_Goal
    DPO --> DPO_Goal
    GRPO --> GRPO_Goal
```

Sources: [finetuning/notebooks/sft_with_trl.ipynb:30-41](), [finetuning/notebooks/grpo_with_unsloth.ipynb:14-25](), [finetuning/notebooks/cpt_text_completion_with_unsloth.ipynb:14-24]()

---

## Supervised Fine-Tuning (SFT)

### What is SFT?
SFT adapts a model to follow specific instructions or output formats by training on labeled (prompt, response) pairs. In the context of vision-language models (VLM), this includes `(query, image, response)` tuples [finetuning/notebooks/sft_for_vision_language_model.ipynb:15-19]().

### Implementation & Frameworks
The cookbook demonstrates SFT using two primary paths:
1. **Hugging Face TRL**: Uses `SFTTrainer` for standard supervised workflows [finetuning/notebooks/sft_with_trl.ipynb:32-33]().
2. **Unsloth**: Provides memory-optimized kernels for fast training, particularly useful for LoRA/QLoRA on limited VRAM [finetuning/notebooks/sft_with_unsloth.ipynb:14-17]().

### SFT Use Cases
| Task | Model | Dataset Example |
| :--- | :--- | :--- |
| **General Instruction** | `LFM2.5-1.2B-Instruct` | `mlabonne/FineTome-100k` [finetuning/notebooks/sft_with_unsloth.ipynb:17-17]() |
| **Mathematical OCR** | `LFM2.5-VL-1.6B` | Mathematical formulas as images [finetuning/notebooks/sft_for_vision_language_model.ipynb:17-18]() |
| **Translation** | `LFM2-1.2B` | Korean-English parallel datasets [finetuning/notebooks/cpt_translation_with_unsloth.ipynb:16-17]() |

Sources: [finetuning/notebooks/sft_with_trl.ipynb:30-41](), [finetuning/notebooks/sft_with_unsloth.ipynb:14-24](), [finetuning/notebooks/sft_for_vision_language_model.ipynb:15-26]()

---

## Group Relative Policy Optimization (GRPO)

### What is GRPO?
GRPO is a Reinforcement Learning (RL) algorithm used to fine-tune models for **verifiable tasks** [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:17-19](). Unlike SFT, which requires a ground-truth answer for every prompt, GRPO uses **reward functions** to evaluate model-generated outputs relative to a group of completions.

### Verifiable Task Domains
GRPO is ideal for tasks where correctness can be programmatically checked:
* **Math**: Numeric verification of final answers [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:21-21]().
* **Code**: Unit test validation of generated snippets [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:22-22]().
* **Logic/Reasoning**: Using datasets to train multi-step "thinking" processes and instruction/structural constraints (e.g., IFStruct notebooks) [finetuning/notebooks/grpo_with_unsloth.ipynb:16-17]().
* **Structured Data**: Schema validation for JSON or SQL [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:23-23]().

### Data Flow in GRPO
```mermaid
sequenceDiagram
    participant D as "Dataset (Open R1 Math / IFStruct)"
    participant M as "LFM2.5-Instruct"
    participant R as "Reward Functions"
    participant O as "Optimizer (GRPO)"

    D->>M: Prompt (Verifiable Task)
    M->>M: Generate Group of N Completions
    M->>R: Pass Completions
    R->>R: Verify Format (XML tags / JSON schema)
    R->>R: Verify Logic (Numeric answer / Unit tests)
    R->>O: Return Relative Reward Scores
    O->>M: Update Model Weights (LoRA)
```

Sources: [finetuning/notebooks/grpo_with_unsloth.ipynb:16-23](), [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:17-25]()

---

## Direct Preference Optimization (DPO)

### What is DPO?
Direct Preference Optimization (DPO) aligns models with human preferences without needing a separate reward model or reinforcement learning loop. Instead, DPO mathematically optimizes the policy directly on a dataset of preference pairs consisting of a prompt, a **chosen** (preferred) response, and a **rejected** response.

### Implementation Details
Utilized via `DPOTrainer` from the `trl` library (`finetuning/notebooks/dpo_with_trl.ipynb`), DPO directly modifies the language model's log probabilities to increase the likelihood of chosen responses relative to rejected ones under a reference model constraint.

### DPO Use Cases & Dataset Requirements
* **Tone and Style Tuning**: Aligning assistant outputs to be more concise or helpful.
* **Safety & Alignment**: Penalizing toxic or unhelpful generations by pairing standard outputs with safe chosen alternatives.
* **Dataset Structure**: Requires triplets of `(prompt, chosen, rejected)`.

Sources: [finetuning/notebooks/dpo_with_trl.ipynb:1-50]()

---

## Continued Pre-training (CPT)

### What is CPT?
CPT involves training a base model on raw, unstructured text to adapt it to a new domain or language before instruction tuning [finetuning/notebooks/cpt_translation_with_unsloth.ipynb:14-17]().

### Workflows
* **Text Completion**: Training on datasets like `Tiny Stories` to teach narrative styles and creative writing patterns [finetuning/notebooks/cpt_text_completion_with_unsloth.ipynb:16-17]().
* **Language Adaptation**: Training on localized corpus data to improve linguistic depth before performing translation SFT [finetuning/notebooks/cpt_translation_with_unsloth.ipynb:16-17]().

Sources: [finetuning/notebooks/cpt_text_completion_with_unsloth.ipynb:14-24](), [finetuning/notebooks/cpt_translation_with_unsloth.ipynb:14-25]()

---

## Technical Implementation Details

The fine-tuning pipeline is primarily implemented through Python scripts and notebooks that interface with the `unsloth`, `peft`, and `trl` libraries.

### Core Training Script Analysis
The script `finetuning/scripts/unsloth-sft-lfm2.5.py` provides a CLI for SFT:
* **CUDA Validation**: Checks for GPU availability before initialization [finetuning/scripts/unsloth-sft-lfm2.5.py:58-70]().
* **Parameter Configuration**: Supports configuration of `lora_r` (rank), `lora_alpha`, and `learning_rate` [finetuning/scripts/unsloth-sft-lfm2.5.py:143-167]().
* **Optimization Integration**: Leverages `unsloth` for memory efficiency (~60% less VRAM) [finetuning/scripts/unsloth-sft-lfm2.5.py:16-17]().

### System Architecture Diagram
```mermaid
graph TD
    subgraph "Training Environment"
        Script["unsloth-sft-lfm2.5.py"]
        Notebook["sft_with_unsloth.ipynb"]
        DPONotebook["dpo_with_trl.ipynb"]
    end

    subgraph "Framework Layer"
        Unsloth["FastLfm2.from_pretrained()"]
        TRL["SFTTrainer / GRPOTrainer / DPOTrainer"]
        PEFT["get_peft_model()"]
    end

    subgraph "GPU Infrastructure"
        VRAM["CUDA Memory Management"]
        Kernels["Liger-Kernel / Triton"]
    end

    Script --> Unsloth
    Notebook --> TRL
    DPONotebook --> TRL
    Unsloth --> PEFT
    TRL --> PEFT
    PEFT --> Kernels
    Kernels --> VRAM
```

Sources: [finetuning/scripts/unsloth-sft-lfm2.5.py:16-17](), [finetuning/scripts/unsloth-sft-lfm2.5.py:101-167](), [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:110-113]()

---

## Framework Comparison

| Feature | Hugging Face TRL | Unsloth |
| :--- | :--- | :--- |
| **Optimization** | Standard `SFTTrainer` / `DPOTrainer` [finetuning/notebooks/sft_with_trl.ipynb:38-38]() | 2x speed / Reduced memory [finetuning/notebooks/sft_with_unsloth.ipynb:16-17]() |
| **Quantization** | BitsAndBytes (4-bit/8-bit) [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:110-113]() | Native 4-bit loading [finetuning/notebooks/sft_with_unsloth.ipynb:132-133]() |
| **Model Support** | Text, Vision (VLM) [finetuning/notebooks/sft_for_vision_language_model.ipynb:15-18]() | Text, specialized VLM patches [finetuning/notebooks/sft_with_unsloth.ipynb:162-164]() |
| **RL/Preference Support** | GRPO, DPO [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:108-113](), [finetuning/notebooks/dpo_with_trl.ipynb:1-20]() | GRPO with vLLM integration [finetuning/notebooks/grpo_with_unsloth.ipynb:110-114]() |

Sources: [finetuning/notebooks/sft_with_trl.ipynb:32-41](), [finetuning/notebooks/sft_with_unsloth.ipynb:14-24](), [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:104-114](), [finetuning/notebooks/dpo_with_trl.ipynb:1-25]()

---

# Page: Notebook Workflows

# Notebook Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/vision-capabilities/lfm25_vl_image_understanding.ipynb](examples/vision-capabilities/lfm25_vl_image_understanding.ipynb)
- [finetuning/notebooks/cpt_text_completion_with_unsloth.ipynb](finetuning/notebooks/cpt_text_completion_with_unsloth.ipynb)
- [finetuning/notebooks/cpt_translation_with_unsloth.ipynb](finetuning/notebooks/cpt_translation_with_unsloth.ipynb)
- [finetuning/notebooks/dpo_with_trl.ipynb](finetuning/notebooks/dpo_with_trl.ipynb)
- [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb](finetuning/notebooks/grpo_for_verifiable_tasks.ipynb)
- [finetuning/notebooks/grpo_with_unsloth.ipynb](finetuning/notebooks/grpo_with_unsloth.ipynb)
- [finetuning/notebooks/sft_for_vision_language_model.ipynb](finetuning/notebooks/sft_for_vision_language_model.ipynb)
- [finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb](finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb)
- [finetuning/notebooks/sft_with_trl.ipynb](finetuning/notebooks/sft_with_trl.ipynb)
- [finetuning/notebooks/sft_with_unsloth.ipynb](finetuning/notebooks/sft_with_unsloth.ipynb)
- [finetuning/scripts/unsloth-sft-lfm2.5.py](finetuning/scripts/unsloth-sft-lfm2.5.py)

</details>



This page provides a comprehensive guide to practical workflows for using the fine-tuning Jupyter notebooks and scripts located in `finetuning/notebooks/` and `finetuning/scripts/`. These artifacts offer ready-to-run examples for customizing Liquid Foundation Models (LFMs) across text, vision, and preference alignment tasks using supervised fine-tuning (SFT), reinforcement learning (GRPO), direct preference optimization (DPO), and continued pre-training (CPT). 

For theoretical background on these methods, refer to [5.1 Fine-Tuning Techniques](). For development best practices, see [5.3 Development Tooling]().

---

## Notebook Catalog

The repository provides a diverse suite of notebooks categorized by model modality, training paradigm, and optimization framework:

| Notebook File | Training Technique | Target Model Family | Primary Use Case |
|--------------|-------------------|---------------------|------------------|
| `sft_with_unsloth.ipynb` | Supervised Fine-Tuning | LFM2.5-1.2B-Instruct | General instruction-following with memory optimizations | [finetuning/notebooks/sft_with_unsloth.ipynb:14-24]() |
| `sft_with_trl.ipynb` | Supervised Fine-Tuning | LFM2.5-1.2B-Instruct | Standard Hugging Face TRL ecosystem integration | [finetuning/notebooks/sft_with_trl.ipynb:30-41]() |
| `sft_for_vision_language_model.ipynb` | Supervised Fine-Tuning | LFM2.5-VL-1.6B / 3B | Vision-language instruction tuning with Unsloth | [finetuning/notebooks/sft_for_vision_language_model.ipynb:9-21]() |
| `sft_for_vision_language_model_with_trl.ipynb` | Supervised Fine-Tuning | LFM2.5-VL-3B | Standard TRL vision model fine-tuning pipeline | [finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb:9-22]() |
| `grpo_with_unsloth.ipynb` | Reinforcement Learning | LFM2.5-1.2B-Instruct | Mathematical reasoning via Group Relative Policy Optimization | [finetuning/notebooks/grpo_with_unsloth.ipynb:8-25]() |
| `grpo_for_verifiable_tasks.ipynb` | Reinforcement Learning | LFM2.5-1.2B-Instruct | Verifiable tasks (code gen, math) using TRL | [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:9-32]() |
| `dpo_with_trl.ipynb` | Preference Alignment | LFM2.5-350M / 1.2B | Direct Preference Optimization (DPO) with chosen/rejected pairs | [finetuning/notebooks/dpo_with_trl.ipynb:21-23]() |
| `cpt_translation_with_unsloth.ipynb` | Continued Pre-Training | LFM2.5-1.2B-Base | Language adaptation (e.g., Korean corpus) | [finetuning/notebooks/cpt_translation_with_unsloth.ipynb:8-25]() |
| `cpt_text_completion_with_unsloth.ipynb` | Continued Pre-Training | LFM2.5-1.2B-Base | Creative writing and raw text completion adaptation | [finetuning/notebooks/cpt_text_completion_with_unsloth.ipynb:8-24]() |

Sources: [finetuning/notebooks/sft_for_vision_language_model.ipynb:9-21](), [finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb:9-22](), [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:9-32](), [finetuning/notebooks/dpo_with_trl.ipynb:21-23](), [finetuning/notebooks/cpt_text_completion_with_unsloth.ipynb:8-24](), [finetuning/notebooks/sft_with_trl.ipynb:30-41](), [finetuning/notebooks/sft_with_unsloth.ipynb:14-24]()

---

## Execution Flow and Architecture

All fine-tuning notebooks follow a modular, sequential architecture designed to transition raw datasets into deployed model weights.

Title: "Notebook_Execution_Flow"
```mermaid
graph TB
    subgraph "Notebook_Execution_Flow"
        INSTALL["pip install unsloth trl"]
        MODEL_INIT["FastLanguageModel.from_pretrained<br/>AutoModelForCausalLM"]
        PEFT_CONFIG["FastLanguageModel.get_peft_model<br/>LoraConfig"]
        DATA_PREP["load_dataset<br/>apply_chat_template"]
        TRAIN_LOOP["SFTTrainer / GRPOTrainer / DPOTrainer"]
        TEST_INF["model.generate<br/>TextStreamer"]
        EXPORT_PATH["save_pretrained_gguf<br/>merge_and_unload"]
    end
    
    INSTALL --> MODEL_INIT
    MODEL_INIT --> PEFT_CONFIG
    PEFT_CONFIG --> DATA_PREP
    DATA_PREP --> TRAIN_LOOP
    TRAIN_LOOP --> TEST_INF
    TEST_INF --> EXPORT_PATH
```
Sources: [finetuning/notebooks/sft_with_unsloth.ipynb:19-24](), [finetuning/notebooks/grpo_with_unsloth.ipynb:19-25](), [finetuning/notebooks/sft_for_vision_language_model.ipynb:21-26](), [finetuning/notebooks/dpo_with_trl.ipynb:21-23]()

---

## Execution Environments & CLI Scripts

### Google Colab Runtime Configuration
Notebooks embed conditional setup blocks targeting free-tier or paid Google Colab instances (NVIDIA T4 or L4 GPUs). 
- Detection of `COLAB_` environment keys governs specialized dependency installation, matching PyTorch versions to specific `xformers` builds [finetuning/notebooks/sft_with_unsloth.ipynb:108-116]().
- Packages like `bitsandbytes`, `accelerate`, `trl`, and `unsloth` are installed with locked constraints to prevent compatibility regressions [finetuning/notebooks/sft_with_unsloth.ipynb:48-52]().

### Standalone Python Scripts
For headless execution and cluster environments (such as Hugging Face Jobs), equivalent script wrappers are provided, such as `finetuning/scripts/unsloth-sft-lfm2.5.py`. This script supports command-line arguments for both epoch-based and step-based training:
```bash
uv run sft-lfm2.5.py \
    --dataset mlabonne/FineTome-100k \
    --num-epochs 1 \
    --eval-split 0.2 \
    --output-repo your-username/lfm-finetuned
```
Sources: [finetuning/notebooks/sft_with_unsloth.ipynb:108-121](), [finetuning/scripts/unsloth-sft-lfm2.5.py:14-39]()

---

## Model Loading and Entity Mapping

Depending on the training recipe, notebooks instantiate models via Unsloth's optimized API or standard Hugging Face classes (`transformers` / `trl`).

Title: "Model_Loading_And_Training_Classes"
```mermaid
graph LR
    subgraph "Code_Entity_Space"
        direction LR
        U_INIT["unsloth.FastVisionModel.from_pretrained"]
        U_PEFT["unsloth.FastVisionModel.get_peft_model"]
        HF_INIT["transformers.AutoModelForImageTextToText"]
        TRL_TRAIN["trl.SFTTrainer"]
        DPO_TRAIN["trl.DPOTrainer"]
        GRPO_TRAIN["trl.GRPOTrainer"]
    end

    U_INIT --> U_PEFT
    HF_INIT --> TRL_TRAIN
    U_PEFT --> TRL_TRAIN
    U_PEFT --> DPO_TRAIN
    U_PEFT --> GRPO_TRAIN
```

- **Unsloth Path**: Patches attention and linear layers for reduced VRAM overhead and accelerated throughput during backpropagation [finetuning/notebooks/sft_for_vision_language_model.ipynb:120-134]().
- **Standard TRL/HF Path**: Utilizes `AutoModelForCausalLM` or `AutoModelForImageTextToText` [finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb:192-197](), [finetuning/notebooks/dpo_with_trl.ipynb:138-142]().

Sources: [finetuning/notebooks/sft_for_vision_language_model.ipynb:120-134](), [finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb:192-197](), [finetuning/notebooks/dpo_with_trl.ipynb:138-142]()

---

## Training Techniques and Workflow Specifics

### 1. Supervised Fine-Tuning (SFT) for Text and Vision
- **Text SFT (`sft_with_unsloth.ipynb`, `sft_with_trl.ipynb`)**: Fine-tunes instruction models like `LFM2.5-1.2B-Instruct` on conversational datasets such as `FineTome-100k` or `SmolTalk` [finetuning/notebooks/sft_with_unsloth.ipynb:17-17](), [finetuning/notebooks/sft_with_trl.ipynb:33-33]().
- **Vision-Language SFT (`sft_for_vision_language_model.ipynb`)**: Leverages `FastVisionModel` to tune `LFM2.5-VL-3B` across image understanding, OCR, and visual question-answering tasks [finetuning/notebooks/sft_for_vision_language_model.ipynb:120-134]().

### 2. Reinforcement Learning (GRPO)
- **Verifiable Tasks (`grpo_with_unsloth.ipynb`, `grpo_for_verifiable_tasks.ipynb`)**: Implements Group Relative Policy Optimization for math reasoning (Open R1 Math dataset) and programmatic verification (unit tests, numeric matching) [finetuning/notebooks/grpo_with_unsloth.ipynb:16-17](), [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:19-24]().

### 3. Direct Preference Optimization (DPO)
- **Preference Alignment (`dpo_with_trl.ipynb`)**: Uses `DPOTrainer` to align `LFM2.5-350M` or `LFM2.5-1.2B-Instruct` using preference pairs (`chosen` vs `rejected` responses) from datasets like `mlabonne/orpo-dpo-mix-40k` [finetuning/notebooks/dpo_with_trl.ipynb:21-23](), [finetuning/notebooks/dpo_with_trl.ipynb:186-188]().

### 4. Continued Pre-Training (CPT)
- **Domain/Language Adaptation (`cpt_translation_with_unsloth.ipynb`, `cpt_text_completion_with_unsloth.ipynb`)**: Adapts `LFM2.5-1.2B-Base` on raw text corpora (Tiny Stories or Korean Wikipedia) by training on next-token prediction objectives [finetuning/notebooks/cpt_translation_with_unsloth.ipynb:16-17](), [finetuning/notebooks/cpt_text_completion_with_unsloth.ipynb:16-17]().

Sources: [finetuning/notebooks/sft_with_unsloth.ipynb:17-17](), [finetuning/notebooks/sft_for_vision_language_model.ipynb:120-134](), [finetuning/notebooks/grpo_with_unsloth.ipynb:16-17](), [finetuning/notebooks/dpo_with_trl.ipynb:21-23](), [finetuning/notebooks/cpt_text_completion_with_unsloth.ipynb:16-17]()

---

## Dataset Pipeline and Preprocessing

Title: "Dataset_Transformation_Pipeline"
```mermaid
graph TB
    subgraph "Dataset_Transformation_Pipeline"
        RAW["load_dataset<br/>HuggingFace Hub"]
        FORMAT["to_conversational_dpo<br/>apply_chat_template"]
        MAP["dataset.map<br/>batched=True"]
        COLLATOR["DataCollatorForCompletionOnlyLM<br/>UnslothVisionDataCollator"]
    end
    
    RAW --> FORMAT
    FORMAT --> MAP
    MAP --> COLLATOR
```

- **Chat Templates**: SFT and DPO workflows apply standard chat templates to structure conversational turns into prompt/response pairs [finetuning/notebooks/dpo_with_trl.ipynb:200-205]().
- **Raw Text CPT**: Text completion pipelines require only a single `"text"` column for unsupervised next-token prediction [finetuning/notebooks/cpt_text_completion_with_unsloth.ipynb:146-146]().

Sources: [finetuning/notebooks/dpo_with_trl.ipynb:200-205](), [finetuning/notebooks/cpt_text_completion_with_unsloth.ipynb:146-146]()

---

## Model Export and Edge Deployment

Upon training completion, notebooks export weights into deployment-ready formats:
- **LoRA Adapters**: Saved via `model.save_pretrained()` for Hugging Face Hub hosting [finetuning/notebooks/sft_with_unsloth.ipynb:30-77]().
- **GGUF Export**: Generated via `model.save_pretrained_gguf()` to target local runtimes like `llama.cpp`, `Ollama`, and `LM Studio` [grpo_for_verifiable_tasks.ipynb:56-65]().
- **Edge Runtimes**: Exported bundles integrate directly with Android and iOS applications utilizing the LEAP Edge SDK [finetuning/notebooks/sft_with_unsloth.ipynb:38-43]().

Sources: [finetuning/notebooks/sft_with_unsloth.ipynb:30-77](), [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:34-83]()

---

# Page: Development Tooling

# Development Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [finetuning/clean_notebooks.sh](finetuning/clean_notebooks.sh)
- [finetuning/remove_widget_metadata.py](finetuning/remove_widget_metadata.py)

</details>



This document covers the development tools and automation for maintaining clean, reproducible fine-tuning notebooks in the repository. These tools ensure that Jupyter notebooks remain free of unnecessary metadata that can cause merge conflicts and bloat version control history.

For information about the fine-tuning notebooks themselves, see [5.2 Notebook Workflows](). For optimization techniques used in fine-tuning, see [5.4 Optimization Techniques]().

---

## Purpose and Scope

The fine-tuning workflow in this repository relies on Jupyter notebooks that are frequently executed in Google Colab or local environments. These notebooks can accumulate metadata that is not essential to their functionality but creates noise in version control. The development tooling addresses this by:

1.  **Automated Cleaning**: Removing widget metadata from notebooks before commits.
2.  **Pre-commit Integration**: Enforcing clean notebooks through git hooks.
3.  **Reproducible State**: Ensuring notebooks in the repository are in a consistent, minimal state.

---

## Problem Statement: Widget Metadata Pollution

Jupyter notebooks, particularly when executed in interactive environments like Google Colab, accumulate metadata about widget states. This metadata is stored in the notebook's JSON structure under the `widgets` key and includes serialized state for interactive UI components.

**Issues with Widget Metadata:**

| Issue | Impact |
| :--- | :--- |
| **Unnecessary Size** | Adds kilobytes to hundreds of kilobytes per notebook. |
| **Merge Conflicts** | Changes on every execution cause conflicts between contributors. |
| **Non-Deterministic** | Widget state varies based on execution environment. |
| **Privacy Risk** | May contain paths, environment variables, or session data. |
| **Irreproducibility** | Makes it difficult to track meaningful changes to notebook logic. |

The widget metadata provides no value for users who clone the repository and execute the notebooks, as widgets are rebuilt dynamically during execution.

**Sources:** [finetuning/remove_widget_metadata.py:15-17]()

---

## Tooling Architecture

The development tooling consists of three components working together to maintain clean notebooks:

**Tooling Execution Flow**
```mermaid
graph TB
    subgraph "DeveloperWorkflow"
        ["EDIT: Developer edits notebooks/*.ipynb"]
        ["COMMIT: git commit"]
        ["STAGE: git add notebooks/*.ipynb"]
    end
    
    subgraph "PreCommitSystem"
        ["HOOK: pre-commit hook .pre-commit-config.yaml"]
        ["TRIGGER: Detects notebook changes ^finetuning/notebooks/.*\.ipynb$"]
        ["EXECUTE: Execute cleaning script"]
    end
    
    subgraph "CleaningScript"
        ["SCRIPT: remove_widget_metadata.py"]
        ["FIND: Find all .ipynb files Path('./notebooks').glob('*.ipynb')"]
        ["PARSE: Parse notebook JSON nbformat.read()"]
        ["CHECK: Check for 'widgets' key nb.metadata"]
        ["REMOVE: Delete widgets metadata del nb.metadata['widgets']"]
        ["WRITE: Write cleaned notebook nbformat.write()"]
        ["EXIT: Exit with code 1 if changes made"]
    end
    
    subgraph "GitOperations"
        ["RESTAGE: Re-stage modified files"]
        ["PROCEED: Proceed with commit"]
    end
    
    "EDIT" --> "STAGE"
    "STAGE" --> "COMMIT"
    "COMMIT" --> "HOOK"
    "HOOK" --> "TRIGGER"
    "TRIGGER" --> "EXECUTE"
    "EXECUTE" --> "SCRIPT"
    "SCRIPT" --> "FIND"
    "FIND" --> "PARSE"
    "PARSE" --> "CHECK"
    "CHECK" --> "REMOVE"
    "REMOVE" --> "WRITE"
    "WRITE" --> "EXIT"
    "EXIT" --> "RESTAGE"
    "RESTAGE" --> "PROCEED"
```

**Sources:** [.pre-commit-config.yaml:1-9](), [finetuning/remove_widget_metadata.py:1-30]()

---

## Component Details

### Pre-commit Hook Configuration

The repository uses the `pre-commit` framework to automatically trigger notebook cleaning before commits. The configuration is defined in [.pre-commit-config.yaml:1-9]().

**Hook Definition Mapping**
```mermaid
graph LR
    ["CONFIG: .pre-commit-config.yaml"]
    ["REPO: repo: local"]
    ["HOOK: id: clean-finetuning-notebooks"]
    ["NAME: name: Remove widget metadata"]
    ["ENTRY: entry: bash -c 'cd finetuning && uv run...'"]
    ["LANG: language: system"]
    ["FILES: files: ^finetuning/notebooks/.*\.ipynb$"]
    ["PASS: pass_filenames: false"]
    
    "CONFIG" --> "REPO"
    "REPO" --> "HOOK"
    "HOOK" --> "NAME"
    "HOOK" --> "ENTRY"
    "HOOK" --> "LANG"
    "HOOK" --> "FILES"
    "HOOK" --> "PASS"
```

**Configuration Details:**

| Field | Value | Purpose |
| :--- | :--- | :--- |
| `repo` | `local` | Hook runs locally (not fetched from remote). |
| `id` | `clean-finetuning-notebooks` | Unique identifier for this hook. |
| `entry` | `bash -c 'cd finetuning && uv run --with nbformat python remove_widget_metadata.py'` | Command executed on trigger. |
| `language` | `system` | Uses system shell to execute command. |
| `files` | `^finetuning/notebooks/.*\.ipynb$` | Regex pattern matching notebook files. |
| `pass_filenames` | `false` | Script finds files itself, not passed by pre-commit. |

The `entry` command uses `uv run --with nbformat` [.pre-commit-config.yaml:6]() to ensure the `nbformat` package is available without requiring a full virtual environment setup. This approach installs `nbformat` temporarily if not present and executes the script in an isolated environment.

**Sources:** [.pre-commit-config.yaml:1-9]()

---

### Notebook Cleaning Script

The core cleaning logic is implemented in [finetuning/remove_widget_metadata.py:1-30](). The script follows a simple pipeline:

**Logic Flow in remove_widget_metadata.py**
```mermaid
graph TB
    ["START: Script execution"]
    ["GLOB: Find notebooks Path('./notebooks').glob('*.ipynb')"]
    ["LOOP: For each notebook"]
    ["READ: nbformat.read(notebook, as_version=4)"]
    ["CHECK: 'widgets' in nb.metadata?"]
    ["DELETE: del nb.metadata['widgets']"]
    ["WRITE: nbformat.write(nb, file)"]
    ["PRINT_REMOVED: print('Removed widget metadata')"]
    ["SET_FLAG: changes_made = True"]
    ["PRINT_NONE: print('No widget metadata')"]
    ["NEXT: Next notebook"]
    ["EXIT: changes_made?"]
    ["EXIT_1: sys.exit(1)"]
    ["EXIT_0: sys.exit(0)"]
    
    "START" --> "GLOB"
    "GLOB" --> "LOOP"
    "LOOP" --> "READ"
    "READ" --> "CHECK"
    "CHECK" -->|Yes| "DELETE"
    "DELETE" --> "WRITE"
    "WRITE" --> "PRINT_REMOVED"
    "PRINT_REMOVED" --> "SET_FLAG"
    "SET_FLAG" --> "NEXT"
    "CHECK" -->|No| "PRINT_NONE"
    "PRINT_NONE" --> "NEXT"
    "NEXT" --> "LOOP"
    "LOOP" --> "EXIT"
    "EXIT" -->|True| "EXIT_1"
    "EXIT" -->|False| "EXIT_0"
```

**Key Implementation Details:**

1.  **File Discovery** [finetuning/remove_widget_metadata.py:6](): Uses `Path('./notebooks').glob('*.ipynb')` to find all notebooks in the directory.
2.  **Metadata Check** [finetuning/remove_widget_metadata.py:16](): Checks for the `'widgets'` key in the `nb.metadata` dictionary.
3.  **Exit Code Strategy** [finetuning/remove_widget_metadata.py:29-30](): Exits with code `1` if changes were made to signal `pre-commit` to re-stage the modified files.
4.  **nbformat Library** [finetuning/remove_widget_metadata.py:13](): Uses `nbformat.read(f, as_version=4)` for consistent parsing.

**Sources:** [finetuning/remove_widget_metadata.py:1-30]()

---

### Manual Cleaning Script

For manual execution outside of the pre-commit flow, a convenience shell script is provided at [finetuning/clean_notebooks.sh:1-2]().

```bash
#!/bin/bash
uv run --with nbformat remove_widget_metadata.py
```

This script can be run directly from the `finetuning/` directory and uses the same `uv run` mechanism as the pre-commit hook.

**Sources:** [finetuning/clean_notebooks.sh:1-2]()

---

## Setup Instructions

### Installing Pre-commit Hooks

To enable automatic notebook cleaning, developers must install the pre-commit hooks:

```bash
# Install pre-commit (if not already installed)
pip install pre-commit

# Install the hooks defined in .pre-commit-config.yaml
pre-commit install
```

### First-Time Repository Setup

When cloning the repository for the first time:

```bash
git clone https://github.com/Liquid4All/cookbook.git
cd cookbook
pre-commit install
```

To clean all notebooks in the repository manually:

```bash
cd finetuning
./clean_notebooks.sh
git add notebooks/*.ipynb
git commit -m "Clean notebook metadata"
```

---

## Developer Workflow

### Normal Commit Flow

**Sequence of Automated Cleaning**
```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git"
    participant Hook as "Pre-commit Hook"
    participant Script as "remove_widget_metadata.py"
    participant Files as "Notebook Files"
    
    Dev->>Files: Edit notebooks in Colab/local
    Dev->>Git: git add notebooks/*.ipynb
    Dev->>Git: git commit -m "message"
    Git->>Hook: Trigger pre-commit hook
    Hook->>Script: Execute cleaning script
    Script->>Files: Read notebooks
    Script->>Files: Check for widget metadata
    alt Widget metadata found
        Script->>Files: Remove widgets key
        Script->>Files: Write cleaned notebooks
        Script->>Hook: Exit code 1 (changes made)
        Hook->>Git: Re-stage modified files
        Hook->>Git: Proceed with commit
        Git->>Dev: Commit successful
    else No widget metadata
        Script->>Hook: Exit code 0 (no changes)
        Hook->>Git: Proceed with commit
        Git->>Dev: Commit successful
    end
```

### When Hook Makes Changes

If the pre-commit hook modifies notebooks, the exit code `1` from [finetuning/remove_widget_metadata.py:29-30]() signals the framework to re-stage the files. This ensures the version stored in the repository is always the cleaned version, regardless of what was on the developer's disk.

**Sources:** [finetuning/remove_widget_metadata.py:28-30](), [.pre-commit-config.yaml:1-9]()

---

## Technical Details

### Notebook JSON Structure

The cleaning script targets the `metadata` object within the notebook JSON.

| Widget Metadata Type | Description | Size Impact |
| :--- | :--- | :--- |
| `application/vnd.jupyter.widget-state+json` | Serialized widget state. | 10-500 KB |
| `application/vnd.jupyter.widget-view+json` | Widget view configurations. | 5-50 KB |

The cleaning script removes the entire `widgets` dictionary at [finetuning/remove_widget_metadata.py:17](), preserving all other metadata fields.

**Sources:** [finetuning/remove_widget_metadata.py:15-17]()

### File Pattern Matching

The hook's file pattern [.pre-commit-config.yaml:8]() uses regex to target specific files:

```yaml
files: ^finetuning/notebooks/.*\.ipynb$
```

This ensures the hook only runs for notebook files in the `finetuning/notebooks/` directory.

**Sources:** [.pre-commit-config.yaml:8]()

---

## Summary

The development tooling for fine-tuning workflows consists of:

1.  **Pre-commit Hook** [.pre-commit-config.yaml:1-9](): Automatically triggers cleaning on commit.
2.  **Cleaning Script** [finetuning/remove_widget_metadata.py:1-30](): Removes widget metadata from notebooks.
3.  **Manual Script** [finetuning/clean_notebooks.sh:1-2](): Convenience wrapper for manual execution.

**Sources:** [.pre-commit-config.yaml:1-9](), [finetuning/remove_widget_metadata.py:1-30](), [finetuning/clean_notebooks.sh:1-2]()

---

# Page: Optimization Techniques

# Optimization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/vision-capabilities/lfm25_vl_image_understanding.ipynb](examples/vision-capabilities/lfm25_vl_image_understanding.ipynb)
- [finetuning/notebooks/dpo_with_trl.ipynb](finetuning/notebooks/dpo_with_trl.ipynb)
- [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb](finetuning/notebooks/grpo_for_verifiable_tasks.ipynb)
- [finetuning/notebooks/sft_for_vision_language_model.ipynb](finetuning/notebooks/sft_for_vision_language_model.ipynb)
- [finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb](finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb)

</details>



## Purpose and Scope
Efficient training and deployment of Liquid Foundation Models (LFMs) on consumer hardware require a suite of optimization techniques to manage memory (VRAM) constraints and compute requirements. This page documents the implementation of **LoRA**, **QLoRA**, **Quantization**, **Flash Attention**, **Liger kernels**, and **Unsloth** optimizations within the cookbook. These techniques enable fine-tuning models like `LFM2.5-1.2B` or `LFM2.5-VL-1.6B` on single consumer GPUs, such as the NVIDIA T4 available in free Google Colab instances [finetuning/notebooks/sft_for_vision_language_model.ipynb:11-13]().

Sources: [finetuning/notebooks/sft_for_vision_language_model.ipynb:11-13]()

---

## Parameter-Efficient Fine-Tuning (PEFT)
The primary method for reducing memory overhead during training is Parameter-Efficient Fine-Tuning, specifically through Low-Rank Adaptation (LoRA).

### LoRA and QLoRA
Instead of updating all weights in the model, LoRA injects trainable low-rank matrices into the transformer layers. When combined with 4-bit quantization of the base model via `bitsandbytes`, this is referred to as **QLoRA**, which reduces memory consumption for both inference and training [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:112-113]().

**Key Implementation Details:**
- **Rank (`r`)**: Determines the capacity of the adapter. Higher values increase capacity but consume more VRAM.
- **Alpha (`lora_alpha`)**: A scaling factor for the low-rank matrices, typically set equal to `r` in Unsloth implementations to maintain training stability.
- **Target Modules**: Adapters are applied to key linear layers such as projection matrices and attention modules using `FastVisionModel.get_peft_model()` [finetuning/notebooks/sft_for_vision_language_model.ipynb:165-170]().

### Data Flow: From Base Model to LoRA Adapter
The following diagram illustrates how the `PEFT` library wraps the base `LFM` model to enable efficient training by adding low-rank paths alongside frozen weights.

**Diagram: LoRA Adapter Integration**
```mermaid
graph TD
    subgraph "Base_Model_Frozen"
        W["Pre-trainedWeightsW"]
    end

    subgraph "LoRA_Adapter_Trainable"
        A["LowRankMatrixA"]
        B["LowRankMatrixB"]
        Scale["AlphaRankScaling"]
    end

    Input["InputX"] --> W
    Input --> A
    A --> B
    B --> Scale
    
    W --> Sum["Output=(W*X)+(B*A*X*Scale)"]
    Scale --> Sum
    Sum --> NextLayer["NextTransformerLayer"]
```
Sources: [finetuning/notebooks/sft_for_vision_language_model.ipynb:165-175](), [finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb:218-240]()

---

## Unsloth Optimizations
The `Unsloth` library provides specialized kernels and patching mechanisms that significantly accelerate training and reduce memory usage for LFMs [finetuning/notebooks/sft_for_vision_language_model.ipynb:93-94]().

### Performance Gains
- **Memory Efficiency**: Uses approximately 60% less VRAM during training [finetuning/notebooks/sft_for_vision_language_model.ipynb:93-94]().
- **Speed**: Enables up to 2x faster training through optimized backpropagation kernels [finetuning/notebooks/sft_for_vision_language_model.ipynb:93-94]().
- **Context Length**: Extended context support is available through specialized patching [finetuning/notebooks/sft_for_vision_language_model.ipynb:131-131]().

### Natural Language to Code Entity Mapping
The following diagram bridges the optimization concepts discussed in natural language to their concrete Python symbols and classes used in the codebase.

**Diagram: Optimization Concept to Code Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Quant["4-bit Quantization"]
        NL_Fast["Fast Model Patching"]
        NL_Train["Efficient Training"]
    end

    subgraph "CodeEntitySpace"
        CE_Bits["bitsandbytes"]
        CE_Unsloth["unsloth.FastVisionModel"]
        CE_TRL["trl.GRPOTrainer"]
    end

    NL_Quant --> CE_Bits
    NL_Fast --> CE_Unsloth
    NL_Train --> CE_TRL
```
Sources: [finetuning/notebooks/sft_for_vision_language_model.ipynb:48-50](), [finetuning/notebooks/sft_for_vision_language_model.ipynb:129-134](), [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:113-113]()

---

## Hardware Acceleration & Quantization

### Flash Attention & Liger Kernels
Flash Attention 2 and `liger_kernel` are utilized to speed up the attention mechanism, cross-entropy loss computation, and reduce memory growth relative to sequence length [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:113-140]().

### Quantization Formats
Models are optimized for different deployment targets using various quantization schemes:
- **Training**: 4-bit (via `bitsandbytes`) to fit in consumer GPU VRAM [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:112-113]().
- **Deployment**:
    - **GGUF**: Used for `llama.cpp` and local inference [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:56-60]().
    - **WebGPU/ONNX**: Used for in-browser execution with `ONNX Runtime` [examples/vision-capabilities/lfm25_vl_image_understanding.ipynb:10-15]().

### Memory/Platform Compatibility Matrix

| Hardware | Optimization Technique | Supported Models |
|----------|------------------------|------------------|
| **NVIDIA T4 (16GB)** | QLoRA + Unsloth | LFM2.5-1.2B, LFM2.5-VL-1.6B [finetuning/notebooks/sft_for_vision_language_model.ipynb:11-18]() |
| **Apple Silicon** | MLX / LEAP SDK | All LFM2/2.5 variants [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:52-54]() |
| **Browser (WebGPU)** | ONNX Quantized | LFM2.5-Audio-1.5B, LFM2.5-VL-1.6B [examples/vision-capabilities/lfm25_vl_image_understanding.ipynb:10-15]() |

Sources: [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:52-60](), [finetuning/notebooks/sft_for_vision_language_model.ipynb:11-18]()

---

## Summary of Optimization Entities
The following table associates natural language optimization concepts with their specific code implementation points in the cookbook.

| Concept | File Reference | Code Implementation / Usage |
|---------|----------------|-----------------------------|
| **Memory Efficiency** | [finetuning/notebooks/sft_for_vision_language_model.ipynb:93-94]() | `Unsloth` patching for ~60% less VRAM |
| **Training Speed** | [finetuning/notebooks/sft_for_vision_language_model.ipynb:93-94]() | Fast kernels for accelerated fine-tuning |
| **Quantization** | [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:112-113]() | `bitsandbytes` for reduced memory consumption |
| **LoRA Configuration** | [finetuning/notebooks/sft_for_vision_language_model.ipynb:165-170]() | `FastVisionModel.get_peft_model` |
| **Attention Optimization** | [finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb:197-198]() | `attn_implementation="flash_attention_2"` |
| **Efficient Kernels** | [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:113-113]() | `liger_kernel` for optimized training loops |

Sources: [finetuning/notebooks/sft_for_vision_language_model.ipynb:93-170](), [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:112-113]()

---

# Page: Advanced Fine-Tuning Examples

# Advanced Fine-Tuning Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/browser-control/.envrc](examples/browser-control/.envrc)
- [examples/browser-control/.python-version](examples/browser-control/.python-version)
- [examples/browser-control/Makefile](examples/browser-control/Makefile)
- [examples/browser-control/README.md](examples/browser-control/README.md)
- [examples/browser-control/configs/functiongemma_270m.yaml](examples/browser-control/configs/functiongemma_270m.yaml)
- [examples/browser-control/configs/lfm2_350m.yaml](examples/browser-control/configs/lfm2_350m.yaml)
- [examples/browser-control/configs/lfm2_350m_book_flight.yaml](examples/browser-control/configs/lfm2_350m_book_flight.yaml)
- [examples/browser-control/configs/lfm2_350m_debug.yaml](examples/browser-control/configs/lfm2_350m_debug.yaml)
- [examples/browser-control/configs/lfm2_350m_lora.yaml](examples/browser-control/configs/lfm2_350m_lora.yaml)
- [examples/browser-control/media/3_components.jpg](examples/browser-control/media/3_components.jpg)
- [examples/car-maker-identification/.python-version](examples/car-maker-identification/.python-version)
- [examples/car-maker-identification/Makefile](examples/car-maker-identification/Makefile)
- [examples/car-maker-identification/configs/eval_lfm_1.6B_raw_generation.yaml](examples/car-maker-identification/configs/eval_lfm_1.6B_raw_generation.yaml)
- [examples/car-maker-identification/configs/eval_lfm_1.6B_structured_generation.yaml](examples/car-maker-identification/configs/eval_lfm_1.6B_structured_generation.yaml)
- [examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_100.yaml](examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_100.yaml)
- [examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_1000.yaml](examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_1000.yaml)
- [examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_200.yaml](examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_200.yaml)
- [examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_500.yaml](examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_500.yaml)
- [examples/car-maker-identification/configs/eval_lfm_3B_raw_generation.yaml](examples/car-maker-identification/configs/eval_lfm_3B_raw_generation.yaml)
- [examples/car-maker-identification/configs/eval_lfm_3B_structured_generation.yaml](examples/car-maker-identification/configs/eval_lfm_3B_structured_generation.yaml)
- [examples/satellite-vlm/README.md](examples/satellite-vlm/README.md)
- [examples/satellite-vlm/assets/demo.png](examples/satellite-vlm/assets/demo.png)
- [examples/satellite-vlm/assets/hackathon_banner.jpeg](examples/satellite-vlm/assets/hackathon_banner.jpeg)
- [examples/satellite-vlm/configs/vrsbench_full_eval.yaml](examples/satellite-vlm/configs/vrsbench_full_eval.yaml)
- [examples/satellite-vlm/configs/vrsbench_multitask.yaml](examples/satellite-vlm/configs/vrsbench_multitask.yaml)
- [examples/satellite-vlm/configs/vrsbench_multitask_modal.yaml](examples/satellite-vlm/configs/vrsbench_multitask_modal.yaml)
- [examples/satellite-vlm/configs/vrsbench_vqa_modal.yaml](examples/satellite-vlm/configs/vrsbench_vqa_modal.yaml)
- [examples/satellite-vlm/prepare_vrsbench.py](examples/satellite-vlm/prepare_vrsbench.py)
- [examples/satellite-vlm/pyproject.toml](examples/satellite-vlm/pyproject.toml)

</details>



This section provides a high-level overview of specialized fine-tuning workflows that leverage Liquid Foundation Models (LFMs) for complex, domain-specific tasks. These workflows utilize **Modal** for serverless GPU compute [examples/satellite-vlm/README.md:6-6]() and frameworks like `leap-finetune` [examples/satellite-vlm/README.md:5-5]() to achieve high-performance results across multimodal, reinforcement learning, encoder classification, and audio domains.

---

## Browser Control with GRPO

Browser control enables a language model to navigate websites by generating structured sequences of actions (clicks, typing, scrolling) to achieve user-specified goals [examples/browser-control/README.md:21-23](). Because collecting expert demonstrations for every possible web path is impractical [examples/browser-control/README.md:60-62](), the workflow employs **Group Relative Policy Optimization (GRPO)** reinforcement learning [examples/browser-control/README.md:114-116]() backed by **BrowserGym** and **OpenEnv** Docker environments [examples/browser-control/README.md:87-95](). 

For comprehensive details on environment setup, reward calculation via Playwright [examples/browser-control/README.md:81-86](), and training configurations, see [Browser Control with GRPO](#5.5.1).

### RL Training Architecture

The training loop connects user goals to environment states and policy updates through the GRPO algorithm.

**Diagram: Browser Control GRPO Training Loop**

```mermaid
graph TD
    subgraph "Code Entity Space"
        LFM["LFM2-350M_Policy"]
        GRPO["GRPO_Algorithm"]
        BGYM["BrowserGym_Environment"]
        OENV["OpenEnv_Container"]
    end

    subgraph "Natural Language Space"
        Goal["User_Goal_Description"]
        Reward["Verifiable_Reward_Signal"]
    end

    Goal --> BGYM
    LFM -- "Action_Completion" --> BGYM
    BGYM -- "DOM_State" --> LFM
    BGYM -- "Task_Success" --> Reward
    Reward -- "Sparse_Feedback" --> GRPO
    GRPO -- "Weight_Update" --> LFM
    BGYM -- "Managed_By" --> OENV
```
Sources: [examples/browser-control/README.md:71-79](), [examples/browser-control/README.md:87-93]()

---

## Satellite and Wildfire VLM Fine-Tuning

Earth observation workflows fine-tune Vision-Language Models like `LFM2.5-VL-450M` on satellite imagery datasets such as **VRSBench** (covering Visual Question Answering, visual grounding, and captioning) [examples/satellite-vlm/README.md:3-10]() and Sentinel-2 wildfire prevention datasets. Heavy data preprocessing and training tasks run on serverless Modal H100 GPU containers [examples/satellite-vlm/README.md:24-30]().

For end-to-end instructions on running `prepare_vrsbench.py` [examples/satellite-vlm/prepare_vrsbench.py:1-19](), multi-task configurations [examples/satellite-vlm/configs/vrsbench_multitask.yaml:1-62](), and evaluation metrics, see [Satellite and Wildfire VLM Fine-Tuning](#5.5.2).

### Data Pipeline and Compute Flow

**Diagram: Modal VLM Training Pipeline**

```mermaid
sequenceDiagram
    participant Local as "Local_CLI"
    participant Prep as "Modal_DataPrep_CPU"
    participant Vol as "Modal_Volume_SatelliteVLM"
    participant Train as "Modal_Training_H100"

    Local->>Prep: "run_prepare_vrsbench()"
    Prep->>Vol: "write_jsonl_and_images()"
    Local->>Train: "leap_finetune_cli()"
    Train->>Vol: "read_training_samples()"
    Train->>Train: "execute_sft()"
    Train->>Vol: "save_model_checkpoints()"
    Local->>Vol: "retrieve_checkpoints()"
```
Sources: [examples/satellite-vlm/README.md:48-68](), [examples/satellite-vlm/prepare_vrsbench.py:35-37]()

---

## Audio Model Fine-Tuning for Function Calling

This workflow fine-tunes `LFM2.5-Audio-1.5B` on the **OHF-Voice** dataset to map spoken Home Assistant commands directly to structured function calls, bypassing intermediate text transcription. The pipeline covers audio preprocessing, multimodal projector (`mmproj`) integration, Modal A100 training, GGUF quantization, and browser-based push-to-talk evaluation.

For complete coverage of function call syntax, evaluation metrics (format compliance, argument accuracy), and inference wrappers, see [Audio Model Fine-Tuning for Function Calling](#5.5.3).

Sources: [examples/satellite-vlm/README.md:1-6]()

---

## Manufacturing QA VLM Fine-Tuning

Industrial quality assurance workflows apply Parameter-Efficient Fine-Tuning (PEFT) with LoRA to `LFM2.5-VL-450M` for tasks such as car maker identification and visual defect detection. Orchestrated via Modal GPU cloud [examples/vlm-example/src/vlm_example/finetune.py:27-32](), the system uses model-agnostic evaluation configs and structured YAML definitions.

For details on dataset collate functions, trainer integration, and configuration parameters, see [Manufacturing QA VLM Fine-Tuning](#5.5.4).

### Training Components

**Diagram: Manufacturing QA VLM Components**

```mermaid
graph LR
    subgraph "Code Entity Space"
        FT["finetune_function"]
        CCF["create_collate_fn"]
        SFTT["SFTTrainer"]
        LD["load_dataset"]
        LMP["load_model_and_processor"]
    end

    subgraph "Modal Infrastructure"
        DV["Datasets_Volume"]
        MV["Models_Volume"]
        CV["Checkpoints_Volume"]
    end

    FT --> LD
    FT --> LMP
    FT --> SFTT
    SFTT --> CCF
    LD -.-> DV
    LMP -.-> MV
    SFTT -.-> CV
```
Sources: [examples/vlm-example/src/vlm_example/finetune.py:27-76](), [examples/vlm-example/src/vlm_example/finetune.py:157-165]()

---

## Encoder Fine-Tuning for Document Classification

Bidirectional encoder models such as `LFM2.5-Encoder` require specialized fine-tuning approaches compared to generative autoregressive models. This workflow covers long-document multi-label classification using `DocumentClassifier`, padding-aware mean pooling, threshold tuning, and YAML-driven experiment configurations.

For implementation details on training loops, inference paths (`predict.py`), and metric evaluation, see [Encoder Fine-Tuning for Document Classification](#5.5.5).

Sources: [examples/satellite-vlm/README.md:1-10]()

---

# Page: Browser Control with GRPO

# Browser Control with GRPO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/audio-transcription-cli/src/audio_transcription_cli/text_cleaner.py](examples/audio-transcription-cli/src/audio_transcription_cli/text_cleaner.py)
- [examples/browser-control/.envrc](examples/browser-control/.envrc)
- [examples/browser-control/.python-version](examples/browser-control/.python-version)
- [examples/browser-control/Makefile](examples/browser-control/Makefile)
- [examples/browser-control/README.md](examples/browser-control/README.md)
- [examples/browser-control/configs/functiongemma_270m.yaml](examples/browser-control/configs/functiongemma_270m.yaml)
- [examples/browser-control/configs/lfm2_350m.yaml](examples/browser-control/configs/lfm2_350m.yaml)
- [examples/browser-control/configs/lfm2_350m_book_flight.yaml](examples/browser-control/configs/lfm2_350m_book_flight.yaml)
- [examples/browser-control/configs/lfm2_350m_debug.yaml](examples/browser-control/configs/lfm2_350m_debug.yaml)
- [examples/browser-control/configs/lfm2_350m_lora.yaml](examples/browser-control/configs/lfm2_350m_lora.yaml)
- [examples/browser-control/media/3_components.jpg](examples/browser-control/media/3_components.jpg)
- [examples/browser-control/src/browser_control/evaluate.py](examples/browser-control/src/browser_control/evaluate.py)
- [examples/car-maker-identification/src/car_maker_identification/evaluate.py](examples/car-maker-identification/src/car_maker_identification/evaluate.py)
- [examples/voice-chat/src/voice_chat/audio_example.py](examples/voice-chat/src/voice_chat/audio_example.py)

</details>



This page documents the implementation and fine-tuning workflow for training **LFM2-350M** to perform browser control tasks. Browser control is the ability of a language model to navigate websites by generating sequences of actions (clicks, typing, scrolling) based on a user-specified goal `[examples/browser-control/README.md:21-23]`.

This implementation utilizes **Group Relative Policy Optimization (GRPO)** to optimize the model's performance in a verifiable environment, specifically **BrowserGym** via the **OpenEnv** framework `[examples/browser-control/README.md:87-95]`.

## Architecture and Training Paradigm

Reinforcement Learning (RL) is preferred over Supervised Fine-Tuning (SFT) for browser control because task completion can be verified programmatically (e.g., via Playwright), providing sparse but reliable rewards `[examples/browser-control/README.md:51-62]`. LFM2-350M acts as the **policy**, observing the environment state and outputting text-based actions `[examples/browser-control/README.md:71-75]`.

### System Components

The training framework consists of three primary building blocks:
1.  **The Environment**: BrowserGym (via OpenEnv), providing benchmarks like Mini World of Bits++ (MiniWoB) `[examples/browser-control/README.md:87-100]`.
2.  **The Algorithm**: GRPO, which adjusts model parameters based on relative rewards across multiple rollouts for the same prompt `[examples/browser-control/README.md:114-125]`.
3.  **The Policy**: LFM2-350M, a compact and efficient model capable of processing the page Document Object Model (DOM) or accessibility tree `[examples/browser-control/README.md:13-13]`.

### Data Flow: Environment to Model

The following diagram illustrates how the model interacts with the browser environment during evaluation and training, mapping natural language objectives and accessibility trees to concrete code execution pathways.

**Browser Control Interaction Loop**
```mermaid
graph TD
    subgraph "Environment Space (BrowserGym/OpenEnv)"
        ENV["BrowserGymEnv"]
        DOM["DOM / Accessibility Tree"]
        SCREEN["Screenshot"]
    end

    subgraph "Code Entity Space (examples/browser-control/src/browser_control/evaluate.py)"
        EP["test_click_in_browsergym()"]
        PROMPT["make_user_prompt()"]
        PARSE["parse_action()"]
    end

    subgraph "Model Space"
        LFM["LFM2-350M"]
    end

    ENV -->|Observation| EP
    EP -->|Extract axtree_txt| PROMPT
    PROMPT -->|Formatted Text| LFM
    LFM -->|Generated Text| PARSE
    PARSE -->|Action String| EP
    EP -->|BrowserGymAction| ENV
```
Sources: `[examples/browser-control/src/browser_control/evaluate.py:57-113]`, `[examples/browser-control/src/browser_control/evaluate.py:1-1]`

## Implementation Details

### Observation and Action Space
The model processes the environment state primarily through the **Accessibility Tree** (truncated to fit context limits) `[examples/browser-control/src/browser_control/evaluate.py:38-42]`. 

Actions are generated as single-line strings following the BrowserGym API:
*   `click(bid)`: Click element with specific ID.
*   `fill(bid, text)`: Input text into a field.
*   `noop()`: Do nothing.
*   `scroll(direction)`: Navigate the page.

### Configuration Management
Training and evaluation are driven by YAML configuration files. These define model parameters, environment URLs, and RL hyperparameters.

| Parameter | Description | Source |
| :--- | :--- | :--- |
| `model_name` | The base model (e.g., `LiquidAI/LFM2-350M`) | `[examples/browser-control/configs/lfm2_350m.yaml:9]()` |
| `system_prompt` | Instructions defining the action space and format | `[examples/browser-control/configs/lfm2_350m.yaml:11-30]()` |
| `num_generations` | Number of rollouts per prompt for GRPO | `[examples/browser-control/configs/lfm2_350m.yaml:46]()` |
| `vllm_mode` | Inference acceleration setting (e.g., `colocate`) | `[examples/browser-control/configs/lfm2_350m.yaml:51]()` |

Sources: `[examples/browser-control/configs/lfm2_350m.yaml:9]`, `[examples/browser-control/configs/lfm2_350m.yaml:11-30]`, `[examples/browser-control/configs/lfm2_350m.yaml:46]`, `[examples/browser-control/configs/lfm2_350m.yaml:51]`

### Key Functions

*   `make_user_prompt()`: Constructs the prompt using the current step number, goal, accessibility tree, and any previous action errors `[examples/browser-control/src/browser_control/evaluate.py:28-46]()`.
*   `parse_action()`: Extracts the first valid BrowserGym action from the model's text response `[examples/browser-control/src/browser_control/evaluate.py:17-27]()`.
*   `test_click_in_browsergym()`: The main evaluation loop that resets the environment and iterates through steps until the task is done or `max_steps` is reached `[examples/browser-control/src/browser_control/evaluate.py:57-113]()`.

Sources: `[examples/browser-control/src/browser_control/evaluate.py:28-46]`, `[examples/browser-control/src/browser_control/evaluate.py:17-27]`, `[examples/browser-control/src/browser_control/evaluate.py:57-113]`

## Training Workflow

The training is designed to run on **Modal** for serverless GPU compute, coordinated through local `Makefile` commands.

**Training Execution Flow**
```mermaid
graph LR
    subgraph "Execution Entrypoint"
        CMD["Makefile: fine-tune"]
    end

    subgraph "Serverless Infrastructure"
        MODAL["Modal App"]
        FT["src.browser_control.fine_tune"]
    end

    subgraph "RL Training Pipeline"
        GRPO["GRPO Reinforcement Learning"]
        BG["BrowserGym (Remote HF Space)"]
        LFM["LFM2-350M Model Weights"]
    end

    CMD -->|uv run modal| MODAL
    MODAL -->|Config| FT
    FT -->|Algorithm| GRPO
    GRPO -->|Environment Rollouts| BG
    BG -->|Rewards & Feedback| GRPO
    GRPO -->|Update Weights| LFM
```
Sources: `[examples/browser-control/Makefile:1-2]`, `[examples/browser-control/configs/lfm2_350m.yaml:33-53]`

### Training Modes
1.  **Full Fine-Tuning**: Updates all parameters of LFM2-350M for maximum performance `[examples/browser-control/configs/lfm2_350m.yaml:1-2]()`.
2.  **LoRA (Parameter Efficient)**: Uses Low-Rank Adaptation to train a subset of weights, reducing VRAM requirements `[examples/browser-control/README.md:17-17]()`.

Sources: `[examples/browser-control/configs/lfm2_350m.yaml:1-2]`, `[examples/browser-control/README.md:17-17]`

## Evaluation and Media
During evaluation, the system captures screenshots of each step to visualize the agent's trajectory. These are saved to a local media directory using `save_screenshot()` `[examples/browser-control/src/browser_control/evaluate.py:48-55]`.

Sources: `[examples/browser-control/src/browser_control/evaluate.py:48-55]`, `[examples/browser-control/README.md]`, `[examples/browser-control/configs/lfm2_350m.yaml]`

---

# Page: Satellite and Wildfire VLM Fine-Tuning

# Satellite and Wildfire VLM Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/satellite-vlm/README.md](examples/satellite-vlm/README.md)
- [examples/satellite-vlm/assets/demo.png](examples/satellite-vlm/assets/demo.png)
- [examples/satellite-vlm/assets/hackathon_banner.jpeg](examples/satellite-vlm/assets/hackathon_banner.jpeg)
- [examples/satellite-vlm/configs/vrsbench_full_eval.yaml](examples/satellite-vlm/configs/vrsbench_full_eval.yaml)
- [examples/satellite-vlm/configs/vrsbench_multitask.yaml](examples/satellite-vlm/configs/vrsbench_multitask.yaml)
- [examples/satellite-vlm/configs/vrsbench_multitask_modal.yaml](examples/satellite-vlm/configs/vrsbench_multitask_modal.yaml)
- [examples/satellite-vlm/configs/vrsbench_vqa_modal.yaml](examples/satellite-vlm/configs/vrsbench_vqa_modal.yaml)
- [examples/satellite-vlm/prepare_vrsbench.py](examples/satellite-vlm/prepare_vrsbench.py)
- [examples/satellite-vlm/pyproject.toml](examples/satellite-vlm/pyproject.toml)
- [examples/wildfire-prevention/.gitignore](examples/wildfire-prevention/.gitignore)
- [examples/wildfire-prevention/README.md](examples/wildfire-prevention/README.md)
- [examples/wildfire-prevention/app/app.py](examples/wildfire-prevention/app/app.py)
- [examples/wildfire-prevention/app/eval_compare.py](examples/wildfire-prevention/app/eval_compare.py)
- [examples/wildfire-prevention/assets/attica_greece_rgb.png](examples/wildfire-prevention/assets/attica_greece_rgb.png)
- [examples/wildfire-prevention/assets/attica_greece_swir.png](examples/wildfire-prevention/assets/attica_greece_swir.png)
- [examples/wildfire-prevention/assets/attica_greece_t00.png](examples/wildfire-prevention/assets/attica_greece_t00.png)
- [examples/wildfire-prevention/assets/attica_greece_t00_swir.png](examples/wildfire-prevention/assets/attica_greece_t00_swir.png)
- [examples/wildfire-prevention/assets/attica_greece_t01.png](examples/wildfire-prevention/assets/attica_greece_t01.png)
- [examples/wildfire-prevention/assets/attica_greece_t01_swir.png](examples/wildfire-prevention/assets/attica_greece_t01_swir.png)

</details>



This page documents end-to-end Vision-Language Model (VLM) fine-tuning workflows specifically optimized for satellite imagery. It covers two primary implementations: the general-purpose **VRSBench** satellite-vlm example using `leap-finetune`, and a specialized **Wildfire Prevention** system using `LFM2.5-VL-450M` with Sentinel-2 multispectral imagery, SimSat simulation, Claude-labeled datasets, and Modal H100 serverless training.

Sources: [examples/satellite-vlm/README.md:1-11](), [examples/wildfire-prevention/README.md:1-6]()

---

## 1. VRSBench Satellite VLM Fine-Tuning

The VRSBench workflow provides a complete training and evaluation pipeline for three core satellite imagery tasks using Liquid AI's `leap-finetune` framework [examples/satellite-vlm/README.md:1-10]():
- **VQA (Visual Question Answering):** Answering questions about satellite imagery (123K QA pairs).
- **Visual Grounding:** Detecting and localizing objects with bounding boxes (52K references).
- **Captioning:** Generating detailed descriptions of satellite scenes (29K captions).

### Data Flow and Serverless Infrastructure
To avoid local GPU requirements, the system executes heavy data preparation and model training inside **Modal** containers and Modal volumes (`satellite-vlm`), while local commands simply submit jobs and stream logs [examples/satellite-vlm/README.md:16-47]().

**VRSBench Training Pipeline (Natural Language to Code Entity Space)**
```mermaid
sequenceDiagram
    participant Local as "Local: CLI / leap-finetune"
    participant DataPrep as "Modal CPU: prepare_vrsbench.py"
    participant HF as "HuggingFace Hub (VRSBench)"
    participant Vol as "Modal Volume: satellite-vlm"
    participant Train as "Modal H100: leap-finetune"

    Local->>DataPrep: uv run python prepare_vrsbench.py --task all --modal
    DataPrep->>HF: Download ~12GB dataset
    HF-->>DataPrep: Raw images & annotations
    DataPrep->>Vol: Write JSONL + images to /satellite-vlm/
    
    Local->>Train: uv run leap-finetune ../configs/vrsbench_multitask_modal.yaml
    Train->>Vol: Read training samples from volume
    Vol-->>Train: Images + JSONL
    Train->>Vol: Save checkpoints to /outputs/
    
    Local->>Vol: modal volume get satellite-vlm
    Vol-->>Local: Download model checkpoints
```
Sources: [examples/satellite-vlm/README.md:27-68]()

### Task Formats and Evaluation Metrics
The grounding task utilizes a JSON bounding box format with 0-1 normalized coordinates, matching the pretraining format of `LFM2.5-VL-450M` [examples/satellite-vlm/README.md:106-115]().

| Task | Input/Output Structure | Evaluation Metric | Code / Config Reference |
| :--- | :--- | :--- | :--- |
| **VQA** | Standard question-answer text | `short_answer` (case-insensitive substring match) | `configs/vrsbench_vqa_modal.yaml` [examples/satellite-vlm/README.md:120-124]() |
| **Grounding** | `[{"label": str, "bbox": [x1,y1,x2,y2]}]` | `grounding_iou` (IoU@0.5 threshold) | `configs/vrsbench_multitask_modal.yaml` [examples/satellite-vlm/README.md:108-125]() |
| **Captioning** | Natural language descriptions | `CIDEr` or `BLEU` | `configs/vrsbench_multitask.yaml` [examples/satellite-vlm/README.md:126-126]() |

Sources: [examples/satellite-vlm/README.md:106-128]()

---

## 2. Wildfire Prevention System

The wildfire prevention example demonstrates a domain-specific application of `LFM2.5-VL-450M` designed to run directly on-board a satellite (in orbit), solving the bandwidth bottleneck of downlinking hundreds of megabytes of raw multispectral imagery to Earth [examples/wildfire-prevention/README.md:1-149]().

### System Architecture & Proof of Concept
The local development and simulation stack integrates **SimSat** (Docker container modeling satellite orbital position and fetching Sentinel-2 STAC imagery), a Python watch loop (`predict.py`), and a local inference server running `LFM2.5-VL-450M` [examples/wildfire-prevention/README.md:153-157]().

**Wildfire System Logic Space to Code Entity Space**
```mermaid
flowchart LR
    subgraph Satellite["🛰️ On-Board Satellite Environment"]
        SimSat["SimSat (Docker)<br/>examples/wildfire-prevention/"]
        Predict["predict.py<br/>(Watch Loop)"]
        LFM["LFM2.5-VL-450M<br/>(llama-server)"]
        
        SimSat -->|"Position + Images"| Predict
        Predict -->|"RGB + SWIR Bytes"| LFM
        LFM -->|"Risk JSON Payload"| Predict
    end

    subgraph Earth["🌍 Ground Control & Analysis"]
        DB[("wildfire.db<br/>(SQLite DB via db.py)")]
        UI["app.py<br/>(Streamlit Dashboard)"]
        Eval["eval_compare.py<br/>(Comparison UI)"]
    end

    Predict -->|"INSERT prediction row"| DB
    DB <--> UI
    DB <--> Eval
```
Sources: [examples/wildfire-prevention/README.md:159-177](), [examples/wildfire-prevention/app/app.py:15-19](), [examples/wildfire-prevention/app/eval_compare.py:16-17]()

### Multispectral Data Processing
The pipeline processes two distinct Sentinel-2 band combinations per geographical tile to detect fuel indicators:
1. **RGB (B4-B3-B2):** Natural color for urban structure, water bodies, and terrain morphology [examples/wildfire-prevention/README.md:55-55]().
2. **SWIR (B12-B8-B4):** Shortwave Infrared for vegetation moisture stress and dryness assessment [examples/wildfire-prevention/README.md:56-56]().

Sources: [examples/wildfire-prevention/README.md:53-57]()

### Application Components and Database
* **Database & Initialization:** Managed via `wildfire_prevention.db` (`init_db`, `fetch_all`), storing risk levels (`low`, `medium`, `high`), binary fuel flags (`dry_vegetation_present`, `urban_interface`, `steep_terrain`, `water_body_present`), and metadata [examples/wildfire-prevention/app/app.py:15-18]().
* **Streamlit Risk Map (`app/app.py`):** Provides PyDeck-based geographic visualization and Plotly time-series charts displaying per-tile and region-average risk scores over time [examples/wildfire-prevention/app/app.py:11-182]().
* **Evaluation Framework (`app/eval_compare.py`):** Enables side-by-side evaluation runs, calculating JSON validity rates, 3x3 confusion matrices for `risk_level`, field accuracy metrics, and latency statistics [examples/wildfire-prevention/app/eval_compare.py:1-136]().

Sources: [examples/wildfire-prevention/app/app.py:1-190](), [examples/wildfire-prevention/app/eval_compare.py:1-136]()

---

# Page: Audio Model Fine-Tuning for Function Calling

# Audio Model Fine-Tuning for Function Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/voice-assistant/.env.example](examples/voice-assistant/.env.example)
- [examples/voice-assistant/.gitignore](examples/voice-assistant/.gitignore)
- [examples/voice-assistant/.python-version](examples/voice-assistant/.python-version)
- [examples/voice-assistant/CLAUDE.md](examples/voice-assistant/CLAUDE.md)
- [examples/voice-assistant/CONTEXT.md](examples/voice-assistant/CONTEXT.md)
- [examples/voice-assistant/README.md](examples/voice-assistant/README.md)
- [examples/voice-assistant/configs/baseline.yaml](examples/voice-assistant/configs/baseline.yaml)
- [examples/voice-assistant/configs/demo.yaml](examples/voice-assistant/configs/demo.yaml)
- [examples/voice-assistant/configs/finetuned-f16.yaml](examples/voice-assistant/configs/finetuned-f16.yaml)
- [examples/voice-assistant/configs/finetuned-q4.yaml](examples/voice-assistant/configs/finetuned-q4.yaml)

</details>



This page documents the end-to-end workflow for fine-tuning `LiquidAI/LFM2.5-Audio-1.5B` to map spoken Home Assistant commands directly to pipe-delimited function calls. This approach eliminates the traditional multi-step pipeline (Speech-to-Text -> Natural Language Understanding -> Tool Execution) in favor of a direct "audio-in, function-out" architecture [examples/voice-assistant/README.md:1-7]().

## Overview and Architecture

The implementation leverages the multimodal capabilities of LFM2.5-Audio, where a single backbone processes interleaved text and audio tokens [examples/voice-assistant/README.md:122-127](). By fine-tuning on the **OHF-Voice dataset**, the model learns to emit structured strings like `HassStartTimer|$minutes=5|$name=oven` directly from raw 24 kHz WAV audio [examples/voice-assistant/CONTEXT.md:7-12]().

### Data Flow: Natural Language to Code Entity

The following diagram illustrates how spoken natural language is transformed into a structured "Code Entity" (the Function Call) which can be parsed by home automation systems.

**Spoken Command to Function Call Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Space (Audio)"
        A["'turn on the fan in the living room'"] -- "24 kHz WAV" --> B["LFM2.5-Audio-1.5B"]
    end

    subgraph "Code Entity Space (Structured String)"
        B -- "Direct Inference" --> C["HassTurnOn|$area=living room|$domain=fan"]
        C -- "parse_call()" --> D["Function: HassTurnOn"]
        C -- "parse_call()" --> E["Args: {area: 'living room', domain: 'fan'}"]
    end

    style B stroke-width:4px
```
Sources: [examples/voice-assistant/README.md:12-19](), [examples/voice-assistant/scripts/eval.py:40-40]()

## Dataset: OHF-Voice

The training uses `LiquidAI/OHF-Voice-audio-20260504`, consisting of 55,302 (audio, function call) pairs [examples/voice-assistant/CONTEXT.md:7-8]().
*   **Function Signatures**: 41 closed-set operations (e.g., `HassStartTimer`, `HassLightSet`) [examples/voice-assistant/CONTEXT.md:15-17]().
*   **Arguments**: Key-value pairs in the format `$name=value` [examples/voice-assistant/CONTEXT.md:19-21]().
*   **Split**: A deterministic 95/5 train/test split is used to prevent overlap [examples/voice-assistant/README.md:97-105]().

Sources: [examples/voice-assistant/CONTEXT.md:7-21](), [examples/voice-assistant/README.md:97-118]()

## Fine-Tuning Workflow

The fine-tuning process is orchestrated using **Modal** for serverless GPU compute, typically requiring an A100-80GB for approximately 20 minutes [examples/voice-assistant/README.md:59-60]().

### Training and Quantization Pipeline

**Training and Deployment Lifecycle**
```mermaid
sequenceDiagram
    participant D as "OHF-Voice Dataset"
    participant T as "scripts/train.py (Modal A100)"
    participant Q as "scripts/quantize.py"
    participant L as "llama.cpp (audio-mtmd branch)"
    participant E as "scripts/eval.py"

    D->>T: "Load 52k training samples"
    T->>T: "SFT: LFM2.5-Audio-1.5B"
    T->>Q: "Export model.safetensors"
    Q->>L: "convert_hf_to_gguf.py (LM backbone)"
    Q->>L: "convert_hf_to_gguf.py --mmproj (Audio Encoder)"
    L->>Q: "GGUF Artifacts"
    Q->>E: "Deploy to llama-liquid-audio-server"
```
Sources: [examples/voice-assistant/scripts/quantize.py:5-18](), [examples/voice-assistant/README.md:21-34]()

## Quantization and Artifacts

Inference requires a "GGUF set" consisting of four primary files [examples/voice-assistant/scripts/quantize.py:16-18]():
1.  **Language Model GGUF**: The main LFM backbone (F16, Q8_0, or Q4_0).
2.  **Mmproj GGUF**: The multimodal projector containing the audio encoder and adapter [examples/voice-assistant/CONTEXT.md:31-33]().
3.  **Vocoder GGUF**: Required for the audio generation pipeline (though not used for text-only output).
4.  **Tokenizer GGUF**: For text processing.

Sources: [examples/voice-assistant/scripts/quantize.py:5-28](), [examples/voice-assistant/CONTEXT.md:31-33]()

## Evaluation Methodology

Performance is measured against a **Baseline mode** (unmodified model in ASR mode) using three layered metrics on a stratified **Eval subset** (~410 samples) [examples/voice-assistant/CONTEXT.md:23-51]().

| Metric | Definition |
| :--- | :--- |
| **Format Compliance** | Fraction of predictions that parse as a valid `Func|Args` string [examples/voice-assistant/CONTEXT.md:43-45](). |
| **Function-name Accuracy** | Fraction of parseable predictions where the signature matches ground truth [examples/voice-assistant/CONTEXT.md:46-48](). |
| **Argument Accuracy** | Fraction of correct functions where all `$key=value` pairs match exactly [examples/voice-assistant/CONTEXT.md:49-51](). |

The evaluation script `scripts/eval.py` boots a local `llama-liquid-audio-server`, which is a custom build of `llama.cpp` with audio multimodal support [examples/voice-assistant/scripts/eval.py:41-41](), [examples/voice-assistant/README.md:131-137]().

Sources: [examples/voice-assistant/CONTEXT.md:39-51](), [examples/voice-assistant/scripts/eval.py:183-193](), [examples/voice-assistant/README.md:131-137]()

## Browser Demo (Push-to-Talk)

The final step is a browser-based demo that utilizes a local server to provide real-time interaction.
*   **Frontend**: A web interface that captures audio via the MediaDevices API.
*   **Proxy**: A wrapper (configured in `configs/demo.yaml`) that serves the static frontend and proxies streaming completions from the `llama-liquid-audio-server` [examples/voice-assistant/configs/demo.yaml:9-10]().
*   **Behavior**: The user holds a key (e.g., Space), speaks a command, and the model streams the raw function-call output, which is then rendered as a UI card [examples/voice-assistant/README.md:8-10]().

Sources: [examples/voice-assistant/configs/demo.yaml:1-23](), [examples/voice-assistant/README.md:8-10]()

---

# Page: Manufacturing QA VLM Fine-Tuning

# Manufacturing QA VLM Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/car-maker-identification/.python-version](examples/car-maker-identification/.python-version)
- [examples/car-maker-identification/Makefile](examples/car-maker-identification/Makefile)
- [examples/car-maker-identification/README.md](examples/car-maker-identification/README.md)
- [examples/car-maker-identification/configs/eval_lfm_1.6B_raw_generation.yaml](examples/car-maker-identification/configs/eval_lfm_1.6B_raw_generation.yaml)
- [examples/car-maker-identification/configs/eval_lfm_1.6B_structured_generation.yaml](examples/car-maker-identification/configs/eval_lfm_1.6B_structured_generation.yaml)
- [examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_100.yaml](examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_100.yaml)
- [examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_1000.yaml](examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_1000.yaml)
- [examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_200.yaml](examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_200.yaml)
- [examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_500.yaml](examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_500.yaml)
- [examples/car-maker-identification/configs/eval_lfm_3B_raw_generation.yaml](examples/car-maker-identification/configs/eval_lfm_3B_raw_generation.yaml)
- [examples/car-maker-identification/configs/eval_lfm_3B_structured_generation.yaml](examples/car-maker-identification/configs/eval_lfm_3B_structured_generation.yaml)
- [examples/invoice-parser/README.md](examples/invoice-parser/README.md)
- [examples/invoice-parser/invoices/castlewater1.png](examples/invoice-parser/invoices/castlewater1.png)
- [examples/leap-slogan-example-ios/README.md](examples/leap-slogan-example-ios/README.md)

</details>



This page documents the car-maker-identification example, demonstrating a complete workflow for fine-tuning Vision-Language Models (VLMs) for manufacturing quality assurance and industrial classification tasks. The implementation utilizes Low-Rank Adaptation (LoRA), serverless GPU compute via Modal, and a model-agnostic evaluation framework.

Sources: [examples/car-maker-identification/README.md:1-6]()

## Overview and Purpose

In manufacturing environments, identifying specific components or brand markers is a common requirement for automated quality inspection. This example provides a systematic approach to:
1.  **Baseline Evaluation**: Assessing pre-trained LFM2-VL models on domain-specific data using `src.car_maker_identification.evaluate` [examples/car-maker-identification/Makefile:1-2]().
2.  **Structured Generation**: Using constrained decoding to enforce valid classification outputs.
3.  **Parameter-Efficient Fine-Tuning**: Improving accuracy using LoRA via `src.car_maker_identification.fine_tune` [examples/car-maker-identification/Makefile:7-8]().

Sources: [examples/car-maker-identification/README.md:26-34](), [examples/car-maker-identification/Makefile:1-8]()

## System Architecture

The workflow is designed to be model-agnostic, supporting various sizes of the LFM2-VL family (450M, 1.6B, and 3B parameters). It bridges high-level configuration (`EvaluationConfig` and YAML configs) with low-level inference and training execution.

### Logic Flow Diagram
The following diagram illustrates the data flow from raw dataset to fine-tuned model evaluation, mapping natural language objectives directly to code entities.

**Manufacturing QA Fine-Tuning Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RawImageDataset"] --> B["EvaluationConfig"]
        C["YAMLConfigFiles"] --> B
    end

    subgraph "CodeEntitySpace"
        B --> D["src.car_maker_identification.evaluate"]
        B --> E["src.car_maker_identification.fine_tune"]
        D --> F["load_model_and_processor()"]
        E --> G["setup_lora_config()"]
    end

    subgraph "EvaluationOutputSpace"
        F --> H["EvalReport"]
        G --> I["LoRAAdapters"]
        H --> J["WeightsAndBiasesLogs"]
        I --> K["FineTunedEvaluation"]
    end

    style D stroke-width:2px
    style E stroke-width:2px
```
Sources: [examples/car-maker-identification/README.md:153-165](), [examples/car-maker-identification/Makefile:1-8]()

## Key Implementation Components

### 1. Evaluation Framework
The evaluation logic is encapsulated in `src/car_maker_identification/evaluate.py`. It leverages Modal's serverless infrastructure to run benchmarks across different model variants specified via command-line arguments or Make targets [examples/car-maker-identification/Makefile:1-2]().

*   **Infrastructure**: Uses high-performance GPUs via Modal [examples/car-maker-identification/README.md:71-72]().
*   **Metric Tracking**: Integrates with Weights & Biases (`wandb`) to log accuracy and evaluation metrics [examples/car-maker-identification/README.md:73]().

Sources: [examples/car-maker-identification/README.md:71-75](), [examples/car-maker-identification/Makefile:1-2]()

### 2. Structured Generation
To ensure the VLM provides valid manufacturer names (and not conversational filler), the system supports structured output generation using Outlines.

*   **Mechanism**: Constrains the model's vocabulary to a predefined set of labels defined in configuration files like `configs/eval_lfm_3B_structured_generation.yaml` [examples/car-maker-identification/configs/eval_lfm_3B_structured_generation.yaml:5-6]().
*   **Impact**: Increases response consistency and overall classification accuracy [examples/car-maker-identification/README.md:31-32]().

Sources: [examples/car-maker-identification/README.md:30-32](), [examples/car-maker-identification/configs/eval_lfm_3B_structured_generation.yaml:1-6]()

### 3. Fine-Tuning with LoRA
Fine-tuning is performed to bridge the gap between general vision capabilities and specific industrial identification requirements.

*   **Approach**: Parameter-efficient fine-tuning (PEFT) using Low-Rank Adaptation (LoRA) to minimize VRAM requirements while maximizing performance [examples/car-maker-identification/README.md:32]().
*   **Configurations**: Provided for multiple scales (`finetune_lfm_450M.yaml`, `finetune_lfm_1.6B.yaml`, `finetune_lfm_3B.yaml`) [examples/car-maker-identification/README.md:57-62]().

Sources: [examples/car-maker-identification/README.md:32](), [examples/car-maker-identification/README.md:57-62]()

## Data and Configuration Space

The system relies on a clean separation between code and configuration. This allows for rapid experimentation without modifying the underlying inference or training logic.

**Configuration and Entity Mapping**
```mermaid
classDiagram
    class EvaluationConfig {
        +str model
        +str dataset
        +bool structured_generation
        +str system_prompt
        +int batch_size
        +from_yaml(file_name)
    }
    class EvalReport {
        +add_record(image, label, pred)
        +get_accuracy()
        +print_confusion_matrix()
        +to_csv()
    }
    class ModalInfrastructure {
        +get_modal_app()
        +get_volume()
        +get_docker_image()
    }
    EvaluationConfig --|> EvalReport : "drives"
    ModalInfrastructure --|> EvaluationConfig : "hosts"
```
Sources: [examples/car-maker-identification/configs/eval_lfm_3B_structured_generation.yaml:1-70]()

## Operational Workflow

### Setup and Environment
The project uses `uv` for dependency management and `Modal` for remote GPU execution [examples/car-maker-identification/README.md:69-72]().
1.  **Clone and Sync**: `uv sync` [examples/car-maker-identification/README.md:150]()
2.  **Modal Setup**: `uv run modal setup` [examples/car-maker-identification/README.md:108]()

### Execution Commands
Users can trigger different stages of the pipeline using `make` commands:

| Stage | Command | Purpose |
| :--- | :--- | :--- |
| **Baseline Eval** | `make evaluate config=eval_lfm_1.6B_raw_generation.yaml` | Evaluate out-of-the-box performance without structured generation. |
| **Structured Eval** | `make evaluate config=eval_lfm_1.6B_structured_generation.yaml` | Evaluate with constrained decoding. |
| **Fine-Tuning** | `make fine-tune config=finetune_lfm_1.6B.yaml` | Start LoRA training on Modal. |

Sources: [examples/car-maker-identification/Makefile:1-9](), [examples/car-maker-identification/README.md:43-62]()

## Summary of Dataset Requirements
A robust dataset for this QA task must satisfy:
*   **Accurate**: Labels must strictly match the expected manufacturer [examples/car-maker-identification/README.md:180-181]().
*   **Diverse**: Must include various angles, lighting conditions, and resolutions representing real-world operational environments [examples/car-maker-identification/README.md:157-158]().

Sources: [examples/car-maker-identification/README.md:157-181]()

---

# Page: Encoder Fine-Tuning for Document Classification

# Encoder Fine-Tuning for Document Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lfm-encoder-classification/.gitignore](examples/lfm-encoder-classification/.gitignore)
- [examples/lfm-encoder-classification/.python-version](examples/lfm-encoder-classification/.python-version)
- [examples/lfm-encoder-classification/Makefile](examples/lfm-encoder-classification/Makefile)
- [examples/lfm-encoder-classification/README.md](examples/lfm-encoder-classification/README.md)
- [examples/lfm-encoder-classification/config.ecthr-a.yaml](examples/lfm-encoder-classification/config.ecthr-a.yaml)
- [examples/lfm-encoder-classification/config.yaml](examples/lfm-encoder-classification/config.yaml)
- [examples/lfm-encoder-classification/predict.py](examples/lfm-encoder-classification/predict.py)
- [examples/lfm-encoder-classification/pyproject.toml](examples/lfm-encoder-classification/pyproject.toml)
- [examples/lfm-encoder-classification/sample_data/test.jsonl](examples/lfm-encoder-classification/sample_data/test.jsonl)
- [examples/lfm-encoder-classification/sample_data/train.jsonl](examples/lfm-encoder-classification/sample_data/train.jsonl)
- [examples/lfm-encoder-classification/sample_data/validation.jsonl](examples/lfm-encoder-classification/sample_data/validation.jsonl)
- [examples/lfm-encoder-classification/train.py](examples/lfm-encoder-classification/train.py)
- [examples/lfm-encoder-classification/uv.lock](examples/lfm-encoder-classification/uv.lock)

</details>



### Purpose and Scope
This section documents the `lfm-encoder-classification` example, which demonstrates how to fine-tune the bidirectional `LiquidAI/LFM2.5-Encoder-230M` and `LiquidAI/LFM2.5-Encoder-350M` models for long-document multi-label classification tasks supporting up to an 8,192-token context. The tutorial provides a complete, self-contained Python training and evaluation pipeline featuring padding-aware mean pooling, configurable YAML setups, multi-label metrics with threshold tuning, and a dedicated inference script.

Sources: `examples/lfm-encoder-classification/README.md:1-21`, `examples/lfm-encoder-classification/pyproject.toml:1-16`

---

## 1. Architecture and Data Flow

Unlike generative LFM models that generate text autoregressively, the LFM2.5-Encoder family is pretrained via masked language modeling. For classification, the example retains the bidirectional encoder backbone, leaves the masked-token prediction head unused, applies mean pooling over contextual token representations, and maps the pooled vector through a task-specific linear classifier head for each target label.

### High-Level Architecture Flow
```mermaid
flowchart LR
    A["Document"] --> B["LFM2.5BidirectionalEncoder"]
    B --> C["MeanPoolingLayer"]
    C --> D["LinearClassificationHead"]
    D --> E["MultiLabelLogits"]
```
Sources: `examples/lfm-encoder-classification/README.md:24-37`

### Natural Language Space to Code Entity Space: Training & Inference Architecture
The following diagram maps the conceptual document processing pipeline directly to the Python classes and functions implemented in `train.py` and `predict.py`.

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        Doc["Raw Document Text / JSONL File"]
        TargetLabels["Multi-Hot Target Labels"]
    end

    subgraph CodeSpace["Code Entity Space"]
        SplitLoader["load_splits() & document_text()"]
        MultiHot["multi_hot()"]
        Tokenizer["AutoTokenizer.from_pretrained()"]
        ModelCore["AutoModel (Backbone)"]
        ClassifierClass["DocumentClassifier"]
        TrainerLoop["Trainer (train.py)"]
        InferenceScript["predict.py"]
    end

    Doc --> SplitLoader
    TargetLabels --> MultiHot
    SplitLoader --> Tokenizer
    Tokenizer --> ModelCore
    ModelCore --> ClassifierClass
    ClassifierClass --> TrainerLoop
    ClassifierClass --> InferenceScript
```
Sources: `examples/lfm-encoder-classification/README.md:65-181`, `examples/lfm-encoder-classification/train.py:46-138`, `examples/lfm-encoder-classification/predict.py:24-65`

---

## 2. Configuration and Dataset Processing

The classification pipeline is controlled by declarative YAML configuration files (`config.yaml` for synthetic support tickets and `config.ecthr-a.yaml` for the European Court of Human Rights LexGLUE benchmark). 

### Configuration Schema and Parsing
The configuration specifies model references, dataset type (`json` or `huggingface`), column mappings, explicit target labels, and training hyperparameters.
* `load_config(path)`: Validates that configuration dictionaries contain required sections (`model`, `dataset`, `training`) and a non-empty list of unique target strings in `dataset.labels` [examples/lfm-encoder-classification/train.py:51-65]().
* `model_reference(config)`: Resolves local model paths or remote Hugging Face Hub IDs [examples/lfm-encoder-classification/train.py:68-76]().
* `load_splits(config)`: Dispatches loading logic for local JSONL files or Hugging Face datasets, ensuring required `train`, `validation`, and `test` splits and columns exist [examples/lfm-encoder-classification/train.py:79-98]().
* `document_text(value)`: Normalizes strings or lists of paragraph strings into a single unified document format separated by double newlines [examples/lfm-encoder-classification/train.py:101-108]().
* `multi_hot(values, labels, source_label_names)`: Converts string labels or integer Hugging Face `ClassLabel` IDs into binary multi-hot float vectors [examples/lfm-encoder-classification/train.py:111-137]().

Sources: `examples/lfm-encoder-classification/config.yaml:1-32`, `examples/lfm-encoder-classification/config.ecthr-a.yaml:1-36`, `examples/lfm-encoder-classification/train.py:46-138`

---

## 3. Training Pipeline and Metrics Tuning

Training is driven by `train.py`, which sets up binary cross-entropy with logits (`BCEWithLogitsLoss`) and leverages the Hugging Face `Trainer` API.

### Metrics and Threshold Optimization
* `compute_metrics()`: Evaluates model logits against ground-truth multi-hot targets by applying sigmoid transformations (`1.0 / (1.0 + np.exp(-np.clip(logits, -30, 30)))`) and thresholding [examples/lfm-encoder-classification/train.py:147-160]().
* Computes micro-averaged and macro-averaged precision, recall, and F1 scores, exact match accuracy, Hamming loss, and micro-average precision [examples/lfm-encoder-classification/train.py:162-182]().
* **Model Checkpoint**: The best validation checkpoint is selected using validation average precision, avoiding dependence on a rigid decision threshold during training selection [examples/lfm-encoder-classification/README.md:177-180]().

Sources: `examples/lfm-encoder-classification/README.md:163-181`, `examples/lfm-encoder-classification/train.py:143-182`

---

## 4. Inference Path

The inference workflow is encapsulated in `predict.py`, which loads a fine-tuned checkpoint, tokenizes input text, executes a forward pass under `torch.inference_mode()`, and applies optimized decision thresholds.

### Natural Language Space to Code Entity Space: Inference Flow
```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        InputText["CLI --text or --file Document"]
        OutputJson["JSON Output: predicted_labels & probabilities"]
    end

    subgraph CodeSpace["Code Entity Space"]
        ParseArgs["parse_args()"]
        LoadCfg["load_config() & model_reference()"]
        LoadTok["AutoTokenizer.from_pretrained()"]
        LoadMod["DocumentClassifier.load_checkpoint()"]
        TokenizerCall["tokenizer(text, return_tensors='pt')"]
        ForwardPass["model(**inputs) -> Sigmoid Probabilities"]
        Thresholding["Compare probability >= threshold"]
    end

    InputText --> ParseArgs
    ParseArgs --> LoadCfg
    LoadCfg --> LoadTok
    LoadCfg --> LoadMod
    LoadTok --> TokenizerCall
    LoadMod --> ForwardPass
    TokenizerCall --> ForwardPass
    ForwardPass --> Thresholding
    Thresholding --> OutputJson
```
Sources: `examples/lfm-encoder-classification/predict.py:15-65`, `examples/lfm-encoder-classification/train.py:51-76`

---

## 5. Execution and Automation

A `Makefile` simplifies task automation for dependency synchronization, training, single-document prediction, linting, and formatting.

| Makefile Target | Command Executed | Description |
| :--- | :--- | :--- |
| `train` | `uv run train.py --config $(CONFIG)` | Fine-tunes, validates, tunes thresholds, and evaluates test split [examples/lfm-encoder-classification/Makefile:6-7]() |
| `predict` | `uv run predict.py --config $(CONFIG) --text "$(TEXT)"` | Runs single-document classification inference using the saved checkpoint [examples/lfm-encoder-classification/Makefile:9-10]() |
| `lint` | `uv run ruff check .` | Runs Ruff linter checks [examples/lfm-encoder-classification/Makefile:12-13]() |
| `format` | `uv run ruff format .` | Formats codebase using Ruff [examples/lfm-encoder-classification/Makefile:15-16]() |

Sources: `examples/lfm-encoder-classification/Makefile:1-17`, `examples/lfm-encoder-classification/README.md:45-64`

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/audio-transcription-cli/README.md](examples/audio-transcription-cli/README.md)
- [examples/audio-transcription-cli/examples.sh](examples/audio-transcription-cli/examples.sh)
- [examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py](examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/config.py](examples/audio-transcription-cli/src/audio_transcription_cli/config.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py](examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py)
- [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb](finetuning/notebooks/grpo_with_trl_ifstruct.ipynb)

</details>



## Purpose and Scope

This page catalogs ready-to-run example applications in the Liquid AI Cookbook repository (`examples/`) and associated SDK repositories [README.md:17-45](). These examples demonstrate LFM model capabilities across diverse platforms and use cases, ranging from local CLI utilities and serverless GPU services to mobile apps and in-browser WebGPU demos [README.md:17-85]().

As a parent page, this section provides a high-level overview of application categories and architectural patterns. For deep technical details, implementation specifics, and configuration guides, refer to the respective child pages:
- For command-line tools, see [Local CLI Tools](#6.1)
- For agentic workflows and tool execution, see [AI Agents and Tool Calling](#6.2)
- For Android and iOS mobile apps, see [Mobile Applications](#6.3)
- For client-side WebGPU browser applications, see [WebGPU Browser Demos](#6.4)
- For domain-specific and multi-model specialized apps, see [Specialized Applications](#6.5)

**Example Application Categories and Repository Locations**

```mermaid
graph TB
    subgraph "examples/"
        subgraph "Local CLI Tools"
            invoice["invoice-parser/<br/>Vision extraction pipeline"]
            audio_trans["audio-transcription-cli/<br/>ASR streaming"]
            meeting_sum["meeting-summarization/<br/>Transcript processing"]
        end
        
        subgraph "AI Agents"
            flight["flight-search-assistant/<br/>Tool calling workflow"]
            meeting_agent["meeting-intelligence-agent/<br/>Multi-tool orchestration"]
            localcowork["localcowork/<br/>MCP + dual-model system"]
            coding_asst["local-coding-assistant/<br/>Agentic IDE loop"]
            home_asst["home-assistant/<br/>IoT tool calling"]
        end
        
        subgraph "WebGPU Demos"
            audio_web["audio-webgpu-demo/<br/>Browser ASR+TTS"]
            vl_web["vl-webgpu-demo/<br/>Video captioning"]
            hand_voice["hand-voice-racer/<br/>MediaPipe game control"]
        end
        
        subgraph "Specialized Apps"
            car["audio-car-cockpit/<br/>Voice + CAN bus simulator"]
            voice_chat["voice-chat/<br/>Modal-based conversation"]
        end
    end
    
    subgraph "External: LeapSDK-Examples"
        subgraph "Android"
            leap_chat_a["LeapChat/MainActivity.kt"]
            audio_demo_a["LeapAudioDemo/MainActivity.kt"]
            vlm_a["VLMExample/MainActivity.kt"]
        end
        
        subgraph "iOS"
            leap_chat_i["LeapChatExample/ContentView.swift"]
            audio_demo_i["LeapAudioDemo/AudioManager.swift"]
            telco_i["TelcoTriage/Pipeline.swift"]
        end
    end
    
    invoice -->|"uses"| llama_cpp["llama-server<br/>GGUF inference"]
    audio_trans -->|"uses"| llama_cpp
    meeting_sum -->|"uses"| llama_cpp
    flight -->|"uses"| llama_cpp
    meeting_agent -->|"uses"| llama_cpp
    localcowork -->|"uses"| llama_cpp
    coding_asst -->|"uses"| llama_cpp
    home_asst -->|"uses"| llama_cpp
    
    audio_web -->|"uses"| onnx["ONNX Runtime Web<br/>WebGPU"]
    vl_web -->|"uses"| onnx
    hand_voice -->|"uses"| onnx
    
    leap_chat_a -->|"uses"| leap["LEAP SDK Runtime<br/>.bundle models"]
    audio_demo_a -->|"uses"| leap
    vlm_a -->|"uses"| leap
    leap_chat_i -->|"uses"| leap
    audio_demo_i -->|"uses"| leap
    telco_i -->|"uses"| leap
```

Sources: [README.md:31-84]()

## Application Categories

### Local CLI Tools

Command-line applications demonstrate local inference using `llama.cpp` and `llama-server` [README.md:31-38](). These tools execute entirely on local hardware without network dependencies or cloud API keys, providing fast processing for invoice data extraction, real-time audio transcription [README.md:7-16](), and meeting transcript summarization.

For detailed documentation, architecture guides, and execution parameters, see [Local CLI Tools](#6.1).

Sources: [README.md:31-40]()

### AI Agents and Tool Calling

Agentic workflows implement multi-step reasoning, dynamic tool routing, and iterative execution loops [README.md:39-42](). Applications in this category include flight search and booking [README.md:39-39](), meeting intelligence processors, Model Context Protocol (MCP) desktop orchestrators like `localcowork` [README.md:41-41](), home IoT assistants [README.md:42-42](), and readable coding assistants.

For detailed architecture, agent loop implementations, and benchmark metrics, see [AI Agents and Tool Calling](#6.2).

Sources: [README.md:31-45]()

### Mobile Applications

Native mobile apps leverage the LEAP SDK (`LeapSDK-Examples`) to execute LFM models directly on Android and iOS devices [README.md:59-84](). These applications highlight edge-first architectures, low-latency streaming responses, and enterprise reference implementations such as the Telco Triage support assistant [README.md:84-84]().

For platform-specific integration guides, UI wiring, and model bundling pipelines, see [Mobile Applications](#6.3).

Sources: [README.md:59-84]()

### WebGPU Browser Demos

Browser-based AI applications run LFM models entirely client-side using WebGPU and ONNX Runtime Web [README.md:46-58](). These zero-install demos provide instant access to speech recognition, text-to-speech, video captioning [examples/vl-webgpu-demo/README.md:42-42](), and interactive browser games controlled by hand gestures and voice commands [README.md:56-56]().

For browser runtime setup, model conversion, and performance optimization, see [WebGPU Browser Demos](#6.4).

Sources: [README.md:46-58](), [examples/audio-webgpu-demo/README.md:1-53](), [examples/vl-webgpu-demo/README.md:1-53]()

### Specialized Applications

Domain-specific applications combine multiple model modalities and serverless cloud execution. Examples include voice-controlled car cockpits integrating audio models with CAN-bus simulation [README.md:40-40](), bidirectional translation systems, and serverless voice chat applications powered by Modal [README.md:31-45]().

For comprehensive walkthroughs of specialized architectures, see [Specialized Applications](#6.5).

Sources: [README.md:31-45]()

## Example Application Architecture Patterns

**Code Entity Mapping: Applications to Core Components**

```mermaid
graph TB
    subgraph "Local CLI Applications"
        invoice_main["invoice-parser/main.py"]
        audio_cli["audio-transcription-cli/transcribe.py"]
        coding_asst_main["local-coding-assistant/main.py"]
    end
    
    subgraph "Agent Applications"
        flight_agent["flight-search-assistant/agent.py"]
        home_asst_main["home-assistant/main.py"]
        localcowork_main["localcowork/src-tauri/src/agent/"]
    end
    
    subgraph "WebGPU Applications"
        audio_web_main["audio-webgpu-demo/src/main.js"]
        vl_web_main["vl-webgpu-demo/src/main.js"]
        racer_main["hand-voice-racer/src/game.js"]
    end
    
    subgraph "Mobile Applications"
        android_main["LeapSDK-Examples/Android/*/MainActivity.kt"]
        ios_main["examples/telco-triage-ios/TelcoTriage/Pipeline.swift"]
    end
    
    subgraph "Inference Runtimes"
        llama_server["llama-server<br/>HTTP API"]
        llama_py["llama_cpp.Llama<br/>Python binding"]
        onnx_web["ort.InferenceSession<br/>ONNX Runtime Web"]
        leap_runtime["LeapModel<br/>LEAP SDK"]
    end
    
    invoice_main -->|"HTTP requests"| llama_server
    coding_asst_main -->|"HTTP requests"| llama_server
    localcowork_main -->|"HTTP requests"| llama_server
    
    audio_cli -->|"Direct calls"| llama_py
    flight_agent -->|"Direct calls"| llama_py
    
    audio_web_main -->|"WebGPU"| onnx_web
    vl_web_main -->|"WebGPU"| onnx_web
    racer_main -->|"WebGPU"| onnx_web
    
    android_main -->|"JNI"| leap_runtime
    ios_main -->|"Native binding"| leap_runtime
```

Sources: [README.md:31-84](), [examples/vl-webgpu-demo/README.md:130-139]()

**Application Complexity Tiers**

```mermaid
graph LR
    subgraph "Tier 1: Basic"
        T1A["audio-transcription-cli/transcribe.py"]
        T1B["LeapSDK-Examples/iOS/LeapSloganExample/"]
    end
    
    subgraph "Tier 2: Intermediate"
        T2A["invoice-parser/"]
        T2B["vl-webgpu-demo/"]
    end
    
    subgraph "Tier 3: Advanced"
        T3A["local-coding-assistant/"]
        T3B["home-assistant/"]
    end
    
    subgraph "Tier 4: Expert"
        T4A["localcowork/"]
        T4B["telco-triage-ios/"]
    end
```

Sources: [README.md:31-84](), [examples/vl-webgpu-demo/README.md:124-139]()

---

# Page: Local CLI Tools

# Local CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/flight-search-assistant/README.md](examples/flight-search-assistant/README.md)
- [examples/invoice-parser/CLAUDE.md](examples/invoice-parser/CLAUDE.md)
- [examples/invoice-parser/Makefile](examples/invoice-parser/Makefile)
- [examples/invoice-parser/PLAN.md](examples/invoice-parser/PLAN.md)
- [examples/invoice-parser/media/diagram.jpg](examples/invoice-parser/media/diagram.jpg)
- [examples/invoice-parser/pyproject.toml](examples/invoice-parser/pyproject.toml)
- [examples/invoice-parser/src/invoice_parser/invoice_file_handler.py](examples/invoice-parser/src/invoice_parser/invoice_file_handler.py)
- [examples/invoice-parser/src/invoice_parser/invoice_processor.py](examples/invoice-parser/src/invoice_parser/invoice_processor.py)
- [examples/invoice-parser/src/invoice_parser/llama_server.py](examples/invoice-parser/src/invoice_parser/llama_server.py)
- [examples/invoice-parser/src/invoice_parser/main.py](examples/invoice-parser/src/invoice_parser/main.py)
- [examples/invoice-parser/uv.lock](examples/invoice-parser/uv.lock)
- [examples/meeting-summarization/.python-version](examples/meeting-summarization/.python-version)
- [examples/meeting-summarization/README.md](examples/meeting-summarization/README.md)
- [examples/meeting-summarization/media/demo.gif](examples/meeting-summarization/media/demo.gif)
- [examples/meeting-summarization/pyproject.toml](examples/meeting-summarization/pyproject.toml)
- [examples/meeting-summarization/summarize.py](examples/meeting-summarization/summarize.py)
- [examples/meeting-summarization/transcripts/example_1.txt](examples/meeting-summarization/transcripts/example_1.txt)
- [examples/meeting-summarization/transcripts/example_2.txt](examples/meeting-summarization/transcripts/example_2.txt)
- [examples/meeting-summarization/transcripts/example_3.txt](examples/meeting-summarization/transcripts/example_3.txt)
- [examples/meeting-summarization/uv.lock](examples/meeting-summarization/uv.lock)

</details>



## Purpose and Scope

This document covers the command-line interface (CLI) tools in the `examples/` directory that demonstrate local AI inference using `llama.cpp`. These tools run entirely on your machine without requiring cloud services, API keys, or network connectivity.

The three CLI tools documented here are:
- [Invoice Parser](#6.1.1): Vision-language model for extracting structured data from invoice images [examples/invoice-parser/src/invoice_parser/main.py:62]().
- [Audio Transcription CLI](#6.1.2): Speech-to-text transcription using audio models.
- [Meeting Summarization](#6.1.3): Text summarization specialized for meeting transcripts [examples/meeting-summarization/summarize.py:1]().

For AI agents with tool calling capabilities, see [AI Agents and Tool Calling](#6.2). For deployment infrastructure details, see [llama.cpp Local Inference](#4.1).

Sources: [examples/invoice-parser/src/invoice_parser/main.py:60-66](), [examples/meeting-summarization/summarize.py:1-10]()

---

## Overview

These CLI tools demonstrate the **local-first inference** pattern where models run directly on the user's hardware. All three tools leverage `llama.cpp` as the inference engine but use different integration approaches:

| Tool | Model | Inference Method | Primary Use Case |
|------|-------|------------------|------------------|
| invoice-parser | `LFM2.5-VL-1.6B-GGUF:Q8_0` | `llama-server` (OpenAI-compatible API) | Structured data extraction from images [examples/invoice-parser/Makefile:4-4]() |
| audio-transcription-cli | `LFM2-Audio-1.5B` | `llama-lfm2-audio` (specialized binary) | Real-time audio-to-text |
| meeting-summarization | `LFM2-2.6B-Transcript-GGUF` | `llama_cpp.Llama` (Python bindings) | Text summarization with streaming [examples/meeting-summarization/summarize.py:11-62]() |

Sources: [examples/invoice-parser/Makefile:1-10](), [examples/meeting-summarization/summarize.py:11-62]()

### Local CLI Tools Ecosystem
```mermaid
graph TB
    subgraph "Local_CLI_Tools_Ecosystem"
        subgraph "Invoice_Parser"
            INV_CLI["invoice_parser/main.py"]
            INV_PROC["InvoiceProcessor"]
            INV_SERVER["llama_server.py:start_llama_server"]
            INV_MODEL["LFM2.5-VL-1.6B-GGUF:Q8_0"]
        end
        
        subgraph "Audio_Transcription"
            AUD_CLI["transcribe"]
            AUD_BIN["llama-lfm2-audio"]
            AUD_MODEL["LFM2-Audio-1.5B-Q8_0.gguf"]
        end
        
        subgraph "Meeting_Summarization"
            MEET_CLI["summarize.py:main"]
            MEET_LIB["llama_cpp.Llama"]
            MEET_MODEL["LFM2-2.6B-Transcript-GGUF"]
        end
    end
    
    INV_CLI --> INV_PROC
    INV_PROC --> INV_SERVER
    INV_SERVER --> INV_MODEL
    
    AUD_CLI --> AUD_BIN
    AUD_BIN --> AUD_MODEL
    
    MEET_CLI --> MEET_LIB
    MEET_LIB --> MEET_MODEL
    
    UV["uv"]
    LLAMACPP["llama.cpp"]
    
    UV -.-> INV_CLI
    UV -.-> AUD_CLI
    UV -.-> MEET_CLI
    
    LLAMACPP -.-> INV_SERVER
    LLAMACPP -.-> AUD_BIN
    LLAMACPP -.-> MEET_LIB
```
Sources: [examples/invoice-parser/src/invoice_parser/main.py:100-112](), [examples/invoice-parser/src/invoice_parser/llama_server.py:13-37](), [examples/meeting-summarization/summarize.py:21-62]()

---

## Common Architectural Patterns

### UV-Based Dependency Management
All three tools use [uv](https://docs.astral.sh/uv/) for Python dependency management, enabling zero-setup execution via inline script metadata or local `pyproject.toml` files [examples/invoice-parser/pyproject.toml:1-16](), [examples/meeting-summarization/summarize.py:3-9]().

### Integration Patterns
The tools demonstrate three approaches to bridging Natural Language Space to Code Entity Space via `llama.cpp`:

1.  **llama-server Pattern**: Spawns a background subprocess (`start_llama_server`) and communicates via an OpenAI-compatible HTTP client (`InvoiceProcessor`) [examples/invoice-parser/src/invoice_parser/llama_server.py:13-37](), [examples/invoice-parser/src/invoice_parser/invoice_processor.py:19-29]().
2.  **Custom Binary Pattern**: Executes a specialized audio binary `llama-lfm2-audio`.
3.  **Python Bindings Pattern**: Direct library calls using `llama_cpp.Llama` inside `load_model()` [examples/meeting-summarization/summarize.py:21-62]().

### Code Entity to Inference Bridge
```mermaid
graph LR
    subgraph "llama-server_Pattern"
        APP1["invoice_parser/main.py"] -->|"HTTP_POST"| SERVER["invoice_parser/llama_server.py:start_llama_server"]
        SERVER --> GGUF1["LFM2.5-VL-1.6B-GGUF"]
    end
    
    subgraph "Custom_Binary_Pattern"
        APP2["audio-transcription-cli"] -->|"subprocess"| BIN["llama-lfm2-audio"]
        BIN --> GGUF2["LFM2-Audio-1.5B-Q8_0.gguf"]
    end
    
    subgraph "Python_Bindings_Pattern"
        APP3["summarize.py:main"] -->|"Llama.create_chat_completion()"| LIB["llama_cpp.Llama"]
        LIB --> GGUF3["LFM2-2.6B-Transcript-GGUF"]
    end
```
Sources: [examples/invoice-parser/src/invoice_parser/llama_server.py:13-37](), [examples/invoice-parser/src/invoice_parser/main.py:100-112](), [examples/meeting-summarization/summarize.py:55-62](), [examples/meeting-summarization/summarize.py:136-145]()

---

## Invoice Parser (Section 6.1.1)

The invoice parser extracts structured payment data from invoice images using the `LFM2.5-VL-1.6B` vision-language model [examples/invoice-parser/Makefile:4-4](). It supports two modes defined in `main.py`:
- **Watch mode**: Monitors a directory via `watchdog` and automatically parses images as they land [examples/invoice-parser/src/invoice_parser/main.py:97-138]().
- **Process mode**: One-shot batch processing of specific files or folders with optional CSV output [examples/invoice-parser/src/invoice_parser/main.py:140-212]().

For details, see [Invoice Parser](#6.1.1).

Sources: [examples/invoice-parser/src/invoice_parser/main.py:69-212](), [examples/invoice-parser/Makefile:1-11]()

---

## Audio Transcription CLI (Section 6.1.2)

This tool provides real-time speech-to-text using `LFM2-Audio-1.5B`. It utilizes specialized `llama.cpp` builds released by Liquid AI to support audio modalities, including ASR (Automatic Speech Recognition) and TTS (Text-to-Speech).

For details, see [Audio Transcription CLI](#6.1.2).

Sources: [examples/invoice-parser/src/invoice_parser/main.py:60-66]()

---

## Meeting Summarization (Section 6.1.3)

The meeting summarization CLI uses `LFM2-2.6B-Transcript` to process long transcripts [examples/meeting-summarization/summarize.py:173-176](). It utilizes a large context window (`n_ctx=16384`) in `load_model()` to handle extended transcripts [examples/meeting-summarization/summarize.py:55-60](). The tool generates structured output including `TOPICS_DISCUSSED`, `EXECUTIVE_SUMMARY`, and `ACTION_ITEMS` via `create_chat_completion()` [examples/meeting-summarization/summarize.py:126-145]().

For details, see [Meeting Summarization](#6.1.3).

Sources: [examples/meeting-summarization/summarize.py:21-62](), [examples/meeting-summarization/summarize.py:126-156]()

---

## Deployment and Privacy

All tools prioritize **Local-First Inference**:
- **Zero Cloud Costs**: No API keys or usage fees are needed when running models locally [examples/invoice-parser/src/invoice_parser/invoice_processor.py:28]().
- **Privacy**: Input data (invoices, audio, transcripts) never leaves the local machine.
- **Latency**: No network round-trips; inference executes entirely on local CPU/GPU hardware via `llama.cpp`.

Sources: [examples/invoice-parser/src/invoice_parser/invoice_processor.py:28](), [examples/meeting-summarization/summarize.py:11-62]()

---

# Page: Invoice Parser

# Invoice Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/car-maker-identification/README.md](examples/car-maker-identification/README.md)
- [examples/flight-search-assistant/README.md](examples/flight-search-assistant/README.md)
- [examples/invoice-parser/CLAUDE.md](examples/invoice-parser/CLAUDE.md)
- [examples/invoice-parser/Makefile](examples/invoice-parser/Makefile)
- [examples/invoice-parser/PLAN.md](examples/invoice-parser/PLAN.md)
- [examples/invoice-parser/README.md](examples/invoice-parser/README.md)
- [examples/invoice-parser/invoices/castlewater1.png](examples/invoice-parser/invoices/castlewater1.png)
- [examples/invoice-parser/media/diagram.jpg](examples/invoice-parser/media/diagram.jpg)
- [examples/invoice-parser/pyproject.toml](examples/invoice-parser/pyproject.toml)
- [examples/invoice-parser/src/invoice_parser/invoice_file_handler.py](examples/invoice-parser/src/invoice_parser/invoice_file_handler.py)
- [examples/invoice-parser/src/invoice_parser/invoice_processor.py](examples/invoice-parser/src/invoice_parser/invoice_processor.py)
- [examples/invoice-parser/src/invoice_parser/llama_server.py](examples/invoice-parser/src/invoice_parser/llama_server.py)
- [examples/invoice-parser/src/invoice_parser/main.py](examples/invoice-parser/src/invoice_parser/main.py)
- [examples/invoice-parser/src/invoice_parser/table_printer.py](examples/invoice-parser/src/invoice_parser/table_printer.py)
- [examples/invoice-parser/uv.lock](examples/invoice-parser/uv.lock)
- [examples/leap-slogan-example-ios/README.md](examples/leap-slogan-example-ios/README.md)

</details>



The Invoice Parser is a command-line tool that extracts structured payment information from invoice images using local Vision-Language Model (VLM) inference (`LFM2.5-VL-1.6B`). It demonstrates a practical local-first AI application with no cloud costs, network latency, or data privacy concerns.

Sources: [examples/invoice-parser/README.md:1-36](), [examples/invoice-parser/src/invoice_parser/main.py:1-6]()

## Overview

The Invoice Parser processes invoice images (`.png`, `.jpg`, `.jpeg`, `.gif`, `.bmp`, `.tiff`, `.webp`) to extract:
- **Utility type** (electricity, water, gas, etc.)
- **Amount** (numeric value)
- **Currency** (USD, EUR, GBP, AUD, etc.)

Results can be displayed in the console as a formatted table or appended to a CSV file for expense tracking. The tool operates in two modes:
- **Watch mode**: Continuously monitors a directory and automatically processes new invoice images as they arrive.
- **Process mode**: One-shot processing of specific files or directories.

Sources: [examples/invoice-parser/src/invoice_parser/invoice_file_handler.py:18-28](), [examples/invoice-parser/src/invoice_parser/main.py:60-66](), [examples/invoice-parser/src/invoice_parser/invoice_processor.py:13-17]()

## System Architecture

The following diagram maps the high-level logic to the specific Python classes and functions responsible for execution.

### Logic to Code Entity Mapping
```mermaid
graph TB
    subgraph "CLI Entry Point [main.py]"
        CLI["cli()"]
        WATCH["watch()"]
        PROCESS["process()"]
    end
    
    subgraph "Inference Backend [llama_server.py]"
        START_SERVER["start_llama_server()"]
        WAIT_SERVER["wait_for_server()"]
        STOP_SERVER["stop_server()"]
        LLAMA_BIN["llama-server"]
    end
    
    subgraph "Data Extraction [invoice_processor.py]"
        PROC_CLASS["InvoiceProcessor"]
        IMG2TXT["image2text()"]
        SCHEMA["InvoiceData"]
    end
    
    subgraph "File Orchestration [invoice_file_handler.py]"
        HANDLER["InvoiceFileHandler"]
        PROC_INV["process_invoice()"]
        CSV_APP["append_to_csv()"]
    end
    
    CLI --> WATCH
    CLI --> PROCESS
    
    WATCH --> START_SERVER
    WATCH --> HANDLER
    
    PROCESS --> START_SERVER
    PROCESS --> PROC_INV
    
    HANDLER --> PROC_INV
    PROC_INV --> PROC_CLASS
    PROC_CLASS --> IMG2TXT
    
    IMG2TXT --> LLAMA_BIN
    LLAMA_BIN --> SCHEMA
    
    PROC_INV --> CSV_APP
    START_SERVER --> LLAMA_BIN
```
Sources: [examples/invoice-parser/src/invoice_parser/main.py:60-212](), [examples/invoice-parser/src/invoice_parser/invoice_processor.py:19-28](), [examples/invoice-parser/src/invoice_parser/llama_server.py:13-37](), [examples/invoice-parser/src/invoice_parser/invoice_file_handler.py:31-54]()

## Core Components

### CLI Subcommands
The application uses `click` to manage two operational modes. Both commands manage the lifecycle of a local `llama-server` instance.

| Command | Purpose | Key Parameters |
|---------|---------|----------------|
| `watch` | Continuous directory monitoring using `watchdog`. | `--dir`, `--image-model`, `--process-existing` |
| `process` | One-shot processing of files or folders. | `paths` (positional), `--image-model`, `--output` |

Sources: [examples/invoice-parser/src/invoice_parser/main.py:69-139](), [examples/invoice-parser/src/invoice_parser/main.py:140-212]()

### InvoiceProcessor and Data Model
The `InvoiceProcessor` handles communication with the inference backend using an OpenAI-compatible client (`OpenAI`) configured with a local `base_url`.

```mermaid
graph LR
    subgraph "InvoiceProcessor.image2text() Workflow"
        B64["base64.b64encode()"]
        MIME["mimetypes.guess_type()"]
        CLIENT["OpenAI.chat.completions.create()"]
        VALIDATE["InvoiceData.model_validate_json()"]
    end
    
    B64 --> CLIENT
    MIME --> CLIENT
    CLIENT --> VALIDATE
```

The `InvoiceData` Pydantic model defines the extraction schema:
- `utility`: `str` (e.g., "electricity") [examples/invoice-parser/src/invoice_parser/invoice_processor.py:14]()
- `amount`: `float` [examples/invoice-parser/src/invoice_parser/invoice_processor.py:15]()
- `currency`: `str` [examples/invoice-parser/src/invoice_parser/invoice_processor.py:16]()

Sources: [examples/invoice-parser/src/invoice_parser/invoice_processor.py:13-17](), [examples/invoice-parser/src/invoice_parser/invoice_processor.py:39-89]()

### Inference Backend Management
The tool manages `llama-server` as a subprocess to ensure the model is only active when needed.

- **Start**: `start_llama_server` executes the `llama-server` command with the specified HuggingFace model ID [examples/invoice-parser/src/invoice_parser/llama_server.py:13-37]().
- **Health Check**: `wait_for_server` polls the `/health` endpoint until the server is ready [examples/invoice-parser/src/invoice_parser/llama_server.py:40-61]().
- **Cleanup**: `stop_server` sends a termination signal to the process [examples/invoice-parser/src/invoice_parser/llama_server.py:64-76]().

Sources: [examples/invoice-parser/src/invoice_parser/llama_server.py:1-76]()

## Data Flow: Watch Mode

Watch mode utilizes the `watchdog` library to trigger processing on file system events.

```mermaid
sequenceDiagram
    participant OS as "FileSystem"
    participant OBS as "Observer"
    participant HND as "InvoiceFileHandler"
    participant PRC as "InvoiceProcessor"
    participant LLM as "llama-server"
    
    OS->>OBS: "File Created (.png)"
    OBS->>HND: "on_created(event)"
    HND->>PRC: "process(image_path)"
    PRC->>LLM: "POST /v1/chat/completions"
    LLM-->>PRC: "JSON Response"
    PRC-->>HND: "InvoiceData Object"
    HND->>OS: "Append to bills.csv"
```

**Key Implementation Details:**
- **Filtering**: `InvoiceFileHandler` checks if the file extension is in `IMAGE_EXTENSIONS` [examples/invoice-parser/src/invoice_parser/invoice_file_handler.py:98-102]().
- **Deduplication**: Uses a `processed_files` set to avoid re-processing the same file within a session [examples/invoice-parser/src/invoice_parser/invoice_file_handler.py:86-106]().
- **Persistence**: `append_to_csv` ensures the directory exists and writes headers if the file is new [examples/invoice-parser/src/invoice_parser/invoice_file_handler.py:57-78]().

Sources: [examples/invoice-parser/src/invoice_parser/invoice_file_handler.py:80-118](), [examples/invoice-parser/src/invoice_parser/main.py:118-125]()

## Data Flow: Process Mode

Process mode is designed for batch processing existing data.

1. **Path Collection**: `collect_image_paths` recursively scans directories and validates individual file paths [examples/invoice-parser/src/invoice_parser/main.py:41-57]().
2. **Sequential Processing**: Iterates through the collected list, calling `process_invoice` for each item [examples/invoice-parser/src/invoice_parser/main.py:196-204]().
3. **Output**: Results are stored in a list and printed as a formatted table via `print_results_table` [examples/invoice-parser/src/invoice_parser/main.py:207]().

Sources: [examples/invoice-parser/src/invoice_parser/main.py:140-212]()

## Extraction Logic

The extraction relies on a specific prompt combined with the `json_schema` response format.

**The Prompt:**
> "What is the amount to pay in the invoice? Please provide the amount, currency and type of bill in a concise format. Present as a JSON object. utility: Type of utility (e.g., electricity, water, gas). amount: Amount shown on the bill. Only provide the numeric value. currency: Currency of the amount (e.g., USD, EUR)." [examples/invoice-parser/src/invoice_parser/invoice_processor.py:55-62]()

**The Request Configuration:**
- **Temperature**: `0.0` for deterministic extraction [examples/invoice-parser/src/invoice_parser/invoice_processor.py:73]().
- **Response Format**: Uses `json_schema` with the schema derived from the Pydantic model `InvoiceData` [examples/invoice-parser/src/invoice_parser/invoice_processor.py:74-80]().

Sources: [examples/invoice-parser/src/invoice_parser/invoice_processor.py:47-81]()

## Development and Tooling

- **Task Runner**: A `Makefile` provides shortcuts for `run` (watch mode) and `process` (one-shot mode) [examples/invoice-parser/Makefile:1-10]().
- **Dependency Management**: The project uses `uv` for fast, reproducible environments [examples/invoice-parser/pyproject.toml:1-16]().
- **Linting**: Configured with `ruff` for code quality and formatting [examples/invoice-parser/pyproject.toml:22-50]().

Sources: [examples/invoice-parser/Makefile:1-14](), [examples/invoice-parser/pyproject.toml:1-50]()

---

# Page: Audio Transcription CLI

# Audio Transcription CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/audio-transcription-cli/README.md](examples/audio-transcription-cli/README.md)
- [examples/audio-transcription-cli/download_audio_samples.py](examples/audio-transcription-cli/download_audio_samples.py)
- [examples/audio-transcription-cli/examples.sh](examples/audio-transcription-cli/examples.sh)
- [examples/audio-transcription-cli/pyproject.toml](examples/audio-transcription-cli/pyproject.toml)
- [examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py](examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/audio_playback.py](examples/audio-transcription-cli/src/audio_transcription_cli/audio_playback.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/audio_preprocessing.py](examples/audio-transcription-cli/src/audio_transcription_cli/audio_preprocessing.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/config.py](examples/audio-transcription-cli/src/audio_transcription_cli/config.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/platform_utils.py](examples/audio-transcription-cli/src/audio_transcription_cli/platform_utils.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/raw_transcript_logger.py](examples/audio-transcription-cli/src/audio_transcription_cli/raw_transcript_logger.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/text_cleaner.py](examples/audio-transcription-cli/src/audio_transcription_cli/text_cleaner.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py](examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py)
- [examples/audio-transcription-cli/uv.lock](examples/audio-transcription-cli/uv.lock)
- [examples/browser-control/src/browser_control/evaluate.py](examples/browser-control/src/browser_control/evaluate.py)
- [examples/car-maker-identification/src/car_maker_identification/evaluate.py](examples/car-maker-identification/src/car_maker_identification/evaluate.py)
- [examples/voice-chat/src/voice_chat/audio_example.py](examples/voice-chat/src/voice_chat/audio_example.py)
- [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb](finetuning/notebooks/grpo_with_trl_ifstruct.ipynb)

</details>



## Purpose and Scope

This document describes the audio transcription CLI tool located in [examples/audio-transcription-cli/]() [examples/audio-transcription-cli/README.md:1-7](), which demonstrates real-time speech-to-text transcription using the LFM2.5-Audio-1.5B model with `llama.cpp` [examples/audio-transcription-cli/README.md:7-9](). The tool processes audio files locally without requiring internet connectivity or cloud services [examples/audio-transcription-cli/README.md:15-18]().

For information about other audio capabilities, see [Audio Models](#3.3). For general `llama.cpp` deployment patterns, see [llama.cpp Local Inference](#4.1). For other CLI tools, see [Invoice Parser](#6.1.1) and [Meeting Summarization](#6.1.3).

Sources: [examples/audio-transcription-cli/README.md:1-18]()

---

## Overview

The audio transcription CLI is a local-first command-line application that converts audio files to text using automatic speech recognition (ASR) [examples/audio-transcription-cli/README.md:7-16](). It leverages specialized `llama.cpp` builds with audio support to run the LFM2.5-Audio-1.5B model entirely on the user's machine [examples/audio-transcription-cli/README.md:7-16]().

**Key Characteristics:**
- **Zero network dependency**: All processing occurs locally on hardware [examples/audio-transcription-cli/README.md:73-75]().
- **Real-time capable**: Suitable for edge deployment on smartphones, self-driving cars, and smart home devices [examples/audio-transcription-cli/README.md:9-16]().
- **Platform support**: Supports `android-arm64`, `macos-arm64`, `ubuntu-arm64`, and `ubuntu-x64` [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:19-19]().
- **Automatic Setup**: Downloads necessary model files and platform-specific binaries from Hugging Face via `ModelDownloader` [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-126]().
- **Optional audio playback**: Can play audio while transcribing via `--play-audio` flag using background threads [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py:87-90]().

Sources: [examples/audio-transcription-cli/README.md:7-78](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-126](), [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py:87-90]()

---

## System Architecture

```mermaid
graph TB
    subgraph "User Space"
        AudioFile["AudioFile<br/>(.mp3 / .wav)"]
        CLI["transcribe CLI<br/>audio_transcription_cli.transcribe:cli"]
        Output["Text Output<br/>(Console)"]
    end
    
    subgraph "Python Application Layer"
        Config["Config<br/>audio_transcription_cli.config:Config"]
        LFM2AudioWrapper["LFM2AudioWrapper<br/>audio_transcription_cli.model_wrapper:LFM2AudioWrapper"]
        AudioChunker["AudioChunker<br/>audio_transcription_cli.audio_preprocessing:AudioChunker"]
        ModelDownloader["ModelDownloader<br/>audio_transcription_cli.model_downloader:ModelDownloader"]
    end
    
    subgraph "llama.cpp Runtime"
        LlamaAudioBin["llama-liquid-audio-cli<br/>(specialized runner)"]
        MainModel["LFM2.5-Audio-1.5B-Q8_0.gguf"]
        AudioEncoder["mmproj-LFM2.5-Audio-1.5B-Q8_0.gguf"]
        AudioDecoder["vocoder-LFM2.5-Audio-1.5B-Q8_0.gguf"]
        Tokenizer["tokenizer-LFM2.5-Audio-1.5B-Q8_0.gguf"]
    end
    
    AudioFile --> CLI
    CLI --> LFM2AudioWrapper
    LFM2AudioWrapper --> AudioChunker
    LFM2AudioWrapper --> ModelDownloader
    AudioChunker --> LlamaAudioBin
    ModelDownloader --> LlamaAudioBin
    
    LlamaAudioBin --> MainModel
    LlamaAudioBin --> AudioEncoder
    LlamaAudioBin --> AudioDecoder
    LlamaAudioBin --> Tokenizer
    
    LlamaAudioBin --> LFM2AudioWrapper
    LFM2AudioWrapper --> Output
```

**Diagram: Audio Transcription CLI Architecture**

The architecture consists of three layers:
1. **User Space**: Audio input and console text output handled by `audio_transcription_cli.transcribe:cli` [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py:80-128]()
2. **Python Application Layer**: Orchestrates model execution, handles chunking via `AudioChunker` [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:8-10](), and manages settings via `Config` [examples/audio-transcription-cli/src/audio_transcription_cli/config.py:10-75]()
3. **llama.cpp Runtime**: Specialized builds with four component artifacts (`-m`, `-mm`, `-mv`, `--tts-speaker-file`) for audio processing [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:128-152]()

Sources: [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:8-10](), [examples/audio-transcription-cli/src/audio_transcription_cli/config.py:10-75](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:128-152](), [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py:80-128]()

---

## Core Components

### LFM2.5-Audio-1.5B Model Files

The audio transcription CLI uses LFM2.5-Audio-1.5B, a multimodal model supporting ASR and TTS capabilities [examples/audio-transcription-cli/README.md:7-9](). The model is distributed in GGUF format with four separate files managed by the `ModelDownloader` class [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:24-31]():

| Role | Filename Prefix | Purpose |
|------|-----------------|---------|
| `model` | (none) | Main language model backbone (`LFM2.5-Audio-1.5B-{quant}.gguf`) [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:27-27]() |
| `mmproj` | `mmproj-` | Multimodal audio projection encoder (`mmproj-LFM2.5-Audio-1.5B-{quant}.gguf`) [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:28-28]() |
| `vocoder` | `vocoder-` | Vocoder model for audio generation/decoding (`vocoder-LFM2.5-Audio-1.5B-{quant}.gguf`) [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:29-29]() |
| `tokenizer` | `tokenizer-` | Speaker and text tokenizer file (`tokenizer-LFM2.5-Audio-1.5B-{quant}.gguf`) [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:30-30]() |

**Quantization Variants**: The `ModelDownloader` supports `Q4_0` (~1.1 GB), `Q8_0` (~1.8 GB, default), and `F16` (~3.3 GB) total sizes across the four GGUF files [examples/audio-transcription-cli/src/audio_transcription_cli/config.py:19-24]().

### llama.cpp Audio Support

The CLI relies on specialized `llama.cpp` builds (`llama-liquid-audio`) that implement audio operators required by LFM2.5-Audio-1.5B [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:21-23](). 

**Binary Name**: `llama-liquid-audio-cli` located under `runners/{platform}/llama-liquid-audio-{platform}/` [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:41-54]()

**Platform Detection**: The utility `get_platform_info()` detects the system and architecture (e.g., `macos-arm64`, `ubuntu-x64`) to download and invoke the correct compiled binary [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:37-39]()

Sources: [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-83](), [examples/audio-transcription-cli/src/audio_transcription_cli/config.py:19-24]()

---

## Installation and Setup

### Prerequisites

The audio transcription CLI requires:
- **uv**: Python package and dependency manager [examples/audio-transcription-cli/README.md:29-29]()
- **Python >= 3.12**: Specified in project configuration [examples/audio-transcription-cli/pyproject.toml:9-9]()
- **Supported platform**: `android-arm64`, `macos-arm64`, `ubuntu-arm64`, or `ubuntu-x64` [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:19-19]()

### Installation Steps

```bash
# 1. Clone repository
git clone https://github.com/Liquid4All/cookbook.git
cd cookbook/examples/audio-transcription-cli

# 2. Download audio samples
uv run download_audio_samples.py

# 3. Run transcription
uv run transcribe --audio './audio-samples/barackobamafederalplaza.mp3' --play-audio
```

Sources: [examples/audio-transcription-cli/README.md:21-57](), [examples/audio-transcription-cli/pyproject.toml:9-17]()

---

## Implementation Details

### Model Wrapper and Execution

The `LFM2AudioWrapper` class manages interaction with the `llama-liquid-audio-cli` binary. It constructs command line arguments via `ModelDownloader.get_model_command()` and executes the subprocess with a 30-second timeout [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:52-63]().

```mermaid
sequenceDiagram
    participant CLI as Transcribe CLI (transcribe.py)
    participant Wrapper as LFM2AudioWrapper (model_wrapper.py)
    participant Downloader as ModelDownloader (model_downloader.py)
    participant Bin as llama-liquid-audio-cli
    
    CLI->>Wrapper: transcribe_audio_file(path)
    Wrapper->>Downloader: get_model_command(path)
    Downloader-->>Wrapper: command argument list
    Wrapper->>Bin: subprocess.run(cmd, capture_output=True)
    Bin-->>Wrapper: stdout (bytes)
    Wrapper->>Wrapper: _parse_output(stdout)
    Wrapper->>Wrapper: _clean_transcription(text)
    Wrapper-->>CLI: Final Clean Transcription Text
```

**Diagram: Inference Execution Flow**

The wrapper parses raw stdout bytes, checks for the `GENERATED_TEXT_MARKER` (`=== GENERATED TEXT ===`), strips out loading messages or performance counters, and cleans artifacts like `Perform ASR.`, `<s>`, or `[INST]` tags [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:17-182]().

Sources: [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:12-183](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:128-152]()

---

## llama.cpp CLI Patterns

The specialized `llama-liquid-audio-cli` binary can also be invoked directly via shell scripts as provided in [examples/audio-transcription-cli/examples.sh]() [examples/audio-transcription-cli/README.md:96-108]().

### ASR Pattern
```sh
./llama-liquid-audio-cli \
    -m $CKPT/LFM2.5-Audio-1.5B-Q8_0.gguf \
    -mm $CKPT/mmproj-LFM2.5-Audio-1.5B-Q8_0.gguf \
    -mv $CKPT/vocoder-LFM2.5-Audio-1.5B-Q8_0.gguf \
    --tts-speaker-file $CKPT/tokenizer-LFM2.5-Audio-1.5B-Q8_0.gguf \
    -sys "Perform ASR." \
    --audio $INPUT_WAV
```

Sources: [examples/audio-transcription-cli/examples.sh:40-47]()

---

## Community and Support

For issues, questions, or contributions related to the audio transcription CLI:
- **Discord**: [Liquid AI Discord Community](https://discord.com/invite/liquid-ai) [examples/audio-transcription-cli/README.md:3-3]()
- **Documentation**: [Liquid AI Documentation](https://docs.liquid.ai/lfm)

Sources: [examples/audio-transcription-cli/README.md:3-3]()

---

# Page: Meeting Summarization

# Meeting Summarization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/meeting-summarization/.python-version](examples/meeting-summarization/.python-version)
- [examples/meeting-summarization/README.md](examples/meeting-summarization/README.md)
- [examples/meeting-summarization/media/demo.gif](examples/meeting-summarization/media/demo.gif)
- [examples/meeting-summarization/pyproject.toml](examples/meeting-summarization/pyproject.toml)
- [examples/meeting-summarization/summarize.py](examples/meeting-summarization/summarize.py)
- [examples/meeting-summarization/transcripts/example_1.txt](examples/meeting-summarization/transcripts/example_1.txt)
- [examples/meeting-summarization/transcripts/example_2.txt](examples/meeting-summarization/transcripts/example_2.txt)
- [examples/meeting-summarization/transcripts/example_3.txt](examples/meeting-summarization/transcripts/example_3.txt)
- [examples/meeting-summarization/uv.lock](examples/meeting-summarization/uv.lock)

</details>



## Purpose and Scope

This document describes the **Meeting Summarization CLI**, a local command-line tool that transforms meeting transcripts into structured summaries with distinct sections for topics, executive summary, and action items. The tool uses the specialized `LFM2-2.6B-Transcript` model running via `llama.cpp` for 100% local inference without cloud dependencies [examples/meeting-summarization/README.md:1-20]().

This page covers the CLI tool for summarizing existing transcripts. For audio-to-transcript conversion, see [Audio Transcription CLI](). For more complex meeting workflows with tool calling and agent loops, see [Meeting Intelligence Agent]().

Sources: [examples/meeting-summarization/README.md:1-20]()

---

## Architecture Overview

The meeting summarization tool follows a **Single-Model, Single-Step** pattern. It takes a transcript as input, passes it through a specialized language model, and produces structured output in a single inference pass [examples/meeting-summarization/summarize.py:100-165]().

### Data Flow Diagram

The following diagram illustrates the flow from transcript input to the final generated summary, bridging natural language sources to code execution entities in `examples/meeting-summarization/summarize.py` [examples/meeting-summarization/summarize.py:21-97]().

```mermaid
graph TB
    subgraph "Natural Language Inputs"
        LOCAL["Local File<br/>transcript.txt"]
        URL["Remote URL<br/>HTTP/HTTPS"]
    end
    
    subgraph "Model Repositories"
        HF["HuggingFace Hub<br/>LiquidAI/LFM2-2.6B-Transcript-GGUF"]
        LOCAL_MODEL["Local GGUF File"]
    end
    
    subgraph "Code Entity Space: summarize.py"
        LOAD_TRANSCRIPT["load_transcript()<br/>lines 65-97"]
        LOAD_MODEL["load_model()<br/>lines 21-62"]
        MAIN["main()<br/>lines 100-165"]
    end
    
    subgraph "Inference Engine"
        LLAMA["llama_cpp.Llama<br/>n_ctx=16384<br/>n_threads=4"]
        STREAM["create_chat_completion()<br/>stream=True"]
    end
    
    subgraph "Output Space"
        CONSOLE["Rich Console<br/>Token Streaming"]
        SUMMARY["Structured Summary<br/>- TOPICS_DISCUSSED<br/>- EXECUTIVE_SUMMARY<br/>- ACTION_ITEMS"]
    end
    
    LOCAL --> LOAD_TRANSCRIPT
    URL --> LOAD_TRANSCRIPT
    
    HF --> LOAD_MODEL
    LOCAL_MODEL --> LOAD_MODEL
    
    LOAD_TRANSCRIPT --> MAIN
    LOAD_MODEL --> LLAMA
    LLAMA --> MAIN
    
    MAIN --> STREAM
    STREAM --> CONSOLE
    CONSOLE --> SUMMARY
```

**Architectural Characteristics:**
- **Local-First**: No API calls or cloud services required [examples/meeting-summarization/README.md:18-19]().
- **Streaming**: Real-time token generation with immediate feedback [examples/meeting-summarization/summarize.py:144-154]().
- **Deterministic**: Temperature set to 0.0 for consistent outputs [examples/meeting-summarization/summarize.py:142]().
- **Specialized Model**: Fine-tuned specifically for transcript summarization [examples/meeting-summarization/README.md:9]().

Sources: [examples/meeting-summarization/summarize.py:1-198](), [examples/meeting-summarization/README.md:7-21]()

---

## System Components

### Component Map: Code Entity Relationships

This diagram bridges functional abstractions to concrete Python functions and classes in [examples/meeting-summarization/summarize.py]().

```mermaid
graph LR
    subgraph "CLI Entry Point"
        ARGPARSE["ArgumentParser<br/>lines 169-190"]
        ARGS["args<br/>- model<br/>- hf_model_file<br/>- transcript_file"]
    end
    
    subgraph "Core Functions"
        LT["load_transcript(path)<br/>lines 65-97"]
        LM["load_model(model, hf_model_file)<br/>lines 21-62"]
        MAIN_FN["main(model, transcript, hf_model_file)<br/>lines 100-165"]
    end
    
    subgraph "External Dependencies"
        HF_HUB["hf_hub_download()<br/>huggingface_hub"]
        LLAMA_CPP["Llama()<br/>llama_cpp"]
        CONSOLE_CLS["Console()<br/>rich.console"]
        PANEL["Panel()<br/>rich.panel"]
    end
    
    subgraph "Model Instance"
        MODEL_OBJ["Llama Instance<br/>- model_path<br/>- n_ctx: 16384<br/>- n_threads: 4"]
        RESET["reset()<br/>line 121"]
        CHAT["create_chat_completion()<br/>lines 136-145"]
    end
    
    ARGPARSE --> ARGS
    ARGS --> LT
    ARGS --> LM
    ARGS --> MAIN_FN
    
    LT --> MAIN_FN
    LM --> MODEL_OBJ
    MODEL_OBJ --> MAIN_FN
    
    HF_HUB --> LM
    LLAMA_CPP --> MODEL_OBJ
    CONSOLE_CLS --> MAIN_FN
    PANEL --> MAIN_FN
    
    MAIN_FN --> RESET
    RESET --> CHAT
```

Sources: [examples/meeting-summarization/summarize.py:1-198]()

### `load_transcript()` Function

The `load_transcript()` function handles dual-source input, accepting both local file paths and HTTP(S) URLs [examples/meeting-summarization/summarize.py:65-97]():

| Input Type | Detection Method | Implementation | Lines |
|------------|------------------|----------------|-------|
| Remote URL | `path.startswith("http://")` or `path.startswith("https://")` | `urlopen(path)` from `urllib.request` | [82-87]() |
| Local File | Default case | `open(path, "r")` | [89-95]() |

**Error Handling:**
- Raises `FileNotFoundError` if local path doesn't exist [examples/meeting-summarization/summarize.py:90-91]().
- HTTP errors are propagated from `urlopen()` [examples/meeting-summarization/summarize.py:85]().

Sources: [examples/meeting-summarization/summarize.py:65-97]()

### `load_model()` Function

The `load_model()` function supports two loading strategies: downloading from HuggingFace or loading a local file [examples/meeting-summarization/summarize.py:21-62]().

**Key Parameters for `Llama` Instance [examples/meeting-summarization/summarize.py:55-60]():**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `n_ctx` | 16384 | Context window to handle long transcripts |
| `n_threads` | 4 | CPU parallelization for inference |
| `verbose` | False | Suppress llama.cpp debug output |

Sources: [examples/meeting-summarization/summarize.py:21-62]()

---

## Model Specification: LFM2-2.6B-Transcript

The tool uses a specialized variant of the LFM2 model family, fine-tuned specifically for meeting transcript summarization [examples/meeting-summarization/README.md:9]().

| Attribute | Value |
|-----------|-------|
| **Model ID** | `LiquidAI/LFM2-2.6B-Transcript-GGUF` [examples/meeting-summarization/summarize.py:175]() |
| **GGUF File** | `LFM2-2.6B-Transcript-Q4_0.gguf` [examples/meeting-summarization/summarize.py:181]() |
| **Quantization** | Q4_0 (4-bit quantization) |
| **Parameter Count** | 2.6B |
| **Specialization** | Meeting transcript summarization |
| **Format** | GGUF (llama.cpp compatible) |

**Model Selection Rationale:**
- **Size**: Small enough for local inference on consumer hardware [examples/meeting-summarization/README.md:7-11]().
- **Specialization**: Fine-tuned on meeting transcript data [examples/meeting-summarization/README.md:9]().
- **Context Window**: Extended to 16384 tokens to handle long meetings [examples/meeting-summarization/summarize.py:57]().

Sources: [examples/meeting-summarization/README.md:9-10](), [examples/meeting-summarization/summarize.py:175-181]()

---

## Execution Flow

### Main Processing Pipeline

The following sequence diagram describes the lifecycle of a summarization request using `load_transcript`, `load_model`, and `create_chat_completion` [examples/meeting-summarization/summarize.py:65-145]().

```mermaid
sequenceDiagram
    participant CLI as CLI Invocation
    participant LT as load_transcript()
    participant LM as load_model()
    participant Main as main()
    participant Model as Llama Instance
    participant Stream as Token Stream
    participant Console as Rich Console
    
    CLI->>LT: transcript_file path
    LT->>LT: Detect source type
    alt HTTP/HTTPS URL
        LT->>LT: urlopen(path)
    else Local File
        LT->>LT: open(path, "r")
    end
    LT-->>Main: transcript text
    
    CLI->>LM: model, hf_model_file
    LM->>LM: hf_hub_download() if needed
    LM->>Model: Llama(model_path, n_ctx=16384)
    Model-->>Main: model instance
    
    Main->>Console: Display "Processing transcript..."
    Main->>Model: reset() to clear KV cache
    
    Main->>Model: create_chat_completion(messages, stream=True)
    Note over Model: System prompt + transcript
    
    Model->>Stream: Token generator
    
    loop For each token
        Stream->>Console: Print token (no newline)
        Console->>Console: Real-time display
    end
    
    Main->>Console: Print end marker
```

**Key Implementation Details:**
1. **KV Cache Reset**: `model.reset()` ensures clean state before each inference [examples/meeting-summarization/summarize.py:121]().
2. **Streaming Mode**: `stream=True` enables real-time output [examples/meeting-summarization/summarize.py:144]().
3. **Token Accumulation**: Tokens are collected for potential post-processing [examples/meeting-summarization/summarize.py:148-154]().
4. **Temperature**: Set to 0.0 for deterministic, consistent output [examples/meeting-summarization/summarize.py:142]().

Sources: [examples/meeting-summarization/summarize.py:100-165]()

### System Prompt Structure

The system prompt enforces structured output format [examples/meeting-summarization/summarize.py:126-134]():

```python
system_prompt = """
Provide a comprehensive summary of the transcript, broken down as indicated below.

- TOPICS_DISCUSSED: Enumerate the primary discussion points contained within this meeting record
- EXECUTIVE_SUMMARY: Provide a concise overview – two or three sentences – outlining the primary conclusions and resolutions detailed in the transcript.
- ACTION_ITEMS: Identify and enumerate the definitive decisions reached during this meeting. Focus specifically on outcomes and actions agreed upon. A straightforward list will suffice.

Organize the response with distinct headings delineating each requested summary type.
"""
```

Sources: [examples/meeting-summarization/summarize.py:126-134]()

---

## Structured Output Format

### Output Sections

The model generates three distinct sections in response to the system prompt [examples/meeting-summarization/summarize.py:126-134]():

| Section | Content Description |
|---------|---------------------|
| **TOPICS_DISCUSSED** | Bullet list of discussion points and agenda items. |
| **EXECUTIVE_SUMMARY** | 2-3 sentence overview of conclusions and resolutions. |
| **ACTION_ITEMS** | Enumerated decisions and follow-up tasks. |

Sources: [examples/meeting-summarization/summarize.py:126-134]()

### Example Output Structure

The repository provides several example transcripts for testing the summarization output:
- `example_1.txt`: A product roadmap meeting involving AI search and modular architecture discussions [examples/meeting-summarization/transcripts/example_1.txt:1-45]().
- `example_2.txt`: A Quarterly Business Review (QBR) focusing on account performance and sales cycle optimization [examples/meeting-summarization/transcripts/example_2.txt:1-41]().
- `example_3.txt`: An OKR/KPI review meeting covering revenue growth, Salesforce integration, and security vulnerabilities [examples/meeting-summarization/transcripts/example_3.txt:1-69]().

Sources: [examples/meeting-summarization/transcripts/example_1.txt:1-45](), [examples/meeting-summarization/transcripts/example_2.txt:1-41](), [examples/meeting-summarization/transcripts/example_3.txt:1-69]()

---

## Deployment and Usage

### Quick Start with uv

The tool uses inline script metadata for zero-configuration execution [examples/meeting-summarization/summarize.py:3-9]().

```bash
# Run with default example transcript
uv run https://raw.githubusercontent.com/Liquid4All/cookbook/refs/heads/main/examples/meeting-summarization/summarize.py

# Run with local transcript file
uv run summarize.py --transcript-file ./my_transcript.txt
```

### CLI Arguments Reference

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model` | str | `LiquidAI/LFM2-2.6B-Transcript-GGUF` | HuggingFace repo ID or local path [examples/meeting-summarization/summarize.py:175]() |
| `--hf-model-file` | str | `LFM2-2.6B-Transcript-Q4_0.gguf` | GGUF filename within HF repo [examples/meeting-summarization/summarize.py:181]() |
| `--transcript-file` | str | (URL to example_1.txt) | Local path or HTTP(S) URL [examples/meeting-summarization/summarize.py:187]() |

Sources: [examples/meeting-summarization/README.md:22-58](), [examples/meeting-summarization/summarize.py:169-190]()

---

## Performance Considerations

### Model Inference Parameters

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `n_ctx` | 16384 | Accommodates long transcripts (45-75 minutes) [examples/meeting-summarization/summarize.py:57]() |
| `n_threads` | 4 | Balances CPU usage with responsiveness [examples/meeting-summarization/summarize.py:58]() |
| `temperature` | 0.0 | Ensures deterministic output [examples/meeting-summarization/summarize.py:142]() |
| `top_p` | 0.9 | Maintains quality while allowing slight diversity [examples/meeting-summarization/summarize.py:143]() |
| `max_tokens` | 2048 | Sufficient for comprehensive summaries [examples/meeting-summarization/summarize.py:141]() |

Sources: [examples/meeting-summarization/summarize.py:55-60](), [examples/meeting-summarization/summarize.py:136-145]()

---

# Page: AI Agents and Tool Calling

# AI Agents and Tool Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/flight-search-assistant/.envrc](examples/flight-search-assistant/.envrc)
- [examples/flight-search-assistant/.python-version](examples/flight-search-assistant/.python-version)
- [examples/flight-search-assistant/Makefile](examples/flight-search-assistant/Makefile)
- [examples/flight-search-assistant/flight_search.py](examples/flight-search-assistant/flight_search.py)
- [examples/flight-search-assistant/media/demo.gif](examples/flight-search-assistant/media/demo.gif)
- [examples/flight-search-assistant/model.py](examples/flight-search-assistant/model.py)
- [examples/flight-search-assistant/postprocessing.py](examples/flight-search-assistant/postprocessing.py)
- [examples/flight-search-assistant/pyproject.toml](examples/flight-search-assistant/pyproject.toml)
- [examples/flight-search-assistant/tools.py](examples/flight-search-assistant/tools.py)
- [examples/flight-search-assistant/uv.lock](examples/flight-search-assistant/uv.lock)
- [examples/localcowork/README.md](examples/localcowork/README.md)
- [examples/localcowork/_models/config.yaml](examples/localcowork/_models/config.yaml)
- [examples/localcowork/docs/model-analysis/README.md](examples/localcowork/docs/model-analysis/README.md)
- [examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md](examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md)
- [examples/localcowork/docs/model-analysis/lfm2-24b-a2b-benchmark.md](examples/localcowork/docs/model-analysis/lfm2-24b-a2b-benchmark.md)
- [examples/localcowork/docs/model-analysis/ollama-demo-prompts.md](examples/localcowork/docs/model-analysis/ollama-demo-prompts.md)
- [examples/localcowork/docs/model-analysis/tool-calling-benchmark-results.md](examples/localcowork/docs/model-analysis/tool-calling-benchmark-results.md)
- [examples/localcowork/docs/patterns/prompt-engineering-small-llms.md](examples/localcowork/docs/patterns/prompt-engineering-small-llms.md)
- [examples/localcowork/scripts/benchmark-lfm2-24b.sh](examples/localcowork/scripts/benchmark-lfm2-24b.sh)
- [examples/localcowork/scripts/setup-dev.sh](examples/localcowork/scripts/setup-dev.sh)
- [examples/localcowork/scripts/start-model.sh](examples/localcowork/scripts/start-model.sh)

</details>



This page documents agentic workflows and tool-calling architectures implemented across the Liquid AI Cookbook. It serves as a high-level overview of how LFM models drive interactive agent loops, select and execute tools, coordinate multiple models, and maintain operational logs. 

As a parent page, this document provides brief summaries of each cookbook agentic application and links to dedicated child pages for deep technical details.

```mermaid
graph TD
    Root["AI Agents and Tool Calling (6.2)"] --> Flight["Flight Search Assistant (6.2.1)"]
    Root --> Meeting["Meeting Intelligence Agent (6.2.2)"]
    Root --> Cowork["LocalCowork Desktop Agent (6.2.3)"]
    Root --> Home["Home Assistant (6.2.4)"]
    Root --> Coding["Local Coding Assistant (6.2.5)"]
```

Sources: [examples/localcowork/README.md:1-12](), [examples/flight-search-assistant/flight_search.py:1-25]()

---

## 6.2.1 Flight Search Assistant

The Flight Search Assistant demonstrates a multi-step reasoning agent built to search and book flights against a local SQLite or CSV database using lightweight models. It showcases how smaller models like `LFM2.5-1.2B-Thinking` process structured multi-turn tool interactions, parse tool outputs, and synthesize final responses for users without requiring cloud API backends.

For a comprehensive tutorial on building this multi-step reasoning agent, see [Flight Search Assistant](#6.2.1).

Sources: [examples/flight-search-assistant/flight_search.py:25-144](), [examples/flight-search-assistant/tools.py:75-100]()

---

## 6.2.2 Meeting Intelligence Agent

The Meeting Intelligence Agent processes audio transcripts and meeting notes using a structured tool-routing engine, dynamic context management, and audit logging. It evaluates various LFM model variants on a standardized 10-task benchmark suite, measuring execution speed, tool routing accuracy, and summarization quality.

For a detailed guide on tool routing, context compaction, and benchmark results, see [Meeting Intelligence Agent](#6.2.2).

Sources: [examples/meeting-intelligence-agent/README.md:1-115]()

---

## 6.2.3 LocalCowork Desktop Agent

LocalCowork is a full-featured, Tauri-based desktop agent running entirely on consumer hardware (Apple Silicon) powered by models like `LFM2-24B-A2B`. It integrates 75 tools across 14 Model Context Protocol (MCP) servers, utilizing a dual-model orchestration pattern (planner-executor separation) and a RAG-based tool pre-filter to manage tool cognitive overload.

For the complete guide on Tauri integration, MCP servers, dual-model orchestration, and benchmarks, see [LocalCowork Desktop Agent](#6.2.3).

Sources: [examples/localcowork/README.md:1-115](), [examples/localcowork/_models/config.yaml:1-125]()

---

## 6.2.4 Home Assistant

The Home Assistant project is an end-to-end tutorial for building a local smart home controller with tool calling. It utilizes fine-tuned variants of `LFM2-350M` and `LFM2.5-1.2B`, covering the entire pipeline from proof-of-concept design and synthetic data generation to fine-tuning on Modal and deploying the resulting model.

For an end-to-end walkthrough of smart home automation and model fine-tuning, see [Home Assistant](#6.2.4).

Sources: [examples/localcowork/README.md:1-15]()

---

## 6.2.5 Local Coding Assistant

The Local Coding Assistant is a minimal agentic coding tool that mirrors Claude Code's design at a readable scale. It features a model-independent agentic loop, four core coding tools (file read/write, bash execution, directory listing), and supports both cloud and local LFM backends.

For a guide on building a lightweight coding agent with model-agnostic loops, see [Local Coding Assistant](#6.2.5).

Sources: [examples/localcowork/README.md:1-15]()

---

## Common Agentic Architectural Patterns

Across all agent applications, several reusable design patterns emerge to ensure reliable local execution:

```mermaid
flowchart LR
    User["User Input"] --> Loop["Agentic Loop<br/>(Agent.run_turn)"]
    Loop --> LLM["LLM Backend<br/>(llama.cpp / Ollama)"]
    LLM --> Decision{"Tool Call?"}
    Decision -->|Yes| Exec["Tool Executor<br/>(execute_tool)"]
    Exec --> Loop
    Decision -->|No| Output["Synthesize Response"]
```

1. **Model-Independent Agentic Loops**: Standardized turn-based execution where the agent evaluates model responses, intercepts tool invocations, executes local handlers via `execute_tool()`, and feeds results back into the conversation context.
2. **Tool Cognitive Overload Mitigation**: Using RAG-based pre-filters (e.g., selecting $K=15$ relevant tools) or dual-model orchestration to prevent attention dilution when tool surfaces grow large.
3. **Structured Prompting Patterns**: Injecting runtime context (such as timestamps and working directories) directly into user message prefixes and enforcing explicit XML block boundaries for smaller on-device models.

Sources: [examples/localcowork/docs/patterns/prompt-engineering-small-llms.md:27-126](), [examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py:15-75]()

---

# Page: Flight Search Assistant

# Flight Search Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/flight-search-assistant/.envrc](examples/flight-search-assistant/.envrc)
- [examples/flight-search-assistant/.python-version](examples/flight-search-assistant/.python-version)
- [examples/flight-search-assistant/Makefile](examples/flight-search-assistant/Makefile)
- [examples/flight-search-assistant/README.md](examples/flight-search-assistant/README.md)
- [examples/flight-search-assistant/flight_search.py](examples/flight-search-assistant/flight_search.py)
- [examples/flight-search-assistant/media/demo.gif](examples/flight-search-assistant/media/demo.gif)
- [examples/flight-search-assistant/model.py](examples/flight-search-assistant/model.py)
- [examples/flight-search-assistant/postprocessing.py](examples/flight-search-assistant/postprocessing.py)
- [examples/flight-search-assistant/pyproject.toml](examples/flight-search-assistant/pyproject.toml)
- [examples/flight-search-assistant/tools.py](examples/flight-search-assistant/tools.py)
- [examples/flight-search-assistant/uv.lock](examples/flight-search-assistant/uv.lock)
- [examples/invoice-parser/CLAUDE.md](examples/invoice-parser/CLAUDE.md)
- [examples/invoice-parser/Makefile](examples/invoice-parser/Makefile)
- [examples/invoice-parser/PLAN.md](examples/invoice-parser/PLAN.md)
- [examples/invoice-parser/media/diagram.jpg](examples/invoice-parser/media/diagram.jpg)
- [examples/invoice-parser/pyproject.toml](examples/invoice-parser/pyproject.toml)
- [examples/invoice-parser/src/invoice_parser/invoice_file_handler.py](examples/invoice-parser/src/invoice_parser/invoice_file_handler.py)
- [examples/invoice-parser/src/invoice_parser/invoice_processor.py](examples/invoice-parser/src/invoice_parser/invoice_processor.py)
- [examples/invoice-parser/src/invoice_parser/llama_server.py](examples/invoice-parser/src/invoice_parser/llama_server.py)
- [examples/invoice-parser/src/invoice_parser/main.py](examples/invoice-parser/src/invoice_parser/main.py)
- [examples/invoice-parser/uv.lock](examples/invoice-parser/uv.lock)

</details>



## Purpose and Scope

This document describes the Flight Search Assistant, a command-line application that demonstrates multi-step reasoning and tool calling using the `LFM2.5-1.2B-Thinking` model. The assistant processes natural language queries about flights and performs actions like searching for flights and booking tickets through an iterative agentic workflow.

The project showcases the power of small language models (SLMs) in solving logic-heavy tasks that require strong tool-calling skills on edge devices.

Sources: [examples/flight-search-assistant/README.md:1-11](), [examples/flight-search-assistant/flight_search.py:1-50]()

---

## System Overview

The Flight Search Assistant is a minimal Python CLI that operates entirely locally using `llama.cpp` (via `llama-cpp-python`) for inference. It requires no external API calls for its default operation, as it uses a local CSV database of synthetic flight data.

### Key Capabilities

| Capability | Description | Example Query |
|------------|-------------|---------------|
| **Single Tool Call** | Direct invocation of one tool | "What flights are available from New York to Paris on 2026-01-19?" |
| **Sequential Tool Calls** | Multi-step workflow with reasoning | "Book the cheapest flight from Barcelona to Belgrade on 2026-01-31" |
| **Complex Planning** | N-step workflows with constraints | "Book the cheapest flight from Barcelona to a US city on the East Coast that is not NYC on 2026-02-14" |

The assistant uses synthetic data stored in `sample_flights.csv` [examples/flight-search-assistant/tools.py:1-20](). The `search_flights` and `book_flight` functions return results from this local file to illustrate the workflow.

Sources: [examples/flight-search-assistant/README.md:35-48](), [examples/flight-search-assistant/tools.py:1-50](), [examples/flight-search-assistant/flight_search.py:1-40]()

---

## Architecture Diagram

### System and Code Entity Mapping

```mermaid
graph TB
    User["UserQuery"] --> Main["flight_search.py:main()"]
    
    subgraph "InferenceLayer"
        Main --> Load["model.py:load_model()"]
        Load --> LlamaCPP["llama-cpp-python"]
        LlamaCPP --> Model["LFM2.5-1.2B-Thinking-Q8_0.gguf"]
    end

    subgraph "AgentExecutionLoop"
        Main --> Loop["flight_search.py:run_conversation()"]
        Loop --> Extract["postprocessing.py:get_content_and_tool_calls_from_chunks()"]
        Extract --> Parse["postprocessing.py:parse_tool_calls_from_content()"]
        Parse --> Exec["postprocessing.py:execute_tool_calls()"]
    end
    
    subgraph "ToolDataLayer"
        Exec --> Registry["tools.py:tool_registry"]
        Registry --> Search["tools.py:search_flights()"]
        Registry --> Book["tools.py:book_flight()"]
        Search --> DB["sample_flights.csv"]
        Book --> DB
    end
```

Sources: [examples/flight-search-assistant/flight_search.py:1-100](), [examples/flight-search-assistant/postprocessing.py:1-100](), [examples/flight-search-assistant/tools.py:1-100]()

---

## Agentic Loop Workflow

The core of the Flight Search Assistant is an iterative agentic loop implemented in `run_conversation` [examples/flight-search-assistant/flight_search.py:40-90](). This loop allows the model to break down complex queries, gather information through tools, and synthesize final responses.

### Workflow State Machine

```mermaid
stateDiagram-v2
    [*] --> InitModel: "load_model()"
    InitModel --> Generate: "model.create_chat_completion()"
    
    Generate --> ExtractOutput: "get_content_and_tool_calls_from_chunks()"
    
    ExtractOutput --> ParseTools: "parse_tool_calls_from_content()"
    
    ParseTools --> Execute: "Tool calls found"
    ParseTools --> FinalResponse: "No tool calls"
    
    Execute --> tool_registry: "execute_tool_calls()"
    tool_registry --> UpdateContext: "Append results to messages"
    
    UpdateContext --> Generate: "Next Iteration"
    
    FinalResponse --> [*]: "Return conversation history"
```

**Implementation Details:**
- **Context Management:** To save context window space, the system can optionally strip `<think>` blocks from assistant messages before storing them in history using the `--strip-thinking` flag [examples/flight-search-assistant/flight_search.py:50-100]().
- **KV Cache Reset:** The model's KV cache is reset via `model.reset()` between iterations if multiple tool calls are required to avoid overflow [examples/flight-search-assistant/flight_search.py:60-110]().
- **Tool Parsing:** Tool calls are extracted from the model's generated text using regex patterns in `parse_tool_calls_from_content` [examples/flight-search-assistant/postprocessing.py:1-80]().

Sources: [examples/flight-search-assistant/flight_search.py:40-120](), [examples/flight-search-assistant/postprocessing.py:1-80]()

---

## Tool Definitions

The Flight Search Assistant exposes two primary tools defined in `tools.py`.

### Tool: `search_flights`
**Purpose:** Search for flights between two airports in the local CSV database.
- **Input:** `departure`, `destination`, `date`, `max_results` [examples/flight-search-assistant/tools.py:50-100]().
- **Logic:** Converts city names to airport codes using `CITY_TO_AIRPORT` mapping and filters the CSV for matches [examples/flight-search-assistant/tools.py:60-120]().
- **Returns:** A dictionary containing flight details like `flight_number`, `airline`, and `price_usd` [examples/flight-search-assistant/tools.py:100-150]().

### Tool: `book_flight`
**Purpose:** Confirm a booking for a specific flight number and date.
- **Input:** `flight_number`, `date` [examples/flight-search-assistant/tools.py:120-160]().
- **Logic:** Checks for seat availability in the CSV. If available, generates a random `booking_reference` starting with "BK" [examples/flight-search-assistant/tools.py:130-180]().
- **Returns:** Confirmation status and booking reference [examples/flight-search-assistant/tools.py:140-190]().

Sources: [examples/flight-search-assistant/tools.py:50-190]()

---

## Inference Setup

### Model and Environment
The assistant uses the **LFM2.5-1.2B-Thinking-GGUF** model [examples/flight-search-assistant/flight_search.py:1-50](). 
- **Quantization:** The default file is `LFM2.5-1.2B-Thinking-Q8_0.gguf`.
- **System Prompt:** Instructs the model to use JSON-like syntax for tool calls: `{"name": "func", "arguments": {...}}` [examples/flight-search-assistant/flight_search.py:20-60]().

### Dependencies
The project uses `uv` for environment management [examples/flight-search-assistant/pyproject.toml:1-30](). Key dependencies include:
- `llama-cpp-python`: For local GGUF inference.
- `numpy`, `torch`: Required by the inference backend [examples/flight-search-assistant/uv.lock:1-50]().

Sources: [examples/flight-search-assistant/flight_search.py:1-60](), [examples/flight-search-assistant/pyproject.toml:1-30](), [examples/flight-search-assistant/uv.lock:1-50]()

---

## Data Flow: Multi-Step Reasoning

### Sequence Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant CLI as flight_search.py:main()
    participant Model as LFM2.5-1.2B-Thinking
    participant Post as postprocessing.py
    participant Tools as tools.py
    participant CSV as sample_flights.csv

    User->>CLI: "Book cheapest BCN to BEG"
    CLI->>Model: ChatCompletion(Prompt + Query)
    Model-->>CLI: Streaming response with tool call
    CLI->>Post: parse_tool_calls_from_content()
    Post-->>CLI: Extracted tool call dict
    CLI->>Tools: execute_tool_calls()
    Tools->>CSV: Query BCN-BEG flights
    CSV-->>Tools: Flight Data records
    Tools-->>CLI: Tool result JSON
    CLI->>Model: ChatCompletion(Context + Tool Result)
    Model-->>CLI: Streaming response with booking call
    CLI->>Post: parse_tool_calls_from_content()
    Post-->>CLI: Extracted booking call dict
    CLI->>Tools: book_flight()
    Tools-->>CLI: Booking confirmation status
    CLI->>Model: ChatCompletion(Context + Booking Result)
    Model-->>CLI: Final natural language synthesis
    CLI->>User: Final Output
```

Sources: [examples/flight-search-assistant/flight_search.py:40-120](), [examples/flight-search-assistant/postprocessing.py:50-150](), [examples/flight-search-assistant/tools.py:50-180]()

---

## Comparison with Other Agents

| Feature | Flight Search | Meeting Intelligence | LocalCowork |
|---------|---------------|----------------------|-------------|
| **Tool Count** | 2 | 5 | 75 (via 14 MCP servers) |
| **Model** | LFM2.5-1.2B-Thinking | LFM2.5-1.2B-Thinking | Dual-model orchestration |
| **Execution** | Local CLI | Local CLI | Desktop App (Tauri) |
| **Tool Discovery** | Static Registry | Static Registry | Dynamic (MCP) |

Sources: [examples/flight-search-assistant/README.md:1-11](), [examples/flight-search-assistant/tools.py:180-200]()

---

# Page: Meeting Intelligence Agent

# Meeting Intelligence Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/meeting-intelligence-agent/README.md](examples/meeting-intelligence-agent/README.md)
- [examples/meeting-intelligence-agent/benchmark/results/20260304-123423-LiquidAI-LFM2.5-1.2B-Thinking-GGUF-Q4_0.json](examples/meeting-intelligence-agent/benchmark/results/20260304-123423-LiquidAI-LFM2.5-1.2B-Thinking-GGUF-Q4_0.json)
- [examples/meeting-intelligence-agent/benchmark/results/20260304-124332-LiquidAI-LFM2-8B-A1B-GGUF-Q4_0.json](examples/meeting-intelligence-agent/benchmark/results/20260304-124332-LiquidAI-LFM2-8B-A1B-GGUF-Q4_0.json)
- [examples/meeting-intelligence-agent/benchmark/results/20260304-125834-LiquidAI-LFM2.5-1.2B-Instruct-GGUF-Q4_0.json](examples/meeting-intelligence-agent/benchmark/results/20260304-125834-LiquidAI-LFM2.5-1.2B-Instruct-GGUF-Q4_0.json)
- [examples/meeting-intelligence-agent/benchmark/results/20260304-130730-LiquidAI-LFM2-24B-A2B-GGUF-Q4_0.json](examples/meeting-intelligence-agent/benchmark/results/20260304-130730-LiquidAI-LFM2-24B-A2B-GGUF-Q4_0.json)
- [examples/meeting-intelligence-agent/benchmark/results/summary.md](examples/meeting-intelligence-agent/benchmark/results/summary.md)
- [examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py](examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py)
- [examples/meeting-intelligence-agent/src/meeting_intelligence/config.py](examples/meeting-intelligence-agent/src/meeting_intelligence/config.py)

</details>



## Purpose and Scope

The Meeting Intelligence Agent is a local AI agent designed to process meeting transcripts and transform them into structured outputs. Operating entirely on local hardware via `llama.cpp`, the agent extracts action items, identifies owners from a team directory, records tasks, generates markdown summaries, and logs follow-up emails. This agentic workflow demonstrates multi-turn tool calling, context management with compaction, and automated task validation.

Sources: [examples/meeting-intelligence-agent/README.md:1-20](), [examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py:7-13]()

---

## System Overview

The agent utilizes a tool-calling loop where the LLM (Liquid Foundation Model) orchestrates multiple steps to fulfill a user request. The system provides five primary tools that interact with the local filesystem:

| Tool | Purpose | Implementation File |
|------|---------|---------------------|
| `read_transcript` | Reads meeting transcript text files | [examples/meeting-intelligence-agent/src/meeting_intelligence/tools.py:10-80]() |
| `lookup_team_member` | Queries local team directory for roles/emails | [examples/meeting-intelligence-agent/src/meeting_intelligence/tools.py:10-80]() |
| `create_task` | Appends new action items to a JSON task tracker | [examples/meeting-intelligence-agent/src/meeting_intelligence/tools.py:10-80]() |
| `save_summary` | Writes structured markdown summaries to disk | [examples/meeting-intelligence-agent/src/meeting_intelligence/tools.py:10-80]() |
| `send_email` | Simulates sending emails by logging to a file | [examples/meeting-intelligence-agent/src/meeting_intelligence/tools.py:10-80]() |

Sources: [examples/meeting-intelligence-agent/README.md:31-41](), [examples/meeting-intelligence-agent/src/meeting_intelligence/tools.py:10-80]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "CLI Entry Point"
        MAIN["main.py<br/>CLI argument parsing<br/>Model loading"]
    end
    
    subgraph "Agent Core"
        AGENT["Agent<br/>run_turn()<br/>Orchestrates loop"]
        CONTEXT["ContextManager<br/>Message history<br/>Compaction logic"]
    end
    
    subgraph "LLM Interface"
        LLM_CLIENT["LLMClient<br/>Abstract base"]
        LOCAL_LLM["LocalLLM<br/>OpenAI SDK wrapper<br/>llama.cpp server"]
    end
    
    subgraph "Tool Execution"
        TOOLS["TOOLS list<br/>Tool definitions"]
        EXECUTE["execute_tool()<br/>Dispatcher"]
        READ["read_transcript()"]
        LOOKUP["lookup_team_member()"]
        CREATE["create_task()"]
        SAVE["save_summary()"]
        EMAIL["send_email()"]
    end
    
    subgraph "Data Storage"
        TRANSCRIPTS["data/*.txt<br/>Transcript files"]
        TEAM["data/team.json<br/>Team directory"]
        TASKS["data/tasks.json<br/>Task records"]
        SUMMARIES["data/summaries/*.md<br/>Meeting summaries"]
        EMAILS["data/sent_emails.log<br/>Email log"]
    end
    
    subgraph "External Runtime"
        LLAMA_SERVER["llama-server<br/>Port 8080<br/>OpenAI-compatible API"]
    end
    
    MAIN --> AGENT
    AGENT --> CONTEXT
    AGENT --> LLM_CLIENT
    LLM_CLIENT --> LOCAL_LLM
    LOCAL_LLM --> LLAMA_SERVER
    
    AGENT --> TOOLS
    EXECUTE --> READ
    EXECUTE --> LOOKUP
    EXECUTE --> CREATE
    EXECUTE --> SAVE
    EXECUTE --> EMAIL
    
    READ --> TRANSCRIPTS
    LOOKUP --> TEAM
    CREATE --> TASKS
    SAVE --> SUMMARIES
    EMAIL --> EMAILS
```

**Architecture: Meeting Intelligence Agent components and data flow**

The system follows a layered architecture connecting code entities to runtime execution:

1. **Entry point** ([examples/meeting-intelligence-agent/src/meeting_intelligence/config.py:1-34]()) handles configuration loading.
2. **Agent core** ([examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py:7-75]()) implements the agentic loop.
3. **LLM interface** ([examples/meeting-intelligence-agent/src/meeting_intelligence/llm/base.py:1-24]()) abstracts inference details via `LLMClient`.
4. **Tool execution** ([examples/meeting-intelligence-agent/src/meeting_intelligence/tools.py:10-80]()) provides the `execute_tool` dispatcher.
5. **Data storage** uses JSON and text files in the `data/` directory for local-first persistence.

Sources: [examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py:7-75](), [examples/meeting-intelligence-agent/src/meeting_intelligence/tools.py:1-80]()

---

## Agentic Loop

The `Agent.run_turn()` method implements the multi-step reasoning loop where the model can call multiple tools sequentially or in parallel.

```mermaid
stateDiagram-v2
    [*] --> AddUserMessage: "User input"
    AddUserMessage --> CheckContext: "Append to history"
    CheckContext --> CompactContext: "If > max_messages"
    CheckContext --> LLMChat: "chat(messages, tools)"
    CompactContext --> LLMChat
    
    LLMChat --> CheckToolCalls: "Get response"
    
    CheckToolCalls --> NudgeModel: "No tools, first attempt"
    CheckToolCalls --> PrintResponse: "No tools, already nudged"
    CheckToolCalls --> ExecuteTools: "Has tool_use blocks"
    
    NudgeModel --> AddUserMessage: "You must call a tool"
    PrintResponse --> [*]: "End turn"
    
    ExecuteTools --> AddToolResults: "execute_tool()"
    AddToolResults --> CheckMaxTurns: "Add results as user msg"
    
    CheckMaxTurns --> LLMChat: "< max_turns"
    CheckMaxTurns --> [*]: ">= max_turns (safety)"
```

**Agentic Loop: State machine for single user turn**

### Key Logic Components
- **Nudging**: If the model provides a text response without calling a tool on its first turn, the agent adds a hidden user message forcing tool usage ([examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py:44-54]()).
- **Safety**: A `max_turns` limit (default 30) prevents infinite tool-calling loops ([examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py:24-26]()).
- **Feedback**: Tool results are collected and fed back to the LLM as a single `user` message containing `tool_result` blocks ([examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py:63-75]()).

Sources: [examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py:15-75](), [examples/meeting-intelligence-agent/src/meeting_intelligence/config.py:22]()

---

## Context Management

The `ContextManager` handles the conversation history and prevents context window overflow through proactive compaction.

```mermaid
graph TB
    subgraph "ContextManager State"
        MESSAGES["_messages: List[Dict]<br/>Full conversation history"]
        MAX["max_messages: int<br/>Compaction threshold"]
    end
    
    subgraph "Operations"
        ADD["add(message)<br/>Append to history"]
        GET["get_messages()<br/>Return all messages"]
        SHOULD["should_compact()<br/>len > max_messages"]
        COMPACT["compact()<br/>Keep first + last N"]
    end
    
    subgraph "Compaction Strategy"
        FIRST["Keep system message<br/>Keep first 2 user turns"]
        LAST["Keep last N messages<br/>(max_messages / 2)"]
        SUMMARY["Insert compaction marker<br/>'[context compacted]'"]
    end
    
    ADD --> MESSAGES
    GET --> MESSAGES
    SHOULD --> MAX
    COMPACT --> FIRST
    COMPACT --> LAST
    COMPACT --> SUMMARY
    SUMMARY --> MESSAGES
```

**Context Management: Message retention and truncation**

### Compaction Strategy
When the message count exceeds `max_context_messages` (default 40), the agent triggers `ContextManager.compact()`:
1. It retains the `SYSTEM_PROMPT`.
2. It preserves the initial user request (the first few messages).
3. It keeps the most recent half of the conversation history to maintain immediate context for the next reasoning step.

Sources: [examples/meeting-intelligence-agent/src/meeting_intelligence/context.py:1-54](), [examples/meeting-intelligence-agent/src/meeting_intelligence/config.py:21-33]()

---

## Configuration

Runtime behavior is controlled via the `Config` dataclass, which loads settings from environment variables.

| Parameter | Default | Environment Variable |
|-----------|---------|----------------------|
| `local_base_url` | `http://localhost:8080/v1` | `MIA_LOCAL_BASE_URL` |
| `local_ctx_size` | `32768` | `MIA_LOCAL_CTX_SIZE` |
| `max_turns` | `30` | N/A |
| `max_context_messages`| `40` | `MIA_MAX_CONTEXT_MESSAGES` |
| `local_n_gpu_layers` | `99` | `MIA_LOCAL_GPU_LAYERS` |

Sources: [examples/meeting-intelligence-agent/src/meeting_intelligence/config.py:10-34](), [examples/meeting-intelligence-agent/README.md:131-138]()

---

## Benchmark and Performance

The agent includes a 10-task benchmark suite that evaluates model performance across different difficulty levels, from simple transcript reading to complex multi-step pipelines.

### Comparative Results

| Model | Score | Avg Time | Key Observation |
|-------|-------|----------|-----------------|
| **LFM2-24B-A2B Q4_0** | **9/10** | 36.8s | High reliability in complex pipelines ([examples/meeting-intelligence-agent/README.md:105]()). |
| LFM2.5-1.2B-Instruct Q4_0 | 4/10 | 24.7s | Prone to excessive tool-call loops ([examples/meeting-intelligence-agent/README.md:106]()). |
| LFM2.5-1.2B-Thinking Q4_0 | 3/10 | 2.1s | Often "simulates" tool results instead of calling them ([examples/meeting-intelligence-agent/README.md:107]()). |
| LFM2-8B-A1B Q4_0 | 0/10 | 6.5s | Failed to format tool calls correctly ([examples/meeting-intelligence-agent/README.md:108]()). |

### Detailed Execution Trace (LFM2-24B)
In Task 7 ("Full pipeline"), the LFM2-24B model successfully orchestrated multiple turns involving `read_transcript`, `lookup_team_member`, `create_task`, `save_summary`, and `send_email`.

Sources: [examples/meeting-intelligence-agent/benchmark/results/summary.md:1-85](), [examples/meeting-intelligence-agent/README.md:99-110]()

---

## Data Flow Example

```mermaid
sequenceDiagram
    participant U as User
    participant A as Agent.run_turn()
    participant C as ContextManager
    participant L as LLMClient
    participant T as execute_tool()
    
    U->>A: "Summarize data/sample_transcript.txt"
    A->>C: add(user_input)
    loop Tool Loop
        A->>L: chat(messages, tools)
        L-->>A: response (tool_calls)
        A->>C: add(assistant_response)
        A->>T: execute_tool(call.name, call.input)
        T-->>A: result_string
        A->>C: add(tool_results as user)
    end
    A->>L: chat(messages, tools)
    L-->>A: response (text)
    A-->>U: Final summary text
```

**Data Flow: Multi-turn tool execution sequence**

The loop continues until the LLM determines no further tools are required to satisfy the user's intent. All tool results are aggregated and presented to the model in the next turn to maintain state across the sequence.

Sources: [examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py:15-75](), [examples/meeting-intelligence-agent/README.md:5-20]()

---

# Page: LocalCowork Desktop Agent

# LocalCowork Desktop Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/localcowork/README.md](examples/localcowork/README.md)
- [examples/localcowork/_models/config.yaml](examples/localcowork/_models/config.yaml)
- [examples/localcowork/docs/model-analysis/README.md](examples/localcowork/docs/model-analysis/README.md)
- [examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md](examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md)
- [examples/localcowork/docs/model-analysis/lfm2-24b-a2b-benchmark.md](examples/localcowork/docs/model-analysis/lfm2-24b-a2b-benchmark.md)
- [examples/localcowork/docs/model-analysis/ollama-demo-prompts.md](examples/localcowork/docs/model-analysis/ollama-demo-prompts.md)
- [examples/localcowork/docs/model-analysis/tool-calling-benchmark-results.md](examples/localcowork/docs/model-analysis/tool-calling-benchmark-results.md)
- [examples/localcowork/docs/patterns/prompt-engineering-small-llms.md](examples/localcowork/docs/patterns/prompt-engineering-small-llms.md)
- [examples/localcowork/scripts/benchmark-lfm2-24b.sh](examples/localcowork/scripts/benchmark-lfm2-24b.sh)
- [examples/localcowork/scripts/setup-dev.sh](examples/localcowork/scripts/setup-dev.sh)
- [examples/localcowork/scripts/start-model.sh](examples/localcowork/scripts/start-model.sh)

</details>



## Purpose and Scope

This document provides a comprehensive technical guide to LocalCowork, a Tauri-based desktop AI agent application [examples/localcowork/README.md:1-69]() designed for local-first inference with tool-calling capabilities. LocalCowork integrates 75 tools across 14 Model Context Protocol (MCP) servers [examples/localcowork/README.md:13](), operating entirely on-device with zero cloud APIs [examples/localcowork/README.md:9](). The agent is optimized around the `LFM2-24B-A2B` sparse Mixture-of-Experts (MoE) model [examples/localcowork/README.md:7](), delivering sub-400ms tool-dispatch latency at consumer hardware scale [examples/localcowork/README.md:101]().

Sources: `[examples/localcowork/README.md:1-13](), [examples/localcowork/README.md:62-70]()`

---

## System Architecture Overview

LocalCowork uses a four-tier architecture separating the Tauri React frontend, Rust agent core, local model inference server, and isolated MCP servers [examples/localcowork/README.md:59-70]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserQuery["User Natural Language Request<br/>(e.g. Scan Projects for keys)"]
        PlanPhase["Planner Model<br/>LFM2-24B-A2B"]
        SynthesizePhase["Synthesizer Model<br/>LFM2-24B-A2B"]
    end

    subgraph "CodeEntitySpace"
        Frontend["React Frontend<br/>(src/)"]
        TauriCmd["Tauri IPC Commands<br/>(src-tauri/src/commands/)"]
        ConvMgr["ConversationManager<br/>(src-tauri/src/agent_core/conversation_manager.rs)"]
        ToolRouter["ToolRouter<br/>(src-tauri/src/agent_core/tool_router.rs)"]
        Orchestrator["Orchestrator<br/>(src-tauri/src/agent_core/orchestrator.rs)"]
        PreFilter["ToolPreFilter<br/>(src-tauri/src/agent_core/tool_prefilter.rs)"]
        MCPClient["MCP Client<br/>(src-tauri/src/mcp_client/)"]
        Inference["InferenceClient<br/>(src-tauri/src/inference/client.rs)"]
        LlamaServer["llama-server<br/>(localhost:8080 / 8082)"]
        SecurityServer["Security MCP Server<br/>(mcp-servers/security/)"]
        FilesystemServer["Filesystem MCP Server<br/>(mcp-servers/filesystem/)"]
    end

    UserQuery --> Frontend
    Frontend --> TauriCmd
    TauriCmd --> ConvMgr
    ConvMgr --> ToolRouter
    ConvMgr --> Orchestrator
    ToolRouter --> PreFilter
    PreFilter --> ToolRouter
    ToolRouter --> MCPClient
    Orchestrator --> Inference
    Inference --> LlamaServer
    MCPClient --> SecurityServer
    MCPClient --> FilesystemServer
```

**Diagram: Bridging Natural Language Requests to Rust Code Entities**

Sources: `[examples/localcowork/README.md:59-73](), [examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md:18-103]()`

---

## Technology Stack & Environment Setup

The desktop application bootstraps through dedicated setup scripts that configure Node.js, Rust `tauri-cli`, Python virtual environments for individual MCP servers, and local GGUF model files [examples/localcowork/scripts/setup-dev.sh:47-150]().

```mermaid
graph TB
    subgraph "SetupEnvironmentCode"
        SetupScript["setup-dev.sh<br/>(scripts/setup-dev.sh)"]
        RootNode["npm install<br/>(package.json)"]
        RustBuild["cargo install tauri-cli<br/>(src-tauri/Cargo.toml)"]
        PyVenv["Python Virtualenv<br/>(.venv/)"]
        ServerVenvs["Per-Server venvs<br/>(mcp-servers/*/ .venv)"]
        StartScript["start-model.sh<br/>(scripts/start-model.sh)"]
        LlamaServer["llama-server<br/>(llama.cpp)"]
    end

    SetupScript --> RootNode
    SetupScript --> RustBuild
    SetupScript --> PyVenv
    SetupScript --> ServerVenvs
    StartScript --> LlamaServer
```

**Diagram: Environment Setup Pipeline**

Sources: `[examples/localcowork/scripts/setup-dev.sh:47-150](), [examples/localcowork/scripts/start-model.sh:143-180]()`

---

## Agent Core & Prompt Engineering Patterns

The agent core (`src-tauri/src/agent_core/`) manages conversation state, tool dispatch, and prompt construction [examples/localcowork/README.md:64-65](). Because small local models lack chain-of-thought internal reasoning traces, LocalCowork applies strict prompt engineering patterns (`docs/patterns/prompt-engineering-small-llms.md`) [examples/localcowork/docs/patterns/prompt-engineering-small-llms.md:10-15]():

```mermaid
graph TB
    subgraph "PromptEngineeringSpace"
        UserMsg["User Message Injection<br/>(Bracketed Context Prefix)"]
        XmlTags["XML Section Tags<br/>(<datetime>, <rules>)"]
        PreComp["Pre-Computed Values<br/>(Literal Dates/Paths)"]
        Compression["Rule Compression<br/>(Max 6 Concise Rules)"]
    end

    subgraph "RustExecutionCode"
        ChatCmd["chat.rs<br/>(build_system_prompt / send_message)"]
        Parser["tool_call_parser.rs<br/>(Bracket Syntax Parsing)"]
        Router["tool_router.rs<br/>(Tool Routing Execution)"]
    end

    UserMsg --> ChatCmd
    XmlTags --> ChatCmd
    PreComp --> ChatCmd
    Compression --> ChatCmd
    ChatCmd --> Router
    Router --> Parser
```

**Diagram: Prompt Engineering Integration with Rust Code Entities**

Sources: `[examples/localcowork/docs/patterns/prompt-engineering-small-llms.md:8-185](), [examples/localcowork/_models/config.yaml:114]()`

---

## MCP Server Ecosystem

LocalCowork integrates 75 tools across 14 MCP servers [examples/localcowork/README.md:13](). Servers are categorized into TypeScript (8 servers) and Python (6 servers) [examples/localcowork/README.md:69](). At startup, the Tauri app auto-discovers these servers [examples/localcowork/README.md:140-141]().

| Server Name | Language | Tool Count | Core Responsibility |
|-------------|----------|------------|---------------------|
| `filesystem` | TypeScript | 9 | File CRUD, recursive search, watch mode [examples/localcowork/README.md:78] |
| `document` | Python | 8 | Text extraction, diffing, PDF/DOCX generation [examples/localcowork/README.md:79] |
| `ocr` | Python | 4 | LFM Vision primary extraction with Tesseract fallback [examples/localcowork/README.md:80] |
| `knowledge` | Python | 5 | SQLite-vec vector database semantic RAG [examples/localcowork/README.md:81] |
| `security` | Python | 6 | Secret scanning, PII detection, file encryption [examples/localcowork/README.md:83] |
| `audit` | TypeScript | 4 | Audit trail reading and compliance report generation [examples/localcowork/README.md:88] |
| `system` | TypeScript | 10 | OS monitoring, sysinfo, active process querying [examples/localcowork/README.md:90] |

Sources: `[examples/localcowork/README.md:74-92](), [examples/localcowork/_models/config.yaml:22-68]()`

---

## Model Benchmarks & Dual-Model Orchestration

Benchmarks evaluate small models on tool selection accuracy and latency on consumer hardware (Apple M4 Max) [examples/localcowork/docs/model-analysis/tool-calling-benchmark-results.md:18-21]().

| Model | Active Parameters | Single-Step Accuracy | Latency | Multi-Step Chain Success |
|-------|-------------------|----------------------|---------|--------------------------|
| **LFM2-24B-A2B** | **~2.3B (MoE)** | **80%** | **390ms** | **26%** [examples/localcowork/README.md:105] |
| Mistral-Small-24B | 24B (Dense) | 85% | 1,239ms | 66% [examples/localcowork/README.md:107] |
| Gemma 3 27B | 27B (Dense) | 91% | 24,088ms | 48% [examples/localcowork/README.md:106] |
| Qwen3-30B-A3B | ~3B (MoE) | 44% | 5,938ms | 4% [examples/localcowork/README.md:110] |

LocalCowork also implements **Dual-Model Orchestration** (ADR-009) [examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md:5-103]():
1. **Plan Phase**: `LFM2-24B-A2B` decomposes the prompt into discrete task steps [examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md:71-75]().
2. **Execute Phase**: `LFM2.5-1.2B-Router-FT-v2` selects exact tools from a pre-filtered set ($K=15$) [examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md:80-86]().
3. **Synthesize Phase**: `LFM2-24B-A2B` compiles execution outputs into the final response [examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md:97-101]().

Sources: `[examples/localcowork/README.md:99-115](), [examples/localcowork/docs/model-analysis/tool-calling-benchmark-results.md:63-82](), [examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md:57-116]()`

---

# Page: Home Assistant

# Home Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/home-assistant/.env.example](examples/home-assistant/.env.example)
- [examples/home-assistant/.gitignore](examples/home-assistant/.gitignore)
- [examples/home-assistant/CLAUDE.md](examples/home-assistant/CLAUDE.md)
- [examples/home-assistant/README.md](examples/home-assistant/README.md)
- [examples/home-assistant/app/agent.py](examples/home-assistant/app/agent.py)
- [examples/home-assistant/app/server.py](examples/home-assistant/app/server.py)
- [examples/home-assistant/app/state.py](examples/home-assistant/app/state.py)
- [examples/home-assistant/app/tools/__init__.py](examples/home-assistant/app/tools/__init__.py)
- [examples/home-assistant/app/tools/handlers.py](examples/home-assistant/app/tools/handlers.py)
- [examples/home-assistant/app/tools/schemas.py](examples/home-assistant/app/tools/schemas.py)
- [examples/home-assistant/assets/Demo.gif](examples/home-assistant/assets/Demo.gif)

</details>



The Home Assistant project demonstrates an end-to-end workflow for building a local-first, privacy-preserving AI agent using Liquid Foundation Models (LFM) [examples/home-assistant/README.md:3-5](). It covers the full lifecycle from a FastAPI-based proof-of-concept to systematic benchmarking, synthetic data generation, and serverless fine-tuning with Modal to optimize tool-calling performance on consumer hardware [examples/home-assistant/CLAUDE.md:3-6]().

## System Architecture

The application follows a local-first architecture where the LFM runs via `llama-server` and communicates with a Python-based agent loop [examples/home-assistant/README.md:43-48](). The browser acts as a thin client for interaction and state visualization [examples/home-assistant/README.md:43]().

### Component Map
| Component | Responsibility | Code Entity |
|-----------|----------------|-------------|
| **Web UI** | Renders home state and chat interface | `index.html` [examples/home-assistant/app/server.py:129-130]() |
| **App Server** | Manages `llama-server` lifecycle and state | `app.server` [examples/home-assistant/app/server.py:122-123]() |
| **Agent Loop** | Orchestrates inference and tool execution | `run_agent()` [examples/home-assistant/app/agent.py:94-104]() |
| **Home State** | In-memory representation of devices | `home_state` [examples/home-assistant/app/state.py:3-20]() |
| **Inference Engine** | Local GGUF execution | `llama-server` [examples/home-assistant/app/server.py:76-86]() |

### Logical Flow
The following diagram illustrates the interaction between the user interface, server lifecycle, and agent execution.

**User Interaction to State Mutation**
```mermaid
graph TD
    User["User: 'Turn off the kitchen lights'"] -- "POST /chat" --> Server["app/server.py:chat()"]
    Server -- "calls" --> Agent["app/agent.py:run_agent()"]
    Agent -- "Inference" --> LFM["llama-server"]
    LFM -- "returns tool call" --> Agent
    Agent -- "dispatch" --> Handlers["app/tools/handlers.py"]
    Handlers -- "mutate" --> State["app/state.py:home_state"]
    State -- "update UI" --> User
```
Sources: [examples/home-assistant/app/server.py:227-241](), [examples/home-assistant/app/agent.py:94-131](), [examples/home-assistant/app/state.py:3-20](), [examples/home-assistant/README.md:49-56]()

## Tool Calling Implementation

The assistant relies on a set of predefined tools to interact with the simulated environment. A critical component is the `intent_unclear` tool, which acts as a safety valve for out-of-domain or ambiguous requests [examples/home-assistant/README.md:68-69]().

### Tool Definitions
Tools are defined using OpenAI-compatible JSON schemas in [examples/home-assistant/app/tools/schemas.py:1-96]().

*   `toggle_lights`: Controls room-specific lighting [examples/home-assistant/app/tools/handlers.py:4-6]().
*   `set_thermostat`: Adjusts temperature (60-80°F) and mode [examples/home-assistant/app/tools/handlers.py:9-12]().
*   `lock_door`: Manages security for front, back, garage, and side doors [examples/home-assistant/app/tools/handlers.py:15-17]().
*   `get_device_status`: Read-only tool for querying state [examples/home-assistant/app/tools/handlers.py:20-37]().
*   `set_scene`: Macro-style tool for multiple device adjustments (e.g., `movie_night`, `bedtime`) [examples/home-assistant/app/tools/handlers.py:40-75]().
*   `intent_unclear`: Rejection tool for ambiguous or unsupported requests [examples/home-assistant/app/tools/handlers.py:78-79]().

### The Agent Loop
The `run_agent` function in [examples/home-assistant/app/agent.py:94-104]() manages conversation state and handles tool execution. It includes a fallback parser, `_extract_lfm2_tool_calls` [examples/home-assistant/app/agent.py:35-79](), which extracts tool calls from raw text if the model fails to produce structured JSON. This handles both JSON array/object structures and Python-style function notation [examples/home-assistant/app/agent.py:51-75]().

Sources: [examples/home-assistant/app/tools/schemas.py:1-96](), [examples/home-assistant/app/tools/handlers.py:1-89](), [examples/home-assistant/app/agent.py:35-131]()

## Benchmarking and Evaluation

The project includes a systematic benchmark suite of 100+ tasks to track capability changes [examples/home-assistant/README.md:121-123]().

### Taxonomy-Based Testing
The benchmark evaluates models across three dimensions defined in [examples/home-assistant/README.md:129-136]():
1.  **Capability**: Targeted device (e.g., `lights`, `thermostat`, `rejection`).
2.  **Phrasing**: Framing of the request (`imperative`, `colloquial`, `implicit`, `question`).
3.  **Inference Depth**: Complexity of mapping (`literal`, `semantic`, `boundary`).

### Performance Baseline
| Model | Score | Notes |
|-------|-------|-------|
| gpt-4o-mini | 93/100 | Reference Ceiling [examples/home-assistant/CLAUDE.md:75]() |
| LFM2.5-1.2B-Instruct Q4_0 | 71/100 | Strong local baseline [examples/home-assistant/CLAUDE.md:76]() |
| LFM2-350M Q8_0 | 28/100 | Baseline for fine-tuning [examples/home-assistant/CLAUDE.md:77]() |
| **LFM2-350M fine-tuned** | **47/100** | +19 point improvement [examples/home-assistant/CLAUDE.md:78]() |

Sources: [examples/home-assistant/CLAUDE.md:71-79](), [examples/home-assistant/README.md:121-151]()

## Fine-Tuning Pipeline

When baseline performance is insufficient, the project provides a pipeline to generate synthetic data and fine-tune models using Modal [examples/home-assistant/README.md:10-12]().

### Data Generation Flow
The script `benchmark/datasets/generate.py` uses `gpt-4o-mini` to generate diverse Supervised Fine-Tuning (SFT) examples [examples/home-assistant/CLAUDE.md:17-18](). It utilizes **Automatic Weighting**: passing `--from-results` makes the generator prioritize taxonomy cells where the baseline model failed [examples/home-assistant/CLAUDE.md:111-116]().

### Fine-Tuning with Modal
1.  **Data Preparation**: `prepare_data.py` converts OpenAI-formatted synthetic data into the LFM-specific tool-calling format [examples/home-assistant/CLAUDE.md:19]().
2.  **Training**: Runs via `leap-finetune` on Modal with a configuration defined in [examples/home-assistant/finetune/configs/LFM2-350M.yaml:1-25]().
3.  **Export**: `export.py` merges LoRA adapters, converts the model to GGUF, and pushes it to the Hugging Face Hub [examples/home-assistant/CLAUDE.md:20]().

**Fine-Tuning Data Flow**
```mermaid
sequenceDiagram
    participant B as "Benchmark Results"
    participant G as "generate.py"
    participant P as "prepare_data.py"
    participant M as "Modal leap-finetune"
    participant E as "export.py"
    
    B ->> G: "Provide error distribution"
    G ->> G: "Weighted synthetic generation"
    G ->> P: "data.jsonl"
    P ->> P: "Convert to lfm2 format"
    P ->> M: "Upload to HF Dataset"
    M ->> M: "Train LoRA Adapter"
    M ->> E: "Download Adapter"
    E ->> E: "Merge & Quantize GGUF"
    E ->> B: "Ready for Evaluation"
```
Sources: [examples/home-assistant/CLAUDE.md:80-188](), [examples/home-assistant/README.md:200-240]()

## Deployment

The fine-tuned model is integrated directly into the FastAPI application server, which manages `llama-server` subproceses dynamically [examples/home-assistant/app/server.py:61-104]().

**Model Lifecycle Management**
1.  **Model Selection**: User triggers `start_local_model` via `POST /local-model` [examples/home-assistant/app/server.py:197-203]().
2.  **Process Management**: The server terminates any existing `llama_proc` instance [examples/home-assistant/app/server.py:68-74]().
3.  **Background Start**: `_start_llama_server_bg()` launches `llama-server` with `--hf-repo` and `--hf-file` arguments [examples/home-assistant/app/server.py:76-86]().
4.  **Health Check**: The server polls `http://localhost:8080/v1/models` until ready [examples/home-assistant/app/server.py:92-98]().

Sources: [examples/home-assistant/app/server.py:15-104](), [examples/home-assistant/app/server.py:197-203]()

---

# Page: Local Coding Assistant

# Local Coding Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/local-coding-assistant/.env.example](examples/local-coding-assistant/.env.example)
- [examples/local-coding-assistant/.gitignore](examples/local-coding-assistant/.gitignore)
- [examples/local-coding-assistant/.python-version](examples/local-coding-assistant/.python-version)
- [examples/local-coding-assistant/MEETING_INTELLIGENCE.md](examples/local-coding-assistant/MEETING_INTELLIGENCE.md)
- [examples/local-coding-assistant/README.md](examples/local-coding-assistant/README.md)
- [examples/local-coding-assistant/benchmark/results/.gitignore](examples/local-coding-assistant/benchmark/results/.gitignore)
- [examples/local-coding-assistant/benchmark/run.py](examples/local-coding-assistant/benchmark/run.py)
- [examples/local-coding-assistant/benchmark/tasks_llamacpp.py](examples/local-coding-assistant/benchmark/tasks_llamacpp.py)
- [examples/local-coding-assistant/pyproject.toml](examples/local-coding-assistant/pyproject.toml)
- [examples/local-coding-assistant/src/local_coding_assistant/__init__.py](examples/local-coding-assistant/src/local_coding_assistant/__init__.py)
- [examples/local-coding-assistant/src/local_coding_assistant/agent.py](examples/local-coding-assistant/src/local_coding_assistant/agent.py)

</details>



The **Local Coding Assistant (LCA)** is a minimal agentic coding assistant designed to mirror the architectural patterns of advanced tools like Claude Code but at a human-readable scale. It features a model-independent agentic loop and a suite of four essential coding tools, supporting both high-performance cloud backends and privacy-preserving local LFM (Liquid Foundation Model) backends via `llama.cpp` [examples/local-coding-assistant/README.md:1-5](), [examples/local-coding-assistant/MEETING_INTELLIGENCE.md:34-43]().

## System Architecture

The LCA architecture is built around a central **Agentic Loop** that coordinates between a `ContextManager`, an `LLMClient`, and a set of `TOOLS`. The design emphasizes a strict separation between the reasoning engine (LLM) and the execution environment (Tools).

### The Agentic Loop
The core logic resides in the `Agent` class [examples/local-coding-assistant/src/local_coding_assistant/agent.py:7-9](). It implements a `while True` loop that continues until the LLM provides a final text response without further tool calls [examples/local-coding-assistant/src/local_coding_assistant/agent.py:18-39]().

### Data Flow: Natural Language to Code Execution

The following diagram illustrates how a user's natural language request is transformed into code entity manipulations through the `Agent` loop.

**LCA Agentic Flow**
```mermaid
graph TD
    User["User Input"] --> AgentRun["Agent.run_turn()"]
    subgraph "Agentic Loop (agent.py)"
        AgentRun --> ContextGet["ContextManager.get_messages()"]
        ContextGet --> LLMChat["LLMClient.chat()"]
        LLMChat --> ResponseCheck{"Tool Calls?"}
        
        ResponseCheck -- "Yes" --> ToolExec["execute_tool()"]
        ToolExec --> ToolResult["Add 'tool_result' to Context"]
        ToolResult --> ContextGet
        
        ResponseCheck -- "No" --> FinalOutput["Print Text Response"]
    end
    
    subgraph "Code Entity Space (tools.py)"
        ToolExec --> ReadFile["read_file()"]
        ToolExec --> WriteFile["write_file()"]
        ToolExec --> ListDir["list_directory()"]
        ToolExec --> RunBash["run_bash()"]
    end
```
Sources: [examples/local-coding-assistant/src/local_coding_assistant/agent.py:14-54](), [examples/local-coding-assistant/src/local_coding_assistant/tools.py:4-4]()

## Core Components

### 1. Agent and Context Management
The `Agent` maintains a conversation history using the `ContextManager` [examples/local-coding-assistant/src/local_coding_assistant/agent.py:12-12](). 
- **Context Compaction**: To prevent exceeding the model's context window, the agent triggers `ContextManager.should_compact()` and executes `compact()` when thresholds are met [examples/local-coding-assistant/src/local_coding_assistant/agent.py:19-21]().
- **System Prompt**: The `SYSTEM_PROMPT` (defined in `context.py`) provides the instructions for the agent's behavior and tool usage [examples/local-coding-assistant/src/local_coding_assistant/agent.py:2-2](), [examples/local-coding-assistant/src/local_coding_assistant/agent.py:26-26]().

### 2. LLM Backend Abstraction
LCA supports multiple backends through the `LLMClient` protocol [examples/local-coding-assistant/src/local_coding_assistant/llm/base.py:1-5](). This allows the same agent logic to run against:
- **Anthropic**: Using `AnthropicClient` for cloud-based reasoning [examples/local-coding-assistant/src/local_coding_assistant/llm/anthropic_client.py:1-5]().
- **Local LFM**: Using `LlamaClient` to connect to a local `llama.cpp` server [examples/local-coding-assistant/src/local_coding_assistant/llm/llama_client.py:1-5](). The system can automatically start and stop the `llama-server` if a model path is provided [examples/local-coding-assistant/README.md:84-85]().

### 3. Coding Tools
The assistant interacts with the local filesystem and shell through four primary tools defined in `tools.py` [examples/local-coding-assistant/src/local_coding_assistant/tools.py:4-4]():

| Tool | Implementation | Description |
| :--- | :--- | :--- |
| `read_file` | `read_file(path)` | Reads the content of a specific file from disk [examples/local-coding-assistant/README.md:21-21](). |
| `write_file` | `write_file(path, content)` | Creates or overwrites a file with provided content [examples/local-coding-assistant/README.md:22-22](). |
| `list_directory` | `list_directory(path)` | Lists files and subdirectories in a given path [examples/local-coding-assistant/README.md:23-23](). |
| `run_bash` | `run_bash(command)` | Executes arbitrary shell commands (grep, git, python, etc.) [examples/local-coding-assistant/README.md:24-24](). |

Sources: [examples/local-coding-assistant/src/local_coding_assistant/agent.py:42-51](), [examples/local-coding-assistant/README.md:17-24]()

## Benchmarking and Verification

The repository includes a benchmark runner in `benchmark/run.py` to evaluate the performance of different models on coding tasks [examples/local-coding-assistant/benchmark/run.py:1-9]().

### Benchmark Architecture
The benchmark system uses an `InstrumentedLLMClient` to wrap the standard client, capturing metrics like input/output tokens, turn counts, and specific tool invocations [examples/local-coding-assistant/benchmark/run.py:55-73]().

**Benchmark Verification Logic**
```mermaid
graph LR
    subgraph "Benchmark Runner (run.py)"
        TaskRunner["run_task()"] --> FreshAgent["New Agent Instance"]
        FreshAgent --> RunTurn["Agent.run_turn(task.prompt)"]
        RunTurn --> Capture["Capture stdout (io.StringIO)"]
    end
    
    subgraph "Verification (tasks_llamacpp.py)"
        Capture --> Verifier["Task.verifier()"]
        Verifier --> ShellExec["_run() subprocess"]
        ShellExec --> CheckResult["Boolean Pass/Fail"]
    end
```
Sources: [examples/local-coding-assistant/benchmark/run.py:84-134](), [examples/local-coding-assistant/benchmark/tasks_llamacpp.py:22-37]()

### Task Suites
A specialized suite targeting the `llama.cpp` repository is provided, containing tasks of varying difficulty:
- **Easy**: Listing top-level directories or describing the project from README.md [examples/local-coding-assistant/benchmark/tasks_llamacpp.py:82-100]().
- **Medium**: Finding the public API header (`include/llama.h`) and counting API functions [examples/local-coding-assistant/benchmark/tasks_llamacpp.py:114-138]().
- **Hard**: Requiring the agent to write and execute Python scripts to analyze the codebase (e.g., `api_surface.py`, `module_sizes.py`) [examples/local-coding-assistant/benchmark/tasks_llamacpp.py:156-180]().

## Configuration
Configuration is managed via environment variables (often loaded from a `.env` file) and a `Config` dataclass [examples/local-coding-assistant/src/local_coding_assistant/config.py:1-5]().

| Variable | Default | Description |
| :--- | :--- | :--- |
| `LCA_BACKEND` | `anthropic` | Backend to use: `anthropic` or `local` [examples/local-coding-assistant/README.md:123-123](). |
| `LCA_LOCAL_BASE_URL` | `http://localhost:8080/v1` | llama.cpp server URL [examples/local-coding-assistant/README.md:126-126](). |
| `LCA_LOCAL_MODEL` | `local` | Model passed to the server (HF path or file path) [examples/local-coding-assistant/README.md:127-127](). |
| `LCA_WORKING_DIR` | `.` | Working directory for bash commands [examples/local-coding-assistant/README.md:131-131](). |

Sources: [examples/local-coding-assistant/README.md:117-132](), [examples/local-coding-assistant/src/local_coding_assistant/agent.py:10-12]()

---

# Page: Mobile Applications

# Mobile Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/car-maker-identification/README.md](examples/car-maker-identification/README.md)
- [examples/invoice-parser/README.md](examples/invoice-parser/README.md)
- [examples/invoice-parser/invoices/castlewater1.png](examples/invoice-parser/invoices/castlewater1.png)
- [examples/leap-slogan-example-ios/README.md](examples/leap-slogan-example-ios/README.md)
- [examples/telco-triage-ios/MODELS.md](examples/telco-triage-ios/MODELS.md)
- [examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift](examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift)
- [examples/telco-triage-ios/README.md](examples/telco-triage-ios/README.md)
- [examples/telco-triage-ios/TelcoTriage/App/TelcoTriageApp.swift](examples/telco-triage-ios/TelcoTriage/App/TelcoTriageApp.swift)
- [examples/telco-triage-ios/TelcoTriageTests/ChatViewModelIntegrationTests.swift](examples/telco-triage-ios/TelcoTriageTests/ChatViewModelIntegrationTests.swift)
- [examples/telco-triage-ios/TelcoTriageTests/Fixtures/TestChatHarness.swift](examples/telco-triage-ios/TelcoTriageTests/Fixtures/TestChatHarness.swift)
- [examples/telco-triage-ios/project.yml](examples/telco-triage-ios/project.yml)

</details>





## Purpose and Scope

This document covers mobile application examples for Android and iOS that demonstrate on-device AI inference using the LEAP Edge SDK. These applications showcase various use cases ranging from basic text generation to enterprise-grade support systems and multi-modal processing, all running locally without cloud dependencies.

For deployment architecture and SDK concepts, see [LEAP Edge SDK](#4.2). Detailed guides for specific applications are available on their respective child pages:
- [iOS Slogan Generator](#6.3.1) — Basic guide to SwiftUI/LeapSDK integration.
- [Telco Triage iOS](#6.3.2) — Advanced reference app for enterprise support.

Sources: [examples/telco-triage-ios/README.md:3-8](), [examples/leap-slogan-example-ios/README.md:7-15]()

---

## Overview

Mobile applications in the cookbook demonstrate LEAP SDK's capability to deploy Liquid Foundation Models (LFMs) on smartphones and tablets. All examples run inference entirely on-device, eliminating network latency, API costs, and data privacy risks [examples/telco-triage-ios/README.md:10-13]().

### Mobile Architecture Overview

The following diagram bridges the high-level system components with the specific code entities used in the mobile SDKs.

**Title: Mobile SDK Code Entity Mapping**
```mermaid
graph TB
    subgraph "Model Sources"
        HF["HuggingFaceHub<br/>LiquidAIOrganization"]
    end
    
    subgraph "Model Format"
        BUNDLE["BundleFiles<br/>LeapSDKFormat"]
        GGUF["GGUFFiles<br/>QuantizedWeights"]
    end
    
    subgraph "LEAP SDK Runtime (Code Entities)"
        LEAP_RUNTIME["LEAPRuntime"]
        MODEL_RUNNER["ModelRunnerClass<br/>Core inference engine"]
        CONVERSATION["ConversationClass<br/>History management"]
        CHAT_MESSAGE["ChatMessageStruct<br/>Multi-modal content"]
    end
    
    subgraph "Enterprise Support Logic"
        CLF_HEAD["ClassifierHeadSwift<br/>AccelerateFramework"]
        DECISION["TelcoDecisionVector<br/>Typed policy signals"]
    end
    
    subgraph "Android Applications (Kotlin)"
        ANDROID_CHAT["LeapChat<br/>JetpackCompose"]
        ANDROID_AUDIO["VoiceAssistant<br/>LFM2.5-Audio-1.5B"]
    end
    
    subgraph "iOS Applications (Swift)"
        IOS_SLOGAN["LeapSloganExample<br/>Basic generation"]
        IOS_TELCO["TelcoTriage<br/>Classifier-backed support"]
    end
    
    HF --> BUNDLE
    HF --> GGUF
    BUNDLE --> LEAP_RUNTIME
    GGUF --> LEAP_RUNTIME
    LEAP_RUNTIME --> MODEL_RUNNER
    MODEL_RUNNER --> CONVERSATION
    CONVERSATION --> CHAT_MESSAGE
    
    MODEL_RUNNER --> CLF_HEAD
    CLF_HEAD --> DECISION
    DECISION --> IOS_TELCO
    
    CHAT_MESSAGE --> ANDROID_CHAT
    CONVERSATION --> IOS_SLOGAN
    CONVERSATION --> IOS_TELCO
```

Sources: [examples/leap-slogan-example-ios/README.md:26-43](), [examples/telco-triage-ios/README.md:51-90](), [examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift:1-14]()

---

## Enterprise Reference: Telco Triage

The **Telco Triage** app is a comprehensive SwiftUI reference for a private, edge-first support assistant [examples/telco-triage-ios/README.md:3-4](). It moves beyond simple chat by implementing a decision vector architecture with state-aware retrieval and deterministic policy control [examples/telco-triage-ios/README.md:9-17]().

### Key Architectural Features
- **Shared Forward Pass**: Uses one resident `LFM2.5-350M` base model with multiple classifier heads to produce support decisions in a single pass [examples/telco-triage-ios/README.md:51-57]().
- **Local RAG**: Employs canonical support knowledge units for sub-second, deterministic retrieval [examples/telco-triage-ios/README.md:36-39]().
- **Classifier-Backed Routing**: Uses `ClassifierHead.swift` to run linear projections over the LFM hidden state using Apple's `Accelerate.framework` [examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift:8-10]().
- **Policy Control**: Swift code owns route selection, tool gating, and response composition to ensure deterministic behavior [examples/telco-triage-ios/README.md:9-17]().

For details and subsystem breakdowns, see [Telco Triage iOS](#6.3.2).

Sources: [examples/telco-triage-ios/README.md:1-47](), [examples/telco-triage-ios/MODELS.md:29-49](), [examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift:1-14]()

---

## iOS Slogan Generator

The **LeapSloganExample** serves as the entry-point tutorial for developers new to the LEAP SDK on iOS. It demonstrates the fundamental three-layer architecture separating views, business logic, and AI inference [examples/leap-slogan-example-ios/README.md:26-43]().

### Implementation Highlights
- **Async Loading**: Models are loaded asynchronously from the app bundle using `Leap.load(url:)` [examples/leap-slogan-example-ios/README.md:185-188]().
- **Real-time Streaming**: Implements real-time token streaming to update the UI progressively as generation occurs [examples/leap-slogan-example-ios/README.md:56-64]().

For details, see [iOS Slogan Generator](#6.3.1).

Sources: [examples/leap-slogan-example-ios/README.md:26-68](), [examples/leap-slogan-example-ios/README.md:163-204]()

---

## Technical Requirements

### Model Artifacts
Mobile applications require optimized model packages to operate efficiently within mobile resource constraints:
- **LFM2.5-350M**: The recommended resident base model for mobile deployments [examples/telco-triage-ios/README.md:75]().
- **Classifier Weights**: Binary projection weights (`.bin` and `.json`) executed on top of the backbone hidden state [examples/telco-triage-ios/MODELS.md:45]().
- **Model Bundles**: Packaged assets containing configurations, weights, and tokenizer definitions for LEAP SDK [examples/leap-slogan-example-ios/README.md:107-111]().

### Development Environment
- **iOS Target**: Xcode 15+ and iOS 17.0+ deployment targets for physical devices [examples/telco-triage-ios/project.yml:4-6]().
- **Package Dependencies**: Integration requires Swift Package Manager products such as `LeapSDK`, `LeapSDKTypes`, and `LlamaSwift` [examples/leap-slogan-example-ios/README.md:99-103](), [examples/telco-triage-ios/project.yml:61-69]().

Sources: [examples/telco-triage-ios/README.md:123-134](), [examples/leap-slogan-example-ios/README.md:72-113](), [examples/telco-triage-ios/project.yml:1-70]()

---

# Page: iOS Slogan Generator

# iOS Slogan Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/car-maker-identification/README.md](examples/car-maker-identification/README.md)
- [examples/invoice-parser/README.md](examples/invoice-parser/README.md)
- [examples/invoice-parser/invoices/castlewater1.png](examples/invoice-parser/invoices/castlewater1.png)
- [examples/leap-slogan-example-ios/README.md](examples/leap-slogan-example-ios/README.md)

</details>



The iOS Slogan Generator is a reference application demonstrating how to integrate the LeapSDK into a native Apple ecosystem. It provides a complete end-to-end implementation of local AI inference, moving from bundle loading to real-time streaming generation within a standard mobile architecture.

## Purpose and Scope

This guide covers the technical implementation of an on-device creative slogan generator requiring no internet connection [examples/leap-slogan-example-ios/README.md:7-13](). It highlights the efficiency of small language models (SLMs) such as **LFM2-350M** on iOS hardware and details the three-layer architectural pattern separating SwiftUI views, observable view models, and the LeapSDK runtime [examples/leap-slogan-example-ios/README.md:26-43]().

### Technical Stack
*   **Language**: Swift 5.9+ [examples/leap-slogan-example-ios/README.md:76-76]()
*   **UI Framework**: SwiftUI [examples/leap-slogan-example-ios/README.md:85-86]()
*   **Inference Engine**: `LeapSDK` and `LeapSDKTypes` (distributed via Swift Package Manager) [examples/leap-slogan-example-ios/README.md:89-103]()
*   **State Management**: Swift Observation (`@Observable`) [examples/leap-slogan-example-ios/README.md:137-140]()

Sources: [examples/leap-slogan-example-ios/README.md:1-156]()

---

## Architecture and Data Flow

The application isolates concerns into three distinct layers. The architecture bridges natural language tasks to concrete code entities provided by the Swift SDK.

### System Architecture Diagram

```mermaid
graph TD
    subgraph "SwiftUI View Layer"
        ContentView["ContentView.swift"]
    end

    subgraph "ViewModel Layer"
        ViewModel["SloganViewModel"]
    end

    subgraph "LeapSDK Layer"
        Runner["ModelRunner"]
        Conv["Conversation"]
    end

    ContentView -- "Triggers generateSlogan()" --> ViewModel
    ViewModel -- "Initializes via Leap.load()" --> Runner
    ViewModel -- "Sends ChatMessage" --> Conv
    Conv -- "Streams Tokens" --> ViewModel
    ViewModel -- "Updates @Observable state" --> ContentView
```
Sources: [examples/leap-slogan-example-ios/README.md:28-43](), [examples/leap-slogan-example-ios/README.md:131-156]()

### Slogan Generation Sequence

The interaction flow handles asynchronous model responses, updating the UI per-token via delta events.

```mermaid
sequenceDiagram
    participant User as "User(UI)"
    participant VM as "SloganViewModel"
    participant SDK as "ModelRunner"
    
    User->>VM: "Input Business + Tap Generate"
    VM->>VM: "Set isGenerating = true"
    VM->>SDK: "conversation.chat(message)"
    loop Token Streaming
        SDK-->>VM: ".delta(token)"
        VM->>User: "Update generatedSlogan string"
    end
    SDK-->>VM: ".complete"
    VM->>VM: "Set isGenerating = false"
    VM->>User: "Enable UI Controls"
```
Sources: [examples/leap-slogan-example-ios/README.md:47-68](), [examples/leap-slogan-example-ios/README.md:220-227]()

Sources: [examples/leap-slogan-example-ios/README.md:28-68](), [examples/leap-slogan-example-ios/README.md:131-227]()

---

## Implementation Details

### 1. Model Loading
The SDK requires a packaged `.bundle` resource containing the model weights and runtime configurations [examples/leap-slogan-example-ios/README.md:107-108](). Loading occurs asynchronously to preserve main thread responsiveness.

*   **`Leap.load(url:)`**: An asynchronous factory method that instantiates the `ModelRunner` from a bundle file URL [examples/leap-slogan-example-ios/README.md:187-187]().
*   **`Conversation`**: Manages dialogue history and context windows, initialized directly with the active `ModelRunner` [examples/leap-slogan-example-ios/README.md:190-193]().

Sources: [examples/leap-slogan-example-ios/README.md:168-204]()

### 2. Streaming Generation
Token generation is driven through the `Conversation.chat()` asynchronous interface [examples/leap-slogan-example-ios/README.md:220-227]().

| Event Type | Action |
| :--- | :--- |
| `.delta(String)` | Appends incremental tokens to `generatedSlogan`, triggering a UI refresh [examples/leap-slogan-example-ios/README.md:58-63](). |
| `.complete` | Concludes generation and resets `isGenerating` state flags [examples/leap-slogan-example-ios/README.md:65-67](). |
| `.error` | Traps execution faults and populates `errorMessage` [examples/leap-slogan-example-ios/README.md:198-202](). |

Sources: [examples/leap-slogan-example-ios/README.md:47-68](), [examples/leap-slogan-example-ios/README.md:198-202]()

### 3. Dependency Management
The project integrates dependencies through Swift Package Manager (`https://github.com/Liquid4All/leap-ios.git`) [examples/leap-slogan-example-ios/README.md:93-97](). Runtime linking requires both package products:
1.  `LeapSDK`: Core model runner and execution engine [examples/leap-slogan-example-ios/README.md:100-100]().
2.  `LeapSDKTypes`: Shared type structures and definitions [examples/leap-slogan-example-ios/README.md:101-101]().

Sources: [examples/leap-slogan-example-ios/README.md:89-103]()

---

## Performance Considerations

*   **Model Selection**: While alternative variants are supported, **LFM2-350M** (~500MB) is recommended to optimize mobile footprint and token generation throughput [examples/leap-slogan-example-ios/README.md:110-111]().
*   **Hardware Acceleration**: On-device execution targets Apple Silicon Neural Engine and GPU acceleration. Simulator performance is non-representative of physical device speeds [examples/leap-slogan-example-ios/README.md:78-79]().
*   **MainActor Thread Safety**: State mutations inside `SloganViewModel` are bound to `@MainActor` to guarantee thread-safe UI updates during async stream iterations [examples/leap-slogan-example-ios/README.md:169-170](), [examples/leap-slogan-example-ios/README.md:221-222]().

Sources: [examples/leap-slogan-example-ios/README.md:72-111](), [examples/leap-slogan-example-ios/README.md:169-222]()

---

# Page: Telco Triage iOS

# Telco Triage iOS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/telco-triage-ios/ARCHITECTURE.md](examples/telco-triage-ios/ARCHITECTURE.md)
- [examples/telco-triage-ios/INTEGRATION_GUIDE.md](examples/telco-triage-ios/INTEGRATION_GUIDE.md)
- [examples/telco-triage-ios/MODELS.md](examples/telco-triage-ios/MODELS.md)
- [examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift](examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift)
- [examples/telco-triage-ios/README.md](examples/telco-triage-ios/README.md)
- [examples/telco-triage-ios/TelcoTriage/App/TelcoTriageApp.swift](examples/telco-triage-ios/TelcoTriage/App/TelcoTriageApp.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift](examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnitCorpus.swift](examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnitCorpus.swift)
- [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift](examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift)
- [examples/telco-triage-ios/TelcoTriageTests/ChatViewModelIntegrationTests.swift](examples/telco-triage-ios/TelcoTriageTests/ChatViewModelIntegrationTests.swift)
- [examples/telco-triage-ios/TelcoTriageTests/Fixtures/TestChatHarness.swift](examples/telco-triage-ios/TelcoTriageTests/Fixtures/TestChatHarness.swift)
- [examples/telco-triage-ios/project.yml](examples/telco-triage-ios/project.yml)

</details>



## Purpose and Scope

Telco Triage is a SwiftUI reference application demonstrating a private, on-device home internet support assistant [examples/telco-triage-ios/README.md:3-7](). It implements an **edge-first support architecture** using Liquid Foundation Models (LFMs) to handle high-volume, low-risk customer interactions entirely on-device [examples/telco-triage-ios/README.md:3-12](). 

The application showcases a "local-first" pattern where a compact **LFM2.5-350M** base model is augmented with specialized classifier heads and LoRA adapters [examples/telco-triage-ios/README.md:31-35](). This parent wiki page provides a high-level architectural overview of the Telco Triage reference app, detailing its separation of model-driven understanding from deterministic Swift policy control, local retrieval, tool execution, and pipeline tracing.

For detailed technical dives into each subsystem, refer to the child pages:
- **Understanding and Dialogue State**: See [Understanding and Dialogue State](#6.3.2.1) for classifier heads, turn-relation strategy, and blackboard state management.
- **Retrieval, Policy, and Answer Composition**: See [Retrieval, Policy, and Answer Composition](#6.3.2.2) for BM25 hierarchy retrieval, policy routing lanes, and the deterministic answer composer.
- **Chat UI, Tools, and Branding**: See [Chat UI, Tools, and Branding](#6.3.2.3) for SwiftUI chat views, tool registry, customer context, and voice integration.
- **Model Bundles, Testing, and Distribution**: See [Model Bundles, Testing, and Distribution](#6.3.2.4) for model artifacts, bootstrap scripts, and XCTest suites.

Sources: [examples/telco-triage-ios/README.md:1-20](), [examples/telco-triage-ios/ARCHITECTURE.md:1-13]()

---

## High-Level Runtime Flow

The core design principle of Telco Triage is separating model output from product control flow [examples/telco-triage-ios/ARCHITECTURE.md:84-86](). The model acts as an understanding engine that classifies intent, relation, and safety signals, while deterministic Swift code owns state, retrieval, routing policy, and answer rendering [examples/telco-triage-ios/MODELS.md:8-12]().

**Natural Language Space to Code Entity Pipeline**
```mermaid
flowchart TD
    A["Natural Language User Turn"] --> B["TelcoSupportSession<br/>examples/telco-triage-ios/Core/Orchestration/TelcoSupportSession.swift"]
    B --> C["TelcoTurnRelationV4Strategy<br/>examples/telco-triage-ios/Core/Intelligence/Understanding/TelcoTurnRelationV4Strategy.swift"]
    C --> D["TelcoSharedUnderstandingClassifying<br/>examples/telco-triage-ios/Core/Intelligence/TelcoSharedUnderstanding.swift"]
    D --> E["TelcoDialogueBlackboard<br/>examples/telco-triage-ios/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift"]
    E --> F["BM25HierarchyRetriever<br/>examples/telco-triage-ios/Core/Retrieval/BM25HierarchyRetriever.swift"]
    F --> G["TelcoPolicyEngine<br/>examples/telco-triage-ios/Core/Intelligence/TelcoPolicyEngine.swift"]
    G --> H["DeterministicAnswerComposer<br/>examples/telco-triage-ios/Core/Composer/AnswerComposer.swift"]
    H --> I["Host UI & Session State"]
```
Sources: [examples/telco-triage-ios/README.md:28-42](), [examples/telco-triage-ios/ARCHITECTURE.md:39-53]()

---

## Model Stack and Architecture

The runtime executes on a single local base model (`lfm25-350m-base-Q4_K_M.gguf`) loaded into a shared `LlamaBackend` actor [examples/telco-triage-ios/README.md:75](), [examples/telco-triage-ios/ARCHITECTURE.md:111-131](). Adapters and classifier head projections are applied dynamically without reloading the backbone.

**Model Artifact to Code Entity Mapping**
```mermaid
classDiagram
    class LlamaBackend {
        +setAdapter(path, scale)
        +embeddings(prompt)
    }
    class ClassifierHead {
        +classify(hiddenState)
        +id2label: [Int: String]
    }
    class RAGUnitCorpus {
        +loadFromBundle()
        +unit(pageID)
    }
    class DeterministicAnswerComposer {
        +compose(query, route, evidence)
    }
    LlamaBackend --> ClassifierHead : "feeds hidden state via Accelerate"
    RAGUnitCorpus --> DeterministicAnswerComposer : "supplies canonical RAGUnit"
```
Sources: [examples/telco-triage-ios/MODELS.md:30-45](), [Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift:14-116]()

### Runtime Model Inventory
| Artifact | Role / Purpose |
| :--- | :--- |
| `lfm25-350m-base-Q4_K_M.gguf` | Resident base LFM2.5-350M model [examples/telco-triage-ios/README.md:75]() |
| `telco-shared-clf-v1.gguf` | Shared support understanding adapter for multi-head classification [examples/telco-triage-ios/README.md:76]() |
| `telco-turn-relation-v4.gguf` | Stateful relation adapter for multi-turn follow-ups and repair turns [examples/telco-triage-ios/README.md:77]() |
| `telco-*_classifier_*` | Nine classifier head projections (intent, lane, tool, PII, etc.) [examples/telco-triage-ios/README.md:78-80]() |
| `rag-units-v1.json` | Canonical support corpus for local BM25 RAG [examples/telco-triage-ios/README.md:72]() |

Sources: [examples/telco-triage-ios/README.md:70-84](), [examples/telco-triage-ios/MODELS.md:30-45]()

---

## Subsystem Overview & Child Page Links

Telco Triage is organized into four main architectural domains. For full implementation details, code paths, and test coverages, see the respective child pages:

1. **Understanding and Dialogue State (`6.3.2.1`)**
   - Documents the shared understanding classifier heads, turn-relation v4 strategy, state operation resolvers, and the blackboard state machine. For details, see [Understanding and Dialogue State](#6.3.2.1).
2. **Retrieval, Policy, and Answer Composition (`6.3.2.2`)**
   - Covers the `RAGUnit` schema, `BM25HierarchyRetriever` parity guarantees, policy routing lanes, and the `DeterministicAnswerComposer`. For details, see [Retrieval, Policy, and Answer Composition](#6.3.2.2).
3. **Chat UI, Tools, and Branding (`6.3.2.3`)**
   - Details the SwiftUI chat architecture (`ChatView`, `ChatViewModel`), device tool registry, voice transcription coordinators, and brand themes. For details, see [Chat UI, Tools, and Branding](#6.3.2.3).
4. **Model Bundles, Testing, and Distribution (`6.3.2.4`)**
   - Covers model artifact packaging, `bootstrap-models.sh`, `model_manifest.json`, and the comprehensive XCTest suite (`TelcoTriageTests`). For details, see [Model Bundles, Testing, and Distribution](#6.3.2.4).

Sources: [examples/telco-triage-ios/INTEGRATION_GUIDE.md:31-70](), [examples/telco-triage-ios/ARCHITECTURE.md:68-83]()

---

# Page: Understanding and Dialogue State

# Understanding and Dialogue State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/LlamaBackend+Embeddings.swift](examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/LlamaBackend+Embeddings.swift)
- [examples/telco-triage-ios/Packages/LFMEngine/Tests/LFMEngineTests/EmbeddingPoolingTests.swift](examples/telco-triage-ios/Packages/LFMEngine/Tests/LFMEngineTests/EmbeddingPoolingTests.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Composer/AnswerComposer.swift](examples/telco-triage-ios/TelcoTriage/Core/Composer/AnswerComposer.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/ClassifierBackedInference.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/ClassifierBackedInference.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/LFMKBEmbeddingIndex.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/LFMKBEmbeddingIndex.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/MultiTurnHeuristics.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/MultiTurnHeuristics.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/StageBGenerator.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/StageBGenerator.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoChatDispatcher.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoChatDispatcher.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoPolicyEngine.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoPolicyEngine.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstanding.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstanding.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoStageAClassifier.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoStageAClassifier.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/QueryUnderstandingClassifier.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/QueryUnderstandingClassifier.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/RelationalHeads.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/RelationalHeads.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoStateOperation.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoStateOperation.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoTurnRelationV4Strategy.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoTurnRelationV4Strategy.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Model/LlamaAdapterBackend.swift](examples/telco-triage-ios/TelcoTriage/Core/Model/LlamaAdapterBackend.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatMessageRow.swift](examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatMessageRow.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatViewModel.swift](examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatViewModel.swift)

</details>



## Purpose and Scope

This document details the understanding and dialogue state architecture of the Telco Triage reference application (`examples/telco-triage-ios/`). This sub-system is responsible for on-device natural language classification, multi-turn conversational tracking, explicit state-operation resolution, dialogue blackboard reduction, and deterministic fallback heuristics. 

The architecture rejects free-form conversational generation in favor of a hybrid approach: an on-device LFM2.5-350M backbone extracts semantic intent vectors via lightweight linear classifier heads, while pure Swift policy engines, reducers, and deterministic composers control execution paths, tool gating, and response formatting.

---

## 1. On-Device Inference Layer (`LFMEngine`, `ClassifierHead`, & `LlamaAdapterBackend`)

The foundation of the understanding pipeline is the on-device inference layer provided by `LFMEngine` and wrapped by `LlamaAdapterBackend` [examples/telco-triage-ios/TelcoTriage/Core/Model/LlamaAdapterBackend.swift:16-21](). 

### Architecture and Base Model Selection

* **Base Model**: The system loads `lfm25-350m-base-Q4_K_M` [examples/telco-triage-ios/TelcoTriage/Core/Model/LlamaAdapterBackend.swift:83](). **Critical constraint**: LoRA adapters and linear classifier heads are trained exclusively against the *Base* model, not DPO or Instruct variants. Applying adapters to DPO weights causes semantic drift and severe output degradation.
* **Embedding Pooling**: Because LFM2.5 architectures utilize convolutional final layers where last-token pooling captures only a small window (~3 tokens), the classifier pipeline relies on mean-pooled token embeddings (`meanPooledEmbeddingWithAdapter`) across all token hidden states [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:132-140]().

### `LlamaAdapterBackend` Class

`LlamaAdapterBackend` conforms to `AdapterInferenceBackend` and routes text generation and adapter application through a shared `LlamaBackend` instance [examples/telco-triage-ios/TelcoTriage/Core/Model/LlamaAdapterBackend.swift:16-21](). It handles prompt translation to chat messages and ensures adapters are detached or switched cleanly via `generateWithAdapter(messages:adapterPath:maxTokens:temperature:stopSequences:clearCache:outputMode:)` [examples/telco-triage-ios/TelcoTriage/Core/Model/LlamaAdapterBackend.swift:33-45]().

```mermaid
graph TD
    subcall1["User Query / Chat History"] --> adapterBackend["LlamaAdapterBackend.generate"]
    adapterBackend --> llamaBackend["LShared LlamaBackend"]
    llamaBackend --> model["lfm25-350m-base-Q4_K_M GGUF"]
    model --> output["Generated Text / Hidden States"]

    Sources: "examples/telco-triage-ios/TelcoTriage/Core/Model/LlamaAdapterBackend.swift:16-46"
```

Sources: `examples/telco-triage-ios/TelcoTriage/Core/Model/LlamaAdapterBackend.swift:16-65`

---

## 2. Shared Understanding Classifier Heads (`TelcoSharedUnderstandingClassifier` & ADR-026)

Per ADR-026, the application implements a unified understanding pass: a single forward pass through the shared `telco-shared-clf-v1` LoRA adapter projects across **nine primary linear classifier heads** (plus an optional tenth off-domain head from ADR-032) [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:28-51]().

### The Nine Classifier Heads

`TelcoSharedUnderstandingClassifier` manages and executes the following heads in parallel following the backbone forward pass:

1. **`supportIntentHead`**: Classifies user goal intent (e.g., info retrieval, troubleshooting, agent handoff) [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:37]().
2. **`issueComplexityHead`**: Assesses whether the issue requires local RAG, human support, or backend state [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:38]().
3. **`routingLaneHead`**: Determines the overarching routing lane (local triage, cloud assist, escalation) [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:39]().
4. **`cloudRequirementsHead`**: Multi-label head indicating dependencies on live cloud systems [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:40]().
5. **`requiredToolHead`**: Identifies whether a device tool or cloud tool is necessary [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:41]().
6. **`escalationRiskHead`**: Detects churn risk, complaints, or urgent sentiment [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:42]().
7. **`piiRiskHead`**: Screens for sensitive payment or identity data (`containsPaymentIdentityData`) [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:43]().
8. **`transcriptQualityHead`**: Evaluates ASR uncertainty and partial input quality [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:44]().
9. **`slotCompletenessHead`**: Multi-label head tracking missing parameter slots (device, location, time, accountRef) [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:45]().
10. **`topicScopeHead`** (Additive ADR-032 Pilot): Optional off-domain topic scope gate operating at a high-precision threshold of `0.97` [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:46-47](), [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstanding.swift:22]().

```mermaid
graph TD
    Query["User Query"] --> Embed["LlamaBackend.meanPooledEmbeddingWithAdapter"]
    Embed --> SharedLoRA["telco-shared-clf-v1 LoRA Embedding Vector"]
    
    SharedLoRA --> H1["supportIntentHead"]
    SharedLoRA --> H2["issueComplexityHead"]
    SharedLoRA --> H3["routingLaneHead"]
    SharedLoRA --> H4["cloudRequirementsHead"]
    SharedLoRA --> H5["requiredToolHead"]
    SharedLoRA --> H6["escalationRiskHead"]
    SharedLoRA --> H7["piiRiskHead"]
    SharedLoRA --> H8["transcriptQualityHead"]
    SharedLoRA --> H9["slotCompletenessHead"]
    SharedLoRA --> H10["topicScopeHead (ADR-032)"]

    H1 --> Vector["TelcoSharedUnderstanding Vector"]
    H2 --> Vector
    H3 --> Vector
    H4 --> Vector
    H5 --> Vector
    H6 --> Vector
    H7 --> Vector
    H8 --> Vector
    H9 --> Vector
    H10 --> Vector

    Sources: "examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:34-126", "examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstanding.swift:32-45"
```

Sources: `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:28-126`, `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstanding.swift:32-45`

---

## 3. Turn-Relation Strategy (`TelcoTurnRelationV4Strategy` & ADR-028)

While single-input heads categorize the current turn in isolation, conversations require tracking the *relationship between turns*. ADR-028 establishes the `TelcoTurnRelationV4Strategy` for 12-way turn classification using `telco-turn-relation-v4.gguf` [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoTurnRelationV4Strategy.swift:24-47]().

### Prompt Construction and Classification Pipeline

The strategy constructs a structured prompt combining current user input, prior conversational state, and metadata before executing mean-pooling and classification [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoTurnRelationV4Strategy.swift:96-111]():

```swift
    static func classifierText(
        currentUserQuery: String,
        priorUserText: String?,
        priorAssistantText: String?,
        runtimeState: RelationalRuntimeState
    ) -> String {
        [
            "[CURRENT_USER]: \(currentUserQuery)",
            "[PRIOR_USER]: \(Self.valueOrNone(Self.summarize(priorUserText)))",
            "[PRIOR_ASSISTANT_SUMMARY]: \(Self.valueOrNone(priorAssistantText))",
            "[PRIOR_ROUTE]: \(Self.valueOrNone(runtimeState.priorRoute))",
            "[PRIOR_PAGE_ID]: \(Self.valueOrNone(runtimeState.priorPageID))",
            "[PRIOR_LINK_ID]: \(Self.valueOrNone(runtimeState.priorLinkID))",
            "[PENDING_TOOL]: \(Self.valueOrNone(runtimeState.pendingTool))",
            "[PENDING_CONFIRMATION]: \(runtimeState.pendingConfirmation ? "true" : "false")",
            "[PENDING_CLARIFICATION]: \(Self.valueOrNone(runtimeState.pendingClarification))",
            "[FRUSTRATION_COUNT]: \(runtimeState.frustrationCount)",
        ].joined(separator: "\n")
    }
```

The resulting `TelcoTurnRelation` enumeration includes categories such as `.independentNewTask`, `.continuationSameTask`, `.stepFocus`, `.clarificationAnswer`, `.confirmationYes`, `.confirmationNo`, `.repairCannotFind`, `.repairFailed`, and `.topicSwitch` [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift:3-16]().

Sources: `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoTurnRelationV4Strategy.swift:24-166`, `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/RelationalHeads.swift:1-86`

---

## 4. Explicit Dialogue State Operations (`TelcoStateOperation` & ADR-029 §7)

Inspired by State-Tracking for Conversational Search (SOM-DST), ADR-029 decouples *what the user is asking* from *what should happen to the dialogue state*. 

### `TelcoStateOperation` Enum

`TelcoStateOperation` explicitly defines state modifications per turn prior to retrieval and policy execution [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoStateOperation.swift:3-74]():

| State Operation | Description |
| :--- | :--- |
| `.carryoverActiveTask` | Continues active task; prior page and link remain the working set. |
| `.reuseActiveEvidence` | Reuses previously surfaced evidence (ambiguous continuation/repair) instead of re-retrieving. |
| `.retrieveWithPriorBias` | Retrieves fresh evidence, biasing ranking toward the prior page/link (step focus). |
| `.retrieveFresh` | Retrieves fresh evidence, ignoring stale context. |
| `.clearContextTopicSwitch` | User explicitly pivoted ("actually, instead..."); drops active page/link/tool. |
| `.clarificationAnswer` | Resolves pending slot and continues task. |
| `.repairCannotFind` / `.repairFailed` | Handles missing UI elements or failed instructions by reusing active task context. |
| `.confirmationYes` / `.confirmationNo` | Manages pending tool confirmations. |
| `.unsupportedBackendOrOutOfScope` | Prevents local RAG for unsupported external actions (billing/account/orders). |

### Retrieval Strategy Projection

The operation maps directly to a `TelcoRetrievalStrategy` which dictates database behavior [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoStateOperation.swift:76-92]():
* `.none`: No retrieval consulted (escalation/clarification).
* `.fresh`: Fresh retrieval without context.
* `.priorBias`: Fresh retrieval biased toward prior page/link.
* `.reusePrior`: Bypasses retrieval, reusing active task prior evidence.

Sources: `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoStateOperation.swift:1-127`

---

## 5. Dialogue Blackboard and Reducer (`TelcoDialogueBlackboard` & `TelcoDialogueBlackboardReducer`)

Conversation memory and control state are consolidated within `TelcoDialogueBlackboard` [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift:104-122]().

### Blackboard Structure and Immutable Reducer

The blackboard tracks active task identifiers, prior page/link IDs, pending tool confirmations, frustration counts, and a complete `auditTrail` of `TelcoBlackboardEvent` records [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift:104-122](). 

State transitions are governed by `TelcoDialogueBlackboardReducer.reduce(_:userTurn:observedRelation:understanding:...)`, a pure functional reducer that accepts the current blackboard state alongside incoming model outcomes and outputs an updated immutable state instance [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift:174-185]().

```mermaid
graph TD
    BB["TelcoDialogueBlackboard (Turn n)"] --> Reducer["TelcoDialogueBlackboardReducer.reduce"]
    Input["User Turn + TurnRelation + Understanding"] --> Reducer
    Reducer --> NewBB["TelcoDialogueBlackboard (Turn n+1)"]
    NewBB --> RetrievalCtx["RetrievalContext (priorPageID, priorLinkID)"]
    NewBB --> Audit["Audit Trail (TelcoBlackboardEvent)"]

    Sources: "examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift:104-185"
```

Sources: `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift:1-186`

---

## 6. Multi-Turn Heuristics (`MultiTurnHeuristics.swift`)

To guarantee deterministic behavior and protect against model hallucination on boundary turns, the dispatcher incorporates a suite of pure-function heuristics (`MultiTurnHeuristics.swift`) [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/MultiTurnHeuristics.swift:1-30]():

* **`isAffirmative(_:)`**: Detects bare affirmative forms (`"yes"`, `"ok"`, `"do it"`), ignoring phrases with embedded directives [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/MultiTurnHeuristics.swift:36-43]().
* **`isDidntWork(_:)`**: Identifies failure report patterns to increment frustration counts and trigger agent escalation [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/MultiTurnHeuristics.swift:47-55]().
* **`hasTopicSwitchPrefix(_:)`**: Detects prefix cues like `"actually"`, `"instead"`, or `"never mind"` [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/MultiTurnHeuristics.swift:60-65]().
* **`isShortFollowup(_:maxContentTokens:)`**: Recognizes sparse queries (bare wh-words, anaphoric pronouns, or slot-accrual prepositional phrases) requiring prior context [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/MultiTurnHeuristics.swift:82-100]().
* **`isCannotFindRepairFollowup(_:)`**: Matches phrases indicating inability to locate on-screen guidance (`"can't find"`, `"don't see"`) [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/MultiTurnHeuristics.swift:105-121]().
* **`isFieldLookupQuestion(_:)`**: Identifies explicit requests for local property data (e.g., Wi-Fi SSID, network name, password) which must bypass step-focus reduction [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/MultiTurnHeuristics.swift:127-147]().

Sources: `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/MultiTurnHeuristics.swift:1-147`

---

## End-to-End Dialogue State & Understanding Flow

The following diagram bridges natural language input to code entity execution across the understanding and state stack:

```mermaid
graph TD
    NL["Natural Language Query"] --> Heuristics["MultiTurnHeuristics.isShortFollowup / isAffirmative"]
    NL --> Understanding["TelcoSharedUnderstandingClassifier.classify"]
    NL --> Relation["TelcoTurnRelationV4Strategy.classifyFromText"]

    Understanding --> StateOp["TelcoStateOperationResolver.resolve"]
    Relation --> StateOp
    Heuristics --> StateOp

    StateOp --> Reducer["TelcoDialogueBlackboardReducer.reduce"]
    Reducer --> Retrieval["BM25HierarchyRetriever + RetrievalContext"]
    Retrieval --> Policy["TelcoPolicyEngine.deriveRoute"]
    Policy --> Composer["DeterministicAnswerComposer.compose"]

    Sources: "examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:128-143", "examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoTurnRelationV4Strategy.swift:85-114", "examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift:174-185", "examples/telco-triage-ios/TelcoTriage/Core/Composer/AnswerComposer.swift:48-55"
```

Sources: `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:128-143`, `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoTurnRelationV4Strategy.swift:85-114`, `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift:174-185`, `examples/telco-triage-ios/TelcoTriage/Core/Composer/AnswerComposer.swift:41-55`

---

# Page: Retrieval, Policy, and Answer Composition

# Retrieval, Policy, and Answer Composition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/telco-triage-ios/ARCHITECTURE.md](examples/telco-triage-ios/ARCHITECTURE.md)
- [examples/telco-triage-ios/INTEGRATION_GUIDE.md](examples/telco-triage-ios/INTEGRATION_GUIDE.md)
- [examples/telco-triage-ios/TelcoTriage/Core/Composer/ComposerGrading.swift](examples/telco-triage-ios/TelcoTriage/Core/Composer/ComposerGrading.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Composer/ComposerRoute.swift](examples/telco-triage-ios/TelcoTriage/Core/Composer/ComposerRoute.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/RegexQueryExtractor.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/RegexQueryExtractor.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift](examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnitCorpus.swift](examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnitCorpus.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Retrieval/BM25HierarchyRetriever.swift](examples/telco-triage-ios/TelcoTriage/Core/Retrieval/BM25HierarchyRetriever.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Retrieval/RetrievalContext.swift](examples/telco-triage-ios/TelcoTriage/Core/Retrieval/RetrievalContext.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatViewModel+GroundedQA.swift](examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatViewModel+GroundedQA.swift)
- [examples/telco-triage-ios/TelcoTriage/Resources/knowledge-base.json](examples/telco-triage-ios/TelcoTriage/Resources/knowledge-base.json)
- [examples/telco-triage-ios/TelcoTriage/Resources/rag-units-v1.json](examples/telco-triage-ios/TelcoTriage/Resources/rag-units-v1.json)
- [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift](examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift)
- [examples/telco-triage-ios/TelcoTriageTests/BM25HierarchyRetrieverSwiftParityTests.swift](examples/telco-triage-ios/TelcoTriageTests/BM25HierarchyRetrieverSwiftParityTests.swift)
- [examples/telco-triage-ios/TelcoTriageTests/Fixtures/retriever_parity_v1.json](examples/telco-triage-ios/TelcoTriageTests/Fixtures/retriever_parity_v1.json)
- [examples/telco-triage-ios/TelcoTriageTests/TelcoDispatcherComposerPathTests.swift](examples/telco-triage-ios/TelcoTriageTests/TelcoDispatcherComposerPathTests.swift)

</details>



## Purpose and Scope

This page documents the RAG corpus architecture, BM25 retrieval engine with Python parity guarantees, retrieval context management, routing policy engines, composer routes, and deterministic answer composition for the Telco Triage reference application (`examples/telco-triage-ios`) in the Liquid AI Cookbook repository. 

For the broader architecture of the Telco Triage assistant, see [examples/telco-triage-ios/ARCHITECTURE.md]() and [examples/telco-triage-ios/INTEGRATION_GUIDE.md]().

---

## 1. RAGUnit Corpus (`rag-units-v1.json`)

The support knowledge base is structured as a collection of canonical RAG units loaded from `Resources/rag-units-v1.json`. Each unit represents a distinct support topic, deep-link destination, or task objective.

### `RAGUnit` Structure

The Swift struct `RAGUnit` mirrors the canonical schema produced by the private ingestion pipeline:

```swift
public struct RAGUnit: Codable, Sendable, Equatable {
    public let pageID: String
    public let taskID: String?
    public let title: String
    public let section: String
    public let level: Int
    public let parentPageID: String?
    public let linkID: String
    public let canonicalURL: String
    public let aliases: [String]
    public let steps: [String]
    public let body: String
    public let sourceDoc: String
    public let citationLabel: String?
    public let actionAffordance: String?
    public let availability: String?
    public let answerSummary: String?
    public let answerFacts: [String]?
    // ...
}
```
*Sources: [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift:24-61]()*

### Corpus In-Memory Management

`RAGUnitCorpus` loads the JSON file once at application startup, constructing indexed lookups by page ID (`unitsByPageID`), link ID (`unitsByLinkID`), and canonical URL sets (`allCanonicalURLsSet`):

```swift
public final class RAGUnitCorpus: Sendable {
    private let unitsByPageID: [String: RAGUnit]
    private let unitsByLinkID: [String: [RAGUnit]]
    private let allCanonicalURLsSet: Set<String>
    // ...
}
```
*Sources: [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnitCorpus.swift:19-61]()*

Key utility methods on `RAGUnit` include:
* `canonicalURLBare`: Strips query parameters (e.g., `?launchPoint=...`) for equivalence tests [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift:65-70]().
* `displayLabel`: Resolves user-facing citation labels with a fallback to `title` [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift:74-77]().
* `queryTargetsTaskObjective(_:minPrecision:)`: Determines whether a query specifically addresses a task objective rather than an internal sub-step [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift:89-97]().
* `groundingCoverage(forQuery:)`: Computes a length-normalized lexical overlap score between content tokens in the query and the unit's aboutness fields (`title`, `taskID`, `aliases`, `steps`, `section`), used as a policy veto against false-positive scope declines [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift:129-138]().

Sources: [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift](), [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnitCorpus.swift]()

---

## 2. BM25HierarchyRetriever & Python Parity

The local ranking engine (`BM25HierarchyRetriever`) is designed for byte-for-byte behavioral parity with the reference Python script (`scripts/telco/retriever.py`). 

### Tokenization & Normalization

`BM25Tokenizer` executes lowercasing, regex-based Wi-Fi variant normalization (`wi-fi`, `Wi‑Fi`, `wi fi` $\rightarrow$ `wifi`), digit-letter boundary splitting (`5GHz` $\rightarrow$ `5 ghz`), alphanumeric filtering, stopword removal, and suffix-stripping stemming:

```swift
public enum BM25Tokenizer {
    private static let stopwords: Set<String> = [
        "a", "an", "and", "are", "as", "at", "be", "by", "can",
        "do", "does", "for", "from", "have", "how", "i", "in", "is",
        "it", "its", "me", "my", "of", "on", "or", "please", "that",
        "the", "this", "to", "what", "when", "where", "which", "will",
        "with", "you", "your", "u", "ur", "im", "ive", "id", "ill",
    ]
    // ...
    public static func tokenize(_ text: String) -> [String] { ... }
}
```
*Sources: [examples/telco-triage-ios/TelcoTriage/Core/Retrieval/BM25HierarchyRetriever.swift:26-90]()*

### Parity Assurance Architecture

```mermaid
graph TD
    NL["Natural Language Query"] --> Tok["BM25Tokenizer.tokenize"]
    Tok --> Rank["BM25HierarchyRetriever.rank"]
    Rank --> Gold["retriever_parity_v1.json"]
    Gold --> Assert["BM25HierarchyRetrieverSwiftParityTests"]
    
    subgraph "Code Entity Space"
    Tok
    Rank
    Assert
    end
```
*Figure 2.1: Retrieval flow mapping text inputs to code verification.*  
Sources: [examples/telco-triage-ios/TelcoTriage/Core/Retrieval/BM25HierarchyRetriever.swift](), [examples/telco-triage-ios/TelcoTriageTests/BM25HierarchyRetrieverSwiftParityTests.swift]()

The test suite `BM25HierarchyRetrieverSwiftParityTests` validates top-1 and top-3 page ID ranking against golden assertions stored in `Fixtures/retriever_parity_v1.json`:

```swift
final class BM25HierarchyRetrieverSwiftParityTests: XCTestCase {
    func test_top1_pageID_matches_python_reference() { ... }
    func test_top3_pageIDs_match_python_reference_in_order() { ... }
}
```
*Sources: [examples/telco-triage-ios/TelcoTriageTests/BM25HierarchyRetrieverSwiftParityTests.swift:16-101]()*

Sources: [examples/telco-triage-ios/TelcoTriage/Core/Retrieval/BM25HierarchyRetriever.swift](), [examples/telco-triage-ios/TelcoTriageTests/BM25HierarchyRetrieverSwiftParityTests.swift]()

---

## 3. Retrieval Context

`RetrievalContext` preserves conversational state across multi-turn exchanges, passing prior assistant responses, active page IDs, and link IDs into the retriever ranking pipeline to prioritize contextually relevant follow-up units:

```swift
let context = RetrievalContext(
    priorAssistantText: "To restart router: select Equipment tile...",
    priorPageID: "02.07",
    priorLinkID: "restart-router"
)
let hits = retriever.rank(query: "Where is the equipment tile", context: context, k: 3)
```
*Sources: [examples/telco-triage-ios/TelcoTriageTests/BM25HierarchyRetrieverSwiftParityTests.swift:123-134]()*

Sources: [examples/telco-triage-ios/TelcoTriage/Core/Retrieval/RetrievalContext.swift](), [examples/telco-triage-ios/TelcoTriageTests/BM25HierarchyRetrieverSwiftParityTests.swift]()

---

## 4. TelcoPolicyEngine Routing Lanes

The `TelcoPolicyEngine` acts as the single deterministic owner for routing decisions, safety checks, handoffs, tool gating, and fallback behaviors, consuming classification signals from the on-device understanding stack.

```mermaid
graph TD
    Query["User Message"] --> Classifiers["LFMEngine / ClassifierHeads"]
    Classifiers --> Understanding["TelcoSharedUnderstanding"]
    Understanding --> PolicyEngine["TelcoPolicyEngine"]
    PolicyEngine -->|localAnswer| RAG["BM25 Retriever & Composer"]
    PolicyEngine -->|localTool| Tool["ToolRegistry / Action Flow"]
    PolicyEngine -->|cloudAssist| Cloud["Account Navigation / Deflection"]
    PolicyEngine -->|humanEscalation| Agent["Live Agent Hand-off"]

    subgraph "Code Entity Space"
    PolicyEngine
    Understanding
    Tool["ToolRegistry"]
    end
```
*Figure 4.1: Policy routing architecture mapping model inferences to execution lanes.*  
Sources: [examples/telco-triage-ios/ARCHITECTURE.md:40-67](), [examples/telco-triage-ios/TelcoTriageTests/TelcoDispatcherComposerPathTests.swift:26-145]()

### Routing Lanes

* `localAnswer`: Handled entirely on-device via RAG evidence lookup and deterministic composition [examples/telco-triage-ios/TelcoTriageTests/TelcoDispatcherComposerPathTests.swift:85-98]().
* `localTool`: Maps user requests to registered `ToolIntent` actions (e.g., `.restartRouter`, `.runSpeedTest`) with confirmation safety gates [examples/telco-triage-ios/TelcoTriageTests/TelcoDispatcherComposerPathTests.swift:50-72]().
* `cloudAssist`: Deflects billing or account-state queries to external systems before RAG evaluation [examples/telco-triage-ios/TelcoTriageTests/TelcoDispatcherComposerPathTests.swift:115-138]().
* `humanEscalation`: Triggers agent handoffs when support complexity exceeds on-device bounds [examples/telco-triage-ios/TelcoTriageTests/TelcoDispatcherComposerPathTests.swift:140-152]().

Sources: [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoPolicyEngine.swift](), [examples/telco-triage-ios/TelcoTriageTests/TelcoDispatcherComposerPathTests.swift]()

---

## 5. ComposerRoute & DeterministicAnswerComposer

Once a policy route and RAG unit are selected, `DeterministicAnswerComposer` formats the final response string without free-form generative hallucination.

### Composer Routes (`ComposerRoute`)

| Route | Behavior |
| :--- | :--- |
| `.ragAnswer` | Formats step-by-step instructions or summarized RAG unit facts with citations [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift:96-137]() |
| `.toolAction` | Executes or prompts for confirmation on a registered tool intent [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift:139-166]() |
| `.answerPlusAction` | Explains the action procedure while offering to execute the tool [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift:168-173]() |
| `.greeting` | Renders a standard welcome response [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift:59-65]() |
| `.outOfScope` | Directs unsupported inquiries back to Telco Home Internet scope [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift:67-71]() |
| `.liveAgent` | Supplies live support phone contacts [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift:78-82]() |

### Rendering Helpers & Dialogue Repair

* `renderLink(label:url:)`: Formats markdown links and escapes brackets safely [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift:20-29]().
* `renderStepChain(label:url:steps:)`: Concatenates nested step structures using ` > ` separators while defusing internal conflicting symbols [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift:30-47]().
* **Dialogue Repair Verbalizer**: Powered by `telco-dialogue-repair-v4.gguf`, this bounded generative model refines conversational phrasing for follow-up and repair turns under strict prompt constraints [examples/telco-triage-ios/INTEGRATION_GUIDE.md:122]().

Sources: [examples/telco-triage-ios/TelcoTriage/Core/Composer/AnswerComposer.swift](), [examples/telco-triage-ios/TelcoTriage/Core/Composer/ComposerRoute.swift](), [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift]()

---

# Page: Chat UI, Tools, and Branding

# Chat UI, Tools, and Branding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/telco-triage-ios/TelcoTriage/Core/Composer/DialogueRepairVerbalizer.swift](examples/telco-triage-ios/TelcoTriage/Core/Composer/DialogueRepairVerbalizer.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/ConversationSupportTypes.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/ConversationSupportTypes.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Orchestration/TelcoSupportSession.swift](examples/telco-triage-ios/TelcoTriage/Core/Orchestration/TelcoSupportSession.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Routing/RoutingTypes.swift](examples/telco-triage-ios/TelcoTriage/Core/Routing/RoutingTypes.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Tools/ToolRegistry.swift](examples/telco-triage-ios/TelcoTriage/Core/Tools/ToolRegistry.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Voice/LFMAudioTranscriber.swift](examples/telco-triage-ios/TelcoTriage/Core/Voice/LFMAudioTranscriber.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/Branding/AppModeEnvironment.swift](examples/telco-triage-ios/TelcoTriage/Features/Branding/AppModeEnvironment.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/Branding/BrandRegistry.swift](examples/telco-triage-ios/TelcoTriage/Features/Branding/BrandRegistry.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/Branding/BrandTheme.swift](examples/telco-triage-ios/TelcoTriage/Features/Branding/BrandTheme.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatMessage.swift](examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatMessage.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatView.swift](examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatView.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/Chat/TraceRow.swift](examples/telco-triage-ios/TelcoTriage/Features/Chat/TraceRow.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/DemoCustomer/CustomerProfile.swift](examples/telco-triage-ios/TelcoTriage/Features/DemoCustomer/CustomerProfile.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/DemoTools/DemoToolRegistry.swift](examples/telco-triage-ios/TelcoTriage/Features/DemoTools/DemoToolRegistry.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/DemoTools/RestartRouterTool.swift](examples/telco-triage-ios/TelcoTriage/Features/DemoTools/RestartRouterTool.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/DemoTools/ToggleParentalControlsTool.swift](examples/telco-triage-ios/TelcoTriage/Features/DemoTools/ToggleParentalControlsTool.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/Settings/SettingsView.swift](examples/telco-triage-ios/TelcoTriage/Features/Settings/SettingsView.swift)
- [examples/telco-triage-ios/TelcoTriageTests/ConversationStateTests.swift](examples/telco-triage-ios/TelcoTriageTests/ConversationStateTests.swift)

</details>



This document details the chat user interface, conversation state management, routing types, tool registries, voice transcription integration, and branding layers of the Telco Triage reference application (`examples/telco-triage-ios/TelcoTriage/`).

---

## 1. SwiftUI Chat Architecture and Components

The chat interface is anchored by `ChatView` and `ChatViewModel`, rendering rich conversational turns via `ChatMessage` structs and performance/audit metadata via `TraceRow`.

### ChatView and ChatMessage Model

`ChatMessage` encapsulates message metadata including role, timestamps, PII spans, deep links, tool decisions, attached images, and a detailed `CallTrace` [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatMessage.swift:4-87](). 

`ChatView` [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatView.swift:4-153]() coordinates the message list, input bar, starter chips, and sheet presentations (such as `PIIInspectSheet`, `KBArticleView`, `PhotoPicker`, and `ToolConfirmationSheet`). It also manages the engineering mode toggle via a 2-second long-press gesture on the title lockup [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatView.swift:65-83]().

```mermaid
graph TD
    CV["ChatView"] --> VM["ChatViewModelHolder / ChatViewModel"]
    VM --> CM["ChatMessage"]
    CM --> TR["CallTrace"]
    CM --> TD["ToolDecision"]
    CV --> TS["ToolConfirmationSheet"]
    CV --> PS["PIIInspectSheet"]
    
    subsup["Natural Language Space to Code Entity Space"]
    style subsup fill:none,stroke:none
```
*Sources: [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatMessage.swift:1-87](), [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatView.swift:4-153]()*

### TraceRow Telemetry

`TraceRow` displays an always-on 4-cell audit row under each assistant message [examples/telco-triage-ios/TelcoTriage/Features/Chat/TraceRow.swift:3-37](). The cells display:
1. **POLICY / INTENT**: Active telco policy lane or legacy intent with a confidence tint [examples/telco-triage-ios/TelcoTriage/Features/Chat/TraceRow.swift:46-67]().
2. **SOURCE**: Tool identifier or RAG page citation ID [examples/telco-triage-ios/TelcoTriage/Features/Chat/TraceRow.swift:110-130]().
3. **LATENCY**: Wall-clock time and stage breakdown (`understanding`, `retrieval`, `policy`, `composer`) [examples/telco-triage-ios/TelcoTriage/Features/Chat/TraceRow.swift:151-167]().
4. **EGRESS**: Zero bytes egress confirmation indicator (`0 bytes on-device ✓`) [examples/telco-triage-ios/TelcoTriage/Features/Chat/TraceRow.swift:30-31]().

*Sources: [examples/telco-triage-ios/TelcoTriage/Features/Chat/TraceRow.swift:1-175]()*

---

## 2. Conversation State Management & Detectors

Session-scoped conversation state is maintained using `ConversationState` and pure-function detectors within `ConversationStateRecorder` [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatMessage.swift](), [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/ConversationSupportTypes.swift:76-124]().

### Natural Language to Code Entity Bridge: Conversation State Detectors

```mermaid
graph TD
    NL1["User: 'Can I talk to a real person?'"] --> DS1["ConversationStateRecorder.isLiveAgentRequest()"]
    NL2["User: 'That didn't work'"] --> DS2["ConversationStateRecorder.isDidntWorkContinuation()"]
    NL3["User: 'Yes / Sure / OK'"] --> DS3["ConversationStateRecorder.isBareAffirmative()"]
    
    DS1 --> CS["ConversationState / ConversationSnapshot"]
    DS2 --> CS
    DS3 --> CS
    
    subsup["Natural Language Space to Code Entity Space"]
    style subsup fill:none,stroke:none
```
*Sources: [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/ConversationSupportTypes.swift:76-124](), [examples/telco-triage-ios/TelcoTriageTests/ConversationStateTests.swift:16-90]()*

The detectors use regular expressions with strict word boundaries to avoid false positives (e.g., rejecting "travel agency" or "agentic pre-flight" when checking for live agent requests) [examples/telco-triage-ios/TelcoTriage/TelcoTriageTests/ConversationStateTests.swift:30-36](). A `ConversationSnapshot` provides a sendable, immutable projection of session stats for the policy and NBA layers [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/ConversationSupportTypes.swift:7-44]().

*Sources: [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/ConversationSupportTypes.swift:7-44](), [examples/telco-triage-ios/TelcoTriageTests/ConversationStateTests.swift:1-144]()*

---

## 3. Routing Types & Tool Intents

The application routes queries through local inference lanes defined by `RoutingPath` and maps intents via `ToolIntent` [examples/telco-triage-ios/TelcoTriage/Core/Routing/RoutingTypes.swift:6-113]().

| Routing Path | Description | UI Representation |
| --- | --- | --- |
| `answerWithRAG` | Grounded Q&A using BM25 retrieval over canonical support units. | RAG citation chip & "Read full article" link |
| `toolCall` | LFM selects a tool execution (e.g., restart router, speed test). | `ToolDecisionCard` with confirmation |
| `personalized` | Direct reasoning over `CustomerContext` snapshot (plan, equipment). | Summary card / direct text |
| `outOfScope` | Intent classifier emitted out-of-scope or unknown with low confidence. | Privacy-reinforcing deflection reply |

`ToolIntent` maps hyphenated model output strings (e.g., `"restart-router"`, `"enable-wps"`) to Swift enum cases and indicates whether execution requires user confirmation (`requiresConfirmation`) [examples/telco-triage-ios/TelcoTriage/Core/Routing/RoutingTypes.swift:44-96]().

*Sources: [examples/telco-triage-ios/TelcoTriage/Core/Routing/RoutingTypes.swift:1-121]()*

---

## 4. Tool Registry and Individual Device Tools

`ToolRegistry` provides plugin-style lookup for concrete `Tool` implementations by intent or identifier [examples/telco-triage-ios/TelcoTriage/Core/Tools/ToolRegistry.swift:3-28](). 

```swift
public final class ToolRegistry: Sendable {
    private let tools: [Tool]
    public func tool(for intent: ToolIntent) -> Tool? { ... }
    public func tool(id: String) -> Tool? { ... }
    public var all: [Tool] { tools }
}
```
*Sources: [examples/telco-triage-ios/TelcoTriage/Core/Tools/ToolRegistry.swift:12-28]*

Concrete tools interact with the customer's managed state (`CustomerContext.managedDevices`). Destructive or state-mutating actions (such as `RestartRouterTool` or `ToggleParentalControlsTool`) check confirmation flags before execution.

*Sources: [examples/telco-triage-ios/TelcoTriage/Core/Tools/ToolRegistry.swift:1-28]()*

---

## 5. Customer Context & Settings Layer

`SettingsView` lets users and engineers toggle app modes, inspect active on-device models, view RAG status, reset session telemetry, and inspect build metadata [examples/telco-triage-ios/TelcoTriage/Features/Settings/SettingsView.swift:3-138]().

| Section | Customer Mode | Engineering Mode |
| --- | --- | --- |
| **Experience mode** | Clean chat experience (traces hidden) | Full instrumentation (traces, latency counters) |
| **Local AI runtime** | Status indicator | Detailed corpus unit counts, retriever type, and repair verbalizer status |
| **Active artifacts** | Hidden | Lists active base model, understanding adapters, and packaged heads |
| **Session metrics** | Hidden | Token ledger stats, on-device answers, and tool deflections |

*Sources: [examples/telco-triage-ios/TelcoTriage/Features/Settings/SettingsView.swift:1-142]()*

---

## 6. Voice Transcription & Pipeline Integration

`LFMAudioTranscriber` implements `VoiceTranscriber`, providing on-device speech-to-text powered by `LFM2.5-Audio-1.5B` via the LEAP SDK [examples/telco-triage-ios/TelcoTriage/Core/Voice/LFMAudioTranscriber.swift:6-28]().

* **Model Source**: Loaded via manifest URL pointing to HuggingFace (`LiquidAI/LFM2.5-Audio-1.5B-GGUF-LEAP`) with `Q4_0` quantization [examples/telco-triage-ios/TelcoTriage/Core/Voice/LFMAudioTranscriber.swift:37-57]().
* **ASR Mode**: Driven by the prompt `"Perform ASR."` for sequential audio-in, text-out generation [examples/telco-triage-ios/TelcoTriage/Core/Voice/LFMAudioTranscriber.swift:59-64]().
* **Resource Lifecycle**: Manages lazy loading on initial listening requests and unloads models cleanly via `ModelRunner.unload()` to release Metal command queues and memory-mapped buffers [examples/telco-triage-ios/TelcoTriage/Core/Voice/LFMAudioTranscriber.swift:101-137]().

*Sources: [examples/telco-triage-ios/TelcoTriage/Core/Voice/LFMAudioTranscriber.swift:1-152]()*

---

## 7. Branding and Theme Layer

`BrandRegistry` provides a plugin-style registry for white-label brand themes (`BrandTheme`) [examples/telco-triage-ios/TelcoTriage/Features/Branding/BrandRegistry.swift:4-29](). 

* Adding a new theme requires implementing `BrandTheme` and registering it in `BrandRegistry.init(available:)` [examples/telco-triage-ios/TelcoTriage/Features/Branding/BrandRegistry.swift:14-19]().
* Selected themes persist via `UserDefaults` (`selectedBrandID`), allowing zero-change view re-skinning across carriers or enterprise deployments [examples/telco-triage-ios/TelcoTriage/Features/Branding/BrandRegistry.swift:11-28]().

*Sources: [examples/telco-triage-ios/TelcoTriage/Features/Branding/BrandRegistry.swift:1-29]()*

---

# Page: Model Bundles, Testing, and Distribution

# Model Bundles, Testing, and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/telco-triage-ios/TelcoTriage/Resources/telco-support-intent_classifier_weights.bin](examples/telco-triage-ios/TelcoTriage/Resources/telco-support-intent_classifier_weights.bin)
- [examples/telco-triage-ios/TelcoTriageTests/Fixtures/phone_flow_validation_v1.json](examples/telco-triage-ios/TelcoTriageTests/Fixtures/phone_flow_validation_v1.json)
- [examples/telco-triage-ios/TelcoTriageTests/MultiTurnIntegrationTests.swift](examples/telco-triage-ios/TelcoTriageTests/MultiTurnIntegrationTests.swift)
- [examples/telco-triage-ios/TelcoTriageTests/MultiTurnRetrievalAugmentationTests.swift](examples/telco-triage-ios/TelcoTriageTests/MultiTurnRetrievalAugmentationTests.swift)
- [examples/telco-triage-ios/TelcoTriageTests/PhoneFlowValidationTests.swift](examples/telco-triage-ios/TelcoTriageTests/PhoneFlowValidationTests.swift)
- [examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift](examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift)
- [examples/telco-triage-ios/TelcoTriageTests/TelcoStateOperationResolverTests.swift](examples/telco-triage-ios/TelcoTriageTests/TelcoStateOperationResolverTests.swift)
- [examples/telco-triage-ios/bootstrap-models.sh](examples/telco-triage-ios/bootstrap-models.sh)
- [examples/telco-triage-ios/hf/README.md](examples/telco-triage-ios/hf/README.md)
- [examples/telco-triage-ios/hf/model_manifest.json](examples/telco-triage-ios/hf/model_manifest.json)
- [examples/telco-triage-ios/hf/prepare-hf-bundle.sh](examples/telco-triage-ios/hf/prepare-hf-bundle.sh)
- [examples/telco-triage-ios/hf/upload-hf-bundle.sh](examples/telco-triage-ios/hf/upload-hf-bundle.sh)

</details>



## Purpose and Scope
This document details the model bundles, resource artifact packaging, deployment scripts, Hugging Face staging pipelines, and XCTest validation suites for the **Telco Triage iOS** reference application (`examples/telco-triage-ios/`) [examples/telco-triage-ios/hf/README.md:17-20](). It covers how classifier projections are stored, how models and resources are synchronized via `bootstrap-models.sh` [examples/telco-triage-ios/bootstrap-models.sh:1-138](), the Hugging Face packaging pipeline (`prepare-hf-bundle.sh` and `upload-hf-bundle.sh`), the machine-readable contract (`model_manifest.json`), and the comprehensive XCTest regression and policy test suites.

Sources: `examples/telco-triage-ios/hf/README.md`, `examples/telco-triage-ios/bootstrap-models.sh`

---

## 1. Classifier Artifacts and Resource Layout
The Telco Triage app relies on a set of on-device classifier projection triplets for support intent, routing lane, required tool, cloud requirements, issue complexity, escalation risk, PII risk, transcript quality, slot completeness [examples/telco-triage-ios/hf/README.md:52-55](), and turn relation [examples/telco-triage-ios/hf/README.md:54-55](). Each classifier head is stored as three distinct files:
- `{head}_classifier_weights.bin` [examples/telco-triage-ios/hf/prepare-hf-bundle.sh:78-87]()
- `{head}_classifier_bias.bin` [examples/telco-triage-ios/hf/prepare-hf-bundle.sh:78-87]()
- `{head}_classifier_meta.json` [examples/telco-triage-ios/hf/prepare-hf-bundle.sh:78-87]()

These binary files store the linear classification weights mapped on top of the base LFM embeddings or adapter GGUF states (`lfm25-350m-base-Q4_K_M.gguf`, `telco-shared-clf-v1.gguf`, `telco-turn-relation-v4.gguf`, `telco-dialogue-repair-v4.gguf`, `telco-tool-selector-v3.gguf`) [examples/telco-triage-ios/hf/README.md:51-60]().

| Artifact Type | Filename Pattern | Runtime Role |
| --- | --- | --- |
| Base GGUF | `lfm25-350m-base-Q4_K_M.gguf` | On-device generative base model [examples/telco-triage-ios/hf/README.md:51]() |
| Adapter GGUF | `telco-shared-clf-v1.gguf`, `telco-turn-relation-v4.gguf`, etc. | Task-specific adapter states [examples/telco-triage-ios/hf/README.md:52-60]() |
| Classifier Triplet | `telco-*_classifier_{weights.bin,bias.bin,meta.json}` | Linear projection weights and metadata for intent & routing heads [examples/telco-triage-ios/hf/README.md:53]() |
| Corpus & Schema | `rag-units-v1.json`, `telco_shared_clf_schema.json` | Canonical RAG units and classifier label schemas [examples/telco-triage-ios/hf/README.md:60-62]() |

Sources: `examples/telco-triage-ios/hf/README.md`, `examples/telco-triage-ios/hf/prepare-hf-bundle.sh`

---

## 2. Model Bootstrapping (`bootstrap-models.sh`)
Because large GGUF model files are gitignored, local builds require a bootstrapping step to populate `TelcoTriage/Resources/Models/` and `TelcoTriage/Resources/` from a local model directory [examples/telco-triage-ios/bootstrap-models.sh:12-21]().

The script `examples/telco-triage-ios/bootstrap-models.sh` performs the following operations:
1. Validates the existence of the source directory (`TELCO_MODELS_DIR`, defaulting to `./models/telco`) [examples/telco-triage-ios/bootstrap-models.sh:18-62]().
2. Copies required base and adapter GGUFs into `TelcoTriage/Resources/Models/` [examples/telco-triage-ios/bootstrap-models.sh:112-114]().
3. Copies required JSON schemas and RAG corpuses into `TelcoTriage/Resources/` [examples/telco-triage-ios/bootstrap-models.sh:116-118]().
4. Iterates through all mandatory classifier heads (`TELCO_HEADS` and `TURN_RELATION_HEADS`), copying their `weights.bin`, `bias.bin`, and `meta.json` triplets [examples/telco-triage-ios/bootstrap-models.sh:120-126]().
5. Gracefully copies optional heads (such as `telco-topic-scope`) when present [examples/telco-triage-ios/bootstrap-models.sh:128-130]().

```mermaid
graph TD
    SourceDir["SRC: models/telco"] -->|bootstrap-models.sh| CheckDir["Check Directory Exists"]
    CheckDir -->|Copy GGUFs| ModFolder["TelcoTriage/Resources/Models"]
    CheckDir -->|Copy Triplets & JSON| ResFolder["TelcoTriage/Resources"]
    ModFolder --> Xcode["Xcode Build Pipeline"]
    ResFolder --> Xcode
```
*Figure 1: Model Bootstrapping Data Flow*
Sources: `examples/telco-triage-ios/bootstrap-models.sh`

---

## 3. Hugging Face Bundle Pipeline and Manifest
The distribution pipeline for Telco Triage consists of a staging script (`prepare-hf-bundle.sh`), an upload script (`upload-hf-bundle.sh`), and a machine-readable specification (`model_manifest.json`) [examples/telco-triage-ios/hf/prepare-hf-bundle.sh:1-130](), [examples/telco-triage-ios/hf/upload-hf-bundle.sh:1-73](), [examples/telco-triage-ios/hf/model_manifest.json:1-106]().

### Staging & Manifest Contract
`prepare-hf-bundle.sh` aggregates all required GGUFs, classifier weight/bias/meta files, RAG units (`rag-units-v1.json`), page link tables (`page-link-table-v1.json`), schemas, README, and `model_manifest.json` into a staging bundle (`.hf-bundle/telco-triage-ios`) [examples/telco-triage-ios/hf/prepare-hf-bundle.sh:15-118](). It then computes SHA-256 checksums for all files, writing them to `checksums.sha256` [examples/telco-triage-ios/hf/prepare-hf-bundle.sh:119-125]().

The `model_manifest.json` defines the contractual package structure:
```json
{
  "pack_id": "telco-triage-ios-current-runtime",
  "pack_version": "0.3.0",
  "runtime_architecture": "stateful_relation_shared_understanding_bm25_policy_composer",
  "ios_example_path": "examples/telco-triage-ios"
}
```
*(See `examples/telco-triage-ios/hf/model_manifest.json` for full specification items including `core_loop`, `required_models`, `online_qa_runtime`, and `quality_gates`)* [examples/telco-triage-ios/hf/model_manifest.json:1-106]().

### Upload Pipeline
`upload-hf-bundle.sh` authenticates against Hugging Face (`hf auth login` or `HF_TOKEN`) and uploads the bundle directory to `HF_REPO_ID` (e.g., `LiquidAI/TelcoTriage-POC`), deleting deprecated legacy GGUFs and indexes on remote during refresh cycles [examples/telco-triage-ios/hf/upload-hf-bundle.sh:1-73]().

```mermaid
graph TD
    LocalModels["Local model files"] -->|prepare-hf-bundle.sh| StagingDir[".hf-bundle/telco-triage-ios"]
    StagingDir -->|Compute SHA256| Checksums["checksums.sha256"]
    StagingDir -->|upload-hf-bundle.sh| HFRepo["Hugging Face Repository: LiquidAI/TelcoTriage"]
    Checksums --> HFRepo
```
*Figure 2: Hugging Face Bundle Staging and Upload Pipeline*
Sources: `examples/telco-triage-ios/hf/prepare-hf-bundle.sh`, `examples/telco-triage-ios/hf/upload-hf-bundle.sh`, `examples/telco-triage-ios/hf/model_manifest.json`

---

## 4. XCTest Suites and Quality Gates
The Telco Triage iOS test suite (`TelcoTriageTests/`) contains rigorous unit, parity, and simulation test targets to guarantee deterministic behavior across policy engines, state resolvers, multi-turn interactions, and regression fixtures [examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift:1-24](), [examples/telco-triage-ios/TelcoTriageTests/PhoneFlowValidationTests.swift:1-48](), [examples/telco-triage-ios/TelcoTriageTests/MultiTurnIntegrationTests.swift:1-71]().

### Key Test Suites
1. **`TelcoPolicyEngineTests.swift`**: Tests the authoritative `TelcoPolicyEngine` decision lattice [examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift:4-14](). Evaluates risk-ordered policy rungs: sensitive data PII blocking [examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift:28-35](), explicit human handoff [examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift:39-57](), affective escalation corroboration gates [examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift:68-85](), repair budgets [examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift:96-135](), and backend routing [examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift:138-148]().
2. **`TelcoStateOperationResolverTests.swift`**: Pin-tests the explicit dialogue state-operation resolver (`TelcoStateOperationResolver.resolve`) covering independent new tasks, repair failures, topic switches, and short-turn clarification guards [examples/telco-triage-ios/TelcoTriageTests/TelcoStateOperationResolverTests.swift:4-48]().
3. **`MultiTurnIntegrationTests.swift`**: Swift parity tests for Step 5b multi-turn acceptance fixtures (`multi_turn_acceptance_v1.jsonl`) using an in-test simulator (`Step5bParityTurnSimulator`) that verifies multi-turn state propagation without mocking dispatcher core logic [examples/telco-triage-ios/TelcoTriageTests/MultiTurnIntegrationTests.swift:4-79]().
4. **`MultiTurnRetrievalAugmentationTests.swift`**: Validates `RetrievalContext`, `ColBERTRetriever.composeEncodingPayload`, conversation state caching, and understanding router augmentation [examples/telco-triage-ios/TelcoTriageTests/MultiTurnRetrievalAugmentationTests.swift:4-29]().
5. **`PhoneFlowValidationTests.swift`**: Runs opt-in 50-conversation phone-flow probe evaluations when enabled via `PHONE_FLOW_EVAL=1` or presence of `/tmp/enable-phone-flow-eval`, tracking pass rates, latency p50/p95, and failure diagnostics [examples/telco-triage-ios/TelcoTriageTests/PhoneFlowValidationTests.swift:5-156]().

### Bridging Natural Language Space to Code Entity Space
To map real-world customer support situations and natural language inputs to concrete Swift code entities, consider the following mapping diagrams.

```mermaid
graph TD
    NL_PII["Natural Language: 'My card number is 4111...'"] -->|Evaluated by| Code_PIIRisk["TelcoPolicyEngineTests.test_paymentIdentityData_blocksToOutOfScope()"]
    Code_PIIRisk -->|Invokes| Policy_Eval["TelcoPolicyEngine.decide()"]
    Policy_Eval -->|Returns Route| Route_Out["Route: .outOfScope (Reason: pii_block)"]

    NL_Escalate["Natural Language: 'Speak to live agent'"] -->|Evaluated by| Code_Agent["TelcoPolicyEngineTests.test_explicitHumanPhrase_routesLiveAgent()"]
    Code_Agent -->|Invokes| Policy_Eval2["TelcoPolicyEngine.decide()"]
    Policy_Eval2 -->|Returns Route| Route_Live["Route: .liveAgent (Reason: explicit_handoff)"]
```
*Figure 3: Natural Language Policy Scenarios Mapped to `TelcoPolicyEngineTests` Code Entities*
Sources: `examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift`

```mermaid
graph TD
    NL_MultiTurn["Natural Language Sequence: S1 -> S2 -> S3"] -->|Tested in| Code_MultiTurn["MultiTurnIntegrationTests.swift"]
    Code_MultiTurn -->|Executes Simulator| SimEngine["Step5bParityTurnSimulator"]
    SimEngine -->|Calls Dispatcher| Dispatcher["TelcoChatDispatcher.dispatch()"]
    Dispatcher -->|Retrieves via| Retriever["BM25HierarchyRetriever"]
    Dispatcher -->|Composes via| Composer["DeterministicAnswerComposer"]
    Dispatcher -->|Returns Result| DispatchResult["TelcoDispatchResult (Route, PageID, LinkID)"]
```
*Figure 4: Multi-Turn Conversation Scenarios Mapped to Dispatcher and Parity Simulator Entities*
Sources: `examples/telco-triage-ios/TelcoTriageTests/MultiTurnIntegrationTests.swift`

Sources: `examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift`, `examples/telco-triage-ios/TelcoTriageTests/PhoneFlowValidationTests.swift`, `examples/telco-triage-ios/TelcoTriageTests/MultiTurnIntegrationTests.swift`, `examples/telco-triage-ios/TelcoTriageTests/MultiTurnRetrievalAugmentationTests.swift`, `examples/telco-triage-ios/TelcoTriageTests/TelcoStateOperationResolverTests.swift`

---

## Summary of File Citations
- `examples/telco-triage-ios/hf/README.md` [examples/telco-triage-ios/hf/README.md:1-139]()
- `examples/telco-triage-ios/hf/prepare-hf-bundle.sh` [examples/telco-triage-ios/hf/prepare-hf-bundle.sh:1-130]()
- `examples/telco-triage-ios/hf/upload-hf-bundle.sh` [examples/telco-triage-ios/hf/upload-hf-bundle.sh:1-73]()
- `examples/telco-triage-ios/hf/model_manifest.json` [examples/telco-triage-ios/hf/model_manifest.json:1-106]()
- `examples/telco-triage-ios/bootstrap-models.sh` [examples/telco-triage-ios/bootstrap-models.sh:1-138]()
- `examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift` [examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift:1-148]()
- `examples/telco-triage-ios/TelcoTriageTests/PhoneFlowValidationTests.swift` [examples/telco-triage-ios/TelcoTriageTests/PhoneFlowValidationTests.swift:1-185]()
- `examples/telco-triage-ios/TelcoTriageTests/MultiTurnIntegrationTests.swift` [examples/telco-triage-ios/TelcoTriageTests/MultiTurnIntegrationTests.swift:1-160]()
- `examples/telco-triage-ios/TelcoTriageTests/MultiTurnRetrievalAugmentationTests.swift` [examples/telco-triage-ios/TelcoTriageTests/MultiTurnRetrievalAugmentationTests.swift:1-163]()
- `examples/telco-triage-ios/TelcoTriageTests/TelcoStateOperationResolverTests.swift` [examples/telco-triage-ios/TelcoTriageTests/TelcoStateOperationResolverTests.swift:1-161]()

---

# Page: WebGPU Browser Demos

# WebGPU Browser Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/audio-webgpu-demo/README.md](examples/audio-webgpu-demo/README.md)
- [examples/vl-webgpu-demo/README.md](examples/vl-webgpu-demo/README.md)
- [examples/vl-webgpu-demo/media/local-inference.gif](examples/vl-webgpu-demo/media/local-inference.gif)
- [examples/vl-webgpu-demo/media/remote-inference.gif](examples/vl-webgpu-demo/media/remote-inference.gif)
- [examples/vl-webgpu-demo/media/vite.jpg](examples/vl-webgpu-demo/media/vite.jpg)

</details>



This section documents the WebGPU-based browser demonstrations that run LFM models entirely client-side using ONNX Runtime Web and GPU acceleration. These applications showcase in-browser AI inference without requiring server round-trips or cloud API calls.

For detailed implementation guides for individual demos, see:
- Audio capabilities: [Audio WebGPU Demo](#6.4.1)
- Vision-language processing: [Vision WebGPU Demo](#6.4.2)
- Multi-modal game: [Hand-Voice Racer Game](#6.4.3)

For mobile deployment using LEAP SDK, see [LEAP Edge SDK](#4.2). For server/local deployment with llama.cpp, see [llama.cpp Local Inference](#4.1).

---

## Architecture Overview

All WebGPU demos follow a common client-side inference pattern, utilizing a multi-threaded approach to keep the UI responsive while performing heavy model execution.

### System Components and Code Entities

The following diagram maps high-level browser components to specific code entities within the WebGPU demos.

Title: WebGPU Browser Architecture
```mermaid
graph TB
    subgraph "Browser Environment"
        subgraph "Main Thread"
            UI["UI Layer<br/>(index.html, main.js)"]
            Canvas["Canvas Rendering<br/>(2D/WebGL)"]
            MediaInput["Media Input<br/>(webcam, microphone)"]
        end
        
        subgraph "Web Worker Thread"
            AudioWorker["audio-worker.js<br/>Inference Worker"]
            AudioModel["AudioModel class<br/>ONNX session management"]
            AudioProcessor["audio-processor.js<br/>Mel spectrogram computation"]
        end
        
        subgraph "ONNX Runtime Web"
            WebGPU["WebGPU Execution Provider"]
            WASM["WASM Execution Provider<br/>(fallback)"]
        end
        
        subgraph "Browser Storage"
            CacheAPI["Cache API<br/>(model files)"]
            IndexedDB["IndexedDB<br/>(fallback storage)"]
        end
    end
    
    subgraph "External Resources"
        HF["HuggingFace Hub<br/>ONNX models"]
        CDN["CDN Resources<br/>(MediaPipe, VAD)"]
    end
    
    UI --> MediaInput
    UI --> Canvas
    UI -->|postMessage| AudioWorker
    AudioWorker --> AudioModel
    AudioModel --> AudioProcessor
    AudioModel --> WebGPU
    AudioModel --> WASM
    
    AudioModel -->|load| CacheAPI
    AudioModel -->|fallback| IndexedDB
    CacheAPI -->|cache miss| HF
    IndexedDB -->|cache miss| HF
    
    MediaInput -->|getUserMedia| UI
    MediaInput -->|audio data| AudioWorker
    
    AudioWorker -->|postMessage results| UI
    UI -->|render| Canvas
```

Sources:
- [examples/vl-webgpu-demo/README.md:124-139]()
- [examples/audio-webgpu-demo/README.md:5-7]()

---

## Deployment Stack

### ONNX Runtime Web Integration

The WebGPU demos use ONNX Runtime Web for model execution, often pulling quantized models directly from HuggingFace.

Title: Model Execution Pipeline
```mermaid
graph LR
    subgraph "Model Format Pipeline"
        HF_Model["HuggingFace Model<br/>LiquidAI/LFM2.5-*-ONNX"]
        ONNX_Files["ONNX Files<br/>decoder.onnx<br/>audio_encoder.onnx<br/>*.onnx_data"]
        Quantized["Quantized Variants<br/>_q4, _q8"]
    end
    
    subgraph "Runtime Configuration"
        ORTImport["import * as ort<br/>from 'onnxruntime-web'"]
        ExecProviders["executionProviders:<br/>['webgpu', 'wasm']"]
        WASMPaths["ort.env.wasm.wasmPaths<br/>CDN fallback"]
    end
    
    subgraph "Session Management"
        SessionCreate["ort.InferenceSession<br/>.create()"]
        ExternalData["externalData:<br/>[{path, data}]"]
        SessionRun["session.run()<br/>input tensors"]
    end
    
    HF_Model --> ONNX_Files
    ONNX_Files --> Quantized
    
    ORTImport --> WASMPaths
    ORTImport --> ExecProviders
    ExecProviders --> SessionCreate
    Quantized --> ExternalData
    ExternalData --> SessionCreate
    SessionCreate --> SessionRun
```

Sources:
- [examples/vl-webgpu-demo/README.md:130-135]()
- [examples/audio-webgpu-demo/README.md:5-7]()
- [examples/audio-webgpu-demo/README.md:50-52]()

### Model Loading and Caching

Models are cached locally using either the Cache API or IndexedDB to avoid repeated multi-gigabyte downloads [examples/vl-webgpu-demo/README.md:51-51]().

Sources:
- [examples/vl-webgpu-demo/README.md:128-139]()
- [examples/vl-webgpu-demo/README.md:46-52]()

---

## Demo Applications Summary

For low-level implementation details, refer to the individual child pages:

### Audio WebGPU Demo
Browser-based speech recognition and text-to-speech using LFM2.5-Audio-1.5B [examples/audio-webgpu-demo/README.md:1-6]().
- **Details:** See [Audio WebGPU Demo](#6.4.1)
- **Sources:** [examples/audio-webgpu-demo/README.md:1-56]()

### Vision WebGPU Demo
Real-time video captioning using the LFM2.5-VL-1.6B vision-language model [examples/vl-webgpu-demo/README.md:1-5]().
- **Details:** See [Vision WebGPU Demo](#6.4.2)
- **Sources:** [examples/vl-webgpu-demo/README.md:1-53]()

### Hand-Voice Racer Game
A multi-modal browser driving game controlled by hand gestures and voice commands.
- **Details:** See [Hand-Voice Racer Game](#6.4.3)
- **Sources:** [examples/audio-webgpu-demo/README.md:1-56]()

Sources:
- [examples/vl-webgpu-demo/README.md:1-53]()
- [examples/audio-webgpu-demo/README.md:1-56]()

---

## Deployment Comparison: Server vs. Client

Title: Inference Deployment Comparison
```mermaid
graph TB
    subgraph "Traditional Server-Based (Cloud API)"
        ClientApp["Client Application"]
        Network1["Network Round-Trip<br/>Image/Audio Upload"]
        CloudServer["Cloud Inference Server<br/>(GPT-4V, Claude, Gemini)"]
        Network2["Network Round-Trip<br/>Response Download"]
        
        ClientApp --> Network1
        Network1 --> CloudServer
        CloudServer --> Network2
        Network2 --> ClientApp
        
        Cost1["❌ API Cost per Request"]
        Privacy1["❌ Data Sent to External Server"]
        Latency1["❌ Network Latency"]
        Offline1["❌ Requires Internet"]
        
        CloudServer -.-> Cost1
        CloudServer -.-> Privacy1
        Network1 -.-> Latency1
        Network1 -.-> Offline1
    end
    
    subgraph "WebGPU Client-Side (This Approach)"
        BrowserApp["Browser Application"]
        LocalModel["ONNX Model<br/>(cached locally)"]
        WebGPU_EP["WebGPU Execution<br/>(GPU acceleration)"]
        LocalResult["Local Result"]
        
        BrowserApp --> LocalModel
        LocalModel --> WebGPU_EP
        WebGPU_EP --> LocalResult
        LocalResult --> BrowserApp
        
        Cost2["✅ Zero Inference Cost"]
        Privacy2["✅ Data Stays Local"]
        Latency2["✅ No Network Overhead"]
        Offline2["✅ Offline Capable"]
        
        WebGPU_EP -.-> Cost2
        BrowserApp -.-> Privacy2
        LocalModel -.-> Latency2
        LocalModel -.-> Offline2
    end
```

Sources:
- [examples/vl-webgpu-demo/README.md:26-53]()

---

## Production Deployment Requirements

Deploying WebGPU applications requires specific server-side headers to enable `SharedArrayBuffer` and WebGPU features [examples/vl-webgpu-demo/README.md:121-121]().

**Required CORS Headers:**
- `Cross-Origin-Opener-Policy: same-origin` [examples/vl-webgpu-demo/README.md:121-121]()
- `Cross-Origin-Embedder-Policy: require-corp` [examples/vl-webgpu-demo/README.md:121-121]()

GitHub Pages does not support these headers and is unsuitable for hosting these applications [examples/vl-webgpu-demo/README.md:121-122](). Recommended hosting targets include HuggingFace Spaces, Vercel, Netlify, or Nginx/Caddy servers [examples/vl-webgpu-demo/README.md:104-119]().

Sources:
- [examples/vl-webgpu-demo/README.md:98-122]()

---

# Page: Audio WebGPU Demo

# Audio WebGPU Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/audio-webgpu-demo/README.md](examples/audio-webgpu-demo/README.md)
- [examples/vl-webgpu-demo/README.md](examples/vl-webgpu-demo/README.md)
- [examples/vl-webgpu-demo/media/local-inference.gif](examples/vl-webgpu-demo/media/local-inference.gif)
- [examples/vl-webgpu-demo/media/remote-inference.gif](examples/vl-webgpu-demo/media/remote-inference.gif)
- [examples/vl-webgpu-demo/media/vite.jpg](examples/vl-webgpu-demo/media/vite.jpg)

</details>



## Purpose and Scope

This page documents the Audio WebGPU Demo, a browser-based application that runs the `LFM2.5-Audio-1.5B` model entirely in the browser using WebGPU and ONNX Runtime Web [examples/audio-webgpu-demo/README.md:1-8](). The demo enables speech recognition (ASR), text-to-speech (TTS), and interleaved audio-text conversations without requiring any server-side inference or external API calls [examples/audio-webgpu-demo/README.md:1-8]().

For information about other WebGPU demos, see Vision WebGPU Demo ([6.4.2]()) and Hand-Voice Racer Game ([6.4.3]()). For general WebGPU deployment concepts, see WebGPU Browser Deployment ([4.3]()). For audio model specifications, see Audio Models ([3.3]()).

Sources: [examples/audio-webgpu-demo/README.md:1-8]()

---

## Architecture Overview

The Audio WebGPU Demo exemplifies the local-first inference pattern, running entirely in the browser without cloud dependencies. This architecture eliminates privacy concerns, API costs, and network latency while enabling offline operation [examples/vl-webgpu-demo/README.md:46-53]().

### Data Flow and Code Component Mapping

```mermaid
graph TB
    subgraph "HuggingFace Model Repository"
        ONNX_MODELS["LiquidAI/LFM2.5-Audio-1.5B-ONNX<br/>Quantized ONNX models"]
    end
    
    subgraph "Browser Runtime Environment"
        subgraph "Application Entry Layer"
            indexHtml["index.html"] --> mainJs["main.js"]
            mainJs --> configJs["config.js"]
            mainJs --> uiJs["ui.js"]
        end
        
        subgraph "Processing and Inference Layer"
            vlProcessorJs["vl-processor.js<br/>Audio preprocessing"] --> inferJs["infer.js<br/>Inference coordinator"]
            inferJs --> webgpuInferenceJs["webgpu-inference.js<br/>ONNX Runtime wrapper"]
        end
        
        subgraph "Hardware Acceleration"
            webgpuApi["WebGPU API"] --> gpu["GPU Hardware"]
        end
    end
    
    ONNX_MODELS -->|"Model download<br/>(cached)"| webgpuInferenceJs
    uiJs -->|"User trigger"| inferJs
    webgpuInferenceJs --> webgpuApi
    webgpuApi --> gpu
```

**Key Architecture Principles:**

| Principle | Implementation | Benefit |
|-----------|---------------|---------|
| **Local-First** | All inference in browser | Privacy, zero API cost [examples/vl-webgpu-demo/README.md:48-50]() |
| **GPU Acceleration** | WebGPU backend via `webgpu-inference.js` | Low latency, real-time processing [examples/vl-webgpu-demo/README.md:49-49]() |
| **Streaming** | Token-by-token generation | Responsive UX [examples/vl-webgpu-demo/README.md:135-135]() |
| **Offline Capable** | Model cached in browser | Works without network [examples/vl-webgpu-demo/README.md:51-51]() |
| **Multi-Modal** | Audio input/output + text | Flexible interaction modes [examples/audio-webgpu-demo/README.md:39-43]() |

Sources: [examples/audio-webgpu-demo/README.md:1-52](), [examples/vl-webgpu-demo/README.md:26-53](), [examples/vl-webgpu-demo/README.md:124-139]()

---

## Deployment Stack Integration

The Audio WebGPU Demo integrates into the broader LFM deployment ecosystem as part of the browser deployment stack [examples/audio-webgpu-demo/README.md:1-8]() [README.md:46-58]().

### Build and Package Entity Mapping

```mermaid
graph LR
    subgraph "Source & Configuration"
        packageJson["package.json<br/>Dependencies & scripts"]
        configJs["config.js<br/>Model URL definitions"]
    end
    
    subgraph "Build System"
        viteBuild["vite build<br/>Vite bundler"]
    end
    
    subgraph "Output Artifacts"
        distDir["dist/ Directory<br/>Static files & assets"]
    end
    
    packageJson --> viteBuild
    configJs --> viteBuild
    viteBuild --> distDir
```

**Stack Comparison:**

| Stack | Format | Runtime | Use Case | This Demo |
|-------|--------|---------|----------|-----------|
| Desktop | GGUF | llama.cpp | CLI tools, agents | ❌ |
| Mobile | .bundle | LEAP SDK | iOS/Android apps | ❌ |
| **Browser** | **ONNX** | **ONNX Runtime Web** | **In-browser inference** | **✅** |

Sources: [examples/audio-webgpu-demo/README.md:50-52](), [examples/vl-webgpu-demo/README.md:143-161]()

---

## Technical Implementation

### Model Loading and Initialization

The demo uses ONNX Runtime Web to load quantized models from HuggingFace [examples/audio-webgpu-demo/README.md:52-52](). The models are cached in the browser's cache storage for subsequent loads [examples/vl-webgpu-demo/README.md:51-51]().

```mermaid
graph TB
    subgraph "Initialization Flow"
        init["main.js bootstrap"]
        checkCache{"Model in Cache?"}
        download["Download from HuggingFace"]
        cacheStore["Browser Cache Storage"]
        loadSession["webgpu-inference.js session creation"]
        webgpuBackend["WebGPU Backend"]
        wasmBackend["WASM Fallback"]
        
        init --> checkCache
        checkCache -->|"No"| download
        checkCache -->|"Yes"| loadSession
        download --> cacheStore
        cacheStore --> loadSession
        loadSession --> webgpuBackend
        loadSession --> wasmBackend
    end
```

**Model Variants:**

The demo supports multiple quantization levels defined in `config.js` [examples/vl-webgpu-demo/README.md:131-131](), trading off model size for inference speed and quality.

| Quantization | Size | Speed | Quality | Use Case |
|--------------|------|-------|---------|----------|
| Q4 | Smallest | Fastest | Good | Low-end devices |
| Q8 | Medium | Fast | Better | Standard usage |
| FP16 | Large | Slower | Best | High-end devices |

Sources: [examples/audio-webgpu-demo/README.md:50-52](), [examples/vl-webgpu-demo/README.md:130-139]()

---

### Audio Processing Pipeline

The demo implements distinct processing pipelines managed by `vl-processor.js` and `infer.js` for ASR, TTS, and interleaved modes [examples/audio-webgpu-demo/README.md:39-43]() [examples/vl-webgpu-demo/README.md:133-136]().

**Mode Characteristics:**

| Mode | Input | Output | Latency | Use Case |
|------|-------|--------|---------|----------|
| **ASR** | Audio | Text | Low | Transcription, dictation [examples/audio-webgpu-demo/README.md:41-41]() |
| **TTS** | Text | Audio | Medium | Voice synthesis [examples/audio-webgpu-demo/README.md:42-42]() |
| **Interleaved** | Audio + Text | Audio + Text | Variable | Conversational AI [examples/audio-webgpu-demo/README.md:43-43]() |

Sources: [examples/audio-webgpu-demo/README.md:39-43](), [examples/vl-webgpu-demo/README.md:136-136]()

---

## Browser Requirements and WebGPU Support

The demo requires WebGPU support, which is available in modern browsers but may need to be explicitly enabled via `chrome://flags/#enable-unsafe-webgpu` [examples/audio-webgpu-demo/README.md:46-48]().

**Browser Support Matrix:**

| Browser | Minimum Version | WebGPU Status | Notes |
|---------|----------------|---------------|-------|
| Chrome | 113+ | ✅ Supported | May need flag [examples/audio-webgpu-demo/README.md:47-48]() |
| Edge | 113+ | ✅ Supported | Chromium-based [examples/audio-webgpu-demo/README.md:47-47]() |
| Firefox | Nightly | ⚠️ Experimental | Behind flags |
| Safari | Technology Preview | ⚠️ Experimental | Limited support |

Sources: [examples/audio-webgpu-demo/README.md:46-48]()

---

## Development Setup

### Local Development

The demo uses a standard Node.js development workflow managed via `package.json` scripts and Vite [examples/audio-webgpu-demo/README.md:18-37]() [examples/vl-webgpu-demo/README.md:143-161]().

**Development Commands:**

| Command | Purpose | Output |
|---------|---------|--------|
| `npm install` | Install dependencies from `package.json` | `node_modules/` [examples/audio-webgpu-demo/README.md:29-29]() |
| `npm run dev` | Start Vite dev server | `http://localhost:5173` [examples/audio-webgpu-demo/README.md:34-37]() |
| `npm run build` | Production build | `dist/` directory [examples/vl-webgpu-demo/README.md:100-100]() |
| `npm run preview` | Preview production bundle | Local server [examples/vl-webgpu-demo/README.md:162-162]() |

Sources: [examples/audio-webgpu-demo/README.md:10-37](), [examples/vl-webgpu-demo/README.md:54-96]()

---

### Project Structure

The application follows a modular JavaScript architecture using ES modules [examples/vl-webgpu-demo/README.md:128-139]().

**Module Responsibilities:**

| Module | Purpose | Key Functions |
|--------|---------|--------------|
| `main.js` | Application bootstrap | Initializes app, sets up event listeners [examples/vl-webgpu-demo/README.md:130-130]() |
| `config.js` | Model definitions | Model definitions, HuggingFace URLs [examples/vl-webgpu-demo/README.md:131-131]() |
| `vl-processor.js` | Preprocessing | Preprocesses audio into model-ready tensors [examples/vl-webgpu-demo/README.md:136-136]() |
| `infer.js` | Inference coordinator | Routes inference requests [examples/vl-webgpu-demo/README.md:133-133]() |
| `webgpu-inference.js` | ONNX Runtime | Manages ONNX Runtime sessions [examples/vl-webgpu-demo/README.md:135-135]() |
| `ui.js` | User interface | Updates DOM elements, displays progress [examples/vl-webgpu-demo/README.md:138-138]() |

Sources: [examples/vl-webgpu-demo/README.md:124-139]()

---

## Deployment Options

### Static Hosting

After running `npm run build`, the demo generates a self-contained `dist/` directory ready for static hosting [examples/vl-webgpu-demo/README.md:100-100]().

**Critical CORS Requirements:**

The application requires specific CORS headers to enable WebGPU and `SharedArrayBuffer` [examples/vl-webgpu-demo/README.md:121-122]():

```
Cross-Origin-Embedder-Policy: require-corp
Cross-Origin-Opener-Policy: same-origin
```

**Note:** GitHub Pages does not support these required isolation headers [examples/vl-webgpu-demo/README.md:121-122]().

Sources: [examples/vl-webgpu-demo/README.md:98-122]()

---

## Privacy and Offline Capabilities

### Local-First Architecture

The demo implements a fully local inference pipeline, ensuring data privacy and enabling offline operation [examples/vl-webgpu-demo/README.md:42-42]().

**Privacy Benefits:**

| Aspect | Traditional API | This Demo |
|--------|----------------|-----------|
| **Data Upload** | Audio sent to server | Stays on device [examples/vl-webgpu-demo/README.md:48-48]() |
| **API Keys** | Required | Not needed |
| **Offline Mode** | Requires internet | Works offline (after cache) [examples/vl-webgpu-demo/README.md:51-51]() |
| **Cost** | Pay per request | Zero inference cost [examples/vl-webgpu-demo/README.md:50-50]() |

Sources: [examples/audio-webgpu-demo/README.md:1-8](), [examples/vl-webgpu-demo/README.md:26-53]()

---

# Page: Vision WebGPU Demo

# Vision WebGPU Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/audio-webgpu-demo/README.md](examples/audio-webgpu-demo/README.md)
- [examples/vl-webgpu-demo/README.md](examples/vl-webgpu-demo/README.md)
- [examples/vl-webgpu-demo/media/local-inference.gif](examples/vl-webgpu-demo/media/local-inference.gif)
- [examples/vl-webgpu-demo/media/remote-inference.gif](examples/vl-webgpu-demo/media/remote-inference.gif)
- [examples/vl-webgpu-demo/media/vite.jpg](examples/vl-webgpu-demo/media/vite.jpg)

</details>



## Purpose and Scope

The Vision WebGPU Demo (`examples/vl-webgpu-demo/`) is a browser-based application that performs real-time video captioning using the **LFM2.5-VL-1.6B** vision-language model [examples/vl-webgpu-demo/README.md:1-5](). The entire inference pipeline runs client-side using WebGPU acceleration and ONNX Runtime Web, requiring no backend servers after the initial model download [examples/vl-webgpu-demo/README.md:40-42](). This demo showcases local-first AI deployment for privacy-sensitive visual understanding tasks [examples/vl-webgpu-demo/README.md:46-48]().

For audio-based WebGPU deployment, see [Audio WebGPU Demo](6.4.1). For mobile deployment of vision models, see [LEAP Edge SDK](4.2). For fine-tuning vision models, see [Fine-Tuning Guide](5).

Sources: [examples/vl-webgpu-demo/README.md:1-10](), [examples/vl-webgpu-demo/README.md:40-52]()

## Architecture Overview

The demo follows a modular, client-side architecture where all components run in the browser without external API calls. The application is built as a static web application using **Vite** as the build tool and development server [examples/vl-webgpu-demo/README.md:126-128]().

### High-Level System Architecture

The following diagram illustrates the data flow from the physical webcam to the final text display in the browser DOM, bridging natural language concepts to the underlying JavaScript modules.

```mermaid
graph TB
    subgraph Browser["Browser Runtime"]
        subgraph UI["User Interface Layer"]
            HTML["index.html"]
            UIModule["ui.js"]
        end
        
        subgraph Core["Application Core"]
            Main["main.js"]
            Config["config.js"]
        end
        
        subgraph Pipeline["Inference Pipeline"]
            Infer["infer.js"]
            WebGPUInf["webgpu-inference.js"]
            VLModel["vl-model.js"]
        end
        
        subgraph Processing["Media Processing"]
            VLProc["vl-processor.js"]
            Webcam["Webcam API"]
        end
        
        subgraph Runtime["WebGPU Runtime"]
            ONNX["ONNX Runtime Web"]
            WebGPU["WebGPU API"]
        end
    end
    
    subgraph External["External Resources"]
        HF["HuggingFace CDN"]
    end
    
    HTML --> Main
    Main --> UIModule
    Main --> Config
    Main --> Infer
    
    Infer --> WebGPUInf
    WebGPUInf --> VLModel
    
    Main --> VLProc
    VLProc --> Webcam
    VLProc --> VLModel
    
    VLModel --> ONNX
    ONNX --> WebGPU
    
    Config --> HF
    VLModel --> HF
```

Sources: [examples/vl-webgpu-demo/README.md:124-139]()

### Local-First vs Cloud-Based Inference

| Aspect | Cloud-Based Inference | Vision WebGPU Demo |
|--------|-------------|-------------------|
| **Privacy** | Images/data sent to external servers [examples/vl-webgpu-demo/README.md:34]() | Complete privacy; data stays on device [examples/vl-webgpu-demo/README.md:48]() |
| **Latency** | Network round-trips add delays [examples/vl-webgpu-demo/README.md:35]() | Low latency; no network overhead [examples/vl-webgpu-demo/README.md:49]() |
| **Cost** | API calls accumulate charges [examples/vl-webgpu-demo/README.md:36]() | Zero inference cost after download [examples/vl-webgpu-demo/README.md:50]() |
| **Connectivity** | Requires stable internet [examples/vl-webgpu-demo/README.md:37]() | Works offline after model caching [examples/vl-webgpu-demo/README.md:51]() |

Sources: [examples/vl-webgpu-demo/README.md:26-52]()

## Component Details

### Entry Point and Initialization

The application initializes through `index.html`, which loads `main.js` as an ES module. The main module coordinates between all subsystems including `ui.js`, `config.js`, and the inference pipeline [examples/vl-webgpu-demo/README.md:130-131]().

Sources: [examples/vl-webgpu-demo/README.md:130-138]()

### Inference Pipeline

The inference pipeline consists of three layers that progressively refine the inference request into GPU-executable operations using ONNX Runtime.

| Module | File | Responsibilities |
|--------|------|-----------------|
| **Request Router** | `infer.js` | Routes inference requests to the appropriate processing pipeline [examples/vl-webgpu-demo/README.md:133](). |
| **Lifecycle Manager** | `webgpu-inference.js` | Manages model loading state and model lifecycle [examples/vl-webgpu-demo/README.md:134](). |
| **Model Session** | `vl-model.js` | Handles ONNX Runtime sessions and token generation logic [examples/vl-webgpu-demo/README.md:135](). |

Sources: [examples/vl-webgpu-demo/README.md:132-136]()

### Image Processing

The `vl-processor.js` module is responsible for converting raw webcam frames into the specific tensor format required by the LFM2.5-VL model architecture.

```mermaid
graph LR
    A["WebcamFrame"] --> B["vl-processor.js"]
    B --> C["ResizeResolution"]
    C --> D["PixelNormalization"]
    D --> E["Patchification"]
    E --> F["Float32Tensors"]
    F --> G["vl-model.js"]
```

Sources: [examples/vl-webgpu-demo/README.md:136]()

## Build and Deployment

### Development Workflow

The application uses **Vite** as both a development server and production bundler [examples/vl-webgpu-demo/README.md:126-128]().

**Development commands**:
```bash
npm install          # Install dependencies from package.json [examples/vl-webgpu-demo/README.md:73]()
npm run dev          # Start dev server (typically http://localhost:5173) [examples/vl-webgpu-demo/README.md:78]()
```

**Production build**:
```bash
npm run build        # Creates optimized bundle in dist/ directory [examples/vl-webgpu-demo/README.md:100]()
```

Sources: [examples/vl-webgpu-demo/README.md:54-100](), [examples/vl-webgpu-demo/README.md:143-164]()

### Deployment Requirements

The application requires specific HTTP headers to enable `SharedArrayBuffer` and WebGPU features [examples/vl-webgpu-demo/README.md:121]().

| Header | Required Value |
|--------|---------------|
| `Cross-Origin-Opener-Policy` | `same-origin` |
| `Cross-Origin-Embedder-Policy` | `require-corp` |

**Important**: GitHub Pages does not support these headers, so alternative hosting (Nginx, Vercel, Netlify, or HuggingFace Spaces) is required [examples/vl-webgpu-demo/README.md:104-121]().

Sources: [examples/vl-webgpu-demo/README.md:98-122]()

## Model Format and Loading

### ONNX Model Structure

The **LFM2.5-VL-1.6B** model is executed using quantized ONNX weights [examples/vl-webgpu-demo/README.md:42]().

```mermaid
graph TD
    subgraph HF["HuggingFaceRepository"]
        W1["encoder.onnx"]
        W2["decoder_model_merged.onnx"]
    end
    
    subgraph ORT["ONNXRuntimeWeb"]
        S1["EncoderSession"]
        S2["DecoderSession"]
    end
    
    W1 -- "Loads" --> S1
    W2 -- "Loads" --> S2
    
    subgraph Logic["vl-model.js"]
        L1["ProcessImagePatches"]
        L2["AutoregressiveGeneration"]
    end
    
    S1 --> L1
    L1 --> S2
    S2 --> L2
    L2 -- "NextToken" --> S2
```

Sources: [examples/vl-webgpu-demo/README.md:5](), [examples/vl-webgpu-demo/README.md:135]()

### Browser Requirements

- **WebGPU Support**: Requires a modern browser like Chrome or Edge (version 113+) [examples/vl-webgpu-demo/README.md:7]().
- **Offline Capability**: Once the model is cached via the browser's Cache API, the application works without an internet connection [examples/vl-webgpu-demo/README.md:51]().

Sources: [examples/vl-webgpu-demo/README.md:7-51]()

---

# Page: Hand-Voice Racer Game

# Hand-Voice Racer Game

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hand-voice-racer/README.md](examples/hand-voice-racer/README.md)
- [examples/hand-voice-racer/audio-model.js](examples/hand-voice-racer/audio-model.js)
- [examples/hand-voice-racer/audio-processor.js](examples/hand-voice-racer/audio-processor.js)
- [examples/hand-voice-racer/audio-worker.js](examples/hand-voice-racer/audio-worker.js)
- [examples/hand-voice-racer/index.html](examples/hand-voice-racer/index.html)
- [examples/hand-voice-racer/main.js](examples/hand-voice-racer/main.js)
- [examples/hand-voice-racer/media/demo.png](examples/hand-voice-racer/media/demo.png)
- [examples/hand-voice-racer/package.json](examples/hand-voice-racer/package.json)
- [examples/hand-voice-racer/public/silero_vad_v5.onnx](examples/hand-voice-racer/public/silero_vad_v5.onnx)
- [examples/hand-voice-racer/public/vad.worklet.bundle.min.js](examples/hand-voice-racer/public/vad.worklet.bundle.min.js)
- [examples/hand-voice-racer/vite.config.js](examples/hand-voice-racer/vite.config.js)

</details>



## Purpose and Scope

This document describes the **Hand-Voice Racer** browser game, a demonstration of multi-modal local inference combining computer vision and speech recognition. The game is controlled by hand gestures detected via MediaPipe HandLandmarker and voice commands transcribed by LFM2.5-Audio-1.5B, both running entirely client-side with no server calls.

For general information about WebGPU browser deployment, see [WebGPU Browser Deployment](). For details on the LFM2.5-Audio model architecture, see [Audio Models](). For other WebGPU demos, see [Audio WebGPU Demo]() and [Vision WebGPU Demo]().

Sources: [examples/hand-voice-racer/README.md:1-67]()

---

## System Overview

The Hand-Voice Racer is a 2D driving game where:

- **Steering** is controlled by holding both hands up like a steering wheel. The angle between the two wrists determines the steering direction [examples/hand-voice-racer/README.md:15-16]().
- **Speed, lights, and music** are controlled by voice commands transcribed on-device [examples/hand-voice-racer/README.md:20-30]().
- **All inference runs in-browser** using WebGPU (with WASM fallback) and is cached in IndexedDB for instant subsequent loads [examples/hand-voice-racer/README.md:16-18]().

The game renders a perspective road view with dashboard indicators and responds to both hand position at ~30 fps and voice commands detected via Voice Activity Detection (VAD) [examples/hand-voice-racer/main.js:35-36]().

Sources: [examples/hand-voice-racer/README.md:7-19](), [examples/hand-voice-racer/main.js:35-36]()

---

## Architecture

The application runs across two execution contexts: the main thread handles rendering and hand tracking, while a Web Worker handles audio transcription to avoid blocking the game loop [examples/hand-voice-racer/README.md:50-62]().

### System Architecture Diagram (Code Entity Space)
```mermaid
graph TB
    subgraph MainThread["Main Thread (main.js)"]
        GameLoop["requestAnimationFrame()"]
        MediaPipe["HandLandmarker.detect()"]
        Canvas["Canvas 2D Renderer"]
        WebAudio["Web Audio API Synth"]
        GameState["gameState Object"]
    end
    
    subgraph Worker["Web Worker (audio-worker.js)"]
        VAD["MicVAD.start()"]
        AudioModel["AudioModel.transcribe()"]
        KeywordMatcher["FASTER_WORDS / SLOWER_WORDS Matcher"]
    end
    
    subgraph Storage["Browser Storage"]
        IDB["openIDB() / idbGet() / idbSet()"]
        CacheAPI["caches.open() / cache.match()"]
    end
    
    Webcam["navigator.mediaDevices.getUserMedia()"] --> MediaPipe
    Microphone["navigator.mediaDevices.getUserMedia()"] --> VAD
    
    MediaPipe --> GameState
    VAD --> AudioModel
    AudioModel --> KeywordMatcher
    KeywordMatcher -->|"self.postMessage({keyword})"| GameState
    
    GameState --> Canvas
    GameState --> WebAudio
    
    AudioModel -->|"fetchWithCache()"| IDB
    AudioModel -->|"fetchWithCache()"| CacheAPI
    
    GameLoop --> MediaPipe
    GameLoop --> Canvas
```

Sources: [examples/hand-voice-racer/main.js:1-500](), [examples/hand-voice-racer/audio-worker.js:1-47](), [examples/hand-voice-racer/README.md:48-63]()

---

## Execution Flow

### Initialization Sequence

The game initializes models and media devices in parallel when the user triggers the start sequence [examples/hand-voice-racer/main.js:187-192]().

```mermaid
sequenceDiagram
    participant User
    participant MainThread as "main.js"
    participant AudioWorker as "audio-worker.js"
    participant MediaPipe as "HandLandmarker"
    participant HuggingFace as "HuggingFace CDN"
    
    User->>MainThread: Click "Start Game"
    MainThread->>MediaPipe: FilesetResolver & HandLandmarker.createFromOptions()
    MainThread->>MainThread: navigator.mediaDevices.getUserMedia(video)
    MainThread->>MainThread: navigator.mediaDevices.getUserMedia(audio)
    
    MainThread->>AudioWorker: worker.postMessage({type: 'load'})
    AudioWorker->>HuggingFace: fetchWithCache() for ONNX models (~900 MB)
    HuggingFace-->>AudioWorker: Model chunks
    AudioWorker->>AudioWorker: idbSet() in IndexedDB
    AudioWorker-->>MainThread: self.postMessage({type: 'ready'})
    
    MainThread->>User: Enable game controls
    
    loop Game Loop (requestAnimationFrame)
        MainThread->>MediaPipe: handLandmarker.detectForVideo(videoEl, performance.now())
        MediaPipe-->>MainThread: {landmarks, worldLandmarks}
        MainThread->>MainThread: computeSteeringAngle()
        MainThread->>MainThread: updateGameState()
        MainThread->>MainThread: renderCanvas()
    end
```

Sources: [examples/hand-voice-racer/main.js:100-192](), [examples/hand-voice-racer/audio-worker.js:22-32]()

---

## Component Architecture

### Hand Tracking System

Hand tracking uses MediaPipe HandLandmarker to detect hand positions and compute steering angles [examples/hand-voice-racer/main.js:27-30]().

**Key Code Entities:**
- `HandLandmarker` from `@mediapipe/tasks-vision` [examples/hand-voice-racer/main.js:1]()
- `DETECTION_INTERVAL_MS` set to 33ms (~30 fps) [examples/hand-voice-racer/main.js:35]()
- `HAND_CONNECTIONS` landmark mapping [examples/hand-voice-racer/main.js:8-15]()

**Hand Landmark Processing (Code Entity Space):**

```mermaid
graph LR
    VideoFrame["videoEl Element"]
    Detector["HandLandmarker.detectForVideo()"]
    Landmarks["result.landmarks array"]
    WristPos["landmarks[0] Wrist Node"]
    AngleCalc["Math.atan2(dy, dx)"]
    SteeringValue["smoothedAngle Variable"]
    
    VideoFrame --> Detector
    Detector --> Landmarks
    Landmarks --> WristPos
    WristPos --> AngleCalc
    AngleCalc --> SteeringValue
```

Sources: [examples/hand-voice-racer/main.js:1-15](), [examples/hand-voice-racer/main.js:35](), [examples/hand-voice-racer/README.md:15-16]()

---

### Voice Control System

Voice control uses a three-stage pipeline: VAD detection, ASR transcription, and keyword matching [examples/hand-voice-racer/audio-worker.js:34-46]().

**Key Code Entities:**
- `MicVAD` from `@ricky0123/vad-web` [examples/hand-voice-racer/main.js:2]()
- `AudioModel` class in `audio-model.js` [examples/hand-voice-racer/audio-model.js:1-12]()
- Keyword arrays: `FASTER_WORDS`, `SLOWER_WORDS`, `LIGHTS_ON_WORDS`, `LIGHTS_OFF_WORDS`, `MUSIC_ON_WORDS`, `MUSIC_OFF_WORDS` [examples/hand-voice-racer/audio-worker.js:12-18]()

**Voice Processing Pipeline:**

```mermaid
graph TB
    subgraph Detection["Speech Detection"]
        Mic["navigator.mediaDevices.getUserMedia()"]
        VAD["MicVAD.start()"]
        Segment["Float32Array audioData"]
    end
    
    subgraph Transcription["Speech-to-Text"]
        AudioProc["computeMelSpectrogram()"]
        MelSpec["Mel Spectrogram Tensor"]
        AudioEncoder["audio_encoder.onnx Session"]
        Embeddings["Audio Embeddings Tensor"]
        Decoder["decoder.onnx Session"]
        Tokens["Generated Token IDs"]
        Detokenize["AutoTokenizer.decode()"]
        Transcript["text String"]
    end
    
    subgraph Matching["Keyword Matching"]
        Lower["text.toLowerCase()"]
        Match["Array.some() Pattern Match"]
        Keyword["Keyword String ('speed', etc)"]
    end
    
    Mic --> VAD
    VAD --> Segment
    Segment --> AudioProc
    AudioProc --> MelSpec
    MelSpec --> AudioEncoder
    AudioEncoder --> Embeddings
    Embeddings --> Decoder
    Decoder --> Tokens
    Tokens --> Detokenize
    Detokenize --> Transcript
    Transcript --> Lower
    Lower --> Match
    Match --> Keyword
```

**Voice Command Mappings:**

| Voice Keywords | Command | Effect |
|----------------|---------|--------|
| `speed`, `fast`, `accelerat`, `zoom`, `go`, `start` | `speed` | Accelerate to 120 km/h |
| `slow`, `stop`, `brake`, `deceler`, `easy` | `slow` | Decelerate to 0 km/h |
| `lights on`, `light on`, `headlight`, `brights`, `lines on` | `lights_on` | Enable headlights |
| `lights off`, `light off`, `lines off`, `lines of` | `lights_off` | Disable headlights |
| `music`, `muse`, `play`, `song`, `tune` | `music_on` | Start audio synth |
| `stop music`, `no music`, `silence`, `mute`, `quiet`, `music off` | `music_off` | Stop audio synth |

Sources: [examples/hand-voice-racer/audio-worker.js:12-46](), [examples/hand-voice-racer/README.md:20-30]()

---

## Audio Model Integration

### Model Loading and Caching

The `AudioModel` class manages ONNX Runtime sessions for model components with multi-tier caching [examples/hand-voice-racer/audio-model.js:1-12]().

**ONNX Model Components:**

| Model File | Purpose | Size (Q4) | Input | Output |
|------------|---------|-----------|-------|--------|
| `decoder.onnx` | LFM2 backbone (shared with text) | ~300 MB | Token IDs, KV cache | Logits, updated cache |
| `audio_encoder.onnx` | Conformer ASR encoder | ~200 MB | Mel spectrogram | Audio embeddings |
| `audio_embedding.onnx` | Audio code embeddings | ~100 MB | Audio codes (8×) | Embeddings |
| `audio_detokenizer.onnx` | Audio codes → STFT | ~150 MB | Audio codes | STFT features |
| `vocoder_depthformer.onnx` | Autoregressive codebook | ~150 MB | STFT features | Audio waveform |

**Caching Strategy:**

```mermaid
graph TD
    Request["fetchWithCache() Request"]
    
    CacheCheck1{"caches.match() Cache API"}
    CacheHit1["Return cached Response"]
    
    CacheCheck2{"idbGet() IndexedDB"}
    CacheHit2["Return new Response(cached.data)"]
    
    Fetch["fetch() HuggingFace CDN"]
    Store1["cache.put()"]
    Store2["idbSet()"]
    
    Request --> CacheCheck1
    CacheCheck1 -->|Yes| CacheHit1
    CacheCheck1 -->|No| CacheCheck2
    CacheCheck2 -->|Yes| CacheHit2
    CacheCheck2 -->|No| Fetch
    Fetch --> Store1
    Fetch --> Store2
```

**Key Functions:**
- `fetchWithCache()` handles multi-tier retrieval [examples/hand-voice-racer/audio-model.js:116-177]().
- `openIDB()` initializes the model cache store [examples/hand-voice-racer/audio-model.js:26-42]().
- `idbGet()` and `idbSet()` manage model blob persistence [examples/hand-voice-racer/audio-model.js:44-72]().
- `clearModelCache()` purges all local model data [examples/hand-voice-racer/audio-model.js:182-211]().

Sources: [examples/hand-voice-racer/audio-model.js:18-211](), [examples/hand-voice-racer/audio-worker.js:1-7]()

---

### Audio Preprocessing

Mel spectrogram computation matches the Python `compute_mel_spectrogram_numpy` implementation [examples/hand-voice-racer/audio-processor.js:1-6]().

**Key Functions:**
- `loadMelConfig()` fetches mel parameters [examples/hand-voice-racer/audio-processor.js:30-52]().
- `createMelFilterbank()` generates the frequency transformation matrix [examples/hand-voice-racer/audio-processor.js:63-113]().
- `computeRfftMagnitude()` calculates spectral power [examples/hand-voice-racer/audio-processor.js:196-237]().

**Mel Spectrogram Pipeline:**

```mermaid
graph LR
    Audio["Float32Array input"]
    Resample["resampleAudio()"]
    Preemph["Pre-emphasis Filter"]
    Pad["Padding"]
    Frame["Hann Window Framing"]
    FFT["computeRfftMagnitude()"]
    MelBank["createMelFilterbank()"]
    Log["Log Scale Operation"]
    Normalize["Per-feature Normalization"]
    MelSpec["Mel Spectrogram Tensor"]
    
    Audio --> Resample
    Resample --> Preemph
    Preemph --> Pad
    Pad --> Frame
    Frame --> FFT
    FFT --> MelBank
    MelBank --> Log
    Log --> Normalize
    Normalize --> MelSpec
```

**Mel Configuration (DEFAULT_MEL_CONFIG):**
```javascript
{
  sample_rate: 16000,
  n_fft: 512,
  win_length: 400,
  hop_length: 160,
  n_mels: 128,
  fmin: 0,
  fmax: 8000,
  preemph: 0.97,
  normalize: 'per_feature',
  mel_norm: 'slaney'
}
```

Sources: [examples/hand-voice-racer/audio-processor.js:8-237]()

---

## Game Engine

### Game Loop Structure

The game loop coordinates all subsystems and state transitions [examples/hand-voice-racer/main.js:83-90]().

**Game State Object:**

```javascript
const gameState = {
  roadOffset: 0,
  speedKmh:   100,
  speed:      0.010,   // derived
  lightsOn:   false,
  musicOn:    false,
  objects:    Array.from({ length: N_OBJECTS }, (_, i) => makeObject(i)),
}
```

**Game Loop Execution:**

```mermaid
graph TB
    Start["requestAnimationFrame()"]
    Time["Delta Time Calculation"]
    Detect["handLandmarker.detectForVideo()"]
    UpdateSteering["Update smoothedAngle"]
    UpdateSpeed["Interpolate speedKmh"]
    UpdatePosition["Update roadOffset"]
    Render["renderCanvas() Function"]
    Loop["requestAnimationFrame()"]
    
    Start --> Time
    Time --> Detect
    Detect --> UpdateSteering
    UpdateSteering --> UpdateSpeed
    UpdateSpeed --> UpdatePosition
    UpdatePosition --> Render
    Render --> Loop
```

Sources: [examples/hand-voice-racer/main.js:83-90](), [examples/hand-voice-racer/main.js:35-36]()

---

### Rendering System

The Canvas 2D renderer draws a perspective road view with multiple layers [examples/hand-voice-racer/main.js:42-48]().

**Rendering Layers:**

```mermaid
graph TB
    Clear["ctx.clearRect()"]
    
    subgraph Background["Background Layer"]
        Sky["drawSkyline()"]
        Stars["Star Field"]
    end
    
    subgraph Road["Road Layer"]
        Horizon["HORIZON_Y Line"]
        RoadSegments["Perspective Road Segments"]
        LaneMarkers["Lane Markers"]
    end
    
    subgraph UI["UI Layer"]
        Dashboard["drawDashboard()"]
        Speedometer["Speedometer Display"]
        LightsIndicator["Headlights Indicator"]
        MusicIndicator["Music Beat Indicator"]
    end
    
    subgraph HUD["HUD Layer"]
        VoiceStatus["setVoiceStatus() Output"]
    end
    
    Clear --> Sky
    Sky --> Stars
    Stars --> Horizon
    Horizon --> RoadSegments
    RoadSegments --> LaneMarkers
    LaneMarkers --> Dashboard
    Dashboard --> Speedometer
    Speedometer --> LightsIndicator
    LightsIndicator --> MusicIndicator
    MusicIndicator --> VoiceStatus
```

**Key Rendering Constants:**
- `HORIZON_Y`: GH * 0.40 [examples/hand-voice-racer/main.js:44]()
- `ROAD_BOTTOM`: GH * 0.725 [examples/hand-voice-racer/main.js:45]()
- `ROAD_HW_TOP`: GW * 0.060 [examples/hand-voice-racer/main.js:46]()

Sources: [examples/hand-voice-racer/main.js:42-48](), [examples/hand-voice-racer/main.js:102-144]()

---

## Voice Command Data Flow

### End-to-End Processing

Voice commands flow from microphone to game state update through multiple stages [examples/hand-voice-racer/audio-worker.js:22-47]().

```mermaid
sequenceDiagram
    participant User
    participant VAD as "MicVAD"
    participant Worker as "audio-worker.js"
    participant Model as "AudioModel"
    participant Game as "main.js State"
    
    User->>VAD: Speak command
    VAD->>VAD: Detect speech segment
    VAD->>Worker: postMessage({type: 'transcribe', audioData})
    
    Worker->>Model: model.transcribe(audioData, sampleRate)
    Model->>Model: computeMelSpectrogram()
    Model->>Model: audio_encoder.run()
    Model->>Model: decoder.run()
    Model->>Model: Tokenizer.decode()
    Model-->>Worker: Transcribed text
    
    Worker->>Worker: Keyword matching logic
    Worker-->>Game: postMessage({type: 'result', keyword})
    Game->>Game: gameState.speedKmh = 120
```

Sources: [examples/hand-voice-racer/audio-worker.js:22-47](), [examples/hand-voice-racer/main.js:17-25]()

---

## Dependencies and Build

### Package Dependencies

The application uses five primary NPM packages [examples/hand-voice-racer/package.json:9-18]().

**package.json Dependencies:**

| Package | Version | Purpose |
|---------|---------|---------|
| `@huggingface/transformers` | ^3.7.1 | Tokenizer (AutoTokenizer) |
| `@mediapipe/tasks-vision` | ^0.10.14 | HandLandmarker model |
| `@ricky0123/vad-web` | ^0.0.30 | Silero VAD for speech detection |
| `onnxruntime-web` | ^1.23.2 | ONNX model inference |
| `vite` | ^5.4.0 | Dev server (devDependency) |

Sources: [examples/hand-voice-racer/package.json:9-18]()

---

### Development Workflow

The game runs on Vite's development server for hot module reloading [examples/hand-voice-racer/vite.config.js:1-13]().

**Build Commands:**

```bash
npm install          # Install dependencies
npm run dev          # Start dev server (port 3001)
```

**ONNX Runtime WASM Path Override:**

At [examples/hand-voice-racer/audio-worker.js:6](), the WASM paths are configured:

```javascript
ort.env.wasm.wasmPaths = 'https://cdn.jsdelivr.net/npm/onnxruntime-web@1.24.2/dist/'
```

Sources: [examples/hand-voice-racer/README.md:37-42](), [examples/hand-voice-racer/audio-worker.js:4-7](), [examples/hand-voice-racer/vite.config.js:4-6]()

---

## Browser Requirements

The application requires modern browser features for optimal performance [examples/hand-voice-racer/README.md:31-36]().

**Minimum Requirements:**

| Feature | Requirement | Fallback |
|---------|-------------|----------|
| Browser | Chrome/Edge 113+ | - |
| WebGPU | Supported | Falls back to WASM [examples/hand-voice-racer/audio-worker.js:26]() |
| Webcam | `getUserMedia()` | Required |
| Microphone | `getUserMedia()` | Required |
| IndexedDB | Supported | Fallback in `audio-model.js` [examples/hand-voice-racer/audio-model.js:147-173]() |

Sources: [examples/hand-voice-racer/README.md:31-36](), [examples/hand-voice-racer/audio-worker.js:26](), [examples/hand-voice-racer/audio-model.js:147-173]()

---

## Performance Characteristics

### Model Size and Caching

Total download size for first load (Q4 quantization) [examples/hand-voice-racer/README.md:46-47]().

| Model Component | Compressed Size |
|----------------|-----------------|
| LFM2.5-Audio ONNX models | ~900 MB |
| MediaPipe HandLandmarker | ~8 MB (CDN) |
| Silero VAD | ~3 MB |
| **Total first load** | **~911 MB** |
| **Subsequent loads** | **0 MB (cached)** |

**Cache Info Function:**

At [examples/hand-voice-racer/audio-model.js:216-225]():

```javascript
export async function getCacheInfo() {
  if ('storage' in navigator && 'estimate' in navigator.storage) {
    const estimate = await navigator.storage.estimate();
    return {
      used: estimate.usage || 0,
      available: estimate.quota || 0,
    };
  }
  return null;
}
```

Sources: [examples/hand-voice-racer/README.md:46-47](), [examples/hand-voice-racer/audio-model.js:216-225]()

---

## Related Examples

- **[Audio WebGPU Demo]()**: Standalone ASR and TTS demo with LFM2.5-Audio
- **[Vision WebGPU Demo]()**: Real-time video captioning with LFM2-VL
- **[Audio Car Cockpit]()**: Voice-controlled vehicle simulation combining audio and tool-calling models

Sources: [examples/hand-voice-racer/README.md:1-67]()

---

# Page: Specialized Applications

# Specialized Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/audio-car-cockpit/Makefile](examples/audio-car-cockpit/Makefile)
- [examples/audio-car-cockpit/README.md](examples/audio-car-cockpit/README.md)
- [examples/audio-car-cockpit/hf_download.py](examples/audio-car-cockpit/hf_download.py)
- [examples/audio-car-cockpit/src/llamacpp_inference.py](examples/audio-car-cockpit/src/llamacpp_inference.py)
- [examples/lfm2-english-to-korean/.python-version](examples/lfm2-english-to-korean/.python-version)
- [examples/lfm2-english-to-korean/README.md](examples/lfm2-english-to-korean/README.md)
- [examples/lfm2-english-to-korean/linkedin_post.txt](examples/lfm2-english-to-korean/linkedin_post.txt)
- [examples/lfm2-english-to-korean/main.py](examples/lfm2-english-to-korean/main.py)
- [examples/lfm2-english-to-korean/pyproject.toml](examples/lfm2-english-to-korean/pyproject.toml)
- [examples/lfm2-english-to-korean/uv.lock](examples/lfm2-english-to-korean/uv.lock)

</details>



## Purpose and Scope

This section documents advanced, domain-specific applications that demonstrate sophisticated integration patterns and specialized model training. Unlike the simpler CLI tools ([Local CLI Tools](#6.1)) or mobile apps ([Mobile Applications](#6.3)), these examples solve complex real-world problems by combining multiple models, implementing custom training pipelines, or targeting specialized hardware environments.

The specialized applications covered here include:
- [Audio Car Cockpit](#6.5.1): Multi-model voice interface for automotive control.
- [Korean-English Translation](#6.5.2): Domain-adapted translation model with SFT+RL training.
- [Voice Chat](#6.5.3): Serverless conversational audio interface.
- [Document Classification Service](#6.5.4): Runnable long-document multi-label classification service using encoder models.

For general agentic workflows, see [AI Agents and Tool Calling](#6.2). For browser-based demos, see [WebGPU Browser Demos](#6.4).

Sources: [examples/audio-car-cockpit/README.md:1-51](), [examples/lfm2-english-to-korean/README.md:1-116]()

---

## Overview

Specialized applications represent the repository's most complex demonstrations, characterized by:

1.  **Multi-Model Orchestration**: Coordinating multiple LFM models simultaneously (e.g., audio + tool-calling models).
2.  **Domain Specialization**: Custom fine-tuning for specific tasks that significantly outperform general-purpose models.
3.  **Production-Ready Patterns**: Full server infrastructure, build systems, and deployment configurations.
4.  **Hardware-Specific Optimization**: Platform detection, GPU acceleration (ROCm/HIP), and serverless GPU scaling.

These examples serve as reference implementations for production deployments rather than simple proof-of-concepts.

Sources: [examples/audio-car-cockpit/README.md:1-51](), [examples/lfm2-english-to-korean/README.md:1-116]()

---

## Application Architecture Patterns

### Multi-Model Coordination Pattern

The Audio Car Cockpit uses `llama-liquid-audio-server` for processing speech and `llama-server` for reasoning about vehicle functions.

```mermaid
graph TB
    subgraph "Audio Car Cockpit Architecture"
        UserVoice["User Voice Input"]
        AudioServer["llama-liquid-audio-server Port 8142"]
        ASR["LFM2.5-Audio-1.5B ASR Mode"]
        TTS["LFM2.5-Audio-1.5B TTS Mode"]
        
        Transcript["Text Transcript"]
        
        FastAPI["FastAPI Server server.py Port 8000"]
        LlamaServer["llama-server Tool Model"]
        ToolRuntime["ToolCallingRuntime llamacpp_inference.py"]
        
        FunctionCall["function_to_args() Parse Python-like call"]
        FunctionDef["functions.json Car function specs"]
        
        CANBus["Simulated CAN Bus WebSocket"]
        WebUI["Web Cockpit UI static/*.html"]
        
        UserVoice -->|"Audio Stream"| AudioServer
        AudioServer --> ASR
        ASR --> Transcript
        Transcript --> FastAPI
        FastAPI --> ToolRuntime
        ToolRuntime --> LlamaServer
        LlamaServer -->|"LFM2-1.2B-Tool"| ToolRuntime
        ToolRuntime --> FunctionCall
        FunctionDef --> ToolRuntime
        FunctionCall --> CANBus
        TTS --> AudioServer
        AudioServer -->|"Audio Response"| UserVoice
        CANBus <--> WebUI
    end
```

Sources: [examples/audio-car-cockpit/README.md:1-51](), [examples/audio-car-cockpit/Makefile:1-198](), [examples/audio-car-cockpit/src/llamacpp_inference.py:1-207]()

### Domain-Specialized Training Pattern

The translation system utilizes a two-stage fine-tuning approach (SFT + RL) to maximize performance on a small 1.2B parameter base.

```mermaid
graph LR
    subgraph "Translation Pipeline"
        BaseModel["LFM2-1.2B-Base Foundation Model"]
        
        SFTData["280K Parallel Corpus Korean-English"]
        SFTTrain["Supervised Fine-tuning Full Parameter"]
        SFTModel["gyung/lfm2-1.2b-koen-mt-v6.4-merged"]
        
        RLData["10K Additional Samples Quality Filtered"]
        GRPOTrain["GRPO Reinforcement Learning LoRA Adapter"]
        RLAdapter["gyung/lfm2-1.2b-koen-mt-v8-rl-10k-adapter"]
        
        Runtime["main.py detect_language() AutoModelForCausalLM"]
        Inference["Merged Model Inference TextStreamer"]
        
        BaseModel --> SFTTrain
        SFTData --> SFTTrain
        SFTTrain --> SFTModel
        SFTModel --> GRPOTrain
        RLData --> GRPOTrain
        GRPOTrain --> RLAdapter
        SFTModel --> Runtime
        RLAdapter --> Runtime
        Runtime --> Inference
    end
```

Sources: [examples/lfm2-english-to-korean/README.md:38-50](), [examples/lfm2-english-to-korean/main.py:1-88]()

---

## Key Implementation Details

### Audio Car Cockpit Build System

The Makefile implements platform detection and conditional compilation for ROCm/HIP acceleration [examples/audio-car-cockpit/Makefile:100-141]().

| Feature | ROCm Available | CPU-Only Fallback |
|---------|---------------|-------------------|
| `llama.cpp` Source | PR #18641 (audio tools) | Main branch stable commit |
| Audio Server Binary | Build from source with HIP | Download pre-built from HF |
| GPU Acceleration | `-DGGML_HIP=ON` | CPU-only build |

**Key Build Targets:**
- `LFM2.5-Audio-1.5B-GGUF`: Downloads the audio model [examples/audio-car-cockpit/Makefile:62-65]().
- `LFM2-1.2B-Tool-GGUF`: Downloads the tool calling model [examples/audio-car-cockpit/Makefile:67-70]().
- `llama-server`: Builds the standard inference server [examples/audio-car-cockpit/Makefile:192-197]().

Sources: [examples/audio-car-cockpit/Makefile:62-197]()

### Tool Calling Runtime Architecture

The `ToolCallingRuntime` class manages the lifecycle of the LFM2-1.2B-Tool model [examples/audio-car-cockpit/src/llamacpp_inference.py:150-155]().

- **AST Parsing**: `function_to_args()` converts Python-style strings (e.g., `media.play()`) into JSON arguments for the cockpit backend [examples/audio-car-cockpit/src/llamacpp_inference.py:26-54]().
- **Process Management**: `spawn_embedding_runtime()` launches the server with health checks on port 8989 [examples/audio-car-cockpit/src/llamacpp_inference.py:57-123]().
- **System Prompting**: The tool list is dynamically injected into the system prompt using `<|tool_list_start|>` markers [examples/audio-car-cockpit/src/llamacpp_inference.py:176-180]().

Sources: [examples/audio-car-cockpit/src/llamacpp_inference.py:26-180]()

### Korean-English Translation Language Detection

The system implements automatic bidirectional detection via regex to determine if the input is English or Korean [examples/lfm2-english-to-korean/main.py:5-16]().

- **Inference Optimization**: The `PeftModel` is merged using `model.merge_and_unload()` to eliminate LoRA overhead during generation [examples/lfm2-english-to-korean/main.py:52-54]().
- **Streaming**: Uses `TextStreamer` for real-time translation feedback [examples/lfm2-english-to-korean/main.py:73]().

Sources: [examples/lfm2-english-to-korean/main.py:5-84]()

---

## Performance Characteristics

### Benchmark Results (Flores-200)

The specialized 1.2B translation model demonstrates that domain-specific training outweighs raw parameter count.

| Model | Parameters | CHrF++ | BLEU |
|-------|------------|--------|------|
| **LFM2-KoEn-v8-RL** | **1.2B** | **34.61** | **13.21** |
| Google Gemma-3-4B | 4B | 32.83 | 11.36 |
| Qwen3-4B | 4B | 25.62 | 7.46 |

Sources: [examples/lfm2-english-to-korean/README.md:83-94]()

---

## Subsection Overview

### [Audio Car Cockpit](#6.5.1)
Detailed guide to the car cockpit simulator combining LFM2.5-Audio-1.5B with LFM2-1.2B-Tool. Covers ROCm build configurations, AST function parsing, and real-time WebSocket communication for vehicle control.

### [Korean-English Translation](#6.5.2)
Case study of the bidirectional translation model with specialized SFT+RL training. Explains the `main.py` implementation, language detection logic, and benchmark comparisons against 4B parameter models.

### [Voice Chat](#6.5.3)
Guide to the voice chat application using LFM2-Audio-1.5B with Modal for serverless GPU processing. Covers audio recording with silence detection and the full conversation loop.

### [Document Classification Service](#6.5.4)
Guide to the `lfm-encoder-classification` example as a runnable application: Makefile targets, sample JSONL data, configuration files, and single-document inference via `predict.py`.

---

# Page: Audio Car Cockpit

# Audio Car Cockpit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/audio-car-cockpit/.gitignore](examples/audio-car-cockpit/.gitignore)
- [examples/audio-car-cockpit/.python-version](examples/audio-car-cockpit/.python-version)
- [examples/audio-car-cockpit/Makefile](examples/audio-car-cockpit/Makefile)
- [examples/audio-car-cockpit/README.md](examples/audio-car-cockpit/README.md)
- [examples/audio-car-cockpit/functions.json](examples/audio-car-cockpit/functions.json)
- [examples/audio-car-cockpit/hf_download.py](examples/audio-car-cockpit/hf_download.py)
- [examples/audio-car-cockpit/pyproject.toml](examples/audio-car-cockpit/pyproject.toml)
- [examples/audio-car-cockpit/server.py](examples/audio-car-cockpit/server.py)
- [examples/audio-car-cockpit/src/__init__.py](examples/audio-car-cockpit/src/__init__.py)
- [examples/audio-car-cockpit/src/checklist.py](examples/audio-car-cockpit/src/checklist.py)
- [examples/audio-car-cockpit/src/connection_manager.py](examples/audio-car-cockpit/src/connection_manager.py)
- [examples/audio-car-cockpit/src/functions.py](examples/audio-car-cockpit/src/functions.py)
- [examples/audio-car-cockpit/src/llamacpp_inference.py](examples/audio-car-cockpit/src/llamacpp_inference.py)
- [examples/audio-car-cockpit/src/settings.py](examples/audio-car-cockpit/src/settings.py)
- [examples/audio-car-cockpit/static/script.js](examples/audio-car-cockpit/static/script.js)

</details>



## Purpose and Scope

This document describes the Audio Car Cockpit application, a specialized demonstration combining **LFM2.5-Audio-1.5B** for speech recognition (ASR) and text-to-speech (TTS) with **LFM2-1.2B-Tool** for function calling to create a voice-controlled car cockpit simulator [examples/audio-car-cockpit/README.md:1-7](). The application runs locally in real-time without cloud API dependencies [examples/audio-car-cockpit/README.md:8]().

The system allows users to control vehicle functions (windows, climate, media, navigation) using natural voice commands processed through `server.py` [examples/audio-car-cockpit/server.py:106-194](), executed via simulated CAN-bus WebSocket messages managed by `ConnectionManager` [examples/audio-car-cockpit/src/connection_manager.py:8-88](), and confirmed via synthesized speech.

**Sources:** [examples/audio-car-cockpit/README.md:1-8](), [examples/audio-car-cockpit/server.py:106-194](), [examples/audio-car-cockpit/src/connection_manager.py:8-88]()

---

## System Overview

The Audio Car Cockpit demonstrates a dual-model architecture where `Tool` and `Audio` LFM models process voice commands and control simulated vehicle functions [examples/audio-car-cockpit/README.md:1-12](). The backend exposes a FastAPI application in `server.py` that communicates with the frontend over WebSockets [examples/audio-car-cockpit/server.py:34-104]().

### Architecture Components

```mermaid
graph TB
    subgraph "Frontend: Car Cockpit UI"
        UI["static/index.html"]
        CONTROLLER["script.js"]
        WS_CLIENT["WebSocketClient"]
    end
    
    subgraph "Backend: FastAPI Server"
        FASTAPI["FastAPI server.py"]
        CONN_MAN["ConnectionManager examples/audio-car-cockpit/src/connection_manager.py"]
        WS_AUDIO["websocket_audio_endpoint server.py"]
        TOOL_RUNTIME["ToolCallingRuntime examples/audio-car-cockpit/src/llamacpp_inference.py"]
    end
    
    subgraph "Inference Engines"
        AUDIO_SERVER["llama-liquid-audio-server"]
        LLAMA_SERVER["llama-server examples/audio-car-cockpit/src/llamacpp_inference.py"]
    end
    
    subgraph "Data Entities"
        FUNCTIONS["functions.json"]
        STATE["VehicleState"]
    end
    
    UI --> CONTROLLER
    CONTROLLER --> WS_CLIENT
    WS_CLIENT <--> CONN_MAN
    CONN_MAN --> TOOL_RUNTIME
    TOOL_RUNTIME --> FUNCTIONS
    TOOL_RUNTIME <--> LLAMA_SERVER
    
    WS_AUDIO <--> AUDIO_SERVER
    WS_AUDIO --> TOOL_RUNTIME
    
    LLAMA_SERVER -.-> STATE
```

**Diagram: Audio Car Cockpit System Architecture**

**Sources:** [examples/audio-car-cockpit/README.md:1-12](), [examples/audio-car-cockpit/server.py:33-108](), [examples/audio-car-cockpit/src/connection_manager.py:8-12]()

---

## Multi-Model Coordination

The application coordinates two inference engines running in parallel:

| Model | Purpose | Server | Port | Model Size |
|-------|---------|--------|------|------------|
| `LFM2.5-Audio-1.5B` | Speech-to-text (ASR) & Text-to-speech (TTS) | `llama-liquid-audio-server` | `8142` (env `AUDIO_SERVER_PORT`) [examples/audio-car-cockpit/Makefile:36]() | 1.5B params, `Q8_0` [examples/audio-car-cockpit/Makefile:63]() |
| `LFM2-1.2B-Tool` | Natural language understanding & Function calling | `llama-server` [examples/audio-car-cockpit/src/llamacpp_inference.py:60]() | Dynamic (`find_available_port`) [examples/audio-car-cockpit/src/llamacpp_inference.py:62]() | 1.2B params, `Q8_0` [examples/audio-car-cockpit/server.py:23]() |

### Voice Processing Pipeline

The `websocket_audio_endpoint()` in `server.py` orchestrates ASR transcription, tool execution via `ToolCallingRuntime`, and audio response synthesis [examples/audio-car-cockpit/server.py:107-194]().

```mermaid
sequenceDiagram
    participant User
    participant UI as "script.js"
    participant Backend as "server.py websocket_audio_endpoint"
    participant AudioSrv as "llama-liquid-audio-server"
    participant ToolSrv as "ToolCallingRuntime llamacpp_inference.py"
    participant ConnMan as "ConnectionManager connection_manager.py"
    
    User->>UI: "VoiceInput(WAV)"
    UI->>Backend: "WebSocket {mode: 'asr', audio: b64}"
    Backend->>AudioSrv: "ASR Request (input_audio)"
    AudioSrv-->>Backend: "Streamed Transcript"
    Backend->>ToolSrv: "completion(transcribed_text)"
    ToolSrv-->>Backend: "Tool Call: carWindows.set(id='fr', open=True)"
    Backend->>ConnMan: "send_rpc_request('carWindows.set', args)"
    ConnMan->>UI: "JSON-RPC Method Call"
    UI-->>ConnMan: "Result: Success"
    Backend->>AudioSrv: "TTS Request ('Opening front window')"
    AudioSrv-->>UI: "Audio Chunk Stream"
    UI->>User: "Audio Playback"
```

**Diagram: Voice Command Processing Flow**

**Sources:** [examples/audio-car-cockpit/server.py:107-194](), [examples/audio-car-cockpit/src/llamacpp_inference.py:151-207](), [examples/audio-car-cockpit/src/connection_manager.py:51-88]()

---

## Build and Deployment System

The application uses a `Makefile` build system to handle platform detection, dependency management via `uv`, and model downloads [examples/audio-car-cockpit/Makefile:1-164]().

### Platform Support

The build target logic inspects `uname -s` and `uname -m` to configure builds [examples/audio-car-cockpit/Makefile:77-98]().

| Platform | Architecture | Audio Server Target | llama-server Source |
|----------|-------------|---------------------|---------------------|
| macOS | `arm64` [examples/audio-car-cockpit/Makefile:88]() | Pre-built zip [examples/audio-car-cockpit/Makefile:150]() | Build from source [examples/audio-car-cockpit/Makefile:182]() |
| Ubuntu | `arm64` / `x64` [examples/audio-car-cockpit/Makefile:90-93]() | Pre-built zip [examples/audio-car-cockpit/Makefile:150]() | Build from source [examples/audio-car-cockpit/Makefile:182]() |
| Linux + ROCm | `x64` [examples/audio-car-cockpit/Makefile:92]() | PR #18641 build [examples/audio-car-cockpit/Makefile:118]() | Build with HIP [examples/audio-car-cockpit/Makefile:114]() |

**Sources:** [examples/audio-car-cockpit/Makefile:77-141](), [examples/audio-car-cockpit/README.md:16-24]()

### Build Configuration Logic

```mermaid
graph TD
    START["make audioserver serve"] --> DETECT_OS["Platform Detection uname"]
    DETECT_OS --> CHECK_ROCM{"HAS_ROCM defined?"}
    
    CHECK_ROCM -->|Yes| ROCM_PATH["Clone PR #18641<br/>CMAKE_ARGS -DGGML_HIP=ON"]
    CHECK_ROCM -->|No| CPU_PATH["Clone main branch<br/>Download runner zip"]
    
    ROCM_PATH --> BUILD_LLAMA["Build llama-server"]
    CPU_PATH --> DOWNLOAD_BINARY["Unzip runners/"]
    
    BUILD_LLAMA --> DOWNLOAD_MODELS["make LFM2.5-Audio-1.5B-GGUF LFM2-1.2B-Tool-GGUF"]
    DOWNLOAD_BINARY --> DOWNLOAD_MODELS
    
    DOWNLOAD_MODELS --> START_AUDIO["make audioserver"]
    DOWNLOAD_MODELS --> START_FASTAPI["make serve"]
```

**Diagram: Build System Decision Tree**

**Sources:** [examples/audio-car-cockpit/Makefile:100-164]()

---

## Tool Calling Runtime

The `ToolCallingRuntime` class in `examples/audio-car-cockpit/src/llamacpp_inference.py` manages execution of tool calls using `LFM2-1.2B-Tool` [examples/audio-car-cockpit/src/llamacpp_inference.py:151-188]().

### ToolCallingRuntime Architecture

```mermaid
graph TB
    subgraph "ToolCallingRuntime Class"
        INIT["__post_init__() load functions.json"]
        TEMPLATE["_apply_template() /apply-template"]
        COMPLETION["completion() /completion"]
        PARSE["Parse Tool Call & Text"]
    end
    
    subgraph "llama-server API"
        APPLY["/apply-template"]
        COMP["/completion"]
    end
    
    subgraph "Data Sources"
        FUNCTIONS_JSON["functions.json"]
        SYSTEM_PROMPT["system_prompt with tool_list_start"]
    end
    
    INIT --> FUNCTIONS_JSON
    INIT --> SYSTEM_PROMPT
    TEMPLATE --> APPLY
    COMPLETION --> COMP
    COMPLETION --> PARSE
```

**Diagram: ToolCallingRuntime Component Structure**

**Sources:** [examples/audio-car-cockpit/src/llamacpp_inference.py:151-207]()

### Function Call Parsing

The system extracts tool calls from model text output using string splitters and Python's `ast` module (`function_to_args`) [examples/audio-car-cockpit/src/llamacpp_inference.py:26-54]().

**Sources:** [examples/audio-car-cockpit/src/llamacpp_inference.py:26-54](), [examples/audio-car-cockpit/src/llamacpp_inference.py:151-207]()

---

## Server Lifecycle Management

`spawn_embedding_runtime` spawns `llama-server` as a managed subprocess, polling the `/health` endpoint until readiness [examples/audio-car-cockpit/src/llamacpp_inference.py:57-124]().

### Spawn and Cleanup Process

```mermaid
stateDiagram-v2
    [*] --> FindPort: "spawn_embedding_runtime()"
    FindPort --> SpawnProcess: "subprocess.Popen(command)"
    SpawnProcess --> HealthCheck: "GET /health (300 tries, 0.5s sleep)"
    HealthCheck --> Ready: "Status 200 OK"
    Ready --> Running: "yield process"
    
    Running --> Terminate: "Context Exit"
    Terminate --> WaitGraceful: "process.wait(timeout=4)"
    WaitGraceful --> SendSIGTERM: "Timeout"
    SendSIGTERM --> Kill: "Timeout"
    Kill --> [*]
```

**Diagram: llama-server Lifecycle State Machine**

**Sources:** [examples/audio-car-cockpit/src/llamacpp_inference.py:57-148]()

---

## Communication Protocol

The application simulates a Controller Area Network (CAN) bus over WebSockets using `ConnectionManager` [examples/audio-car-cockpit/src/connection_manager.py:8-88]().

### Connection Management

| Method | Role | File Reference |
|--------|------|----------------|
| `connect()` | Accepts WebSocket and tracks active connections | [examples/audio-car-cockpit/src/connection_manager.py:14-16]() |
| `send_rpc_request()` | Dispatches JSON-RPC requests and awaits `asyncio.Future` | [examples/audio-car-cockpit/src/connection_manager.py:51-80]() |
| `handle_websocket_message()` | Routes incoming responses or broadcasts messages | [examples/audio-car-cockpit/src/connection_manager.py:25-41]() |

### Cockpit Subsystems

Tools defined in `functions.json` map directly to vehicle subsystems:
- `carWindows`: Window open/close/toggle [examples/audio-car-cockpit/functions.json:1]()
- `media`: Playback controls [examples/audio-car-cockpit/functions.json:1]()
- `climate`: Target temperature and fan speeds [examples/audio-car-cockpit/functions.json:1]()
- `navigation`: Destination routing [examples/audio-car-cockpit/functions.json:1]()
- `audio`: Voice selection [examples/audio-car-cockpit/functions.json:1]()

**Sources:** [examples/audio-car-cockpit/functions.json:1](), [examples/audio-car-cockpit/src/connection_manager.py:8-88]()

---

## Model Download and Caching

`hf_download.py` patches `socket.getaddrinfo` to force IPv4, avoiding WSL2 network stalls during `huggingface_hub` downloads [examples/audio-car-cockpit/hf_download.py:1-35]().

| Model | Target Directory | Purpose |
|-------|------------------|---------|
| `LFM2.5-Audio-1.5B-GGUF` | `./LFM2.5-Audio-1.5B-GGUF/` [examples/audio-car-cockpit/Makefile:64]() | Loaded by `llama-liquid-audio-server` |
| `LFM2-1.2B-Tool-GGUF` | `~/.cache/huggingface/hub/` [examples/audio-car-cockpit/Makefile:68]() | Loaded by `llama-server` via `-hf` flag [examples/audio-car-cockpit/src/llamacpp_inference.py:81]() |

**Sources:** [examples/audio-car-cockpit/hf_download.py:1-35](), [examples/audio-car-cockpit/Makefile:62-70]()

---

## Testing and Debugging

Integration testing routers allow automated verification of the cockpit backend.

| Endpoint | Purpose | File Reference |
|----------|---------|----------------|
| `/checklist/quick-check` | Tests basic window and climate operations | [examples/audio-car-cockpit/src/checklist.py:14-95]() |
| `/checklist/full-system` | Exercises all window, media, and climate tools | [examples/audio-car-cockpit/src/checklist.py:97-198]() |
| `/toolcall/single/{query}` | Tests single-turn tool generation | [examples/audio-car-cockpit/server.py:70-86]() |

**Sources:** [examples/audio-car-cockpit/src/checklist.py:14-198](), [examples/audio-car-cockpit/server.py:70-86]()

---

# Page: Korean-English Translation

# Korean-English Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lfm2-english-to-korean/.python-version](examples/lfm2-english-to-korean/.python-version)
- [examples/lfm2-english-to-korean/README.md](examples/lfm2-english-to-korean/README.md)
- [examples/lfm2-english-to-korean/linkedin_post.txt](examples/lfm2-english-to-korean/linkedin_post.txt)
- [examples/lfm2-english-to-korean/main.py](examples/lfm2-english-to-korean/main.py)
- [examples/lfm2-english-to-korean/pyproject.toml](examples/lfm2-english-to-korean/pyproject.toml)
- [examples/lfm2-english-to-korean/uv.lock](examples/lfm2-english-to-korean/uv.lock)
- [finetuning/notebooks/cpt_text_completion_with_unsloth.ipynb](finetuning/notebooks/cpt_text_completion_with_unsloth.ipynb)
- [finetuning/notebooks/cpt_translation_with_unsloth.ipynb](finetuning/notebooks/cpt_translation_with_unsloth.ipynb)
- [finetuning/notebooks/grpo_with_unsloth.ipynb](finetuning/notebooks/grpo_with_unsloth.ipynb)
- [finetuning/notebooks/sft_with_trl.ipynb](finetuning/notebooks/sft_with_trl.ipynb)
- [finetuning/notebooks/sft_with_unsloth.ipynb](finetuning/notebooks/sft_with_unsloth.ipynb)

</details>



## Purpose and Scope

This document describes the Korean-English translation example, a specialized bidirectional translation system built with a fine-tuned LFM2 1.2B model. This example demonstrates how domain-specific training can produce a 1.2B parameter model that outperforms generic 4B parameter models on translation tasks through a combination of supervised fine-tuning and reinforcement learning.

For general fine-tuning techniques and training approaches, see [Fine-Tuning Guide](). For other specialized applications, see [Example Applications]().

Sources: [examples/lfm2-english-to-korean/README.md:1-116]()

---

## Overview

The Korean-English translation system provides efficient bidirectional translation between Korean and English with automatic language detection. The system achieves CHrF++ 34.61 / BLEU 13.21 on the Flores-200 benchmark, outperforming Google's Gemma-3 4B (CHrF++ 32.83) and Alibaba's Qwen3 4B (CHrF++ 25.62) despite being 3x smaller.

### Key Features

| Feature | Implementation |
|---------|----------------|
| Automatic Language Detection | Regex pattern matching for Hangul characters |
| Translation Quality | CHrF++ 34.61 / BLEU 13.21 (Flores-200) |
| Model Size | 1.2B parameters |
| Training Approach | SFT (280K samples) + GRPO RL (10K samples) |
| Inference Optimization | Merged adapters for reduced overhead |
| Interface | CLI via `fire` framework |

Sources: [examples/lfm2-english-to-korean/README.md:5-16](), [examples/lfm2-english-to-korean/README.md:83-93]()

---

## Translation Pipeline Architecture

### End-to-End Flow

Title: "Translation Pipeline Flow"
```mermaid
graph TB
    INPUT["UserInputText"]
    DETECT["detect_language()<br/>Regex Pattern Matching"]
    DECISION{"Korean<br/>Detected?"}
    
    DIRECTION_KO["Direction: korean_to_english<br/>System: 'Translate to English'"]
    DIRECTION_EN["Direction: english_to_korean<br/>System: 'Translate to Korean'"]
    
    TOKENIZER["AutoTokenizer.from_pretrained()<br/>apply_chat_template()"]
    
    MODEL_LOAD["Base: AutoModelForCausalLM<br/>Adapter: PeftModel"]
    MERGE["model.merge_and_unload()<br/>Inference optimization"]
    
    GENERATE["model.generate()<br/>max_new_tokens, temperature<br/>min_p, repetition_penalty"]
    
    STREAMER["TextStreamer<br/>skip_prompt=True<br/>skip_special_tokens=True"]
    
    OUTPUT["Translated Text<br/>Streaming output"]
    
    INPUT --> DETECT
    DETECT --> DECISION
    DECISION -->|"Contains \\uac00-\\ud7af"| DIRECTION_KO
    DECISION -->|"No Korean"| DIRECTION_EN
    
    DIRECTION_KO --> TOKENIZER
    DIRECTION_EN --> TOKENIZER
    
    MODEL_LOAD --> MERGE
    MERGE --> GENERATE
    
    TOKENIZER --> GENERATE
    GENERATE --> STREAMER
    STREAMER --> OUTPUT
```

Sources: [examples/lfm2-english-to-korean/main.py:1-88]()

---

## Language Detection Mechanism

The system uses regex-based pattern matching to automatically detect the input language and select the appropriate translation direction.

### Detection Logic

Title: "Language Detection Flow"
```mermaid
graph LR
    TEXT["Input Text"]
    PATTERN["korean_pattern<br/>[\\uac00-\\ud7af\\u1100-\\u11ff\\u3130-\\u318f]"]
    SEARCH["pattern.search(text)"]
    RESULT{"Match<br/>Found?"}
    
    KO_TO_EN["Return:<br/>'korean_to_english'"]
    EN_TO_KO["Return:<br/>'english_to_korean'"]
    
    TEXT --> PATTERN
    PATTERN --> SEARCH
    SEARCH --> RESULT
    RESULT -->|Yes| KO_TO_EN
    RESULT -->|No| EN_TO_KO
```

The `detect_language()` function at [examples/lfm2-english-to-korean/main.py:5-16]() uses three Unicode ranges to identify Korean text:
- `\uac00-\ud7af`: Hangul syllables (complete Korean characters)
- `\u1100-\u11ff`: Hangul Jamo (consonants and vowels)
- `\u3130-\u318f`: Hangul compatibility Jamo

Sources: [examples/lfm2-english-to-korean/main.py:5-16]()

---

## Two-Stage Training Architecture

The model achieves superior performance through a progressive training approach combining supervised fine-tuning with reinforcement learning.

### Training Pipeline

Title: "Two-Stage Training Pipeline"
```mermaid
graph TB
    subgraph "Stage1: SupervisedFineTuning"
        BASE["LFM2 1.2B Base Model<br/>Foundation capabilities"]
        SFT_DATA["280K Parallel Samples<br/>High-quality Korean-English pairs"]
        SFT_TRAIN["Full Fine-tuning<br/>Supervised learning"]
        SFT_MODEL["gyung/lfm2-1.2b-koen-mt-v6.4-merged<br/>SFT checkpoint"]
        
        BASE --> SFT_TRAIN
        SFT_DATA --> SFT_TRAIN
        SFT_TRAIN --> SFT_MODEL
    end
    
    subgraph "Stage2: ReinforcementLearning"
        GRPO_DATA["10K Additional Samples<br/>RL training set"]
        GRPO_TRAIN["GRPO Training<br/>LoRA adapter<br/>Policy optimization"]
        ADAPTER["gyung/lfm2-1.2b-koen-mt-v8-rl-10k-adapter<br/>LoRA weights"]
        
        SFT_MODEL --> GRPO_TRAIN
        GRPO_DATA --> GRPO_TRAIN
        GRPO_TRAIN --> ADAPTER
    end
    
    subgraph "InferencePath"
        LOAD_BASE["Load SFT model<br/>AutoModelForCausalLM"]
        LOAD_ADAPTER["Load LoRA adapter<br/>PeftModel.from_pretrained()"]
        MERGE["Merge and unload<br/>model.merge_and_unload()"]
        FINAL["Final model<br/>Optimized for inference"]
        
        SFT_MODEL --> LOAD_BASE
        ADAPTER --> LOAD_ADAPTER
        LOAD_BASE --> LOAD_ADAPTER
        LOAD_ADAPTER --> MERGE
        MERGE --> FINAL
    end
```

**Performance Gains**:
- **SFT Stage**: Established the foundation with 280K high-quality parallel datasets [examples/lfm2-english-to-korean/README.md:40-40](). This stage pulled CHrF++ scores up by 4.3 points over baseline [examples/lfm2-english-to-korean/linkedin_post.txt:30-30]().
- **RL Stage**: Used GRPO (Generative Reinforcement Policy Optimization) with 10K additional samples to refine the LoRA adapter [examples/lfm2-english-to-korean/README.md:41-41](). This yielded an additional 1.5 point gain [examples/lfm2-english-to-korean/linkedin_post.txt:33-33]().

Sources: [examples/lfm2-english-to-korean/README.md:36-49](), [examples/lfm2-english-to-korean/linkedin_post.txt:25-34]()

---

## Model Components and Loading

### Component Specifications

| Component | Identifier | Type | Purpose |
|-----------|-----------|------|---------|
| Base Model | `gyung/lfm2-1.2b-koen-mt-v6.4-merged` | Full checkpoint | SFT-trained translation model |
| Adapter | `gyung/lfm2-1.2b-koen-mt-v8-rl-10k-adapter` | LoRA weights | GRPO-optimized refinements |

### Model Loading Process

The implementation at [examples/lfm2-english-to-korean/main.py:36-54]() follows a three-step loading sequence:

1. **Base Model Loading**: `AutoModelForCausalLM.from_pretrained` loads the SFT-merged model with `device_map="auto"` and `torch_dtype="auto"` [examples/lfm2-english-to-korean/main.py:39-43]().
2. **Adapter Application**: `PeftModel.from_pretrained` attaches the RL-trained LoRA adapter to the base model [examples/lfm2-english-to-korean/main.py:52-52]().
3. **Adapter Merging**: `model.merge_and_unload()` merges the LoRA weights into the base model to improve inference speed [examples/lfm2-english-to-korean/main.py:53-53]().

Sources: [examples/lfm2-english-to-korean/main.py:36-54]()

---

## Text Generation and Streaming

### Generation Configuration

The generation process uses a chat template with role-based messages to guide translation behavior.

#### Message Structure

Title: "Chat Template Routing"
```mermaid
graph LR
    DETECT["LanguageDetection"]
    SYSTEM{"SystemMessage"}
    
    MSG_KO["System: 'Translate to English'<br/>User: [Korean text]"]
    MSG_EN["System: 'Translate to Korean'<br/>User: [English text]"]
    
    TEMPLATE["tokenizer.apply_chat_template()<br/>add_generation_prompt=True"]
    
    DETECT --> SYSTEM
    SYSTEM -->|korean_to_english| MSG_KO
    SYSTEM -->|english_to_korean| MSG_EN
    
    MSG_KO --> TEMPLATE
    MSG_EN --> TEMPLATE
```

Sources: [examples/lfm2-english-to-korean/main.py:58-71]()

### Generation Parameters

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `max_new_tokens` | 256 | Maximum translation length |
| `temperature` | 0.3 | Low randomness for accuracy |
| `min_p` | 0.15 | Minimum probability threshold |
| `repetition_penalty` | 1.05 | Reduce repetitive translations |
| `do_sample` | True | Enable sampling-based generation |

The `TextStreamer` at [examples/lfm2-english-to-korean/main.py:73]() provides real-time output during generation with `skip_prompt=True` and `skip_special_tokens=True` to display only the translated text.

Sources: [examples/lfm2-english-to-korean/main.py:73-84](), [examples/lfm2-english-to-korean/README.md:52-64]()

---

## CLI Interface

### Command Structure

The CLI uses the `fire` framework for argument parsing at [examples/lfm2-english-to-korean/main.py:88]().

```bash
uv run python main.py --text TEXT [OPTIONS]
```

### Available Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--text` | str | (required) | Text to translate |
| `--model-name` | str | `gyung/lfm2-1.2b-koen-mt-v6.4-merged` | HuggingFace base model ID |
| `--adapter-name` | str | `gyung/lfm2-1.2b-koen-mt-v8-rl-10k-adapter` | HuggingFace adapter ID |
| `--max-new-tokens` | int | 256 | Maximum output length |
| `--temperature` | float | 0.3 | Sampling temperature |
| `--min-p` | float | 0.15 | Min probability threshold |
| `--repetition-penalty` | float | 1.05 | Penalty for repetition |

Sources: [examples/lfm2-english-to-korean/README.md:51-81](), [examples/lfm2-english-to-korean/main.py:19-27]()

---

## Performance Benchmarks

### Flores-200 Results

Evaluation on 1,012 test samples demonstrates that specialized training outperforms model size:

| Model | Parameters | CHrF++ | BLEU |
|-------|------------|--------|------|
| **LFM2-KoEn-v8-rl** | **1.2B** | **34.61** | **13.21** |
| Gemma-3-4B | 4B | 32.83 | 11.36 |
| Qwen3-4B | 4B | 25.62 | 7.46 |

### Performance Analysis

Title: "Model Performance Analysis"
```mermaid
graph TB
    subgraph "ModelComparison"
        LFM2["LFM2-KoEn-v8-rl<br/>1.2B params<br/>CHrF++ 34.61"]
        GEMMA["Gemma-3-4B<br/>4B params<br/>CHrF++ 32.83"]
        QWEN["Qwen3-4B<br/>4B params<br/>CHrF++ 25.62"]
    end
    
    subgraph "KeyInsights"
        SPEC["Domain Specialization<br/>280K SFT + 10K GRPO"]
        SIZE["Parameter Count<br/>1.2B vs 4B"]
        RESULT["CHrF++ Advantage<br/>+1.78 vs Gemma<br/>+8.99 vs Qwen"]
    end
    
    LFM2 --> RESULT
    GEMMA --> RESULT
    QWEN --> RESULT
    
    SPEC --> LFM2
    SIZE -.->|"Less important"| RESULT
```

**Key Findings**:
- **vs Gemma-3 4B**: +1.78 CHrF++ points with 3.3x fewer parameters [examples/lfm2-english-to-korean/README.md:89-90]().
- **vs Qwen3 4B**: +8.99 CHrF++ points, demonstrating significant quality gap [examples/lfm2-english-to-korean/README.md:89-91]().
- **Training strategy** matters more than raw parameter count for specialized tasks [examples/lfm2-english-to-korean/README.md:93-93]().

Sources: [examples/lfm2-english-to-korean/README.md:83-93]()

---

## Dependencies

### Package Requirements

The project uses minimal dependencies managed through `pyproject.toml` [examples/lfm2-english-to-korean/pyproject.toml:1-11]():

| Package | Version | Purpose |
|---------|---------|---------|
| `fire` | >=0.7.1 | CLI argument parsing |
| `peft` | >=0.18.0 | LoRA adapter loading and merging |
| `transformers` | >=4.57.3 | Model and tokenizer loading |

Additional runtime dependencies like `accelerate`, `torch`, and `safetensors` are managed in the `uv.lock` file [examples/lfm2-english-to-korean/uv.lock:5-18]().

Sources: [examples/lfm2-english-to-korean/pyproject.toml:1-11](), [examples/lfm2-english-to-korean/uv.lock:1-18]()

---

## Future Improvements

The README outlines several optimization opportunities for enhanced performance:

### Speed Optimization

| Technique | Benefit | Implementation |
|-----------|---------|----------------|
| Quantization | Reduced memory, faster inference | GGUF, AWQ, GPTQ formats |
| llama.cpp integration | CPU-optimized inference | Convert to GGUF format |
| Streaming inference | Real-time translation | Token-by-token generation |
| Batch processing | Large document efficiency | Multi-sample batching |

### Training Enhancements

- **Extended dataset**: Increasing training data to 200K SFT and 25K RL samples [examples/lfm2-english-to-korean/README.md:103-103]().
- **Full Parameter RL**: Moving from LoRA adapters to full parameter training [examples/lfm2-english-to-korean/README.md:101-101]().
- **Length Normalization**: Removing length normalization in GRPO based on recent findings to improve mathematical simplicity and performance [examples/lfm2-english-to-korean/linkedin_post.txt:39-39]().

Sources: [examples/lfm2-english-to-korean/README.md:95-112](), [examples/lfm2-english-to-korean/linkedin_post.txt:35-40]()

---

## Project Context

This translation system was developed by [Kiwoong Yeom](https://www.linkedin.com/in/kiwoong-yeom/) with support from [Maxime Labone](https://www.linkedin.com/in/maxime-labonne/) [examples/lfm2-english-to-korean/README.md:15-15](). The work demonstrates that efficient domain-specific fine-tuning can produce compact models that outperform much larger general-purpose models.

Sources: [examples/lfm2-english-to-korean/README.md:15-16]()

---

# Page: Voice Chat

# Voice Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/voice-chat/Makefile](examples/voice-chat/Makefile)
- [examples/voice-chat/README.md](examples/voice-chat/README.md)
- [examples/voice-chat/src/voice_chat/audio_recorder.py](examples/voice-chat/src/voice_chat/audio_recorder.py)
- [examples/voice-chat/src/voice_chat/client.py](examples/voice-chat/src/voice_chat/client.py)

</details>



The Voice Chat application demonstrates a fully conversational loop using the **LFM2-Audio-1.5B** model. It enables users to record spoken queries, process them using serverless GPU infrastructure via Modal, and receive generated audio responses that are played back locally. This example bridges the gap between local audio I/O and cloud-based LFM inference, providing a template for low-latency voice-to-voice interaction.

Sources: [examples/voice-chat/README.md:1-23](), [examples/voice-chat/src/voice_chat/client.py:1-111]()

## Overview and Purpose

The primary goal of this application is to showcase the interleaved text-and-audio capabilities of the `liquid-audio` library [examples/voice-chat/README.md:28-28](). While the model can run locally, this implementation uses **Modal** to provide access to NVIDIA GPUs required for CUDA-accelerated inference [examples/voice-chat/README.md:5-5]().

The workflow consists of five stages:
1. **Local Recording**: Capturing microphone input with real-time silence detection [examples/voice-chat/src/voice_chat/client.py:47-51]().
2. **Cloud Upload**: Storing the recording in a Modal Volume for persistent access [examples/voice-chat/src/voice_chat/client.py:88-88]().
3. **Remote Inference**: Executing the LFM2-Audio-1.5B model on a remote GPU worker via `get_model_response` [examples/voice-chat/src/voice_chat/client.py:93-93]().
4. **Result Retrieval**: Downloading the generated `.wav` response from the session directory [examples/voice-chat/src/voice_chat/client.py:99-99]().
5. **Local Playback**: Playing the audio back to the user using `AudioPlayer` [examples/voice-chat/src/voice_chat/client.py:105-105]().

Sources: [examples/voice-chat/README.md:1-23](), [examples/voice-chat/src/voice_chat/client.py:1-111]()

## System Architecture

The application is split into a local client that handles hardware interactions (mic/speakers) and a remote server that hosts the model.

### Data Flow and Logic

The following diagram illustrates the interaction between the local `AudioRecorder`, the Modal infrastructure, and the inference logic.

**Voice Chat Sequence Diagram**
```mermaid
sequenceDiagram
    participant U as "User"
    participant C as "AudioRecorder"
    participant FM as "AudioFileManager"
    participant M as "Modal (Remote)"
    participant L as "LFM2AudioModel"

    U->>C: "Speak into Mic"
    C->>C: "_is_silent() check"
    Note over C: "Stops after 2s silence"
    C->>FM: "save_to_file()"
    FM->>M: "upload() to Volume"
    C->>M: "get_model_response.remote(session_id)"
    M->>L: "Generate Interleaved Audio"
    L-->>M: "answer1.wav"
    M-->>FM: "download()"
    FM->>U: "AudioPlayer.play()"
```
Sources: [examples/voice-chat/src/voice_chat/client.py:73-107](), [examples/voice-chat/src/voice_chat/audio_recorder.py:108-128](), [examples/voice-chat/src/voice_chat/client.py:79-82]()

## Key Components

### 1. Audio Recording and Silence Detection
The `AudioRecorder` class manages the `pyaudio.PyAudio` stream [examples/voice-chat/src/voice_chat/audio_recorder.py:37-38](). It uses a dedicated `recording_thread` to prevent blocking the main execution loop [examples/voice-chat/src/voice_chat/audio_recorder.py:98-99]().

* **Silence Detection**: The `_is_silent` method calculates the Root Mean Square (RMS) energy of audio chunks [examples/voice-chat/src/voice_chat/audio_recorder.py:125-125](). If the energy falls below `silence_threshold` for a duration exceeding the silence limit, the recording stops automatically [examples/voice-chat/src/voice_chat/audio_recorder.py:78-80]().
* **Visual Feedback**: A `_rich_audio_bar_callback` provides real-time terminal visualization using the `rich` library, showing energy levels and speaking status [examples/voice-chat/src/voice_chat/audio_recorder.py:129-183]().

Sources: [examples/voice-chat/src/voice_chat/audio_recorder.py:11-191]()

### 2. Modal Infrastructure
The application leverages Modal for serverless GPU execution.
* **Volumes**: A Modal Volume (`voice-chat-example-volume`) is used to transfer audio files between the local machine and the remote GPU worker [examples/voice-chat/src/voice_chat/client.py:22-22]().
* **Entrypoints**: The `@app.local_entrypoint()` in `client.py` orchestrates the session, generating a unique `session_id` and calling the remote `get_model_response` function [examples/voice-chat/src/voice_chat/client.py:72-93]().

Sources: [examples/voice-chat/src/voice_chat/client.py:20-110]()

### 3. Model Inference (LFM2-Audio)
The remote function utilizes the `liquid-audio` library to load `LFM2AudioModel` [examples/voice-chat/src/voice_chat/client.py:6-6](). It processes the uploaded audio and generates a response that is saved back to the shared volume as `answer1.wav` [examples/voice-chat/src/voice_chat/client.py:93-99]().

Sources: [examples/voice-chat/src/voice_chat/client.py:1-111]()

## Implementation Detail: Audio Processing Loop

The relationship between the recording hardware and the data processing logic is detailed below, bridging natural language spaces to code entities.

**Hardware-to-Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Hardware)"
        MIC["Microphone"]
        SPK["Speakers"]
    end

    subgraph "Code Entity Space"
        REC["AudioRecorder"]
        STR["pyaudio.Stream"]
        BUF["frames (List)"]
        PLAY["AudioPlayer"]
        AFM["AudioFileManager"]
    end

    MIC --> STR
    STR --> REC
    REC -- "chunk processing" --> BUF
    BUF -- "save_to_file()" --> WAV["user_recording.wav"]
    
    subgraph "Remote Code Space (Modal)"
        VOL["Modal Volume"]
        LFM["LFM2AudioModel"]
    end

    WAV -- "AFM.upload()" --> VOL
    VOL --> LFM
    LFM -- "Generation" --> ANS["answer1.wav"]
    ANS -- "AFM.download()" --> PLAY
    PLAY --> SPK
```

| Function / Method | File Path | Role |
| :--- | :--- | :--- |
| `AudioRecorder.start_recording` | [examples/voice-chat/src/voice_chat/audio_recorder.py:51-57]() | Initializes PyAudio stream and starts the background thread. |
| `AudioRecorder._is_silent` | [examples/voice-chat/src/voice_chat/audio_recorder.py:108-128]() | Logic for detecting silence based on RMS energy. |
| `local_entrypoint` | [examples/voice-chat/src/voice_chat/client.py:72-107]() | Main orchestrator for the local-to-cloud-to-local loop. |
| `record` | [examples/voice-chat/src/voice_chat/client.py:33-70]() | Helper function that configures the recorder with specific thresholds. |

Sources: [examples/voice-chat/src/voice_chat/client.py:33-107](), [examples/voice-chat/src/voice_chat/audio_recorder.py:51-128]()

## Deployment and Execution

The application requires two steps for execution:
1. **Server Deployment**: The model server must be deployed to Modal to establish the remote endpoint [examples/voice-chat/Makefile:5-5]().
2. **Client Execution**: The local client is run via Modal's CLI, which handles the local entrypoint and remote function invocation [examples/voice-chat/Makefile:2-2]().

```bash
# Deploy the LFM2-Audio server
uv run modal deploy -m src.voice_chat.server

# Run the voice chat client
uv run modal run -m src.voice_chat.client
```

Sources: [examples/voice-chat/README.md:53-69](), [examples/voice-chat/Makefile:1-5]()

---

# Page: Document Classification Service

# Document Classification Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lfm-encoder-classification/.gitignore](examples/lfm-encoder-classification/.gitignore)
- [examples/lfm-encoder-classification/.python-version](examples/lfm-encoder-classification/.python-version)
- [examples/lfm-encoder-classification/Makefile](examples/lfm-encoder-classification/Makefile)
- [examples/lfm-encoder-classification/README.md](examples/lfm-encoder-classification/README.md)
- [examples/lfm-encoder-classification/config.ecthr-a.yaml](examples/lfm-encoder-classification/config.ecthr-a.yaml)
- [examples/lfm-encoder-classification/config.yaml](examples/lfm-encoder-classification/config.yaml)
- [examples/lfm-encoder-classification/predict.py](examples/lfm-encoder-classification/predict.py)
- [examples/lfm-encoder-classification/pyproject.toml](examples/lfm-encoder-classification/pyproject.toml)
- [examples/lfm-encoder-classification/sample_data/test.jsonl](examples/lfm-encoder-classification/sample_data/test.jsonl)
- [examples/lfm-encoder-classification/train.py](examples/lfm-encoder-classification/train.py)
- [examples/lfm-encoder-classification/uv.lock](examples/lfm-encoder-classification/uv.lock)

</details>



## Purpose and Scope

This page provides a complete technical guide to the `lfm-encoder-classification` example application located in `examples/lfm-encoder-classification/`. It demonstrates how to fine-tune the bidirectional LFM2.5 Encoder family (`LiquidAI/LFM2.5-Encoder-230M` and `LiquidAI/LFM2.5-Encoder-350M`) for long-document multi-label classification tasks. 

This guide covers environment initialization via `uv`, Makefile task execution, data formatting using JSONL and Hugging Face datasets (`coastalcph/lex_glue`), configuration via YAML (`config.yaml` and `config.ecthr-a.yaml`), training mechanics with validation-based threshold tuning (`train.py`), and single-document inference (`predict.py`).

---

## 1. Architecture and Pipeline Overview

The service repurposes the pretrained LFM2.5 bidirectional encoder backbone by bypassing its masked language modeling head, applying mean pooling over contextual token representations, and routing through a linear classification head to output per-label logits in a single forward pass.

### Training and Model Architecture Mapping

```mermaid
flowchart LR
    subgraph Natural_Language_Space["Natural Language Space"]
        Doc["Raw Document Text"]
        Labels["Multi-label Categories"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        Config["load_config()"] --> Splits["load_splits()"]
        Splits --> Tokenizer["AutoTokenizer.from_pretrained()"]
        Tokenizer --> Model["DocumentClassifier"]
        Model --> Backbone["Pretrained LFM2.5 Backbone"]
        Backbone --> Pooling["Mean Pooling Layer"]
        Pooling --> LinHead["Linear Classification Head"]
        LinHead --> Metrics["compute_metrics() & Threshold Tuning"]
    end

    Doc --> Config
    Labels --> Config
```

*Sources: [examples/lfm-encoder-classification/README.md:25-36](), [examples/lfm-encoder-classification/train.py:51-182]()*

---

## 2. Makefile Automation and Environment Setup

The example provides a `Makefile` to streamline common developer workflows including training, single-document prediction, linting, and formatting.

### Makefile Targets

| Target | Command | Description |
| :--- | :--- | :--- |
| `train` | `uv run train.py --config $(CONFIG)` | Fine-tunes the encoder using the specified YAML config. |
| `predict` | `uv run predict.py --config $(CONFIG) --text "$(TEXT)"` | Runs single-document inference using the saved checkpoint. |
| `lint` | `uv run ruff check .` | Runs Ruff linter over the codebase. |
| `format` | `uv run ruff format .` | Formats Python files using Ruff. |

*Sources: [examples/lfm-encoder-classification/Makefile:1-16]()*

### Dependency Management

The project uses `uv` for lightning-fast dependency resolution and environment management, pinned via `pyproject.toml`:

```toml
[project]
name = "lfm-encoder-classification"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = [
    "accelerate>=1.2,<2",
    "datasets>=3.2,<5",
    "huggingface-hub>=0.27,<2",
    "numpy>=1.26,<3",
    "pyyaml>=6.0,<7",
    "scikit-learn>=1.6,<2",
    "torch>=2.5,<3",
    "transformers>=5,<6",
]
```

*Sources: [examples/lfm-encoder-classification/pyproject.toml:1-16](), [examples/lfm-encoder-classification/README.md:45-52]*

---

## 3. Data Formats and Dataset Sources

The pipeline supports local JSONL files and Hugging Face datasets. 

### Local JSONL Format

Each line in the JSONL file contains a document text (or a list of paragraph strings) and an array of associated string labels:

```json
{"text": "I am contacting support about this issue: Someone changed my account details...", "labels": ["account", "billing"]}
```

*Sources: [examples/lfm-encoder-classification/README.md:67-75](), [examples/lfm-encoder-classification/sample_data/test.jsonl:1-5]*

### Configuration Profiles

Two primary configuration profiles are provided:
1. `config.yaml`: Uses synthetic support-ticket JSONL data under `sample_data/` with the `LiquidAI/LFM2.5-Encoder-350M` model, `max_length: 512`, and `fp32` precision.
2. `config.ecthr-a.yaml`: Uses the Hugging Face dataset `coastalcph/lex_glue` (`ecthr_a`), leveraging an 8,192-token context length, `bf16` precision, gradient checkpointing, and gradient accumulation.

```yaml
model:
  id: LiquidAI/LFM2.5-Encoder-350M

dataset:
  source:
    type: json
    data_files:
      train: sample_data/train.jsonl
      validation: sample_data/validation.jsonl
      test: sample_data/test.jsonl
  text_column: text
  labels_column: labels
  labels:
    - account
    - billing
    - shipping
    - technical

training:
  output_dir: local/classifier
  max_length: 512
  epochs: 3
  learning_rate: 2.0e-5
  precision: fp32
```

*Sources: [examples/lfm-encoder-classification/config.yaml:1-31](), [examples/lfm-encoder-classification/config.ecthr-a.yaml:1-36]*

---

## 4. Training and Threshold Tuning Implementation

The training script `train.py` handles configuration validation, dataset splitting, multi-hot encoding, and threshold optimization.

### Key Data Processing Functions

* `load_config(path)`: Validates configuration existence, required sections (`model`, `dataset`, `training`), and label uniqueness.
* `load_splits(config)`: Loads either JSON-backed files or Hugging Face hub datasets, enforcing presence of `train`, `validation`, and `test` splits.
* `multi_hot(values, labels, source_label_names)`: Maps string labels or integer IDs (backed by `ClassLabel` metadata) into a binary multi-hot floating-point target vector.

```python
def multi_hot(
    values: Any,
    labels: tuple[str, ...],
    source_label_names: Sequence[str] | None = None,
) -> list[float]:
    ...
    selected = set(normalized)
    return [float(label in selected) for label in labels]
```

*Sources: [examples/lfm-encoder-classification/train.py:51-138]()*

---

## 5. Single-Document Inference (`predict.py`)

Single-document classification is handled via `predict.py`, which loads the fine-tuned checkpoint, reads run metadata and optimized decision thresholds, executes tokenization, and computes sigmoid probabilities.

### Inference Pipeline Mapping

```mermaid
flowchart TD
    subgraph Natural_Language_Space["Natural Language Space"]
        CLIInput["--text string or --file path"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        Args["parse_args()"] --> ConfigLoad["load_config()"]
        ConfigLoad --> Meta["Read run_metadata.json & thresholds.json"]
        Meta --> Tok["AutoTokenizer.from_pretrained()"]
        Meta --> Mod["DocumentClassifier.load_checkpoint()"]
        Tok --> Tensorize["tokenizer(text, return_tensors='pt')"]
        Mod --> Forward["model(**inputs)"]
        Tensorize --> Forward
        Forward --> Sigmoid["torch.sigmoid(logits)"]
        Sigmoid --> Thresholding["Filter by per-label thresholds"]
        Thresholding --> Output["Print JSON Output"]
    end

    CLIInput --> Args
```

*Sources: [examples/lfm-encoder-classification/predict.py:15-69]()*

### Execution Example

To classify a custom text string using the trained model:

```bash
uv run predict.py --config config.yaml --text "I was charged twice for express delivery, and my package has not shipped."
```

The script evaluates the input tensor against the model, applies the tuned decision thresholds from `thresholds.json`, and outputs a formatted JSON result containing predicted labels and per-label probabilities.

*Sources: [examples/lfm-encoder-classification/Makefile:9-10](), [examples/lfm-encoder-classification/predict.py:54-65]*

---

# Page: Architectural Patterns

# Architectural Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/audio-transcription-cli/README.md](examples/audio-transcription-cli/README.md)
- [examples/audio-transcription-cli/examples.sh](examples/audio-transcription-cli/examples.sh)
- [examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py](examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/config.py](examples/audio-transcription-cli/src/audio_transcription_cli/config.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py](examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py)
- [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb](finetuning/notebooks/grpo_with_trl_ifstruct.ipynb)

</details>



This page catalogs reusable architectural patterns demonstrated across the Liquid AI Cookbook repository. Each pattern addresses a specific system design concern: client privacy via local-first execution [examples/audio-transcription-cli/README.md:73-75](), multi-step reasoning through agentic loops [README.md:39](), cross-modal unification [README.md:37-40](), standardized tool integration via Model Context Protocol (MCP) [README.md:41](), computational efficiency via dual-model roles [README.md:41](), responsive interfaces through real-time token streaming [README.md:61-62](), and strict safety/routing guarantees via classifier-guided deterministic control [README.md:84]().

Because this is a parent page, it provides a high-level overview of each pattern. For deep technical details, refer to the respective child pages: [Local-First Inference](#7.1), [Agentic Workflows](#7.2), [Multi-Modal Processing](#7.3), [Model Context Protocol (MCP)](#7.4), [Dual-Model Orchestration](#7.5), [Streaming Generation](#7.6), and [Classifier-Guided Deterministic Control](#7.7).

---

## 7.1 Local-First Inference

The local-first inference pattern ensures absolute user privacy, zero cloud API costs, and full offline functionality by running open-weight Liquid Foundation Models (LFMs) directly on user hardware (laptops, desktops, mobile devices, and browsers) [README.md:17](). By utilizing lightweight inference runtimes such as `llama.cpp` [examples/audio-transcription-cli/README.md:94](), ONNX Runtime Web [README.md:48](), and the LEAP Edge SDK [README.md:61](), applications process sensitive user inputs without transmitting data to external servers [examples/audio-transcription-cli/README.md:73-75]().

For comprehensive architectural design, quantization strategies, and hardware acceleration guides, see [Local-First Inference](#7.1).

### Diagram: Natural Language Space to Code Entity Space (Local Inference Pipeline)

Title: Local Inference Pipeline Architecture

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        AudioInput["User Audio Recording (.wav/.mp3)"]
        TranscribedText["Raw Speech Transcript"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        ConfigEntity["Config<br/>examples/audio-transcription-cli/src/audio_transcription_cli/config.py:10"]
        DownloaderEntity["ModelDownloader<br/>examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15"]
        WrapperEntity["LFM2AudioWrapper<br/>examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:12"]
        BinaryExec["llama-liquid-audio-cli<br/>examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:22"]
    end
    
    AudioInput --> ConfigEntity
    ConfigEntity --> DownloaderEntity
    DownloaderEntity --> BinaryExec
    WrapperEntity --> BinaryExec
    BinaryExec --> TranscribedText
```

Sources: [examples/audio-transcription-cli/src/audio_transcription_cli/config.py:10-11](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-22](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:12-13]()

---

## 7.2 Agentic Workflows

Agentic workflows implement iterative multi-step reasoning loops where small language models evaluate user requests, invoke structured tools, ingest tool outputs, and refine their responses until the objective is satisfied [README.md:39](). Small models (`LFM2-350M`, `LFM2.5-1.2B-Thinking`) leverage precise prompt engineering, section tags (`<datetime>`, `<rules>`), and constraint compression to maintain stable trajectories during complex tool execution cycles [README.md:39]().

For detailed flowcharts, state management mechanics, and agent prompt design, see [Agentic Workflows](#7.2).

### Diagram: Natural Language Space to Code Entity Space (Agentic Execution Loop)

Title: Agentic Execution Loop Architecture

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserPrompt["User Query with Tool Intent"]
        FinalAnswer["Synthesized Final Response"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        TranscribeMod["transcribe.py<br/>main() / cli()"]
        WrapperMod["LFM2AudioWrapper<br/>transcribe_audio_file()"]
        SubprocessRun["subprocess.run()<br/>model execution"]
    end
    
    UserPrompt --> TranscribeMod
    TranscribeMod --> WrapperMod
    WrapperMod --> SubprocessRun
    SubprocessRun --> FinalAnswer
```

Sources: [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py:14-22](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:33-45]()

---

## 7.3 Multi-Modal Processing

Multi-modal processing patterns unify vision, audio, and text modalities within cohesive application runtimes [README.md:37-40](). Examples like the audio transcription CLI [examples/audio-transcription-cli/README.md:7](), live video captioning [README.md:54](), and the audio car cockpit [README.md:40]() demonstrate how multimodal projectors (`mmproj`), audio vocoders, and speaker tokenizers interface with GGUF runtimes to process non-text inputs efficiently on edge hardware [examples/audio-transcription-cli/README.md:101-105]().

For detailed data pipeline specifications and multi-modal tensor handling, see [Multi-Modal Processing](#7.3).

Sources: [README.md:37-40](), [examples/audio-transcription-cli/README.md:101-105]()

---

## 7.4 Model Context Protocol (MCP)

The Model Context Protocol (MCP) establishes a standardized client-server interface for exposing external tool ecosystems, file system operations, and databases to LFM agents [README.md:41](). By decoupling tool servers (implemented in TypeScript or Python) from the core agent runner via JSON-RPC stdio transports, applications can dynamically discover, curate, and execute dozens of specialized tools safely.

For server specification details and tool surface curation, see [Model Context Protocol (MCP)](#7.4).

Sources: [README.md:41]()

---

## 7.5 Dual-Model Orchestration

Dual-model orchestration solves the accuracy and context bottleneck in complex environments by deploying specialized model tiers: a large, high-capacity model (e.g., `LFM2-24B-A2B`) handles high-level task planning and response synthesis, while a fine-tuned router model (e.g., `LFM2.5-1.2B-Router-FT`) handles fast, precise tool selection [README.md:41](). This separation of concerns preserves context efficiency and maximizes execution accuracy.

For benchmark data and orchestration pipeline topologies, see [Dual-Model Orchestration](#7.5).

Sources: [README.md:41]()

---

## 7.6 Streaming Generation

Streaming generation patterns deliver immediate, token-by-token feedback to user interfaces, ensuring responsive desktop, mobile, and web applications [README.md:61-62](). By leveraging server-sent events or native SDK conversation streams, applications stream partial outputs asynchronously while managing low-latency display mechanics (such as typewriter effects) [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py:101-105]().

For streaming API specifications across llama.server and the LEAP Edge SDK, see [Streaming Generation](#7.6).

Sources: [README.md:61-62](), [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py:101-105]()

---

## 7.7 Classifier-Guided Deterministic Control

Classifier-guided deterministic control restricts language models strictly to feature extraction and classification roles, delegating all routing decisions, tool gating, and response composition to hard-coded deterministic logic [README.md:84](). This pattern eliminates non-deterministic hallucinations in mission-critical workflows, as exemplified by the Telco Triage reference application and encoder classification pipelines [README.md:84]().

For architectural breakdowns of classifier heads, state reducers, and deterministic answer composers, see [Classifier-Guided Deterministic Control](#7.7).

Sources: [README.md:84]()

---

# Page: Local-First Inference

# Local-First Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/audio-transcription-cli/README.md](examples/audio-transcription-cli/README.md)
- [examples/audio-transcription-cli/examples.sh](examples/audio-transcription-cli/examples.sh)
- [examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py](examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/config.py](examples/audio-transcription-cli/src/audio_transcription_cli/config.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py](examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py)
- [examples/flight-search-assistant/README.md](examples/flight-search-assistant/README.md)
- [examples/invoice-parser/CLAUDE.md](examples/invoice-parser/CLAUDE.md)
- [examples/invoice-parser/Makefile](examples/invoice-parser/Makefile)
- [examples/invoice-parser/PLAN.md](examples/invoice-parser/PLAN.md)
- [examples/invoice-parser/media/diagram.jpg](examples/invoice-parser/media/diagram.jpg)
- [examples/invoice-parser/pyproject.toml](examples/invoice-parser/pyproject.toml)
- [examples/invoice-parser/src/invoice_parser/invoice_file_handler.py](examples/invoice-parser/src/invoice_parser/invoice_file_handler.py)
- [examples/invoice-parser/src/invoice_parser/invoice_processor.py](examples/invoice-parser/src/invoice_parser/invoice_processor.py)
- [examples/invoice-parser/src/invoice_parser/llama_server.py](examples/invoice-parser/src/invoice_parser/llama_server.py)
- [examples/invoice-parser/src/invoice_parser/main.py](examples/invoice-parser/src/invoice_parser/main.py)
- [examples/invoice-parser/uv.lock](examples/invoice-parser/uv.lock)
- [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb](finetuning/notebooks/grpo_with_trl_ifstruct.ipynb)

</details>



## Purpose and Scope

This page documents the **local-first inference** architectural pattern used throughout the Liquid AI Cookbook examples. This pattern prioritizes running AI models entirely on the user's device without cloud API dependencies, ensuring privacy, eliminating API costs, and enabling offline operation.

Local-first inference serves as the foundational architecture for desktop CLI tools, mobile applications, and browser demos in this repository.

Sources: [examples/audio-transcription-cli/README.md:9-16](), [examples/invoice-parser/README.md:9-14]()

## Core Principles

The local-first inference pattern is built upon four operational properties:

| Principle | Implementation | Benefit |
|-----------|---------------|---------|
| **Privacy Preservation** | Inputs and outputs remain in local memory/disk | User data never transmits externally [examples/audio-transcription-cli/README.md:75]() |
| **Zero API Costs** | Local compute execution via CPU/GPU | Eliminates per-token cloud charges |
| **Offline Operation** | Model weights bundled or cached locally | Functions in air-gapped or offline environments [examples/audio-transcription-cli/README.md:16]() |
| **Minimal Latency** | Direct inter-process or on-device execution | Removes network round-trip overhead [examples/vl-webgpu-demo/README.md:49]() |

Sources: [examples/audio-transcription-cli/README.md:9-18](), [examples/invoice-parser/README.md:9-14](), [examples/vl-webgpu-demo/README.md:46-52]()

## Three Deployment Stacks

The repository demonstrates three parallel deployment stacks, each targeting distinct host environments while preserving local execution.

### Stack Architecture Overview

```mermaid
graph TB
    subgraph "DesktopStack"
        GGUF["GGUFModelFiles<br/>Q4_0, Q8_0"]
        LLAMA_CPP["llama.cpp Runtime<br/>llama-server binary"]
        CLI_APPS["Python CLI Applications<br/>main.py"]
    end
    
    subgraph "MobileStack"
        BUNDLE["ModelBundles<br/>.bundle files"]
        LEAP["LEAP SDK Runtime<br/>ModelRunner"]
        MOBILE_APPS["Native Mobile Apps<br/>SwiftUI / Kotlin"]
    end
    
    subgraph "BrowserStack"
        ONNX_MODELS["ONNXModels<br/>Quantized .onnx"]
        ONNX_RT["ONNX Runtime Web<br/>WebGPU backend"]
        WEB_APPS["Browser Applications<br/>WebGPU Demos"]
    end
    
    HF["HuggingFace Hub<br/>LiquidAI organization"]
    
    HF --> GGUF
    HF --> BUNDLE
    HF --> ONNX_MODELS
    
    GGUF --> LLAMA_CPP
    LLAMA_CPP --> CLI_APPS
    
    BUNDLE --> LEAP
    LEAP --> MOBILE_APPS
    
    ONNX_MODELS --> ONNX_RT
    ONNX_RT --> WEB_APPS
```

Sources: [examples/audio-transcription-cli/README.md:60-66](), [examples/invoice-parser/README.md:31-35]()

## Code Entity Mapping: Audio Transcription Pipeline

To bridge natural language concepts to concrete code implementation, the following diagram maps the audio transcription CLI stack to its underlying Python classes and functions.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_CFG["Configuration Settings"]
        NL_DWN["Model Downloader"]
        NL_WRP["Model Wrapper"]
        NL_EXEC["Subprocess Execution"]
    end

    subgraph "CodeEntitySpace"
        ConfigClass["Config<br/>examples/audio-transcription-cli/src/audio_transcription_cli/config.py:10"]
        DownloaderClass["ModelDownloader<br/>examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15"]
        WrapperClass["LFM2AudioWrapper<br/>examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:12"]
        SubprocessCall["subprocess.run()<br/>transcribe_audio_file()<br/>examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:59"]
    end

    NL_CFG --> ConfigClass
    NL_DWN --> DownloaderClass
    NL_WRP --> WrapperClass
    NL_EXEC --> SubprocessCall

    ConfigClass --> DownloaderClass
    DownloaderClass --> WrapperClass
    WrapperClass --> SubprocessCall
```

Sources: [examples/audio-transcription-cli/src/audio_transcription_cli/config.py:10-79](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-62](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:12-65]()

## Code Entity Mapping: Invoice Parser Runtime Architecture

Similarly, the invoice extraction utility manages server lifecycles and file events via specific modules in the codebase.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLI_GRP["CLI Command Group"]
        SRV_MGR["Server Manager"]
        PROC_ENG["Invoice Processor"]
        FILE_HND["File Watcher Handler"]
    end

    subgraph "CodeEntitySpace"
        MainCLI["cli()<br/>examples/invoice-parser/src/invoice_parser/main.py:60"]
        ServerModule["start_llama_server()<br/>examples/invoice-parser/src/invoice_parser/llama_server.py:21"]
        ProcessorClass["InvoiceProcessor<br/>examples/invoice-parser/src/invoice_parser/invoice_processor.py"]
        HandlerClass["InvoiceFileHandler<br/>examples/invoice-parser/src/invoice_parser/invoice_file_handler.py"]
    end

    CLI_GRP --> MainCLI
    SRV_MGR --> ServerModule
    PROC_ENG --> ProcessorClass
    FILE_HND --> HandlerClass

    MainCLI --> ServerModule
    MainCLI --> ProcessorClass
    MainCLI --> HandlerClass
```

Sources: [examples/invoice-parser/src/invoice_parser/main.py:60-113](), [examples/invoice-parser/src/invoice_parser/llama_server.py:21-26]()

## Model Format Specifications

Different deployment runtimes rely on specialized quantized representations:

| Format | Deployment Stack | Quantization Variants | Target Use Case |
|--------|------------------|----------------------|-----------------|
| **GGUF** | `llama.cpp` | `Q4_0`, `Q8_0`, `F16` | Desktop & CLI tools (`audio-transcription-cli`, `invoice-parser`) [examples/audio-transcription-cli/README.md:68-70]() |
| **.bundle** | LEAP SDK | 8-bit / 4-bit | iOS & Android native apps (`LeapChat`, `SloganApp`) |
| **ONNX** | WebGPU | `int4`, `fp16` | In-browser real-time execution (`audio-webgpu-demo`, `vl-webgpu-demo`) |

### Audio-Specific Components

Multi-modal audio workflows (`LFM2.5-Audio-1.5B`) decompose execution across discrete artifact roles managed by `ModelDownloader`:
- **Main Model**: `LFM2.5-Audio-1.5B-{quantization}.gguf` [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:27]()
- **Multimodal Projector**: `mmproj-LFM2.5-Audio-1.5B-{quantization}.gguf` [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:28]()
- **Vocoder**: `vocoder-LFM2.5-Audio-1.5B-{quantization}.gguf` [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:29]()
- **Tokenizer / Speaker File**: `tokenizer-LFM2.5-Audio-1.5B-{quantization}.gguf` [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:30]()

Sources: [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:26-31]()

## Implementation Patterns

### Automatic Server Management
CLI applications manage child process lifecycles directly. For example, `invoice-parser` initializes `llama-server` via `start_llama_server()` upon startup and terminates the background process in a `finally` block [examples/invoice-parser/src/invoice_parser/main.py:106-137]().

### Multi-Model Chaining
Local architectures can chain multiple small language models to refine output quality. A common pattern combines a primary extraction model with a smaller text cleaner:
1. **LFM2.5-Audio-1.5B**: Performs local Automatic Speech Recognition (ASR).
2. **LFM2.5-350M**: Cleans raw transcription transcripts for grammar and coherence [examples/audio-transcription-cli/README.md:145-146]().

Sources: [examples/audio-transcription-cli/README.md:141-147](), [examples/invoice-parser/src/invoice_parser/main.py:106-137]()

---

# Page: Agentic Workflows

# Agentic Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/flight-search-assistant/.envrc](examples/flight-search-assistant/.envrc)
- [examples/flight-search-assistant/.python-version](examples/flight-search-assistant/.python-version)
- [examples/flight-search-assistant/Makefile](examples/flight-search-assistant/Makefile)
- [examples/flight-search-assistant/flight_search.py](examples/flight-search-assistant/flight_search.py)
- [examples/flight-search-assistant/media/demo.gif](examples/flight-search-assistant/media/demo.gif)
- [examples/flight-search-assistant/model.py](examples/flight-search-assistant/model.py)
- [examples/flight-search-assistant/postprocessing.py](examples/flight-search-assistant/postprocessing.py)
- [examples/flight-search-assistant/pyproject.toml](examples/flight-search-assistant/pyproject.toml)
- [examples/flight-search-assistant/tools.py](examples/flight-search-assistant/tools.py)
- [examples/flight-search-assistant/uv.lock](examples/flight-search-assistant/uv.lock)
- [examples/local-coding-assistant/.env.example](examples/local-coding-assistant/.env.example)
- [examples/local-coding-assistant/.gitignore](examples/local-coding-assistant/.gitignore)
- [examples/local-coding-assistant/.python-version](examples/local-coding-assistant/.python-version)
- [examples/local-coding-assistant/MEETING_INTELLIGENCE.md](examples/local-coding-assistant/MEETING_INTELLIGENCE.md)
- [examples/local-coding-assistant/README.md](examples/local-coding-assistant/README.md)
- [examples/local-coding-assistant/benchmark/results/.gitignore](examples/local-coding-assistant/benchmark/results/.gitignore)
- [examples/local-coding-assistant/benchmark/run.py](examples/local-coding-assistant/benchmark/run.py)
- [examples/local-coding-assistant/benchmark/tasks_llamacpp.py](examples/local-coding-assistant/benchmark/tasks_llamacpp.py)
- [examples/local-coding-assistant/pyproject.toml](examples/local-coding-assistant/pyproject.toml)
- [examples/local-coding-assistant/src/local_coding_assistant/__init__.py](examples/local-coding-assistant/src/local_coding_assistant/__init__.py)
- [examples/local-coding-assistant/src/local_coding_assistant/agent.py](examples/local-coding-assistant/src/local_coding_assistant/agent.py)

</details>



## Purpose and Scope

This document describes the **agentic loop pattern** implemented in the Liquid AI Cookbook for building AI agents that combine reasoning with tool calling. An agentic workflow allows an LLM to iteratively reason about a task, decide which tools to call, execute those tools, and refine its responses based on tool results until the task is complete.

For concrete implementations, this page examines the flight search assistant (`[examples/flight-search-assistant/flight_search.py]`) alongside patterns from Home Assistant and LocalCowork. For specialized multi-model orchestration, see [Dual-Model Orchestration](#7.5).

Sources: `[examples/flight-search-assistant/flight_search.py:1-175]()`, `[examples/flight-search-assistant/postprocessing.py:1-173]()`

---

## What is an Agentic Workflow?

An agentic workflow is a control flow pattern where an LLM:
1. Receives a user request wrapped with a system prompt and available tool schemas.
2. Generates a response containing text and/or tool invocation syntax (`[examples/flight-search-assistant/flight_search.py:91-106]()`).
3. Parses tool calls from the assistant response (`[examples/flight-search-assistant/postprocessing.py:46-69]()`).
4. Executes the requested Python functions via a registry (`[examples/flight-search-assistant/postprocessing.py:90-173]()`).
5. Appends the tool outputs as `tool` role messages back to the conversation history and loops until completion (`[examples/flight-search-assistant/flight_search.py:121-137]()`).

Unlike single-shot inference, agentic workflows enable multi-step problem solving where the model gathers external data, processes errors, and refines subsequent decisions iteratively.

Sources: `[examples/flight-search-assistant/flight_search.py:49-144]`, `[examples/flight-search-assistant/postprocessing.py:90-173]()`

---

## Core Architecture Pattern

The following diagram maps natural language space intents to specific code entities within the flight search assistant codebase:

```mermaid
graph TB
    User["User Natural Language Query"] --> RC["flight_search.py:run_conversation()"]
    RC --> LM["model.py:load_model()"]
    LM --> LC["llama_cpp:Llama.create_chat_completion()"]
    LC --> Resp["Assistant Stream Chunks"]
    Resp --> Dec{"Has Tool Calls?"}
    
    Dec -->|No| Final["Print Assistant Content"]
    Final --> End["End Turn"]
    
    Dec -->|Yes| Parse["postprocessing.py:parse_tool_calls_from_content()"]
    Parse --> Exec["postprocessing.py:execute_tool_calls()"]
    Exec --> Reg["tools.py:tool_registry lookup"]
    Reg --> Call["tools.py:search_flights() or book_flight()"]
    Call --> Append["Append Tool Response to messages"]
    Append --> Loop{"iteration < max_iterations"}
    Loop -->|Yes| LC
    Loop -->|No| Stop["Break Loop"]
```

**Diagram: Agentic Loop Control Flow bridging Natural Language to Code Entities**

The loop terminates when either the model produces a text-only response, hits `max_iterations`, or encounters a terminal exception.

Sources: `[examples/flight-search-assistant/flight_search.py:84-144]`, `[examples/flight-search-assistant/postprocessing.py:46-173]()`

---

## Implementation Components

### 1. Agent Orchestration

The agent loop is managed inside `run_conversation()` which initializes the `Llama` instance via `load_model()`, constructs the initial message stack with a `SYSTEM_PROMPT`, and iterates up to `max_iterations` (`[examples/flight-search-assistant/flight_search.py:49-94]()`).

```mermaid
classDiagram
    class flight_search {
        +main()
        +run_conversation(user_message, verbose, max_iterations, strip_thinking)
    }
    
    class model {
        +load_model(hf_repo_id, hf_model_file)
    }
    
    class postprocessing {
        +get_content_and_tool_calls_from_chunks(response, print_chunks)
        +parse_tool_calls_from_content(content)
        +parse_arguments(args_str)
        +execute_tool_calls(tool_calls, messages, tool_registry, verbose)
    }
    
    class tools {
        +search_flights(departure, destination, date, max_results)
        +book_flight(flight_number, date)
        +tool_registry
        +tool_schemas
    }
    
    flight_search --> model : loads
    flight_search --> postprocessing : invokes parsers and executors
    postprocessing --> tools : dispatches calls to
```

**Diagram: Component Architecture Class Map**

Key mechanisms in `run_conversation`:
1. **KV Cache Management**: Invokes `model.reset()` on iterations greater than zero to prevent context window overflow (`[examples/flight-search-assistant/flight_search.py:86-88]()`).
2. **Streaming and Chunk Processing**: Gathers content deltas using `get_content_and_tool_calls_from_chunks()` (`[examples/flight-search-assistant/postprocessing.py:9-43]()`).
3. **Thinking Block Stripping**: Optionally strips `` tokens using regular expressions when `strip_thinking` is enabled (`[examples/flight-search-assistant/flight_search.py:108-113]()`).

Sources: `[examples/flight-search-assistant/flight_search.py:49-144]`, `[examples/flight-search-assistant/postprocessing.py:9-43]()`, `[examples/flight-search-assistant/model.py:8-47]()`

---

### 2. Tool Parsing and Handling

LFM models often rely on structured text formatting or bracketed function notation for tool calling. The `postprocessing.py` module implements custom regex pattern matching to convert raw LLM outputs into actionable function signatures (`[examples/flight-search-assistant/postprocessing.py:46-88]()`).

| Function Name | File Path | Purpose |
|---------------|-----------|---------|
| `parse_tool_calls_from_content` | `[examples/flight-search-assistant/postprocessing.py:46-69]()` | Extracts `[func_name(args)]` patterns from text content |
| `parse_arguments` | `[examples/flight-search-assistant/postprocessing.py:72-88]()` | Evaluates Pythonic keyword arguments (`key=value`) into a dictionary |
| `execute_tool_calls` | `[examples/flight-search-assistant/postprocessing.py:90-173]()` | Resolves functions against `tool_registry` and formats tool response messages |
| `search_flights` | `[examples/flight-search-assistant/tools.py:75-145]()` | Queries flight databases from CSV input |

Sources: `[examples/flight-search-assistant/postprocessing.py:46-174]`, `[examples/flight-search-assistant/tools.py:75-186]()`

---

### 3. Prompt Engineering for Small Models

Small models (such as LFM2.5-1.2B-Thinking) require explicit prompt construction to maintain agentic reliability:
- **Format Directives**: Enforcing strict JSON-like or bracket syntax in the `SYSTEM_PROMPT` (`[examples/flight-search-assistant/flight_search.py:27-34]()`).
- **Thinking Token Control**: Stripping intermediate reasoning tags (``) if operating within constrained context windows (`[examples/flight-search-assistant/flight_search.py:108-113]()`).
3. **Robust Argument Parsing**: Handle malformed argument strings gracefully by falling back to string representations when `ast.literal_eval` encounters syntax errors (`[examples/flight-search-assistant/postprocessing.py:82-86]()`).
4. **Exception Insulation**: Wrap tool handlers in `try-except` blocks so that execution errors do not crash the agent loop, but instead return descriptive JSON error payloads to the LLM (`[examples/flight-search-assistant/postprocessing.py:138-171]()`).

Sources: `[examples/flight-search-assistant/flight_search.py:108-113]`, `[examples/flight-search-assistant/flight_search.py:170]`, `[examples/flight-search-assistant/postprocessing.py:72-173]()`

---

# Page: Multi-Modal Processing

# Multi-Modal Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/audio-car-cockpit/Makefile](examples/audio-car-cockpit/Makefile)
- [examples/audio-car-cockpit/README.md](examples/audio-car-cockpit/README.md)
- [examples/audio-car-cockpit/hf_download.py](examples/audio-car-cockpit/hf_download.py)
- [examples/audio-car-cockpit/src/llamacpp_inference.py](examples/audio-car-cockpit/src/llamacpp_inference.py)
- [examples/vision-capabilities/lfm25_vl_image_understanding.ipynb](examples/vision-capabilities/lfm25_vl_image_understanding.ipynb)
- [finetuning/notebooks/dpo_with_trl.ipynb](finetuning/notebooks/dpo_with_trl.ipynb)
- [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb](finetuning/notebooks/grpo_for_verifiable_tasks.ipynb)
- [finetuning/notebooks/sft_for_vision_language_model.ipynb](finetuning/notebooks/sft_for_vision_language_model.ipynb)
- [finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb](finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb)

</details>



Multi-modal processing refers to architectural patterns that combine multiple LFM model types (vision, audio, text) or integrate LFM models with other AI systems (MediaPipe, VAD) to create unified applications. This enables capabilities like voice-controlled interfaces, vision-augmented reasoning, and context-aware assistants that process multiple input modalities simultaneously.

This page focuses on the implementation patterns for coordinating multiple models. For information about individual model types, see **3.2. Vision-Language Models**, **3.3. Audio Models**, and **3.1. Text-to-Text Models**. For agent-based orchestration with a single model, see **7.2. Agentic Workflows**.

---

## Multi-Modal Architecture Patterns

The cookbook demonstrates three primary patterns for multi-modal processing:

### Pattern 1: Parallel Independent Processing

Title: "Parallel Independent Processing Pattern"
```mermaid
graph TB
    Input["User Input"]
    
    subgraph Modality1["Modality 1"]
        M1["Model A<br/>(e.g., Audio)"]
        R1["Result A"]
    end
    
    subgraph Modality2["Modality 2"]
        M2["Model B<br/>(e.g., Tool Calling)"]
        R2["Result B"]
    end
    
    Fusion["Result Fusion<br/>Application Logic"]
    Output["Combined Output"]
    
    Input --> M1
    Input --> M2
    M1 --> R1
    M2 --> R2
    R1 --> Fusion
    R2 --> Fusion
    Fusion --> Output
```
Sources: [examples/audio-car-cockpit/README.md:7-12]()

### Pattern 2: Sequential Pipeline

Title: "Sequential Multi-Modal Pipeline"
```mermaid
graph LR
    Input["Raw Input"]
    Preprocessor["Preprocessor<br/>(e.g., VAD, MediaPipe)"]
    LFM["LFM Model"]
    Output["Structured Output"]
    
    Input --> Preprocessor
    Preprocessor --> LFM
    LFM --> Output
```
Sources: [examples/hand-voice-racer/audio-model.js:4-12](), [examples/hand-voice-racer/main.js:27-32]()

### Pattern 3: Interleaved Generation

Title: "Interleaved Generative Modality Stream"
```mermaid
graph TB
    Input["User Prompt"]
    Decoder["LFM Decoder"]
    
    Decision{"Next Token<br/>Type?"}
    
    TextGen["Text Generation"]
    AudioGen["Audio Generation<br/>(TTS Codebook)"]
    VisionProc["Vision Processing<br/>(Image Embeddings)"]
    
    Output["Multi-Modal Output<br/>(Text + Audio + Images)"]
    
    Input --> Decoder
    Decoder --> Decision
    Decision -->|"Text Token"| TextGen
    Decision -->|"Audio Token"| AudioGen
    Decision -->|"Vision Token"| VisionProc
    TextGen --> Decoder
    AudioGen --> Decoder
    VisionProc --> Decoder
    Decision -->|"End"| Output
```
Sources: [examples/audio-car-cockpit/README.md:7-12]()

---

## Audio Car Cockpit: Dual-Model Orchestration

The car cockpit example demonstrates **Pattern 1** by running two models in parallel: `LFM2.5-Audio-1.5B` (for speech) and `LFM2-1.2B-Tool` (for logic).

### System Architecture and Entity Mapping

Title: "Audio Car Cockpit System Architecture"
```mermaid
graph TB
    subgraph Frontend["Frontend (Browser)"]
        UI["index.html<br/>Car Dashboard UI"]
        WS["WebSocket Client"]
    end
    
    subgraph Backend["Backend (Python/C++)"]
        subgraph CodeEntitySpace["Code Entity Space"]
            AudioSrv["llama-liquid-audio-server<br/>(Port 8142)"]
            ToolSrv["llama-server<br/>(LFM2-1.2B-Tool)"]
            ToolRuntime["ToolCallingRuntime Class<br/>(llamacpp_inference.py)"]
        end
        
        Functions["functions.json<br/>Car Control Schema"]
    end
    
    UI <-->|"JSON/Binary"| WS
    WS <--> AudioSrv
    
    ToolRuntime <-->|"HTTP /completion"| ToolSrv
    ToolRuntime -.->|"Loads"| Functions
```
Sources: [examples/audio-car-cockpit/README.md:7-12](), [examples/audio-car-cockpit/Makefile:35-37](), [examples/audio-car-cockpit/src/llamacpp_inference.py:151-155]()

### Server Architecture

The car cockpit coordinates both models using specific ports and runtimes:

| Component | Port | Model | Purpose |
|-----------|------|-------|---------|
| `llama-liquid-audio-server` | 8142 | `LFM2.5-Audio-1.5B-GGUF` | ASR (transcription) + TTS [examples/audio-car-cockpit/Makefile:36-37]() |
| `llama-server` | Dynamic | `LFM2-1.2B-Tool-GGUF` | Function calling [examples/audio-car-cockpit/src/llamacpp_inference.py:62-64]() |

Sources: [examples/audio-car-cockpit/README.md:7-12](), [examples/audio-car-cockpit/Makefile:35-37](), [examples/audio-car-cockpit/src/llamacpp_inference.py:151-155]()

### Model Spawning and Management

The tool server is spawned programmatically using `subprocess.Popen` within a context manager to ensure lifecycle cleanup:

[examples/audio-car-cockpit/src/llamacpp_inference.py:57-123]()
```python
def spawn_embedding_runtime(file_name: str | Path) -> tuple[subprocess.Popen, int]:
    port = find_available_port(preferred_port=8989)
    executable = str((Path.cwd() / "llama-server").resolve())
    command = [
        executable, "--host", "127.0.0.1", "--port", str(port),
        "--n-gpu-layers", "9999", "--ctx-size", "2048",
        "--special", "-hf", str(file_name),
    ]
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    # Health check logic...
```

### Function Calling Integration

The `ToolCallingRuntime` class manages function definitions and tool-augmented prompting by loading `functions.json` and injecting it into the system prompt:

[examples/audio-car-cockpit/src/llamacpp_inference.py:164-180]()
```python
path_functions_def: Path = Path(__file__).parent.parent / "functions.json"
self.list_functions: list[dict] = json.loads(path_functions_def.read_bytes())["functions"]
self.all_functions_no_indent: str = json.dumps(self.list_functions, indent=2)

self.system_prompt = f"""List of tools:
<|tool_list_start|>{self.all_functions_no_indent}<|tool_list_end|>
If you call a function, also output a brief message for the user."""
```

Sources: [examples/audio-car-cockpit/src/llamacpp_inference.py:1-276](), [examples/audio-car-cockpit/Makefile:62-71]()

---

## Hand-Voice Racer: WebGPU Pipeline

The Hand-Voice Racer demonstrates **Pattern 2** by combining MediaPipe vision tracking and LFM2.5-Audio processing in a browser environment.

### Browser Entity Mapping

Title: "Hand-Voice Racer Browser Entity Mapping"
```mermaid
graph TB
    subgraph UserInterface["User Interface"]
        UI["index.html<br/>Game Canvas"]
        Video["video#video<br/>Webcam Stream"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        HandTrack["HandLandmarker<br/>(MediaPipe)"]
        VAD["MicVAD<br/>(vad-web)"]
        AudioMod["AudioModel Class<br/>(audio-model.js)"]
        Worker["audio-worker.js<br/>Inference Thread"]
    end

    Video --> HandTrack
    Video --> VAD
    VAD -->|"Audio Buffer"| Worker
    Worker --> AudioMod
    AudioMod -->|"ONNX Inference"| UI
```
Sources: [examples/hand-voice-racer/main.js:1-35](), [examples/hand-voice-racer/audio-worker.js:1-47]()

### Implementation Details

1. **Hand Tracking**: Uses `@mediapipe/tasks-vision` to detect hand landmarks at ~30 FPS [examples/hand-voice-racer/main.js:1-5]().
2. **Voice Activity Detection (VAD)**: Uses `@ricky0123/vad-web` to detect speech segments locally [examples/hand-voice-racer/main.js:2-2]().
3. **Audio Inference**: When VAD triggers, the audio buffer is sent to a Web Worker (`audio-worker.js`) which runs `LFM2.5-Audio` via `onnxruntime-web` [examples/hand-voice-racer/audio-worker.js:22-32]().
4. **Keyword Extraction**: The transcribed text is matched against command sets (e.g., `FASTER_WORDS`, `LIGHTS_ON_WORDS`) to update the game state [examples/hand-voice-racer/audio-worker.js:12-18]().

Sources: [examples/hand-voice-racer/main.js:1-35](), [examples/hand-voice-racer/audio-worker.js:1-47](), [examples/hand-voice-racer/audio-model.js:1-12]()

---

## Performance Optimization Patterns

### Model Quantization and Download

Both examples use quantized models (typically Q8_0 or Q4) to reduce memory footprint. The `hf_download.py` script is used to force IPv4 during downloads to avoid WSL2 networking issues.

[examples/audio-car-cockpit/hf_download.py:17-21]()
```python
_orig_getaddrinfo = socket.getaddrinfo
socket.getaddrinfo = lambda h, p, f=0, t=0, pr=0, fl=0: _orig_getaddrinfo(
    h, p, socket.AF_INET, t, pr, fl
)
```

### GPU Acceleration (ROCm and WebGPU)

1. **ROCm/HIP**: The Makefile detects ROCm at `/opt/rocm` and builds `llama-server` with HIP GPU acceleration for Linux environments [examples/audio-car-cockpit/Makefile:100-115]().
2. **WebGPU**: Browser demos use WebGPU for zero-server inference via `onnxruntime-web`, falling back to WASM if a GPU is unavailable [examples/hand-voice-racer/audio-worker.js:26-30]().

Sources: [examples/audio-car-cockpit/Makefile:1-260](), [examples/audio-car-cockpit/hf_download.py:1-35](), [examples/hand-voice-racer/audio-worker.js:1-47]()

---

# Page: Model Context Protocol (MCP)

# Model Context Protocol (MCP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/localcowork/README.md](examples/localcowork/README.md)
- [examples/localcowork/_models/config.yaml](examples/localcowork/_models/config.yaml)
- [examples/localcowork/docs/model-analysis/README.md](examples/localcowork/docs/model-analysis/README.md)
- [examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md](examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md)
- [examples/localcowork/docs/model-analysis/lfm2-24b-a2b-benchmark.md](examples/localcowork/docs/model-analysis/lfm2-24b-a2b-benchmark.md)
- [examples/localcowork/docs/model-analysis/ollama-demo-prompts.md](examples/localcowork/docs/model-analysis/ollama-demo-prompts.md)
- [examples/localcowork/docs/model-analysis/tool-calling-benchmark-results.md](examples/localcowork/docs/model-analysis/tool-calling-benchmark-results.md)
- [examples/localcowork/docs/patterns/prompt-engineering-small-llms.md](examples/localcowork/docs/patterns/prompt-engineering-small-llms.md)
- [examples/localcowork/scripts/benchmark-lfm2-24b.sh](examples/localcowork/scripts/benchmark-lfm2-24b.sh)
- [examples/localcowork/scripts/setup-dev.sh](examples/localcowork/scripts/setup-dev.sh)
- [examples/localcowork/scripts/start-model.sh](examples/localcowork/scripts/start-model.sh)

</details>



**Purpose**: This document describes the Model Context Protocol (MCP) architecture pattern as implemented in the Liquid AI Cookbook, specifically within the **LocalCowork** desktop agent. It covers standardized tool integration, server-based architecture, auto-discovery mechanisms, and the dual-model orchestration pattern for high-accuracy tool dispatch.

For information about the LocalCowork application that utilizes MCP, see [Example Applications: LocalCowork Desktop Agent](). For general agentic workflow patterns, see [Architectural Patterns: Agentic Workflows]().

## Overview

The Model Context Protocol (MCP) is an open standard for connecting AI agents to external tools and data sources. In this repository, MCP is demonstrated through a production-grade implementation featuring **75 tools across 14 MCP servers** [examples/localcowork/README.md:13-13]().

MCP standardizes:
- **Tool Discovery**: Servers advertise capabilities via typed JSON schemas [examples/localcowork/README.md:72-73]().
- **Process Isolation**: Servers run as separate child processes (TypeScript or Python) [examples/localcowork/README.md:69-70]().
- **Communication**: Standardized JSON-RPC 2.0 over `stdio` [examples/localcowork/README.md:64-65]().
- **Security**: Local-first execution with sandboxed filesystem access [examples/localcowork/README.md:78-78]().

Sources: [examples/localcowork/README.md:9-14](), [examples/localcowork/README.md:59-73]()

---

## MCP Architecture in LocalCowork

The architecture bridges the gap between high-level natural language intent and low-level system operations using a structured relay system.

### System-to-Code Entity Map
The following diagram maps architectural components to specific code entities within the `localcowork` example.

Title: LocalCowork MCP Component Mapping
```mermaid
graph TB
    subgraph "Natural Language Space (User Intent)"
        User["User Query"]
    end

    subgraph "Agent Core Space (Tauri/Rust)"
        CM["ConversationManager<br/>(src-tauri/src/lib.rs)"]
        TR["ToolRouter<br/>(src-tauri/src/lib.rs)"]
        MC["MCPClient<br/>(src-tauri/src/lib.rs)"]
        Audit["AuditLog<br/>(audit.db)"]
    end
    
    subgraph "Code Entity Space (MCP Servers)"
        FSS["filesystem server<br/>(mcp-servers/filesystem/src/index.ts)"]
        DOCS["document server<br/>(mcp-servers/document/src/server.py)"]
        SECS["security server<br/>(mcp-servers/security/src/server.py)"]
    end

    subgraph "Inference Space (llama.cpp)"
        LFM["LFM2-24B-A2B<br/>(llama-server)"]
    end

    User --> CM
    CM -->|"OpenAI API"| LFM
    LFM -->|"bracket_call: [server.tool()]"| TR
    TR -->|"JSON-RPC"| MC
    MC -->|"stdio"| FSS
    MC -->|"stdio"| DOCS
    MC -->|"stdio"| SECS
    TR -->|"log_execution"| Audit
```

**Architecture Layers**:

| Layer | Component | Responsibility |
|-------|-----------|---------------|
| **Presentation** | Tauri 2.0 + React | UI, session management, and OS bridge [examples/localcowork/README.md:62-62](). |
| **Agent Core** | `ConversationManager`, `ToolRouter` | Orchestration, bracket parsing, and tool routing [examples/localcowork/README.md:64-65](). |
| **MCP Client** | `MCPClient` (Rust) | Lifecycle management of server processes and JSON-RPC transport [examples/localcowork/README.md:64-65](). |
| **MCP Servers** | 14 Servers (TS/Python) | Domain logic implementation (Filesystem, OCR, etc.) [examples/localcowork/README.md:76-91](). |
| **Inference** | `llama-server` | Local inference for LFM2-24B-A2B or LFM2.5-1.2B [examples/localcowork/scripts/start-model.sh:143-148](). |

Sources: [examples/localcowork/README.md:59-73](), [examples/localcowork/scripts/start-model.sh:143-151](), [examples/localcowork/README.md:76-92]()

---

## Tool Discovery and Curation

LocalCowork implements an **Auto-Discovery** mechanism that scans the `mcp-servers/` directory at startup [examples/localcowork/README.md:140-140]().

### Discovery Sequence
Title: MCP Server Discovery and Initialization
```mermaid
sequenceDiagram
    participant App as "Tauri App (discovery.rs)"
    participant FS as "mcp-servers/ directory"
    participant MC as "MCPClient (Rust)"
    participant Srv as "Server Process (stdio)"

    App->>FS: Scan for package.json / pyproject.toml
    FS-->>App: List of valid server paths
    App->>App: Filter by "enabled_servers" in config.yaml
    
    loop For each enabled server
        App->>MC: Spawn child process
        MC->>Srv: Initialize JSON-RPC
        Srv-->>MC: tools/list (Schemas)
        MC->>App: Register tool definitions
    end
```

### Curation Strategy
To maintain high accuracy (80%+) with small models like LFM2-24B-A2B, the tool surface is curated via `_models/config.yaml` [examples/localcowork/_models/config.yaml:18-21]().

- **Server-Level**: Only 7 high-performing servers are enabled by default (e.g., `filesystem`, `document`, `calendar`) [examples/localcowork/_models/config.yaml:22-29]().
- **Tool-Level**: A curated allowlist of 20 tools ensures the model remains focused [examples/localcowork/_models/config.yaml:31-35]().

Sources: [examples/localcowork/README.md:140-141](), [examples/localcowork/_models/config.yaml:18-68](), [examples/localcowork/scripts/setup-dev.sh:129-150]()

---

## Communication Protocol: JSON-RPC over stdio

The protocol uses JSON-RPC 2.0. The `MCPClient` in Rust communicates with servers via `stdin` and `stdout` [examples/localcowork/README.md:64-65]().

### Message Examples

**Tool Call Request**:
```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": {
    "name": "filesystem.read_file",
    "arguments": { "path": "/Users/dev/config.env" }
  },
  "id": 101
}
```

**Tool Call Response**:
```json
{
  "jsonrpc": "2.0",
  "result": {
    "content": "API_KEY=liquid_secret_123",
    "isError": false
  },
  "id": 101
}
```

Sources: [examples/localcowork/README.md:64-65](), [examples/localcowork/mcp-servers/clipboard/src/bridge.ts:84-114]()

---

## Prompt Engineering for MCP Tools

Small on-device models (7B-24B) require specific patterns to handle MCP tool schemas effectively. LFM2-24B-A2B, in particular, uses lightweight instruct tuning without reasoning traces, necessitating explicit context [examples/localcowork/docs/patterns/prompt-engineering-small-llms.md:10-14]().

| Pattern | Code Implementation | Purpose |
|---------|---------------------|---------|
| **User Message Injection** | `src-tauri/src/commands/chat.rs` | Injecting file paths and dates into the user message to override model priors [examples/localcowork/docs/patterns/prompt-engineering-small-llms.md:27-38](). |
| **XML Section Tags** | `build_system_prompt` | Using `<capabilities>` and `<rules>` tags to prevent information bleeding [examples/localcowork/docs/patterns/prompt-engineering-small-llms.md:88-105](). |
| **Pre-Computed Values** | `src-tauri/src/commands/chat.rs` | Providing literal dates (e.g., `today = 2026-03-02`) so the model doesn't have to reason about time [examples/localcowork/docs/patterns/prompt-engineering-small-llms.md:130-144](). |
| **Rule Compression** | `System Prompt` | Limiting behavioral instructions to 6 or fewer rules to avoid the "lost in the middle" effect [examples/localcowork/docs/patterns/prompt-engineering-small-llms.md:153-185](). |

Sources: [examples/localcowork/docs/patterns/prompt-engineering-small-llms.md:1-200]()

---

## Dual-Model Orchestration Pattern

For complex workflows involving 75+ tools, LocalCowork utilizes a **Dual-Model Orchestrator** [examples/localcowork/docs/model-analysis/lfm2-24b-a2b-benchmark.md:3-4]().

1. **Planner**: LFM2-24B-A2B decomposes the query into high-level steps [examples/localcowork/_models/config.yaml:108-114]().
2. **Router**: A fine-tuned **LFM2.5-1.2B-Router** selects the specific tool and constructs parameters. This model achieved 93.0% token accuracy after LoRA fine-tuning on 4,314 examples [examples/localcowork/_models/config.yaml:160-168]().
3. **Pre-Filter**: A RAG-based `ToolPreFilter` narrows down the 75 tools to the top 15 (K=15) most relevant to the current step [examples/localcowork/docs/model-analysis/lfm2-24b-a2b-benchmark.md:74-76]().

Sources: [examples/localcowork/_models/config.yaml:103-122](), [examples/localcowork/_models/config.yaml:160-175](), [examples/localcowork/docs/model-analysis/lfm2-24b-a2b-benchmark.md:1-89]()

---

## Server Implementation Details

### TypeScript Bridge Pattern
TypeScript servers (like `clipboard`) use a bridge pattern to swap between mock, shell, and native implementations [examples/localcowork/mcp-servers/clipboard/src/bridge.ts:1-8]().

- **`ShellBridge`**: Uses `pbcopy`/`pbpaste` for macOS integration [examples/localcowork/mcp-servers/clipboard/src/bridge.ts:84-114]().
- **`MockClipboardBridge`**: In-memory store for testing [examples/localcowork/mcp-servers/clipboard/src/bridge.ts:63-74]().
- **`TauriBridge`**: Placeholder for future native IPC calls [examples/localcowork/mcp-servers/clipboard/src/bridge.ts:122-130]().

### Python Environment Isolation
To prevent dependency conflicts, the setup script creates isolated virtual environments for each Python server [examples/localcowork/scripts/setup-dev.sh:129-132]().

- **Path**: `mcp-servers/[server_name]/.venv/` [examples/localcowork/scripts/setup-dev.sh:142-143]().
- **Activation**: The Tauri app's auto-discovery (`discovery.rs`) detects these `.venv` directories and activates them when spawning the server process [examples/localcowork/scripts/setup-dev.sh:129-131]().

Sources: [examples/localcowork/mcp-servers/clipboard/src/bridge.ts:1-153](), [examples/localcowork/scripts/setup-dev.sh:100-151]()

---

# Page: Dual-Model Orchestration

# Dual-Model Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/localcowork/README.md](examples/localcowork/README.md)
- [examples/localcowork/_models/config.yaml](examples/localcowork/_models/config.yaml)
- [examples/localcowork/docs/model-analysis/README.md](examples/localcowork/docs/model-analysis/README.md)
- [examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md](examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md)
- [examples/localcowork/docs/model-analysis/lfm2-24b-a2b-benchmark.md](examples/localcowork/docs/model-analysis/lfm2-24b-a2b-benchmark.md)
- [examples/localcowork/docs/model-analysis/ollama-demo-prompts.md](examples/localcowork/docs/model-analysis/ollama-demo-prompts.md)
- [examples/localcowork/docs/model-analysis/tool-calling-benchmark-results.md](examples/localcowork/docs/model-analysis/tool-calling-benchmark-results.md)
- [examples/localcowork/docs/patterns/prompt-engineering-small-llms.md](examples/localcowork/docs/patterns/prompt-engineering-small-llms.md)
- [examples/localcowork/scripts/benchmark-lfm2-24b.sh](examples/localcowork/scripts/benchmark-lfm2-24b.sh)
- [examples/localcowork/scripts/setup-dev.sh](examples/localcowork/scripts/setup-dev.sh)
- [examples/localcowork/scripts/start-model.sh](examples/localcowork/scripts/start-model.sh)

</details>



## Purpose and Scope

This document explains the dual-model orchestration pattern, where a large **planner model** decomposes complex requests into steps while a smaller **router model** executes individual tool selections. This pattern enables tool-calling agents to scale beyond 30-40 tools without accuracy degradation by separating reasoning from execution.

For information about single-model agentic workflows with tool calling, see [Agentic Workflows](#7.2). For the Model Context Protocol that provides the tool infrastructure, see [Model Context Protocol (MCP)](#7.4). For the specific LocalCowork desktop agent implementation, see [LocalCowork Desktop Agent](#6.2.3).

Sources: `[examples/localcowork/README.md:59-70]()`, `[examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md:10-104]()`

---

## The Tool Selection Scaling Problem

Single-model agents experience accuracy degradation as tool count increases. When all 75 tools in the LocalCowork registry are exposed in the context window, they consume approximately 8,670 tokens (26.5% of a 32K context window). This creates **tool cognitive overload**, leading to three primary failure modes:

| Tool Count | Context Tokens | Single-Step Accuracy | Multi-Step Completion | Primary Failure Mode |
|------------|----------------|---------------------|----------------------|---------------------|
| 1-20 tools | ~2,500 | 80-90% | 26-52% | Parameter construction errors |
| 20-40 tools | ~5,000 | 65-75% | 18% | Cross-server confusion |
| 40+ tools | ~8,600+ | 36-51% | <10% | Tool name disambiguation |

The dual-model orchestrator addresses this by separating **planning** (natural language reasoning with no tool definitions) from **execution** (single-tool selection from a RAG-filtered subset).

Sources: `[examples/localcowork/docs/model-analysis/README.md:69-98]()`, `[examples/localcowork/docs/model-analysis/tool-calling-benchmark-results.md:61-83]()`

---

## Architecture: Plan-Execute-Synthesize Pipeline

The orchestrator implements a three-phase pipeline (ADR-009) to manage complexity.

```mermaid
graph TB
    User["UserRequest"]
    Phase1["Phase1PlanLFM224BA2B"]
    Phase2["Phase2ExecuteLFM2512BRouter"]
    Phase3["Phase3SynthesizeLFM224BA2B"]
    
    User --> Phase1
    
    subgraph Planning
        Plan1["NaturalLanguageDecomposition"]
        Plan2["ServerCapabilitySummaries"]
        Plan3["OutputBracketPlan"]
    end
    
    Phase1 --> Plan1
    Plan1 --> Plan2
    Plan2 --> Plan3
    
    Plan3 --> Phase2
    
    subgraph Execution
        Loop["ForLoopSteps"]
        RAG["ToolPreFilterK15"]
        Route["ToolRouterSelectTool"]
        Override["ArgumentOverrideContext"]
        Exec["MCPToolExecution"]
        
        Loop --> RAG
        RAG --> Route
        Route --> Override
        Override --> Exec
        Exec -.-> Loop
    end
    
    Phase2 --> Loop
    Exec --> Phase3
    
    subgraph Synthesis
        Synth1["CombineToolResults"]
        Synth2["StreamResponseFrontend"]
    end
    
    Phase3 --> Synth1
    Synth1 --> Synth2
    
    Synth2 --> Output["FinalResponse"]
    
    Fallback["FallbackSingleModel"]
    
    Phase1 -.-> Fallback
    Phase2 -.-> Fallback
```

**Diagram: Three-Phase Orchestration Pipeline**

The pipeline introduces an **Argument Override** step (Fix F6) to correct the router's tendency to hallucinate training-data paths. Arguments are extracted from the user message and step description using heuristic extraction.

Sources: `[examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md:57-103]()`, `[examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md:159-169]()`

---

## Model Roles and Requirements

### Planner Model (LFM2-24B-A2B)
The planner handles high-level reasoning and final synthesis. It uses a sparse MoE architecture with ~2.3B active parameters per token.

- **Role:** Phase 1 (Plan) and Phase 3 (Synthesize).
- **Format:** LFM bracket syntax (`<|tool_call_start|>[plan.add_step(...)]<|tool_call_end|>`).
- **Configuration:** `orchestrator.planner_model` in `config.yaml`.

### Router Model (LFM2.5-1.2B-Router-FT)
A specialized 1.2B parameter model fine-tuned on 4,314 examples to map natural language steps to specific tool calls.

- **Role:** Phase 2 (Execute).
- **Optimization:** Fine-tuned to 93.0% token accuracy for tool selection.
- **Input:** Receives a text-based numbered list of 15 candidate tools (Fix F1).

Sources: `[examples/localcowork/_models/config.yaml:103-121]()`, `[examples/localcowork/_models/config.yaml:167-176]()`, `[examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md:111-117]()`

---

## Implementation Architecture

The orchestrator bridges "Natural Language Space" to "Code Entity Space" by coordinating several Rust components within the Tauri core.

```mermaid
graph TB
    CM["ConversationManager<br/>(src-tauri/src/agent_core/conversation_manager.rs)"]
    ORC["Orchestrator<br/>(src-tauri/src/agent_core/orchestrator.rs)"]
    PF["ToolPreFilter<br/>(src-tauri/src/agent_core/tool_pre_filter.rs)"]
    TR["ToolRouter<br/>(src-tauri/src/agent_core/tool_router.rs)"]
    INF["InferenceClient<br/>(src-tauri/src/inference/client.rs)"]
    MCP["MCPClient<br/>(src-tauri/src/mcp_client/client.rs)"]
    
    CM -->|"orchestrator.enabled: true"| ORC
    
    subgraph PlanPhase
        ORC -->|"generate_plan()"| INF
        INF -->|"LFM2-24B-A2B (Port 8080)"| Plan["VecExecutionStep"]
    end
    
    Plan --> Execute["execute_steps()"]
    
    subgraph ExecutePhase
        Execute --> PF
        PF -->|"K=15 similarity"| Candidates["CandidateTools"]
        Candidates --> TR
        TR -->|"select_tool()"| INF
        INF -->|"LFM2.5-1.2B-Router (Port 8082)"| ToolCall["ToolSelection"]
        ToolCall --> MCP
    end
    
    MCP -->|"Result"| Results["VecToolResult"]
    Results --> Synth["Phase 3: Synthesize"]
    
    subgraph SynthesizePhase
        Synth --> ORC
        ORC -->|"synthesize_response()"| INF
        INF -->|"Streaming"| Output["FrontendUI"]
    end
```

**Diagram: Code Entity Mapping for Dual-Model Pipeline**

### VRAM Budget (Q4_K_M Quantization)
Running both models simultaneously requires careful memory management on consumer hardware.

| Component | Model | VRAM | Port |
|-----------|-------|------|------|
| **Planner** | LFM2-24B-A2B | ~13 GB | 8080 |
| **Router** | LFM2.5-1.2B-FT | ~1.5 GB | 8082 |
| **Vision (Opt)** | LFM2.5-VL-1.6B | ~1.8 GB | 8081 |
| **Total** | | **~16.3 GB** | |

Sources: `[examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md:119-126]()`, `[examples/localcowork/scripts/start-model.sh:17-25]()`

---

## Critical Fixes for Production Viability

A/B testing revealed several necessary refinements (F1-F11) to make the dual-model approach outperform the single-model baseline.

### F1: Tool Format Alignment
The router model was fine-tuned on text-based tool lists. Sending tools via standard OpenAI JSON parameters caused 0% accuracy because the model had never seen that format. Switching to a text-based system prompt matching the training format improved selection accuracy to 100% for the K=15 set.

### F6: Argument Override
Small models often hallucinate paths from training data (e.g., `example.txt`). The orchestrator extracts real paths from the user message and step description, overriding the router's predicted arguments while preserving non-placeholder values (Fix F10).

### F11: Parallel Step Execution
To reduce latency, independent steps in the plan are executed in parallel. Sequential dependencies are detected by the planner and respected by the orchestrator.

Sources: `[examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md:146-185]()`

---

## Sequence of Operations

```mermaid
sequenceDiagram
    participant User as User
    participant Orchestrator as OrchestratorRust
    participant Planner as Planner24B
    participant Router as Router12B
    participant MCP as MCPServers
    
    User->>Orchestrator: Scan Projects for keys and encrypt them
    Orchestrator->>Planner: generate_plan()
    Planner-->>Orchestrator: plan.add_step(scan secrets), plan.add_step(encrypt found files)
    
    Note over Orchestrator,Router: Step 1 Execution
    Orchestrator->>Router: select_tool(scan secrets) + 15 tool candidates
    Router-->>Orchestrator: security.scan_for_secrets(path="Projects")
    Orchestrator->>MCP: security.scan_for_secrets
    MCP-->>Orchestrator: api.key, config.json
    
    Note over Orchestrator,Router: Step 2 Execution
    Orchestrator->>Router: select_tool(encrypt api.key and config.json)
    Router-->>Orchestrator: security.encrypt_file(path="api.key")
    Orchestrator->>MCP: security.encrypt_file
    MCP-->>Orchestrator: Success
    
    Orchestrator->>Planner: synthesize_response(all results)
    Planner-->>User: I scanned Projects, found 2 keys, and encrypted them.
```

**Diagram: Orchestration Sequence with Tool Selection and Execution**

Sources: `[examples/localcowork/README.md:15-30]()`, `[examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md:57-103]()`

---

## Comparison Summary

| Aspect | Single-Model (Flow A) | Dual-Model (Flow B) |
|--------|-----------------------|---------------------|
| **Primary Model** | LFM2-24B-A2B | LFM2-24B-A2B |
| **Secondary Model** | None | LFM2.5-1.2B-Router-FT |
| **Tool Capacity** | ~20-30 curated | 75+ unfiltered |
| **Latency** | ~390ms (Single Step) | ~2,400ms (Multi-Step Pipeline) |
| **Accuracy (67 tools)** | 80% | 70-75% (with RAG filter) |
| **Complexity** | Low (Single agent loop) | High (Plan-Execute-Synthesize) |
| **Best For** | Fast, single-turn tasks | Complex, multi-step workflows |

Sources: `[examples/localcowork/README.md:99-114]()`, `[examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md:113-126]`, `[examples/localcowork/docs/model-analysis/README.md:23-37]()`

---

# Page: Streaming Generation

# Streaming Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/car-maker-identification/README.md](examples/car-maker-identification/README.md)
- [examples/invoice-parser/README.md](examples/invoice-parser/README.md)
- [examples/invoice-parser/invoices/castlewater1.png](examples/invoice-parser/invoices/castlewater1.png)
- [examples/leap-slogan-example-ios/README.md](examples/leap-slogan-example-ios/README.md)
- [examples/telco-triage-ios/TelcoTriage/Core/Composer/AnswerComposer.swift](examples/telco-triage-ios/TelcoTriage/Core/Composer/AnswerComposer.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoChatDispatcher.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoChatDispatcher.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoStateOperation.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoStateOperation.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoTurnRelationV4Strategy.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoTurnRelationV4Strategy.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatViewModel.swift](examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatViewModel.swift)

</details>



## Purpose and Scope

This page documents the streaming generation architectural pattern used across LFM model deployments to enable real-time, token-by-token text generation. Streaming provides responsive user interfaces by displaying partial results as they are generated, rather than waiting for complete responses.

This pattern is fundamental to local-first applications where user experience depends on immediate feedback, such as CLI tools, mobile apps, and agentic loops.

Sources: [examples/leap-slogan-example-ios/README.md:14-22](), [examples/invoice-parser/README.md:9-14]()

---

## Core Concepts

Streaming generation delivers model output incrementally as tokens are produced, rather than returning the complete response after all processing completes. This pattern transforms the user experience from "loading → complete result" to "partial result → growing result → complete result."

### Benefits of Streaming

| Benefit | Description | Impact |
|---------|-------------|--------|
| **Perceived Performance** | Users see output immediately, even if total time is the same | Reduces perceived latency by 50-80% |
| **Early Termination** | Users can stop generation when they have enough information | Saves compute resources |
| **Progress Feedback** | Users know the system is working, not frozen | Reduces abandonment |
| **Partial Utility** | First tokens are useful before completion | Enables faster decision-making |

Sources: [examples/leap-slogan-example-ios/README.md:14-22]()

---

## Streaming Architecture Overview

The following diagram bridges the high-level generation concept with specific code entities found in the LEAP SDK and llama-cpp implementations.

**Token Flow Architecture**

```mermaid
graph TB
    subgraph "User_Interface"
        UI["ContentView (SwiftUI)"]
        Display["generatedSlogan Buffer"]
    end
    
    subgraph "Application_Layer"
        Handler["SloganViewModel.setupModel"]
        Accumulator["Token Accumulator += chunk"]
    end
    
    subgraph "Inference_Layer"
        Model["LeapSDK.ModelRunner"]
        Conv["LeapSDK.Conversation"]
        Stream["AsyncStream<Response>"]
    end
    
    subgraph "Generation_Loop"
        KV["KV Cache"]
        Sample["Token Sampler"]
        Emit["Response.chunk(text)"]
    end
    
    UI -->|"generateResponse()"| Handler
    Handler -->|"generateResponse()"| Conv
    Conv --> Model
    Model --> KV
    KV --> Sample
    Sample --> Emit
    Emit -->|"yield"| Stream
    Stream -->|"for await"| Handler
    Handler --> Accumulator
    Accumulator -->|"@Observable update"| Display
    Display -->|"render"| UI
    
    Sample -.->|"loop until EOS"| KV
```

Sources: [examples/leap-slogan-example-ios/README.md:26-68](), [examples/leap-slogan-example-ios/README.md:140-156]()

---

## Implementation by Framework

### llama-cpp-python Streaming

The `llama-cpp-python` library provides streaming through the `stream=True` parameter in the `create_chat_completion` method. Responses are delivered as an iterator of delta events.

**Code Pattern:**

```python
stream = model.create_chat_completion(
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": transcript}
    ],
    max_tokens=2048,
    temperature=0.0,
    top_p=0.9,
    stream=True,  # Enable streaming
)

# Collect tokens and print as they arrive
summary_text = ""
for chunk in stream:
    delta = chunk['choices'][0]['delta']
    if 'content' in delta:
        token = delta['content']
        summary_text += token
        console.print(token, end='', highlight=False)
```

**Stream Event Structure:**

| Field | Type | Description |
|-------|------|-------------|
| `choices[0].delta.content` | `str` | The incremental text token |
| `choices[0].finish_reason` | `str` | Present in final event: `"stop"`, `"length"` |

Sources: [examples/invoice-parser/README.md:33-36]()

---

### LEAP SDK Streaming (iOS/Android)

The LEAP SDK uses Swift's `AsyncStream` (iOS) or Kotlin coroutines (Android) to deliver streaming events. The `generateResponse` method returns an asynchronous stream with three event types.

**Sequence Diagram: LEAP SDK Streaming**

```mermaid
sequenceDiagram
    participant App as "SloganViewModel"
    participant SDK as "LeapSDK.Conversation"
    participant Runner as "ModelRunner"
    participant UI as "SwiftUI ContentView"
    
    App->>SDK: generateResponse(message)
    SDK->>Runner: Initialize context
    SDK-->>App: Return AsyncStream<Response>
    
    loop Generation
        Runner->>SDK: Generate Token
        SDK->>App: yield .chunk(text)
        App->>App: Append to generatedSlogan
        App->>UI: Trigger @Observable refresh
    end
    
    Runner->>SDK: End of Sequence
    SDK->>App: yield .complete(usage, info)
    App->>App: isGenerating = false
```

**iOS Swift Pattern:**

```swift
func generateSlogan(for businessType: String) async {
    // ... setup ...
    let stream = conversation.generateResponse(message: userMessage)
    
    do {
        for await response in stream {
            switch response {
            case .chunk(let text):
                generatedSlogan += text // Update @Observable state
                
            case .reasoningChunk(let reasoning):
                print("Reasoning: \(reasoning)")
                
            case .complete(let usage, let completeInfo):
                isGenerating = false
            }
        }
    } catch {
        errorMessage = "Generation failed: \(error.localizedDescription)"
        isGenerating = false
    }
}
```

Sources: [examples/leap-slogan-example-ios/README.md:46-68](), [examples/leap-slogan-example-ios/README.md:140-156]()

---

## Multi-Modal Streaming Patterns

Streaming is not limited to text. In multi-modal contexts, streaming can apply to audio transcription and visual reasoning.

### Audio Streaming (ASR)
In audio applications using `llama-lfm2-audio`, transcription results can be streamed to provide real-time captions. The architecture often involves chunking audio input and processing overlapping segments to maintain grammatical continuity.

**Audio Processing Flow**

```mermaid
graph LR
    subgraph "Input_Stream"
        Mic["Microphone/File"]
        Chunks["Audio Chunks"]
    end

    subgraph "Processing_Engine"
        Encoder["mmproj-audioencoder"]
        LFM_Audio["LFM2-Audio-1.5B"]
        Decoder["audiodecoder"]
    end

    subgraph "Output_Stream"
        ASR["Transcribed Text (Stream)"]
        Clean["LFM2-350M (Text Cleaning)"]
    end

    Mic --> Chunks
    Chunks --> Encoder
    Encoder --> LFM_Audio
    LFM_Audio --> Decoder
    Decoder --> ASR
    ASR --> Clean
```

Sources: [examples/invoice-parser/README.md:33-36]()

---

## Performance Considerations

### KV Cache Management

Maintaining state across tokens is critical for performance. The Key-Value (KV) cache stores past activations so they don't need to be recomputed for each new token. In long-running sessions or CLI tools, the cache should be reset between separate logical requests to prevent context pollution.

```python
# Reset the model state before each inference to clear KV cache
model.reset()
```

### Streaming vs Batch Generation

| Metric | Streaming | Batch |
|--------|-----------|-------|
| **Time to First Token (TTFT)** | ~50-200ms | N/A |
| **Perceived Latency** | Low (immediate feedback) | High (wait for complete) |
| **Cancellation Support** | Yes (stop loop early) | No (wait for complete) |

Sources: [examples/invoice-parser/README.md:33-36]()

---

## Error Handling in Streams

### Stream Interruption Patterns

Streaming introduces unique failure modes, such as partial responses followed by a connection or inference error.

**Python CLI Error Handling:**

```python
try:
    for chunk in stream:
        # process tokens...
except Exception as e:
    console.print(Panel(
        f"[bold red]ERROR processing transcript:[/bold red]\n{e}",
        border_style="red",
        title="Error"
    ))
```

**Mobile SDK Error Handling:**

```swift
} catch {
    errorMessage = "Generation failed: \(error.localizedDescription)"
    isGenerating = false
}
```

Sources: [examples/leap-slogan-example-ios/README.md:140-156]()

---

## Code Entity Reference

### llama-cpp-python Entities

| Entity | Type | Purpose |
|--------|------|---------|
| `llama_cpp.Llama` | Class | Main model interface |
| `create_chat_completion` | Method | Generates text with `stream=True` |
| `model.reset()` | Method | Clears KV cache |

### LEAP SDK Entities (iOS)

| Entity | Type | Purpose |
|--------|------|---------|
| `LeapSDK.ModelRunner` | Class | Manages local model lifecycle [examples/leap-slogan-example-ios/README.md:148]() |
| `LeapSDK.Conversation` | Class | Manages chat history and generation [examples/leap-slogan-example-ios/README.md:149]() |
| `generateResponse()` | Method | Returns `AsyncStream<Response>` |
| `.chunk(String)` | Enum Case | Individual text token event |

Sources: [examples/leap-slogan-example-ios/README.md:140-156]()

---

# Page: Classifier-Guided Deterministic Control

# Classifier-Guided Deterministic Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lfm-encoder-classification/README.md](examples/lfm-encoder-classification/README.md)
- [examples/lfm-encoder-classification/pyproject.toml](examples/lfm-encoder-classification/pyproject.toml)
- [examples/lfm-encoder-classification/train.py](examples/lfm-encoder-classification/train.py)
- [examples/lfm-encoder-classification/uv.lock](examples/lfm-encoder-classification/uv.lock)
- [examples/telco-triage-ios/ARCHITECTURE.md](examples/telco-triage-ios/ARCHITECTURE.md)
- [examples/telco-triage-ios/INTEGRATION_GUIDE.md](examples/telco-triage-ios/INTEGRATION_GUIDE.md)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoPolicyEngine.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoPolicyEngine.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstanding.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstanding.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift](examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnitCorpus.swift](examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnitCorpus.swift)
- [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift](examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift)

</details>



This wiki page documents the **Classifier-Guided Deterministic Control** architectural pattern. The core principle of this pattern is restricting Liquid Foundation Models (LFMs) exclusively to classification, scoring, and feature extraction tasks, while deterministic application code (written in Swift or Python) retains complete ownership of state management, routing, tool gating, safety validation, and response composition. This pattern is exemplified in the repository by the Telco Triage iOS reference application and the LFM2.5-Encoder document classification pipeline.

---

## 1. Architectural Principles and Motivation

In generative AI deployments, entrusting the language model with both reasoning and control flow often introduces unpredictability, prompt injection vulnerabilities, and auditing challenges. The classifier-guided deterministic control pattern addresses this by splitting system responsibilities:

* **Model Role**: Evaluates text inputs into compact, typed classification outcomes (e.g., intent tags, routing lanes, multi-label document classes) with associated confidence scores.
* **Code Role**: Implements strict deterministic control planes, decision lattices ordered by risk, tool registries, and template-based answer composers.

```mermaid
flowchart TD
    NL[""Natural Language Input: 'How do I restart my router?'""] --> LFM[""LFM Backbone & Classifier Heads: TelcoSharedUnderstanding.swift""]
    LFM --> T[""Typed Classification Outcomes: supportIntent, routingLane, piiRisk""]
    T --> Policy[""Deterministic Policy Engine: TelcoPolicyEngine.swift""]
    Policy --> Composer[""Deterministic Answer Composer: DeterministicAnswerComposer""]
    Composer --> Output[""Composed UI State / Action Card""]
```

**Sources:** `examples/telco-triage-ios/ARCHITECTURE.md:9-13()`, `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstanding.swift:32-48()`

---

## 2. Telco Triage: On-Device Understanding and Policy Control

The Telco Triage reference application demonstrates this pattern on mobile devices using an LFM2.5-350M base model paired with task-specific adapter weights and classification heads [examples/telco-triage-ios/ARCHITECTURE.md:111-126](). 

### Pipeline Data Flow and Code Mapping

The following diagram bridges natural language inputs to the specific code entities responsible for processing each step in the Telco Triage architecture:

```mermaid
flowchart TD
    UserMsg[""NaturalLanguage: User Query Support Turn""] --> Session[""TelcoSupportSession""]
    Session --> TurnRel[""TelcoTurnRelationV4Strategy.swift""]
    TurnRel --> SharedClf[""TelcoSharedUnderstanding.swift: TelcoSharedUnderstanding""]
    SharedClf --> Blackboard[""TelcoDialogueBlackboard.swift""]
    Blackboard --> Retriever[""BM25HierarchyRetriever.swift""]
    Retriever --> Policy[""TelcoPolicyEngine.swift: decide()""]
    Policy --> Composer[""DeterministicAnswerComposer""]
    Composer --> UI[""ChatView / Confirmation Card UI""]
```

**Sources:** `examples/telco-triage-ios/ARCHITECTURE.md:39-52()`, `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstanding.swift:32-48()`, `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoPolicyEngine.swift:93-119()`

### Classifier Head Outcomes

The model executes a single forward pass producing confidence-bearing head outcomes encapsulated by `TelcoSharedUnderstanding` [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstanding.swift:32-48](). The `TelcoPolicyThreshold` enum defines conservative minimum confidence floors required before a classifier output can influence system behavior:

```swift
public enum TelcoPolicyThreshold {
    public static let hardDecision: Double = 0.70
    public static let piiBlock: Double = 0.80
    public static let topicScopeOutOfScope: Double = 0.97
}
```

**Sources:** `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstanding.swift:10-23()`

### The Policy Lattice and Risk Asymmetry

`TelcoPolicyEngine` evaluates route selection through a risk-asymmetric decision lattice [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoPolicyEngine.swift:39-58](). Rather than allowing the model to generate free-form text, the policy engine resolves discrete routes (`ComposerRoute`) based on safety, escalation risk, evidence corroboration, and tool availability:

```swift
public static func decide(
    signals: TelcoPolicySignals,
    candidates: [TelcoRetrievalCandidate],
    selectedUnit: RAGUnit?,
    toolRegistry: ToolRegistry,
    aliasMap: ToolAliasMap?
) -> TelcoPolicyResolution
```

**Sources:** `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoPolicyEngine.swift:93-119()`

---

## 3. LFM2.5-Encoder Document Classification

The encoder classification example (`examples/lfm-encoder-classification`) applies the classifier-guided pattern to bidirectional transformer models (`LFM2.5-Encoder-230M` and `LFM2.5-Encoder-350M`) for long-document multi-label classification [examples/lfm-encoder-classification/README.md:7-10]().

### Pipeline Data Flow and Code Mapping

```mermaid
flowchart LR
    Doc[""NaturalLanguage: Long Document / Support Ticket""] --> Tokenizer[""AutoTokenizer: 8k Context Window""]
    Tokenizer --> Encoder[""AutoModel: LFM2.5-Encoder Backbone""]
    Encoder --> Pooling[""Mean Pooling: Token Representations""]
    Pooling --> ClassifierHead[""Linear Classification Head: Multi-Label Logits""]
    ClassifierHead --> Metrics[""compute_metrics(): Binary Cross-Entropy & Threshold Tuning""]
```

**Sources:** `examples/lfm-encoder-classification/README.md:24-36()`, `examples/lfm-encoder-classification/train.py:147-182()`

### Implementation Mechanics in `train.py`

In this workflow, the generative masked language modeling head is unused. Instead, token contextual embeddings are processed via mean pooling and mapped through linear output projections [examples/lfm-encoder-classification/README.md:32-36](). The training script `train.py` handles configuration validation, dataset splitting (`json` or Hugging Face datasets), metric calculation, and threshold optimization [examples/lfm-encoder-classification/train.py:51-182]().

```python
def compute_metrics(
    logits: Any,
    label_ids: Any,
    labels: tuple[str, ...],
    threshold: Any = 0.5,
) -> dict[str, float]:
    logits = np.asarray(logits)
    target = np.asarray(label_ids).astype(int)
    probabilities = 1.0 / (1.0 + np.exp(-np.clip(logits, -30, 30)))
    predicted = (probabilities >= threshold).astype(int)
    ...
```

**Sources:** `examples/lfm-encoder-classification/train.py:147-182()`

---

## 4. Summary of Pattern Benefits

| Dimension | Generative Control | Classifier-Guided Deterministic Control |
| --- | --- | --- |
| **Auditing & Compliance** | Difficult; hallucinated text can trigger actions. | High; every route maps to an explicit Swift/Python branch. |
| **Prompt Injection** | Vulnerable to malicious user input altering behavior. | Resilient; model outputs are restricted to bounded classification labels. |
| **Response Composition** | Unbounded generation; requires complex output parsers. | Template-based composers (`DeterministicAnswerComposer`) drawing from verified RAG units. |

**Sources:** `examples/telco-triage-ios/ARCHITECTURE.md:84-110()`, `examples/lfm-encoder-classification/README.md:32-36()`

---

# Page: Community and Support

# Community and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/audio-transcription-cli/README.md](examples/audio-transcription-cli/README.md)
- [examples/audio-transcription-cli/examples.sh](examples/audio-transcription-cli/examples.sh)
- [examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py](examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/config.py](examples/audio-transcription-cli/src/audio_transcription_cli/config.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py](examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py)
- [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb](finetuning/notebooks/grpo_with_trl_ifstruct.ipynb)

</details>



This document provides technical information about accessing support, engaging with the Liquid AI community, and contributing to the ecosystem. It covers official support channels, community projects, educational resources, and contribution guidelines for the Liquid AI Cookbook.

For information about getting started with the repository itself, see [Getting Started](). For details on specific example applications, see [Example Applications]().

---

## Overview

The Liquid AI Cookbook repository provides multiple channels for support, development, and community interaction. These resources span web infrastructure, model repositories, and local repository scripts.

### Community-to-Code Entity Mapping

The following diagram bridges natural language community entities and support channels with their concrete implementation paths and code entities in the repository.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_DOCS["Official Documentation"]
        NL_PLAYGROUND["Interactive Playground"]
        NL_DISCORD["Community Discord Server"]
        NL_ISSUES["GitHub Bug Reports"]
    end

    subgraph "CodeEntitySpace"
        README["README.md:1-30"]
        FINETUNE["finetuning/scripts/unsloth-sft-lfm2.5.py"]
        EXAMPLES["examples/ directory"]
        WEBGPU_DEMO["examples/vl-webgpu-demo/"]
    end

    NL_DOCS -->|"References API specs"| README
    NL_PLAYGROUND -->|"Demonstrates inference in"| EXAMPLES
    NL_DISCORD -->|"Drives pull requests via"| README
    NL_ISSUES -->|"Tracks code bugs in"| FINETUNE
    README -->|"Links models to"| WEBGPU_DEMO
```

Sources: [README.md:1-30](), [finetuning/scripts/unsloth-sft-lfm2.5.py:1-39]()

---

## Official Support Channels

### Documentation
Technical documentation is hosted at `docs.liquid.ai` and covers model specifications, API references, and deployment guides.
Sources: [README.md:9]()

### Playground
The Liquid AI Playground (`playground.liquid.ai`) provides an interactive environment for testing LFM models (`Base`, `Instruct`, `Thinking`, `Tool`) without local setup.
Sources: [README.md:8]()

### LEAP SDK Documentation
Mobile-specific documentation at `leap.liquid.ai` covers the LEAP Edge SDK for Android (`Kotlin`) and iOS (`Swift`) integration.
Sources: [README.md:10,61]()

### Discord Community
The official Discord server (`discord.com/invite/liquid-ai`) provides real-time support, announcements, and direct engineering access.
Sources: [README.md:13,29](), [examples/vl-webgpu-demo/README.md:3](), [examples/audio-webgpu-demo/README.md:3]()

---

## Community Engagement and Built-with-LFM Projects

### Technical Deep Dives
Regular recorded sessions cover advanced implementation topics, walking contributors through code layout and inference tuning.
Sources: [README.md:27]()

### Built with LFM and Community Projects
The repository tracks third-party applications and community projects that integrate LFM models as an inference backend:
- **Third-Party Apps**: Commercial or external integrations powered by LFM models [README.md:25]().
- **Community Projects**: Open-source contributions and community-led implementations [README.md:26]().

Sources: [README.md:25-26]()

---

## Contribution Guidelines and Workflow

### Contribution Architecture

The contribution lifecycle moves from natural language task definitions to code modifications, script validations, and pull request integration.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_IDEA["Feature Proposal / Bug Fix"]
        NL_REVIEW["Maintainer Review"]
    end

    subgraph "CodeEntitySpace"
        FORK["git clone / fork repo<br/>README.md:28"]
        DEV["Implement Script<br/>finetuning/scripts/"]
        TEST["Run Validation<br/>torch.cuda.is_available()"]
        PR["Submit Pull Request<br/>README.md:28"]
    end

    NL_IDEA --> FORK
    FORK --> DEV
    DEV --> TEST
    TEST --> PR
    PR --> NL_REVIEW
```

Sources: [README.md:28](), [finetuning/scripts/unsloth-sft-lfm2.5.py:58-70]()

### Adding a Fine-Tuning Script
When contributing fine-tuning examples, scripts must conform to the architectural pattern established in `finetuning/scripts/unsloth-sft-lfm2.5.py`.

Key requirements for new scripts:
- **Dependency Management**: Use inline script metadata for `uv` compatibility [finetuning/scripts/unsloth-sft-lfm2.5.py:1-12]().
- **Argument Parsing**: Implement `parse_args()` to handle model paths, datasets, and training hyperparameters [finetuning/scripts/unsloth-sft-lfm2.5.py:72-212]().
- **Hardware Validation**: Include checks for CUDA availability using `check_cuda()` and `torch.cuda.is_available()` [finetuning/scripts/unsloth-sft-lfm2.5.py:58-70]().
- **Documentation**: Provide clear CLI examples in the docstring for local and cloud execution [finetuning/scripts/unsloth-sft-lfm2.5.py:19-39]().

Sources: [finetuning/scripts/unsloth-sft-lfm2.5.py:1-212]()

### Contributing WebGPU Demos
WebGPU demos should follow the modular structure found in the `vl-webgpu-demo`:
- **Inference Pipeline**: Logic separated into `infer.js` and `webgpu-inference.js` [examples/vl-webgpu-demo/README.md:132-135]().
- **Configuration**: Model URLs and quantization options in `config.js` [examples/vl-webgpu-demo/README.md:131]().
- **Build System**: Use `Vite` for bundling and `npm` for task management [examples/vl-webgpu-demo/README.md:126,143-168]().

Sources: [examples/vl-webgpu-demo/README.md:124-168]()

---

## Support Resources Matrix

| Need | Primary Channel | Implementation Pointer |
|------|----------------|-------------------|
| Model API questions | Documentation | [README.md:9]() |
| Bug reports | GitHub Issues | [README.md:29]() |
| Fine-tuning help | Discord / Scripts | [finetuning/scripts/unsloth-sft-lfm2.5.py:1-39]() |
| Model testing | Playground | [README.md:8]() |
| Mobile SDK help | LEAP docs | [README.md:10,61]() |
| Community Showcase | Discord / README | [README.md:26]() |
| WebGPU/Browser help | Hugging Face Spaces | [examples/vl-webgpu-demo/README.md:9]() |

Sources: [README.md:8-13,25-30](), [examples/vl-webgpu-demo/README.md:1-10]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/audio-transcription-cli/README.md](examples/audio-transcription-cli/README.md)
- [examples/audio-transcription-cli/examples.sh](examples/audio-transcription-cli/examples.sh)
- [examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py](examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/config.py](examples/audio-transcription-cli/src/audio_transcription_cli/config.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py](examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py)
- [examples/lfm-encoder-classification/README.md](examples/lfm-encoder-classification/README.md)
- [examples/lfm-encoder-classification/pyproject.toml](examples/lfm-encoder-classification/pyproject.toml)
- [examples/lfm-encoder-classification/train.py](examples/lfm-encoder-classification/train.py)
- [examples/lfm-encoder-classification/uv.lock](examples/lfm-encoder-classification/uv.lock)
- [examples/telco-triage-ios/ARCHITECTURE.md](examples/telco-triage-ios/ARCHITECTURE.md)
- [examples/telco-triage-ios/INTEGRATION_GUIDE.md](examples/telco-triage-ios/INTEGRATION_GUIDE.md)
- [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift](examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnitCorpus.swift](examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnitCorpus.swift)
- [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift](examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift)
- [examples/vision-capabilities/lfm25_vl_image_understanding.ipynb](examples/vision-capabilities/lfm25_vl_image_understanding.ipynb)
- [finetuning/notebooks/dpo_with_trl.ipynb](finetuning/notebooks/dpo_with_trl.ipynb)
- [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb](finetuning/notebooks/grpo_for_verifiable_tasks.ipynb)
- [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb](finetuning/notebooks/grpo_with_trl_ifstruct.ipynb)
- [finetuning/notebooks/sft_for_vision_language_model.ipynb](finetuning/notebooks/sft_for_vision_language_model.ipynb)
- [finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb](finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb)

</details>



This page provides definitions for codebase-specific terms, architectural concepts, and domain-specific jargon used throughout the Liquid AI Cookbook. It serves as a technical reference for onboarding engineers to understand how these concepts map to the implementation.

## Core Model Concepts

### LFM (Liquid Foundation Model)
The primary model family developed by Liquid AI. These models are characterized by their efficiency and performance on edge devices [README.md:17-18](). They include variants for text, vision-language (VL), and audio processing [README.md:35-56]().

### LFM-VL (Vision-Language Model)
A variant of LFM designed for multi-modal tasks involving images and text.
*   **Implementation:** Examples include `LFM2-VL-3B` for invoice parsing [README.md:37]() and `LFM2.5-VL-1.6B` for real-time video captioning [README.md:54]().
*   **Data Flow:** Typically processes query, image, and response tokens [finetuning/notebooks/sft_for_vision_language_model.ipynb:1-21]().

### LFM-Audio
A multi-modal variant capable of Automatic Speech Recognition (ASR), Text-to-Speech (TTS), and interleaved audio-text conversation [README.md:53]().
*   **Implementation:** `LFM2.5-Audio-1.5B` is frequently used with `llama.cpp` or WebGPU [README.md:38,53]().

### Thinking / Reasoning Models
Models optimized for Chain-of-Thought (CoT) reasoning, often denoted with the `-Thinking` suffix.
*   **Implementation:** `LFM2.5-1.2B-Thinking` [README.md:39,55]().

Sources: [README.md:17-56](), [finetuning/notebooks/sft_for_vision_language_model.ipynb:1-21]()

---

## Technical & Deployment Jargon

### LEAP Edge SDK
A specialized SDK for deploying LFMs on mobile and edge devices (Android/iOS), designed to make local deployment as simple as calling a cloud LLM API endpoint [README.md:59-61]().

### GGUF
The binary file format used by `llama.cpp` for model weights. It is the standard format for local inference in this repository [examples/audio-transcription-cli/README.md:94]().
*   **Code Pointer:** `LFM2.5-Audio-1.5B-GGUF` and `LFM2-1.2B-Tool-GGUF` are common identifiers [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:18]().

### WebGPU
A modern browser API for GPU acceleration. Used in this codebase to run models entirely in-browser without server-side inference [README.md:46-48]().
*   **Implementation:** Utilizes ONNX Runtime Web and WebGPU backends [README.md:46-48]().

### Quantization
The process of reducing model weight precision (e.g., to 4-bit or 8-bit) to save memory and increase speed on consumer hardware [examples/audio-transcription-cli/README.md:59-64]().
*   **Code Pointer:** Quantization patterns like `Q8_0` or `Q4_0` appear in download scripts and CLI arguments [examples/audio-transcription-cli/README.md:66-70]().

Sources: [README.md:46-61](), [examples/audio-transcription-cli/README.md:59-94](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:18-31]()

---

## Agentic & Tooling Concepts

### MCP (Model Context Protocol)
An open standard for connecting AI models to data sources and tools.
*   **Implementation:** Used in desktop and agent workflows to manage structured server tools [README.md:41]().
*   **Key Concepts:** Dual-model orchestration, server-client bridge, and secure local tool execution [README.md:41]().

### Tool Calling / Function Calling
The ability of a model to output a structured request (usually JSON) to execute a specific function or tool [README.md:39]().
*   **Code Pointer:** Integrated into local runtimes and agent loops [README.md:39-42]().

### GRPO (Group Relative Policy Optimization)
A reinforcement learning algorithm used to fine-tune models for verifiable tasks like math or coding by comparing groups of model outputs [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:1-25]().

### Classifier Head
Small linear projections over the LFM hidden state used to make specific decisions (e.g., routing, intent) in a single forward pass [examples/telco-triage-ios/ARCHITECTURE.md:74-75]().
*   **Implementation:** `ClassifierHead.swift` handles the loading and inference of these weights on iOS [examples/telco-triage-ios/ARCHITECTURE.md:138]().

Sources: [README.md:39-42](), [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:1-25](), [examples/telco-triage-ios/ARCHITECTURE.md:74-138]()

---

## System Architecture Diagrams

### Local Inference Stack (Audio/Tooling)
This diagram bridges high-level demo requirements to the specific code entities involved in audio and tool-calling execution flows.

```mermaid
graph TD
    subgraph "User_Interface_Space"
        "UserVoice"["User Voice Input"]
        "CockpitUI"["Client Frontend UI"]
    end

    subgraph "Code_Entity_Space_(Python/C++)"
        "AudioServer"["llama-liquid-audio-server"]
        "ToolRuntime"["ToolCallingRuntime"]
        "LlamaServer"["llama-server (binary)"]
    end

    subgraph "Model_Space_(GGUF)"
        "AudioModel"["LFM2.5-Audio-1.5B-GGUF"]
        "ToolModel"["LFM2-1.2B-Tool-GGUF"]
    end

    "UserVoice" --> "AudioServer"
    "AudioServer" -- "STT Result" --> "CockpitUI"
    "CockpitUI" -- "WebSocket Message" --> "ToolRuntime"
    "ToolRuntime" -- "completion()" --> "LlamaServer"
    "LlamaServer" -- "Inference" --> "ToolModel"
    "AudioServer" -- "Inference" --> "AudioModel"
    "ToolRuntime" -- "FunctionCall" --> "CockpitUI"
```
Sources: [examples/audio-transcription-cli/README.md:92-108](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:18-68]()

### Telco Triage Edge Architecture
This diagram maps the iOS implementation of the local-first support assistant from natural language space to code and weight entities.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "UserQuery"["User Message Input"]
    end

    subgraph "Code_Entity_Space_(Swift/LFM)"
        "LFMEngine"["LFMEngine"]
        "CLFHead"["ClassifierHead.swift"]
        "DecisionVector"["TelcoDecisionVector"]
        "ToolExecutor"["ToolExecutor"]
    end

    subgraph "Weight_Space"
        "BaseGGUF"["lfm25-350m-base-Q4_K_M.gguf"]
        "ClfWeights"["Classifier Weights Bin"]
    end

    "UserQuery" --> "LFMEngine"
    "LFMEngine" --> "BaseGGUF"
    "LFMEngine" --> "CLFHead"
    "CLFHead" --> "ClfWeights"
    "CLFHead" -- "Linear Projection" --> "DecisionVector"
    "DecisionVector" -- "lane: local_tool" --> "ToolExecutor"
```
Sources: [examples/telco-triage-ios/INTEGRATION_GUIDE.md:37-51](), [examples/telco-triage-ios/ARCHITECTURE.md:41-83]()

---

## Fine-Tuning Terminology

### SFT (Supervised Fine-Tuning)
The process of training a model on a labeled dataset of instruction-response pairs to increase task-specific accuracy [finetuning/notebooks/sft_for_vision_language_model.ipynb:9-17]().

### Unsloth
A library used for memory-efficient fine-tuning, providing accelerated training and reduced VRAM usage on consumer GPUs [finetuning/notebooks/sft_for_vision_language_model.ipynb:93-102]().
*   **Code Pointer:** `FastVisionModel` patches and Unsloth integration helpers [finetuning/notebooks/sft_for_vision_language_model.ipynb:120-134]().

### LoRA / QLoRA
Parameter-efficient fine-tuning techniques that only train a small subset of adapter weights while keeping the base model frozen [finetuning/notebooks/sft_for_vision_language_model.ipynb:142-168]().
*   **Configuration:** Configured via rank, alpha, and target module flags [finetuning/notebooks/sft_for_vision_language_model.ipynb:165-175]().

### CPT (Continued Pre-Training)
Training a base model on a large corpus of domain-specific text to improve its foundational knowledge without requiring instruction-tuning labels.

Sources: [finetuning/notebooks/sft_for_vision_language_model.ipynb:9-178]()

---

## Glossary Table

| Term | Definition | Code/File Reference |
| :--- | :--- | :--- |
| **STT** | Speech-to-Text (Transcription) | [examples/audio-transcription-cli/README.md:98-108]() |
| **TTS** | Text-to-Speech (Synthesis) | [examples/audio-transcription-cli/README.md:110-121]() |
| **uv** | Python package and project manager | [examples/lfm-encoder-classification/pyproject.toml:1-25]() |
| **MoE** | Mixture of Experts (Sparsity architecture) | [README.md:41]() |
| **A2B** | Architecture-to-Bits (specific LFM variant) | [README.md:41]() |
| **Audit Trail** | Local log of all tool executions for security | [README.md:41]() |
| **JSONL** | JSON Lines format for dataset serialization | [examples/lfm-encoder-classification/README.md:67-72]() |

Sources: [README.md:41](), [examples/audio-transcription-cli/README.md:98-121](), [examples/lfm-encoder-classification/pyproject.toml:1-25](), [examples/lfm-encoder-classification/README.md:67-72]()