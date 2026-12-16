<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · page 2 Getting Started · fetched 2026-11-26 -->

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

