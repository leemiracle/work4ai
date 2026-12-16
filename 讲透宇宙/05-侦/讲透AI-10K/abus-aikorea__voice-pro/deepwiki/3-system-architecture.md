<!-- source: DeepWiki mcp.deepwiki.com · repo abus-aikorea/voice-pro · page 3 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [requirements-voice-cpu.txt](requirements-voice-cpu.txt)
- [requirements-voice-gpu.txt](requirements-voice-gpu.txt)
- [src/aicover/mdx.py](src/aicover/mdx.py)

</details>



## Purpose and Scope

This document describes the high-level architecture of Voice-Pro, a comprehensive AI-powered multimedia processing platform. It explains the system's layered design, core components, technology stack, and how different parts interact to deliver speech recognition, translation, and text-to-speech capabilities.

For detailed information about specific subsystems, see:
- Processing pipeline mechanics: [Processing Pipeline](#3.1)
- AI model implementations: [AI Model Ecosystem](#3.2)
- Package dependencies: [Python Dependencies](#3.3)
- Model storage structure: [Model Storage and Management](#3.4)

**Sources:** [README.md:1-571](), [docs/README.eng.md:1-568]()

---

## Layered Architecture

Voice-Pro is organized into four distinct architectural layers, each with specific responsibilities:

```mermaid
graph TB
    subgraph "Layer 1: User Interface"
        Browser["Web Browser<br/>localhost:7870"]
        CLI["Command Line Scripts<br/>configure.bat/sh<br/>start.bat/sh<br/>update.bat/sh<br/>uninstall.bat/sh"]
    end
    
    subgraph "Layer 2: Application Services - Gradio WebUI"
        DubbingStudio["Dubbing Studio Tab<br/>All-in-one workflow"]
        WhisperCaption["Whisper Caption Tab<br/>Subtitle generation"]
        TranslateTab["Translation Tab<br/>100+ languages"]
        SpeechGenTab["Speech Generation Tab<br/>TTS engines"]
    end
    
    subgraph "Layer 3: Processing Pipeline"
        MediaProc["Media Acquisition<br/>yt-dlp, ffmpeg"]
        AudioSep["Audio Separation<br/>demucs, MDX-NET"]
        STT["Speech-to-Text<br/>Whisper variants"]
        Translation["Translation<br/>deep-translator, spaCy"]
        TTS["Text-to-Speech<br/>5 TTS engines"]
    end
    
    subgraph "Layer 4: Infrastructure and AI Models"
        Runtime["Python 3.10.15<br/>torch 2.5.1+cu124<br/>gradio 5.14.0"]
        GPU["NVIDIA GPU<br/>CUDA 12.4<br/>CUDAExecutionProvider"]
        Models["AI Models<br/>openai-whisper<br/>faster-whisper<br/>whisper-timestamped<br/>whisperX<br/>F5-TTS<br/>E2-TTS<br/>CosyVoice<br/>kokoro<br/>edge-tts"]
        Storage["Model Storage<br/>20GB+ required<br/>.safetensors format"]
    end
    
    Browser --> DubbingStudio
    Browser --> WhisperCaption
    Browser --> TranslateTab
    Browser --> SpeechGenTab
    CLI --> Runtime
    
    DubbingStudio --> MediaProc
    DubbingStudio --> AudioSep
    DubbingStudio --> STT
    DubbingStudio --> Translation
    DubbingStudio --> TTS
    
    WhisperCaption --> STT
    TranslateTab --> Translation
    SpeechGenTab --> TTS
    
    MediaProc --> Runtime
    AudioSep --> Runtime
    AudioSep --> GPU
    STT --> Runtime
    STT --> GPU
    Translation --> Runtime
    TTS --> Runtime
    TTS --> GPU
    
    Runtime --> Models
    Runtime --> Storage
    Models --> GPU
```

**Layer 1 - User Interface:** Provides access through a web browser (Gradio interface on port 7870) and command-line scripts for system management.

**Layer 2 - Application Services:** Four specialized Gradio tabs provide different workflows, with Dubbing Studio acting as the comprehensive orchestrator.

**Layer 3 - Processing Pipeline:** Five core processing stages transform input media through sequential operations.

**Layer 4 - Infrastructure:** Python runtime, PyTorch framework, CUDA GPU acceleration, AI models, and persistent storage.

**Sources:** [README.md:10-11](), [README.md:79-84](), [README.md:416-422]()

---

## Core Components and Code Entities

### Runtime Environment Components

```mermaid
graph LR
    subgraph "Python Environment"
        VenvDir["installer_files/<br/>venv directory"]
        RequirementsGPU["requirements-voice-gpu.txt<br/>~60 packages"]
        RequirementsCPU["requirements-voice-cpu.txt<br/>~60 packages"]
    end
    
    subgraph "Core Frameworks"
        PyTorch["torch==2.5.1+cu124<br/>torchvision==0.20.1+cu124<br/>torchaudio==2.5.1+cu124"]
        Gradio["gradio==5.14.0<br/>Web UI framework"]
        ONNX["onnxruntime-gpu==1.20.1<br/>Model inference"]
        CUDNN["nvidia-cudnn-cu12==8.9.7.29<br/>GPU acceleration"]
    end
    
    subgraph "Execution Providers"
        CUDAProvider["CUDAExecutionProvider<br/>GPU inference"]
        CPUProvider["CPUExecutionProvider<br/>CPU fallback"]
    end
    
    RequirementsGPU --> PyTorch
    RequirementsGPU --> Gradio
    RequirementsGPU --> ONNX
    RequirementsGPU --> CUDNN
    RequirementsCPU --> Gradio
    
    ONNX --> CUDAProvider
    ONNX --> CPUProvider
    PyTorch --> CUDAProvider
```

The system uses a Python virtual environment created in `installer_files/` directory during first run. Two separate requirements files support GPU and CPU configurations:

- **GPU configuration:** [requirements-voice-gpu.txt:56-59]() specifies PyTorch with CUDA 12.4 support
- **CPU configuration:** [requirements-voice-cpu.txt:55-58]() uses standard PyTorch without CUDA extensions

**Sources:** [requirements-voice-gpu.txt:1-83](), [requirements-voice-cpu.txt:1-81](), [README.md:146]()

### Audio Separation Component - MDX-NET

```mermaid
graph TB
    subgraph "MDX-NET Implementation"
        MDXClass["MDX class<br/>src/aicover/mdx.py"]
        MDXModel["MDXModel class<br/>src/aicover/mdx.py:28-64"]
        ONNXSession["ort.InferenceSession<br/>src/aicover/mdx.py:92,98"]
    end
    
    subgraph "Processing Methods"
        SegmentMethod["segment()<br/>mdx.py:120-168"]
        PadWave["pad_wave()<br/>mdx.py:170-198"]
        ProcessWave["process_wave()<br/>mdx.py:230-265"]
        STFTMethod["stft()<br/>mdx.py:46-52"]
        ISTFTMethod["istft()<br/>mdx.py:54-63"]
    end
    
    subgraph "Device Selection"
        GPUDevice["torch.device('cuda:0')<br/>mdx.py:74"]
        CUDACheck["torch.cuda.is_available()<br/>mdx.py:74"]
        ORTDevice["ort.get_device()<br/>mdx.py:100"]
    end
    
    MDXClass --> MDXModel
    MDXClass --> ONNXSession
    ONNXSession --> GPUDevice
    ONNXSession --> CUDACheck
    GPUDevice --> ORTDevice
    
    MDXModel --> STFTMethod
    MDXModel --> ISTFTMethod
    ProcessWave --> SegmentMethod
    ProcessWave --> PadWave
    ProcessWave --> STFTMethod
    ProcessWave --> ISTFTMethod
```

The MDX-NET audio separation system is implemented in [src/aicover/mdx.py:1-266](). Key components:

- **MDXModel class:** [src/aicover/mdx.py:28-64]() defines STFT parameters (n_fft, hop, dim_f, dim_t) and implements forward/inverse transforms
- **MDX class:** [src/aicover/mdx.py:66-266]() manages ONNX runtime sessions and processing pipeline
- **Device selection:** [src/aicover/mdx.py:74]() automatically detects CUDA availability
- **ONNX session creation:** [src/aicover/mdx.py:82-98]() configures CUDAExecutionProvider or CPUExecutionProvider based on hardware

The implementation uses ONNX Runtime for efficient inference: [src/aicover/mdx.py:10]() imports `onnxruntime as ort`, and session configuration at [src/aicover/mdx.py:88-92]() sets GPU-specific options when CUDA is available.

**Sources:** [src/aicover/mdx.py:1-266](), [requirements-voice-gpu.txt:81-82]()

---

## Dependency Architecture

### Package Organization by Function

```mermaid
graph TB
    subgraph "Speech Recognition Packages"
        WhisperBase["openai-whisper==20240930"]
        FasterWhisper["faster-whisper==1.1.0"]
        WhisperX["whisperx==3.3.1"]
        WhisperTS["whisper-timestamped==1.15.8"]
    end
    
    subgraph "TTS and Voice Cloning"
        EdgeTTS["edge-tts"]
        F5TTS["f5-tts==1.0.8"]
        Kokoro["kokoro"]
        Misaki["misaki[en]<br/>misaki[ja]<br/>misaki[zh]"]
    end
    
    subgraph "Audio Processing"
        Demucs["demucs==4.0.1"]
        LibRosa["librosa==0.10.1"]
        SoundFile["soundfile"]
        SoundCard["soundcard"]
        PyDub["pydub==0.25.1"]
        PyWorld["pyworld==0.3.4"]
        FFmpegPython["ffmpeg-python==0.2.0"]
    end
    
    subgraph "Translation and NLP"
        DeepTranslator["deep-translator"]
        SpaCy["spacy==3.7.5"]
        Lingua["lingua-language-detector"]
        AzureTranslator["azure-ai-translation-text==1.0.0b1"]
        AzureSpeech["azure-cognitiveservices-speech"]
    end
    
    subgraph "Media Download"
        YTDLP["yt-dlp==2025.11.12"]
        PySubs2["pysubs2"]
    end
    
    subgraph "ML Infrastructure"
        HFHub["huggingface-hub==0.27.1"]
        ModelScope["modelscope==1.15.0"]
        Diffusers["diffusers==0.29.0"]
        Conformer["conformer==0.3.2"]
        Lightning["lightning==2.2.4"]
    end
    
    subgraph "Supporting Libraries"
        Gradio["gradio==5.14.0"]
        NumPy["numpy<2"]
        Pandas["pandas==1.5.0"]
        Matplotlib["matplotlib"]
        TQDM["tqdm"]
        JSON5["json5"]
    end
```

Voice-Pro integrates approximately 60 Python packages organized into functional categories:

| Category | Key Packages | Purpose |
|----------|--------------|---------|
| **Speech Recognition** | openai-whisper, faster-whisper, whisperx, whisper-timestamped | Four Whisper implementations with different optimization strategies |
| **TTS Engines** | edge-tts, f5-tts, kokoro, misaki | Text-to-speech with voice cloning capabilities |
| **Audio Processing** | demucs, librosa, soundfile, pydub | Audio separation, analysis, I/O operations |
| **Translation/NLP** | deep-translator, spacy, lingua-language-detector | 100+ language translation and linguistic processing |
| **Media Acquisition** | yt-dlp, pysubs2 | YouTube downloads and subtitle parsing |
| **ML Framework** | huggingface-hub, modelscope, diffusers | Model repository access and diffusion models |
| **Web UI** | gradio | Complete web interface framework |

**GPU vs CPU Dependencies:**
- GPU version [requirements-voice-gpu.txt:56-59]() includes PyTorch with CUDA 12.4 and `onnxruntime-gpu`
- GPU version [requirements-voice-gpu.txt:79]() uses `spacy[cuda12x]` for GPU-accelerated NLP
- CPU version [requirements-voice-cpu.txt:56-58]() omits CUDA-specific packages

**Sources:** [requirements-voice-gpu.txt:1-83](), [requirements-voice-cpu.txt:1-81]()

---

## Data Flow Through System Layers

### Complete Processing Pipeline

```mermaid
flowchart TD
    Input["Input Media<br/>YouTube URL or Local File"]
    
    subgraph "Media Acquisition Layer"
        YTDLP_Process["yt-dlp download<br/>yt-dlp==2025.11.12"]
        FFmpeg_Extract["FFmpeg audio extraction<br/>ffmpeg-python==0.2.0"]
    end
    
    subgraph "Audio Preprocessing Layer"
        Denoise_Select["Denoise Level<br/>0: None<br/>1: Light<br/>2: Heavy (8GB+ VRAM)"]
        Demucs_Sep["demucs==4.0.1<br/>Voice separation"]
        MDX_Sep["MDX-NET via ONNX<br/>Vocal isolation"]
    end
    
    subgraph "Speech Recognition Layer"
        Model_Select["Whisper Model Selection<br/>tiny/base/small/medium/large"]
        Compute_Select["Compute Type<br/>float16/float32/int8"]
        STT_Process["Speech-to-Text Processing<br/>Timestamped transcription"]
    end
    
    subgraph "Translation Layer"
        Lang_Detect["lingua-language-detector<br/>Auto language detection"]
        Spacy_Segment["spacy==3.7.5<br/>Sentence segmentation"]
        Translate_Process["deep-translator<br/>100+ languages"]
    end
    
    subgraph "TTS Layer"
        TTS_Select["TTS Engine Selection"]
        Edge_TTS["edge-tts<br/>400+ voices"]
        F5_TTS["f5-tts==1.0.8<br/>Zero-shot cloning"]
        Kokoro_TTS["kokoro<br/>HF Arena #2"]
    end
    
    subgraph "Post-Processing Layer"
        Audio_Mix["Audio mixing<br/>pydub, soundfile"]
        Video_Merge["Video merging<br/>ffmpeg"]
        Export["Export<br/>WAV/FLAC/MP3/SRT/ASS"]
    end
    
    Input --> YTDLP_Process
    Input --> FFmpeg_Extract
    YTDLP_Process --> FFmpeg_Extract
    FFmpeg_Extract --> Denoise_Select
    
    Denoise_Select -->|Level 0-1| STT_Process
    Denoise_Select -->|Level 2| Demucs_Sep
    Denoise_Select -->|Level 2| MDX_Sep
    Demucs_Sep --> STT_Process
    MDX_Sep --> STT_Process
    
    STT_Process --> Model_Select
    Model_Select --> Compute_Select
    Compute_Select --> Lang_Detect
    
    Lang_Detect --> Spacy_Segment
    Spacy_Segment --> Translate_Process
    
    Translate_Process --> TTS_Select
    TTS_Select --> Edge_TTS
    TTS_Select --> F5_TTS
    TTS_Select --> Kokoro_TTS
    
    Edge_TTS --> Audio_Mix
    F5_TTS --> Audio_Mix
    Kokoro_TTS --> Audio_Mix
    
    Audio_Mix --> Video_Merge
    Video_Merge --> Export
```

The data flow demonstrates the sequential transformation of input media through seven processing layers:

1. **Media Acquisition:** [requirements-voice-gpu.txt:20]() specifies `yt-dlp==2025.11.12` for downloads, [requirements-voice-gpu.txt:10]() uses `ffmpeg-python==0.2.0` for extraction

2. **Audio Preprocessing:** Denoise level 2 requires 8GB+ VRAM and uses [requirements-voice-gpu.txt:12]() `demucs==4.0.1` and MDX-NET via [requirements-voice-gpu.txt:81]() `onnxruntime-gpu==1.20.1`

3. **Speech Recognition:** Four Whisper variants [requirements-voice-gpu.txt:5-8]() provide options for quality vs. speed tradeoffs with different compute types

4. **Translation:** [requirements-voice-gpu.txt:38]() `lingua-language-detector` detects source language, [requirements-voice-gpu.txt:79]() `spacy[cuda12x]==3.7.5` segments sentences, [requirements-voice-gpu.txt:36]() `deep-translator` translates

5. **TTS Synthesis:** Three main engines [requirements-voice-gpu.txt:34]() `edge-tts`, [requirements-voice-gpu.txt:54]() `f5-tts==1.0.8`, [requirements-voice-gpu.txt:74]() `kokoro` generate speech

6. **Post-Processing:** [requirements-voice-gpu.txt:52]() `pydub==0.25.1` and [requirements-voice-gpu.txt:41]() `soundfile` handle audio mixing

**Sources:** [requirements-voice-gpu.txt:5-54](), [README.md:233-250]()

---

## Infrastructure Layer Components

### GPU and CUDA Configuration

```mermaid
graph TB
    subgraph "Hardware Detection"
        GPUDetect["configure.bat/sh<br/>NVIDIA GPU detection"]
        CUDAInstall["CUDA 12.4 installation"]
    end
    
    subgraph "PyTorch Configuration"
        TorchGPU["torch==2.5.1+cu124<br/>requirements-voice-gpu.txt:57"]
        TorchVisionGPU["torchvision==0.20.1+cu124<br/>requirements-voice-gpu.txt:58"]
        TorchAudioGPU["torchaudio==2.5.1+cu124<br/>requirements-voice-gpu.txt:59"]
        TorchIndex["--extra-index-url<br/>download.pytorch.org/whl/cu124"]
    end
    
    subgraph "ONNX Runtime GPU Support"
        ONNXRuntimeGPU["onnxruntime-gpu==1.20.1<br/>requirements-voice-gpu.txt:81"]
        CUDNN["nvidia-cudnn-cu12==8.9.7.29<br/>requirements-voice-gpu.txt:82"]
        CUDAProvider["CUDAExecutionProvider<br/>src/aicover/mdx.py:92"]
    end
    
    subgraph "Device Selection in Code"
        TorchDevice["torch.device('cuda:0')<br/>if torch.cuda.is_available()"]
        ORTProviders["providers=['CUDAExecutionProvider',<br/>'CPUExecutionProvider']"]
    end
    
    GPUDetect --> CUDAInstall
    CUDAInstall --> TorchIndex
    TorchIndex --> TorchGPU
    TorchIndex --> TorchVisionGPU
    TorchIndex --> TorchAudioGPU
    
    TorchGPU --> TorchDevice
    CUDAInstall --> ONNXRuntimeGPU
    ONNXRuntimeGPU --> CUDNN
    ONNXRuntimeGPU --> CUDAProvider
    CUDAProvider --> ORTProviders
```

The infrastructure layer manages GPU resources through multiple components:

**Installation Phase:**
- `configure.bat` (Windows) or `configure.sh` (Mac/Linux) detects NVIDIA GPU presence
- If detected, installs CUDA 12.4 toolkit
- Subsequent `start.bat`/`start.sh` installs GPU-specific Python packages

**PyTorch GPU Stack:**
[requirements-voice-gpu.txt:56-59]() specifies PyTorch 2.5.1 with CUDA 12.4 support using the `--extra-index-url` directive for CUDA-enabled wheels.

**ONNX Runtime GPU Configuration:**
[requirements-voice-gpu.txt:81-82]() includes `onnxruntime-gpu` and `nvidia-cudnn-cu12` for GPU-accelerated model inference. The MDX implementation [src/aicover/mdx.py:82-92]() configures ONNX sessions with CUDAExecutionProvider when available.

**Device Selection Logic:**
```python
# From src/aicover/mdx.py:74
self.device = torch.device('cuda:0') if torch.cuda.is_available() else torch.device('cpu')
```

[src/aicover/mdx.py:100]() logs the selected device: `logger.debug(f'MDX onnx device is {ort.get_device()}')`

**Sources:** [requirements-voice-gpu.txt:56-82](), [src/aicover/mdx.py:74-100](), [README.md:439-442]()

---

## Component Interaction Patterns

### Model Loading and Inference Pattern

```mermaid
sequenceDiagram
    participant User as "User/Gradio UI"
    participant Pipeline as "Processing Pipeline"
    participant HFHub as "huggingface_hub<br/>requirements-voice-gpu.txt:26"
    participant ModelScope as "modelscope<br/>requirements-voice-gpu.txt:68"
    participant LocalStorage as "model/ directory<br/>20GB+ .safetensors"
    participant ONNXRuntime as "onnxruntime-gpu<br/>requirements-voice-gpu.txt:81"
    participant PyTorch as "torch 2.5.1+cu124<br/>requirements-voice-gpu.txt:57"
    participant GPU as "CUDA Device"

    User->>Pipeline: "Request processing"
    Pipeline->>LocalStorage: "Check for model"
    
    alt Model not cached
        Pipeline->>HFHub: "Download from HuggingFace"
        HFHub->>LocalStorage: "Save .safetensors"
        Pipeline->>ModelScope: "Download CosyVoice (9GB)"
        ModelScope->>LocalStorage: "Cache model files"
    end
    
    Pipeline->>LocalStorage: "Load model"
    
    alt ONNX Model (MDX-NET)
        LocalStorage->>ONNXRuntime: "Load ONNX model"
        ONNXRuntime->>GPU: "Initialize CUDAExecutionProvider"
        ONNXRuntime->>Pipeline: "Return inference session"
    else PyTorch Model (Whisper, TTS)
        LocalStorage->>PyTorch: "Load PyTorch model"
        PyTorch->>GPU: "Move to torch.device('cuda:0')"
        PyTorch->>Pipeline: "Return model"
    end
    
    Pipeline->>GPU: "Execute inference"
    GPU->>Pipeline: "Return results"
    Pipeline->>User: "Deliver output"
```

Voice-Pro uses two parallel model management systems:

**HuggingFace Hub Integration:** [requirements-voice-gpu.txt:26]() `huggingface-hub==0.27.1` handles most model downloads. Models are cached locally in the `model/` directory using `.safetensors` format.

**ModelScope for Chinese Models:** [requirements-voice-gpu.txt:68]() `modelscope==1.15.0` downloads CosyVoice (9GB) and other Chinese-specific models. The README [README.md:149]() notes: "Initial run downloads CozyVoice2-0.5B (9GB), which may take over an hour depending on network speed."

**Dual Inference Runtime:**
1. **ONNX Runtime:** [src/aicover/mdx.py:80-98]() creates inference sessions for MDX-NET models, prioritizing CUDAExecutionProvider
2. **PyTorch:** Whisper variants and TTS models run directly on PyTorch with device selection at [src/aicover/mdx.py:74]()

**Sources:** [requirements-voice-gpu.txt:26-68](), [src/aicover/mdx.py:74-102](), [README.md:149]()

---

## Configuration and Deployment Architecture

### Installation and Environment Setup

```mermaid
stateDiagram-v2
    [*] --> Download: "Clone repository"
    
    Download --> Configure: "Run configure.bat/sh"
    
    state Configure {
        [*] --> GitInstall: "Install Git"
        GitInstall --> FFmpegInstall: "Install FFmpeg"
        FFmpegInstall --> GPUDetect: "Detect NVIDIA GPU"
        GPUDetect --> InstallCUDA: "Install CUDA 12.4"
        GPUDetect --> SkipCUDA: "CPU-only mode"
        InstallCUDA --> ConfigComplete
        SkipCUDA --> ConfigComplete
        ConfigComplete --> [*]
    }
    
    Configure --> FirstStart: "Run start.bat/sh"
    
    state FirstStart {
        [*] --> CreateVenv: "Create installer_files/"
        CreateVenv --> DetectGPU: "Check torch.cuda.is_available()"
        DetectGPU --> InstallGPU: "pip install -r requirements-voice-gpu.txt"
        DetectGPU --> InstallCPU: "pip install -r requirements-voice-cpu.txt"
        InstallGPU --> InstallSpacy: "Install spacy[cuda12x]"
        InstallCPU --> InstallSpacyCPU: "Install spacy (CPU)"
        InstallSpacy --> DownloadModels: "Download models from HF/ModelScope"
        InstallSpacyCPU --> DownloadModels
        DownloadModels --> LaunchGradio: "Launch gradio on port 7870"
        LaunchGradio --> [*]
    }
    
    FirstStart --> Running: "Application ready"
    
    Running --> Update: "Run update.bat"
    
    state Update {
        [*] --> RefreshVenv: "Refresh installer_files/"
        RefreshVenv --> UpdatePackages: "Update dependencies"
        UpdatePackages --> [*]
    }
    
    Update --> Running
    Running --> Shutdown: "User exits"
    Shutdown --> QuickRestart: "Run start.bat/sh again"
    QuickRestart --> Running: "Skip installation"
    
    Running --> Troubleshoot: "Issues occur"
    
    state Troubleshoot {
        [*] --> DeleteInstaller: "Delete installer_files/"
        DeleteInstaller --> RerunConfig: "Re-run configure.bat/sh"
        RerunConfig --> RerunStart: "Re-run start.bat/sh"
        RerunStart --> [*]
    }
    
    Troubleshoot --> Running
```

Voice-Pro uses a portable installation architecture with three management scripts:

**configure.bat/sh:** One-time system setup
- Installs Git and FFmpeg
- Detects NVIDIA GPU presence
- Conditionally installs CUDA 12.4 toolkit
- Takes 1+ hour on first run [README.md:441-442]()

**start.bat/sh:** Application launcher
- Creates Python venv in `installer_files/` directory
- Installs dependencies from [requirements-voice-gpu.txt]() or [requirements-voice-cpu.txt]()
- Downloads models (CosyVoice 9GB on first run) [README.md:149]()
- Launches Gradio web server on port 7870 [README.md:418]()
- Subsequent launches skip installation and start quickly

**update.bat:** Environment refresh
- Updates Python packages without full reinstall
- Faster than delete-and-reconfigure [README.md:449]()

**Troubleshooting Recovery:** [README.md:94]() documents the standard recovery procedure: "In most cases, issues can be resolved by deleting the `installer_files` folder and then running `configure.bat` followed by `start.bat`."

**Sources:** [README.md:425-453](), [README.md:94](), [README.md:149]()

---

## Performance and Resource Management

### VRAM Tier Configuration

| Tier | VRAM | Whisper Model | Compute Type | Denoise Level | TTS Engines | Typical Performance |
|------|------|---------------|--------------|---------------|-------------|---------------------|
| **Low** | 4GB | tiny, base, small | int8 | 0-1 | edge-tts only | Fast, basic quality |
| **Medium** | 6-8GB | small, medium | float16 | 0-2 | edge-tts, f5-tts, kokoro | Balanced |
| **High** | 8GB+ | medium, large | float32 | 2 (optimal) | All engines including CosyVoice | Best quality, slower |

The system architecture supports three performance tiers based on available VRAM:

**Low Tier (4GB VRAM):**
- Whisper models: tiny/base/small with int8 quantization
- Denoise levels 0-1 only (level 2 requires 8GB+ for Demucs [README.md:463]())
- TTS limited to edge-tts (lightweight, no VRAM requirements)

**Medium Tier (6-8GB VRAM):**
- Whisper models: small/medium with float16 precision
- Denoise level 2 possible for voice separation [requirements-voice-gpu.txt:12]()
- TTS options include f5-tts and kokoro

**High Tier (8GB+ VRAM):**
- All Whisper models including large with float32 precision
- Denoise level 2 optimal performance with [requirements-voice-gpu.txt:12]() `demucs==4.0.1`
- Full TTS suite including CosyVoice (9GB download [README.md:149]())

**CUDA Out-of-Memory Mitigation:** [README.md:461-464]() provides guidance:
1. Check GPU memory in Task Manager
2. Reduce denoise level to 0 or 1
3. Switch to int8 compute type
4. Use smaller Whisper models

**Sources:** [README.md:418-422](), [README.md:461-469](), [requirements-voice-gpu.txt:12]()

---

## Summary

Voice-Pro's architecture demonstrates a sophisticated four-layer design that separates concerns while enabling efficient data flow through the multimedia processing pipeline. The system leverages Python 3.10.15, PyTorch 2.5.1+cu124, and Gradio 5.14.0 as foundational technologies, with approximately 60 carefully selected dependencies providing specialized capabilities across speech recognition, translation, and synthesis domains.

Key architectural strengths include:
- **Modularity:** Independent layers enable component upgrades without system-wide changes
- **Flexibility:** Dual runtime support (ONNX/PyTorch) and multiple model options per function
- **Scalability:** Three VRAM tiers accommodate hardware from 4GB to 8GB+ GPUs
- **Portability:** Self-contained installation in `installer_files/` directory
- **Recovery:** Simple troubleshooting via directory deletion and reinstallation

For implementation details of specific subsystems, see child documentation pages [Processing Pipeline](#3.1), [AI Model Ecosystem](#3.2), [Python Dependencies](#3.3), [Model Storage and Management](#3.4), and [Compiled Extension Modules](#3.5).

**Sources:** [README.md:1-571](), [requirements-voice-gpu.txt:1-83](), [src/aicover/mdx.py:1-266]()

---

