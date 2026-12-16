<!-- source: DeepWiki mcp.deepwiki.com · repo DrewThomasson/ebook2audiobook · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- VERSION.txt
- app.py
- components/sitecustomize.py
- lib/__init__.py
- lib/classes/tts_manager.py
- lib/conf.py

</details>



ebook2audiobook is a comprehensive system for converting electronic books into audiobooks using multiple Text-to-Speech (TTS) engines. The system processes 20+ ebook formats, supports 1158 languages, offers voice cloning capabilities, and runs on diverse hardware platforms including CPU, CUDA, ROCm, XPU, MPS, and Jetson devices.

## Purpose and Scope

This page provides a high-level technical overview of the ebook2audiobook system architecture, explaining the major subsystems, data flow, and execution model. It serves as an entry point to understand how the system transforms text into natural-sounding audiobooks with chapter markers, metadata, and optional voice customization.

For detailed installation procedures across platforms, see [Installation (1.1)](#1.1).  
For a practical getting-started tutorial, see [Quick Start Guide (1.2)](#1.2).  
For deep technical details on specific subsystems, see [Core Architecture (2)](#2).

## System Capabilities

The system provides the following capabilities:

| Category | Features |
|----------|----------|
| **Input Formats** | `.epub`, `.mobi`, `.azw3`, `.fb2`, `.lrf`, `.rb`, `.snb`, `.tcr`, `.pdf`, `.txt`, `.rtf`, `.doc`, `.docx`, `.html`, `.odt`, `.azw`, `.tiff`, `.tif`, `.png`, `.jpg`, `.jpeg`, `.bmp` |
| **Output Formats** | `m4b`, `m4a`, `mp4`, `webm`, `mov`, `mp3`, `flac`, `wav`, `ogg`, `aac` (mono or stereo) |
| **TTS Engines** | XTTSv2 (17 languages), BARK (13 languages), VITS (34 languages), FAIRSEQ (1100+ languages), TACOTRON2 (7 languages), YOURTTS (3 languages) |
| **Voice Options** | Voice cloning from audio samples, 52 built-in XTTSv2 voices, 140 BARK speakers, fine-tuned custom models |
| **Hardware Support** | CPU, CUDA (NVIDIA), ROCm (AMD), XPU (Intel), MPS (Apple Silicon), Jetson (ARM64 + Tegra) |
| **Deployment** | Native installation (Windows/macOS/Linux), Docker containers, HuggingFace Spaces |
| **Processing** | Chapter detection, metadata preservation, subtitle generation (VTT), OCR for image-based PDFs |

Sources:
- [README.md:105-113]()
- [lib/conf.py:172-189]()
- [lib/conf_models.py:1-50]()

## High-Level Architecture

The ebook2audiobook system comprises six major subsystems that work together to convert ebooks into audiobooks:

```mermaid
graph TB
    subgraph UI["User Interfaces"]
        CLI[ebook2audiobook.sh/.cmd]
        GUI["Gradio Web UI<br/>Port 7860"]
        Docker["Docker Images<br/>CPU/CUDA/ROCm/XPU/Jetson"]
    end
    
    subgraph Core["Application Core"]
        AppPy["app.py<br/>Entry Point<br/>Argument Parsing"]
        Session["SessionContext<br/>SessionTracker<br/>State Management"]
        CoreLib["lib.core<br/>convert_ebook()<br/>convert_ebook_batch()"]
    end
    
    subgraph TTS["TTS Engine System"]
        TTSMgr["TTSManager<br/>Engine Facade"]
        Registry["TTSRegistry<br/>Factory Pattern"]
        Engines["6 TTS Engines<br/>XTTSv2|BARK|VITS<br/>FAIRSEQ|TACOTRON2|YOURTTS"]
    end
    
    subgraph Audio["Audio Processing"]
        VoiceExt["VoiceExtractor<br/>Demucs Separation<br/>Normalization"]
        AudioProc["Audio Pipeline<br/>FFmpeg Filters<br/>Metadata Injection"]
    end
    
    subgraph Config["Configuration"]
        ConfPy["lib.conf<br/>System Settings"]
        ConfModels["lib.conf_models<br/>Engine Definitions"]
        ConfLang["lib.conf_lang<br/>Language Mappings"]
        DevInst["DeviceInstaller<br/>Hardware Detection<br/>PyTorch Setup"]
    end
    
    subgraph Storage["Storage & I/O"]
        Input["Input Files<br/>ebooks/ directory"]
        Models["Model Cache<br/>models/ directory"]
        Output["Output Files<br/>audiobooks/ directory"]
    end
    
    CLI --> AppPy
    GUI --> AppPy
    Docker --> AppPy
    
    AppPy --> Session
    AppPy --> CoreLib
    Session --> CoreLib
    
    CoreLib --> TTSMgr
    CoreLib --> VoiceExt
    
    TTSMgr --> Registry
    Registry --> Engines
    
    VoiceExt --> AudioProc
    AudioProc --> Output
    
    ConfPy --> DevInst
    ConfModels --> Registry
    ConfLang --> CoreLib
    
    Input --> CoreLib
    Engines --> Models
    CoreLib --> Output
```

**Major System Components**

The architecture separates concerns into distinct layers:

1. **User Interfaces** - Three entry points: shell scripts (`ebook2audiobook.sh`/`.cmd`), Gradio web UI on port 7860, and Docker containers for different hardware platforms.

2. **Application Core** - `app.py` serves as the main entry point, handling argument parsing and mode selection. `SessionContext` and `SessionTracker` manage conversion state with multiprocessing safety. `lib.core` contains the core conversion logic in `convert_ebook()` and `convert_ebook_batch()`.

3. **TTS Engine System** - `TTSManager` provides a facade for all TTS engines, delegating to `TTSRegistry` which implements the Factory pattern. Six engines are supported with different language capabilities.

4. **Audio Processing** - `VoiceExtractor` processes voice samples using Demucs for background separation and normalization. The audio pipeline uses FFmpeg for filtering, format conversion, and metadata injection.

5. **Configuration & Dependencies** - `lib.conf` defines system settings, `lib.conf_models` specifies engine configurations, `lib.conf_lang` maps language codes. `DeviceInstaller` detects hardware and installs appropriate PyTorch variants.

6. **Storage** - Input files are read from `ebooks/`, models cached in `models/`, and audiobooks written to `audiobooks/` (location varies by interface mode).

Sources:
- [app.py:1-354]()
- [lib/core.py:1-50]()
- [lib/classes/tts_manager.py:1-26]()
- [lib/classes/tts_registry.py:1-20]()
- [lib/classes/voice_extractor.py:1-50]()
- [lib/conf.py:1-189]()
- [lib/conf_models.py:1-50]()
- [lib/conf_lang.py:1-50]()

## User Interfaces

The system provides three interface options, all converging on the same application core:

```mermaid
graph LR
    subgraph Entry["Entry Points"]
        ShScript["ebook2audiobook.sh<br/>Linux/macOS Bash"]
        CmdScript["ebook2audiobook.cmd<br/>Windows Batch"]
        DirectPy["python app.py<br/>Cross-platform"]
    end
    
    subgraph Modes["Execution Modes"]
        GUI["GUI Mode<br/>Gradio Interface<br/>Port 7860"]
        Headless["Headless Mode<br/>CLI Arguments<br/>Batch Processing"]
    end
    
    subgraph Deploy["Deployment"]
        Native["Native<br/>DeviceInstaller<br/>Miniforge3"]
        Docker["Docker<br/>Pre-built Images<br/>6 Hardware Variants"]
    end
    
    ShScript --> GUI
    ShScript --> Headless
    CmdScript --> GUI
    CmdScript --> Headless
    DirectPy --> GUI
    DirectPy --> Headless
    
    GUI --> Native
    GUI --> Docker
    Headless --> Native
    Headless --> Docker
```

**User Interface Entry Points and Modes**

### Command-Line Interface (Headless Mode)

Headless mode processes ebooks without a GUI, using command-line arguments:

```bash
# Single ebook conversion
./ebook2audiobook.sh --headless --ebook /path/to/book.epub --language eng --voice /path/to/voice.wav

# Batch directory processing
./ebook2audiobook.sh --headless --ebooks_dir /path/to/ebooks/ --language eng
```

Arguments are parsed in `app.py:84-204`, validated at `app.py:242-314`, and passed to `lib.core.convert_ebook()` or `lib.core.convert_ebook_batch()`.

### Web Interface (GUI Mode)

GUI mode launches a Gradio interface on `localhost:7860` for interactive conversions. The interface is built in `lib.gradio.build_interface()` and includes:
- File upload components for ebooks and voice samples
- Dropdown menus for language, engine, and voice selection
- Parameter sliders for fine-tuning TTS output
- Progress tracking and audiobook preview
- Session restoration for interrupted conversions

### Docker Deployment

Docker images are pre-built for six hardware configurations:
- `ebook2audiobook:cpu` - CPU-only (amd64/arm64)
- `ebook2audiobook:cu128` - CUDA 12.8 (amd64)
- `ebook2audiobook:rocm61` - ROCm 6.1 (amd64)
- `ebook2audiobook:xpu` - Intel XPU (amd64)
- `ebook2audiobook:jetson61` - Jetson JetPack 6.1 (arm64)

All modes support both GUI and headless operation via volume mounts.

Sources:
- [app.py:82-354]()
- [ebook2audiobook.sh:1-100]()
- [ebook2audiobook.cmd:1-100]()
- [README.md:375-426]()

## Application Execution Flow

The system follows a well-defined execution sequence from invocation to audiobook generation:

```mermaid
sequenceDiagram
    participant User
    participant Entry as "Entry Point<br/>(sh/cmd/app.py)"
    participant Device as "DeviceInstaller"
    participant App as "app.py:main()"
    participant Session as "SessionContext"
    participant Core as "lib.core"
    participant TTS as "TTSManager"
    participant Audio as "Audio Pipeline"
    
    User->>Entry: "Execute with args"
    Entry->>Entry: "Parse arguments<br/>Validate environment"
    
    alt Native Mode
        Entry->>Device: "detect_device()"
        Device->>Device: "Install PyTorch<br/>for detected hardware"
        Device-->>Entry: "Hardware ready"
    end
    
    Entry->>App: "Launch application"
    
    alt GUI Mode
        App->>App: "build_interface()<br/>Launch on :7860"
        User->>App: "Upload ebook<br/>Configure settings"
    else Headless Mode
        App->>App: "Load CLI args"
    end
    
    App->>Session: "Create SessionContext<br/>with UUID"
    Session-->>App: "Session state ready"
    
    App->>Core: "convert_ebook(args)"
    
    Core->>Core: "Convert to EPUB<br/>Extract chapters<br/>Parse sentences"
    
    loop For each sentence
        Core->>TTS: "convert_sentence2audio()"
        TTS->>TTS: "Load engine<br/>Generate speech"
        TTS->>Audio: "Process audio<br/>Apply FFmpeg filters"
        Audio-->>Core: "Audio segment"
    end
    
    Core->>TTS: "create_sentences2vtt()"
    TTS-->>Core: "Subtitle file"
    
    Core->>Audio: "Combine segments<br/>Add metadata<br/>Create chapters"
    Audio-->>Core: "Final audiobook"
    
    Core-->>App: "Success with path"
    App-->>User: "Download/complete"
```

**Execution Sequence from Launch to Completion**

The execution flow has several key decision points:

1. **Entry Point Selection** - User chooses shell script, direct Python, or Docker
2. **Mode Branching** - Native mode triggers hardware detection and PyTorch installation; Docker mode skips this
3. **Interface Branching** - GUI mode launches Gradio server; headless mode processes immediately
4. **Processing Loop** - Each sentence is converted to audio sequentially with progress tracking
5. **Assembly** - Audio segments are combined with metadata and chapter markers

For native installations, `DeviceInstaller.detect_device()` runs at startup to identify CUDA, ROCm, XPU, MPS, or Jetson hardware and installs the corresponding PyTorch build from `lib.conf.torch_matrix`.

Sources:
- [app.py:82-354]()
- [lib/classes/device_installer.py:1-100]()
- [lib/core.py:1-50]()
- [lib/classes/tts_manager.py:1-26]()

## Data Processing Pipeline

The conversion process transforms input documents through five distinct stages:

```mermaid
graph LR
    subgraph Input["Input Processing"]
        Upload["Upload ebook<br/>PDF/EPUB/MOBI/TXT"]
        Validate["Validate format<br/>Check file size"]
        Convert["calibre ebook-convert<br/>to EPUB"]
    end
    
    subgraph Extract["Content Extraction"]
        Parse["ebooklib.epub<br/>Parse EPUB"]
        Chapters["Extract chapters<br/>TOC structure"]
        Filter["HTML cleaning<br/>Remove noise"]
        Sentences["Sentence splitting<br/>Optional Stanza NLP"]
    end
    
    subgraph Voice["Voice Processing"]
        VoiceUpload["Upload voice file<br/>WAV/MP3/M4A"]
        VoiceConvert["pydub convert<br/>to 24kHz WAV"]
        BGDetect["BackgroundDetector<br/>VAD analysis"]
        Demucs["demucs separate<br/>Vocal isolation"]
        Trim["pydub trim<br/>Silence removal"]
    end
    
    subgraph TTS["TTS Synthesis"]
        ModelLoad["TTSRegistry.get()<br/>Load engine"]
        SentenceLoop["For each sentence<br/>convert_sentence2audio()"]
        EngineInfer["Engine inference<br/>Text to audio"]
        FFmpegFilter["FFmpeg filters<br/>Normalize/compress"]
    end
    
    subgraph Assembly["Final Assembly"]
        Concat["Concatenate segments<br/>Chapter boundaries"]
        VTT["Generate VTT<br/>Subtitle timing"]
        Metadata["Inject metadata<br/>Cover/title/author"]
        Format["Convert format<br/>M4B/MP3/WAV"]
    end
    
    Upload --> Validate
    Validate --> Convert
    Convert --> Parse
    Parse --> Chapters
    Chapters --> Filter
    Filter --> Sentences
    
    VoiceUpload --> VoiceConvert
    VoiceConvert --> BGDetect
    BGDetect -->|"Background detected"| Demucs
    BGDetect -->|"Clean audio"| Trim
    Demucs --> Trim
    
    Sentences --> ModelLoad
    Trim --> SentenceLoop
    ModelLoad --> SentenceLoop
    SentenceLoop --> EngineInfer
    EngineInfer --> FFmpegFilter
    
    FFmpegFilter --> Concat
    Sentences --> VTT
    VTT --> Metadata
    Concat --> Metadata
    Metadata --> Format
```

**Complete Data Processing Pipeline**

### Input Processing Stage

The input stage handles format conversion and validation:
- `calibre` command-line tool converts all formats to EPUB via `ebook-convert`
- OCR is applied to image-based PDFs using `tesseract`
- `ebooklib` parses EPUB structure, extracting metadata and cover images
- Chapter detection uses TOC navigation or falls back to heuristics

### Content Extraction Stage

Text extraction and normalization:
- HTML is cleaned using `BeautifulSoup4` to remove styling and scripts
- Text normalization replaces special characters, numbers, and punctuation using `lib.conf_lang` mappings
- Sentence splitting uses regex patterns or optional Stanza NLP for complex languages
- Abbreviations, math symbols, and phonemes are converted to speakable text

### Voice Processing Stage

Voice cloning pipeline (optional):
- `pydub` converts voice files to 24kHz WAV format
- `BackgroundDetector` uses VAD (Voice Activity Detection) to identify background noise
- `demucs` model separates vocals from background if noise is detected
- `pydub` trims silence from beginning and end
- Audio is normalized to consistent volume levels

### TTS Synthesis Stage

The sentence-by-sentence synthesis loop:
- `TTSRegistry` instantiates the selected engine (XTTSv2, BARK, VITS, etc.)
- Engine loads model files from `models/` cache or downloads from HuggingFace
- Each sentence is converted to audio with engine-specific parameters
- `FFmpeg` applies filters: compression, normalization, noise reduction
- Audio segments are cached to disk in `default_audio_proc_format` (FLAC)

### Assembly Stage

Final audiobook construction:
- Audio segments are concatenated respecting chapter boundaries
- VTT subtitle file is generated with sentence timing for accessibility
- Metadata (title, author, cover image) is injected using `ffmpeg` or `mutagen`
- Final conversion to requested output format (M4B, MP3, etc.)
- Chapter markers are embedded in M4B files

Sources:
- [lib/core.py:100-200]()
- [lib/classes/voice_extractor.py:1-133]()
- [lib/classes/tts_manager.py:1-26]()
- [lib/conf.py:172-189]()

## TTS Engine Architecture

The system implements a plugin-based TTS engine architecture using the Factory and Facade patterns:

```mermaid
graph TB
    subgraph Config["Configuration Layer"]
        TTS_ENGINES["lib.conf_models<br/>TTS_ENGINES mapping<br/>default_engine_settings"]
        PresetLoader["PresetLoader<br/>Fine-tuned models<br/>Thread-safe cache"]
    end
    
    subgraph Management["Engine Management"]
        TTSRegistry["TTSRegistry<br/>ENGINES dict<br/>Factory pattern"]
        TTSManager["TTSManager<br/>Facade interface<br/>convert_sentence2audio()"]
        TTSUtils["TTSUtils<br/>Base class<br/>GPU policy<br/>Memory management"]
    end
    
    subgraph Engines["Engine Implementations"]
        XTTS["XTTSv2Engine<br/>17 languages<br/>52 voices<br/>Voice cloning"]
        BARK["BARKEngine<br/>13 languages<br/>140 speakers<br/>High realism"]
        VITS["VITSEngine<br/>34 languages<br/>Multi-speaker"]
        FAIRSEQ["FAIRSEQEngine<br/>1100+ languages<br/>MMS model"]
        TACO["TACOTRON2Engine<br/>7 languages<br/>+Voice conversion"]
        YOUR["YOURTTSEngine<br/>3 languages<br/>Lightweight"]
    end
    
    subgraph Support["Supporting Systems"]
        VC["Voice Conversion<br/>freevc24<br/>knnvc<br/>openvoice_v1/v2"]
        AudioUtil["Audio Utilities<br/>detect_gender<br/>trim_audio<br/>pitch_shift"]
    end
    
    TTS_ENGINES --> TTSRegistry
    PresetLoader --> TTSManager
    
    TTSRegistry --> XTTS
    TTSRegistry --> BARK
    TTSRegistry --> VITS
    TTSRegistry --> FAIRSEQ
    TTSRegistry --> TACO
    TTSRegistry --> YOUR
    
    TTSManager --> TTSRegistry
    
    TTSUtils --> XTTS
    TTSUtils --> BARK
    TTSUtils --> VITS
    TTSUtils --> FAIRSEQ
    TTSUtils --> TACO
    TTSUtils --> YOUR
    
    TACO --> VC
    FAIRSEQ --> VC
    
    XTTS --> AudioUtil
    BARK --> AudioUtil
```

**TTS Engine Plugin Architecture**

### Engine Registry and Factory

`TTSRegistry` maintains a dictionary mapping engine names to implementation classes:
- Engines register themselves via `TTSRegistry.ENGINES[name] = EngineClass`
- `TTSManager.__init__(session)` retrieves the engine from `session['tts_engine']`
- Factory instantiation: `engine_cls = TTSRegistry.ENGINES[engine_name]`

### Supported Engines

| Engine | Languages | Voices | Features | Voice Conversion |
|--------|-----------|--------|----------|------------------|
| **XTTSv2** | 17 | 52 built-in + cloning | Multi-lingual, zero-shot cloning | No |
| **BARK** | 13 | 140 speakers | Non-verbal sounds, prosody | No |
| **VITS** | 34 | Multi-speaker | Fast inference, good quality | Optional |
| **FAIRSEQ** | 1100+ | Single | MMS model, low-resource | Yes |
| **TACOTRON2** | 7 | Single | Classic architecture | Yes |
| **YOURTTS** | 3 | 4 voices | Lightweight, fast | No |

Engines that require voice conversion (FAIRSEQ, TACOTRON2) use a two-step process where base TTS output is passed through a voice conversion model (freevc24, knnvc, openvoice_v1/v2) to match the target voice.

### Common Base Class

`TTSUtils` provides shared functionality:
- GPU memory management and device placement
- VRAM detection and model offloading
- Audio trimming and normalization utilities
- Gender detection for voice samples
- Tensor type conversions

All engines inherit from `TTSUtils` and implement the `convert(sentence_number, sentence)` method.

Sources:
- [lib/classes/tts_registry.py:1-20]()
- [lib/classes/tts_manager.py:1-26]()
- [lib/classes/tts_utils.py:1-100]()
- [lib/conf_models.py:1-100]()

## Deployment Architecture

The system supports two primary deployment modes with multiple hardware variants:

```mermaid
graph TB
    subgraph Platform["Platform Entry Points"]
        ShScript["ebook2audiobook.sh<br/>Linux/macOS Bash"]
        CmdScript["ebook2audiobook.cmd<br/>Windows Batch"]
        DirectPy["python app.py<br/>Direct execution"]
    end
    
    subgraph Setup["Environment Setup"]
        CheckEnv{"Environment<br/>exists?"}
        NativeSetup["Native Setup"]
        DockerSetup["Docker Setup"]
    end
    
    subgraph Native["Native Installation"]
        PkgMgr["Package Managers<br/>brew/apt/scoop"]
        SysDeps["System Dependencies<br/>calibre/ffmpeg/espeak/tesseract"]
        Conda["Miniforge3<br/>Python 3.10-3.12<br/>python_env/"]
    end
    
    subgraph Hardware["Hardware Detection"]
        DeviceDetect["DeviceInstaller<br/>detect_device()"]
        HWCheck{"Hardware<br/>Type?"}
        CUDAPy["CUDA PyTorch<br/>cu118-cu128"]
        ROCmPy["ROCm PyTorch<br/>rocm5.5-6.4"]
        XPUPy["XPU PyTorch<br/>Intel GPU"]
        MPSPy["MPS PyTorch<br/>Apple Silicon"]
        JetsonPy["Jetson PyTorch<br/>ARM64+Tegra"]
        CPUPy["CPU PyTorch<br/>Fallback"]
    end
    
    subgraph Docker["Docker Images"]
        DockerBuild["docker build<br/>Multi-stage<br/>Dockerfile"]
        CPUImage["ebook2audiobook:cpu<br/>amd64/arm64"]
        CUDAImage["ebook2audiobook:cu128<br/>amd64 only<br/>CUDA 12.8"]
        ROCmImage["ebook2audiobook:rocm61<br/>amd64 only<br/>ROCm 6.1"]
        XPUImage["ebook2audiobook:xpu<br/>amd64 only<br/>Intel GPU"]
        JetsonImage["ebook2audiobook:jetson61<br/>arm64 only<br/>JetPack 6.1"]
    end
    
    subgraph Runtime["Application Runtime"]
        AppMain["app.py:main()<br/>SessionContext<br/>Core logic"]
    end
    
    ShScript --> CheckEnv
    CmdScript --> CheckEnv
    DirectPy --> CheckEnv
    
    CheckEnv -->|"No python_env/"| NativeSetup
    CheckEnv -->|"--script_mode=FULL_DOCKER"| DockerSetup
    
    NativeSetup --> PkgMgr
    PkgMgr --> SysDeps
    SysDeps --> Conda
    Conda --> DeviceDetect
    
    DeviceDetect --> HWCheck
    HWCheck --> CUDAPy
    HWCheck --> ROCmPy
    HWCheck --> XPUPy
    HWCheck --> MPSPy
    HWCheck --> JetsonPy
    HWCheck --> CPUPy
    
    DockerSetup --> DockerBuild
    DockerBuild --> CPUImage
    DockerBuild --> CUDAImage
    DockerBuild --> ROCmImage
    DockerBuild --> XPUImage
    DockerBuild --> JetsonImage
    
    CUDAPy --> AppMain
    ROCmPy --> AppMain
    XPUPy --> AppMain
    MPSPy --> AppMain
    JetsonPy --> AppMain
    CPUPy --> AppMain
    CPUImage --> AppMain
    CUDAImage --> AppMain
    ROCmImage --> AppMain
    XPUImage --> AppMain
    JetsonImage --> AppMain
```

**Deployment Modes and Hardware Support**

### Native Installation

Native mode installs dependencies directly on the host OS:

1. **Package Manager Installation** - Uses Homebrew (macOS), apt/dnf/pacman (Linux), or Scoop (Windows) to install system dependencies
2. **System Dependencies** - Installs `calibre`, `ffmpeg`, `espeak-ng`, `tesseract`, `nodejs`, `sox`
3. **Python Environment** - Creates isolated environment in `python_env/` using Miniforge3 (Python 3.10-3.12)
4. **Hardware Detection** - `DeviceInstaller.detect_device()` identifies GPU type and version
5. **PyTorch Installation** - Installs appropriate PyTorch build from `lib.conf.torch_matrix` URLs

Supported hardware configurations:
- **CUDA**: NVIDIA GPUs with CUDA 11.8 to 12.8
- **ROCm**: AMD GPUs with ROCm 5.5 to 6.4
- **XPU**: Intel discrete GPUs (Arc, Flex)
- **MPS**: Apple Silicon M1/M2/M3 with Metal Performance Shaders
- **Jetson**: NVIDIA Jetson devices (Orin, Xavier) with JetPack 6.0-6.1
- **CPU**: Fallback for systems without GPU

### Docker Deployment

Docker mode uses pre-built images with all dependencies:

- Images are built via multi-stage Dockerfile targeting specific hardware
- `docker build --build-arg DEVICE_TAG=cu128` selects hardware variant
- Volume mounts: `/app/ebooks`, `/app/audiobooks`, `/app/models`, `/app/voices`
- Environment variables: `GRADIO_DEBUG`, `HF_HOME`, `TORCH_HOME`
- Docker Compose supports `DEVICE_TAG` environment variable

Sources:
- [ebook2audiobook.sh:1-150]()
- [ebook2audiobook.cmd:1-150]()
- [lib/classes/device_installer.py:1-200]()
- [lib/conf.py:75-129]()
- [Dockerfile:1-100]()

## Session Management and State

The system uses a multiprocessing-safe session architecture to support concurrent conversions:

```mermaid
graph TB
    subgraph Lifecycle["Session Lifecycle"]
        Request["User Request<br/>Web or CLI"]
        Create["SessionContext<br/>UUID generation"]
        Track["SessionTracker<br/>start_session()<br/>Mark active"]
        State["DictProxy<br/>Multiprocessing-safe<br/>Shared memory"]
    end
    
    subgraph StateContents["Session State"]
        Meta["Metadata<br/>session_id<br/>status: ready/converting<br/>cancellation_requested"]
        Config["Configuration<br/>language<br/>tts_engine<br/>device<br/>output_format"]
        Paths["Paths<br/>process_dir<br/>custom_model_dir<br/>voice_dir<br/>audiobooks_dir"]
        Data["Uploaded Data<br/>ebook file<br/>voice file<br/>custom_model"]
        Params["Engine Parameters<br/>temperature<br/>speed<br/>num_beams"]
    end
    
    subgraph Workers["Concurrent Workers"]
        Worker1["Worker Process 1<br/>convert_ebook()"]
        Worker2["Worker Process 2<br/>convert_ebook()"]
        ProgressQ["Progress Queues<br/>multiprocessing.Queue"]
    end
    
    subgraph Operations["Session Operations"]
        Get["get_session()<br/>Retrieve state"]
        Update["Update state<br/>Thread-safe writes"]
        Progress["Report progress<br/>Queue messages"]
        Cancel["Cancel request<br/>Set flag"]
        End["end_session()<br/>Cleanup resources"]
    end
    
    Request --> Create
    Create --> Track
    Track --> State
    
    State --> Meta
    State --> Config
    State --> Paths
    State --> Data
    State --> Params
    
    State --> Worker1
    State --> Worker2
    
    Worker1 --> Get
    Worker2 --> Get
    
    Get --> Update
    Update --> Progress
    
    Progress --> ProgressQ
    
    Request --> Cancel
    Cancel --> State
    
    Worker1 --> End
    Worker2 --> End
    End --> Track
```

**Session Management Architecture**

### SessionContext and SessionTracker

`SessionContext` creates a unique session identifier (UUID) for each conversion, storing state in a `multiprocessing.Manager().dict()` proxy object that allows safe concurrent access across processes.

`SessionTracker` maintains a set of active sessions to prevent duplicate conversions and track resource usage.

### State Contents

Each session state contains:
- **Metadata**: `session_id`, `status` (ready/converting/complete), `is_gui_process`, `cancellation_requested`
- **Configuration**: `language`, `tts_engine`, `device`, `output_format`, `output_channel`
- **Paths**: `process_dir`, `custom_model_dir`, `voice_dir`, `audiobooks_dir`
- **Uploaded Data**: `ebook`, `voice`, `custom_model` file paths
- **Engine Parameters**: TTS-specific settings (temperature, speed, etc.)

### Progress Reporting

Progress updates are sent via `multiprocessing.Queue` objects:
- Each sentence completion triggers a queue message
- GUI mode polls the queue to update progress bars
- Headless mode prints progress to console
- Format: `{'type': 'progress', 'current': 5, 'total': 100, 'message': 'Processing...'}`

### Cancellation Support

Users can cancel running conversions:
- GUI: Click [X] on the ebook upload component
- System sets `session['cancellation_requested'] = True`
- Worker processes poll this flag between sentences
- Cleanup occurs via `end_session()` removing temporary files

Sources:
- [lib/core.py:1-100]()
- [lib/session.py:1-150]()
- [app.py:238-240]()

## Configuration System

The system uses a three-tier configuration architecture:

### Configuration Files

| File | Purpose | Key Contents |
|------|---------|--------------|
| `lib/conf.py` | System-wide settings | Device mappings, paths, environment variables, PyTorch matrix, interface settings |
| `lib/conf_models.py` | TTS engine definitions | `TTS_ENGINES` mapping, `default_engine_settings`, fine-tuned model presets |
| `lib/conf_lang.py` | Language support | `language_mapping` (1158 languages), punctuation rules, phoneme mappings |

### Environment Variables

The system sets 40+ environment variables at startup in `lib/conf.py:22-59`:

```python
os.environ['COQUI_TOS_AGREED'] = '1'
os.environ['HUGGINGFACE_HUB_CACHE'] = tts_dir
os.environ['TORCH_HOME'] = tts_dir
os.environ['CALIBRE_TEMP_DIR'] = tmp_dir
os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'max_split_size_mb:128,garbage_collection_threshold:0.6'
```

These control model caching, memory allocation, and library behavior.

### Default Settings

Key defaults defined in `lib/conf.py`:
- `default_device = 'cpu'` - Hardware selection
- `default_output_format = 'm4b'` - Audiobook format
- `default_output_channel = 'mono'` - Audio channel configuration
- `default_audio_proc_format = 'flac'` - Intermediate processing format
- `interface_port = 7860` - Gradio web interface port
- `interface_concurrency_limit = 1` - Simultaneous conversions allowed

TTS engine defaults in `lib/conf_models.py`:
- `default_tts_engine` - Selected based on language
- `default_engine_settings` - Per-engine parameters (temperature, speed, etc.)
- `default_fine_tuned` - Path to fine-tuned model presets

### User Customization

Users can override defaults via:
1. **Command-line arguments** - `--device CUDA`, `--output_format mp3`, etc.
2. **GUI dropdowns** - Interactive selection in web interface
3. **Session restoration** - `--session UUID` reuses previous settings
4. **Environment variables** - `GRADIO_DEBUG=1`, `DEVICE_TAG=cu128`

Sources:
- [lib/conf.py:1-189]()
- [lib/conf_models.py:1-100]()
- [lib/conf_lang.py:1-150]()

## Conclusion

ebook2audiobook is a comprehensive system for converting ebooks to audiobooks, offering flexibility in TTS engines, language support, and deployment options. Its modular architecture allows for easy extension and customization, while providing a user-friendly interface for both technical and non-technical users.

The system leverages modern TTS technology to produce natural-sounding audiobooks with proper chapter structure and metadata, making it a valuable tool for accessibility, learning, and convenience.

Sources:
- [README.md:108-126]() - Features
- [README.md:1-7]() - Introduction

---

